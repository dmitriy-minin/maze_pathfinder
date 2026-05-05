"""
Maze Pathfinder - Визуализатор алгоритмов поиска кратчайшего пути
Курсовая работа: Исследование алгоритмов поиска кратчайшего пути в динамически изменяющихся лабиринтах
"""

import pygame
import sys
from src.ui.grid import Grid
from src.ui.panel import ControlPanel
from src.ui.renderer import Renderer
from src.utils.config import Config


def main():
    pygame.init()
    pygame.display.set_caption("Maze Pathfinder — A*, Dijkstra, BFS")

    config = Config()
    screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    grid = Grid(config)
    panel = ControlPanel(config, grid)
    renderer = Renderer(screen, config)

    running = True
    dragging = False
    drag_mode = None  # 'wall' or 'erase'

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if mx < config.GRID_PIXEL_WIDTH:
                    col = mx // config.CELL_SIZE
                    row = my // config.CELL_SIZE
                    if 0 <= row < config.ROWS and 0 <= col < config.COLS:
                        cell = grid.cells[row][col]
                        if event.button == 1:
                            if cell.is_start or cell.is_end:
                                pass
                            elif cell.is_wall:
                                drag_mode = 'erase'
                                grid.toggle_wall(row, col)
                            else:
                                drag_mode = 'wall'
                                grid.toggle_wall(row, col)
                            dragging = True
                        elif event.button == 3:
                            grid.set_start_end(row, col)
                else:
                    panel.handle_click(event.pos)

            elif event.type == pygame.MOUSEBUTTONUP:
                dragging = False
                drag_mode = None

            elif event.type == pygame.MOUSEMOTION:
                if dragging and drag_mode:
                    mx, my = event.pos
                    if mx < config.GRID_PIXEL_WIDTH:
                        col = mx // config.CELL_SIZE
                        row = my // config.CELL_SIZE
                        if 0 <= row < config.ROWS and 0 <= col < config.COLS:
                            cell = grid.cells[row][col]
                            if not cell.is_start and not cell.is_end:
                                if drag_mode == 'wall' and not cell.is_wall:
                                    grid.toggle_wall(row, col)
                                elif drag_mode == 'erase' and cell.is_wall:
                                    grid.toggle_wall(row, col)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    grid.reset_path()
                elif event.key == pygame.K_c:
                    grid.clear_all()
                elif event.key == pygame.K_1:
                    panel.run_algorithm('astar')
                elif event.key == pygame.K_2:
                    panel.run_algorithm('dijkstra')
                elif event.key == pygame.K_3:
                    panel.run_algorithm('bfs')
                elif event.key == pygame.K_SPACE:
                    panel.run_all_algorithms()

        renderer.draw(grid, panel)
        pygame.display.flip()
        clock.tick(config.FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
