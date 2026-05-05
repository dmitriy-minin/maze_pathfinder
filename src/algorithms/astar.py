"""
Алгоритм A* (A-star)
Эвристика: манхэттенское расстояние
"""
import heapq
import time


def heuristic(a, b):
    """Манхэттенское расстояние"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid, start, end):
    """
    Поиск кратчайшего пути алгоритмом A*.

    Возвращает:
        path (list[tuple]): кратчайший путь или []
        visited_order (list[tuple]): порядок обхода клеток
        iterations (int): количество итераций главного цикла
        elapsed_ms (float): время выполнения в мс
    """
    t_start = time.perf_counter()

    open_heap = []
    heapq.heappush(open_heap, (0 + heuristic(start, end), 0, start))

    came_from = {}
    g_score = {start: 0}
    open_set = {start}
    visited_order = []
    iterations = 0

    while open_heap:
        iterations += 1
        _, g, current = heapq.heappop(open_heap)
        open_set.discard(current)

        if current == end:
            break

        if g > g_score.get(current, float('inf')):
            continue

        visited_order.append(current)

        for neighbor in grid.get_neighbors(*current):
            tentative_g = g + 1
            if tentative_g < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f = tentative_g + heuristic(neighbor, end)
                heapq.heappush(open_heap, (f, tentative_g, neighbor))
                open_set.add(neighbor)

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
