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
