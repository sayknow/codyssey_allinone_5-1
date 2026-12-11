"""동적 배열로 완전 이진 트리를 표현하는 최소 힙."""

from dynamic_array import DynamicArray


class MinHeap:
    """항목은 (우선순위, 값). 값끼리는 비교하지 않는다."""

    def __init__(self):
        self._data = DynamicArray()

    def __len__(self):
        return len(self._data)

    def push(self, priority, value):
        """끝에 붙인 뒤 부모보다 작으면 위로 올린다."""
        self._data.append((priority, value))
        index = len(self._data) - 1
        while index > 0:
            parent = (index - 1) // 2
            if self._data[parent][0] <= self._data[index][0]:
                break
            self._swap(parent, index)
            index = parent

    def peek(self):
        if len(self._data) == 0:
            raise IndexError("peek from empty heap")
        return self._data[0]

    def pop(self):
        """마지막 항목으로 루트를 채운 뒤 더 작은 자식 방향으로 내린다."""
        minimum = self.peek()
        last = self._data.pop()
        if len(self._data) == 0:
            return minimum
        self._data[0] = last
        index = 0
        while True:
            left = index * 2 + 1
            if left >= len(self._data):
                break
            right = left + 1
            smaller = left
            if right < len(self._data) and self._data[right][0] < self._data[left][0]:
                smaller = right
            if self._data[index][0] <= self._data[smaller][0]:
                break
            self._swap(index, smaller)
            index = smaller
        return minimum

    def _swap(self, first, second):
        self._data[first], self._data[second] = self._data[second], self._data[first]
