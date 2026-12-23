import textwrap

from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 3,
    "id": "algo-linked-lists",
    "title": "Linked lists",
    "goal": "Manipulate pointers in linked lists without losing nodes.",
}

TOPICS = []

# Shared Python helpers repeated inside snippets (each snippet must run on its own).
_PY_LIST = '''class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def build(vals):
    head = None
    for v in reversed(vals):
        head = Node(v, head)
    return head

def show(head):
    out = []
    while head:
        out.append(str(head.val))
        head = head.next
    return " ".join(out)
'''
_PY_LIST = textwrap.indent(_PY_LIST, " " * 12)  # matches the snippet indentation so md() dedents both together

TOPICS.append(topic(
    "algo-ll-basics", "Singly and doubly linked lists", "core", 3, 5, 22,
    covers=[
        "Nodes and pointers: a list is a pointer to its head",
        "Traversal, insertion and deletion by rewiring pointers",
        "Dummy (sentinel) head nodes remove head special cases",
        "Reversing a list iteratively (O(1) space) and recursively (O(n) stack)",
        "Doubly linked lists, O(1) delete of a known node, LRU caches",
        "Arrays vs linked lists: access, splicing, cache locality",
        "Deleting a node when you only hold that node (and why the tail fails)",
    ],
    brief=md("""
        - A **node** holds a value and a `next` pointer. The list is a pointer to the first node, the **head**; `None` ends it.
        - **Traversal:** `while cur: ...; cur = cur.next`. No indexing: reaching the k-th node costs O(k).
        - **Insert or delete** next to a node you hold is O(1): rewire two pointers. Deleting needs the node **before** the target.
        - A **dummy head** placed in front of the real head means the head is never special. Return `dummy.next` at the end.
        - **Reverse** with three pointers `prev, cur, nxt`: O(n) time, O(1) space. The recursive version uses O(n) stack.
        - **Doubly linked:** a `prev` pointer lets a node you hold unlink itself in O(1). LRU cache = hash map + doubly linked list.
        - Arrays win on random access and cache locality; lists win on O(1) splicing at a known spot.
        - **Trap:** setting `cur.next = prev` before saving `cur.next` throws away the rest of the list.
    """),
    deep=md("""
        ### What a list really is
        Each node is a separate object somewhere in memory. Node 1 doesn't sit next to node 2; it stores node 2's address. Lose that address and node 2 onwards is unreachable (Python and Java collect it; C++ leaks it).

        ```python
        class Node:
            def __init__(self, val, next=None):
                self.val, self.next = val, next

        head = Node(1, Node(2, Node(3)))   # 1 -> 2 -> 3 -> None
        cur = head
        while cur:                          # O(n) walk
            print(cur.val, end=" ")         # 1 2 3
            cur = cur.next
        ```

        ### Insert and delete: rewire, in the right order
        Insert `x` after node `p`: first point the new node at `p.next`, then point `p` at the new node. Doing it the other way round loses everything after `p`.

        ```python
        p.next = Node(x, p.next)      # insert after p, O(1)
        p.next = p.next.next          # delete the node after p, O(1)
        ```

        Deleting needs the node **before** the target, which is why "delete value 7" is O(n): you must walk to find its predecessor.

        ### Dummy heads
        Removing the head is a different case from removing any other node, because there is no predecessor. A **dummy** node in front gives every real node a predecessor:

        ```python
        def remove_all(head, target):
            dummy = Node(0, head)
            cur = dummy
            while cur.next:
                if cur.next.val == target:
                    cur.next = cur.next.next   # don't advance: the new next may match too
                else:
                    cur = cur.next
            return dummy.next
        ```

        Use a dummy whenever the head might change: deleting, merging, partitioning, inserting into a sorted list.

        ### Reversing: the most asked list question
        Walk once, flipping each `next` to point backwards. Save the next node **before** you overwrite the pointer.

        ```python
        def reverse(head):
            prev, cur = None, head
            while cur:
                nxt = cur.next       # 1. save the rest
                cur.next = prev      # 2. flip
                prev = cur           # 3. advance prev
                cur = nxt            # 4. advance cur
            return prev              # new head
        ```

        ```cpp
        ListNode* reverse(ListNode* head) {
            ListNode *prev = nullptr, *cur = head;
            while (cur) {
                ListNode* nxt = cur->next;
                cur->next = prev;
                prev = cur;
                cur = nxt;
            }
            return prev;
        }
        ```

        ```java
        ListNode reverse(ListNode head) {
            ListNode prev = null, cur = head;
            while (cur != null) {
                ListNode nxt = cur.next;
                cur.next = prev;
                prev = cur;
                cur = nxt;
            }
            return prev;
        }
        ```

        Recursive version: reverse the rest, then hook the current node onto its end.

        ```python
        def reverse_rec(head):
            if head is None or head.next is None:
                return head
            new_head = reverse_rec(head.next)
            head.next.next = head    # the old next now points back at us
            head.next = None
            return new_head
        ```

        It is elegant but uses O(n) stack. CPython's default recursion limit is 1000, so a 10⁵-node list raises `RecursionError`; in C++ and Java a deep enough list overflows the stack. Say this in an interview and offer the iterative one.

        ### Doubly linked lists
        Each node has `prev` and `next`. With **sentinels** at both ends (a dummy head and a dummy tail), unlinking a node you hold is four pointer writes with no special cases:

        ```python
        node.prev.next = node.next
        node.next.prev = node.prev
        ```

        This is why an **LRU cache** is a hash map (key → node) plus a doubly linked list (recency order): find in O(1), move to the front in O(1), evict from the back in O(1). Real versions: Python's `OrderedDict`, Java's `LinkedHashMap` (with access order), C++ `std::list` plus `unordered_map`. Library lists: `std::forward_list` (singly), `std::list` and `java.util.LinkedList` (doubly). Python's `collections.deque` is a doubly linked list of fixed-size blocks.

        ### Arrays vs linked lists

        | Operation | Dynamic array | Linked list |
        |---|---|---|
        | k-th element | O(1) | O(k) |
        | insert/delete at front | O(n) | O(1) |
        | append at end | O(1) amortised | O(1) with a tail pointer |
        | insert at a node you hold | O(n) shifting | O(1) |
        | memory | contiguous, cache-friendly | a pointer per node, scattered |

        In practice a `vector` / `ArrayList` usually beats a list even for middle inserts, because finding the spot in a list is O(n) cache misses while shifting an array is a fast memory move. Lists shine when you already hold the node: LRU caches, OS scheduler queues, memory allocator free lists, undo history.

        ### Deleting with only the node
        Given just a node (not the head), copy the next node's value in and skip the next node: `node.val = node.next.val; node.next = node.next.next`. It can't delete the tail, and it changes which object holds which value, so anyone keeping a reference to the old next node now holds a detached node.

        Use it when: you need O(1) splicing at positions you already hold. For "a sequence of things", reach for an array first.
    """),
    interview=[
        card("Reverse a singly linked list. What's the complexity?",
             "Walk once with `prev`, `cur` and `nxt`: save `cur.next`, point `cur.next` at `prev`, then advance both. Return `prev`. O(n) time, O(1) space; the recursive version is O(n) stack.",
             twists=["Reverse only the nodes from position m to n, in one pass.",
                     "Your recursive reversal works in tests but crashes on a 100,000-node list in Python. Why?"]),
        card("Why do linked list solutions so often start with a dummy node?",
             "The head has no predecessor, so deleting or replacing it needs a special case. A dummy in front gives every real node a predecessor; return `dummy.next` at the end.",
             twists=["Delete every node with value x. Which input breaks a version without a dummy?"]),
        card("You get only a pointer to a node in the middle of a singly linked list, not the head. Delete it.",
             "Copy the next node's value into this one and unlink the next node. It fails for the tail, and it is not a true delete: references to the old next node now point at a detached node.",
             twists=["Which node can this trick never delete, and why?"], trap=True),
        card("When would you choose a linked list over an array?",
             "When you hold node references and need O(1) insert, delete or move at those spots: LRU caches, free lists, schedulers. For general sequences arrays win because of O(1) indexing and cache locality.",
             twists=["Why does a vector often beat a list even for inserting in the middle?"]),
        card("Why does an LRU cache use a doubly linked list and not a singly linked one?",
             "Moving or evicting a node you found through the hash map needs its predecessor. A `prev` pointer gives it in O(1); a singly linked list would need an O(n) walk.",
             twists=["What would the sentinel head and tail save you in that implementation?"]),
    ],
    checks=[
        predict(_PY_LIST + """
            head = build([1, 2, 3])
            head = Node(0, head)
            head.next.next = Node(9, head.next.next)
            print(show(head))
            """, ["0 1 9 2 3", "0 9 1 2 3", "0 1 2 9 3", "9 0 1 2 3"], 0,
                "`head.next` is 1, so the new 9 goes after 1 and points at the old 2."),
        predict(_PY_LIST + """
            def reverse(head):
                prev, cur = None, head
                while cur:
                    nxt = cur.next
                    cur.next = prev
                    prev, cur = cur, nxt
                return prev

            print(show(reverse(build([1, 2, 3, 4]))), "|", show(reverse(build([7]))), "|", show(reverse(None)))
            """, ["4 3 2 1 | 7 |", "4 3 2 1 | 7 | None", "1 2 3 4 | 7 |", "Error: AttributeError"], 0,
                "A one-node list reverses to itself and an empty list stays empty, so `show` returns an empty string."),
        predict(_PY_LIST + """
            def remove_all(head, target):
                dummy = Node(0, head)
                cur = dummy
                while cur.next:
                    if cur.next.val == target:
                        cur.next = cur.next.next
                    else:
                        cur = cur.next
                return dummy.next

            print(show(remove_all(build([5, 5, 1, 5, 5, 2]), 5)))
            """, ["1 2", "5 1 2", "1 5 2", "5 1 5 2"], 0,
                "The dummy makes the leading 5s ordinary, and not advancing after a delete catches back-to-back 5s."),
        review("An AI wrote this reversal. What's wrong?", """
            def reverse(head):
                prev, cur = None, head
                while cur:
                    nxt = cur.next
                    cur.next = prev
                    prev = cur
                    cur = nxt
                return cur
            """, ["Line 8: it returns `cur`, which is always None here; it should return `prev`",
                  "Line 5: the pointer is flipped before the next node is saved",
                  "Line 3: the loop should be `while cur.next`",
                  "Nothing is wrong"], 0,
             "The loop only stops when `cur` is None, so `prev` holds the new head. Line 4 already saved the next node."),
        review("An AI wrote this to remove every node equal to `val`. Which input breaks it?", """
            def remove(head, val):
                cur = head
                while cur and cur.next:
                    if cur.next.val == val:
                        cur.next = cur.next.next
                    cur = cur.next
                return head
            """, ["[2, 2, 3] with val 2: the head is never checked and the second 2 is skipped after a delete",
                  "[1, 3] with val 2: it crashes when nothing matches",
                  "[] with val 2: it crashes on an empty list",
                  "Nothing breaks it"], 0,
             "It never tests the head, and it advances right after deleting, so a second match in a row survives. A dummy node and 'advance only when you didn't delete' fix both."),
        concept("Your list has 10⁶ nodes. What does reading the 500,000th value cost?",
                ["O(n): you must follow 499,999 `next` pointers", "O(1), like an array", "O(log n) with binary search", "O(1) amortised"], 0,
                "Nodes aren't contiguous, so there's no address arithmetic. You walk from the head."),
        fill("Complete the reversal loop so it prints `3 2 1`.", _PY_LIST + """
            head = build([1, 2, 3])
            prev, cur = None, head
            while cur:
                nxt = cur.next
                cur.next = prev
                prev = cur
                ____
            print(show(prev))
            """, ["cur = nxt", "cur = cur.next", "cur = None", "break"], 0,
             "`cur.next` was just overwritten to point backwards, so only the saved `nxt` leads forward.", expect="3 2 1"),
        order("Put the lines of an iterative reversal in order.", [
            "def reverse(head):",
            "    prev, cur = None, head",
            "    while cur:",
            "        nxt = cur.next",
            "        cur.next = prev",
            "        prev = cur",
            "        cur = nxt",
            "    return prev",
        ], "Save, flip, advance prev, advance cur. Any other order inside the loop loses nodes or makes a self-loop."),
        scenario("You're building the 'recently played' list for a music app: playing a song moves it to the front, and when the list is full the least recent song is dropped. Each action must be O(1). What do you use?",
                 ["A hash map from song id to a node in a doubly linked list", "A Python list, moving songs with `remove` and `insert(0, ...)`",
                  "A singly linked list alone", "A sorted array of timestamps"], 0,
                 "The map finds the node in O(1); `prev`/`next` let you unlink it and push it to the front in O(1); the tail is the eviction candidate. That's an LRU cache."),
        predict("""
            std::list<int> l{1, 2, 3, 4};
            auto it = std::next(l.begin(), 2);
            l.erase(it);
            l.push_front(0);
            for (int x : l) std::cout << x << " ";
            """, ["0 1 2 4", "0 1 3 4", "1 2 4 0", "0 2 3 4"], 0,
                "`std::list` is doubly linked: erasing through an iterator and pushing at the front are both O(1). `next(begin, 2)` points at 3.", lang="cpp"),
        predict("""
            LinkedList<Integer> q = new LinkedList<>(List.of(1, 2, 3));
            q.addFirst(0);
            q.removeLast();
            q.add(1, 9);
            System.out.println(q);
            """, ["[0, 9, 1, 2]", "[9, 0, 1, 2]", "[0, 1, 9, 2]", "[0, 9, 1, 2, 3]"], 0,
                "Java's LinkedList is doubly linked. `add(1, 9)` must walk to index 1 first, which is O(n) in general.", lang="java"),
        concept("You're handed only a pointer to a node and told to delete it from a singly linked list. Which node can't be deleted by copying the next node's value?",
                ["The tail", "The head", "The second node", "Any node with a duplicate value"], 0,
                "The trick copies from `node.next`. The tail has no next node, and you can't reach its predecessor without the head."),
    ],
    hook=hook(
        "A linked list is a treasure hunt. Each clue only tells you where the next clue is hidden, so reaching clue 7 means following clues 1 to 6, and if you tear up a clue before reading where it points, the rest of the hunt is lost.",
        "Save next before you change it. A dummy node makes the head ordinary.",
    ),
))

TOPICS.append(topic(
    "algo-ll-patterns", "Fast/slow pointers and classic list problems", "interview", 3, 6, 32,
    covers=[
        "Middle of the list with slow and fast pointers (first vs second middle)",
        "Cycle detection with Floyd's algorithm, the cycle start and why the maths works",
        "Merging two sorted lists with a dummy and a tail pointer",
        "Removing the nth node from the end in one pass (gap of n)",
        "Reversing in groups of k, leaving a short last group alone",
        "Copying a list with random pointers: hash map or interleaving",
    ],
    brief=md("""
        - **Fast/slow:** slow moves 1, fast moves 2; when fast runs out, slow is at the middle. `while fast and fast.next` gives the second middle of an even list.
        - **Floyd:** in a cycle, fast catches slow inside it. Then move one pointer back to the head and step both by 1: they meet at the cycle start. O(n) time, O(1) space.
        - **Merge sorted lists:** dummy plus `tail`, take the smaller head, attach the leftover. O(n + m), no new nodes.
        - **Nth from end:** put `lead` n steps ahead of `trail`, then move both. Start both at a dummy so removing the head works.
        - **Reverse in groups of k:** check k nodes exist, reverse them, link the previous tail to the new head.
        - **Random-pointer copy:** map old → new (O(n) space), or weave copies in as A → A' → B → B' (O(1) extra).
        - **Trap:** forgetting the dummy, so `n == length` or an empty list crashes.
    """),
    deep=md("""
        ### Middle: two speeds
        Fast covers twice the distance, so when it falls off the end, slow is halfway.

        ```python
        def middle(head):
            slow = fast = head
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
            return slow      # 1..5 -> 3, 1..6 -> 4 (second middle)
        ```

        Use `while fast.next and fast.next.next` when you want the first middle (needed to split a list into two halves for merge sort, so the left half isn't empty).

        ### Floyd's cycle detection
        If there's no cycle, fast hits `None`. If there is, both pointers end up circling it, and fast gains one node per step, so the gap shrinks by exactly one each step and they must land on the same node.

        **Finding the start.** Say the head is `a` steps from the cycle start, they meet `b` steps into the cycle, and the cycle has length `c`. Slow walked `a + b`; fast walked twice that, which is `a + b` plus some whole laps `k·c`. So `a + b = k·c`, which means `a = k·c − b`. Walking `a` steps from the meeting point therefore lands exactly on the start, the same as walking `a` steps from the head.

        ```python
        def cycle_start(head):
            slow = fast = head
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
                if slow is fast:                 # met inside the cycle
                    slow = head
                    while slow is not fast:
                        slow, fast = slow.next, fast.next
                    return slow
            return None
        ```

        Cycle length: from the meeting point, walk one pointer round until it returns, counting steps. The same algorithm finds the repeated number in an array of n + 1 values from 1..n without changing it: treat `i → nums[i]` as a list; the duplicate is the cycle start.

        Why speeds 1 and 2? With 1 and 3 the gap changes by two per step; in an even-length cycle with an odd starting gap they never land on the same node.

        ### Merge two sorted lists
        Splice existing nodes; never copy values.

        ```python
        def merge(a, b):
            dummy = tail = Node(0)
            while a and b:
                if a.val <= b.val:               # <= keeps it stable
                    tail.next, a = a, a.next
                else:
                    tail.next, b = b, b.next
                tail = tail.next
            tail.next = a or b                   # one list is used up
            return dummy.next
        ```

        ```cpp
        ListNode* merge(ListNode* a, ListNode* b) {
            ListNode dummy(0);
            ListNode* tail = &dummy;
            while (a && b) {
                if (a->val <= b->val) { tail->next = a; a = a->next; }
                else                  { tail->next = b; b = b->next; }
                tail = tail->next;
            }
            tail->next = a ? a : b;
            return dummy.next;
        }
        ```

        ```java
        ListNode merge(ListNode a, ListNode b) {
            ListNode dummy = new ListNode(0), tail = dummy;
            while (a != null && b != null) {
                if (a.val <= b.val) { tail.next = a; a = a.next; }
                else                { tail.next = b; b = b.next; }
                tail = tail.next;
            }
            tail.next = (a != null) ? a : b;
            return dummy.next;
        }
        ```

        Merging **k** lists: a min-heap of the k heads gives O(N log k); merging pairs in rounds gives the same bound. Merging one by one is O(N·k).

        ### Remove the nth node from the end
        Keep a gap of n between two pointers, then slide them together.

        ```python
        def remove_nth(head, n):
            dummy = Node(0, head)
            lead = trail = dummy
            for _ in range(n):
                lead = lead.next
            while lead.next:
                lead, trail = lead.next, trail.next
            trail.next = trail.next.next         # trail sits just before the target
            return dummy.next
        ```

        Without the dummy, `n == length` (remove the head) needs its own branch.

        ### Reverse in groups of k
        For each group: find the k-th node (stop if there are fewer than k), remember the node after it, reverse the group so its first node points to that node, then hook the previous group's tail onto the new group head.

        ```python
        def reverse_k(head, k):
            dummy = Node(0, head)
            group_prev = dummy
            while True:
                kth = group_prev
                for _ in range(k):
                    kth = kth.next
                    if kth is None:
                        return dummy.next        # short last group stays as is
                group_next = kth.next
                prev, cur = group_next, group_prev.next
                while cur is not group_next:
                    nxt = cur.next
                    cur.next = prev
                    prev, cur = cur, nxt
                first = group_prev.next          # becomes this group's tail
                group_prev.next = kth
                group_prev = first
        ```

        O(n) time, O(1) space. A common follow-up: reverse the short last group too (drop the early return check).

        ### Copy a list with random pointers
        Each node has `next` and `random` (any node or `None`). The copies must point at copies, never at originals.

        ```python
        def copy_random(head):
            clone = {None: None}
            cur = head
            while cur:
                clone[cur] = Node(cur.val)
                cur = cur.next
            cur = head
            while cur:
                clone[cur].next = clone[cur.next]
                clone[cur].random = clone[cur.random]
                cur = cur.next
            return clone[head]
        ```

        O(n) extra space. The O(1) version weaves each copy right after its original (A → A' → B → B'), sets `A'.random = A.random.next`, then unweaves both lists.

        Use it when: a list problem asks for O(1) space, reach for two pointers at different speeds or with a fixed gap, plus a dummy node.
    """),
    interview=[
        card("Detect a cycle in a linked list using O(1) extra space.",
             "Floyd's algorithm: slow moves one step, fast two. If fast reaches `None` there's no cycle; otherwise they meet inside it. O(n) time, O(1) space, versus O(n) space for a visited set.",
             twists=["Does fast moving 3 steps still always work?",
                     "An array holds n + 1 values from 1..n, read-only. Find the repeated value in O(1) space."]),
        card("Return the node where the cycle begins, and explain why your method works.",
             "After slow and fast meet, reset one to the head and move both one step at a time; they meet at the start. If the head is `a` from the start and they met `b` into a cycle of length `c`, then `a + b = k·c`, so `a` steps from the meeting point also land on the start.",
             twists=["How do you find the cycle's length once they've met?"]),
        card("Remove the nth node from the end in one pass.",
             "Start two pointers at a dummy, move the lead n steps, then move both until the lead is on the last node. The trailing pointer is just before the target; unlink it. The dummy handles removing the head.",
             twists=["What crashes if you skip the dummy and n equals the length?"]),
        card("Merge two sorted linked lists. Then merge k of them.",
             "Two lists: dummy plus tail, splice the smaller head each step, attach the leftover, O(n + m). k lists: a min-heap of heads, or pairwise merging in rounds, both O(N log k) for N total nodes.",
             twists=["Why is merging the lists one by one into a growing result slower?"]),
        card("Deep-copy a list whose nodes have a `random` pointer.",
             "Map each original to its copy in a first pass, then set `next` and `random` from the map in a second. For O(1) extra space, weave copies between originals, set `copy.random = orig.random.next`, then split the lists.",
             twists=["Why can't you set the random pointers during the first pass?"]),
        card("Reverse nodes in groups of k. What happens to a last group shorter than k?",
             "Check k nodes exist before reversing; if not, leave them as they are. Reverse each full group with the group's successor as the initial `prev`, then link the previous group's tail to the new head. O(n) time, O(1) space.",
             twists=["The interviewer now wants the short last group reversed too. What changes?"], trap=True),
    ],
    checks=[
        predict(_PY_LIST + """
            def middle(head):
                slow = fast = head
                while fast and fast.next:
                    slow, fast = slow.next, fast.next.next
                return slow.val

            print(middle(build([1, 2, 3, 4, 5])), middle(build([1, 2, 3, 4, 5, 6])))
            """, ["3 4", "3 3", "2 3", "3 5"], 0,
                "With `while fast and fast.next`, an even list gives the second middle."),
        predict(_PY_LIST + """
            def cycle_start(head):
                slow = fast = head
                while fast and fast.next:
                    slow, fast = slow.next, fast.next.next
                    if slow is fast:
                        slow = head
                        while slow is not fast:
                            slow, fast = slow.next, fast.next
                        return slow
                return None

            head = build([1, 2, 3, 4, 5, 6])
            nodes, cur = [], head
            while cur:
                nodes.append(cur)
                cur = cur.next
            nodes[-1].next = nodes[2]
            print(cycle_start(head).val, cycle_start(build([1, 2, 3])))
            """, ["3 None", "4 None", "6 None", "1 None"], 0,
                "6 links back to the node holding 3, so 3 is where the cycle begins; the plain list has no cycle."),
        predict("""
            public class Main {
                static class Node { int val; Node next; Node(int v, Node n) { val = v; next = n; } }

                static Node merge(Node a, Node b) {
                    Node dummy = new Node(0, null), tail = dummy;
                    while (a != null && b != null) {
                        if (a.val <= b.val) { tail.next = a; a = a.next; }
                        else { tail.next = b; b = b.next; }
                        tail = tail.next;
                    }
                    tail.next = (a != null) ? a : b;
                    return dummy.next;
                }

                public static void main(String[] args) {
                    Node a = new Node(1, new Node(4, new Node(7, null)));
                    Node b = new Node(2, new Node(3, new Node(8, new Node(9, null))));
                    StringBuilder sb = new StringBuilder();
                    for (Node c = merge(a, b); c != null; c = c.next) sb.append(c.val).append(' ');
                    System.out.println(sb.toString().trim());
                }
            }
            """, ["1 2 3 4 7 8 9", "1 2 3 4 7", "1 4 7 2 3 8 9", "1 2 4 3 7 8 9"], 0,
                "The leftover 8 and 9 are attached in one step by `tail.next = b`.", lang="java"),
        review("An AI wrote this to remove the nth node from the end. Which input breaks it?", """
            def remove_nth(head, n):
                lead = trail = head
                for _ in range(n):
                    lead = lead.next
                while lead.next:
                    lead = lead.next
                    trail = trail.next
                trail.next = trail.next.next
                return head
            """, ["A 3-node list with n = 3: `lead` becomes None and line 5 crashes instead of removing the head",
                  "A 3-node list with n = 1: the tail can't be removed",
                  "A 5-node list with n = 2: it removes the wrong node",
                  "Nothing breaks it"], 0,
             "Removing the head has no predecessor. Start both pointers at a dummy node in front of the head and return `dummy.next`."),
        review("An AI wrote this cycle check. What's wrong?", """
            def has_cycle(head):
                slow = fast = head
                while fast and fast.next:
                    if slow is fast:
                        return True
                    slow = slow.next
                    fast = fast.next.next
                return False
            """, ["Line 4: both pointers start at the head, so it returns True for any list of 2+ nodes",
                  "Line 3: it should be `while fast.next.next`",
                  "Line 7: fast should move one step",
                  "Nothing is wrong"], 0,
             "Compare after moving, not before. As written the first comparison is head against head."),
        concept("After slow and fast meet inside the cycle, why does restarting one pointer at the head and moving both one step find the cycle start?",
                ["The head-to-start distance equals the meeting-point-to-start distance, modulo the cycle length",
                 "Fast has walked exactly twice the cycle length",
                 "The meeting point is always the node just before the start",
                 "Slow has completed exactly one lap"], 0,
                "From `a + b = k·c`, walking `a` steps from the meeting point lands on the start, as does walking `a` steps from the head."),
        fill("Complete the gap so it removes the 2nd node from the end and prints `1 2 3 5`.", _PY_LIST + """
            def remove_nth(head, n):
                dummy = Node(0, head)
                lead = trail = dummy
                for _ in range(____):
                    lead = lead.next
                while lead.next:
                    lead, trail = lead.next, trail.next
                trail.next = trail.next.next
                return dummy.next

            print(show(remove_nth(build([1, 2, 3, 4, 5]), 2)))
            """, ["n", "n + 1", "n - 1", "0"], 0,
             "With both starting at the dummy, a gap of n leaves `trail` just before the nth node from the end when `lead` is on the last node.",
             expect="1 2 3 5"),
        order("Put the steps for reversing one group of k nodes in order.", [
            "Walk k nodes from group_prev; if the list ends first, stop",
            "Save group_next, the node after the k-th node",
            "Reverse the k nodes, starting with prev = group_next",
            "Point group_prev.next at the k-th node (the new group head)",
            "Move group_prev to the group's old first node, now its tail",
        ], "You must know a full group exists and where it ends before reversing, and you need the old first node to continue."),
        predict(_PY_LIST + """
            def reverse_k(head, k):
                dummy = Node(0, head)
                group_prev = dummy
                while True:
                    kth = group_prev
                    for _ in range(k):
                        kth = kth.next
                        if kth is None:
                            return dummy.next
                    group_next = kth.next
                    prev, cur = group_next, group_prev.next
                    while cur is not group_next:
                        nxt = cur.next
                        cur.next = prev
                        prev, cur = cur, nxt
                    first = group_prev.next
                    group_prev.next = kth
                    group_prev = first

            print(show(reverse_k(build([1, 2, 3, 4, 5, 6, 7, 8]), 3)))
            """, ["3 2 1 6 5 4 7 8", "3 2 1 6 5 4 8 7", "8 7 6 5 4 3 2 1", "3 2 1 4 5 6 7 8"], 0,
                "Only two full groups of 3 exist; the last two nodes stay in their original order."),
        scenario("You're deep-copying a playlist where each song node has `next` and a `random` link to a 'similar song' anywhere in the list. Your copy passes tests that only print values, but editing the copy's similar songs changes the original. What happened?",
                 ["The copies' `random` pointers still point at original nodes; map each original to its copy and set `random` from the map",
                  "Python copies objects by value, so this can't happen",
                  "The `next` pointers form a cycle",
                  "Values must be copied with `copy.copy`"], 0,
                 "`copy.random = orig.random` shares the original's node. Every pointer in the copy must point to a copy."),
        predict("""
            #include <bits/stdc++.h>
            struct Node { int val; Node* next; };
            int main() {
                std::vector<Node> pool(7);
                for (int i = 0; i < 7; i++) pool[i] = {i * 10, i + 1 < 7 ? &pool[i + 1] : nullptr};
                pool[6].next = &pool[2];
                Node *slow = &pool[0], *fast = &pool[0];
                do { slow = slow->next; fast = fast->next->next; } while (slow != fast);
                slow = &pool[0];
                while (slow != fast) { slow = slow->next; fast = fast->next; }
                std::cout << slow->val << "\\n";
            }
            """, ["20", "60", "30", "0"], 0,
                "The last node (60) links back to the node holding 20, so Floyd's second phase stops there.", lang="cpp"),
        concept("An array of n + 1 integers holds values in 1..n, so one value repeats. You can't modify the array and may use O(1) extra space. Which idea works in O(n)?",
                ["Treat i → nums[i] as a linked list and run Floyd; the cycle start is the duplicate",
                 "Sort the array and scan neighbours",
                 "Put values in a hash set",
                 "Sum the values and subtract n(n+1)/2"], 0,
                "Sorting modifies the array, a set uses O(n) space, and the sum trick fails when the duplicate appears more than twice."),
    ],
    hook=hook(
        "Two runners on a track: one jogs, one sprints at double speed. On a straight road the sprinter simply finishes first, but on a circular track the sprinter laps the jogger and they meet. Meeting at all proves the track loops.",
        "Two speeds find middles and cycles; a fixed gap finds the nth from the end.",
    ),
))

TOPICS.append(topic(
    "algo-ll-more", "More list problems: reorder, palindrome, add numbers, intersection", "interview", 2, 6, 30,
    covers=[
        "Reorder list L0 → Ln → L1 → Ln-1: split, reverse the second half, weave",
        "Palindrome linked list in O(1) space (and restoring the list)",
        "Adding two numbers stored as digit lists, with the carry",
        "Intersection of two lists by node identity: the switch-heads trick",
        "Rotating a list right by k (k mod length)",
        "Sorting a list with merge sort, and why not quick sort or std::sort",
    ],
    brief=md("""
        - **Reorder** to L0, Ln, L1, Ln-1…: find the middle, cut, reverse the second half, weave the halves. O(n), O(1).
        - **Palindrome:** same first steps, then compare the halves. Reverse the half back if the caller still uses the list.
        - **Add two numbers** stored least significant digit first: walk both with a carry while either list **or the carry** remains.
        - **Intersection:** two pointers; when one runs off its list, restart it on the other list's head. They meet at the shared node, or both reach `None`. Compare nodes, not values.
        - **Rotate right by k:** `k %= n`, then cut at position n − k and attach the old tail to the old head.
        - **Merge sort** suits lists: split at the first middle, sort both halves, merge. O(n log n), stable, no random access.
        - **Trap:** splitting at the second middle sends a 2-node list into endless recursion.
    """),
    deep=md("""
        Most of these are the same three moves from the last topic, combined: **find the middle**, **reverse**, **merge**.

        ### Reorder list
        Turn 1 → 2 → 3 → 4 → 5 into 1 → 5 → 2 → 4 → 3 in place.

        ```python
        def reorder(head):
            if head is None or head.next is None:
                return
            slow, fast = head, head.next          # first middle
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
            second, slow.next = slow.next, None    # cut into two lists
            prev = None
            while second:                          # reverse the second half
                nxt = second.next
                second.next = prev
                prev, second = second, nxt
            first, second = head, prev
            while second:                          # weave
                n1, n2 = first.next, second.next
                first.next, second.next = second, n1
                first, second = n1, n2
        ```

        O(n) time, O(1) space. Copying nodes into an array and using two indices is a fine O(n)-space warm-up to mention first.

        ### Palindrome linked list
        Find the middle, reverse from there, walk both halves comparing values. For an odd length the middle node ends up at the end of both halves, which is harmless.

        ```python
        def is_palindrome(head):
            slow = fast = head
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
            prev = None
            while slow:
                nxt = slow.next
                slow.next = prev
                prev, slow = slow, nxt
            left, right = head, prev
            while right:
                if left.val != right.val:
                    return False
                left, right = left.next, right.next
            return True
        ```

        This modifies the input. A good candidate says so and reverses the second half again before returning. Interviewers like asking whether mutating input is acceptable, for example if another thread is reading the list.

        ### Adding two numbers
        Digits are stored least significant first (805 is 5 → 0 → 8), so you add left to right like school addition. Numbers can be longer than 64 bits, which is the point of the problem in C++ and Java.

        ```python
        def add(a, b):
            dummy = tail = Node(0)
            carry = 0
            while a or b or carry:
                s = carry + (a.val if a else 0) + (b.val if b else 0)
                carry, digit = divmod(s, 10)
                tail.next = Node(digit)
                tail = tail.next
                a = a.next if a else None
                b = b.next if b else None
            return dummy.next
        ```

        `9 → 9 → 9` plus `1` gives `0 → 0 → 0 → 1`: the loop must continue for the final carry. If digits are stored **most significant first**, reverse both lists, or push digits onto two stacks and add while popping, building the result from the front.

        ### Intersection of two lists
        Two lists can merge into one shared tail (a Y shape). They intersect only if they share a **node**; equal values prove nothing.

        ```python
        def intersection(a, b):
            p, q = a, b
            while p is not q:
                p = p.next if p else b
                q = q.next if q else a
            return p
        ```

        ```cpp
        ListNode* intersection(ListNode* a, ListNode* b) {
            ListNode *p = a, *q = b;
            while (p != q) {
                p = p ? p->next : b;
                q = q ? q->next : a;
            }
            return p;
        }
        ```

        ```java
        ListNode intersection(ListNode a, ListNode b) {
            ListNode p = a, q = b;
            while (p != q) {
                p = (p == null) ? b : p.next;
                q = (q == null) ? a : q.next;
            }
            return p;
        }
        ```

        Why it works: let A have `x` unshared nodes, B have `y`, and the shared tail `z`. Pointer p walks A's `x + z` nodes, then `y` nodes of B to reach the junction; q walks `y + z`, then `x`. Both cover the same distance, so they arrive at the junction together. With no shared tail, both run off their second list at the same moment and meet at `None`, so it never loops forever. Alternatives: compute both lengths and advance the longer list by the difference (also O(1) space), or put A's nodes in a set (O(n) space).

        ### Rotate right by k
        `k` may be far larger than the list (say 2·10⁹ for 5 nodes), so reduce it first.

        ```python
        def rotate_right(head, k):
            if head is None or head.next is None:
                return head
            n, tail = 1, head
            while tail.next:
                tail, n = tail.next, n + 1
            k %= n
            if k == 0:
                return head
            new_tail = head
            for _ in range(n - k - 1):
                new_tail = new_tail.next
            new_head = new_tail.next
            new_tail.next = None
            tail.next = head
            return new_head          # 1..5, k=2 -> 4 5 1 2 3
        ```

        ### Sorting a list: merge sort
        Merge sort needs only sequential access and splices nodes, so lists suit it perfectly. Quick sort works on lists too but has an O(n²) worst case and no cache advantage here; heap sort needs random access.

        ```python
        def sort_list(head):
            if head is None or head.next is None:
                return head
            slow, fast = head, head.next          # first middle
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
            mid, slow.next = slow.next, None
            return merge(sort_list(head), sort_list(mid))
        ```

        O(n log n) time and O(log n) stack. A bottom-up version (merge runs of 1, 2, 4… in place) gets O(1) extra space. The first-middle split matters: with `slow = fast = head`, a 2-node list puts both nodes in the left half and recurses forever.

        Libraries: C++ `std::sort` needs random-access iterators, so it won't compile on a `std::list`; call `l.sort()` instead (stable, O(n log n), usually a merge sort). Java's `List.sort` on a `LinkedList` copies to an array, sorts it, and writes the values back.

        Use it when: a list problem looks new, ask which of middle, reverse and merge it is made of.
    """),
    interview=[
        card("Check whether a linked list is a palindrome in O(1) extra space.",
             "Find the middle with slow/fast pointers, reverse the second half, compare it with the first half node by node, then reverse it back to restore the list. O(n) time, O(1) space.",
             twists=["The caller says the list must be unchanged afterwards. What do you add?",
                     "When is copying values into an array (O(n) space) the better answer?"]),
        card("Find the node where two singly linked lists intersect.",
             "Walk two pointers; when one reaches the end, restart it at the other list's head. Within about `lenA + lenB` steps they meet at the shared node or both are `None`. Compare by identity.",
             twists=["Why can't this loop forever when the lists don't intersect?",
                     "Solve it without the head-switching trick, still in O(1) space."]),
        card("List A ends 4 → 8 → 9 and list B ends 6 → 8 → 9, but the nodes are separate objects. Do the lists intersect?",
             "No. Intersection means sharing the same node objects, not the same values. A value comparison would wrongly report 8.",
             twists=["What would a version that compares `.val` return here?"], trap=True),
        card("Add two numbers given as linked lists of digits, least significant first.",
             "Walk both lists with a carry, treating a finished list as 0, and keep going while either list or the carry remains. Build the result with a dummy node. O(max(n, m)).",
             twists=["The digits are stored most significant first and you may not reverse the inputs. How do you add them?"]),
        card("Sort a linked list in O(n log n). Why merge sort?",
             "Split at the first middle with slow/fast, sort both halves recursively, merge them. It needs only sequential access, splices nodes without extra arrays, and is stable. Quick sort risks O(n²); heap sort needs random access.",
             twists=["Can you do it in O(1) extra space?", "Why does `std::sort` fail to compile on `std::list`?"]),
        card("Rotate a list right by k, where k can be up to 2·10⁹.",
             "Count the length n and find the tail, set `k %= n`, return early if it's 0, cut after node n − k − 1, and link the old tail to the old head. O(n) regardless of k.",
             twists=["What goes wrong if you rotate one step at a time?"]),
    ],
    checks=[
        predict(_PY_LIST + """
            def reorder(head):
                slow, fast = head, head.next
                while fast and fast.next:
                    slow, fast = slow.next, fast.next.next
                second, slow.next = slow.next, None
                prev = None
                while second:
                    nxt = second.next
                    second.next = prev
                    prev, second = second, nxt
                first, second = head, prev
                while second:
                    n1, n2 = first.next, second.next
                    first.next, second.next = second, n1
                    first, second = n1, n2
                return head

            print(show(reorder(build([1, 2, 3, 4, 5]))), "|", show(reorder(build([1, 2, 3, 4]))))
            """, ["1 5 2 4 3 | 1 4 2 3", "1 5 2 4 3 | 1 4 3 2", "5 1 4 2 3 | 4 1 3 2", "1 2 5 4 3 | 1 2 4 3"], 0,
                "Second half reversed (5 4, then 4 3), then nodes alternate starting from the head."),
        predict(_PY_LIST + """
            def is_palindrome(head):
                slow = fast = head
                while fast and fast.next:
                    slow, fast = slow.next, fast.next.next
                prev = None
                while slow:
                    nxt = slow.next
                    slow.next = prev
                    prev, slow = slow, nxt
                left, right = head, prev
                while right:
                    if left.val != right.val:
                        return False
                    left, right = left.next, right.next
                return True

            print(is_palindrome(build([1, 2, 3, 2, 1])), is_palindrome(build([1, 2, 2, 3])), is_palindrome(build([1, 2, 2, 1])))
            """, ["True False True", "True False False", "True True True", "False False True"], 0,
                "Odd and even lengths both work: the reversed half is never longer than the first half."),
        predict(_PY_LIST + """
            def add(a, b):
                dummy = tail = Node(0)
                carry = 0
                while a or b or carry:
                    s = carry + (a.val if a else 0) + (b.val if b else 0)
                    carry, digit = divmod(s, 10)
                    tail.next = Node(digit)
                    tail = tail.next
                    a = a.next if a else None
                    b = b.next if b else None
                return dummy.next

            print(show(add(build([9, 9, 9]), build([1]))), "|", show(add(build([5, 0, 8]), build([7, 9]))))
            """, ["0 0 0 1 | 2 0 9", "0 0 0 | 2 0 9", "1 0 0 0 | 9 0 2", "0 0 0 1 | 2 0 8"], 0,
                "999 + 1 = 1000 and 805 + 97 = 902, both written least significant digit first."),
        review("An AI wrote this to add two numbers stored least significant digit first. Which input gives a wrong answer?", """
            def add(a, b):
                dummy = tail = Node(0)
                carry = 0
                while a and b:
                    s = a.val + b.val + carry
                    tail.next = Node(s % 10)
                    tail, carry = tail.next, s // 10
                    a, b = a.next, b.next
                return dummy.next
            """, ["[9, 9] + [1]: it stops when the shorter list ends and drops the carry, returning just 0",
                  "[1, 2] + [3, 4]: it adds the digits in the wrong order",
                  "[0] + [0]: it returns an empty list",
                  "Nothing is wrong"], 0,
             "Loop while `a or b or carry`, treating a finished list as 0. 99 + 1 must give 0 → 0 → 1."),
        review("An AI wrote this merge sort for a linked list (`merge` is correct). What happens?", """
            def sort_list(head):
                if head is None or head.next is None:
                    return head
                slow = fast = head
                while fast and fast.next:
                    slow, fast = slow.next, fast.next.next
                mid, slow.next = slow.next, None
                return merge(sort_list(head), sort_list(mid))
            """, ["Line 4: on a 2-node list slow stops on the second node, so the left half is the whole list and it recurses forever",
                  "Line 7: cutting the list loses the right half",
                  "It is O(n²) because of the slow/fast walk",
                  "Nothing is wrong"], 0,
             "Start `fast = head.next` to stop at the first middle, so both halves always shrink."),
        fill("Complete the line so rotating 1..5 right by 7 prints `4 5 1 2 3`.", _PY_LIST + """
            def rotate_right(head, k):
                n, tail = 1, head
                while tail.next:
                    tail, n = tail.next, n + 1
                k %= ____
                if k == 0:
                    return head
                new_tail = head
                for _ in range(n - k - 1):
                    new_tail = new_tail.next
                new_head = new_tail.next
                new_tail.next = None
                tail.next = head
                return new_head

            print(show(rotate_right(build([1, 2, 3, 4, 5]), 7)))
            """, ["n", "k", "n - 1", "n + 1"], 0,
             "Rotating by the length is a full circle, so only `k % n` steps matter: 7 % 5 = 2.", expect="4 5 1 2 3"),
        order("Put the steps of merge sort on a linked list in order.", [
            "If the list has 0 or 1 nodes, return it",
            "Find the first middle with slow and fast (fast starts at head.next)",
            "Cut the list after the middle into two lists",
            "Sort each half recursively",
            "Merge the two sorted halves using a dummy node",
        ], "Base case first, then split, recurse, merge. The cut must happen before recursing or both calls see the whole list."),
        scenario("Two train routes are stored as linked lists of station nodes. After a junction both routes share the same station nodes to the terminus. A teammate finds the junction by comparing station names. Why is that risky, and what should you do?",
                 ["Different stations can share a name before the junction; compare node identity with the head-switching two-pointer walk",
                  "Names are fine; just sort both lists first",
                  "Use a hash set of names to make it faster",
                  "Reverse both lists and compare names from the end"], 0,
                 "Intersection means the same node object. Equal names (or values) can appear on both routes before they truly merge."),
        concept("Why is merge sort the standard way to sort a linked list?",
                ["It needs only sequential access and can splice nodes, so no random access or extra array is required",
                 "Quick sort cannot be written for linked lists",
                 "Merge sort runs in O(n) on lists",
                 "Heap sort is unstable only on linked lists"], 0,
                "Splitting with slow/fast and merging by relinking both work in one forward walk. Heap sort needs indexing; quick sort is possible but has an O(n²) worst case."),
        predict("""
            std::list<int> l{3, 1, 2};
            std::sort(l.begin(), l.end());
            for (int x : l) std::cout << x << " ";
            """, ["1 2 3", "3 1 2", "Error: CompileError", "Error: RuntimeError"], 2,
                "`std::sort` needs random-access iterators and `std::list` only has bidirectional ones. Use `l.sort()`, the list's own stable O(n log n) sort.", lang="cpp"),
        predict("""
            public class Main {
                static class Node { int val; Node next; Node(int v, Node n) { val = v; next = n; } }

                static Node meet(Node a, Node b) {
                    Node p = a, q = b;
                    while (p != q) {
                        p = (p == null) ? b : p.next;
                        q = (q == null) ? a : q.next;
                    }
                    return p;
                }

                public static void main(String[] args) {
                    Node shared = new Node(8, new Node(9, null));
                    Node a = new Node(1, new Node(8, shared));
                    Node b = new Node(5, shared);
                    Node c = new Node(8, new Node(9, null));
                    System.out.println(meet(a, b).val + " " + (meet(a, c) == null));
                }
            }
            """, ["8 true", "8 false", "1 true", "Error: NullPointerException"], 0,
                "a and b share the node `shared`. c holds the same values as a's tail but no shared node, so both pointers reach null together.", lang="java"),
        predict(_PY_LIST + """
            def merge(a, b):
                dummy = tail = Node(0)
                while a and b:
                    if a.val <= b.val:
                        tail.next, a = a, a.next
                    else:
                        tail.next, b = b, b.next
                    tail = tail.next
                tail.next = a or b
                return dummy.next

            def sort_list(head):
                if head is None or head.next is None:
                    return head
                slow, fast = head, head.next
                while fast and fast.next:
                    slow, fast = slow.next, fast.next.next
                mid, slow.next = slow.next, None
                return merge(sort_list(head), sort_list(mid))

            print(show(sort_list(build([4, 2, 1, 3, 2]))), "|", show(sort_list(build([]))))
            """, ["1 2 2 3 4 |", "1 2 3 4 |", "4 3 2 2 1 |", "Error: AttributeError"], 0,
                "Duplicates are kept, and an empty list hits the base case and returns None."),
    ],
    hook=hook(
        "Two friends leave different homes for the same school, and their roads join at a chowk. If each, on reaching school, starts again from the other's home, both have walked exactly the same distance when they arrive at the chowk together.",
        "Middle, reverse, merge. And lists meet at a shared node, not a shared value.",
    ),
))


MEDIA = {
    "algo-ll-basics": [
        diagram(
            "Reversing a list, halfway through",
            "Top: the original 1 → 2 → 3. Bottom: 1 and 2 already point backwards; prev holds the reversed part and cur holds the saved rest.",
            [
                box("h", "head", 0, 0, None, "name"),
                box("t1", "1", 1, 0, None, "object"),
                box("t2", "2", 2, 0, None, "object"),
                box("t3", "3", 3, 0, None, "object"),
                box("tn", "None", 4, 0, None, "muted"),
                box("bn", "None", 0, 1, None, "muted"),
                box("b1", "1", 1, 1, "next flipped", "object"),
                box("b2", "2", 2, 1, "next flipped", "object"),
                box("b3", "3", 3, 1, "not yet reversed", "object"),
                box("bt", "None", 4, 1, None, "muted"),
                box("p", "prev", 2, 2, "head of reversed part", "name"),
                box("c", "cur", 3, 2, "saved before the flip", "accent"),
            ],
            [
                arrow("h", "t1"), arrow("t1", "t2"), arrow("t2", "t3"), arrow("t3", "tn"),
                arrow("b1", "bn"), arrow("b2", "b1"), arrow("b3", "bt"),
                arrow("p", "b2", dashed=True), arrow("c", "b3", dashed=True),
            ],
        ),
    ],
    "algo-ll-patterns": [
        diagram(
            "Floyd: where the cycle starts",
            "The head is a steps from the start; slow and fast meet b steps into a cycle of length c. Since a + b is a whole number of laps, walking a more steps from the meeting point lands on the start.",
            [
                box("n1", "1", 0, 0, "head", "name"),
                box("n2", "2", 1, 0, None, "object"),
                box("n3", "3", 2, 0, "cycle start", "accent"),
                box("n4", "4", 3, 0, None, "object"),
                box("n5", "5", 3, 1, None, "object"),
                box("n6", "6", 2, 1, "links back to 3", "object"),
            ],
            [
                arrow("n1", "n2", "a steps"), arrow("n2", "n3"), arrow("n3", "n4"),
                arrow("n4", "n5"), arrow("n5", "n6"), arrow("n6", "n3", "back"),
            ],
        ),
    ],
    "algo-ll-more": [
        diagram(
            "Two lists that intersect",
            "The lists form a Y. A's first 8 has the same value as the junction but is a different node; only the shared node counts as the intersection.",
            [
                box("a1", "A: 1", 0, 0, None, "name"),
                box("a2", "8", 1, 0, "A's own node", "object"),
                box("b1", "B: 5", 1, 2, None, "name"),
                box("s1", "8", 2, 1, "shared node", "accent"),
                box("s2", "9", 3, 1, "shared", "object"),
                box("sn", "None", 4, 1, None, "muted"),
            ],
            [arrow("a1", "a2"), arrow("a2", "s1"), arrow("b1", "s1"), arrow("s1", "s2"), arrow("s2", "sn")],
        ),
    ],
}
