"""제출 기록 재현: python demos.py linked-list (또는 collision, resize, heap, bonus, cli)."""

import sys
from unittest.mock import patch

from binary_search_tree import BinarySearchTree
from binary_tree import BinaryTree, TreeNode
from dynamic_array import DynamicArray
from hash_map import HashMap
from linked_deque import Deque
from linked_list import LinkedList
from main import run
from min_heap import MinHeap


def linked_list_demo():
    items = LinkedList()
    nodes = []
    for value in ["A", "B", "C", "D", "E"]:
        nodes.append(items.append(value))
    print("initial:", list(items))
    items.remove(nodes[2])
    print("delete C: forward=", list(items), "reverse=", list(items.iter_reverse()))
    assert list(items) == list(items.iter_reverse())[::-1]
    items.move_to_front(nodes[3])
    print("move D:   forward=", list(items), "reverse=", list(items.iter_reverse()))
    assert list(items) == list(items.iter_reverse())[::-1]


def collision_demo():
    store = HashMap(8)
    first = "key-0"
    second = None
    # 버킷을 늘리지 않고 실제 해시 함수로 충돌 키를 찾는다.
    for number in range(1, 100):
        candidate = f"key-{number}"
        if store.bucket_index(candidate) == store.bucket_index(first):
            second = candidate
            break
    assert second is not None
    store.set(first, "first")
    store.set(second, "second")
    assert store.capacity == 8
    print(f"buckets={store.capacity}; {first} index={store.bucket_index(first)}; {second} index={store.bucket_index(second)}")
    print(f"GET {first}={store.get(first)}; GET {second}={store.get(second)}")
    print(f"DEL {first}={store.delete(first)}; GET {second}={store.get(second)}; size={len(store)}")
    assert store.get(second) == "second"


def resize_demo():
    store = HashMap(8)
    for number in range(6):
        store.set(f"k{number}", f"v{number}")
    print(f"before: buckets={store.capacity}, size={len(store)}, load={store.load_factor}")
    assert store.capacity == 8
    store.set("k5", "updated")
    print(f"overwrite k5: buckets={store.capacity}, size={len(store)}, GET={store.get('k5')}")
    assert len(store) == 6 and store.capacity == 8
    store.set("k6", "v6")
    print(f"after: buckets={store.capacity}, size={len(store)}, load={store.load_factor}")
    assert store.capacity == 16
    pairs = []
    for number in range(7):
        key = f"k{number}"
        expected = "updated" if number == 5 else f"v{number}"
        assert store.get(key) == expected
        pairs.append((key, store.get(key)))
    print("GET all:", pairs)


def heap_demo():
    heap = MinHeap()
    pairs = [(5, "E"), (1, "A"), (4, "D"), (2, "B"), (3, "C")]
    for priority, value in pairs:
        heap.push(priority, value)
    print("push:", pairs)
    print("peek:", heap.peek(), "size:", len(heap))
    popped = []
    while len(heap):
        popped.append(heap.pop())
    print("pop all:", popped, "size:", len(heap))
    assert popped == [(1, "A"), (2, "B"), (3, "C"), (4, "D"), (5, "E")]


def bonus_demo():
    array = DynamicArray(2)
    capacities = [array.capacity]
    for value in [10, 20, 30, 40, 50]:
        previous = array.capacity
        array.append(value)
        if previous != array.capacity:
            capacities.append(array.capacity)
    array[1] = 99
    print("array capacities:", capacities, "after update:", list(array))
    print("array pop:", array.pop(), "remaining:", list(array))
    deque = Deque()
    deque.append("B")
    deque.appendleft("A")
    deque.append("C")
    print("deque:", list(deque), "left:", deque.peekleft(), "right:", deque.peekright())
    print("deque popleft:", deque.popleft(), "pop:", deque.pop(), "remaining:", list(deque))
    tree = BinaryTree(TreeNode("A", TreeNode("B", TreeNode("D"), TreeNode("E")), TreeNode("C", TreeNode("F"), TreeNode("G"))))
    print("preorder:", tree.preorder())
    print("inorder:", tree.inorder())
    print("postorder:", tree.postorder())
    print("levelorder:", tree.levelorder())
    tree = BinarySearchTree()
    values = [4, 2, 6, 1, 3, 5, 7]
    for value in values:
        tree.insert(value)
    print("BST insertion:", values)
    print("BST rows (value, left, right):", tree.structure())
    print("BST inorder:", tree.inorder(), "contains 5:", tree.contains(5))
    for value in [1, 2, 4]:
        assert tree.delete(value)
        print(f"BST delete {value}:", tree.inorder(), "size:", len(tree))
    skewed = BinarySearchTree()
    for value in range(1, 8):
        skewed.insert(value)
    print("BST sorted insertion rows:", skewed.structure())


def cli_demo():
    """run()의 실제 입력 함수를 테스트 입력으로 바꾸고 입력도 함께 출력한다."""
    commands = iter([
        "KEYS", "SET name Alice", "GET name", "sEt name Bob", "DBSIZE",
        "EXISTS name", "KEYS", "DEL name", "GET name", "DEL name",
        "EXISTS name", "DBSIZE", "KEYS", "PiNg", "SeT only_key",
        "KEYS *", "quit",
    ])

    def supplied_input(prompt):
        command = next(commands)
        print(prompt + command)
        return command

    with patch("builtins.input", supplied_input):
        run()


if __name__ == "__main__":
    choice = sys.argv[1] if len(sys.argv) == 2 else ""
    if choice == "linked-list":
        linked_list_demo()
    elif choice == "collision":
        collision_demo()
    elif choice == "resize":
        resize_demo()
    elif choice == "heap":
        heap_demo()
    elif choice == "bonus":
        bonus_demo()
    elif choice == "cli":
        cli_demo()
    else:
        raise SystemExit("usage: python demos.py linked-list|collision|resize|heap|bonus|cli")
