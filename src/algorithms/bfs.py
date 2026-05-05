"""
Алгоритм поиска в ширину (BFS — Breadth-First Search)
"""
from collections import deque
import time


def bfs(grid, start, end):
    """
    Поиск кратчайшего пути алгоритмом BFS.

    Возвращает:
        path (list[tuple]): кратчайший путь или []
        visited_order (list[tuple]): порядок обхода клеток
        iterations (int): количество итераций главного цикла
        elapsed_ms (float): время выполнения в мс
    """
    t_start = time.perf_counter()

    queue = deque([start])
    came_from = {start: None}
    visited_order = []
    iterations = 0

    while queue:
        iterations += 1
        current = queue.popleft()

        if current == end:
            break

        visited_order.append(current)

        for neighbor in grid.get_neighbors(*current):
            if neighbor not in came_from:
                came_from[neighbor] = current
                queue.append(neighbor)

    elapsed = (time.perf_counter() - t_start) * 1000

    # Восстановить путь
    path = []
    if end in came_from:
        cur = end
        while cur is not None:
            path.append(cur)
            cur = came_from[cur]
        path.reverse()

    return path, visited_order, iterations, elapsed
