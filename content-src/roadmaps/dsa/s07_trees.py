from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 7,
    "id": "algo-tree",
    "title": "Trees",
    "goal": "Traverse, build and reason about binary trees and BSTs.",
}

TOPICS = [
    topic(
        "algo-tree-basics", "Binary trees and traversals", "core", 3, 5, 22,
        covers=[
            "Nodes, height, depth and levels",
            "Preorder, inorder and postorder (recursive and iterative)",
            "Level order with a queue",
            "Height, diameter and the balanced check",
            "Symmetric tree and same tree",
            "Tree problems as 'what does each node return'",
        ],
        brief=md("""
            - A **binary tree** node has a value and up to two children; a node with none is a **leaf**.
            - **Depth** = edges from the root to a node. **Height** = nodes (or edges; say which) on the longest root-to-leaf path. Same depth = same **level**.
            - **Preorder** = node, left, right. **Inorder** = left, node, right. **Postorder** = left, right, node. Each is O(n) time, O(h) stack.
            - **Level order** (BFS) uses a queue; pop `len(queue)` nodes per round to get one level.
            - **Height** = 1 + max(left, right). **Diameter** = best left + right height at any node. **Balanced** = at every node, subtree heights differ by at most 1.
            - **Same tree**: equal values, same left, same right. **Symmetric**: compare `a.left` with `b.right` and `a.right` with `b.left`.
            - Most tree problems are one question: what does each node return to its parent?
            - **Trap:** checking balance or diameter only at the root.
        """),
        deep=md("""
            ### Words you must use precisely
            Take this tree: 1 at the root, children 2 and 3, and 2 has children 4 and 5. Node 4 has **depth** 2 (two edges from the root). The tree's **height** is 3 if you count nodes on the longest path (1 → 2 → 4), or 2 if you count edges. Both conventions appear in interviews, so say which you use. A tree of height h has at most 2ʰ − 1 nodes (node count), and a tree of n nodes has height between about log₂ n (balanced) and n (a chain).

            ### The three depth-first orders
            The only difference is when you "visit" the node relative to its children:

            ```python
            def preorder(node, out):
                if node is None:
                    return
                out.append(node.val)          # visit first
                preorder(node.left, out)
                preorder(node.right, out)
            ```

            ```cpp
            void inorder(TreeNode* node, vector<int>& out) {
                if (!node) return;
                inorder(node->left, out);
                out.push_back(node->val);       // visit between
                inorder(node->right, out);
            }
            ```

            ```java
            void postorder(TreeNode node, List<Integer> out) {
                if (node == null) return;
                postorder(node.left, out);
                postorder(node.right, out);
                out.add(node.val);              // visit last
            }
            ```

            On the example tree: preorder `1 2 4 5 3`, inorder `4 2 5 1 3`, postorder `4 5 2 3 1`. Uses: preorder copies or serialises a tree (parent before children), inorder gives sorted order in a BST, postorder frees memory or computes sizes (children before parent).

            Iterative preorder replaces the call stack with your own: pop a node, visit it, push **right then left** so left comes out first. Iterative inorder and postorder are in the mastery topic later in this stage.

            ### Level order
            ```python
            from collections import deque
            def levels(root):
                if not root:
                    return []
                out, q = [], deque([root])
                while q:
                    level = []
                    for _ in range(len(q)):       # exactly this level's nodes
                        node = q.popleft()
                        level.append(node.val)
                        if node.left: q.append(node.left)
                        if node.right: q.append(node.right)
                    out.append(level)
                return out
            ```
            The queue holds at most one level plus part of the next: O(w) memory where w is the widest level (up to n/2 in a full tree).

            ### Think "what does each node return?"
            Almost every recursive tree solution has the same shape: handle `None`, ask both children for a summary, combine them, return a summary upward. Write down what the summary is before coding.

            - **Height** returns an int: `1 + max(h(left), h(right))`, with `h(None) = 0`.
            - **Diameter** (longest path in edges, anywhere): each node returns its height, and *while combining* updates a global `best = max(best, hl + hr)`. The answer might not pass through the root, which is the classic bug.
            - **Balanced**: return the height, or −1 as a "not balanced" flag. If either child returns −1 or `abs(hl - hr) > 1`, return −1. One pass, O(n). Calling a separate `height()` at every node is O(n²) on a skewed tree.

            ```python
            def check(node):                  # height, or -1 if unbalanced
                if node is None:
                    return 0
                hl = check(node.left)
                hr = check(node.right)
                if hl < 0 or hr < 0 or abs(hl - hr) > 1:
                    return -1
                return 1 + max(hl, hr)
            ```

            ### Same and symmetric
            Same tree: both `None` → true; one `None` → false; otherwise values equal and `same(a.left, b.left)` and `same(a.right, b.right)`. Symmetric is the same function with the children crossed: `mirror(a.left, b.right) and mirror(a.right, b.left)`, started as `mirror(root.left, root.right)`.

            ### Edge cases to say out loud
            Empty tree, single node, a chain (every node has only a left child), and negative values. In Python, a chain of 10⁵ nodes overflows the default recursion limit of about 1000; use an explicit stack or BFS there.

            Use it when: any problem that hands you a `root`. Pick the order by when the node needs its children's answers: before (preorder), between (inorder), after (postorder), or by distance (level order).
        """),
        interview=[
            card("Give the preorder, inorder and postorder of a root 1 with children 2 and 3, where 2 has children 4 and 5.",
                 "Preorder 1 2 4 5 3, inorder 4 2 5 1 3, postorder 4 5 2 3 1. The node is visited before, between or after its children.",
                 twists=["Which order would you use to delete every node safely in C++, and why?"]),
            card("How do you find the diameter of a binary tree?",
                 "Post-order DFS where each node returns its height; at each node update a global best with left height + right height. O(n) time, O(h) space. The longest path need not pass through the root.",
                 twists=["Your diameter code returns 4 on a tree whose answer is 6. What did you probably compute?", "Is the diameter counted in nodes or edges? Ask."]),
            card("How do you check if a tree is height-balanced in O(n)?",
                 "One post-order pass that returns the height, or −1 as a sentinel when a subtree is unbalanced or the heights differ by more than 1. Calling height() at every node is O(n²) on a chain.",
                 twists=["Is a tree balanced just because the root's two subtrees have equal height?"], trap=True),
            card("How do you return a tree's level order as a list of lists?",
                 "BFS with a queue; at the start of each round, read `len(queue)` and pop exactly that many nodes, collecting their values and pushing their children. O(n) time, O(width) memory.",
                 twists=["How would you return only the last value of each level?"]),
            card("How do you check whether a tree is a mirror of itself?",
                 "Compare the left and right subtrees with a helper `mirror(a, b)`: both null is true, one null is false, else values match and `mirror(a.left, b.right)` and `mirror(a.right, b.left)`.",
                 twists=["Is a tree symmetric if its inorder traversal is a palindrome?"], trap=True),
        ],
        checks=[
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def pre(n):
                    return [n.val] + pre(n.left) + pre(n.right) if n else []
                def ino(n):
                    return ino(n.left) + [n.val] + ino(n.right) if n else []

                root = N(1, N(2, N(4), N(5)), N(3))
                print(pre(root), ino(root))
                """, ["[1, 2, 4, 5, 3] [4, 2, 5, 1, 3]", "[1, 2, 3, 4, 5] [4, 2, 5, 1, 3]", "[1, 2, 4, 5, 3] [4, 5, 2, 3, 1]", "[4, 2, 5, 1, 3] [1, 2, 4, 5, 3]"], 0,
                    "Preorder visits the node first; inorder visits it between its subtrees."),
            predict("""
                from collections import deque
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                root = N(1, N(2, None, N(4)), N(3, N(5), N(6)))
                out, q = [], deque([root])
                while q:
                    level = []
                    for _ in range(len(q)):
                        n = q.popleft()
                        level.append(n.val)
                        for c in (n.left, n.right):
                            if c: q.append(c)
                    out.append(level)
                print(out)
                """, ["[[1], [2, 3], [4, 5, 6]]", "[[1], [2, 3], [5, 6, 4]]", "[1, 2, 3, 4, 5, 6]", "[[1, 2, 3], [4, 5, 6]]"], 0,
                    "Reading len(q) first fixes each round to exactly one level; children are queued left to right."),
            concept("Which traversal visits both children before the node, so it can free memory or sum subtree sizes?",
                    ["Postorder", "Preorder", "Inorder", "Level order"], 0,
                    "Postorder finishes both subtrees before handling the node."),
            review("An AI wrote this to find the diameter (longest path in edges). What's wrong?", """
                def height(n):
                    return 0 if n is None else 1 + max(height(n.left), height(n.right))

                def diameter(root):
                    if root is None:
                        return 0
                    return height(root.left) + height(root.right)
                """, ["Line 7: only measures paths through the root; the longest path may sit inside one subtree",
                      "Line 2: height of None should be -1", "Line 6: an empty tree should raise", "Nothing is wrong"], 0,
                     "If the left subtree is deep and wide while the right is empty, the longest path never touches the root. Track the best hl + hr at every node."),
            review("An AI wrote this balanced-tree check. What's the real problem?", """
                def height(n):
                    return 0 if n is None else 1 + max(height(n.left), height(n.right))

                def balanced(root):
                    if root is None:
                        return True
                    return abs(height(root.left) - height(root.right)) <= 1
                """, ["It only checks the root; subtrees deeper down can be unbalanced", "Line 7 should use < 1", "height() should be iterative", "Nothing is wrong"], 0,
                     "Two long chains hanging off the root have equal heights, yet every node inside them is unbalanced. Check every node, ideally in one pass returning -1 as a flag."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct Node { int val; Node* left; Node* right; };
                int height(Node* n) { return n ? 1 + max(height(n->left), height(n->right)) : 0; }
                int main() {
                    Node d{4, nullptr, nullptr}, b{2, &d, nullptr}, c{3, nullptr, nullptr}, a{1, &b, &c};
                    cout << height(&a) << " " << height(&c) << " " << height(nullptr);
                }
                """, ["3 1 0", "2 0 -1", "3 1 1", "4 1 0"], 0,
                    "Counting nodes: the path 1 → 2 → 4 has three nodes, a leaf has height 1 and an empty tree 0.", lang="cpp"),
            predict("""
                class Main {
                    static int leaves(Node n) {
                        if (n == null) return 0;
                        if (n.left() == null && n.right() == null) return 1;
                        return leaves(n.left()) + leaves(n.right());
                    }
                    public static void main(String[] args) {
                        Node t = new Node(1, new Node(2, new Node(4, null, null), null), new Node(3, new Node(5, null, null), new Node(6, null, null)));
                        System.out.println(leaves(t));
                    }
                }

                record Node(int val, Node left, Node right) {}
                """, ["3", "6", "4", "2"], 0,
                    "Leaves are 4, 5 and 6. Node 2 has one child, so it isn't a leaf.", lang="java"),
            fill("Fill in the recursive call so the function checks whether a tree is symmetric (prints `True False`).", """
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def mirror(a, b):
                    if a is None or b is None:
                        return a is b
                    return a.val == b.val and ____

                t1 = N(1, N(2, N(3), None), N(2, None, N(3)))
                t2 = N(1, N(2, N(3), None), N(2, N(3), None))
                print(mirror(t1.left, t1.right), mirror(t2.left, t2.right))
                """, ["mirror(a.left, b.right) and mirror(a.right, b.left)", "mirror(a.left, b.left) and mirror(a.right, b.right)",
                      "mirror(a.left, a.right) and mirror(b.left, b.right)", "mirror(a.right, b.right)"], 0,
                 "A mirror pairs the outside children together and the inside children together.", expect="True False"),
            fill("Fill in so `check` returns -1 for an unbalanced tree and its height otherwise (prints `3 -1`).", """
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def check(n):
                    if n is None:
                        return 0
                    hl, hr = check(n.left), check(n.right)
                    if ____:
                        return -1
                    return 1 + max(hl, hr)

                print(check(N(1, N(2, N(4)), N(3))), check(N(1, N(2, N(3, N(4))))))
                """, ["hl < 0 or hr < 0 or abs(hl - hr) > 1", "abs(hl - hr) > 1", "hl < 0 or hr < 0", "hl != hr"], 0,
                 "You must pass a child's -1 upward and also test this node's own difference.", expect="3 -1"),
            order("Put the lines in order: an iterative preorder that prints `[1, 2, 4, 3]`.", [
                "class N:",
                "    def __init__(s, v, l=None, r=None): s.val, s.left, s.right = v, l, r",
                "root, out = N(1, N(2, N(4)), N(3)), []",
                "stack = [root]",
                "while stack:",
                "    n = stack.pop(); out.append(n.val)",
                "    if n.right: stack.append(n.right)",
                "    if n.left: stack.append(n.left)",
                "print(out)",
            ], "Push the right child first so the left one is popped next: that keeps node, left, right order.", expect="[1, 2, 4, 3]"),
            scenario("Your recursive height function passes every test, then crashes with RecursionError on a test where the tree is a chain of 100,000 nodes. What do you do?",
                     ["Compute height with level-order BFS (count levels) or an explicit stack", "Switch to inorder traversal", "Memoise height in a dict", "Sort the node values first"], 0,
                     "A skewed tree has height n; Python's default limit is about 1000 frames. BFS counts levels with no recursion."),
            concept("A binary tree has height 4 counted in nodes. What is the most nodes it can have?", ["15", "16", "8", "31"], 0,
                    "A perfect tree with 4 levels has 1 + 2 + 4 + 8 = 2⁴ − 1 = 15 nodes."),
        ],
        hook=hook(
            "A family tree read three ways: a parent introducing themselves before their children (preorder), standing between them in the photo (inorder), or speaking last after hearing from both (postorder). A school assembly lines up class by class: that's level order.",
            "Before, between, after, or by level. Then ask: what does each node hand to its parent?",
        ),
    ),
    topic(
        "algo-tree-bst", "Binary search trees", "core", 3, 5, 24,
        covers=[
            "The BST property (whole subtrees, not just children)",
            "Search, insert and delete, including the two-children case",
            "Validating a BST with bounds or inorder",
            "K-th smallest with inorder traversal",
            "Lowest common ancestor in a BST",
            "Balanced BSTs and why they matter (std::map, TreeMap)",
        ],
        brief=md("""
            - **BST property:** everything in a node's left subtree is smaller, everything in its right subtree larger. Whole subtrees, not just children.
            - **Inorder** gives the values sorted.
            - **Search / insert:** smaller goes left, larger right. O(h).
            - **Delete:** a leaf just goes; one child replaces its parent; with two children, copy in the **inorder successor** (smallest on the right) and delete that.
            - **Validate** by passing `(low, high)` bounds down, or by checking inorder is strictly increasing.
            - **K-th smallest:** inorder, stop at the k-th visit. O(h + k).
            - **LCA in a BST:** both smaller, go left; both larger, go right; otherwise you're there.
            - Sorted inserts turn a plain BST into a chain (h = n). **Balanced** BSTs (red-black, AVL) keep h = O(log n): `std::map`, `std::set`, Java `TreeMap`.
            - **Trap:** validating by comparing each node only with its children.
        """),
        deep=md("""
            ### The property and why it pays
            A BST stores values so that, at every node, the left subtree holds only smaller values and the right subtree only larger ones. Each comparison throws away one subtree, so search costs O(h). In a balanced tree h ≈ log₂ n, so a million keys need about 20 steps. Duplicates need a rule: reject them, keep a count in the node, or always send equal keys right. Say which.

            ### Search and insert
            ```python
            def insert(node, v):
                if node is None:
                    return Node(v)
                if v < node.val:
                    node.left = insert(node.left, v)
                elif v > node.val:
                    node.right = insert(node.right, v)
                return node                       # duplicates ignored
            ```

            ```cpp
            TreeNode* insert(TreeNode* node, int v) {
                if (!node) return new TreeNode(v);
                if (v < node->val) node->left = insert(node->left, v);
                else if (v > node->val) node->right = insert(node->right, v);
                return node;
            }
            ```

            ```java
            TreeNode insert(TreeNode node, int v) {
                if (node == null) return new TreeNode(v);
                if (v < node.val) node.left = insert(node.left, v);
                else if (v > node.val) node.right = insert(node.right, v);
                return node;
            }
            ```

            Returning the (possibly new) subtree root and reassigning `node.left = ...` is the clean pattern; it also makes delete easy.

            ### Delete: three cases
            1. **Leaf:** return `None` to the parent.
            2. **One child:** return that child; it takes the node's place.
            3. **Two children:** find the **inorder successor** (go right once, then left as far as possible), copy its value into this node, then delete the successor from the right subtree. The successor has no left child, so that second delete is case 1 or 2. The inorder predecessor (largest on the left) works equally well.

            ### Validating: the classic trap
            Checking `left.val < node.val < right.val` at each node is not enough. In the tree 5 → left 3 → right 7, every parent-child pair looks fine, but 7 sits in 5's left subtree. Pass bounds down instead:

            ```python
            def valid(node, lo=float("-inf"), hi=float("inf")):
                if node is None:
                    return True
                if not lo < node.val < hi:
                    return False
                return valid(node.left, lo, node.val) and valid(node.right, node.val, hi)
            ```

            In C++ and Java, don't use `INT_MIN`/`INT_MAX` as sentinels when node values can equal them; pass `long` bounds or nullable pointers. The other method: inorder traversal must be strictly increasing, which you check by remembering the previous value.

            ### K-th smallest
            Inorder visits values in sorted order, so count visits and stop at k: O(h + k) time with an iterative stack, no need to build the whole list. Follow-up: "the tree changes often and you get many k-th queries" → store the **subtree size** in each node. Then at each node, if `size(left) ≥ k` go left; if it equals k − 1 the node is the answer; otherwise go right with `k − size(left) − 1`. That's O(h) per query and is called an **order-statistic tree**.

            ### LCA in a BST
            The lowest common ancestor of p and q is the first node where they split:

            ```python
            def lca(node, p, q):
                while node:
                    if p < node.val and q < node.val:
                        node = node.left
                    elif p > node.val and q > node.val:
                        node = node.right
                    else:
                        return node          # split here, or node is p or q
            ```

            O(h) time, O(1) space. It uses the BST order, so it's simpler than the general binary-tree LCA in the next topic.

            ### Balance is the whole point
            Insert 1, 2, 3, …, n into a plain BST and every node only has a right child: search becomes O(n), and recursion can overflow. Self-balancing trees fix this with rotations after inserts and deletes: **AVL** trees keep heights within 1 (faster lookups), **red-black** trees allow a bit more slack (cheaper updates). C++ `std::map`/`std::set` and Java `TreeMap`/`TreeSet` are red-black trees with guaranteed O(log n), plus ordered queries: `lower_bound`, `upper_bound`, `floorKey`, `ceilingKey`. Python's standard library has no balanced BST; use `bisect` on a sorted list (O(n) inserts) or the third-party `sortedcontainers`. Databases use B-trees, a wide cousin with many keys per node to cut disk reads.

            Use it when: you need sorted order and fast search, insert and delete together, or "nearest value below/above x" queries. If you only need membership, a hash set is faster on average.
        """),
        interview=[
            card("How do you validate a binary search tree?",
                 "Recurse with an allowed range: the root gets (−∞, +∞), a left child gets (low, parent), a right child gets (parent, high), and every value must be strictly inside. Or check that inorder traversal is strictly increasing. O(n) time.",
                 twists=["Why does comparing each node with its two children fail? Give a three-node counterexample.", "Values can be INT_MIN and INT_MAX. What breaks in your C++ version?"], trap=True),
            card("How do you delete a node with two children from a BST?",
                 "Replace its value with its inorder successor (the leftmost node of its right subtree), then delete that successor from the right subtree. The successor has no left child, so its removal is the easy case.",
                 twists=["Could you use the predecessor instead? What changes?"]),
            card("Find the k-th smallest element in a BST. Then: the tree is modified often and k-th queries are frequent.",
                 "Inorder with a counter, stopping at the k-th node: O(h + k). For frequent queries, store each node's subtree size and steer left or right using it: O(h) per query.",
                 twists=["Find the k-th largest instead, without reversing a list."]),
            card("What's the LCA of two values in a BST?",
                 "Walk from the root: if both are smaller go left, if both are larger go right, otherwise the current node is the LCA. O(h) time, O(1) space.",
                 twists=["What does your code return if p is an ancestor of q?"]),
            card("Why do balanced BSTs matter? What does your language give you?",
                 "A plain BST built from sorted input degrades into a linked list with O(n) operations. Red-black or AVL trees rebalance with rotations to keep O(log n). C++ has std::map/std::set, Java has TreeMap/TreeSet; Python has none built in (bisect or sortedcontainers).",
                 twists=["When would you pick a hash map over a TreeMap, and when the reverse?"]),
        ],
        checks=[
            predict("""
                class N:
                    def __init__(self, v):
                        self.val, self.left, self.right = v, None, None

                def insert(n, v):
                    if n is None:
                        return N(v)
                    if v < n.val:
                        n.left = insert(n.left, v)
                    else:
                        n.right = insert(n.right, v)
                    return n

                def ino(n):
                    return ino(n.left) + [n.val] + ino(n.right) if n else []

                root = None
                for v in [50, 30, 70, 20, 40, 60]:
                    root = insert(root, v)
                print(ino(root), root.left.right.val)
                """, ["[20, 30, 40, 50, 60, 70] 40", "[50, 30, 70, 20, 40, 60] 40", "[20, 30, 40, 50, 60, 70] 20", "[20, 30, 40, 50, 60, 70] 60"], 0,
                    "Inorder of a BST is sorted. 40 is less than 50 and more than 30, so it's 30's right child."),
            predict("""
                class N:
                    def __init__(self, v):
                        self.val, self.left, self.right = v, None, None

                def insert(n, v):
                    if n is None:
                        return N(v)
                    if v < n.val:
                        n.left = insert(n.left, v)
                    else:
                        n.right = insert(n.right, v)
                    return n

                def h(n):
                    return 1 + max(h(n.left), h(n.right)) if n else 0

                a = b = None
                for v in [1, 2, 3, 4, 5, 6, 7]:
                    a = insert(a, v)
                for v in [4, 2, 6, 1, 3, 5, 7]:
                    b = insert(b, v)
                print(h(a), h(b))
                """, ["7 3", "3 3", "7 7", "3 7"], 0,
                    "Sorted inserts build a chain of height 7; inserting the middle first builds a perfect tree of height 3."),
            review("An AI wrote this BST validator. Which tree does it wrongly accept?", """
                def is_bst(n):
                    if n is None:
                        return True
                    if n.left and n.left.val >= n.val:
                        return False
                    if n.right and n.right.val <= n.val:
                        return False
                    return is_bst(n.left) and is_bst(n.right)
                """, ["Root 5, left child 3, and 3's right child 7: 7 is in 5's left subtree", "A single node", "An empty tree", "Root 2 with left 1 and right 3"], 0,
                     "Each check only sees a parent and its child. Pass (low, high) bounds down so 7 is compared against the 5 above it."),
            review("An AI wrote this BST search. What's wrong with it?", """
                def contains(n, target):
                    if n is None:
                        return False
                    if n.val == target:
                        return True
                    return contains(n.left, target) or contains(n.right, target)
                """, ["It searches both subtrees, so it's O(n) and ignores the BST order", "It returns the wrong answer for missing values", "Line 4 should use `is`", "Nothing is wrong"], 0,
                     "It's correct but visits every node. Go left only if target < n.val, else right: O(h)."),
            predict("""
                std::set<int> s{10, 20, 30, 40};
                auto ge = s.lower_bound(25);   // first >= 25
                auto gt = s.upper_bound(30);   // first > 30
                auto le = std::prev(s.upper_bound(25));  // last <= 25
                std::cout << *ge << " " << *gt << " " << *le;
                """, ["30 40 20", "20 30 20", "30 30 20", "30 40 30"], 0,
                    "std::set is a red-black tree; lower_bound and upper_bound walk it in O(log n), and prev(upper_bound(x)) is the floor.", lang="cpp"),
            predict("""
                TreeMap<Integer, String> slots = new TreeMap<>();
                slots.put(900, "A"); slots.put(1100, "B"); slots.put(1400, "C");
                System.out.println(slots.floorKey(1000) + " " + slots.ceilingKey(1000) + " " + slots.floorKey(800));
                """, ["900 1100 null", "900 1100 900", "1100 900 null", "Error: NullPointerException"], 0,
                    "floorKey gives the largest key ≤ x, ceilingKey the smallest ≥ x, and null when none exists (string concatenation prints it).", lang="java"),
            fill("Fill in the condition so this finds the LCA in a BST (prints `6 2`).", """
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def lca(n, p, q):
                    while n:
                        if p < n.val and q < n.val:
                            n = n.left
                        elif ____:
                            n = n.right
                        else:
                            return n.val

                root = N(6, N(2, N(0), N(4, N(3), N(5))), N(8, N(7), N(9)))
                print(lca(root, 8, 2), lca(root, 2, 4))
                """, ["p > n.val and q > n.val", "p > n.val or q > n.val", "p >= n.val and q >= n.val", "p > n.val"], 0,
                 "Go right only when both targets are larger. If they split, or one equals the node, this node is the LCA.", expect="6 2"),
            fill("Fill in the recursive call for the left subtree so the validator prints `True False`.", """
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def valid(n, lo=float("-inf"), hi=float("inf")):
                    if n is None:
                        return True
                    if not lo < n.val < hi:
                        return False
                    return ____ and valid(n.right, n.val, hi)

                print(valid(N(5, N(3, N(1), N(4)), N(8))), valid(N(5, N(3, None, N(7)), N(8))))
                """, ["valid(n.left, lo, n.val)", "valid(n.left, n.val, hi)", "valid(n.left, lo, hi)", "valid(n.left)"], 0,
                 "Going left, the node's value becomes the new upper bound and the lower bound is inherited.", expect="True False"),
            order("Put the lines in order: an iterative k-th smallest on a BST stored as (val, left, right) tuples. It prints `4`.", [
                "def kth(t, k):",
                "    stack, n = [], t",
                "    while stack or n:",
                "        while n: stack.append(n); n = n[1]",
                "        n = stack.pop(); k -= 1",
                "        if k == 0: return n[0]",
                "        n = n[2]",
                "print(kth((5, (3, (2, None, None), (4, None, None)), (8, None, None)), 3))",
            ], "Slide left pushing nodes, pop the smallest, count it, then move to its right subtree. 2, 3, 4: the third is 4.", expect="4"),
            concept("You delete a node with two children. Which value can replace it while keeping the BST property?",
                    ["The smallest value in its right subtree", "Its right child's value", "The root's value", "The largest value in its right subtree"], 0,
                    "The inorder successor is larger than everything on the left and smaller than the rest of the right. The largest value on the left also works."),
            scenario("Train booking IDs arrive in increasing order and you insert each into your own plain BST. After 10⁶ bookings, lookups are crawling. Why, and what's the fix?",
                     ["The tree became a chain of height n; use a self-balancing tree (std::map, TreeMap) or a hash map if order isn't needed",
                      "Too many hash collisions; resize the table", "The recursion limit is too low; raise it", "Inorder traversal is slow; use preorder"], 0,
                     "Sorted inserts give every node only a right child. A balanced BST keeps height O(log n)."),
            concept("Which statement about C++ `std::map` and Java `TreeMap` is true?",
                    ["They are balanced BSTs with O(log n) worst-case insert, delete and lookup", "They are hash tables with O(1) average lookup",
                     "They keep insertion order, not key order", "They become O(n) on sorted input"], 0,
                    "Both are red-black trees, so the height stays O(log n) for any insert order, and keys iterate in sorted order."),
        ],
        hook=hook(
            "A dictionary on paper: open it in the middle, and the word you want is either in the left half or the right. A BST builds that decision into every node. Write the words in alphabetical order onto a single page, though, and you're back to reading line by line.",
            "Smaller left, larger right, for whole subtrees. Keep it balanced or it's a list.",
        ),
    ),
    topic(
        "algo-tree-problems", "Classic tree problems: LCA, paths, views, serialisation", "interview", 3, 6, 32,
        covers=[
            "Lowest common ancestor in a binary tree",
            "Path sums (root-to-leaf and any downward path) and maximum path sum",
            "Right side view, vertical order and zigzag level order",
            "Serialising and deserialising a tree",
            "Building a tree from traversals (and which pairs are enough)",
            "Tree to linked list conversions",
        ],
        brief=md("""
            - **LCA (any binary tree):** return the node if it's p or q; if both sides find something, this node is the LCA, else pass up the non-null side. O(n).
            - **Max path sum:** return the best *downward* gain `val + max(0, left, right)`; score `val + max(0, left) + max(0, right)` globally, starting at −∞.
            - **Downward paths summing to k:** prefix sums on the root path in a hash map. O(n).
            - **Views:** right side = last node per BFS level; zigzag = reverse every other level; vertical = BFS with column numbers, grouped by column.
            - **Serialise** as preorder with null markers (`1,2,#,#,3,#,#`); read tokens back in the same order.
            - **Build** from preorder + inorder (or postorder + inorder) with a value → index map: O(n). Preorder + postorder alone isn't unique.
            - **Flatten** to a list by rewiring `right` pointers in preorder.
            - **Trap:** serialising without null markers: different trees give the same string.
        """),
        deep=md("""
            ### LCA in a general binary tree
            No ordering to steer by, so ask each subtree "did you find p or q?":

            ```python
            def lca(node, p, q):
                if node is None or node is p or node is q:
                    return node
                left = lca(node.left, p, q)
                right = lca(node.right, p, q)
                return node if left and right else left or right
            ```

            ```cpp
            TreeNode* lca(TreeNode* node, TreeNode* p, TreeNode* q) {
                if (!node || node == p || node == q) return node;
                TreeNode* l = lca(node->left, p, q);
                TreeNode* r = lca(node->right, p, q);
                return (l && r) ? node : (l ? l : r);
            }
            ```

            ```java
            TreeNode lca(TreeNode node, TreeNode p, TreeNode q) {
                if (node == null || node == p || node == q) return node;
                TreeNode l = lca(node.left, p, q), r = lca(node.right, p, q);
                return (l != null && r != null) ? node : (l != null ? l : r);
            }
            ```

            If p is an ancestor of q, the search stops at p and returns it, which is correct. This version assumes both nodes exist; if one might be missing, count how many you actually found. Follow-ups: with parent pointers, it becomes "intersection of two linked lists"; for many queries on a static tree, binary lifting answers each in O(log n).

            ### Path sums
            - **Root-to-leaf sum equals k?** Pass `k − val` down; at a leaf check for 0.
            - **Count downward paths (any start, any end) summing to k:** keep a hash map of prefix sums on the current root path. At each node with running sum `s`, add `count[s − k]`, then recurse with `count[s]` incremented and decrement it when you return (backtracking). O(n) instead of O(n²).
            - **Maximum path sum** (path may bend at one node, may skip the root): each node returns the best gain going *down* one side, because a parent can only extend one branch. The bend is used only for the global answer:

            ```python
            def max_path_sum(root):
                best = float("-inf")
                def gain(n):
                    nonlocal best
                    if n is None:
                        return 0
                    l, r = max(0, gain(n.left)), max(0, gain(n.right))
                    best = max(best, n.val + l + r)
                    return n.val + max(l, r)
                gain(root)
                return best
            ```
            Clamping at 0 means "drop a branch that hurts". Starting `best` at 0 is wrong when every value is negative.

            ### Views and level variants
            All three are level order with a twist. **Right side view:** record the last node popped in each level (or DFS right-first and record the first node seen at each new depth). **Zigzag:** collect each level normally and reverse every second one, or append to the front of a deque. **Vertical order:** BFS carrying `(node, column)`, left child at `column − 1`, right at `column + 1`; group values by column and print columns from smallest to largest. Ask how to order two nodes in the same row and column (by value, or left to right); variants differ.

            ### Serialise and deserialise
            Preorder with a marker for empty children fully describes a tree:

            ```python
            def ser(n):
                return "#" if n is None else f"{n.val},{ser(n.left)},{ser(n.right)}"

            def deser(s):
                it = iter(s.split(","))
                def build():
                    v = next(it)
                    if v == "#":
                        return None
                    node = Node(int(v))
                    node.left = build()
                    node.right = build()
                    return node
                return build()
            ```
            Level order with markers (the format coding sites display) works too. Without markers, a node with only a left child and one with only a right child serialise the same. A BST can be serialised without markers, because preorder plus the BST bounds rebuild it uniquely.

            ### Build from traversals
            Preorder's first value is the root; find it in inorder: everything left of it is the left subtree, and that count tells you how much of preorder belongs to the left. Use a dict from value to inorder index and pass index ranges, not slices, for O(n). This needs distinct values. Inorder + postorder works the same way from the end. Preorder + postorder is ambiguous unless every node has 0 or 2 children.

            ### Tree to linked list
            - **Flatten in preorder using `right` pointers:** for each node, find the rightmost node of its left subtree, hang the right subtree there, move left to right, set left to null, go right. O(n) time, O(1) extra space.
            - **BST to sorted doubly linked list:** inorder, linking each node to the previously visited one (left = prev, right = next); close the loop for a circular list.

            Use it when: LCA appears in family trees, org charts and file systems; serialisation whenever a tree is stored or sent over a network; path sums in budgets along hierarchies, such as spend from a region down to a single kirana store.
        """),
        interview=[
            card("Find the lowest common ancestor of two nodes in a binary tree (not a BST).",
                 "Post-order recursion: return the node if it's null, p or q; recurse both sides; if both return non-null this node is the LCA, otherwise return whichever side is non-null. O(n) time, O(h) space.",
                 twists=["What if q might not be in the tree at all?", "Nodes have parent pointers and no root is given. Now what?"]),
            card("Maximum path sum in a binary tree, where a path can start and end anywhere.",
                 "Each node returns its best one-sided gain, val + max(0, left gain, right gain); the global answer tries val + max(0, left) + max(0, right) at every node. Start the global at negative infinity. O(n).",
                 twists=["Why can't a node return val + left + right to its parent?", "Every value is negative. What should you return?"], trap=True),
            card("Count the downward paths whose values sum to k.",
                 "DFS with a running sum and a hash map of prefix-sum counts along the current path; at each node add count[sum − k]; decrement the count when backtracking. O(n) time and O(h) to O(n) space.",
                 twists=["Why must you decrement the count when you return from a node?"]),
            card("Design serialise and deserialise for a binary tree.",
                 "Preorder with a null marker, comma-separated; deserialise by consuming tokens in the same preorder with a shared iterator. Both O(n). Level order with markers also works.",
                 twists=["Can you drop the null markers for a BST? Why?", "Your output for two different trees is identical. What did you forget?"]),
            card("Build a binary tree from its preorder and inorder traversals.",
                 "Preorder's first element is the root; its position in inorder splits left and right subtrees and gives the left subtree's size. Use a value-to-index map and index ranges for O(n). Needs distinct values.",
                 twists=["Which pair of traversals does NOT always determine the tree?"], trap=True),
            card("Return the right side view of a binary tree.",
                 "Level-order BFS and take the last node of each level, or DFS visiting right before left and record the first node seen at each new depth. O(n).",
                 twists=["What does a left-leaning chain look like from the right?"]),
        ],
        checks=[
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def lca(n, p, q):
                    if n is None or n.val in (p, q):
                        return n
                    l, r = lca(n.left, p, q), lca(n.right, p, q)
                    return n if l and r else l or r

                root = N(3, N(5, N(6), N(2, N(7), N(4))), N(1, N(0), N(8)))
                print(lca(root, 7, 4).val, lca(root, 6, 4).val, lca(root, 5, 4).val, lca(root, 6, 8).val)
                """, ["2 5 5 3", "2 5 2 3", "5 5 5 3", "2 3 5 3"], 0,
                    "7 and 4 split at 2; 6 and 4 at 5; 5 is an ancestor of 4, so 5 is returned; 6 and 8 split at the root."),
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def mps(root):
                    best = float("-inf")
                    def gain(n):
                        nonlocal best
                        if n is None:
                            return 0
                        l, r = max(0, gain(n.left)), max(0, gain(n.right))
                        best = max(best, n.val + l + r)
                        return n.val + max(l, r)
                    gain(root)
                    return best

                print(mps(N(-3, N(4, N(-1), N(6)), N(5, None, N(-8)))), mps(N(-2, N(-5))))
                """, ["12 -2", "10 -2", "12 0", "15 -2"], 0,
                    "The best path bends at the root: 6 → 4 → -3 → 5 = 12. With all values negative, the best path is the single node -2."),
            predict("""
                from collections import deque
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                root = N(1, N(2, N(4, N(7))), N(3, None, N(5)))
                view, q = [], deque([root])
                while q:
                    for i in range(len(q)):
                        n = q.popleft()
                        if n.left: q.append(n.left)
                        if n.right: q.append(n.right)
                    view.append(n.val)
                print(view)
                """, ["[1, 3, 5, 7]", "[1, 3, 5]", "[1, 2, 4, 7]", "[1, 3, 4, 7]"], 0,
                    "After each level loop, n is the level's last node. Node 7 hangs on the left but is still the only node at depth 3."),
            predict("""
                from collections import deque
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                root = N(1, N(2, N(4), N(5)), N(3, N(6), N(7)))
                out, q, flip = [], deque([root]), False
                while q:
                    level = []
                    for _ in range(len(q)):
                        n = q.popleft()
                        level.append(n.val)
                        for c in (n.left, n.right):
                            if c: q.append(c)
                    out.append(level[::-1] if flip else level)
                    flip = not flip
                print(out)
                """, ["[[1], [3, 2], [4, 5, 6, 7]]", "[[1], [2, 3], [7, 6, 5, 4]]", "[[1], [3, 2], [7, 6, 5, 4]]", "[[1], [2, 3], [4, 5, 6, 7]]"], 0,
                    "Level 0 is left to right, level 1 is reversed, level 2 is left to right again."),
            review("An AI wrote this maximum path sum. Which tree breaks it?", """
                def max_path_sum(root):
                    best = 0
                    def gain(n):
                        nonlocal best
                        if n is None:
                            return 0
                        l, r = max(0, gain(n.left)), max(0, gain(n.right))
                        best = max(best, n.val + l + r)
                        return n.val + max(l, r)
                    gain(root)
                    return best
                """, ["A tree where every value is negative: it returns 0, but a path needs at least one node",
                      "A tree with one node of value 5", "A balanced tree of positive values", "Line 7: max(0, ...) should be removed"], 0,
                     "Line 2 should be float('-inf'). With best = 0 the answer for a single node -3 comes out 0, which no path has."),
            review("An AI wrote this to serialise a tree for a cache. What's the problem?", """
                def ser(n):
                    if n is None:
                        return ""
                    return str(n.val) + "," + ser(n.left) + ser(n.right)
                """, ["No marker for empty children: root 1 with only a left child 2 and with only a right child 2 give the same string",
                      "Preorder can never be deserialised", "It should use inorder", "Nothing is wrong"], 0,
                     "Without null markers the shape is lost. Write '#' for None (and a separator) so the reader knows where each subtree ends."),
            fill("Fill in the slice of preorder that belongs to the left subtree, so the built tree prints its postorder `[4, 5, 2, 6, 3, 1]`.", """
                class N:
                    def __init__(self, v):
                        self.val, self.left, self.right = v, None, None

                def build(pre, ino):
                    if not pre:
                        return None
                    root = N(pre[0])
                    k = ino.index(pre[0])
                    root.left = build(____, ino[:k])
                    root.right = build(pre[k + 1:], ino[k + 1:])
                    return root

                def post(n):
                    return post(n.left) + post(n.right) + [n.val] if n else []

                print(post(build([1, 2, 4, 5, 3, 6], [4, 2, 5, 1, 6, 3])))
                """, ["pre[1:k + 1]", "pre[1:k]", "pre[:k]", "pre[k:]"], 0,
                 "The left subtree has k nodes (everything before the root in inorder), and in preorder they come right after the root.", expect="[4, 5, 2, 6, 3, 1]"),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct Node { int val; Node* left; Node* right; };
                int countPaths(Node* n, int k) {   // root-to-leaf paths summing to k
                    if (!n) return 0;
                    if (!n->left && !n->right) return n->val == k;
                    return countPaths(n->left, k - n->val) + countPaths(n->right, k - n->val);
                }
                int main() {
                    Node a{2, nullptr, nullptr}, b{3, nullptr, nullptr}, c{1, nullptr, nullptr}, d{4, nullptr, nullptr};
                    Node x{3, &a, &b}, y{2, &c, &d}, root{5, &x, &y};
                    cout << countPaths(&root, 10) << " " << countPaths(&root, 11);
                }
                """, ["1 2", "2 1", "2 2", "1 1"], 0,
                    "The four root-to-leaf sums are 5+3+2 = 10, 5+3+3 = 11, 5+2+1 = 8 and 5+2+4 = 11: one path makes 10, two make 11.", lang="cpp"),
            predict("""
                class Main {
                    static String ser(Node n) {
                        if (n == null) return "#";
                        return n.val + "," + ser(n.left) + "," + ser(n.right);
                    }
                    public static void main(String[] args) {
                        Node t = new Node(1, new Node(2, null, null), new Node(3, new Node(4, null, null), null));
                        System.out.println(ser(t));
                    }
                }

                class Node {
                    int val; Node left, right;
                    Node(int v, Node l, Node r) { val = v; left = l; right = r; }
                }
                """, ["1,2,#,#,3,4,#,#,#", "1,2,3,4", "1,2,#,3,4,#", "2,1,4,3"], 0,
                    "Preorder, with # for every missing child: two for leaf 2, two for leaf 4, one for 3's missing right.", lang="java"),
            order("Put the lines in order: deserialise a preorder string with # markers into (val, left, right) tuples.", [
                "def build(it):",
                "    v = next(it)",
                "    if v == '#': return None",
                "    return (int(v), build(it), build(it))",
                "print(build(iter('1,2,#,#,3,#,#'.split(','))))",
            ], "Read a token; a marker is an empty child; otherwise build the left subtree, then the right, in preorder.",
                expect="(1, (2, None, None), (3, None, None))"),
            scenario("An org chart stores each team's spend. Finance asks how many chains of command, going downward from any manager, add up to exactly ₹10 lakh. Your nested-loop solution times out on 10⁵ people. What's the O(n) idea?",
                     ["Prefix sums on the current root path in a hash map: at each node add count[sum − target], undo on return",
                      "Sort all spends and use two pointers", "Run Dijkstra from the root", "Memoise the subtree sum of every node"], 0,
                     "It's subarray-sum-equals-k on every root-to-node path. The hash map holds the path's prefix sums and is cleaned up while backtracking."),
            concept("Which pair of traversals does NOT always pin down a unique binary tree (distinct values)?",
                    ["Preorder and postorder", "Preorder and inorder", "Postorder and inorder", "Inorder and level order"], 0,
                    "Root 1 with only a left child 2, and root 1 with only a right child 2, both have preorder 1 2 and postorder 2 1."),
        ],
        hook=hook(
            "Two cousins trace their family lines upward; the first ancestor they share is the LCA. A max path sum is a hiker choosing a trail that may climb to one summit and come down the other side, but never fork.",
            "Each node returns one branch up; the bend is only scored, never passed on.",
        ),
    ),
    topic(
        "algo-tree-nary", "N-ary trees and tree construction", "interview", 2, 5, 24,
        covers=[
            "N-ary tree traversals (preorder and postorder; no inorder)",
            "Building trees from parent arrays and edge lists",
            "Level order of n-ary trees",
            "Serialising n-ary trees",
            "Maximum depth and diameter (two largest child heights)",
            "Trees as graphs without cycles: n − 1 edges, any root, two-BFS diameter",
        ],
        brief=md("""
            - An **n-ary** node has a list of `children`. Preorder: node, then each child; postorder: children first. No natural inorder.
            - **Level order**: the same BFS, pushing every child.
            - **Parent array** `par[i]` (−1 for the root): one pass builds `children[par[i]].append(i)`. O(n).
            - **Serialise** with a child count per node (`1 3 …`) or brackets `1[2,3[4]]`; a bare preorder loses the shape.
            - **Depth** = 1 + max child depth. **Diameter** = at each node, the two largest child heights added together.
            - A **tree** is a connected graph with no cycles, i.e. connected with exactly n − 1 edges. Any node can be the root.
            - On an undirected adjacency list, DFS must skip the parent. **Unrooted diameter:** BFS to the farthest node A, then BFS from A.
            - **Trap:** "n − 1 edges" alone doesn't make a tree; it must also be connected.
        """),
        deep=md("""
            ### Shape and traversals
            ```python
            class Node:
                def __init__(self, val, children=None):
                    self.val = val
                    self.children = children or []

            def preorder(n, out):
                out.append(n.val)
                for c in n.children:
                    preorder(c, out)

            def postorder(n, out):
                for c in n.children:
                    postorder(c, out)
                out.append(n.val)
            ```
            Inorder needs "between left and right", which has no single meaning with many children, so interviews ask for pre, post and level order. Level order is identical to the binary case except that you push every child.

            ### Building from a parent array or edge list
            Real data rarely arrives as linked nodes. An employee table has a `manager_id` column; a product catalogue has `parent_category`; a file system has a parent folder per file. Turn it into children lists in one pass:

            ```python
            par = [-1, 0, 0, 1, 1, 3]
            kids = [[] for _ in par]
            for i, p in enumerate(par):
                if p == -1:
                    root = i
                else:
                    kids[p].append(i)
            # root 0, kids [[1, 2], [3, 4], [], [5], [], []]
            ```

            ```cpp
            std::vector<int> par{-1, 0, 0, 1, 1, 3};
            std::vector<std::vector<int>> kids(par.size());
            int root = -1;
            for (int i = 0; i < (int)par.size(); i++) {
                if (par[i] == -1) root = i;
                else kids[par[i]].push_back(i);
            }
            ```

            ```java
            int[] par = {-1, 0, 0, 1, 1, 3};
            List<List<Integer>> kids = new ArrayList<>();
            for (int i = 0; i < par.length; i++) kids.add(new ArrayList<>());
            int root = -1;
            for (int i = 0; i < par.length; i++) {
                if (par[i] == -1) root = i;
                else kids.get(par[i]).add(i);
            }
            ```

            Walking up the parent array from every node to compute depths is O(n·h), up to O(n²); building children first and doing one BFS from the root is O(n). Edge lists (`u v` pairs with no direction) become an adjacency list instead, and then you choose a root.

            ### Serialising
            Preorder alone can't tell "1 has children 2 and 3" from "1 has child 2, which has child 3". Two common fixes:

            - **Child counts:** write each value followed by its number of children: `1 2 2 0 3 1 4 0`. To read, take a value and a count, then recursively read that many subtrees.
            - **Brackets:** `1[2,3[4]]`, the same idea people use for nested JSON.

            Level order with a separator after each node's children also works; that's the format coding sites show for n-ary inputs.

            ### Depth and diameter
            Max depth: `1 + max(depth(c) for c in children)`, or 1 for a leaf. Diameter: each node returns its height, and the longest path through it uses its **two tallest** children. Track the top two in one loop, no sorting:

            ```python
            def dfs(u):                     # returns height in edges
                top1 = top2 = 0
                for c in kids[u]:
                    h = dfs(c) + 1
                    if h > top1:
                        top1, top2 = h, top1
                    elif h > top2:
                        top2 = h
                best[0] = max(best[0], top1 + top2)
                return top1
            ```

            ### Trees are graphs
            A tree on n nodes is connected, has no cycle and has exactly n − 1 edges; any two of those three facts imply the third. Two consequences used constantly:

            - **Any node can be the root.** Given an undirected edge list, pick 0, run DFS or BFS, and pass the parent along so you don't walk back up the edge you came from. A visited set works too but costs memory.
            - **Diameter by two BFS runs.** BFS from any node finds a farthest node A, which is always an endpoint of some longest path; BFS from A finds the diameter. This holds for non-negative edge weights too (use DFS sums instead of BFS levels).

            To check whether a graph is a tree: edges == n − 1 and one DFS reaches all n nodes. Union-find works as well: no union may join two nodes that are already connected.

            Use it when: org charts, folder trees, comment threads, category menus and any "parent id" table. Convert to children lists first, then use the binary-tree patterns you already know.
        """),
        interview=[
            card("Give the preorder and postorder of an n-ary tree: root 1 with children 2, 3, 4, where 2 has children 5 and 6.",
                 "Preorder 1 2 5 6 3 4; postorder 5 6 2 3 4 1. There's no standard inorder for n-ary trees.",
                 twists=["Write preorder iteratively. In what order do you push the children?"]),
            card("You're given a parent array. Find the height of the tree in O(n).",
                 "Build children lists in one pass (par[i] = −1 marks the root), then BFS from the root and count levels. Climbing parents from every node is O(n·h).",
                 twists=["The array has two −1 entries. What is it, and how do you report it?"]),
            card("How do you find the diameter of an unrooted tree given as an edge list?",
                 "BFS from any node to the farthest node A; BFS again from A; the largest distance found is the diameter. O(n). Alternatively, root it and combine the two tallest child heights at every node.",
                 twists=["Does two-BFS still work with weighted edges? With negative weights?"], trap=True),
            card("How do you check whether an undirected graph is a tree?",
                 "It must have exactly n − 1 edges and be connected (one DFS or BFS reaches every node). Equivalently, union-find never finds an edge joining two already-connected nodes, and everything ends in one set.",
                 twists=["Five nodes and four edges, but it's not a tree. Draw it."], trap=True),
            card("Design a serialisation for an n-ary tree.",
                 "Preorder with each node's child count (value, count, then that many subtrees), or a bracketed format like 1[2,3[4]]. Bare preorder loses the shape.",
                 twists=["How would you deserialise the child-count format with an iterator?"]),
        ],
        checks=[
            predict("""
                tree = (1, [(2, [(5, []), (6, [])]), (3, []), (4, [(7, [])])])

                def pre(n):
                    v, kids = n
                    return [v] + [x for c in kids for x in pre(c)]

                def post(n):
                    v, kids = n
                    return [x for c in kids for x in post(c)] + [v]

                print(pre(tree), post(tree))
                """, ["[1, 2, 5, 6, 3, 4, 7] [5, 6, 2, 3, 7, 4, 1]", "[1, 2, 3, 4, 5, 6, 7] [5, 6, 2, 3, 7, 4, 1]",
                      "[1, 2, 5, 6, 3, 4, 7] [7, 4, 3, 6, 5, 2, 1]", "[1, 2, 5, 6, 3, 4, 7] [5, 6, 7, 2, 3, 4, 1]"], 0,
                    "Preorder: node, then each child's subtree in order. Postorder: every child's subtree, then the node."),
            predict("""
                par = [-1, 0, 0, 1, 1, 3]
                kids = [[] for _ in par]
                for i, p in enumerate(par):
                    if p == -1:
                        root = i
                    else:
                        kids[p].append(i)

                depth, stack = 0, [(root, 1)]
                while stack:
                    u, d = stack.pop()
                    depth = max(depth, d)
                    stack.extend((c, d + 1) for c in kids[u])
                print(root, kids[1], depth)
                """, ["0 [3, 4] 4", "0 [3, 4] 3", "-1 [3, 4] 4", "0 [0] 4"], 0,
                    "Node 1's children are 3 and 4; the deepest path 0 → 1 → 3 → 5 has four nodes."),
            fill("Fill in the update when a child is taller than the current tallest, so the diameter prints `5`.", """
                kids = {1: [4, 3, 2], 2: [6, 5], 5: [7], 4: [8]}
                best = [0]

                def dfs(u):
                    top1 = top2 = 0
                    for c in kids.get(u, []):
                        h = dfs(c) + 1
                        if h > top1:
                            ____
                        elif h > top2:
                            top2 = h
                    best[0] = max(best[0], top1 + top2)
                    return top1

                dfs(1)
                print(best[0])
                """, ["top1, top2 = h, top1", "top1 = h", "top1, top2 = h, h", "top2 = top1"], 0,
                 "The old tallest becomes the second tallest. Dropping it loses the path 7-5-2-1-4-8.", expect="5"),
            predict("""
                int n = 6;
                vector<pair<int, int>> edges{{0, 1}, {1, 2}, {1, 3}, {3, 4}, {4, 5}};
                vector<vector<int>> g(n);
                for (auto [u, v] : edges) { g[u].push_back(v); g[v].push_back(u); }
                auto bfs = [&](int s) {
                    vector<int> d(n, -1); d[s] = 0;
                    queue<int> q; q.push(s);
                    int far = s;
                    while (!q.empty()) {
                        int u = q.front(); q.pop();
                        if (d[u] > d[far]) far = u;
                        for (int v : g[u]) if (d[v] < 0) { d[v] = d[u] + 1; q.push(v); }
                    }
                    return pair{far, d[far]};
                };
                auto [a, da] = bfs(0);
                auto [b, diam] = bfs(a);
                cout << a << " " << diam;
                """, ["5 4", "2 4", "5 3", "0 5"], 0,
                    "From 0 the farthest node is 5 (0-1-3-4-5). From 5 the farthest is 4 edges away, so the diameter is 4.", lang="cpp"),
            predict("""
                import java.util.*;

                class Main {
                    static int depth(Node n) {
                        int best = 0;
                        for (Node c : n.kids) best = Math.max(best, depth(c));
                        return best + 1;
                    }
                    public static void main(String[] args) {
                        Node t = new Node(1, new Node(2), new Node(3, new Node(4, new Node(5))), new Node(6));
                        System.out.println(depth(t) + " " + t.kids.size());
                    }
                }

                class Node {
                    int val; List<Node> kids;
                    Node(int v, Node... ks) { val = v; kids = List.of(ks); }
                }
                """, ["4 3", "5 3", "4 5", "3 3"], 0,
                    "The longest chain is 1 → 3 → 4 → 5, four nodes. The root has three children.", lang="java"),
            review("An AI wrote this to count nodes reachable from 0 in an undirected tree. What happens?", """
                def count(g, u):
                    total = 1
                    for v in g[u]:
                        total += count(g, v)
                    return total

                g = {0: [1, 2], 1: [0], 2: [0]}
                print(count(g, 0))
                """, ["It recurses forever (RecursionError): 0 → 1 → 0 → ... because it never skips the parent",
                      "It prints 3", "It prints 1", "Line 7: a tree can't be stored as a dict"], 0,
                     "Each undirected edge appears in both lists. Pass the parent and skip it, or keep a visited set."),
            review("An AI wrote this tree check for a network of n routers. Which input fools it?", """
                def is_tree(n, edges):
                    return len(edges) == n - 1
                """, ["n = 4 with edges (0,1), (1,2), (2,0): a triangle plus an isolated router", "n = 1 with no edges",
                      "A simple path 0-1-2-3", "A star centred at 0"], 0,
                     "Edge count is necessary but not enough. Also confirm one DFS reaches all n nodes (or union-find finds no cycle)."),
            order("Put the lines in order: turn a manager array into children lists. It prints `2 {0: [], 1: [3], 2: [0, 1], 3: []}`.", [
                "par = [2, 2, -1, 1]",
                "kids = {i: [] for i in range(len(par))}",
                "for i, p in enumerate(par):",
                "    if p == -1: root = i",
                "    else: kids[p].append(i)",
                "print(root, kids)",
            ], "Create an empty list per node first, then one pass files each node under its parent and remembers the root.",
                expect="2 {0: [], 1: [3], 2: [0, 1], 3: []}"),
            scenario("A shopping site stores 2 lakh product categories as (id, parent_id) rows. The menu page needs every category's depth, and the current code walks up parent_id from each row. It's slow on deep branches. What do you change?",
                     ["Build children lists in one pass, then BFS from the root assigning depth = parent depth + 1: O(n)",
                      "Sort rows by id and binary search parents", "Cache each row's parent in Redis", "Use a hash set of visited ids per row"], 0,
                     "Walking up from every node repeats the same ancestors: O(n·h). One top-down BFS computes all depths once."),
            concept("Which serialisation keeps an n-ary tree's shape?", ["Preorder values each followed by the node's child count", "Preorder values only",
                    "Sorted values", "Postorder values only"], 0,
                    "Without counts (or brackets/separators) you can't tell siblings from descendants."),
            concept("An undirected graph has n nodes, is connected and has no cycles. How many edges does it have?",
                    ["Exactly n − 1", "At least n", "Exactly n", "Any number up to n(n − 1)/2"], 0,
                    "That's a tree. Each node except the root is joined to its parent by exactly one edge."),
        ],
        hook=hook(
            "A WhatsApp family group's forwarded-message chain: each person forwards to several others, nobody gets it twice, and you can trace any message back to the first sender. That's a tree with many children, stored as 'who sent it to me'.",
            "Parent table in, children lists out, then BFS or DFS. A tree is a connected graph with n − 1 edges.",
        ),
    ),
    topic(
        "algo-tree-iterative", "Iterative traversals, BST iterators and Morris traversal", "mastery", 2, 6, 30,
        covers=[
            "Iterative inorder with a stack (and iterative postorder)",
            "BST iterator in O(h) memory, amortised O(1) per step",
            "Morris traversal in O(1) extra space",
            "Recovering a BST with two swapped nodes",
            "Converting sorted arrays and sorted lists to balanced BSTs",
            "Inorder successor and predecessor",
        ],
        brief=md("""
            - **Iterative inorder:** push the left spine, pop and visit, move to the right child, repeat. O(h) stack.
            - **Iterative postorder:** preorder with children pushed left-then-right gives node, right, left; reverse it.
            - **BST iterator:** a left-spine stack; `next()` pops and pushes the right child's left spine. O(h) memory, amortised O(1).
            - **Morris:** thread each left subtree's rightmost node back to the current node, follow it later and remove it. O(1) extra space; the tree is modified meanwhile.
            - **Two swapped BST nodes:** inorder has one or two drops; swap the first drop's larger value with the last drop's smaller.
            - **Sorted array → BST:** the middle element is the root, recurse on each half. Sorted linked list: simulate inorder with a moving pointer, O(n).
            - **Successor:** leftmost node of the right subtree; if none, the last ancestor where you went left.
            - **Trap:** Morris that forgets to remove a thread leaves a cycle in the tree.
        """),
        deep=md("""
            ### Iterative inorder
            Recursion hides a stack; making it explicit avoids Python's depth limit and lets you pause mid-traversal.

            ```python
            def inorder(root):
                out, stack, node = [], [], root
                while stack or node:
                    while node:                 # slide down the left spine
                        stack.append(node)
                        node = node.left
                    node = stack.pop()          # smallest unvisited
                    out.append(node.val)
                    node = node.right           # then its right subtree
                return out
            ```

            ```cpp
            vector<int> inorder(TreeNode* root) {
                vector<int> out; stack<TreeNode*> st; TreeNode* node = root;
                while (!st.empty() || node) {
                    while (node) { st.push(node); node = node->left; }
                    node = st.top(); st.pop();
                    out.push_back(node->val);
                    node = node->right;
                }
                return out;
            }
            ```

            ```java
            List<Integer> inorder(TreeNode root) {
                List<Integer> out = new ArrayList<>(); Deque<TreeNode> st = new ArrayDeque<>();
                TreeNode node = root;
                while (!st.isEmpty() || node != null) {
                    while (node != null) { st.push(node); node = node.left; }
                    node = st.pop();
                    out.add(node.val);
                    node = node.right;
                }
                return out;
            }
            ```

            **Iterative postorder:** run preorder but push the left child before the right, giving node, right, left; reversing the output gives left, right, node. A one-stack version without reversal tracks the last visited node and only visits a node once its right child is done.

            ### BST iterator
            Split the loop above into `next()` calls: the constructor pushes the left spine; `next()` pops a node, pushes the left spine of its right child, and returns the value. Each node is pushed and popped once, so n calls cost O(n) total: **amortised O(1)**, with only O(h) memory. Two iterators let you merge two BSTs in sorted order, or run two-sum on a BST (one ascending, one descending) without copying the tree into an array.

            ### Morris traversal
            The stack exists to find the way back up from a left subtree. Morris stores that way back inside the tree. At node `cur` with a left child, find its **predecessor** (the rightmost node in the left subtree):

            - If the predecessor's `right` is empty, point it at `cur` (a thread) and go left.
            - If it already points at `cur`, the left subtree is finished: remove the thread, visit `cur`, go right.
            - With no left child, visit `cur` and go right.

            Every edge is walked a constant number of times, so it's O(n) time and O(1) extra space. The cost: the tree is temporarily rewired, so it's unsafe if another thread reads it, and a bug that skips the cleanup leaves cycles behind. Use it when an interviewer explicitly asks for O(1) space.

            ### Recover a BST with two swapped nodes
            In a valid BST the inorder sequence only rises. Swap two values and you get drops (`prev > cur`):

            - Non-adjacent swap, e.g. `1 6 3 4 5 2 7`: two drops (6 > 3 and 5 > 2). The wrong nodes are the **first drop's prev** (6) and the **last drop's cur** (2).
            - Adjacent swap, e.g. `1 3 2 4`: one drop; both nodes come from it.

            So: on every drop, set `first` if it's unset (to prev) and always set `second` to cur. Swap the two values. O(n) time, O(h) space with an iterative inorder or O(1) with Morris.

            ### Building balanced BSTs
            - **Sorted array:** pick the middle index as root, build the left half and right half recursively. Height ⌈log₂(n + 1)⌉, O(n) time.
            - **Sorted linked list:** finding the middle each time costs O(n log n). Better: count the length, then build by index range in inorder, advancing a shared list pointer each time you create a node. O(n) time, O(log n) stack.

            ### Successor and predecessor
            The inorder successor of x in a BST:

            - If x's node has a right child: the leftmost node of that right subtree.
            - Otherwise walk from the root: whenever x < node, record node as a candidate and go left; otherwise go right. The last candidate wins.

            ```python
            def successor(root, x):
                ans, node = None, root
                while node:
                    if x < node.val:
                        ans, node = node.val, node.left
                    else:
                        node = node.right
                return ans
            ```
            O(h), and it even works when x isn't in the tree. Predecessor mirrors it. With parent pointers and no root, climb until you arrive from a left child. In libraries: C++ `std::set::upper_bound` and `prev(lower_bound)`, Java `TreeSet.higher` and `lower`.

            Use it when: deep or skewed trees in Python, "iterator" design questions, O(1)-space demands, and any "next larger key" lookup such as the next free time slot.
        """),
        interview=[
            card("Implement a BST iterator with next() and hasNext().",
                 "Keep a stack of the left spine. next() pops the top, pushes the left spine of its right child, and returns the popped value; hasNext() checks the stack. O(h) memory, amortised O(1) per call because each node is pushed and popped once.",
                 twists=["Why isn't next() O(1) in the worst case, and why is that fine?", "Find two nodes in a BST that sum to k using O(h) memory."]),
            card("Traverse a binary tree inorder using O(1) extra space.",
                 "Morris traversal: for each node with a left child, thread the left subtree's rightmost node back to it; when you return along the thread, remove it, visit the node and go right. O(n) time.",
                 twists=["What goes wrong if two threads read the tree while Morris runs?"], trap=True),
            card("Two nodes of a BST were swapped by mistake. Fix the tree without changing its structure.",
                 "Inorder traversal; at each drop prev > cur, set first = prev if unset and second = cur; swap first and second's values. Handles adjacent swaps (one drop) and distant swaps (two drops).",
                 twists=["Your fix works on 1 6 3 4 5 2 7 but not 1 3 2 4. What did you do wrong?"], trap=True),
            card("Find the inorder successor of a value in a BST.",
                 "If the node has a right subtree, take its leftmost node. Otherwise, walk from the root: going left past a larger node records it as the candidate; the last candidate is the answer. O(h).",
                 twists=["You have parent pointers but no root. How do you find it?"]),
            card("Convert a sorted singly linked list into a height-balanced BST.",
                 "Count the length, then build recursively over index ranges in inorder: build the left half, create the root from the current list node and advance the pointer, build the right half. O(n) time, O(log n) stack.",
                 twists=["Why is 'find the middle with slow/fast pointers every time' O(n log n)?"]),
        ],
        checks=[
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def inorder(root):
                    out, st, n = [], [], root
                    while st or n:
                        while n:
                            st.append(n)
                            n = n.left
                        n = st.pop()
                        out.append(n.val)
                        n = n.right
                    return out

                print(inorder(N(8, N(3, N(1), N(6, N(4))), N(10, None, N(14)))))
                """, ["[1, 3, 4, 6, 8, 10, 14]", "[8, 3, 1, 6, 4, 10, 14]", "[1, 4, 6, 3, 14, 10, 8]", "[1, 3, 6, 4, 8, 10, 14]"], 0,
                    "The explicit stack produces exactly the recursive inorder, which is sorted for a BST."),
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                class It:
                    def __init__(self, root):
                        self.st = []
                        self._push(root)
                    def _push(self, n):
                        while n:
                            self.st.append(n)
                            n = n.left
                    def next(self):
                        n = self.st.pop()
                        self._push(n.right)
                        return n.val

                it = It(N(7, N(3), N(15, N(9), N(20))))
                print(it.next(), it.next(), len(it.st), it.next())
                """, ["3 7 2 9", "3 7 1 9", "3 7 3 9", "7 3 2 9"], 0,
                    "After returning 7, the left spine of 15 (15 then 9) is pushed, so the stack holds 2 nodes and 9 comes next."),
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def morris(root):
                    out, cur = [], root
                    while cur:
                        if cur.left is None:
                            out.append(cur.val); cur = cur.right
                        else:
                            pre = cur.left
                            while pre.right and pre.right is not cur:
                                pre = pre.right
                            if pre.right is None:
                                pre.right = cur; cur = cur.left
                            else:
                                pre.right = None; out.append(cur.val); cur = cur.right
                    return out

                root = N(4, N(2, N(1), N(3)), N(6, N(5)))
                print(morris(root), root.left.right.right)
                """, ["[1, 2, 3, 4, 5, 6] None", "[1, 2, 3, 4, 5, 6] 4", "[4, 2, 1, 3, 6, 5] None", "[1, 3, 2, 5, 6, 4] None"], 0,
                    "Morris visits in inorder and removes every thread on the second visit, so node 3's right pointer is None again."),
            predict("""
                def find(a):
                    first = second = None
                    for i in range(1, len(a)):
                        if a[i - 1] > a[i]:
                            if first is None:
                                first = a[i - 1]
                            second = a[i]
                    return first, second

                print(find([1, 6, 3, 4, 5, 2, 7]), find([1, 3, 2, 4]))
                """, ["(6, 2) (3, 2)", "(6, 3) (3, 2)", "(6, 2) (2, 3)", "(3, 5) (3, 2)"], 0,
                    "Two drops: the first drop's larger value and the last drop's smaller value. One drop: both come from it."),
            review("An AI wrote this to find the two swapped values in a BST's inorder list. Which input breaks it?", """
                def find(a):
                    for i in range(1, len(a)):
                        if a[i - 1] > a[i]:
                            return a[i - 1], a[i]
                    return None
                """, ["[1, 6, 3, 4, 5, 2, 7]: it returns (6, 3) instead of (6, 2)", "[1, 3, 2, 4]", "[2, 1]", "A list with no swap"], 0,
                     "It stops at the first drop. When the swapped nodes aren't adjacent there's a second drop, and the second wrong value is in it."),
            review("An AI wrote this Morris traversal. What's the bug?", """
                def morris(root):
                    out, cur = [], root
                    while cur:
                        if cur.left is None:
                            out.append(cur.val); cur = cur.right
                        else:
                            pre = cur.left
                            while pre.right and pre.right is not cur:
                                pre = pre.right
                            if pre.right is None:
                                pre.right = cur; cur = cur.left
                            else:
                                out.append(cur.val); cur = cur.right
                    return out
                """, ["Line 13 never resets pre.right to None, so threads stay in the tree and later code meets cycles",
                      "Line 8 should stop at pre.right is None only", "Line 5 visits nodes twice", "Nothing is wrong"], 0,
                     "This run's output is right, but the tree is left with back-pointers; the next traversal or a size count loops or double-counts."),
            fill("Fill in the condition so `succ` returns the next larger value in the BST (prints `20 25 None`).", """
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def succ(root, x):
                    ans, n = None, root
                    while n:
                        if ____:
                            ans, n = n.val, n.left
                        else:
                            n = n.right
                    return ans

                root = N(20, N(10, N(5), N(15)), N(30, N(25)))
                print(succ(root, 15), succ(root, 20), succ(root, 30))
                """, ["x < n.val", "x <= n.val", "x > n.val", "n.left is not None"], 0,
                 "A larger node is a candidate; go left to look for a smaller candidate. Equal values aren't successors.", expect="20 25 None"),
            concept("You build a BST from a sorted array of 1,023 values, always taking the middle element as the root. What is its height, counted in nodes?",
                    ["10", "11", "1023", "512"], 0,
                    "1,023 = 2¹⁰ − 1, so taking the middle every time fills a perfect tree with 10 levels. Inserting the values in sorted order instead would give height 1,023."),
            predict("""
                struct Node { int val; Node* left; Node* right; };
                Node d{4, nullptr, nullptr}, e{5, nullptr, nullptr}, b{2, &d, &e}, c{3, nullptr, nullptr}, a{1, &b, &c};
                std::vector<int> out;
                std::stack<Node*> st;
                st.push(&a);
                while (!st.empty()) {
                    Node* n = st.top(); st.pop();
                    out.push_back(n->val);
                    if (n->left) st.push(n->left);
                    if (n->right) st.push(n->right);
                }
                std::reverse(out.begin(), out.end());
                for (int x : out) std::cout << x << " ";
                """, ["4 5 2 3 1", "1 3 2 5 4", "4 2 5 1 3", "1 2 4 5 3"], 0,
                    "Pushing left before right makes the stack yield node, right, left: 1 3 2 5 4. Reversed, that's postorder.", lang="cpp"),
            predict("""
                TreeSet<Integer> slots = new TreeSet<>(List.of(5, 10, 15, 20, 25));
                System.out.println(slots.higher(15) + " " + slots.lower(15) + " " + slots.ceiling(15) + " " + slots.higher(25));
                """, ["20 10 15 null", "20 10 20 null", "15 15 15 25", "20 10 15 25"], 0,
                    "higher/lower are strict successor and predecessor; ceiling allows equality; past the end you get null.", lang="java"),
            order("Put the lines in order: iterative postorder by reversing a node-right-left walk. It prints `[2, 3, 1]`.", [
                "def post(root):",
                "    out, st = [], [root]",
                "    while st:",
                "        n = st.pop(); out.append(n[0])",
                "        if n[1]: st.append(n[1])",
                "        if n[2]: st.append(n[2])",
                "    return out[::-1]",
                "print(post((1, (2, None, None), (3, None, None))))",
            ], "Left is pushed first so right pops first: out is 1, 3, 2. Reversing gives left, right, node.", expect="[2, 3, 1]"),
            scenario("Two services each keep their user IDs in a large BST. You must print all IDs from both in sorted order, but you may not copy either tree into an array. What do you use?",
                     ["Two BST iterators (left-spine stacks) merged like two sorted lists: O(h1 + h2) memory",
                      "Morris on both trees at the same time while another service reads them", "Convert both to hash sets", "Recursive inorder into one big list, then sort"], 0,
                     "Each iterator yields its tree in order using a stack the height of the tree; merging takes the smaller head each step."),
        ],
        hook=hook(
            "Exploring a cave with a ball of string: the stack is the string you unwind to find your way back. Morris is chalking an arrow on the wall at each dead end that points home, then rubbing it out on the way back so the cave looks untouched.",
            "Stack for O(h), threads for O(1), and always remove the threads.",
        ),
    ),
    topic(
        "algo-tree-dp", "Tree DP and rerooting", "mastery", 2, 6, 32,
        covers=[
            "Each node returns a summary (a small tuple of states) to its parent",
            "Binary tree cameras: covering every node with the fewest cameras",
            "House robber III: best sum with no two adjacent nodes",
            "Sum of distances in a tree with rerooting",
            "Longest path through any node",
            "Avoiding recursion depth limits (iterative post-order from a BFS order)",
        ],
        brief=md("""
            - **Tree DP:** solve each subtree once, in post-order, and return a small **summary** to the parent: a number, or a tuple of states like `(take, skip)`.
            - **No two adjacent (house robber III):** `take = val + skip(L) + skip(R)`, `skip = max(L) + max(R)`. Answer `max(root)`. O(n).
            - **Cameras** (covering node, parent, children): states *uncovered*, *camera*, *covered*. An uncovered child forces a camera; a camera child covers you; an uncovered root needs one.
            - **Longest path through any node:** combine the two best child branches at every node; pass only the best one up.
            - **Rerooting:** answer for root 0, then shift the root across each edge in O(1): `ans[c] = ans[p] − size[c] + (n − size[c])` for sum of distances. O(n) total.
            - **Deep trees:** build a BFS order and process it in reverse for post-order; no recursion needed.
            - **Trap:** "take alternate levels" for no-two-adjacent. The best choice can skip two levels in a row.
        """),
        deep=md("""
            ### The pattern
            Ask: what must a parent know about a child's subtree to make its own decision? That's the summary. Sometimes it's one number (height). Often it's one number per state of the child: "best if the child is chosen" and "best if it isn't". Compute children first (post-order), combine, return. Each node is processed once: O(n) time.

            ### No two adjacent nodes (house robber III)
            A company party: invite employees to maximise total fun, but nobody comes with their direct manager. Each node returns `(take, skip)`:

            ```python
            def rob(node):                       # returns (take, skip)
                if node is None:
                    return (0, 0)
                lt, ls = rob(node.left)
                rt, rs = rob(node.right)
                take = node.val + ls + rs        # children must be skipped
                skip = max(lt, ls) + max(rt, rs) # children free to choose
                return (take, skip)
            # answer: max(rob(root))
            ```

            ```cpp
            pair<long long, long long> rob(TreeNode* n) {      // {take, skip}
                if (!n) return {0, 0};
                auto [lt, ls] = rob(n->left);
                auto [rt, rs] = rob(n->right);
                return {n->val + ls + rs, max(lt, ls) + max(rt, rs)};
            }
            ```

            ```java
            long[] rob(TreeNode n) {                           // {take, skip}
                if (n == null) return new long[]{0, 0};
                long[] l = rob(n.left), r = rob(n.right);
                return new long[]{n.val + l[1] + r[1], Math.max(l[0], l[1]) + Math.max(r[0], r[1])};
            }
            ```

            Memoising `rob(node)` on a dict works too but is slower and easy to get wrong; returning both states avoids recomputing grandchildren.

            ### Cameras
            Place the fewest cameras so every node is watched; a camera watches its node, parent and children. Return one of three states: **0** not covered, **1** has a camera, **2** covered without a camera. An empty child counts as covered (2), so leaves never get cameras.

            - If any child is 0, this node must hold a camera: return 1.
            - Else if any child is 1, this node is covered: return 2.
            - Else return 0 and let the parent cover it.

            If the root ends at 0, add one camera. This greedy (place cameras as high as possible, at a leaf's parent) is optimal, and a full 3-state DP proves the same result.

            ### Longest path through any node
            The diameter idea generalises: weighted edges, "longest path where all values are equal", "longest path with alternating colours". Each node returns the best **single branch** downward; at the node, the best **two** branches form a candidate path for a global answer. Never return both branches upward: a path can't fork.

            ### Rerooting: an answer for every root
            "For each node, the sum of distances to all other nodes." Running a BFS from every node is O(n²). Rerooting does it in two passes:

            1. Root at 0. In post-order compute `size[u]` (nodes in u's subtree), and get `ans[0]` = sum of all depths.
            2. Move the root from parent p to child c: the `size[c]` nodes in c's subtree get one step closer, the other `n − size[c]` get one step farther. So `ans[c] = ans[p] − size[c] + (n − size[c])`. Fill this top-down (pre-order).

            For edges 0-1, 0-2, 2-3, 2-4, 4-5 this gives `[9, 13, 7, 11, 9, 13]`: node 2 is the best meeting point. The same two-pass recipe answers "farthest node from each node", "best capital city" and "minimum edge reversals to reach everything from each root".

            ### Avoiding recursion limits
            Real inputs are often chains of 10⁵ to 10⁶ nodes. Python stops at about 1000 frames by default; `sys.setrecursionlimit` raises it but uses a lot of memory and has crashed older interpreters. C++ main-thread stacks are commonly 8 MB on Linux and 1 MB on Windows, so a million frames can overflow. Java throws `StackOverflowError` unless you start a `Thread` with a larger stack size.

            The portable fix: get a top-down order with BFS (each parent before its children), then walk that list **backwards** for post-order work and **forwards** for pre-order work:

            ```python
            order, parent = [0], {0: -1}
            for u in order:                     # list grows while we iterate
                for v in adj[u]:
                    if v != parent[u]:
                        parent[v] = u
                        order.append(v)
            for u in reversed(order):           # children before parents
                ...                             # combine children's results into u
            ```

            Use it when: "maximise or minimise over choices on a tree", "an answer for every node", or a tree that may be a long chain.
        """),
        interview=[
            card("Pick nodes from a binary tree to maximise their sum, with no chosen node adjacent to another chosen node.",
                 "Each node returns (take, skip): take = val + skip(left) + skip(right); skip = max(left pair) + max(right pair). Answer max at the root. O(n) time, O(h) stack.",
                 twists=["Why is 'sum of even levels vs odd levels' wrong? Give a chain that breaks it.", "Can you do it with memoisation instead? What would you key on?"], trap=True),
            card("Fewest cameras to watch every node, where a camera covers its node, parent and children.",
                 "Post-order with three states: not covered, has camera, covered. A not-covered child forces a camera; a camera child covers you; otherwise report not covered. Add one if the root is not covered. O(n).",
                 twists=["Why should a leaf never get a camera?"]),
            card("For every node in a tree, return the sum of distances to all other nodes.",
                 "Rerooting: root at 0, compute subtree sizes and ans[0] = sum of depths; then for each child c of p, ans[c] = ans[p] − size[c] + (n − size[c]). Two passes, O(n).",
                 twists=["Why is running BFS from each node too slow for n = 10⁵?", "Which other 'answer for every root' problems use the same trick?"]),
            card("What does each node return in a 'longest path anywhere' tree problem?",
                 "The best single downward branch, because a parent can extend only one branch. The node also combines its two best branches into a candidate for the global answer.",
                 twists=["What changes if the path must have all equal values?"]),
            card("Your tree DP is correct but crashes on a chain of 10⁶ nodes. What do you do?",
                 "Remove recursion: build a parent-first order with BFS (or an explicit stack), then process it in reverse for post-order combines. In Java you can also run on a Thread with a bigger stack; in Python, raising the recursion limit is fragile.",
                 twists=["Does the iterative version change the time complexity?"]),
        ],
        checks=[
            predict("""
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def rob(n):
                    if n is None:
                        return (0, 0)
                    lt, ls = rob(n.left)
                    rt, rs = rob(n.right)
                    return (n.val + ls + rs, max(lt, ls) + max(rt, rs))

                root = N(6, N(2, N(9), N(1)), N(3, None, N(4)))
                t = rob(root)
                print(max(t), t)
                """, ["20 (20, 14)", "14 (20, 14)", "20 (14, 20)", "25 (20, 14)"], 0,
                    "Taking 6 forces skipping 2 and 3, and their children 9, 1, 4 are free: 6 + 9 + 1 + 4 = 20. Skipping the root gives at most 10 + 4 = 14."),
            predict("""
                class N:
                    def __init__(self, l=None, r=None):
                        self.left, self.right = l, r

                def cameras(root):
                    count = 0
                    def go(n):
                        nonlocal count
                        if n is None:
                            return 2
                        l, r = go(n.left), go(n.right)
                        if l == 0 or r == 0:
                            count += 1
                            return 1
                        return 2 if (l == 1 or r == 1) else 0
                    if go(root) == 0:
                        count += 1
                    return count

                perfect = N(N(N(), N()), N(N(), N()))
                chain = N(N(N(N(N(N(N()))))))
                print(cameras(perfect), cameras(chain))
                """, ["2 3", "3 3", "2 2", "1 3"], 0,
                    "In the 7-node perfect tree, cameras on the two middle nodes cover everything. A 7-node chain needs cameras at nodes 6 and 3 plus one for the uncovered root."),
            predict("""
                n = 6
                adj = {i: [] for i in range(n)}
                for u, v in [(0, 1), (0, 2), (2, 3), (2, 4), (4, 5)]:
                    adj[u].append(v); adj[v].append(u)
                order, par = [0], {0: -1}
                for u in order:
                    for v in adj[u]:
                        if v != par[u]:
                            par[v] = u; order.append(v)
                size, depth = [1] * n, [0] * n
                for u in order[1:]:
                    depth[u] = depth[par[u]] + 1
                for u in reversed(order[1:]):
                    size[par[u]] += size[u]
                ans = [0] * n
                ans[0] = sum(depth)
                for u in order[1:]:
                    ans[u] = ans[par[u]] - size[u] + (n - size[u])
                print(ans[0], ans[2], min(range(n), key=lambda i: ans[i]))
                """, ["9 7 2", "9 11 0", "7 9 2", "9 7 0"], 0,
                    "From 0 the depths sum to 9. Moving to 2 brings its 4 subtree nodes closer and pushes 2 away: 9 − 4 + 2 = 7, the smallest, so node 2 is the best meeting point."),
            review("An AI solved 'max sum, no two adjacent nodes' like this. Which tree breaks it?", """
                from collections import deque

                def best(root):
                    sums, q, depth = [0, 0], deque([(root, 0)]), 0
                    while q:
                        n, d = q.popleft()
                        sums[d % 2] += n.val
                        for c in (n.left, n.right):
                            if c: q.append((c, d + 1))
                    return max(sums)
                """, ["A chain 4 → 1 → 1 → 4: the best is 8 (both 4s), but it returns 5", "A single node", "A perfect tree of equal values", "Nothing is wrong"], 0,
                     "Alternating levels is one valid choice, not the best. The DP can skip two levels in a row; this can't."),
            review("An AI wrote the rerooting step for 'sum of distances'. What's wrong?", """
                # size[c]: nodes in c's subtree when rooted at 0
                for c in order[1:]:
                    p = parent[c]
                    ans[c] = ans[p] + size[c] - (n - size[c])
                """, ["The signs are flipped: c's subtree gets closer (−size[c]) and the rest farther (+(n − size[c]))",
                      "It should loop over reversed(order)", "size[c] should be size[p]", "Nothing is wrong"], 0,
                     "Moving the root from p to c shortens the path to every node under c by 1 and lengthens it for everyone else."),
            fill("Fill in the take value so the best non-adjacent sum prints `8`.", """
                class N:
                    def __init__(self, v, l=None, r=None):
                        self.val, self.left, self.right = v, l, r

                def rob(n):
                    if n is None:
                        return (0, 0)
                    lt, ls = rob(n.left)
                    rt, rs = rob(n.right)
                    take = ____
                    skip = max(lt, ls) + max(rt, rs)
                    return (take, skip)

                print(max(rob(N(4, N(1, N(1, N(4)))))))
                """, ["n.val + ls + rs", "n.val + lt + rt", "n.val + max(lt, ls) + max(rt, rs)", "n.val"], 0,
                 "If this node is taken, both children must be skipped, so use their skip values.", expect="8"),
            fill("Fill in the rerooting formula so the sums of distances print `[3, 5, 5, 5]` for a star centred at 0.", """
                n = 4
                kids = {0: [1, 2, 3], 1: [], 2: [], 3: []}
                size = {0: 4, 1: 1, 2: 1, 3: 1}
                ans = {0: 3}
                for c in kids[0]:
                    ans[c] = ____
                print([ans[i] for i in range(n)])
                """, ["ans[0] - size[c] + (n - size[c])", "ans[0] + size[c] - (n - size[c])", "ans[0] + size[c]", "n - size[c]"], 0,
                 "A leaf of the star: its own subtree (1 node) gets 1 closer, the other 3 get 1 farther: 3 − 1 + 3 = 5.", expect="[3, 5, 5, 5]"),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                vector<vector<int>> g;
                vector<long long> val;
                pair<long long, long long> dfs(int u, int p) {   // {take, skip}
                    long long take = val[u], skip = 0;
                    for (int v : g[u]) if (v != p) {
                        auto [t, s] = dfs(v, u);
                        take += s;
                        skip += max(t, s);
                    }
                    return {take, skip};
                }
                int main() {
                    val = {3, 2, 5, 10, 1};
                    g.assign(5, {});
                    for (auto [a, b] : vector<pair<int, int>>{{0, 1}, {0, 2}, {1, 3}, {1, 4}}) { g[a].push_back(b); g[b].push_back(a); }
                    auto [t, s] = dfs(0, -1);
                    cout << t << " " << s << " " << max(t, s);
                }
                """, ["14 16 16", "16 14 16", "14 16 14", "21 16 21"], 0,
                    "Node 1 prefers skipping itself (10 + 1 = 11). Taking the root gives 3 + 11 = 14; skipping it gives 11 + 5 = 16.", lang="cpp"),
            predict("""
                int[] par = {-1, 0, 0, 1, 1, 2};
                int n = par.length;
                List<List<Integer>> kids = new ArrayList<>();
                for (int i = 0; i < n; i++) kids.add(new ArrayList<>());
                for (int i = 1; i < n; i++) kids.get(par[i]).add(i);
                List<Integer> order = new ArrayList<>(List.of(0));
                for (int i = 0; i < order.size(); i++) order.addAll(kids.get(order.get(i)));
                int[] size = new int[n];
                Arrays.fill(size, 1);
                for (int i = n - 1; i > 0; i--) size[par[order.get(i)]] += size[order.get(i)];
                System.out.println(Arrays.toString(size));
                """, ["[6, 3, 2, 1, 1, 1]", "[1, 1, 1, 1, 1, 6]", "[6, 2, 3, 1, 1, 1]", "[5, 2, 1, 0, 0, 0]"], 0,
                    "Walking the BFS order backwards adds every child into its parent before the parent is used: no recursion at all.", lang="java"),
            order("Put the lines in order: subtree totals without recursion. It prints `[10, 6, 3, 4]`.", [
                "kids, val = {0: [1, 2], 1: [3], 2: [], 3: []}, [1, 2, 3, 4]",
                "order, total = [0], val[:]",
                "for u in order: order.extend(kids[u])",
                "for u in reversed(order):",
                "    for c in kids[u]: total[u] += total[c]",
                "print(total)",
            ], "Build the parent-first order, then walk it backwards so each child's total is final before its parent adds it.",
                expect="[10, 6, 3, 4]"),
            scenario("An HR tool must pick employees for an offsite to maximise total 'team spirit' scores, but nobody may attend with their direct manager. There are 10⁵ employees and the org chart can be very deep. What's your plan?",
                     ["Tree DP returning (take, skip) per person, processed in reverse BFS order so deep chains don't overflow",
                      "Greedy: invite the highest scores first and skip their managers", "Try all subsets", "Invite every other level of the org chart"], 0,
                     "It's a maximum-weight independent set on a tree: O(n) with two states per node. Reverse BFS order replaces recursion."),
            concept("Why is rerooting O(n) rather than O(n²) for 'an answer for every node'?",
                    ["Each answer is derived from its parent's in O(1) using precomputed subtree sizes", "It caches every BFS",
                     "It only computes answers for leaves", "It sorts nodes by degree first"], 0,
                    "One post-order pass for sizes and the root's answer, one pre-order pass that shifts the root across each edge."),
        ],
        hook=hook(
            "A district election count: every polling booth sends its total to the ward, wards send to the constituency, and the result is known without recounting any ballot. Rerooting is asking 'what if the counting centre moved next door?' and adjusting the totals instead of recounting.",
            "Children report a small summary; parents combine. To move the root, adjust, don't recompute.",
        ),
    ),

]

MEDIA = {
    "algo-tree-basics": [
        diagram(
            "One tree, four orders",
            "Root 1, children 2 and 3, and 2 has children 4 and 5. Preorder 1 2 4 5 3, inorder 4 2 5 1 3, "
            "postorder 4 5 2 3 1, level order [1] [2 3] [4 5]. Height is 3 nodes (2 edges); node 4 has depth 2.",
            [
                box("n1", "1", 2, 0, "depth 0 · root", "accent"),
                box("n2", "2", 1, 1, "depth 1", "object"),
                box("n3", "3", 3, 1, "depth 1 · leaf", "plain"),
                box("n4", "4", 0, 2, "depth 2 · leaf", "plain"),
                box("n5", "5", 2, 2, "depth 2 · leaf", "plain"),
            ],
            [arrow("n1", "n2", "left"), arrow("n1", "n3", "right"), arrow("n2", "n4", "left"), arrow("n2", "n5", "right")],
        ),
    ],
    "algo-tree-bst": [
        diagram(
            "Deleting a node with two children",
            "To delete 50, go right once and then left as far as possible: 60 is the inorder successor. "
            "Copy 60 into the root, then delete the old 60, which has no left child.",
            [
                box("r", "50 → becomes 60", 2, 0, "node to delete", "accent"),
                box("l", "30", 1, 1, "left subtree < 50", "object"),
                box("rr", "70", 3, 1, "go right once", "object"),
                box("s", "60", 2, 2, "then left: successor", "name"),
                box("x", "80", 4, 2, None, "plain"),
                box("l1", "20", 0, 2, None, "plain"),
            ],
            [arrow("r", "l"), arrow("r", "rr"), arrow("rr", "s", "left"), arrow("rr", "x"), arrow("l", "l1"),
             arrow("s", "r", "copy value up", True)],
        ),
    ],
    "algo-tree-problems": [
        diagram(
            "Max path sum: score the bend, return one branch",
            "Each node scores val + left gain + right gain as a candidate, but hands its parent only val + the better branch, "
            "because a path can't fork. Negative gains are clamped to 0.",
            [
                box("root", "-3", 2, 0, "scores 10 − 3 + 5 = 12", "accent"),
                box("a", "4", 1, 1, "returns 4 + 6 = 10", "object"),
                box("b", "5", 3, 1, "returns 5", "object"),
                box("a1", "-1", 0, 2, "gain clamped to 0", "muted"),
                box("a2", "6", 2, 2, "returns 6", "plain"),
                box("b1", "-8", 4, 2, "gain clamped to 0", "muted"),
            ],
            [arrow("a2", "a", "6"), arrow("a1", "a", "0", True), arrow("a", "root", "10"), arrow("b", "root", "5"),
             arrow("b1", "b", "0", True)],
        ),
    ],
    "algo-tree-nary": [
        diagram(
            "Parent array to children lists",
            "par = [-1, 0, 0, 1, 1, 3]. One pass files each node under its parent; the -1 entry is the root. "
            "Then any traversal runs top-down in O(n).",
            [
                box("p", "par[]", 0, 0, "[-1, 0, 0, 1, 1, 3]", "name"),
                box("n0", "0", 2, 0, "root (par = -1)", "accent"),
                box("n1", "1", 1, 1, "kids [3, 4]", "object"),
                box("n2", "2", 3, 1, "kids []", "plain"),
                box("n3", "3", 0, 2, "kids [5]", "object"),
                box("n4", "4", 2, 2, "kids []", "plain"),
                box("n5", "5", 0, 3, "kids []", "plain"),
            ],
            [arrow("p", "n0", "one pass", True), arrow("n0", "n1"), arrow("n0", "n2"), arrow("n1", "n3"), arrow("n1", "n4"),
             arrow("n3", "n5")],
        ),
    ],
    "algo-tree-iterative": [
        diagram(
            "Morris traversal: a temporary thread",
            "At 4, the rightmost node of its left subtree is 3. Point 3's right at 4 and go left. When the walk "
            "comes back up the thread, remove it, visit 4, and go right. O(1) extra space.",
            [
                box("c", "4 (cur)", 2, 0, "has a left child", "accent"),
                box("l", "2", 1, 1, "go left", "object"),
                box("r", "6", 3, 1, None, "plain"),
                box("ll", "1", 0, 2, None, "plain"),
                box("pre", "3 (predecessor)", 2, 2, "rightmost of left", "name"),
            ],
            [arrow("c", "l"), arrow("c", "r"), arrow("l", "ll"), arrow("l", "pre"), arrow("pre", "c", "thread, removed later", True)],
        ),
    ],
    "algo-tree-dp": [
        diagram(
            "Rerooting across one edge",
            "Moving the root from p to child c: the size[c] nodes under c each get 1 closer, the other n − size[c] get 1 farther. "
            "So ans[c] = ans[p] − size[c] + (n − size[c]).",
            [
                box("p", "p (old root)", 1, 0, "ans[p] known", "object"),
                box("c", "c (new root)", 1, 1, "ans[c] = ?", "accent"),
                box("sub", "c's subtree", 0, 2, "size[c] nodes: −1 each", "name"),
                box("rest", "everyone else", 3, 0, "n − size[c]: +1 each", "muted"),
            ],
            [arrow("p", "c", "shift root"), arrow("c", "sub", "closer"), arrow("rest", "p", "farther", True)],
        ),
    ],
}
