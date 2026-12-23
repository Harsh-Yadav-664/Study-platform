from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 7,
    "id": "java-fn",
    "title": "Lambdas and streams",
    "goal": "Write clear functional-style Java with lambdas and streams, and know when not to.",
}

TOPICS = [
    topic(
        "java-fn-lambdas", "Lambdas and functional interfaces", "core", 3, 5, 25,
        covers=[
            "Lambda syntax and target typing: a lambda takes the type of the interface it is assigned to",
            "Functional interfaces and @FunctionalInterface (one abstract method; default, static and Object methods don't count)",
            "java.util.function: Function, Predicate, Supplier, Consumer, BiFunction, UnaryOperator, BinaryOperator",
            "Method references: static, bound, unbound, constructor (and when the receiver is evaluated)",
            "Effectively final captures, and why fields behave differently",
            "this inside a lambda vs inside an anonymous class",
            "Primitive specialisations (IntPredicate, ToIntFunction, IntUnaryOperator...) to avoid boxing",
            "Composing functions: andThen, compose, and, or, negate, Predicate.not, Comparator.comparing",
            "Checked exceptions cannot escape Function.apply",
        ],
        brief=md("""
            - A **lambda** is a short way to write an object of a **functional interface**: an interface with exactly one abstract method. `Runnable r = () -> System.out.println("hi");`
            - A lambda has no type of its own; the target decides it (**target typing**). `var f = x -> x;` does not compile.
            - Core interfaces in `java.util.function`: `Function<T,R>` (`apply`), `Predicate<T>` (`test`), `Supplier<T>` (`get`), `Consumer<T>` (`accept`), `BiFunction<T,U,R>`, `UnaryOperator<T>`, `BinaryOperator<T>`.
            - **Method references**: static `Integer::parseInt`, bound `System.out::println`, unbound `String::length`, constructor `ArrayList::new`.
            - Captured local variables must be **effectively final** (never reassigned). Fields can change.
            - Use `IntPredicate`, `ToIntFunction`, `IntUnaryOperator` in hot code to avoid boxing.
            - Compose: `f.andThen(g)` runs f then g; `f.compose(g)` runs g then f; `p.and(q)`, `p.negate()`, `Predicate.not(String::isBlank)`.
            - **Trap:** `int total = 0; list.forEach(x -> total += x);` does not compile. Use a stream `sum()` instead.
        """),
        deep=md("""
            ### What a lambda really is
            Before Java 8, passing behaviour meant an anonymous class. A lambda is the same idea with the noise removed:

            ```java
            Comparator<String> byLength = (a, b) -> Integer.compare(a.length(), b.length());
            Runnable ping = () -> System.out.println("ping");
            Function<String, Integer> len = s -> s.length();
            ```

            Each one is an object of a **functional interface**, an interface with exactly one abstract method. The compiler picks the interface from the context (assignment, method argument, return, cast): this is **target typing**. The same text `s -> s.length()` can be a `Function<String, Integer>` or a `ToIntFunction<String>`; on its own it has no type, which is why `var f = s -> s.length();` is a compile error.

            Syntax forms: `x -> x * 2`, `(x, y) -> x + y`, `(int x, int y) -> x + y` (declare all types or none), `(var x, var y) -> x + y` (Java 11, so you can add annotations), and a block body `x -> { int y = x * 2; return y; }`.

            `@FunctionalInterface` is optional; it makes the compiler reject a second abstract method. `default` and `static` methods don't count, and neither do abstract re-declarations of `Object`'s public methods. That is why `Comparator` (which declares `compare` and `equals`) is still functional.

            ### The toolkit
            - `Function<T,R>`: `apply(T)` returns R. `BiFunction<T,U,R>` takes two arguments.
            - `Predicate<T>`: `test(T)` returns boolean. `BiPredicate<T,U>` takes two.
            - `Supplier<T>`: `get()` takes nothing and returns T (lazy values, factories).
            - `Consumer<T>`: `accept(T)` returns nothing (printing, saving). `BiConsumer<T,U>` takes two.
            - `UnaryOperator<T>` is a `Function<T,T>`; `BinaryOperator<T>` is a `BiFunction<T,T,T>`.

            ### Four kinds of method reference
            ```java
            Function<String, Integer> parse = Integer::parseInt;        // static: s -> Integer.parseInt(s)
            Consumer<String> out = System.out::println;                 // bound: receiver fixed now
            Function<String, String> up = String::toUpperCase;          // unbound: s -> s.toUpperCase()
            Supplier<List<String>> fresh = ArrayList::new;              // constructor: () -> new ArrayList<>()
            IntFunction<int[]> arr = int[]::new;                        // array constructor: n -> new int[n]
            ```

            With an **unbound** reference, the first argument becomes the receiver, so `String::compareToIgnoreCase` fits `Comparator<String>`. With a **bound** reference, the receiver expression is evaluated once, when the reference is created; later reassigning the variable doesn't change which object it calls.

            ### Captures must be effectively final
            A lambda captures the *value* of a local variable, not the variable. Locals live in the method's stack frame, and the lambda may run later or on another thread, so Java forbids reassigning a captured local before or after the lambda:

            ```java
            int limit = 100;
            Predicate<Integer> small = x -> x < limit;   // fine: limit never changes
            // limit = 200;                              // would make the line above a compile error
            ```

            Fields and array elements are not captured by value: `this.count++` inside a lambda compiles, because the lambda holds a reference to `this`. That is shared mutable state, and it breaks under parallel streams. The clean fix is to return a value (`stream().mapToInt(...).sum()`) instead of mutating from inside.

            Inside a lambda, `this` means the enclosing object; inside an anonymous class it means the anonymous object. A lambda also can't declare a parameter or local with the same name as a local in the enclosing method.

            ### Avoid boxing in hot paths
            `Function<Integer, Integer>` boxes the argument and the result on every call. The primitive versions don't:

            ```java
            IntUnaryOperator square = x -> x * x;
            IntPredicate even = x -> x % 2 == 0;
            ToIntFunction<String> len = String::length;
            System.out.println(square.applyAsInt(12) + " " + even.test(7)); // 144 false
            ```

            There are `Int`, `Long` and `Double` families: `IntFunction<R>`, `ToLongFunction<T>`, `DoubleBinaryOperator`, `IntSupplier`, `ObjIntConsumer<T>` and more.

            ### Composing
            ```java
            Function<Integer, Integer> plus1 = x -> x + 1, twice = x -> x * 2;
            plus1.andThen(twice).apply(3);   // (3 + 1) * 2 = 8
            plus1.compose(twice).apply(3);   // 3 * 2 + 1 = 7

            Predicate<String> valid = Predicate.not(String::isBlank).and(s -> s.length() <= 20);
            Comparator<Student> rank = Comparator.comparingInt(Student::marks).reversed()
                                                 .thenComparing(Student::name);
            ```

            ### Gotchas
            - `Function.apply` declares no checked exceptions, so a lambda calling `Files.readString` must catch `IOException` inside or wrap it in `UncheckedIOException`.
            - Whether each evaluation of a lambda creates a new object is not specified. Non-capturing lambdas are usually reused, so never compare lambdas with `==` or lock on them.
            - Lambdas compile to `invokedynamic` call sites, not to `Outer$1.class` files as anonymous classes do.

            Use it when: you pass small pieces of behaviour (a rule, a sort order, a callback). Once a lambda grows past a few lines, give it a name as a method and use a method reference.
        """),
        interview=[
            card("What is a functional interface? Is `Comparator` one, given it declares both `compare` and `equals`?",
                 "An interface with exactly one abstract method, so a lambda can implement it. `Comparator` is functional: `equals` re-declares a public method of `Object`, which every class already has, so it doesn't count. Default and static methods don't count either.",
                 twists=["Can a functional interface have ten methods?", "What does @FunctionalInterface add if the interface already has one abstract method?"], trap=True),
            card("Why must local variables captured by a lambda be effectively final?",
                 "The lambda captures a copy of the value, and it may run after the method has returned or on another thread. Allowing reassignment would make the copy and the variable disagree silently, so Java forbids it. Fields are reached through `this`, so they can change, but that is shared mutable state.",
                 twists=["Why can a lambda increment a field but not a local variable?", "People use `int[] count = {0}` to get around it. Why is that a smell in a parallel stream?"]),
            card("Name the four kinds of method reference with an example of each.",
                 "Static `Integer::parseInt`, bound instance `System.out::println` (receiver fixed when the reference is made), unbound instance `String::length` (first argument becomes the receiver), and constructor `ArrayList::new` (or `int[]::new`).",
                 twists=["`String::compareToIgnoreCase` is used as a `Comparator<String>`. Which kind is it and where does the receiver come from?", "`Supplier<Integer> s = name::length; name = \"x\";` compiles. Why, when a lambda would not?"]),
            card("How is a lambda different from an anonymous class?",
                 "A lambda can only implement a functional interface, has no state of its own, and `this` means the enclosing object. It compiles to an `invokedynamic` call site instead of a separate class file. An anonymous class can extend a class, implement several methods and hold fields.",
                 twists=["Inside the lambda, what does `this.toString()` print?", "Does evaluating the same lambda twice give two objects?"]),
            card("What is the difference between `f.andThen(g)` and `f.compose(g)`?",
                 "`f.andThen(g)` applies f first and then g to the result. `f.compose(g)` applies g first and then f. With `f = x + 1` and `g = x * 2`, on 3 they give 8 and 7.",
                 twists=["Write `Predicate` logic for 'non-blank and at most 10 characters' without an if."]),
            card("Your lambda calls a method that throws `IOException`. Why doesn't it compile inside `map`, and what do you do?",
                 "`Function.apply` doesn't declare checked exceptions, so the lambda can't throw one. Catch it inside and rethrow as `UncheckedIOException`, or write a small functional interface of your own whose method declares `throws IOException`.",
                 twists=["Why is swallowing the exception in the lambda a bad fix?"]),
        ],
        checks=[
            predict("""
                Function<Integer, Integer> plus1 = x -> x + 1;
                Function<Integer, Integer> twice = x -> x * 2;
                System.out.println(plus1.andThen(twice).apply(3) + " " + plus1.compose(twice).apply(3));
                """, ["8 7", "7 8", "8 8", "7 7"], 0,
                    "andThen runs plus1 first: (3 + 1) * 2 = 8. compose runs twice first: 3 * 2 + 1 = 7."),
            predict("""
                int count = 0;
                Runnable r = () -> System.out.println(count);
                count++;
                r.run();
                """, ["Error: CompileError", "0", "1", "Error: IllegalStateException"], 0,
                    "count is reassigned after being captured, so it is not effectively final and the lambda doesn't compile."),
            predict("""
                String name = "Asha";
                Supplier<Integer> len = name::length;
                name = "Bhuvaneshwari";
                System.out.println(len.get());
                """, ["4", "13", "Error: CompileError", "0"], 0,
                    "A bound method reference evaluates its receiver once, when it is created, so it keeps the \"Asha\" object. Unlike a lambda, it doesn't need the variable to be effectively final."),
            predict("""
                Predicate<String> longName = s -> s.length() > 4;
                Predicate<String> startsA = s -> s.startsWith("A");
                System.out.println(longName.and(startsA.negate()).test("Rahul") + " " + longName.or(startsA).test("Ann"));
                """, ["true true", "false true", "true false", "false false"], 0,
                    "\"Rahul\" is long and doesn't start with A, so the first is true. \"Ann\" is short but starts with A, so or gives true."),
            predict("""
                Function<String, StringBuilder> make = StringBuilder::new;
                BiFunction<String, String, Boolean> same = String::equalsIgnoreCase;
                System.out.println(make.apply("upi").reverse() + " " + same.apply("IRCTC", "irctc"));
                """, ["ipu true", "upi true", "ipu false", "Error: CompileError"], 0,
                    "StringBuilder::new picks the String constructor. String::equalsIgnoreCase is unbound: the first argument becomes the receiver."),
            concept("Which of these is NOT a valid functional interface?",
                    ["An interface with two abstract methods `run()` and `stop()`", "An interface with one abstract method and three default methods",
                     "An interface with one abstract method plus an abstract `boolean equals(Object o)`", "`java.util.concurrent.Callable<V>`"], 0,
                    "A functional interface needs exactly one abstract method that isn't a public Object method. Default methods and equals don't count."),
            concept("A pricing engine applies `x -> x * 2` to 50 million ints. Which type avoids boxing each call?",
                    ["IntUnaryOperator", "Function<Integer, Integer>", "UnaryOperator<Integer>", "Supplier<Integer>"], 0,
                    "IntUnaryOperator.applyAsInt takes and returns a primitive int. The other two box both the argument and the result."),
            review("An AI wrote this to total a cart. What's wrong?", """
                int total = 0;
                cart.forEach(item -> total += item.price());
                System.out.println(total);
                """, ["Line 2: total is captured and reassigned, so it doesn't compile; use mapToInt(Item::price).sum()",
                      "Line 2: forEach doesn't exist on List", "Line 3: total is always 0 because lambdas copy it", "Nothing is wrong"], 0,
                   "Captured locals must be effectively final. Compute the value with a stream instead of mutating from a lambda."),
            review("An AI wrote this button handler in a class with a `name` field. Which claim about it is true?", """
                class Screen {
                    String name = "Checkout";
                    void wire(Button b) {
                        b.onClick(() -> System.out.println(this.name));
                    }
                }
                """, ["It prints \"Checkout\": in a lambda, this is the enclosing Screen", "It doesn't compile: lambdas can't use this",
                      "this refers to the lambda object, so name is null", "It prints the Button's name"], 0,
                   "A lambda doesn't introduce a new this. An anonymous class would, which is a classic source of bugs when converting old code."),
            scenario("A UPI app lets admins switch fraud rules on and off at runtime: amount over a limit, new device, odd hour. How do you model the rules?",
                     ["A List<Predicate<Txn>> combined with reduce(Predicate::or) and tested per transaction", "One giant if-else chain edited and redeployed for each rule",
                      "A separate subclass of Txn per rule", "Store the rules as strings and eval them"], 0,
                     "Predicates are values: you can keep them in a list, switch them, and compose them without touching the checking code."),
            fill("Fill in the blank so it prints `10`.", """
                BiFunction<Integer, Integer, Integer> op = ____;
                System.out.println(op.apply(7, 3));
                """, ["Integer::sum", "Math::max", "Math::min", "Integer::compare"], 0,
                 "Integer.sum(7, 3) is 10. max gives 7, min gives 3 and compare gives 1.", expect="10"),
            order("Put the lines in order so it prints `RAHUL` (trim, check, then upper-case).", [
                "Function<String, String> trim = String::trim;",
                "Predicate<String> ok = Predicate.not(String::isEmpty);",
                "String s = trim.apply(\"  rahul \");",
                "if (ok.test(s)) System.out.println(trim.andThen(String::toUpperCase).apply(s));",
            ], "Each function must be declared before it's used, and the trimmed value must exist before it's tested.", expect="RAHUL"),
        ],
        hook=hook(
            "A lambda is a sticky note with instructions that you hand to someone else: \"if the amount is over 10,000, flag it.\" The note can quote numbers you wrote down, but you can't change those numbers after handing it over.",
            "A lambda is one method as a value; it can read locals but never reassign them.",
        ),
    ),
    topic(
        "java-fn-streams", "Streams: map, filter, reduce", "core", 3, 5, 28,
        covers=[
            "Creating streams: collection.stream(), Stream.of, Arrays.stream, IntStream.range, Files.lines, String.chars",
            "Intermediate vs terminal operations, and laziness (nothing runs without a terminal operation)",
            "Vertical, element-by-element processing and short-circuiting (findFirst, anyMatch, limit)",
            "map, filter, flatMap, distinct, sorted, limit, skip, peek",
            "reduce and its identity (and the three-argument form)",
            "IntStream, LongStream, DoubleStream: sum, average, max, boxed() and mapToObj",
            "Streams are single-use: a second terminal operation throws IllegalStateException",
            "Streams don't modify the source; stateful operations (sorted, distinct) buffer",
        ],
        brief=md("""
            - A **stream** is a pipeline over data: a source, zero or more **intermediate** operations, and one **terminal** operation.
            - Sources: `list.stream()`, `Stream.of(1, 2)`, `Arrays.stream(arr)`, `IntStream.range(0, n)`, `"abc".chars()`.
            - Intermediate (lazy, return a stream): `filter`, `map`, `flatMap`, `distinct`, `sorted`, `limit`, `skip`, `peek`.
            - Terminal (runs the pipeline): `toList`, `collect`, `forEach`, `count`, `reduce`, `min`, `findFirst`, `anyMatch`.
            - **Lazy**: without a terminal operation nothing runs. Elements flow one at a time through the whole chain, and `findFirst` or `limit` stop early.
            - `reduce(0, Integer::sum)`: the identity must be neutral (0 for sum, 1 for product).
            - Primitive streams (`IntStream`) have `sum()`, `average()`, `max()` and avoid boxing; `boxed()` turns them back into `Stream<Integer>`.
            - **Trap:** a stream can be consumed once. Calling a second terminal operation throws `IllegalStateException`.
        """),
        deep=md("""
            ### A pipeline in three parts
            ```java
            List<String> cities = List.of("Pune", "Delhi", "Agra", "Mumbai", "Goa");
            List<String> picked = cities.stream()        // source
                .filter(c -> c.length() > 3)             // intermediate
                .map(String::toUpperCase)                // intermediate
                .sorted()                                // intermediate (stateful)
                .toList();                               // terminal
            System.out.println(picked);  // [AGRA, DELHI, MUMBAI, PUNE]
            ```

            The source list is not changed. A stream is not a collection; it is a description of work that runs when you ask for a result.

            ### Where streams come from
            - Collections: `list.stream()`, `map.entrySet().stream()`.
            - Values and arrays: `Stream.of("a", "b")`, `Arrays.stream(intArray)` (gives an `IntStream`).
            - Ranges: `IntStream.range(0, 5)` is 0 to 4, `rangeClosed(1, 5)` is 1 to 5.
            - Text and files: `"hello".chars()` (an `IntStream` of char values), `Files.lines(path)` (close it: use try-with-resources), `Pattern.compile(",").splitAsStream(csv)`.
            - Generators: `Stream.iterate` and `Stream.generate` (next stage of this track).

            ### Laziness and vertical processing
            Intermediate operations only build the pipeline. The terminal operation pulls elements through it **one at a time**, each going through every stage before the next element starts:

            ```java
            Optional<Integer> r = Stream.of(1, 2, 3, 4)
                .filter(x -> { System.out.print("f" + x + " "); return x % 2 == 0; })
                .map(x -> { System.out.print("m" + x + " "); return x * 10; })
                .findFirst();
            System.out.println(r.get());   // f1 f2 m2 20
            ```

            Elements 3 and 4 are never touched: `findFirst`, `anyMatch`, `allMatch`, `noneMatch` and `limit` are **short-circuiting**. This is why a stream over an infinite source can still finish.

            **Stateful** operations break the one-at-a-time flow: `sorted` must see every element before emitting the first, and `distinct` remembers what it has seen. On a huge stream they cost memory.

            ### The operations you will use daily
            - `map(f)`: one in, one out. `mapToInt(f)` gives an `IntStream`.
            - `filter(p)`: keep elements where p is true.
            - `flatMap(f)`: each element becomes a stream; the streams are joined. `orders.stream().flatMap(o -> o.items().stream())` lists every item of every order.
            - `distinct()` uses `equals`/`hashCode`; `sorted()` needs `Comparable` elements, `sorted(cmp)` takes a comparator.
            - `limit(n)`, `skip(n)`: pagination, top-N after sorting.
            - `peek(action)`: for debugging only; it may not run at all if the pipeline can skip it (for example `count()` on a sized source).

            ### reduce
            ```java
            int sum = Stream.of(3, 4, 5).reduce(0, Integer::sum);           // 12
            Optional<Integer> max = Stream.of(3, 4, 5).reduce(Integer::max); // Optional[5]
            int letters = Stream.of("chai", "dosa").reduce(0, (acc, s) -> acc + s.length(), Integer::sum); // 8
            ```

            The **identity** must satisfy `op(identity, x) == x`. `reduce(1, Integer::sum)` gives a wrong answer, and in a parallel stream the extra 1 is added once per chunk. The operation must be **associative** (`(a+b)+c == a+(b+c)`), or parallel results change. The one-argument form returns `Optional` because the stream may be empty. The three-argument form (identity, accumulator, combiner) is for reducing to a different type; usually `mapToInt(...).sum()` or a collector reads better.

            ### Primitive streams
            `IntStream`, `LongStream` and `DoubleStream` store primitives, so no boxing:

            ```java
            int[] marks = {72, 95, 40, 88};
            IntSummaryStatistics st = Arrays.stream(marks).summaryStatistics();
            System.out.println(st.getMax() + " " + st.getAverage()); // 95 73.75
            ```

            `average()` returns `OptionalDouble`, empty for an empty stream. `boxed()` converts to `Stream<Integer>` (needed for `collect(Collectors.toList())`), and `mapToObj` maps each int to an object.

            ### Single use
            A stream remembers that it has been consumed. Store a `Supplier<Stream<T>>` or the source collection if you need two passes, never the stream itself.

            ### Gotchas
            - Don't change the source collection while the stream runs: `ConcurrentModificationException` or worse.
            - Lambdas in a stream should be **stateless** and side-effect free; the result shouldn't depend on run order.
            - `forEach` is for the final action (print, send). Building a list with `forEach(list::add)` is a code smell; use `toList()`.
            - For a simple loop with an index, early `return` or checked exceptions, a `for` loop is often clearer.

            Use it when: you transform or summarise data in clear steps (filter, map, total). Prefer a loop when the logic needs indexes, several outputs or complex control flow.
        """),
        interview=[
            card("What is the difference between intermediate and terminal operations?",
                 "Intermediate operations (map, filter, sorted) return a new stream and are lazy: they only describe work. A terminal operation (collect, forEach, reduce, count) runs the pipeline and produces a result or side effect. Without a terminal operation nothing executes.",
                 twists=["A teammate adds `.peek(System.out::println)` and sees nothing printed. Why?", "Is `sorted()` lazy? Then why can't it emit its first element early?"]),
            card("In what order are elements processed in `filter` then `map` then `findFirst`?",
                 "Vertically: each element goes through filter and then map before the next element starts, and findFirst stops the pipeline at the first match. So a later element may never be filtered at all.",
                 twists=["How many times does the filter lambda run on `Stream.of(1, 2, 3, 4).filter(even).findFirst()`?"]),
            card("Explain `reduce` and the identity value. What happens with `reduce(1, Integer::sum)`?",
                 "reduce folds the elements with an associative operation, starting from an identity that leaves values unchanged. With 1 as the identity for a sum, the result is off by one sequentially, and in parallel it is off by the number of chunks, so results even vary by machine.",
                 twists=["Why does `reduce(BinaryOperator)` return an Optional but `reduce(identity, op)` doesn't?", "Is subtraction a safe operation for reduce in a parallel stream?"], trap=True),
            card("What's the difference between `map` and `flatMap`?",
                 "map turns each element into exactly one element. flatMap turns each element into a stream and flattens all of them into one stream, so a list of orders becomes a stream of all items.",
                 twists=["`Stream.of(\"a b\", \"c\").map(s -> s.split(\" \"))` gives what element type, and how do you get Strings?"]),
            card("Can you reuse a stream? Why not?",
                 "No. A stream is a one-shot pipeline over its source; after a terminal operation it is consumed, and another terminal call throws IllegalStateException. Keep the source or a `Supplier<Stream<T>>` and create a new stream each time.",
                 twists=["You return a `Stream` from a repository method and call `count()` and then `toList()` on it. What happens?"], trap=True),
            card("Why use `IntStream` instead of `Stream<Integer>`?",
                 "IntStream stores primitive ints, so there is no boxing, and it has numeric terminal operations: sum, average, max, summaryStatistics. Use boxed() or mapToObj when you need objects again.",
                 twists=["What does `IntStream.empty().average()` return, and why not 0?"]),
        ],
        checks=[
            predict("""
                Optional<Integer> r = Stream.of(1, 2, 3, 4)
                    .filter(x -> { System.out.print("f" + x + " "); return x % 2 == 0; })
                    .map(x -> { System.out.print("m" + x + " "); return x * 10; })
                    .findFirst();
                System.out.println(r.get());
                """, ["f1 f2 m2 20", "f1 f2 f3 f4 m2 m4 20", "f1 m1 f2 m2 20", "20"], 0,
                    "Elements flow one at a time through the whole pipeline, and findFirst stops after the first match, so 3 and 4 are never filtered."),
            predict("""
                Stream.of(1, 2, 3).peek(System.out::print).map(x -> x * 2);
                System.out.println("done");
                """, ["done", "123done", "246done", "123\ndone"], 0,
                    "There is no terminal operation, so the pipeline never runs and peek prints nothing."),
            predict("""
                Stream<String> s = Stream.of("chai", "lassi");
                System.out.println(s.count());
                System.out.println(s.count());
                """, ["2\nError: IllegalStateException", "2\n2", "2\n0", "Error: IllegalStateException"], 0,
                    "The first count consumes the stream. The second terminal operation throws IllegalStateException."),
            predict("""
                System.out.println(Stream.of(1, 2, 3).reduce(1, Integer::sum));
                """, ["7", "6", "Optional[6]", "Error: IllegalArgumentException"], 0,
                    "The identity 1 is added to the total: 1 + 1 + 2 + 3 = 7. The identity for a sum must be 0."),
            predict("""
                List<List<Integer>> nested = List.of(List.of(1, 2), List.of(3), List.of());
                System.out.println(nested.stream().flatMap(List::stream).map(x -> x * x).toList());
                """, ["[1, 4, 9]", "[[1, 4], [9], []]", "[1, 2, 3]", "Error: CompileError"], 0,
                    "flatMap joins the inner lists into one stream; the empty list adds nothing."),
            predict("""
                System.out.println(Stream.of(5, 3, 5, 1, 3, 8).distinct().sorted(Comparator.reverseOrder()).limit(3).toList());
                """, ["[8, 5, 3]", "[8, 5, 5]", "[5, 3, 1]", "[1, 3, 5]"], 0,
                    "distinct leaves 5, 3, 1, 8; sorted descending gives 8, 5, 3, 1; limit keeps three."),
            predict("""
                System.out.println(IntStream.rangeClosed(1, 5).sum() + " " + IntStream.range(1, 5).sum() + " " + IntStream.empty().average());
                """, ["15 10 OptionalDouble.empty", "15 15 0.0", "10 10 OptionalDouble.empty", "15 10 0.0"], 0,
                    "rangeClosed includes 5, range stops before it. average of nothing is an empty OptionalDouble, not 0."),
            concept("Which of these is a terminal operation?", ["anyMatch", "peek", "sorted", "flatMap"], 0,
                    "anyMatch returns a boolean and runs the pipeline (short-circuiting). The others return a stream."),
            review("An AI wrote this to show an IRCTC user's bookings, newest first. What's wrong?", """
                record Booking(String pnr, LocalDate date) {}

                List<Booking> latest(List<Booking> all) {
                    return all.stream()
                              .sorted()
                              .limit(5)
                              .toList();
                }
                """, ["Line 5: Booking isn't Comparable, so sorted() throws ClassCastException; use sorted(Comparator.comparing(Booking::date).reversed())",
                      "Line 6: limit must come before sorted", "Line 7: toList() returns null when empty", "Nothing is wrong"], 0,
                   "sorted() with no comparator casts each element to Comparable at run time. Records aren't Comparable unless you implement it, and the order wanted is newest first anyway."),
            scenario("A kirana store app has a List<Sale>(item, qty, price). The owner wants total revenue from items sold more than 10 times in one sale. Which pipeline fits?",
                     ["sales.stream().filter(s -> s.qty() > 10).mapToDouble(s -> s.qty() * s.price()).sum()",
                      "sales.stream().map(s -> s.qty() * s.price()).filter(x -> x > 10).count()",
                      "sales.forEach(s -> total += s.qty() * s.price())",
                      "sales.stream().sorted().limit(10).toList()"], 0,
                     "Filter on the condition first, map to the revenue as a primitive, then sum. The second option filters the wrong value and counts instead of summing."),
            fill("Fill in the blank so it prints `3` (the number of words).", """
                long words = Stream.of("chalo dilli", "yaar")
                    .____(s -> Arrays.stream(s.split(" ")))
                    .count();
                System.out.println(words);
                """, ["flatMap", "map", "filter", "peek"], 0,
                 "flatMap joins the word arrays into one stream of 3 words. map would leave 2 elements (two streams), and filter/peek don't compile with this lambda.", expect="3"),
            order("Put the stream steps in order so it prints `[9, 16]` (squares of the numbers greater than 2).", [
                "List<Integer> nums = List.of(1, 2, 3, 4);",
                "List<Integer> out = nums.stream()",
                "    .filter(n -> n > 2)",
                "    .map(n -> n * n)",
                "    .toList();",
                "System.out.println(out);",
            ], "Filter first so only 3 and 4 are squared. Squaring first would keep 4 as well, because 2 * 2 is greater than 2.", expect="[9, 16]"),
        ],
        hook=hook(
            "A stream is a dosa counter line. Batter goes on the tawa, gets filled, gets folded, and leaves on a plate, one dosa at a time. Nobody starts cooking until a customer orders (the terminal operation), and once the batch is served, that line is closed.",
            "Intermediate steps describe; one terminal step runs it, once.",
        ),
    ),
    topic(
        "java-fn-collectors", "Collectors and grouping", "interview", 3, 5, 28,
        covers=[
            "collect vs reduce: mutable reduction into a container",
            "toList, toSet, toCollection, and Stream.toList() (Java 16) is unmodifiable",
            "toMap, the duplicate key trap (IllegalStateException), merge functions, map suppliers and null values",
            "groupingBy and counting (counting gives Long), with a TreeMap supplier for order",
            "partitioningBy always has both true and false keys",
            "joining with delimiter, prefix and suffix",
            "Downstream collectors: mapping, filtering, summingInt, averagingInt, maxBy, collectingAndThen",
            "teeing (Java 12) to compute two results in one pass",
        ],
        brief=md("""
            - `collect(...)` gathers elements into a container using a **Collector** from `Collectors`.
            - `toList()`, `toSet()`, `toCollection(TreeSet::new)`. `stream.toList()` (Java 16) returns an **unmodifiable** list.
            - `toMap(keyFn, valueFn)` throws `IllegalStateException` on a **duplicate key**. Pass a merge function: `toMap(k, v, Integer::sum)`.
            - `groupingBy(classifier)` gives `Map<K, List<T>>`; add a downstream: `groupingBy(City::state, counting())` gives `Map<String, Long>`.
            - `partitioningBy(pred)` splits into `{false=..., true=...}`, always with both keys.
            - `joining(", ", "[", "]")` builds one string.
            - Downstream collectors: `mapping`, `filtering`, `summingInt`, `averagingDouble`, `maxBy`, `collectingAndThen`.
            - `groupingBy` makes a `HashMap` with no order; pass `TreeMap::new` for sorted keys.
            - **Trap:** `toMap` also throws `NullPointerException` if any value is null.
        """),
        deep=md("""
            ### collect is a mutable reduction
            `reduce` combines immutable values. `collect` adds elements into a mutable container (a list, a map, a `StringBuilder`) and, in parallel, merges the containers. A `Collector` bundles four functions: create the container, add one element, merge two containers, and finish. You rarely write one; `Collectors` has dozens.

            ### Lists and sets
            ```java
            List<String> a = names.stream().collect(Collectors.toList());   // modifiable in practice (an ArrayList), but the spec doesn't promise it
            List<String> b = names.stream().toList();                       // Java 16: unmodifiable, allows nulls
            List<String> c = names.stream().collect(Collectors.toUnmodifiableList()); // unmodifiable, rejects nulls
            Set<String> d = names.stream().collect(Collectors.toCollection(TreeSet::new)); // pick the type
            ```

            If later code calls `add` on the result, `Stream.toList()` throws `UnsupportedOperationException`. That is the most common bug when replacing `collect(Collectors.toList())` with `toList()` in old code.

            ### toMap and its traps
            ```java
            record Txn(String upiId, int amount) {}
            List<Txn> txns = List.of(new Txn("asha@okhdfc", 500), new Txn("ravi@ybl", 200), new Txn("asha@okhdfc", 300));

            Map<String, Integer> total = txns.stream()
                .collect(Collectors.toMap(Txn::upiId, Txn::amount, Integer::sum, TreeMap::new));
            System.out.println(total);   // {asha@okhdfc=800, ravi@ybl=200}
            ```

            - Without the third argument, the second "asha" throws `IllegalStateException: Duplicate key`. Test data with unique keys hides this until production.
            - The merge function decides: keep first `(a, b) -> a`, keep last `(a, b) -> b`, or combine.
            - The fourth argument chooses the map: `TreeMap::new` for sorted keys, `LinkedHashMap::new` to keep encounter order.
            - A `null` value throws `NullPointerException`, because `toMap` refuses null values. Filter them out or use `groupingBy`.

            ### groupingBy
            ```java
            record Student(String name, String grade, int marks) {}
            Map<String, Long> perGrade = students.stream()
                .collect(Collectors.groupingBy(Student::grade, TreeMap::new, Collectors.counting()));
            // {A=2, B=3, C=1}
            ```

            `groupingBy(classifier)` alone gives `Map<K, List<T>>` backed by a `HashMap`: printing it gives keys in no promised order. The three-argument form takes a map factory and a **downstream collector** that runs on each group:

            - `counting()` gives a `Long` (not `Integer`; a common compile error when you declare `Map<String, Integer>`).
            - `summingInt(Student::marks)`, `averagingInt(...)` (a `Double`), `summarizingInt(...)` (count, min, max, average at once).
            - `mapping(Student::name, toList())` collects only the names.
            - `filtering(s -> s.marks() > 90, toList())` (Java 9) keeps empty groups, unlike filtering before grouping.
            - `maxBy(Comparator.comparingInt(Student::marks))` gives an `Optional<Student>` per group; wrap it in `collectingAndThen(..., Optional::get)` when groups can't be empty.

            Groupings nest: `groupingBy(Student::grade, groupingBy(Student::city, counting()))`.

            ### partitioningBy
            `partitioningBy(s -> s.marks() >= 40)` returns `Map<Boolean, List<Student>>` with **both** keys present even if one side is empty. `groupingBy` with the same predicate would simply omit the missing key, so `map.get(false)` returns `null` and `size()` is 1.

            ### joining
            `Collectors.joining(", ", "[", "]")` takes a delimiter, prefix and suffix. It works only on `CharSequence` elements, so map numbers with `String::valueOf` first.

            ### teeing: two results in one pass
            ```java
            double avg = Stream.of(70, 85, 90)
                .collect(Collectors.teeing(Collectors.summingInt(x -> x), Collectors.counting(),
                                           (sum, n) -> (double) sum / n));   // 81.66666666666667
            ```

            ### Choosing
            - Need a lookup by unique key: `toMap` with a merge function chosen on purpose.
            - Need buckets: `groupingBy` plus a downstream. Want sorted output: a `TreeMap` factory.
            - Two buckets: `partitioningBy`.
            - Many counts per key in a hot loop: a plain `HashMap.merge(key, 1, Integer::sum)` in a for loop is just as clear and avoids `Long` boxing.

            Use it when: you turn a list of records into a summary: totals per user, counts per grade, a lookup table.
        """),
        interview=[
            card("What happens when `Collectors.toMap` meets two elements with the same key?",
                 "It throws IllegalStateException (Duplicate key). Pass a merge function as the third argument to decide what to keep or how to combine, and a fourth argument such as TreeMap::new to choose the map type.",
                 twists=["Your unit tests pass with toMap but production throws. What's the likely difference in data?", "Can toMap store a null value?"], trap=True),
            card("Group a list of employees by department and count them. What type do you get?",
                 "`employees.stream().collect(groupingBy(Employee::dept, counting()))` gives a `Map<String, Long>`. counting() produces Long, and the map is a HashMap with no order unless you pass a map factory.",
                 twists=["How do you get the departments in alphabetical order?", "Why does `Map<String, Integer> m = ...groupingBy(..., counting())` not compile?"]),
            card("What's the difference between `partitioningBy` and `groupingBy` with a boolean classifier?",
                 "partitioningBy always returns a map with both false and true keys, even if one list is empty, and uses a specialised two-entry map. groupingBy only creates keys that actually occur.",
                 twists=["All students passed. What does `map.get(false)` return for each?"]),
            card("Is the list from `stream.toList()` the same as `collect(Collectors.toList())`?",
                 "No. Stream.toList() (Java 16) returns an unmodifiable list that allows nulls. Collectors.toList() makes no promise but in practice returns a modifiable ArrayList. Collectors.toUnmodifiableList() is unmodifiable and rejects nulls.",
                 twists=["After a refactor to `.toList()`, a caller's `list.add(x)` fails. What exception?"], trap=True),
            card("Get the names (not the objects) of students per grade, as a comma-separated string per grade.",
                 "`groupingBy(Student::grade, TreeMap::new, mapping(Student::name, joining(\", \")))`. The downstream collector runs on each group.",
                 twists=["How do you keep grades that have no student over 90 while listing only those over 90?"]),
            card("Compute the sum and the count of a stream in one pass without a custom class.",
                 "`Collectors.teeing(summingInt(f), counting(), (sum, n) -> ...)` (Java 12) feeds every element to both collectors and merges their results. summarizingInt also gives count, sum, min, max and average together.",
                 twists=["Why not just stream the list twice?"]),
        ],
        checks=[
            predict("""
                record Txn(String upi, int amt) {}
                var txns = List.of(new Txn("asha@okhdfc", 500), new Txn("ravi@ybl", 200), new Txn("asha@okhdfc", 300));
                Map<String, Integer> m = txns.stream().collect(Collectors.toMap(Txn::upi, Txn::amt));
                System.out.println(m.size());
                """, ["Error: IllegalStateException", "2", "3", "Error: NullPointerException"], 0,
                    "Two transactions share a key and no merge function was given, so toMap throws IllegalStateException."),
            predict("""
                record Txn(String upi, int amt) {}
                var txns = List.of(new Txn("ravi@ybl", 200), new Txn("asha@okhdfc", 500), new Txn("asha@okhdfc", 300));
                Map<String, Integer> m = txns.stream().collect(Collectors.toMap(Txn::upi, Txn::amt, Integer::sum, TreeMap::new));
                System.out.println(m);
                """, ["{asha@okhdfc=800, ravi@ybl=200}", "{ravi@ybl=200, asha@okhdfc=800}", "{asha@okhdfc=300, ravi@ybl=200}", "Error: IllegalStateException"], 0,
                    "Integer::sum merges duplicate keys, and TreeMap sorts the keys."),
            predict("""
                var words = List.of("bat", "ball", "stump", "bowl", "pad");
                Map<Character, Long> m = words.stream().collect(Collectors.groupingBy(w -> w.charAt(0), TreeMap::new, Collectors.counting()));
                System.out.println(m);
                """, ["{b=3, p=1, s=1}", "{b=3, s=1, p=1}", "{b=[bat, ball, bowl], p=[pad], s=[stump]}", "{3=b, 1=p}"], 0,
                    "Grouped by first letter into a TreeMap (sorted keys), each group counted."),
            predict("""
                var marks = List.of(72, 95, 64, 88);
                System.out.println(marks.stream().collect(Collectors.partitioningBy(m -> m < 40)));
                System.out.println(marks.stream().collect(Collectors.groupingBy(m -> m < 40)));
                """, ["{false=[72, 95, 64, 88], true=[]}\n{false=[72, 95, 64, 88]}", "{false=[72, 95, 64, 88]}\n{false=[72, 95, 64, 88]}",
                      "{false=[72, 95, 64, 88], true=[]}\n{false=[72, 95, 64, 88], true=[]}", "{true=[]}\n{false=[72, 95, 64, 88]}"], 0,
                    "partitioningBy always has both keys; groupingBy only creates keys that occur."),
            predict("""
                List<Integer> a = Stream.of(1, 2).collect(Collectors.toList());
                a.add(3);
                System.out.println(a);
                List<Integer> b = Stream.of(1, 2).toList();
                b.add(3);
                """, ["[1, 2, 3]\nError: UnsupportedOperationException", "[1, 2, 3]", "Error: UnsupportedOperationException", "[1, 2, 3]\nError: IllegalStateException"], 0,
                    "Collectors.toList gives an ArrayList in practice; Stream.toList gives an unmodifiable list."),
            predict("""
                record S(String name, String grade) {}
                var list = List.of(new S("Asha", "A"), new S("Ravi", "B"), new S("Meera", "A"));
                Map<String, String> m = list.stream().collect(Collectors.groupingBy(S::grade, TreeMap::new,
                    Collectors.mapping(S::name, Collectors.joining("/"))));
                System.out.println(m);
                """, ["{A=Asha/Meera, B=Ravi}", "{A=[Asha, Meera], B=[Ravi]}", "{A=2, B=1}", "{A=Meera/Asha, B=Ravi}"], 0,
                    "mapping takes the names of each group, and joining glues them in encounter order."),
            concept("What does `groupingBy(Student::grade, counting())` return?",
                    ["Map<String, Long> with no guaranteed key order", "Map<String, Integer> sorted by key", "Map<String, List<Student>>", "Map<Long, String>"], 0,
                    "counting() produces Long, and the default map is a HashMap with no order promise."),
            review("An AI wrote this to build a phone-to-name lookup from contacts. Which input breaks it?", """
                Map<String, String> byPhone = contacts.stream()
                    .collect(Collectors.toMap(Contact::phone, Contact::nickname));
                """, ["A contact with a null nickname (NullPointerException), or two contacts sharing a phone (IllegalStateException)",
                      "An empty contacts list (NullPointerException)", "More than 16 contacts (the map resizes and drops entries)", "Nothing breaks it"], 0,
                   "toMap rejects null values and duplicate keys. Filter nulls and give a merge function on purpose."),
            scenario("A results portal has a List<Result>(roll, subject, marks). The board wants the average mark per subject, subjects in alphabetical order. Which collector?",
                     ["groupingBy(Result::subject, TreeMap::new, averagingInt(Result::marks))",
                      "toMap(Result::subject, Result::marks)",
                      "partitioningBy(r -> r.marks() >= 33)",
                      "groupingBy(Result::subject, counting())"], 0,
                     "Group by subject into a TreeMap and average each group. toMap would throw on the second result of a subject."),
            fill("Fill in the blank so it prints `[UPI, IRCTC, BHIM]`.", """
                String s = Stream.of("UPI", "IRCTC", "BHIM").collect(Collectors.____(", ", "[", "]"));
                System.out.println(s);
                """, ["joining", "toList", "mapping", "counting"], 0,
                 "joining takes a delimiter, a prefix and a suffix. The other collectors don't take three strings.", expect="[UPI, IRCTC, BHIM]"),
            order("Put the lines in order so it prints `{false=1, true=2}` (how many scores pass 40).", [
                "List<Integer> scores = List.of(55, 30, 80);",
                "Map<Boolean, Long> m = scores.stream()",
                "    .collect(Collectors.partitioningBy(x -> x >= 40, Collectors.counting()));",
                "System.out.println(m);",
            ], "Create the data, build the partitioned counts, then print. partitioningBy prints false before true.", expect="{false=1, true=2}"),
        ],
        hook=hook(
            "Collectors are the sorting trays at a post office. groupingBy drops each letter into the tray for its PIN code, counting just tallies each tray, and toMap insists each PIN code gets exactly one letter, or it stops the line.",
            "groupingBy makes buckets; toMap demands unique keys.",
        ),
    ),
    topic(
        "java-fn-parallel", "Parallel streams and their pitfalls", "mastery", 2, 5, 28,
        covers=[
            "How parallel streams split work: Spliterator.trySplit, ForkJoinPool.commonPool, work stealing",
            "Common pool size (availableProcessors() - 1) and the calling thread joining in",
            "When they help (large, splittable, CPU-heavy, stateless) and when they hurt (small data, LinkedList, I/O, boxing)",
            "Side effects and shared state: lost updates, non-associative reduce",
            "Ordering: toList and forEachOrdered keep encounter order, forEach doesn't; findAny vs findFirst; unordered()",
            "parallel() and sequential() apply to the whole pipeline (last call wins)",
            "Custom thread pools for parallel work, and why blocking I/O belongs elsewhere",
            "Measuring before switching (JMH, warm-up)",
        ],
        brief=md("""
            - `list.parallelStream()` or `.parallel()` splits the source with its **Spliterator** and runs chunks on `ForkJoinPool.commonPool()`, which has `availableProcessors() - 1` threads plus the calling thread.
            - It helps when data is **large**, the source **splits well** (arrays, `ArrayList`, `IntStream.range`) and each element needs **real CPU work**.
            - It hurts with small lists, `LinkedList` or `Stream.iterate`, boxing, `sorted`/`limit` on ordered data, and blocking I/O.
            - Lambdas must have no **side effects**: `parallelStream().forEach(list::add)` on an `ArrayList` loses elements or throws.
            - `toList()` and `forEachOrdered` keep order; `forEach` and `findAny` don't.
            - `parallel()`/`sequential()` switch the whole pipeline; the last call wins.
            - **Trap:** all parallel streams in a JVM share one common pool, so one slow stream in a web server slows every other request using it. Measure with JMH before switching.
        """),
        deep=md("""
            ### What happens when you call parallel()
            ```java
            long primes = IntStream.rangeClosed(2, 5_000_000).parallel()
                                   .filter(Main::isPrime)
                                   .count();
            ```

            1. The source's **Spliterator** is split again and again with `trySplit()`: an `ArrayList` or `IntStream.range` halves exactly, so it splits cheaply and evenly.
            2. Chunks become tasks in a **ForkJoinPool**, by default the shared `ForkJoinPool.commonPool()`. Its parallelism is `Runtime.getRuntime().availableProcessors() - 1`, and the thread that called the terminal operation works too, so all cores are busy.
            3. Idle workers **steal** queued tasks from busy ones, which balances uneven chunks.
            4. Partial results are **combined** up the split tree: sums are added, lists concatenated in order, maps merged.

            Everything about the stream (`parallel` or not) is a single flag on the pipeline. `.parallel().map(...).sequential()` runs the whole pipeline sequentially: the last call wins.

            ### When it helps and when it hurts
            Parallelism has fixed costs: splitting, scheduling tasks, merging results. It wins only when the work saved is bigger. A rough guide is "number of elements times cost per element is large": a million cheap additions might gain a little, ten thousand image resizes gain a lot, a hundred string concatenations lose.

            Good: arrays, `ArrayList`, `IntStream.range`, `HashSet`/`HashMap` key sets; CPU-bound work; primitive streams; `sum`, `count`, `max`, `collect` with cheap merges.

            Bad:
            - `LinkedList`, `Stream.iterate`, `BufferedReader.lines()`: they can't split well, so one thread does most of the work.
            - Boxing (`Stream<Integer>` with `reduce(0, Integer::sum)`): memory traffic dominates.
            - Ordered stateful operations: `sorted`, `distinct`, `limit(n)` and `skip(n)` on an ordered stream must coordinate across chunks. If order doesn't matter, `.unordered()` lets `limit` and `distinct` cheat.
            - **Blocking I/O** (HTTP calls, JDBC) inside the lambda: worker threads sit waiting, and the common pool is shared by every parallel stream (and by `CompletableFuture.supplyAsync` without an executor) in the JVM.

            ### Side effects break
            ```java
            List<Integer> out = new ArrayList<>();
            IntStream.range(0, 10_000).parallel().forEach(out::add);   // lost elements or ArrayIndexOutOfBoundsException
            List<Integer> safe = IntStream.range(0, 10_000).parallel().boxed().toList(); // correct, in order
            ```

            `ArrayList` and `HashMap` are not thread-safe. Let the stream build the result with `collect` or `toList`, which give each chunk its own container and merge them. The same goes for `reduce`: the operation must be **associative** and the identity truly neutral, or the answer depends on how the data happened to be split (`reduce(0, (a, b) -> a - b)` gives different answers on different machines).

            ### Order
            Encounter order is the order of the source. Parallel streams keep it where you ask for it:
            - `toList()`, `collect(toList())`, `forEachOrdered`: in source order.
            - `forEach`: whatever order threads finish.
            - `findFirst()`: always the first match in source order, but more expensive in parallel. `findAny()`: any match, faster, and different across runs.

            ### A dedicated pool
            You can run a parallel stream inside your own `ForkJoinPool`; tasks forked from inside it stay in it:

            ```java
            try (ForkJoinPool pool = new ForkJoinPool(4)) {          // AutoCloseable since Java 19
                long n = pool.submit(() -> data.parallelStream().filter(this::heavyCheck).count()).get();
            }
            ```

            This is useful for isolating a CPU-heavy batch job, but the behaviour comes from the fork/join implementation rather than the stream specification, so treat it as a tool, not a contract. For blocking I/O, don't use parallel streams at all: on Java 21 use an `ExecutorService` of **virtual threads** (`Executors.newVirtualThreadPerTaskExecutor()`) or `CompletableFuture` with your own executor.

            ### Measure first
            The JIT, GC and CPU caches make one-off timings with `System.nanoTime()` misleading. Use **JMH** with warm-up iterations, test with production-sized data on production-like core counts (a container may expose only 2 CPUs), and compare against a plain loop. Keep parallel only if it wins clearly.

            Use it when: a large in-memory, CPU-bound batch (a risk calculation over a million trades, scoring a big dataset) runs on a machine with spare cores and nothing else is competing for the common pool.
        """),
        interview=[
            card("How does a parallel stream decide how to split work, and which threads run it?",
                 "The source's Spliterator splits recursively with trySplit into chunks. They run as fork/join tasks on ForkJoinPool.commonPool(), which has availableProcessors() - 1 workers, and the calling thread helps. Idle workers steal tasks, and partial results are combined back up.",
                 twists=["Why does a parallel stream over a LinkedList barely speed up?", "On an 8-core machine, how many common-pool workers are there by default?"]),
            card("When would you NOT use a parallel stream?",
                 "Small data, cheap per-element work, sources that split badly (LinkedList, iterate, lines from a reader), boxing-heavy pipelines, ordered limit/sorted/distinct, side effects, and especially blocking I/O in a server where the common pool is shared.",
                 twists=["Your API endpoint added parallelStream() to call three services and p99 latency got worse for every endpoint. Why?"], trap=True),
            card("What's wrong with `parallelStream().forEach(results::add)` on an ArrayList?",
                 "ArrayList isn't thread-safe, so concurrent adds lose elements or throw ArrayIndexOutOfBoundsException, and the order is random. Use `.toList()` or `collect`, which give each chunk its own container and merge them safely.",
                 twists=["Would wrapping the list in Collections.synchronizedList fix it, and is that a good fix?"]),
            card("`findFirst` or `findAny` in a parallel stream?",
                 "findFirst returns the first match in encounter order, which needs coordination between chunks. findAny may return any match and is cheaper; use it when any match will do.",
                 twists=["Does `findFirst` on a parallel stream ever return a different element from the sequential version?"]),
            card("How do you run a parallel stream with 4 threads instead of the common pool?",
                 "Submit the terminal operation to your own ForkJoinPool: `pool.submit(() -> list.parallelStream()...).get()`; forked tasks stay in that pool. It relies on fork/join behaviour, not the stream spec. For I/O-bound work, use an executor (virtual threads on Java 21) instead.",
                 twists=["What happens if you set the system property java.util.concurrent.ForkJoinPool.common.parallelism?"]),
            card("Your colleague timed a parallel stream once with System.nanoTime and saw it was 3x faster. Do you merge it?",
                 "Not yet. One cold run mixes in JIT compilation, class loading and GC. Benchmark with JMH using warm-up, real data sizes and the production core count, and compare against a plain loop.",
                 twists=["Why might the same code be slower in a 2-CPU container than on the developer's laptop?"]),
        ],
        checks=[
            predict("""
                var nums = List.of(1, 2, 3, 4, 5, 6, 7, 8);
                System.out.println(nums.parallelStream().map(x -> x * 2).toList());
                """, ["[2, 4, 6, 8, 10, 12, 14, 16]", "The order changes on every run", "[16, 14, 12, 10, 8, 6, 4, 2]", "Error: ConcurrentModificationException"], 0,
                    "Work runs on several threads, but toList() keeps encounter order, so the result is always in source order."),
            predict("""
                System.out.println(Stream.of(1, 2).parallel().map(x -> x).sequential().isParallel() + " "
                    + Stream.of(1, 2).sequential().parallel().isParallel());
                """, ["false true", "true true", "true false", "false false"], 0,
                    "parallel() and sequential() set one flag for the whole pipeline. The last call wins."),
            predict("""
                var pool = new java.util.concurrent.ForkJoinPool(2);
                long s = pool.submit(() -> LongStream.rangeClosed(1, 1000).parallel().sum()).get();
                pool.shutdown();
                System.out.println(s);
                """, ["500500", "1000", "500000", "Error: RejectedExecutionException"], 0,
                    "The stream runs inside the custom pool and sum is associative, so the result is exact: 1000 * 1001 / 2."),
            predict("""
                List.of("u", "p", "i").parallelStream().map(String::toUpperCase).forEachOrdered(System.out::print);
                System.out.println();
                """, ["UPI", "The order changes on every run", "upi", "IPU"], 0,
                    "forEachOrdered runs the action in encounter order even on a parallel stream."),
            concept("Which source gives the worst parallel speed-up for the same CPU-heavy work?",
                    ["A LinkedList of 1 million items", "An int[] of 1 million items", "IntStream.range(0, 1_000_000)", "An ArrayList of 1 million items"], 0,
                    "A LinkedList can't be split in the middle without walking it, so chunks are uneven and splitting is slow."),
            concept("A parallel search needs any order that is on hold, not the first. Which terminal operation is right?",
                    ["findAny()", "findFirst()", "forEachOrdered()", "reduce(Optional.empty(), ...)"], 0,
                    "findAny doesn't have to respect encounter order, so chunks don't need to coordinate. findFirst does."),
            review("An AI wrote this to speed up collecting valid PNRs. What's the bug?", """
                List<String> valid = new ArrayList<>();
                pnrs.parallelStream()
                    .filter(this::isValid)
                    .forEach(valid::add);
                return valid;
                """, ["Line 4: concurrent add on an ArrayList loses items or throws; use .filter(...).toList()", "Line 3: method references don't work in parallel streams",
                      "Line 2: parallelStream() doesn't exist on List", "Nothing is wrong"], 0,
                   "ArrayList isn't thread-safe. Let the stream collect the results, which also keeps them in order."),
            review("An AI wrote this to compute a running balance check in parallel. What's wrong?", """
                int net = amounts.parallelStream()
                                 .reduce(0, (a, b) -> a - b);
                """, ["Subtraction isn't associative, so the parallel result depends on how chunks are split", "reduce can't be used on parallel streams",
                      "The identity should be 1", "Nothing is wrong"], 0,
                   "reduce needs an associative operation. (a - b) - c differs from a - (b - c), so different splits give different answers."),
            scenario("An IRCTC-style search endpoint in Spring Boot calls 5 slow partner APIs with parallelStream().map(this::callPartner). Under load, every endpoint that uses streams gets slow. What's going on and what do you do?",
                     ["Blocking calls fill the shared common pool; use an executor of virtual threads or CompletableFuture with a dedicated executor",
                      "The JIT hasn't warmed up; wait longer", "Switch to parallelStream().unordered()", "Increase the heap size"], 0,
                     "The common pool is small and shared across the JVM. Blocking I/O starves it; I/O concurrency belongs on its own executor."),
            scenario("A teammate shows that parallel() made sorting a 200-element list 2x faster, measured once with System.nanoTime(). What do you say?",
                     ["Benchmark with JMH, warm-up and real data sizes; at 200 elements parallel overhead usually loses", "Merge it; 2x is significant",
                      "Use parallel() everywhere since it was faster here", "Measure with System.currentTimeMillis instead"], 0,
                     "A single cold run measures JIT compilation and class loading. Small inputs rarely benefit from splitting."),
            fill("Fill in the blank so the names always print in list order on a parallel stream.", """
                names.parallelStream()
                     .map(String::trim)
                     .____(System.out::println);
                """, ["forEachOrdered", "forEach", "peek", "findAny"], 0,
                 "forEachOrdered respects encounter order. forEach on a parallel stream prints in whatever order threads finish."),
            order("Put the lines in order to count multiples of 3 below 100 on a 4-thread pool, then free the pool. It prints `34`.", [
                "var pool = new java.util.concurrent.ForkJoinPool(4);",
                "try {",
                "    long n = pool.submit(() -> IntStream.range(0, 100).parallel().filter(x -> x % 3 == 0).count()).get();",
                "    System.out.println(n);",
                "} finally {",
                "    pool.shutdown();",
                "}",
            ], "Create the pool, run inside try, print the result, and always shut the pool down in finally.", expect="34"),
        ],
        hook=hook(
            "A parallel stream is splitting exam answer sheets among teachers. With 10,000 sheets it saves days; with 10 sheets, handing them out and collecting them takes longer than checking them yourself. And if every teacher writes totals on one shared register at once, numbers get lost.",
            "Parallel pays only for big, splittable, CPU-heavy work with no shared state.",
        ),
    ),
    topic(
        "java-fn-advanced", "Custom collectors, Spliterators and gatherers", "mastery", 1, 6, 32,
        covers=[
            "Writing a Collector with Collector.of: supplier, accumulator, combiner, finisher, characteristics",
            "Spliterator basics: tryAdvance, trySplit, estimateSize, characteristics; StreamSupport.stream",
            "Infinite streams: Stream.iterate (two and three arguments) and Stream.generate, and how they hang",
            "takeWhile and dropWhile (Java 9) vs filter",
            "mapMulti (Java 16) for one-to-many without creating streams",
            "Stream gatherers (Java 24, JEP 485) at a glance: windowFixed, windowSliding, fold, scan, mapConcurrent",
            "Readability limits of streams: when a loop is better",
        ],
        brief=md("""
            - `Collector.of(supplier, accumulator, combiner, finisher, characteristics...)` builds your own collector. The combiner must merge two partial results correctly, or parallel runs lose data.
            - A **Spliterator** is the stream's source cursor: `tryAdvance` gives one element, `trySplit` hands off half for parallelism, `estimateSize` and characteristics (`SIZED`, `ORDERED`) guide the stream. `StreamSupport.stream(sp, false)` turns one into a stream.
            - Infinite streams: `Stream.iterate(1, x -> x * 2)`, `Stream.iterate(1, x -> x < 100, x -> x * 2)` (Java 9), `Stream.generate(supplier)`. Always end them with `limit`, `takeWhile` or a short-circuit.
            - `takeWhile(p)` stops at the first failure; `dropWhile(p)` skips until the first failure; `filter` checks every element.
            - **Gatherers** (final in Java 24): `stream.gather(Gatherers.windowFixed(3))` adds custom intermediate steps.
            - **Trap:** `sorted()` or `distinct()` on an infinite stream never finishes, even with `limit` after it.
        """),
        deep=md("""
            ### Your own Collector
            A collector is four functions plus flags:

            ```java
            Collector<String, StringJoiner, String> pipes = Collector.of(
                () -> new StringJoiner("|"),      // supplier: a new empty container
                StringJoiner::add,                // accumulator: add one element
                StringJoiner::merge,              // combiner: merge two containers (parallel)
                StringJoiner::toString);          // finisher: container to result
            System.out.println(Stream.of("UPI", "NEFT", "IMPS").collect(pipes)); // UPI|NEFT|IMPS
            ```

            Characteristics tell the stream what it may skip:
            - `IDENTITY_FINISH`: the container is the result, so the finisher is skipped (use the four-argument `Collector.of` without a finisher).
            - `UNORDERED`: the result doesn't depend on order.
            - `CONCURRENT`: one shared, thread-safe container may be used by all threads.

            The combiner is the part people get wrong: returning `left` without adding `right` passes every sequential test and silently drops data in parallel. Test custom collectors with `.parallel()` on large inputs.

            ### Spliterator: the source behind every stream
            `Iterator` has `hasNext`/`next`. `Spliterator` combines them into `tryAdvance(action)` and adds what parallelism needs:
            - `trySplit()`: return a new spliterator for part of the elements (or `null` if it can't split).
            - `estimateSize()` and characteristics such as `ORDERED`, `SIZED`, `SUBSIZED`, `DISTINCT`, `SORTED`, `NONNULL`, `IMMUTABLE`.

            ```java
            Spliterator<Integer> sp = new ArrayList<>(List.of(1, 2, 3, 4, 5, 6)).spliterator();
            Spliterator<Integer> left = sp.trySplit();
            System.out.println(left.estimateSize() + " " + sp.estimateSize());   // 3 3
            ```

            You rarely write one from scratch. To stream something that only has an iterator (a paginated API client, a database cursor), wrap it:

            ```java
            Stream<Page> pages = StreamSupport.stream(
                Spliterators.spliteratorUnknownSize(client.iterator(), Spliterator.ORDERED), false);
            ```

            ### Infinite streams
            ```java
            Stream.iterate(1, x -> x * 2).limit(5).toList();            // [1, 2, 4, 8, 16]
            Stream.iterate(1, x -> x < 50, x -> x * 3).toList();        // [1, 3, 9, 27]  (Java 9, like a for loop)
            Stream.generate(() -> "ha").limit(3).collect(Collectors.joining()); // hahaha
            ```

            They are lazy, so they're fine as long as something stops them: `limit`, `takeWhile`, `findFirst`, `anyMatch`. These never finish: `sorted()` or `distinct()` before the limit, a `filter` that never matches before `findFirst`, or `count()` and `toList()` with no limit. `Stream.iterate` computes each value from the previous one, so it can't split well for `parallel()`, and `Stream.generate` is unordered, so never rely on the order of its values in parallel.

            ### takeWhile and dropWhile
            ```java
            var temps = List.of(31, 33, 36, 41, 35, 30);
            temps.stream().takeWhile(t -> t < 40).toList();   // [31, 33, 36]
            temps.stream().dropWhile(t -> t < 40).toList();   // [41, 35, 30]
            temps.stream().filter(t -> t < 40).toList();      // [31, 33, 36, 35, 30]
            ```

            They stop or start at the **first** element that fails the test, which makes them right for sorted data or for stopping an infinite stream. On an unordered stream (`HashSet`) the result is not deterministic.

            ### mapMulti (Java 16)
            `mapMulti((x, sink) -> { if (x > 0) { sink.accept(x); sink.accept(-x); } })` emits zero or more values per element without creating a small stream for each, as `flatMap` would. It reads like a loop body and helps when most elements produce zero or one output.

            ### Gatherers (Java 24)
            Before gatherers, you could add custom *terminal* steps (collectors) but not custom *intermediate* steps. JEP 485 (preview in 22 and 23, final in **Java 24**) adds `Stream.gather(Gatherer)`. Built-ins in `java.util.stream.Gatherers`:

            ```java
            Stream.of(1, 2, 3, 4, 5).gather(Gatherers.windowFixed(2)).toList();    // [[1, 2], [3, 4], [5]]
            Stream.of(1, 2, 3, 4).gather(Gatherers.windowSliding(3)).toList();     // [[1, 2, 3], [2, 3, 4]]
            Stream.of(1, 2, 3).gather(Gatherers.scan(() -> 0, Integer::sum)).toList(); // [1, 3, 6]
            ```

            `fold` reduces to one value, and `mapConcurrent(n, f)` applies `f` with up to n virtual threads while keeping order. A custom one is built with `Gatherer.of` or `Gatherer.ofSequential` from an initializer, an integrator, an optional combiner and a finisher. Java 21 (this track's target) doesn't have them; know they exist for "moving average over a price stream" style questions.

            ### Know when to stop
            Streams read well for "filter, map, summarise". They read badly when:
            - The pipeline needs more than about five steps, or a stream nested inside a lambda.
            - You need an index, `break`, several results at once, or checked exceptions.
            - The lambda mutates outside state.
            - Stack traces matter: a failing stream shows many framework frames.

            Extract steps into named methods (`.filter(this::isOverdue)`), or write a loop. Clear beats clever in code review.

            Use it when: a built-in collector or source doesn't fit (custom aggregation, streaming a paged API, windows over a series), and only after the simple version is too slow or too awkward.
        """),
        interview=[
            card("What are the parts of a Collector and what does each do?",
                 "A supplier creates an empty container, the accumulator adds one element, the combiner merges two containers from parallel chunks, and the finisher turns the container into the result. Characteristics (IDENTITY_FINISH, UNORDERED, CONCURRENT) let the stream skip work.",
                 twists=["Your custom collector passes all tests but loses data in production with parallel(). Which function do you check first?", "When can you leave out the finisher?"]),
            card("What is a Spliterator and why does a stream need it?",
                 "It is the stream's source cursor: tryAdvance gives the next element, trySplit hands off part of the data for parallel processing, and estimateSize plus characteristics (SIZED, ORDERED, SORTED...) let the stream optimise. Every collection's stream() is built on one.",
                 twists=["How would you turn a paginated REST client's Iterator into a Stream?"]),
            card("What's the difference between `takeWhile` and `filter`?",
                 "filter tests every element and keeps all matches. takeWhile keeps elements only until the first one that fails, then stops, so it can end an infinite stream. dropWhile is the opposite: it skips until the first failure and keeps the rest.",
                 twists=["`Stream.iterate(1, x -> x + 1).filter(x -> x < 5).toList()` — what happens?"], trap=True),
            card("Which of these never terminates: `iterate(...).limit(5).sorted()` or `iterate(...).sorted().limit(5)`?",
                 "The second. sorted must see every element before producing any, and an infinite stream has no end. With limit first, sorted only sees five elements.",
                 twists=["Does `Stream.generate(() -> 1).distinct().limit(2)` finish?"], trap=True),
            card("What problem do stream gatherers (Java 24) solve?",
                 "Custom intermediate operations. Collectors only customise the terminal step; gatherers let you write stateful middle steps like fixed or sliding windows, running totals (scan) or concurrent mapping, used with `stream.gather(...)`.",
                 twists=["How would you compute a 3-day moving average of closing prices before Java 24, and with gatherers?"]),
            card("When would you reject a stream in code review?",
                 "When it hides intent: long chains, nested streams, mutating outside state, checked-exception wrapping noise, or index-based logic. A named helper method or a plain loop is clearer, and often as fast.",
                 twists=["A stream inside a filter lambda searches a 100,000-element list for each element. What's the real problem?"]),
        ],
        checks=[
            predict("""
                Collector<String, StringJoiner, String> pipes = Collector.of(
                    () -> new StringJoiner("|"), StringJoiner::add, StringJoiner::merge, StringJoiner::toString);
                System.out.println(Stream.of("UPI", "NEFT", "IMPS").collect(pipes));
                """, ["UPI|NEFT|IMPS", "[UPI, NEFT, IMPS]", "UPINEFTIMPS", "Error: CompileError"], 0,
                    "The supplier makes a StringJoiner with | as the delimiter, add appends each element, and toString finishes."),
            predict("""
                Spliterator<Integer> sp = new ArrayList<>(List.of(1, 2, 3, 4, 5, 6)).spliterator();
                Spliterator<Integer> left = sp.trySplit();
                System.out.println(left.estimateSize() + " " + sp.estimateSize() + " " + sp.hasCharacteristics(Spliterator.SIZED));
                """, ["3 3 true", "6 0 true", "3 3 false", "6 6 true"], 0,
                    "An ArrayList spliterator splits in the middle: the returned one takes the first half, the original keeps the rest, and both know their exact size."),
            predict("""
                System.out.println(Stream.iterate(1, x -> x < 50, x -> x * 3).toList());
                System.out.println(Stream.generate(() -> "ha").limit(3).collect(Collectors.joining()));
                """, ["[1, 3, 9, 27]\nhahaha", "[1, 3, 9, 27, 81]\nhahaha", "[3, 9, 27]\nha", "Error: Timeout"], 0,
                    "The three-argument iterate stops when the test fails (81 is not below 50). generate is infinite but limit(3) ends it."),
            predict("""
                var temps = List.of(31, 33, 36, 41, 35, 30);
                System.out.println(temps.stream().takeWhile(t -> t < 40).toList());
                System.out.println(temps.stream().dropWhile(t -> t < 40).toList());
                """, ["[31, 33, 36]\n[41, 35, 30]", "[31, 33, 36, 35, 30]\n[41]", "[31, 33, 36]\n[41]", "[41, 35, 30]\n[31, 33, 36]"], 0,
                    "takeWhile stops at 41, the first failure. dropWhile skips until 41 and keeps everything after, even 35 and 30."),
            predict("""
                List<Integer> out = Stream.of(3, 0, 5)
                    .<Integer>mapMulti((x, sink) -> { if (x > 0) { sink.accept(x); sink.accept(-x); } })
                    .toList();
                System.out.println(out);
                """, ["[3, -3, 5, -5]", "[3, 0, 5]", "[3, -3, 0, 5, -5]", "[[3, -3], [], [5, -5]]"], 0,
                    "mapMulti emits zero or more values per element. 0 emits nothing, the others emit themselves and their negatives."),
            concept("Which pipeline never finishes?",
                    ["Stream.iterate(0, x -> x + 1).sorted().limit(5).toList()", "Stream.iterate(0, x -> x + 1).limit(5).sorted().toList()",
                     "Stream.iterate(0, x -> x + 1).filter(x -> x > 3).findFirst()", "Stream.iterate(0, x -> x + 1).takeWhile(x -> x < 5).toList()"], 0,
                    "sorted must read the whole infinite stream before emitting anything, so limit after it never gets a chance."),
            concept("Stream gatherers (`Stream.gather`) became a final feature in which release, and what do they add?",
                    ["Java 24: custom intermediate operations such as windows and running totals", "Java 8: parallel collectors",
                     "Java 21: virtual-thread streams", "Java 16: the toList() method"], 0,
                    "JEP 485 finalised gatherers in Java 24 after previews in 22 and 23. They customise middle steps the way collectors customise the end."),
            review("An AI wrote this collector for a parallel stream of order totals. What's wrong?", """
                Collector<Integer, List<Integer>, List<Integer>> c = Collector.of(
                    ArrayList::new,
                    List::add,
                    (left, right) -> left);
                """, ["The combiner ignores right, so in parallel every chunk except one is dropped", "List::add can't be an accumulator",
                      "It needs a finisher, or it doesn't compile", "Nothing is wrong"], 0,
                   "The combiner must merge both sides: (left, right) -> { left.addAll(right); return left; }. Sequential runs never call it, so tests pass."),
            review("An AI wrote this to drop orders from blocked users. `blocked` has 100,000 ids and `orders` 1 million. What's the real problem?", """
                List<Order> ok = orders.stream()
                    .filter(o -> blocked.stream().noneMatch(id -> id.equals(o.userId())))
                    .toList();
                """, ["A nested stream scans the whole blocked list per order: O(n * m); put the ids in a HashSet and use contains", "noneMatch should be anyMatch",
                      "toList() can't hold a million elements", "Nothing is wrong"], 0,
                   "That's up to 10^11 comparisons. A Set makes each lookup O(1) on average and the code reads better."),
            scenario("You consume a bank-statement API that returns 100 rows per page with a next-page token. You want callers to use filter/map on all rows lazily. What do you build?",
                     ["An Iterator over pages wrapped with Spliterators.spliteratorUnknownSize and StreamSupport.stream, then flatMap to rows", "Load every page into one list first, then stream it",
                      "A parallel stream over page numbers 1 to 1,000,000", "A custom Collector"], 0,
                     "A spliterator source fetches pages only as the stream pulls them, so findFirst or limit stop the network calls early."),
            fill("Fill in the blank so it prints `[1, 2, 4]` (the readings before the first spike).", """
                System.out.println(Stream.of(1, 2, 4, 8, 3, 1).____(x -> x < 5).toList());
                """, ["takeWhile", "filter", "dropWhile", "anyMatch"], 0,
                 "takeWhile stops at 8. filter would also keep 3 and 1, dropWhile would keep 8, 3, 1, and anyMatch returns a boolean.", expect="[1, 2, 4]"),
            order("Put the lines in order so it prints `[1, 2, 4, 8, 16] 31`.", [
                "Stream<Integer> powers = Stream.iterate(1, x -> x * 2);",
                "List<Integer> firstFive = powers.limit(5).toList();",
                "int total = firstFive.stream().mapToInt(Integer::intValue).sum();",
                "System.out.println(firstFive + \" \" + total);",
            ], "Each line uses the result of the one before: the infinite stream, its first five values, their sum, then the print.", expect="[1, 2, 4, 8, 16] 31"),
        ],
        hook=hook(
            "Streams are a factory line. A Spliterator is the loading dock that can split a delivery between two lines, a Collector is the packing station at the end, and a gatherer is a new machine you bolt into the middle of the line.",
            "Spliterator feeds, gatherer transforms in the middle, Collector packs at the end.",
        ),
    ),
]

MEDIA = {
    "java-fn-streams": [
        diagram(
            "A stream pipeline pulls one element at a time",
            "Intermediate steps only describe the work. The terminal operation pulls each element through "
            "every step before the next one starts, and a short-circuit like findFirst stops the pull early.",
            [
                box("src", "source", 0, 0, "list.stream()", "name"),
                box("filter", "filter", 1, 0, "lazy", "plain"),
                box("map", "map", 2, 0, "lazy", "plain"),
                box("sorted", "sorted", 3, 0, "lazy, buffers all", "muted"),
                box("term", "toList()", 4, 0, "terminal: runs it", "accent"),
                box("res", "result", 4, 1, "new List", "object"),
            ],
            [
                arrow("src", "filter"), arrow("filter", "map"), arrow("map", "sorted"),
                arrow("sorted", "term"), arrow("term", "res"),
                arrow("term", "src", "pulls elements", True),
            ],
        ),
    ],
    "java-fn-collectors": [
        diagram(
            "groupingBy with a downstream collector",
            "The classifier picks a bucket for each element; the downstream collector (here counting) "
            "runs inside each bucket. A TreeMap factory sorts the keys.",
            [
                box("in", "students", 0, 1, "stream of Student", "name"),
                box("cls", "classifier", 1, 1, "Student::grade", "plain"),
                box("a", "bucket A", 2, 0, "Asha, Meera", "object"),
                box("b", "bucket B", 2, 1, "Ravi", "object"),
                box("c", "bucket C", 2, 2, "Kabir", "object"),
                box("down", "counting()", 3, 1, "per bucket", "plain"),
                box("out", "{A=2, B=1, C=1}", 4, 1, "TreeMap<String, Long>", "accent"),
            ],
            [
                arrow("in", "cls"), arrow("cls", "a"), arrow("cls", "b"), arrow("cls", "c"),
                arrow("a", "down"), arrow("b", "down"), arrow("c", "down"), arrow("down", "out"),
            ],
        ),
    ],
    "java-fn-parallel": [
        diagram(
            "How a parallel stream splits and combines",
            "The Spliterator halves the source until chunks are small, worker threads of the common pool "
            "(plus the calling thread) process chunks, and partial results are combined back up.",
            [
                box("src", "ArrayList, 8 items", 2, 0, "spliterator", "name"),
                box("l", "items 0-3", 1, 1, "trySplit", "plain"),
                box("r", "items 4-7", 3, 1, "trySplit", "plain"),
                box("c1", "items 0-1", 0, 2, "worker 1", "object"),
                box("c2", "items 2-3", 1, 2, "worker 2", "object"),
                box("c3", "items 4-5", 3, 2, "worker 3", "object"),
                box("c4", "items 6-7", 4, 2, "calling thread", "object"),
                box("comb", "combine", 2, 3, "merge partial results", "accent"),
            ],
            [
                arrow("src", "l"), arrow("src", "r"), arrow("l", "c1"), arrow("l", "c2"),
                arrow("r", "c3"), arrow("r", "c4"),
                arrow("c1", "comb", None, True), arrow("c2", "comb", None, True),
                arrow("c3", "comb", None, True), arrow("c4", "comb", None, True),
            ],
        ),
    ],
}
