"""Linked lists: original problems for the LogicForge problem bank."""
from __future__ import annotations

import random
import textwrap

from plib import code, problem

# Shared code that every program in this file gets, inserted where a template has the marker line.
JREADER = r"""
static String[] tok;
static int tp = 0;

static void readAll() throws IOException {
    String all = new String(System.in.readAllBytes()).trim();
    tok = all.isEmpty() ? new String[0] : all.split("\\s+");
}

static int nextInt() { return Integer.parseInt(tok[tp++]); }
static long nextLong() { return Long.parseLong(tok[tp++]); }

static long[] nextLongs(int n) {
    long[] a = new long[n];
    for (int i = 0; i < n; i++) a[i] = nextLong();
    return a;
}
"""

PYLIST = r"""
class ListNode:
    __slots__ = ("val", "next")

    def __init__(self, val: int, next: ListNode | None = None) -> None:
        self.val = val
        self.next = next


def build(vals: list[int]) -> ListNode | None:
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def values(head: ListNode | None) -> str:
    out = []
    while head is not None:
        out.append(str(head.val))
        head = head.next
    return " ".join(out)
"""

CPPLIST = r"""
struct ListNode {
    long long val;
    ListNode* next;
    explicit ListNode(long long v, ListNode* n = nullptr) : val(v), next(n) {}
};

ListNode* build(const vector<long long>& vals) {
    ListNode* head = nullptr;
    for (int i = (int)vals.size() - 1; i >= 0; i--) head = new ListNode(vals[i], head);
    return head;
}

string values(ListNode* head) {
    string out;
    for (ListNode* p = head; p; p = p->next) {
        if (!out.empty()) out += ' ';
        out += to_string(p->val);
    }
    return out;
}

vector<long long> readVals(int n) {
    vector<long long> v(n);
    for (auto& x : v) cin >> x;
    return v;
}
"""

JLIST = r"""
static class ListNode {
    long val;
    ListNode next;

    ListNode(long val, ListNode next) {
        this.val = val;
        this.next = next;
    }
}

static ListNode build(long[] vals) {
    ListNode head = null;
    for (int i = vals.length - 1; i >= 0; i--) head = new ListNode(vals[i], head);
    return head;
}

static String values(ListNode head) {
    StringBuilder sb = new StringBuilder();
    for (ListNode p = head; p != null; p = p.next) {
        if (sb.length() > 0) sb.append(' ');
        sb.append(p.val);
    }
    return sb.toString();
}
"""

_SNIPS = {"@@READER@@": JREADER, "@@JLIST@@": JLIST, "@@PYLIST@@": PYLIST, "@@CPPLIST@@": CPPLIST}
_INDENT = {"python": "", "cpp": "", "java": "    "}


def _prog(template: str, func: str, indent: str) -> str:
    t = code(template)
    for key, snip in _SNIPS.items():
        t = t.replace(indent + key + "\n", textwrap.indent(code(snip), indent))
    key = indent + "@@FUNC@@\n"
    assert key in t, "template needs an @@FUNC@@ line"
    return t.replace(key, textwrap.indent(code(func), indent))


def P(tpl: dict, stub: dict, sol: dict, **kw) -> dict:
    starter = {k: _prog(tpl[k], stub[k], _INDENT[k]) for k in tpl}
    solution = {k: _prog(tpl[k], sol[k], _INDENT[k]) for k in tpl}
    return problem(starter=starter, solution=solution, track="dsa", **kw)


def _one_list_tpl(py_call: str, cpp_call: str, java_call: str, extra: str = "") -> dict:
    """Templates for "n, then n values [then extra ints]" -> print a list or a value.
    The *_call strings are expressions using `head` (and `k` when extra == "k")."""
    py_k = "    k = int(data[1 + n])\n" if extra == "k" else ""
    cpp_k = "    long long k;\n    cin >> k;\n" if extra == "k" else ""
    java_k = "        long k = nextLong();\n" if extra == "k" else ""
    return {
        "python": (
            "from __future__ import annotations\n\nimport sys\n\n\n@@PYLIST@@\n\n\n@@FUNC@@\n\n\n"
            "def main() -> None:\n    data = sys.stdin.read().split()\n    n = int(data[0])\n"
            "    head = build([int(x) for x in data[1 : 1 + n]])\n" + py_k + f"    print({py_call})\n\n\nmain()\n"
        ),
        "cpp": (
            "#include <bits/stdc++.h>\nusing namespace std;\n\n@@CPPLIST@@\n\n@@FUNC@@\n\n"
            "int main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    int n;\n    cin >> n;\n"
            "    ListNode* head = build(readVals(n));\n" + cpp_k + f"    cout << {cpp_call} << '\\n';\n}}\n"
        ),
        "java": (
            "import java.io.*;\nimport java.util.*;\n\npublic class Main {\n    @@JLIST@@\n\n    @@FUNC@@\n\n    @@READER@@\n\n"
            "    public static void main(String[] args) throws IOException {\n        readAll();\n        int n = nextInt();\n"
            "        ListNode head = build(nextLongs(n));\n" + java_k + f"        System.out.println({java_call});\n    }}\n}}\n"
        ),
    }


def _two_list_tpl(py_call: str, cpp_call: str, java_call: str) -> dict:
    """Templates for "n, n values, m, m values" -> print an expression of heads a and b."""
    return {
        "python": (
            "from __future__ import annotations\n\nimport sys\n\n\n@@PYLIST@@\n\n\n@@FUNC@@\n\n\n"
            "def main() -> None:\n    data = sys.stdin.read().split()\n    n = int(data[0])\n"
            "    a = build([int(x) for x in data[1 : 1 + n]])\n    m = int(data[1 + n])\n"
            "    b = build([int(x) for x in data[2 + n : 2 + n + m]])\n" f"    print({py_call})\n\n\nmain()\n"
        ),
        "cpp": (
            "#include <bits/stdc++.h>\nusing namespace std;\n\n@@CPPLIST@@\n\n@@FUNC@@\n\n"
            "int main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    int n, m;\n    cin >> n;\n"
            "    ListNode* a = build(readVals(n));\n    cin >> m;\n    ListNode* b = build(readVals(m));\n"
            f"    cout << {cpp_call} << '\\n';\n}}\n"
        ),
        "java": (
            "import java.io.*;\nimport java.util.*;\n\npublic class Main {\n    @@JLIST@@\n\n    @@FUNC@@\n\n    @@READER@@\n\n"
            "    public static void main(String[] args) throws IOException {\n        readAll();\n"
            "        ListNode a = build(nextLongs(nextInt()));\n        ListNode b = build(nextLongs(nextInt()));\n"
            f"        System.out.println({java_call});\n    }}\n}}\n"
        ),
    }


# ---------------------------------------------------------------- big inputs (fixed seeds)

def _vals(rnd: random.Random, n: int, lo: int = -999_999, hi: int = 999_999) -> str:
    return " ".join(str(rnd.randint(lo, hi)) for _ in range(n))


def _reverse_big():
    rnd = random.Random(601)
    return [f"40000\n{_vals(rnd, 40_000)}"]


def _merge_big():
    rnd = random.Random(602)
    a = sorted(rnd.randint(-999_999, 999_999) for _ in range(20_000))
    b = sorted(rnd.randint(-999_999, 999_999) for _ in range(20_000))
    return [f"{len(a)}\n{' '.join(map(str, a))}\n{len(b)}\n{' '.join(map(str, b))}"]


def _cycle_big():
    rnd = random.Random(603)
    n = 40_000
    return [f"{n}\n{_vals(rnd, n, 0, 9)}\n12345", f"{n}\n{_vals(rnd, n, 0, 9)}\n-1", f"{n}\n{_vals(rnd, n, 0, 9)}\n{n - 1}"]


def _kth_end_big():
    rnd = random.Random(604)
    n = 40_000
    return [f"{n}\n{_vals(rnd, n)}\n{n}", f"{n}\n{_vals(rnd, n)}\n17"]


def _reorder_big():
    rnd = random.Random(605)
    return [f"40001\n{_vals(rnd, 40_001)}"]


def _add_big():
    rnd = random.Random(606)
    a = [rnd.randint(0, 9) for _ in range(50_000)]
    a[-1] = rnd.randint(1, 9)
    b = [9] * 50_000
    c = [9] * 30_000
    return [
        f"{len(a)}\n{' '.join(map(str, a))}\n{len(b)}\n{' '.join(map(str, b))}",
        f"{len(c)}\n{' '.join(map(str, c))}\n1\n1",
    ]


def _kgroup_big():
    rnd = random.Random(607)
    n = 40_000
    return [f"{n} 7\n{_vals(rnd, n)}", f"{n} {n}\n{_vals(rnd, n)}", f"{n} 1\n{_vals(rnd, n)}"]


def _pal_big():
    rnd = random.Random(608)
    half = [rnd.randint(0, 99) for _ in range(30_000)]
    good = half + [7] + half[::-1]
    bad = half + half[::-1]
    bad[29_000] += 1
    return [f"{len(good)}\n{' '.join(map(str, good))}", f"{len(bad)}\n{' '.join(map(str, bad))}"]


def _meet_big():
    rnd = random.Random(609)
    return [
        f"20000\n{_vals(rnd, 20_000, 0, 99)}\n3\n{_vals(rnd, 3, 0, 99)}\n15000\n{_vals(rnd, 15_000, 0, 99)}",
        f"25000\n{_vals(rnd, 25_000, 0, 99)}\n25000\n{_vals(rnd, 25_000, 0, 99)}\n0\n",
    ]


def _copy_big():
    rnd = random.Random(610)
    n = 25_000
    jumps = [rnd.randint(-1, n - 1) for _ in range(n)]
    return [f"{n}\n{_vals(rnd, n, 0, 999)}\n{' '.join(map(str, jumps))}"]


PROBLEMS = [
    # ------------------------------------------------------------------ 1
    P(
        id="reverse-a-linked-chain",
        title="Turn a linked list around",
        difficulty="easy",
        patterns=["linked-list"],
        related=["algo-ll-basics"],
        statement="""
            A music app stores a playlist as a **singly linked list**: each song node knows only the next song.
            The "play backwards" button must reverse the list **in place**, by changing the `next` links, without
            creating new nodes.

            You get the head of the list. Return the head of the reversed list.
        """,
        input_format="The first line has `n`. The second line has the `n` values from head to tail (empty if `n = 0`).",
        output_format="Print the values of the reversed list from head to tail, separated by spaces (an empty line if the list is empty).",
        constraints=["0 ≤ n ≤ 4·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Walk the list once. At each node, which way should its `next` arrow point afterwards?",
            "Once you flip `cur.next`, you lose the rest of the list unless you saved it first.",
            "Keep three pointers: `prev`, `cur` and `nxt`. Save `nxt`, point `cur.next` at `prev`, then step both forward.",
        ],
        approach="""
            Walk the list once with two pointers: `prev` (the already-reversed part, initially empty) and `cur` (the
            next node to flip). At each step:

            1. save `nxt = cur.next`,
            2. point `cur.next` back at `prev`,
            3. move on: `prev = cur`, `cur = nxt`.

            When `cur` runs off the end, `prev` is the old tail, which is the new head.

            The invariant is simple: `prev` is always a correctly reversed list of the nodes visited so far, and `cur`
            is the untouched rest. **O(n) time, O(1) extra space.** A recursive version is shorter to write but uses
            O(n) stack and can overflow on long lists, especially in Python. Traps: forgetting to save `nxt` before
            overwriting `cur.next`, and returning the old `head` (which is now the tail).
        """,
        complexity="O(n) time, O(1) extra space",
        tpl=_one_list_tpl("values(reverse_list(head))", "values(reverseList(head))", "values(reverseList(head))"),
        stub={
            "python": r"""
                def reverse_list(head: ListNode | None) -> ListNode | None:
                    # Reverse the list in place and return the new head.
                    return None
            """,
            "cpp": r"""
                // Reverse the list in place and return the new head.
                ListNode* reverseList(ListNode* head) {
                    return nullptr;
                }
            """,
            "java": r"""
                // Reverse the list in place and return the new head.
                static ListNode reverseList(ListNode head) {
                    return null;
                }
            """,
        },
        sol={
            "python": r"""
                def reverse_list(head: ListNode | None) -> ListNode | None:
                    prev, cur = None, head
                    while cur is not None:
                        nxt = cur.next
                        cur.next = prev
                        prev, cur = cur, nxt
                    return prev
            """,
            "cpp": r"""
                ListNode* reverseList(ListNode* head) {
                    ListNode* prev = nullptr;
                    while (head) {
                        ListNode* nxt = head->next;
                        head->next = prev;
                        prev = head;
                        head = nxt;
                    }
                    return prev;
                }
            """,
            "java": r"""
                static ListNode reverseList(ListNode head) {
                    ListNode prev = null;
                    while (head != null) {
                        ListNode nxt = head.next;
                        head.next = prev;
                        prev = head;
                        head = nxt;
                    }
                    return prev;
                }
            """,
        },
        tests=[
            "5\n14 3 27 8 61",
            "0\n",
            "1\n-9",
            "2\n4 5",
            "4\n7 7 7 7",
            "6\n-1000000000 0 1 2 3 1000000000",
            "3\n1 2 1",
            "7\n9 8 7 6 5 4 3",
        ],
        big=_reverse_big,
    ),
    # ------------------------------------------------------------------ 2
    P(
        id="merge-two-sorted-chains",
        title="Merge two sorted linked lists",
        difficulty="easy",
        patterns=["linked-list", "two-pointers"],
        related=["algo-ll-basics"],
        statement="""
            Two counters at a passport office each keep their waiting tokens in a **sorted linked list** (smallest
            first, tokens can repeat). When one counter closes, both lines must become one sorted list.

            Merge the two lists by relinking their existing nodes (no new value nodes) and return the head of the
            merged list.
        """,
        input_format="""
            The first line has `n`, the second line the `n` sorted values of the first list. The third line has `m`,
            the fourth line the `m` sorted values of the second list. A list can be empty (its values line is empty).
        """,
        output_format="Print the merged list's values from head to tail (an empty line if both are empty).",
        constraints=["0 ≤ n, m ≤ 2·10^4", "-10^9 ≤ value ≤ 10^9", "both lists are in non-decreasing order"],
        hints=[
            "The smallest remaining token is always at the front of one of the two lists.",
            "A dummy starting node saves you from special-casing the first pick.",
            "Keep a `tail` pointer; attach the smaller front node, advance that list, and when one list runs out attach the rest of the other.",
        ],
        approach="""
            Keep a pointer into each list and a `tail` of the merged list, starting at a **dummy node** so that the
            first attachment is no different from the others. While both lists have nodes, attach the one with the
            smaller value to `tail.next`, advance that list and move `tail` forward. When one list is empty, attach
            the whole remainder of the other in one step, since it is already sorted.

            Why it's correct: at every step the attached node is the smallest value not yet merged, because each list
            is sorted and we compare both fronts. Return `dummy.next`.

            **O(n + m) time, O(1) extra space** (we only relink). Traps: forgetting the leftover tail after the loop,
            and losing the head (that is what the dummy is for). Taking from the first list on ties keeps the merge
            stable, which matters when nodes carry more data than one number.
        """,
        complexity="O(n + m) time, O(1) extra space",
        tpl=_two_list_tpl("values(merge_sorted(a, b))", "values(mergeSorted(a, b))", "values(mergeSorted(a, b))"),
        stub={
            "python": r"""
                def merge_sorted(a: ListNode | None, b: ListNode | None) -> ListNode | None:
                    # Merge the two sorted lists into one sorted list and return its head.
                    return None
            """,
            "cpp": r"""
                // Merge the two sorted lists into one sorted list and return its head.
                ListNode* mergeSorted(ListNode* a, ListNode* b) {
                    return nullptr;
                }
            """,
            "java": r"""
                // Merge the two sorted lists into one sorted list and return its head.
                static ListNode mergeSorted(ListNode a, ListNode b) {
                    return null;
                }
            """,
        },
        sol={
            "python": r"""
                def merge_sorted(a: ListNode | None, b: ListNode | None) -> ListNode | None:
                    dummy = ListNode(0)
                    tail = dummy
                    while a is not None and b is not None:
                        if a.val <= b.val:
                            tail.next, a = a, a.next
                        else:
                            tail.next, b = b, b.next
                        tail = tail.next
                    tail.next = a if a is not None else b
                    return dummy.next
            """,
            "cpp": r"""
                ListNode* mergeSorted(ListNode* a, ListNode* b) {
                    ListNode dummy(0);
                    ListNode* tail = &dummy;
                    while (a && b) {
                        if (a->val <= b->val) {
                            tail->next = a;
                            a = a->next;
                        } else {
                            tail->next = b;
                            b = b->next;
                        }
                        tail = tail->next;
                    }
                    tail->next = a ? a : b;
                    return dummy.next;
                }
            """,
            "java": r"""
                static ListNode mergeSorted(ListNode a, ListNode b) {
                    ListNode dummy = new ListNode(0, null);
                    ListNode tail = dummy;
                    while (a != null && b != null) {
                        if (a.val <= b.val) {
                            tail.next = a;
                            a = a.next;
                        } else {
                            tail.next = b;
                            b = b.next;
                        }
                        tail = tail.next;
                    }
                    tail.next = a != null ? a : b;
                    return dummy.next;
                }
            """,
        },
        tests=[
            "4\n3 8 15 22\n3\n5 8 30",
            "0\n\n3\n-2 0 4",
            "0\n\n0\n",
            "1\n7\n0\n",
            "3\n1 1 1\n2\n1 1",
            "3\n10 20 30\n3\n1 2 3",
            "2\n-1000000000 1000000000\n2\n-1000000000 1000000000",
            "5\n-5 -3 -1 1 3\n4\n-4 -2 0 2",
        ],
        big=_merge_big,
    ),
    # ------------------------------------------------------------------ 3
    P(
        id="where-the-loop-begins",
        title="Where does the loop begin?",
        difficulty="medium",
        patterns=["linked-list", "two-pointers"],
        related=["algo-ll-patterns"],
        statement="""
            A metro line's stations are stored as a linked list, and some lines end in a **loop** (the last station
            links back to an earlier one, like a ring line). Given the head, return the node where the loop starts,
            or nothing if the line simply ends. Try to do it with O(1) extra memory.

            The input says where the tail links to (`pos`, or `-1` for no loop), but your function only sees the head;
            the program prints the position of the node you return.
        """,
        input_format="""
            The first line has `n`. The second line has the `n` values. The third line has `pos`: the 0-based index
            of the node that the last node links to, or `-1` if the last node links to nothing.
        """,
        output_format="Print the 0-based index of the node where the loop starts, or `-1` if there is no loop.",
        constraints=["1 ≤ n ≤ 4·10^4", "-1 ≤ pos < n", "values can repeat, so compare nodes, not values"],
        hints=[
            "Send two walkers from the head, one taking one step at a time and one taking two. When do they meet?",
            "If there is a loop, the fast walker catches the slow one inside it. If there isn't, the fast one falls off the end.",
            "After they meet, start one walker again from the head; moving both one step at a time, they meet exactly at the loop's start.",
        ],
        approach="""
            Use **Floyd's tortoise and hare**. `slow` moves one node per step, `fast` moves two. If `fast` reaches the
            end, there is no loop. Otherwise both enter the loop and `fast` gains one node per step, so they meet.

            Now the key fact. Let `a` be the distance from the head to the loop start, and let them meet `b` steps
            into the loop, on a loop of length `L`. The fast walker went twice as far: `2(a + b) = a + b + kL`, so
            `a = kL - b`. In words: walking `a` steps from the meeting point lands exactly on the loop start. So reset
            one pointer to the head, move both one step at a time, and they meet at the start.

            **O(n) time, O(1) extra space.** A hash set of visited nodes is simpler, also O(n) time, but uses O(n)
            memory. Traps: comparing values instead of nodes (values repeat), and checking `fast.next` before
            `fast` when moving two steps.
        """,
        complexity="O(n) time, O(1) extra space",
        tpl={
            "python": r"""
                from __future__ import annotations

                import sys


                class ListNode:
                    __slots__ = ("val", "next")

                    def __init__(self, val: int, next: ListNode | None = None) -> None:
                        self.val = val
                        self.next = next


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    nodes = [ListNode(int(x)) for x in data[1 : 1 + n]]
                    for i in range(n - 1):
                        nodes[i].next = nodes[i + 1]
                    pos = int(data[1 + n])
                    if pos >= 0:
                        nodes[-1].next = nodes[pos]
                    where = {id(node): i for i, node in enumerate(nodes)}
                    start = loop_start(nodes[0])
                    print(-1 if start is None else where.get(id(start), -1))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct ListNode {
                    long long val;
                    ListNode* next;
                    explicit ListNode(long long v) : val(v), next(nullptr) {}
                };

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<ListNode*> nodes(n);
                    for (auto& p : nodes) {
                        long long v;
                        cin >> v;
                        p = new ListNode(v);
                    }
                    for (int i = 0; i + 1 < n; i++) nodes[i]->next = nodes[i + 1];
                    int pos;
                    cin >> pos;
                    if (pos >= 0) nodes[n - 1]->next = nodes[pos];
                    ListNode* start = loopStart(nodes[0]);
                    int idx = -1;
                    for (int i = 0; i < n; i++)
                        if (nodes[i] == start) idx = i;
                    cout << idx << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class ListNode {
                        long val;
                        ListNode next;

                        ListNode(long val) {
                            this.val = val;
                        }
                    }

                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        ListNode[] nodes = new ListNode[n];
                        for (int i = 0; i < n; i++) nodes[i] = new ListNode(nextLong());
                        for (int i = 0; i + 1 < n; i++) nodes[i].next = nodes[i + 1];
                        int pos = nextInt();
                        if (pos >= 0) nodes[n - 1].next = nodes[pos];
                        ListNode start = loopStart(nodes[0]);
                        int idx = -1;
                        for (int i = 0; i < n; i++)
                            if (nodes[i] == start) idx = i;
                        System.out.println(idx);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def loop_start(head: ListNode) -> ListNode | None:
                    # Return the node where the loop begins, or None if the list has no loop.
                    return None
            """,
            "cpp": r"""
                // Return the node where the loop begins, or nullptr if the list has no loop.
                ListNode* loopStart(ListNode* head) {
                    return nullptr;
                }
            """,
            "java": r"""
                // Return the node where the loop begins, or null if the list has no loop.
                static ListNode loopStart(ListNode head) {
                    return null;
                }
            """,
        },
        sol={
            "python": r"""
                def loop_start(head: ListNode) -> ListNode | None:
                    slow = fast = head
                    while fast is not None and fast.next is not None:
                        slow = slow.next
                        fast = fast.next.next
                        if slow is fast:
                            p = head
                            while p is not slow:
                                p = p.next
                                slow = slow.next
                            return p
                    return None
            """,
            "cpp": r"""
                ListNode* loopStart(ListNode* head) {
                    ListNode *slow = head, *fast = head;
                    while (fast && fast->next) {
                        slow = slow->next;
                        fast = fast->next->next;
                        if (slow == fast) {
                            ListNode* p = head;
                            while (p != slow) {
                                p = p->next;
                                slow = slow->next;
                            }
                            return p;
                        }
                    }
                    return nullptr;
                }
            """,
            "java": r"""
                static ListNode loopStart(ListNode head) {
                    ListNode slow = head, fast = head;
                    while (fast != null && fast.next != null) {
                        slow = slow.next;
                        fast = fast.next.next;
                        if (slow == fast) {
                            ListNode p = head;
                            while (p != slow) {
                                p = p.next;
                                slow = slow.next;
                            }
                            return p;
                        }
                    }
                    return null;
                }
            """,
        },
        tests=[
            "6\n11 22 33 44 55 66\n2",
            "4\n5 6 7 8\n-1",
            "1\n9\n-1",
            "1\n9\n0",
            "2\n1 2\n0",
            "2\n1 2\n1",
            "5\n3 3 3 3 3\n3",
            "7\n1 2 3 4 5 6 7\n6",
            "8\n0 0 1 1 0 0 1 1\n0",
        ],
        big=_cycle_big,
    ),
    # ------------------------------------------------------------------ 4
    P(
        id="drop-kth-from-the-end",
        title="Remove the k-th node from the end",
        difficulty="medium",
        patterns=["linked-list", "two-pointers"],
        related=["algo-ll-patterns"],
        statement="""
            A train's coaches are stored as a linked list from the engine end. The yard master says "detach the
            `k`-th coach **counting from the back**" (`k = 1` is the last coach). Remove that node and return the
            head of the shortened list.

            Try to do it in a single pass, without counting the length first.
        """,
        input_format="""
            The first line has `n`. The second line has the `n` values from head to tail. The third line has `k`.
        """,
        output_format="Print the remaining values from head to tail (an empty line if none are left).",
        constraints=["1 ≤ k ≤ n ≤ 4·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "If one pointer starts `k` nodes ahead of another and they move together, where is the back one when the front one hits the end?",
            "To unlink a node you need the node **before** it. What if that is the head itself?",
            "Start both pointers at a dummy node in front of the head. Move `fast` k steps, then both until `fast.next` is empty; `slow.next` is the node to drop.",
        ],
        approach="""
            Put a **dummy node** in front of the head, so that removing the head is no different from removing any
            other node. Start `fast` and `slow` at the dummy and move `fast` forward `k` steps. Now move both together
            until `fast` is on the last node. The gap between them stays exactly `k`, so `slow` stops on the node
            just **before** the `k`-th from the end. Unlink with `slow.next = slow.next.next` and return `dummy.next`.

            Correctness comes from the fixed gap: when `fast` is at the last node, the node `k - 1` places behind it
            is the `k`-th from the end, and `slow` is one further behind.

            **O(n) time in one pass, O(1) extra space.** The two-pass version (count, then walk `n - k` steps) is
            also fine. Traps: off-by-one in the gap (stop at `fast.next == null`, not `fast == null`), and returning
            the original `head` when the head itself was removed (`k = n`).
        """,
        complexity="O(n) time, O(1) extra space",
        tpl=_one_list_tpl(
            "values(remove_kth_from_end(head, k))", "values(removeKthFromEnd(head, k))", "values(removeKthFromEnd(head, (int) k))", extra="k"
        ),
        stub={
            "python": r"""
                def remove_kth_from_end(head: ListNode | None, k: int) -> ListNode | None:
                    # Remove the k-th node from the end (k = 1 is the last) and return the new head.
                    return head
            """,
            "cpp": r"""
                // Remove the k-th node from the end (k = 1 is the last) and return the new head.
                ListNode* removeKthFromEnd(ListNode* head, long long k) {
                    return head;
                }
            """,
            "java": r"""
                // Remove the k-th node from the end (k = 1 is the last) and return the new head.
                static ListNode removeKthFromEnd(ListNode head, int k) {
                    return head;
                }
            """,
        },
        sol={
            "python": r"""
                def remove_kth_from_end(head: ListNode | None, k: int) -> ListNode | None:
                    dummy = ListNode(0, head)
                    fast = slow = dummy
                    for _ in range(k):
                        fast = fast.next
                    while fast.next is not None:
                        fast = fast.next
                        slow = slow.next
                    slow.next = slow.next.next
                    return dummy.next
            """,
            "cpp": r"""
                ListNode* removeKthFromEnd(ListNode* head, long long k) {
                    ListNode dummy(0, head);
                    ListNode *fast = &dummy, *slow = &dummy;
                    for (long long i = 0; i < k; i++) fast = fast->next;
                    while (fast->next) {
                        fast = fast->next;
                        slow = slow->next;
                    }
                    slow->next = slow->next->next;
                    return dummy.next;
                }
            """,
            "java": r"""
                static ListNode removeKthFromEnd(ListNode head, int k) {
                    ListNode dummy = new ListNode(0, head);
                    ListNode fast = dummy, slow = dummy;
                    for (int i = 0; i < k; i++) fast = fast.next;
                    while (fast.next != null) {
                        fast = fast.next;
                        slow = slow.next;
                    }
                    slow.next = slow.next.next;
                    return dummy.next;
                }
            """,
        },
        tests=[
            "6\n10 20 30 40 50 60\n2",
            "4\n7 8 9 10\n4",
            "1\n5\n1",
            "2\n1 2\n1",
            "2\n1 2\n2",
            "5\n3 3 3 3 3\n3",
            "5\n-1 -2 -3 -4 -5\n1",
            "3\n1000000000 0 -1000000000\n2",
        ],
        big=_kth_end_big,
    ),
    # ------------------------------------------------------------------ 5
    P(
        id="zigzag-reorder-list",
        title="Shuffle a list: first, last, second, second-last...",
        difficulty="medium",
        patterns=["linked-list", "two-pointers"],
        related=["algo-ll-more"],
        statement="""
            A quiz show seats contestants from a linked list `L0 → L1 → … → L(n-1)`. To mix strong and new players,
            the host wants the order **first, last, second, second-last, …**:
            `L0 → L(n-1) → L1 → L(n-2) → L2 → …`.

            Rearrange the nodes **in place** (relink them; don't just rewrite values). Your function returns nothing;
            the program prints the list from the original head.
        """,
        input_format="The first line has `n`. The second line has the `n` values from head to tail.",
        output_format="Print the reordered values from head to tail.",
        constraints=["1 ≤ n ≤ 4·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "You need the back half of the list in reverse order. Which list operation gives you that?",
            "Find the middle with slow and fast pointers and cut the list in two there.",
            "Reverse the second half, then weave the two halves together one node from each.",
        ],
        approach="""
            Three classic steps, each O(n) with O(1) extra space:

            1. **Find the middle** with slow/fast pointers (fast moves two steps). Stop when `fast` can't move two more,
               so that the first half has the extra node when `n` is odd. Cut the list after `slow`.
            2. **Reverse the second half** in place. It now runs `L(n-1) → L(n-2) → …`.
            3. **Weave**: take one node from the first half, then one from the reversed second half, and repeat until
               the second half runs out. The first half is never shorter, so the leftover middle node (odd `n`) stays
               at the end naturally.

            The result is exactly `L0, L(n-1), L1, L(n-2), …` because the reversed half hands out nodes from the back
            in order. **O(n) time, O(1) extra space.** Copying nodes into an array also works but uses O(n) memory.
            Traps: forgetting to cut the first half (it creates a loop), and saving both `next` pointers before
            relinking during the weave.
        """,
        complexity="O(n) time, O(1) extra space",
        tpl={
            "python": _one_list_tpl("", "", "")["python"].replace("    print()\n", "    reorder(head)\n    print(values(head))\n"),
            "cpp": _one_list_tpl("", "", "")["cpp"].replace("    cout <<  << '\\n';\n", "    reorder(head);\n    cout << values(head) << '\\n';\n"),
            "java": _one_list_tpl("", "", "")["java"].replace(
                "        System.out.println();\n", "        reorder(head);\n        System.out.println(values(head));\n"
            ),
        },
        stub={
            "python": r"""
                def reorder(head: ListNode | None) -> None:
                    # Relink the nodes in place into the order L0, Ln-1, L1, Ln-2, ...
                    pass
            """,
            "cpp": r"""
                // Relink the nodes in place into the order L0, Ln-1, L1, Ln-2, ...
                void reorder(ListNode* head) {
                }
            """,
            "java": r"""
                // Relink the nodes in place into the order L0, Ln-1, L1, Ln-2, ...
                static void reorder(ListNode head) {
                }
            """,
        },
        sol={
            "python": r"""
                def reorder(head: ListNode | None) -> None:
                    if head is None or head.next is None:
                        return
                    slow = fast = head
                    while fast.next is not None and fast.next.next is not None:
                        slow = slow.next
                        fast = fast.next.next
                    second, slow.next = slow.next, None
                    prev = None
                    while second is not None:
                        nxt = second.next
                        second.next = prev
                        prev, second = second, nxt
                    first, second = head, prev
                    while second is not None:
                        n1, n2 = first.next, second.next
                        first.next = second
                        second.next = n1
                        first, second = n1, n2
            """,
            "cpp": r"""
                void reorder(ListNode* head) {
                    if (!head || !head->next) return;
                    ListNode *slow = head, *fast = head;
                    while (fast->next && fast->next->next) {
                        slow = slow->next;
                        fast = fast->next->next;
                    }
                    ListNode* second = slow->next;
                    slow->next = nullptr;
                    ListNode* prev = nullptr;
                    while (second) {
                        ListNode* nxt = second->next;
                        second->next = prev;
                        prev = second;
                        second = nxt;
                    }
                    ListNode* first = head;
                    second = prev;
                    while (second) {
                        ListNode* n1 = first->next;
                        ListNode* n2 = second->next;
                        first->next = second;
                        second->next = n1;
                        first = n1;
                        second = n2;
                    }
                }
            """,
            "java": r"""
                static void reorder(ListNode head) {
                    if (head == null || head.next == null) return;
                    ListNode slow = head, fast = head;
                    while (fast.next != null && fast.next.next != null) {
                        slow = slow.next;
                        fast = fast.next.next;
                    }
                    ListNode second = slow.next;
                    slow.next = null;
                    ListNode prev = null;
                    while (second != null) {
                        ListNode nxt = second.next;
                        second.next = prev;
                        prev = second;
                        second = nxt;
                    }
                    ListNode first = head;
                    second = prev;
                    while (second != null) {
                        ListNode n1 = first.next, n2 = second.next;
                        first.next = second;
                        second.next = n1;
                        first = n1;
                        second = n2;
                    }
                }
            """,
        },
        tests=[
            "6\n10 20 30 40 50 60",
            "5\n1 2 3 4 5",
            "1\n8",
            "2\n8 9",
            "3\n8 9 10",
            "4\n-1 -1 2 2",
            "7\n7 6 5 4 3 2 1",
            "8\n0 1 0 1 0 1 0 1",
        ],
        big=_reorder_big,
    ),
    # ------------------------------------------------------------------ 6
    P(
        id="add-numbers-stored-as-digit-lists",
        title="Add two huge numbers stored digit by digit",
        difficulty="medium",
        patterns=["linked-list", "math"],
        related=["algo-ll-more"],
        statement="""
            A banking ledger stores very large non-negative amounts as linked lists of digits, **least significant
            digit first**: the amount 4 07 512 is stored as `2 → 1 → 5 → 7 → 0 → 4`. Numbers have no leading zeros,
            except the number 0 itself (a single node `0`).

            Given two such lists, return the list for their sum, in the same format.
        """,
        input_format="""
            The first line has `n`, the second line the `n` digits of the first number (least significant first).
            The third line has `m`, the fourth line the `m` digits of the second number.
        """,
        output_format="Print the digits of the sum, least significant first, separated by spaces.",
        constraints=["1 ≤ n, m ≤ 5·10^4", "each value is a digit 0-9", "no leading zeros (the last digit is non-zero unless the number is 0)"],
        hints=[
            "This is school addition, and the lists already give you the digits in the order you add them.",
            "Walk both lists together, adding the two digits plus a carry. What if one list is shorter?",
            "Treat a missing digit as 0 and keep going while either list has nodes **or** the carry is 1.",
        ],
        approach="""
            Because the digits come least significant first, the lists are already in the order of column addition.
            Walk both lists at once with a `carry` (0 or 1). At each step take `x` from the first list (or 0 if it has
            ended) and `y` from the second (or 0), compute `s = x + y + carry`, append a node with `s % 10`, and set
            `carry = s // 10`. Continue **while either list has nodes or the carry is non-zero**, so that a final carry
            becomes a new top digit (`999 + 1 = 1000`).

            Build the answer behind a dummy head with a tail pointer. **O(max(n, m)) time**, and the result needs
            O(max(n, m)) new nodes. Converting the lists to built-in integers is not the point here, and in C++ and
            Java the numbers are far too large for 64 bits anyway. Traps: stopping when the shorter list ends, and
            dropping the last carry.
        """,
        complexity="O(max(n, m)) time, O(max(n, m)) space for the result",
        tpl=_two_list_tpl("values(add_lists(a, b))", "values(addLists(a, b))", "values(addLists(a, b))"),
        stub={
            "python": r"""
                def add_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
                    # Return the digit list (least significant first) of the sum of a and b.
                    return None
            """,
            "cpp": r"""
                // Return the digit list (least significant first) of the sum of a and b.
                ListNode* addLists(ListNode* a, ListNode* b) {
                    return nullptr;
                }
            """,
            "java": r"""
                // Return the digit list (least significant first) of the sum of a and b.
                static ListNode addLists(ListNode a, ListNode b) {
                    return null;
                }
            """,
        },
        sol={
            "python": r"""
                def add_lists(a: ListNode | None, b: ListNode | None) -> ListNode | None:
                    dummy = ListNode(0)
                    tail = dummy
                    carry = 0
                    while a is not None or b is not None or carry:
                        s = carry
                        if a is not None:
                            s += a.val
                            a = a.next
                        if b is not None:
                            s += b.val
                            b = b.next
                        tail.next = ListNode(s % 10)
                        tail = tail.next
                        carry = s // 10
                    return dummy.next
            """,
            "cpp": r"""
                ListNode* addLists(ListNode* a, ListNode* b) {
                    ListNode dummy(0);
                    ListNode* tail = &dummy;
                    int carry = 0;
                    while (a || b || carry) {
                        long long s = carry;
                        if (a) {
                            s += a->val;
                            a = a->next;
                        }
                        if (b) {
                            s += b->val;
                            b = b->next;
                        }
                        tail->next = new ListNode(s % 10);
                        tail = tail->next;
                        carry = s / 10;
                    }
                    return dummy.next;
                }
            """,
            "java": r"""
                static ListNode addLists(ListNode a, ListNode b) {
                    ListNode dummy = new ListNode(0, null);
                    ListNode tail = dummy;
                    long carry = 0;
                    while (a != null || b != null || carry != 0) {
                        long s = carry;
                        if (a != null) {
                            s += a.val;
                            a = a.next;
                        }
                        if (b != null) {
                            s += b.val;
                            b = b.next;
                        }
                        tail.next = new ListNode(s % 10, null);
                        tail = tail.next;
                        carry = s / 10;
                    }
                    return dummy.next;
                }
            """,
        },
        tests=[
            "3\n5 4 3\n2\n7 1",
            "3\n9 9 9\n1\n1",
            "1\n0\n1\n0",
            "1\n0\n3\n4 0 2",
            "1\n5\n1\n5",
            "4\n1 2 3 4\n4\n9 8 7 6",
            "6\n2 1 5 7 0 4\n6\n8 8 4 2 9 5",
            "2\n9 9\n5\n9 9 9 9 9",
        ],
        big=_add_big,
    ),
    # ------------------------------------------------------------------ 7
    P(
        id="reverse-chain-in-blocks-of-k",
        title="Reverse a linked list in blocks of k",
        difficulty="hard",
        patterns=["linked-list"],
        related=["algo-ll-more", "algo-ll-basics"],
        statement="""
            A parcel conveyor is modelled as a linked list. The sorting robot works in **blocks of `k` nodes**: it
            reverses the first `k` nodes, then the next `k`, and so on. If fewer than `k` nodes remain at the end,
            that last part stays in its original order.

            Relink the nodes (don't just swap values) and return the new head. Use O(1) extra memory.
        """,
        input_format="The first line has `n` and `k`. The second line has the `n` values from head to tail.",
        output_format="Print the values of the resulting list from head to tail.",
        constraints=["1 ≤ k ≤ n ≤ 4·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Before reversing a block, make sure it really has `k` nodes; otherwise leave it alone.",
            "Each reversed block must be stitched to the node before it and the node after it. Keep a pointer to the node just before the current block.",
            "Use a dummy head. For each block: find its k-th node, remember what follows it, reverse the block onto that follower, then link the previous tail to the k-th node.",
        ],
        approach="""
            Put a **dummy node** before the head and keep `group_prev`, the node right before the current block
            (initially the dummy).

            Repeat:

            1. Walk `k` steps from `group_prev` to find the block's last node `kth`. If the list ends first, stop:
               the short tail stays as it is.
            2. Remember `group_next = kth.next`.
            3. Reverse the block with the usual three-pointer loop, but start `prev` at `group_next`, so the block's
               old first node ends up pointing to the rest of the list.
            4. Link `group_prev.next = kth` (the new front of the block), and move `group_prev` to the old first node,
               which is now the block's last node.

            Every node is visited a constant number of times: **O(n) time, O(1) extra space.** Recursion per block is
            neater but uses O(n / k) stack. Traps: reversing a final block shorter than `k`, losing the link between
            blocks, and moving `group_prev` to the wrong end of the reversed block.
        """,
        complexity="O(n) time, O(1) extra space",
        tpl={
            "python": r"""
                from __future__ import annotations

                import sys


                @@PYLIST@@


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, k = int(data[0]), int(data[1])
                    head = build([int(x) for x in data[2 : 2 + n]])
                    print(values(reverse_in_blocks(head, k)))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@CPPLIST@@

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    ListNode* head = build(readVals(n));
                    cout << values(reverseInBlocks(head, k)) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@JLIST@@

                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        int k = nextInt();
                        ListNode head = build(nextLongs(n));
                        System.out.println(values(reverseInBlocks(head, k)));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def reverse_in_blocks(head: ListNode | None, k: int) -> ListNode | None:
                    # Reverse every full block of k nodes and return the new head.
                    return head
            """,
            "cpp": r"""
                // Reverse every full block of k nodes and return the new head.
                ListNode* reverseInBlocks(ListNode* head, int k) {
                    return head;
                }
            """,
            "java": r"""
                // Reverse every full block of k nodes and return the new head.
                static ListNode reverseInBlocks(ListNode head, int k) {
                    return head;
                }
            """,
        },
        sol={
            "python": r"""
                def reverse_in_blocks(head: ListNode | None, k: int) -> ListNode | None:
                    dummy = ListNode(0, head)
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
            """,
            "cpp": r"""
                ListNode* reverseInBlocks(ListNode* head, int k) {
                    ListNode dummy(0, head);
                    ListNode* groupPrev = &dummy;
                    while (true) {
                        ListNode* kth = groupPrev;
                        for (int i = 0; i < k && kth; i++) kth = kth->next;
                        if (!kth) break;
                        ListNode* groupNext = kth->next;
                        ListNode *prev = groupNext, *cur = groupPrev->next;
                        while (cur != groupNext) {
                            ListNode* nxt = cur->next;
                            cur->next = prev;
                            prev = cur;
                            cur = nxt;
                        }
                        ListNode* first = groupPrev->next;
                        groupPrev->next = kth;
                        groupPrev = first;
                    }
                    return dummy.next;
                }
            """,
            "java": r"""
                static ListNode reverseInBlocks(ListNode head, int k) {
                    ListNode dummy = new ListNode(0, head);
                    ListNode groupPrev = dummy;
                    while (true) {
                        ListNode kth = groupPrev;
                        for (int i = 0; i < k && kth != null; i++) kth = kth.next;
                        if (kth == null) break;
                        ListNode groupNext = kth.next;
                        ListNode prev = groupNext, cur = groupPrev.next;
                        while (cur != groupNext) {
                            ListNode nxt = cur.next;
                            cur.next = prev;
                            prev = cur;
                            cur = nxt;
                        }
                        ListNode first = groupPrev.next;
                        groupPrev.next = kth;
                        groupPrev = first;
                    }
                    return dummy.next;
                }
            """,
        },
        tests=[
            "8 3\n1 2 3 4 5 6 7 8",
            "6 2\n10 20 30 40 50 60",
            "1 1\n42",
            "5 1\n5 4 3 2 1",
            "5 5\n5 4 3 2 1",
            "4 3\n-1 -2 -3 -4",
            "9 3\n1 1 2 2 3 3 4 4 5",
            "7 4\n1000000000 2 3 4 5 6 -1000000000",
            "2 2\n0 1",
        ],
        big=_kgroup_big,
    ),
    # ------------------------------------------------------------------ 8
    P(
        id="chain-reads-same-both-ways",
        title="Does the linked list read the same both ways?",
        difficulty="easy",
        patterns=["linked-list", "two-pointers"],
        related=["algo-ll-more", "algo-ll-patterns"],
        statement="""
            A puzzle app stores a row of numbered tiles as a singly linked list. A row is a **palindrome** if it reads
            the same from the front and from the back, like `4 → 9 → 9 → 4`.

            Print `YES` if the list is a palindrome and `NO` otherwise. The easy way copies the values into an array;
            try to use only O(1) extra memory.
        """,
        input_format="The first line has `n`. The second line has the `n` values from head to tail.",
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ n ≤ 7·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "You can't walk a singly linked list backwards, but you can make half of it point backwards.",
            "Find the middle with slow and fast pointers.",
            "Reverse the second half in place, then compare it node by node with the first half (and reverse it back to be polite).",
        ],
        approach="""
            Walk `slow` one step and `fast` two steps from the head until `fast` runs out. Now `slow` is at the
            middle (the second middle when `n` is even). **Reverse the list from `slow` onward.** Then walk one pointer
            from the head and one from the reversed half's head, comparing values, until the reversed half ends. Any
            mismatch means `NO`.

            Why it works: the reversed half yields the last value, then the second-last, and so on, which is exactly
            what the front must match. For odd `n` the middle node ends both walks and is compared with itself, which
            is harmless.

            **O(n) time, O(1) extra space.** Good practice is to reverse the second half back afterwards so that the
            caller's list is unchanged. Traps: comparing nodes instead of values, and stopping early when the first
            pointer reaches the middle on even lengths.
        """,
        complexity="O(n) time, O(1) extra space",
        tpl=_one_list_tpl(
            '"YES" if is_palindrome(head) else "NO"', '(isPalindrome(head) ? "YES" : "NO")', 'isPalindrome(head) ? "YES" : "NO"'
        ),
        stub={
            "python": r"""
                def is_palindrome(head: ListNode | None) -> bool:
                    # Return True if the values read the same from both ends.
                    return False
            """,
            "cpp": r"""
                // Return true if the values read the same from both ends.
                bool isPalindrome(ListNode* head) {
                    return false;
                }
            """,
            "java": r"""
                // Return true if the values read the same from both ends.
                static boolean isPalindrome(ListNode head) {
                    return false;
                }
            """,
        },
        sol={
            "python": r"""
                def _reverse(node: ListNode | None) -> ListNode | None:
                    prev = None
                    while node is not None:
                        nxt = node.next
                        node.next = prev
                        prev, node = node, nxt
                    return prev


                def is_palindrome(head: ListNode | None) -> bool:
                    slow = fast = head
                    while fast is not None and fast.next is not None:
                        slow = slow.next
                        fast = fast.next.next
                    back = _reverse(slow)
                    ok = True
                    p, q = head, back
                    while q is not None:
                        if p.val != q.val:
                            ok = False
                            break
                        p, q = p.next, q.next
                    _reverse(back)  # put the list back as it was
                    return ok
            """,
            "cpp": r"""
                ListNode* reverseFrom(ListNode* node) {
                    ListNode* prev = nullptr;
                    while (node) {
                        ListNode* nxt = node->next;
                        node->next = prev;
                        prev = node;
                        node = nxt;
                    }
                    return prev;
                }

                bool isPalindrome(ListNode* head) {
                    ListNode *slow = head, *fast = head;
                    while (fast && fast->next) {
                        slow = slow->next;
                        fast = fast->next->next;
                    }
                    ListNode* back = reverseFrom(slow);
                    bool ok = true;
                    for (ListNode *p = head, *q = back; q; p = p->next, q = q->next) {
                        if (p->val != q->val) {
                            ok = false;
                            break;
                        }
                    }
                    reverseFrom(back);
                    return ok;
                }
            """,
            "java": r"""
                static ListNode reverseFrom(ListNode node) {
                    ListNode prev = null;
                    while (node != null) {
                        ListNode nxt = node.next;
                        node.next = prev;
                        prev = node;
                        node = nxt;
                    }
                    return prev;
                }

                static boolean isPalindrome(ListNode head) {
                    ListNode slow = head, fast = head;
                    while (fast != null && fast.next != null) {
                        slow = slow.next;
                        fast = fast.next.next;
                    }
                    ListNode back = reverseFrom(slow);
                    boolean ok = true;
                    for (ListNode p = head, q = back; q != null; p = p.next, q = q.next) {
                        if (p.val != q.val) {
                            ok = false;
                            break;
                        }
                    }
                    reverseFrom(back);
                    return ok;
                }
            """,
        },
        tests=[
            "4\n4 9 9 4",
            "5\n3 1 4 1 2",
            "1\n7",
            "2\n5 5",
            "2\n5 6",
            "3\n8 0 8",
            "6\n1 2 3 3 2 9",
            "5\n-4 -4 0 -4 -4",
            "4\n1000000000 -1000000000 -1000000000 1000000000",
            "7\n2 2 2 2 2 2 3",
        ],
        big=_pal_big,
    ),
    # ------------------------------------------------------------------ 9
    P(
        id="where-two-chains-merge",
        title="Where do two linked lists join?",
        difficulty="medium",
        patterns=["linked-list", "two-pointers"],
        related=["algo-ll-more"],
        statement="""
            Two bus routes start at different depots but, from some stop onward, share **the same stops** (the very
            same nodes in memory, not just equal numbers). Each route is a singly linked list. Given the two heads,
            return the first shared node, or nothing if the routes never join.

            The input describes each route's own part and the shared tail; your function only sees the two heads,
            and the program prints the position of the node you return in the first route.
        """,
        input_format="""
            The first line has `a`, the next line the `a` values of the first route's own part. Then a line with `b`
            and a line with the `b` values of the second route's own part. Then a line with `c` and a line with the
            `c` values of the shared tail. A values line is empty when its count is 0. Route 1 is own part A followed
            by the shared tail, route 2 is own part B followed by the same tail.
        """,
        output_format="Print the 0-based index (within route 1) of the first shared node, or `-1` if there is none.",
        constraints=["0 ≤ a, b, c ≤ 4·10^4", "a + c ≥ 1 and b + c ≥ 1", "values can repeat, so compare nodes, not values"],
        hints=[
            "If both routes had the same length before the shared part, you could walk them in step. They usually don't.",
            "Walking route 1 then route 2 covers the same number of nodes as walking route 2 then route 1.",
            "Run two pointers; when one falls off the end, send it to the other route's head. They meet at the join (or both become empty together).",
        ],
        approach="""
            Let route 1 be `A + C` and route 2 be `B + C` (lengths `a + c` and `b + c`). Start pointer `p` at route 1
            and `q` at route 2. Each step moves both one node; when `p` runs off the end it jumps to route 2's head,
            and when `q` runs off it jumps to route 1's head.

            After `a + c + b` steps, `p` has walked all of route 1 and then all of B, so it stands at the first node of
            `C`. After `b + c + a` steps, which is the same number, `q` is at that node too. They meet **exactly at
            the join**. If `c = 0`, both reach the end (`null`) at the same moment and the loop stops with no answer.

            **O(a + b + c) time, O(1) extra space.** Alternatives: compute both lengths and skip the difference on the
            longer route (same cost), or a hash set of route-1 nodes (O(n) memory). Trap: comparing **values**. Equal
            numbers can sit on different nodes, so compare node identity.
        """,
        complexity="O(a + b + c) time, O(1) extra space",
        tpl={
            "python": r"""
                from __future__ import annotations

                import sys


                @@PYLIST@@


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    k = 0
                    parts = []
                    for _ in range(3):
                        cnt = int(data[k])
                        parts.append([int(x) for x in data[k + 1 : k + 1 + cnt]])
                        k += 1 + cnt
                    tail = build(parts[2])

                    def attach(vals: list[int]) -> ListNode | None:
                        head = tail
                        for v in reversed(vals):
                            head = ListNode(v, head)
                        return head

                    head1, head2 = attach(parts[0]), attach(parts[1])
                    join = first_shared(head1, head2)
                    idx, p = 0, head1
                    while p is not None and p is not join:
                        p, idx = p.next, idx + 1
                    print(-1 if join is None or p is None else idx)


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@CPPLIST@@

                @@FUNC@@

                ListNode* attach(const vector<long long>& vals, ListNode* tail) {
                    ListNode* head = tail;
                    for (int i = (int)vals.size() - 1; i >= 0; i--) head = new ListNode(vals[i], head);
                    return head;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int a, b, c;
                    cin >> a;
                    vector<long long> va = readVals(a);
                    cin >> b;
                    vector<long long> vb = readVals(b);
                    cin >> c;
                    ListNode* tail = build(readVals(c));
                    ListNode* head1 = attach(va, tail);
                    ListNode* head2 = attach(vb, tail);
                    ListNode* join = firstShared(head1, head2);
                    int idx = 0;
                    ListNode* p = head1;
                    while (p && p != join) {
                        p = p->next;
                        idx++;
                    }
                    cout << (join && p ? idx : -1) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@JLIST@@

                    @@FUNC@@

                    @@READER@@

                    static ListNode attach(long[] vals, ListNode tail) {
                        ListNode head = tail;
                        for (int i = vals.length - 1; i >= 0; i--) head = new ListNode(vals[i], head);
                        return head;
                    }

                    public static void main(String[] args) throws IOException {
                        readAll();
                        long[] va = nextLongs(nextInt());
                        long[] vb = nextLongs(nextInt());
                        ListNode tail = build(nextLongs(nextInt()));
                        ListNode head1 = attach(va, tail);
                        ListNode head2 = attach(vb, tail);
                        ListNode join = firstShared(head1, head2);
                        int idx = 0;
                        ListNode p = head1;
                        while (p != null && p != join) {
                            p = p.next;
                            idx++;
                        }
                        System.out.println(join != null && p != null ? idx : -1);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def first_shared(h1: ListNode | None, h2: ListNode | None) -> ListNode | None:
                    # Return the first node that both lists share, or None.
                    return None
            """,
            "cpp": r"""
                // Return the first node that both lists share, or nullptr.
                ListNode* firstShared(ListNode* h1, ListNode* h2) {
                    return nullptr;
                }
            """,
            "java": r"""
                // Return the first node that both lists share, or null.
                static ListNode firstShared(ListNode h1, ListNode h2) {
                    return null;
                }
            """,
        },
        sol={
            "python": r"""
                def first_shared(h1: ListNode | None, h2: ListNode | None) -> ListNode | None:
                    p, q = h1, h2
                    while p is not q:
                        p = p.next if p is not None else h2
                        q = q.next if q is not None else h1
                    return p
            """,
            "cpp": r"""
                ListNode* firstShared(ListNode* h1, ListNode* h2) {
                    ListNode *p = h1, *q = h2;
                    while (p != q) {
                        p = p ? p->next : h2;
                        q = q ? q->next : h1;
                    }
                    return p;
                }
            """,
            "java": r"""
                static ListNode firstShared(ListNode h1, ListNode h2) {
                    ListNode p = h1, q = h2;
                    while (p != q) {
                        p = p != null ? p.next : h2;
                        q = q != null ? q.next : h1;
                    }
                    return p;
                }
            """,
        },
        tests=[
            "2\n4 1\n3\n5 6 1\n3\n8 4 5",
            "3\n2 6 4\n2\n1 5\n0\n",
            "0\n\n0\n\n2\n7 8",
            "0\n\n3\n1 2 3\n1\n9",
            "1\n3\n0\n\n2\n3 3",
            "4\n1 1 1 1\n1\n1\n2\n1 1",
            "1\n5\n1\n5\n0\n",
            "5\n9 8 7 6 5\n2\n0 0\n1\n-1",
        ],
        big=_meet_big,
    ),
    # ------------------------------------------------------------------ 10
    P(
        id="deep-copy-list-with-jump-links",
        title="Clone a linked list that has jump links",
        difficulty="hard",
        patterns=["linked-list", "hashing", "design"],
        related=["algo-ll-more"],
        statement="""
            A treasure-hunt app stores clues as a linked list. Besides `next`, every clue node has a `jump` link that
            points to **any** node of the same list (earlier, later, itself) or to nothing.

            Make a **deep copy**: brand-new nodes with the same values, whose `next` and `jump` links point into the
            copy exactly the way the original's links point into the original. Don't change the original list. Return
            the head of the copy.

            The program prints the copy's values and, for each copied node, the position its `jump` points to. If your
            copy reuses an original node it prints `SHARED`; if the original was changed it prints `CHANGED`.
        """,
        input_format="""
            The first line has `n`. The second line has the `n` values. The third line has `n` integers: for each node
            the 0-based index of the node its `jump` points to, or `-1` for nothing. Lines are empty when `n = 0`.
        """,
        output_format="""
            Print two lines: the copy's values from head to tail, and for each copied node the index its `jump`
            points to (or `-1`). Both lines are empty for an empty list.
        """,
        constraints=["0 ≤ n ≤ 2.5·10^4", "0 ≤ value ≤ 10^9", "-1 ≤ jump index < n"],
        hints=[
            "Copying `next` links is easy. The hard part: when you copy a `jump`, its target's copy may not exist yet.",
            "A hash map from each original node to its copy solves it in two passes. Can you avoid the map?",
            "Weave each copy right after its original (A → A' → B → B' …). Then `A'.jump = A.jump.next`. Finally unweave the two lists.",
        ],
        approach="""
            **With a map (O(n) extra space):** first pass, create a copy of every node and store `original → copy`.
            Second pass, set `copy.next = map[orig.next]` and `copy.jump = map[orig.jump]`.

            **Without a map (O(1) extra space):** use the list itself as the map.

            1. **Weave**: after every original node `X`, insert its copy `X'`, so the list reads `A → A' → B → B' → …`.
            2. **Jumps**: for each original `X`, its copy is `X.next`, and the copy of `X.jump` is `X.jump.next`. So set
               `X.next.jump = X.jump.next` (or nothing).
            3. **Unweave**: walk the list, restoring `X.next = X'.next` and linking each `X'` to the next copy.

            Each step is one pass: **O(n) time**. Traps: setting jumps before every copy exists, forgetting to restore
            the original's `next` links (the checker notices), and making the copy's `jump` point at an original
            node.
        """,
        complexity="O(n) time, O(1) extra space besides the copy",
        tpl={
            "python": r"""
                from __future__ import annotations

                import sys


                class Node:
                    __slots__ = ("val", "next", "jump")

                    def __init__(self, val: int) -> None:
                        self.val = val
                        self.next: Node | None = None
                        self.jump: Node | None = None


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    nodes = [Node(int(x)) for x in data[1 : 1 + n]]
                    jumps = [int(x) for x in data[1 + n : 1 + 2 * n]]
                    for i in range(n):
                        nodes[i].next = nodes[i + 1] if i + 1 < n else None
                        nodes[i].jump = nodes[jumps[i]] if jumps[i] >= 0 else None
                    copy = copy_list(nodes[0] if n else None)
                    for i in range(n):
                        if nodes[i].next is not (nodes[i + 1] if i + 1 < n else None) or nodes[i].jump is not (
                            nodes[jumps[i]] if jumps[i] >= 0 else None
                        ):
                            print("CHANGED")
                            return
                    original = {id(x) for x in nodes}
                    cnodes = []
                    p = copy
                    while p is not None and len(cnodes) <= n:
                        if id(p) in original:
                            print("SHARED")
                            return
                        cnodes.append(p)
                        p = p.next
                    where = {id(x): i for i, x in enumerate(cnodes)}
                    print(" ".join(str(x.val) for x in cnodes))
                    print(" ".join(str(-1 if x.jump is None else where.get(id(x.jump), -2)) for x in cnodes))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct Node {
                    long long val;
                    Node* next = nullptr;
                    Node* jump = nullptr;
                    explicit Node(long long v) : val(v) {}
                };

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<Node*> nodes(n);
                    for (auto& p : nodes) {
                        long long v;
                        cin >> v;
                        p = new Node(v);
                    }
                    vector<int> jumps(n);
                    for (auto& j : jumps) cin >> j;
                    for (int i = 0; i < n; i++) {
                        nodes[i]->next = i + 1 < n ? nodes[i + 1] : nullptr;
                        nodes[i]->jump = jumps[i] >= 0 ? nodes[jumps[i]] : nullptr;
                    }
                    Node* copy = copyList(n ? nodes[0] : nullptr);
                    for (int i = 0; i < n; i++) {
                        if (nodes[i]->next != (i + 1 < n ? nodes[i + 1] : nullptr) ||
                            nodes[i]->jump != (jumps[i] >= 0 ? nodes[jumps[i]] : nullptr)) {
                            cout << "CHANGED\n";
                            return 0;
                        }
                    }
                    unordered_set<Node*> original(nodes.begin(), nodes.end());
                    vector<Node*> cnodes;
                    for (Node* p = copy; p && (int)cnodes.size() <= n; p = p->next) {
                        if (original.count(p)) {
                            cout << "SHARED\n";
                            return 0;
                        }
                        cnodes.push_back(p);
                    }
                    unordered_map<Node*, int> where;
                    for (int i = 0; i < (int)cnodes.size(); i++) where[cnodes[i]] = i;
                    string line1, line2;
                    for (int i = 0; i < (int)cnodes.size(); i++) {
                        if (i) {
                            line1 += ' ';
                            line2 += ' ';
                        }
                        line1 += to_string(cnodes[i]->val);
                        Node* j = cnodes[i]->jump;
                        line2 += to_string(!j ? -1 : where.count(j) ? where[j] : -2);
                    }
                    cout << line1 << '\n' << line2 << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class Node {
                        long val;
                        Node next, jump;

                        Node(long val) {
                            this.val = val;
                        }
                    }

                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        Node[] nodes = new Node[n];
                        for (int i = 0; i < n; i++) nodes[i] = new Node(nextLong());
                        int[] jumps = new int[n];
                        for (int i = 0; i < n; i++) jumps[i] = nextInt();
                        for (int i = 0; i < n; i++) {
                            nodes[i].next = i + 1 < n ? nodes[i + 1] : null;
                            nodes[i].jump = jumps[i] >= 0 ? nodes[jumps[i]] : null;
                        }
                        Node copy = copyList(n > 0 ? nodes[0] : null);
                        for (int i = 0; i < n; i++) {
                            if (nodes[i].next != (i + 1 < n ? nodes[i + 1] : null)
                                    || nodes[i].jump != (jumps[i] >= 0 ? nodes[jumps[i]] : null)) {
                                System.out.println("CHANGED");
                                return;
                            }
                        }
                        Set<Node> original = Collections.newSetFromMap(new IdentityHashMap<>());
                        original.addAll(Arrays.asList(nodes));
                        List<Node> cnodes = new ArrayList<>();
                        for (Node p = copy; p != null && cnodes.size() <= n; p = p.next) {
                            if (original.contains(p)) {
                                System.out.println("SHARED");
                                return;
                            }
                            cnodes.add(p);
                        }
                        Map<Node, Integer> where = new IdentityHashMap<>();
                        for (int i = 0; i < cnodes.size(); i++) where.put(cnodes.get(i), i);
                        StringBuilder l1 = new StringBuilder(), l2 = new StringBuilder();
                        for (int i = 0; i < cnodes.size(); i++) {
                            if (i > 0) {
                                l1.append(' ');
                                l2.append(' ');
                            }
                            l1.append(cnodes.get(i).val);
                            Node j = cnodes.get(i).jump;
                            l2.append(j == null ? -1 : where.getOrDefault(j, -2));
                        }
                        System.out.println(l1);
                        System.out.println(l2);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def copy_list(head: Node | None) -> Node | None:
                    # Return the head of a deep copy (new nodes, same next/jump shape). Leave the original unchanged.
                    return None
            """,
            "cpp": r"""
                // Return the head of a deep copy (new nodes, same next/jump shape). Leave the original unchanged.
                Node* copyList(Node* head) {
                    return nullptr;
                }
            """,
            "java": r"""
                // Return the head of a deep copy (new nodes, same next/jump shape). Leave the original unchanged.
                static Node copyList(Node head) {
                    return null;
                }
            """,
        },
        sol={
            "python": r"""
                def copy_list(head: Node | None) -> Node | None:
                    cur = head
                    while cur is not None:  # weave: A -> A' -> B -> B' ...
                        cp = Node(cur.val)
                        cp.next = cur.next
                        cur.next = cp
                        cur = cp.next
                    cur = head
                    while cur is not None:  # copy jumps
                        cur.next.jump = cur.jump.next if cur.jump is not None else None
                        cur = cur.next.next
                    dummy = Node(0)
                    tail, cur = dummy, head
                    while cur is not None:  # unweave
                        cp = cur.next
                        cur.next = cp.next
                        tail.next = cp
                        tail = cp
                        cur = cur.next
                    return dummy.next
            """,
            "cpp": r"""
                Node* copyList(Node* head) {
                    for (Node* cur = head; cur; cur = cur->next->next) {
                        Node* cp = new Node(cur->val);
                        cp->next = cur->next;
                        cur->next = cp;
                    }
                    for (Node* cur = head; cur; cur = cur->next->next)
                        cur->next->jump = cur->jump ? cur->jump->next : nullptr;
                    Node dummy(0);
                    Node* tail = &dummy;
                    for (Node* cur = head; cur; cur = cur->next) {
                        Node* cp = cur->next;
                        cur->next = cp->next;
                        tail->next = cp;
                        tail = cp;
                    }
                    return dummy.next;
                }
            """,
            "java": r"""
                static Node copyList(Node head) {
                    for (Node cur = head; cur != null; cur = cur.next.next) {
                        Node cp = new Node(cur.val);
                        cp.next = cur.next;
                        cur.next = cp;
                    }
                    for (Node cur = head; cur != null; cur = cur.next.next)
                        cur.next.jump = cur.jump != null ? cur.jump.next : null;
                    Node dummy = new Node(0);
                    Node tail = dummy;
                    for (Node cur = head; cur != null; cur = cur.next) {
                        Node cp = cur.next;
                        cur.next = cp.next;
                        tail.next = cp;
                        tail = cp;
                    }
                    return dummy.next;
                }
            """,
        },
        tests=[
            "4\n12 7 30 5\n2 0 -1 3",
            "3\n1 2 3\n-1 -1 -1",
            "0\n\n",
            "1\n9\n0",
            "1\n9\n-1",
            "5\n4 4 4 4 4\n4 3 2 1 0",
            "6\n10 20 30 40 50 60\n5 5 5 0 0 0",
            "2\n1000000000 0\n1 1",
        ],
        big=_copy_big,
    ),
]
