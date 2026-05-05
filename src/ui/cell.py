"""
Модель клетки лабиринта
"""
from dataclasses import dataclass, field


@dataclass
class Cell:
    row: int
    col: int
    is_wall: bool = False
    is_start: bool = False
    is_end: bool = False

    # Состояния визуализации (по алгоритму)
    visited_by: set = field(default_factory=set)   # {'astar', 'dijkstra', 'bfs'}
    path_of: set = field(default_factory=set)       # {'astar', 'dijkstra', 'bfs'}
    frontier_of: set = field(default_factory=set)   # {'astar', 'dijkstra', 'bfs'}

    def reset_path(self):
        self.visited_by.clear()
        self.path_of.clear()
        self.frontier_of.clear()

    def reset_all(self):
        self.is_wall = False
        self.is_start = False
        self.is_end = False
        self.reset_path()
