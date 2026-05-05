# Архитектура Maze Pathfinder

## Диаграмма компонентов

```
main.py
  ├── Grid          — модель данных сетки (клетки, стены, старт/конец)
  │     └── Cell   — отдельная клетка (состояния: wall, start, end, visited, path)
  ├── ControlPanel  — UI панель (кнопки, статистика, запуск алгоритмов)
  │     ├── astar()
  │     ├── dijkstra()
  │     └── bfs()
  ├── Renderer      — отрисовка сетки (цвет по состоянию клетки)
  └── Config        — все константы (размеры, цвета, FPS)
```

## Поток данных

1. **Пользователь** → pygame event → `main.py`
2. `main.py` → `Grid.toggle_wall()` / `Grid.set_start_end()`
3. `ControlPanel.run_algorithm(name)` → `astar/dijkstra/bfs(grid, start, end)`
4. Алгоритм возвращает `(path, visited_order, iterations, elapsed_ms)`
5. `ControlPanel._animate()` → обновляет `cell.visited_by`, `cell.path_of`
6. `Renderer.draw()` → читает состояния клеток → рисует на экране

## Паттерны

- **MVC-подобная архитектура**: Grid (Model), Renderer (View), ControlPanel (Controller)
- **Чистые функции алгоритмов**: не изменяют состояние Grid, возвращают данные
- **Анимация через мутацию модели**: алгоритм записывает в Cell, Renderer читает
