"""
Конфигурация приложения — поддерживает динамический пересчёт при изменении размера окна
"""

class Config:
    ROWS = 30
    COLS = 45
    BASE_PANEL_WIDTH = 300
    FPS = 60
    ANIMATION_DELAY = 12

    def __init__(self, screen_w=1280, screen_h=660):
        self.CELL_SIZE = 22
        self.PANEL_WIDTH = self.BASE_PANEL_WIDTH
        self.update(screen_w, screen_h)

    def update(self, screen_w, screen_h):
        cell_by_w = (screen_w - self.BASE_PANEL_WIDTH) // self.COLS
        cell_by_h = screen_h // self.ROWS
        self.CELL_SIZE = max(8, min(cell_by_w, cell_by_h))
        self.PANEL_WIDTH = screen_w - self.COLS * self.CELL_SIZE
        self.GRID_PIXEL_WIDTH  = self.COLS * self.CELL_SIZE
        self.GRID_PIXEL_HEIGHT = self.ROWS * self.CELL_SIZE
        self.WINDOW_WIDTH  = screen_w
        self.WINDOW_HEIGHT = screen_h

        scale = self.CELL_SIZE / 22.0
        self.FONT_TITLE = max(12, int(16 * scale))
        self.FONT_BTN   = max(10, int(14 * scale))
        self.FONT_STAT  = max(9,  int(12 * scale))
        self.FONT_SMALL = max(8,  int(11 * scale))
        self.BTN_H      = max(26, int(36 * scale))
        self.BTN_GAP    = max(5,  int(8  * scale))

    COLORS = {
        'background':       (15,  17,  26),
        'grid_line':        (30,  35,  55),
        'panel_bg':         (18,  20,  32),
        'panel_border':     (40,  45,  70),
        'empty':            (22,  26,  42),
        'wall':             (10,  12,  20),
        'start':            (50,  205, 130),
        'end':              (255, 80,  100),
        'astar_visited':    (30,  80,  160),
        'astar_path':       (80,  200, 255),
        'astar_frontier':   (20,  120, 220),
        'dijkstra_visited': (100, 40,  160),
        'dijkstra_path':    (200, 130, 255),
        'dijkstra_frontier':(140, 60,  200),
        'bfs_visited':      (160, 100, 20),
        'bfs_path':         (255, 200, 80),
        'bfs_frontier':     (200, 140, 30),
        'text':             (220, 225, 240),
        'text_dim':         (100, 110, 140),
        'accent':           (80,  200, 255),
        'success':          (50,  205, 130),
        'error':            (255, 80,  100),
        'btn_bg':           (30,  35,  60),
        'btn_hover':        (45,  52,  90),
        'btn_active':       (60,  70,  120),
        'btn_border':       (55,  65,  110),
        'separator':        (35,  40,  65),
        'label_astar':      (80,  200, 255),
        'label_dijkstra':   (200, 130, 255),
        'label_bfs':        (255, 200, 80),
    }

    ALGORITHM_NAMES = {
        'astar':    'A*',
        'dijkstra': 'Dijkstra',
        'bfs':      'BFS',
    }
