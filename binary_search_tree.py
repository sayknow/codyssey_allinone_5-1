"""균형 조정을 하지 않는 이진 탐색 트리."""

from binary_tree import BinaryTree, TreeNode


class BinarySearchTree(BinaryTree):
    """왼쪽 < 현재 값 < 오른쪽. 중복 삽입은 무시한다."""

    def __init__(self):
        super().__init__()
        self._size = 0

    def __len__(self):
        return self._size

    def insert(self, value):
        if self.root is None:
            self.root = TreeNode(value)
            self._size = 1
            return True
        node = self.root
        while True:
            if value == node.value:
                return False
            if value < node.value:
                if node.left is None:
                    node.left = TreeNode(value)
                    break
                node = node.left
            else:
                if node.right is None:
                    node.right = TreeNode(value)
                    break
                node = node.right
        self._size += 1
        return True

    def contains(self, value):
        node = self.root
        while node is not None:
            if value == node.value:
                return True
            node = node.left if value < node.value else node.right
        return False

    def delete(self, value):
        """자식 수에 따라 연결을 바꾸고, 두 자식이면 중위 후계자로 대체한다."""
        parent = None
        node = self.root
        while node is not None and node.value != value:
            parent = node
            node = node.left if value < node.value else node.right
        if node is None:
            return False
        if node.left is not None and node.right is not None:
            successor_parent = node
            successor = node.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            node.value = successor.value
            parent = successor_parent
            node = successor
        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child
        self._size -= 1
        return True
