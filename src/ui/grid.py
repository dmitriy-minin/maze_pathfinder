"""
Сетка лабиринта
"""
from src.ui.cell import Cell


class Grid:
    def __init__(self, config):
        self.config = config
        self.rows = config.ROWS
        self.cols = config.COLS
        self.cells = [[Cell(r, c) for c in range(config.COLS)] for r in range(config.ROWS)]

        # Стартовая и конечная точки по умолчанию
        self._start = (self.rows // 2, 3)
        self._end = (self.rows // 2, self.cols - 4)
        self.cells[self._start[0]][self._start[1]].is_start = True
        self.cells[self._end[0]][self._end[1]].is_end = True

        self._start_end_phase = 0  # 0=ставим старт, 1=ставим конец

    @property
    def start(self):
        return self._start

    @property
    def end(self):
        return self._end

    def toggle_wall(self, row, col):
        cell = self.cells[row][col]
        if cell.is_start or cell.is_end:
            return
        cell.is_wall = not cell.is_wall
        self.reset_path()

    def set_start_end(self, row, col):
        """ПКМ — цикл: переместить старт → переместить конец"""
        cell = self.cells[row][col]
        if cell.is_wall:
            return
        if self._start_end_phase == 0:
            # Убрать старый старт
            old = self._start
            self.cells[old[0]][old[1]].is_start = False
            self._start = (row, col)
            cell.is_start = True
            cell.is_end = False
            self._start_end_phase = 1
        else:
            old = self._end
            self.cells[old[0]][old[1]].is_end = False
            self._end = (row, col)
            cell.is_end = True
            cell.is_start = False
            self._start_end_phase = 0
        self.reset_path()

    def reset_path(self):
        for row in self.cells:
            for cell in row:
                cell.reset_path()

    def clear_all(self):
        for row in self.cells:
            for cell in row:
                cell.reset_all()
        # Восстановить старт/конец
        self.cells[self._start[0]][self._start[1]].is_start = True
        self.cells[self._end[0]][self._end[1]].is_end = True

    def get_neighbors(self, row, col):
        neighbors = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if not self.cells[nr][nc].is_wall:
                    neighbors.append((nr, nc))
        return neighbors

    def generate_maze_dfs(self):
        """Генерация лабиринта алгоритмом DFS (Recursive Backtracker)"""
        import random
        self.clear_all()
        # Заполнить всё стенами
        for row in self.cells:
            for cell in row:
                cell.is_wall = True

        visited = set()
        stack = [self._start]
        visited.add(self._start)
        self.cells[self._start[0]][self._start[1]].is_wall = False

        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]

        while stack:
            r, c = stack[-1]
            shuffled = directions[:]
            random.shuffle(shuffled)
            found = False
            for dr, dc in shuffled:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols and (nr, nc) not in visited:
                    # Пробить стену между текущей и соседней
                    self.cells[r + dr // 2][c + dc // 2].is_wall = False
                    self.cells[nr][nc].is_wall = False
                    visited.add((nr, nc))
                    stack.append((nr, nc))
                    found = True
                    break
            if not found:
                stack.pop()

        # Убедиться что старт/конец проходимы
        self.cells[self._start[0]][self._start[1]].is_wall = False
        self.cells[self._start[0]][self._start[1]].is_start = True
        self.cells[self._end[0]][self._end[1]].is_wall = False
        self.cells[self._end[0]][self._end[1]].is_end = True
        self.reset_path()
