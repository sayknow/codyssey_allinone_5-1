"""문자열 키를 직접 해싱하고 이중 연결 리스트로 충돌을 처리한다."""

from linked_list import LinkedList


class HashMap:
    """버킷 배열에는 인덱스 접근과 길이 확인만 사용한다."""

    def __init__(self, capacity=8):
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self._buckets = [None] * capacity
        self._size = 0

    def __len__(self):
        return self._size

    @property
    def capacity(self):
        return len(self._buckets)

    @property
    def load_factor(self):
        return self._size / self.capacity

    @staticmethod
    def _hash_key(key):
        """문자 순서를 반영하는 31진 누적값을 64비트로 제한한다."""
        if not isinstance(key, str):
            raise TypeError("key must be a string")
        result = 0
        for character in key:
            result = (result * 31 + ord(character)) & 0xFFFFFFFFFFFFFFFF
        return result

    def bucket_index(self, key):
        """현재 버킷 수로 나눈 나머지. 검증 기록에서도 같은 계산을 쓴다."""
        return self._hash_key(key) % self.capacity

    def _find_node(self, key, index):
        bucket = self._buckets[index]
        node = None if bucket is None else bucket.head
        while node is not None:
            if node.value[0] == key:
                return node
            node = node.next
        return None

    def set(self, key, value):
        """같은 키는 갱신한다. 신규 저장 뒤 로드 팩터가 0.75를 넘으면 확장한다."""
        if not isinstance(value, str):
            raise TypeError("value must be a string")
        index = self.bucket_index(key)
        node = self._find_node(key, index)
        if node is not None:
            node.value = (key, value)
            return
        if self._buckets[index] is None:
            self._buckets[index] = LinkedList()
        self._buckets[index].append((key, value))
        self._size += 1
        if self._size * 4 > self.capacity * 3:
            self._resize()

    def get(self, key, default=None):
        node = self._find_node(key, self.bucket_index(key))
        return default if node is None else node.value[1]

    def delete(self, key):
        index = self.bucket_index(key)
        node = self._find_node(key, index)
        if node is None:
            return False
        self._buckets[index].remove(node)
        self._size -= 1
        if len(self._buckets[index]) == 0:
            self._buckets[index] = None
        return True

    def exists(self, key):
        return self._find_node(key, self.bucket_index(key)) is not None

    def keys(self):
        """전체 버킷과 각 체인을 직접 순회한다. O(버킷 수 + 키 수)."""
        result = []
        for index in range(self.capacity):
            bucket = self._buckets[index]
            node = None if bucket is None else bucket.head
            while node is not None:
                result.append(node.value[0])
                node = node.next
        return result

    def _resize(self):
        """두 배의 배열에 모든 키의 인덱스를 다시 계산해 옮긴다."""
        old_buckets = self._buckets
        new_capacity = len(old_buckets) * 2
        new_buckets = [None] * new_capacity
        for index in range(len(old_buckets)):
            bucket = old_buckets[index]
            node = None if bucket is None else bucket.head
            while node is not None:
                key, value = node.value
                new_index = self._hash_key(key) % new_capacity
                if new_buckets[new_index] is None:
                    new_buckets[new_index] = LinkedList()
                # 기존 키들은 서로 다르므로 중복 탐색 없이 바로 연결한다.
                new_buckets[new_index].append((key, value))
                node = node.next
        self._buckets = new_buckets
