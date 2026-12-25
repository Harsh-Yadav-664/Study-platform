"""Binary tree and binary search tree problems (DSA track)."""
from __future__ import annotations

import random
from collections import deque
from textwrap import dedent, indent

from plib import problem

# ---------------------------------------------------------------- shared program pieces

PY_HEAD = '''
import sys
import threading
from collections import deque


class TreeNode:
    def __init__(self, val: int):
        self.val = val
        self.left: "TreeNode | None" = None
        self.right: "TreeNode | None" = None


def read_tree(data: list[str], pos: int) -> tuple["TreeNode | None", int]:
    # Reads a count m, then m level-order tokens ("null" = no child). Returns (root, next position).
    m = int(data[pos])
    tokens = data[pos + 1 : pos + 1 + m]
    pos += 1 + m
    if not tokens or tokens[0] == "null":
        return None, pos
    root = TreeNode(int(tokens[0]))
    queue = deque([root])
    i = 1
    while queue and i < len(tokens):
        node = queue.popleft()
        if i < len(tokens) and tokens[i] != "null":
            node.left = TreeNode(int(tokens[i]))
            queue.append(node.left)
        i += 1
        if i < len(tokens) and tokens[i] != "null":
            node.right = TreeNode(int(tokens[i]))
            queue.append(node.right)
        i += 1
    return root, pos
'''

PY_TAIL = '''
sys.setrecursionlimit(1 << 20)
threading.stack_size(1 << 27)
threading.Thread(target=main).start()
'''

CPP_HEAD = '''
#include <bits/stdc++.h>
using namespace std;

struct TreeNode {
    int val;
    TreeNode* left = nullptr;
    TreeNode* right = nullptr;
    explicit TreeNode(int v) : val(v) {}
};

// Reads a count m, then m level-order tokens ("null" = no child).
TreeNode* readTree() {
    int m;
    cin >> m;
    vector<string> t(m);
    for (auto& s : t) cin >> s;
    if (t.empty() || t[0] == "null") return nullptr;
    TreeNode* root = new TreeNode(stoi(t[0]));
    queue<TreeNode*> q;
    q.push(root);
    size_t i = 1;
    while (!q.empty() && i < t.size()) {
        TreeNode* node = q.front();
        q.pop();
        if (i < t.size() && t[i] != "null") {
            node->left = new TreeNode(stoi(t[i]));
            q.push(node->left);
        }
        i++;
        if (i < t.size() && t[i] != "null") {
            node->right = new TreeNode(stoi(t[i]));
            q.push(node->right);
        }
        i++;
    }
    return root;
}
'''

JAVA_HEAD = '''
import java.io.*;
import java.util.*;

public class Main {
    static class TreeNode {
        int val;
        TreeNode left, right;

        TreeNode(int v) {
            val = v;
        }
    }

    static BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
    static StringTokenizer st;

    static String next() throws IOException {
        while (st == null || !st.hasMoreTokens()) st = new StringTokenizer(br.readLine());
        return st.nextToken();
    }

    // Reads a count m, then m level-order tokens ("null" = no child).
    static TreeNode readTree() throws IOException {
        int m = Integer.parseInt(next());
        String[] t = new String[m];
        for (int k = 0; k < m; k++) t[k] = next();
        if (m == 0 || t[0].equals("null")) return null;
        TreeNode root = new TreeNode(Integer.parseInt(t[0]));
        ArrayDeque<TreeNode> q = new ArrayDeque<>();
        q.add(root);
        int i = 1;
        while (!q.isEmpty() && i < m) {
            TreeNode node = q.poll();
            if (i < m && !t[i].equals("null")) {
                node.left = new TreeNode(Integer.parseInt(t[i]));
                q.add(node.left);
            }
            i++;
            if (i < m && !t[i].equals("null")) {
                node.right = new TreeNode(Integer.parseInt(t[i]));
                q.add(node.right);
            }
            i++;
        }
        return root;
    }
'''

JAVA_TAIL = '''
    public static void main(String[] args) {
        new Thread(null, () -> {
            try {
                run();
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        }, "main", 1 << 27).start();
    }
}
'''


def _d(s: str) -> str:
    return dedent(s).strip("\n")


def py(func: str, main: str) -> str:
    return _d(PY_HEAD) + "\n\n\n" + _d(func) + "\n\n\n" + _d(main) + "\n\n\n" + _d(PY_TAIL) + "\n"


def cpp(func: str, main: str) -> str:
    return _d(CPP_HEAD) + "\n\n" + _d(func) + "\n\n" + _d(main) + "\n"


def java(func: str, run: str) -> str:
    return (_d(JAVA_HEAD) + "\n\n" + indent(_d(func), "    ") + "\n\n" + indent(_d(run), "    ") + "\n\n"
            + _d(JAVA_TAIL) + "\n")


def langs(fs: dict, fsol: dict, mains: dict) -> tuple[dict, dict]:
    """fs / fsol: starter and solved function per language; mains: the shared reading/printing part."""
    build = {"python": py, "cpp": cpp, "java": java}
    return ({k: build[k](fs[k], mains[k]) for k in build}, {k: build[k](fsol[k], mains[k]) for k in build})


# ---------------------------------------------------------------- test helpers

def T(level: str) -> str:
    """A tree in the input format: token count, then the level-order tokens."""
    toks = level.split()
    return f"{len(toks)}\n{' '.join(toks)}"


def _shape(n: int, rnd: random.Random, deep: bool = False) -> tuple[list[int], list[int]]:
    """Random binary tree shape on nodes 0..n-1 with root 0 (deep=True makes long paths)."""
    left, right = [-1] * n, [-1] * n
    slots = [(0, 0), (0, 1)]
    for v in range(1, n):
        if deep and rnd.random() < 0.92:
            idx = len(slots) - 1 - rnd.randrange(2)
        else:
            idx = rnd.randrange(len(slots))
        u, side = slots[idx]
        slots[idx] = slots[-1]
        slots.pop()
        if side == 0:
            left[u] = v
        else:
            right[u] = v
        slots.append((v, 0))
        slots.append((v, 1))
    return left, right


def _level(vals: list[int], left: list[int], right: list[int]) -> str:
    out: list[str] = []
    q = deque([0] if vals else [])
    while q:
        u = q.popleft()
        if u < 0:
            out.append("null")
            continue
        out.append(str(vals[u]))
        q.append(left[u])
        q.append(right[u])
    while out and out[-1] == "null":
        out.pop()
    return f"{len(out)}\n{' '.join(out)}"


def _random_bst(n: int, rnd: random.Random, lo: int, hi: int) -> tuple[list[int], list[int], list[int]]:
    """BST built by inserting n distinct random values in random order."""
    vals = rnd.sample(range(lo, hi), n)
    left, right = [-1] * n, [-1] * n
    for i in range(1, n):
        u = 0
        while True:
            if vals[i] < vals[u]:
                if left[u] < 0:
                    left[u] = i
                    break
                u = left[u]
            else:
                if right[u] < 0:
                    right[u] = i
                    break
                u = right[u]
    return vals, left, right


def _zigzag_bst(n: int) -> tuple[list[int], list[int], list[int]]:
    """A BST that is one long path: values 1, n, 2, n-1, ... each the child of the one before."""
    order = []
    a, b = 1, n
    while a <= b:
        order.append(a)
        a += 1
        if a <= b:
            order.append(b)
            b -= 1
    left, right = [-1] * n, [-1] * n
    for i in range(1, n):
        if order[i] > order[i - 1]:
            right[i - 1] = i
        else:
            left[i - 1] = i
    return order, left, right


TREE_INPUT = (
    "The first line has `m`, the number of tokens. The second line has `m` tokens: the tree in level order, "
    "with `null` where a child is missing (`m = 0` means an empty tree)."
)

# ---------------------------------------------------------------- 1. max depth

_depth_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, _ = read_tree(data, 0)
            print(solve(root))
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            cout << solve(root) << '\\n';
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            System.out.println(solve(root));
        }
    """,
}
_depth_s, _depth_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None") -> int:
                # Return the number of nodes on the longest root-to-leaf path (0 for an empty tree).
                return 0
        """,
        "cpp": """
            // Return the number of nodes on the longest root-to-leaf path (0 for an empty tree).
            int solve(TreeNode* root) {
                return 0;
            }
        """,
        "java": """
            // Return the number of nodes on the longest root-to-leaf path (0 for an empty tree).
            static int solve(TreeNode root) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None") -> int:
                depth = 0
                level = [root] if root else []
                while level:
                    depth += 1
                    nxt = []
                    for node in level:
                        if node.left:
                            nxt.append(node.left)
                        if node.right:
                            nxt.append(node.right)
                    level = nxt
                return depth
        """,
        "cpp": """
            int solve(TreeNode* root) {
                if (!root) return 0;
                int depth = 0;
                queue<TreeNode*> q;
                q.push(root);
                while (!q.empty()) {
                    depth++;
                    for (int k = q.size(); k > 0; k--) {
                        TreeNode* node = q.front();
                        q.pop();
                        if (node->left) q.push(node->left);
                        if (node->right) q.push(node->right);
                    }
                }
                return depth;
            }
        """,
        "java": """
            static int solve(TreeNode root) {
                if (root == null) return 0;
                int depth = 0;
                ArrayDeque<TreeNode> q = new ArrayDeque<>();
                q.add(root);
                while (!q.isEmpty()) {
                    depth++;
                    for (int k = q.size(); k > 0; k--) {
                        TreeNode node = q.poll();
                        if (node.left != null) q.add(node.left);
                        if (node.right != null) q.add(node.right);
                    }
                }
                return depth;
            }
        """,
    },
    _depth_main,
)


def _depth_big():
    rnd = random.Random(701)
    n = 20_000
    l1, r1 = _shape(n, rnd, deep=True)
    l2, r2 = _shape(n, rnd)
    return [_level([rnd.randint(1, 99) for _ in range(n)], l1, r1),
            _level([rnd.randint(1, 99) for _ in range(n)], l2, r2)]


# ---------------------------------------------------------------- 2. level by level

_lvl_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, _ = read_tree(data, 0)
            levels = solve(root)
            if not levels:
                print("empty")
            else:
                print("\\n".join(" ".join(map(str, row)) for row in levels))
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            auto levels = solve(root);
            if (levels.empty()) cout << "empty\\n";
            for (auto& row : levels) {
                for (size_t k = 0; k < row.size(); k++) cout << row[k] << (k + 1 < row.size() ? ' ' : '\\n');
            }
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            List<List<Integer>> levels = solve(root);
            StringBuilder sb = new StringBuilder();
            if (levels.isEmpty()) sb.append("empty\\n");
            for (List<Integer> row : levels) {
                for (int k = 0; k < row.size(); k++) sb.append(row.get(k)).append(k + 1 < row.size() ? " " : "\\n");
            }
            System.out.print(sb);
        }
    """,
}
_lvl_s, _lvl_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None") -> list[list[int]]:
                # Return the values level by level, top to bottom, each level left to right.
                return []
        """,
        "cpp": """
            // Return the values level by level, top to bottom, each level left to right.
            vector<vector<int>> solve(TreeNode* root) {
                return {};
            }
        """,
        "java": """
            // Return the values level by level, top to bottom, each level left to right.
            static List<List<Integer>> solve(TreeNode root) {
                return new ArrayList<>();
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None") -> list[list[int]]:
                levels = []
                level = [root] if root else []
                while level:
                    levels.append([node.val for node in level])
                    nxt = []
                    for node in level:
                        if node.left:
                            nxt.append(node.left)
                        if node.right:
                            nxt.append(node.right)
                    level = nxt
                return levels
        """,
        "cpp": """
            vector<vector<int>> solve(TreeNode* root) {
                vector<vector<int>> levels;
                if (!root) return levels;
                queue<TreeNode*> q;
                q.push(root);
                while (!q.empty()) {
                    vector<int> row;
                    for (int k = q.size(); k > 0; k--) {
                        TreeNode* node = q.front();
                        q.pop();
                        row.push_back(node->val);
                        if (node->left) q.push(node->left);
                        if (node->right) q.push(node->right);
                    }
                    levels.push_back(row);
                }
                return levels;
            }
        """,
        "java": """
            static List<List<Integer>> solve(TreeNode root) {
                List<List<Integer>> levels = new ArrayList<>();
                if (root == null) return levels;
                ArrayDeque<TreeNode> q = new ArrayDeque<>();
                q.add(root);
                while (!q.isEmpty()) {
                    List<Integer> row = new ArrayList<>();
                    for (int k = q.size(); k > 0; k--) {
                        TreeNode node = q.poll();
                        row.add(node.val);
                        if (node.left != null) q.add(node.left);
                        if (node.right != null) q.add(node.right);
                    }
                    levels.add(row);
                }
                return levels;
            }
        """,
    },
    _lvl_main,
)


def _lvl_big():
    rnd = random.Random(702)
    n = 20_000
    l1, r1 = _shape(n, rnd)
    return [_level([rnd.randint(-999, 999) for _ in range(n)], l1, r1)]


# ---------------------------------------------------------------- 3. validate BST

_vb_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, _ = read_tree(data, 0)
            print("YES" if solve(root) else "NO")
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            cout << (solve(root) ? "YES" : "NO") << '\\n';
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            System.out.println(solve(root) ? "YES" : "NO");
        }
    """,
}
_vb_s, _vb_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None") -> bool:
                # Return True if the tree is a valid binary search tree (strictly smaller left, strictly larger right).
                return False
        """,
        "cpp": """
            // Return true if the tree is a valid binary search tree (strictly smaller left, strictly larger right).
            bool solve(TreeNode* root) {
                return false;
            }
        """,
        "java": """
            // Return true if the tree is a valid binary search tree (strictly smaller left, strictly larger right).
            static boolean solve(TreeNode root) {
                return false;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None") -> bool:
                # In-order traversal of a BST is strictly increasing, and only of a BST.
                stack = []
                node = root
                prev = None
                while stack or node:
                    while node:
                        stack.append(node)
                        node = node.left
                    node = stack.pop()
                    if prev is not None and node.val <= prev:
                        return False
                    prev = node.val
                    node = node.right
                return True
        """,
        "cpp": """
            bool solve(TreeNode* root) {
                vector<TreeNode*> stack;
                TreeNode* node = root;
                bool first = true;
                int prev = 0;
                while (!stack.empty() || node) {
                    while (node) {
                        stack.push_back(node);
                        node = node->left;
                    }
                    node = stack.back();
                    stack.pop_back();
                    if (!first && node->val <= prev) return false;
                    first = false;
                    prev = node->val;
                    node = node->right;
                }
                return true;
            }
        """,
        "java": """
            static boolean solve(TreeNode root) {
                ArrayDeque<TreeNode> stack = new ArrayDeque<>();
                TreeNode node = root;
                boolean first = true;
                int prev = 0;
                while (!stack.isEmpty() || node != null) {
                    while (node != null) {
                        stack.push(node);
                        node = node.left;
                    }
                    node = stack.pop();
                    if (!first && node.val <= prev) return false;
                    first = false;
                    prev = node.val;
                    node = node.right;
                }
                return true;
            }
        """,
    },
    _vb_main,
)


def _vb_big():
    rnd = random.Random(703)
    v1, l1, r1 = _random_bst(20_000, rnd, -10**6, 10**6)
    v2, l2, r2 = _zigzag_bst(20_000)
    # Break the long path deep down: the value just above the last node goes to the wrong side.
    v2[-1] = v2[-2] + (1 if l2[-2] == len(v2) - 1 else -1)
    return [_level(v1, l1, r1), _level(v2, l2, r2)]


# ---------------------------------------------------------------- 4. LCA in a BST

_two_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, pos = read_tree(data, 0)
            a, b = int(data[pos]), int(data[pos + 1])
            print(solve(root, a, b))
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            int a, b;
            cin >> a >> b;
            cout << solve(root, a, b) << '\\n';
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            int a = Integer.parseInt(next());
            int b = Integer.parseInt(next());
            System.out.println(solve(root, a, b));
        }
    """,
}
_bl_s, _bl_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None", a: int, b: int) -> int:
                # Return the value of the lowest node that has both a and b in its subtree.
                return -1
        """,
        "cpp": """
            // Return the value of the lowest node that has both a and b in its subtree.
            int solve(TreeNode* root, int a, int b) {
                return -1;
            }
        """,
        "java": """
            // Return the value of the lowest node that has both a and b in its subtree.
            static int solve(TreeNode root, int a, int b) {
                return -1;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None", a: int, b: int) -> int:
                node = root
                while node:
                    if a < node.val and b < node.val:
                        node = node.left
                    elif a > node.val and b > node.val:
                        node = node.right
                    else:
                        return node.val
                return -1
        """,
        "cpp": """
            int solve(TreeNode* root, int a, int b) {
                TreeNode* node = root;
                while (node) {
                    if (a < node->val && b < node->val) node = node->left;
                    else if (a > node->val && b > node->val) node = node->right;
                    else return node->val;
                }
                return -1;
            }
        """,
        "java": """
            static int solve(TreeNode root, int a, int b) {
                TreeNode node = root;
                while (node != null) {
                    if (a < node.val && b < node.val) node = node.left;
                    else if (a > node.val && b > node.val) node = node.right;
                    else return node.val;
                }
                return -1;
            }
        """,
    },
    _two_main,
)


def _bl_big():
    v, l, r = _zigzag_bst(20_000)
    # The two deepest nodes of the long path.
    return [_level(v, l, r) + f"\n{v[-1]} {v[-2]}"]


# ---------------------------------------------------------------- 5. LCA in a binary tree

_lca_s, _lca_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None", a: int, b: int) -> int:
                # Return the value of the lowest node that has both a and b in its subtree.
                return -1
        """,
        "cpp": """
            // Return the value of the lowest node that has both a and b in its subtree.
            int solve(TreeNode* root, int a, int b) {
                return -1;
            }
        """,
        "java": """
            // Return the value of the lowest node that has both a and b in its subtree.
            static int solve(TreeNode root, int a, int b) {
                return -1;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None", a: int, b: int) -> int:
                # Record every node's parent with a BFS, then walk up from a and from b.
                parent = {root.val: None}
                queue = deque([root])
                while queue:
                    node = queue.popleft()
                    for child in (node.left, node.right):
                        if child:
                            parent[child.val] = node.val
                            queue.append(child)
                ancestors = set()
                x = a
                while x is not None:
                    ancestors.add(x)
                    x = parent[x]
                y = b
                while y not in ancestors:
                    y = parent[y]
                return y
        """,
        "cpp": """
            int solve(TreeNode* root, int a, int b) {
                unordered_map<int, int> parent;
                parent[root->val] = INT_MIN;
                queue<TreeNode*> q;
                q.push(root);
                while (!q.empty()) {
                    TreeNode* node = q.front();
                    q.pop();
                    for (TreeNode* child : {node->left, node->right}) {
                        if (child) {
                            parent[child->val] = node->val;
                            q.push(child);
                        }
                    }
                }
                unordered_set<int> ancestors;
                for (int x = a; x != INT_MIN; x = parent[x]) ancestors.insert(x);
                int y = b;
                while (!ancestors.count(y)) y = parent[y];
                return y;
            }
        """,
        "java": """
            static int solve(TreeNode root, int a, int b) {
                HashMap<Integer, Integer> parent = new HashMap<>();
                parent.put(root.val, null);
                ArrayDeque<TreeNode> q = new ArrayDeque<>();
                q.add(root);
                while (!q.isEmpty()) {
                    TreeNode node = q.poll();
                    for (TreeNode child : new TreeNode[] {node.left, node.right}) {
                        if (child != null) {
                            parent.put(child.val, node.val);
                            q.add(child);
                        }
                    }
                }
                HashSet<Integer> ancestors = new HashSet<>();
                for (Integer x = a; x != null; x = parent.get(x)) ancestors.add(x);
                int y = b;
                while (!ancestors.contains(y)) y = parent.get(y);
                return y;
            }
        """,
    },
    _two_main,
)


def _lca_big():
    rnd = random.Random(705)
    out = []
    for deep in (True, False):
        n = 20_000
        l, r = _shape(n, rnd, deep=deep)
        vals = rnd.sample(range(1, 10**5), n)
        a, b = rnd.sample(range(n // 2, n), 2)
        out.append(_level(vals, l, r) + f"\n{vals[a]} {vals[b]}")
    return out


# ---------------------------------------------------------------- 6. diameter

_dia_s, _dia_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None") -> int:
                # Return the number of edges on the longest path between any two nodes.
                return 0
        """,
        "cpp": """
            // Return the number of edges on the longest path between any two nodes.
            int solve(TreeNode* root) {
                return 0;
            }
        """,
        "java": """
            // Return the number of edges on the longest path between any two nodes.
            static int solve(TreeNode root) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None") -> int:
                # BFS order reversed visits children before parents, so heights can be filled bottom-up.
                order = []
                queue = deque([root])
                while queue:
                    node = queue.popleft()
                    order.append(node)
                    if node.left:
                        queue.append(node.left)
                    if node.right:
                        queue.append(node.right)
                height = {None: 0}
                best = 0
                for node in reversed(order):
                    hl, hr = height[node.left], height[node.right]
                    best = max(best, hl + hr)
                    height[node] = 1 + max(hl, hr)
                return best
        """,
        "cpp": """
            int solve(TreeNode* root) {
                vector<TreeNode*> order{root};
                for (size_t k = 0; k < order.size(); k++) {
                    if (order[k]->left) order.push_back(order[k]->left);
                    if (order[k]->right) order.push_back(order[k]->right);
                }
                unordered_map<TreeNode*, int> height;
                height[nullptr] = 0;
                int best = 0;
                for (auto it = order.rbegin(); it != order.rend(); ++it) {
                    int hl = height[(*it)->left], hr = height[(*it)->right];
                    best = max(best, hl + hr);
                    height[*it] = 1 + max(hl, hr);
                }
                return best;
            }
        """,
        "java": """
            static int solve(TreeNode root) {
                ArrayList<TreeNode> order = new ArrayList<>();
                order.add(root);
                for (int k = 0; k < order.size(); k++) {
                    TreeNode node = order.get(k);
                    if (node.left != null) order.add(node.left);
                    if (node.right != null) order.add(node.right);
                }
                HashMap<TreeNode, Integer> height = new HashMap<>();
                int best = 0;
                for (int k = order.size() - 1; k >= 0; k--) {
                    TreeNode node = order.get(k);
                    int hl = node.left == null ? 0 : height.get(node.left);
                    int hr = node.right == null ? 0 : height.get(node.right);
                    best = Math.max(best, hl + hr);
                    height.put(node, 1 + Math.max(hl, hr));
                }
                return best;
            }
        """,
    },
    _depth_main,
)


def _dia_big():
    rnd = random.Random(706)
    n = 20_000
    l1, r1 = _shape(n, rnd, deep=True)
    l2, r2 = _shape(n, rnd)
    return [_level([rnd.randint(1, 99) for _ in range(n)], l1, r1),
            _level([rnd.randint(1, 99) for _ in range(n)], l2, r2)]


# ---------------------------------------------------------------- 7. downward paths with a sum

_ps_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, pos = read_tree(data, 0)
            target = int(data[pos])
            print(solve(root, target))
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            long long target;
            cin >> target;
            cout << solve(root, target) << '\\n';
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            long target = Long.parseLong(next());
            System.out.println(solve(root, target));
        }
    """,
}
_ps_s, _ps_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None", target: int) -> int:
                # Return how many downward paths (ancestor to descendant, one node or more) add up to target.
                return 0
        """,
        "cpp": """
            // Return how many downward paths (ancestor to descendant, one node or more) add up to target.
            long long solve(TreeNode* root, long long target) {
                return 0;
            }
        """,
        "java": """
            // Return how many downward paths (ancestor to descendant, one node or more) add up to target.
            static long solve(TreeNode root, long target) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None", target: int) -> int:
                # seen[s] = how many nodes on the current root path (plus the empty prefix) have prefix sum s.
                seen = {0: 1}
                total = 0
                stack = [(root, 0, False)]
                while stack:
                    node, above, leaving = stack.pop()
                    s = above + node.val
                    if leaving:
                        seen[s] -= 1
                        continue
                    total += seen.get(s - target, 0)
                    seen[s] = seen.get(s, 0) + 1
                    stack.append((node, above, True))
                    if node.right:
                        stack.append((node.right, s, False))
                    if node.left:
                        stack.append((node.left, s, False))
                return total
        """,
        "cpp": """
            long long solve(TreeNode* root, long long target) {
                struct Item {
                    TreeNode* node;
                    long long above;
                    bool leaving;
                };
                unordered_map<long long, long long> seen;
                seen[0] = 1;
                long long total = 0;
                vector<Item> stack{{root, 0, false}};
                while (!stack.empty()) {
                    Item it = stack.back();
                    stack.pop_back();
                    long long s = it.above + it.node->val;
                    if (it.leaving) {
                        seen[s]--;
                        continue;
                    }
                    auto f = seen.find(s - target);
                    if (f != seen.end()) total += f->second;
                    seen[s]++;
                    stack.push_back({it.node, it.above, true});
                    if (it.node->right) stack.push_back({it.node->right, s, false});
                    if (it.node->left) stack.push_back({it.node->left, s, false});
                }
                return total;
            }
        """,
        "java": """
            static long solve(TreeNode root, long target) {
                HashMap<Long, Long> seen = new HashMap<>();
                seen.put(0L, 1L);
                long total = 0;
                ArrayDeque<Object[]> stack = new ArrayDeque<>();
                stack.push(new Object[] {root, 0L, false});
                while (!stack.isEmpty()) {
                    Object[] it = stack.pop();
                    TreeNode node = (TreeNode) it[0];
                    long above = (Long) it[1];
                    boolean leaving = (Boolean) it[2];
                    long s = above + node.val;
                    if (leaving) {
                        seen.merge(s, -1L, Long::sum);
                        continue;
                    }
                    total += seen.getOrDefault(s - target, 0L);
                    seen.merge(s, 1L, Long::sum);
                    stack.push(new Object[] {node, above, true});
                    if (node.right != null) stack.push(new Object[] {node.right, s, false});
                    if (node.left != null) stack.push(new Object[] {node.left, s, false});
                }
                return total;
            }
        """,
    },
    _ps_main,
)


def _ps_big():
    rnd = random.Random(707)
    n = 20_000
    l1, r1 = _shape(n, rnd, deep=True)
    l2, r2 = _shape(n, rnd)
    return [_level([rnd.randint(-3, 3) for _ in range(n)], l1, r1) + "\n0",
            _level([rnd.randint(-50, 50) for _ in range(n)], l2, r2) + "\n7"]


# ---------------------------------------------------------------- 8. right side view

_rv_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, _ = read_tree(data, 0)
            view = solve(root)
            print(" ".join(map(str, view)) if view else "empty")
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            auto view = solve(root);
            if (view.empty()) cout << "empty";
            for (size_t k = 0; k < view.size(); k++) cout << (k ? " " : "") << view[k];
            cout << '\\n';
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            List<Integer> view = solve(root);
            StringBuilder sb = new StringBuilder();
            if (view.isEmpty()) sb.append("empty");
            for (int k = 0; k < view.size(); k++) sb.append(k > 0 ? " " : "").append(view.get(k));
            System.out.println(sb);
        }
    """,
}
_rv_s, _rv_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None") -> list[int]:
                # Return the rightmost value on each level, top to bottom.
                return []
        """,
        "cpp": """
            // Return the rightmost value on each level, top to bottom.
            vector<int> solve(TreeNode* root) {
                return {};
            }
        """,
        "java": """
            // Return the rightmost value on each level, top to bottom.
            static List<Integer> solve(TreeNode root) {
                return new ArrayList<>();
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None") -> list[int]:
                view = []
                level = [root] if root else []
                while level:
                    view.append(level[-1].val)
                    nxt = []
                    for node in level:
                        if node.left:
                            nxt.append(node.left)
                        if node.right:
                            nxt.append(node.right)
                    level = nxt
                return view
        """,
        "cpp": """
            vector<int> solve(TreeNode* root) {
                vector<int> view;
                if (!root) return view;
                queue<TreeNode*> q;
                q.push(root);
                while (!q.empty()) {
                    view.push_back(q.back()->val);
                    for (int k = q.size(); k > 0; k--) {
                        TreeNode* node = q.front();
                        q.pop();
                        if (node->left) q.push(node->left);
                        if (node->right) q.push(node->right);
                    }
                }
                return view;
            }
        """,
        "java": """
            static List<Integer> solve(TreeNode root) {
                List<Integer> view = new ArrayList<>();
                if (root == null) return view;
                ArrayDeque<TreeNode> q = new ArrayDeque<>();
                q.add(root);
                while (!q.isEmpty()) {
                    view.add(q.peekLast().val);
                    for (int k = q.size(); k > 0; k--) {
                        TreeNode node = q.poll();
                        if (node.left != null) q.add(node.left);
                        if (node.right != null) q.add(node.right);
                    }
                }
                return view;
            }
        """,
    },
    _rv_main,
)


def _rv_big():
    rnd = random.Random(708)
    n = 20_000
    l1, r1 = _shape(n, rnd, deep=True)
    return [_level([rnd.randint(1, 999) for _ in range(n)], l1, r1)]


# ---------------------------------------------------------------- 9. k-th smallest in a BST

_ks_main = {
    "python": """
        def main() -> None:
            data = sys.stdin.read().split()
            root, pos = read_tree(data, 0)
            k = int(data[pos])
            print(solve(root, k))
    """,
    "cpp": """
        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            TreeNode* root = readTree();
            int k;
            cin >> k;
            cout << solve(root, k) << '\\n';
        }
    """,
    "java": """
        static void run() throws IOException {
            TreeNode root = readTree();
            int k = Integer.parseInt(next());
            System.out.println(solve(root, k));
        }
    """,
}
_ks_s, _ks_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None", k: int) -> int:
                # Return the k-th smallest value in the search tree (k = 1 is the smallest).
                return -1
        """,
        "cpp": """
            // Return the k-th smallest value in the search tree (k = 1 is the smallest).
            int solve(TreeNode* root, int k) {
                return -1;
            }
        """,
        "java": """
            // Return the k-th smallest value in the search tree (k = 1 is the smallest).
            static int solve(TreeNode root, int k) {
                return -1;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None", k: int) -> int:
                stack = []
                node = root
                while stack or node:
                    while node:
                        stack.append(node)
                        node = node.left
                    node = stack.pop()
                    k -= 1
                    if k == 0:
                        return node.val
                    node = node.right
                return -1
        """,
        "cpp": """
            int solve(TreeNode* root, int k) {
                vector<TreeNode*> stack;
                TreeNode* node = root;
                while (!stack.empty() || node) {
                    while (node) {
                        stack.push_back(node);
                        node = node->left;
                    }
                    node = stack.back();
                    stack.pop_back();
                    if (--k == 0) return node->val;
                    node = node->right;
                }
                return -1;
            }
        """,
        "java": """
            static int solve(TreeNode root, int k) {
                ArrayDeque<TreeNode> stack = new ArrayDeque<>();
                TreeNode node = root;
                while (!stack.isEmpty() || node != null) {
                    while (node != null) {
                        stack.push(node);
                        node = node.left;
                    }
                    node = stack.pop();
                    if (--k == 0) return node.val;
                    node = node.right;
                }
                return -1;
            }
        """,
    },
    _ks_main,
)


def _ks_big():
    rnd = random.Random(709)
    v1, l1, r1 = _random_bst(20_000, rnd, -10**5, 10**5)
    v2, l2, r2 = _zigzag_bst(20_000)
    return [_level(v1, l1, r1) + "\n13579", _level(v2, l2, r2) + "\n19999"]


# ---------------------------------------------------------------- 10. preorder record to level order

_pre_main = {
    "python": """
        def to_level_order(root: "TreeNode | None") -> list[str]:
            out = []
            queue = deque([root])
            while queue:
                node = queue.popleft()
                if node is None:
                    out.append("null")
                    continue
                out.append(str(node.val))
                queue.append(node.left)
                queue.append(node.right)
            while out and out[-1] == "null":
                out.pop()
            return out


        def main() -> None:
            data = sys.stdin.read().split()
            m = int(data[0])
            root = solve(data[1 : 1 + m])
            out = to_level_order(root)
            print(len(out))
            print(" ".join(out))
    """,
    "cpp": """
        vector<string> toLevelOrder(TreeNode* root) {
            vector<string> out;
            queue<TreeNode*> q;
            q.push(root);
            while (!q.empty()) {
                TreeNode* node = q.front();
                q.pop();
                if (!node) {
                    out.push_back("null");
                    continue;
                }
                out.push_back(to_string(node->val));
                q.push(node->left);
                q.push(node->right);
            }
            while (!out.empty() && out.back() == "null") out.pop_back();
            return out;
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int m;
            cin >> m;
            vector<string> tokens(m);
            for (auto& s : tokens) cin >> s;
            auto out = toLevelOrder(solve(tokens));
            cout << out.size() << '\\n';
            for (size_t k = 0; k < out.size(); k++) cout << (k ? " " : "") << out[k];
            cout << '\\n';
        }
    """,
    "java": """
        static List<String> toLevelOrder(TreeNode root) {
            List<String> out = new ArrayList<>();
            LinkedList<TreeNode> q = new LinkedList<>();
            q.add(root);
            while (!q.isEmpty()) {
                TreeNode node = q.poll();
                if (node == null) {
                    out.add("null");
                    continue;
                }
                out.add(String.valueOf(node.val));
                q.add(node.left);
                q.add(node.right);
            }
            while (!out.isEmpty() && out.get(out.size() - 1).equals("null")) out.remove(out.size() - 1);
            return out;
        }

        static void run() throws IOException {
            int m = Integer.parseInt(next());
            String[] tokens = new String[m];
            for (int k = 0; k < m; k++) tokens[k] = next();
            List<String> out = toLevelOrder(solve(tokens));
            System.out.println(out.size());
            System.out.println(String.join(" ", out));
        }
    """,
}
_pre_s, _pre_sol = langs(
    {
        "python": """
            def solve(tokens: list[str]) -> "TreeNode | None":
                # Rebuild the tree from its preorder record ("#" = no node) and return its root.
                return None
        """,
        "cpp": """
            // Rebuild the tree from its preorder record ("#" = no node) and return its root.
            TreeNode* solve(const vector<string>& tokens) {
                return nullptr;
            }
        """,
        "java": """
            // Rebuild the tree from its preorder record ("#" = no node) and return its root.
            static TreeNode solve(String[] tokens) {
                return null;
            }
        """,
    },
    {
        "python": """
            def solve(tokens: list[str]) -> "TreeNode | None":
                if tokens[0] == "#":
                    return None
                root = TreeNode(int(tokens[0]))
                # Each stack entry is a node still waiting for a child: [node, how many children placed].
                stack = [[root, 0]]
                for tok in tokens[1:]:
                    child = None if tok == "#" else TreeNode(int(tok))
                    top = stack[-1]
                    if top[1] == 0:
                        top[0].left = child
                        top[1] = 1
                    else:
                        top[0].right = child
                        stack.pop()
                    if child:
                        stack.append([child, 0])
                return root
        """,
        "cpp": """
            TreeNode* solve(const vector<string>& tokens) {
                if (tokens[0] == "#") return nullptr;
                TreeNode* root = new TreeNode(stoi(tokens[0]));
                // Nodes still waiting for a child, with how many children are placed so far.
                vector<pair<TreeNode*, int>> stack{{root, 0}};
                for (size_t k = 1; k < tokens.size(); k++) {
                    TreeNode* child = tokens[k] == "#" ? nullptr : new TreeNode(stoi(tokens[k]));
                    auto& top = stack.back();
                    if (top.second == 0) {
                        top.first->left = child;
                        top.second = 1;
                    } else {
                        top.first->right = child;
                        stack.pop_back();
                    }
                    if (child) stack.push_back({child, 0});
                }
                return root;
            }
        """,
        "java": """
            static TreeNode solve(String[] tokens) {
                if (tokens[0].equals("#")) return null;
                TreeNode root = new TreeNode(Integer.parseInt(tokens[0]));
                // Nodes still waiting for a child; placed[d] = children placed for the node at depth d.
                ArrayList<TreeNode> stack = new ArrayList<>();
                ArrayList<Integer> placed = new ArrayList<>();
                stack.add(root);
                placed.add(0);
                for (int k = 1; k < tokens.length; k++) {
                    TreeNode child = tokens[k].equals("#") ? null : new TreeNode(Integer.parseInt(tokens[k]));
                    int top = stack.size() - 1;
                    if (placed.get(top) == 0) {
                        stack.get(top).left = child;
                        placed.set(top, 1);
                    } else {
                        stack.get(top).right = child;
                        stack.remove(top);
                        placed.remove(top);
                    }
                    if (child != null) {
                        stack.add(child);
                        placed.add(0);
                    }
                }
                return root;
            }
        """,
    },
    _pre_main,
)


def _preorder(vals, left, right) -> str:
    out = []
    stack = [0]
    while stack:
        u = stack.pop()
        if u < 0:
            out.append("#")
            continue
        out.append(str(vals[u]))
        stack.append(right[u])
        stack.append(left[u])
    return f"{len(out)}\n{' '.join(out)}"


def P(s: str) -> str:
    toks = s.split()
    return f"{len(toks)}\n{' '.join(toks)}"


def _pre_big():
    rnd = random.Random(710)
    n = 20_000
    l1, r1 = _shape(n, rnd, deep=True)
    l2, r2 = _shape(n, rnd)
    return [_preorder([rnd.randint(-99, 99) for _ in range(n)], l1, r1),
            _preorder([rnd.randint(0, 999) for _ in range(n)], l2, r2)]


# ---------------------------------------------------------------- 11. maximum path sum

_mp_s, _mp_sol = langs(
    {
        "python": """
            def solve(root: "TreeNode | None") -> int:
                # Return the largest sum of a path (one node or more, never revisiting a node) anywhere in the tree.
                return 0
        """,
        "cpp": """
            // Return the largest sum of a path (one node or more, never revisiting a node) anywhere in the tree.
            long long solve(TreeNode* root) {
                return 0;
            }
        """,
        "java": """
            // Return the largest sum of a path (one node or more, never revisiting a node) anywhere in the tree.
            static long solve(TreeNode root) {
                return 0;
            }
        """,
    },
    {
        "python": """
            def solve(root: "TreeNode | None") -> int:
                order = []
                queue = deque([root])
                while queue:
                    node = queue.popleft()
                    order.append(node)
                    if node.left:
                        queue.append(node.left)
                    if node.right:
                        queue.append(node.right)
                # down[node] = best sum of a path that starts at node and goes down (it may stop at node).
                down = {None: 0}
                best = root.val
                for node in reversed(order):
                    gl = max(0, down[node.left])
                    gr = max(0, down[node.right])
                    best = max(best, node.val + gl + gr)
                    down[node] = node.val + max(gl, gr)
                return best
        """,
        "cpp": """
            long long solve(TreeNode* root) {
                vector<TreeNode*> order{root};
                for (size_t k = 0; k < order.size(); k++) {
                    if (order[k]->left) order.push_back(order[k]->left);
                    if (order[k]->right) order.push_back(order[k]->right);
                }
                // down[node] = best sum of a path that starts at node and goes down (it may stop at node).
                unordered_map<TreeNode*, long long> down;
                down[nullptr] = 0;
                long long best = root->val;
                for (auto it = order.rbegin(); it != order.rend(); ++it) {
                    TreeNode* node = *it;
                    long long gl = max(0LL, down[node->left]);
                    long long gr = max(0LL, down[node->right]);
                    best = max(best, node->val + gl + gr);
                    down[node] = node->val + max(gl, gr);
                }
                return best;
            }
        """,
        "java": """
            static long solve(TreeNode root) {
                ArrayList<TreeNode> order = new ArrayList<>();
                order.add(root);
                for (int k = 0; k < order.size(); k++) {
                    TreeNode node = order.get(k);
                    if (node.left != null) order.add(node.left);
                    if (node.right != null) order.add(node.right);
                }
                // down[node] = best sum of a path that starts at node and goes down (it may stop at node).
                HashMap<TreeNode, Long> down = new HashMap<>();
                long best = root.val;
                for (int k = order.size() - 1; k >= 0; k--) {
                    TreeNode node = order.get(k);
                    long gl = node.left == null ? 0 : Math.max(0, down.get(node.left));
                    long gr = node.right == null ? 0 : Math.max(0, down.get(node.right));
                    best = Math.max(best, node.val + gl + gr);
                    down.put(node, node.val + Math.max(gl, gr));
                }
                return best;
            }
        """,
    },
    _depth_main,
)


def _mp_big():
    rnd = random.Random(711)
    n = 20_000
    l1, r1 = _shape(n, rnd, deep=True)
    l2, r2 = _shape(n, rnd)
    return [_level([rnd.randint(-999, 1000) for _ in range(n)], l1, r1),
            _level([rnd.choice([999999, -999999, 5, -3]) for _ in range(n)], l2, r2)]


# ---------------------------------------------------------------- the problems

PROBLEMS = [
    problem(
        id="tree-height-count-levels",
        title="How many generations deep",
        difficulty="easy",
        track="dsa",
        patterns=["trees", "bfs", "dfs"],
        related=["algo-tree-basics"],
        statement="""
            A family keeps its history as a binary tree: each person has at most two children listed, a left one
            and a right one. The elders want to know how many generations the record covers.

            Print the **depth** of the tree: the number of nodes on the longest path from the root down to a leaf.
            An empty tree has depth 0, and a tree with only a root has depth 1.
        """,
        input_format=TREE_INPUT,
        output_format="Print one integer: the depth.",
        constraints=["0 ≤ number of nodes ≤ 2·10^4", "1 ≤ value ≤ 10^9", "the tree can be very lopsided (a long path)"],
        hints=[
            "The depth of a tree is one more than the deeper of its two subtrees.",
            "Without recursion: walk the tree level by level and count how many levels you see.",
            "Keep a list of the current level's nodes, build the next level from their children, and stop when it is empty.",
        ],
        approach="""
            Two equally good views:

            - **Recursive:** `depth(node) = 0` for a missing node, otherwise `1 + max(depth(left), depth(right))`.
            - **Level by level (BFS):** start with `[root]`, repeatedly replace the list with all children of its
              nodes, and count the rounds. Each round is one level, so the count is the depth.

            Every node is looked at once, so both are **O(n) time**. The recursive version uses stack space equal to
            the depth, which can be `n` on a lopsided tree; BFS uses space equal to the widest level. A common trap is
            counting edges instead of nodes: a single root has depth 1 here, not 0. Another is forgetting the empty
            tree, whose depth is 0.
        """,
        complexity="O(n) time, O(n) space",
        starter=_depth_s,
        solution=_depth_sol,
        tests=[
            T("4 6 12 null null 3 8"),
            T("5 null 8 null 11 4"),
            T(""),
            T("42"),
            T("1 2 3 4 5 6 7"),
            T("1 2 null 3 null 4 null 5"),
            T("1 2 3 null null null 4 null 5 6"),
            T("7 7 7 7 null null 7"),
            T("1 null 2 3"),
            T("10 20 30 40 null null 50 60 null null 70 null null 80"),
        ],
        big=_depth_big,
    ),
    problem(
        id="tree-print-levels-lines",
        title="Print a tree one level per line",
        difficulty="easy",
        track="dsa",
        patterns=["trees", "bfs"],
        related=["algo-tree-basics"],
        statement="""
            A school arranges its house captains in a binary tree for the annual photo: the head captain stands in the
            top row, their two deputies in the row below, and so on.

            Print the tree **level by level**: the root's level first, then the next level, and so on. Within a level,
            print values from left to right.
        """,
        input_format=TREE_INPUT,
        output_format="""
            Print one line per level with that level's values separated by spaces. If the tree is empty, print
            `empty`.
        """,
        constraints=["0 ≤ number of nodes ≤ 2·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Which data structure gives you nodes in the order they were discovered?",
            "A queue visits nodes level by level. The trick is knowing where one level ends.",
            "At the start of each round, the queue holds exactly one whole level: remember its size and pop that many.",
        ],
        approach="""
            This is breadth-first search on a tree. Put the root in a queue. At the start of each round the queue
            holds **exactly one level**, so read its size `k`, pop `k` nodes, record their values as one row, and
            push their children (left before right). The children pushed during the round make up the next level.

            Why it works: nodes enter the queue in level order, and children of level `d` are pushed only while
            level `d` is being popped, so levels never mix. Each node is pushed and popped once, giving **O(n) time**
            and O(width) extra space.

            A common trap is using a single loop without the size snapshot: you then cannot tell where a level
            ends. Another is pushing missing children; skip them.
        """,
        complexity="O(n) time, O(n) space",
        starter=_lvl_s,
        solution=_lvl_sol,
        tests=[
            T("4 2 6 1 3 5 7"),
            T("10 null 20 15 25"),
            T(""),
            T("-5"),
            T("1 2 3 4 null null 5 null 6 7"),
            T("0 0 0 null 0 0 null"),
            T("9 8 null 7 null 6"),
            T("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15"),
            T("100 -100 50 null null -1 null 2"),
        ],
        big=_lvl_big,
    ),
    problem(
        id="bst-check-strict-order",
        title="Is this a valid search tree?",
        difficulty="medium",
        track="dsa",
        patterns=["trees", "dfs", "bst"],
        related=["algo-tree-bst", "algo-tree-iterative"],
        statement="""
            A library's catalogue system stores book codes in a binary tree that is supposed to be a **binary search
            tree**: for every node, *every* code in its left subtree is strictly smaller, and *every* code in its
            right subtree is strictly larger. After a buggy update, nobody is sure the rule still holds.

            Print `YES` if the tree is a valid binary search tree and `NO` otherwise. Equal codes anywhere break the
            rule.
        """,
        input_format=TREE_INPUT,
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ number of nodes ≤ 2·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Checking only each node against its own two children is not enough. Can you build a tree that passes that test but is still wrong?",
            "Every node has a range of allowed values set by its ancestors. Alternatively: what does an in-order walk of a BST look like?",
            "Walk the tree in order (left, node, right) and check that each value is strictly greater than the one before it.",
        ],
        approach="""
            The rule is about whole subtrees, not just children. In `10 → (5, 15)` with `6` as the left child of `15`,
            every parent-child pair looks fine, but `6` sits in the right subtree of `10`, so the tree is invalid.

            Two correct ways:

            - **Ranges:** pass down an open interval `(low, high)`. The root allows everything; going left sets
              `high = node.val`, going right sets `low = node.val`. Every node must lie strictly inside its interval.
            - **In-order:** a tree is a BST exactly when its in-order sequence (left, node, right) is strictly
              increasing. Walk it with an explicit stack and compare each value with the previous one.

            Both are **O(n) time**, O(h) extra space for height `h`. Traps: checking only children, allowing equal
            values, and using a sentinel like `INT_MIN` as "no previous value", which breaks when a real value equals
            the sentinel. Use a flag instead.
        """,
        complexity="O(n) time, O(h) space",
        starter=_vb_s,
        solution=_vb_sol,
        tests=[
            T("20 10 30 5 15 25 35"),
            T("20 10 30 5 25"),
            T("7"),
            T("5 5"),
            T("10 5 15 null null 6 20"),
            T("-10 -20 0 null -15 -5 10"),
            T("2 1 3 null null 2"),
            T("1000000000 -1000000000"),
            T("50 30 70 20 40 60 80 null 25 35 45 null 65"),
            T("50 30 70 20 40 60 80 null 25 35 55 null 65"),
            T("1 null 2 null 3 null 4 null 3"),
        ],
        big=_vb_big,
    ),
    problem(
        id="bst-shared-boss-two-values",
        title="Lowest shared ancestor in a search tree",
        difficulty="easy",
        track="dsa",
        patterns=["trees", "bst"],
        related=["algo-tree-bst", "algo-tree-problems"],
        statement="""
            Ticket numbers at a railway reservation office are kept in a **binary search tree** (left subtree
            smaller, right subtree larger, all values distinct). Two tickets `a` and `b` are in the tree.

            Find their **lowest common ancestor**: the deepest node that has both `a` and `b` in its subtree. A node
            counts as being in its own subtree, so if `a` is an ancestor of `b`, the answer is `a`. Print its value.
        """,
        input_format=TREE_INPUT + " The third line has `a` and `b`.",
        output_format="Print the value of the lowest common ancestor.",
        constraints=[
            "1 ≤ number of nodes ≤ 2·10^4",
            "-10^9 ≤ value ≤ 10^9, all values distinct",
            "a and b are both in the tree (they may be equal)",
        ],
        hints=[
            "Compare `a` and `b` with the root. What does it mean if both are smaller?",
            "If both are smaller, the answer is in the left subtree; if both are larger, it's in the right one.",
            "The first node where `a` and `b` stop being on the same side (or one of them equals the node) is the answer.",
        ],
        approach="""
            The search-tree order tells you which way to go without looking at the whole tree. Start at the root:

            - if `a` and `b` are both **smaller** than the node, both live in the left subtree, so move left;
            - if both are **larger**, move right;
            - otherwise they split here (or one of them *is* this node), so this node is the lowest common ancestor.

            Why it's correct: as long as both values are on the same side, every common ancestor is also on that
            side, so nothing is lost by moving. At the split node, `a` and `b` are in different subtrees (or one is
            the node itself), so no deeper node holds both.

            The walk visits one node per level: **O(h) time** for height `h`, O(1) extra space. A common trap is
            solving it like a general binary tree (O(n)) and ignoring the order, or forgetting the case `a == b`.
        """,
        complexity="O(h) time, O(1) space",
        starter=_bl_s,
        solution=_bl_sol,
        tests=[
            T("50 30 70 20 40 60 80 null 25 35 45 null 65") + "\n25 45",
            T("50 30 70 20 40 60 80 null 25 35 45 null 65") + "\n30 35",
            T("50 30 70 20 40 60 80 null 25 35 45 null 65") + "\n25 65",
            T("50 30 70 20 40 60 80 null 25 35 45 null 65") + "\n65 80",
            T("8") + "\n8 8",
            T("-3 -8 4 null -5 0 9") + "\n-5 -8",
            T("-3 -8 4 null -5 0 9") + "\n0 9",
            T("10 null 20 null 30 null 40") + "\n40 30",
            T("10 null 20 null 30 null 40") + "\n10 40",
            T("100 50 null 25 75 null null 60 90") + "\n60 90",
        ],
        big=_bl_big,
    ),
    problem(
        id="tree-lowest-common-ancestor-values",
        title="Closest common ancestor in a family tree",
        difficulty="medium",
        track="dsa",
        patterns=["trees", "dfs", "bfs"],
        related=["algo-tree-problems"],
        statement="""
            A family tree is stored as a binary tree where each person has a unique ID number. It is **not** a
            search tree: IDs can be in any order.

            Given two people `a` and `b` in the tree, print the ID of their **lowest common ancestor**: the deepest
            person who has both of them in their subtree. A person counts as being in their own subtree, so if `a` is
            an ancestor of `b`, the answer is `a`.
        """,
        input_format=TREE_INPUT + " The third line has `a` and `b`.",
        output_format="Print the ID of the lowest common ancestor.",
        constraints=[
            "1 ≤ number of nodes ≤ 2·10^4",
            "1 ≤ ID ≤ 10^9, all IDs distinct",
            "a and b are both in the tree (they may be equal)",
        ],
        hints=[
            "Unlike a search tree, the values don't tell you which way to go. What could you record about every node first?",
            "If you knew each node's parent, you could list all ancestors of `a` by walking up.",
            "Put all ancestors of `a` (including `a`) in a set, then walk up from `b` until you hit that set.",
        ],
        approach="""
            Two standard solutions:

            - **Parent pointers:** a BFS from the root records `parent[child] = node`. Walk up from `a` and put
              every node on the way (including `a`) into a set. Then walk up from `b`; the first node already in the
              set is the answer, because it's the deepest node that is an ancestor of both.
            - **One recursive pass:** return "found something" from each subtree. The first node where `a` and `b`
              come from different sides (or the node is one of them while the other is below) is the answer.

            Both take **O(n) time** and O(n) space. The parent-pointer method avoids deep recursion, which matters on
            a long, lopsided tree. A common trap is returning as soon as you find `a`, without checking whether `b`
            is below it; with the "own subtree" rule that is right, but only because both are guaranteed to exist.
        """,
        complexity="O(n) time, O(n) space",
        starter=_lca_s,
        solution=_lca_sol,
        tests=[
            T("6 4 9 1 7 3 2 null null 8 5") + "\n8 5",
            T("6 4 9 1 7 3 2 null null 8 5") + "\n4 5",
            T("6 4 9 1 7 3 2 null null 8 5") + "\n1 2",
            T("6 4 9 1 7 3 2 null null 8 5") + "\n6 3",
            T("11") + "\n11 11",
            T("5 null 3 null 9 null 1") + "\n1 3",
            T("5 null 3 null 9 null 1") + "\n9 9",
            T("10 20 30 40 50 60 70 80 90") + "\n80 50",
            T("10 20 30 40 50 60 70 80 90") + "\n90 70",
            T("7 12 5") + "\n12 5",
        ],
        big=_lca_big,
    ),
    problem(
        id="tree-longest-path-edges",
        title="Longest walk between two nodes of a tree",
        difficulty="easy",
        track="dsa",
        patterns=["trees", "dfs"],
        related=["algo-tree-problems", "algo-tree-dp"],
        statement="""
            Rooms in a museum are connected like a binary tree: each room opens into at most two rooms further in. A
            guard wants to know the longest walk possible between two rooms without visiting any room twice.

            Print the **diameter** of the tree: the number of **edges** on the longest path between any two nodes.
            The path does not have to pass through the root.
        """,
        input_format=TREE_INPUT,
        output_format="Print one integer: the diameter in edges.",
        constraints=["1 ≤ number of nodes ≤ 2·10^4", "1 ≤ value ≤ 10^9"],
        hints=[
            "Every path has one highest node. What does the longest path through a given highest node look like?",
            "Through node `x`, the best path goes down the deepest branch on the left and the deepest on the right.",
            "Compute every subtree's height bottom-up; at each node, `height(left) + height(right)` is a candidate answer.",
        ],
        approach="""
            Any path in a tree has a single topmost node. If that node is `x`, the longest such path goes from the
            deepest node of `x`'s left subtree, up to `x`, and down to the deepest node of its right subtree. Its
            length in edges is `height(left) + height(right)`, where height counts nodes (0 for a missing child).

            So compute heights **bottom-up** and track the best `height(left) + height(right)` over all nodes. A
            recursive post-order does this naturally; without recursion, take the BFS order and process it in
            reverse, which always handles children before parents.

            Each node is processed once: **O(n) time**, O(n) space. The classic trap is assuming the longest path
            passes through the root; a tall left subtree with a tiny right side breaks that. Also be consistent about
            counting edges versus nodes.
        """,
        complexity="O(n) time, O(n) space",
        starter=_dia_s,
        solution=_dia_sol,
        tests=[
            T("4 7 1 6 2"),
            T("1 2 null 3 4 5 null null 6 7 null null 8"),
            T("1"),
            T("1 2"),
            T("1 null 2 null 3 null 4"),
            T("1 2 3 4 5 6 7"),
            T("5 5 5 5 5 null null 5 5 null 5"),
            T("1 2 3 null null 4 5 6 null null 7 8 null null 9"),
            T("9 8 null 7 6 5 null null 4 3 null null 2"),
        ],
        big=_dia_big,
    ),
    problem(
        id="tree-downward-paths-with-sum",
        title="Count downward paths with a given total",
        difficulty="medium",
        track="dsa",
        patterns=["trees", "dfs", "prefix-sums", "hashing"],
        related=["algo-tree-problems"],
        statement="""
            A company's reporting chain is a binary tree, and each node holds that person's profit or loss for the
            month in thousands of rupees (losses are negative). An auditor wants to count chains of command whose
            numbers add up to exactly `target`.

            A **downward path** starts at any node and goes down through children, ending at that node or any node
            below it. It has one node or more. Count the downward paths whose values sum to `target`.
        """,
        input_format=TREE_INPUT + " The third line has `target`.",
        output_format="Print the number of downward paths with sum `target`.",
        constraints=[
            "1 ≤ number of nodes ≤ 2·10^4",
            "-10^9 ≤ value ≤ 10^9",
            "-10^13 ≤ target ≤ 10^13",
            "the answer can exceed 2^31: use 64-bit integers",
        ],
        hints=[
            "Brute force tries every starting node and walks down: O(n·h). Can you count paths that *end* at each node instead?",
            "On the path from the root to node `x`, a downward path ending at `x` is the difference of two prefix sums.",
            "Keep a hash map of prefix sums on the current root path; at `x` with prefix `s`, add the count of `s - target`, and remove `s` when you leave `x`.",
        ],
        approach="""
            Fix the end of the path at node `x` and look at the root-to-`x` path. Let `s` be the sum from the root to
            `x`. A downward path ending at `x` starts just after some ancestor whose root prefix sum is `p`, and its
            sum is `s - p`. So the number of good paths ending at `x` is **how many prefixes on the current root path
            equal `s - target`**, counting the empty prefix 0 (the path that starts at the root).

            Do a DFS keeping a hash map `seen[prefix] → count` for the nodes on the current path only: on entering a
            node add its prefix, on leaving remove it. That "remove on exit" step is what keeps sums from other
            branches out. Without recursion, push each node twice: once to enter, once to leave.

            Every node does O(1) map work: **O(n) expected time**, O(n) space. Traps: forgetting to undo the map on
            exit, forgetting the starting `seen[0] = 1`, and overflowing 32-bit sums or counts (all zeros on a long
            path give about n²/2 paths).
        """,
        complexity="O(n) time, O(n) space",
        starter=_ps_s,
        solution=_ps_sol,
        tests=[
            T("5 3 -2 2 4 null 1") + "\n7",
            T("1 -1 1 1 null -1") + "\n0",
            T("4") + "\n4",
            T("4") + "\n5",
            T("0 0 0 0") + "\n0",
            T("1 null 2 null 3 null 4 null 5") + "\n5",
            T("-2 null -3") + "\n-5",
            T("1000000000 1000000000 null 1000000000") + "\n3000000000",
            T("6 -4 9 2 -1 null 3 1 null null 5") + "\n5",
            T("2 2 2 2 2 2 2") + "\n4",
            T("7 -7 7 7 -7 -7 7") + "\n0",
        ],
        big=_ps_big,
    ),
    problem(
        id="tree-view-from-right-side",
        title="What you see from the right side of a tree",
        difficulty="medium",
        track="dsa",
        patterns=["trees", "bfs"],
        related=["algo-tree-problems"],
        statement="""
            Fairy lights are strung on a binary-tree-shaped decoration. Standing to its right, you see exactly one
            light per level: the one furthest to the right on that level. It may belong to a left subtree if the
            right side is shorter.

            Print the values you see from the right, from the top level to the bottom.
        """,
        input_format=TREE_INPUT,
        output_format="Print the visible values on one line, separated by spaces. If the tree is empty, print `empty`.",
        constraints=["0 ≤ number of nodes ≤ 2·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Following right children only is wrong. Which node would that miss?",
            "Think in levels: on each level you want just the last node from left to right.",
            "Do a level-by-level BFS and record the last node of each level (or DFS right-first and record the first node at each new depth).",
        ],
        approach="""
            "Seen from the right" means "last node of each level, reading left to right". Level-order BFS gives
            levels directly: at the start of each round the queue holds one whole level, and its **last** element is
            the visible one. Record it, then pop the level and push the children.

            An equally good DFS: visit the right child before the left and record a node the first time you reach a
            new depth.

            Each node is visited once, so it runs in **O(n) time** with O(width) extra space for BFS. The common trap
            is walking only right children from the root: on a tree like `1 2 3 4` the bottom level's only node is
            `4`, a left-side node, and it is visible because nothing is to its right.
        """,
        complexity="O(n) time, O(n) space",
        starter=_rv_s,
        solution=_rv_sol,
        tests=[
            T("8 3 5 null 9 null null 2"),
            T("1 2 3 4"),
            T(""),
            T("6"),
            T("1 2 null 3 null 4"),
            T("1 2 3 4 5 6 7 8"),
            T("-1 -2 -3 null -4 null null -5"),
            T("1 null 2 3 null 4 5 null null 6"),
            T("3 3 3 3 3 3 3"),
        ],
        big=_rv_big,
    ),
    problem(
        id="bst-kth-smallest-query",
        title="The k-th smallest value in a search tree",
        difficulty="medium",
        track="dsa",
        patterns=["trees", "bst", "stack"],
        related=["algo-tree-bst", "algo-tree-iterative"],
        statement="""
            A cricket academy stores trial scores in a **binary search tree** (left subtree smaller, right subtree
            larger, all scores distinct). The selectors want the `k`-th lowest score, counting from 1.

            Print the `k`-th smallest value in the tree.
        """,
        input_format=TREE_INPUT + " The third line has `k`.",
        output_format="Print the `k`-th smallest value.",
        constraints=[
            "1 ≤ k ≤ number of nodes ≤ 2·10^4",
            "-10^9 ≤ value ≤ 10^9, all values distinct",
        ],
        hints=[
            "In which traversal order does a binary search tree list its values sorted?",
            "An in-order traversal (left, node, right) visits values from smallest to largest.",
            "Do the in-order walk with your own stack and stop as soon as you've popped `k` nodes.",
        ],
        approach="""
            In a binary search tree, an **in-order traversal** (left subtree, node, right subtree) visits the values
            in increasing order. So the `k`-th node visited in order is the answer.

            Doing it iteratively also lets you stop early: push the path of left children onto a stack, pop the top
            (the smallest value not yet visited), count it, then move to its right child and push that child's
            left path. After `k` pops you are done.

            Time is **O(h + k)** for height `h`, because you only go down to the smallest node once and then visit `k`
            nodes; worst case O(n). Space is O(h) for the stack. A common trap is collecting all values and sorting
            them: correct, but O(n log n) and it ignores the tree's order. Another is an off-by-one in `k`: here `k = 1`
            is the minimum.
        """,
        complexity="O(h + k) time, O(h) space",
        starter=_ks_s,
        solution=_ks_sol,
        tests=[
            T("50 30 70 20 40 60 80 null 25 35 45 null 65") + "\n4",
            T("50 30 70 20 40 60 80 null 25 35 45 null 65") + "\n11",
            T("9") + "\n1",
            T("6 4 8") + "\n1",
            T("6 4 8") + "\n3",
            T("10 null 20 null 30 null 40") + "\n3",
            T("40 30 null 20 null 10") + "\n1",
            T("-3 -8 4 null -5 0 9") + "\n2",
            T("-3 -8 4 null -5 0 9") + "\n5",
            T("100 50 null 25 75 null null 60 90") + "\n4",
        ],
        big=_ks_big,
    ),
    problem(
        id="preorder-hash-to-level-order",
        title="Rebuild a tree from its preorder record",
        difficulty="medium",
        track="dsa",
        patterns=["trees", "stack", "design"],
        related=["algo-tree-problems"],
        statement="""
            An old app saved binary trees as a **preorder record**: write the node's value, then the record of its
            left subtree, then the record of its right subtree, and write `#` for every missing child. For example,
            a root `1` with a left child `2` and nothing else is saved as `1 2 # # #`.

            The new app uses level order. Rebuild the tree from the old record (the starter then prints it in level
            order for you). Your function gets the record's tokens and must return the root.
        """,
        input_format="""
            The first line has `m`, the number of tokens. The second line has `m` tokens: a valid preorder record
            (`#` alone means an empty tree).
        """,
        output_format="""
            The starter prints the rebuilt tree: the number of level-order tokens, then the tokens on the next line
            (level order with `null` for missing children and no trailing `null`s). An empty tree prints `0`.
        """,
        constraints=["1 ≤ m ≤ 4·10^4 + 1", "-10^9 ≤ value ≤ 10^9", "the record is always valid"],
        hints=[
            "Read the record from left to right. Every value starts a node that will then receive a left child, then a right child.",
            "Keep the nodes that are still waiting for children on a stack; the top one gets the next token.",
            "Track whether the top node has already received its left child; after it gets its right child, pop it. Push every new real node.",
        ],
        approach="""
            The record is produced by "value, left record, right record", so reading it back is the same recursion:
            take a token; if it is `#` return nothing, otherwise make a node, then build its left subtree from the
            following tokens, then its right subtree. One shared index moves through the tokens.

            Deep trees make recursion risky, so the solution does it with a stack of nodes **still waiting for a
            child**, each with a flag "left already placed". For each token, attach it (or `#`) to the top node:
            as its left child first, otherwise as its right child, after which the top node is complete and is
            popped. A real new node is pushed, because its children come next in the record.

            Each token is handled once: **O(m) time**, O(h) stack space. The common trap is forgetting that `#`
            still fills a slot: a leaf takes two `#` tokens, and skipping them shifts every later child to the wrong
            parent.
        """,
        complexity="O(m) time, O(h) space",
        starter=_pre_s,
        solution=_pre_sol,
        tests=[
            P("1 2 # # 3 4 # # #"),
            P("8 # 9 # 10 # #"),
            P("#"),
            P("5 # #"),
            P("1 2 3 # # # #"),
            P("4 2 1 # # 3 # # 6 5 # # 7 # #"),
            P("-1 # -2 -3 # # #"),
            P("0 0 # 0 # # 0 # 0 # #"),
            P("10 20 # 30 40 # # # 50 # 60 70 # # #"),
        ],
        big=_pre_big,
    ),
    problem(
        id="tree-best-path-sum-anywhere",
        title="Best path sum anywhere in a tree",
        difficulty="hard",
        track="dsa",
        patterns=["trees", "dfs", "dp"],
        related=["algo-tree-dp", "algo-tree-problems"],
        statement="""
            A trekking map is drawn as a binary tree of camps, each with a score: positive for a great view, negative
            for a hard climb. A trek is any path along the tree's edges that never visits a camp twice: it can start
            and end anywhere, and it may go up to a camp and back down the other side.

            Print the **largest total score** of a trek. A trek has at least one camp, so if every score is
            negative, the answer is the largest single score.
        """,
        input_format=TREE_INPUT,
        output_format="Print the largest path sum.",
        constraints=[
            "1 ≤ number of nodes ≤ 2·10^4",
            "-10^6 ≤ value ≤ 10^6",
            "sums can exceed 2^31: use 64-bit integers",
        ],
        hints=[
            "Every path has a highest node. If you fix that node, what's the best path through it?",
            "For each node, compute the best sum of a path that starts at it and only goes down. A negative branch is better dropped.",
            "At node `x`: candidate answer = `x + max(0, down(left)) + max(0, down(right))`; return `x + max(0, down(left), down(right))` upward.",
        ],
        approach="""
            Fix the highest node `x` of the path. The path is `x` plus, optionally, the best downward path from its
            left child and, optionally, the best downward path from its right child. Taking a branch only helps when
            its sum is positive.

            So compute, bottom-up, `down(x)` = best sum of a path that **starts at `x` and goes down**:
            `down(x) = x + max(0, down(left), down(right))` (a missing child counts as 0). At the same time, the
            best path **peaking** at `x` is `x + max(0, down(left)) + max(0, down(right))`; the answer is the
            maximum of that over all nodes. Note the asymmetry: the value passed upward can use only **one**
            branch, because a path going up to the parent can't fork.

            Processing nodes in reverse BFS order handles children before parents without recursion: **O(n) time**,
            O(n) space. Traps: starting `best` at 0 (wrong when everything is negative), passing both branches upward,
            and overflowing 32-bit sums.
        """,
        complexity="O(n) time, O(n) space",
        starter=_mp_s,
        solution=_mp_sol,
        tests=[
            T("2 -1 3 4 null null 5"),
            T("-6 -2 -9"),
            T("7"),
            T("-7"),
            T("10 -20 30 null null -5 40"),
            T("1 2 3 4 5 6 7"),
            T("-1 5 null 4 null null 2 -4"),
            T("6 -3 12 8 null -20 4 9 -1 null null null 2"),
            T("1000000 1000000 1000000 1000000 1000000 1000000 1000000"),
            T("0 -1 -1 null null -1 -1"),
            T("-3 9 -10 null null 20 15 -1 -1"),
        ],
        big=_mp_big,
    ),
]
