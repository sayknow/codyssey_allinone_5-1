"""직접 만든 이중 연결 리스트를 재사용하는 덱."""

from linked_list import LinkedList


class Deque:
    """양쪽 끝 추가·제거·확인은 O(1). 중간 인덱스 접근은 제공하지 않는다."""

    def __init__(self):
        self._items = LinkedList()

    def __len__(self):
        return len(self._items)

    def append(self, value):
        self._items.append(value)

    def appendleft(self, value):
        self._items.appendleft(value)

    def pop(self):
        return self._items.pop()

    def popleft(self):
        return self._items.popleft()

    def peekleft(self):
        if self._items.head is None:
            raise IndexError("peek from empty deque")
        return self._items.head.value

    def peekright(self):
        if self._items.tail is None:
            raise IndexError("peek from empty deque")
        return self._items.tail.value

    def __iter__(self):
        return iter(self._items)
