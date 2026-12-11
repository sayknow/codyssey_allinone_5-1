"""이진 트리와 네 가지 순회. 재귀 대신 직접 만든 덱을 사용한다."""

from linked_deque import Deque


class TreeNode:
    """각 노드는 값과 최대 두 개의 자식 참조를 가진다."""

    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


class BinaryTree:
    def __init__(self, root=None):
        self.root = root

    def preorder(self):
        """루트 → 왼쪽 → 오른쪽."""
        result = []
        stack = Deque()
        if self.root is not None:
            stack.append(self.root)
        while len(stack):
            node = stack.pop()
            result.append(node.value)
            if node.right is not None:
                stack.append(node.right)
            if node.left is not None:
                stack.append(node.left)
        return result

    def inorder(self):
        """왼쪽 → 루트 → 오른쪽."""
        result = []
        stack = Deque()
        node = self.root
        while node is not None or len(stack):
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            result.append(node.value)
            node = node.right
        return result

    def postorder(self):
        """왼쪽 → 오른쪽 → 루트. 다시 방문할 노드는 표시해 둔다."""
        result = []
        stack = Deque()
        if self.root is not None:
            stack.append((self.root, False))
        while len(stack):
            node, visited = stack.pop()
            if visited:
                result.append(node.value)
            else:
                stack.append((node, True))
                if node.right is not None:
                    stack.append((node.right, False))
                if node.left is not None:
                    stack.append((node.left, False))
        return result

    def levelorder(self):
        """같은 깊이의 노드를 왼쪽부터 방문한다."""
        result = []
        queue = Deque()
        if self.root is not None:
            queue.append(self.root)
        while len(queue):
            node = queue.popleft()
            result.append(node.value)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        return result

    def structure(self):
        """전위 순서로 (값, 왼쪽 자식 값, 오른쪽 자식 값)을 반환한다."""
        rows = []
        stack = Deque()
        if self.root is not None:
            stack.append(self.root)
        while len(stack):
            node = stack.pop()
            left = None if node.left is None else node.left.value
            right = None if node.right is None else node.right.value
            rows.append((node.value, left, right))
            if node.right is not None:
                stack.append(node.right)
            if node.left is not None:
                stack.append(node.left)
        return rows
