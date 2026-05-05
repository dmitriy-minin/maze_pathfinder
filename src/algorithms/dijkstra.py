"""
Алгоритм Дейкстры
Все рёбра имеют вес 1 (равномерная сетка)
"""
import heapq
import time


def dijkstra(grid, start, end):
    """
    Поиск кратчайшего пути алгоритмом Дейкстры.

    Возвращает:
        path (list[tuple]): кратчайший путь или []
        visited_order (list[tuple]): порядок обхода клеток
        iterations (int): количество итераций главного цикла
        elapsed_ms (float): время выполнения в мс
    """
    t_start = time.perf_counter()

    heap = [(0, start)]
    dist = {start: 0}
    came_from = {}
    visited_order = []
    iterations = 0

    while heap:
        iterations += 1
        d, current = heapq.heappop(heap)

        if current == end:
            break

        if d > dist.get(current, float('inf')):
            continue

        visited_order.append(current)

        for neighbor in grid.get_neighbors(*current):
            new_dist = d + 1
            if new_dist < dist.get(neighbor, float('inf')):
                dist[neighbor] = new_dist
                came_from[neighbor] = current
                heapq.heappush(heap, (new_dist, neighbor))

    elapsed = (time.perf_counter() - t_start) * 1000

    # Восстановить путь
    path = []
    if end in came_from or start == end:
        cur = end
        while cur != start:
            path.append(cur)
            cur = came_from.get(cur)
            if cur is None:
                path = []
                break
        if path:
            path.append(start)
            path.reverse()

    return path, visited_order, iterations, elapsed
