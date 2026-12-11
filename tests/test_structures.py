"""불변식·경계값·입력 오류를 표준 unittest로 검증한다."""

import ast
from pathlib import Path
import random
import subprocess
import sys
import unittest

from binary_search_tree import BinarySearchTree
from binary_tree import BinaryTree, TreeNode
from dynamic_array import DynamicArray
from hash_map import HashMap
from linked_deque import Deque
from linked_list import LinkedList
from main import CommandProcessor
from min_heap import MinHeap


class LinkedListTests(unittest.TestCase):
    def assert_links(self, items, expected):
        self.assertEqual(list(items), expected)
        self.assertEqual(list(items.iter_reverse()), expected[::-1])
        self.assertEqual(len(items), len(expected))
        if expected:
            self.assertIsNone(items.head.prev)
            self.assertIsNone(items.tail.next)
        else:
            self.assertIsNone(items.head)
            self.assertIsNone(items.tail)
        previous = None
        node = items.head
        while node is not None:
            self.assertIs(node.prev, previous)
            previous = node
            node = node.next

    def test_middle_remove_move_and_endpoints(self):
        items = LinkedList()
        first = items.appendleft("A")
        middle = items.append("B")
        last = items.append("C")
        self.assertEqual(items.remove(middle), "B")
        self.assert_links(items, ["A", "C"])
        items.move_to_front(last)
        self.assertIs(items.head, last)
        self.assert_links(items, ["C", "A"])
        items.move_to_front(last)
        self.assert_links(items, ["C", "A"])
        self.assertEqual(items.pop(), "A")
        self.assertIsNone(first._owner)
        self.assertEqual(items.popleft(), "C")
        self.assert_links(items, [])
        only = items.append("D")
        items.move_to_front(only)
        self.assert_links(items, ["D"])

    def test_invalid_and_detached_nodes(self):
        items, other = LinkedList(), LinkedList()
        node = other.append(1)
        with self.assertRaises(ValueError):
            items.remove(node)
        with self.assertRaises(ValueError):
            items.move_to_front(node)
        other.remove(node)
        with self.assertRaises(ValueError):
            other.remove(node)
        for operation in [items.pop, items.popleft]:
            with self.assertRaises(IndexError):
                operation()


class HashMapTests(unittest.TestCase):
    def test_collision_delete_keeps_neighbors(self):
        store = HashMap(8)
        keys = ["a", "i", "q"]
        self.assertEqual([store.bucket_index(key) for key in keys], [1, 1, 1])
        for key in keys:
            store.set(key, key.upper())
        self.assertTrue(store.delete("i"))
        self.assertEqual(store.get("a"), "A")
        self.assertEqual(store.get("q"), "Q")
        self.assertTrue(store.delete("a"))
        self.assertEqual(store.get("q"), "Q")
        self.assertFalse(store.delete("missing"))
        self.assertEqual(store.capacity, 8)

    def test_strict_threshold_update_and_repeated_growth(self):
        store = HashMap()
        for index in range(6):
            store.set(str(index), str(index))
        self.assertEqual(store.capacity, 8)
        self.assertEqual(store.load_factor, 0.75)
        store.set("5", "updated")
        self.assertEqual((len(store), store.capacity), (6, 8))
        store.set("6", "6")
        self.assertEqual((len(store), store.capacity), (7, 16))
        for index in range(7, 500):
            store.set(str(index), str(index))
        self.assertEqual(len(store), 500)
        for index in range(500):
            expected = "updated" if index == 5 else str(index)
            self.assertEqual(store.get(str(index)), expected)
        for index in range(500):
            self.assertTrue(store.delete(str(index)))
        self.assertEqual(store.keys(), [])
        self.assertEqual(len(store), 0)

    def test_unicode_empty_and_types(self):
        store = HashMap(1)
        for key, value in [("", ""), ("한글", "값"), ("🙂", "emoji")]:
            store.set(key, value)
            self.assertTrue(store.exists(key))
            self.assertEqual(store.get(key), value)
        self.assertIsNone(store.get("absent"))
        with self.assertRaises(TypeError):
            store.set("key", 1)
        with self.assertRaises(TypeError):
            store.get(1)
        with self.assertRaises(ValueError):
            HashMap(0)

    def test_random_operations_against_list_model(self):
        rng = random.Random(42)
        store = HashMap()
        # 내장 해시 자료구조 대신 단순 리스트로 독립적인 정답을 유지한다.
        expected = [None] * 80
        for step in range(1500):
            index = rng.randrange(len(expected))
            key = f"key{index}"
            operation = rng.randrange(3)
            if operation == 0:
                value = str(step)
                store.set(key, value)
                expected[index] = value
            elif operation == 1:
                self.assertEqual(store.delete(key), expected[index] is not None)
                expected[index] = None
            else:
                self.assertEqual(store.get(key), expected[index])
            self.assertEqual(store.exists(key), expected[index] is not None)
            self.assertEqual(len(store), sum(value is not None for value in expected))
        expected_keys = [f"key{index}" for index in range(len(expected)) if expected[index] is not None]
        self.assertEqual(sorted(store.keys()), sorted(expected_keys))


class ArrayHeapDequeTests(unittest.TestCase):
    def test_array_capacity_values_bounds_and_pop(self):
        array = DynamicArray(1)
        for number in range(33):
            array.append(number)
        self.assertEqual(array.capacity, 64)
        self.assertEqual(list(array), list(range(33)))
        array[-1] = 99
        self.assertEqual(array[32], 99)
        self.assertEqual(array.pop(), 99)
        for index in [-33, 32]:
            with self.assertRaises(IndexError):
                _ = array[index]
        for number in range(31, -1, -1):
            self.assertEqual(array.pop(), number)
        with self.assertRaises(IndexError):
            array.pop()
        array.append(None)
        self.assertIsNone(array[0])

    def test_heap_random_priorities_and_invariant(self):
        rng = random.Random(71)
        heap = MinHeap()
        priorities = [rng.randrange(-20, 21) for _ in range(300)]
        for priority in priorities:
            heap.push(priority, object())
            for index in range(1, len(heap)):
                self.assertLessEqual(heap._data[(index - 1) // 2][0], heap._data[index][0])
        self.assertEqual(heap.peek()[0], min(priorities))
        self.assertEqual([heap.pop()[0] for _ in priorities], sorted(priorities))
        for operation in [heap.pop, heap.peek]:
            with self.assertRaises(IndexError):
                operation()

    def test_heap_mixed_push_pop(self):
        rng = random.Random(9)
        heap = MinHeap()
        expected = []
        for _ in range(500):
            if not expected or rng.randrange(2) == 0:
                priority = rng.randrange(100)
                heap.push(priority, "value")
                expected.append(priority)
            else:
                expected.sort()
                self.assertEqual(heap.pop()[0], expected[0])
                del expected[0]
            self.assertEqual(len(heap), len(expected))
            if expected:
                self.assertEqual(heap.peek()[0], min(expected))

    def test_deque_both_ends(self):
        queue = Deque()
        queue.append(2)
        queue.appendleft(1)
        queue.append(3)
        self.assertEqual((queue.peekleft(), queue.peekright()), (1, 3))
        self.assertEqual(queue.popleft(), 1)
        self.assertEqual(queue.pop(), 3)
        self.assertEqual(queue.pop(), 2)
        self.assertEqual(len(queue), 0)
        for operation in [queue.popleft, queue.pop, queue.peekleft, queue.peekright]:
            with self.assertRaises(IndexError):
                operation()


class TreeTests(unittest.TestCase):
    def test_four_traversals_and_empty_tree(self):
        tree = BinaryTree(TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3)))
        self.assertEqual(tree.preorder(), [1, 2, 4, 5, 3])
        self.assertEqual(tree.inorder(), [4, 2, 5, 1, 3])
        self.assertEqual(tree.postorder(), [4, 5, 2, 3, 1])
        self.assertEqual(tree.levelorder(), [1, 2, 3, 4, 5])
        for method in ["preorder", "inorder", "postorder", "levelorder", "structure"]:
            self.assertEqual(getattr(BinaryTree(), method)(), [])

    def test_bst_leaf_one_child_two_children_and_root(self):
        tree = BinarySearchTree()
        for value in [4, 2, 6, 1, 3, 5, 7]:
            self.assertTrue(tree.insert(value))
        self.assertFalse(tree.insert(4))
        self.assertEqual(len(tree), 7)
        for value, remaining in [
            (1, [2, 3, 4, 5, 6, 7]), (2, [3, 4, 5, 6, 7]),
            (4, [3, 5, 6, 7]), (5, [3, 6, 7]), (3, [6, 7]),
            (6, [7]), (7, []),
        ]:
            self.assertTrue(tree.delete(value))
            self.assertFalse(tree.contains(value))
            self.assertEqual(tree.inorder(), remaining)
            self.assertEqual(len(tree), len(remaining))
        self.assertFalse(tree.delete(99))

    def test_successor_with_right_child_is_preserved(self):
        tree = BinarySearchTree()
        for value in [10, 4, 20, 15, 17]:
            tree.insert(value)
        tree.delete(10)
        self.assertEqual(tree.inorder(), [4, 15, 17, 20])
        self.assertTrue(tree.contains(17))

    def test_bst_random_insert_delete_and_skewed_tree(self):
        rng = random.Random(8)
        values = list(range(120))
        rng.shuffle(values)
        tree = BinarySearchTree()
        for value in values:
            tree.insert(value)
        rng.shuffle(values)
        remaining = list(range(120))
        for value in values:
            self.assertTrue(tree.delete(value))
            remaining.remove(value)
            self.assertEqual(tree.inorder(), remaining)
        for value in range(1100):
            tree.insert(value)
        self.assertEqual(tree.inorder(), list(range(1100)))
        self.assertEqual(tree.preorder(), list(range(1100)))
        self.assertEqual(tree.postorder(), list(range(1099, -1, -1)))
        self.assertEqual(tree.levelorder(), list(range(1100)))


class CommandTests(unittest.TestCase):
    def test_six_commands_overwrite_and_missing_values(self):
        cli = CommandProcessor()
        cases = [
            ("KEYS", "(empty array)"), ("sEt name Alice", "OK"),
            ("GET name", '"Alice"'), ("SET name Bob", "OK"),
            ("DBSIZE", "(integer) 1"), ("EXISTS name", "(integer) 1"),
            ("KEYS", '1. "name"'), ("DEL name", "(integer) 1"),
            ("GET name", "(nil)"), ("DEL name", "(integer) 0"),
            ("EXISTS name", "(integer) 0"), ("DBSIZE", "(integer) 0"),
            ("KEYS", "(empty array)"), ("   ", ""),
        ]
        for command, expected in cases:
            self.assertEqual(cli.execute(command), expected)

    def test_errors_keep_original_case_for_all_arities(self):
        cli = CommandProcessor()
        self.assertEqual(cli.execute("PiNg a"), "(error) ERR unknown command 'PiNg'")
        for command in ["SeT", "SET a", "SET a b c", "gEt", "GET a b", "Del", "DEL a b", "eXiStS", "EXISTS a b", "DBSIZE a", "KEYS *", "quit a"]:
            original = command.split()[0]
            expected = f"(error) ERR wrong number of arguments for '{original}' command"
            self.assertEqual(cli.execute(command), expected)
        self.assertEqual(len(cli.store), 0)
        self.assertIsNone(cli.execute("QuIt"))
        self.assertIsNone(cli.execute("EXIT"))

    def test_actual_entrypoint_exit_and_eof(self):
        root = Path(__file__).resolve().parents[1]
        for ending in ["quit\n", "exit\n", ""]:
            result = subprocess.run([sys.executable, str(root / "main.py")], input="SET a 1\nGET a\n" + ending, capture_output=True, text=True, check=True)
            self.assertEqual(result.stderr, "")
            self.assertEqual(result.stdout.splitlines()[:2], ["mini-redis> OK", 'mini-redis> "1"'])

    def test_keys_numbering_and_case_sensitive_keys(self):
        cli = CommandProcessor()
        cli.execute("SET a lower")
        cli.execute("SET A upper")
        self.assertEqual(cli.execute("GET a"), '"lower"')
        self.assertEqual(cli.execute("GET A"), '"upper"')
        lines = cli.execute("KEYS").splitlines()
        self.assertEqual(len(lines), 2)
        for index in range(len(lines)):
            self.assertTrue(lines[index].startswith(f'{index + 1}. "'))


class ConstraintTests(unittest.TestCase):
    def test_no_forbidden_containers_hash_or_membership_in_implementation(self):
        root = Path(__file__).resolve().parents[1]
        names = ["linked_list.py", "hash_map.py", "dynamic_array.py", "min_heap.py", "linked_deque.py", "binary_tree.py", "binary_search_tree.py", "main.py"]
        for name in names:
            tree = ast.parse((root / name).read_text(encoding="utf-8"), feature_version=(3, 10))
            for node in ast.walk(tree):
                self.assertFalse(isinstance(node, (ast.Dict, ast.DictComp, ast.Set, ast.SetComp)), name)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertFalse(node.func.id == "dict" or node.func.id == "set" or node.func.id == "hash", name)
                if isinstance(node, ast.Compare):
                    self.assertFalse(any(isinstance(op, (ast.In, ast.NotIn)) for op in node.ops), name)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    self.assertFalse(node.func.attr == "index" or node.func.attr == "count", name)
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertFalse(alias.name == "collections", name)
                if isinstance(node, ast.ImportFrom):
                    self.assertFalse(node.module == "collections", name)


if __name__ == "__main__":
    unittest.main()
