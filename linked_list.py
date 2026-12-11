"""노드의 양쪽 연결을 직접 관리하는 이중 연결 리스트."""


class Node:
    """값, 앞뒤 노드, 소속 리스트를 보관한다."""

    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None
        self._owner = None


class LinkedList:
    """노드를 알고 있으면 삽입·제거·맨 앞으로 이동이 O(1)이다."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def _link_front(self, node):
        node.prev = None
        node.next = self.head
        node._owner = self
        if self.head is None:
            self.tail = node
        else:
            self.head.prev = node
        self.head = node
        self._size += 1

    def appendleft(self, value):
        """앞에 삽입하고, 나중에 O(1)로 조작할 수 있는 노드를 반환한다."""
        node = Node(value)
        self._link_front(node)
        return node

    def append(self, value):
        """뒤에 삽입하고 새 노드를 반환한다."""
        node = Node(value)
        node.prev = self.tail
        node._owner = self
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._size += 1
        return node

    def remove(self, node):
        """인접한 연결만 고친다. 다른 리스트나 이미 지운 노드는 거부한다."""
        if node._owner is not self:
            raise ValueError("node does not belong to this list")
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = None
        node.next = None
        node._owner = None
        self._size -= 1
        return node.value

    def popleft(self):
        if self.head is None:
            raise IndexError("pop from empty linked list")
        return self.remove(self.head)

    def pop(self):
        if self.tail is None:
            raise IndexError("pop from empty linked list")
        return self.remove(self.tail)

    def move_to_front(self, node):
        """같은 노드를 떼어 앞에 붙이며 전체 길이는 유지한다."""
        if node._owner is not self:
            raise ValueError("node does not belong to this list")
        if node is not self.head:
            self.remove(node)
            self._link_front(node)

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def iter_reverse(self):
        node = self.tail
        while node is not None:
            yield node.value
            node = node.prev
