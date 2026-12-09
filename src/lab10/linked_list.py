class Node:
    def __init__(self, value, next=None):
        """Хранит значение и ссылку на следующий узел."""
        self.value = value
        self.next = next


def ll_from_list(values) -> Node | None:
    """Строит цепочку с конца, чтобы сохранить порядок значений."""
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head) -> list:
    """Собирает значения от головы до хвоста."""
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values


def ll_length(head) -> int:
    """Считает узлы за один проход."""
    count = 0
    cur = head
    while cur is not None:
        count += 1
        cur = cur.next
    return count


def ll_prepend(head, value) -> Node:
    """Добавляет узел перед текущей головой за O(1)."""
    return Node(value, head)


def ll_append(head, value) -> Node:
    """Добавляет узел в конец и возвращает голову."""
    if head is None:
        return Node(value)
    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = Node(value)
    return head


def ll_insert(head, idx: int, value) -> Node:
    """Вставляет узел по индексу от 0 до длины включительно."""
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
    """Удаляет первое совпадение. Без совпадений выдаёт ValueError."""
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
    """Разворачивает ссылки на месте и возвращает новую голову."""
    prev = None
    cur = head
    while cur is not None:
        # Запоминаем следующий узел до изменения ссылки
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head) -> str:
    """Показывает цепочку узлов до None."""
    parts = []
    for value in ll_to_list(head):
        parts.append(f"[{value}]")
    parts.append("None")
    return " -> ".join(parts)


def ll_middle(head) -> Node | None:
    """Возвращает середину, при чётной длине берёт правый из двух узлов."""
    slow = head
    fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def ll_has_cycle(head) -> bool:
    """Ищет цикл методом Флойда."""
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
        """Хранит значение и ссылки на обоих соседей."""
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values) -> DoublyNode | None:
    """Строит двусвязную цепочку, запоминая её хвост."""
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
    """Добавляет узел в конец и заполняет обе ссылки между соседями."""
    if head is None:
        return DoublyNode(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = DoublyNode(value, prev=tail)
    return head


def dll_repr(head) -> str:
    """Возвращает текстовое представление двусвязной цепочки."""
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
