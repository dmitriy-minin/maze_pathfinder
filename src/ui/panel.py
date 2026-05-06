"""
Панель управления.
Анимация реализована через генераторы — один шаг за кадр,
без блокировки главного цикла и без threading.
"""
import pygame
import time
from src.algorithms.astar import astar
from src.algorithms.dijkstra import dijkstra
from src.algorithms.bfs import bfs


# ─── Кнопка ────────────────────────────────────────────────────────────────

class Button:
    def __init__(self, label, color_key):
        self.label     = label
        self.color_key = color_key
        self.rect      = pygame.Rect(0, 0, 10, 10)
        self.hovered   = False

    def layout(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surface, font, colors, locked=False):
        c  = colors
        bg = c['btn_hover'] if self.hovered and not locked else c['btn_bg']
        if locked:
            bg = (20, 22, 35)
        pygame.draw.rect(surface, bg, self.rect, border_radius=6)
        border = c.get(self.color_key, c['btn_border'])
        if locked:
            border = (40, 40, 60)
        pygame.draw.rect(surface, border, self.rect, width=1, border_radius=6)
        label_color = c.get(self.color_key, c['text'])
        if locked:
            label_color = (60, 65, 90)
        txt = font.render(self.label, True, label_color)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


# ─── Генераторы пошаговой анимации ─────────────────────────────────────────

def _steps_single(name, visited_order, path, grid):
    """Yield (phase, name) для одного алгоритма."""
    # Фаза 1 — закрашиваем посещённые клетки по одной
    for r, c in visited_order:
        cell = grid.cells[r][c]
        if not cell.is_start and not cell.is_end:
            cell.visited_by.add(name)
            cell.frontier_of.add(name)
        yield 'visit', name

    # Убираем frontier
    for r, c in visited_order:
        grid.cells[r][c].frontier_of.discard(name)

    # Фаза 2 — рисуем финальный путь
    for r, c in path:
        cell = grid.cells[r][c]
        if not cell.is_start and not cell.is_end:
            cell.path_of.add(name)
        yield 'path', name


def _steps_all(results, grid):
    """Yield (phase, name) для всех алгоритмов параллельно."""
    max_v = max((len(vo) for _, (_, vo, _, _) in results.items()), default=0)

    for i in range(max_v):
        for name, (_, visited_order, _, _) in results.items():
            if i < len(visited_order):
                r, c = visited_order[i]
                cell = grid.cells[r][c]
                if not cell.is_start and not cell.is_end:
                    cell.visited_by.add(name)
                    cell.frontier_of.add(name)
        yield 'visit', 'all'

    for name, (_, visited_order, _, _) in results.items():
        for r, c in visited_order:
            grid.cells[r][c].frontier_of.discard(name)

    max_p = max((len(p) for _, (p, _, _, _) in results.items()), default=0)
    for i in range(max_p):
        for name, (path, _, _, _) in results.items():
            if i < len(path):
                r, c = path[i]
                cell = grid.cells[r][c]
                if not cell.is_start and not cell.is_end:
                    cell.path_of.add(name)
        yield 'path', 'all'


# ─── Панель ────────────────────────────────────────────────────────────────

class ControlPanel:
    def __init__(self, config, grid):
        self.config = config
        self.grid   = grid
        self.stats  = {}
        self.status_msg   = "Готов к работе"
        self.status_color = 'text_dim'
        self._font_cache  = {}

        # Счётчик кадров — замедляем анимацию (шаг каждые N кадров)
        self._frame_counter = 0
        self.STEPS_PER_FRAME = 4      # сколько ячеек закрашивать за кадр

        # Генератор текущей анимации (None = не анимируем)
        self._gen = None
        self._animating = False

        self.buttons = {
            'astar':    Button("A*  [1]",               'label_astar'),
            'dijkstra': Button("Dijkstra  [2]",          'label_dijkstra'),
            'bfs':      Button("BFS  [3]",               'label_bfs'),
            'all':      Button("Все алгоритмы  [SPACE]", 'accent'),
            'maze':     Button("Случайный лабиринт",     'text'),
            'reset':    Button("Сброс пути  [R]",        'text'),
            'clear':    Button("Очистить всё  [C]",      'error'),
        }

    # ── шрифты ─────────────────────────────────────────────────────────────

    def _font(self, size):
        if size not in self._font_cache:
            self._font_cache[size] = pygame.font.SysFont('monospace', size)
        return self._font_cache[size]

    # ── layout ─────────────────────────────────────────────────────────────

    def _layout_buttons(self):
        cfg = self.config
        ox  = cfg.GRID_PIXEL_WIDTH + 10
        bw  = cfg.PANEL_WIDTH - 20
        bh  = cfg.BTN_H
        gap = cfg.BTN_GAP
        y   = cfg.FONT_TITLE * 5 + 10

        order        = ['astar','dijkstra','bfs','all','maze','reset','clear']
        extra_before = {'all': gap*2, 'maze': gap*2, 'reset': 0}
        for name in order:
            y += extra_before.get(name, 0)
            self.buttons[name].layout(ox, y, bw, bh)
            y += bh + gap

    # ── публичный API ───────────────────────────────────────────────────────

    @property
    def animating(self):
        return self._animating

    def tick(self):
        """Вызывается каждый кадр из main loop. Делает N шагов анимации."""
        if not self._animating or self._gen is None:
            return
        try:
            for _ in range(self.STEPS_PER_FRAME):
                next(self._gen)
        except StopIteration:
            self._gen = None
            self._animating = False

    def handle_click(self, pos):
        if self._animating:
            return          # игнорируем клики во время анимации
        for name, btn in self.buttons.items():
            if btn.is_clicked(pos):
                self._dispatch(name)
                return
        for btn in self.buttons.values():
            btn.check_hover(pos)

    def handle_key(self, key):
        if self._animating:
            return
        mapping = {
            pygame.K_1: lambda: self.run_algorithm('astar'),
            pygame.K_2: lambda: self.run_algorithm('dijkstra'),
            pygame.K_3: lambda: self.run_algorithm('bfs'),
            pygame.K_SPACE: self.run_all_algorithms,
            pygame.K_r: self._do_reset,
            pygame.K_c: self._do_clear,
        }
        if key in mapping:
            mapping[key]()

    def run_algorithm(self, name):
        if self._animating:
            return
        self.grid.reset_path()
        fn = {'astar': astar, 'dijkstra': dijkstra, 'bfs': bfs}[name]
        t0 = time.perf_counter()
        path, visited, iterations, _ = fn(self.grid, self.grid.start, self.grid.end)
        elapsed = (time.perf_counter() - t0) * 1000
        self.stats[name] = {
            'path_len': len(path), 'visited': len(visited),
            'iterations': iterations, 'time_ms': elapsed,
        }
        cfg = self.config
        if path:
            self.status_msg   = f"{cfg.ALGORITHM_NAMES[name]}: путь {len(path)} шагов"
            self.status_color = 'success'
        else:
            self.status_msg   = f"{cfg.ALGORITHM_NAMES[name]}: путь не найден"
            self.status_color = 'error'
        self._gen       = _steps_single(name, visited, path, self.grid)
        self._animating = True

    def run_all_algorithms(self):
        if self._animating:
            return
        self.grid.reset_path()
        results = {}
        for name, fn in [('astar', astar), ('dijkstra', dijkstra), ('bfs', bfs)]:
            t0 = time.perf_counter()
            path, visited, iterations, _ = fn(self.grid, self.grid.start, self.grid.end)
            elapsed = (time.perf_counter() - t0) * 1000
            results[name] = (path, visited, iterations, elapsed)
            self.stats[name] = {
                'path_len': len(path), 'visited': len(visited),
                'iterations': iterations, 'time_ms': elapsed,
            }
        found = [n for n, (p, *_) in results.items() if p]
        self.status_msg   = "Все алгоритмы выполнены" if found else "Путь не найден"
        self.status_color = 'success' if found else 'error'
        self._gen       = _steps_all(results, self.grid)
        self._animating = True

    # ── приватные действия ──────────────────────────────────────────────────

    def _dispatch(self, name):
        actions = {
            'astar':    lambda: self.run_algorithm('astar'),
            'dijkstra': lambda: self.run_algorithm('dijkstra'),
            'bfs':      lambda: self.run_algorithm('bfs'),
            'all':      self.run_all_algorithms,
            'maze':     self._do_maze,
            'reset':    self._do_reset,
            'clear':    self._do_clear,
        }
        actions[name]()

    def _do_maze(self):
        self.grid.generate_maze_dfs()
        self.stats = {}
        self.status_msg   = "Лабиринт сгенерирован"
        self.status_color = 'success'

    def _do_reset(self):
        self._gen = None
        self._animating = False
        self.grid.reset_path()
        self.stats = {}
        self.status_msg   = "Путь сброшен"
        self.status_color = 'text_dim'

    def _do_clear(self):
        self._gen = None
        self._animating = False
        self.grid.clear_all()
        self.stats = {}
        self.status_msg   = "Сетка очищена"
        self.status_color = 'text_dim'

    # ── отрисовка ───────────────────────────────────────────────────────────

    def draw(self, surface):
        cfg = self.config
        c   = cfg.COLORS
        ox  = cfg.GRID_PIXEL_WIDTH
        W   = cfg.PANEL_WIDTH
        H   = cfg.WINDOW_HEIGHT

        pygame.draw.rect(surface, c['panel_bg'], (ox, 0, W, H))
        pygame.draw.line(surface, c['panel_border'], (ox, 0), (ox, H), 1)

        self._layout_buttons()

        fn_title = self._font(cfg.FONT_TITLE)
        fn_btn   = self._font(cfg.FONT_BTN)
        fn_stat  = self._font(cfg.FONT_STAT)
        fn_small = self._font(cfg.FONT_SMALL)

        pad = 12
        tx  = ox + pad

        # Заголовок
        surface.blit(fn_title.render("MAZE PATHFINDER", True, c['accent']), (tx, pad))
        surface.blit(fn_small.render("F11 — полный экран", True, c['text_dim']),
                     (tx, pad + cfg.FONT_TITLE + 4))

        sep_y = pad + cfg.FONT_TITLE + cfg.FONT_SMALL + 10
        pygame.draw.line(surface, c['separator'], (tx, sep_y), (ox+W-pad, sep_y), 1)

        # Статус / индикатор анимации
        surface.blit(fn_small.render("СТАТУС", True, c['text_dim']), (tx, sep_y + 6))
        status_label = ("⏳ Анимация..." if self._animating else self.status_msg)
        status_col   = 'accent' if self._animating else self.status_color
        surface.blit(fn_stat.render(status_label, True, c[status_col]),
                     (tx, sep_y + 6 + cfg.FONT_SMALL + 2))

        # Кнопки
        mx, my = pygame.mouse.get_pos()
        for name, btn in self.buttons.items():
            btn.check_hover((mx, my))
            btn.draw(surface, fn_btn, c, locked=self._animating)

        last_btn = list(self.buttons.values())[-1]
        stat_y   = last_btn.rect.bottom + cfg.BTN_GAP * 3

        # Статистика
        pygame.draw.line(surface, c['separator'], (tx, stat_y), (ox+W-pad, stat_y), 1)
        stat_y += 6
        surface.blit(fn_small.render("СТАТИСТИКА", True, c['text_dim']), (tx, stat_y))
        stat_y += cfg.FONT_SMALL + 4

        col_offsets = [0, 42, 90, 140, 195]
        headers     = ["Алго","Шаги","Посещ.","Итер.","мс"]
        for hdr, dx in zip(headers, col_offsets):
            surface.blit(fn_small.render(hdr, True, c['text_dim']), (tx+dx, stat_y))
        stat_y += cfg.FONT_SMALL + 4

        for name, ck in [('astar','label_astar'),('dijkstra','label_dijkstra'),('bfs','label_bfs')]:
            rc  = c[ck]
            st  = self.stats.get(name)
            albl = cfg.ALGORITHM_NAMES[name]
            vals = [albl,
                    str(st['path_len'])   if st and st['path_len']>0 else "—",
                    str(st['visited'])    if st else "—",
                    str(st['iterations']) if st else "—",
                    f"{st['time_ms']:.2f}" if st else "—"]
            for v, dx in zip(vals, col_offsets):
                col = rc if v != "—" else c['text_dim']
                surface.blit(fn_small.render(v, True, col), (tx+dx, stat_y))
            stat_y += cfg.FONT_SMALL + 3

        # Управление
        stat_y += cfg.BTN_GAP * 2
        pygame.draw.line(surface, c['separator'], (tx, stat_y), (ox+W-pad, stat_y), 1)
        stat_y += 6
        surface.blit(fn_small.render("УПРАВЛЕНИЕ", True, c['text_dim']), (tx, stat_y))
        stat_y += cfg.FONT_SMALL + 4
        hints = [
            ("ЛКМ drag", "Стена / стереть"),
            ("ПКМ",      "Перем. старт/конец"),
            ("F11",      "Полный экран"),
            ("[1]/[2]/[3]","Запустить алго"),
            ("[SPACE]",  "Все алгоритмы"),
            ("[R]",      "Сброс пути"),
            ("[C]",      "Очистить всё"),
        ]
        for key, desc in hints:
            if stat_y + cfg.FONT_SMALL > H - 4:
                break
            surface.blit(fn_small.render(key,  True, c['accent']),   (tx,      stat_y))
            surface.blit(fn_small.render(desc, True, c['text_dim']), (tx + 90, stat_y))
            stat_y += cfg.FONT_SMALL + 3

        # Легенда
        stat_y += cfg.BTN_GAP
        if stat_y + 10 < H:
            pygame.draw.line(surface, c['separator'], (tx, stat_y), (ox+W-pad, stat_y), 1)
            stat_y += 6
            for ck, lbl in [('astar_path','A* — путь'),
                             ('dijkstra_path','Dijkstra — путь'),
                             ('bfs_path','BFS — путь'),
                             ('start','Старт'), ('end','Конец')]:
                if stat_y + 12 > H - 4:
                    break
                sq = max(8, cfg.FONT_SMALL - 2)
                pygame.draw.rect(surface, c.get(ck, c['text']),
                                 (tx, stat_y+1, sq, sq), border_radius=2)
                surface.blit(fn_small.render(lbl, True, c['text_dim']), (tx+sq+6, stat_y))
                stat_y += cfg.FONT_SMALL + 3
