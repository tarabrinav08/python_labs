from collections import deque


def stack_push(st, item) -> None:
    """Кладёт элемент на вершину стека."""
    st.append(item)


def stack_pop(st):
    """Снимает последний добавленный элемент."""
    if not st:
        raise IndexError("Нельзя снять элемент: стек пуст")
    return st.pop()


def stack_peek(st):
    """Возвращает вершину стека или None для пустого стека."""
    if not st:
        return None
    return st[-1]


def stack_is_empty(st) -> bool:
    """Проверяет, пуст ли стек."""
    return not st


def queue_enqueue(q, item) -> None:
    """Добавляет элемент справа, в конец очереди."""
    q.append(item)


def queue_dequeue(q):
    """Снимает первый элемент очереди слева."""
    if not q:
        raise IndexError("Нельзя взять элемент: очередь пуста")
    return q.popleft()


def queue_peek(q):
    """Возвращает первый элемент очереди или None."""
    if not q:
        return None
    return q[0]


def queue_is_empty(q) -> bool:
    """Проверяет, пуста ли очередь."""
    return not q


def is_balanced(s: str) -> bool:
    """Проверяет пары скобок за один проход по строке."""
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
    """Вычисляет выражение в обратной польской записи."""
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
