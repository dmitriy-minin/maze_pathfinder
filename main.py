"""
Maze Pathfinder — визуализатор алгоритмов поиска кратчайшего пути
F11  — полный экран
ESC  — выход из полного экрана
Анимация пошаговая: каждый кадр panel.tick() делает N шагов без блокировки.
"""

import pygame
import sys
from src.ui.grid import Grid
from src.ui.panel import ControlPanel
from src.ui.renderer import Renderer
from src.utils.config import Config


def main():
    pygame.init()
    pygame.display.set_caption("Maze Pathfinder — A*, Dijkstra, BFS  |  F11 — полный экран")

    config     = Config(1280, 660)
    fullscreen = False
    screen     = pygame.display.set_mode(
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT), pygame.RESIZABLE
    )

    clock    = pygame.time.Clock()
    grid     = Grid(config)
    panel    = ControlPanel(config, grid)
    renderer = Renderer(screen, config)

    dragging  = False
    drag_mode = None

    while True:
        # ── Шаг анимации (каждый кадр, не блокирует) ──────────────────────
        panel.tick()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Resize
            elif event.type == pygame.VIDEORESIZE:
                if not fullscreen:
                    screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                    config.update(event.w, event.h)
                    renderer.screen = screen

            # Мышь — нажатие
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if mx < config.GRID_PIXEL_WIDTH:
                    # Клик по сетке — только если не анимируется
                    if not panel.animating:
                        col = mx // config.CELL_SIZE
                        row = my // config.CELL_SIZE
                        if 0 <= row < config.ROWS and 0 <= col < config.COLS:
                            cell = grid.cells[row][col]
                            if event.button == 1:
                                if not cell.is_start and not cell.is_end:
                                    drag_mode = 'erase' if cell.is_wall else 'wall'
                                    grid.toggle_wall(row, col)
                                dragging = True
                            elif event.button == 3:
                                grid.set_start_end(row, col)
                else:
                    panel.handle_click(event.pos)

            # Мышь — отпускание
            elif event.type == pygame.MOUSEBUTTONUP:
                dragging  = False
                drag_mode = None

            # Мышь — движение
            elif event.type == pygame.MOUSEMOTION:
                if dragging and drag_mode and not panel.animating:
                    mx, my = event.pos
                    if mx < config.GRID_PIXEL_WIDTH:
                        col = mx // config.CELL_SIZE
                        row = my // config.CELL_SIZE
                        if 0 <= row < config.ROWS and 0 <= col < config.COLS:
                            cell = grid.cells[row][col]
                            if not cell.is_start and not cell.is_end:
                                if drag_mode == 'wall'  and not cell.is_wall:
                                    grid.toggle_wall(row, col)
                                elif drag_mode == 'erase' and cell.is_wall:
                                    grid.toggle_wall(row, col)

            # Клавиатура
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        info   = pygame.display.Info()
                        screen = pygame.display.set_mode(
                            (info.current_w, info.current_h), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((1280, 660), pygame.RESIZABLE)
                    config.update(screen.get_width(), screen.get_height())
                    renderer.screen = screen

                elif event.key == pygame.K_ESCAPE and fullscreen:
                    fullscreen = False
                    screen = pygame.display.set_mode((1280, 660), pygame.RESIZABLE)
                    config.update(screen.get_width(), screen.get_height())
                    renderer.screen = screen

                else:
                    panel.handle_key(event.key)

        renderer.draw(grid, panel)
        pygame.display.flip()
        clock.tick(config.FPS)


if __name__ == "__main__":
    main()
