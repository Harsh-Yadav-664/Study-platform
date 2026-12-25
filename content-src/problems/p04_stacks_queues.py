"""Stacks, queues and deques: original problems for the LogicForge problem bank."""
from __future__ import annotations

import random
import textwrap

from plib import code, problem

# Java programs below share this small whitespace token reader.
JREADER = r"""
static String[] tok;
static int tp = 0;

static void readAll() throws IOException {
    String all = new String(System.in.readAllBytes()).trim();
    tok = all.isEmpty() ? new String[0] : all.split("\\s+");
}

static String next() { return tok[tp++]; }
static int nextInt() { return Integer.parseInt(tok[tp++]); }
static long nextLong() { return Long.parseLong(tok[tp++]); }
"""

_INDENT = {"python": "", "cpp": "", "java": "    "}


def _prog(template: str, func: str, indent: str) -> str:
    t = code(template)
    t = t.replace("    @@READER@@\n", textwrap.indent(code(JREADER), "    "))
    key = indent + "@@FUNC@@\n"
    assert key in t, "template needs an @@FUNC@@ line"
    return t.replace(key, textwrap.indent(code(func), indent))


def P(tpl: dict, stub: dict, sol: dict, **kw) -> dict:
    starter = {k: _prog(tpl[k], stub[k], _INDENT[k]) for k in tpl}
    solution = {k: _prog(tpl[k], sol[k], _INDENT[k]) for k in tpl}
    return problem(starter=starter, solution=solution, track="dsa", **kw)


# ---------------------------------------------------------------- big inputs (fixed seeds)

def _brackets_big():
    rnd = random.Random(401)
    deep = "(" * 50_000 + ")" * 50_000
    pairs = {"(": ")", "[": "]", "{": "}"}
    out, st = [], []
    while len(out) < 99_000:
        if st and (rnd.random() < 0.5 or len(st) > 3000):
            out.append(pairs[st.pop()])
        else:
            c = rnd.choice("([{")
            st.append(c)
            out.append(c)
    while st:
        out.append(pairs[st.pop()])
    broken = out[:]
    i = len(broken) - 2
    while broken[i] not in ")]}":
        i -= 1
    broken[i] = {")": "]", "]": "}", "}": ")"}[broken[i]]
    return [deep, "".join(broken)]


def _minstack_big():
    rnd = random.Random(402)
    lines, size = [], 0
    for _ in range(20_000):
        r = rnd.random()
        if size == 0 or r < 0.45:
            lines.append(f"push {rnd.randint(-10**6, 10**6)}")
            size += 1
        elif r < 0.6:
            lines.append("pop")
            size -= 1
        elif r < 0.8:
            lines.append("min")
        else:
            lines.append("top")
    return [f"{len(lines)}\n" + "\n".join(lines)]


def _rpn_big():
    rnd = random.Random(403)
    lim = 10**15
    toks, st = [], []
    while len(toks) < 49_000:
        if len(st) < 2 or rnd.random() < 0.5:
            v = rnd.randint(-1000, 1000)
            st.append(v)
            toks.append(str(v))
            continue
        b, a = st.pop(), st.pop()
        r = rnd.random()
        if r < 0.25 and abs(a * b) <= lim:
            op, v = "*", a * b
        elif r < 0.45 and b != 0:
            q = abs(a) // abs(b)
            op, v = "/", (q if (a < 0) == (b < 0) else -q)
        elif abs(a + b) <= abs(a - b):
            op, v = "+", a + b
        else:
            op, v = "-", a - b
        st.append(v)
        toks.append(op)
    while len(st) > 1:
        b, a = st.pop(), st.pop()
        if abs(a + b) <= abs(a - b):
            st.append(a + b)
            toks.append("+")
        else:
            st.append(a - b)
            toks.append("-")
    return [f"{len(toks)}\n{' '.join(toks)}"]


def _warmer_big():
    rnd = random.Random(404)
    n = 40_000
    desc = sorted((rnd.randint(0, 99_999) for _ in range(n)), reverse=True)
    mixed = [rnd.randint(-999, 999) for _ in range(n)]
    return [f"{n}\n{' '.join(map(str, desc))}", f"{n}\n{' '.join(map(str, mixed))}"]


def _circular_big():
    rnd = random.Random(405)
    n = 40_000
    a = sorted((rnd.randint(0, 99_999) for _ in range(n)), reverse=True)
    b = [rnd.randint(-999, 999) for _ in range(n)]
    return [f"{n}\n{' '.join(map(str, a))}", f"{n}\n{' '.join(map(str, b))}"]


def _hist_big():
    rnd = random.Random(406)
    n = 50_000
    a = [rnd.randint(0, 9999) for _ in range(n)]
    m = 40_000
    b = list(range(1, m + 1))
    return [f"{n}\n{' '.join(map(str, a))}", f"{m}\n{' '.join(map(str, b))}"]


def _robots_big():
    rnd = random.Random(407)
    n = 50_000
    a = [rnd.choice([-1, 1]) * rnd.randint(1, 999) for _ in range(n)]
    b = [rnd.randint(1, 999) for _ in range(n // 2)] + [-rnd.randint(1, 999) for _ in range(n // 2)]
    return [f"{n}\n{' '.join(map(str, a))}", f"{n}\n{' '.join(map(str, b))}"]


def _path_big():
    rnd = random.Random(408)
    parts = []
    while sum(len(p) + 1 for p in parts) < 100_000:
        r = rnd.random()
        if r < 0.25:
            parts.append("..")
        elif r < 0.35:
            parts.append(".")
        elif r < 0.4:
            parts.append("")
        else:
            parts.append("".join(rnd.choice("abcxyz_.0123") for _ in range(rnd.randint(1, 6))))
    return ["/" + "/".join(parts)]


def _window_big():
    rnd = random.Random(409)
    n = 50_000
    a = [rnd.randint(0, 9999) for _ in range(n)]
    b = list(range(n, 0, -1))
    return [f"{n} 25000\n{' '.join(map(str, a))}", f"{n} 1000\n{' '.join(map(str, b))}"]


def _queue_big():
    rnd = random.Random(410)
    lines = []
    for _ in range(20_000):
        r = rnd.random()
        if r < 0.5:
            lines.append(f"add {rnd.randint(0, 10**6)}")
        elif r < 0.8:
            lines.append("serve")
        else:
            lines.append("front")
    return [f"{len(lines)}\n" + "\n".join(lines)]


# ---------------------------------------------------------------- shared templates

_OPS_PY = r"""
import sys


@@FUNC@@


def main() -> None:
    data = sys.stdin.read().split()
    q = int(data[0])
    ops: list[tuple[str, int]] = []
    k = 1
    for _ in range(q):
        cmd = data[k]
        k += 1
        val = 0
        if cmd in ("push", "add"):
            val = int(data[k])
            k += 1
        ops.append((cmd, val))
    out = run_ops(ops)
    sys.stdout.write("\n".join(map(str, out)) + ("\n" if out else ""))


main()
"""

_OPS_CPP = r"""
#include <bits/stdc++.h>
using namespace std;

@@FUNC@@

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int q;
    cin >> q;
    vector<pair<string, long long>> ops(q);
    for (auto& [cmd, val] : ops) {
        cin >> cmd;
        val = 0;
        if (cmd == "push" || cmd == "add") cin >> val;
    }
    string out;
    for (long long x : runOps(ops)) out += to_string(x) + '\n';
    cout << out;
}
"""

_OPS_JAVA = r"""
import java.io.*;
import java.util.*;

public class Main {
    @@FUNC@@

    @@READER@@

    public static void main(String[] args) throws IOException {
        readAll();
        int q = nextInt();
        String[] cmd = new String[q];
        long[] val = new long[q];
        for (int i = 0; i < q; i++) {
            cmd[i] = next();
            if (cmd[i].equals("push") || cmd[i].equals("add")) val[i] = nextLong();
        }
        StringBuilder sb = new StringBuilder();
        for (long x : runOps(cmd, val)) sb.append(x).append('\n');
        System.out.print(sb);
    }
}
"""

# n, then n integers -> a list of integers printed space-separated.
_LIST_PY = r"""
import sys


@@FUNC@@


def main() -> None:
    data = sys.stdin.read().split()
    n = int(data[0])
    a = [int(x) for x in data[1 : 1 + n]]
    print(" ".join(map(str, FNAME(a))))


main()
"""

_LIST_CPP = r"""
#include <bits/stdc++.h>
using namespace std;

@@FUNC@@

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    vector<long long> res = FNAME(a);
    string out;
    for (size_t i = 0; i < res.size(); i++) {
        if (i) out += ' ';
        out += to_string(res[i]);
    }
    cout << out << '\n';
}
"""

_LIST_JAVA = r"""
import java.io.*;
import java.util.*;

public class Main {
    @@FUNC@@

    @@READER@@

    public static void main(String[] args) throws IOException {
        readAll();
        int n = nextInt();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = nextLong();
        long[] res = FNAME(a);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < res.length; i++) {
            if (i > 0) sb.append(' ');
            sb.append(res[i]);
        }
        System.out.println(sb);
    }
}
"""


def _list_tpl(py_name: str, c_name: str) -> dict:
    return {
        "python": _LIST_PY.replace("FNAME", py_name),
        "cpp": _LIST_CPP.replace("FNAME", c_name),
        "java": _LIST_JAVA.replace("FNAME", c_name),
    }


PROBLEMS = [
    # ------------------------------------------------------------------ 1
    P(
        id="bracket-sequence-balanced",
        title="Do the brackets close properly?",
        difficulty="easy",
        patterns=["stack", "strings"],
        related=["algo-sq-basics"],
        statement="""
            Riya is writing a tiny code editor. Before saving a file, it checks the brackets. A string of brackets
            is **balanced** when every opening bracket `(`, `[` or `{` is closed later by the bracket of the same
            kind, and pairs never cross: `([])` is fine, `([)]` is not.

            Given a string made only of the six characters `()[]{}`, print `YES` if it is balanced and `NO` if not.
        """,
        input_format="One line with the string `s` (no spaces).",
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ |s| ≤ 10^5", "s has only the characters ( ) [ ] { }"],
        hints=[
            "The bracket that must close next is always the most recent one still open.",
            "\"Most recent first\" is exactly what a stack gives you.",
            "Push openers. On a closer, the top of the stack must be its partner; pop it. At the end the stack must be empty.",
        ],
        approach="""
            Read the string left to right and keep a **stack** of brackets that are still open. An opening bracket is
            pushed. A closing bracket must match the bracket on top of the stack, because that is the latest one
            opened and nothing inside it may stay open. If the stack is empty, or the top is a different kind, the
            string is not balanced. Otherwise pop it.

            After the last character the stack must be empty, or some brackets were never closed (`((` fails this
            way).

            Each character is pushed and popped at most once: **O(n) time, O(n) space**. Two traps: forgetting the
            final empty check, and reading `.top()` / `peek()` on an empty stack when the string starts with a
            closer like `)(`.
        """,
        complexity="O(n) time, O(n) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    s = sys.stdin.read().split()[0]
                    print("YES" if is_balanced(s) else "NO")


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string s;
                    cin >> s;
                    cout << (isBalanced(s) ? "YES" : "NO") << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        String s = br.readLine().trim();
                        System.out.println(isBalanced(s) ? "YES" : "NO");
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def is_balanced(s: str) -> bool:
                    # Return True if every bracket in s is closed in the right order.
                    return False
            """,
            "cpp": r"""
                // Return true if every bracket in s is closed in the right order.
                bool isBalanced(const string& s) {
                    return false;
                }
            """,
            "java": r"""
                // Return true if every bracket in s is closed in the right order.
                static boolean isBalanced(String s) {
                    return false;
                }
            """,
        },
        sol={
            "python": r"""
                def is_balanced(s: str) -> bool:
                    partner = {")": "(", "]": "[", "}": "{"}
                    stack: list[str] = []
                    for ch in s:
                        if ch in partner:
                            if not stack or stack[-1] != partner[ch]:
                                return False
                            stack.pop()
                        else:
                            stack.append(ch)
                    return not stack
            """,
            "cpp": r"""
                bool isBalanced(const string& s) {
                    vector<char> st;
                    st.reserve(s.size());
                    for (char c : s) {
                        if (c == '(' || c == '[' || c == '{') {
                            st.push_back(c);
                        } else {
                            char open = c == ')' ? '(' : c == ']' ? '[' : '{';
                            if (st.empty() || st.back() != open) return false;
                            st.pop_back();
                        }
                    }
                    return st.empty();
                }
            """,
            "java": r"""
                static boolean isBalanced(String s) {
                    char[] st = new char[s.length()];
                    int top = 0;
                    for (int i = 0; i < s.length(); i++) {
                        char c = s.charAt(i);
                        if (c == '(' || c == '[' || c == '{') {
                            st[top++] = c;
                        } else {
                            char open = c == ')' ? '(' : c == ']' ? '[' : '{';
                            if (top == 0 || st[top - 1] != open) return false;
                            top--;
                        }
                    }
                    return top == 0;
                }
            """,
        },
        tests=["{[()()]}", "([)]", "(", ")(", "[]{}()", "((((", "}", "{[]}[{()}]", "(]", "[[[]]](){"],
        big=_brackets_big,
    ),
    # ------------------------------------------------------------------ 2
    P(
        id="stack-with-running-minimum",
        title="A stack that always knows its lightest box",
        difficulty="easy",
        patterns=["stack", "design"],
        related=["algo-sq-basics"],
        statement="""
            A warehouse stacks boxes one on top of another. Each box has a weight (it can be negative: some boxes
            are helium-filled display props). The software must support four commands, each in O(1):

            - `push x`: put a box of weight `x` on top,
            - `pop`: remove the top box,
            - `top`: print the weight of the top box,
            - `min`: print the smallest weight among all boxes in the stack right now.

            `pop`, `top` and `min` are only given when the stack is not empty. Process the commands in order.
        """,
        input_format="""
            The first line has `q`. Each of the next `q` lines has one command: `push x`, `pop`, `top` or `min`.
        """,
        output_format="For every `top` and `min` command, print its answer on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "-10^9 ≤ x ≤ 10^9", "pop, top and min only come when the stack is non-empty"],
        hints=[
            "Scanning the whole stack for `min` is O(n) per query. What could you store when a box is pushed?",
            "The minimum of the stack only depends on the boxes below and including the top one.",
            "Store each box together with the minimum of everything up to and including it. `min` reads the top pair.",
        ],
        approach="""
            The trick is to remember, for each box, **the minimum of the stack at the moment it was pushed**. Store
            pairs `(weight, min_so_far)`, where `min_so_far = min(weight, min_so_far of the box below)`.

            Why it works: the stack only changes at the top. After any number of pops, the box now on top still has
            the exact minimum of everything beneath it, because nothing beneath it changed since it was pushed. So
            `min` just reads the top pair's second value, and `pop` needs no fixing up.

            Every command is **O(1) time**, and the extra space is one number per box, **O(n)** overall. A common trap
            is keeping one global "current minimum": after popping the smallest box you can't recover the next
            smallest without rescanning. Duplicates of the minimum are handled for free by the pair idea.
        """,
        complexity="O(1) per command, O(n) space",
        tpl={"python": _OPS_PY, "cpp": _OPS_CPP, "java": _OPS_JAVA},
        stub={
            "python": r"""
                def run_ops(ops: list[tuple[str, int]]) -> list[int]:
                    # ops[i] is (command, x); x is only used by "push". Return the answers to "top" and "min" in order.
                    return []
            """,
            "cpp": r"""
                // ops[i] is {command, x}; x is only used by "push". Return the answers to "top" and "min" in order.
                vector<long long> runOps(const vector<pair<string, long long>>& ops) {
                    return {};
                }
            """,
            "java": r"""
                // cmd[i] is the command, val[i] its x (only used by "push"). Return the answers to "top" and "min" in order.
                static List<Long> runOps(String[] cmd, long[] val) {
                    return new ArrayList<>();
                }
            """,
        },
        sol={
            "python": r"""
                def run_ops(ops: list[tuple[str, int]]) -> list[int]:
                    stack: list[tuple[int, int]] = []  # (weight, minimum up to here)
                    out: list[int] = []
                    for cmd, x in ops:
                        if cmd == "push":
                            stack.append((x, min(x, stack[-1][1]) if stack else x))
                        elif cmd == "pop":
                            stack.pop()
                        elif cmd == "top":
                            out.append(stack[-1][0])
                        else:
                            out.append(stack[-1][1])
                    return out
            """,
            "cpp": r"""
                vector<long long> runOps(const vector<pair<string, long long>>& ops) {
                    vector<pair<long long, long long>> st;  // (weight, minimum up to here)
                    vector<long long> out;
                    for (const auto& [cmd, x] : ops) {
                        if (cmd == "push") {
                            st.push_back({x, st.empty() ? x : min(x, st.back().second)});
                        } else if (cmd == "pop") {
                            st.pop_back();
                        } else if (cmd == "top") {
                            out.push_back(st.back().first);
                        } else {
                            out.push_back(st.back().second);
                        }
                    }
                    return out;
                }
            """,
            "java": r"""
                static List<Long> runOps(String[] cmd, long[] val) {
                    long[] w = new long[cmd.length];
                    long[] mn = new long[cmd.length];
                    int top = 0;
                    List<Long> out = new ArrayList<>();
                    for (int i = 0; i < cmd.length; i++) {
                        switch (cmd[i]) {
                            case "push" -> {
                                w[top] = val[i];
                                mn[top] = top == 0 ? val[i] : Math.min(val[i], mn[top - 1]);
                                top++;
                            }
                            case "pop" -> top--;
                            case "top" -> out.add(w[top - 1]);
                            default -> out.add(mn[top - 1]);
                        }
                    }
                    return out;
                }
            """,
        },
        tests=[
            "7\npush 5\npush 3\nmin\npush 7\ntop\npop\nmin",
            "8\npush 2\npush 2\npush 1\nmin\npop\nmin\npop\nmin",
            "2\npush -4\nmin",
            "3\npush 10\ntop\nmin",
            "9\npush 8\npush 6\npush 9\npop\npop\nmin\npush -1\nmin\ntop",
            "10\npush 1000000000\npush -1000000000\nmin\npop\nmin\npush 0\nmin\npop\npop\npush 5",
            "6\npush 3\npush 4\npush 5\nmin\ntop\nmin",
            "8\npush 7\npop\npush 9\nmin\npush 8\nmin\npop\ntop",
        ],
        big=_minstack_big,
    ),
    # ------------------------------------------------------------------ 3
    P(
        id="postfix-calculator-value",
        title="Calculator that needs no brackets",
        difficulty="medium",
        patterns=["stack", "math"],
        related=["algo-sq-parsing", "algo-sq-basics"],
        statement="""
            An old shop calculator takes expressions in **postfix** form: the operator comes after its two operands.
            `3 4 +` means `3 + 4`, and `3 4 + 2 *` means `(3 + 4) * 2`. No brackets are ever needed.

            Given a valid postfix expression with integers and the operators `+`, `-`, `*`, `/`, print its value.
            Division is integer division that **truncates toward zero** (so `-7 / 2` is `-3`). For `a b -` the
            result is `a - b`, and for `a b /` it is `a / b`.
        """,
        input_format="""
            The first line has `n`, the number of tokens. The second line has the `n` tokens separated by spaces.
            A token is an integer (possibly negative, like `-12`) or one of `+ - * /`.
        """,
        output_format="Print the value of the expression.",
        constraints=[
            "1 ≤ n ≤ 5·10^4",
            "every number in the input has absolute value ≤ 1000",
            "the expression is valid, never divides by zero, and every intermediate value has absolute value ≤ 10^15",
        ],
        hints=[
            "When you meet an operator, which two values does it use?",
            "Keep the numbers waiting for an operator on a stack. An operator pops two and pushes one.",
            "Pop `b` first, then `a`, and push `a op b`. In Python, `//` floors, so build truncation from `abs` values.",
        ],
        approach="""
            Use a **stack of values**. A number is pushed. An operator pops the top two values: the first pop is the
            *right* operand `b`, the second is the *left* operand `a`. Push `a op b`. When the tokens run out, the
            only value left on the stack is the answer.

            This is correct because in postfix form the two operands of an operator are always the two most recent
            complete sub-expressions, which are exactly the top two stack entries.

            **O(n) time, O(n) space.** Traps: popping in the wrong order (`a - b` vs `b - a`); treating `-5` as the
            minus operator (only the single character `-` is an operator); and division. C++ and Java truncate toward
            zero already, but Python's `//` rounds down, so `-7 // 2` is `-4`. Compute `abs(a) // abs(b)` and flip the
            sign when exactly one operand is negative. Use 64-bit integers in C++ and Java.
        """,
        complexity="O(n) time, O(n) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    print(evaluate(data[1 : 1 + n]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<string> tokens(n);
                    for (auto& t : tokens) cin >> t;
                    cout << evaluate(tokens) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        String[] tokens = new String[n];
                        for (int i = 0; i < n; i++) tokens[i] = next();
                        System.out.println(evaluate(tokens));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def evaluate(tokens: list[str]) -> int:
                    # Return the value of the postfix expression (division truncates toward zero).
                    return 0
            """,
            "cpp": r"""
                // Return the value of the postfix expression (division truncates toward zero).
                long long evaluate(const vector<string>& tokens) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the value of the postfix expression (division truncates toward zero).
                static long evaluate(String[] tokens) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def evaluate(tokens: list[str]) -> int:
                    stack: list[int] = []
                    for t in tokens:
                        if t in ("+", "-", "*", "/"):
                            b = stack.pop()
                            a = stack.pop()
                            if t == "+":
                                stack.append(a + b)
                            elif t == "-":
                                stack.append(a - b)
                            elif t == "*":
                                stack.append(a * b)
                            else:
                                q = abs(a) // abs(b)
                                stack.append(q if (a < 0) == (b < 0) else -q)
                        else:
                            stack.append(int(t))
                    return stack[-1]
            """,
            "cpp": r"""
                long long evaluate(const vector<string>& tokens) {
                    vector<long long> st;
                    for (const string& t : tokens) {
                        if (t.size() == 1 && string("+-*/").find(t[0]) != string::npos) {
                            long long b = st.back(); st.pop_back();
                            long long a = st.back(); st.pop_back();
                            if (t[0] == '+') st.push_back(a + b);
                            else if (t[0] == '-') st.push_back(a - b);
                            else if (t[0] == '*') st.push_back(a * b);
                            else st.push_back(a / b);
                        } else {
                            st.push_back(stoll(t));
                        }
                    }
                    return st.back();
                }
            """,
            "java": r"""
                static long evaluate(String[] tokens) {
                    long[] st = new long[tokens.length];
                    int top = 0;
                    for (String t : tokens) {
                        if (t.length() == 1 && "+-*/".indexOf(t.charAt(0)) >= 0) {
                            long b = st[--top];
                            long a = st[--top];
                            switch (t.charAt(0)) {
                                case '+' -> st[top++] = a + b;
                                case '-' -> st[top++] = a - b;
                                case '*' -> st[top++] = a * b;
                                default -> st[top++] = a / b;
                            }
                        } else {
                            st[top++] = Long.parseLong(t);
                        }
                    }
                    return st[top - 1];
                }
            """,
        },
        tests=[
            "5\n3 4 + 2 *",
            "5\n-7 2 / 3 *",
            "1\n42",
            "1\n-8",
            "3\n5 9 -",
            "9\n2 3 4 * + 10 5 / -",
            "7\n15 7 1 1 + - /",
            "3\n-9 -2 /",
            "5\n1 3 / 5 +",
            "3\n0 5 /",
            "11\n1000 1000 * 1000 * 1000 * 1000 * 15 *",
        ],
        big=_rpn_big,
    ),
    # ------------------------------------------------------------------ 4
    P(
        id="wait-for-warmer-day",
        title="How long until a warmer day?",
        difficulty="medium",
        patterns=["stack", "monotonic-stack"],
        related=["algo-sq-monotonic"],
        statement="""
            A weather station in Shimla logs one temperature reading per day, in tenths of a degree. For every day,
            the station wants to know how many days you must wait to get a **strictly warmer** reading. If no later
            day is warmer, the answer for that day is `0`.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the readings in order.",
        output_format="Print `n` integers separated by spaces: the wait for each day.",
        constraints=["1 ≤ n ≤ 4·10^4", "-10^5 ≤ reading ≤ 10^5"],
        hints=[
            "Checking every later day for every day is O(n²): too slow when the readings keep falling.",
            "Keep the days that are still waiting for a warmer day. What order are their readings in?",
            "Keep a stack of waiting days with falling readings. A new warmer day pops (and answers) everything colder on top.",
        ],
        approach="""
            Walk the days left to right and keep a **stack of indices of days still waiting** for a warmer reading.
            The readings of these days never increase from bottom to top (a **monotonic stack**): if a warmer day
            arrived, it would already have answered the colder ones.

            On day `i`, while the stack's top day `j` has a reading strictly lower than day `i`, day `i` is the first
            warmer day for `j`: set `answer[j] = i - j` and pop. Then push `i`. Days left on the stack at the end
            get `0`.

            Each index is pushed and popped at most once, so the total work is **O(n)**, with O(n) space. Traps: using
            `≤` instead of `<` (an equal reading is not warmer), and storing readings instead of indices on the stack,
            which loses the distance.
        """,
        complexity="O(n) time, O(n) space",
        tpl=_list_tpl("wait_days", "waitDays"),
        stub={
            "python": r"""
                def wait_days(t: list[int]) -> list[int]:
                    # Return, for each day, how many days until a strictly warmer reading (0 if none).
                    return [0] * len(t)
            """,
            "cpp": r"""
                // Return, for each day, how many days until a strictly warmer reading (0 if none).
                vector<long long> waitDays(const vector<long long>& t) {
                    return vector<long long>(t.size(), 0);
                }
            """,
            "java": r"""
                // Return, for each day, how many days until a strictly warmer reading (0 if none).
                static long[] waitDays(long[] t) {
                    return new long[t.length];
                }
            """,
        },
        sol={
            "python": r"""
                def wait_days(t: list[int]) -> list[int]:
                    ans = [0] * len(t)
                    stack: list[int] = []  # indices still waiting, readings not increasing
                    for i, x in enumerate(t):
                        while stack and t[stack[-1]] < x:
                            j = stack.pop()
                            ans[j] = i - j
                        stack.append(i)
                    return ans
            """,
            "cpp": r"""
                vector<long long> waitDays(const vector<long long>& t) {
                    int n = t.size();
                    vector<long long> ans(n, 0);
                    vector<int> st;
                    for (int i = 0; i < n; i++) {
                        while (!st.empty() && t[st.back()] < t[i]) {
                            ans[st.back()] = i - st.back();
                            st.pop_back();
                        }
                        st.push_back(i);
                    }
                    return ans;
                }
            """,
            "java": r"""
                static long[] waitDays(long[] t) {
                    int n = t.length;
                    long[] ans = new long[n];
                    int[] st = new int[n];
                    int top = 0;
                    for (int i = 0; i < n; i++) {
                        while (top > 0 && t[st[top - 1]] < t[i]) {
                            int j = st[--top];
                            ans[j] = i - j;
                        }
                        st[top++] = i;
                    }
                    return ans;
                }
            """,
        },
        tests=[
            "6\n300 320 310 290 350 350",
            "5\n400 380 380 360 410",
            "1\n250",
            "4\n200 200 200 200",
            "5\n1 2 3 4 5",
            "5\n5 4 3 2 1",
            "5\n-50 -100 -30 -30 0",
            "7\n10 -10 20 -20 30 -30 40",
            "6\n100000 -100000 99999 -99999 100000 0",
        ],
        big=_warmer_big,
    ),
    # ------------------------------------------------------------------ 5
    P(
        id="next-taller-on-circular-track",
        title="Next taller tower around the ring",
        difficulty="medium",
        patterns=["stack", "monotonic-stack"],
        related=["algo-sq-monotonic"],
        statement="""
            `n` signal towers stand on a circular hill road, listed clockwise. Tower `i` has height `h[i]`. After the
            last tower the road comes back to the first one.

            For each tower, walk clockwise from it and find the **first tower that is strictly taller**. Print that
            tower's height, or `-1` if no tower on the whole ring is taller.
        """,
        input_format="The first line has `n`. The second line has the `n` heights in clockwise order.",
        output_format="Print `n` integers separated by spaces: the answer for each tower in input order.",
        constraints=["1 ≤ n ≤ 4·10^4", "-10^9 ≤ h[i] ≤ 10^9"],
        hints=[
            "Without the wrap-around this is the classic \"next greater element\" with a monotonic stack.",
            "How can you let towers near the end see towers near the start?",
            "Walk the indices twice (i from 0 to 2n-1, using i mod n). Only push during the first lap.",
        ],
        approach="""
            For a straight line, a **monotonic stack** of indices whose answer is still unknown solves it: when a taller
            value arrives, it answers every shorter index on top of the stack.

            For the ring, simulate walking around **twice**: loop `i` from `0` to `2n-1` and look at `h[i mod n]`. The
            second lap lets towers near the end find answers near the start. Push indices only in the first lap; in
            the second lap we only pop and answer. Anything still on the stack after both laps is (one of) the
            tallest towers and gets `-1`.

            Two laps are enough because the answer for any tower, if it exists, is fewer than `n` steps away. Each
            index is pushed and popped once: **O(n) time, O(n) space.** Traps: pushing in the second lap (fine but
            wasteful, and easy to get wrong), and printing the index instead of the height. Equal heights are not
            "taller".
        """,
        complexity="O(n) time, O(n) space",
        tpl=_list_tpl("next_taller", "nextTaller"),
        stub={
            "python": r"""
                def next_taller(h: list[int]) -> list[int]:
                    # Return, for each tower, the height of the first strictly taller tower clockwise (-1 if none).
                    return [-1] * len(h)
            """,
            "cpp": r"""
                // Return, for each tower, the height of the first strictly taller tower clockwise (-1 if none).
                vector<long long> nextTaller(const vector<long long>& h) {
                    return vector<long long>(h.size(), -1);
                }
            """,
            "java": r"""
                // Return, for each tower, the height of the first strictly taller tower clockwise (-1 if none).
                static long[] nextTaller(long[] h) {
                    long[] ans = new long[h.length];
                    Arrays.fill(ans, -1);
                    return ans;
                }
            """,
        },
        sol={
            "python": r"""
                def next_taller(h: list[int]) -> list[int]:
                    n = len(h)
                    ans = [-1] * n
                    stack: list[int] = []
                    for i in range(2 * n):
                        x = h[i % n]
                        while stack and h[stack[-1]] < x:
                            ans[stack.pop()] = x
                        if i < n:
                            stack.append(i)
                    return ans
            """,
            "cpp": r"""
                vector<long long> nextTaller(const vector<long long>& h) {
                    int n = h.size();
                    vector<long long> ans(n, -1);
                    vector<int> st;
                    for (int i = 0; i < 2 * n; i++) {
                        long long x = h[i % n];
                        while (!st.empty() && h[st.back()] < x) {
                            ans[st.back()] = x;
                            st.pop_back();
                        }
                        if (i < n) st.push_back(i);
                    }
                    return ans;
                }
            """,
            "java": r"""
                static long[] nextTaller(long[] h) {
                    int n = h.length;
                    long[] ans = new long[n];
                    Arrays.fill(ans, -1);
                    int[] st = new int[n];
                    int top = 0;
                    for (int i = 0; i < 2 * n; i++) {
                        long x = h[i % n];
                        while (top > 0 && h[st[top - 1]] < x) ans[st[--top]] = x;
                        if (i < n) st[top++] = i;
                    }
                    return ans;
                }
            """,
        },
        tests=[
            "5\n3 8 4 1 2",
            "4\n5 5 5 5",
            "1\n7",
            "3\n1 2 3",
            "3\n3 2 1",
            "6\n2 9 1 9 3 0",
            "5\n-5 -1 -9 -1 -3",
            "4\n1000000000 -1000000000 999999999 0",
            "7\n4 4 2 4 4 3 5",
        ],
        big=_circular_big,
    ),
    # ------------------------------------------------------------------ 6
    P(
        id="largest-rectangle-under-skyline",
        title="Biggest billboard under the skyline",
        difficulty="hard",
        patterns=["stack", "monotonic-stack"],
        related=["algo-sq-monotonic"],
        statement="""
            A street has `n` buildings side by side, each 1 unit wide; building `i` is `h[i]` units tall (an empty
            plot has height 0). An advertiser wants to paint one **axis-aligned rectangle** that lies completely on
            the building faces: it covers a block of consecutive buildings and must not be taller than the shortest
            building in that block.

            Print the largest possible area of such a rectangle.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the heights.",
        output_format="Print the largest area.",
        constraints=["1 ≤ n ≤ 5·10^4", "0 ≤ h[i] ≤ 10^9", "the answer can exceed 32-bit integers"],
        hints=[
            "The best rectangle is limited by its shortest building. Try making each building the shortest one.",
            "For building `i` as the shortest, the rectangle stretches left and right until it meets a building shorter than `h[i]`.",
            "A stack of indices with increasing heights finds, when an index is popped, both of its nearest shorter neighbours at once.",
        ],
        approach="""
            Every optimal rectangle has some shortest building `i`, and then it should stretch as wide as possible:
            from just after the nearest **shorter building on the left** to just before the nearest **shorter building
            on the right**. So the answer is the max over `i` of `h[i] × width(i)`.

            Find both neighbours in one pass with a **monotonic stack** of indices whose heights increase from bottom
            to top. When building `i` is lower than the top `j`, pop `j`: `i` is the first shorter building to its
            right, and the new top (or `-1` if empty) is the nearest one not taller to its left. Its width is
            `i - left - 1`. Add a sentinel height `0` after the last building so everything gets popped.

            Each index is pushed and popped once: **O(n) time, O(n) space**, versus O(n²) for expanding from every bar.
            Traps: forgetting the final sentinel, off-by-one widths, and 32-bit overflow (10^9 × 5·10^4).
        """,
        complexity="O(n) time, O(n) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    print(largest_area([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> h(n);
                    for (auto& x : h) cin >> x;
                    cout << largestArea(h) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        long[] h = new long[n];
                        for (int i = 0; i < n; i++) h[i] = nextLong();
                        System.out.println(largestArea(h));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def largest_area(h: list[int]) -> int:
                    # Return the largest rectangle area that fits under the heights.
                    return 0
            """,
            "cpp": r"""
                // Return the largest rectangle area that fits under the heights.
                long long largestArea(const vector<long long>& h) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the largest rectangle area that fits under the heights.
                static long largestArea(long[] h) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def largest_area(h: list[int]) -> int:
                    n = len(h)
                    best = 0
                    stack: list[int] = []  # indices, heights increasing
                    for i in range(n + 1):
                        cur = h[i] if i < n else 0
                        while stack and h[stack[-1]] >= cur:
                            j = stack.pop()
                            left = stack[-1] if stack else -1
                            best = max(best, h[j] * (i - left - 1))
                        stack.append(i)
                    return best
            """,
            "cpp": r"""
                long long largestArea(const vector<long long>& h) {
                    int n = h.size();
                    long long best = 0;
                    vector<int> st;
                    for (int i = 0; i <= n; i++) {
                        long long cur = i < n ? h[i] : 0;
                        while (!st.empty() && h[st.back()] >= cur) {
                            int j = st.back();
                            st.pop_back();
                            int left = st.empty() ? -1 : st.back();
                            best = max(best, h[j] * (long long)(i - left - 1));
                        }
                        st.push_back(i);
                    }
                    return best;
                }
            """,
            "java": r"""
                static long largestArea(long[] h) {
                    int n = h.length;
                    long best = 0;
                    int[] st = new int[n + 1];
                    int top = 0;
                    for (int i = 0; i <= n; i++) {
                        long cur = i < n ? h[i] : 0;
                        while (top > 0 && h[st[top - 1]] >= cur) {
                            int j = st[--top];
                            int left = top == 0 ? -1 : st[top - 1];
                            best = Math.max(best, h[j] * (long) (i - left - 1));
                        }
                        st[top++] = i;
                    }
                    return best;
                }
            """,
        },
        tests=[
            "7\n3 5 5 2 4 4 4",
            "5\n1 2 3 4 5",
            "1\n0",
            "1\n1000000000",
            "4\n0 0 0 0",
            "3\n1000000000 1000000000 1000000000",
            "6\n6 2 6 2 6 2",
            "8\n4 0 4 4 0 4 4 4",
            "5\n5 4 3 2 1",
            "7\n2 7 7 1 7 7 7",
            "9\n3 1 3 1 3 1 3 1 3",
        ],
        big=_hist_big,
    ),
    # ------------------------------------------------------------------ 7
    P(
        id="rail-robots-collisions",
        title="Robots colliding on a rail",
        difficulty="medium",
        patterns=["stack", "simulation"],
        related=["algo-sq-basics"],
        statement="""
            A factory rail has `n` robots, listed from left to right. Robot `i` is described by a non-zero integer
            `v[i]`: its absolute value is its **power**, and its sign is its direction (`+` moves right, `-` moves
            left). All robots move at the same speed.

            When a right-moving robot meets a left-moving one, the weaker one is destroyed; if both have equal power,
            both are destroyed. The winner keeps moving with its power unchanged. Robots moving the same way never
            meet. Print the robots that are left after all collisions have happened.
        """,
        input_format="The first line has `n`. The second line has `n` non-zero integers `v[i]`.",
        output_format="""
            Print the number of surviving robots on the first line. On the second line print their values from
            left to right, separated by spaces (leave the line empty if none survive).
        """,
        constraints=["1 ≤ n ≤ 5·10^4", "1 ≤ |v[i]| ≤ 1000"],
        hints=[
            "Which pairs can ever meet? A left-mover only threatens right-movers that are to its left.",
            "Process robots left to right and keep the survivors so far. A new left-mover fights the closest survivor first.",
            "Use a stack: while the top moves right and the new robot moves left, compare powers and pop or stop.",
        ],
        approach="""
            Process robots from left to right and keep the survivors so far on a **stack**. A right-mover is simply
            pushed: it can only hit robots that come later. A left-mover fights the stack top while the top is a
            right-mover:

            - top weaker → pop it and keep fighting,
            - equal → pop it, and the new robot is destroyed too,
            - top stronger → the new robot is destroyed.

            If the new robot survives all fights (the stack is empty or its top moves left), push it.

            This is correct because the nearest right-mover to its left is always the first one a left-mover meets,
            and robots already on the stack are final relative to each other. Each robot is pushed and popped at most
            once: **O(n) time, O(n) space.** Traps: letting a left-mover fight another left-mover (`-3 -5` never
            meet), and forgetting that an equal fight destroys both.
        """,
        complexity="O(n) time, O(n) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    res = survivors([int(x) for x in data[1 : 1 + n]])
                    print(len(res))
                    print(" ".join(map(str, res)))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> v(n);
                    for (auto& x : v) cin >> x;
                    vector<int> res = survivors(v);
                    string out = to_string(res.size()) + "\n";
                    for (size_t i = 0; i < res.size(); i++) {
                        if (i) out += ' ';
                        out += to_string(res[i]);
                    }
                    cout << out << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        int[] v = new int[n];
                        for (int i = 0; i < n; i++) v[i] = nextInt();
                        List<Integer> res = survivors(v);
                        StringBuilder sb = new StringBuilder();
                        sb.append(res.size()).append('\n');
                        for (int i = 0; i < res.size(); i++) {
                            if (i > 0) sb.append(' ');
                            sb.append(res.get(i));
                        }
                        System.out.println(sb);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def survivors(v: list[int]) -> list[int]:
                    # Return the surviving robots, left to right.
                    return []
            """,
            "cpp": r"""
                // Return the surviving robots, left to right.
                vector<int> survivors(const vector<int>& v) {
                    return {};
                }
            """,
            "java": r"""
                // Return the surviving robots, left to right.
                static List<Integer> survivors(int[] v) {
                    return new ArrayList<>();
                }
            """,
        },
        sol={
            "python": r"""
                def survivors(v: list[int]) -> list[int]:
                    stack: list[int] = []
                    for x in v:
                        alive = True
                        while alive and x < 0 and stack and stack[-1] > 0:
                            if stack[-1] < -x:
                                stack.pop()
                            elif stack[-1] == -x:
                                stack.pop()
                                alive = False
                            else:
                                alive = False
                        if alive:
                            stack.append(x)
                    return stack
            """,
            "cpp": r"""
                vector<int> survivors(const vector<int>& v) {
                    vector<int> st;
                    for (int x : v) {
                        bool alive = true;
                        while (alive && x < 0 && !st.empty() && st.back() > 0) {
                            if (st.back() < -x) {
                                st.pop_back();
                            } else {
                                if (st.back() == -x) st.pop_back();
                                alive = false;
                            }
                        }
                        if (alive) st.push_back(x);
                    }
                    return st;
                }
            """,
            "java": r"""
                static List<Integer> survivors(int[] v) {
                    ArrayList<Integer> st = new ArrayList<>();
                    for (int x : v) {
                        boolean alive = true;
                        while (alive && x < 0 && !st.isEmpty() && st.get(st.size() - 1) > 0) {
                            int top = st.get(st.size() - 1);
                            if (top < -x) {
                                st.remove(st.size() - 1);
                            } else {
                                if (top == -x) st.remove(st.size() - 1);
                                alive = false;
                            }
                        }
                        if (alive) st.add(x);
                    }
                    return st;
                }
            """,
        },
        tests=[
            "6\n-3 5 8 -6 2 -2",
            "4\n6 -6 -1 3",
            "3\n1 2 3",
            "3\n-1 -2 -3",
            "2\n5 -5",
            "5\n4 7 -5 2 -9",
            "1\n-4",
            "6\n10 -1 -2 -3 -4 -11",
            "6\n3 3 3 -3 -3 -3",
            "7\n-2 4 1 -1 -3 5 -4",
        ],
        big=_robots_big,
    ),
    # ------------------------------------------------------------------ 8
    P(
        id="tidy-folder-path",
        title="Tidy up a folder path",
        difficulty="medium",
        patterns=["stack", "strings"],
        related=["algo-sq-parsing"],
        statement="""
            A file manager receives absolute folder paths typed by people, full of clutter. Rewrite each path into its
            **tidy form**:

            - it starts with exactly one `/`, and folder names are separated by exactly one `/`,
            - `.` means "this folder" and is dropped,
            - `..` means "go up one folder" (going up from the root stays at the root),
            - any other name, even `...` or `..x`, is a normal folder name,
            - there is no `/` at the end, unless the whole path is just `/`.
        """,
        input_format="One line with the path. It starts with `/` and has no spaces.",
        output_format="Print the tidy path.",
        constraints=["1 ≤ length ≤ 10^5", "characters are letters, digits, `.`, `_` and `/`", "the path starts with /"],
        hints=[
            "Split the path on `/` and look at the pieces one at a time. Empty pieces come from `//`.",
            "Going into a folder and coming back out with `..` behaves like push and pop.",
            "Keep a stack of folder names: skip empty and `.`, pop on `..` (if not empty), push anything else. Join with `/`.",
        ],
        approach="""
            Split the path on `/`. Every piece is one of: empty (from `//` or the ends), `.`, `..`, or a name. Keep a
            **stack of folder names** for the current location:

            - empty or `.` → ignore,
            - `..` → pop if the stack isn't empty (the root has no parent),
            - anything else → push.

            The tidy path is `/` followed by the stack joined with `/`; an empty stack gives `/`.

            A stack fits because `..` always undoes the most recently entered folder. **O(L) time and space** for a
            path of length `L`. Traps: treating `...` or `..x` as special (they are ordinary names), and printing a
            trailing slash. In Java, `split("/")` drops trailing empty pieces but keeps a leading one, which is fine
            because empties are skipped anyway.
        """,
        complexity="O(L) time, O(L) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    path = sys.stdin.read().split()[0]
                    print(tidy(path))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string path;
                    cin >> path;
                    cout << tidy(path) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        String path = br.readLine().trim();
                        System.out.println(tidy(path));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def tidy(path: str) -> str:
                    # Return the tidy form of the absolute path.
                    return "/"
            """,
            "cpp": r"""
                // Return the tidy form of the absolute path.
                string tidy(const string& path) {
                    return "/";
                }
            """,
            "java": r"""
                // Return the tidy form of the absolute path.
                static String tidy(String path) {
                    return "/";
                }
            """,
        },
        sol={
            "python": r"""
                def tidy(path: str) -> str:
                    stack: list[str] = []
                    for part in path.split("/"):
                        if part == "" or part == ".":
                            continue
                        if part == "..":
                            if stack:
                                stack.pop()
                        else:
                            stack.append(part)
                    return "/" + "/".join(stack)
            """,
            "cpp": r"""
                string tidy(const string& path) {
                    vector<string> st;
                    stringstream ss(path);
                    string part;
                    while (getline(ss, part, '/')) {
                        if (part.empty() || part == ".") continue;
                        if (part == "..") {
                            if (!st.empty()) st.pop_back();
                        } else {
                            st.push_back(part);
                        }
                    }
                    string out;
                    for (const string& s : st) out += "/" + s;
                    return out.empty() ? "/" : out;
                }
            """,
            "java": r"""
                static String tidy(String path) {
                    ArrayDeque<String> st = new ArrayDeque<>();
                    for (String part : path.split("/")) {
                        if (part.isEmpty() || part.equals(".")) continue;
                        if (part.equals("..")) {
                            if (!st.isEmpty()) st.pollLast();
                        } else {
                            st.addLast(part);
                        }
                    }
                    if (st.isEmpty()) return "/";
                    StringBuilder sb = new StringBuilder();
                    for (String s : st) sb.append('/').append(s);
                    return sb.toString();
                }
            """,
        },
        tests=[
            "/srv/./logs/../www//",
            "/train/.../coach/./../seat",
            "/",
            "/../",
            "/a/b/c/../../..",
            "/...",
            "//x//y//z/",
            "/a/./b/./c/.",
            "/q/..hidden/.",
            "/home/",
            "/../../data_1/v2.0/../v2.1",
        ],
        big=_path_big,
    ),
    # ------------------------------------------------------------------ 9
    P(
        id="best-over-in-every-spell",
        title="Best over in every spell",
        difficulty="hard",
        patterns=["deque", "sliding-window", "monotonic-queue"],
        related=["algo-sq-monotonic", "algo-arr-sliding-window"],
        statement="""
            A cricket analyst has the runs scored in each of `n` overs of a long match, in order (a penalty can make
            an over's value negative). For every **spell** of `k` consecutive overs, she wants the most runs scored
            in a single over of that spell.

            Print the maximum of every window of `k` consecutive values, from the first window to the last.
        """,
        input_format="The first line has `n` and `k`. The second line has `n` integers.",
        output_format="Print `n - k + 1` integers separated by spaces.",
        constraints=["1 ≤ k ≤ n ≤ 5·10^4", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Recomputing each window's max is O(n·k). Which values can never be the max of a later window?",
            "If a newer over has at least as many runs as an older one, the older one is useless from now on.",
            "Keep a deque of indices with decreasing values: drop from the back anything ≤ the new value, drop from the front indices that left the window.",
        ],
        approach="""
            Keep a **deque of indices** whose values are strictly decreasing from front to back. These are the only
            overs that could still be the maximum of some current or future window.

            For each new index `i`:

            1. Pop from the **back** while the value there is `≤ a[i]`: a newer, at-least-as-big value makes them
               useless forever.
            2. Push `i` at the back.
            3. Pop from the **front** if that index is `≤ i - k` (it has left the window).
            4. Once `i ≥ k - 1`, the front holds the window's maximum.

            The front is always the largest value in the window, because anything bigger that is still inside would
            not have been removed. Each index enters and leaves the deque once: **O(n) time, O(k) space**. Traps:
            storing values instead of indices (you can't tell when they expire) and forgetting the expiry check.
        """,
        complexity="O(n) time, O(k) space",
        tpl={
            "python": r"""
                import sys
                from collections import deque


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, k = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    print(" ".join(map(str, window_max(a, k))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<long long> res = windowMax(a, k);
                    string out;
                    for (size_t i = 0; i < res.size(); i++) {
                        if (i) out += ' ';
                        out += to_string(res[i]);
                    }
                    cout << out << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        int k = nextInt();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = nextLong();
                        long[] res = windowMax(a, k);
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < res.length; i++) {
                            if (i > 0) sb.append(' ');
                            sb.append(res[i]);
                        }
                        System.out.println(sb);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def window_max(a: list[int], k: int) -> list[int]:
                    # Return the maximum of every window of k consecutive values, in order.
                    return []
            """,
            "cpp": r"""
                // Return the maximum of every window of k consecutive values, in order.
                vector<long long> windowMax(const vector<long long>& a, int k) {
                    return {};
                }
            """,
            "java": r"""
                // Return the maximum of every window of k consecutive values, in order.
                static long[] windowMax(long[] a, int k) {
                    return new long[0];
                }
            """,
        },
        sol={
            "python": r"""
                def window_max(a: list[int], k: int) -> list[int]:
                    dq: deque[int] = deque()  # indices, values strictly decreasing
                    out: list[int] = []
                    for i, x in enumerate(a):
                        while dq and a[dq[-1]] <= x:
                            dq.pop()
                        dq.append(i)
                        if dq[0] <= i - k:
                            dq.popleft()
                        if i >= k - 1:
                            out.append(a[dq[0]])
                    return out
            """,
            "cpp": r"""
                vector<long long> windowMax(const vector<long long>& a, int k) {
                    deque<int> dq;
                    vector<long long> out;
                    for (int i = 0; i < (int)a.size(); i++) {
                        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
                        dq.push_back(i);
                        if (dq.front() <= i - k) dq.pop_front();
                        if (i >= k - 1) out.push_back(a[dq.front()]);
                    }
                    return out;
                }
            """,
            "java": r"""
                static long[] windowMax(long[] a, int k) {
                    int n = a.length;
                    int[] dq = new int[n];
                    int head = 0, tail = 0;
                    long[] out = new long[n - k + 1];
                    for (int i = 0; i < n; i++) {
                        while (tail > head && a[dq[tail - 1]] <= a[i]) tail--;
                        dq[tail++] = i;
                        if (dq[head] <= i - k) head++;
                        if (i >= k - 1) out[i - k + 1] = a[dq[head]];
                    }
                    return out;
                }
            """,
        },
        tests=[
            "8 3\n4 2 12 3 1 7 6 5",
            "6 2\n5 5 4 4 6 1",
            "1 1\n-7",
            "5 5\n3 9 -2 9 1",
            "5 1\n-1 -3 0 2 -2",
            "6 3\n9 8 7 6 5 4",
            "6 4\n1 2 3 4 5 6",
            "7 3\n-5 -5 -5 -5 -5 -5 -5",
            "4 2\n1000000000 -1000000000 -1000000000 1000000000",
            "9 4\n2 0 6 1 6 3 0 0 5",
        ],
        big=_window_big,
    ),
    # ------------------------------------------------------------------ 10
    P(
        id="two-stack-ticket-queue",
        title="A ticket queue built from two stacks",
        difficulty="easy",
        patterns=["stack", "queue", "design"],
        related=["algo-sq-basics"],
        statement="""
            A railway ticket counter serves people first come, first served, but its old software only offers
            **stacks** (push to top, pop from top, look at top, check empty). Build a queue out of two stacks and
            process these commands:

            - `add x`: a person with token number `x` joins the back of the line,
            - `serve`: the person at the front is served and leaves; print their token, or `-1` if the line is empty,
            - `front`: print the token of the person at the front without removing them, or `-1` if the line is empty.

            Any sequence of `q` commands should take O(q) time in total.
        """,
        input_format="""
            The first line has `q`. Each of the next `q` lines has one command: `add x`, `serve` or `front`.
        """,
        output_format="For every `serve` and `front` command, print the answer on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "0 ≤ x ≤ 10^9"],
        hints=[
            "Pushing everything onto one stack puts the newest person on top, but you need the oldest.",
            "Pouring one stack into another reverses the order.",
            "Add to an `in` stack. Serve from an `out` stack; only when `out` is empty, pour all of `in` into it.",
        ],
        approach="""
            Use two stacks: `in` receives every `add`, and `out` holds people in serving order, with the front of the
            line on top.

            For `serve` or `front`: if `out` is empty, pop every element of `in` and push it onto `out`. This reverses
            them, so the oldest person ends up on top. Then read (and for `serve`, pop) the top of `out`. If both
            stacks are empty, print `-1`.

            Why the order stays right: everyone in `out` joined before everyone in `in`, so `out` must be emptied
            first, and we only pour when it is empty. Each person is pushed and popped at most twice in total (once
            per stack), so `q` commands cost **O(q) amortised**, even though one pour can be slow. The common trap is
            pouring on every command, or pouring while `out` still has people, which mixes up the order.
        """,
        complexity="O(1) amortised per command, O(q) space",
        tpl={"python": _OPS_PY, "cpp": _OPS_CPP, "java": _OPS_JAVA},
        stub={
            "python": r"""
                def run_ops(ops: list[tuple[str, int]]) -> list[int]:
                    # ops[i] is (command, x); x is only used by "add". Return the answers to "serve" and "front" in order.
                    return []
            """,
            "cpp": r"""
                // ops[i] is {command, x}; x is only used by "add". Return the answers to "serve" and "front" in order.
                vector<long long> runOps(const vector<pair<string, long long>>& ops) {
                    return {};
                }
            """,
            "java": r"""
                // cmd[i] is the command, val[i] its x (only used by "add"). Return the answers to "serve" and "front" in order.
                static List<Long> runOps(String[] cmd, long[] val) {
                    return new ArrayList<>();
                }
            """,
        },
        sol={
            "python": r"""
                def run_ops(ops: list[tuple[str, int]]) -> list[int]:
                    inbox: list[int] = []
                    outbox: list[int] = []
                    out: list[int] = []
                    for cmd, x in ops:
                        if cmd == "add":
                            inbox.append(x)
                            continue
                        if not outbox:
                            while inbox:
                                outbox.append(inbox.pop())
                        if not outbox:
                            out.append(-1)
                        elif cmd == "serve":
                            out.append(outbox.pop())
                        else:
                            out.append(outbox[-1])
                    return out
            """,
            "cpp": r"""
                vector<long long> runOps(const vector<pair<string, long long>>& ops) {
                    stack<long long> in, outSt;
                    vector<long long> res;
                    for (const auto& [cmd, x] : ops) {
                        if (cmd == "add") {
                            in.push(x);
                            continue;
                        }
                        if (outSt.empty()) {
                            while (!in.empty()) {
                                outSt.push(in.top());
                                in.pop();
                            }
                        }
                        if (outSt.empty()) {
                            res.push_back(-1);
                        } else {
                            res.push_back(outSt.top());
                            if (cmd == "serve") outSt.pop();
                        }
                    }
                    return res;
                }
            """,
            "java": r"""
                static List<Long> runOps(String[] cmd, long[] val) {
                    ArrayDeque<Long> in = new ArrayDeque<>();
                    ArrayDeque<Long> outSt = new ArrayDeque<>();
                    List<Long> res = new ArrayList<>();
                    for (int i = 0; i < cmd.length; i++) {
                        if (cmd[i].equals("add")) {
                            in.push(val[i]);
                            continue;
                        }
                        if (outSt.isEmpty()) {
                            while (!in.isEmpty()) outSt.push(in.pop());
                        }
                        if (outSt.isEmpty()) {
                            res.add(-1L);
                        } else {
                            res.add(cmd[i].equals("serve") ? outSt.pop() : outSt.peek());
                        }
                    }
                    return res;
                }
            """,
        },
        tests=[
            "6\nadd 11\nadd 22\nfront\nserve\nadd 33\nserve",
            "4\nserve\nadd 5\nserve\nfront",
            "1\nfront",
            "3\nadd 0\nfront\nserve",
            "9\nadd 1\nadd 2\nadd 3\nserve\nadd 4\nserve\nserve\nserve\nserve",
            "8\nadd 7\nadd 7\nserve\nfront\nadd 9\nserve\nfront\nserve",
            "5\nadd 1000000000\nfront\nfront\nserve\nfront",
            "10\nadd 4\nserve\nadd 5\nadd 6\nfront\nadd 7\nserve\nserve\nadd 8\nfront",
        ],
        big=_queue_big,
    ),
]
