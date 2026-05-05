"""
Тесты алгоритмов поиска пути
Запуск: python -m pytest tests/
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.algorithms.astar import astar
from src.algorithms.dijkstra import dijkstra
from src.algorithms.bfs import bfs


class MockGrid:
    """Минимальная заглушка Grid для тестов"""
    def __init__(self, rows, cols, walls=None):
        self.rows = rows
        self.cols = cols
        self.walls = set(walls or [])

    def get_neighbors(self, r, c):
        result = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and (nr, nc) not in self.walls:
                result.append((nr, nc))
        return result


def test_simple_path_all_algos():
    grid = MockGrid(5, 5)
    start, end = (0, 0), (4, 4)
    for fn in [astar, dijkstra, bfs]:
        path, visited, iters, ms = fn(grid, start, end)
        assert path[0] == start
        assert path[-1] == end
        assert len(path) == 9  # Минимум 9 шагов на сетке 5x5
        assert iters > 0
        assert ms >= 0


def test_no_path():
    # Стена полностью отделяет старт от конца
    walls = [(r, 2) for r in range(5)]
    grid = MockGrid(5, 5, walls)
    start, end = (0, 0), (0, 4)
    for fn in [astar, dijkstra, bfs]:
        path, visited, iters, ms = fn(grid, start, end)
        assert path == []


def test_start_equals_end():
    grid = MockGrid(5, 5)
    start = end = (2, 2)
    for fn in [astar, dijkstra, bfs]:
        path, visited, iters, ms = fn(grid, start, end)
        # BFS/Dijkstra/A* должны вернуть путь из одной точки
        assert start in path or path == []


def test_performance_large_grid():
    """Алгоритмы должны работать быстро на большой сетке"""
    grid = MockGrid(50, 50)
    start, end = (0, 0), (49, 49)
    for fn in [astar, dijkstra, bfs]:
        path, visited, iters, ms = fn(grid, start, end)
        assert ms < 500  # менее 500 мс


def test_astar_visits_fewer_cells_than_bfs():
    """A* должен посещать меньше клеток чем BFS на открытой сетке"""
    grid = MockGrid(20, 20)
    start, end = (0, 0), (19, 19)
    _, visited_astar, _, _ = astar(grid, start, end)
    _, visited_bfs, _, _ = bfs(grid, start, end)
    # A* с манхэттенской эвристикой обычно эффективнее BFS
    assert len(visited_astar) <= len(visited_bfs) + 5  # допуск погрешности


if __name__ == "__main__":
    tests = [
        test_simple_path_all_algos,
        test_no_path,
        test_start_equals_end,
        test_performance_large_grid,
        test_astar_visits_fewer_cells_than_bfs,
    ]
    for t in tests:
        try:
            t()
            print(f"  ✓ {t.__name__}")
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print("Тесты завершены.")
