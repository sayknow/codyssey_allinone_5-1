"""고정 길이 저장 배열을 직접 두 배로 복사하는 동적 배열."""


class DynamicArray:
    """길이와 용량을 구분한다. 사용 중인 끝 위치에만 추가·제거한다."""

    def __init__(self, capacity=4):
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self._storage = [None] * capacity
        self._size = 0

    def __len__(self):
        return self._size

    @property
    def capacity(self):
        return len(self._storage)

    def _checked_index(self, index):
        if not isinstance(index, int):
            raise TypeError("index must be an integer")
        if index < 0:
            index += self._size
        if index < 0 or index >= self._size:
            raise IndexError("array index out of range")
        return index

    def __getitem__(self, index):
        return self._storage[self._checked_index(index)]

    def __setitem__(self, index, value):
        self._storage[self._checked_index(index)] = value

    def append(self, value):
        """가득 차면 새 배열을 만들고 사용 중인 원소를 직접 복사한다."""
        if self._size == self.capacity:
            expanded = [None] * (self.capacity * 2)
            for index in range(self._size):
                expanded[index] = self._storage[index]
            self._storage = expanded
        self._storage[self._size] = value
        self._size += 1

    def pop(self):
        if self._size == 0:
            raise IndexError("pop from empty dynamic array")
        self._size -= 1
        value = self._storage[self._size]
        self._storage[self._size] = None
        return value

    def __iter__(self):
        for index in range(self._size):
            yield self._storage[index]
