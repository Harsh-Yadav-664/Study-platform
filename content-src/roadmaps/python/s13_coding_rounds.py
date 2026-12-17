from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 13,
    "id": "coding-rounds",
    "title": "Coding rounds in Python",
    "goal": "Use Python's strengths in a timed interview and explain your solution as you go.",
}

TOPICS = [
    # ------------------------------------------------------------------ built-ins
    topic(
        "cr-builtins", "Built-ins and idioms that save time in a coding round", "interview", 3, 5, 22,
        covers=[
            "sorted() and .sort() with key= and reverse=",
            "min()/max() with key= and default=",
            "Counter, defaultdict and deque in one line each",
            "enumerate, zip and zip(strict=True)",
            "divmod, abs, sum with a start value",
            "float('inf') as a starting best value",
            "string helpers: join, split, isalnum, ord and chr",
            "slicing tricks: [::-1], [k:] + [:k]",
            "heapq.nsmallest/nlargest and bisect",
            "when an idiom hides an O(n) cost",
        ],
        brief=md("""
            - `sorted(xs, key=len, reverse=True)` returns a new list; `xs.sort()` sorts in place and returns `None`.
            - `max(words, key=len)` gives the longest; `max([], default=0)` avoids a `ValueError`.
            - `Counter(s).most_common(2)`, `defaultdict(list)` for grouping, `deque` for O(1) pops from the left.
            - `for i, x in enumerate(xs)` and `for a, b in zip(xs, ys)`; `zip(..., strict=True)` (3.10+) catches length mismatches.
            - `q, r = divmod(17, 5)` gives `3, 2`. `best = float("inf")` is a safe starting minimum.
            - `"".join(parts)` builds strings; `ord("a")` is 97 and `chr(98)` is `"b"`.
            - `s[::-1]` reverses; `xs[k:] + xs[:k]` rotates left by `k`.
            - `heapq.nlargest(3, xs)` and `bisect.bisect_left(sorted_xs, x)` save writing your own.
            - **Trap:** `x in some_list` and `list.pop(0)` are O(n). Inside a loop they quietly make the solution O(n²).
        """),
        deep=md("""
            Interviewers judge correctness first, then whether you know the language well enough not to rebuild it. Python's built-ins let you write the core of most array and string problems in a few lines, so your time goes into the logic.

            ### Sorting with a key
            `key=` takes a function that maps each item to what should be compared. Tuples compare left to right, so you can sort by several things at once:

            ```python
            people = [("asha", 31), ("ben", 25), ("chen", 31)]
            people.sort(key=lambda p: (-p[1], p[0]))
            print(people)  # [('asha', 31), ('chen', 31), ('ben', 25)]
            ```

            The minus sign flips numbers to descending while names stay ascending. Python's sort is **stable**: items with equal keys keep their original order, which you can rely on for multi-pass sorts.

            ### Counting and grouping
            ```python
            from collections import Counter, defaultdict
            print(Counter("banana").most_common(1))  # [('a', 3)]

            groups = defaultdict(list)
            for w in ["eat", "tea", "tan", "ate"]:
                groups["".join(sorted(w))].append(w)
            print(list(groups.values()))  # [['eat', 'tea', 'ate'], ['tan']]
            ```

            Two Counters compare equal when they hold the same counts, so `Counter(a) == Counter(b)` is an anagram check in one line.

            ### Safe starting values
            `float("inf")` and `-float("inf")` compare correctly with any int or float, so `best = float("inf")` then `best = min(best, x)` needs no special case for the first item. `min()` and `max()` on an empty sequence raise `ValueError`; pass `default=` when the input can be empty.

            ### Strings
            Strings are immutable, so `s += ch` in a loop copies the string each time. Collect pieces in a list and `"".join()` once. `ch.isalnum()`, `ch.isdigit()` and `ch.lower()` handle most cleaning; `ord(ch) - ord("a")` maps a lowercase letter to 0-25 for array-indexed counting.

            ### Hidden costs
            Readable code can still be slow:

            - `x in lst` scans the list. Convert to a `set` first when you test many times.
            - `lst.pop(0)` and `lst.insert(0, x)` shift every element. Use `collections.deque`.
            - `sorted()` inside a loop is O(n log n) each time.
            - Slicing copies: `xs[1:]` in a recursive call adds O(n) per level. Pass an index instead.

            Say these costs out loud when you use the idiom. It shows you know what the one-liner does.

            Use it when: any array, string or counting problem. Reach for the built-in first and write a manual loop only when you need control the built-in can't give.
        """),
        interview=[
            card("How would you sort a list of (name, score) pairs by score descending, then name ascending?",
                 "`pairs.sort(key=lambda p: (-p[1], p[0]))`. Tuples compare element by element, and negating the score reverses only that part. For non-numeric keys you can sort twice, relying on stability: first by name, then by score with `reverse=True`.",
                 twists=["The score is a string like \"B+\". You can't negate it. How do you still get one descending and one ascending key?"]),
            card("Why is `list.pop(0)` a bad choice for a queue?",
                 "It shifts every remaining element left, so each pop is O(n) and a BFS becomes O(n²). `collections.deque.popleft()` is O(1).",
                 twists=["Your BFS passes on small inputs but times out on 10^5 nodes. Nothing else looks wrong. What do you check first?"], trap=True),
            card("What's the fastest way in Python to check if two strings are anagrams?",
                 "`Counter(a) == Counter(b)` is O(n). `sorted(a) == sorted(b)` is O(n log n) but also fine for short strings. For lowercase letters only, a 26-slot count array is the same O(n) with less overhead."),
            card("What does `max([])` do, and how do you avoid it?",
                 "It raises `ValueError` because there is no largest item. Pass `default=` (for example `max(xs, default=0)`) or check for an empty list first.",
                 twists=["`max(scores.values())` works in every test but crashes in production. What input causes it?"]),
            card("Why build a string with `''.join(parts)` instead of `+=` in a loop?",
                 "Strings are immutable, so `+=` may copy the whole string each time, which is O(n²) in the worst case. Appending to a list and joining once is O(n). CPython sometimes optimises `+=` in place, but you shouldn't rely on it."),
        ],
        checks=[
            predict(
                'words = ["pear", "fig", "apple", "kiwi"]\n'
                'print(sorted(words, key=len)[:2], max(words, key=len))',
                ["['fig', 'pear'] apple", "['fig', 'kiwi'] apple", "['apple', 'pear'] fig", "['fig', 'pear'] pear"], 0,
                "Sorting is stable, so the two 4-letter words keep their order (pear before kiwi). `max` with `key=len` returns the first longest item."),
            predict(
                'from collections import Counter\n'
                'c = Counter("mississippi")\n'
                'print(c.most_common(2), c["z"])',
                ["[('i', 4), ('s', 4)] 0", "[('s', 4), ('i', 4)] 0", "[('i', 4), ('s', 4)] None", "Error: KeyError"], 0,
                "Ties keep first-seen order, and a missing key in a Counter gives 0 instead of raising."),
            review("An AI wrote this to find the first non-repeating character. It's correct but times out on long inputs. Why?",
                   'def first_unique(s):\n    for ch in s:\n        if s.count(ch) == 1:\n            return ch\n    return None',
                   ["Line 3: `s.count` scans the whole string each time, making it O(n²)",
                    "Line 2: iterating over a string is slow; use indexes",
                    "Line 5: should return an empty string",
                    "Nothing is wrong: `count` is O(1)"], 0,
                   "Count once with `Counter(s)`, then loop and return the first character whose count is 1. That's O(n)."),
        ],
        skill="dsa-hashing",
        docs="https://docs.python.org/3/library/functions.html",
    ),
    # ------------------------------------------------------------------ data structures
    topic(
        "cr-data-structures", "Stacks, queues, linked lists, trees and graphs in Python", "interview", 3, 6, 32,
        covers=[
            "list as a stack: append, pop and [-1], all O(1)",
            "collections.deque as a queue: append and popleft, O(1)",
            "heapq as a priority queue with (priority, counter, item) tuples",
            "writing a singly linked list node and reversing the list",
            "a binary tree node class and binary search tree insert",
            "pre-order, in-order, post-order and level-order traversal",
            "a graph as a dict of lists (adjacency list)",
            "BFS with a queue and DFS with a stack or recursion",
            "time and space complexity of each structure's operations",
        ],
        brief=md("""
            - **Stack** (last in, first out): a `list`. `append` pushes, `pop()` pops, `st[-1]` peeks. All O(1).
            - **Queue** (first in, first out): `collections.deque` with `append` and `popleft`, both O(1). Never `list.pop(0)`.
            - **Priority queue**: `heapq` on a plain list. `heappush(h, (priority, item))`; `heappop(h)` returns the smallest. O(log n) each.
            - **Linked list**: a `Node` with `val` and `next`. Reaching the k-th node is O(n); inserting after a node you hold is O(1).
            - **Binary tree**: a `Node` with `left` and `right`. **In-order** (left, node, right) on a BST visits values in sorted order.
            - **Pre-order** (node first) copies or prints a tree; **post-order** (children first) sizes or deletes it; **level order** uses a queue.
            - **Graph**: `{node: [neighbours]}`. BFS finds the fewest edges; DFS explores everything. Both O(V + E).
            - **Trap:** in a heap, tied priorities make Python compare the items. Dicts or custom objects raise `TypeError`; use `(priority, counter, item)`.
        """),
        deep=md("""
            Every data structure answers one question fast. A stack answers "what came last?", a queue "what came first?", a heap "what's smallest?", a tree "what's in this range, in order?", a graph "what connects to this?". Pick the structure whose fast question is the one your problem keeps asking.

            Python ships stacks, queues and heaps. Linked lists, trees and graphs you write yourself in an interview, as tiny classes or a dict.

            ### Stack, queue, priority queue
            ```python
            from collections import deque
            import heapq

            stack = [1, 2]
            stack.append(3)
            print(stack.pop())       # 3

            q = deque([1, 2])
            q.append(3)
            print(q.popleft())       # 1

            h = []
            for task in [(2, "email"), (1, "deploy"), (3, "lunch")]:
                heapq.heappush(h, task)
            print(heapq.heappop(h))  # (1, 'deploy')
            ```
            `heapq` is a min-heap: `h[0]` is always the smallest. For a max-heap, push `-priority` (3.14 also adds `heappush_max` and friends). When two priorities tie, the tuple comparison moves on to the item. Push `(priority, count, item)` with a running `count` and ties come out first-in, first-out and never touch the item. The `deque` and `heapq` APIs are covered in full under collections and "heapq and bisect".

            ### Linked list
            ```python
            class Node:
                def __init__(self, val, next=None):
                    self.val, self.next = val, next

            def reverse(head):
                prev = None
                while head:
                    nxt = head.next      # save the rest before cutting the link
                    head.next = prev     # point backwards
                    prev, head = head, nxt
                return prev

            head = reverse(Node(1, Node(2, Node(3))))
            vals = []
            while head:
                vals.append(head.val)
                head = head.next
            print(vals)  # [3, 2, 1]
            ```
            Draw three boxes and arrows on paper before you code this; nearly every linked-list bug is losing the `next` pointer before you saved it. Two more tricks come up often: a **dummy head node** removes special cases at the front, and **fast and slow pointers** (one moves two steps, one moves one) find the middle, or detect a cycle when they meet.

            ### Binary trees
            ```python
            class TreeNode:
                def __init__(self, val):
                    self.val, self.left, self.right = val, None, None

            def insert(root, val):            # binary search tree: smaller left, rest right
                if root is None:
                    return TreeNode(val)
                if val < root.val:
                    root.left = insert(root.left, val)
                else:
                    root.right = insert(root.right, val)
                return root

            def inorder(n):
                return inorder(n.left) + [n.val] + inorder(n.right) if n else []

            root = None
            for v in [5, 3, 8, 1, 4]:
                root = insert(root, v)
            print(inorder(root))  # [1, 3, 4, 5, 8]
            ```
            Move `[n.val]` to the front for **pre-order** (`[5, 3, 1, 4, 8]`) or to the end for **post-order** (`[1, 4, 3, 8, 5]`). **Level order** is BFS on the tree:

            ```python
            def levels(root):
                out, q = [], deque([root] if root else [])
                while q:
                    row = []
                    for _ in range(len(q)):          # exactly one level
                        n = q.popleft()
                        row.append(n.val)
                        q.extend(c for c in (n.left, n.right) if c)
                    out.append(row)
                return out
            print(levels(root))  # [[5], [3, 8], [1, 4]]
            ```
            A BST search or insert costs O(height): O(log n) when balanced, O(n) if you insert already-sorted values and the tree becomes a chain.

            ### Graphs
            ```python
            graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}

            def dfs(graph, start):
                seen, stack, order = {start}, [start], []
                while stack:
                    node = stack.pop()
                    order.append(node)
                    for nxt in reversed(graph[node]):
                        if nxt not in seen:
                            seen.add(nxt)
                            stack.append(nxt)
                return order
            print(dfs(graph, "A"))  # ['A', 'B', 'D', 'C']
            ```
            Swap the list for a `deque` and `pop` for `popleft` and the same loop becomes BFS; the full BFS with distances is in "Common problem patterns". Without a `seen` set, any cycle loops forever. For an undirected graph, add each edge in both directions.

            ### Costs to say out loud
            - list as stack: push, pop, peek O(1); search O(n).
            - deque: both ends O(1); indexing the middle O(n).
            - heap: push and pop O(log n); peek `h[0]` O(1); `heapify` O(n).
            - linked list: insert or delete at a node you hold O(1); find the k-th O(n).
            - BST: search and insert O(h); traversals O(n) time, O(h) stack.
            - BFS and DFS: O(V + E) time, O(V) extra space.

            Use it when: the problem's wording names an order ("most recent", "first come", "most urgent"), a hierarchy (folders, org charts, comment threads) or connections (routes, friends, dependencies).
        """),
        interview=[
            card("How do you implement a stack and a queue in Python?",
                 "A stack is a plain `list` with `append` and `pop()`, both O(1) at the end. A queue is `collections.deque` with `append` and `popleft()`, both O(1); a list would make every dequeue O(n).",
                 twists=["Build a queue using only two stacks. What is the cost per operation?"]),
            card("Reverse a singly linked list. What are the time and space costs?",
                 "Walk the list with `prev`, `head` and a saved `nxt`: save `head.next`, point `head.next` at `prev`, then move both forward. O(n) time, O(1) extra space.",
                 twists=["Write it recursively instead. What does that cost in space, and what breaks on a 5,000-node list?"]),
            card("Which traversal of a binary search tree gives the values in sorted order?",
                 "In-order: left subtree, node, right subtree. The BST rule puts everything smaller on the left, so in-order visits values smallest to largest.",
                 twists=["A BST's pre-order is `[5, 3, 1, 4, 8]`. Which value is the root, and which values are in its left subtree?"]),
            card("When would you choose BFS over DFS?",
                 "BFS explores level by level, so it finds the fewest-edges path in an unweighted graph and suits \"nearest\" questions. DFS goes deep first and suits \"explore everything\", cycle detection and path existence, with less memory on wide graphs.",
                 twists=["Why does BFS stop giving the shortest path once edges have different weights, and what do you use then?"]),
            card("How do you detect a cycle in a linked list with O(1) extra space?",
                 "Floyd's fast and slow pointers: slow moves one node, fast moves two. If there's a cycle, fast laps slow and they meet; if fast reaches `None`, there's no cycle.",
                 twists=["Why can't fast skip over slow without ever landing on the same node?"]),
            card("You push `(priority, task_dict)` tuples onto a heap. What can go wrong?",
                 "When two priorities tie, Python compares the next tuple items, and dicts don't support `<`, so `heappush` raises `TypeError`. Add a tie-breaker counter: `(priority, count, task)`.",
                 trap=True),
        ],
        checks=[
            predict(
                'class N:\n'
                '    def __init__(self, v, l=None, r=None):\n'
                '        self.v, self.l, self.r = v, l, r\n'
                'def pre(n):\n'
                '    return [n.v] + pre(n.l) + pre(n.r) if n else []\n'
                'def post(n):\n'
                '    return post(n.l) + post(n.r) + [n.v] if n else []\n'
                't = N(1, N(2, N(4)), N(3))\n'
                'print(pre(t), post(t))',
                ["[1, 2, 4, 3] [4, 2, 3, 1]", "[1, 2, 3, 4] [4, 3, 2, 1]", "[4, 2, 1, 3] [4, 2, 3, 1]", "[1, 2, 4, 3] [3, 4, 2, 1]"], 0,
                "Pre-order prints a node before its children, so 1, then the whole left side (2, 4), then 3. Post-order finishes both children first, so the root comes last. Level order would give `[1, 2, 3, 4]`.",
            ),
            predict(
                'import heapq\n'
                'h = []\n'
                'heapq.heappush(h, (2, {"id": "A"}))\n'
                'heapq.heappush(h, (1, {"id": "B"}))\n'
                'heapq.heappush(h, (1, {"id": "C"}))\n'
                'print(heapq.heappop(h)[1]["id"])',
                ["B", "C", "A", "Error: TypeError"], 3,
                "The third push ties with `(1, {...B})`, so Python compares the two dicts, and dicts have no `<`. A counter in the middle, `(1, 2, task)`, breaks ties before the dict is reached.",
            ),
            scenario(
                "You're building the queue for a hospital's emergency desk. Patients get a severity from 1 (critical) to 5, and among equal severity the one who arrived first is seen first. Hundreds of patients arrive per hour. What structure fits?",
                ["A heap of `(severity, arrival_number, patient)` tuples",
                 "A `deque`, appending each patient as they arrive",
                 "A list re-sorted with `sorted()` after every arrival",
                 "A dict from severity to patient"], 0,
                "A heap gives the most urgent patient in O(log n), and the arrival number both breaks ties fairly and stops Python comparing patient records. A deque ignores severity, re-sorting costs O(n log n) per arrival, and a dict keyed by severity keeps only one patient per level.",
            ),
            fill(
                "Fill the blank so this prints the tree level by level: `[[1], [2, 3], [4, 5]]`.",
                """
                from collections import deque
                tree = {1: [2, 3], 2: [4, 5], 3: [], 4: [], 5: []}
                out, q = [], deque([1])
                while q:
                    row = []
                    for _ in range(len(q)):
                        node = ____
                        row.append(node)
                        q.extend(tree[node])
                    out.append(row)
                print(out)
                """,
                ["q.popleft()", "q.pop()", "q.pop(0)", "heapq.heappop(q)"], 0,
                "Level order needs first in, first out. `pop()` takes from the right end, so each level comes out reversed: `[3, 2]` and `[5, 4]`. A deque's `pop` takes no index, and `heapq` isn't imported here (and expects a list anyway).",
                expect="[[1], [2, 3], [4, 5]]",
            ),
            order(
                "Arrange the lines to reverse a singly linked list in place.",
                ["def reverse(head):",
                 "    prev = None",
                 "    while head:",
                 "        nxt = head.next",
                 "        head.next = prev",
                 "        prev, head = head, nxt",
                 "    return prev"],
                "You must save `head.next` before overwriting it, or the rest of the list is lost. Only then flip the pointer and step both names forward. When the loop ends, `prev` is the old tail: the new head.",
            ),
            review(
                "An AI wrote this to check if a route exists between two stations. It works on the test map but crashes with RecursionError on the real one. What's wrong?",
                'def has_path(graph, src, dst):\n'
                '    if src == dst:\n'
                '        return True\n'
                '    for nxt in graph[src]:\n'
                '        if has_path(graph, nxt, dst):\n'
                '            return True\n'
                '    return False',
                ["No visited set: a loop such as A → B → A recurses forever",
                 "Line 2: stations must be compared with `is`",
                 "Line 7: it should return `None` so the caller can tell",
                 "Nothing is wrong; the real map is just too big"], 0,
                "Real maps have cycles. Without a `seen` set, the search walks A → B → A → B... until the stack overflows. Pass a set and skip nodes already in it; that also makes it O(V + E).",
            ),
            review(
                "An AI wrote this to validate a binary search tree. Which tree fools it?",
                'def is_bst(node):\n'
                '    if node is None:\n'
                '        return True\n'
                '    if node.left and node.left.val >= node.val:\n'
                '        return False\n'
                '    if node.right and node.right.val <= node.val:\n'
                '        return False\n'
                '    return is_bst(node.left) and is_bst(node.right)',
                ["Root 5, left child 3, and 3's right child 6: it returns True",
                 "A tree with one node: it returns False",
                 "An empty tree: it raises AttributeError",
                 "Nothing fools it"], 0,
                "It only compares each node with its direct children. 6 is a fine right child of 3 but sits in 5's left subtree, where everything must be below 5. Pass down a `(low, high)` range, or check that the in-order list is strictly increasing.",
            ),
        ],
        hook=hook(
            picture="A college canteen has them all. Plates are a stack: you take the top one. The billing line is a queue: first come, first served. The first-aid room sees the most serious case first, whoever came when: a priority queue. The staff chart branches like a tree, and the bus routes between hostels form a graph.",
            remember="Pick the structure whose fast question is the one your problem keeps asking.",
        ),
        skill="dsa-trees",
        docs="https://docs.python.org/3/tutorial/datastructures.html",
    ),
    # ------------------------------------------------------------------ searching and sorting
    topic(
        "cr-sorting-searching", "Searching and sorting you must be able to write", "interview", 3, 6, 32,
        covers=[
            "linear search: O(n), works on any data",
            "binary search by hand: lo, hi, mid and the loop condition",
            "bisect_left and bisect_right for positions, counts and bands",
            "bubble, selection and insertion sort: how each works, O(n²)",
            "merge sort: split, sort halves, merge; O(n log n), stable, O(n) space",
            "quick sort: pivot and partition; O(n log n) average, O(n²) worst",
            "counting sort for small integer ranges: O(n + k)",
            "stability and why it matters",
            "best, average and worst cases for each algorithm",
            "Timsort: why Python's sorted is fast on real data",
            "which algorithms interviews ask you to write by hand",
        ],
        brief=md("""
            - **Linear search**: check each item, O(n). Works on unsorted data.
            - **Binary search**: halve a sorted range each step, O(log n). `while lo <= hi`, `mid = (lo + hi) // 2`, then `lo = mid + 1` or `hi = mid - 1`.
            - `bisect_left(xs, x)` is the first slot where `x` fits; `bisect_right` is after any equal items. Their difference counts copies of `x`.
            - **Bubble, selection, insertion**: O(n²). Insertion sort is O(n) on nearly sorted input.
            - **Merge sort**: O(n log n) in every case, stable, O(n) extra memory.
            - **Quick sort**: O(n log n) on average, O(n²) when pivots keep landing at an end.
            - **Counting sort**: O(n + k) for integers in a small range of size k.
            - **Stable** means equal items keep their original order. `sorted` is **Timsort**: stable, O(n) on already sorted data, O(n log n) worst.
            - **Trap:** mixing binary-search templates. `hi = len(xs) - 1` goes with `lo <= hi` and `hi = mid - 1`; change one and the others must change too.
        """),
        deep=md("""
            Searching a phone directory, you open the middle, see you've gone too far, and throw away half the book. That only works because the book is sorted. Sorting is the price you pay once so that every later search is fast.

            In real code you call `sorted()` and `bisect`. Interviews and exams still ask you to write binary search, merge sort and quick sort by hand, and to trace the O(n²) sorts, because they show you can reason about loops and invariants. (`sorted` with `key=` is in "Sorting and slicing lists"; the `bisect` API is in "heapq and bisect".)

            ### Binary search
            ```python
            def binary_search(xs, target):
                lo, hi = 0, len(xs) - 1          # search the closed range [lo, hi]
                while lo <= hi:
                    mid = (lo + hi) // 2
                    if xs[mid] == target:
                        return mid
                    if xs[mid] < target:
                        lo = mid + 1             # mid is ruled out, so skip it
                    else:
                        hi = mid - 1
                return -1
            print(binary_search([3, 8, 15, 21, 40], 21))  # 3
            ```
            The invariant: if the target is anywhere, it's between `lo` and `hi`. Every step must shrink the range, which is why it's `mid + 1`, never `lo = mid`. Python ints don't overflow, so `(lo + hi) // 2` is safe (Java needs `lo + (hi - lo) / 2`). For "first position where it fits", use the standard library:

            ```python
            from bisect import bisect_left, bisect_right
            marks = [35, 50, 50, 50, 72, 90]
            print(bisect_left(marks, 50), bisect_right(marks, 50))  # 1 4
            ```
            Three students scored exactly 50 (4 - 1), and one scored below it.

            ### The three O(n²) sorts
            - **Bubble**: swap neighbours that are out of order; each pass carries the largest remaining value to the end. With an "any swaps?" flag it stops early: O(n) on sorted input.
            - **Selection**: find the smallest of the unsorted part and swap it to the front. Always O(n²) comparisons but at most n - 1 swaps. Not stable.
            - **Insertion**: take the next item and slide it left into the sorted part, like arranging cards in your hand.

            ```python
            def insertion_sort(xs):
                for i in range(1, len(xs)):
                    cur, j = xs[i], i - 1
                    while j >= 0 and xs[j] > cur:
                        xs[j + 1] = xs[j]        # shift bigger items right
                        j -= 1
                    xs[j + 1] = cur
                return xs
            ```

            ### Merge sort
            ```python
            def merge_sort(xs):
                if len(xs) <= 1:
                    return xs
                mid = len(xs) // 2
                left, right = merge_sort(xs[:mid]), merge_sort(xs[mid:])
                out, i, j = [], 0, 0
                while i < len(left) and j < len(right):
                    if left[i] <= right[j]:      # <= keeps equal items in order: stable
                        out.append(left[i])
                        i += 1
                    else:
                        out.append(right[j])
                        j += 1
                return out + left[i:] + right[j:]
            print(merge_sort([5, 2, 9, 1, 5, 6]))  # [1, 2, 5, 5, 6, 9]
            ```
            log n levels of halving, O(n) merging per level: O(n log n) always. It needs O(n) extra space, and it suits linked lists and files too big for memory because it only reads data in order.

            ### Quick sort
            ```python
            def quick_sort(xs):
                if len(xs) <= 1:
                    return xs
                pivot = xs[len(xs) // 2]
                return (quick_sort([x for x in xs if x < pivot])
                        + [x for x in xs if x == pivot]
                        + quick_sort([x for x in xs if x > pivot]))
            ```
            This version is easy to explain but builds new lists. The in-place version partitions around a pivot by swapping (Lomuto or Hoare schemes) and uses O(log n) stack on average. If the pivot is always the smallest or largest value, say the first element of an already sorted list, each split removes one item and it degrades to O(n²). A random or middle pivot makes that unlikely. Quickselect uses the same partition to find the k-th smallest in O(n) on average.

            ### Counting sort
            When values are small integers (marks 0-100, ages, ratings 1-5), count each value and write them back out: O(n + k), no comparisons at all. It beats the O(n log n) lower bound because that bound only applies to sorts that compare items.

            ### Stability and Timsort
            Stability lets you sort in passes: sort employees by name, then by department, and names stay alphabetical inside each department. Python's `sorted` and `list.sort` use **Timsort**: it finds runs that are already in order, extends short ones with insertion sort, then merges runs. Real data is often partly sorted, so it's frequently close to O(n).

            ### Complexity at a glance
            - Bubble: O(n) best (with the flag), O(n²) average and worst; stable; O(1) space.
            - Selection: O(n²) in all cases; not stable; O(1).
            - Insertion: O(n) best, O(n²) average and worst; stable; O(1).
            - Merge: O(n log n) in all cases; stable; O(n).
            - Quick: O(n log n) best and average, O(n²) worst; not stable.
            - Counting: O(n + k); stable when written with prefix sums; O(k) extra.
            - Timsort: O(n) best, O(n log n) worst; stable; O(n).

            Use it when: binary search for any "sorted" or "smallest value that works" question; write merge or quick sort when asked to implement a sort; otherwise call `sorted` and say it's O(n log n) Timsort.
        """),
        interview=[
            card("Write binary search. Why is the loop `while lo <= hi`?",
                 "With `hi = len(xs) - 1`, the search range is `[lo, hi]` inclusive, so a range with one item (`lo == hi`) still has to be checked. Each step sets `lo = mid + 1` or `hi = mid - 1`, so the range always shrinks and the loop ends.",
                 twists=["The list has duplicates and you need the FIRST index of the target. What changes when you find a match?"]),
            card("Merge sort or quick sort: which would you pick, and why?",
                 "Merge sort guarantees O(n log n) and is stable but needs O(n) extra memory. Quick sort is usually faster in place, with O(log n) stack, but has an O(n²) worst case and isn't stable. For guaranteed time or stability pick merge; for in-memory arrays where average speed matters pick quick with a random pivot.",
                 twists=["Which of the two would you use to sort a linked list, and why?"]),
            card("What does it mean for a sort to be stable? Why care?",
                 "Equal items keep their original relative order. It lets you sort in passes: sort by a secondary key first, then by the primary key, and the secondary order survives within ties.",
                 twists=["Sort students by section, and alphabetically within each section, using two calls to `sorted`. Which key goes first?"]),
            card("Why does quick sort become O(n²) in the worst case?",
                 "If the pivot is always the smallest or largest item, each partition removes only that one item, so there are n levels of O(n) work. Picking the first element as pivot on already sorted input does exactly this.",
                 twists=["Your quick sort passes every test except the one where the input is already sorted, which times out. Why?"], trap=True),
            card("What algorithm does Python's `sorted()` use, and what's special about it?",
                 "Timsort, a hybrid of merge sort and insertion sort. It detects runs already in order, so nearly sorted data sorts in close to O(n); the worst case is O(n log n), and it's stable.",
                 twists=["Is sorting a list that's already sorted faster than sorting a shuffled one of the same size? Why?"]),
            card("Can you sort in better than O(n log n)?",
                 "Not with comparisons alone: any comparison sort needs about n log n comparisons in the worst case. Counting sort and radix sort avoid comparisons and run in O(n + k) when values are integers in a limited range."),
        ],
        checks=[
            predict(
                'from bisect import bisect_left, bisect_right\n'
                'scores = [10, 20, 20, 30]\n'
                'print(bisect_left(scores, 20), bisect_right(scores, 20), bisect_left(scores, 25), bisect_right(scores, 5))',
                ["1 3 3 0", "1 2 3 0", "2 3 3 1", "1 3 2 0"], 0,
                "`bisect_left` lands before the equal items, `bisect_right` after them. 25 would go between 20 and 30 at index 3, and 5 goes at the very front, index 0.",
            ),
            predict(
                'xs = [5, 1, 4, 2, 8]\n'
                'for j in range(len(xs) - 1):\n'
                '    if xs[j] > xs[j + 1]:\n'
                '        xs[j], xs[j + 1] = xs[j + 1], xs[j]\n'
                'print(xs)',
                ["[1, 4, 2, 5, 8]", "[1, 2, 4, 5, 8]", "[1, 5, 4, 2, 8]", "[1, 4, 5, 2, 8]"], 0,
                "This is one pass of bubble sort. The 5 keeps swapping right until it meets the 8, so the largest out-of-place value settles, but 4 and 2 still need another pass.",
            ),
            predict(
                'orders = [("Ravi", 2), ("Anu", 1), ("Joy", 2), ("Sam", 1)]\n'
                'print([name for name, day in sorted(orders, key=lambda o: o[1])])',
                ["['Anu', 'Sam', 'Ravi', 'Joy']", "['Anu', 'Sam', 'Joy', 'Ravi']", "['Sam', 'Anu', 'Ravi', 'Joy']", "['Anu', 'Ravi', 'Sam', 'Joy']"], 0,
                "Python's sort is stable: within day 1, Anu came before Sam in the input, and within day 2, Ravi before Joy. It doesn't sort ties by name unless the key says so.",
            ),
            scenario(
                "In an interview: \"Sort 10 million exam marks, each an integer from 0 to 100, in better than O(n log n).\" What do you propose?",
                ["Counting sort: count each of the 101 values, then write them back out, O(n + k)",
                 "Quick sort with a random pivot",
                 "Merge sort, because it's always O(n log n)",
                 "Bubble sort with an early-exit flag"], 0,
                "With only 101 possible values, counting needs no comparisons and runs in O(n + 101). Quick and merge sort are comparison sorts, which can't beat O(n log n) in the worst case; bubble sort is O(n²).",
            ),
            fill(
                "A results portal maps marks to grades. Cut-offs are 40 for C, 60 for B, 75 for A and 90 for A+. Fill the blank so this prints `F C A A+`.",
                """
                from bisect import bisect_left, bisect_right
                cutoffs = [40, 60, 75, 90]
                grades = ["F", "C", "B", "A", "A+"]
                def grade(mark):
                    return grades[____(cutoffs, mark)]
                print(grade(39), grade(40), grade(89), grade(90))
                """,
                ["bisect_right", "bisect_left", "len", "max"], 0,
                "A mark equal to a cut-off must move into the higher band, so it has to land after the equal cut-off: that's `bisect_right`. `bisect_left` would put exactly 40 in F and exactly 90 in A.",
                expect="F C A A+",
            ),
            order(
                "Arrange the lines to write insertion sort. It should print `[1, 3, 7, 9]`.",
                ["def insertion_sort(xs):",
                 "    for i in range(1, len(xs)):",
                 "        cur, j = xs[i], i - 1",
                 "        while j >= 0 and xs[j] > cur:",
                 "            xs[j + 1] = xs[j]",
                 "            j -= 1",
                 "        xs[j + 1] = cur",
                 "    return xs",
                 "print(insertion_sort([7, 3, 9, 1]))"],
                "Save the current item, shift every bigger item one slot right, then drop the saved item into the gap at `j + 1`. Moving `j -= 1` above the shift would copy the wrong neighbour.",
                expect="[1, 3, 7, 9]",
            ),
            review(
                "An AI wrote this binary search for a sorted list of train numbers. It works for most lookups but crashes for some. Which line is the problem?",
                'def find(xs, target):\n'
                '    lo, hi = 0, len(xs)\n'
                '    while lo <= hi:\n'
                '        mid = (lo + hi) // 2\n'
                '        if xs[mid] == target:\n'
                '            return mid\n'
                '        elif xs[mid] < target:\n'
                '            lo = mid + 1\n'
                '        else:\n'
                '            hi = mid - 1\n'
                '    return -1',
                ["Line 2: `hi` should be `len(xs) - 1`; a target bigger than every item makes `mid` reach `len(xs)` and raises IndexError",
                 "Line 4: `(lo + hi) // 2` can overflow for long lists",
                 "Line 3: it should be `lo < hi`, otherwise it never ends",
                 "Nothing is wrong"], 0,
                "With `lo <= hi`, the range must be inclusive, so `hi` starts at the last index. Here `lo` can climb to `len(xs)` and `xs[mid]` reads past the end. Python ints never overflow, so line 4 is fine.",
            ),
        ],
        hook=hook(
            picture="Finding a name in a printed phone directory, you never start at page one. You open the middle, see you've gone too far, and throw away half the book, again and again. That only works because the book is sorted. Sorting is the work done once so every later search is quick.",
            remember="Binary search needs sorted data and halves the range each step: O(log n). Good sorts are O(n log n).",
        ),
        skill="dsa-binary-search",
        docs="https://docs.python.org/3/howto/sorting.html",
    ),
    # ------------------------------------------------------------------ recursion and DP
    topic(
        "cr-recursion-dp", "Recursion, memoisation, dynamic programming and backtracking", "interview", 3, 7, 38,
        covers=[
            "base case plus a recursive case that shrinks the problem",
            "the call stack, depth and the recursion limit",
            "memoisation with functools.cache and lru_cache",
            "top-down (memoised recursion) vs bottom-up (table) DP",
            "Fibonacci and climbing stairs share one recurrence",
            "coin change: fewest coins, and number of ways",
            "longest common subsequence as a 2D table, at idea level",
            "space optimisation: keep only the last row or last two values",
            "backtracking: choose, explore, un-choose (subsets, permutations)",
            "N-queens: prune a branch the moment it breaks a rule",
            "how to spot a DP problem from the wording",
        ],
        brief=md("""
            - Recursion = a **base case** that stops, plus a **recursive case** on a smaller input. Default depth limit: 1000 frames.
            - **Memoisation**: cache each subproblem's answer. `@functools.cache` turns exponential Fibonacci into O(n).
            - **DP** = overlapping subproblems + reusing their answers. **Top-down**: recursion with a cache. **Bottom-up**: fill a table from the smallest case, no recursion.
            - Climbing stairs (1 or 2 steps at a time) is Fibonacci: `ways(n) = ways(n - 1) + ways(n - 2)`. Keep two variables for O(1) space.
            - **Coin change** (fewest coins): `dp[a] = min(dp[a], dp[a - c] + 1)` for each coin. Greedy can be wrong.
            - **LCS**: `dp[i][j]` is `dp[i-1][j-1] + 1` on a match, else the max of the cell above and the cell to the left.
            - **Backtracking**: choose, recurse, undo. Subsets (2^n), permutations (n!), N-queens with pruning.
            - Spot DP: "number of ways", "minimum", "maximum", "is it possible", with a choice at each step.
            - **Trap:** a memo as a default argument (`memo={}`) is shared by every call and leaks answers between test cases.
        """),
        deep=md("""
            Recursion is delegation: solve a smaller copy of the problem and trust it, then finish your part. Dynamic programming is noticing that you keep delegating the same job, and writing the answer down the first time.

            ### Recursion in one example
            ```python
            def digit_sum(n):
                if n < 10:                         # base case: stop
                    return n
                return n % 10 + digit_sum(n // 10)  # smaller input
            print(digit_sum(4096))  # 19
            ```
            Each call waits on the call stack until the smaller one returns, so recursion costs O(depth) memory, and past about 1000 frames Python raises `RecursionError`. The limit, why there's no tail-call optimisation, and turning recursion into a loop are covered in "Recursion, the call stack and memoisation". Here the focus is what interviews build on top.

            ### From exponential to linear
            ```python
            from functools import cache

            @cache
            def stairs(n):          # ways to climb n steps, 1 or 2 at a time
                if n <= 1:
                    return 1
                return stairs(n - 1) + stairs(n - 2)
            print(stairs(30))  # 1346269
            ```
            Without `@cache` this makes about 2.7 million calls, because `stairs(28)` is recomputed for `stairs(30)` and again for `stairs(29)`, and so on down. With the cache there are 31 distinct calls: O(n). That is the whole idea of DP: **overlapping subproblems** whose answers can be reused.

            ### Bottom-up
            ```python
            def stairs_table(n):
                a, b = 1, 1             # ways(0), ways(1)
                for _ in range(n - 1):
                    a, b = b, a + b
                return b
            ```
            Top-down is quicker to write once you have the recurrence and only computes the states it needs, but it uses the call stack. Bottom-up has no depth limit, and you can often keep only the last value or row: O(1) space here.

            ### Coin change
            ```python
            def min_coins(coins, amount):
                INF = float("inf")
                dp = [0] + [INF] * amount          # dp[a] = fewest coins for amount a
                for a in range(1, amount + 1):
                    for c in coins:
                        if c <= a:
                            dp[a] = min(dp[a], dp[a - c] + 1)
                return dp[amount] if dp[amount] != INF else -1
            print(min_coins([1, 5, 6, 9], 11))  # 2  (5 + 6)
            ```
            Greedy grabs 9 first and needs 9 + 1 + 1, three coins. DP tries every last coin. O(amount × coins) time.

            Counting the **number of ways** instead: `dp[0] = 1`, and `dp[a] += dp[a - c]`. Loop over coins on the outside and each combination is counted once (`ways([1, 2, 5], 5)` is 4). Put amounts on the outside and you count orders separately, so 1 + 2 and 2 + 1 become two ways.

            ### Longest common subsequence
            `dp[i][j]` is the LCS length of the first `i` characters of `a` and the first `j` of `b`. If `a[i-1] == b[j-1]`, extend the diagonal: `dp[i-1][j-1] + 1`. Otherwise drop one character from either string: `max(dp[i-1][j], dp[i][j-1])`. O(m × n) time. `"ABCBDAB"` and `"BDCABA"` give 4. Edit distance and "longest common substring" are close relatives with different cell rules.

            ### Backtracking
            ```python
            def subsets(items):
                out, path = [], []
                def go(i):
                    if i == len(items):
                        out.append(path[:])        # copy: path keeps changing
                        return
                    go(i + 1)                      # leave items[i] out
                    path.append(items[i])          # choose
                    go(i + 1)                      # explore
                    path.pop()                     # un-choose
                go(0)
                return out
            print(subsets(["a", "b"]))  # [[], ['b'], ['a'], ['a', 'b']]
            ```
            Permutations follow the same shape with a `used` set and give n! results. **N-queens** places one queen per row and skips any column or diagonal already attacked, tracked in three sets: columns, `r - c` and `r + c`. Cutting a branch the moment it breaks a rule is **pruning**, and it's what makes backtracking finish in time. When you only need the output, `itertools.combinations` and `itertools.permutations` already do it.

            ### Spotting DP
            - The question asks for a count of ways, a minimum or maximum, or whether something is possible.
            - You make a choice at each step: take or skip, which coin, which direction.
            - A brute-force recursion would call itself with the same arguments again and again.

            If you must list every solution, it's backtracking. If you need one number about all of them, it's usually DP.

            Use it when: the problem breaks into smaller copies of itself. Write the recurrence in words first ("ways to reach n = ways to reach n-1 plus n-2"), then the base cases, then choose top-down or bottom-up.
        """),
        interview=[
            card("What's the difference between memoisation and tabulation?",
                 "Memoisation is top-down: write the natural recursion and cache each result, computing only the states you reach. Tabulation is bottom-up: fill a table from the base cases upward in a loop. Same time complexity; tabulation avoids the call stack and makes it easy to keep only the last row.",
                 twists=["Which one can raise RecursionError on large inputs, and how would you avoid it without raising the limit?"]),
            card("Why is naive recursive Fibonacci slow?",
                 "Each call branches into two, and the same values are recomputed over and over, giving exponential time (roughly 1.6^n). Caching each `fib(k)` makes it O(n) time.",
                 twists=["Calling `fib(6)` with the naive version, how many times is `fib(2)` computed?"]),
            card("Why does a greedy approach fail for coin change?",
                 "Taking the biggest coin first can block a better combination. With coins 1, 5, 6, 9 and amount 11, greedy uses 9 + 1 + 1 (three coins) but 5 + 6 needs two. DP tries every possible last coin.",
                 twists=["With Indian coins of 1, 2, 5 and 10, greedy does give the fewest coins. What's different about these values?"]),
            card("How do you recognise that a problem needs DP?",
                 "It asks for a count, a minimum or maximum, or a yes/no about reaching a goal, and a choice at each step splits it into smaller versions of the same problem that overlap. If a brute-force recursion repeats the same arguments, cache them."),
            card("You append `path` to the results in a backtracking function and get a list of empty lists. Why?",
                 "Every result is the same list object, and backtracking pops it back to empty by the end. Append a copy, `path[:]` or `list(path)`, so each result is frozen at that moment.",
                 trap=True),
            card("What's the time complexity of generating all subsets and all permutations of n items?",
                 "Subsets: 2^n of them, each up to n long to copy, so O(n · 2^n). Permutations: n! of them, O(n · n!). Pruning can cut the real work but not the size of a full listing.",
                 twists=["Why can N-queens for n = 8 finish instantly even though 8^8 placements exist?"]),
        ],
        checks=[
            predict(
                'def count(coins, amount):\n'
                '    dp = [1] + [0] * amount\n'
                '    for a in range(1, amount + 1):\n'
                '        for c in coins:\n'
                '            if c <= a:\n'
                '                dp[a] += dp[a - c]\n'
                '    return dp[amount]\n'
                'print(count([1, 2], 4))',
                ["3", "5", "4", "8"], 1,
                "With amounts on the outer loop, every order counts separately: 1+1+1+1, 1+1+2, 1+2+1, 2+1+1 and 2+2. To count combinations (3 here), loop over coins on the outside.",
            ),
            predict(
                'def subsets(items):\n'
                '    out, path = [], []\n'
                '    def go(i):\n'
                '        if i == len(items):\n'
                '            out.append(path)\n'
                '            return\n'
                '        go(i + 1)\n'
                '        path.append(items[i])\n'
                '        go(i + 1)\n'
                '        path.pop()\n'
                '    go(0)\n'
                '    return out\n'
                'print(subsets([1, 2]))',
                ["[[], [2], [1], [1, 2]]", "[[], [], [], []]", "[[1, 2], [1, 2], [1, 2], [1, 2]]", "[[], [1], [2], [1, 2]]"], 1,
                "All four results are the same `path` object, and the last `pop` leaves it empty, so every entry shows `[]`. Appending `path[:]` saves a snapshot each time.",
            ),
            scenario(
                "A metro app wants to tell commuters the cheapest way to cover the days they'll travel this month using 1-day, 7-day and 30-day passes. How should the cost be computed?",
                ["DP over days: cost[d] = min of each pass's price plus the best cost before the pass started",
                 "Greedy: always buy whichever pass is cheapest per day",
                 "Sort the travel days and buy a 30-day pass if there are more than 10",
                 "BFS from the first travel day to the last"], 0,
                "Each choice of pass affects which later days are already covered, and the same \"best cost up to day d\" is reused by many choices: classic DP. Per-day price ignores gaps in travel, and fixed rules break on unusual schedules.",
            ),
            fill(
                "Fill the blank so this computes the longest common subsequence and prints `4`.",
                """
                def lcs(a, b):
                    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
                    for i in range(1, len(a) + 1):
                        for j in range(1, len(b) + 1):
                            dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else ____
                    return dp[-1][-1]
                print(lcs("AGGTAB", "GXTXAYB"))
                """,
                ["max(dp[i - 1][j], dp[i][j - 1])", "min(dp[i - 1][j], dp[i][j - 1])", "dp[i - 1][j - 1]", "0"], 0,
                "On a mismatch, the best answer drops one character from either string, so take the larger neighbour. Writing `0` gives the longest common *substring* rule, where a mismatch breaks the run.",
                expect="4",
            ),
            order(
                "Arrange the lines to find the fewest coins for an amount, bottom-up. It should print `2`.",
                ["def min_coins(coins, amount):",
                 "    dp = [0] + [float(\"inf\")] * amount",
                 "    for a in range(1, amount + 1):",
                 "        for c in coins:",
                 "            if c <= a:",
                 "                dp[a] = min(dp[a], dp[a - c] + 1)",
                 "    return dp[amount]",
                 "print(min_coins([1, 3, 4], 6))"],
                "The table starts with 0 coins for amount 0 and infinity everywhere else, then each amount tries every coin as the last one. 3 + 3 needs two coins; greedy would take 4 + 1 + 1.",
                expect="2",
            ),
            review(
                "An AI wrote this memoised coin-change solver. The first test passes, then later tests return wrong answers. What's wrong?",
                'def min_coins(coins, amount, memo={}):\n'
                '    if amount == 0:\n'
                '        return 0\n'
                '    if amount in memo:\n'
                '        return memo[amount]\n'
                '    best = float("inf")\n'
                '    for c in coins:\n'
                '        if c <= amount:\n'
                '            best = min(best, min_coins(coins, amount - c) + 1)\n'
                '    memo[amount] = best\n'
                '    return best',
                ["Line 1: `memo={}` is created once, so a call with different coins reuses answers cached for the old coins",
                 "Line 9: the recursive call must pass `memo`, otherwise nothing is cached",
                 "Line 6: `float(\"inf\")` can't be compared with ints",
                 "Nothing is wrong; memoisation makes it O(amount × coins)"], 0,
                "The default dict lives as long as the function, so `min_coins([1, 5], 10)` stores 2 for amount 10 and `min_coins([1], 10)` then returns 2 instead of 10. The cache key must include everything that changes the answer; use a fresh dict per call or `@cache` on an inner function.",
            ),
            review(
                "An AI wrote this to count ways to climb stairs taking 1 or 2 steps. `ways(3)` crashes with RecursionError. Why?",
                'def ways(n):\n'
                '    if n == 0:\n'
                '        return 1\n'
                '    return ways(n - 1) + ways(n - 2)',
                ["Line 2: only `n == 0` stops it; `ways(1)` calls `ways(-1)`, which skips past 0 and never stops",
                 "The recursion limit is too low; call `sys.setrecursionlimit(10**6)`",
                 "Line 4: it should multiply the two calls, not add them",
                 "A function can't call itself twice in one expression"], 0,
                "Stepping by 2 can jump over 0, so the base case must catch it: `if n < 0: return 0` or `if n <= 1: return 1`. Raising the limit only delays the crash, because the recursion never ends.",
            ),
        ],
        hook=hook(
            picture="You're deep in a long queue and want your position. You ask the person ahead, who asks the person ahead, until the first person says \"I'm 1\": the base case. Each answer travels back plus one. DP is pinning every answer on a notice board, so the next person to ask just reads it instead of asking all the way down the line.",
            remember="Recursion: shrink the problem and stop at a base case. DP: never solve the same subproblem twice.",
        ),
        skill="dsa-dp-basics",
        docs="https://docs.python.org/3/library/functools.html#functools.cache",
    ),
    # ------------------------------------------------------------------ patterns
    topic(
        "cr-patterns", "Common problem patterns, written the Python way", "interview", 3, 7, 35,
        covers=[
            "hash map lookups (two sum, seen sets)",
            "two pointers on a sorted list or string",
            "sliding window with a running count",
            "stack for matching brackets and next-greater problems",
            "binary search with bisect or by hand",
            "BFS with deque, DFS with recursion or a stack",
            "heap for top-k and merge problems",
            "prefix sums",
            "picking a pattern from the problem's wording",
        ],
        brief=md("""
            - **Hash map**: "find a pair", "seen before", "count" → a `dict` or `set` makes each lookup O(1).
            - **Two pointers**: sorted input or a palindrome check → `i` from the left, `j` from the right.
            - **Sliding window**: "longest/shortest substring or subarray with..." → grow `right`, shrink `left` while invalid.
            - **Stack**: brackets, undo, "next greater element" → a list with `append` and `pop`.
            - **Binary search**: sorted data or "minimum value that works" → `bisect` or a `lo`/`hi` loop.
            - **BFS** with `deque` for shortest steps in an unweighted graph; **DFS** for "explore everything".
            - **Heap**: "top k", "k-th largest", merging sorted lists → `heapq`.
            - **Prefix sums**: many range-sum questions → precompute running totals.
            - **Trap:** jumping to code before naming the pattern. Say which one fits and why, then write it.
        """),
        deep=md("""
            Most coding-round questions are a handful of patterns in different clothes. Spotting the pattern is the hard part; Python makes the code short once you have.

            ### Hash map: trade memory for speed
            ```python
            def two_sum(nums, target):
                seen = {}
                for i, x in enumerate(nums):
                    if target - x in seen:
                        return seen[target - x], i
                    seen[x] = i
            print(two_sum([3, 8, 4, 5], 9))  # (2, 3)
            ```
            Check before storing, so an element never pairs with itself.

            ### Two pointers
            Works when moving one end tells you something, which usually means the input is sorted:
            ```python
            def is_palindrome(s):
                s = [c.lower() for c in s if c.isalnum()]
                i, j = 0, len(s) - 1
                while i < j:
                    if s[i] != s[j]:
                        return False
                    i, j = i + 1, j - 1
                return True
            ```

            ### Sliding window
            "Longest substring without repeating characters":
            ```python
            def longest_unique(s):
                last, left, best = {}, 0, 0
                for right, ch in enumerate(s):
                    if last.get(ch, -1) >= left:
                        left = last[ch] + 1
                    last[ch] = right
                    best = max(best, right - left + 1)
                return best
            print(longest_unique("abcabcbb"))  # 3
            ```
            Each index enters and leaves the window once, so it's O(n) even though it looks like two loops.

            ### Stack
            Use a list. `stack[-1]` peeks, `stack.pop()` removes. For brackets, push openers and pop on a closer, checking they match. A "monotonic stack" keeps items in increasing or decreasing order to answer "next greater" in O(n).

            ### Binary search
            `bisect.bisect_left(xs, x)` finds where `x` would go in a sorted list. For "smallest capacity that works" problems, binary search on the answer itself: `lo, hi = min_possible, max_possible`, then test the middle with a helper `fits(mid)`.

            ### Graphs
            ```python
            from collections import deque
            def steps(graph, start, goal):
                q, seen = deque([(start, 0)]), {start}
                while q:
                    node, d = q.popleft()
                    if node == goal:
                        return d
                    for nxt in graph[node]:
                        if nxt not in seen:
                            seen.add(nxt)
                            q.append((nxt, d + 1))
                return -1
            ```
            Mark nodes as seen when you enqueue them, not when you pop them, or the same node can be queued many times.

            Recursive DFS is short but Python's default recursion limit is about 1000. For deep inputs, use an explicit stack.

            ### Heaps and prefix sums
            `heapq` is a min-heap. For the k largest, keep a heap of size k and `heappushpop`; or call `heapq.nlargest(k, xs)`. Prefix sums: `pre[i+1] = pre[i] + xs[i]`, then any range sum is `pre[j] - pre[i]` in O(1).

            ### Reading the wording
            "Sorted" suggests two pointers or binary search. "Contiguous" suggests a window or prefix sums. "Shortest path, unweighted" means BFS. "Top k" means a heap. "All combinations" means backtracking.

            Use it when: you've read the problem and listed the constraints. Name the pattern, state its complexity, then code it.
        """),
        interview=[
            card("How do you solve two-sum in O(n)?",
                 "Walk the list once with a dict from value to index. For each `x`, check whether `target - x` is already in the dict; if so, return both indexes, otherwise store `x`. Checking before storing stops an element pairing with itself.",
                 twists=["The input is already sorted and you must use O(1) extra space. What changes?"]),
            card("Why is the sliding-window solution O(n) when it has a loop inside a loop?",
                 "The left pointer only moves forward and never past the right one, so across the whole run it moves at most n times. Total work is about 2n, which is O(n).",
                 twists=["Name a case where the window's left edge must jump instead of stepping one at a time."]),
            card("In BFS, why mark a node as visited when you enqueue it rather than when you dequeue it?",
                 "If you mark on dequeue, the same node can be added to the queue many times by different neighbours before it's processed. That wastes time and memory and can blow up on dense graphs.",
                 trap=True),
            card("When would you use a heap instead of sorting?",
                 "When you need only the k smallest or largest items, or you keep adding items and need the current minimum. A size-k heap is O(n log k) versus O(n log n) for a full sort, and it works on streams."),
            card("Your recursive DFS crashes with RecursionError on a long chain. What do you do?",
                 "Rewrite it with an explicit stack (a list) so depth no longer uses the call stack. Raising the limit with `sys.setrecursionlimit` is a stopgap and can crash the interpreter on very deep inputs."),
        ],
        checks=[
            predict(
                'from collections import deque\n'
                'q = deque([1, 2, 3])\n'
                'q.append(4)\n'
                'q.appendleft(0)\n'
                'print(q.popleft(), q.pop(), list(q))',
                ["0 4 [1, 2, 3]", "1 4 [0, 2, 3]", "0 3 [1, 2, 4]", "4 0 [1, 2, 3]"], 0,
                "`appendleft` puts 0 at the front; `popleft` takes it back, and `pop` takes from the right end."),
            concept("The problem says: \"Given a sorted array, find two numbers that add up to the target, using O(1) extra space.\" Which pattern fits best?",
                    ["Two pointers from both ends", "Hash map of seen values", "Sliding window", "Breadth-first search"], 0,
                    "Sorted input plus O(1) space is the two-pointer signal: move the left pointer up if the sum is too small, the right one down if it's too big."),
            review("An AI wrote this BFS. It gives the right answer but is slow on big graphs. What's wrong?",
                   'def reachable(graph, start):\n    queue = [start]\n    seen = set()\n    while queue:\n        node = queue.pop(0)\n        seen.add(node)\n        for nxt in graph[node]:\n            if nxt not in seen:\n                queue.append(nxt)\n    return seen',
                   ["Lines 5-6: `pop(0)` is O(n) and nodes are marked seen too late, so they're queued repeatedly",
                    "Line 3: `seen` should be a list",
                    "Line 7: should iterate over `sorted(graph[node])`",
                    "Nothing is wrong"], 0,
                   "Use `deque.popleft()` and add to `seen` when you enqueue. Otherwise a node with many neighbours gets queued many times."),
        ],
        skill="dsa-two-pointers",
        docs="https://docs.python.org/3/library/collections.html#collections.deque",
    ),
    # ------------------------------------------------------------------ output traps
    topic(
        "cr-output-traps", "Output-prediction questions and how to work them out", "interview", 3, 5, 25,
        covers=[
            "[[0] * 3] * 3 shares one inner list",
            "default arguments evaluated once",
            "closures in a loop capture the variable, not the value",
            "is vs == on small ints and strings",
            "chained comparisons like 1 < 2 < 3 and False == False in [False]",
            "return inside finally overrides",
            "mutating a list while iterating over it",
            "+= on a list inside a tuple",
            "a method to trace any snippet step by step",
        ],
        brief=md("""
            - `[[0] * 3] * 3` makes three references to **one** row; changing `grid[0][0]` changes every row. Use `[[0] * 3 for _ in range(3)]`.
            - A default like `def f(x, acc=[])` is built once and shared by every call.
            - `[lambda: i for i in range(3)]`: every lambda sees the final `i`, so all return 2.
            - `is` checks identity. `256 is 256` may be `True` by caching; never rely on it. Use `==`.
            - `a < b < c` means `a < b and b < c`. So `False == False in [False]` is `True`.
            - `return` in `finally` replaces any earlier return or exception.
            - Removing items from a list while looping over it skips elements.
            - `t = ([1],); t[0] += [2]` raises `TypeError` **and** still changes the list.
            - **Trap:** guessing from what the code "means". Trace it line by line, writing each name's current object.
        """),
        deep=md("""
            "What does this print?" questions test whether you know Python's actual rules, not what the code looks like it should do. Most of them reuse the same few rules. Learn the rules and a way to trace, and you rarely get caught.

            ### A tracing method
            1. Write down each name and **which object** it points to, not just its value. Two names can point to one list.
            2. Note when expressions are evaluated: defaults at `def` time, loop variables at call time, comprehensions in their own scope.
            3. Step through line by line and update your notes. Don't skip "obvious" lines.

            ### Shared objects
            ```python
            grid = [[0] * 3] * 3
            grid[0][0] = 1
            print(grid)  # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
            ```
            The outer `* 3` copies references, not rows. `[0] * 3` is safe because ints are immutable; replacing an int rebinds a slot instead of changing a shared object.

            ### Late binding
            ```python
            fs = [lambda: i for i in range(3)]
            print([f() for f in fs])  # [2, 2, 2]
            ```
            Each lambda looks up `i` when it runs, and by then the loop has finished. Fix it by binding now: `lambda i=i: i`.

            ### Chained comparisons
            `x == y in z` is `x == y and y in z`. So `False == False in [False]` becomes `True and True`, which is `True`. With brackets, `(False == False) in [False]` asks whether `True` is in `[False]`, which is `False`. The same rule makes `1 < 3 > 2` `True`: it means `1 < 3 and 3 > 2`.

            ### finally wins
            ```python
            def f():
                try:
                    return "try"
                finally:
                    return "finally"
            print(f())  # finally
            ```
            A `return` in `finally` also swallows exceptions, which is why linters warn about it (and 3.14 adds a `SyntaxWarning`).

            ### The tuple that both fails and changes
            ```python
            t = ([1],)
            try:
                t[0] += [2]
            except TypeError:
                pass
            print(t)  # ([1, 2],)
            ```
            `+=` on a list calls `list.__iadd__`, which extends the list in place, then tries to store the result back into `t[0]`. The store fails because tuples are immutable, but the list was already changed.

            ### Mutating while iterating
            ```python
            xs = [1, 2, 2, 3]
            for x in xs:
                if x == 2:
                    xs.remove(x)
            print(xs)  # [1, 2, 3]
            ```
            Removing shifts the next item into the current index, and the loop's position moves past it. Build a new list instead: `[x for x in xs if x != 2]`.

            Use it when: any snippet question. Say the rule you're applying out loud; interviewers care about the reasoning as much as the answer.
        """),
        interview=[
            card("What does `[[0] * 3] * 3` create, and what's the bug?",
                 "A list holding three references to the same inner list. Changing one cell changes that column in every row. Use a comprehension, `[[0] * 3 for _ in range(3)]`, so each row is a new list.",
                 twists=["Why is `[0] * 3` safe when `[[0] * 3] * 3` isn't?"], trap=True),
            card("What does `[f() for f in [lambda: i for i in range(3)]]` return and why?",
                 "`[2, 2, 2]`. The lambdas close over the variable `i`, not its value at creation time. When they run, `i` is 2. Binding a default, `lambda i=i: i`, captures each value.",
                 twists=["Would the same happen with a generator expression that calls each lambda immediately?"], trap=True),
            card("What happens when `finally` contains a `return`?",
                 "It overrides the `try` block's return value and discards any exception in flight. That's why it's considered a bug and linters flag it.",
                 twists=["The `try` block raises `ValueError` and `finally` returns 0. What does the caller see?"]),
            card("Why does `t = ([1],); t[0] += [2]` both raise and change `t`?",
                 "`+=` first calls `list.__iadd__`, which extends the list in place, then assigns the result to `t[0]`. The assignment raises `TypeError` because tuples don't support item assignment, but the in-place change already happened.",
                 trap=True),
            card("Is `a is b` a reliable way to compare two numbers?",
                 "No. `is` compares identity. CPython caches small ints from -5 to 256 and some strings, so `is` can appear to work in tests and then fail for larger values. Always use `==` for values; keep `is` for `None` and sentinels."),
        ],
        checks=[
            predict(
                'grid = [[0] * 2] * 2\n'
                'grid[1][0] = 5\n'
                'print(grid)',
                ["[[5, 0], [5, 0]]", "[[0, 0], [5, 0]]", "[[5, 5], [0, 0]]", "Error: TypeError"], 0,
                "Both rows are the same list object, so the change shows in each."),
            predict(
                'def f():\n'
                '    try:\n'
                '        return 1\n'
                '    finally:\n'
                '        print("cleanup")\n'
                'print(f())',
                ["cleanup\n1", "1\ncleanup", "1", "cleanup"], 0,
                "`finally` runs before the function actually returns, so its print comes first. It has no `return` of its own, so 1 is kept."),
            predict(
                'print(1 < 3 > 2, (1 < 3) > 2)',
                ["True False", "False False", "True True", "Error: TypeError"], 0,
                "The first is chained: `1 < 3 and 3 > 2`. The second compares `True > 2`, and `True` is 1."),
            review("An AI wrote this to drop empty strings from a list in place. Which input breaks it?",
                   'def drop_empty(items):\n    for s in items:\n        if s == "":\n            items.remove(s)\n    return items',
                   ["Two empty strings in a row: the second one is skipped",
                    "A list with no empty strings: it raises ValueError",
                    "An empty list: it raises IndexError",
                    "Nothing breaks it"], 0,
                   "Removing shifts the next item into the current slot, and the loop moves past it. Use `items[:] = [s for s in items if s]`."),
        ],
        docs="https://docs.python.org/3/reference/expressions.html#comparisons",
    ),
    # ------------------------------------------------------------------ bitwise
    topic(
        "cr-bitwise", "Bitwise operators and bit tricks", "interview", 2, 4, 18,
        covers=[
            "&, |, ^, ~, << and >>",
            "bin(), int(s, 2) and int.bit_count()",
            "x & 1 for odd/even, x & (x - 1) clears the lowest set bit",
            "XOR to find the single unpaired number",
            "bitmasks for subsets",
            "~x is -x - 1 because Python ints are unbounded",
            "negative numbers and masking with & 0xFFFFFFFF",
        ],
        brief=md("""
            - `&` and, `|` or, `^` xor, `~` not, `<<` shift left (×2), `>>` shift right (floor ÷2).
            - `bin(10)` is `'0b1010'`; `int("1010", 2)` is 10; `(10).bit_count()` (3.10+) counts set bits: 2.
            - `x & 1` is 1 for odd numbers. `x & (x - 1)` drops the lowest set bit; it's 0 for powers of two (x > 0).
            - `a ^ a` is 0 and `a ^ 0` is `a`, so XOR-ing every number finds the one without a pair.
            - A mask from `0` to `2**n - 1` lists every subset of n items: bit i set means item i is in.
            - Python ints never overflow, so `~5` is `-6` and negatives have "infinite" leading 1s.
            - **Trap:** porting a 32-bit trick from C or Java. Mask with `& 0xFFFFFFFF` when you need fixed width.
        """),
        deep=md("""
            Bit questions come up less in Python interviews than in C++ ones, but a few classics appear often, and they test whether you understand how Python's integers differ.

            ### The operators
            ```python
            a, b = 0b1100, 0b1010
            print(a & b, a | b, a ^ b)    # 8 14 6
            print(1 << 4, 100 >> 2)        # 16 25
            ```
            `<<` multiplies by a power of two; `>>` floor-divides by one, so `-7 >> 1` is `-4`, matching `-7 // 2`.

            ### Classic tricks
            ```python
            def is_power_of_two(x):
                return x > 0 and x & (x - 1) == 0

            def single(nums):
                out = 0
                for n in nums:
                    out ^= n
                return out
            print(single([4, 1, 2, 1, 2]))  # 4
            ```
            Subtracting 1 flips the lowest set bit and every zero below it, so `x & (x - 1)` removes exactly that bit. XOR is its own inverse, and order doesn't matter, so pairs cancel.

            ### Subsets with masks
            ```python
            items = ["a", "b", "c"]
            for mask in range(1 << len(items)):
                print([items[i] for i in range(len(items)) if mask >> i & 1])
            ```
            This prints all 8 subsets. Precedence matters: `>>` binds tighter than `&`, so `mask >> i & 1` is `(mask >> i) & 1`. In Python, `&` also binds tighter than `==`, so `x & (x - 1) == 0` means `(x & (x - 1)) == 0`. C has it the other way round, a common bug when porting.

            ### Python ints are not 32-bit
            In C, `~5` is a fixed bit pattern. In Python, ints are arbitrary precision and act as if negatives had infinitely many leading 1s (two's complement, extended forever). So:

            - `~x == -x - 1` always.
            - `bin(-5)` is `'-0b101'`, not a 32-bit pattern.
            - A loop like `while x: x >>= 1` never ends for negative `x`, because `-1 >> 1` is still `-1`.

            When a problem says "treat as a 32-bit unsigned integer", mask: `x & 0xFFFFFFFF`. To turn a masked value back into a signed one: `x - (1 << 32) if x >= 1 << 31 else x`.

            ### Counting bits
            `int.bit_count()` (3.10+) counts ones; `int.bit_length()` gives how many bits the number needs. Before 3.10, `bin(x).count("1")` did the job.

            Use it when: flags and permissions, subset enumeration for small n (up to about 20), and the classic "single number" or "power of two" questions. For readable flag sets in real code, prefer `enum.Flag`.
        """),
        interview=[
            card("How do you check if a positive integer is a power of two?",
                 "`x > 0 and x & (x - 1) == 0`. A power of two has exactly one set bit, and subtracting 1 clears it while setting the bits below, so the AND is zero.",
                 twists=["Why is the `x > 0` part needed?"]),
            card("Every number appears twice except one. Find it in O(n) time and O(1) space.",
                 "XOR all the numbers together. `a ^ a` is 0 and XOR is commutative, so every pair cancels and the unpaired number is left.",
                 twists=["Now every number appears three times except one. Why doesn't plain XOR work any more?"]),
            card("What is `~5` in Python and why?",
                 "-6. Python ints act like two's complement with unlimited width, so `~x` is always `-x - 1`. There's no fixed 32-bit pattern unless you mask.",
                 trap=True),
            card("A C solution loops `while (x) x >>= 1;` to count bits. Why can this hang in Python?",
                 "For a negative `x`, right shift keeps the sign, so `-1 >> 1` is still `-1` and the loop never ends. Mask to a fixed width first or handle negatives separately."),
        ],
        checks=[
            predict("print(6 & 3, 6 | 3, 6 ^ 3, ~6)", ["2 7 5 -7", "2 7 5 -6", "3 7 4 -7", "2 9 5 249"], 0,
                    "110 & 011 = 010, | = 111, ^ = 101, and `~6` is `-6 - 1`."),
            predict("print((255).bit_count(), (8).bit_length(), -9 >> 1)", ["8 4 -5", "8 3 -4", "8 4 -4", "7 4 -5"], 0,
                    "255 has eight ones; 8 is 0b1000 (4 bits); right shift floors, so -9 >> 1 is -5."),
            review("An AI ported this from Java to count set bits. Which input makes it misbehave?",
                   'def count_bits(x):\n    n = 0\n    while x != 0:\n        n += x & 1\n        x >>= 1\n    return n',
                   ["Any negative number: the loop never ends",
                    "Zero: it returns 1",
                    "Powers of two: it's off by one",
                    "Nothing is wrong"], 0,
                   "Python ints keep their sign on shift, so a negative never reaches 0. Use `x.bit_count()` or mask with `& 0xFFFFFFFF` first."),
        ],
        docs="https://docs.python.org/3/reference/expressions.html#binary-bitwise-operations",
    ),
    # ------------------------------------------------------------------ python vs others
    topic(
        "cr-vs-other-languages", "Python compared with Java, C++ and JavaScript", "interview", 2, 4, 18,
        covers=[
            "dynamic but strong typing",
            "names refer to objects: 'pass by object reference'",
            "ints never overflow; / always gives a float",
            "no ++, no switch (but match), indentation is syntax",
            "interpreted to bytecode, with a GIL in CPython",
            "duck typing instead of interfaces",
            "when Python is the wrong choice",
        ],
        brief=md("""
            - Python is **dynamically** typed (types live on objects, not names) and **strongly** typed (`"3" + 4` raises, unlike JavaScript).
            - Arguments are passed by **object reference**: a function can mutate a list you pass, but rebinding the parameter doesn't affect the caller.
            - `int` has no size limit; `/` always returns a float; `//` floors toward negative infinity (Java and C truncate toward zero).
            - No `++` or `--`; use `+= 1`. `match` (3.10+) is pattern matching, not a C-style `switch`.
            - CPython compiles to bytecode and interprets it. The GIL limits CPU threads (a free-threaded build exists from 3.13).
            - Duck typing: if it has the method, it works. `Protocol` adds static checks.
            - **Trap:** saying Python is "pass by value" or "pass by reference". Neither describes it.
        """),
        deep=md("""
            Interviewers ask this to see whether you understand Python's model, not to start a language war. Anchor every answer in a concrete difference.

            ### Typing
            Python is dynamically typed: a name can point to an int now and a string later. It is also strongly typed: it won't silently convert between unrelated types.

            ```python
            x = 5
            x = "five"          # fine: names have no type
            print("3" + str(4))  # 34; "3" + 4 would raise TypeError
            ```
            JavaScript is dynamic and weak (`"3" + 4` is `"34"`). Java and C++ are static: the compiler checks types before the program runs. Type hints plus mypy give Python some of that checking without changing how it runs.

            ### Passing arguments
            Every value is an object, and names are references to objects. Calling a function binds parameter names to the same objects the caller passed:

            ```python
            def grow(xs):
                xs.append(4)    # mutates the caller's list
                xs = [0]        # rebinds the local name only
            nums = [1, 2, 3]
            grow(nums)
            print(nums)  # [1, 2, 3, 4]
            ```
            So "pass by object reference" (or "call by sharing") is the accurate phrase. It behaves like Java's object references, and unlike C++ references, where assigning to the parameter changes the caller's variable.

            ### Numbers
            Python ints grow as needed, so `2 ** 100` is exact and nothing overflows. That removes a class of bugs (like the mid-point overflow in binary search) but makes big-number work slower. Integer division differs too: `-7 // 2` is `-4` in Python, while `-7 / 2` in Java (ints) is `-3`.

            ### Syntax habits that don't carry over
            - Indentation defines blocks; there are no braces.
            - No `i++`. No `for (int i = 0; ...)`; use `for i in range(n)`.
            - No ternary `?:`; use `a if cond else b`.
            - `match` matches structure (types, sequences, mappings), not just constants.
            - `and`, `or`, `not` are words, and they return one of the operands rather than a bool.

            ### Execution and speed
            CPython compiles source to bytecode and runs it in a loop, so pure-Python number crunching is far slower than C++ or Java's JIT-compiled code. Teams get speed by pushing heavy work into C-backed libraries (NumPy, pandas), using PyPy, or rewriting hot spots in Rust or C. The GIL means one thread runs Python bytecode at a time, so threads help with I/O but not CPU work; multiprocessing or the free-threaded 3.13+ build lift that.

            ### When to choose something else
            Mobile apps, browser code, hard real-time or very low-latency systems, and places where a single static binary matters. Python wins on scripts, data and ML, back-end services and anything where developer time costs more than CPU time.

            Use it when: asked "why Python?" or "what surprised you coming from Java?". Give two or three concrete differences with a one-line example each.
        """),
        interview=[
            card("Is Python pass by value or pass by reference?",
                 "Neither. It passes object references: the parameter is a new name for the same object. Mutating that object is visible to the caller; rebinding the name is not.",
                 twists=["A function does `lst += [1]` on a parameter. Does the caller see it? What about `lst = lst + [1]`?"], trap=True),
            card("Python is dynamically typed. Is it weakly typed?",
                 "No, it's strongly typed. Types are checked at runtime and Python refuses implicit conversions between unrelated types, so `\"3\" + 4` raises `TypeError` instead of guessing."),
            card("What's `-7 // 2` in Python, and how does it differ from Java?",
                 "-4. Python's floor division rounds toward negative infinity; Java's integer division truncates toward zero and gives -3. `%` follows the same rule, so `-7 % 2` is 1 in Python and -1 in Java.",
                 twists=["You port a Java hash function that uses `%` on negative numbers. What changes?"]),
            card("Why is pure Python slower than Java for a tight numeric loop?",
                 "CPython interprets bytecode and every value is a heap object with dynamic dispatch, while Java's JIT compiles hot loops to machine code with primitive types. NumPy, PyPy or a compiled extension close the gap."),
        ],
        checks=[
            predict(
                'def f(xs):\n'
                '    xs += [3]\n'
                '    xs = [0]\n'
                'nums = [1, 2]\n'
                'f(nums)\n'
                'print(nums)',
                ["[1, 2, 3]", "[1, 2]", "[0]", "[0, 3]"], 0,
                "`+=` on a list mutates the shared object. The later rebinding only changes the local name."),
            predict("print(-7 // 2, -7 % 2, 2 ** 64)", ["-4 1 18446744073709551616", "-3 -1 18446744073709551616", "-4 -1 0", "-3 1 Error"], 0,
                    "Floor division goes down, the remainder takes the divisor's sign, and ints don't overflow."),
            concept("Which statement about Python is FALSE?",
                    ["Its ints can overflow at 2**63", "Names don't have types; objects do", "`\"3\" + 4` raises TypeError", "Indentation is part of the syntax"], 0,
                    "Python ints are arbitrary precision; they grow instead of overflowing."),
        ],
        docs="https://docs.python.org/3/faq/programming.html#how-do-i-write-a-function-with-output-parameters-call-by-reference",
    ),
    # ------------------------------------------------------------------ theory rapid fire
    topic(
        "cr-theory-rapid-fire", "Python theory questions interviews and exams love", "interview", 3, 6, 30,
        covers=[
            "interpreted vs compiled: bytecode and the Python Virtual Machine",
            "dynamic and strong typing",
            "keywords, soft keywords and identifier rules",
            "indentation as syntax",
            "namespaces and the LEGB rule",
            "mutable vs immutable types",
            "list vs tuple vs set vs dict",
            "shallow copy vs deep copy",
            "is vs ==",
            "*args and **kwargs",
            "decorators",
            "generators and yield",
            "the GIL",
            "memory management: reference counting and garbage collection",
            "PEP 8 and docstrings",
            "__init__ vs __new__",
            "__str__ vs __repr__",
            "pickling and unpickling",
            "monkey patching",
            "Python 2 vs Python 3",
        ],
        brief=md("""
            - **Interpreted or compiled?** Both: CPython compiles to **bytecode** (`.pyc`), then the **PVM** runs it.
            - **Typing:** dynamic (types live on objects) and strong (`"1" + 1` raises).
            - **Identifiers:** letters, digits, `_`, no leading digit, not one of the 35 **keywords**; `match`, `case`, `type`, `_` are soft keywords. **Indentation** is syntax.
            - **LEGB:** each **namespace** is searched in order: Local, Enclosing, Global, Built-in.
            - **Mutable:** list, dict, set. **Immutable:** int, str, tuple. A tuple is a fixed list; a set keeps unique items.
            - **Shallow copy** shares inner objects; **deep copy** copies them too. **`is`** same object, **`==`** equal value.
            - `*args` is a tuple of extra positionals, `**kwargs` a dict of extra keywords.
            - **Decorator** wraps a function; **generator** `yield`s values lazily, once.
            - **GIL:** one thread runs bytecode at a time. **Memory:** reference counting plus a cycle collector.
            - `__new__` creates, `__init__` sets up; `__repr__` is for developers, `__str__` for users.
            - **PEP 8**: the style guide. **Docstring**: the first string in a module, class or function.
            - **Pickling** turns objects into bytes; **monkey patching** changes code at runtime.
            - **Python 3:** `print()`, `5 / 2 == 2.5`, Unicode `str`. Python 2 ended in 2020.
            - **Trap:** "Python is purely interpreted." Say "compiled to bytecode, then interpreted".
        """),
        deep=md("""
            Theory rounds reward a crisp one-line answer, then one level deeper when asked. For each item below: the line to say, a small example, and the catch. Every item links to the full topic elsewhere on the roadmap.

            ### How Python runs
            - **Interpreted vs compiled.** CPython compiles a `.py` file to bytecode, caches it in `__pycache__/*.pyc`, and its virtual machine (the PVM, a loop in C) executes that bytecode. There's no machine-code step by default; PyPy adds a JIT, and CPython 3.13 ships an experimental one, off by default. `dis.dis(f)` shows the bytecode.
            - **Typing.** Dynamic: `x = 5` then `x = "five"` is fine. Strong: no silent conversion between unrelated types. Type hints are not enforced at runtime; mypy checks them.
            - **Memory management.** Objects live on a private heap. Each object counts its references and is freed the moment that count hits zero. Reference cycles (`a.me = a`) never reach zero, so a generational garbage collector finds and frees them. `sys.getrefcount` and `gc.collect()` let you look.
            - **The GIL.** A lock that lets one thread run Python bytecode at a time, which keeps reference counting simple. Threads still help with I/O, since waiting releases it; CPU-heavy work needs processes. A free-threaded build without the GIL exists from 3.13.

            ### Syntax
            - **Keywords** are reserved: `if`, `def`, `class`, `lambda`, `None`, `True`, `async` and so on (`keyword.kwlist`). Soft keywords are only special in their place, so `match = 3` is still legal.
            - **Identifiers** may use Unicode letters, digits and `_`, can't start with a digit, and are case-sensitive. By convention `_name` is internal, `__name` is mangled inside a class, `__name__` is reserved for Python.
            - **Indentation** replaces braces. Four spaces per level (PEP 8); inconsistent indents raise `IndentationError`, mixed tabs and spaces `TabError`.
            - **PEP 8**: `snake_case` functions and variables, `CapWords` classes, `UPPER_CASE` constants, spaces around operators. **Docstrings** (PEP 257) are the first statement in a module, class or function; they end up in `__doc__` and `help()`.

            ### Names and objects
            - **Namespaces and LEGB.** Each module, function call and class body has its own namespace. A name is looked up in the Local scope, then Enclosing functions, then Global (module), then Built-ins. `global` and `nonlocal` let you assign to an outer name.
            - **Mutable vs immutable.** You can change a list in place; "changing" a string builds a new one. Only hashable values can be dict keys or set members: a tuple qualifies only if everything inside it is hashable.
            - **list, tuple, set, dict.** `in` is O(n) on lists and tuples, O(1) on average for sets and dict keys. Tuples are fixed records and smaller; sets drop duplicates; dicts keep insertion order (guaranteed since 3.7).
            - **Shallow vs deep copy.**

            ```python
            import copy
            a = [[1, 2], [3]]
            s, d = copy.copy(a), copy.deepcopy(a)
            a[0].append(99)
            print(s[0], d[0])  # [1, 2, 99] [1, 2]
            ```
            The shallow copy is a new outer list holding the same inner lists.
            - **`is` vs `==`.** `is` compares identity, `==` calls `__eq__`. Use `is` only for `None` and sentinels; small-int and string caching make `is` look right in tests and fail later.

            ### Functions
            - **`*args`, `**kwargs`.** `def log(*args, **kwargs)` takes any call; `f(*xs, **opts)` unpacks at the call site. A bare `*` makes the following parameters keyword-only.
            - **Decorators.** `@timer` above `def f` means `f = timer(f)`. Use `functools.wraps` so the wrapper keeps `f`'s name and docstring.
            - **Generators.** A function with `yield` returns an iterator that pauses between values, so `sum(x * x for x in range(10**8))` uses almost no memory. It can be consumed only once.

            ### Classes
            - **`__new__` vs `__init__`.** `__new__` is called first and returns the new instance; `__init__` sets it up and returns `None`. Override `__new__` only for immutable subclasses (of `int`, `str`, `tuple`), caching or singletons.
            - **`__str__` vs `__repr__`.** `print` and `str()` use `__str__`, falling back to `__repr__`. The REPL, debuggers and containers use `__repr__`, which should be unambiguous, ideally like `Seat(7)`.
            - **Monkey patching.** Replacing an attribute of a class or module at runtime, such as `requests.get = fake_get`. Legitimate in tests (`unittest.mock.patch` does it and undoes it); in production it hides behaviour from anyone reading the original code.

            ### Data and versions
            - **Pickling.** `pickle.dumps(obj)` turns almost any Python object into bytes and `pickle.loads` rebuilds it. It's Python-only, and loading untrusted bytes can run arbitrary code. Use JSON for anything that crosses a trust boundary.
            - **Python 2 vs 3.** In 3, `print` is a function, `/` is true division (`5 / 2` is `2.5`), `str` is Unicode text and `bytes` is separate, `range` and `dict.keys()` are lazy views, and `input()` returns a string. Python 2 reached end of life on 1 January 2020.

            Use it when: viva voce, HR-plus-technical rounds and MCQ sections. Give the one-liner, then offer the example; stop when the interviewer moves on.
        """),
        interview=[
            card("Is Python interpreted or compiled?",
                 "Both, in steps. CPython compiles source to bytecode, caches it as `.pyc`, and its virtual machine interprets the bytecode. There's no ahead-of-time compile to machine code; PyPy adds a JIT.",
                 twists=["If Python is interpreted, what are the `.pyc` files in `__pycache__`, and when are they rebuilt?"]),
            card("What's the difference between mutable and immutable objects? Give examples.",
                 "A mutable object can change in place after creation (list, dict, set, bytearray). An immutable one can't (int, float, str, tuple, frozenset, bytes); any \"change\" makes a new object. Immutability is what lets an object be hashed and used as a dict key.",
                 twists=["`s = \"ab\"; s += \"c\"` works. If strings are immutable, what actually happened?", "Can a tuple always be used as a dict key?"], trap=True),
            card("When would you use a tuple instead of a list?",
                 "For a fixed record whose size and items shouldn't change: coordinates, a `(name, marks)` row, a function returning several values. It signals intent, can be a dict key if its items are hashable, and is slightly smaller.",
                 twists=["Why is `(1, 2, 3)` smaller in memory than `[1, 2, 3]`?"]),
            card("What's the difference between a shallow copy and a deep copy?",
                 "A shallow copy makes a new outer object that still refers to the same inner objects. A deep copy (`copy.deepcopy`) recursively copies the inner objects too, so changes to nested items don't leak.",
                 twists=["Is `b = a[:]` a shallow or a deep copy? What happens to `b` if you append to `a[0]`?"]),
            card("What's the difference between `is` and `==`?",
                 "`==` compares values by calling `__eq__`. `is` checks whether both names refer to the very same object. Use `is` for `None` and sentinels only.",
                 twists=["`a = 1000; b = 1000; print(a is b)` can print True in a script but False when typed line by line in the REPL. Why?"]),
            card("Explain the LEGB rule.",
                 "When Python looks up a name it checks the Local scope, then any Enclosing function scopes, then the Global (module) scope, then Built-ins, and uses the first match. Assigning to a name makes it local unless you declare it `global` or `nonlocal`.",
                 twists=["What do `global` and `nonlocal` each change, and why does `nonlocal` fail at module level?"]),
            card("What are `*args` and `**kwargs`?",
                 "`*args` gathers extra positional arguments into a tuple and `**kwargs` gathers extra keyword arguments into a dict. The names are convention; the stars do the work. The same stars unpack a sequence or dict at a call site.",
                 twists=["What does `def f(a, *, b)` mean, and what happens with `f(1, 2)`?"]),
            card("What is a decorator?",
                 "A callable that takes a function and returns a replacement, usually a wrapper that adds behaviour like timing, logging, caching or access checks. `@deco` above `def f` is shorthand for `f = deco(f)`.",
                 twists=["Why should a decorator's wrapper use `functools.wraps`, and what breaks if it doesn't?"]),
            card("What's the difference between a generator and a list?",
                 "A list holds every item in memory at once. A generator produces items one at a time when asked, keeping only its paused state, so it handles huge or endless sequences. It can be iterated only once and has no `len` or indexing.",
                 twists=["You loop over the same generator twice. What does the second loop do?"]),
            card("What is the GIL?",
                 "The Global Interpreter Lock in CPython lets only one thread execute Python bytecode at a time. I/O-bound threads still overlap because waiting releases the lock, but CPU-bound threads don't run in parallel; use multiprocessing, or the free-threaded build from 3.13.",
                 twists=["Does the GIL make `counter += 1` from several threads safe?"], trap=True),
            card("How does Python manage memory?",
                 "Objects live on a private heap. Reference counting frees an object as soon as nothing refers to it, and a generational garbage collector cleans up reference cycles that counting can't. Small objects come from a fast internal allocator.",
                 twists=["If reference counting already frees objects, why does Python need a garbage collector at all?"]),
            card("What's the difference between `__new__` and `__init__`?",
                 "`__new__` is called first, receives the class, and returns the new instance. `__init__` receives that instance and sets its attributes, returning `None`. You rarely override `__new__`.",
                 twists=["When would you need to override `__new__` instead of `__init__`?"]),
            card("What's the difference between `__str__` and `__repr__`?",
                 "`__repr__` is the unambiguous developer view, ideally code that recreates the object, used by the REPL and inside containers. `__str__` is the readable user view used by `print`, and falls back to `__repr__` if missing.",
                 twists=["A class defines only `__str__`. What does `print([obj])` show?"]),
            card("What is monkey patching? Give a legitimate use.",
                 "Changing a class, module or object at runtime, for example replacing a function with a fake. Tests use it to stub out network or time (`unittest.mock.patch` patches and restores automatically).",
                 twists=["Why can monkey patching in production code cause bugs that are hard to trace?"]),
        ],
        checks=[
            predict(
                'import copy\n'
                'cfg = {"name": "prod", "hosts": ["a", "b"]}\n'
                'shallow = copy.copy(cfg)\n'
                'deep = copy.deepcopy(cfg)\n'
                'cfg["hosts"].append("c")\n'
                'cfg["name"] = "dev"\n'
                'print(shallow["name"], len(shallow["hosts"]), len(deep["hosts"]))',
                ["prod 3 2", "dev 3 2", "prod 2 2", "dev 3 3"], 0,
                "The shallow copy has its own `name` slot, so rebinding `cfg[\"name\"]` doesn't reach it, but it shares the hosts list, which was mutated. The deep copy has its own list.",
            ),
            predict(
                'class Seat:\n'
                '    def __init__(self, no):\n'
                '        self.no = no\n'
                '    def __repr__(self):\n'
                '        return f"Seat({self.no})"\n'
                '    def __str__(self):\n'
                '        return f"seat {self.no}"\n'
                's = Seat(7)\n'
                'print(s, [s], f"{s!r}")',
                ["seat 7 [Seat(7)] Seat(7)", "seat 7 [seat 7] Seat(7)", "Seat(7) [Seat(7)] Seat(7)", "seat 7 [seat 7] seat 7"], 0,
                "`print` uses `__str__` for the object itself, but a list shows its items with `__repr__`. `!r` in an f-string asks for `__repr__` explicitly.",
            ),
            predict(
                'import keyword\n'
                'print("2nd".isidentifier(), "match".isidentifier(), keyword.iskeyword("match"), keyword.iskeyword("None"))',
                ["False True False True", "False False True True", "False True True True", "True True False False"], 0,
                "Identifiers can't start with a digit. `match` is a soft keyword, so it's still a valid name and `iskeyword` says False (`keyword.issoftkeyword` says True). `None` is a real keyword.",
            ),
            predict(
                'x = "global"\n'
                'def outer():\n'
                '    x = "enclosing"\n'
                '    def inner():\n'
                '        nonlocal x\n'
                '        x = "changed"\n'
                '    inner()\n'
                '    return x\n'
                'print(outer(), x)',
                ["changed global", "enclosing global", "changed changed", "Error: SyntaxError"], 0,
                "`nonlocal` makes `inner` assign to `outer`'s `x` (the E in LEGB), so `outer` returns \"changed\". The module's `x` is a different name and stays \"global\"; reaching it would need `global`.",
            ),
            scenario(
                "A teammate adds a \"restore your session\" feature to a Flask app: users upload a file and the server calls `pickle.loads(file.read())`. What do you tell them?",
                ["Unpickling untrusted bytes can run any code on the server; store JSON and validate it instead",
                 "It's fine if uploads are limited to 1 MB",
                 "Pickle files only work on the Python version that wrote them, so it's merely fragile",
                 "Switch to `copy.deepcopy`, which is safer than pickle"], 0,
                "A pickle can tell the loader to call any function while rebuilding objects, so a crafted upload is remote code execution. A size limit doesn't help. Pickles do carry protocol versions, but that's a minor issue next to the security hole.",
            ),
            fill(
                "Fill the blank so the function is a generator. It should print `[3, 2, 1] []`.",
                """
                def countdown(n):
                    while n > 0:
                        ____ n
                        n -= 1
                gen = countdown(3)
                print(list(gen), list(gen))
                """,
                ["yield", "return", "yield from"], 0,
                "With `yield`, each value is produced on demand, and once the generator is used up a second `list` gets nothing. `return n` ends after one step and returns 3, which `list()` can't iterate. `yield from` needs an iterable, not an int.",
                expect="[3, 2, 1] []",
            ),
            order(
                "Arrange the lines to write a decorator and apply it. It should print `HI ASHA`.",
                ["def shout(func):",
                 "    def wrapper(*args, **kwargs):",
                 "        return func(*args, **kwargs).upper()",
                 "    return wrapper",
                 "@shout",
                 "def greet(name):",
                 "    return f\"hi {name}\"",
                 "print(greet(\"asha\"))"],
                "The decorator defines a wrapper that calls the original and changes its result, then returns the wrapper. `@shout` must sit directly above `def greet`, which makes it `greet = shout(greet)`.",
                expect="HI ASHA",
            ),
            review(
                "An AI wrote this permission check for an admin dashboard. In tests it works; in production, real admins are locked out. What's wrong?",
                'def is_admin(user):\n'
                '    role = user["role"].strip()\n'
                '    return role is "admin"',
                ["Line 3: `is` checks identity; a string built at runtime is a different object, so use `==`",
                 "Line 2: `strip()` changes the original string in the dict",
                 "Line 3: strings can't be compared with `is`; it raises TypeError",
                 "Nothing is wrong; equal strings are always the same object"], 0,
                "Literals in tests are often interned, so `is` looks right there. A role read from a database and stripped at runtime is a new object with the same value. Python even emits a `SyntaxWarning` for `is` with a literal.",
            ),
            concept(
                "A legacy script contains `print 5 / 2`. What happens when you run it on Python 3?",
                ["SyntaxError: print is a function; `print(5 / 2)` then shows 2.5",
                 "It prints 2, as it did on Python 2",
                 "It prints 2.5",
                 "It prints `(5, 2)`"], 0,
                "Python 3 made `print` a function, so the statement form doesn't parse at all. Once fixed, `/` is true division in Python 3 and gives 2.5; Python 2 gave 2 for two ints.",
            ),
        ],
        hook=hook(
            picture="A theory round is a quiz show's quick-fire round. The host wants a crisp one-line answer, then pushes once to see if you know what's behind it. Learn each answer as three things you can say in a breath: one line, one tiny example, one catch. Stop when they move on.",
            remember="For every theory question: a one-line definition, a tiny example, then the catch.",
        ),
        docs="https://docs.python.org/3/faq/programming.html",
    ),
    # ------------------------------------------------------------------ talking through
    topic(
        "cr-solution-walkthrough", "Solving out loud: from question to tested code", "interview", 3, 4, 16,
        covers=[
            "clarify inputs, outputs and constraints first",
            "work one example by hand",
            "state a brute force and its complexity",
            "improve, then say the new complexity",
            "write clean code with good names",
            "test with normal, edge and tricky cases",
            "what to say when you're stuck",
            "using AI-generated code in take-home tasks honestly",
        ],
        brief=md("""
            - **Clarify**: input size, empty input, duplicates, negatives, sorted or not, what to return if there's no answer.
            - **Example**: work one small case by hand before coding.
            - **Brute force**: say it and its Big-O, even if you won't write it. It proves you can solve it.
            - **Improve**: name the pattern (hash map, window, heap...) and the new time and space cost.
            - **Code**: clear names, small helpers, no clever one-liners you can't explain.
            - **Test**: run your example, then edge cases (empty, one item, all same) by tracing the code.
            - **Stuck?** Say what you're trying and why it fails. Interviewers often hint when they can see your thinking.
            - **Trap:** coding in silence for ten minutes. The interviewer grades the process, not just the final answer.
        """),
        deep=md("""
            A correct solution delivered in silence often scores lower than a near-correct one explained well. Interviewers are judging how you'd work on their team: do you ask about requirements, weigh trade-offs and check your work?

            ### 1. Clarify (2-3 minutes)
            Repeat the problem in your own words, then ask:
            - How big can the input be? (10^3 allows O(n²); 10^5 usually needs O(n log n) or better.)
            - Can it be empty? Can values be negative, repeated or `None`?
            - What should I return if there's no answer: `-1`, `None`, or raise?
            - Is the input sorted? May I modify it?

            Write the answers as a comment so you don't forget them.

            ### 2. Example and brute force
            Take a small input and solve it by hand. This often reveals the pattern. Then say the brute force: "Check every pair, O(n²) time, O(1) space." You don't have to code it, but naming it gives you a fallback.

            ### 3. Improve
            Ask what the brute force repeats. "I'm searching for `target - x` again and again; a set makes that O(1)." Then state the new costs: "O(n) time, O(n) space." If there's a trade-off (memory for speed), say which you'd choose and why.

            ### 4. Code
            ```python
            def longest_streak(nums: list[int]) -> int:
                values = set(nums)
                best = 0
                for n in values:
                    if n - 1 not in values:          # n starts a run
                        length = 1
                        while n + length in values:
                            length += 1
                        best = max(best, length)
                return best
            ```
            Narrate as you write: "I only start counting at the beginning of a run, so each number is visited at most twice." Use names like `values` and `length` instead of `s` and `c`. Type hints are a nice touch and cost seconds.

            ### 5. Test
            Trace your example through the code, then try:
            - empty input → 0
            - one element → 1
            - duplicates, like `[1, 2, 2, 3]` → 3
            - negatives or the largest allowed values

            Finding your own bug is a plus, not a minus. Say "Let me check the empty case" and fix it calmly.

            ### When you're stuck
            Say what you know: "Sorting would make this easy but costs n log n; can I do better?" Ask whether a hint is OK. Silence is the only truly bad move.

            ### Take-home tasks and AI tools
            Many companies now allow AI assistants in take-homes or ask how you used them. Be open about it, and make sure you can explain every line: expect follow-up questions on why the code works, its edge cases and how you'd change it. Reviewing AI output critically (like the "An AI wrote this" checks on this site) is exactly the skill they're looking for.

            Use it when: every live coding round. Practise out loud alone; it feels odd at first and becomes natural fast.
        """),
        interview=[
            card("What questions should you ask before coding?",
                 "Input size and limits, edge cases (empty, duplicates, negatives), whether input is sorted or can be modified, and what to return when there's no valid answer. The answers decide which approach is acceptable.",
                 twists=["The interviewer says \"assume whatever you like\". What do you do?"]),
            card("Why mention a brute-force solution you won't write?",
                 "It shows you can solve the problem at all, gives a baseline complexity to beat, and is a fallback if time runs out. It also makes the optimisation easier to explain: you're removing a specific repeated cost."),
            card("You realise mid-way that your approach is wrong. What now?",
                 "Say so plainly, explain what breaks it (ideally with an input), and propose the fix or a new approach. Catching your own mistake is a positive signal; hiding it isn't.",
                 twists=["You have five minutes left and the optimal solution half-written. Finish it, or switch to the brute force?"]),
            card("How would you test a function in an interview with no test runner?",
                 "Trace your worked example through the code line by line, then try edge cases: empty input, one element, all equal, the largest values. Say expected outputs before tracing so you can't fool yourself."),
        ],
        checks=[
            concept("The input can have up to 100,000 items. Which time complexity should you aim for?",
                    ["O(n log n) or better", "O(n²) is fine", "O(2^n)", "It doesn't matter in Python"], 0,
                    "10^5 squared is 10^10 operations, far too slow. O(n) or O(n log n) runs in well under a second."),
            concept("You've written a solution and the interviewer says nothing. What's the best next step?",
                    ["Trace your example and edge cases through it out loud", "Ask if you passed", "Start optimising the code style", "Wait for them to speak"], 0,
                    "Testing your own code is part of the round. It often finds a bug before they have to point it out."),
            review("An AI wrote this solution in a take-home. Before submitting, which check would catch its bug?",
                   'def average_rating(ratings):\n    return sum(ratings) / len(ratings)',
                   ["Calling it with an empty list: it raises ZeroDivisionError",
                    "Calling it with floats: `sum` only works on ints",
                    "Calling it with one item: it returns 0",
                    "Nothing is wrong"], 0,
                   "Edge-case testing catches this immediately. Decide with the interviewer what an empty input should return."),
        ],
        docs="https://docs.python.org/3/library/doctest.html",
    ),
]
