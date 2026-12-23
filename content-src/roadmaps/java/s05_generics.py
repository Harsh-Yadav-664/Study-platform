from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 5,
    "id": "java-gen",
    "title": "Generics",
    "goal": "Write and read generic code, and explain erasure and wildcards.",
}

TOPICS = [
    topic(
        "java-gen-basics", "Generic classes and methods", "core", 3, 4, 18,
        covers=[
            "Type parameters on classes and methods (T is the parameter, Integer the argument)",
            "Type arguments must be reference types: List<Integer>, not List<int>",
            "The diamond operator, and var with an empty diamond giving ArrayList<Object>",
            "Bounded type parameters, including multiple bounds with &",
            "Generic methods and type inference, and explicit type witnesses",
            "A static member can't use the class's type parameter",
            "Raw types and why to avoid them",
            "Generic interfaces: implementing with fixed or still-generic type arguments",
        ],
        brief=md("""
            - A **type parameter** makes one class work for many types: `class Box<T> { T value; }`, used as `Box<String>`. No casts, and the compiler checks every `add`.
            - Type arguments must be reference types: `List<Integer>`, never `List<int>`. `List<int[]>` is fine.
            - **Diamond**: `Map<String, List<Integer>> m = new HashMap<>();` infers the arguments from the left side.
            - **Generic method**: `static <T> T last(List<T> xs)` declares `T` before the return type; the compiler infers it from the arguments.
            - **Bounds**: `<T extends Comparable<T>>` lets you call `compareTo` on a `T`. Several bounds: `<T extends Number & Comparable<T>>`, class first.
            - **Generic interfaces**: `Comparable<T>`, `Function<T, R>`, `Repository<T, ID>`.
            - A static field or method can't use the class's `T`.
            - **Raw type** `List` turns type checks off; it exists only for pre-2004 code.
            - **Trap:** `var xs = new ArrayList<>();` is an `ArrayList<Object>`, not a list of whatever you add later.
        """),
        deep=md("""
            ### Why generics exist
            Before Java 5, every collection held `Object`, and you cast on the way out:

            ```java
            List orders = new ArrayList();
            orders.add("ORD-17");
            String id = (String) orders.get(0);   // a wrong cast fails only at run time
            ```

            With generics the element type is part of the declared type. The compiler rejects a wrong `add` and writes the cast for you:

            ```java
            List<String> orders = new ArrayList<>();
            orders.add("ORD-17");
            // orders.add(17);                    // compile error
            String id = orders.get(0);            // no cast in your code
            ```

            ### Generic classes
            ```java
            public class Box<T> {
                private final T value;
                public Box(T value) { this.value = value; }
                public T get() { return value; }
            }
            Box<Integer> runs = new Box<>(186);
            int r = runs.get();                   // auto-unboxed
            ```

            `T` is the **type parameter**; `Integer` is the **type argument**. Conventions: `T` type, `E` element, `K`/`V` key and value, `R` result. Type arguments must be reference types, so `Box<int>` doesn't compile; autoboxing makes `Box<Integer>` easy to use. Arrays are objects, so `Box<int[]>` is allowed.

            The type parameter belongs to each instance. There is only one copy of a static field for every `Box<...>`, so `static T last;` doesn't compile, and neither does a static method that mentions the class's `T`. A static method can declare its own type parameter instead.

            ### The diamond
            `new HashMap<>()` asks the compiler to take the type arguments from the target type. Since Java 9 it also works with anonymous classes. Without a target there is nothing to infer from: `var xs = new ArrayList<>();` gives `ArrayList<Object>`. Write `var xs = new ArrayList<String>();` when you use `var`.

            ### Generic methods and inference
            A method can declare type parameters of its own, written before the return type:

            ```java
            static <T> T last(List<T> xs) { return xs.get(xs.size() - 1); }

            String rail = last(List.of("UPI", "IMPS", "NEFT"));   // T = String
            ```

            The compiler infers `T` from the arguments and from where the result goes. When it can't, give a **type witness**: `Collections.<String>emptyList()`. Most of the JDK's static helpers are generic methods: `List.of`, `Collections.sort`, `Map.entry`, `Objects.requireNonNullElse`.

            ### Bounded type parameters
            An unbounded `T` only has `Object`'s methods. A bound narrows what `T` can be and unlocks the bound's methods:

            ```java
            static <T extends Comparable<T>> T max(List<T> xs) {
                T best = xs.get(0);
                for (T x : xs) if (x.compareTo(best) > 0) best = x;
                return best;
            }
            max(List.of(42, 7, 99));           // 99
            max(List.of("kirana", "upi"));     // "upi"
            ```

            `extends` is used for classes and interfaces alike. With several bounds, the class (if any) comes first and interfaces follow with `&`: `<T extends Number & Comparable<T>>`. JDK code writes `Comparable<? super T>`; the wildcards topic explains why.

            ### Generic interfaces
            ```java
            interface Repository<T, ID> {
                Optional<T> findById(ID id);
                void save(T item);
            }
            class TicketRepo implements Repository<Ticket, Long> { /* fixed types */ }
            class MemoryRepo<T, ID> implements Repository<T, ID> { /* still generic */ }
            ```

            ### Raw types
            A **raw type** is a generic type written without arguments, like `List`. The compiler switches off type checks for it and only prints an "unchecked" warning. A wrong value slips in silently, and the failure appears later, at a cast the compiler inserted somewhere else:

            ```java
            List raw = new ArrayList();
            raw.add(42);
            List<String> names = raw;     // warning only
            String n = names.get(0);      // ClassCastException here, far from the add
            ```

            `List<Object>` is not raw: it is checked and holds anything on purpose. When you don't know or care about the element type, write `List<?>`. Raw types are legal only so that pre-generics code still compiles; `-Xlint:unchecked` shows every place they leak in.

            Use it when: a class or method does the same job for many types (containers, caches, API results, repositories, utilities) and you want the compiler to keep the types straight.
        """),
        interview=[
            card("Why were generics added to Java?",
                 "To catch type errors at compile time instead of as ClassCastException at run time, to remove manual casts, and to let one class or method work for many types safely.",
                 twists=["Generic code and pre-Java-5 code with casts run the same bytecode. So what did generics really buy?"]),
            card("What is a raw type and why should you avoid it?",
                 "A generic type used without type arguments, like `List`. The compiler stops checking it, so wrong values get in with only a warning and fail later at a hidden cast. It exists only for backward compatibility.",
                 twists=["Is `List` the same as `List<Object>`?", "Where does the ClassCastException appear when a raw list is misused: at the add or at the read?"],
                 trap=True),
            card("Can you write `List<int>`?",
                 "No. Type arguments must be reference types. Use `List<Integer>` and autoboxing, or a primitive array or a specialised collection when boxing costs too much.",
                 twists=["Is `List<int[]>` legal?", "Why does a `List<Integer>` of a million numbers use far more memory than an `int[]`?"],
                 trap=True),
            card("What does `<T extends Comparable<T>>` mean?",
                 "T can be any type that can compare itself with T, so the method body may call `compareTo` on T values. `extends` covers both classes and interfaces in a bound.",
                 twists=["How do you require T to be both a Number and Comparable? Which bound must come first?"]),
            card("Why can't a static method use the class's type parameter?",
                 "The type parameter belongs to an instance: `Box<String>` and `Box<Integer>` share one class and one set of static members. A static method must declare its own type parameter, like `static <U> Box<U> of(U v)`.",
                 twists=["Will `class Cache<T> { static T last; }` compile?"]),
            card("What does the diamond operator infer, and when does it surprise people?",
                 "It infers the type arguments from the target type. With `var` there is no target, so `var xs = new ArrayList<>()` becomes `ArrayList<Object>`.",
                 twists=["Does the diamond work with anonymous classes?"]),
        ],
        checks=[
            predict("""
                List raw = new ArrayList();
                raw.add("UPI");
                raw.add(42);
                List<String> names = raw;
                System.out.println(names.size());
                String s = names.get(1);
                System.out.println(s);
                """, ["2\nError: ClassCastException", "Error: CompileError", "2\n42", "Error: ClassCastException"], 0,
                    "Raw types compile with only a warning. The 42 gets in; the cast the compiler inserted at `names.get(1)` fails."),
            predict("""
                import java.util.*;

                public class Main {
                    static <T extends Comparable<T>> T max(List<T> xs) {
                        T best = xs.get(0);
                        for (T x : xs) if (x.compareTo(best) > 0) best = x;
                        return best;
                    }

                    public static void main(String[] args) {
                        System.out.println(max(List.of(42, 7, 99, 13)));
                        System.out.println(max(List.of("kirana", "upi", "irctc")));
                    }
                }
                """, ["99\nupi", "99\nkirana", "42\nkirana", "Error: CompileError"], 0,
                    "The bound lets the method call compareTo. Strings compare alphabetically, and \"upi\" comes last."),
            predict("""
                var bag = new ArrayList<>();
                bag.add("chai");
                bag.add(20);
                System.out.println(bag);
                """, ["[chai, 20]", "Error: CompileError", "[chai]", "Error: ClassCastException"], 0,
                    "With no target type, the empty diamond infers ArrayList<Object>, which accepts both values."),
            predict("""
                interface Converter<A, B> { B convert(A a); }
                Converter<String, Integer> len = s -> s.length();
                System.out.println(len.convert("IRCTC") + len.convert("UPI"));
                """, ["8", "IRCTCUPI", "53", "Error: CompileError"], 0,
                    "B is Integer, so the two results are numbers and + adds them: 5 + 3."),
            concept("Which declaration does NOT compile?",
                    ["List<int> a = new ArrayList<>();", "List<Integer> b = new ArrayList<>();",
                     "Map<String, int[]> c = new HashMap<>();", "List<List<String>> d = new ArrayList<>();"], 0,
                    "Type arguments must be reference types. `int[]` is an array, which is a reference type, so `c` is fine."),
            concept("In `static <T> T first(List<T> xs)`, what is the first `<T>`?",
                    ["The declaration of the method's own type parameter", "The return type", "A cast to T",
                     "A reference to the class's type parameter"], 0,
                    "A generic method declares its type parameters before the return type; the second T is the return type."),
            concept("Which bound is written correctly?",
                    ["<T extends Number & Comparable<T>>", "<T extends Comparable<T> & Number>",
                     "<T implements Comparable<T>>", "<T extends Number, Comparable<T>>"], 0,
                    "Bounds always use `extends`. The class bound comes first, then interfaces joined with `&`."),
            review("An AI wrote this cache for the last fetched value. What's wrong?", """
                public class LastValue<T> {
                    private static T last;

                    public void remember(T value) { last = value; }
                    public T get() { return last; }
                }
                """, ["Line 2: a static field can't use the class's type parameter, so this doesn't compile",
                      "Line 4: setters can't take a T", "Line 5: must return Object", "Nothing is wrong"], 0,
                     "Every LastValue<...> shares one static field, so its type can't depend on T. Make the field an instance field."),
            scenario("A legacy batch job stores payments in a raw `List`. A ClassCastException shows up in the report code, three classes away from where the bad value was added. What's the real fix?",
                     ["Give the list a type argument (`List<Payment>`) so the compiler rejects the bad add",
                      "Wrap the report code in try/catch", "Cast to Object before reading",
                      "Switch the list to a LinkedList"], 0,
                     "Raw types move the failure from the add to a hidden cast at the read. Typing the list moves it back to compile time."),
            fill("Fill in the type parameter so this compiles and prints `[irctc, upi]`.", """
                import java.util.*;

                public class Main {
                    static <____> void swap(T[] a, int i, int j) {
                        T tmp = a[i];
                        a[i] = a[j];
                        a[j] = tmp;
                    }

                    public static void main(String[] args) {
                        String[] apps = {"upi", "irctc"};
                        swap(apps, 0, 1);
                        System.out.println(Arrays.toString(apps));
                    }
                }
                """, ["T", "?", "Object", "T extends Number"], 0,
                 "The method declares T. A wildcard can't be declared, `Object` leaves T undefined, and a Number bound rejects a String[].",
                 expect="[irctc, upi]"),
            order("Put the lines in order so it prints `CHAI`.", [
                "record Box<T>(T value) {}",
                "Box<String> b = new Box<>(\"chai\");",
                "String s = b.value().toUpperCase();",
                "System.out.println(s);",
            ], "Declare the generic record, create one with the diamond, read the value (already a String, no cast), then print.",
                expect="CHAI"),
        ],
        docs="https://docs.oracle.com/javase/tutorial/java/generics/types.html",
        hook=hook(
            "A generic class is a tiffin box with a label slot. Write \"rajma\" on the label and the canteen refuses to put anything else in, and you never have to open it to check what's inside.",
            "The type argument is the label: the compiler checks what goes in, so nothing needs a cast coming out.",
        ),
    ),
    topic(
        "java-gen-erasure", "Type erasure and its consequences", "interview", 3, 5, 24,
        covers=[
            "What the compiler erases: type parameters become their bound (or Object), casts are inserted",
            "One class at run time: ArrayList<String> and ArrayList<Integer> share a Class object and static fields",
            "No new T(), no new T[n], no instanceof T, no T.class",
            "Overloads that clash after erasure (name clash: same erasure)",
            "Bridge methods",
            "Reifiable vs non-reifiable types; instanceof List<?> works, List<String> from Object doesn't",
            "Heap pollution, generic varargs and @SafeVarargs",
        ],
        brief=md("""
            - Generics are checked by `javac`, then **erased**: `T` becomes its bound (`Object` if unbounded), `List<String>` becomes `List`, and casts are inserted where values come out.
            - At run time `new ArrayList<String>().getClass() == new ArrayList<Integer>().getClass()` is `true`. Static fields are shared too.
            - So you can't write `new T()`, `new T[n]`, `x instanceof T` or `T.class`. Pass a `Class<T>` or a factory (`Supplier<T>`, `IntFunction<T[]>`) instead.
            - `f(List<String>)` and `f(List<Integer>)` can't be overloads: both erase to `f(List)`.
            - The compiler adds **bridge methods** so overriding still works after erasure.
            - **Reifiable** types keep full type info at run time: primitives, non-generic classes, raw types, `List<?>`. `List<String>` doesn't.
            - **Heap pollution**: a `List<String>` variable pointing at something that isn't one. Generic varargs can cause it; `@SafeVarargs` promises a method doesn't.
            - **Trap:** an unchecked cast `(T) obj` checks nothing; the ClassCastException appears later, at the caller.
        """),
        deep=md("""
            ### What erasure does
            Java added generics in 2004 without changing the JVM, so old and new bytecode could mix. The compiler checks your generic types, then removes them:

            ```java
            // you write                          // javac emits (roughly)
            class Box<T> { T v; T get() {..} }    class Box { Object v; Object get() {..} }
            Box<String> b = new Box<>();          Box b = new Box();
            String s = b.get();                   String s = (String) b.get();
            ```

            - An unbounded `T` becomes `Object`; `<T extends Comparable<T>>` becomes `Comparable`.
            - Parameterised types lose their arguments: `List<String>` is just `List` in the bytecode.
            - The compiler inserts casts where a generic value flows into a specific type.

            The declared generic signatures do survive as metadata in the class file (reflection can read `List<String>` off a field or a superclass), but **objects** carry no type arguments. An `ArrayList` doesn't know it was created as `ArrayList<String>`.

            ### Consequences you must know
            One class at run time:
            ```java
            System.out.println(new ArrayList<String>().getClass() == new ArrayList<Integer>().getClass()); // true
            ```

            Static fields of a generic class are shared by every parameterisation, because there's only one class.

            No `new T()`: at run time `T` is `Object`, so the JVM wouldn't know what to build. No `new T[n]` either: an array must know its element type when it is created. Workarounds:

            ```java
            static <T> T make(Supplier<T> factory) { return factory.get(); }   // make(Ticket::new)
            static <T> T[] arrayOf(IntFunction<T[]> gen, int n) { return gen.apply(n); }
            ```

            This is why `ArrayList` stores an `Object[] elementData` and casts on `get`, and why `list.toArray(String[]::new)` asks you for the array.

            `x instanceof T` and `T.class` don't compile. To test a type at run time, keep a `Class<T>` and call `type.isInstance(x)` and `type.cast(x)`.

            ### Overloads that clash
            ```java
            void pay(List<Upi> xs)  { }
            void pay(List<Card> xs) { }   // error: name clash, both have erasure pay(List)
            ```

            Two methods in a class can't have the same erased signature. Give them different names (`payUpi`, `payCards`).

            ### Bridge methods
            ```java
            class Rupee implements Comparable<Rupee> {
                public int compareTo(Rupee o) { ... }
            }
            ```

            After erasure, `Comparable` declares `compareTo(Object)`, but `Rupee` only has `compareTo(Rupee)`. The compiler quietly adds a **bridge method** `compareTo(Object o) { return compareTo((Rupee) o); }` so that code calling through `Comparable` still reaches your method. Reflection reports it with `Method.isBridge()`. Bridges also appear when an override narrows a return type. You see them in stack traces as an extra frame, and they explain why passing a wrong type through a raw `Comparable` fails with ClassCastException inside a method you never wrote.

            ### Reifiable types
            A type is **reifiable** if its full meaning exists at run time: primitives, non-generic types, raw types, unbounded wildcards (`List<?>`), and arrays of these. `List<String>`, `List<? extends Number>` and `T` are not.

            Only reifiable types work where the JVM must check: array creation and casts that really check. `o instanceof List<?>` works. Since Java 16, `instanceof List<String>` compiles only when the compiler can prove it safe (for example from a `Collection<String>`); from `Object` it is an error. `catch` needs a reifiable type, so a generic class can't extend `Throwable`.

            ### Heap pollution and @SafeVarargs
            **Heap pollution** means a variable of a parameterised type refers to an object that isn't of that type. Unchecked casts and raw types cause it, and so do generic varargs, because `T...` is really a `T[]` that the compiler has to create as an erased `Object[]`:

            ```java
            static <T> T[] toArray(T... xs) { return xs; }
            static <T> T[] pair(T a, T b) { return toArray(a, b); }   // creates an Object[]
            String[] s = pair("a", "b");   // ClassCastException: Object[] is not String[]
            ```

            The compiler warns "possible heap pollution". If your varargs method only reads the elements and never stores into the array or lets it escape, mark it `@SafeVarargs` (allowed on static, final and private methods, and constructors). `List.of`, `Arrays.asList` and `EnumSet.of` are annotated this way.

            ### The unchecked cast trap
            ```java
            @SuppressWarnings("unchecked")
            static <T> T setting(Map<String, Object> cfg, String key) { return (T) cfg.get(key); }
            Integer timeout = setting(cfg, "timeout");   // value is "30": fails HERE, not in setting()
            ```

            `(T)` erases to `(Object)`, so it checks nothing. Suppress the warning only when you can prove the cast is safe, and keep the suppression on the smallest scope.

            Use it when: an interviewer asks "how do generics work at run time", when a library needs a `Class<T>` argument, or when a ClassCastException appears on a line with no cast.
        """),
        interview=[
            card("What is type erasure?",
                 "The compiler checks generic types and then removes them: type parameters become their bound or Object, parameterised types become raw, and casts are inserted. Objects carry no type arguments at run time. It kept bytecode compatible with pre-Java-5 code.",
                 twists=["What does `new ArrayList<String>().getClass() == new ArrayList<Integer>().getClass()` print, and why?",
                         "If types are erased, how can a framework like Jackson read `List<Order>` from a field declaration?"]),
            card("Why can't you write `new T()` or `new T[10]`?",
                 "At run time T is erased to its bound, so the JVM doesn't know which class to instantiate, and arrays must know their element type at creation. Pass a `Supplier<T>`, an `IntFunction<T[]>` or a `Class<T>` instead.",
                 twists=["Then how does ArrayList store its elements?", "Why does `toArray` take an argument like `String[]::new`?"]),
            card("Why won't `void f(List<String>)` and `void f(List<Integer>)` compile together?",
                 "Both erase to `f(List)`, so the class would have two methods with the same JVM signature. The compiler reports a name clash. Rename one.",
                 twists=["Would `void f(List<String>)` and `int f(List<Integer>)` compile?"], trap=True),
            card("What is a bridge method?",
                 "A synthetic method the compiler generates so overriding survives erasure. For `class Rupee implements Comparable<Rupee>`, it adds `compareTo(Object)` that casts and calls `compareTo(Rupee)`.",
                 twists=["A stack trace shows `compareTo` twice for one call. Why?"]),
            card("What is heap pollution and what does @SafeVarargs promise?",
                 "Heap pollution is a parameterised variable pointing at an object of the wrong type, usually via raw types, unchecked casts or generic varargs arrays. @SafeVarargs promises the method doesn't store into or leak its varargs array, which silences the warning at every call.",
                 twists=["Why can't you put @SafeVarargs on an overridable instance method?"]),
            card("What is a reifiable type?",
                 "One whose full type exists at run time: primitives, non-generic classes, raw types, `List<?>` and arrays of these. Array creation and `instanceof` need reifiable types.",
                 twists=["Which compiles from an `Object o`: `o instanceof List<?>` or `o instanceof List<String>`?",
                         "Why can't you write `class ApiError<T> extends Exception`?"], trap=True),
        ],
        checks=[
            predict("""
                List<String> a = new ArrayList<>();
                List<Integer> b = new ArrayList<>();
                System.out.println(a.getClass() == b.getClass());
                System.out.println(a.getClass().getSimpleName());
                """, ["true\nArrayList", "false\nArrayList", "true\nArrayList<String>", "Error: CompileError"], 0,
                    "Erasure leaves one ArrayList class; objects don't remember their type arguments."),
            predict("""
                import java.util.*;

                public class Main {
                    static void print(List<String> xs) { System.out.println("strings"); }
                    static void print(List<Integer> xs) { System.out.println("ints"); }

                    public static void main(String[] args) {
                        print(List.of("upi"));
                    }
                }
                """, ["Error: CompileError", "strings", "ints", "strings\nints"], 0,
                    "Both methods erase to print(List): a name clash, so the class doesn't compile."),
            predict("""
                import java.util.*;

                public class Main {
                    static class Counter<T> {
                        static int made = 0;
                        Counter() { made++; }
                    }

                    public static void main(String[] args) {
                        new Counter<String>();
                        new Counter<Integer>();
                        new Counter<Double>();
                        System.out.println(Counter.made);
                    }
                }
                """, ["3", "1", "0", "Error: CompileError"], 0,
                    "All three are the same class at run time, so they share one static field."),
            predict("""
                import java.util.*;

                public class Main {
                    static <T> T[] toArray(T... xs) { return xs; }
                    static <T> T[] pair(T a, T b) { return toArray(a, b); }

                    public static void main(String[] args) {
                        Object[] o = pair("a", "b");
                        System.out.println(o.length);
                        String[] s = pair("a", "b");
                        System.out.println(s.length);
                    }
                }
                """, ["2\nError: ClassCastException", "2\n2", "Error: CompileError", "Error: ClassCastException"], 0,
                    "Inside pair, T is erased, so the varargs array is an Object[]. Assigning it to String[] fails the inserted cast."),
            predict("""
                import java.lang.reflect.Method;
                import java.util.*;

                public class Main {
                    static class Rupee implements Comparable<Rupee> {
                        final long paise;
                        Rupee(long paise) { this.paise = paise; }
                        public int compareTo(Rupee o) { return Long.compare(paise, o.paise); }
                    }

                    public static void main(String[] args) {
                        long bridges = Arrays.stream(Rupee.class.getDeclaredMethods()).filter(Method::isBridge).count();
                        System.out.println(bridges);
                    }
                }
                """, ["1", "0", "2", "Error: CompileError"], 0,
                    "The compiler adds compareTo(Object), which casts and calls compareTo(Rupee). That one method is the bridge."),
            concept("Which of these is a reifiable type?", ["List<?>", "List<String>", "List<? extends Number>", "T"], 0,
                    "An unbounded wildcard carries no lost information, so List<?> is fully known at run time. The others lose their arguments."),
            concept("`Object o = List.of(\"a\");` Which line compiles?",
                    ["boolean b = o instanceof List<?>;", "boolean b = o instanceof List<String>;",
                     "boolean b = o instanceof List<Integer>;", "None of them"], 0,
                    "From Object the compiler can't prove the element type, so instanceof List<String> is an error. List<?> is reifiable."),
            review("An AI wrote this generic stack. What's wrong?", """
                public class Stack<T> {
                    private T[] items = new T[16];
                    private int size;

                    public void push(T x) { items[size++] = x; }
                    public T pop() { return items[--size]; }
                }
                """, ["Line 2: generic array creation doesn't compile; use Object[] and cast on pop, or take an IntFunction<T[]>",
                      "Line 5: size++ should be ++size", "Line 6: pop must return Object", "Nothing is wrong"], 0,
                     "The JVM must know an array's element type when creating it, and T is erased. ArrayList uses an Object[] for this reason. (It also never grows, but it doesn't compile first.)"),
            review("An AI wrote this config helper. A caller gets a ClassCastException on the `Integer timeout = ...` line. Why?", """
                @SuppressWarnings("unchecked")
                static <T> T setting(Map<String, Object> cfg, String key) {
                    return (T) cfg.get(key);
                }

                // cfg came from a JSON file: {"timeout": "30"}
                Integer timeout = setting(cfg, "timeout");
                """, ["Line 3: the cast to T is unchecked and erased to Object, so the String passes through and fails at the caller's hidden cast",
                      "Line 3: the cast throws inside setting()", "Line 7: Integer can't be inferred",
                      "Line 2: Map<String, Object> can't hold a String"], 0,
                     "(T) checks nothing at run time. The inserted (Integer) cast at the call site is where it fails. Take a Class<T> and call type.cast to fail early with a clear message."),
            scenario("Your generic event bus needs `if (event instanceof T)` to pick handlers, and javac rejects it. What's the standard fix?",
                     ["Store a `Class<T>` for each handler and call `type.isInstance(event)`",
                      "Cast to T inside a try/catch", "Use a raw type for the event", "Add @SafeVarargs"], 0,
                     "T is erased, so the type must be carried as a value. Class<T> gives isInstance and cast at run time."),
            fill("Fill in the annotation so this compiles and prints `3`.", """
                import java.util.*;

                public class Main {
                    @____
                    static <T> int count(T... items) { return items.length; }

                    public static void main(String[] args) {
                        System.out.println(count(List.of(1), List.of(2), List.of(3)));
                    }
                }
                """, ["SafeVarargs", "SuppressWarnings", "Override", "FunctionalInterface"], 0,
                 "@SafeVarargs fits a static generic varargs method that only reads its array. @SuppressWarnings needs a value, @Override needs a superclass method, and @FunctionalInterface goes on interfaces.",
                 expect="3"),
            order("You can't write `new T[n]`, but reflection can build an array from a Class object. Put the lines in order so it prints `3 UPI`.", [
                "Class<String> type = String.class;",
                "Object raw = java.lang.reflect.Array.newInstance(type, 3);",
                "String[] arr = (String[]) raw;",
                "arr[0] = \"UPI\";",
                "System.out.println(arr.length + \" \" + arr[0]);",
            ], "The Class object carries the element type erasure removed, so Array.newInstance can create a real String[].",
                expect="3 UPI"),
        ],
        docs="https://docs.oracle.com/javase/tutorial/java/generics/erasure.html",
        hook=hook(
            "Generics are the security guard at the railway gate who checks every ticket. Once you're on the platform the tickets are torn off, and nobody inside can tell which class you paid for.",
            "Types are checked at compile time and gone at run time.",
        ),
    ),
    topic(
        "java-gen-wildcards", "Wildcards and PECS", "interview", 3, 5, 24,
        covers=[
            "Generics are invariant: List<Integer> is not a List<Number> (arrays are covariant)",
            "? extends T: read as T, can't add (except null)",
            "? super T: add T values, read only as Object",
            "PECS: producer extends, consumer super",
            "List<Object> vs List<?> vs raw List",
            "Collections.copy as a PECS example",
            "Recursive bounds: <T extends Comparable<? super T>> and why LocalDate needs it",
            "Reading wildcard-heavy signatures",
        ],
        brief=md("""
            - Generics are **invariant**: a `List<Integer>` is not a `List<Number>`, or you could add a `Double` to a list of integers.
            - `List<? extends Number>` accepts `List<Integer>`, `List<Double>`... You can **read** `Number`s, but can't **add** anything except `null`.
            - `List<? super Integer>` accepts `List<Integer>`, `List<Number>`, `List<Object>`. You can **add** `Integer`s; reads come out as `Object`.
            - **PECS**: a parameter that **p**roduces values for you is `extends`; one that **c**onsumes your values is `super`. `Collections.copy(List<? super T> dest, List<? extends T> src)`.
            - `List<?>` is a list of some unknown type: read as `Object`, add nothing. `List<Object>` accepts only an actual `List<Object>`.
            - `<T extends Comparable<? super T>>` also accepts types that compare as their parent, like `LocalDate` (a `Comparable<ChronoLocalDate>`).
            - Wildcards go on parameters, not return types.
            - **Trap:** `List<? extends Number> xs = new ArrayList<Integer>(); xs.add(5);` doesn't compile.
        """),
        deep=md("""
            ### Invariance: why you need wildcards
            `Integer` is a subtype of `Number`, but `List<Integer>` is **not** a subtype of `List<Number>`:

            ```java
            List<Integer> scores = new ArrayList<>(List.of(186, 92));
            List<Number> nums = scores;   // compile error
            nums.add(3.5);                // ...because this would put a Double into scores
            ```

            Arrays made the opposite choice. They are **covariant**, so `Object[] o = new String[2];` compiles, and the mistake is caught only at run time with `ArrayStoreException` when you store an `Integer`. Generics catch it at compile time instead, and **wildcards** win back the flexibility safely.

            ### ? extends T: a source you read from
            ```java
            static double total(List<? extends Number> amounts) {
                double sum = 0;
                for (Number n : amounts) sum += n.doubleValue();
                return sum;
            }
            total(List.of(100, 250));       // List<Integer>  -> 350.0
            total(List.of(99.5, 0.5));      // List<Double>   -> 100.0
            ```

            Whatever the real list is, every element is some `Number`, so reading is safe. Adding isn't: the list might be a `List<Double>`, so `amounts.add(5)` is rejected. Only `null` can be added.

            ### ? super T: a sink you write to
            ```java
            static void addTicketNos(List<? super Integer> out) {
                out.add(4021);
                out.add(4022);
            }
            List<Number> a = new ArrayList<>();  addTicketNos(a);
            List<Object> b = new ArrayList<>();  addTicketNos(b);
            ```

            The list holds `Integer` or something above it, so an `Integer` always fits. Reading gives you only `Object`, since the list could be a `List<Object>` holding anything.

            ### PECS
            Josh Bloch's rule of thumb: **Producer Extends, Consumer Super**. Ask of each parameter: does it hand values to my method (producer, `extends`), take values from it (consumer, `super`), or both (plain `T`)?

            `Collections.copy` uses both:
            ```java
            public static <T> void copy(List<? super T> dest, List<? extends T> src)
            ```

            `src` produces `T`s and `dest` consumes them, so you can copy a `List<Integer>` into a `List<Number>`. It overwrites by index and throws `IndexOutOfBoundsException` if `dest` is shorter than `src`; it doesn't grow `dest`. Other JDK examples: `addAll(Collection<? extends E>)`, `BlockingQueue.drainTo(Collection<? super E>)`, `forEach(Consumer<? super T>)`, and `Stream.map(Function<? super T, ? extends R>)`, where the function consumes `T` and produces `R`.

            ### List<Object>, List<?> and raw List
            - `List<Object>`: a list meant to hold anything. Only a real `List<Object>` can be passed in, but you may add any object.
            - `List<?>`: a list of **some** type you don't know. Any `List<X>` can be passed in; you read `Object` and add nothing but `null`. Use it for methods like `printAll(List<?> xs)` or `xs.size()`.
            - `List` (raw): checking switched off. Avoid.

            ### Recursive bounds with ? super
            `Collections.max` is declared roughly as `<T extends Comparable<? super T>> T max(Collection<? extends T>)`. Why not `Comparable<T>`? Because many classes are comparable to a **parent** type. `LocalDate` implements `ChronoLocalDate`, which is `Comparable<ChronoLocalDate>`, so `LocalDate` is not a `Comparable<LocalDate>`:

            ```java
            static <T extends Comparable<T>> T maxA(List<T> xs) { ... }
            static <T extends Comparable<? super T>> T maxB(List<T> xs) { ... }

            List<LocalDate> holidays = List.of(LocalDate.of(2026, 1, 26), LocalDate.of(2026, 8, 15));
            maxA(holidays);   // compile error
            maxB(holidays);   // 2026-08-15
            ```

            The same happens with your own class hierarchies: if `Train implements Comparable<Train>` and `Express extends Train`, then a `List<Express>` needs the `? super T` form.

            ### Reading a wildcard-heavy signature
            Take it apart from the type parameters outward:

            ```java
            static <T, K> Map<K, List<T>> groupBy(Collection<? extends T> items,
                                                   Function<? super T, ? extends K> key)
            ```

            1. `T` is the item type, `K` is the key type.
            2. `items` produces `T`s: any collection of `T` or a subtype.
            3. `key` consumes a `T` (it may accept a supertype, like a `Function<Object, String>`) and produces a `K` or a subtype.
            4. The result has no wildcards: callers get a plain `Map<K, List<T>>`.

            That last point is a rule: put wildcards on **parameters**, not return types, so callers aren't forced to deal with them.

            Use it when: writing any utility or API method that takes collections or functions. Plain `T` when the method both reads and writes, `extends` for inputs it reads, `super` for outputs it fills.
        """),
        interview=[
            card("Why isn't `List<Integer>` a subtype of `List<Number>`?",
                 "If it were, you could assign it to a `List<Number>` variable and add a `Double`, corrupting the integer list. Generics are invariant to prevent that at compile time.",
                 twists=["`Integer[]` IS an `Object[]`. What goes wrong at run time because of that?",
                         "Which is NOT true: (a) List<Integer> is a List<? extends Number> (b) List<Integer> is a List<Number> (c) List<Number> is a List<? super Integer>"],
                 trap=True),
            card("Explain PECS.",
                 "Producer Extends, Consumer Super. A parameter you only read from takes `? extends T`; one you only write to takes `? super T`; one you do both with takes plain `T`. `Collections.copy(List<? super T> dest, List<? extends T> src)` is the textbook case.",
                 twists=["Design the signature of `moveAll(from, to)` that moves Integers into a list of Numbers or Objects.",
                         "In `Stream.map(Function<? super T, ? extends R>)`, which side is the producer?"]),
            card("What can you add to a `List<? extends Number>`?",
                 "Only `null`. The real list could be a `List<Integer>` or a `List<Double>`, so the compiler can't allow any specific Number.",
                 twists=["And what can you read from a `List<? super Integer>`?"], trap=True),
            card("What's the difference between `List<?>`, `List<Object>` and raw `List`?",
                 "`List<Object>` holds anything but only accepts an actual `List<Object>` argument. `List<?>` accepts any list, but you can't add to it (except null). Raw `List` turns type checking off.",
                 twists=["Your `printAll(List<Object>)` won't accept a `List<String>`. What one change fixes it?"]),
            card("Why does `Collections.sort` declare `<T extends Comparable<? super T>>`?",
                 "So it works for classes that are comparable to a supertype, such as `LocalDate` (a `Comparable<ChronoLocalDate>`) or a subclass of a Comparable parent. With `Comparable<T>` those lists would be rejected.",
                 twists=["`class Express extends Train` and `Train implements Comparable<Train>`. Does `<T extends Comparable<T>> max(List<T>)` accept a `List<Express>`?"]),
            card("Should a method return a wildcard type like `List<? extends Number>`?",
                 "Usually not. Wildcards belong on parameters to make them flexible; a wildcard return type forces every caller to deal with an unknown type. Return a concrete parameterised type.",
                 twists=["When is a wildcard return type acceptable?"]),
        ],
        checks=[
            predict("""
                List<Integer> scores = new ArrayList<>(List.of(186, 92));
                List<Number> nums = scores;
                nums.add(3.5);
                System.out.println(scores);
                """, ["Error: CompileError", "[186, 92, 3.5]", "Error: ClassCastException", "Error: ArrayStoreException"], 0,
                    "Generics are invariant, so line 2 is rejected. That's exactly what stops line 3 from corrupting scores."),
            predict("""
                Object[] seats = new String[2];
                seats[0] = "S1-23";
                seats[1] = 42;
                System.out.println(seats[0]);
                """, ["Error: ArrayStoreException", "S1-23", "Error: CompileError", "Error: ClassCastException"], 0,
                    "Arrays are covariant, so this compiles, but the JVM checks each store and rejects an Integer in a String[]."),
            predict("""
                import java.util.*;

                public class Main {
                    static double total(List<? extends Number> xs) {
                        double sum = 0;
                        for (Number n : xs) sum += n.doubleValue();
                        return sum;
                    }

                    public static void main(String[] args) {
                        System.out.println(total(List.of(100, 250)) + " " + total(List.of(99.5, 0.5)));
                    }
                }
                """, ["350.0 100.0", "350 100.0", "Error: CompileError", "450.0"], 0,
                    "`? extends Number` accepts both a List<Integer> and a List<Double>; doubleValue makes both sums doubles."),
            predict("""
                List<? extends Number> xs = new ArrayList<Integer>();
                xs.add(5);
                System.out.println(xs);
                """, ["Error: CompileError", "[5]", "Error: ClassCastException", "[]"], 0,
                    "The compiler doesn't know which Number subtype the list holds, so it allows no add except null."),
            predict("""
                List<Number> dest = new ArrayList<>();
                Collections.copy(dest, List.of(1, 2));
                System.out.println(dest);
                """, ["Error: IndexOutOfBoundsException", "[1, 2]", "[]", "Error: CompileError"], 0,
                    "Collections.copy overwrites by index and never grows dest. An empty dest can't fit two elements."),
            concept("Which signature lets callers copy a `List<Integer>` into a `List<Number>` or a `List<Object>`?",
                    ["<T> void copy(List<? super T> dest, List<? extends T> src)",
                     "<T> void copy(List<T> dest, List<T> src)",
                     "<T> void copy(List<? extends T> dest, List<? super T> src)",
                     "void copy(List<Object> dest, List<Object> src)"], 0,
                    "src produces T (extends), dest consumes T (super). The swapped version would let you read from dest and write to src, the wrong way round."),
            concept("A method takes `List<?> xs`. Which call inside it compiles?",
                    ["Object o = xs.get(0);", "xs.add(\"x\");", "xs.add(new Object());", "String s = xs.get(0);"], 0,
                    "Elements of an unknown type are at least Objects. Adding anything but null is rejected."),
            review("An AI wrote this to find the latest date, and javac rejects the call. What's wrong?", """
                static <T extends Comparable<T>> T latest(List<T> xs) {
                    T best = xs.get(0);
                    for (T x : xs) if (x.compareTo(best) > 0) best = x;
                    return best;
                }

                List<LocalDate> holidays = List.of(LocalDate.of(2026, 1, 26), LocalDate.of(2026, 8, 15));
                System.out.println(latest(holidays));
                """, ["Line 1: LocalDate is Comparable<ChronoLocalDate>, not Comparable<LocalDate>; the bound must be Comparable<? super T>",
                      "Line 3: compareTo needs a cast", "Line 7: List.of can't hold dates", "Line 2: should start from null"], 0,
                     "`? super T` accepts types that compare as a parent type. That's why Collections.max and sort use it."),
            review("An AI wrote a helper to log any list. Calls with `List<String>` fail to compile. What's wrong?", """
                static void logAll(List<Object> items) {
                    for (Object item : items) System.out.println("LOG " + item);
                }

                List<String> events = List.of("login", "pay");
                logAll(events);
                """, ["Line 1: List<String> is not a List<Object>; take List<?> instead",
                      "Line 2: println can't print Object", "Line 6: List.of is immutable", "Nothing is wrong"], 0,
                     "Invariance rejects the call. A read-only method over any list should take List<?> (or List<? extends Object>)."),
            scenario("You're writing `drainTo(target)` for a ticket queue that moves `Ticket`s out into a collection the caller provides. Callers have `List<Ticket>`, `List<Object>` and `Set<Ticket>`. Which parameter type?",
                     ["Collection<? super Ticket>", "Collection<? extends Ticket>", "List<Ticket>", "Collection<Object>"], 0,
                     "The target consumes Tickets, so it's `super`, and Collection covers both lists and sets. BlockingQueue.drainTo is declared this way."),
            fill("Fill in so the helper works for both lists and the program prints `[0, 0] [0]`.", """
                import java.util.*;

                public class Main {
                    static void zeros(List<____> xs, int n) {
                        for (int i = 0; i < n; i++) xs.add(0);
                    }

                    public static void main(String[] args) {
                        List<Number> a = new ArrayList<>();
                        List<Object> b = new ArrayList<>();
                        zeros(a, 2);
                        zeros(b, 1);
                        System.out.println(a + " " + b);
                    }
                }
                """, ["? super Integer", "? extends Integer", "Integer", "?"], 0,
                 "The list consumes Integers, so it's `? super Integer`. `extends` and `?` forbid add, and plain Integer rejects List<Number>.",
                 expect="[0, 0] [0]"),
            order("Put the lines in order so it prints `[3, 1, 2, 0.0]`.", [
                "List<Integer> src = List.of(3, 1, 2);",
                "List<Number> dest = new ArrayList<>(Collections.nCopies(src.size() + 1, 0.0));",
                "Collections.copy(dest, src);",
                "System.out.println(dest);",
            ], "dest must be at least as long as src before copy; copy overwrites the first three slots and leaves the last 0.0.",
                expect="[3, 1, 2, 0.0]"),
        ],
        docs="https://docs.oracle.com/javase/tutorial/java/generics/wildcardGuidelines.html",
        hook=hook(
            "A `? extends Fruit` box is a sealed delivery crate: you can take fruit out, but you can't slip anything in because you don't know if it's the mango crate or the banana crate. A `? super Mango` box is a donation bin that takes mangoes, though whatever you pull out is just \"some item\".",
            "Producer extends, consumer super: read from extends, write to super.",
        ),
    ),
    topic(
        "java-gen-advanced", "Advanced generics: recursive bounds and type tokens", "mastery", 2, 6, 28,
        covers=[
            "Recursive generics: Enum<E extends Enum<E>>, Comparable hierarchies and self-typed builders",
            "Type tokens: Class<T> for cast, isInstance and creation; type-safe heterogeneous containers",
            "Super type tokens: capturing List<Order> with an anonymous subclass (TypeReference)",
            "Generic singletons and static factories (emptyList, naturalOrder, List.of)",
            "Why Java has no generic arrays",
            "Capture conversion and private generic helper methods",
            "Reading library signatures: Stream.map, Collectors.groupingBy, Collections.max",
        ],
        brief=md("""
            - **Recursive bound**: `class Enum<E extends Enum<E>>` means each enum compares only with itself. The same trick gives **self-typed builders**: `Builder<B extends Builder<B>>` with `abstract B self()`, so `name(..)` returns the subclass and chaining keeps working.
            - **Type token**: pass a `Class<T>` to carry the erased type: `type.cast(x)`, `type.isInstance(x)`. A `Map<Class<?>, Object>` with typed `get` is a type-safe heterogeneous container.
            - **Super type token**: `new TypeReference<List<Order>>() {}` keeps the full type in the anonymous class's metadata. Jackson, Gson and Spring use it.
            - **Generic singleton**: `Collections.emptyList()` returns one shared object for every `T`.
            - **No generic arrays**: arrays check stores at run time, erased generics can't, so `new List<String>[n]` is banned.
            - **Capture**: `List<?>` can't `set` its own elements; a private `<T>` helper names the captured type.
            - **Trap:** `List<String>.class` doesn't exist; there's only `List.class`.
        """),
        deep=md("""
            ### Recursive generics
            A type parameter can be bounded by a type that mentions it. The JDK's enum base class is declared `class Enum<E extends Enum<E>> implements Comparable<E>`. Every `enum Coach { SL, AC3, AC2 }` is really `class Coach extends Enum<Coach>`, so `Coach.SL.compareTo(x)` accepts only a `Coach`. `<T extends Comparable<? super T>>` in sorting methods is the same idea.

            The everyday use is a **builder hierarchy**. Without generics, a parent's setter returns the parent type and chaining breaks:

            ```java
            new TrainBuilder().name("Rajdhani").coaches(18);   // error: Builder has no coaches()
            ```

            Give the parent a **self type**:

            ```java
            abstract static class Builder<B extends Builder<B>> {
                protected String name;
                B name(String n) { name = n; return self(); }
                protected abstract B self();
            }
            static final class TrainBuilder extends Builder<TrainBuilder> {
                private int coaches;
                TrainBuilder coaches(int c) { coaches = c; return this; }
                protected TrainBuilder self() { return this; }
                String build() { return name + ":" + coaches; }
            }
            new TrainBuilder().name("Rajdhani").coaches(18).build();   // "Rajdhani:18"
            ```

            `self()` avoids an unchecked `(B) this` cast. Java has no real self type, so nothing stops `class Odd extends Builder<TrainBuilder>`; the pattern relies on discipline.

            ### Type tokens
            Erasure removes `T`, so code that needs it at run time takes it as a value: `Class<T>`. `String.class` has type `Class<String>`, and `type.cast(o)` really checks, unlike `(T) o`:

            ```java
            static <T> List<T> only(List<?> xs, Class<T> type) {
                List<T> out = new ArrayList<>();
                for (Object x : xs) if (type.isInstance(x)) out.add(type.cast(x));
                return out;
            }
            only(List.of(1, "upi", 2.5, "irctc"), String.class);   // [upi, irctc]
            ```

            A `Map<Class<?>, Object>` whose `put` takes `(Class<T>, T)` and whose `get` returns `type.cast(map.get(type))` is a **type-safe heterogeneous container**: one map holding an `Integer` port, a `String` host and a `Duration` timeout, each read back with its own type. `obj.getClass()` returns `Class<? extends X>`, where X is the erased static type.

            `Class<T>` can't express `List<Order>`; there's only `List.class`. **Super type tokens** get around this. A generic superclass written in a class declaration is kept in the class file, so an anonymous subclass captures it:

            ```java
            abstract static class TypeRef<T> {
                final Type type = ((ParameterizedType) getClass().getGenericSuperclass())
                                      .getActualTypeArguments()[0];
            }
            new TypeRef<Map<String, List<Integer>>>() {}.type
            // java.util.Map<java.lang.String, java.util.List<java.lang.Integer>>
            ```

            The `{}` matters: without a subclass there's no declaration to read. Jackson's `TypeReference`, Gson's `TypeToken` and Spring's `ParameterizedTypeReference` work this way.

            ### Generic singletons and factories
            Because of erasure, one immutable object can serve every type argument if it never hands out a wrong `T`. `Collections.emptyList()` returns the same empty list cast to `List<T>`; `Comparator.naturalOrder()` returns one shared comparator. **Generic static factories** (`List.of`, `Map.entry`, `Optional.of`, your own `Pair.of(k, v)`) let inference fill in the types, so callers never repeat them.

            ### Why there are no generic arrays
            Arrays are **covariant** and **reified**: a `String[]` knows it's a `String[]` and checks every store. Generics are invariant and erased. Mixing them would hide errors:

            ```java
            List<String>[] lists = new List<String>[2];   // suppose this compiled
            Object[] objs = lists;                        // legal: arrays are covariant
            objs[0] = List.of(42);                        // the store check sees only List: passes
            String s = lists[0].get(0);                   // ClassCastException, no warning anywhere
            ```

            So creating `new List<String>[n]` or `new T[n]` is forbidden. `new List<?>[n]` is allowed because `List<?>` is reifiable. Prefer `List<List<String>>`. Generic varargs are the one place the compiler makes such an array itself, hence its heap-pollution warning.

            ### Capture conversion
            Each `?` stands for one specific unknown type. The compiler gives it a name like `CAP#1`. That's why this fails:

            ```java
            static void swap(List<?> xs, int i, int j) {
                xs.set(i, xs.get(j));   // error: Object cannot be converted to CAP#1
            }
            ```

            `get` returns `Object`, and `set` wants a `CAP#1`. A private generic helper lets the compiler infer `T = CAP#1`, giving the value a name:

            ```java
            static void swap(List<?> xs, int i, int j) { swapHelper(xs, i, j); }
            private static <T> void swapHelper(List<T> xs, int i, int j) {
                T tmp = xs.get(i);
                xs.set(i, xs.get(j));
                xs.set(j, tmp);
            }
            ```

            The public method keeps the simple `List<?>` signature; the helper does the typed work.

            ### Reading library signatures
            ```java
            <R> Stream<R> map(Function<? super T, ? extends R> mapper)
            ```
            The function consumes a `T` (or a supertype) and produces some `R`; the result is a plain `Stream<R>`.

            ```java
            <T, K, D, A, M extends Map<K, D>> Collector<T, ?, M>
                groupingBy(Function<? super T, ? extends K> classifier, Supplier<M> mapFactory,
                           Collector<? super T, A, D> downstream)
            ```
            A `Collector<T, A, R>` takes `T`s, keeps a hidden accumulator `A` (shown as `?`), and returns `R`. Here the classifier makes keys `K`, the factory picks the map type `M`, and the downstream collector turns each group into `D`. `groupingBy(String::length, TreeMap::new, counting())` gives a `TreeMap<Integer, Long>`.

            ```java
            public static <T extends Object & Comparable<? super T>> T max(Collection<? extends T> coll)
            ```
            Erasure uses the first bound, so `Object &` makes `max` erase to return `Object`, the same as before generics. It's there for binary compatibility with old compiled code.

            Use it when: designing libraries, fluent builders, plugin registries or JSON mapping, and when a senior interviewer asks you to explain a signature from `Collectors` line by line.
        """),
        interview=[
            card("What does `class Enum<E extends Enum<E>>` mean?",
                 "Each enum type E extends Enum<E>, so methods like compareTo(E) and getDeclaringClass() are typed to that exact enum. One enum can't be compared with another enum's constants.",
                 twists=["Why can't you call `Coach.SL.compareTo(Quota.TATKAL)`?"]),
            card("A subclass builder's chain breaks because the parent's setters return the parent type. How do you fix it?",
                 "Make the parent generic in its own subtype: `Builder<B extends Builder<B>>`, return `B` from setters through an abstract `self()` that each subclass implements as `return this`.",
                 twists=["Why use `self()` instead of `return (B) this`?", "What can this pattern NOT prevent?"]),
            card("How can a library know you want a `List<Order>` at run time if generics are erased?",
                 "Through a super type token: you create an anonymous subclass like `new TypeReference<List<Order>>() {}`. The generic superclass is recorded in that class's metadata, and the library reads it with getGenericSuperclass().",
                 twists=["What happens if you drop the `{}`?", "Why does `mapper.readValue(json, List.class)` give you a list of maps?"]),
            card("Why does Java forbid `new List<String>[10]`?",
                 "Arrays check element stores at run time using their reified element type, but `List<String>` erases to `List`. Through array covariance you could store a `List<Integer>` unnoticed, and the failure would surface later as a ClassCastException with no warning. `new List<?>[10]` is allowed.",
                 twists=["Then how do generic varargs (`T...`) work at all?"], trap=True),
            card("Why can't `void swap(List<?> xs, int i, int j)` call `xs.set(i, xs.get(j))`?",
                 "Capture conversion gives the wildcard a fresh unknown type CAP#1. get returns Object, and set needs a CAP#1. Delegate to a private `<T> swapHelper(List<T>, ...)`, where T is inferred as the captured type.",
                 twists=["Why not just declare the public method as `<T> void swap(List<T> xs, ...)`?"]),
            card("Read `Collector<T, ?, Map<K, List<T>>> groupingBy(Function<? super T, ? extends K> classifier)` aloud.",
                 "It takes a function that maps each T (or accepts a supertype) to a key K, and returns a collector that consumes T values, uses some internal accumulator type, and produces a Map from K to the list of Ts with that key.",
                 twists=["What does `groupingBy(String::length, TreeMap::new, counting())` return, exactly?",
                         "Why does Collections.max declare `<T extends Object & Comparable<? super T>>`?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    abstract static class Builder<B extends Builder<B>> {
                        protected String name;
                        B name(String n) { name = n; return self(); }
                        protected abstract B self();
                    }

                    static final class TrainBuilder extends Builder<TrainBuilder> {
                        private int coaches;
                        TrainBuilder coaches(int c) { coaches = c; return this; }
                        protected TrainBuilder self() { return this; }
                        String build() { return name + ":" + coaches; }
                    }

                    public static void main(String[] args) {
                        System.out.println(new TrainBuilder().name("Rajdhani").coaches(18).build());
                    }
                }
                """, ["Rajdhani:18", "Error: CompileError", "null:18", "Rajdhani:0"], 0,
                    "name returns B, which is TrainBuilder here, so coaches can be chained after it."),
            review("An AI wrote this builder hierarchy. The last line doesn't compile. Why?", """
                class Builder {
                    protected String name;
                    Builder name(String n) { name = n; return this; }
                }
                class TrainBuilder extends Builder {
                    private int coaches;
                    TrainBuilder coaches(int c) { coaches = c; return this; }
                }

                new TrainBuilder().name("Rajdhani").coaches(18);
                """, ["Line 3: name returns Builder, which has no coaches(); use a self type Builder<B extends Builder<B>>",
                      "Line 7: coaches must return Builder", "Line 10: constructors can't be chained", "Nothing is wrong"], 0,
                     "The static type after name(..) is Builder. A recursive bound lets the parent return the subclass type."),
            predict("""
                import java.util.*;

                public class Main {
                    static <T> List<T> only(List<?> xs, Class<T> type) {
                        List<T> out = new ArrayList<>();
                        for (Object x : xs) if (type.isInstance(x)) out.add(type.cast(x));
                        return out;
                    }

                    public static void main(String[] args) {
                        List<Object> mixed = List.of(1, "upi", 2.5, "irctc", 3);
                        System.out.println(only(mixed, String.class));
                        System.out.println(only(mixed, Integer.class));
                    }
                }
                """, ["[upi, irctc]\n[1, 3]", "[upi, irctc]\n[1, 2.5, 3]", "Error: CompileError", "[]\n[]"], 0,
                    "Class<T> survives erasure, so isInstance can really test the type. 2.5 is a Double, not an Integer."),
            predict("""
                import java.lang.reflect.*;
                import java.util.*;

                public class Main {
                    abstract static class TypeRef<T> {
                        final Type type = ((ParameterizedType) getClass().getGenericSuperclass())
                                .getActualTypeArguments()[0];
                    }

                    public static void main(String[] args) {
                        System.out.println(new TypeRef<List<String>>() {}.type);
                    }
                }
                """, ["java.util.List<java.lang.String>", "java.util.List", "T", "Error: ClassCastException"], 0,
                    "The anonymous subclass's declaration records TypeRef<List<String>>, and reflection reads it back in full."),
            predict("""
                List<String> a = Collections.emptyList();
                List<Integer> b = Collections.emptyList();
                System.out.println((Object) a == (Object) b);
                """, ["true", "false", "Error: CompileError", "Error: ClassCastException"], 0,
                    "emptyList is a generic singleton: one shared immutable object, cast to whatever List<T> you ask for."),
            predict("""
                import java.util.*;

                public class Main {
                    static void swap(List<?> xs, int i, int j) {
                        Object tmp = xs.get(i);
                        xs.set(i, xs.get(j));
                        xs.set(j, tmp);
                    }

                    public static void main(String[] args) {
                        List<String> xs = new ArrayList<>(List.of("a", "b"));
                        swap(xs, 0, 1);
                        System.out.println(xs);
                    }
                }
                """, ["Error: CompileError", "[b, a]", "[a, b]", "Error: UnsupportedOperationException"], 0,
                    "The wildcard is captured as an unknown CAP#1. set needs a CAP#1, and an Object isn't one."),
            fill("Fill in the helper's signature so `swap` works and the program prints `[b, a]`.", """
                import java.util.*;

                public class Main {
                    static void swap(List<?> xs, int i, int j) { swapHelper(xs, i, j); }

                    private static ____ xs, int i, int j) {
                        var tmp = xs.get(i);
                        xs.set(i, xs.get(j));
                        xs.set(j, tmp);
                    }

                    public static void main(String[] args) {
                        List<String> xs = new ArrayList<>(List.of("a", "b"));
                        swap(xs, 0, 1);
                        System.out.println(xs);
                    }
                }
                """, ["<T> void swapHelper(List<T>", "void swapHelper(List<?>", "void swapHelper(List<Object>", "<T> void swapHelper(List<? extends T>"], 0,
                 "With a named T, the compiler infers T as the captured type, so get and set agree. List<?> and ? extends T still can't set, and List<Object> rejects the List<?> argument.",
                 expect="[b, a]"),
            predict("""
                List<String> rails = List.of("upi", "imps", "neft", "irctc", "rtgs");
                TreeMap<Integer, Long> byLength = rails.stream()
                        .collect(Collectors.groupingBy(String::length, TreeMap::new, Collectors.counting()));
                System.out.println(byLength);
                """, ["{3=1, 4=3, 5=1}", "{3=1, 4=3}", "{upi=3, imps=4}", "Error: CompileError"], 0,
                    "The classifier gives Integer keys, TreeMap::new picks M = TreeMap<Integer, Long>, and counting() gives Long values in key order."),
            concept("Why is `new List<String>[10]` a compile error while `new List<?>[10]` is allowed?",
                    ["Arrays check stores at run time, which needs a reifiable element type; List<?> is reifiable, List<String> isn't",
                     "Arrays can't hold interfaces", "List<String> is too large for an array",
                     "Only primitive arrays are allowed in generic code"], 0,
                    "An array's store check sees only the erased List, so a List<String>[] could silently hold a List<Integer>."),
            concept("`enum Coach { SL, AC3 }` is compiled as `final class Coach extends Enum<Coach>`. What does the recursive bound `Enum<E extends Enum<E>>` give you?",
                    ["compareTo and getDeclaringClass are typed to Coach, so a Coach can only be compared with a Coach",
                     "Enums can extend other classes", "Enums can be created with new",
                     "Enum constants are stored in a generic array"], 0,
                    "Enum implements Comparable<E>, and E is the enum itself, so cross-enum comparisons don't compile."),
            scenario("Your service calls `mapper.readValue(json, List.class)` on a JSON array of orders, then `orders.get(0).total()` throws ClassCastException: LinkedHashMap cannot be cast to Order. What's the fix?",
                     ["Pass a super type token: `new TypeReference<List<Order>>() {}`",
                      "Cast the result to List<Order>", "Use List<Object> instead", "Mark the method @SafeVarargs"], 0,
                     "List.class carries no element type, so the mapper builds maps. The anonymous TypeReference subclass records List<Order> for it to read."),
            order("Put the lines in order: store a port in a type-keyed registry and read it back typed, printing `port 8081`.", [
                "Map<Class<?>, Object> registry = new HashMap<>();",
                "registry.put(Integer.class, 8080);",
                "Object raw = registry.get(Integer.class);",
                "Integer port = Integer.class.cast(raw);",
                "System.out.println(\"port \" + (port + 1));",
            ], "The Class object is both the key and a checked cast, the core of a type-safe heterogeneous container.",
                expect="port 8081"),
        ],
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-5.html#jls-5.1.10",
        hook=hook(
            "Erasure tears the label off every parcel. A type token is the courier slip you tape on yourself: `Class<Order>` survives the trip, so the receiver can still check what's inside.",
            "When you need T at run time, pass it as a value: Class<T> or a TypeReference.",
        ),
    ),
]


MEDIA = {
    "java-gen-erasure": [
        diagram(
            "What javac does with generics",
            "The compiler checks the type arguments, then erases them and inserts casts. At run time there is one "
            "ArrayList class, and objects don't know their type arguments.",
            [
                box("src", "List<String> names", 0, 0, "your source", "name"),
                box("javac", "javac", 1, 0, "checks every add/get", "plain"),
                box("erased", "List names", 2, 0, "bytecode: raw type", "object"),
                box("cast", "(String) names.get(0)", 2, 1, "cast inserted", "accent"),
                box("cls", "ArrayList.class", 3, 0, "one class at run time", "object"),
                box("other", "List<Integer> ids", 4, 1, "erases to the same", "muted"),
                box("meta", "Signature metadata", 1, 1, "kept on declarations", "muted"),
            ],
            [
                arrow("src", "javac"), arrow("javac", "erased", "erase"), arrow("javac", "cast", "insert"),
                arrow("erased", "cls"), arrow("other", "cls", None, True),
                arrow("javac", "meta", "reflection only", True),
            ],
        ),
    ],
    "java-gen-wildcards": [
        diagram(
            "Who is a subtype of whom",
            "List<Integer> is not a List<Number>, but both fit List<? extends Number> and List<? super Integer>. "
            "Every List<X> fits List<?>.",
            [
                box("any", "List<?>", 2, 0, "some unknown type", "accent"),
                box("ext", "List<? extends Number>", 1, 1, "read Numbers", "name"),
                box("sup", "List<? super Integer>", 3, 1, "add Integers", "name"),
                box("int", "List<Integer>", 1, 2, None, "object"),
                box("num", "List<Number>", 2, 2, None, "object"),
                box("obj", "List<Object>", 3, 2, None, "object"),
            ],
            [
                arrow("ext", "any"), arrow("sup", "any"),
                arrow("int", "ext"), arrow("int", "sup"),
                arrow("num", "ext"), arrow("num", "sup"),
                arrow("obj", "sup"),
                arrow("int", "num", "not a subtype", True),
            ],
        ),
        diagram(
            "PECS in Collections.copy",
            "The source produces T values, so it is declared with extends. The destination consumes them, so it "
            "is declared with super.",
            [
                box("src", "List<? extends T> src", 0, 0, "producer: you read", "name"),
                box("copy", "Collections.copy", 2, 0, "T = Integer", "accent"),
                box("dest", "List<? super T> dest", 4, 0, "consumer: you write", "name"),
                box("ints", "List<Integer>", 0, 1, "fits src", "object"),
                box("nums", "List<Number>", 4, 1, "fits dest", "object"),
            ],
            [
                arrow("src", "copy", "get"), arrow("copy", "dest", "set"),
                arrow("ints", "src", None, True), arrow("nums", "dest", None, True),
            ],
        ),
    ],
    "java-gen-advanced": [
        diagram(
            "A super type token",
            "The anonymous subclass's declaration records its generic superclass in the class file. Reflection "
            "reads the full type back, even though objects are erased.",
            [
                box("code", "new TypeRef<List<Order>>", 0, 0, "() {} : anonymous class", "name"),
                box("cls", "Main$1.class", 1, 0, "extends TypeRef<...>", "object"),
                box("meta", "Signature attribute", 2, 0, "List<Order> kept here", "accent"),
                box("refl", "getGenericSuperclass", 3, 0, "ParameterizedType", "plain"),
                box("lib", "JSON mapper", 4, 0, "builds real Orders", "object"),
                box("plain", "List.class", 1, 1, "no element type", "muted"),
                box("maps", "list of maps", 2, 1, "ClassCastException later", "muted"),
            ],
            [
                arrow("code", "cls"), arrow("cls", "meta"), arrow("meta", "refl"), arrow("refl", "lib"),
                arrow("plain", "maps", "without a token", True),
            ],
        ),
    ],
}
