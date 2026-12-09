import timeit
from collections import deque

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n):
    """Измеряет удаление всех элементов из начала двух очередей."""
    items = list(range(n))
    queue = deque(range(n))
    # Подготовка данных не входит во время удаления
    list_time = timeit.timeit(lambda: items.pop(0), number=n)
    deque_time = timeit.timeit(queue.popleft, number=n)
    return list_time, deque_time


def bench_prepend(n):
    """Измеряет n вставок в начало пустого списка каждого вида."""
    def insert_into_list():
        items = []
        for value in range(n):
            items.insert(0, value)

    def insert_into_linked_list():
        head = None
        for value in range(n):
            head = ll_prepend(head, value)

    return (
        timeit.timeit(insert_into_list, number=1),
        timeit.timeit(insert_into_linked_list, number=1),
    )


def main():
    """Выводит замеры и сохраняет их в CSV."""
    rows = []
    print(f"{'operation':<12} {'n':>7} {'list, s':>12} {'deque/ll, s':>12} {'ratio':>9}")
    for n in (10_000, 100_000):
        for operation, bench in (("queue", bench_queue), ("prepend", bench_prepend)):
            list_time, other_time = bench(n)
            list_seconds = f"{list_time:.6f}"
            other_seconds = f"{other_time:.6f}"
            ratio = f"{list_time / other_time:.2f}"

            # Как в ЛР7, выводим замер и сохраняем те же значения для CSV
            print(f"{operation:<12} {n:>7} {list_seconds:>12} {other_seconds:>12} {ratio:>9}")
            rows.append((operation, n, list_seconds, other_seconds, ratio))

    # write_csv из ЛР4 сам создаёт папку для файла
    path = "data/lab10/bench.csv"
    write_csv(rows, path, header=("operation", "n", "list_s", "deque_or_ll_s", "ratio"))
    print(f"Таблица сохранена в {path}")


if __name__ == "__main__":
    main()
