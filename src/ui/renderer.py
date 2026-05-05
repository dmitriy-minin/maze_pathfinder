"""
Отрисовка сетки лабиринта
"""
import pygame


class Renderer:
    def __init__(self, screen, config):
        self.screen = screen
        self.config = config

    def draw(self, grid, panel):
        c = self.config.COLORS
        cs = self.config.CELL_SIZE
        screen = self.screen

        screen.fill(c['background'])

        # Клетки
        for row in grid.cells:
            for cell in row:
                x = cell.col * cs
                y = cell.row * cs
                rect = pygame.Rect(x, y, cs - 1, cs - 1)

                if cell.is_start:
                    color = c['start']
                elif cell.is_end:
                    color = c['end']
                elif cell.is_wall:
                    color = c['wall']
                elif cell.path_of:
                    # Смешать цвета путей
                    color = self._blend_colors(
                        [c[f'{a}_path'] for a in ('astar', 'dijkstra', 'bfs') if a in cell.path_of]
                    )
                elif cell.frontier_of:
                    color = self._blend_colors(
                        [c[f'{a}_frontier'] for a in ('astar', 'dijkstra', 'bfs') if a in cell.frontier_of]
                    )
                elif cell.visited_by:
                    color = self._blend_colors(
                        [c[f'{a}_visited'] for a in ('astar', 'dijkstra', 'bfs') if a in cell.visited_by]
                    )
                else:
                    color = c['empty']

                pygame.draw.rect(screen, color, rect, border_radius=2)

        # Линии сетки
        grid_color = c['grid_line']
        W = self.config.COLS * cs
        H = self.config.ROWS * cs
        for col in range(self.config.COLS + 1):
            pygame.draw.line(screen, grid_color, (col * cs, 0), (col * cs, H))
        for row in range(self.config.ROWS + 1):
            pygame.draw.line(screen, grid_color, (0, row * cs), (W, row * cs))

        # Панель
        panel.draw(screen)

    @staticmethod
    def _blend_colors(colors):
        if not colors:
            return (22, 26, 42)
        r = sum(c[0] for c in colors) // len(colors)
        g = sum(c[1] for c in colors) // len(colors)
        b = sum(c[2] for c in colors) // len(colors)
        return (r, g, b)
