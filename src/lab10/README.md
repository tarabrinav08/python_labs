# Лабораторная работа №10

**Стек, очередь, связный список и измерение времени**

## Цель работы

Реализовать стек, очередь и связный список и сравнить время работы операций на разных размерах данных.

Все команды выполняются из корневой папки `python_labs`.

---

В лекциях 11–12 я опиралась на порядок LIFO и FIFO и операции `deque`. В лекции 13 — на узлы со ссылкой `next` и возвращение новой головы при изменении начала списка. Замеры оформлены по лекции 8 и по примеру ЛР7.

## Задание А. Стек и очередь (`structures.py`)

Стек работает по правилу LIFO. Последний добавленный элемент снимается первым. `stack_push`, `stack_pop`, `stack_peek` и `stack_is_empty` работают с концом обычного списка. Добавление и снятие занимают амортизированное O(1), просмотр и проверка пустоты — O(1).

Очередь работает по правилу FIFO. `queue_enqueue` добавляет справа, `queue_dequeue` снимает слева, `queue_peek` смотрит первый элемент, а `queue_is_empty` проверяет пустоту. У `deque` эти операции занимают O(1). Для пустой структуры `peek` возвращает `None`, а снятие вызывает `IndexError`.

`is_balanced` за один проход кладёт открывающие скобки в стек и сверяет закрывающие с вершиной. Остальные символы пропускает. Время O(n), в худшем случае в стеке O(n) скобок.

```python
from collections import deque


def stack_push(st, item) -> None:
    """Кладёт item на вершину стека.

    Вершина находится в конце списка st, поэтому используем append(). Сам
    список меняется на месте. Добавление занимает O(1) амортизированно.
    """
    st.append(item)


def stack_pop(st):
    """Снимает верхний элемент и возвращает его.

    Использует pop() с конца списка, поэтому первым выходит последний
    добавленный элемент. Для пустого стека вызывает IndexError.
    """
    if not st:
        raise IndexError("Нельзя снять элемент: стек пуст")
    return st.pop()


def stack_peek(st):
    """Показывает верхний элемент стека.

    Возвращает st[-1], оставляя элемент в списке. Если стек пуст, возвращает
    None. Просмотр занимает O(1).
    """
    if not st:
        return None
    return st[-1]


def stack_is_empty(st) -> bool:
    """Проверяет, остались ли элементы в стеке.

    Пустой список считается ложным, поэтому not st даёт True для пустого
    стека. Проверка занимает O(1).
    """
    return not st


def queue_enqueue(q, item) -> None:
    """Ставит item в конец очереди.

    Добавляет элемент справа через append(). Очередь q меняется на месте, а
    добавление занимает O(1).
    """
    q.append(item)


def queue_dequeue(q):
    """Снимает первый элемент очереди и возвращает его.

    Берёт элемент слева через popleft(), поэтому первым выходит тот, кто
    пришёл раньше. Для пустой очереди вызывает IndexError.
    """
    if not q:
        raise IndexError("Нельзя взять элемент: очередь пуста")
    return q.popleft()


def queue_peek(q):
    """Показывает, кто стоит первым в очереди.

    Возвращает q[0] без удаления. Если очередь пуста, возвращает None.
    Просмотр первого элемента занимает O(1).
    """
    if not q:
        return None
    return q[0]


def queue_is_empty(q) -> bool:
    """Проверяет, есть ли элементы в очереди.

    Для пустого deque выражение not q даёт True, для непустого — False.
    Проверка занимает O(1).
    """
    return not q


def is_balanced(s: str) -> bool:
    """Проверяет, правильно ли расставлены скобки (), [] и {}.

    Открывающие скобки кладёт в стек. Для закрывающей снимает верхнюю
    скобку и проверяет, совпадает ли пара. Другие символы пропускает.

    Если пары нет или в конце стек не пуст, возвращает False.
    Например, "([])" даст True, а "([)]" — False. Время работы — O(n).
    """
    st = []
    pairs = {")": "(", "]": "[", "}": "{"}
    for char in s:
        if char in "([{":
            stack_push(st, char)
        elif char in pairs:
            # Закрывающая скобка должна совпасть с последней открытой
            if stack_is_empty(st):
                return False
            opening = stack_pop(st)
            if opening != pairs[char]:
                return False
    return stack_is_empty(st)


def rpn(expr: str) -> float:
    """Считает выражение в обратной польской записи.

    Числа кладёт в стек, а для операции берёт два верхних числа. Первое
    снятое число становится правым операндом. Например, "3 4 + 2 *" даёт
    14.0. Некорректное выражение вызывает ValueError, деление на ноль —
    ZeroDivisionError.
    """
    st = []
    for token in expr.split():
        if token not in ("+", "-", "*", "/"):
            try:
                stack_push(st, float(token))
            except ValueError as error:
                raise ValueError(f"Неизвестный элемент: {token}") from error
            continue

        if len(st) < 2:
            raise ValueError(f"Для {token} нужны два числа")
        # Верхний элемент был записан вторым, поэтому он правый операнд
        right = stack_pop(st)
        left = stack_pop(st)
        if token == "+":
            stack_push(st, left + right)
        elif token == "-":
            stack_push(st, left - right)
        elif token == "*":
            stack_push(st, left * right)
        else:
            stack_push(st, left / right)

    if len(st) != 1:
        raise ValueError("После вычисления должно остаться одно число")
    return stack_pop(st)


if __name__ == "__main__":
    st = []
    q = deque()
    for item in (1, 2, 3):
        stack_push(st, item)
        queue_enqueue(q, item)
    print("Вершина стека:", stack_peek(st))
    print("Сняли со стека:", stack_pop(st))
    print("Первый в очереди:", queue_peek(q))
    print("Взяли из очереди:", queue_dequeue(q))
    for sample in ("([]{})", "([)]", "((", ""):
        print(repr(sample), "->", is_balanced(sample))
    print("3 4 + 2 * ->", rpn("3 4 + 2 *"))
```

### Запуск

```bash
python3 -m src.lab10.structures
```

### Вывод в консоль

![Стек, очередь и проверка скобок](../../images/lab10/structures.png)

---

## Задание Б. Односвязный список (`linked_list.py`)

Узел `Node` хранит значение и ссылку `next`. Через `head` можно пройти до последнего узла, у которого `next` равен `None`.

| Функция | Что делает | Время |
| --- | --- | --- |
| `ll_from_list`, `ll_to_list` | Преобразуют обычный список в цепочку и обратно | O(n) |
| `ll_length`, `ll_repr` | Считают узлы и показывают цепочку | O(n) по числу узлов |
| `ll_prepend` | Создаёт новую голову | O(1) |
| `ll_append` | Ищет хвост и присоединяет узел | O(n) |
| `ll_insert` | Вставляет по индексу от 0 до длины включительно | O(n) в худшем случае |
| `ll_remove` | Удаляет первое совпадение, при отсутствии значения вызывает `ValueError` | O(n) |
| `ll_reverse` | Разворачивает ссылки на месте, используя три указателя | O(n) времени, O(1) дополнительной памяти |

Функции, которые меняют начало цепочки, возвращают голову. Например, `head = ll_prepend(head, 1)` добавляет элемент перед прежней головой, а `head = ll_reverse(head)` сохраняет ссылку на начало развёрнутого списка.

```python
class Node:
    def __init__(self, value, next=None):
        """Создаёт узел односвязного списка.

        В value хранится значение, в next — ссылка на следующий узел. Если
        next равен None, у узла нет продолжения.
        """
        self.value = value
        self.next = next


def ll_from_list(values) -> Node | None:
    """Создаёт связный список из обычного списка.

    Берёт значения с конца и каждый раз добавляет узел перед головой, чтобы
    сохранить исходный порядок. Для пустого списка возвращает None. Время
    работы — O(n).
    """
    head = None
    # Идём с конца, потому что каждый новый узел ставим перед головой
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head) -> list:
    """Собирает значения узлов в обычный список.

    Начинает с головы и идёт по next до None, добавляя value на каждом шаге.
    Если головы нет, возвращает пустой список. Время работы — O(n).
    """
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values


def ll_length(head) -> int:
    """Возвращает количество узлов в цепочке.

    Идёт от головы по next и прибавляет единицу за каждый узел. Для пустой
    цепочки возвращает 0. Время работы — O(n).
    """
    count = 0
    cur = head
    while cur is not None:
        count += 1
        cur = cur.next
    return count


def ll_prepend(head, value) -> Node:
    """Добавляет значение перед первым узлом.

    Создаёт узел, чей next указывает на прежнюю голову, и возвращает новый
    узел. Результат нужно сохранить в head. Вставка занимает O(1).
    """
    return Node(value, head)


def ll_append(head, value) -> Node:
    """Добавляет значение в конец цепочки.

    Доходит по next до хвоста и присоединяет новый узел, затем возвращает
    голову. При пустом списке новый узел сам становится головой. Время
    работы — O(n) в худшем случае.
    """
    if head is None:
        return Node(value)
    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = Node(value)
    return head


def ll_insert(head, idx: int, value) -> Node:
    """Добавляет узел в позицию idx, считая с нуля.

    При idx = 0 возвращает новую голову. Иначе находит предыдущий узел и
    вставляет после него. Индекс, равный длине, добавляет в конец. Индекс
    вне диапазона вызывает IndexError.
    """
    if idx < 0:
        raise IndexError("Индекс вставки вне списка")
    if idx == 0:
        return ll_prepend(head, value)

    # Ищем узел перед позицией вставки
    prev = head
    for _ in range(idx - 1):
        if prev is None:
            break
        prev = prev.next
    if prev is None:
        raise IndexError("Индекс вставки вне списка")
    prev.next = Node(value, prev.next)
    return head


def ll_remove(head, value) -> Node | None:
    """Удаляет первое вхождение value и возвращает голову.

    Если совпала голова, возвращает следующий узел. В остальных случаях
    меняет next предыдущего узла. Если значение не найдено, вызывает
    ValueError. В худшем случае проходит весь список.
    """
    prev = None
    cur = head
    while cur is not None:
        if cur.value == value:
            if prev is None:
                return cur.next
            prev.next = cur.next
            return head
        prev = cur
        cur = cur.next
    raise ValueError(f"Значение {value!r} не найдено")


def ll_reverse(head) -> Node | None:
    """Разворачивает список на месте и возвращает новую голову.

    Запоминает следующий узел, затем направляет next на предыдущий. После
    прохода прежний хвост становится головой. Время работы — O(n),
    дополнительная память — O(1).
    """
    prev = None
    cur = head
    while cur is not None:
        # Запоминаем следующий узел до изменения ссылки
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    # Последний обработанный узел становится головой
    return prev


def ll_repr(head) -> str:
    """Собирает строку со значениями узлов по порядку.

    Например, два узла со значениями 1 и 2 дадут "[1] -> [2] -> None". Для
    пустой цепочки результатом будет строка "None".
    """
    parts = []
    for value in ll_to_list(head):
        parts.append(f"[{value}]")
    parts.append("None")
    return " -> ".join(parts)


def ll_middle(head) -> Node | None:
    """Находит средний узел за один проход.

    Медленный указатель делает один шаг, быстрый — два. К концу прохода
    медленный стоит в середине. Для чётной длины берёт правый из двух
    центральных узлов. Для пустого списка возвращает None.
    """
    slow = head
    fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def ll_has_cycle(head) -> bool:
    """Проверяет, замыкается ли цепочка в цикл.

    Быстрый указатель идёт по два шага, медленный — по одному. Если они
    встретились в одном узле, возвращает True. Если быстрый дошёл до конца,
    возвращает False.
    """
    slow = head
    fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        # В цикле быстрый указатель догонит медленный
        if slow is fast:
            return True
    return False


class DoublyNode:
    def __init__(self, value, prev=None, next=None):
        """Создаёт узел двусвязного списка.

        Кроме значения хранит две ссылки. prev ведёт к предыдущему узлу,
        next — к следующему. Отсутствующий сосед обозначается None.
        """
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values) -> DoublyNode | None:
    """Строит двусвязный список в порядке исходных значений.

    Хранит ссылку на хвост, чтобы сразу присоединять очередной узел. Для
    каждой пары соседей выставляет next и prev. Возвращает голову или None
    для пустого списка.
    """
    head = None
    tail = None
    for value in values:
        node = DoublyNode(value, prev=tail)
        if tail is None:
            head = node
        else:
            tail.next = node
        tail = node
    return head


def dll_append(head, value) -> DoublyNode:
    """Добавляет узел в конец двусвязного списка.

    Находит хвост и соединяет его с новым узлом через next и prev.
    Возвращает голову. Если список пуст, возвращает созданный узел.
    """
    if head is None:
        return DoublyNode(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = DoublyNode(value, prev=tail)
    return head


def dll_repr(head) -> str:
    """Собирает строку с двусторонними стрелками между узлами.

    Идёт от головы по next. Например, два узла дадут "None <- [A] <-> [B] ->
    None". Для пустого списка возвращает строку "None".
    """
    if head is None:
        return "None"
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    return "None <- " + " <-> ".join(parts) + " -> None"


if __name__ == "__main__":
    head = ll_from_list([1, 2, 3])
    print("До разворота:", ll_repr(head))
    head = ll_reverse(head)
    print("После разворота:", ll_repr(head))
    head = ll_insert(head, 1, 4)
    head = ll_remove(head, 2)
    print("После вставки и удаления:", ll_repr(head))
    print("Средний узел:", ll_middle(head).value)
    print("Есть цикл:", ll_has_cycle(head))
    print("Двусвязный список:", dll_repr(dll_from_list(["A", "B", "C"])))
```

### Запуск

```bash
python3 -m src.lab10.linked_list
```

### Вывод в консоль

![Связный список до и после разворота](../../images/lab10/linked_list.png)

---

## Задание В. Бенчмарк (`bench.py`)

`timeit` измеряет серию из n операций. Подготовка данных перед удалением выполняется до замера. CSV записывается через `write_csv` из ЛР4.

```python
import timeit
from collections import deque

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n):
    """Сравнивает удаление n элементов из начала list и deque.

    Создаёт обе очереди до замера. timeit запускает pop(0) и popleft() по n
    раз. Возвращает два времени в секундах в порядке list, deque.
    """
    items = list(range(n))
    queue = deque(range(n))
    # Подготовка данных не входит во время удаления
    list_time = timeit.timeit(lambda: items.pop(0), number=n)
    deque_time = timeit.timeit(queue.popleft, number=n)
    return list_time, deque_time


def bench_prepend(n):
    """Сравнивает n вставок в начало list и связного списка.

    Оба списка начинают пустыми. timeit запускает каждую серию целиком один
    раз. Возвращает время обычного списка и связного списка в секундах.
    """
    def insert_into_list():
        """Выполняет серию вставок в начало обычного списка.

        На каждом шаге insert(0, value) сдвигает уже добавленные элементы
        вправо.
        """
        items = []
        for value in range(n):
            items.insert(0, value)

    def insert_into_linked_list():
        """Выполняет серию вставок в голову связного списка.

        После ll_prepend() сохраняет новую голову, чтобы следующий узел
        встал перед ней.
        """
        head = None
        for value in range(n):
            head = ll_prepend(head, value)

    return (
        timeit.timeit(insert_into_list, number=1),
        timeit.timeit(insert_into_linked_list, number=1),
    )


def main():
    """Запускает оба замера и выводит таблицу.

    Проверяет размеры 10 000 и 100 000. Считает отношение времени list ко
    времени другой структуры и записывает четыре строки через write_csv().
    """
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
```

### Запуск

```bash
python3 -m src.lab10.bench
```

### Вывод в консоль

![Таблица замеров](../../images/lab10/bench.png)

| Операция | n | list, с | deque или связный список, с | Во сколько раз |
| --- | ---: | ---: | ---: | ---: |
| queue | 10000 | 0.003746 | 0.000091 | 40.94 |
| prepend | 10000 | 0.004361 | 0.000781 | 5.58 |
| queue | 100000 | 0.595397 | 0.001260 | 472.58 |
| prepend | 100000 | 0.645963 | 0.010147 | 63.66 |

## Выводы

**Очередь.** `list.pop(0)` сдвигает оставшиеся элементы, поэтому серия из n удалений занимает O(n²). У `deque.popleft()` удаление слева занимает O(1), а вся серия — O(n).

**Вставка в начало.** `list.insert(0, x)` сдвигает элементы вправо на каждой вставке. `ll_prepend` создаёт узел и связывает его с прежней головой за O(1). С ростом n время всей серии вставок в связный список растёт линейно. При n = 100 000 в моём замере серия удалений через `deque` была быстрее примерно в 473 раза, а вставка в голову связного списка — примерно в 64 раза.

## Задания со звёздочкой

- `ll_middle` находит середину двумя указателями. При чётной длине возвращает правый из центральных узлов.
- `ll_has_cycle` использует указатели с шагом один и два. Если они встречаются, в цепочке есть цикл.
- `dll_from_list`, `dll_append`, `dll_repr` строят, дополняют и показывают двусвязный список.
- `rpn("3 4 + 2 *")` вычисляет выражение через стек и возвращает `14.0`.

[CSV с замерами](../../data/lab10/bench.csv)
