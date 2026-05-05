"""
Конфигурация приложения
"""


class Config:
    # Размеры сетки
    ROWS = 30
    COLS = 45
    CELL_SIZE = 22

    # Размеры окна
    PANEL_WIDTH = 280
    GRID_PIXEL_WIDTH = COLS * CELL_SIZE
    GRID_PIXEL_HEIGHT = ROWS * CELL_SIZE
    WINDOW_WIDTH = GRID_PIXEL_WIDTH + PANEL_WIDTH
    WINDOW_HEIGHT = GRID_PIXEL_HEIGHT

    FPS = 60

    # Скорость анимации (задержка в мс между шагами визуализации)
    ANIMATION_DELAY = 12  # мс

    # Цветовая схема
    COLORS = {
        # Фон и сетка
        'background':    (15,  17,  26),
        'grid_line':     (30,  35,  55),
        'panel_bg':      (18,  20,  32),
        'panel_border':  (40,  45,  70),

        # Клетки
        'empty':         (22,  26,  42),
        'wall':          (10,  12,  20),
        'start':         (50, 205, 130),
        'end':           (255, 80,  100),

        # Алгоритм A*
        'astar_visited': (30,  80, 160),
        'astar_path':    (80, 200, 255),
        'astar_frontier':(20, 120, 220),

        # Алгоритм Dijkstra
        'dijkstra_visited':(100, 40, 160),
        'dijkstra_path': (200, 130, 255),
        'dijkstra_frontier':(140, 60, 200),

        # BFS
        'bfs_visited':   (160, 100, 20),
        'bfs_path':      (255, 200, 80),
        'bfs_frontier':  (200, 140, 30),

        # UI
        'text':          (220, 225, 240),
        'text_dim':      (100, 110, 140),
        'accent':        (80,  200, 255),
        'success':       (50,  205, 130),
        'error':         (255, 80,  100),
        'btn_bg':        (30,  35,  60),
        'btn_hover':     (45,  52,  90),
        'btn_active':    (60,  70, 120),
        'btn_border':    (55,  65, 110),
        'separator':     (35,  40,  65),

        # Метки алгоритмов
        'label_astar':   (80,  200, 255),
        'label_dijkstra':(200, 130, 255),
        'label_bfs':     (255, 200, 80),
    }

    ALGORITHM_NAMES = {
        'astar':    'A*',
        'dijkstra': 'Dijkstra',
        'bfs':      'BFS',
    }
