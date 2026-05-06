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

        pad = 12
        tx  = ox + pad
        fs  = cfg.FONT_SMALL   # строчная единица
        sp  = max(2, fs // 3)  # малый отступ между строками

        fn_title = self._font(cfg.FONT_TITLE)
        fn_btn   = self._font(cfg.FONT_BTN)
        fn_stat  = self._font(cfg.FONT_STAT)
        fn_small = self._font(fs)

        # ── 1. Вычисляем высоты всех секций заранее ──────────────────────

        h_header  = cfg.FONT_TITLE + fs + sp + 6    # заголовок + подпись + разделитель
        h_status  = fs + sp + cfg.FONT_STAT + 8      # «СТАТУС» + текст + разделитель

        n_btns    = len(self.buttons)
        # кнопки: 3 основных + «все» + «лаб» + «сброс» + «очистить»
        # плюс два extra-отступа перед «все» и «лаб»
        h_buttons = (n_btns * cfg.BTN_H
                     + (n_btns - 1) * cfg.BTN_GAP
                     + cfg.BTN_GAP * 4)              # два extra-gap по 2×gap

        # Статистика: заголовок + 1 строка шапки + 3 строки данных
        h_stat    = fs + sp + fs + sp + 3 * (fs + sp) + 10

        # Управление: заголовок + 7 подсказок
        hints = [
            ("[1]/[2]/[3]", "Запустить алго"),
            ("[SPACE]",     "Все алгоритмы"),
            ("ЛКМ drag",   "Стена / стереть"),
            ("ПКМ",         "Перем. старт/конец"),
            ("F11",         "Полный экран"),
            ("[R]",         "Сброс пути"),
            ("[C]",         "Очистить всё"),
        ]
        h_hints   = fs + sp + len(hints) * (fs + sp) + 10

        # Легенда: заголовок + 5 строк
        legend_items = [
            ('astar_path',    'A* — путь'),
            ('dijkstra_path', 'Dijkstra — путь'),
            ('bfs_path',      'BFS — путь'),
            ('start',         'Старт'),
            ('end',           'Конец'),
        ]
        h_legend  = fs + sp + len(legend_items) * (fs + sp) + 6

        total_fixed = (h_header + h_status + h_buttons
                       + h_stat + h_hints + h_legend + pad * 2)

        # Сжимаем BTN_H если не влезает, но не меньше 20px
        if total_fixed > H:
            overflow   = total_fixed - H
            btn_shrink = min(overflow // n_btns, cfg.BTN_H - 20)
            btn_h = cfg.BTN_H - btn_shrink
        else:
            btn_h = cfg.BTN_H

        # ── 2. Рисуем сверху вниз, зная что всё точно влезет ─────────────

        y = pad

        # Заголовок
        surface.blit(fn_title.render("MAZE PATHFINDER", True, c['accent']), (tx, y))
        y += cfg.FONT_TITLE + sp
        surface.blit(fn_small.render("F11 — полный экран", True, c['text_dim']), (tx, y))
        y += fs + 6
        pygame.draw.line(surface, c['separator'], (tx, y), (ox+W-pad, y), 1)
        y += 5

        # Статус
        surface.blit(fn_small.render("СТАТУС", True, c['text_dim']), (tx, y))
        y += fs + sp
        status_label = "Анимация..." if self._animating else self.status_msg
        status_col   = 'accent' if self._animating else self.status_color
        surface.blit(fn_stat.render(status_label, True, c[status_col]), (tx, y))
        y += cfg.FONT_STAT + 8
        pygame.draw.line(surface, c['separator'], (tx, y), (ox+W-pad, y), 1)
        y += 5

        # Кнопки — пересчитываем layout с актуальным btn_h
        bw   = W - 20
        bgap = cfg.BTN_GAP
        by   = y
        order        = ['astar','dijkstra','bfs','all','maze','reset','clear']
        extra_before = {'all': bgap*2, 'maze': bgap*2}
        for name in order:
            by += extra_before.get(name, 0)
            self.buttons[name].layout(ox + 10, by, bw, btn_h)
            by += btn_h + bgap

        mx, my = pygame.mouse.get_pos()
        for name, btn in self.buttons.items():
            btn.check_hover((mx, my))
            btn.draw(surface, fn_btn, c, locked=self._animating)

        y = by + bgap
        pygame.draw.line(surface, c['separator'], (tx, y), (ox+W-pad, y), 1)
        y += 5

        # ── Статистика — колонки рассчитываются по ширине шрифта ────────────
        surface.blit(fn_small.render("СТАТИСТИКА", True, c['text_dim']), (tx, y))
        y += fs + sp

        usable = W - pad * 2          # ширина рабочей зоны панели

        # Фиксированные ширины числовых колонок (по самому широкому значению)
        cw_steps = fn_small.size("9999")[0] + 4   # «Шаги»
        cw_vis   = fn_small.size("1350")[0] + 4   # «Посещ.»
        cw_iter  = fn_small.size("1355")[0] + 4   # «Итер.»
        cw_ms    = fn_small.size("99.99")[0] + 4  # «мс»
        # Первая колонка — остаток
        cw_algo  = usable - cw_steps - cw_vis - cw_iter - cw_ms

        # x-позиции колонок (относительно tx)
        cx = [0,
              cw_algo,
              cw_algo + cw_steps,
              cw_algo + cw_steps + cw_vis,
              cw_algo + cw_steps + cw_vis + cw_iter]
        cw = [cw_algo, cw_steps, cw_vis, cw_iter, cw_ms]

        def clip(text, font, max_w):
            """Обрезать текст с «…» чтобы влезал в max_w пикселей."""
            if font.size(text)[0] <= max_w:
                return text
            while text and font.size(text + "…")[0] > max_w:
                text = text[:-1]
            return text + "…"

        # Шапка
        for hdr, dx, mw in zip(["Алго","Шаги","Посещ.","Итер.","мс"], cx, cw):
            surface.blit(fn_small.render(clip(hdr, fn_small, mw), True, c['text_dim']),
                         (tx + dx, y))
        y += fs + sp

        # Строки данных
        for name, ck in [('astar','label_astar'),('dijkstra','label_dijkstra'),('bfs','label_bfs')]:
            rc = c[ck]
            st = self.stats.get(name)
            vals = [cfg.ALGORITHM_NAMES[name],
                    str(st['path_len'])    if st and st['path_len'] > 0 else "—",
                    str(st['visited'])     if st else "—",
                    str(st['iterations'])  if st else "—",
                    f"{st['time_ms']:.2f}" if st else "—"]
            for v, dx, mw in zip(vals, cx, cw):
                col = rc if v != "—" else c['text_dim']
                surface.blit(fn_small.render(clip(v, fn_small, mw), True, col),
                             (tx + dx, y))
            y += fs + sp

        y += 5
        pygame.draw.line(surface, c['separator'], (tx, y), (ox+W-pad, y), 1)
        y += 5

        # ── Управление — ключ | описание, оба обрезаются по месту ───────────
        surface.blit(fn_small.render("УПРАВЛЕНИЕ", True, c['text_dim']), (tx, y))
        y += fs + sp

        # Ширина колонки ключей — по самому широкому ключу
        key_col_w = max(fn_small.size(k)[0] for k, _ in hints) + 8
        desc_x    = tx + key_col_w
        desc_max  = usable - key_col_w          # сколько осталось описанию

        for key, desc in hints:
            surface.blit(fn_small.render(key, True, c['accent']), (tx, y))
            surface.blit(fn_small.render(clip(desc, fn_small, desc_max),
                                         True, c['text_dim']), (desc_x, y))
            y += fs + sp

        y += 5
        pygame.draw.line(surface, c['separator'], (tx, y), (ox+W-pad, y), 1)
        y += 5

        # Легенда
        surface.blit(fn_small.render("ЛЕГЕНДА", True, c['text_dim']), (tx, y))
        y += fs + sp
        sq = max(7, fs - 3)
        for ck, lbl in legend_items:
            pygame.draw.rect(surface, c.get(ck, c['text']),
                             (tx, y + 1, sq, sq), border_radius=2)
            surface.blit(fn_small.render(lbl, True, c['text_dim']), (tx + sq + 5, y))
            y += fs + sp
