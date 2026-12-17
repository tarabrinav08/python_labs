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
