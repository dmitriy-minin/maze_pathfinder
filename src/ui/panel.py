"""
Панель управления — кнопки, статистика, легенда
"""
import pygame
import time
from src.algorithms.astar import astar
from src.algorithms.dijkstra import dijkstra
from src.algorithms.bfs import bfs


class Button:
    def __init__(self, x, y, w, h, label, color_key, config):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.color_key = color_key
        self.config = config
        self.hovered = False
        self.active = False

    def draw(self, surface, font):
        c = self.config.COLORS
        if self.active:
            bg = c['btn_active']
        elif self.hovered:
            bg = c['btn_hover']
        else:
            bg = c['btn_bg']

        pygame.draw.rect(surface, bg, self.rect, border_radius=6)
        border_color = c.get(self.color_key, c['btn_border'])
        pygame.draw.rect(surface, border_color, self.rect, width=1, border_radius=6)

        text_surf = font.render(self.label, True, c.get(self.color_key, c['text']))
        tr = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, tr)

    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class ControlPanel:
    def __init__(self, config, grid):
        self.config = config
        self.grid = grid
        self.stats = {}   # algo_name -> {path_len, visited, iterations, time_ms}
        self.status_msg = "Готов к работе"
        self.status_color = 'text_dim'
        self._animating = False
        self._anim_data = None  # текущие данные анимации

        ox = config.GRID_PIXEL_WIDTH + 12
        bw = config.PANEL_WIDTH - 24
        bh = 34
        gap = 8

        y = 100
        self.buttons = {
            'astar':    Button(ox, y,      bw, bh, "A*  [1]",       'label_astar',    config),
            'dijkstra': Button(ox, y+bh+gap, bw, bh, "Dijkstra  [2]", 'label_dijkstra', config),
            'bfs':      Button(ox, y+2*(bh+gap), bw, bh, "BFS  [3]",    'label_bfs',      config),
            'all':      Button(ox, y+3*(bh+gap)+6, bw, bh, "Все алгоритмы  [SPACE]", 'accent', config),
            'maze':     Button(ox, y+4*(bh+gap)+12, bw, bh, "Случайный лабиринт", 'text', config),
            'reset':    Button(ox, y+5*(bh+gap)+12, bw, bh, "Сброс пути  [R]", 'text', config),
            'clear':    Button(ox, y+6*(bh+gap)+12, bw, bh, "Очистить всё  [C]", 'error', config),
        }

        self._font_cache = {}

    def _font(self, size):
        if size not in self._font_cache:
            self._font_cache[size] = pygame.font.SysFont('monospace', size)
        return self._font_cache[size]

    def handle_click(self, pos):
        for name, btn in self.buttons.items():
            if btn.is_clicked(pos):
                if name in ('astar', 'dijkstra', 'bfs'):
                    self.run_algorithm(name)
                elif name == 'all':
                    self.run_all_algorithms()
                elif name == 'maze':
                    self.grid.generate_maze_dfs()
                    self.stats = {}
                    self.status_msg = "Лабиринт сгенерирован"
                    self.status_color = 'success'
                elif name == 'reset':
                    self.grid.reset_path()
                    self.stats = {}
                    self.status_msg = "Путь сброшен"
                    self.status_color = 'text_dim'
                elif name == 'clear':
                    self.grid.clear_all()
                    self.stats = {}
                    self.status_msg = "Сетка очищена"
                    self.status_color = 'text_dim'
                break

        mx, my = pos
        for btn in self.buttons.values():
            btn.check_hover((mx, my))

    def run_algorithm(self, name):
        self.grid.reset_path()
        algo_fn = {'astar': astar, 'dijkstra': dijkstra, 'bfs': bfs}[name]
        path, visited_order, iterations, elapsed = algo_fn(
            self.grid, self.grid.start, self.grid.end
        )
        self.stats[name] = {
            'path_len': len(path),
            'visited': len(visited_order),
            'iterations': iterations,
            'time_ms': elapsed,
        }
        self._animate(name, visited_order, path)

    def run_all_algorithms(self):
        self.grid.reset_path()
        results = {}
        for name, fn in [('astar', astar), ('dijkstra', dijkstra), ('bfs', bfs)]:
            path, visited_order, iterations, elapsed = fn(
                self.grid, self.grid.start, self.grid.end
            )
            results[name] = (path, visited_order, iterations, elapsed)
            self.stats[name] = {
                'path_len': len(path),
                'visited': len(visited_order),
                'iterations': iterations,
                'time_ms': elapsed,
            }
        self._animate_all(results)

    def _animate(self, name, visited_order, path):
        """Плавная покадровая анимация (вызывается из renderer)"""
        config = self.config
        delay_ms = config.ANIMATION_DELAY

        for i, (r, c) in enumerate(visited_order):
            cell = self.grid.cells[r][c]
            if not cell.is_start and not cell.is_end:
                cell.visited_by.add(name)
                cell.frontier_of.add(name)
            pygame.event.pump()
            if i % 3 == 0:
                pygame.time.delay(delay_ms)

        for r, c in visited_order:
            self.grid.cells[r][c].frontier_of.discard(name)

        for r, c in path:
            cell = self.grid.cells[r][c]
            if not cell.is_start and not cell.is_end:
                cell.path_of.add(name)
            pygame.time.delay(delay_ms)
            pygame.event.pump()

        if path:
            self.status_msg = f"{config.ALGORITHM_NAMES[name]}: путь найден ({len(path)} шагов)"
            self.status_color = 'success'
        else:
            self.status_msg = f"{config.ALGORITHM_NAMES[name]}: путь не найден"
            self.status_color = 'error'

    def _animate_all(self, results):
        """Анимация всех алгоритмов одновременно"""
        config = self.config
        delay_ms = config.ANIMATION_DELAY

        max_len = max(len(vo) for _, (_, vo, _, _) in results.items()) if results else 0

        for i in range(max_len):
            for name, (path, visited_order, _, _) in results.items():
                if i < len(visited_order):
                    r, c = visited_order[i]
                    cell = self.grid.cells[r][c]
                    if not cell.is_start and not cell.is_end:
                        cell.visited_by.add(name)
                        cell.frontier_of.add(name)
            pygame.event.pump()
            if i % 3 == 0:
                pygame.time.delay(delay_ms)

        for name, (path, visited_order, _, _) in results.items():
            for r, c in visited_order:
                self.grid.cells[r][c].frontier_of.discard(name)

        max_path = max((len(p) for _, (p, _, _, _) in results.items()), default=0)
        for i in range(max_path):
            for name, (path, _, _, _) in results.items():
                if i < len(path):
                    r, c = path[i]
                    cell = self.grid.cells[r][c]
                    if not cell.is_start and not cell.is_end:
                        cell.path_of.add(name)
            pygame.time.delay(delay_ms)
            pygame.event.pump()

        found = [n for n, (p, _, _, _) in results.items() if p]
        if found:
            self.status_msg = "Все алгоритмы выполнены"
            self.status_color = 'success'
        else:
            self.status_msg = "Путь не найден"
            self.status_color = 'error'

    def draw(self, surface):
        c = self.config.COLORS
        ox = self.config.GRID_PIXEL_WIDTH
        W = self.config.PANEL_WIDTH
        H = self.config.WINDOW_HEIGHT

        # Фон панели
        pygame.draw.rect(surface, c['panel_bg'], (ox, 0, W, H))
        pygame.draw.line(surface, c['panel_border'], (ox, 0), (ox, H), 1)

        fn_title = self._font(15)
        fn_btn   = self._font(12)
        fn_stat  = self._font(11)
        fn_small = self._font(10)

        # Заголовок
        title = fn_title.render("MAZE PATHFINDER", True, c['accent'])
        surface.blit(title, (ox + 12, 14))
        sub = fn_small.render("Визуализатор алгоритмов", True, c['text_dim'])
        surface.blit(sub, (ox + 12, 34))

        pygame.draw.line(surface, c['separator'], (ox+8, 54), (ox+W-8, 54), 1)

        # Статус
        lbl = fn_small.render("СТАТУС", True, c['text_dim'])
        surface.blit(lbl, (ox + 12, 62))
        status_surf = fn_stat.render(self.status_msg, True, c[self.status_color])
        surface.blit(status_surf, (ox + 12, 76))

        mx, my = pygame.mouse.get_pos()

        # Кнопки
        for btn in self.buttons.values():
            btn.check_hover((mx, my))
            btn.draw(surface, fn_btn)

        # Статистика
        stat_y = 380
        pygame.draw.line(surface, c['separator'], (ox+8, stat_y-10), (ox+W-8, stat_y-10), 1)
        lbl2 = fn_small.render("СТАТИСТИКА", True, c['text_dim'])
        surface.blit(lbl2, (ox + 12, stat_y - 2))

        headers = ["Алго", "Шаги", "Посещ.", "Итер.", "мс"]
        col_xs = [ox+10, ox+50, ox+95, ox+150, ox+210]
        hy = stat_y + 16
        for hdr, hx in zip(headers, col_xs):
            hs = fn_small.render(hdr, True, c['text_dim'])
            surface.blit(hs, (hx, hy))

        row_y = hy + 16
        for name, color_key in [('astar','label_astar'),('dijkstra','label_dijkstra'),('bfs','label_bfs')]:
            row_color = c[color_key]
            algo_label = self.config.ALGORITHM_NAMES[name]
            st = self.stats.get(name)
            if st:
                vals = [
                    algo_label,
                    str(st['path_len']) if st['path_len'] > 0 else "—",
                    str(st['visited']),
                    str(st['iterations']),
                    f"{st['time_ms']:.2f}",
                ]
            else:
                vals = [algo_label, "—", "—", "—", "—"]
            for v, hx in zip(vals, col_xs):
                vs = fn_small.render(v, True, row_color if v != "—" else c['text_dim'])
                surface.blit(vs, (hx, row_y))
            row_y += 16

        # Легенда управления
        legend_y = row_y + 20
        pygame.draw.line(surface, c['separator'], (ox+8, legend_y-8), (ox+W-8, legend_y-8), 1)
        lbl3 = fn_small.render("УПРАВЛЕНИЕ", True, c['text_dim'])
        surface.blit(lbl3, (ox + 12, legend_y))
        hints = [
            ("ЛКМ drag", "Стена / стереть"),
            ("ПКМ", "Перем. старт/конец"),
            ("[1]/[2]/[3]", "Запустить алго"),
            ("[SPACE]", "Все алгоритмы"),
            ("[R]", "Сбросить путь"),
            ("[C]", "Очистить всё"),
        ]
        hy2 = legend_y + 16
        for key, desc in hints:
            ks = fn_small.render(key, True, c['accent'])
            ds = fn_small.render(desc, True, c['text_dim'])
            surface.blit(ks, (ox+12, hy2))
            surface.blit(ds, (ox+90, hy2))
            hy2 += 14

        # Легенда цветов
        color_y = hy2 + 12
        pygame.draw.line(surface, c['separator'], (ox+8, color_y-8), (ox+W-8, color_y-8), 1)
        lbl4 = fn_small.render("ЛЕГЕНДА", True, c['text_dim'])
        surface.blit(lbl4, (ox+12, color_y))
        color_y += 16
        legend_items = [
            ('astar_path',    'A* — путь'),
            ('dijkstra_path', 'Dijkstra — путь'),
            ('bfs_path',      'BFS — путь'),
            ('start',         'Старт'),
            ('end',           'Конец'),
            ('wall',          'Стена'),
        ]
        for ck, label in legend_items:
            color = c.get(ck, c['text'])
            pygame.draw.rect(surface, color, (ox+12, color_y+1, 12, 10), border_radius=2)
            ls = fn_small.render(label, True, c['text_dim'])
            surface.blit(ls, (ox+30, color_y))
            color_y += 14
