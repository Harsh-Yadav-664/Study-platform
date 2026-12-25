"""Design problems: small data structures driven by a stream of commands (dsa track)."""
from __future__ import annotations

import random

from plib import code, md, problem


def _t(head: str, body: str) -> str:
    """Builds a test: `head` may use {q} for the number of command lines in `body`."""
    lines = [ln.strip() for ln in body.strip().splitlines() if ln.strip()]
    return head.format(q=len(lines)) + "\n" + "\n".join(lines)


JAVA_READ = r"""
    static BufferedReader br = new BufferedReader(new InputStreamReader(System.in), 1 << 16);
    static StringTokenizer st;

    static String next() throws IOException {
        while (st == null || !st.hasMoreTokens()) st = new StringTokenizer(br.readLine());
        return st.nextToken();
    }
"""


def _java(body: str) -> str:
    """Java programs share one small token reader; `body` uses the marker //READER at class level."""
    reader = "".join(("    " + ln if ln.strip() else ln) for ln in code(JAVA_READ).splitlines(True))
    return code(body).replace("    //READER\n", reader)


# ---------------------------------------------------------------- big inputs (fixed seeds)

def _cache_big(seed: int, cap: int, keys: int):
    def make():
        rnd = random.Random(seed)
        q = 19000
        lines = []
        for _ in range(q):
            k = rnd.randrange(keys)
            if rnd.random() < 0.5:
                lines.append(f"get {k}")
            else:
                lines.append(f"put {k} {rnd.randrange(1000)}")
        return [f"{cap} {q}\n" + "\n".join(lines)]
    return make


def _kv_big():
    rnd = random.Random(31)
    keys = ["".join(rnd.choice("abcde") for _ in range(3)) for _ in range(40)]
    lines, t = [], 0
    for _ in range(15000):
        if rnd.random() < 0.5:
            t += rnd.randint(1, 3)
            lines.append(f"set {rnd.choice(keys)} {rnd.choice('pqrs')}{rnd.randrange(100)} {t}")
        else:
            lines.append(f"get {rnd.choice(keys)} {rnd.randint(0, t + 5)}")
    return [f"{len(lines)}\n" + "\n".join(lines)]


def _hits_big():
    rnd = random.Random(41)
    lines, t = [], 1
    for i in range(20000):
        t += rnd.choice([0, 0, 0, 1, 2, 7, 40])
        lines.append(f"{'hit' if i % 9 else 'count'} {t}")
    return [f"{len(lines)}\n" + "\n".join(lines)]


def _browser_big():
    rnd = random.Random(51)
    lines = []
    for i in range(20000):
        r = rnd.random()
        if r < 0.5:
            lines.append(f"visit p{rnd.randrange(10**5)}")
        elif r < 0.75:
            lines.append(f"back {rnd.randint(1, 30)}")
        else:
            lines.append(f"forward {rnd.randint(1, 30)}")
    return [f"{len(lines)} home\n" + "\n".join(lines)]


def _snap_big():
    rnd = random.Random(61)
    n = 100000
    lines, snaps = [], 0
    for _ in range(18000):
        r = rnd.random()
        if r < 0.45:
            lines.append(f"set {rnd.randrange(50)} {rnd.randrange(10**6)}")
        elif r < 0.55:
            lines.append("snap")
            snaps += 1
        elif snaps:
            lines.append(f"get {rnd.randrange(50)} {rnd.randrange(snaps)}")
        else:
            lines.append(f"set {rnd.randrange(n)} 5")
    return [f"{n} {len(lines)}\n" + "\n".join(lines)]


def _limiter_big():
    rnd = random.Random(71)
    users = ["u" + str(i) for i in range(300)]
    lines, t = [], 0
    for _ in range(20000):
        t += rnd.choice([0, 0, 1, 3])
        lines.append(f"{rnd.choice(users)} {t}")
    return [f"{len(lines)} 3 10\n" + "\n".join(lines)]


def _suggest_big():
    rnd = random.Random(81)
    lines = []
    for i in range(20000):
        if i % 3:
            w = "".join(rnd.choice("abc") for _ in range(rnd.randint(3, 9)))
            lines.append(f"add {w}")
        else:
            p = "".join(rnd.choice("abc") for _ in range(rnd.randint(1, 4)))
            lines.append(f"top {p}")
    return [f"{len(lines)}\n" + "\n".join(lines)]


PROBLEMS = [
    # ------------------------------------------------------------------ LRU
    problem(
        id="station-kiosk-recent-cache",
        title="Kiosk cache that forgets the oldest lookup",
        difficulty="medium",
        track="dsa",
        patterns=["design", "hashing", "linked-list"],
        related=["algo-ads-design", "algo-ll-basics"],
        statement="""
            A railway enquiry kiosk keeps the answers to recent train-number lookups in a small memory that holds at
            most `capacity` entries. Build that memory. It receives a stream of commands:

            - `put key value`: store `value` under `key`. If the key is already there, replace its value. If the key is
              new and the memory is full, first throw away the entry that was **used least recently**.
            - `get key`: print the value stored under `key`, or `-1` if it isn't there.

            Both a successful `get` and any `put` count as *using* that key. Every command should take O(1) time on average.
        """,
        input_format="""
            The first line has `capacity` and `q`. Each of the next `q` lines is a command: `put key value` or `get key`.
        """,
        output_format="For every `get`, print the answer on its own line.",
        constraints=["1 ≤ capacity ≤ 2·10^4", "1 ≤ q ≤ 2·10^4", "0 ≤ key, value ≤ 10^9", "at least one `get`"],
        hints=[
            "You need two things fast: find a key, and know which key was used longest ago.",
            "A hash map finds a key. A list ordered by last use tells you the oldest. Can the list support moving any item to the front in O(1)?",
            "Keep a doubly linked list (most recent at the front) and a map from key to its list node. On every use, unlink the node and put it at the front; evict from the back.",
        ],
        approach="""
            Two structures work together. A **doubly linked list** keeps the entries in order of last use, most
            recent at the front. A **hash map** goes from key to that key's list node.

            - `get`: look the key up in the map. If found, unlink its node and re-insert it at the front, then return
              the value.
            - `put` on an existing key: update the value and move the node to the front.
            - `put` on a new key: if the memory is full, the node at the back is the least recently used; remove it
              from both the list and the map. Then add the new node at the front.

            Unlinking a node needs only its neighbours, which a doubly linked list stores, so every command is
            **O(1) on average** and memory is O(capacity). Python's `OrderedDict` (with `move_to_end` and
            `popitem(last=False)`) and C++'s `list::splice` give you the same thing ready-made.

            Common traps: forgetting that a plain `put` on an existing key also refreshes it, evicting *before*
            checking whether the key already exists (which throws away an entry for no reason), and forgetting to
            delete the evicted key from the map.
        """,
        complexity="O(1) average per command, O(capacity) space",
        starter={
            "python": r"""
                import sys


                class RecentCache:
                    def __init__(self, capacity: int) -> None:
                        self.capacity = capacity

                    def get(self, key: int) -> int:
                        # Return the value for key and mark it as just used, or -1 if absent.
                        return -1

                    def put(self, key: int, value: int) -> None:
                        # Store key -> value; if a new key overflows capacity, evict the least recently used key.
                        pass


                def main() -> None:
                    data = sys.stdin.read().split()
                    cache = RecentCache(int(data[0]))
                    q, i, out = int(data[1]), 2, []
                    for _ in range(q):
                        if data[i] == "get":
                            out.append(str(cache.get(int(data[i + 1]))))
                            i += 2
                        else:
                            cache.put(int(data[i + 1]), int(data[i + 2]))
                            i += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct RecentCache {
                    int capacity;
                    RecentCache(int c) : capacity(c) {}

                    // Return the value for key and mark it as just used, or -1 if absent.
                    int get(int key) { return -1; }

                    // Store key -> value; if a new key overflows capacity, evict the least recently used key.
                    void put(int key, int value) {}
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int capacity, q;
                    cin >> capacity >> q;
                    RecentCache cache(capacity);
                    string op, out;
                    for (int t = 0; t < q; t++) {
                        cin >> op;
                        if (op == "get") {
                            int k;
                            cin >> k;
                            out += to_string(cache.get(k)) + '\n';
                        } else {
                            int k, v;
                            cin >> k >> v;
                            cache.put(k, v);
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class RecentCache {
                        final int capacity;

                        RecentCache(int capacity) {
                            this.capacity = capacity;
                        }

                        // Return the value for key and mark it as just used, or -1 if absent.
                        int get(int key) {
                            return -1;
                        }

                        // Store key -> value; if a new key overflows capacity, evict the least recently used key.
                        void put(int key, int value) {}
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        RecentCache cache = new RecentCache(Integer.parseInt(next()));
                        int q = Integer.parseInt(next());
                        StringBuilder sb = new StringBuilder();
                        for (int t = 0; t < q; t++) {
                            String op = next();
                            if (op.equals("get")) {
                                sb.append(cache.get(Integer.parseInt(next()))).append('\n');
                            } else {
                                int k = Integer.parseInt(next());
                                int v = Integer.parseInt(next());
                                cache.put(k, v);
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from collections import OrderedDict


                class RecentCache:
                    def __init__(self, capacity: int) -> None:
                        self.capacity = capacity
                        self.items: OrderedDict[int, int] = OrderedDict()  # last item = most recent

                    def get(self, key: int) -> int:
                        if key not in self.items:
                            return -1
                        self.items.move_to_end(key)
                        return self.items[key]

                    def put(self, key: int, value: int) -> None:
                        if key in self.items:
                            self.items.move_to_end(key)
                        elif len(self.items) == self.capacity:
                            self.items.popitem(last=False)
                        self.items[key] = value


                def main() -> None:
                    data = sys.stdin.read().split()
                    cache = RecentCache(int(data[0]))
                    q, i, out = int(data[1]), 2, []
                    for _ in range(q):
                        if data[i] == "get":
                            out.append(str(cache.get(int(data[i + 1]))))
                            i += 2
                        else:
                            cache.put(int(data[i + 1]), int(data[i + 2]))
                            i += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct RecentCache {
                    int capacity;
                    list<pair<int, int>> order;  // front = most recent
                    unordered_map<int, list<pair<int, int>>::iterator> where;
                    RecentCache(int c) : capacity(c) {}

                    int get(int key) {
                        auto it = where.find(key);
                        if (it == where.end()) return -1;
                        order.splice(order.begin(), order, it->second);
                        return it->second->second;
                    }

                    void put(int key, int value) {
                        auto it = where.find(key);
                        if (it != where.end()) {
                            it->second->second = value;
                            order.splice(order.begin(), order, it->second);
                            return;
                        }
                        if ((int)order.size() == capacity) {
                            where.erase(order.back().first);
                            order.pop_back();
                        }
                        order.emplace_front(key, value);
                        where[key] = order.begin();
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int capacity, q;
                    cin >> capacity >> q;
                    RecentCache cache(capacity);
                    string op, out;
                    for (int t = 0; t < q; t++) {
                        cin >> op;
                        if (op == "get") {
                            int k;
                            cin >> k;
                            out += to_string(cache.get(k)) + '\n';
                        } else {
                            int k, v;
                            cin >> k >> v;
                            cache.put(k, v);
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class RecentCache {
                        static class Node {
                            int key, val;
                            Node prev, next;

                            Node(int key, int val) {
                                this.key = key;
                                this.val = val;
                            }
                        }

                        final int capacity;
                        final HashMap<Integer, Node> map = new HashMap<>();
                        final Node head = new Node(0, 0), tail = new Node(0, 0);  // head.next = most recent

                        RecentCache(int capacity) {
                            this.capacity = capacity;
                            head.next = tail;
                            tail.prev = head;
                        }

                        void unlink(Node n) {
                            n.prev.next = n.next;
                            n.next.prev = n.prev;
                        }

                        void pushFront(Node n) {
                            n.next = head.next;
                            n.prev = head;
                            head.next.prev = n;
                            head.next = n;
                        }

                        int get(int key) {
                            Node n = map.get(key);
                            if (n == null) return -1;
                            unlink(n);
                            pushFront(n);
                            return n.val;
                        }

                        void put(int key, int value) {
                            Node n = map.get(key);
                            if (n != null) {
                                n.val = value;
                                unlink(n);
                                pushFront(n);
                                return;
                            }
                            if (map.size() == capacity) {
                                Node old = tail.prev;
                                unlink(old);
                                map.remove(old.key);
                            }
                            n = new Node(key, value);
                            pushFront(n);
                            map.put(key, n);
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        RecentCache cache = new RecentCache(Integer.parseInt(next()));
                        int q = Integer.parseInt(next());
                        StringBuilder sb = new StringBuilder();
                        for (int t = 0; t < q; t++) {
                            String op = next();
                            if (op.equals("get")) {
                                sb.append(cache.get(Integer.parseInt(next()))).append('\n');
                            } else {
                                int k = Integer.parseInt(next());
                                int v = Integer.parseInt(next());
                                cache.put(k, v);
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("2 {q}", """
                put 12951 1
                put 12301 2
                get 12951
                put 22691 3
                get 12301
                get 22691
                get 12951
            """),
            _t("2 {q}", """
                put 5 50
                put 6 60
                put 5 55
                put 7 70
                get 6
                get 5
                get 7
            """),
            _t("1 {q}", """
                get 3
                put 3 30
                get 3
                put 4 40
                get 3
                get 4
            """),
            _t("3 {q}", """
                put 1 1
                put 2 2
                put 3 3
                get 1
                get 2
                put 4 4
                get 3
                get 1
                get 2
                get 4
            """),
            _t("2 {q}", """
                put 0 0
                put 0 1000000000
                put 0 7
                get 0
                put 1000000000 9
                get 1000000000
                get 0
            """),
            _t("4 {q}", """
                get 1
                get 2
            """),
            _t("3 {q}", """
                put 1 10
                put 2 20
                get 1
                put 3 30
                put 4 40
                get 2
                get 1
                get 3
                put 1 11
                put 5 50
                get 4
                get 1
                get 5
            """),
            _t("5 {q}", """
                put 9 1
                put 8 2
                put 7 3
                put 6 4
                put 5 5
                put 4 6
                get 9
                get 8
                get 4
                put 3 7
                get 8
                get 7
            """),
        ],
        big=_cache_big(11, 700, 1500),
    ),
    # ------------------------------------------------------------------ LFU
    problem(
        id="least-used-snack-shelf-cache",
        title="Cache that drops the least used item",
        difficulty="hard",
        track="dsa",
        patterns=["design", "hashing", "linked-list"],
        related=["algo-ads-design", "algo-hash-design"],
        statement="""
            A canteen's ordering app caches at most `capacity` menu entries. When it runs out of room it removes
            the entry that has been **used the fewest times**; if several entries tie on that count, it removes the
            one among them that was **used least recently**. Build this cache for a stream of commands:

            - `put key value`: store `value` under `key`. A new key starts with a use count of 1 (evict first if the
              cache is full). An existing key gets the new value and its count goes up by 1.
            - `get key`: print the value for `key` (its count goes up by 1), or `-1` if it isn't there.

            Every command should be O(1) on average.
        """,
        input_format="""
            The first line has `capacity` and `q`. Each of the next `q` lines is `put key value` or `get key`.
        """,
        output_format="For every `get`, print the answer on its own line.",
        constraints=["1 ≤ capacity ≤ 2·10^4", "1 ≤ q ≤ 2·10^4", "0 ≤ key, value ≤ 10^9", "at least one `get`"],
        hints=[
            "Group keys by their use count. Inside one group, you still need to know which key was used least recently.",
            "Keep, for every count `c`, an ordered collection of the keys with count `c`, oldest first. Using a key moves it from group `c` to the end of group `c + 1`.",
            "Track the smallest count that has any keys. It only changes in two ways: a new key resets it to 1, and emptying the smallest group while moving a key up raises it by 1.",
        ],
        approach="""
            Store three things: `key → value`, `key → count`, and `count → keys with that count in order of last
            use` (an insertion-ordered set or a linked list, oldest first). Also keep `min_count`, the smallest count
            that currently has a key.

            **Using a key** (a hit on `get`, or `put` on an existing key): remove it from its group `c`, add it at
            the end of group `c + 1`, and bump its count. If group `c` became empty and `c` was `min_count`, then
            `min_count` becomes `c + 1`, because the key we just moved is now the smallest.

            **Adding a new key** when the cache is full: the victim is the *first* (oldest) key in group
            `min_count`; remove it everywhere. Then insert the new key with count 1 at the end of group 1 and set
            `min_count = 1`.

            Each step is a constant number of hash-map and linked-list operations, so every command is **O(1) on
            average**, with O(capacity) memory.

            Traps: updating `min_count` when the emptied group was not the minimum, forgetting that a `put` on an
            existing key also counts as a use, and evicting the most recent key of the group instead of the oldest.
        """,
        complexity="O(1) average per command, O(capacity) space",
        starter={
            "python": r"""
                import sys


                class UsageCache:
                    def __init__(self, capacity: int) -> None:
                        self.capacity = capacity

                    def get(self, key: int) -> int:
                        # Return the value for key and count this use, or -1 if absent.
                        return -1

                    def put(self, key: int, value: int) -> None:
                        # Store key -> value; when full, evict the least used key (oldest use breaks ties).
                        pass


                def main() -> None:
                    data = sys.stdin.read().split()
                    cache = UsageCache(int(data[0]))
                    q, i, out = int(data[1]), 2, []
                    for _ in range(q):
                        if data[i] == "get":
                            out.append(str(cache.get(int(data[i + 1]))))
                            i += 2
                        else:
                            cache.put(int(data[i + 1]), int(data[i + 2]))
                            i += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct UsageCache {
                    int capacity;
                    UsageCache(int c) : capacity(c) {}

                    // Return the value for key and count this use, or -1 if absent.
                    int get(int key) { return -1; }

                    // Store key -> value; when full, evict the least used key (oldest use breaks ties).
                    void put(int key, int value) {}
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int capacity, q;
                    cin >> capacity >> q;
                    UsageCache cache(capacity);
                    string op, out;
                    for (int t = 0; t < q; t++) {
                        cin >> op;
                        if (op == "get") {
                            int k;
                            cin >> k;
                            out += to_string(cache.get(k)) + '\n';
                        } else {
                            int k, v;
                            cin >> k >> v;
                            cache.put(k, v);
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class UsageCache {
                        final int capacity;

                        UsageCache(int capacity) {
                            this.capacity = capacity;
                        }

                        // Return the value for key and count this use, or -1 if absent.
                        int get(int key) {
                            return -1;
                        }

                        // Store key -> value; when full, evict the least used key (oldest use breaks ties).
                        void put(int key, int value) {}
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        UsageCache cache = new UsageCache(Integer.parseInt(next()));
                        int q = Integer.parseInt(next());
                        StringBuilder sb = new StringBuilder();
                        for (int t = 0; t < q; t++) {
                            String op = next();
                            if (op.equals("get")) {
                                sb.append(cache.get(Integer.parseInt(next()))).append('\n');
                            } else {
                                int k = Integer.parseInt(next());
                                int v = Integer.parseInt(next());
                                cache.put(k, v);
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from collections import OrderedDict, defaultdict


                class UsageCache:
                    def __init__(self, capacity: int) -> None:
                        self.capacity = capacity
                        self.value: dict[int, int] = {}
                        self.count: dict[int, int] = {}
                        self.groups: defaultdict[int, OrderedDict] = defaultdict(OrderedDict)  # oldest first
                        self.min_count = 0

                    def _use(self, key: int) -> None:
                        c = self.count[key]
                        group = self.groups[c]
                        del group[key]
                        if not group:
                            del self.groups[c]
                            if self.min_count == c:
                                self.min_count = c + 1
                        self.count[key] = c + 1
                        self.groups[c + 1][key] = None

                    def get(self, key: int) -> int:
                        if key not in self.value:
                            return -1
                        self._use(key)
                        return self.value[key]

                    def put(self, key: int, value: int) -> None:
                        if key in self.value:
                            self.value[key] = value
                            self._use(key)
                            return
                        if len(self.value) == self.capacity:
                            group = self.groups[self.min_count]
                            old, _ = group.popitem(last=False)
                            if not group:
                                del self.groups[self.min_count]
                            del self.value[old], self.count[old]
                        self.value[key] = value
                        self.count[key] = 1
                        self.groups[1][key] = None
                        self.min_count = 1


                def main() -> None:
                    data = sys.stdin.read().split()
                    cache = UsageCache(int(data[0]))
                    q, i, out = int(data[1]), 2, []
                    for _ in range(q):
                        if data[i] == "get":
                            out.append(str(cache.get(int(data[i + 1]))))
                            i += 2
                        else:
                            cache.put(int(data[i + 1]), int(data[i + 2]))
                            i += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct UsageCache {
                    int capacity, minCount = 0;
                    unordered_map<int, pair<int, int>> info;   // key -> {value, count}
                    unordered_map<int, list<int>> groups;      // count -> keys, front = most recent
                    unordered_map<int, list<int>::iterator> where;
                    UsageCache(int c) : capacity(c) {}

                    void use(int key) {
                        int c = info[key].second;
                        auto& g = groups[c];
                        g.erase(where[key]);
                        if (g.empty()) {
                            groups.erase(c);
                            if (minCount == c) minCount = c + 1;
                        }
                        info[key].second = c + 1;
                        auto& ng = groups[c + 1];
                        ng.push_front(key);
                        where[key] = ng.begin();
                    }

                    int get(int key) {
                        auto it = info.find(key);
                        if (it == info.end()) return -1;
                        use(key);
                        return info[key].first;
                    }

                    void put(int key, int value) {
                        auto it = info.find(key);
                        if (it != info.end()) {
                            it->second.first = value;
                            use(key);
                            return;
                        }
                        if ((int)info.size() == capacity) {
                            auto& g = groups[minCount];
                            int old = g.back();
                            g.pop_back();
                            if (g.empty()) groups.erase(minCount);
                            info.erase(old);
                            where.erase(old);
                        }
                        info[key] = {value, 1};
                        auto& g1 = groups[1];
                        g1.push_front(key);
                        where[key] = g1.begin();
                        minCount = 1;
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int capacity, q;
                    cin >> capacity >> q;
                    UsageCache cache(capacity);
                    string op, out;
                    for (int t = 0; t < q; t++) {
                        cin >> op;
                        if (op == "get") {
                            int k;
                            cin >> k;
                            out += to_string(cache.get(k)) + '\n';
                        } else {
                            int k, v;
                            cin >> k >> v;
                            cache.put(k, v);
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class UsageCache {
                        final int capacity;
                        int minCount = 0;
                        final HashMap<Integer, Integer> value = new HashMap<>(), count = new HashMap<>();
                        final HashMap<Integer, LinkedHashSet<Integer>> groups = new HashMap<>();  // oldest first

                        UsageCache(int capacity) {
                            this.capacity = capacity;
                        }

                        void use(int key) {
                            int c = count.get(key);
                            LinkedHashSet<Integer> g = groups.get(c);
                            g.remove(key);
                            if (g.isEmpty()) {
                                groups.remove(c);
                                if (minCount == c) minCount = c + 1;
                            }
                            count.put(key, c + 1);
                            groups.computeIfAbsent(c + 1, z -> new LinkedHashSet<>()).add(key);
                        }

                        int get(int key) {
                            Integer v = value.get(key);
                            if (v == null) return -1;
                            use(key);
                            return v;
                        }

                        void put(int key, int val) {
                            if (value.containsKey(key)) {
                                value.put(key, val);
                                use(key);
                                return;
                            }
                            if (value.size() == capacity) {
                                LinkedHashSet<Integer> g = groups.get(minCount);
                                int old = g.iterator().next();
                                g.remove(old);
                                if (g.isEmpty()) groups.remove(minCount);
                                value.remove(old);
                                count.remove(old);
                            }
                            value.put(key, val);
                            count.put(key, 1);
                            groups.computeIfAbsent(1, z -> new LinkedHashSet<>()).add(key);
                            minCount = 1;
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        UsageCache cache = new UsageCache(Integer.parseInt(next()));
                        int q = Integer.parseInt(next());
                        StringBuilder sb = new StringBuilder();
                        for (int t = 0; t < q; t++) {
                            String op = next();
                            if (op.equals("get")) {
                                sb.append(cache.get(Integer.parseInt(next()))).append('\n');
                            } else {
                                int k = Integer.parseInt(next());
                                int v = Integer.parseInt(next());
                                cache.put(k, v);
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("2 {q}", """
                put 101 5
                put 202 8
                get 101
                put 303 9
                get 202
                get 101
                get 303
            """),
            _t("2 {q}", """
                put 1 10
                put 2 20
                get 1
                get 2
                put 3 30
                get 1
                get 2
                get 3
            """),
            _t("1 {q}", """
                put 4 40
                get 4
                get 4
                put 5 50
                get 4
                get 5
            """),
            _t("3 {q}", """
                put 1 1
                put 2 2
                put 3 3
                get 1
                get 1
                get 2
                put 4 4
                get 3
                get 4
                put 5 5
                get 4
                get 2
                get 1
                get 5
            """),
            _t("2 {q}", """
                put 7 1
                put 7 2
                put 7 3
                put 8 4
                put 9 5
                get 8
                get 7
                get 9
            """),
            _t("3 {q}", """
                get 10
                put 10 0
                get 10
                get 11
            """),
            _t("3 {q}", """
                put 1 100
                put 2 200
                put 3 300
                get 3
                get 2
                get 1
                put 4 400
                get 3
                get 4
                put 5 500
                get 2
                get 1
                get 4
                get 5
            """),
            _t("2 {q}", """
                put 1 1
                get 1
                put 2 2
                get 2
                put 3 3
                get 1
                get 2
                get 3
                put 1 9
                get 1
                get 3
            """),
        ],
        big=_cache_big(12, 500, 1200),
    ),
    # ------------------------------------------------------------------ time-based key-value store
    problem(
        id="timestamped-ledger-lookup",
        title="Look up a value as it was at a given time",
        difficulty="medium",
        track="dsa",
        patterns=["design", "hashing", "binary-search"],
        related=["algo-bs-basics", "algo-hash-basics"],
        statement="""
            A shop's stock register records every change with a timestamp. Build a store that remembers *all*
            versions of each key:

            - `set key value t`: from time `t` on, `key` holds `value`.
            - `get key t`: print the value `key` held at time `t`, that is, the value of the latest `set` for that key
              with timestamp **at most** `t`. If there is no such `set`, print `NONE`.

            Timestamps of `set` commands strictly increase through the input. A `get` may ask about any time, past or
            future.
        """,
        input_format="""
            The first line has `q`. Each of the next `q` lines is `set key value t` or `get key t`. Keys and values
            are words of lowercase letters and digits.
        """,
        output_format="For every `get`, print the value or `NONE` on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "1 ≤ t ≤ 10^9", "keys and values have 1 to 10 characters", "at least one `get`"],
        hints=[
            "For one key, the `set` commands arrive in increasing time order. What does that give you for free?",
            "Store, per key, the list of times and the list of values in arrival order. Both lists are already sorted by time.",
            "A `get` is a binary search: find the last time that is ≤ t (an upper bound minus one).",
        ],
        approach="""
            Keep a hash map from each key to two parallel lists: its `set` times and the matching values. Because
            timestamps of `set` only grow, appending keeps each key's time list **sorted** without any extra work.

            For `get key t`, binary search that key's time list for the first time **greater** than `t` (an upper
            bound). The entry just before it is the latest version at or before `t`. If the upper bound is at index
            0, every version is newer than `t` (or the key was never set), so the answer is `NONE`.

            Each `set` is O(1) amortised and each `get` is **O(log m)** where `m` is the number of versions of that
            key. Memory is O(number of sets).

            Traps: using a lower bound instead of an upper bound (that misses a version set exactly at time `t`),
            and scanning the whole history on every `get`, which is O(m) and too slow when one key changes often.
        """,
        complexity="O(1) per set, O(log m) per get",
        starter={
            "python": r"""
                import sys


                class TimedStore:
                    def __init__(self) -> None:
                        pass

                    def set(self, key: str, value: str, t: int) -> None:
                        # Record that key holds value from time t on.
                        pass

                    def get(self, key: str, t: int) -> str:
                        # Return the value key held at time t, or "NONE".
                        return "NONE"


                def main() -> None:
                    data = sys.stdin.read().split()
                    store = TimedStore()
                    q, i, out = int(data[0]), 1, []
                    for _ in range(q):
                        if data[i] == "set":
                            store.set(data[i + 1], data[i + 2], int(data[i + 3]))
                            i += 4
                        else:
                            out.append(store.get(data[i + 1], int(data[i + 2])))
                            i += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct TimedStore {
                    // Record that key holds value from time t on.
                    void set(const string& key, const string& value, int t) {}

                    // Return the value key held at time t, or "NONE".
                    string get(const string& key, int t) { return "NONE"; }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    TimedStore store;
                    string op, key, value, out;
                    for (int i = 0; i < q; i++) {
                        int t;
                        cin >> op >> key;
                        if (op == "set") {
                            cin >> value >> t;
                            store.set(key, value, t);
                        } else {
                            cin >> t;
                            out += store.get(key, t) + '\n';
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class TimedStore {
                        // Record that key holds value from time t on.
                        void set(String key, String value, int t) {}

                        // Return the value key held at time t, or "NONE".
                        String get(String key, int t) {
                            return "NONE";
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        TimedStore store = new TimedStore();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next(), key = next();
                            if (op.equals("set")) {
                                String value = next();
                                store.set(key, value, Integer.parseInt(next()));
                            } else {
                                sb.append(store.get(key, Integer.parseInt(next()))).append('\n');
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from bisect import bisect_right


                class TimedStore:
                    def __init__(self) -> None:
                        self.times: dict[str, list[int]] = {}
                        self.values: dict[str, list[str]] = {}

                    def set(self, key: str, value: str, t: int) -> None:
                        self.times.setdefault(key, []).append(t)
                        self.values.setdefault(key, []).append(value)

                    def get(self, key: str, t: int) -> str:
                        times = self.times.get(key)
                        if not times:
                            return "NONE"
                        i = bisect_right(times, t)
                        return self.values[key][i - 1] if i else "NONE"


                def main() -> None:
                    data = sys.stdin.read().split()
                    store = TimedStore()
                    q, i, out = int(data[0]), 1, []
                    for _ in range(q):
                        if data[i] == "set":
                            store.set(data[i + 1], data[i + 2], int(data[i + 3]))
                            i += 4
                        else:
                            out.append(store.get(data[i + 1], int(data[i + 2])))
                            i += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct TimedStore {
                    unordered_map<string, pair<vector<int>, vector<string>>> hist;

                    void set(const string& key, const string& value, int t) {
                        auto& h = hist[key];
                        h.first.push_back(t);
                        h.second.push_back(value);
                    }

                    string get(const string& key, int t) {
                        auto it = hist.find(key);
                        if (it == hist.end()) return "NONE";
                        const auto& times = it->second.first;
                        int i = upper_bound(times.begin(), times.end(), t) - times.begin();
                        return i ? it->second.second[i - 1] : "NONE";
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    TimedStore store;
                    string op, key, value, out;
                    for (int i = 0; i < q; i++) {
                        int t;
                        cin >> op >> key;
                        if (op == "set") {
                            cin >> value >> t;
                            store.set(key, value, t);
                        } else {
                            cin >> t;
                            out += store.get(key, t) + '\n';
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class TimedStore {
                        final HashMap<String, ArrayList<Integer>> times = new HashMap<>();
                        final HashMap<String, ArrayList<String>> values = new HashMap<>();

                        void set(String key, String value, int t) {
                            times.computeIfAbsent(key, k -> new ArrayList<>()).add(t);
                            values.computeIfAbsent(key, k -> new ArrayList<>()).add(value);
                        }

                        String get(String key, int t) {
                            ArrayList<Integer> ts = times.get(key);
                            if (ts == null) return "NONE";
                            int lo = 0, hi = ts.size();  // first index with time > t
                            while (lo < hi) {
                                int mid = (lo + hi) >>> 1;
                                if (ts.get(mid) <= t) lo = mid + 1;
                                else hi = mid;
                            }
                            return lo > 0 ? values.get(key).get(lo - 1) : "NONE";
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        TimedStore store = new TimedStore();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next(), key = next();
                            if (op.equals("set")) {
                                String value = next();
                                store.set(key, value, Integer.parseInt(next()));
                            } else {
                                sb.append(store.get(key, Integer.parseInt(next()))).append('\n');
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("{q}", """
                set rice 40 5
                set dal 90 8
                set rice 42 12
                get rice 4
                get rice 5
                get rice 11
                get rice 12
                get dal 100
            """),
            _t("{q}", """
                get tea 1
                set tea hot 3
                get tea 2
                get tea 3
                get milk 3
            """),
            _t("{q}", """
                set a x 1
                get a 1
                get a 1000000000
            """),
            _t("{q}", """
                set k v1 10
                set k v2 20
                set k v3 30
                get k 9
                get k 10
                get k 19
                get k 20
                get k 25
                get k 30
                get k 31
            """),
            _t("{q}", """
                set p 1 2
                set q 2 4
                set p 3 6
                set q 4 8
                get p 5
                get q 5
                get p 7
                get q 7
                get r 7
            """),
            _t("{q}", """
                get none 5
            """),
            _t("{q}", """
                set same old 100
                get same 100
                set same new 101
                get same 100
                get same 101
                get same 50
            """),
            _t("{q}", """
                set x a 1
                set y b 2
                set z c 3
                set x d 4
                set y e 5
                get x 3
                get y 3
                get z 3
                get x 4
                get y 6
                get z 1
            """),
        ],
        big=_kv_big,
    ),
    # ------------------------------------------------------------------ hit counter
    problem(
        id="booking-page-hits-five-minutes",
        title="Page hits in the last five minutes",
        difficulty="easy",
        track="dsa",
        patterns=["design", "queue"],
        related=["algo-sq-basics"],
        statement="""
            A ticket booking site wants a live counter of how busy its page is. You get a stream of events:

            - `hit t`: someone opened the page at second `t`.
            - `count t`: print how many hits happened in the **last 300 seconds**, that is, with a time from
              `t - 299` to `t` inclusive.

            Times never go backwards through the stream (several events may share the same second).
        """,
        input_format="The first line has `q`. Each of the next `q` lines is `hit t` or `count t`.",
        output_format="For every `count`, print the number on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "1 ≤ t ≤ 10^9", "times are non-decreasing", "at least one `count`"],
        hints=[
            "Once a hit is older than the window, can it ever count again?",
            "Keep the hits in a queue in time order. Old ones leave from the front, new ones join at the back.",
            "On `count t`, pop from the front while the oldest hit is at time ≤ t - 300, then the answer is the queue's size.",
        ],
        approach="""
            Because time only moves forward, a hit that has fallen out of the 300-second window can never come back
            into it. So keep the hit times in a **queue** (a deque): `hit t` pushes `t` at the back. For `count t`,
            pop from the front while the front time is `≤ t - 300`; whatever is left lies in `[t - 299, t]`, and the
            answer is the queue's length.

            Every hit is pushed once and popped at most once, so the whole stream costs **O(q)** time in total
            (amortised O(1) per command), with memory for at most the hits still in the window.

            A neat variant for huge hit rates stores `(time, how many)` pairs, or uses a ring of 300 buckets indexed
            by `t mod 300`, so memory stays fixed.

            Trap: an off-by-one at the window's edge. A hit at exactly `t - 300` is **outside** the window; a hit at
            `t - 299` is inside.
        """,
        complexity="O(1) amortised per command",
        starter={
            "python": r"""
                import sys


                class HitCounter:
                    def __init__(self) -> None:
                        pass

                    def hit(self, t: int) -> None:
                        # Record one hit at second t.
                        pass

                    def count(self, t: int) -> int:
                        # Return the number of hits with time in [t - 299, t].
                        return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    counter = HitCounter()
                    q, out = int(data[0]), []
                    for k in range(q):
                        op, t = data[1 + 2 * k], int(data[2 + 2 * k])
                        if op == "hit":
                            counter.hit(t)
                        else:
                            out.append(str(counter.count(t)))
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct HitCounter {
                    // Record one hit at second t.
                    void hit(int t) {}

                    // Return the number of hits with time in [t - 299, t].
                    int count(int t) { return 0; }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    HitCounter counter;
                    string op, out;
                    for (int i = 0; i < q; i++) {
                        int t;
                        cin >> op >> t;
                        if (op == "hit") counter.hit(t);
                        else out += to_string(counter.count(t)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class HitCounter {
                        // Record one hit at second t.
                        void hit(int t) {}

                        // Return the number of hits with time in [t - 299, t].
                        int count(int t) {
                            return 0;
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        HitCounter counter = new HitCounter();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next();
                            int t = Integer.parseInt(next());
                            if (op.equals("hit")) counter.hit(t);
                            else sb.append(counter.count(t)).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from collections import deque


                class HitCounter:
                    def __init__(self) -> None:
                        self.times: deque[int] = deque()

                    def hit(self, t: int) -> None:
                        self.times.append(t)

                    def count(self, t: int) -> int:
                        while self.times and self.times[0] <= t - 300:
                            self.times.popleft()
                        return len(self.times)


                def main() -> None:
                    data = sys.stdin.read().split()
                    counter = HitCounter()
                    q, out = int(data[0]), []
                    for k in range(q):
                        op, t = data[1 + 2 * k], int(data[2 + 2 * k])
                        if op == "hit":
                            counter.hit(t)
                        else:
                            out.append(str(counter.count(t)))
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct HitCounter {
                    deque<int> times;

                    void hit(int t) { times.push_back(t); }

                    int count(int t) {
                        while (!times.empty() && times.front() <= t - 300) times.pop_front();
                        return (int)times.size();
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    HitCounter counter;
                    string op, out;
                    for (int i = 0; i < q; i++) {
                        int t;
                        cin >> op >> t;
                        if (op == "hit") counter.hit(t);
                        else out += to_string(counter.count(t)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class HitCounter {
                        final ArrayDeque<Integer> times = new ArrayDeque<>();

                        void hit(int t) {
                            times.addLast(t);
                        }

                        int count(int t) {
                            while (!times.isEmpty() && times.peekFirst() <= t - 300) times.pollFirst();
                            return times.size();
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        HitCounter counter = new HitCounter();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next();
                            int t = Integer.parseInt(next());
                            if (op.equals("hit")) counter.hit(t);
                            else sb.append(counter.count(t)).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("{q}", """
                hit 10
                hit 50
                hit 50
                count 60
                count 309
                count 310
                count 350
            """),
            _t("{q}", """
                count 1
                hit 1
                count 1
                count 300
                count 301
            """),
            _t("{q}", """
                hit 5
                hit 5
                hit 5
                count 5
            """),
            _t("{q}", """
                hit 100
                hit 200
                hit 300
                hit 400
                count 400
                count 599
                count 600
                count 700
                count 1000
            """),
            _t("{q}", """
                hit 1000000000
                count 1000000000
            """),
            _t("{q}", """
                hit 1
                hit 2
                hit 3
                count 302
                hit 302
                count 302
                count 601
                count 602
            """),
            _t("{q}", """
                count 7
                count 8
            """),
            _t("{q}", """
                hit 299
                hit 300
                hit 301
                count 598
                count 599
                count 600
                count 601
            """),
        ],
        big=_hits_big,
    ),
    # ------------------------------------------------------------------ browser history
    problem(
        id="single-tab-back-forward",
        title="Back and forward in one browser tab",
        difficulty="easy",
        track="dsa",
        patterns=["design", "stack"],
        related=["algo-sq-basics"],
        statement="""
            Model the history of a single browser tab that starts on a home page.

            - `visit url`: open `url` from the current page. Every page you could have gone *forward* to is
              forgotten.
            - `back k`: go back up to `k` pages (stop at the first page if there are fewer) and print the page you
              land on.
            - `forward k`: go forward up to `k` pages (stop at the newest page) and print the page you land on.
        """,
        input_format="""
            The first line has `q` and the home page. Each of the next `q` lines is `visit url`, `back k` or
            `forward k`. Pages are words without spaces.
        """,
        output_format="For every `back` and `forward`, print the current page on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "1 ≤ k ≤ 100", "pages have 1 to 20 characters", "at least one `back` or `forward`"],
        hints=[
            "Picture all pages in one list with a pointer to where you are.",
            "Going back or forward only moves the pointer, clamped to the ends. What does `visit` do to the pages after the pointer?",
            "Keep the list, the current index and the index of the last valid page. `visit` writes at `cur + 1` and makes that the last valid page.",
        ],
        approach="""
            Store the pages in one array with two indices: `cur` (where you are) and `last` (the newest page you
            can still go forward to).

            - `visit url`: move `cur` one step on and write `url` there (overwrite or append), then set
              `last = cur`. Everything that used to be after it is now unreachable, which is exactly the "forget the
              forward pages" rule, and we never pay to delete them.
            - `back k`: `cur = max(0, cur - k)`.
            - `forward k`: `cur = min(last, cur + k)`.

            Each command is **O(1)** (amortised for appends), memory is O(number of visits). The classic two-stack
            version (a back stack and a forward stack) also works, but it costs O(k) per move; the array with
            indices jumps straight there.

            Trap: forgetting to cut off the forward pages on `visit`, so that a later `forward` wrongly reaches an
            old page.
        """,
        complexity="O(1) per command",
        starter={
            "python": r"""
                import sys


                class TabHistory:
                    def __init__(self, home: str) -> None:
                        self.home = home

                    def visit(self, url: str) -> None:
                        # Open url from the current page; forget the forward pages.
                        pass

                    def back(self, k: int) -> str:
                        # Move back up to k pages and return the current page.
                        return self.home

                    def forward(self, k: int) -> str:
                        # Move forward up to k pages and return the current page.
                        return self.home


                def main() -> None:
                    data = sys.stdin.read().split()
                    tab = TabHistory(data[1])
                    q, out = int(data[0]), []
                    for k in range(q):
                        op, arg = data[2 + 2 * k], data[3 + 2 * k]
                        if op == "visit":
                            tab.visit(arg)
                        elif op == "back":
                            out.append(tab.back(int(arg)))
                        else:
                            out.append(tab.forward(int(arg)))
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct TabHistory {
                    string home;
                    TabHistory(const string& h) : home(h) {}

                    // Open url from the current page; forget the forward pages.
                    void visit(const string& url) {}

                    // Move back up to k pages and return the current page.
                    string back(int k) { return home; }

                    // Move forward up to k pages and return the current page.
                    string forward(int k) { return home; }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    string home, op, arg, out;
                    cin >> q >> home;
                    TabHistory tab(home);
                    for (int i = 0; i < q; i++) {
                        cin >> op >> arg;
                        if (op == "visit") tab.visit(arg);
                        else if (op == "back") out += tab.back(stoi(arg)) + '\n';
                        else out += tab.forward(stoi(arg)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class TabHistory {
                        final String home;

                        TabHistory(String home) {
                            this.home = home;
                        }

                        // Open url from the current page; forget the forward pages.
                        void visit(String url) {}

                        // Move back up to k pages and return the current page.
                        String back(int k) {
                            return home;
                        }

                        // Move forward up to k pages and return the current page.
                        String forward(int k) {
                            return home;
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        TabHistory tab = new TabHistory(next());
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next(), arg = next();
                            if (op.equals("visit")) tab.visit(arg);
                            else if (op.equals("back")) sb.append(tab.back(Integer.parseInt(arg))).append('\n');
                            else sb.append(tab.forward(Integer.parseInt(arg))).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys


                class TabHistory:
                    def __init__(self, home: str) -> None:
                        self.pages = [home]
                        self.cur = 0
                        self.last = 0

                    def visit(self, url: str) -> None:
                        self.cur += 1
                        if self.cur < len(self.pages):
                            self.pages[self.cur] = url
                        else:
                            self.pages.append(url)
                        self.last = self.cur

                    def back(self, k: int) -> str:
                        self.cur = max(0, self.cur - k)
                        return self.pages[self.cur]

                    def forward(self, k: int) -> str:
                        self.cur = min(self.last, self.cur + k)
                        return self.pages[self.cur]


                def main() -> None:
                    data = sys.stdin.read().split()
                    tab = TabHistory(data[1])
                    q, out = int(data[0]), []
                    for k in range(q):
                        op, arg = data[2 + 2 * k], data[3 + 2 * k]
                        if op == "visit":
                            tab.visit(arg)
                        elif op == "back":
                            out.append(tab.back(int(arg)))
                        else:
                            out.append(tab.forward(int(arg)))
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct TabHistory {
                    vector<string> pages;
                    int cur = 0, last = 0;
                    TabHistory(const string& h) : pages{h} {}

                    void visit(const string& url) {
                        cur++;
                        if (cur < (int)pages.size()) pages[cur] = url;
                        else pages.push_back(url);
                        last = cur;
                    }

                    string back(int k) {
                        cur = max(0, cur - k);
                        return pages[cur];
                    }

                    string forward(int k) {
                        cur = min(last, cur + k);
                        return pages[cur];
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    string home, op, arg, out;
                    cin >> q >> home;
                    TabHistory tab(home);
                    for (int i = 0; i < q; i++) {
                        cin >> op >> arg;
                        if (op == "visit") tab.visit(arg);
                        else if (op == "back") out += tab.back(stoi(arg)) + '\n';
                        else out += tab.forward(stoi(arg)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class TabHistory {
                        final ArrayList<String> pages = new ArrayList<>();
                        int cur = 0, last = 0;

                        TabHistory(String home) {
                            pages.add(home);
                        }

                        void visit(String url) {
                            cur++;
                            if (cur < pages.size()) pages.set(cur, url);
                            else pages.add(url);
                            last = cur;
                        }

                        String back(int k) {
                            cur = Math.max(0, cur - k);
                            return pages.get(cur);
                        }

                        String forward(int k) {
                            cur = Math.min(last, cur + k);
                            return pages.get(cur);
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        TabHistory tab = new TabHistory(next());
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next(), arg = next();
                            if (op.equals("visit")) tab.visit(arg);
                            else if (op.equals("back")) sb.append(tab.back(Integer.parseInt(arg))).append('\n');
                            else sb.append(tab.forward(Integer.parseInt(arg))).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("{q} news", """
                visit cricket
                visit scores
                visit weather
                back 2
                forward 1
                visit trains
                forward 5
                back 10
            """),
            _t("{q} home", """
                back 1
                forward 1
                visit a
                back 1
                forward 3
            """),
            _t("{q} start", """
                visit p1
                visit p2
                visit p3
                back 1
                back 1
                visit p9
                forward 1
                back 1
                forward 2
            """),
            _t("{q} x", """
                forward 100
            """),
            _t("{q} h", """
                visit a
                visit b
                visit c
                visit d
                back 3
                visit e
                forward 2
                back 1
                back 1
                forward 1
                forward 1
            """),
            _t("{q} same", """
                visit same
                visit same
                back 1
                back 1
                forward 2
            """),
            _t("{q} root", """
                visit one
                back 1
                visit two
                back 1
                forward 1
                back 5
                forward 5
            """),
            _t("{q} a", """
                visit b
                visit c
                back 2
                visit d
                visit e
                back 1
                forward 1
                back 3
                forward 1
            """),
        ],
        big=_browser_big,
    ),
    # ------------------------------------------------------------------ snapshot array
    problem(
        id="scoreboard-with-snapshots",
        title="Scoreboard with snapshots",
        difficulty="medium",
        track="dsa",
        patterns=["design", "binary-search", "hashing"],
        related=["algo-bs-basics", "algo-ads-design"],
        statement="""
            A cricket scoreboard has `n` slots numbered `0` to `n - 1`, all starting at `0`. The scorer can freeze a
            copy of the whole board at any moment and later ask what a slot showed in an old copy:

            - `set i v`: slot `i` now shows `v`.
            - `snap`: take a snapshot and print its id. Ids are `0, 1, 2, ...` in order.
            - `get i s`: print what slot `i` showed in snapshot `s`.

            Copying all `n` slots on every `snap` is too slow and uses too much memory. Find something better.
        """,
        input_format="""
            The first line has `n` and `q`. Each of the next `q` lines is `set i v`, `snap` or `get i s`. Every `s`
            is the id of a snapshot already taken.
        """,
        output_format="For every `snap` and `get`, print the answer on its own line.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ q ≤ 2·10^4", "0 ≤ v ≤ 10^9", "0 ≤ i < n"],
        hints=[
            "Most slots don't change between two snapshots. Store only the changes.",
            "For each slot, keep a list of (snapshot id at the time of the change, new value). If a slot changes twice before the next snap, only the last value matters.",
            "To read slot `i` in snapshot `s`, binary search that slot's list for the last change made while the current id was ≤ s.",
        ],
        approach="""
            Keep a counter `snap_id` (the id the *next* snapshot will get) and, for every slot, a history list of
            `(id, value)` pairs, sorted by `id` because ids only grow.

            - `set i v`: if slot `i`'s last pair already has `id == snap_id`, overwrite its value (several changes
              before one snapshot collapse to the last); otherwise append `(snap_id, v)`.
            - `snap`: print `snap_id` and add 1. Nothing is copied.
            - `get i s`: binary search slot `i`'s history for the last pair with `id ≤ s`. Its value is what the slot
              showed when snapshot `s` was taken. If there is none, the slot was still `0`.

            `set` and `snap` are O(1); `get` is **O(log c)** where `c` is the number of recorded changes for that
            slot. Memory is O(n + number of sets) instead of O(n × snapshots). Create the history lists lazily
            (a hash map) so untouched slots cost nothing.

            Trap: tagging a change with the id of the *last* snapshot instead of the next one, which makes a
            snapshot see changes made after it was taken.
        """,
        complexity="O(1) per set and snap, O(log c) per get",
        starter={
            "python": r"""
                import sys


                class SnapshotBoard:
                    def __init__(self, n: int) -> None:
                        self.n = n

                    def set(self, i: int, v: int) -> None:
                        # Slot i now shows v.
                        pass

                    def snap(self) -> int:
                        # Take a snapshot and return its id (0, 1, 2, ...).
                        return 0

                    def get(self, i: int, s: int) -> int:
                        # Return what slot i showed in snapshot s.
                        return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    board = SnapshotBoard(int(data[0]))
                    q, p, out = int(data[1]), 2, []
                    for _ in range(q):
                        op = data[p]
                        if op == "snap":
                            out.append(str(board.snap()))
                            p += 1
                        elif op == "set":
                            board.set(int(data[p + 1]), int(data[p + 2]))
                            p += 3
                        else:
                            out.append(str(board.get(int(data[p + 1]), int(data[p + 2]))))
                            p += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct SnapshotBoard {
                    int n;
                    SnapshotBoard(int n) : n(n) {}

                    // Slot i now shows v.
                    void set(int i, int v) {}

                    // Take a snapshot and return its id (0, 1, 2, ...).
                    int snap() { return 0; }

                    // Return what slot i showed in snapshot s.
                    int get(int i, int s) { return 0; }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    SnapshotBoard board(n);
                    string op, out;
                    for (int t = 0; t < q; t++) {
                        cin >> op;
                        if (op == "snap") {
                            out += to_string(board.snap()) + '\n';
                        } else {
                            int a, b;
                            cin >> a >> b;
                            if (op == "set") board.set(a, b);
                            else out += to_string(board.get(a, b)) + '\n';
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class SnapshotBoard {
                        final int n;

                        SnapshotBoard(int n) {
                            this.n = n;
                        }

                        // Slot i now shows v.
                        void set(int i, int v) {}

                        // Take a snapshot and return its id (0, 1, 2, ...).
                        int snap() {
                            return 0;
                        }

                        // Return what slot i showed in snapshot s.
                        int get(int i, int s) {
                            return 0;
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        SnapshotBoard board = new SnapshotBoard(Integer.parseInt(next()));
                        int q = Integer.parseInt(next());
                        StringBuilder sb = new StringBuilder();
                        for (int t = 0; t < q; t++) {
                            String op = next();
                            if (op.equals("snap")) {
                                sb.append(board.snap()).append('\n');
                            } else {
                                int a = Integer.parseInt(next());
                                int b = Integer.parseInt(next());
                                if (op.equals("set")) board.set(a, b);
                                else sb.append(board.get(a, b)).append('\n');
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from bisect import bisect_right


                class SnapshotBoard:
                    def __init__(self, n: int) -> None:
                        self.n = n
                        self.snap_id = 0
                        self.ids: dict[int, list[int]] = {}
                        self.vals: dict[int, list[int]] = {}

                    def set(self, i: int, v: int) -> None:
                        ids = self.ids.setdefault(i, [])
                        vals = self.vals.setdefault(i, [])
                        if ids and ids[-1] == self.snap_id:
                            vals[-1] = v
                        else:
                            ids.append(self.snap_id)
                            vals.append(v)

                    def snap(self) -> int:
                        self.snap_id += 1
                        return self.snap_id - 1

                    def get(self, i: int, s: int) -> int:
                        ids = self.ids.get(i)
                        if not ids:
                            return 0
                        j = bisect_right(ids, s)
                        return self.vals[i][j - 1] if j else 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    board = SnapshotBoard(int(data[0]))
                    q, p, out = int(data[1]), 2, []
                    for _ in range(q):
                        op = data[p]
                        if op == "snap":
                            out.append(str(board.snap()))
                            p += 1
                        elif op == "set":
                            board.set(int(data[p + 1]), int(data[p + 2]))
                            p += 3
                        else:
                            out.append(str(board.get(int(data[p + 1]), int(data[p + 2]))))
                            p += 3
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct SnapshotBoard {
                    int n, snapId = 0;
                    vector<vector<pair<int, int>>> hist;  // per slot: (snap id, value), ids increasing
                    SnapshotBoard(int n) : n(n), hist(n) {}

                    void set(int i, int v) {
                        auto& h = hist[i];
                        if (!h.empty() && h.back().first == snapId) h.back().second = v;
                        else h.push_back({snapId, v});
                    }

                    int snap() { return snapId++; }

                    int get(int i, int s) {
                        const auto& h = hist[i];
                        auto it = upper_bound(h.begin(), h.end(), make_pair(s, INT_MAX));
                        return it == h.begin() ? 0 : prev(it)->second;
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    SnapshotBoard board(n);
                    string op, out;
                    for (int t = 0; t < q; t++) {
                        cin >> op;
                        if (op == "snap") {
                            out += to_string(board.snap()) + '\n';
                        } else {
                            int a, b;
                            cin >> a >> b;
                            if (op == "set") board.set(a, b);
                            else out += to_string(board.get(a, b)) + '\n';
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class SnapshotBoard {
                        final int n;
                        int snapId = 0;
                        final HashMap<Integer, ArrayList<int[]>> hist = new HashMap<>();  // (snap id, value)

                        SnapshotBoard(int n) {
                            this.n = n;
                        }

                        void set(int i, int v) {
                            ArrayList<int[]> h = hist.computeIfAbsent(i, k -> new ArrayList<>());
                            if (!h.isEmpty() && h.get(h.size() - 1)[0] == snapId) h.get(h.size() - 1)[1] = v;
                            else h.add(new int[] {snapId, v});
                        }

                        int snap() {
                            return snapId++;
                        }

                        int get(int i, int s) {
                            ArrayList<int[]> h = hist.get(i);
                            if (h == null) return 0;
                            int lo = 0, hi = h.size();  // first change with id > s
                            while (lo < hi) {
                                int mid = (lo + hi) >>> 1;
                                if (h.get(mid)[0] <= s) lo = mid + 1;
                                else hi = mid;
                            }
                            return lo == 0 ? 0 : h.get(lo - 1)[1];
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        SnapshotBoard board = new SnapshotBoard(Integer.parseInt(next()));
                        int q = Integer.parseInt(next());
                        StringBuilder sb = new StringBuilder();
                        for (int t = 0; t < q; t++) {
                            String op = next();
                            if (op.equals("snap")) {
                                sb.append(board.snap()).append('\n');
                            } else {
                                int a = Integer.parseInt(next());
                                int b = Integer.parseInt(next());
                                if (op.equals("set")) board.set(a, b);
                                else sb.append(board.get(a, b)).append('\n');
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("3 {q}", """
                set 0 4
                snap
                set 0 6
                set 2 1
                snap
                get 0 0
                get 0 1
                get 2 0
                get 1 1
            """),
            _t("2 {q}", """
                snap
                snap
                set 1 9
                snap
                get 1 0
                get 1 1
                get 1 2
            """),
            _t("1 {q}", """
                snap
                get 0 0
            """),
            _t("4 {q}", """
                set 3 5
                set 3 6
                set 3 7
                snap
                set 3 8
                snap
                get 3 0
                get 3 1
            """),
            _t("5 {q}", """
                set 0 1
                set 1 2
                snap
                set 0 0
                snap
                set 1 0
                snap
                get 0 0
                get 0 1
                get 0 2
                get 1 0
                get 1 1
                get 1 2
            """),
            _t("100000 {q}", """
                set 99999 1000000000
                snap
                get 99999 0
                get 0 0
            """),
            _t("2 {q}", """
                set 0 3
                snap
                snap
                snap
                set 0 4
                snap
                get 0 0
                get 0 2
                get 0 3
            """),
            _t("3 {q}", """
                snap
                set 1 7
                get 1 0
                snap
                get 1 1
                set 1 8
                get 1 1
                snap
                get 1 2
            """),
        ],
        big=_snap_big,
    ),
    # ------------------------------------------------------------------ fixed-window rate limiter
    problem(
        id="fixed-window-request-gate",
        title="Request limit per time window",
        difficulty="easy",
        track="dsa",
        patterns=["design", "hashing"],
        related=["algo-hash-basics", "algo-sd-classics"],
        statement="""
            A payments API lets each user make at most `limit` requests per window of `window` seconds. Windows are
            fixed: the first covers seconds `0` to `window - 1`, the next `window` to `2·window - 1`, and so on.

            For each incoming request `user t`, print `ALLOW` if this user has made fewer than `limit` **allowed**
            requests so far in the window that contains `t`, otherwise print `DENY`. Denied requests don't count
            towards the limit.
        """,
        input_format="""
            The first line has `q`, `limit` and `window`. Each of the next `q` lines has a user name and a time `t`.
            Times never decrease.
        """,
        output_format="Print `ALLOW` or `DENY` for each request, one per line.",
        constraints=["1 ≤ q ≤ 2·10^4", "1 ≤ limit ≤ 10^4", "1 ≤ window ≤ 10^6", "0 ≤ t ≤ 10^9", "user names have 1 to 10 characters"],
        hints=[
            "Which window does time `t` fall in? A single division tells you.",
            "Per user, you only need to remember the current window's number and how many requests were allowed in it.",
            "When a request arrives in a newer window than the stored one, reset the count to zero first.",
        ],
        approach="""
            Time `t` lies in window number `t // window`. For each user keep just two numbers in a hash map: the
            window number they were last seen in and how many requests were allowed there.

            For a request `user t`: compute `w = t // window`. If the stored window differs from `w` (or the user is
            new), reset to `(w, 0)`; older windows can never matter again because time doesn't go back. Then, if the
            count is below `limit`, add one and print `ALLOW`; otherwise print `DENY` and leave the count alone.

            Each request is **O(1)** on average, and memory is O(number of users), no matter how high the request
            rate is.

            This is the simplest rate limiter. Its known weakness is the boundary burst: a user can send `limit`
            requests at the end of one window and `limit` more at the start of the next. Sliding-window logs and
            token buckets fix that at extra cost, a good thing to mention in a design discussion.

            Trap: counting denied requests, which would lock a user out for longer than the rule says.
        """,
        complexity="O(1) average per request, O(users) space",
        starter={
            "python": r"""
                import sys


                class WindowLimiter:
                    def __init__(self, limit: int, window: int) -> None:
                        self.limit = limit
                        self.window = window

                    def allow(self, user: str, t: int) -> bool:
                        # Return True if this request fits in the user's limit for t's window.
                        return False


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    gate = WindowLimiter(int(data[1]), int(data[2]))
                    out = []
                    for k in range(q):
                        ok = gate.allow(data[3 + 2 * k], int(data[4 + 2 * k]))
                        out.append("ALLOW" if ok else "DENY")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct WindowLimiter {
                    int limit, window;
                    WindowLimiter(int l, int w) : limit(l), window(w) {}

                    // Return true if this request fits in the user's limit for t's window.
                    bool allow(const string& user, long long t) { return false; }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q, limit, window;
                    cin >> q >> limit >> window;
                    WindowLimiter gate(limit, window);
                    string user, out;
                    for (int i = 0; i < q; i++) {
                        long long t;
                        cin >> user >> t;
                        out += gate.allow(user, t) ? "ALLOW\n" : "DENY\n";
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class WindowLimiter {
                        final int limit, window;

                        WindowLimiter(int limit, int window) {
                            this.limit = limit;
                            this.window = window;
                        }

                        // Return true if this request fits in the user's limit for t's window.
                        boolean allow(String user, long t) {
                            return false;
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        int limit = Integer.parseInt(next());
                        WindowLimiter gate = new WindowLimiter(limit, Integer.parseInt(next()));
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String user = next();
                            long t = Long.parseLong(next());
                            sb.append(gate.allow(user, t) ? "ALLOW\n" : "DENY\n");
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys


                class WindowLimiter:
                    def __init__(self, limit: int, window: int) -> None:
                        self.limit = limit
                        self.window = window
                        self.state: dict[str, list[int]] = {}  # user -> [window number, allowed count]

                    def allow(self, user: str, t: int) -> bool:
                        w = t // self.window
                        cur = self.state.get(user)
                        if cur is None or cur[0] != w:
                            cur = [w, 0]
                            self.state[user] = cur
                        if cur[1] < self.limit:
                            cur[1] += 1
                            return True
                        return False


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    gate = WindowLimiter(int(data[1]), int(data[2]))
                    out = []
                    for k in range(q):
                        ok = gate.allow(data[3 + 2 * k], int(data[4 + 2 * k]))
                        out.append("ALLOW" if ok else "DENY")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct WindowLimiter {
                    int limit, window;
                    unordered_map<string, pair<long long, int>> state;  // user -> {window number, allowed}
                    WindowLimiter(int l, int w) : limit(l), window(w) {}

                    bool allow(const string& user, long long t) {
                        long long w = t / window;
                        auto it = state.find(user);
                        if (it == state.end() || it->second.first != w) it = state.insert_or_assign(user, make_pair(w, 0)).first;
                        if (it->second.second < limit) {
                            it->second.second++;
                            return true;
                        }
                        return false;
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q, limit, window;
                    cin >> q >> limit >> window;
                    WindowLimiter gate(limit, window);
                    string user, out;
                    for (int i = 0; i < q; i++) {
                        long long t;
                        cin >> user >> t;
                        out += gate.allow(user, t) ? "ALLOW\n" : "DENY\n";
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class WindowLimiter {
                        final int limit, window;
                        final HashMap<String, long[]> state = new HashMap<>();  // user -> {window number, allowed}

                        WindowLimiter(int limit, int window) {
                            this.limit = limit;
                            this.window = window;
                        }

                        boolean allow(String user, long t) {
                            long w = t / window;
                            long[] cur = state.get(user);
                            if (cur == null || cur[0] != w) {
                                cur = new long[] {w, 0};
                                state.put(user, cur);
                            }
                            if (cur[1] < limit) {
                                cur[1]++;
                                return true;
                            }
                            return false;
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        int limit = Integer.parseInt(next());
                        WindowLimiter gate = new WindowLimiter(limit, Integer.parseInt(next()));
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String user = next();
                            long t = Long.parseLong(next());
                            sb.append(gate.allow(user, t) ? "ALLOW\n" : "DENY\n");
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("{q} 2 10", """
                asha 1
                asha 4
                asha 9
                ravi 9
                asha 10
                asha 19
                asha 20
            """),
            _t("{q} 1 60", """
                dev 0
                dev 59
                dev 60
                dev 61
                meera 61
            """),
            _t("{q} 3 1", """
                a 5
                a 5
                a 5
                a 5
                a 6
            """),
            _t("{q} 1 1000000", """
                x 999999
                x 1000000
                x 1999999
                x 1000000000
            """),
            _t("{q} 2 5", """
                u 0
                v 0
                u 1
                v 2
                u 3
                v 4
                u 5
                v 9
                u 9
                u 9
            """),
            _t("{q} 10000 3", """
                solo 7
            """),
            _t("{q} 2 100", """
                p 50
                p 60
                p 70
                p 80
                p 199
                p 200
                p 201
                p 202
            """),
            _t("{q} 1 2", """
                a 0
                b 0
                c 0
                a 1
                b 2
                c 3
                a 4
            """),
        ],
        big=_limiter_big,
    ),
    # ------------------------------------------------------------------ autocomplete
    problem(
        id="search-box-top-three-words",
        title="Top three suggestions for a search box",
        difficulty="hard",
        track="dsa",
        patterns=["design", "trie", "strings"],
        related=["algo-ads-trie", "algo-ads-design"],
        statement="""
            A recipe site's search box suggests words as you type. It learns from what people search:

            - `add word`: someone searched `word` once more (its count goes up by 1; a new word starts at 1).
            - `top prefix`: print the **three** best words that start with `prefix`: higher count first, and
              alphabetical order between equal counts. Print fewer if fewer exist, or `NONE` if no word matches.

            A word counts as starting with itself, so `top dal` can suggest `dal`.
        """,
        input_format="""
            The first line has `q`. Each of the next `q` lines is `add word` or `top prefix`, using lowercase
            letters only.
        """,
        output_format="For every `top`, print the suggested words separated by spaces, or `NONE`, on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "words and prefixes have 1 to 12 letters", "at least one `top`"],
        hints=[
            "Scanning every known word on every `top` is too slow. Which structure groups words by prefix?",
            "In a trie, every node stands for one prefix. What if each node kept its own best-three list, ready to print?",
            "Counts only go up. When a word's count rises, only nodes on its path change, and in each of them the word either joins the list or moves up. Re-sort at most four entries and keep three.",
        ],
        approach="""
            Build a **trie**; each node is one prefix. Next to the children, every node stores a tiny list of the
            (at most) three best words that pass through it, ordered by `(-count, word)`. A global map holds every
            word's count.

            **`add word`**: bump its count, then walk the word's path in the trie (creating nodes as needed). At each
            node, add the word to the list if it isn't there, sort the list by `(-count, word)` and cut it back to
            three. This is correct because counts only increase: no other word's position changes, so the only word
            that can enter a node's top three, or move up inside it, is the one just added. A word that was pushed
            out earlier can never come back without being added again, at which point we handle it.

            **`top prefix`**: walk down the prefix; if the path breaks, print `NONE`, else print that node's list.

            Each `add` costs O(L) list updates of constant size and each `top` costs O(L), where L ≤ 12 is the
            length, so the stream is **O(q·L)** overall.

            Traps: forgetting the alphabetical tie-break, and keeping only the top three *counts* instead of
            re-sorting by the full `(count, word)` key.
        """,
        complexity="O(L) per command (L = word length)",
        starter={
            "python": r"""
                import sys


                class Suggester:
                    def __init__(self) -> None:
                        pass

                    def add(self, word: str) -> None:
                        # Count one more search for word.
                        pass

                    def top(self, prefix: str) -> list[str]:
                        # Return up to 3 words starting with prefix: higher count first, then alphabetical.
                        return []


                def main() -> None:
                    data = sys.stdin.read().split()
                    box = Suggester()
                    q, out = int(data[0]), []
                    for k in range(q):
                        op, w = data[1 + 2 * k], data[2 + 2 * k]
                        if op == "add":
                            box.add(w)
                        else:
                            best = box.top(w)
                            out.append(" ".join(best) if best else "NONE")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct Suggester {
                    // Count one more search for word.
                    void add(const string& word) {}

                    // Return up to 3 words starting with prefix: higher count first, then alphabetical.
                    vector<string> top(const string& prefix) { return {}; }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    Suggester box;
                    string op, w, out;
                    for (int i = 0; i < q; i++) {
                        cin >> op >> w;
                        if (op == "add") {
                            box.add(w);
                        } else {
                            vector<string> best = box.top(w);
                            if (best.empty()) out += "NONE";
                            for (size_t j = 0; j < best.size(); j++) out += (j ? " " : "") + best[j];
                            out += '\n';
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class Suggester {
                        // Count one more search for word.
                        void add(String word) {}

                        // Return up to 3 words starting with prefix: higher count first, then alphabetical.
                        List<String> top(String prefix) {
                            return new ArrayList<>();
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        Suggester box = new Suggester();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next(), w = next();
                            if (op.equals("add")) {
                                box.add(w);
                            } else {
                                List<String> best = box.top(w);
                                sb.append(best.isEmpty() ? "NONE" : String.join(" ", best)).append('\n');
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys


                class Suggester:
                    def __init__(self) -> None:
                        self.count: dict[str, int] = {}
                        self.kids: list[dict[str, int]] = [{}]  # node 0 is the root (empty prefix)
                        self.best: list[list[str]] = [[]]

                    def _rank(self, w: str) -> tuple[int, str]:
                        return (-self.count[w], w)

                    def add(self, word: str) -> None:
                        self.count[word] = self.count.get(word, 0) + 1
                        node = 0
                        for ch in word:
                            nxt = self.kids[node].get(ch)
                            if nxt is None:
                                nxt = len(self.kids)
                                self.kids[node][ch] = nxt
                                self.kids.append({})
                                self.best.append([])
                            node = nxt
                            lst = self.best[node]
                            if word not in lst:
                                lst.append(word)
                            lst.sort(key=self._rank)
                            del lst[3:]

                    def top(self, prefix: str) -> list[str]:
                        node = 0
                        for ch in prefix:
                            node = self.kids[node].get(ch)
                            if node is None:
                                return []
                        return list(self.best[node])


                def main() -> None:
                    data = sys.stdin.read().split()
                    box = Suggester()
                    q, out = int(data[0]), []
                    for k in range(q):
                        op, w = data[1 + 2 * k], data[2 + 2 * k]
                        if op == "add":
                            box.add(w)
                        else:
                            best = box.top(w)
                            out.append(" ".join(best) if best else "NONE")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                struct Suggester {
                    unordered_map<string, int> count;
                    vector<array<int, 26>> kids;
                    vector<vector<string>> best;

                    Suggester() {
                        kids.push_back({});
                        kids[0].fill(-1);
                        best.emplace_back();
                    }

                    void add(const string& word) {
                        count[word]++;
                        auto better = [&](const string& a, const string& b) {
                            int ca = count[a], cb = count[b];
                            return ca != cb ? ca > cb : a < b;
                        };
                        int node = 0;
                        for (char ch : word) {
                            int c = ch - 'a';
                            if (kids[node][c] < 0) {
                                kids[node][c] = kids.size();
                                kids.push_back({});
                                kids.back().fill(-1);
                                best.emplace_back();
                            }
                            node = kids[node][c];
                            auto& lst = best[node];
                            if (find(lst.begin(), lst.end(), word) == lst.end()) lst.push_back(word);
                            sort(lst.begin(), lst.end(), better);
                            if (lst.size() > 3) lst.resize(3);
                        }
                    }

                    vector<string> top(const string& prefix) {
                        int node = 0;
                        for (char ch : prefix) {
                            node = kids[node][ch - 'a'];
                            if (node < 0) return {};
                        }
                        return best[node];
                    }
                };

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    Suggester box;
                    string op, w, out;
                    for (int i = 0; i < q; i++) {
                        cin >> op >> w;
                        if (op == "add") {
                            box.add(w);
                        } else {
                            vector<string> best = box.top(w);
                            if (best.empty()) out += "NONE";
                            for (size_t j = 0; j < best.size(); j++) out += (j ? " " : "") + best[j];
                            out += '\n';
                        }
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static class Suggester {
                        final HashMap<String, Integer> count = new HashMap<>();
                        final ArrayList<int[]> kids = new ArrayList<>();
                        final ArrayList<ArrayList<String>> best = new ArrayList<>();

                        Suggester() {
                            newNode();
                        }

                        int newNode() {
                            int[] k = new int[26];
                            Arrays.fill(k, -1);
                            kids.add(k);
                            best.add(new ArrayList<>());
                            return kids.size() - 1;
                        }

                        void add(String word) {
                            count.merge(word, 1, Integer::sum);
                            Comparator<String> better = (a, b) -> {
                                int ca = count.get(a), cb = count.get(b);
                                return ca != cb ? Integer.compare(cb, ca) : a.compareTo(b);
                            };
                            int node = 0;
                            for (int i = 0; i < word.length(); i++) {
                                int c = word.charAt(i) - 'a';
                                if (kids.get(node)[c] < 0) {
                                    int made = newNode();
                                    kids.get(node)[c] = made;
                                }
                                node = kids.get(node)[c];
                                ArrayList<String> lst = best.get(node);
                                if (!lst.contains(word)) lst.add(word);
                                lst.sort(better);
                                while (lst.size() > 3) lst.remove(lst.size() - 1);
                            }
                        }

                        List<String> top(String prefix) {
                            int node = 0;
                            for (int i = 0; i < prefix.length(); i++) {
                                node = kids.get(node)[prefix.charAt(i) - 'a'];
                                if (node < 0) return new ArrayList<>();
                            }
                            return best.get(node);
                        }
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = Integer.parseInt(next());
                        Suggester box = new Suggester();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            String op = next(), w = next();
                            if (op.equals("add")) {
                                box.add(w);
                            } else {
                                List<String> best = box.top(w);
                                sb.append(best.isEmpty() ? "NONE" : String.join(" ", best)).append('\n');
                            }
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            _t("{q}", """
                add paneer
                add pasta
                add paratha
                add pasta
                add poha
                top pa
                add paneer
                add paneer
                top pa
                top po
                top r
            """),
            _t("{q}", """
                add dal
                add dalia
                add dal
                top dal
                top dali
                top d
            """),
            _t("{q}", """
                top a
            """),
            _t("{q}", """
                add b
                add a
                add c
                add d
                top a
                top b
                add d
                add c
                add c
                top b
            """),
            _t("{q}", """
                add zz
                add zy
                add zx
                add zw
                top z
                add zw
                top z
                add zx
                add zx
                top z
            """),
            _t("{q}", """
                add aaaaaaaaaaaa
                top aaaaaaaaaaaa
                top aaaaaaaaaaaaa
                top aaaaa
            """),
            _t("{q}", """
                add mango
                add mango
                add mango
                add man
                add many
                add map
                top ma
                top man
                add map
                add map
                add map
                add map
                top ma
                top map
            """),
            _t("{q}", """
                add cat
                add car
                add cart
                add care
                add cab
                top ca
                top car
                add cab
                top ca
                add cart
                add care
                top car
                top cat
            """),
        ],
        big=_suggest_big,
    ),
]
