from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 6,
    "id": "java-col",
    "title": "Collections inside out",
    "goal": "Choose the right collection and explain how ArrayList, HashMap and friends work inside.",
}

API = "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/"

TOPICS = [
    topic(
        "java-col-overview", "The Collections framework", "core", 3, 4, 18,
        covers=[
            "Collection, List, Set, Queue, Map hierarchy (Map is not a Collection)",
            "Interfaces vs implementations: code to the interface",
            "Iterable and Iterator: what for-each really calls",
            "List.of, Set.of, Map.of immutables: no nulls, no duplicates, no changes",
            "Arrays.asList is fixed-size and backed by the array",
            "Collections utility class: sort, reverse, frequency, nCopies, empty and singleton lists",
            "Sequenced collections (Java 21): getFirst, getLast, addFirst, reversed",
        ],
        brief=md("""
            - `Iterable` → `Collection` → `List` (ordered, indexed), `Set` (no duplicates), `Queue`/`Deque` (ends). **`Map` is not a `Collection`**: it is its own root.
            - Declare the interface, build the class: `List<String> names = new ArrayList<>();`. Swapping the class later changes one line.
            - for-each calls `iterator()`, then `hasNext()` / `next()`. Anything `Iterable` works in for-each.
            - `List.of`, `Set.of`, `Map.of` give **unmodifiable** collections: any change throws `UnsupportedOperationException`, a `null` throws `NullPointerException`, `Set.of` with a duplicate throws `IllegalArgumentException`.
            - `Arrays.asList(arr)` is fixed-size and writes through to `arr`: `set` works, `add` throws.
            - `Collections` (with an s) holds static helpers: `sort`, `reverse`, `max`, `frequency`, `nCopies`, `emptyList`.
            - Java 21 **sequenced collections**: `getFirst()`, `getLast()`, `addFirst()`, `removeLast()`, `reversed()` on lists, deques, `LinkedHashSet`, `LinkedHashMap` and the sorted types.
            - **Trap:** `List.of(...)` looks like an `ArrayList` when printed, but `add` on it throws at run time, not at compile time.
        """),
        deep=md("""
            ### The family tree
            ```text
            Iterable
              └─ Collection
                   ├─ List        ArrayList, LinkedList
                   ├─ Set         HashSet, LinkedHashSet
                   │    └─ SortedSet → NavigableSet   TreeSet
                   └─ Queue       PriorityQueue
                        └─ Deque  ArrayDeque, LinkedList
            Map                   HashMap, LinkedHashMap
              └─ SortedMap → NavigableMap   TreeMap
            ```

            A `Map` holds key-value pairs, so it can't honour `Collection.add(E)`. It gives you three **views** instead: `keySet()`, `values()` and `entrySet()`. Removing a key from `keySet()` removes it from the map.

            ### Code to the interface
            ```java
            List<String> stations = new ArrayList<>();      // good
            ArrayList<String> stations2 = new ArrayList<>(); // ties every caller to one class
            ```

            Parameters and return types should be the widest interface that still says what you need: `Collection<T>` if you only loop, `List<T>` if order or indexes matter. Then a caller can pass a `LinkedList`, a `List.of` or a sublist view without changes.

            ### What for-each does
            ```java
            for (String s : stations) { ... }
            // is compiled to
            for (Iterator<String> it = stations.iterator(); it.hasNext(); ) {
                String s = it.next();
                ...
            }
            ```

            So any class that implements `Iterable<T>` (one method, `iterator()`) works in for-each. Arrays work too, but the compiler turns those into an index loop.

            ### Unmodifiable factories (Java 9+)
            ```java
            List<String> modes = List.of("UPI", "card", "netbanking");
            Map<String, Integer> fare = Map.of("SL", 450, "3A", 1180);
            modes.add("cash");          // UnsupportedOperationException
            List.of("a", null);         // NullPointerException
            Set.of("a", "a");           // IllegalArgumentException
            ```

            They are compact and thread-safe to share because nothing can change them. `Map.of` takes up to 10 pairs; use `Map.ofEntries(Map.entry(k, v), ...)` for more. Iteration order of `Set.of` and `Map.of` is deliberately unspecified and changes between JVM runs, so never depend on it. Even `List.of(1, 2).contains(null)` throws `NullPointerException`.

            `Arrays.asList` is older and different: the list is a window onto the array, so `set` changes the array, while `add` and `remove` throw because an array can't change length. It does allow `null`. `Arrays.asList(intArray)` gives a `List<int[]>` with one element, because generics don't take primitives.

            ### The Collections helpers
            `Collections.sort(list)`, `reverse`, `shuffle(list, new Random(seed))`, `max`/`min` (with an optional comparator), `frequency(c, x)`, `nCopies(n, x)`, `swap`, `disjoint(a, b)`, `emptyList()`, `singletonList(x)`, `unmodifiableList(list)` and `synchronizedList(list)`.

            ### Sequenced collections (Java 21)
            Before 21, "the last element" was `list.get(list.size() - 1)` for a list, `deque.peekLast()` for a deque, and a full loop for a `LinkedHashSet`. Java 21 added three interfaces, `SequencedCollection`, `SequencedSet` and `SequencedMap`, so every type with a defined order shares one vocabulary:

            ```java
            List<String> route = new ArrayList<>(List.of("Delhi", "Agra", "Jhansi"));
            route.getFirst();            // "Delhi"
            route.addLast("Bhopal");
            route.reversed();            // a reversed view: [Bhopal, Jhansi, Agra, Delhi]
            ```

            `getFirst()` on an empty list throws `NoSuchElementException`. `reversed()` is a view, not a copy. Maps get `firstEntry()`, `lastEntry()`, `pollFirstEntry()`, `putFirst()` and `reversed()`. `HashSet` and `HashMap` have no defined order, so they are not sequenced.

            Use it when: every Java program. Know the tree, declare interfaces, and reach for `List.of` when a list should never change.
        """),
        interview=[
            card("Why is `Map` not part of the `Collection` hierarchy?",
                 "A Collection is a group of single elements with `add(E)`; a Map stores key-value pairs and can't honour that contract. It exposes keySet(), values() and entrySet() as collection views instead.",
                 twists=["If you remove a key from `map.keySet()`, what happens to the map?"], trap=True),
            card("What's the difference between `Collection` and `Collections`?",
                 "`Collection` is the root interface for lists, sets and queues. `Collections` is a utility class of static methods: sort, reverse, unmodifiableList, synchronizedList, frequency and so on.",
                 twists=["Name three methods of `Collections` you've used in real code."]),
            card("How does `List.of` differ from `Arrays.asList` and `new ArrayList<>()`?",
                 "List.of is fully unmodifiable and rejects nulls. Arrays.asList is fixed-size but allows set and nulls, and writes through to the backing array. ArrayList is fully mutable and growable.",
                 twists=["`Arrays.asList(new int[]{1, 2, 3}).size()` returns what, and why?",
                         "Which of the three lets `set(0, x)` succeed?"], trap=True),
            card("What did sequenced collections add in Java 21?",
                 "Interfaces SequencedCollection, SequencedSet and SequencedMap that give every ordered collection getFirst, getLast, addFirst, addLast, removeFirst, removeLast and a reversed() view.",
                 twists=["Is `HashSet` a SequencedCollection? Is `LinkedHashSet`?"]),
            card("What do you need to make your own class usable in a for-each loop?",
                 "Implement `Iterable<T>` and return an `Iterator<T>` from `iterator()`. The compiler turns for-each into hasNext()/next() calls on that iterator.",
                 twists=["Why can a for-each over a list throw ConcurrentModificationException when you never called next()?"]),
        ],
        checks=[
            predict("""
                List<Integer> marks = List.of(78, 91, 64);
                System.out.println(marks);
                marks.add(88);
                System.out.println(marks);
                """, ["[78, 91, 64]\nError: UnsupportedOperationException", "[78, 91, 64]\n[78, 91, 64, 88]",
                      "Error: CompileError", "Error: UnsupportedOperationException"], 0,
                    "Printing works; the first change throws at run time. The compiler can't tell, because List.of returns a plain List."),
            predict("""
                String[] seats = {"A1", "A2", "A3"};
                List<String> view = Arrays.asList(seats);
                view.set(0, "W1");
                System.out.println(seats[0]);
                view.add("A4");
                """, ["A1\nError: UnsupportedOperationException", "W1", "W1\nError: UnsupportedOperationException", "A1"], 2,
                    "Arrays.asList writes through to the array, so seats[0] changes; add throws because the array can't grow."),
            predict("""
                Set<String> modes = Set.of("UPI", "card", "UPI");
                System.out.println(modes.size());
                """, ["2", "3", "Error: UnsupportedOperationException", "Error: IllegalArgumentException"], 3,
                    "Set.of rejects duplicate elements outright instead of silently dropping them like HashSet.add would."),
            predict("""
                int[] ids = {7, 8, 9};
                System.out.println(Arrays.asList(ids).size());
                """, ["3", "1", "Error: CompileError", "0"], 1,
                    "Generics can't hold int, so T becomes int[] and the list has one element: the whole array. Use Integer[] or IntStream."),
            predict("""
                List<String> route = new ArrayList<>(List.of("Delhi", "Agra", "Jhansi"));
                route.addFirst("Start");
                System.out.println(route.getLast() + " " + route.reversed());
                """, ["Jhansi [Jhansi, Agra, Delhi, Start]", "Start [Jhansi, Agra, Delhi, Start]",
                      "Jhansi [Start, Delhi, Agra, Jhansi]", "Error: CompileError"], 0,
                    "Java 21 lists have addFirst, getLast and reversed(); reversed() returns a view in reverse order."),
            concept("Which statement about the hierarchy is true?",
                    ["Map extends Collection", "Iterable extends Collection",
                     "Set extends List", "Deque extends Queue, which extends Collection"], 3,
                    "Deque is a double-ended Queue. Map is a separate root, Set is a sibling of List, and Collection extends Iterable, not the reverse."),
            concept("Why write `List<String> cart = new ArrayList<>();` rather than `ArrayList<String> cart = ...`?",
                    ["ArrayList is slower when declared as ArrayList", "The diamond operator only works with interfaces",
                     "Code depends only on the List contract, so the class can change in one place", "It makes the list thread-safe"], 2,
                    "Declaring the interface keeps callers independent of the implementation. Performance is identical."),
            review("An AI wrote this to add Tamil for some users. What happens?", """
                List<String> langs = List.of("en", "hi");
                if (user.wantsTamil()) {
                    langs.add("ta");
                }
                return langs;
                """, ["Line 1: List.of can't hold Strings",
                      "Line 3: List.of is unmodifiable, so add throws UnsupportedOperationException", "Line 5: returning a List.of leaks memory", "Nothing is wrong"], 1,
                     "The bug only appears for Tamil users, so tests that skip that branch pass. Start with `new ArrayList<>(List.of(...))` when you plan to add."),
            scenario("A Java 21 shopping app keeps 'recently viewed' product ids in a LinkedHashSet. The home screen needs the most recent one. What's the cleanest call?",
                     ["`recent.getLast()`", "Loop over the set and keep the last value", "`recent.get(recent.size() - 1)`",
                      "Copy into an ArrayList first"], 0,
                     "LinkedHashSet is a SequencedSet in Java 21, so getLast() is direct. Sets have no get(int) at all."),
            fill("Fill in so it prints how many votes candidate A got: `3`.", """
                List<String> votes = List.of("A", "B", "A", "C", "A");
                System.out.println(Collections.____(votes, "A"));
                """, ["count", "nCopies", "frequency", "occurrences"], 2,
                 "Collections.frequency counts elements equal to the given one. There is no count method, and nCopies builds a list.", expect="3"),
            order("Put the lines in order to print every item with an explicit iterator: `dal;rice;ghee;`.", [
                "List<String> items = List.of(\"dal\", \"rice\", \"ghee\");",
                "Iterator<String> it = items.iterator();",
                "while (it.hasNext()) {",
                "    System.out.print(it.next() + \";\");",
                "}",
            ], "This is exactly what a for-each loop compiles to: get the iterator, then hasNext/next until done.", expect="dal;rice;ghee;"),
        ],
        docs=API + "doc-files/coll-overview.html",
        hook=hook(
            "The framework is a railway: List is a numbered coach (seat 0, 1, 2), Set is a guest list at the gate (each name once), Queue is the ticket counter line, and Map is the PNR board, where you look up a booking by its number.",
            "Map stands apart from Collection. Declare the interface, pick the class.",
        ),
    ),
    topic(
        "java-col-lists", "ArrayList and LinkedList internals", "interview", 3, 5, 25,
        covers=[
            "ArrayList: a backing array, growth by about 1.5x, amortised O(1) add at the end",
            "Capacity is not size: new ArrayList<>(20) is still empty",
            "Insert or remove in the middle shifts elements: O(n)",
            "LinkedList: doubly linked nodes, poor cache use, O(n) get(i)",
            "remove(int index) vs remove(Object o) trap with List<Integer>",
            "subList views: write-through, and CME after the parent changes",
            "When LinkedList is the right choice (almost never)",
            "RandomAccess marker interface",
        ],
        brief=md("""
            - `ArrayList` wraps an `Object[]` plus a `size`. When the array is full it copies into one about **1.5x** bigger, so `add` at the end is **amortised O(1)**.
            - `new ArrayList<>(20)` sets **capacity**, not size: `size()` is 0 and `set(0, x)` throws.
            - `get(i)` is O(1). `add(i, x)` and `remove(i)` shift everything after `i`: O(n).
            - `LinkedList` is a chain of nodes with `prev`/`next` links. `get(i)` walks the chain: O(n). Each node is a separate object, so it uses more memory and misses the CPU cache.
            - On a `List<Integer>`, `remove(1)` removes **index** 1; `remove(Integer.valueOf(1))` removes the **value** 1.
            - `subList(a, b)` is a **view**: changes go through to the parent. Change the parent's size and the view throws `ConcurrentModificationException`.
            - `ArrayList` implements the empty marker `RandomAccess`; `LinkedList` doesn't.
            - **Trap:** "LinkedList is faster for inserts." Only if you already hold an iterator at that spot; finding the spot is O(n).
        """),
        deep=md("""
            ### ArrayList inside
            An `ArrayList` has two fields that matter: `Object[] elementData` and `int size`. `new ArrayList<>()` starts with a shared empty array and allocates room for 10 on the first `add`. When `size == elementData.length`, `grow()` makes a new array of `old + old / 2` (1.5x) and copies everything with `System.arraycopy`.

            ```java
            List<String> pnrs = new ArrayList<>();   // capacity 0, then 10 on the first add
            for (int i = 0; i < 11; i++) pnrs.add("P" + i);   // the 11th add grows 10 → 15
            ```

            Copying n elements sounds slow, but it happens rarely: after a grow to 1.5n, the next n/2 adds are plain array writes. Spread over all adds, the cost per add is a constant. That is **amortised O(1)**. A single add can still be O(n), which matters for latency-sensitive code such as a trading gateway: pre-size with `new ArrayList<>(expected)` or `ensureCapacity`.

            Capacity is not size. `new ArrayList<>(100)` is an empty list with room for 100; `set(0, x)` throws `IndexOutOfBoundsException` because there is no element 0 yet. `trimToSize()` shrinks the array to fit.

            Inserting at index `i` moves every element from `i` up by one; removing moves them down. `add(0, x)` on a list of a million elements copies a million references. Removing from the front in a loop is O(n²) in total.

            ### LinkedList inside
            ```text
            first → [prev|"A"|next] ⇄ [prev|"B"|next] ⇄ [prev|"C"|next] ← last
            ```

            Each element lives in its own `Node` object with `item`, `prev` and `next`. Adding or removing at either end is O(1). `get(i)` walks from whichever end is nearer, so it is O(n). Because nodes are scattered on the heap, walking them misses the CPU cache constantly; an `ArrayList` reads memory in order and the hardware prefetches it. A node is also roughly 24 bytes on top of the element, versus 4-8 bytes for an array slot. In practice `ArrayList` beats `LinkedList` even at many workloads that look "linked-list shaped".

            `LinkedList` also implements `Deque`, but `ArrayDeque` is faster for that job. The honest uses are rare: you walk with a `ListIterator` and insert or remove at the cursor many times, or you need a list and a deque that allow `null`.

            ### The remove trap
            `List<E>` has `remove(int index)` and `remove(Object o)`. With `List<Integer>`, an `int` argument picks the index version, because it matches without boxing:

            ```java
            List<Integer> tokens = new ArrayList<>(List.of(10, 20, 30, 1));
            tokens.remove(1);                  // removes index 1 (20) → [10, 30, 1]
            tokens.remove(Integer.valueOf(1)); // removes the value 1 → [10, 30]
            ```

            `remove(Object)` returns a `boolean`; `remove(int)` returns the removed element.

            ### subList views
            `list.subList(from, to)` (from inclusive, to exclusive) copies nothing. It is a window on the parent:

            ```java
            List<Integer> scores = new ArrayList<>(List.of(5, 6, 7, 8, 9));
            scores.subList(1, 4).clear();      // removes a range → [5, 9]
            ```

            Changes through the view, including `clear()` and `sort`, reach the parent. If the parent changes size behind the view's back, the next use of the view throws `ConcurrentModificationException`. Holding a small sublist of a huge list also keeps the whole parent alive. Copy it, `new ArrayList<>(list.subList(a, b))`, when you need to keep it.

            ### RandomAccess
            `RandomAccess` has no methods. It tells algorithms that `get(i)` is fast. `Collections.binarySearch` and `Collections.shuffle` check for it and use an index loop when present and an iterator otherwise, so they don't become O(n²) on a `LinkedList`. If you write generic code that indexes a `List`, check `list instanceof RandomAccess` or just use an iterator.

            `Vector` is the old synchronized `ArrayList` (it doubles when it grows). Don't use it in new code.

            Use it when: `ArrayList` is the default list. Reach for `ArrayDeque` for queues and stacks, and for `LinkedList` almost never.
        """),
        interview=[
            card("How does ArrayList grow, and why is add amortised O(1)?",
                 "It keeps an Object[] and, when full, copies into an array about 1.5x larger. Copying n items happens only after about n/2 cheap adds, so the average cost per add is constant, even though one add can be O(n).",
                 twists=["Why 1.5x and not +10 each time? What would the total cost be?",
                         "Your low-latency service sees a spike every few thousand inserts. Why, and how do you fix it?"]),
            card("ArrayList vs LinkedList: which is faster for inserting in the middle?",
                 "Usually ArrayList. LinkedList relinks in O(1) only once you are at the node, but getting there is O(n) and cache-unfriendly. ArrayList's shift is a fast System.arraycopy over contiguous memory.",
                 twists=["When would LinkedList genuinely win?"], trap=True),
            card("What does `list.remove(1)` do on a `List<Integer>` holding [1, 2, 3]?",
                 "It removes the element at index 1, giving [1, 3]. Overload resolution prefers remove(int) because no boxing is needed. Use remove(Integer.valueOf(1)) to remove the value 1.",
                 twists=["What do the two overloads return?"], trap=True),
            card("What is subList, and what can go wrong with it?",
                 "A view over a range of the parent list: changes write through, and subList(a, b).clear() deletes a range. If the parent is structurally changed, the view throws ConcurrentModificationException, and a kept sublist pins the whole parent in memory.",
                 twists=["How do you delete elements 100 to 199 from an ArrayList in one call?"]),
            card("What is the RandomAccess interface for?",
                 "It's a marker with no methods that says get(i) is fast. Library algorithms such as binarySearch and shuffle check it to choose index-based or iterator-based loops.",
                 twists=["Why doesn't LinkedList implement it?"]),
        ],
        checks=[
            predict("""
                List<Integer> tokens = new ArrayList<>(List.of(10, 20, 30, 1));
                tokens.remove(1);
                tokens.remove(Integer.valueOf(1));
                System.out.println(tokens);
                """, ["[20, 30]", "[10, 20, 30]", "[30, 1]", "[10, 30]"], 3,
                    "remove(1) removes index 1 (the 20); remove(Integer.valueOf(1)) removes the value 1."),
            predict("""
                List<Integer> scores = new ArrayList<>(List.of(5, 6, 7, 8, 9));
                scores.subList(1, 4).clear();
                System.out.println(scores);
                """, ["[5, 6, 7, 8, 9]", "[5, 9]", "[5, 8, 9]", "[6, 7, 8]"], 1,
                    "subList(1, 4) covers indexes 1-3 and is a view, so clear() removes 6, 7, 8 from the parent."),
            predict("""
                List<Integer> rows = new ArrayList<>(List.of(1, 2, 3, 4));
                List<Integer> head = rows.subList(0, 2);
                rows.add(5);
                System.out.println(head.size());
                """, ["Error: ConcurrentModificationException", "3", "2", "Error: IndexOutOfBoundsException"], 0,
                    "The parent changed size after the view was made, so the view refuses to be used."),
            predict("""
                List<String> seats = new ArrayList<>(20);
                System.out.println(seats.size());
                seats.set(0, "A1");
                """, ["20", "20\nError: IndexOutOfBoundsException", "0", "0\nError: IndexOutOfBoundsException"], 3,
                    "The constructor argument is capacity. The list is empty, so there is no index 0 to set."),
            concept("An ArrayList has capacity 10 and holds 10 elements. You add one more. What's the new capacity in OpenJDK?",
                    ["11", "20", "15", "16"], 2,
                    "grow() uses old + old/2, so 10 becomes 15. Vector doubles; ArrayList grows by half."),
            concept("What does 'amortised O(1)' mean for ArrayList.add at the end?",
                    ["Every single add is O(1)", "Averaged over many adds the cost is constant, though an occasional add copies the whole array",
                     "It's O(1) only if the list is sorted", "It's O(log n) on average"], 1,
                    "Rare O(n) copies are paid for by the many cheap adds between them."),
            review("An AI wrote this to total a day's UPI transactions held in a LinkedList of 2 lakh entries. It takes minutes. Why?", """
                long total = 0;
                for (int i = 0; i < txns.size(); i++) {
                    total += txns.get(i).amountPaise();
                }
                return total;
                """, ["Line 3: get(i) walks the linked list each time, making the loop O(n²)", "Line 1: total should be an int",
                      "Line 2: size() is O(n) on LinkedList", "Nothing is wrong; LinkedList is just slow"], 0,
                     "Each get(i) is O(n). A for-each loop uses the iterator and is O(n) overall. LinkedList.size() is a stored field, so it is O(1)."),
            scenario("An order-matching service keeps pending orders in an ArrayList and repeatedly calls `orders.remove(0)` to take the oldest. Profiling shows most time in System.arraycopy. What do you change?",
                     ["Switch to LinkedList and keep remove(0)", "Call trimToSize() after each remove",
                      "Use an ArrayDeque and poll() from the head", "Pre-size the ArrayList"], 2,
                     "remove(0) shifts every element. ArrayDeque removes from the head in O(1) with good cache use; LinkedList works but is slower and heavier."),
            fill("Fill in so the value 7 (not index 7) is removed and it prints `[8, 9]`.", """
                List<Integer> ids = new ArrayList<>(List.of(7, 8, 9));
                ids.remove(____);
                System.out.println(ids);
                """, ["7", "(long) 7", '"7"', "Integer.valueOf(7)"], 3,
                 "Only an Integer object picks remove(Object) and matches. A plain 7 is an index (out of bounds here); a Long 7 or a String is never equal to an Integer, so nothing is removed.",
                 expect="[8, 9]"),
            order("Put the lines in order so it prints `[1, 2, 30, 40, 5, 6]`.", [
                "List<Integer> nums = new ArrayList<>(List.of(1, 2, 3, 4, 5, 6));",
                "List<Integer> mid = nums.subList(2, 4);",
                "mid.replaceAll(x -> x * 10);",
                "System.out.println(nums);",
            ], "The sublist covers indexes 2 and 3; replaceAll through the view changes the parent.", expect="[1, 2, 30, 40, 5, 6]"),
            concept("Which of these is a real reason to choose LinkedList?",
                    ["You call get(i) a lot", "You walk with a ListIterator and insert or delete at the cursor many times",
                     "You need the least memory per element", "You need a fast stack"], 1,
                    "Only cursor-based edits are O(1) on a LinkedList. For stacks and queues ArrayDeque is faster; for indexing and memory ArrayList wins."),
        ],
        docs=API + "ArrayList.html",
        hook=hook(
            "An ArrayList is a row of numbered lockers. When the row is full, the staff move everything into a new row half as long again. A LinkedList is a treasure hunt: each clue tells you where the next one is, so reaching clue 500 means reading 499 clues first.",
            "ArrayList: fast by index, grows by half. LinkedList: fast only at a spot you're already standing on.",
        ),
    ),
    topic(
        "java-col-hashmap", "HashMap internals", "interview", 3, 6, 35,
        covers=[
            "Buckets: an array of nodes; hash spreading h ^ (h >>> 16) and index (n - 1) & hash",
            "put and get step by step: hash, bucket, then == or equals",
            "Collisions: linked lists that become red-black trees (treeify past 8, table at least 64)",
            "Load factor 0.75, threshold, resizing by doubling and the lo/hi split",
            "Null keys and values; get returning null is ambiguous",
            "Mutable keys break maps",
            "put return value, getOrDefault, putIfAbsent, computeIfAbsent, merge",
            "HashMap vs Hashtable vs ConcurrentHashMap",
        ],
        brief=md("""
            - A `HashMap` is an array of **buckets** (capacity a power of two, default 16). Each bucket holds a chain of nodes `(hash, key, value, next)`.
            - The key's `hashCode()` is **spread** with `h ^ (h >>> 16)`, then the bucket is `(n - 1) & hash`.
            - Lookup: find the bucket, then compare stored hash, then `==` or `equals`. So `equals` and `hashCode` must agree.
            - A chain longer than 8 turns into a **red-black tree** (only once the table has 64+ buckets; smaller tables resize instead). Worst case drops from O(n) to O(log n).
            - **Load factor 0.75**: when size passes capacity × 0.75 (12 for 16), the table **doubles** and nodes are redistributed.
            - One `null` key and many `null` values are allowed; `Hashtable` and `ConcurrentHashMap` allow neither.
            - Prefer `merge` and `computeIfAbsent` over get-check-put.
            - **Trap:** changing a field used by `hashCode` after the key is in the map makes the entry unreachable. Use immutable keys.
        """),
        deep=md("""
            ### The layout
            ```text
            table (capacity 16)
            [0] → (hash, null-key, v)
            [1]
            [5] → ("Pune", 4) → ("Goa", 9)      a collision chain
            ...
            [15]
            ```

            Each `Node` stores the key, the value, the key's spread hash (so it is never recomputed) and a `next` link. The table is created lazily on the first `put`.

            ### From key to bucket
            ```java
            static int hash(Object key) {
                int h;
                return (key == null) ? 0 : (h = key.hashCode()) ^ (h >>> 16);
            }
            int index = (table.length - 1) & hash;   // same as hash % length for powers of two
            ```

            With 16 buckets the index uses only the low 4 bits of the hash. Many real hash codes differ only in their high bits, so XOR-ing the top 16 bits into the bottom 16 lets those bits influence the bucket. Keeping the capacity a power of two turns the modulo into a single AND.

            ### put and get, step by step
            1. Compute the spread hash and the index.
            2. Empty bucket: place a new node there.
            3. Otherwise walk the chain. For each node, if `node.hash == hash` and (`node.key == key` or `key.equals(node.key)`), replace the value and return the old one.
            4. No match: append a node at the tail. If the chain is now longer than 8, treeify it.
            5. If `++size > threshold`, resize.

            `get` repeats steps 1 and 3 and returns `null` if nothing matches. Comparing the stored hash first means `equals` is called only on real candidates.

            ### Collisions and treeification
            Before Java 8 a bad hash function or a deliberate attack (many keys with one hash, "hash flooding") turned a bucket into a long list and lookups into O(n). Since Java 8, when a chain grows past `TREEIFY_THRESHOLD = 8` the bucket becomes a **red-black tree** ordered by hash and then, if the keys are `Comparable`, by `compareTo`. Lookups in that bucket become O(log n). If the whole table is smaller than `MIN_TREEIFY_CAPACITY = 64`, HashMap resizes instead, because a crowded small table usually just needs more buckets. A tree turns back into a list when a resize leaves it with 6 or fewer nodes. With a decent `hashCode` you almost never see trees: the expected chain length at load 0.75 is below 1.

            ### Load factor and resizing
            `threshold = capacity × loadFactor`. With the defaults (16, 0.75) the 13th entry triggers a resize to 32. Resizing allocates the new array and moves every node. Because the capacity doubles, a node in bucket `j` either stays at `j` or moves to `j + oldCapacity`, decided by one bit: `(hash & oldCapacity) == 0`. No hash is recomputed and each chain keeps its order.

            A lower load factor means fewer collisions and more memory; a higher one the reverse. If you know the size, pre-size it. `new HashMap<>(1000)` gives capacity 1024 but resizes at 768 entries; Java 19+ has `HashMap.newHashMap(1000)`, which sizes for 1000 mappings without a resize.

            ### Nulls
            The `null` key always hashes to 0 and lives in bucket 0. Because values can be `null` too, `get(k) == null` can mean "absent" or "present with null". Use `containsKey`, or avoid storing nulls. `getOrDefault(k, d)` returns the stored `null` when the key is present with a null value.

            ### Mutable keys
            ```java
            List<Integer> key = new ArrayList<>(List.of(1, 2));
            Map<List<Integer>, String> seen = new HashMap<>();
            seen.put(key, "x");
            key.add(3);                 // hashCode changes
            seen.get(key);              // null: we look in the wrong bucket
            seen.containsKey(List.of(1, 2));  // false: right bucket, but equals fails
            ```

            The entry still counts in `size()` and leaks. Use `String`, `Integer`, records with final fields, or other immutable keys.

            ### The useful methods
            - `put(k, v)` returns the previous value or `null`.
            - `putIfAbsent(k, v)`, `getOrDefault(k, d)`.
            - `computeIfAbsent(k, f)`: `groups.computeIfAbsent(city, c -> new ArrayList<>()).add(name)`.
            - `merge(k, 1, Integer::sum)`: counting in one call.
            - Iteration order is not insertion order and can change after a resize.

            ### HashMap vs Hashtable vs ConcurrentHashMap
            - **Hashtable** (Java 1.0): every method `synchronized` on the whole table, no null keys or values, default capacity 11 and modulo indexing. Legacy; don't use it.
            - **ConcurrentHashMap**: thread-safe without one global lock. Since Java 8 it uses CAS to fill an empty bin and locks only the first node of a busy bin; reads take no lock. Java 7 used 16 lock "segments". It rejects `null` because in concurrent code you can't follow `get` with `containsKey` to tell "absent" from "null". Its iterators are weakly consistent (no `ConcurrentModificationException`), and `compute`/`merge` are atomic per key.
            - **HashMap**: fastest, not thread-safe. Concurrent `put`s can lose entries; in Java 7 a concurrent resize could even create a cycle and hang `get` forever.

            Use it when: you need key lookup and don't care about order. Make keys immutable, pre-size big maps, and switch to `ConcurrentHashMap` the moment threads share it.
        """),
        interview=[
            card("Explain how `HashMap.put` works.",
                 "It spreads the key's hashCode (h ^ h>>>16), picks bucket (n-1) & hash, then walks that bucket comparing stored hash and equals. A match gets its value replaced; otherwise a node is appended, the bucket treeifies past 8 nodes, and the table doubles once size exceeds capacity × 0.75.",
                 twists=["Why must the capacity be a power of two?", "Why is the hash XOR-ed with its own top 16 bits?"]),
            card("What happens when two keys have the same hashCode?",
                 "They land in the same bucket and form a chain; equals tells them apart. Since Java 8 a chain longer than 8 in a table of at least 64 becomes a red-black tree, so the worst case is O(log n) rather than O(n).",
                 twists=["If every key returns hashCode 42, is the map still correct? How fast is it?",
                         "Why does HashMap resize instead of treeifying when the table has only 16 buckets?"], trap=True),
            card("What if you override equals but not hashCode?",
                 "Two equal objects will usually have different identity hash codes, so they go to different buckets: the map stores both and get with an equal but different instance returns null. The equals/hashCode contract requires equal objects to have equal hash codes.",
                 twists=["Is it a problem the other way round: same hashCode, different equals?"], trap=True),
            card("Why does ConcurrentHashMap reject null keys and values when HashMap allows them?",
                 "In a concurrent map, get(k) returning null can't be followed safely by containsKey(k) to tell absent from null, because another thread may change the map in between. Banning null removes the ambiguity.",
                 twists=["How does Java 8's ConcurrentHashMap avoid one big lock?"], trap=True),
            card("What is the load factor, and what does resizing cost?",
                 "The fraction of capacity allowed to fill before the table doubles; 0.75 by default. A resize allocates a new array and moves every node, O(n) for that call, but each node only stays at j or moves to j + oldCap.",
                 twists=["You'll store 10 lakh entries. How do you avoid repeated resizes?"]),
            card("HashMap vs Hashtable vs ConcurrentHashMap?",
                 "HashMap: unsynchronized, allows one null key and null values. Hashtable: legacy, every method synchronized on the whole table, no nulls. ConcurrentHashMap: thread-safe with fine-grained locking and CAS, lock-free reads, atomic compute/merge, no nulls.",
                 twists=["Is `Collections.synchronizedMap(new HashMap<>())` as good as ConcurrentHashMap?"]),
        ],
        checks=[
            predict("""
                List<Integer> key = new ArrayList<>(List.of(1, 2));
                Map<List<Integer>, String> seen = new HashMap<>();
                seen.put(key, "x");
                key.add(3);
                System.out.println(seen.get(key) + " " + seen.containsKey(List.of(1, 2)) + " " + seen.size());
                """, ["null false 1", "null true 1", "x true 1", "x false 0"], 0,
                    "The key's hash changed, so get looks in another bucket; [1, 2] finds the right bucket but equals now fails. The entry is still counted."),
            predict("""
                Map<String, Integer> stock = new HashMap<>();
                System.out.println(stock.put("atta", 5) + " " + stock.put("atta", 8) + " " + stock.get("atta"));
                """, ["5 5 8", "5 8 8", "null null 8", "null 5 8"], 3,
                    "put returns the previous value: null the first time, then 5. The map now holds 8."),
            predict("""
                Map<String, Integer> m = new HashMap<>();
                m.put(null, 1);
                m.put(null, 2);
                System.out.println(m.size() + " " + m.get(null));
                """, ["2 1", "Error: NullPointerException", "1 2", "1 1"], 2,
                    "HashMap allows one null key; the second put replaces its value."),
            predict("""
                Map<String, Integer> sugar = new HashMap<>();
                sugar.put("chai", null);
                System.out.println(sugar.getOrDefault("chai", 2) + " " + sugar.getOrDefault("coffee", 2));
                """, ["2 2", "null 2", "null null", "2 null"], 1,
                    "getOrDefault returns the default only when the key is absent. chai is present with a null value."),
            predict("""
                Map<String, Integer> count = new HashMap<>();
                for (String p : "upi card upi cash upi card".split(" ")) {
                    count.merge(p, 1, Integer::sum);
                }
                System.out.println(count.get("upi") + " " + count.get("card") + " " + count.get("cheque"));
                """, ["3 2 null", "3 2 0", "1 1 null", "Error: NullPointerException"], 0,
                    "merge inserts 1 for a new key and adds 1 otherwise. A key never seen returns null from get."),
            concept("A key's spread hash is 37 and the table has 16 buckets. Which bucket does it go to?",
                    ["2", "21", "5", "37"], 2,
                    "Index = (16 - 1) & 37 = 0b1111 & 0b100101 = 0b0101 = 5. It equals 37 % 16 because 16 is a power of two."),
            concept("A HashMap has 16 buckets and one bucket's chain grows past 8 nodes. What happens?",
                    ["The bucket becomes a red-black tree", "The new key is rejected",
                     "An exception is thrown", "The table resizes to 32 instead of treeifying"], 3,
                    "Treeification needs a table of at least 64 buckets; below that HashMap assumes it just needs more buckets."),
            review("An AI wrote this key class for a cache of train fares. Lookups with a new `Route(\"NDLS\", \"BCT\")` always miss. Why?", """
                final class Route {
                    final String from, to;
                    Route(String from, String to) { this.from = from; this.to = to; }
                    @Override public boolean equals(Object o) {
                        return o instanceof Route r && r.from.equals(from) && r.to.equals(to);
                    }
                }
                """, ["Line 4: equals should take a Route, not an Object", "hashCode isn't overridden, so equal routes land in different buckets",
                      "Line 1: the class must not be final", "Line 2: fields must be private"], 1,
                     "Without hashCode, each instance uses its identity hash. Writing it as `record Route(String from, String to) {}` gives matching equals and hashCode for free."),
            scenario("Eight threads count page hits with `hits.put(page, hits.get(page) + 1)` on a ConcurrentHashMap. Totals come out lower than the access log. What's wrong?",
                     ["The get-then-put is two separate steps; use `hits.merge(page, 1, Integer::sum)`", "ConcurrentHashMap is broken under load",
                      "Integer overflow", "The map needs a higher load factor"], 0,
                     "Each call is thread-safe, but two threads can read the same old count and both write old + 1. merge does the read-modify-write atomically per key."),
            fill("Fill in to group passengers by city. It should print `{Delhi=[Asha, Ravi], Pune=[Meera]}`.", """
                String[][] rows = {{"Asha", "Delhi"}, {"Meera", "Pune"}, {"Ravi", "Delhi"}};
                Map<String, List<String>> byCity = new TreeMap<>();
                for (String[] r : rows) {
                    byCity.____(r[1], k -> new ArrayList<>()).add(r[0]);
                }
                System.out.println(byCity);
                """, ["putIfAbsent", "compute", "getOrDefault", "computeIfAbsent"], 3,
                 "computeIfAbsent creates the list only for a new key and returns the list either way. putIfAbsent and getOrDefault want a value, not a function, and compute's function takes two arguments.",
                 expect="{Delhi=[Asha, Ravi], Pune=[Meera]}"),
            concept("With default settings, which insertion makes a new HashMap resize from 16 to 32 buckets?",
                    ["The 12th", "The 16th", "The 13th", "The 17th"], 2,
                    "Threshold is 16 × 0.75 = 12, and the resize happens when size goes above it, on the 13th entry."),
            order("Put the lines in order so a record works as a map key and it prints `GPO`.", [
                "record Pin(String city, int code) {}",
                "Map<Pin, String> office = new HashMap<>();",
                "office.put(new Pin(\"Pune\", 411001), \"GPO\");",
                "System.out.println(office.get(new Pin(\"Pune\", 411001)));",
            ], "A record's equals and hashCode use its components, so a new but equal Pin finds the entry. Records are immutable, which makes them safe keys.", expect="GPO"),
        ],
        docs=API + "HashMap.html",
        hook=hook(
            "A HashMap is a post office with numbered pigeonholes. The pincode on a letter (the hash) picks the hole at once; if a few letters share a hole, the clerk reads their full addresses (equals). When the holes get three-quarters full, the office moves to a building with twice as many.",
            "Hash picks the bucket, equals picks the entry. Never change a key after putting it in.",
        ),
    ),
    topic(
        "java-col-ordered", "LinkedHashMap, TreeMap and building an LRU cache", "interview", 3, 6, 35,
        covers=[
            "LinkedHashMap: a HashMap plus a doubly linked list of entries",
            "Insertion order vs access order (the accessOrder constructor flag)",
            "removeEldestEntry for an LRU cache, and an LRU from scratch with HashMap + linked list",
            "TreeMap as a red-black tree: O(log n), sorted keys, no null keys",
            "floorKey, ceilingKey, lowerKey, higherKey, headMap, tailMap, subMap",
            "NavigableSet and TreeSet",
            "Comparator consistency with equals",
        ],
        brief=md("""
            - `LinkedHashMap` = `HashMap` + a doubly linked list through the entries. Iteration follows **insertion order** by default; putting an existing key again keeps its place.
            - `new LinkedHashMap<>(16, 0.75f, true)` switches to **access order**: `get`, `put` and friends move the entry to the end.
            - Override `removeEldestEntry` to return `size() > capacity` and you have an **LRU cache** with O(1) get and put.
            - `TreeMap` is a **red-black tree**: keys stay sorted, get/put/remove are O(log n). No `null` keys with natural ordering.
            - Navigation: `floorKey(k)` ≤ k, `ceilingKey(k)` ≥ k, `lowerKey` <, `higherKey` >. They return `null` when nothing fits.
            - `headMap(k)` is keys < k, `tailMap(k)` is keys ≥ k, `subMap(a, b)` is [a, b). All are live views.
            - `TreeSet` is the set version (`NavigableSet`): `floor`, `ceiling`, `first`, `pollFirst`, `descendingSet`.
            - **Trap:** a TreeMap treats keys as equal when `compare` returns 0, even if `equals` says they differ.
        """),
        deep=md("""
            ### LinkedHashMap
            Every entry of a `LinkedHashMap` is also a node in a doubly linked list (`before`/`after`), with `head` and `tail` pointers. Lookups still use the hash table; the list only fixes the iteration order and gives O(1) access to the oldest and newest entry.

            ```java
            Map<String, Integer> menu = new LinkedHashMap<>();
            menu.put("idli", 40); menu.put("dosa", 70); menu.put("vada", 30);
            menu.put("idli", 45);                  // value changes, position doesn't
            System.out.println(menu);              // {idli=45, dosa=70, vada=30}
            ```

            Pass `accessOrder = true` and every access moves the entry to the tail: `get`, `getOrDefault`, `put` on an existing key, `putIfAbsent`, `compute*` and `merge`. Iterating does not count. Because `get` reorders the list, it is a structural change in access-order mode: calling `get` while iterating over the same map throws `ConcurrentModificationException`.

            ### LRU cache in ten lines
            After every insertion `LinkedHashMap` calls `removeEldestEntry(eldest)`; returning `true` removes the head.

            ```java
            class LruCache<K, V> extends LinkedHashMap<K, V> {
                private final int capacity;
                LruCache(int capacity) {
                    super(16, 0.75f, true);        // access order
                    this.capacity = capacity;
                }
                @Override
                protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                    return size() > capacity;
                }
            }
            ```

            It isn't thread-safe. For a shared cache wrap it with `Collections.synchronizedMap` (every call, even `get`, takes the lock) or use a cache library such as Caffeine.

            Interviewers often forbid `LinkedHashMap` and ask for the structure itself: a `HashMap<K, Node>` for O(1) lookup plus a doubly linked list with sentinel head and tail for O(1) reordering.

            ```java
            V get(K k) {
                Node n = map.get(k);
                if (n == null) return null;
                unlink(n); addLast(n);                 // most recent at the tail
                return n.val;
            }
            void put(K k, V v) {
                Node n = map.get(k);
                if (n != null) { n.val = v; unlink(n); addLast(n); return; }
                if (map.size() == cap) {               // evict least recent
                    Node old = head.next; unlink(old); map.remove(old.key);
                }
                n = new Node(k, v); addLast(n); map.put(k, n);
            }
            ```

            The node stores its key so eviction can remove it from the map. Sentinels mean no null checks for first and last. Edge cases to mention: capacity 0 or 1, updating an existing key, and whether `put` of an existing key counts as a use (it should).

            ### TreeMap
            A `TreeMap` is a self-balancing **red-black tree**: every root-to-leaf path has the same number of black nodes, so the height stays below 2·log₂(n+1). get, put, remove and the navigation methods are all O(log n). Keys are ordered by `compareTo` or the comparator you pass. `put(null, v)` throws `NullPointerException` with natural ordering, because `null` can't be compared.

            ```java
            TreeMap<Integer, String> slab = new TreeMap<>(Map.of(
                0, "nil", 300_000, "5%", 700_000, "10%", 1_000_000, "15%"));
            slab.floorEntry(850_000).getValue();   // "10%": the slab that starts at or below
            slab.ceilingKey(850_000);              // 1000000
            slab.lowerKey(0);                      // null: nothing below
            slab.headMap(700_000);                 // {0=nil, 300000=5%}  (exclusive)
            slab.tailMap(700_000);                 // {700000=10%, 1000000=15%} (inclusive)
            ```

            `firstKey()` and `lastKey()` throw `NoSuchElementException` on an empty map; `firstEntry()` and `pollFirstEntry()` return `null`. The views from `headMap`, `tailMap`, `subMap` and `descendingMap` are live, and putting a key outside a view's range throws `IllegalArgumentException`. Each method has an overload with inclusive flags: `headMap(k, true)`.

            Real uses: "price at or before time t" in a tick store, tax or shipping slabs, the next free slot in a booking calendar, a leaderboard, and interval scheduling.

            ### TreeSet and NavigableSet
            `TreeSet` is a `TreeMap` with dummy values. `NavigableSet` gives `floor`, `ceiling`, `lower`, `higher`, `first`, `last`, `pollFirst`, `pollLast`, `headSet`, `tailSet`, `subSet` and `descendingSet`.

            ### Consistent with equals
            Sorted collections never call `equals`; two keys are the same when `compare(a, b) == 0`.

            ```java
            Map<String, Integer> cities = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
            cities.put("Delhi", 1);
            cities.put("DELHI", 2);
            System.out.println(cities);            // {Delhi=2}: original key kept, value replaced
            ```

            That's handy when intended and a nasty bug otherwise: a comparator on marks alone drops every student with a tied score. `BigDecimal` is the classic case: `new BigDecimal("1.0")` and `"1.00"` are not `equals` (different scale) but `compareTo` says 0, so a `HashSet` keeps both and a `TreeSet` keeps one. Break ties with `thenComparing` on a unique field.

            Use it when: `LinkedHashMap` for predictable order and LRU caches, `TreeMap`/`TreeSet` when you need sorted keys or "nearest key" queries.
        """),
        interview=[
            card("Design an LRU cache with O(1) get and put.",
                 "Combine a HashMap from key to node with a doubly linked list ordered by recency. get moves the node to the tail; put inserts at the tail and, when over capacity, removes the head node and its map entry. In Java, LinkedHashMap with accessOrder = true and removeEldestEntry does exactly this.",
                 twists=["Why must each list node store its key?", "How would you make it thread-safe, and what does that cost on reads?",
                         "Change it to evict the least frequently used item instead."]),
            card("What's the difference between insertion order and access order in LinkedHashMap?",
                 "Insertion order iterates in the order keys were first added; re-putting a key doesn't move it. Access order moves an entry to the end whenever it's read or written, so the head is the least recently used.",
                 twists=["Why does calling get inside a for-each over an access-ordered LinkedHashMap throw ConcurrentModificationException?"], trap=True),
            card("How is TreeMap implemented and what are its costs?",
                 "A red-black tree, a self-balancing BST whose height stays O(log n). get, put, remove, floorKey and ceilingKey are O(log n), iteration is in key order, and null keys aren't allowed with natural ordering.",
                 twists=["Why not use a plain unbalanced BST?", "TreeMap or HashMap for 10 lakh lookups by exact key?"]),
            card("Given a TreeMap of price ticks by timestamp, how do you get the price at 10:15:30 if no tick has that exact time?",
                 "floorEntry(t) returns the latest tick at or before t, in O(log n). It returns null if t is before the first tick.",
                 twists=["Now find the first tick strictly after t.", "Count ticks between 10:00 and 10:30."]),
            card("What does 'consistent with equals' mean for a comparator?",
                 "compare(a, b) == 0 exactly when a.equals(b). TreeMap and TreeSet use only compare, so an inconsistent comparator makes them merge elements that equals considers different, and breaks the Set/Map contracts.",
                 twists=["A HashSet and a TreeSet get the same two BigDecimals, 1.0 and 1.00. What are their sizes?"], trap=True),
        ],
        checks=[
            predict("""
                Map<String, Integer> seen = new LinkedHashMap<>(16, 0.75f, true);
                seen.put("home", 1);
                seen.put("cart", 2);
                seen.put("pay", 3);
                seen.get("home");
                System.out.println(seen.keySet());
                """, ["[home, cart, pay]", "[cart, pay, home]", "[pay, cart, home]", "[home, pay, cart]"], 1,
                    "Access order moves home to the end when it's read. The head (cart) is now the least recently used."),
            predict("""
                Map<String, Integer> menu = new LinkedHashMap<>();
                menu.put("idli", 40);
                menu.put("dosa", 70);
                menu.put("idli", 45);
                System.out.println(menu);
                """, ["{idli=45, dosa=70}", "{dosa=70, idli=45}", "{idli=40, dosa=70, idli=45}", "{idli=40, dosa=70}"], 0,
                    "In insertion-order mode a repeated put changes the value but keeps the key's first position."),
            predict("""
                TreeMap<Integer, String> slab = new TreeMap<>(Map.of(0, "nil", 300000, "5%", 700000, "10%", 1000000, "15%"));
                System.out.println(slab.floorEntry(850000).getValue() + " " + slab.ceilingKey(850000) + " " + slab.lowerKey(0));
                """, ["15% 1000000 null", "10% 700000 0", "10% 1000000 null", "Error: NullPointerException"], 2,
                    "floor is the largest key at or below 850000 (700000), ceiling the smallest at or above (1000000), and nothing is strictly below 0."),
            predict("""
                TreeMap<Integer, String> rank = new TreeMap<>();
                for (int r : new int[]{5, 12, 30, 47, 60}) rank.put(r, "s" + r);
                System.out.println(rank.headMap(30).size() + " " + rank.tailMap(30).size() + " " + rank.subMap(10, 50).keySet());
                """, ["3 2 [10, 50]", "3 3 [12, 30, 47]", "2 2 [12, 30]", "2 3 [12, 30, 47]"], 3,
                    "headMap excludes its bound, tailMap includes it, and subMap is [from, to)."),
            predict("""
                Map<String, Integer> cities = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
                cities.put("Delhi", 1);
                cities.put("DELHI", 2);
                System.out.println(cities);
                """, ["{DELHI=2, Delhi=1}", "{Delhi=2}", "{DELHI=2}", "{Delhi=1}"], 1,
                    "The comparator says the keys are equal, so the second put replaces the value and keeps the original key object."),
            predict("""
                Set<java.math.BigDecimal> hash = new HashSet<>(List.of(new java.math.BigDecimal("1.0"), new java.math.BigDecimal("1.00")));
                Set<java.math.BigDecimal> tree = new TreeSet<>(hash);
                System.out.println(hash.size() + " " + tree.size());
                """, ["2 1", "2 2", "1 1", "1 2"], 0,
                    "equals compares scale too, so HashSet keeps both. compareTo says they're numerically equal, so TreeSet keeps one."),
            predict("""
                TreeMap<String, Integer> t = new TreeMap<>();
                System.out.println(t.firstEntry());
                System.out.println(t.firstKey());
                """, ["null\nnull", "{}\nnull", "Error: NoSuchElementException", "null\nError: NoSuchElementException"], 3,
                    "The Entry-returning navigation methods return null on an empty map; firstKey and lastKey throw."),
            fill("Fill in so this LRU cache of size 2 prints `[1, 3]`.", """
                Map<Integer, String> lru = new LinkedHashMap<>(16, 0.75f, true) {
                    @Override
                    protected boolean removeEldestEntry(Map.Entry<Integer, String> e) {
                        return size() ____ 2;
                    }
                };
                lru.put(1, "a");
                lru.put(2, "b");
                lru.get(1);
                lru.put(3, "c");
                System.out.println(lru.keySet());
                """, [">=", "<", ">", "=="], 2,
                 "The check runs after the new entry is added, so evict only when size goes over the limit. `>=` and `==` evict one too many and keep a single entry.",
                 expect="[1, 3]"),
            review("An AI wrote this 'LRU' cache for an API gateway, but popular keys keep getting evicted. Why?", """
                class Lru<K, V> extends LinkedHashMap<K, V> {
                    private final int cap;
                    Lru(int cap) { super(); this.cap = cap; }
                    @Override protected boolean removeEldestEntry(Map.Entry<K, V> e) {
                        return size() > cap;
                    }
                }
                """, ["Line 4: removeEldestEntry must be public", "Line 3: super() keeps insertion order, so this evicts the oldest insert (FIFO), not the least recently used",
                      "Line 5: should be size() >= cap", "Nothing is wrong"], 1,
                     "Without `super(16, 0.75f, true)` reads don't move entries, so a key inserted early is evicted even if it's read every second."),
            scenario("A trading back-test stores prices in a `TreeMap<Long, Double>` keyed by epoch millis. Orders arrive at times with no tick. What should the fill price lookup use?",
                     ["`prices.floorEntry(t)`: the last known price at or before t", "`prices.get(t)` and skip the order if null",
                      "`prices.ceilingEntry(t)`: the next price", "A linear scan of the entries"], 0,
                     "floorEntry gives the latest price the trader could have seen. ceilingEntry would peek into the future, a classic look-ahead bias."),
            order("Put the lines in order: book the first free slot at or after 11:00 and print `1200 [900, 1030, 1500]`.", [
                "TreeSet<Integer> slots = new TreeSet<>(List.of(900, 1030, 1200, 1500));",
                "Integer next = slots.ceiling(1100);",
                "slots.remove(next);",
                "System.out.println(next + \" \" + slots);",
            ], "ceiling(1100) finds the smallest slot at or after 1100 (1200); removing it marks it booked.", expect="1200 [900, 1030, 1500]"),
            concept("In an access-ordered LinkedHashMap, which call does NOT move an entry to the end?",
                    ["get(k)", "put(k, v) on an existing key", "Iterating over entrySet()", "merge(k, 1, Integer::sum)"], 2,
                    "Reads and writes through the map's methods count as access; walking the views does not."),
        ],
        docs=API + "TreeMap.html",
        hook=hook(
            "A LinkedHashMap is a hotel register: the desk finds any guest by room number at once, and the register also lists them by check-in time. In access-order mode, every guest who orders room service moves to the bottom of the list, so the top is the guest nobody has heard from longest.",
            "LinkedHashMap remembers order; TreeMap keeps keys sorted and finds the nearest one in log n.",
        ),
    ),
    topic(
        "java-col-sets", "Sets and their implementations", "core", 3, 4, 20,
        covers=[
            "HashSet is a HashMap underneath (elements are keys, values a dummy)",
            "add returns false for a duplicate",
            "LinkedHashSet keeps insertion order; TreeSet keeps sorted order",
            "Set operations: retainAll (intersection), addAll (union), removeAll (difference) mutate in place",
            "EnumSet: a bit vector for enum constants",
            "equals/hashCode rules for elements; don't mutate elements inside a set",
            "Choosing a set",
        ],
        brief=md("""
            - A `Set` holds each element once, judged by `equals` (hash sets) or `compareTo`/comparator (tree sets).
            - `HashSet` is a `HashMap` whose keys are your elements and whose values are one shared dummy object. O(1) average `add`, `contains`, `remove`; no order.
            - `add` returns `false` when the element was already there: a free duplicate check.
            - `LinkedHashSet` remembers insertion order. `TreeSet` keeps elements sorted, O(log n), with `floor`/`ceiling`.
            - Set algebra mutates the receiver: `a.retainAll(b)` intersection, `a.addAll(b)` union, `a.removeAll(b)` difference. Copy first if you need `a` later.
            - `EnumSet.of(...)`, `range`, `allOf`, `noneOf`, `complementOf`: a bitmask, very fast and compact.
            - Elements need consistent `equals` and `hashCode`; a record gives you both.
            - **Trap:** overriding `equals` without `hashCode` lets "duplicate" objects into a `HashSet`.
        """),
        deep=md("""
            ### HashSet is a HashMap
            ```java
            public class HashSet<E> ... {
                private transient HashMap<E, Object> map;
                private static final Object PRESENT = new Object();
                public boolean add(E e) { return map.put(e, PRESENT) == null; }
            }
            ```

            Everything about `HashMap` applies: buckets, load factor 0.75, treeified buckets, one `null` element allowed, no defined iteration order. `add` returns `true` only when the element is new, which turns duplicate detection into one call:

            ```java
            Set<String> seen = new HashSet<>();
            for (String pnr : bookings) {
                if (!seen.add(pnr)) System.out.println("double booking " + pnr);
            }
            ```

            ### The three general-purpose sets
            - **HashSet**: fastest membership tests; iteration order looks random and can change as it grows.
            - **LinkedHashSet**: a `LinkedHashMap` underneath; iterates in insertion order at a small extra memory cost. Removing duplicates while keeping first-seen order is `new ArrayList<>(new LinkedHashSet<>(list))`. In Java 21 it is a `SequencedSet` with `getFirst`, `getLast` and `reversed`.
            - **TreeSet**: a red-black tree; sorted iteration and `first`, `last`, `floor`, `ceiling`, `headSet`, `tailSet` in O(log n). It rejects `null` with natural ordering and treats elements as duplicates when the comparator returns 0.

            ```java
            Set<String> byLength = new TreeSet<>(Comparator.comparing(String::length));
            byLength.addAll(List.of("tea", "dal", "roti"));
            System.out.println(byLength);           // [tea, roti]: "dal" has the same length as "tea"
            ```

            ### Set algebra
            ```java
            Set<String> mine = new TreeSet<>(List.of("java", "python", "sql"));
            Set<String> job = Set.of("python", "go", "sql");

            Set<String> match = new TreeSet<>(mine); match.retainAll(job);   // [python, sql]
            Set<String> extra = new TreeSet<>(mine); extra.removeAll(job);   // [java]
            Set<String> all = new TreeSet<>(mine);   all.addAll(job);        // [go, java, python, sql]
            ```

            Each method changes the set it is called on and returns whether it changed. `Collections.disjoint(a, b)` tells you whether two collections share nothing, without building a new set. With streams you can also write `mine.stream().filter(job::contains).collect(Collectors.toSet())`.

            ### EnumSet
            For enum elements, `EnumSet` stores one bit per constant: a single `long` when the enum has up to 64 constants, a `long[]` beyond that. `contains` is a bit test, `addAll` is an OR, and iteration follows declaration order.

            ```java
            enum Perm { READ, WRITE, DELETE, SHARE }
            EnumSet<Perm> viewer = EnumSet.of(Perm.READ);
            EnumSet<Perm> editor = EnumSet.range(Perm.READ, Perm.DELETE);   // [READ, WRITE, DELETE]
            EnumSet<Perm> denied = EnumSet.complementOf(editor);            // [SHARE]
            ```

            It replaces old bit-flag `int` constants with type safety and readable output. It rejects `null`.

            ### Rules for elements
            1. If `a.equals(b)`, then `a.hashCode() == b.hashCode()`. Break this and equal objects sit in different buckets, so the set holds both.
            2. Don't change an element's `equals`/`hashCode` fields while it's in a hash set; `contains` and `remove` will look in the wrong bucket. For tree sets, don't change fields the comparator reads.
            3. Prefer immutable elements: `String`, boxed numbers, records with immutable fields, enums.

            ### Choosing
            - Only membership? `HashSet`.
            - Need the order things arrived in? `LinkedHashSet`.
            - Need sorted output, min/max, or "nearest" queries? `TreeSet`.
            - Elements are enum constants? `EnumSet`.
            - Fixed set known up front? `Set.of(...)`.

            Use it when: you need uniqueness, fast "have I seen this?" checks, or set algebra such as matching skills to a job description.
        """),
        interview=[
            card("How does HashSet work internally?",
                 "It wraps a HashMap: each element is a key and the value is one shared dummy object. add calls map.put and returns true if there was no previous mapping, so it inherits HashMap's hashing, buckets and O(1) average cost.",
                 twists=["What does `set.add(x)` return the second time, and how does the code know?"]),
            card("Two objects are equal by equals, but both end up in a HashSet. Why?",
                 "hashCode wasn't overridden consistently, so the two objects have different hashes and land in different buckets; equals is never even called. Override hashCode with the same fields as equals, or use a record.",
                 twists=["Could you get the opposite bug, where unequal objects are merged?"], trap=True),
            card("HashSet vs LinkedHashSet vs TreeSet?",
                 "HashSet: O(1) average, no order. LinkedHashSet: O(1) average, insertion order, a bit more memory. TreeSet: O(log n), sorted, navigation methods, uniqueness by comparator rather than equals.",
                 twists=["Remove duplicates from a list but keep the first occurrence order. Which set?"]),
            card("Why is EnumSet faster than HashSet for enums?",
                 "Each constant maps to one bit by ordinal, so the set is a long (or long[] beyond 64 constants). contains, add and set operations become bit operations with no hashing or boxing.",
                 twists=["What order does an EnumSet iterate in?"]),
        ],
        checks=[
            predict("""
                Set<String> pnr = new HashSet<>();
                System.out.println(pnr.add("4521") + " " + pnr.add("4521") + " " + pnr.size());
                """, ["true true 2", "true true 1", "false false 1", "true false 1"], 3,
                    "add returns false when the element is already present, and the set keeps one copy."),
            predict("""
                import java.util.*;

                public class Main {
                    static class Roll {
                        final int no;
                        Roll(int no) { this.no = no; }
                        @Override public boolean equals(Object o) { return o instanceof Roll r && r.no == no; }
                    }

                    public static void main(String[] args) {
                        Set<Roll> present = new HashSet<>();
                        present.add(new Roll(7));
                        present.add(new Roll(7));
                        System.out.println(present.size() + " " + present.contains(new Roll(7)));
                    }
                }
                """, ["1 true", "2 false", "2 true", "1 false"], 1,
                    "Without hashCode each Roll has its own identity hash, so the two equal objects go to different buckets and contains looks in a third."),
            predict("""
                Set<String> mine = new TreeSet<>(List.of("java", "python", "sql"));
                Set<String> job = new TreeSet<>(List.of("python", "go", "sql"));
                Set<String> match = new TreeSet<>(mine);
                match.retainAll(job);
                Set<String> extra = new TreeSet<>(mine);
                extra.removeAll(job);
                mine.addAll(job);
                System.out.println(match + " " + extra + " " + mine);
                """, ["[python, sql] [java] [go, java, python, sql]", "[java] [python, sql] [go, java, python, sql]",
                      "[python, sql] [go] [java, python, sql]", "[python, sql] [java] [java, python, sql, go]"], 0,
                    "retainAll keeps the common part, removeAll the difference, and addAll forms the union, each in place. TreeSet prints them sorted."),
            predict("""
                Set<String> stops = new LinkedHashSet<>();
                for (String s : List.of("pune", "delhi", "agra", "delhi", "pune")) stops.add(s);
                System.out.println(stops);
                """, ["[agra, delhi, pune]", "[pune, delhi, agra, delhi, pune]", "[delhi, pune, agra]", "[pune, delhi, agra]"], 3,
                    "LinkedHashSet keeps first-insertion order and ignores the repeats."),
            predict("""
                import java.util.*;

                public class Main {
                    enum Day { MON, TUE, WED, THU, FRI, SAT, SUN }

                    public static void main(String[] args) {
                        EnumSet<Day> classes = EnumSet.range(Day.TUE, Day.FRI);
                        System.out.println(classes + " " + EnumSet.complementOf(classes));
                    }
                }
                """, ["[TUE, FRI] [MON, SAT, SUN]", "[TUE, WED, THU] [MON, FRI, SAT, SUN]",
                      "[TUE, WED, THU, FRI] [MON, SAT, SUN]", "[TUE, WED, THU, FRI] [SUN, SAT, MON]"], 2,
                    "range is inclusive at both ends, and EnumSet iterates in declaration order."),
            predict("""
                Set<String> byLength = new TreeSet<>(Comparator.comparing(String::length));
                byLength.addAll(List.of("tea", "dal", "roti", "chai"));
                System.out.println(byLength);
                """, ["[tea, dal, roti, chai]", "[tea, roti]", "[chai, dal, roti, tea]", "[dal, chai]"], 1,
                    "A TreeSet calls two elements duplicates when the comparator returns 0. dal ties with tea and chai with roti, so only the first of each length stays."),
            concept("What does a HashSet store as the map value for each element?",
                    ["One shared dummy Object", "A count of how many times it was added", "The element again",
                     "Its hash code"], 0,
                    "HashSet maps every element to the same static PRESENT object; only the keys matter."),
            review("An AI wrote this to remove duplicate order ids while keeping the order customers placed them in. What's wrong?", """
                static List<String> dedupe(List<String> orderIds) {
                    return new ArrayList<>(new HashSet<>(orderIds));
                }
                """, ["Line 1: should return Set<String>", "Line 2: HashSet can't hold Strings",
                      "Line 2: HashSet doesn't preserve order; use LinkedHashSet", "Nothing is wrong"], 2,
                     "The duplicates go, but the order becomes the hash order. LinkedHashSet keeps first-seen order at the same O(n) cost."),
            scenario("A file-sharing app stores each user's permissions (READ, WRITE, DELETE, SHARE, ADMIN) as a HashSet<Perm>, and checking them shows up in profiles. What's the best change?",
                     ["Store them as a comma-separated String", "Use a List<Perm> and contains", "Use a TreeSet<Perm>",
                      "Use an EnumSet<Perm>"], 3,
                     "EnumSet is a bitmask: contains and containsAll are bit tests with no hashing or boxing, and it still reads like a set."),
            fill("Fill in so it prints the repeated ids in the order they repeat: `[4, 7, 4]`.", """
                Set<Integer> seen = new HashSet<>();
                List<Integer> dupes = new ArrayList<>();
                for (int id : new int[]{4, 7, 4, 9, 7, 4}) {
                    if (!seen.____(id)) dupes.add(id);
                }
                System.out.println(dupes);
                """, ["contains", "add", "remove", "put"], 1,
                 "add both records the id and returns false for a repeat. contains never adds anything, so every id looks new.", expect="[4, 7, 4]"),
            order("Put the lines in order so the common batches print without changing the original: `[2, 5] [1, 2, 3, 5]`.", [
                "Set<Integer> morning = new TreeSet<>(List.of(1, 2, 3, 5));",
                "Set<Integer> both = new TreeSet<>(morning);",
                "both.retainAll(Set.of(2, 5, 8));",
                "System.out.println(both + \" \" + morning);",
            ], "Copy first, then intersect the copy, so the original set is untouched.", expect="[2, 5] [1, 2, 3, 5]"),
            concept("You need the 5 smallest roll numbers and 'the next roll number after 1200' from a set. Which set fits?",
                    ["TreeSet", "LinkedHashSet", "HashSet", "EnumSet"], 0,
                    "Only TreeSet keeps elements sorted and offers higher(), ceiling() and ordered iteration."),
        ],
        docs=API + "Set.html",
        hook=hook(
            "A set is the attendance register at the college gate: a name is written once no matter how many times the student walks in. A HashSet files names by the first letter's drawer, a LinkedHashSet also keeps the sign-in order, and a TreeSet keeps the register alphabetical.",
            "A set keeps each element once. add() tells you if it was new.",
        ),
    ),
    topic(
        "java-col-queues", "Queue, Deque and PriorityQueue", "interview", 3, 5, 30,
        covers=[
            "Queue methods: offer/poll/peek return a value vs add/remove/element throw",
            "Deque: both ends; push/pop/peek as a stack, offer/poll as a queue",
            "ArrayDeque as stack and queue (circular array, no nulls); why not Stack or LinkedList",
            "PriorityQueue as a binary heap: O(log n) offer/poll, O(1) peek, O(n) remove(Object)",
            "Custom comparators and max-heaps; the b - a overflow trap",
            "Iteration order and toString of PriorityQueue are not sorted",
            "Top-k with a size-k heap",
            "Blocking queues preview: put/take, bounded queues, producer-consumer",
        ],
        brief=md("""
            - Each `Queue` operation has two forms: `add`/`remove`/`element` **throw** on failure; `offer`/`poll`/`peek` return `false` or `null`.
            - `Deque` works at both ends: `offerFirst`, `offerLast`, `pollFirst`, `pollLast`. As a stack, `push`/`pop`/`peek` all use the head.
            - `ArrayDeque` is a growable circular array: O(1) at both ends, cache-friendly, no `null` elements. Prefer it to `Stack` (synchronized, legacy) and `LinkedList`.
            - `PriorityQueue` is a **binary min-heap** in an array: `offer`/`poll` O(log n), `peek` O(1), `remove(x)`/`contains` O(n).
            - Max-heap: `new PriorityQueue<>(Comparator.reverseOrder())`. Never `(a, b) -> b - a`; it overflows.
            - Printing or iterating a `PriorityQueue` shows **heap order**, not sorted order. Only repeated `poll` gives sorted output.
            - `BlockingQueue` (`ArrayBlockingQueue`, `LinkedBlockingQueue`) adds `put`/`take` that wait: the core of producer-consumer.
            - **Trap:** a `Stack` prints bottom to top, an `ArrayDeque` used as a stack prints top first.
        """),
        deep=md("""
            ### Two families of methods
            - Insert: `add(e)` throws; `offer(e)` returns `false`.
            - Remove the head: `remove()` throws; `poll()` returns `null`.
            - Look at the head: `element()` throws; `peek()` returns `null`.

            The throwing forms suit "this can't happen" code; the value forms suit loops like `while ((x = q.poll()) != null)`. `add` fails only on a capacity-bounded queue (it throws `IllegalStateException`); on `ArrayDeque` or `PriorityQueue` it behaves like `offer`.

            ### Deque and ArrayDeque
            A `Deque` adds `First`/`Last` versions of every method. Used as a **queue** you `offer` at the tail and `poll` at the head; used as a **stack** you `push`, `pop` and `peek` at the head.

            `ArrayDeque` keeps elements in an array with `head` and `tail` indexes that wrap around, so both ends are O(1) and nothing shifts. It grows by copying when full. It forbids `null` because `poll` uses `null` to mean "empty".

            ```java
            Deque<Integer> stack = new ArrayDeque<>();
            stack.push(1); stack.push(2); stack.push(3);
            System.out.println(stack + " " + stack.peek());   // [3, 2, 1] 3
            ```

            `java.util.Stack` extends `Vector`: every method is synchronized, it can be indexed in the middle (breaking the stack idea), and it iterates bottom to top. `LinkedList` works as a deque but allocates a node per element. In BFS, monotonic stacks, undo histories and sliding windows, use `ArrayDeque`.

            ### PriorityQueue is a heap
            A binary heap is a complete binary tree stored in an array: the children of index `i` are `2i + 1` and `2i + 2`, and every parent is ≤ its children. The smallest element is always at index 0.

            - `offer` appends at the end and **sifts up** (swap with the parent while smaller): O(log n).
            - `poll` moves the last element to the root and **sifts down**: O(log n).
            - `peek` reads index 0: O(1).
            - `remove(Object)` and `contains` scan the array: O(n).
            - `new PriorityQueue<>(collection)` heapifies in O(n), faster than n offers.

            ```java
            PriorityQueue<Integer> pq = new PriorityQueue<>();
            for (int x : new int[]{5, 1, 4, 2, 3}) pq.offer(x);
            System.out.println(pq);            // [1, 2, 4, 5, 3]  heap order
            while (!pq.isEmpty()) System.out.print(pq.poll() + " ");  // 1 2 3 4 5
            ```

            Equal priorities come out in no guaranteed order; add a sequence number to the comparison if first-come-first-served matters. It's not thread-safe; use `PriorityBlockingQueue` across threads.

            ### Comparators and max-heaps
            ```java
            PriorityQueue<Integer> max = new PriorityQueue<>(Comparator.reverseOrder());
            PriorityQueue<int[]> byFare = new PriorityQueue<>(Comparator.comparingInt(a -> a[1]));
            ```

            `(a, b) -> b - a` looks like a max-heap but `b - a` overflows for large magnitudes: with `Integer.MIN_VALUE` and `5`, `MIN_VALUE - 5` wraps to a big positive number and the heap puts `MIN_VALUE` on top. Use `Integer.compare(b, a)` or `Comparator.reverseOrder()`.

            ### Top-k in O(n log k)
            To keep the k largest of a stream, hold a **min-heap of size k**: offer each item, and when the size passes k, poll the smallest. The heap root is the k-th largest so far.

            ```java
            PriorityQueue<Integer> top = new PriorityQueue<>();
            for (int s : scores) {
                top.offer(s);
                if (top.size() > k) top.poll();
            }
            ```

            Memory is O(k), which matters for a live leaderboard of crores of events. Sorting everything is O(n log n) and needs all items in memory.

            ### Blocking queues preview
            `java.util.concurrent.BlockingQueue` adds `put(e)` (waits while full) and `take()` (waits while empty), plus `offer(e, timeout, unit)` and `poll(timeout, unit)`. `ArrayBlockingQueue` is bounded, `LinkedBlockingQueue` is optionally bounded, `PriorityBlockingQueue` is a thread-safe heap, `DelayQueue` releases items after a delay, and `SynchronousQueue` hands each item straight to a waiting taker. A bounded queue gives **back-pressure**: fast producers wait instead of filling memory. Thread pools are built on them. The concurrency stage covers them in depth.

            Use it when: `ArrayDeque` for FIFO, LIFO and BFS; `PriorityQueue` for "always the smallest next": Dijkstra, scheduling, merging k sorted lists, top-k.
        """),
        interview=[
            card("What's the difference between `offer`/`poll`/`peek` and `add`/`remove`/`element`?",
                 "Same operations, different failure handling. offer returns false, poll and peek return null; add throws IllegalStateException on a full bounded queue, remove and element throw NoSuchElementException on an empty one.",
                 twists=["Why can't ArrayDeque store null, given these methods?"]),
            card("Why use ArrayDeque instead of Stack?",
                 "Stack extends Vector, so every call is synchronized, it exposes index access, and it's legacy. ArrayDeque is unsynchronized, O(1) at both ends, cache-friendly, and the Deque interface documents push/pop/peek as stack operations.",
                 twists=["You push 1, 2, 3 on each and print them. Do they print the same?"], trap=True),
            card("How is PriorityQueue implemented? Give the complexity of each operation.",
                 "A binary min-heap in an array: children of i at 2i+1 and 2i+2. offer and poll are O(log n) via sift up/down, peek is O(1), remove(Object) and contains are O(n), and building from a collection is O(n).",
                 twists=["Why does printing a PriorityQueue not show sorted order?", "How do you get a sorted list out of it?"], trap=True),
            card("How do you make a max-heap, and what's wrong with `(a, b) -> b - a`?",
                 "Pass Comparator.reverseOrder() or (a, b) -> Integer.compare(b, a). Subtraction can overflow for large or negative values and flip the sign, giving a wrong order with no error.",
                 twists=["Which input breaks `b - a`?"], trap=True),
            card("Find the k largest numbers in a stream of n numbers.",
                 "Keep a min-heap of size k: offer each number and poll when size exceeds k. Time O(n log k), memory O(k); the heap's root is the k-th largest.",
                 twists=["Why a min-heap and not a max-heap?", "What if k is close to n?"]),
        ],
        checks=[
            predict("""
                PriorityQueue<Integer> pq = new PriorityQueue<>();
                for (int x : new int[]{5, 1, 4, 2, 3}) pq.offer(x);
                System.out.println(pq);
                List<Integer> out = new ArrayList<>();
                while (!pq.isEmpty()) out.add(pq.poll());
                System.out.println(out);
                """, ["[1, 2, 3, 4, 5]\n[1, 2, 3, 4, 5]", "[1, 2, 4, 5, 3]\n[1, 2, 4, 5, 3]",
                      "[5, 1, 4, 2, 3]\n[1, 2, 3, 4, 5]", "[1, 2, 4, 5, 3]\n[1, 2, 3, 4, 5]"], 3,
                    "toString walks the heap array, which only guarantees the minimum first. Repeated poll yields sorted order."),
            predict("""
                Deque<Integer> deque = new ArrayDeque<>();
                Stack<Integer> stack = new Stack<>();
                for (int i = 1; i <= 3; i++) { deque.push(i); stack.push(i); }
                System.out.println(deque + " " + stack + " " + deque.peek() + " " + stack.peek());
                """, ["[3, 2, 1] [3, 2, 1] 3 3", "[1, 2, 3] [1, 2, 3] 3 3", "[3, 2, 1] [1, 2, 3] 3 3", "[3, 2, 1] [1, 2, 3] 3 1"], 2,
                    "Both pop 3 first, but ArrayDeque pushes at the head while Stack appends to the end of its Vector, so they print in opposite orders."),
            predict("""
                Queue<String> q = new ArrayDeque<>();
                System.out.println(q.poll());
                System.out.println(q.peek());
                q.remove();
                """, ["Error: NoSuchElementException", "null\nnull\nError: NoSuchElementException", "null\nnull\nnull",
                      "null\nError: NoSuchElementException"], 1,
                    "poll and peek return null on an empty queue; remove throws."),
            predict("""
                Queue<Integer> q = new java.util.concurrent.ArrayBlockingQueue<>(1);
                System.out.println(q.offer(1) + " " + q.offer(2));
                q.add(3);
                """, ["true false\nError: IllegalStateException", "true true", "true false", "true false\nError: NoSuchElementException"], 0,
                    "A full bounded queue makes offer return false and add throw IllegalStateException."),
            predict("""
                PriorityQueue<Integer> max = new PriorityQueue<>((a, b) -> b - a);
                max.offer(Integer.MIN_VALUE);
                max.offer(5);
                System.out.println(max.poll());
                """, ["5", "Error: ArithmeticException", "-2147483648", "0"], 2,
                    "MIN_VALUE - 5 overflows to a large positive number, so the comparator thinks MIN_VALUE is bigger. Integer.compare(b, a) gets it right."),
            predict("""
                PriorityQueue<int[]> byFare = new PriorityQueue<>(Comparator.comparingInt(t -> t[1]));
                byFare.offer(new int[]{12951, 2450});
                byFare.offer(new int[]{12301, 1980});
                byFare.offer(new int[]{22691, 2210});
                System.out.println(byFare.poll()[0] + " " + byFare.peek()[0]);
                """, ["12951 12301", "12301 12951", "22691 12301", "12301 22691"], 3,
                    "The comparator orders trains by fare (index 1): 1980 comes out first, then 2210 is at the head."),
            concept("Which PriorityQueue operation is O(n)?", ["offer", "remove(Object)", "peek", "poll"], 1,
                    "Finding an arbitrary element means scanning the array. offer and poll are O(log n), peek is O(1)."),
            review("An AI wrote this to show a live leaderboard's top scores, highest first. What's wrong?", """
                PriorityQueue<Integer> board = new PriorityQueue<>(Comparator.reverseOrder());
                board.addAll(scores);
                System.out.println("Leaderboard: " + board);
                """, ["Line 3: printing a heap shows array order, not sorted order", "Line 1: reverseOrder makes a min-heap",
                      "Line 2: addAll isn't allowed on PriorityQueue", "Nothing is wrong"], 0,
                     "Only the first element is guaranteed to be the maximum. Poll k times, or sort a copy, to print in order."),
            scenario("A payment service receives webhook events faster than its 4 workers can process them during sales, and memory climbs until the JVM dies. What's the right structure?",
                     ["An unbounded ConcurrentLinkedQueue", "A LinkedList with synchronized blocks around add",
                      "A PriorityQueue shared by all threads", "A bounded ArrayBlockingQueue with put/take, so receivers wait when it's full"], 3,
                     "A bounded blocking queue gives back-pressure: producers block (or time out with offer) instead of growing memory without limit."),
            fill("Fill in so the heap returns the largest fare first and it prints `9`.", """
                PriorityQueue<Integer> pq = new PriorityQueue<>(____);
                pq.offer(3);
                pq.offer(9);
                pq.offer(4);
                System.out.println(pq.poll());
                """, ["Comparator.naturalOrder()", "(a, b) -> a - b", "Comparator.reverseOrder()", "10"], 2,
                 "reverseOrder flips the natural order into a max-heap. The int 10 is just the initial capacity, so that heap is still a min-heap.",
                 expect="9"),
            order("Put the lines in order so it prints `[20, 1]`.", [
                "Deque<Integer> st = new ArrayDeque<>();",
                "st.push(1);",
                "st.push(2);",
                "int top = st.pop();",
                "st.push(top * 10);",
                "System.out.println(st);",
            ], "Push 1 then 2, pop the 2, push 20 back on top. A deque used as a stack prints from the top.", expect="[20, 1]"),
        ],
        docs=API + "PriorityQueue.html",
        hook=hook(
            "An ArrayDeque is a railway platform with doors at both ends: people can board or leave at either end. A PriorityQueue is a hospital emergency desk: whoever is most urgent is seen next, and the waiting room is not sorted, only the front chair is guaranteed.",
            "ArrayDeque for stacks and queues; PriorityQueue gives the smallest next, but only through poll.",
        ),
    ),
    topic(
        "java-col-iteration", "Iteration, fail-fast iterators and comparators", "interview", 3, 5, 30,
        covers=[
            "ConcurrentModificationException and modCount",
            "The removing-the-second-last-element quirk",
            "Removing while iterating with Iterator.remove or removeIf",
            "Fail-fast vs fail-safe (snapshot) and weakly consistent iterators",
            "Comparator.comparing, comparingInt, thenComparing, reversed, nullsFirst",
            "Where reversed() applies in a chain, and lambda type inference",
            "Sorting stability (TimSort) and the comparator contract",
            "Collections.sort vs List.sort",
        ],
        brief=md("""
            - Collections count structural changes in `modCount`. An iterator remembers the count; if it changes behind its back, `next()` throws `ConcurrentModificationException` (CME).
            - So `list.remove(x)` inside a for-each over the same list usually throws. Single-threaded code can get a CME.
            - Remove safely with `it.remove()` on an explicit `Iterator`, or `list.removeIf(x -> ...)`.
            - **Fail-fast** (ArrayList, HashMap): throw on concurrent change, best effort. **Snapshot** (CopyOnWriteArrayList): iterate a copy, never throw. **Weakly consistent** (ConcurrentHashMap): never throw, may or may not see new changes.
            - Build comparators: `Comparator.comparingInt(Student::marks).reversed().thenComparing(Student::name)`.
            - `reversed()` reverses **everything before it** in the chain.
            - Object sorts (`List.sort`, `Collections.sort`, `Arrays.sort(Object[])`) are **stable** TimSort; `Collections.sort(list)` just calls `list.sort(null)`.
            - **Trap:** removing the second-last element in a for-each doesn't throw; the loop just stops early and skips the last element's check.
        """),
        deep=md("""
            ### How fail-fast works
            `ArrayList` and `HashMap` keep a counter, `modCount`, bumped by every structural change (add, remove, clear, and `sort` for `ArrayList`; plain `set` doesn't count). An iterator copies it into `expectedModCount` when created and compares the two in every `next()`. Any mismatch throws `ConcurrentModificationException`.

            ```java
            List<String> coupons = new ArrayList<>(List.of("OLD10", "NEW20", "OLD5"));
            for (String c : coupons) {
                if (c.startsWith("OLD")) coupons.remove(c);   // CME on the next next()
            }
            ```

            The name says "concurrent", but one thread is enough: the loop and the `remove` are two users of the same list.

            ### The second-last quirk
            `hasNext()` only checks `cursor != size`; it doesn't check `modCount`. Remove the second-last element and the size drops to the cursor, so `hasNext()` returns `false`, the loop ends quietly, and the last element is never examined:

            ```java
            List<Integer> l = new ArrayList<>(List.of(1, 2, 3));
            for (Integer x : l) if (x == 2) l.remove(x);
            System.out.println(l);   // [1, 3], no exception
            ```

            Fail-fast is a debugging aid, not a guarantee. The docs say it is thrown "on a best-effort basis", so never rely on it for correctness.

            ### Removing correctly
            ```java
            Iterator<String> it = coupons.iterator();
            while (it.hasNext()) {
                if (it.next().startsWith("OLD")) it.remove();   // removes the element next() returned
            }
            coupons.removeIf(c -> c.startsWith("OLD"));          // Java 8+: shorter, and O(n) for ArrayList
            ```

            `it.remove()` keeps the iterator's count in sync. Calling it twice in a row, or before `next()`, throws `IllegalStateException`. `removeIf` on an `ArrayList` shifts elements once, while many `it.remove()` calls can be O(n²). For maps use `map.entrySet().removeIf(e -> ...)` or `map.values().removeIf(...)`. Index loops that remove must walk backwards, or the index skips the element after each removal.

            ### Fail-safe and weakly consistent
            - `CopyOnWriteArrayList` copies its array on every write; an iterator walks the array that existed when it started. It never throws CME, never sees later writes, and its `remove()` is unsupported. Good for read-mostly lists such as event listeners; terrible for frequent writes.
            - `ConcurrentHashMap` iterators are **weakly consistent**: they never throw CME and reflect some, all or none of the updates made during iteration.

            ### Building comparators
            ```java
            record Student(String name, int marks) {}
            Comparator<Student> rank = Comparator.comparingInt(Student::marks).reversed()
                                                 .thenComparing(Student::name);
            ```

            - `comparing(key)` uses the key's natural order; `comparing(key, cmp)` uses `cmp` for the key.
            - `comparingInt`/`comparingLong`/`comparingDouble` avoid boxing.
            - `thenComparing` breaks ties.
            - `reversed()` reverses the whole comparator built so far: `comparing(a).thenComparing(b).reversed()` reverses both a and b. Put it right after the key you want descending.
            - `Comparator.nullsFirst(Comparator.naturalOrder())` handles `null` keys instead of throwing.

            Type inference trap: `names.sort(Comparator.comparing(s -> s.length()).reversed())` doesn't compile. The lambda's type comes from the method chain's target, and `.reversed()` breaks that link, so `s` is seen as `Object`. Use a method reference (`String::length`) or a typed lambda (`(String s) -> s.length()`).

            ### Stability and the contract
            A sort is **stable** when equal elements keep their original relative order. Java's object sorts use TimSort, which is stable, so you can sort by city, then stably by marks, and students with equal marks stay grouped by city. `Arrays.sort(int[])` uses dual-pivot quicksort; stability doesn't matter for primitives.

            A comparator must be consistent: `sgn(compare(a, b)) == -sgn(compare(b, a))`, and transitive. TimSort can detect a broken one and throw `IllegalArgumentException: Comparison method violates its general contract!`. The usual culprits are random tie-breakers, subtraction that overflows, and comparing mutable fields while sorting.

            ### Collections.sort vs List.sort
            Since Java 8, `Collections.sort(list)` simply calls `list.sort(null)`. `List.sort` is the instance method; `ArrayList` overrides it to sort its array in place. Both throw `UnsupportedOperationException` on an unmodifiable list such as `List.of(...)`; sort a copy, or use `stream().sorted().toList()`.

            Use it when: you edit a collection while walking it, or you need a multi-key ordering such as rank lists, leaderboards and exam merit lists.
        """),
        interview=[
            card("What causes ConcurrentModificationException in single-threaded code?",
                 "Structurally changing a collection while iterating over it with a for-each or iterator, other than through the iterator itself. The iterator compares its expected modCount with the collection's on every next() and throws on mismatch.",
                 twists=["Your loop removes an element and no exception is thrown. How is that possible?",
                         "Does `list.set(i, x)` during iteration throw?"], trap=True),
            card("How do you remove elements while iterating?",
                 "Call remove() on an explicit Iterator after next(), or use removeIf with a predicate. For maps, use entrySet().removeIf or the entry iterator's remove.",
                 twists=["Why is removeIf usually faster than repeated it.remove() on an ArrayList?",
                         "An index-based loop removes items and skips some. Why, and how do you fix it?"]),
            card("Fail-fast vs fail-safe iterators?",
                 "Fail-fast iterators (ArrayList, HashMap) throw CME when the collection changes underneath, on a best-effort basis. Fail-safe ones iterate a snapshot (CopyOnWriteArrayList) or are weakly consistent (ConcurrentHashMap) and never throw, at the cost of possibly stale views.",
                 twists=["Why is CopyOnWriteArrayList a bad choice for a list that changes 10,000 times a second?"]),
            card("Sort students by marks descending, then name ascending.",
                 "`Comparator.comparingInt(Student::marks).reversed().thenComparing(Student::name)`. reversed() goes right after the marks key so it doesn't also flip the name order.",
                 twists=["What changes if you write `.thenComparing(Student::name).reversed()` instead?",
                         "Why doesn't `Comparator.comparing(s -> s.marks()).reversed()` compile?"], trap=True),
            card("Is Java's sort stable? Why does it matter?",
                 "Object sorts use TimSort and are stable: equal elements keep their input order. That lets you sort by a secondary key first and the primary key second, and keeps UI lists from jumping around between refreshes.",
                 twists=["Is Arrays.sort(int[]) stable? Does it matter?"]),
        ],
        checks=[
            predict("""
                List<Integer> l = new ArrayList<>(List.of(1, 2, 3));
                for (Integer x : l) {
                    if (x == 2) l.remove(x);
                }
                System.out.println(l);
                """, ["Error: ConcurrentModificationException", "[1, 3]", "[1, 2, 3]", "[1]"], 1,
                    "After removing 2 the size equals the cursor, so hasNext() is false and the loop ends without calling next() again."),
            predict("""
                List<String> coupons = new ArrayList<>(List.of("OLD10", "NEW20", "OLD5"));
                for (String c : coupons) {
                    if (c.startsWith("OLD")) coupons.remove(c);
                }
                System.out.println(coupons);
                """, ["Error: ConcurrentModificationException", "[NEW20, OLD5]", "[NEW20]", "Error: IllegalStateException"], 0,
                    "Removing OLD10 changes modCount; the next call to next() notices and throws."),
            predict("""
                List<Integer> cow = new java.util.concurrent.CopyOnWriteArrayList<>(List.of(1, 2, 3));
                int seen = 0;
                for (int x : cow) {
                    seen++;
                    if (x == 1) cow.add(99);
                }
                System.out.println(seen + " " + cow);
                """, ["4 [1, 2, 3, 99]", "Error: ConcurrentModificationException", "3 [1, 2, 3, 99]", "3 [1, 2, 3]"], 2,
                    "The iterator walks the snapshot taken when the loop started, so it sees 3 elements while the list itself now has 4."),
            predict("""
                import java.util.*;

                public class Main {
                    record Student(String name, int marks) {}

                    public static void main(String[] args) {
                        List<Student> merit = new ArrayList<>(List.of(
                            new Student("Ravi", 88), new Student("Asha", 92), new Student("Dev", 88), new Student("Meera", 75)));
                        merit.sort(Comparator.comparingInt(Student::marks).reversed().thenComparing(Student::name));
                        merit.forEach(s -> System.out.print(s.name() + " "));
                    }
                }
                """, ["Asha Ravi Dev Meera", "Asha Ravi Dev Meera Dev", "Meera Dev Ravi Asha", "Asha Dev Ravi Meera"], 3,
                    "Marks descending puts Asha first and Meera last; the tie at 88 is broken by name ascending, so Dev comes before Ravi."),
            predict("""
                List<String> w = new ArrayList<>(List.of("dal", "roti", "tea", "chai", "rice"));
                w.sort(Comparator.comparing(String::length).thenComparing(Comparator.naturalOrder()).reversed());
                System.out.println(w);
                """, ["[chai, rice, roti, dal, tea]", "[roti, rice, chai, tea, dal]", "[dal, tea, chai, rice, roti]",
                      "[tea, dal, roti, rice, chai]"], 1,
                    "reversed() at the end flips the whole chain: longest first and, within a length, reverse alphabetical."),
            predict("""
                List<String> names = new ArrayList<>(List.of("Asha", "Ravi", "Meera"));
                names.sort(Comparator.comparing(s -> s.length()).reversed());
                System.out.println(names);
                """, ["Error: CompileError", "[Asha, Ravi, Meera]", "[Meera, Asha, Ravi]", "Error: ClassCastException"], 0,
                    "With .reversed() chained on, the lambda can't take its type from sort's argument, so s is an Object and has no length(). String::length or (String s) -> fixes it."),
            predict("""
                List<String> rows = new ArrayList<>(List.of("Asha:80", "Ravi:70", "Meera:80", "Dev:70"));
                rows.sort(Comparator.comparingInt(r -> Integer.parseInt(r.split(":")[1])));
                System.out.println(rows);
                """, ["[Dev:70, Ravi:70, Meera:80, Asha:80]", "[Dev:70, Ravi:70, Asha:80, Meera:80]",
                      "[Asha:80, Meera:80, Ravi:70, Dev:70]", "[Ravi:70, Dev:70, Asha:80, Meera:80]"], 3,
                    "List.sort is stable: rows with equal marks keep their original relative order (Ravi before Dev, Asha before Meera)."),
            review("An AI wrote this to drop cancelled tickets from a waitlist. Testing with two cancelled tickets in a row crashes it. Why?", """
                for (Ticket t : waitlist) {
                    if (t.isCancelled()) {
                        waitlist.remove(t);
                    }
                }
                """, ["Line 1: for-each can't be used on a List",
                      "Line 2: isCancelled must be static", "Line 3: removing from the list during a for-each throws ConcurrentModificationException; use waitlist.removeIf(Ticket::isCancelled)", "Nothing is wrong"], 2,
                     "The for-each iterator sees the list change and throws on the next next(). removeIf does the removal safely in one pass."),
            scenario("A Spring service keeps a list of discount rules that request threads read thousands of times a second; an admin endpoint adds a rule a few times a day. Requests occasionally fail with ConcurrentModificationException. Best fix?",
                     ["Catch the exception and retry the request", "Store the rules in a CopyOnWriteArrayList (or swap in a new immutable list on each change)",
                      "Use a LinkedList", "Make the list static"], 1,
                     "Reads vastly outnumber writes, so copy-on-write is ideal: readers iterate a stable snapshot and never block or throw."),
            fill("Fill in so failing marks are dropped and it prints `[72, 45, 90]`.", """
                List<Integer> marks = new ArrayList<>(List.of(72, 31, 45, 18, 90));
                marks.____(m -> m < 40);
                System.out.println(marks);
                """, ["removeIf", "remove", "filter", "removeAll"], 0,
                 "removeIf takes a predicate and removes every match in one pass. remove and removeAll take objects, and List has no filter method.",
                 expect="[72, 45, 90]"),
            order("Put the lines in order to remove odd ticket numbers with an iterator and print `[4, 8]`.", [
                "List<Integer> tickets = new ArrayList<>(List.of(3, 4, 7, 8));",
                "Iterator<Integer> it = tickets.iterator();",
                "while (it.hasNext()) {",
                "    if (it.next() % 2 == 1) it.remove();",
                "}",
                "System.out.println(tickets);",
            ], "it.remove() deletes the element the last next() returned and keeps the iterator in sync, so no exception.", expect="[4, 8]"),
            concept("What does `Collections.sort(list)` do in Java 8 and later?",
                    ["Copies the list into an array, sorts it and returns a new list", "Uses quicksort, so it's not stable",
                     "Calls list.sort(null), which sorts in place using natural order", "Works only on ArrayList"], 2,
                    "It delegates to List.sort, which ArrayList implements by sorting its own array with stable TimSort."),
        ],
        docs=API + "Comparator.html",
        hook=hook(
            "An iterator is a ticket checker walking down a train with a passenger count written on a slip. If someone gets off without telling the checker, the count on the slip no longer matches and the checker stops the train. Telling the checker (it.remove) keeps the count right.",
            "Change a collection while looping only through the iterator or removeIf.",
        ),
    ),
    topic(
        "java-col-choosing", "Choosing a collection: the complexity table", "core", 3, 4, 22,
        covers=[
            "Time complexity of every common operation on each collection",
            "Memory overhead of boxed elements and node-based structures",
            "ArrayList by default",
            "HashMap vs TreeMap vs LinkedHashMap",
            "ArrayDeque over Stack and LinkedList",
            "Boxing traps: Integer == outside -128..127 and unboxing null",
            "Primitive collections and arrays when it matters",
        ],
        brief=md("""
            - **ArrayList**: get/set O(1), add at end amortised O(1), add/remove in the middle O(n), `contains` O(n).
            - **ArrayDeque**: both ends O(1). **LinkedList**: ends O(1), `get(i)` O(n).
            - **HashMap/HashSet**: get, put, contains O(1) average. **LinkedHashMap**: same, plus insertion or access order. **TreeMap/TreeSet**: O(log n), sorted, nearest-key queries.
            - **PriorityQueue**: offer/poll O(log n), peek O(1).
            - Defaults: `ArrayList`, `HashMap`, `HashSet`, `ArrayDeque`. Switch only for a reason you can name: order, sorting, priority, thread safety.
            - Boxed elements cost memory: an `ArrayList<Integer>` uses about 5x the memory of an `int[]` on a typical 64-bit JVM.
            - For millions of numbers use `int[]`/`long[]`, `BitSet`, or a primitive-collection library.
            - **Trap:** `list.get(i) == list.get(j)` compares `Integer` objects; it's true for 127 and usually false for 128. Use `equals`.
        """),
        deep=md("""
            ### The table
            Average cases; n is the number of elements.

            **Lists and deques**
            - `ArrayList`: `get`/`set` O(1); `add` at the end amortised O(1); `add(i, x)`/`remove(i)` O(n); `contains`/`indexOf` O(n).
            - `LinkedList`: add/remove at either end O(1); `get(i)` O(n); `contains` O(n); remove at an iterator's position O(1).
            - `ArrayDeque`: `offer`/`poll`/`push`/`pop`/`peek` at either end O(1); `contains` O(n); no index access.
            - `CopyOnWriteArrayList`: reads O(1), every write O(n) because it copies the array.

            **Sets and maps**
            - `HashMap`/`HashSet`: `get`/`put`/`remove`/`contains` O(1) average; worst case O(log n) for a treeified bucket of `Comparable` keys, O(n) otherwise. Iteration O(capacity + n).
            - `LinkedHashMap`/`LinkedHashSet`: same as hash versions, iteration O(n) in a defined order.
            - `TreeMap`/`TreeSet`: `get`/`put`/`remove`/`floor`/`ceiling`/`first` O(log n); in-order iteration O(n).
            - `EnumMap`/`EnumSet`: O(1) array or bit operations.

            **Priority**
            - `PriorityQueue`: `offer`/`poll` O(log n); `peek` O(1); `remove(x)`/`contains` O(n); build from a collection O(n).

            ### How to choose
            1. Need key → value? A **map**. Only "have I seen it?" A **set**. Ordered sequence with indexes? A **list**. Work from the ends? A **deque**. Always the smallest or largest next? A **priority queue**.
            2. Then pick the order you need: none (`Hash*`), arrival or recency (`LinkedHash*`), sorted (`Tree*`).
            3. Shared between threads? Use `java.util.concurrent` types (`ConcurrentHashMap`, `CopyOnWriteArrayList`, blocking queues), not `synchronized` wrappers around everything.

            ### Why ArrayList and ArrayDeque win so often
            Big-O hides constants. Arrays store references next to each other, so a loop reads memory in order and the CPU prefetches it. Node-based structures (`LinkedList`, `TreeMap`) chase pointers to scattered objects and miss the cache. Benchmarks routinely show `ArrayList` beating `LinkedList` even for inserts in the middle of lists with thousands of elements: shifting with one `System.arraycopy` is cheaper than walking half the nodes. `Stack` is synchronized and legacy; `LinkedList` allocates a node per element. `ArrayDeque` is the default stack and queue.

            ### HashMap, LinkedHashMap or TreeMap?
            - No order needed, fastest lookups: `HashMap`.
            - Predictable iteration (JSON output, a cart in the order items were added) or an LRU cache: `LinkedHashMap`.
            - Sorted keys, ranges, "nearest key at or below t": `TreeMap`.

            ### Memory and boxing
            Generics hold objects, so an `int` becomes an `Integer`. On a typical 64-bit HotSpot JVM with compressed references:
            - an `Integer` object is about 16 bytes, plus a 4-byte reference to it, so `ArrayList<Integer>` costs about 20 bytes per number against 4 for `int[]`;
            - a `HashMap` entry is a 32-byte node plus its table slot, plus the boxed key and value, so `HashMap<Integer, Integer>` is roughly 70 bytes per entry;
            - a `LinkedList` node adds about 24 bytes per element.

            Boxing also brings two classic bugs:

            ```java
            List<Integer> ids = List.of(127, 127, 128, 128);
            System.out.println(ids.get(0) == ids.get(1));   // true: cached Integer
            System.out.println(ids.get(2) == ids.get(3));   // false: two objects
            System.out.println(ids.get(2).equals(ids.get(3)));  // true
            ```

            `Integer.valueOf` caches -128 to 127, so `==` works by accident for small numbers and fails in production with real ids. The second bug: unboxing a `null` element (`int x = list.get(i);`) throws `NullPointerException`.

            ### When to go primitive
            For tens of millions of numbers, such as tick prices, sensor readings or graph adjacency lists in a contest:
            - `int[]`, `long[]`, `double[]`, grown by hand or with `Arrays.copyOf`.
            - `BitSet` for dense boolean flags (one bit each).
            - `IntStream`/`LongStream` for pipelines without boxing.
            - Libraries: fastutil, Eclipse Collections (`IntArrayList`, `IntIntHashMap`), HPPC, and Agrona in low-latency trading systems. They store primitives directly and avoid both the memory and the GC pressure.

            Project Valhalla aims to let generics hold value types without boxing; it's still in development and not part of Java 21.

            Use it when: every time you write `new`. Start from the defaults, name the requirement that justifies anything else, and measure before going primitive.
        """),
        interview=[
            card("Give the time complexity of get, put and contains for ArrayList, HashMap and TreeMap.",
                 "ArrayList: get O(1), add at end amortised O(1), contains O(n). HashMap: get/put/containsKey O(1) average, O(log n) worst for treeified Comparable keys. TreeMap: all O(log n), with sorted iteration.",
                 twists=["Which is faster for 1,000 lookups in a map of 50 keys? Does Big-O decide it?"]),
            card("When would you use TreeMap over HashMap?",
                 "When you need keys in sorted order or navigation: ranges (subMap), nearest key (floorKey, ceilingKey), first/last. HashMap is faster for pure exact-key lookups.",
                 twists=["You need both O(1) lookups and sorted output once a day. What do you do?"]),
            card("Why is `ArrayList<Integer>` expensive compared with `int[]`?",
                 "Each element is a separate Integer object (about 16 bytes) plus a 4-8 byte reference, so it takes around 5x the memory, more GC work, and cache misses when reading. int[] stores the values inline.",
                 twists=["Name two ways to store 5 crore ints without boxing."]),
            card("Why does `a.get(0) == a.get(1)` work for 100 and fail for 1000 in a List<Integer>?",
                 "Autoboxing uses Integer.valueOf, which caches -128 to 127, so small values share objects. Larger values are distinct objects and == compares references. Use equals or unbox to int.",
                 twists=["Could this test pass in development and fail in production?"], trap=True),
        ],
        checks=[
            predict("""
                List<Integer> ids = List.of(127, 127, 128, 128);
                System.out.println((ids.get(0) == ids.get(1)) + " " + (ids.get(2) == ids.get(3)) + " " + ids.get(2).equals(ids.get(3)));
                """, ["true true true", "true false false", "false false true", "true false true"], 3,
                    "Integer.valueOf caches -128..127, so 127 is one shared object and each boxed 128 is its own. equals compares values."),
            predict("""
                List<Integer> bills = new ArrayList<>(Arrays.asList(120, null, 80));
                int total = 0;
                for (int b : bills) total += b;
                System.out.println(total);
                """, ["200", "Error: NullPointerException", "0", "Error: CompileError"], 1,
                    "The loop variable is an int, so each element is unboxed; unboxing null throws."),
            concept("What is `TreeMap.get` in a map with n keys?", ["O(log n)", "O(1)", "O(n)", "O(n log n)"], 0,
                    "A red-black tree has height O(log n), and get walks one root-to-leaf path."),
            concept("Which operation is O(n) on an ArrayList?", ["get(i)", "set(i, x)", "add(x) at the end, on average", "contains(x)"], 3,
                    "contains scans elements one by one with equals. Index access is O(1) and appending is amortised O(1)."),
            concept("Which is the best general-purpose stack in modern Java?", ["Stack", "LinkedList", "ArrayDeque", "Vector"], 2,
                    "ArrayDeque has O(1) push/pop with a compact array and no synchronization. Stack and Vector lock every call; LinkedList allocates a node per element."),
            scenario("A ticket service looks up seat availability by train number millions of times a day and never needs the numbers in order. Which map?",
                     ["TreeMap", "HashMap", "LinkedHashMap", "A List of pairs"], 1,
                     "Pure exact-key lookups with no ordering are HashMap's job: O(1) average, less memory than LinkedHashMap, faster than TreeMap's O(log n)."),
            scenario("A station search box must list every station code starting with what the user typed (\"BA\" → BAM, BAN, BAU). The codes rarely change. What fits best?",
                     ["A TreeSet and `subSet(prefix, prefix + Character.MAX_VALUE)`", "A HashSet and a full scan per keystroke",
                      "A PriorityQueue of codes", "An ArrayList sorted on every keystroke"], 0,
                     "A sorted set turns a prefix query into a range query in O(log n + matches). A HashSet has no order, so it must scan everything."),
            scenario("A back-tester loads 6 crore int prices into an `ArrayList<Integer>` and dies with OutOfMemoryError on a 4 GB heap. What's the main fix?",
                     ["Use LinkedList instead", "Call trimToSize()",
                      "Store them in an int[] (or a primitive list such as fastutil's IntArrayList)", "Increase the load factor"], 2,
                     "Boxing costs about 20 bytes per price (over 1 GB here) plus GC load. An int[] needs 4 bytes each, about 240 MB."),
            review("An AI wrote this to find users who appear in both of two lists of about 2 lakh each. It takes minutes. What's wrong?", """
                List<String> common = new ArrayList<>();
                for (String u : todayUsers) {
                    if (yesterdayUsers.contains(u)) common.add(u);
                }
                """, ["Nothing is wrong",
                      "Line 1: common should be a LinkedList", "Line 2: for-each is slower than an index loop", "Line 3: List.contains is O(n), so the loop is O(n²); put yesterdayUsers in a HashSet first"], 3,
                     "4×10¹⁰ comparisons in the worst case. With a HashSet each lookup is O(1) and the whole job is O(n)."),
            fill("Fill in the best stack implementation so it prints `2`.", """
                Deque<Integer> stack = new ____<>();
                stack.push(1);
                stack.push(2);
                System.out.println(stack.pop());
                """, ["Stack", "ArrayDeque", "PriorityQueue", "ArrayList"], 1,
                 "ArrayDeque implements Deque. Stack, PriorityQueue and ArrayList aren't Deques, so assigning them to Deque doesn't compile.",
                 expect="2"),
            order("Put the lines in order so the fares print in the order they were added: `{SL=450, 3A=1180, 2A=1690}`.", [
                "Map<String, Integer> fare = new LinkedHashMap<>();",
                "fare.put(\"SL\", 450);",
                "fare.put(\"3A\", 1180);",
                "fare.put(\"2A\", 1690);",
                "System.out.println(fare);",
            ], "LinkedHashMap iterates in insertion order. A HashMap would print in hash order and a TreeMap in key order.",
                  expect="{SL=450, 3A=1180, 2A=1690}"),
        ],
        docs=API + "doc-files/coll-overview.html",
        hook=hook(
            "Choosing a collection is choosing a shop's storage: shelves in a row (ArrayList) when you count and reach by position, labelled drawers (HashMap) when you fetch by name, an alphabetical file cabinet (TreeMap) when you need order, and a token machine (PriorityQueue) when the most urgent goes first.",
            "Start with ArrayList, HashMap, HashSet and ArrayDeque. Change only for a reason you can name.",
        ),
    ),
    topic(
        "java-col-special", "EnumMap, WeakHashMap, IdentityHashMap and utilities", "mastery", 1, 5, 28,
        covers=[
            "EnumMap and EnumSet: arrays and bit vectors indexed by ordinal",
            "WeakHashMap for data attached to objects, and why it's a poor general cache",
            "IdentityHashMap: == instead of equals, and when identity matters",
            "Collections.unmodifiableX (a view) vs List.copyOf (a real copy)",
            "Synchronized wrappers and their limits (iteration, check-then-act)",
            "Arrays and Collections helpers worth knowing (binarySearch, rotate, deepToString, mismatch)",
        ],
        brief=md("""
            - `EnumMap<K, V>` stores values in an array indexed by `ordinal()`: faster and smaller than `HashMap`, iterates in declaration order, no `null` keys. Build it with `new EnumMap<>(Meal.class)`.
            - `WeakHashMap` holds keys **weakly**: once nothing else references a key, the GC may clear it and the entry disappears. Values are held strongly.
            - `IdentityHashMap` compares keys with `==` and `System.identityHashCode`, not `equals`. Use it to track *objects*, such as visited nodes while copying a graph.
            - `Collections.unmodifiableList(src)` is a read-only **view**: later changes to `src` show through. `List.copyOf(src)` is an immutable **snapshot** that rejects nulls.
            - `Collections.synchronizedList(...)` locks each call, but iteration and check-then-act still need `synchronized (list) { ... }`.
            - Handy helpers: `Collections.rotate`, `swap`, `nCopies`, `disjoint`; `Arrays.binarySearch` (sorted input only), `deepToString`, `mismatch`, `fill`, `copyOfRange`.
            - **Trap:** a `WeakHashMap` value that refers back to its key keeps the key alive forever.
        """),
        deep=md("""
            ### EnumMap
            ```java
            enum Meal { BREAKFAST, LUNCH, DINNER }
            Map<Meal, Integer> calories = new EnumMap<>(Meal.class);
            calories.put(Meal.DINNER, 650);
            calories.put(Meal.BREAKFAST, 400);
            System.out.println(calories);      // {BREAKFAST=400, DINNER=650}
            ```

            Inside is a plain `Object[]` with one slot per constant; `put` and `get` index it by `key.ordinal()`, so there is no hashing and no collisions. Iteration follows declaration order whatever order you inserted in. The constructor needs the `Class` object because erasure hides the enum type at run time. Keys can't be `null`; values can. `EnumSet` is the matching set: a bit vector (one `long` for up to 64 constants), so `containsAll` and set algebra are single bitwise operations. Both iterators are weakly consistent, so they never throw `ConcurrentModificationException`.

            Reach for them for state machines (`EnumMap<State, Handler>`), per-category counters and permission sets.

            ### WeakHashMap
            A **weak reference** doesn't stop the GC from collecting its object. `WeakHashMap` wraps every key in one; after the GC clears a key, the map removes the stale entry the next time you touch the map.

            ```java
            Map<Widget, Metadata> extra = new WeakHashMap<>();
            extra.put(widget, meta);   // when `widget` is unreachable elsewhere, the entry can vanish
            ```

            The honest use is attaching data to objects whose lifetime someone else controls, such as per-classloader or per-UI-component bookkeeping. It's a poor general cache:
            - entries vanish on GC timing, not on size or age;
            - equal-but-different keys still match by `equals`, so a lookup with a new equal key finds the entry even though the original key may vanish at any GC;
            - string literals and small boxed numbers are held by the JVM's pools, so those keys never go away;
            - a value that references its key keeps the key strongly reachable, so nothing is ever removed;
            - it isn't thread-safe.

            For real caches use a bounded cache library (Caffeine) with size or time limits.

            ### IdentityHashMap
            It deliberately breaks the `Map` contract: keys match only when they are the same object.

            ```java
            String a = new String("UPI"), b = new String("UPI");
            Map<String, Integer> byValue = new HashMap<>();
            Map<String, Integer> byIdentity = new IdentityHashMap<>();
            byValue.put(a, 1); byValue.put(b, 2);        // size 1: a.equals(b)
            byIdentity.put(a, 1); byIdentity.put(b, 2);  // size 2: a != b
            ```

            It stores keys and values alternately in one array with linear probing. Uses: tracking visited objects in a deep copy, serializer or cycle detector (where two equal objects must still be copied separately), and proxies or frameworks that tag specific instances.

            ### Views vs copies
            ```java
            List<String> src = new ArrayList<>(List.of("en"));
            List<String> view = Collections.unmodifiableList(src);
            List<String> snap = List.copyOf(src);
            src.add("hi");
            System.out.println(view + " " + snap);      // [en, hi] [en]
            ```

            Return `unmodifiableList(internal)` when callers should see live data but not change it. Return `List.copyOf(internal)` when they must not see later changes either, which is what defensive copies in immutable classes need. `List.copyOf` throws on `null` elements, and copying a list that is already unmodifiable usually returns it without copying.

            ### Synchronized wrappers
            `Collections.synchronizedList`, `synchronizedMap` and friends wrap every method in `synchronized (mutex)`. Each call is atomic; sequences are not:

            ```java
            if (!list.contains(x)) list.add(x);        // two threads can both add x
            synchronized (list) {                       // required for iteration and compound actions
                for (String s : list) process(s);
            }
            ```

            One lock for everything also means contention. Prefer `ConcurrentHashMap` (with `putIfAbsent`, `merge`) or `CopyOnWriteArrayList`.

            ### Helpers worth knowing
            - `Collections`: `rotate(list, k)`, `swap`, `reverse`, `shuffle(list, new Random(seed))`, `nCopies`, `frequency`, `disjoint`, `max`/`min` with a comparator, `emptyList`, `singletonList`, `reverseOrder()`, `addAll(c, a, b, c)`, `checkedList` (catches wrong types added through raw references).
            - `Arrays`: `sort` (and on a range), `parallelSort`, `binarySearch` (returns `-(insertionPoint) - 1` when absent; input must be sorted), `fill`, `setAll`, `copyOf`, `copyOfRange`, `equals`/`deepEquals`, `hashCode`, `toString`/`deepToString`, `mismatch` and `compare` (Java 9), `stream`.

            Use it when: an enum is the key, identity matters more than equality, data must die with its owner, or you must hand out a collection without letting callers change it.
        """),
        interview=[
            card("Why is EnumMap faster than HashMap for enum keys?",
                 "It's an array indexed by ordinal: no hashCode, no buckets, no collisions, and a compact layout. It also iterates in declaration order. It needs the enum's Class in the constructor because of type erasure.",
                 twists=["Can an EnumMap hold a null key? A null value?"]),
            card("How does WeakHashMap work, and is it a good cache?",
                 "Keys are held through weak references; once a key is unreachable elsewhere, the GC clears it and the map drops the entry on its next access. It's a poor cache: eviction depends on GC timing, pooled keys like string literals never go, values referencing keys prevent eviction, and it isn't thread-safe.",
                 twists=["A WeakHashMap keyed by String user ids never shrinks. Why?"], trap=True),
            card("When would you use IdentityHashMap?",
                 "When two equal objects must be treated as different, for example a visited set in a deep copy or serializer of an object graph, or tagging specific instances. It compares keys with == and uses identityHashCode.",
                 twists=["What does `get` return when you look up with an equal but different object?"]),
            card("Collections.unmodifiableList vs List.copyOf?",
                 "unmodifiableList is a read-only view, so changes to the underlying list are visible through it. List.copyOf creates an independent immutable copy that rejects nulls. Use copyOf for defensive copies.",
                 twists=["A class returns `Collections.unmodifiableList(items)` and calls itself immutable. Is it?"], trap=True),
            card("Is `Collections.synchronizedMap(new HashMap<>())` thread-safe?",
                 "Each method is, but compound actions (check-then-put) and iteration aren't unless you hold the map's lock yourself, and one lock serialises every call. ConcurrentHashMap gives atomic putIfAbsent/merge and much better concurrency.",
                 twists=["Why can iterating a synchronizedList still throw ConcurrentModificationException?"]),
        ],
        checks=[
            predict("""
                String a = new String("UPI"), b = new String("UPI");
                Map<String, Integer> byValue = new HashMap<>();
                Map<String, Integer> byIdentity = new IdentityHashMap<>();
                byValue.put(a, 1);
                byValue.put(b, 2);
                byIdentity.put(a, 1);
                byIdentity.put(b, 2);
                System.out.println(byValue.size() + " " + byIdentity.size() + " " + byIdentity.get("UPI"));
                """, ["1 2 null", "2 2 1", "1 1 2", "1 2 2"], 0,
                    "HashMap sees equal keys; IdentityHashMap sees two different objects. The literal \"UPI\" is a third object, so the identity lookup misses."),
            predict("""
                List<String> src = new ArrayList<>(List.of("en"));
                List<String> view = Collections.unmodifiableList(src);
                List<String> snap = List.copyOf(src);
                src.add("hi");
                System.out.println(view + " " + snap);
                """, ["[en] [en]", "[en, hi] [en, hi]", "[en] [en, hi]", "[en, hi] [en]"], 3,
                    "The unmodifiable wrapper is a live view of src; List.copyOf took a snapshot."),
            predict("""
                List<String> view = Collections.unmodifiableList(new ArrayList<>(List.of("en")));
                System.out.println(view.get(0));
                view.set(0, "hi");
                """, ["hi", "en", "en\nError: UnsupportedOperationException", "Error: UnsupportedOperationException"], 2,
                    "Reads work through the view; every mutator, set included, throws."),
            predict("""
                import java.util.*;

                public class Main {
                    enum Meal { BREAKFAST, LUNCH, DINNER }

                    public static void main(String[] args) {
                        Map<Meal, Integer> calories = new EnumMap<>(Meal.class);
                        calories.put(Meal.DINNER, 650);
                        calories.put(Meal.BREAKFAST, 400);
                        calories.put(Meal.LUNCH, 700);
                        System.out.println(calories);
                    }
                }
                """, ["{DINNER=650, BREAKFAST=400, LUNCH=700}", "{BREAKFAST=400, LUNCH=700, DINNER=650}",
                      "{BREAKFAST=400, DINNER=650, LUNCH=700}", "{LUNCH=700, DINNER=650, BREAKFAST=400}"], 1,
                    "EnumMap always iterates in the enum's declaration order, not insertion or alphabetical order."),
            predict("""
                int[][] grid = {{1, 2}, {3, 4}};
                System.out.println(Arrays.toString(grid[0]) + " " + Arrays.deepToString(grid) + " " + Arrays.mismatch(new int[]{1, 2, 3}, new int[]{1, 9, 3}));
                """, ["[1, 2] [[1, 2], [3, 4]] 1", "[1, 2] [[1, 2], [3, 4]] 9", "[1, 2] [[I, [I] 1", "[1, 2] [1, 2, 3, 4] -1"], 0,
                    "deepToString prints nested arrays (toString would print type codes). mismatch returns the first index where the arrays differ."),
            predict("""
                List<Integer> coaches = new ArrayList<>(List.of(1, 2, 3, 4, 5));
                Collections.rotate(coaches, 2);
                System.out.println(coaches);
                """, ["[3, 4, 5, 1, 2]", "[2, 1, 5, 4, 3]", "[4, 5, 1, 2, 3]", "[1, 2, 3, 4, 5]"], 2,
                    "rotate by 2 moves each element two places to the right, wrapping around: the last two end up first."),
            concept("When can a WeakHashMap entry disappear?",
                    ["When the map's size passes its capacity", "After a fixed timeout",
                     "When the value is garbage-collected", "After the key object is no longer strongly reachable from anywhere else and the GC clears it"], 3,
                    "Only the key is weak. The value is held strongly, which is why a value pointing back to its key blocks removal."),
            concept("Which is true of `Collections.synchronizedList(list)`?",
                    ["Iterating it from several threads is safe without extra locking", "Each single call is synchronized, but iteration and check-then-act need `synchronized (list)`",
                     "It copies the list on every write", "It allows concurrent writers without blocking"], 1,
                    "The wrapper locks per method. A loop is many calls, and contains-then-add is two, so both need the caller to hold the lock."),
            review("An AI wrote this to cache per-session data so it 'cleans itself up'. Memory still grows forever. Why?", """
                record SessionData(Session session, List<String> cart) {}
                Map<Session, SessionData> cache = new WeakHashMap<>();

                void remember(Session s) {
                    cache.put(s, new SessionData(s, new ArrayList<>()));
                }
                """, ["Line 5: each value holds a strong reference to its own key, so no key ever becomes unreachable", "Line 2: WeakHashMap can't hold records",
                      "Line 1: records can't contain lists", "Nothing is wrong"], 0,
                     "WeakHashMap holds values strongly. The value's session field keeps the key alive, so the GC can never clear it. Don't store the key in the value, or use a bounded cache."),
            scenario("A reporting thread loops over a `Collections.synchronizedList` of trades while the trading thread appends to it. Reports crash now and then with ConcurrentModificationException. What's the fix?",
                     ["Nothing; synchronizedList should prevent it", "Make the list volatile",
                      "Use an index loop instead of for-each", "Wrap the loop in `synchronized (trades) { ... }`, or switch to a CopyOnWriteArrayList or a snapshot copy"], 3,
                     "The wrapper locks each call, not the whole loop. Hold its lock while iterating, or iterate a snapshot. An index loop can still read past a shrinking end."),
            fill("Fill in the EnumMap constructor so it prints `{LOW=2, HIGH=1}`.", """
                import java.util.*;

                public class Main {
                    enum Priority { LOW, HIGH }

                    public static void main(String[] args) {
                        Map<Priority, Integer> count = new EnumMap<>(____);
                        count.merge(Priority.HIGH, 1, Integer::sum);
                        count.merge(Priority.LOW, 1, Integer::sum);
                        count.merge(Priority.LOW, 1, Integer::sum);
                        System.out.println(count);
                    }
                }
                """, ["Priority", "Priority.values()", "Priority.class", "16"], 2,
                 "EnumMap needs the enum's Class object to size its array, because generics are erased at run time. A type name, an array or a capacity doesn't compile.",
                 expect="{LOW=2, HIGH=1}"),
            order("Put the lines in order so binary search runs on sorted data and it prints `2 [1, 3, 5, 8]`.", [
                "List<Integer> q = new ArrayList<>(List.of(5, 3, 8, 1));",
                "Collections.sort(q);",
                "int pos = Collections.binarySearch(q, 5);",
                "System.out.println(pos + \" \" + q);",
            ], "binarySearch assumes sorted input; on the unsorted list it returns a meaningless negative number.", expect="2 [1, 3, 5, 8]"),
        ],
        docs=API + "EnumMap.html",
        hook=hook(
            "Think of a hostel. An EnumMap is a row of lockers labelled MON to SUN, so you go straight to the right one. A WeakHashMap is a lost-and-found shelf that is cleared once the owner has left. An IdentityHashMap is a roll call by face, not by name: two students both called Ravi are two entries.",
            "EnumMap for enum keys, IdentityHashMap when the object itself matters, copyOf for a true snapshot.",
        ),
    ),
]


MEDIA = {
    "java-col-overview": [
        diagram(
            "The collections family",
            "Iterable sits on top of Collection, which splits into List, Set and Queue (with Deque below Queue). "
            "Map is a separate root that hands out collection views.",
            [
                box("iter", "Iterable", 2, 0, "iterator()", "muted"),
                box("coll", "Collection", 2, 1, "add, remove, size", "name"),
                box("list", "List", 0, 2, "ordered, indexed", "accent"),
                box("set", "Set", 2, 2, "no duplicates", "accent"),
                box("queue", "Queue", 4, 2, "head and tail", "accent"),
                box("al", "ArrayList", 0, 3, "default list", "object"),
                box("hs", "HashSet, TreeSet", 2, 3, "LinkedHashSet too", "object"),
                box("dq", "Deque", 4, 3, "ArrayDeque", "object"),
                box("map", "Map", 1, 4, "HashMap, TreeMap", "name"),
                box("views", "keySet, values,", 3, 4, "entrySet views", "muted"),
            ],
            [
                arrow("coll", "iter", "extends"), arrow("list", "coll"), arrow("set", "coll"), arrow("queue", "coll"),
                arrow("al", "list", None, True), arrow("hs", "set", None, True), arrow("dq", "queue"),
                arrow("map", "views", "gives"),
            ],
        ),
    ],
    "java-col-lists": [
        diagram(
            "ArrayList growth",
            "Full at 10, the next add copies every element into an array of 15 (old + old/2), then adds. "
            "Most adds are a single array write, so the average cost per add stays constant.",
            [
                box("old", "Object[10]", 0, 0, "size 10, full", "object"),
                box("add", "add(x)", 1, 0, "11th element", "name"),
                box("grow", "grow()", 2, 0, "10 + 10/2 = 15", "accent"),
                box("copy", "System.arraycopy", 2, 1, "O(n), rare", "plain"),
                box("new", "Object[15]", 3, 1, "size 11", "object"),
                box("cheap", "next 4 adds", 4, 1, "O(1) each", "muted"),
            ],
            [
                arrow("old", "add"), arrow("add", "grow", "no room"), arrow("grow", "copy"),
                arrow("copy", "new"), arrow("new", "cheap"),
            ],
        ),
    ],
    "java-col-hashmap": [
        diagram(
            "HashMap: from key to bucket",
            "hashCode is spread with its high bits, masked to a bucket index, then the bucket's chain is searched "
            "by stored hash and equals. Long chains in big tables become red-black trees.",
            [
                box("key", "key", 0, 0, "\"Pune\"", "name"),
                box("hc", "hashCode()", 1, 0, "h", "plain"),
                box("spread", "h ^ (h >>> 16)", 2, 0, "mix high bits", "plain"),
                box("idx", "(n - 1) & hash", 3, 0, "bucket index", "accent"),
                box("b5", "table[5]", 3, 1, "bucket", "object"),
                box("n1", "Node Goa", 2, 2, "hash, key, value", "object"),
                box("n2", "Node Pune", 3, 2, "equals → match", "accent"),
                box("tree", "red-black tree", 4, 2, "if chain > 8, n ≥ 64", "muted"),
                box("resize", "resize ×2", 4, 0, "size > 0.75 × n", "muted"),
            ],
            [
                arrow("key", "hc"), arrow("hc", "spread"), arrow("spread", "idx"), arrow("idx", "b5"),
                arrow("b5", "n1"), arrow("n1", "n2", "next"), arrow("b5", "tree", None, True),
                arrow("idx", "resize", None, True),
            ],
        ),
    ],
    "java-col-ordered": [
        diagram(
            "LRU cache with LinkedHashMap",
            "The hash table finds an entry in O(1); the linked list orders entries by last use. "
            "A get moves the entry to the tail; when over capacity, the head (least recently used) is removed.",
            [
                box("map", "hash table", 2, 0, "key → entry", "name"),
                box("head", "head", 0, 1, "least recent", "muted"),
                box("e1", "cart", 1, 1, "entry", "object"),
                box("e2", "pay", 2, 1, "entry", "object"),
                box("e3", "home", 3, 1, "just read", "accent"),
                box("tail", "tail", 4, 1, "most recent", "muted"),
                box("evict", "removeEldestEntry", 0, 2, "size() > cap", "plain"),
            ],
            [
                arrow("map", "e1", None, True), arrow("map", "e3", None, True),
                arrow("head", "e1"), arrow("e1", "e2"), arrow("e2", "e3"), arrow("e3", "tail"),
                arrow("evict", "head", "drops"),
            ],
        ),
    ],
    "java-col-queues": [
        diagram(
            "PriorityQueue is an array heap",
            "After offering 5, 1, 4, 2, 3 the array is [1, 2, 4, 5, 3]. Each parent is no larger than its children "
            "(index i has children 2i+1 and 2i+2), so only the root is guaranteed to be the minimum.",
            [
                box("r", "1", 2, 0, "index 0, peek()", "accent"),
                box("a", "2", 1, 1, "index 1", "object"),
                box("b", "4", 3, 1, "index 2", "object"),
                box("c", "5", 0, 2, "index 3", "object"),
                box("d", "3", 2, 2, "index 4", "object"),
                box("arr", "[1, 2, 4, 5, 3]", 4, 3, "toString shows this", "muted"),
            ],
            [
                arrow("r", "a"), arrow("r", "b"), arrow("a", "c"), arrow("a", "d"),
            ],
        ),
    ],
}
