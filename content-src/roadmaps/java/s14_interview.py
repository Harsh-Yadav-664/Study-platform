from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 14,
    "id": "java-iv",
    "title": "Java interview rounds",
    "goal": "Handle rapid-fire theory, tricky output questions and coding rounds in Java.",
}

API = "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/"

TOPICS = [
    topic(
        "java-iv-rapid-fire", "Rapid-fire Java theory", "interview", 3, 5, 25,
        covers=[
            "JDK vs JRE vs JVM",
            "final vs finally vs finalize (and why finalize is deprecated)",
            "== vs equals",
            "String vs StringBuilder vs StringBuffer",
            "Abstract class vs interface (default, static and private methods)",
            "Checked vs unchecked exceptions",
            "HashMap vs ConcurrentHashMap (and Hashtable)",
            "Why main is static, and the Java 25 instance main",
            "How to answer a rapid-fire question: one line, then one detail",
        ],
        brief=md("""
            - Answer in one sentence, then add one detail that shows depth.
            - **JVM** runs bytecode; **JRE** = JVM + libraries; **JDK** = JRE + `javac`, `jshell`, `jcmd`.
            - `final` locks a variable, method or class. `finally` always runs after `try` (except `System.exit` or a crash). `finalize` is a GC hook, deprecated for removal (Java 18).
            - `==` compares references for objects; `equals` compares content when the class overrides it.
            - `String` is immutable; `StringBuilder` is mutable and unsynchronised; `StringBuffer` is the old synchronised version.
            - Abstract class: state, constructors, single inheritance. Interface: no instance fields, many per class, `default`/`static`/`private` methods.
            - Checked exceptions (`IOException`) must be caught or declared; unchecked (`RuntimeException`, `Error`) need not be.
            - `HashMap`: not thread-safe, one null key allowed. `ConcurrentHashMap`: thread-safe, no nulls, atomic `merge`.
            - `main` is static so the JVM can call it without creating an object.
            - **Trap:** "a `final` list can't change." Only the reference is final; `list.add(x)` still works.
        """),
        deep=md(r"""
            Rapid-fire rounds (common at TCS, Infosys, Wipro, Accenture, and as a warm-up at product companies and banks) test whether you know the vocabulary cold. The winning pattern is: **one crisp sentence, one detail that proves you've used it**. Long answers waste the interviewer's list.

            ### JDK, JRE, JVM
            The **JVM** loads, verifies and runs bytecode, JIT-compiling hot methods. The **JRE** is the JVM plus the class library. The **JDK** adds the tools (`javac`, `jar`, `jshell`, `jcmd`, `jfr`). Detail to add: since Java 11 Oracle no longer ships a separate JRE, and `jlink` can build a trimmed runtime for one app.

            ### final, finally, finalize
            | word | what it is | one detail |
            |---|---|---|
            | `final` | modifier | final field must be assigned exactly once; final class (`String`) can't be extended |
            | `finally` | block | runs whether `try` returns, throws or finishes; skipped only by `System.exit`, `Runtime.halt` or a JVM crash |
            | `finalize()` | `Object` method | called by GC at an unknown time, maybe never; deprecated in 9, for removal in 18 (JEP 421); use try-with-resources or `Cleaner` |

            ```java
            final List<String> stations = new ArrayList<>();
            stations.add("NDLS");          // fine: the list is mutable
            // stations = new ArrayList<>(); // compile error: the reference is final
            ```

            ### == vs equals
            For primitives `==` compares values. For objects it compares **references**: are these the same object? `equals` is whatever the class defines; `Object.equals` is just `==`. `String`, `Integer`, `List` and records override it to compare content. Detail: if you override `equals`, override `hashCode` too, or hash-based collections break.

            ### String, StringBuilder, StringBuffer
            `String` is immutable, so it can be shared, cached in the string pool and used safely as a map key. Every "change" makes a new object, so `s += x` in a loop is O(n²). `StringBuilder` (Java 5) is a growable char buffer with no locking; use it for building text. `StringBuffer` (Java 1.0) has the same API with every method `synchronized`; it is almost never needed because builders are rarely shared across threads. Detail: since Java 9, `a + b + c` compiles to an `invokedynamic` call (JEP 280), so a single concatenation expression is already efficient.

            ### Abstract class vs interface
            | | abstract class | interface |
            |---|---|---|
            | state | instance fields | only `public static final` constants |
            | constructor | yes | no |
            | a class can have | one | many |
            | methods | any access | `abstract`, `default` (8), `static` (8), `private` (9) |

            Rule of thumb: an interface describes **what** something can do (`Comparable`, `Runnable`, `PaymentGateway`); an abstract class shares **code and state** among close relatives (`AbstractList`). Detail: with `default` methods, two interfaces can give the same method; the class must then override it and may pick one with `A.super.m()`.

            ### Checked vs unchecked
            Checked exceptions are subclasses of `Exception` that are not `RuntimeException`; the compiler forces `catch` or `throws` (`IOException`, `SQLException`, `InterruptedException`). Unchecked are `RuntimeException` (bugs: `NullPointerException`, `IllegalArgumentException`) and `Error` (`OutOfMemoryError`, don't catch). Detail: lambdas in streams can't throw checked exceptions through `Function`, which is why many modern libraries (Spring, Hibernate) wrap them in unchecked ones.

            ### HashMap vs ConcurrentHashMap
            `HashMap` is unsynchronised; concurrent `put`s can lose entries. It allows one `null` key and `null` values. `Hashtable` locks the whole table on every call (legacy). `ConcurrentHashMap` (Java 8+) fills empty bins with CAS and locks only the first node of a busy bin; reads take no lock; iterators are weakly consistent and never throw `ConcurrentModificationException`; `compute` and `merge` are atomic per key. It bans `null` because `get` returning `null` would be ambiguous under concurrency.

            ```java
            Map<String, Integer> hits = new ConcurrentHashMap<>();
            hits.merge("upi", 1, Integer::sum);   // atomic increment per key
            ```

            ### Why main is static
            When the program starts, no object exists yet and the JVM can't know which constructor to call. A `static` method belongs to the class, so the launcher calls `Main.main(args)` directly. Detail: Java 21 previewed instance `main` methods and unnamed classes (JEP 445); Java 25 made them standard (JEP 512), so `void main() { ... }` now works, but interviewers still expect the classic answer.

            ### Questions that come right after
            - "Can you overload `main`?" Yes, but the JVM only calls `main(String[])`.
            - "Can a `finally` block change the returned value?" A `return` inside `finally` replaces it (see the output-round topic).
            - "Is `String` thread-safe?" Yes, because it's immutable.
            - "Can an interface have a constructor?" No; it has no instance state to set up.

            Use it when: the first 10 minutes of any Java round. Practise saying each answer aloud in under 15 seconds.
        """),
        interview=[
            card("What is the difference between `final`, `finally` and `finalize`?",
                 "`final` is a modifier: a final variable can't be reassigned, a final method can't be overridden, a final class can't be extended. `finally` is a block that runs after try/catch however they end. `finalize` was an Object method the GC might call before reclaiming an object; it's deprecated for removal and replaced by try-with-resources and Cleaner.",
                 twists=["Name two ways a `finally` block can fail to run.",
                         "Does `final` on a `List` field make the list immutable?"], trap=True),
            card("`String`, `StringBuilder` or `StringBuffer`: which and when?",
                 "String for values (immutable, poolable, safe as keys). StringBuilder for building text in a loop, since it mutates one buffer. StringBuffer only if one builder is truly shared between threads, which is rare; its methods are synchronized.",
                 twists=["Why is `s += x` inside a loop of n iterations O(n²)?",
                         "Since Java 9, is `\"a\" + x + \"b\"` on one line still slow?"]),
            card("When would you choose an abstract class over an interface now that interfaces have default methods?",
                 "When subclasses need shared instance state, a constructor, or non-public members. Interfaces still can't hold instance fields, and a class can extend only one abstract class but implement many interfaces.",
                 twists=["Two interfaces both define `default void pay()`. What must the implementing class do?"]),
            card("Checked vs unchecked exceptions?",
                 "Checked exceptions (Exception minus RuntimeException) must be caught or declared, for recoverable conditions like I/O. Unchecked ones (RuntimeException and Error) signal bugs or fatal problems and need not be declared.",
                 twists=["Is `InterruptedException` checked? Why does that matter in thread code?",
                         "Why can't a lambda passed to `stream().map` throw `IOException`?"]),
            card("Why is `main` static?",
                 "The JVM must call it before any object exists and without knowing how to construct one, so it has to belong to the class. The launcher simply calls `Main.main(args)`.",
                 twists=["What happens if you drop `static` in Java 17? In Java 25?"], trap=True),
            card("HashMap vs ConcurrentHashMap?",
                 "HashMap is fast but unsafe under concurrent writes and allows a null key and null values. ConcurrentHashMap is thread-safe with per-bin locking and CAS, lock-free reads, weakly consistent iterators and atomic compute/merge, and rejects nulls.",
                 twists=["Is `map.get(k) == null ? map.put(k, 1) : ...` safe on a ConcurrentHashMap?"]),
        ],
        checks=[
            predict(r"""
                String a = "upi";
                String b = new String("upi");
                System.out.println((a == b) + " " + a.equals(b));
                """, ["false true", "true true", "true false", "false false"], 0,
                    "`new String` always creates a new object, so the references differ; the contents are equal."),
            scenario("An interviewer at a bank asks you to build a CSV line of 50,000 trade ids inside one method. A teammate suggests `StringBuffer` \"because it's safer\". What do you say?",
                     ["Use StringBuilder: the builder is local to one thread, so StringBuffer's locks buy nothing",
                      "Use StringBuffer: it is always faster because the JIT removes its locks",
                      "Use String with +=: since Java 9 it compiles to a builder per loop anyway",
                      "Use StringBuffer: StringBuilder corrupts text above 10,000 appends"], 0,
                     "A local builder is never shared, so synchronisation is pure overhead. `+=` in a loop still creates a new String each iteration; JEP 280 only optimises a single expression."),
            predict(r"""
                final List<String> stations = new ArrayList<>();
                stations.add("NDLS");
                stations.add("BCT");
                System.out.println(stations);
                """, ["[NDLS, BCT]", "Error: CompileError", "Error: UnsupportedOperationException", "[]"], 0,
                    "`final` only stops reassigning the variable. The list object itself is still mutable."),
            predict(r"""
                public class Main {
                    static int pay() {
                        try {
                            System.out.println("try");
                            return 1;
                        } finally {
                            System.out.println("finally");
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(pay());
                    }
                }
                """, ["try\nfinally\n1", "try\n1\nfinally", "try\n1", "finally\ntry\n1"], 0,
                    "The return value is computed, then `finally` runs, then the method actually returns and main prints it."),
            predict(r"""
                try {
                    System.out.println("A");
                    System.exit(0);
                } finally {
                    System.out.println("B");
                }
                """, ["A", "A\nB", "B", "Error: CompileError"], 0,
                    "`System.exit` stops the JVM immediately; the `finally` block never gets a chance to run."),
            predict(r"""
                Map<String, Integer> m = new HashMap<>();
                m.put(null, 7);
                System.out.println(m.get(null));
                Map<String, Integer> c = new java.util.concurrent.ConcurrentHashMap<>();
                c.put(null, 7);
                """, ["7\nError: NullPointerException", "7", "Error: NullPointerException", "null\nError: NullPointerException"], 0,
                    "HashMap allows one null key; ConcurrentHashMap rejects null keys and values with a NullPointerException."),
            concept("Which of these is a checked exception?",
                    ["IOException", "NullPointerException", "ArrayIndexOutOfBoundsException", "OutOfMemoryError"], 0,
                    "IOException extends Exception but not RuntimeException, so the compiler forces you to handle or declare it."),
            concept("What can an interface NOT have in Java 21?",
                    ["Instance fields", "default methods", "static methods", "private methods"], 0,
                    "Interfaces may only declare public static final constants; default and static came in 8, private in 9."),
            concept("Why was `finalize()` deprecated for removal?",
                    ["It may run late or never, slows GC, and can resurrect objects", "It was replaced by `final`",
                     "It runs on every assignment", "It only worked on Windows"], 0,
                    "Finalization is unpredictable and costly. try-with-resources and `java.lang.ref.Cleaner` replace it."),
            review("An AI wrote this to count page hits from many request threads. What's wrong?", r"""
                static Map<String, Integer> hits = new HashMap<>();

                static void record(String page) {
                    hits.put(page, hits.getOrDefault(page, 0) + 1);
                }
                """, ["Line 1/4: HashMap plus read-then-write is a race; use ConcurrentHashMap.merge", "Line 4: getOrDefault can't take 0",
                      "Line 1: static maps are not allowed", "Nothing is wrong"], 0,
                   "Two threads can read the same count and both write count + 1, losing hits, and HashMap itself is unsafe for concurrent writes. `hits.merge(page, 1, Integer::sum)` on a ConcurrentHashMap is atomic."),
            fill("Fill the blank so the program prints `UPI paid 250`.", r"""
                public class Main {
                    interface Payable { String pay(int amt); }
                    static class Upi ____ Payable {
                        public String pay(int amt) { return "UPI paid " + amt; }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Upi().pay(250));
                    }
                }
                """, ["implements", "extends", "inherits", "uses"], 0,
                 "A class `implements` an interface; `extends` is for a superclass (or an interface extending another interface).",
                 expect="UPI paid 250"),
            order("Order the lines to build `NDLS-BCT-HWH` with one builder and print it.", [
                "StringBuilder sb = new StringBuilder();",
                "for (String s : List.of(\"NDLS\", \"BCT\", \"HWH\")) {",
                "    if (sb.length() > 0) sb.append('-');",
                "    sb.append(s);",
                "}",
                "System.out.println(sb);",
            ], "One mutable builder collects every piece; the separator is added only between items.", expect="NDLS-BCT-HWH"),
        ],
        hook=hook(
            "A rapid-fire round is like a cricket net session with a bowling machine: the balls come fast, and you win by playing each one cleanly with a short, correct stroke, not by trying to hit every ball for six.",
            "One crisp line, one detail that proves you've used it, then stop.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/index.html",
    ),
    topic(
        "java-iv-output", "Tricky \"what does this print\" rounds", "interview", 3, 5, 30,
        covers=[
            "Static and instance initialisation order (parent before child, static once)",
            "Overridden method called from a constructor sees default field values",
            "String pool, compile-time constants and ==, intern()",
            "Integer caching (-128 to 127) and unboxing in ==",
            "Overloading with null, widening vs boxing vs varargs",
            "finally overriding return and swallowing exceptions",
            "char arithmetic, compound assignment casts, ternary numeric promotion",
            "How to work through an output question out loud",
        ],
        brief=md("""
            - Creation order: parent static → child static (once per class) → parent fields and `{}` blocks → parent constructor → child fields and blocks → child constructor.
            - A parent constructor that calls an overridden method sees the child's fields at `0`/`null`.
            - `"ab" == "a" + "b"` is `true` (compile-time constant). With a non-final variable in the mix, it's a new object: `false`.
            - `Integer` caches -128 to 127: two boxed `127`s are `==`, two boxed `128`s are not. Comparing with an `int` unboxes.
            - Overload choice: exact/widening first, then boxing, then varargs. `null` picks the most specific type, or fails to compile if two unrelated types fit.
            - `return` in `finally` replaces the try's return and swallows its exception.
            - `'a' + 'b'` is the int `195`; `c += 1` on a `char` compiles, `c = c + 1` does not.
            - **Trap:** `true ? Integer.valueOf(1) : Double.valueOf(2)` prints `1.0`: the ternary promotes both sides to `double`.
        """),
        deep=md(r"""
            Service companies use these as written MCQs; product companies and banks slip one into a live round to see whether you reason from rules or guess. Say the rule out loud, then apply it line by line.

            ### Initialisation order
            Class initialisation happens once, the first time the class is used: static fields and `static {}` blocks run top to bottom, parent class first. Every `new` then runs: the parent's constructor chain first (its field initialisers and instance blocks in textual order, then its constructor body), then the child's.

            ```java
            static class Base {
                static { System.out.println("Base static"); }
                { System.out.println("Base init"); }
                Base() { System.out.println("Base ctor"); }
            }
            static class Kid extends Base {
                static { System.out.println("Kid static"); }
                { System.out.println("Kid init"); }
                Kid() { System.out.println("Kid ctor"); }
            }
            // new Kid(); new Kid();
            // Base static, Kid static, Base init, Base ctor, Kid init, Kid ctor,
            // Base init, Base ctor, Kid init, Kid ctor
            ```

            The famous follow-up: if `Base()` calls an overridden `show()`, it runs `Kid.show()` before `Kid`'s field initialisers, so it prints `null 0`. That is why constructors should not call overridable methods (Effective Java says the same).

            ### String pool and ==
            String literals are interned in a pool. The compiler folds **constant expressions**: `"IRC" + "TC"` becomes `"IRCTC"` at compile time, so it is the pooled object. A local `final String p = "IRC"` is a constant variable, so `p + "TC"` folds too. A plain variable is not, so `part + "TC"` builds a new object at run time: `==` is `false`, `equals` is `true`, and `.intern()` returns the pooled copy.

            ### Integer caching
            Autoboxing calls `Integer.valueOf`, which returns cached objects for -128 to 127. Outside that range each box is a new object.

            ```java
            Integer a = 127, b = 127, c = 128, d = 128;
            System.out.println(a == b);   // true  (same cached object)
            System.out.println(c == d);   // false (two objects)
            System.out.println(c == 128); // true  (c is unboxed to int)
            ```

            `Short`, `Byte`, `Character` (0-127) and `Long` cache too; `Float` and `Double` never do. The upper bound for `Integer` can be raised with `-XX:AutoBoxCacheMax`, which is exactly why code must never rely on `==` for boxes.

            ### Overload resolution
            The compiler picks an overload in three phases, stopping at the first phase that finds a match:
            1. Exact match or **widening** (`int` → `long` → `double`), no boxing.
            2. **Boxing/unboxing** allowed.
            3. **Varargs** allowed.

            So `pay(5)` with `pay(long)`, `pay(Integer)` and `pay(int...)` picks `long`. Within a phase, the **most specific** method wins: `book(null)` with `book(Object)` and `book(String)` picks `String`, because `String` is a subtype of `Object`. With `book(String)` and `book(Integer)`, neither is more specific: compile error, "reference to book is ambiguous".

            ### finally and return
            The try's return value is computed and saved, then `finally` runs. Assigning to the variable in `finally` does not change a saved primitive (it does change the inside of a returned object). A `return` in `finally` throws the saved value away, and if the try threw, the exception vanishes too. That's a silent bug, so javac's `-Xlint:finally` warns about it.

            ### char arithmetic and promotion
            Arithmetic on `byte`, `short` and `char` promotes to `int`. So `'a' + 'b'` is `195`, while `"" + 'a' + 'b'` is `"ab"` because evaluation goes left to right and the first `+` is string concatenation. `char c = 'a'; c = c + 1;` fails to compile (int into char), but `c += 1` and `c++` compile because compound assignment includes a cast. The ternary operator applies the same promotion: if one side is `Integer` and the other `Double`, both unbox and widen to `double`. And if a boxed side is `null` while the other is a primitive, unboxing throws `NullPointerException`.

            ### A method for the room
            1. Name what runs first (class init, constructor chain, try then finally).
            2. For each `==`, ask: primitives or references? constant or runtime?
            3. For each call, list candidate overloads and the phase that matches.
            4. Track types through `+`: int, String, or char?

            Use it when: any MCQ or "what's the output" question; the same rules explain real bugs, like `Long` ids that compare equal in testing and unequal in production.
        """),
        interview=[
            card("In what order do static blocks, instance blocks and constructors run when you create a subclass object?",
                 "Static initialisers run once per class, parent first, when the class is first used. Then for each object: the parent's instance initialisers and constructor body, then the child's instance initialisers and constructor body.",
                 twists=["A parent constructor calls an overridden method that prints a child field initialised to 120. What prints, and why?",
                         "If you create the object twice, how many times do the static blocks run?"]),
            card("Why does `Integer a = 128, b = 128; a == b` print false while 127 prints true?",
                 "Autoboxing uses `Integer.valueOf`, which caches -128 to 127. 127 gives the same cached object; 128 gives two separate objects, and `==` compares references. Use `equals` or compare `int`s.",
                 twists=["Would `a == 128` be true? Why?",
                         "Can a JVM flag change the answer for 128? What does that tell you about relying on it?"], trap=True),
            card("`book(null)` with overloads `book(Object)` and `book(String)`: which runs? What if the second is `book(Integer)` instead, and a third `book(String)` is added?",
                 "`book(String)`, since it is more specific than `Object`. With both `String` and `Integer` overloads, neither is more specific, so the call is a compile error (ambiguous) until you cast: `book((String) null)`.",
                 twists=["`pay(5)` with `pay(long)` and `pay(Integer)`: which wins and why?"], trap=True),
            card("Can a `finally` block change what a method returns?",
                 "Yes, with its own `return`, which replaces the try's value and even swallows an exception thrown in try. Assigning to the returned local variable in finally does not change an already computed primitive return value.",
                 twists=["`try { throw new RuntimeException(); } finally { return 1; }`: what does the caller see?"], trap=True),
            card("What does `System.out.println('a' + 'b')` print, and why is `\"\" + 'a' + 'b'` different?",
                 "`195`: both chars promote to int (97 + 98). With `\"\"` first, the left-to-right `+` becomes string concatenation, giving `ab`.",
                 twists=["Why does `c += 1` compile for a `char` but `c = c + 1` doesn't?"]),
        ],
        checks=[
            predict(r"""
                public class Main {
                    static class Base {
                        static { System.out.println("Base static"); }
                        { System.out.println("Base init"); }
                        Base() { System.out.println("Base ctor"); }
                    }
                    static class Kid extends Base {
                        static { System.out.println("Kid static"); }
                        { System.out.println("Kid init"); }
                        Kid() { System.out.println("Kid ctor"); }
                    }
                    public static void main(String[] args) {
                        new Kid();
                    }
                }
                """, [
                    "Base static\nKid static\nBase init\nBase ctor\nKid init\nKid ctor",
                    "Base static\nBase init\nBase ctor\nKid static\nKid init\nKid ctor",
                    "Kid static\nBase static\nBase init\nBase ctor\nKid init\nKid ctor",
                    "Base static\nKid static\nKid init\nBase init\nBase ctor\nKid ctor",
                ], 0,
                    "Both classes are initialised (parent first) before the object is built; then the parent part of the object is built before the child part."),
            predict(r"""
                public class Main {
                    static class Base {
                        Base() { show(); }
                        void show() { System.out.println("base"); }
                    }
                    static class Ticket extends Base {
                        int fare = 120;
                        String quota = "Tatkal";
                        void show() { System.out.println(quota + " " + fare); }
                    }
                    public static void main(String[] args) {
                        new Ticket().show();
                    }
                }
                """, ["null 0\nTatkal 120", "Tatkal 120\nTatkal 120", "base\nTatkal 120", "Error: NullPointerException"], 0,
                    "The parent constructor calls the overridden `show()` before `Ticket`'s field initialisers run, so it sees the defaults `null` and `0`."),
            predict(r"""
                String a = "IRCTC";
                String b = "IRC" + "TC";
                String part = "IRC";
                String c = part + "TC";
                final String fixed = "IRC";
                String d = fixed + "TC";
                System.out.println((a == b) + " " + (a == c) + " " + (a == d) + " " + (a == c.intern()));
                """, ["true false true true", "true false false true", "true true true true", "false false false true"], 0,
                    "Literals and constant expressions (including a final local set to a literal) fold at compile time into the pooled object; `part + \"TC\"` builds a new one at run time, and `intern()` returns the pooled copy."),
            concept("Which statement about `Integer` caching is true?",
                    ["The cache covers at least -128 to 127, and the upper bound can be raised with a JVM flag",
                     "All Integer values are cached, so `==` always works",
                     "Only `new Integer(x)` uses the cache",
                     "Double values from -128 to 127 are cached too"], 0,
                    "`Integer.valueOf` (used by autoboxing) must cache -128..127; `-XX:AutoBoxCacheMax` can raise the top. `Float`/`Double` have no cache, and `new Integer` (deprecated) always makes a new object."),
            predict(r"""
                public class Main {
                    static void book(String s) { System.out.println("String"); }
                    static void book(Integer i) { System.out.println("Integer"); }
                    public static void main(String[] args) {
                        book(null);
                    }
                }
                """, ["Error: CompileError", "String", "Integer", "Error: NullPointerException"], 0,
                    "`null` fits both and neither type is a subtype of the other, so javac reports an ambiguous call. Cast to pick one."),
            predict(r"""
                public class Main {
                    static void pay(long x) { System.out.println("long"); }
                    static void pay(Integer x) { System.out.println("Integer"); }
                    static void pay(int... x) { System.out.println("varargs"); }
                    public static void main(String[] args) {
                        pay(5);
                    }
                }
                """, ["long", "Integer", "varargs", "Error: CompileError"], 0,
                    "Phase 1 allows widening but not boxing, and it already finds `pay(long)`, so boxing and varargs are never considered."),
            predict(r"""
                public class Main {
                    static int x = 1;
                    static int fare() {
                        try {
                            return x;
                        } finally {
                            x = 99;
                        }
                    }
                    static int refund() {
                        try {
                            throw new IllegalStateException("gateway down");
                        } finally {
                            return 50;
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(fare() + " " + x);
                        System.out.println(refund());
                    }
                }
                """, ["1 99\n50", "99 99\n50", "1 99\nError: IllegalStateException", "1 1\n50"], 0,
                    "The try's return value (1) is saved before `finally` changes `x`. In `refund`, the `return` in finally discards the exception entirely."),
            order("Put the steps of `new Kid()` in order (Kid extends Base, neither class used before).", [
                "Base's static fields and static blocks run",
                "Kid's static fields and static blocks run",
                "Base's field initialisers and instance blocks run",
                "Base's constructor body runs",
                "Kid's field initialisers and instance blocks run",
                "Kid's constructor body runs",
            ], "Classes initialise parent first, once. Each object is then built parent part first; field initialisers run just before their own class's constructor body."),
            predict(r"""
                Object o = true ? Integer.valueOf(1) : Double.valueOf(2.0);
                System.out.println(o);
                """, ["1.0", "1", "2.0", "Error: ClassCastException"], 0,
                    "When the two branches are numeric boxes of different types, the ternary unboxes and promotes both to `double`, so the result is 1.0 boxed as a Double."),
            fill("Fill the blank so the program prints `b`.", r"""
                char c = 'a';
                ____;
                System.out.println(c);
                """, ["c += 1", "c = c + 1", "c = c++", "c = (int) c + 1"], 0,
                 "Compound assignment includes an implicit cast back to `char`. `c = c + 1` assigns an int to a char (compile error), and `c = c++` stores the old value back.",
                 expect="b"),
            review("An AI wrote this check in a UPI service. Tests with user ids 1-50 pass. What's wrong?", r"""
                static boolean sameUser(Integer payerId, Integer payeeId) {
                    return payerId == payeeId;
                }
                """, ["Line 2: `==` compares Integer references; ids above 127 compare false even when equal", "Line 1: Integer parameters can't be compared at all",
                      "Line 2: should use `>=`", "Nothing is wrong"], 0,
                   "Small ids hit the Integer cache, so tests pass. Real ids are larger boxes, so `==` is false. Use `payerId.equals(payeeId)` or `Objects.equals`, or take `int`/`long`."),
            scenario("Production throws NullPointerException on `int limit = vip ? cfg.get(\"vipLimit\") : 100;` where `cfg` is a non-null `Map<String, Integer>`. No method is called on a null. What's going on?",
                     ["`cfg.get` returned null and the ternary unboxed it to int", "`vip` is null", "Map.get always throws on a missing key",
                      "The JIT reordered the ternary"], 0,
                     "One branch is `int`, so the ternary's type is `int` and the `Integer` from `get` is unboxed. A missing key gives null, and unboxing null throws NPE. Use `getOrDefault` or check for null."),
        ],
        hook=hook(
            "An output question is a train timetable: trains (class init, constructors, try then finally) leave in a fixed order printed in the rules, not in the order you'd guess from where they're written on the page.",
            "Name the rule, then walk the code line by line. Never guess.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-12.html#jls-12.5",
    ),
    topic(
        "java-iv-coding", "Coding rounds in Java: fast idioms", "interview", 3, 5, 30,
        covers=[
            "Fast input with BufferedReader + StringTokenizer, and StreamTokenizer (and its double precision limit)",
            "Collections you reach for: HashMap, ArrayDeque, PriorityQueue (not Stack, LinkedList or Vector)",
            "Sorting arrays of objects and int[][] with comparators (no subtraction)",
            "Arrays.sort(int[]) vs sorting objects: algorithm, stability, worst case",
            "Avoiding boxing in hot loops: int[], long sums",
            "Fast output with StringBuilder or PrintWriter (and flushing)",
            "Common compile and runtime traps under time pressure",
        ],
        brief=md("""
            - Input: `BufferedReader` + `StringTokenizer`. `Scanner` is fine for tiny input but slow for 10^5+ tokens.
            - `StreamTokenizer` is fastest for numbers but stores them as `double`: values above 2^53 lose digits.
            - Reach for `HashMap`, `ArrayDeque` (stack and queue) and `PriorityQueue` (min-heap; `Collections.reverseOrder()` for max).
            - Sort `int[][]` with `Arrays.sort(a, (x, y) -> Integer.compare(x[0], y[0]))`; never `x[0] - y[0]`.
            - Use `int[]`/`long[]` and primitive loops in hot paths; `List<Integer>` boxes every value.
            - Collect output in a `StringBuilder` or a `PrintWriter`, print once, and flush.
            - `list.remove(1)` on a `List<Integer>` removes index 1, not the value 1.
            - **Trap:** sums and products of ints overflow silently. Use `long` the moment values can pass about 2.1 × 10^9.
        """),
        deep=md(r"""
            In an online assessment (HackerRank, HackerEarth, Codeforces, the coding round at Amazon or a quant firm) Java is fast enough, but only if you skip the slow defaults. Keep a small template in your head.

            ### Input
            `Scanner` parses with regular expressions, so a million tokens can take seconds. Read lines with `BufferedReader` and split them with `StringTokenizer`:

            ```java
            BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
            int n = Integer.parseInt(br.readLine().trim());
            StringTokenizer st = new StringTokenizer(br.readLine());
            long sum = 0;
            for (int i = 0; i < n; i++) sum += Long.parseLong(st.nextToken());
            ```

            `StreamTokenizer` is faster still for pure numbers (`in.nextToken(); int x = (int) in.nval;`), but `nval` is a `double`. It silently rounds anything above 2^53 (about 9 × 10^15), and it treats tokens that start with a letter as words in `sval`. Use it only when every value fits comfortably.

            ### Collections
            | need | use | avoid |
            |---|---|---|
            | stack | `ArrayDeque.push/pop/peek` | `Stack` (synchronised, extends `Vector`) |
            | queue / BFS | `ArrayDeque.offer/poll` | `LinkedList` (a node object per element) |
            | min-heap | `new PriorityQueue<>()` | sorting the list every step |
            | max-heap | `new PriorityQueue<>(Collections.reverseOrder())` | negating values that may be `Integer.MIN_VALUE` |
            | counts | `HashMap.merge(k, 1, Integer::sum)` | `containsKey` + `get` + `put` |
            | sorted keys, floor/ceiling | `TreeMap`, `TreeSet` | sorting repeatedly |

            `ArrayDeque` rejects `null`. Printing a `PriorityQueue` shows its heap array, not sorted order; only repeated `poll()` gives sorted output.

            ### Sorting
            `Arrays.sort(int[])` uses dual-pivot quicksort: fast, not stable (irrelevant for primitives). Since JDK 14 it falls back to heap sort on deep recursion, so its worst case is O(n log n); older judges could be pushed to O(n²) by crafted tests, which is why some contest templates still shuffle first. `Arrays.sort(Object[])` and `List.sort` use TimSort: stable, O(n log n).

            ```java
            int[][] trains = {{1030, 12951}, {915, 12002}, {1030, 12301}};
            Arrays.sort(trains, (x, y) -> x[0] != y[0] ? Integer.compare(x[0], y[0])
                                                       : Integer.compare(x[1], y[1]));
            // [[915, 12002], [1030, 12301], [1030, 12951]]
            ```

            `Comparator.comparingInt((int[] r) -> r[0]).thenComparingInt(r -> r[1])` reads well too. Never write `x[0] - y[0]`: with large or negative values the subtraction overflows and the order is wrong.

            ### Boxing
            `List<Integer>`, `Map<Integer,Integer>` and streams of `Integer` allocate an object per value outside the cache and chase pointers. In a loop of 10^7 that can be the difference between AC and TLE. Use `int[]`, `long[]`, `boolean[]` and index loops; convert to collections only where you need their behaviour.

            ### Output
            Each `System.out.println` goes through a synchronised `PrintStream`. Build the answer and print once:

            ```java
            StringBuilder out = new StringBuilder();
            for (int q = 0; q < queries; q++) out.append(answer(q)).append('\n');
            System.out.print(out);
            ```

            Or wrap: `PrintWriter pw = new PrintWriter(new BufferedWriter(new OutputStreamWriter(System.out)));` and call `pw.flush()` (or `close()`) at the end. Forgetting the flush prints nothing at all.

            ### Traps under pressure
            - The judge usually wants `public class Main`; a different public class name won't compile.
            - `int` overflow in `a * b`, sums and `mid = (lo + hi) / 2`. Cast first: `(long) a * b`.
            - `list.remove(i)` with an `int` removes by index; use `list.remove(Integer.valueOf(x))` for the value.
            - `Integer == Integer` above 127 (see the output-round topic).
            - Deep recursion (10^5 levels) throws `StackOverflowError`; go iterative or run in a `Thread` created with a bigger stack size.
            - `char` vs `String`: `s.charAt(i) == "a"` doesn't compile; write `'a'`.
            - Modifying a collection while iterating it throws `ConcurrentModificationException`.

            Use it when: every timed coding round in Java. Type the template from memory once a day for a week.
        """),
        interview=[
            card("Why is `Scanner` slow, and what do you use instead?",
                 "Scanner tokenises with regular expressions and does a lot of checking per token. For large input use BufferedReader with StringTokenizer, or StreamTokenizer for purely numeric input, and print through a StringBuilder or PrintWriter.",
                 twists=["`StreamTokenizer` reads 9007199254740993. What comes out, and why?"]),
            card("Which class do you use for a stack in Java, and why not `Stack`?",
                 "ArrayDeque, with push/pop/peek. Stack extends Vector, so every call is synchronised, and it exposes index-based Vector methods that break the stack abstraction. The Stack javadoc itself recommends Deque.",
                 twists=["Can you push `null` onto an ArrayDeque?",
                         "Why is ArrayDeque usually faster than LinkedList as a queue?"]),
            card("How do you sort an `int[][]` by the first column, then by the second?",
                 "`Arrays.sort(a, (x, y) -> x[0] != y[0] ? Integer.compare(x[0], y[0]) : Integer.compare(x[1], y[1]))`, or `Comparator.comparingInt` with `thenComparingInt`. Use Integer.compare, not subtraction, to avoid overflow.",
                 twists=["What goes wrong with `(x, y) -> x[0] - y[0]` when a value is `Integer.MIN_VALUE`?",
                         "Is the object sort stable? Is the `int[]` sort?"], trap=True),
            card("What is the worst case of `Arrays.sort(int[])`?",
                 "In Java 14 and later, O(n log n): the dual-pivot quicksort switches to heap sort when recursion gets too deep. Before that, crafted inputs could force O(n²), which is why older contest templates shuffle or sort `long`s as objects.",
                 twists=["Why does `Arrays.sort(Integer[])` never hit a quadratic case?"]),
            card("`List<Integer> l = new ArrayList<>(List.of(10, 20, 1)); l.remove(1);` What is `l` now?",
                 "`[10, 1]`. `remove(int)` is an exact match and wins over `remove(Object)`, so it removes index 1. To remove the value, call `l.remove(Integer.valueOf(1))`.",
                 trap=True),
        ],
        checks=[
            predict(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new StringReader("3\n40 25 60\n"));
                        int n = Integer.parseInt(br.readLine().trim());
                        StringTokenizer st = new StringTokenizer(br.readLine());
                        long sum = 0;
                        for (int i = 0; i < n; i++) sum += Long.parseLong(st.nextToken());
                        System.out.println(sum);
                    }
                }
                """, ["125", "3", "402560", "Error: NumberFormatException"], 0,
                    "The first line gives n = 3; StringTokenizer splits the second line on spaces and the three values add to 125."),
            predict(r"""
                import java.io.*;

                public class Main {
                    public static void main(String[] args) throws IOException {
                        StreamTokenizer in = new StreamTokenizer(new StringReader("9007199254740993"));
                        in.nextToken();
                        System.out.println((long) in.nval);
                    }
                }
                """, ["9007199254740992", "9007199254740993", "Error: NumberFormatException", "-1"], 0,
                    "`nval` is a double, which has 53 bits of mantissa. 2^53 + 1 can't be represented, so it rounds to 2^53."),
            predict(r"""
                PriorityQueue<Integer> pq = new PriorityQueue<>();
                for (int x : new int[]{5, 1, 8, 3}) pq.add(x);
                System.out.println(pq);
                StringBuilder sb = new StringBuilder();
                while (!pq.isEmpty()) sb.append(pq.poll()).append(' ');
                System.out.println(sb.toString().trim());
                """, ["[1, 3, 8, 5]\n1 3 5 8", "[1, 3, 5, 8]\n1 3 5 8", "[5, 1, 8, 3]\n1 3 5 8", "[1, 3, 8, 5]\n8 5 3 1"], 0,
                    "`toString` walks the heap array, which is only partly ordered. Polling repeatedly removes the minimum, giving sorted order."),
            predict(r"""
                List<Integer> seats = new ArrayList<>(List.of(3, 8, 1));
                seats.remove(1);
                System.out.println(seats);
                seats.remove(Integer.valueOf(3));
                System.out.println(seats);
                """, ["[3, 1]\n[1]", "[3, 8]\n[8]", "[3, 1]\n[3, 1]", "[8, 1]\n[8, 1]"], 0,
                    "`remove(1)` matches `remove(int index)` exactly, so the element at index 1 (the 8) goes. `remove(Integer.valueOf(3))` removes by value."),
            predict(r"""
                int[][] a = {{Integer.MIN_VALUE, 0}, {5, 1}};
                Arrays.sort(a, (x, y) -> x[0] - y[0]);
                System.out.println(a[0][0]);
                """, ["5", "-2147483648", "Error: IllegalArgumentException", "0"], 0,
                    "`MIN_VALUE - 5` overflows to a large positive number, so the comparator claims MIN_VALUE is bigger and 5 sorts first. `Integer.compare` gets it right."),
            predict(r"""
                System.out.println("start");
                java.io.PrintWriter out = new java.io.PrintWriter(System.out);
                out.println("ans 42");
                """, ["start", "start\nans 42", "ans 42\nstart", "Error: IOException"], 0,
                    "`new PrintWriter(OutputStream)` buffers and does not auto-flush. The program ends without `flush()` or `close()`, so `ans 42` never reaches stdout."),
            concept("Why is `ArrayDeque` preferred over `LinkedList` for a BFS queue?",
                    ["It stores elements in a resizable array: no node object per element and better cache locality",
                     "It is thread-safe", "It allows null elements", "LinkedList has no poll method"], 0,
                    "LinkedList allocates a node with two links per element. ArrayDeque is a circular array, faster and lighter; it rejects nulls and is not synchronised."),
            fill("Fill the blank so the trains sort by departure time (column 0) and the program prints `915 1030 1145`.", r"""
                int[][] trains = {{1145, 12002}, {915, 12951}, {1030, 12301}};
                Arrays.sort(trains, ____);
                StringBuilder sb = new StringBuilder();
                for (int[] t : trains) sb.append(t[0]).append(' ');
                System.out.println(sb.toString().trim());
                """, ["(x, y) -> Integer.compare(x[0], y[0])", "(x, y) -> Integer.compare(y[0], x[0])",
                      "(x, y) -> x[0] > y[0]", "Comparator.comparingInt(x -> x[1])"], 0,
                 "Integer.compare on column 0 gives ascending departure. Reversing the arguments sorts descending, a boolean lambda doesn't compile, and column 1 sorts by train number.",
                 expect="915 1030 1145"),
            order("Order the lines to answer 3 queries (square each number) with a single print.", [
                "int[] qs = {1, 2, 3};",
                "StringBuilder out = new StringBuilder(qs.length * 8);",
                "for (int q : qs) {",
                "    out.append((long) q * q).append('\\n');",
                "}",
                "System.out.print(out);",
            ], "Collect every answer in one builder, then print once. Casting to long before multiplying avoids overflow for large q.",
                  expect="1\n4\n9"),
            review("An AI wrote this for a contest with up to 2 × 10^5 queries. It gets Time Limit Exceeded. What's the main problem?", r"""
                Scanner sc = new Scanner(System.in);
                int q = sc.nextInt();
                List<Long> prefix = new ArrayList<>();
                prefix.add(0L);
                for (int i = 0; i < q; i++) {
                    long x = sc.nextLong();
                    prefix.add(prefix.get(prefix.size() - 1) + x);
                    System.out.println(prefix.get(prefix.size() - 1));
                }
                """, ["Scanner input and a println per query (plus boxed Longs); use BufferedReader, long[] and one StringBuilder",
                      "Line 7: the prefix sum is wrong", "Line 3: ArrayList can't hold 2 × 10^5 items", "Nothing is wrong"], 0,
                   "The algorithm is O(q) and correct, but per-token regex parsing and 2 × 10^5 synchronised prints dominate the time, and every prefix value is boxed. Fast I/O and a `long[]` fix it."),
            scenario("Your DFS on a tree of 10^5 nodes passes small tests but crashes with StackOverflowError on a long chain. What's the quickest reliable fix in a timed round?",
                     ["Rewrite the DFS iteratively with an ArrayDeque, or run solve() in a new Thread with a larger stack size",
                      "Catch StackOverflowError and continue", "Mark the method static", "Switch HashMap to TreeMap"], 0,
                     "Each recursive call uses a stack frame, and the default thread stack is too small for 10^5 levels. An explicit stack, or `new Thread(null, task, \"main\", 1 << 26)`, removes the limit."),
            scenario("A max-heap is written as `new PriorityQueue<Integer>((a, b) -> b - a)`. Values include `-2_000_000_000` and `2_000_000_000`. What do you tell the candidate?",
                     ["`b - a` can overflow; use `Collections.reverseOrder()` or `(a, b) -> Integer.compare(b, a)`",
                      "PriorityQueue cannot take a comparator", "It is fine for any int values", "Use `a - b` instead"], 0,
                     "2e9 - (-2e9) is 4e9, which overflows int and flips the sign, so the heap order breaks. Compare, don't subtract."),
        ],
        hook=hook(
            "Java in a coding round is a fast car with the handbrake on: Scanner, println in a loop and boxed lists. Release those three and it keeps up with C++ on almost every problem.",
            "BufferedReader in, primitives inside, one StringBuilder out.",
        ),
        docs=API + "java/util/ArrayDeque.html",
    ),
    topic(
        "java-iv-fintech", "What banks, fintech and trading firms ask in Java", "mastery", 2, 6, 40,
        covers=[
            "Low-latency Java: allocation-free hot paths, object pooling, preallocated ring buffers, JIT warm-up",
            "Off-heap memory: direct ByteBuffers, the FFM API (final in Java 22), Chronicle-style memory-mapped stores",
            "Primitive collections (fastutil, Eclipse Collections, Agrona) instead of boxed maps",
            "BigDecimal for money: String constructor, scale, RoundingMode.HALF_EVEN, compareTo vs equals; or long paise",
            "Concurrency depth: volatile and happens-before, CAS, AtomicLong vs LongAdder, single-writer, false sharing",
            "JVM tuning questions: heap sizing, GC choice (G1, ZGC, Epsilon), GC logs, JFR, safepoints",
            "Who asks what: banks vs payment companies vs trading firms",
        ],
        brief=md("""
            - Banks (Goldman, JPMorgan, Morgan Stanley, Barclays) and payment firms test money correctness and concurrency; Java trading shops add latency and the JVM.
            - Money: `new BigDecimal("0.10")`, never `new BigDecimal(0.1)`. Round with `RoundingMode.HALF_EVEN` at defined points, or store `long` paise.
            - `BigDecimal.equals` compares scale: `2.0` and `2.00` are not equal; `compareTo` says they are.
            - Low latency means no allocation in the hot path: reuse objects, pool, preallocate ring buffers (the LMAX Disruptor idea), warm up the JIT.
            - Off-heap (`ByteBuffer.allocateDirect`, the FFM API, memory-mapped files) keeps big data out of the GC's way.
            - Primitive maps (fastutil, Eclipse Collections, Agrona) avoid boxing every key.
            - Know `volatile`, CAS, `LongAdder`, false sharing, and GC choices (G1 default, ZGC for low pauses).
            - **Trap:** `divide` without a scale or `MathContext` throws `ArithmeticException` on 1/3.
        """),
        deep=md(r"""
            ### Who asks what
            | firm type | typical focus |
            |---|---|
            | investment banks | collections internals, concurrency, BigDecimal, design of a trade or order service |
            | payment / UPI / card companies | idempotency, money rounding, concurrency on balances, Spring internals |
            | Java trading firms and exchanges | latency, GC, allocation, lock-free queues, JIT, memory layout |

            Many HFT firms write their fastest code in C++, but Java is common in exchanges, market data, risk and order routing (LMAX built its exchange on Java).

            ### Money with BigDecimal
            A `double` cannot hold 0.1 exactly. `new BigDecimal(0.1)` copies that binary error: `0.1000000000000000055511151231257827021181583404541015625`. Use the `String` constructor or `BigDecimal.valueOf(double)`, which goes through `Double.toString` and gives `0.1`.

            ```java
            var line = new BigDecimal("199.99").multiply(BigDecimal.valueOf(3)); // 599.97
            var total = line.multiply(new BigDecimal("1.18"));                     // 707.9646
            total.setScale(2, RoundingMode.HALF_EVEN);                             // 707.96
            new BigDecimal("100").divide(new BigDecimal("3"));                      // ArithmeticException
            new BigDecimal("100").divide(new BigDecimal("3"), 2, RoundingMode.HALF_EVEN); // 33.33
            ```

            Points interviewers probe:
            - **Scale** is part of the value for `equals` and `hashCode`: `2.0` vs `2.00` are different keys in a `HashMap`, but one key in a `TreeMap` (which uses `compareTo`). Normalise with `setScale` or `stripTrailingZeros`.
            - **HALF_EVEN** (banker's rounding) avoids an upward bias over millions of transactions; regulators or the product spec may require a specific mode, so ask.
            - Splitting ₹100 three ways: compute 33.33 each, then give the leftover paisa to one party so the parts add up.
            - Many payment systems store amounts as `long` minor units (paise, cents) for speed and exactness, converting only at the edges.

            ### Low-latency Java
            GC pauses come from allocation. The playbook:
            - **Allocation-free hot path**: reuse mutable message objects, avoid boxing, iterators, lambdas capturing state, string building and logging on the critical path.
            - **Object pools** for expensive or frequent objects (order messages), with care: a pooled object returned twice or used after release is a nasty bug.
            - **Preallocated ring buffers**: the LMAX Disruptor fills an array of event objects at start-up; producers claim a sequence number and overwrite fields in place, consumers follow sequences. No allocation, no locks on the common path.
            - **JIT warm-up**: the first thousands of calls run interpreted. Firms replay recorded traffic at start-up so the hot code is compiled before the market opens.
            - **Escape analysis** can remove allocations of objects that never leave a method, but you can't rely on it for everything.

            ### Off-heap memory
            `ByteBuffer.allocateDirect(n)` lives outside the Java heap, so the GC never copies or scans its contents. The **Foreign Function & Memory API** (`Arena`, `MemorySegment`, preview in 21, final in Java 22 via JEP 454) is the modern, safe replacement for `sun.misc.Unsafe` tricks. Chronicle Queue and Chronicle Map (OpenHFT) store data in memory-mapped files: huge maps and journals with almost no GC load, readable by other processes. Cost: you manage layout and lifetime yourself.

            ### Primitive collections
            A `HashMap<Long, Order>` with 10 million entries holds 10 million `Long` boxes plus 10 million entry nodes. Libraries such as **fastutil** (`Long2ObjectOpenHashMap`), **Eclipse Collections** (`LongObjectHashMap`), **Agrona** (`Long2ObjectHashMap`) and HPPC use open addressing over primitive arrays: far less memory, fewer cache misses, no boxing.

            ### Concurrency depth
            - `volatile` gives visibility and ordering (a happens-before edge from write to later read), not atomicity: `count++` on a volatile still races.
            - `AtomicLong.incrementAndGet` is a CAS loop; under heavy contention threads keep retrying. `LongAdder` spreads increments across cells and sums on read: much faster for counters, but `sum()` isn't an atomic snapshot.
            - **Single-writer principle**: let one thread own a piece of state (one order book per thread) so no locks are needed.
            - **False sharing**: two hot fields written by different threads on one 64-byte cache line slow each other down; pad them or use `@Contended` (JDK-internal, needs `-XX:-RestrictContended` for your own classes).
            - Lock-free queues (Agrona, JCTools), busy-spin vs blocking wait strategies, thread pinning to cores.

            ### JVM tuning questions
            - Set `-Xms` equal to `-Xmx` and add `-XX:+AlwaysPreTouch` so the heap is committed at start-up, not mid-trading.
            - GC choice: **G1** (default since 9) balances throughput and pauses; **ZGC** keeps pauses around a millisecond (generational in 21 with `-XX:+ZGenerational`, the default mode from 23); **Epsilon** (11) never collects, for allocation-free systems or tests.
            - Evidence first: `-Xlog:gc*` for GC logs, Java Flight Recorder (`-XX:StartFlightRecording`) for allocation and lock profiles.
            - Safepoints: all threads pause for some JVM operations, so a long counted loop can delay a pause for everyone.

            Use it when: interviewing for banks, payment companies and Java trading teams; answer money questions with exactness first, latency questions with "measure, then remove allocation".
        """),
        interview=[
            card("Why shouldn't you use `double` for money? What do you use instead?",
                 "Binary floating point can't represent most decimal fractions, so sums drift (0.1 + 0.2 is 0.30000000000000004). Use BigDecimal built from Strings with an explicit scale and RoundingMode, or store long minor units like paise.",
                 twists=["What does `new BigDecimal(0.1)` print, and how do you avoid it?",
                         "Are `new BigDecimal(\"2.0\")` and `new BigDecimal(\"2.00\")` equal? In a HashSet? In a TreeSet?"], trap=True),
            card("How would you split ₹100 among 3 people so the parts add up exactly?",
                 "Work in paise: 10000 / 3 = 3333 each with remainder 1; give the remainder to one party (by a fixed rule), so the parts are 33.34, 33.33, 33.33. Never round each share independently and hope.",
                 twists=["What does `new BigDecimal(\"100\").divide(new BigDecimal(\"3\"))` do?"]),
            card("How do you write Java with no GC pauses in the hot path?",
                 "Don't allocate there: reuse mutable objects, preallocate ring buffers, avoid boxing, iterators, lambdas and string building, and keep large data off-heap. Warm up the JIT, size the heap fixed, then verify with JFR allocation profiling and GC logs.",
                 twists=["What would break if a pooled order object is released twice?",
                         "Why might a trading firm choose Epsilon GC?"]),
            card("AtomicLong vs LongAdder?",
                 "AtomicLong is one CAS-updated value: exact reads, but contended updates retry. LongAdder stripes updates across cells and adds them on `sum()`, so it scales under contention but its sum isn't an atomic snapshot. Use LongAdder for statistics counters, AtomicLong for sequence numbers.",
                 twists=["Is `volatile long count; count++` thread-safe?"], trap=True),
            card("What is false sharing and how do you fix it in Java?",
                 "Two variables written by different threads that sit on the same cache line force the line to bounce between cores, though the threads share no data. Pad the fields so each sits on its own line, or use the JDK's `@Contended` with `-XX:-RestrictContended`.",
                 twists=["Why does the LMAX Disruptor pad its sequence counters?"]),
            card("Which GC would you choose for a pricing service with a strict p99 latency target?",
                 "Start by measuring with GC logs and JFR. ZGC (generational in Java 21+) gives sub-millisecond-scale pauses at some throughput cost; G1 with a pause target is the default compromise; cutting allocation helps any collector more than flags do.",
                 twists=["What do `-Xms` = `-Xmx` and `-XX:+AlwaysPreTouch` buy you?"]),
        ],
        checks=[
            predict(r"""
                import java.math.BigDecimal;
                import java.util.*;

                public class Main {
                    public static void main(String[] args) {
                        BigDecimal a = new BigDecimal("2.0"), b = new BigDecimal("2.00");
                        System.out.println(a.equals(b) + " " + (a.compareTo(b) == 0));
                        System.out.println(new HashSet<>(List.of(a, b)).size() + " " + new TreeSet<>(List.of(a, b)).size());
                    }
                }
                """, ["false true\n2 1", "true true\n1 1", "false true\n1 1", "false false\n2 2"], 0,
                    "`equals` (and `hashCode`) include the scale, so HashSet keeps both. TreeSet uses `compareTo`, which ignores scale, so it keeps one."),
            predict(r"""
                import java.math.BigDecimal;

                public class Main {
                    public static void main(String[] args) {
                        System.out.println(new BigDecimal(0.1));
                        System.out.println(BigDecimal.valueOf(0.1));
                    }
                }
                """, ["0.1000000000000000055511151231257827021181583404541015625\n0.1", "0.1\n0.1",
                      "0.1000000000000000055511151231257827021181583404541015625\n0.1000000000000000055511151231257827021181583404541015625",
                      "0.10\n0.1"], 0,
                    "The double constructor copies the exact binary value of the double nearest 0.1. `valueOf` goes through `Double.toString`, giving the short decimal."),
            predict(r"""
                import java.math.*;

                public class Main {
                    public static void main(String[] args) {
                        System.out.println(new BigDecimal("2.345").setScale(2, RoundingMode.HALF_EVEN));
                        System.out.println(new BigDecimal("2.355").setScale(2, RoundingMode.HALF_EVEN));
                        System.out.println(new BigDecimal("2.345").setScale(2, RoundingMode.HALF_UP));
                    }
                }
                """, ["2.34\n2.36\n2.35", "2.35\n2.36\n2.35", "2.34\n2.35\n2.35", "2.35\n2.35\n2.34"], 0,
                    "HALF_EVEN sends an exact tie to the even neighbour: 2.345 → 2.34, 2.355 → 2.36. HALF_UP always rounds a tie up."),
            predict(r"""
                import java.math.*;

                public class Main {
                    public static void main(String[] args) {
                        BigDecimal bill = new BigDecimal("100");
                        System.out.println(bill.divide(new BigDecimal("4")));
                        System.out.println(bill.divide(new BigDecimal("3")));
                    }
                }
                """, ["25\nError: ArithmeticException", "25\n33.33", "25\n33.333333333333336", "Error: ArithmeticException"], 0,
                    "100/4 terminates, so it works. 100/3 has no exact decimal, and `divide` without a scale or MathContext throws."),
            predict(r"""
                import java.util.concurrent.atomic.LongAdder;

                public class Main {
                    public static void main(String[] args) throws InterruptedException {
                        LongAdder trades = new LongAdder();
                        Thread[] ts = new Thread[4];
                        for (int i = 0; i < 4; i++) {
                            ts[i] = new Thread(() -> { for (int j = 0; j < 1000; j++) trades.increment(); });
                            ts[i].start();
                        }
                        for (Thread t : ts) t.join();
                        System.out.println(trades.sum());
                    }
                }
                """, ["4000", "1000", "Less than 4000, varies", "Error: ConcurrentModificationException"], 0,
                    "LongAdder's increments are thread-safe, and `join` waits for every thread, so the sum after the joins is exactly 4000."),
            concept("A colleague marks `long filled` as `volatile` and calls `filled++` from four threads. What does `volatile` guarantee here?",
                    ["Each read sees the latest write, but `++` is still a read-modify-write race",
                     "The increment becomes atomic", "The field is kept off-heap", "Nothing; volatile is ignored on long"], 0,
                    "volatile gives visibility and ordering (and makes long reads/writes atomic individually), but `++` is read, add, write. Use AtomicLong or LongAdder."),
            concept("What does the LMAX Disruptor do to avoid garbage on its hot path?",
                    ["Preallocates a ring of event objects and overwrites their fields in place",
                     "Calls System.gc() after each event", "Uses a LinkedBlockingQueue of new objects", "Serialises every event to JSON"], 0,
                    "Events are created once at start-up; producers claim a slot by sequence number and reuse the object, so steady-state work allocates nothing."),
            fill("Fill the blank so a GST amount of 2.345 rounds to `2.34` (banker's rounding).", r"""
                import java.math.*;

                public class Main {
                    public static void main(String[] args) {
                        System.out.println(new BigDecimal("2.345").setScale(2, RoundingMode.____));
                    }
                }
                """, ["HALF_EVEN", "HALF_UP", "UP", "CEILING"], 0,
                 "HALF_EVEN rounds an exact tie to the even digit (4). HALF_UP, UP and CEILING all give 2.35.",
                 expect="2.34"),
            order("Order the lines to price 3 items at ₹199.99 plus 18% GST and print the total to the paisa.", [
                "var price = new java.math.BigDecimal(\"199.99\");",
                "var net = price.multiply(java.math.BigDecimal.valueOf(3));",
                "var withGst = net.multiply(new java.math.BigDecimal(\"1.18\"));",
                "var total = withGst.setScale(2, java.math.RoundingMode.HALF_EVEN);",
                "System.out.println(total);",
            ], "Each step uses the one before. Keep full precision through the arithmetic and round once, at the end: 707.9646 becomes 707.96.",
                  expect="707.96"),
            review("An AI wrote this interest calculator for a lending app. What's the worst problem?", r"""
                static double monthlyInterest(double principal, double annualRatePercent) {
                    double monthly = principal * annualRatePercent / 100 / 12;
                    return Math.round(monthly * 100) / 100;
                }
                """, ["Line 3: `/ 100` is long division, so the paise are lost; and double is wrong for money anyway",
                      "Line 2: the order of division is wrong", "Line 1: rates can't be doubles", "Nothing is wrong"], 0,
                   "`Math.round` returns a long, so `/ 100` is integer division and drops the paise entirely. Use BigDecimal with an explicit scale and RoundingMode (or long paise) instead of double."),
            scenario("A Java pricing service meets its average latency, but p99 spikes to 40 ms every few minutes. CPU is low. What do you do first?",
                     ["Turn on GC logging and a JFR recording to see if GC pauses line up with the spikes, then cut allocation",
                      "Add more threads", "Switch every HashMap to Hashtable", "Call System.gc() every second"], 0,
                     "Periodic spikes with idle CPU smell like GC pauses or safepoints. Measure first; the usual fix is less allocation in the hot path, then a low-pause collector like ZGC."),
            scenario("An order book keeps `HashMap<Long, Order>` with 20 million live orders. Heap usage and GC time are huge. Which change helps most without changing behaviour?",
                     ["A primitive-keyed open-addressing map (fastutil, Eclipse Collections or Agrona)",
                      "Use `TreeMap<Long, Order>`", "Use `Hashtable`", "Call `trimToSize` on the map"], 0,
                     "Boxed `Long` keys and per-entry nodes double the object count. A long-keyed primitive map stores keys in a `long[]` with no boxing and far fewer objects for the GC to trace."),
        ],
        hook=hook(
            "A trading system is a Formula 1 pit stop: everything is laid out before the car arrives (preallocated objects, warmed-up code), and nobody goes to the store mid-race (no allocation, no locks). A bank ledger is the cashier who counts every paisa twice.",
            "Money: exact decimals, round once. Latency: measure, then stop allocating.",
        ),
        docs=API + "java/math/BigDecimal.html",
    ),
    topic(
        "java-iv-review", "Find the bug: reviewing Java code", "interview", 3, 5, 30,
        covers=[
            "equals without hashCode, and mutable fields inside hash keys",
            "ConcurrentModificationException: when it fires, the second-to-last surprise, removeIf and Iterator.remove",
            "Resource leaks and try-with-resources (close order, suppressed exceptions)",
            "Unsafe publication and races: check-then-act, non-volatile stop flags, double-checked locking",
            "BigDecimal and double mistakes",
            "Spotting these in AI-written Java: a review checklist",
        ],
        brief=md("""
            - Code-review rounds hand you 20-40 lines and ask "what's wrong?". Read for these bugs in order.
            - `equals` without `hashCode`: equal objects land in different buckets, so `HashMap.get` misses. Override both, from the same fields.
            - Never mutate a field used in `hashCode` while the object sits in a `HashSet`/`HashMap` key.
            - Removing from a list inside a for-each throws `ConcurrentModificationException`; use `removeIf` or `Iterator.remove`.
            - Every stream, reader, connection and lock needs `try`-with-resources or `finally`.
            - Shared mutable state needs a lock, an atomic or `volatile`; check-then-act on a concurrent map is still a race.
            - `new BigDecimal(0.1)`, `double` money and `BigDecimal.equals` are bugs in money code.
            - **Trap:** removing the second-to-last element inside a for-each throws nothing, so a test can pass while the bug hides.
        """),
        deep=md(r"""
            Amazon, Microsoft, Atlassian and many Indian product companies now run "debug this" or "review this PR" rounds, and more and more of the code they show is AI-generated. The skill is a checklist, not inspiration.

            ### The checklist
            | look for | symptom | fix |
            |---|---|---|
            | `equals` without `hashCode` | `contains`/`get` miss equal objects | override both, same fields; or use a `record` |
            | mutable hash key | entry "disappears" after a field changes | immutable keys |
            | remove inside for-each | `ConcurrentModificationException` (sometimes not) | `removeIf`, `Iterator.remove` |
            | stream/connection without try-with-resources | file handles or DB connections run out | `try (var r = ...)` |
            | shared field without sync | lost updates, stale reads, loops that never stop | atomics, locks, `volatile`, immutability |
            | check-then-act | duplicate work, lost writes | `putIfAbsent`, `computeIfAbsent`, `merge` |
            | `double` / `new BigDecimal(double)` for money | paise drift, failed reconciliation | `BigDecimal(String)`, scale, `RoundingMode` |
            | swallowed exceptions | silent failures | log or rethrow with cause |

            ### equals and hashCode
            Hash collections first pick a bucket by `hashCode`, then compare with `equals`. If `equals` says two seats are equal but `hashCode` is the identity hash, they almost never meet in the same bucket, so `map.get(new Seat("S1"))` returns `null`. The contract: equal objects must have equal hash codes. Records generate both correctly. Second bug in the same family: changing `seat.code` after `set.add(seat)` leaves the entry in the old bucket; even `set.contains(seat)` now fails.

            ### ConcurrentModificationException
            `ArrayList`'s iterator remembers `modCount`. `next()` throws if the list changed behind its back. The twist: `hasNext()` only checks `cursor != size`. Remove the second-to-last element and `size` drops to equal the cursor, so the loop ends quietly, skipping the last element and throwing nothing.

            ```java
            List<String> q = new ArrayList<>(List.of("A", "B", "C"));
            for (String s : q) if (s.equals("B")) q.remove(s);   // no exception: [A, C]
            for (String s : q) if (s.equals("A")) q.remove(s);   // ConcurrentModificationException
            q.removeIf(s -> s.equals("A"));                     // correct
            ```

            The exception is a best-effort bug detector, not a thread-safety feature.

            ### Resource leaks
            ```java
            BufferedReader r = new BufferedReader(new FileReader(path));
            String first = r.readLine();   // if this throws, r is never closed
            r.close();
            ```
            Use `try (var r = Files.newBufferedReader(path)) { ... }`. Resources close in reverse order of opening; if the body throws and `close` throws too, the body's exception wins and the close failure is attached via `getSuppressed()`. Locks are resources too: `lock.lock(); try { ... } finally { lock.unlock(); }`.

            ### Races and unsafe publication
            - `count++` on a shared `int` loses updates.
            - `if (!map.containsKey(k)) map.put(k, load(k));` on a `ConcurrentHashMap` can load twice; use `computeIfAbsent`.
            - A non-volatile `boolean running` read in a loop may be hoisted by the JIT, so `running = false` from another thread never stops it.
            - Double-checked locking without `volatile` can hand another thread a reference to a half-constructed object. Make the field `volatile`, or use the holder-class idiom or an enum singleton.
            - Publishing `this` from a constructor (registering a listener, starting a thread) lets others see an unfinished object.

            ### Money mistakes
            `0.1 * 3 == 0.3` is `false`. Adding 0.1 ten times gives `0.9999999999999999`. `new BigDecimal(0.1)` carries the binary error; `BigDecimal.equals` treats `1.0` and `1.00` as different; `divide` without a scale throws on 1/3.

            ### Reviewing AI-written Java
            AI code compiles and reads well, so look where it is usually weak: concurrency (it reaches for `HashMap` and `++`), resource handling on error paths, edge cases (empty input, `null`, `Integer.MIN_VALUE`, overflow), and money. Ask "what happens on the second call, the failing call, and the concurrent call?". Then say the fix in one line and its cost.

            Use it when: any code-review or debugging round, and every time you accept code from an assistant.
        """),
        interview=[
            card("What happens if you override `equals` but not `hashCode`?",
                 "Equal objects get different identity hash codes, so a HashMap or HashSet looks in the wrong bucket and `get`/`contains` miss, while duplicates pile up. Override both from the same fields, or use a record.",
                 twists=["A HashSet's `contains(seat)` returns false for the very object you added. What did someone do between add and contains?",
                         "Is a constant `hashCode` like `return 1;` correct? Is it a good idea?"], trap=True),
            card("When does a for-each loop that removes from an ArrayList NOT throw ConcurrentModificationException?",
                 "When the removed element is the second-to-last: size drops to the cursor value, `hasNext()` returns false, and the loop ends without calling `next()`. The last element is silently skipped.",
                 twists=["Is ConcurrentModificationException a guarantee of thread safety?"], trap=True),
            card("Why is double-checked locking broken without `volatile`?",
                 "Without a happens-before edge, the write of the reference can become visible before the constructor's writes, so another thread may see a non-null but half-built object. `volatile` on the field fixes it; the holder-class idiom avoids the problem.",
                 twists=["A worker loops on `while (running)` and never stops after `running = false`. Why?"]),
            card("Try-with-resources: in what order are resources closed, and what happens if both the body and `close()` throw?",
                 "Reverse order of declaration. The body's exception propagates; the close exception is added to it as a suppressed exception, readable through `getSuppressed()`.",
                 twists=["Where should `lock.unlock()` go?"]),
            card("How do you review AI-generated Java quickly?",
                 "Run a checklist: shared state and concurrency, resources on error paths, equals/hashCode and keys, collection modification during iteration, edge cases (null, empty, overflow), and money types. Then ask what the second, failing and concurrent calls do.",
                 twists=["Name two bugs an assistant commonly writes in a request counter."]),
        ],
        checks=[
            predict(r"""
                List<String> q = new ArrayList<>(List.of("A", "B", "C"));
                for (String s : q) {
                    if (s.equals("B")) q.remove(s);
                }
                System.out.println(q);
                """, ["[A, C]", "Error: ConcurrentModificationException", "[A, B, C]", "[A]"], 0,
                    "Removing the second-to-last element makes size equal the cursor, so `hasNext()` is false and the loop ends without the check in `next()`."),
            predict(r"""
                List<String> q = new ArrayList<>(List.of("A", "B", "C"));
                for (String s : q) {
                    if (s.equals("A")) q.remove(s);
                }
                System.out.println(q);
                """, ["Error: ConcurrentModificationException", "[B, C]", "[A, B, C]", "[C]"], 0,
                    "After removing A, the next `next()` call sees modCount changed and throws before anything is printed."),
            predict(r"""
                import java.util.*;

                public class Main {
                    static class Seat {
                        String code;
                        Seat(String code) { this.code = code; }
                        @Override public boolean equals(Object o) {
                            return o instanceof Seat s && s.code.equals(code);
                        }
                        @Override public int hashCode() { return code.hashCode(); }
                    }
                    public static void main(String[] args) {
                        Set<Seat> booked = new HashSet<>();
                        Seat s = new Seat("S1");
                        booked.add(s);
                        s.code = "S2";
                        System.out.println(booked.contains(s) + " " + booked.contains(new Seat("S1")) + " " + booked.size());
                    }
                }
                """, ["false false 1", "true false 1", "true true 1", "false true 1"], 0,
                    "The entry sits in the bucket for \"S1\". Looking up `s` now searches the \"S2\" bucket; looking up a new S1 finds the bucket but `equals` fails because the stored seat now says S2."),
            predict(r"""
                public class Main {
                    static class Res implements AutoCloseable {
                        final String name;
                        Res(String name) { this.name = name; System.out.println("open " + name); }
                        @Override public void close() { System.out.println("close " + name); }
                    }
                    public static void main(String[] args) {
                        try (Res db = new Res("db"); Res file = new Res("file")) {
                            System.out.println("work");
                        }
                    }
                }
                """, ["open db\nopen file\nwork\nclose file\nclose db", "open db\nopen file\nwork\nclose db\nclose file",
                      "open db\nwork\nclose db\nopen file\nclose file", "work\nclose file\nclose db"], 0,
                    "Resources open in declaration order and close in reverse, like a stack."),
            predict(r"""
                public class Main {
                    static class Conn implements AutoCloseable {
                        @Override public void close() { throw new IllegalStateException("close failed"); }
                    }
                    public static void main(String[] args) {
                        try {
                            try (Conn c = new Conn()) {
                                throw new RuntimeException("query failed");
                            }
                        } catch (RuntimeException e) {
                            System.out.println(e.getMessage() + " / suppressed: " + e.getSuppressed()[0].getMessage());
                        }
                    }
                }
                """, ["query failed / suppressed: close failed", "close failed / suppressed: query failed",
                      "query failed / suppressed: null", "Error: IllegalStateException"], 0,
                    "The body's exception is the primary one; the exception from `close()` is attached as suppressed instead of replacing it."),
            predict(r"""
                double total = 0;
                for (int i = 0; i < 10; i++) total += 0.1;
                System.out.println(total + " " + (total == 1.0));
                """, ["0.9999999999999999 false", "1.0 true", "1.0 false", "0.9999999999999999 true"], 0,
                    "0.1 has no exact binary form, and the small errors add up. Never compare money (or any computed double) with `==`."),
            concept("Why does double-checked locking need the instance field to be `volatile`?",
                    ["Without it, another thread can see a non-null reference to an object whose constructor writes aren't visible yet",
                     "volatile makes the constructor run faster", "Without it the code doesn't compile",
                     "volatile prevents two instances from being garbage collected"], 0,
                    "The volatile write creates a happens-before edge, so a thread that reads the non-null reference also sees the fully constructed object."),
            fill("Fill the blank so the lookup with an equal `Seat` finds the berth and prints `upper`.", r"""
                import java.util.*;

                public class Main {
                    static class Seat {
                        final String code;
                        Seat(String code) { this.code = code; }
                        @Override public boolean equals(Object o) { return o instanceof Seat s && s.code.equals(code); }
                        @Override public int hashCode() { return ____; }
                    }
                    public static void main(String[] args) {
                        Map<Seat, String> berth = new HashMap<>();
                        berth.put(new Seat("S1-23"), "upper");
                        System.out.println(berth.get(new Seat("S1-23")));
                    }
                }
                """, ["Objects.hash(code)", "super.hashCode()", "Objects.hash(this)"], 0,
                 "The hash must come from the same field `equals` uses. `super.hashCode()` is the identity hash (two different objects, so `get` misses), and `Objects.hash(this)` calls `hashCode` on itself forever.",
                 expect="upper"),
            order("Order the lines to remove \"A\" from the list safely while iterating.", [
                "List<String> q = new ArrayList<>(List.of(\"A\", \"B\", \"C\"));",
                "Iterator<String> it = q.iterator();",
                "while (it.hasNext()) {",
                "    if (it.next().equals(\"A\")) it.remove();",
                "}",
                "System.out.println(q);",
            ], "`Iterator.remove` deletes the element just returned by `next()` and keeps the iterator's bookkeeping in sync, so no exception.",
                  expect="[B, C]"),
            review("An AI wrote this cache for a fare service called from many threads. What's wrong?", r"""
                private final Map<String, Fare> cache = new ConcurrentHashMap<>();

                Fare fare(String route) {
                    if (!cache.containsKey(route)) {
                        cache.put(route, loadFromDb(route));   // slow, 200 ms
                    }
                    return cache.get(route);
                }
                """, ["Lines 4-5: check-then-act race; several threads can load the same route. Use computeIfAbsent",
                      "Line 1: ConcurrentHashMap isn't thread-safe", "Line 7: get may return a Fare from another route", "Nothing is wrong"], 0,
                   "Each call is thread-safe on its own, but the pair isn't atomic: two threads can both miss and both hit the database. `cache.computeIfAbsent(route, this::loadFromDb)` loads once per key."),
            review("An AI wrote this to read the first line of a settlement file. What's wrong?", r"""
                static String header(Path p) throws IOException {
                    BufferedReader r = Files.newBufferedReader(p);
                    String line = r.readLine();
                    r.close();
                    return line;
                }
                """, ["Line 3: if readLine throws, the reader is never closed; use try-with-resources",
                      "Line 2: Files.newBufferedReader doesn't exist", "Line 4: close() must come before readLine()", "Nothing is wrong"], 0,
                   "On the exception path the file handle leaks; a batch job reading thousands of files will run out of handles. `try (var r = Files.newBufferedReader(p)) { return r.readLine(); }`."),
            scenario("A worker thread runs `while (running) { poll(); }` with `boolean running` (not volatile). In production, setting `running = false` from another thread sometimes never stops it. Why, and what's the fix?",
                     ["Without volatile the JIT may read `running` once and loop forever; make it volatile or an AtomicBoolean",
                      "Booleans can't be written from another thread", "poll() resets running to true", "The thread needs a higher priority"], 0,
                     "Without a happens-before edge, the reading thread may never see the write, and the JIT can hoist the read out of the loop. `volatile boolean running` guarantees visibility."),
        ],
        hook=hook(
            "Reviewing code is like a car inspection at the RTO: you don't admire the paint, you go down a fixed list (brakes, lights, tyres) because that is where cars fail.",
            "Hash keys, iteration, resources, shared state, money: check all five every time.",
        ),
        docs=API + "java/lang/Object.html#hashCode()",
    ),
    topic(
        "java-iv-design-round", "Implementation design rounds in Java", "interview", 3, 6, 40,
        covers=[
            "How the round runs: clarify, API first, simple version, then concurrency and limits",
            "Design a thread pool: blocking queue, workers, poison pill shutdown, rejection, ThreadPoolExecutor parameters",
            "Design an LRU cache: LinkedHashMap access order, or HashMap + doubly linked list; thread safety",
            "Design a rate limiter: token bucket vs fixed and sliding windows, per-user state, injected clock",
            "Design a pub-sub system: topics, subscribers, sync vs async delivery, slow consumers",
            "Design an in-memory key-value store: ConcurrentHashMap, TTL expiry, eviction, snapshots",
            "Trade-offs to say out loud",
        ],
        brief=md("""
            - These rounds (Uber, Flipkart, Atlassian, Microsoft, banks) want 60-150 lines of working, thread-aware Java in 45 minutes.
            - Flow: clarify limits → write the interface → simplest correct version → make it thread-safe → discuss scale.
            - **Thread pool:** a bounded `BlockingQueue<Runnable>` plus N worker threads looping on `take()`; stop with poison pills; reject or block when full.
            - **LRU:** `LinkedHashMap(cap, 0.75f, true)` + `removeEldestEntry`, or `HashMap` + doubly linked list for O(1) by hand.
            - **Rate limiter:** token bucket per user in a `ConcurrentHashMap`; pass the clock in so it's testable.
            - **Pub-sub:** `Map<topic, List<Subscriber>>`; async delivery through an executor so a slow subscriber can't block publishers.
            - **KV store:** `ConcurrentHashMap` with expiry timestamps, lazy plus periodic cleanup.
            - **Trap:** `Executors.newFixedThreadPool` uses an unbounded queue; under a burst it grows until `OutOfMemoryError`.
        """),
        deep=md(r"""
            Machine-coding and low-level design rounds are judged on working code, clean interfaces and whether you think about threads, limits and failure. Narrate trade-offs as you go.

            ### Thread pool
            ```java
            class Pool {
                private static final Runnable STOP = () -> {};
                private final BlockingQueue<Runnable> q = new ArrayBlockingQueue<>(1000);
                private final List<Thread> workers = new ArrayList<>();
                Pool(int n) {
                    for (int i = 0; i < n; i++) {
                        Thread t = new Thread(() -> {
                            try {
                                for (Runnable r; (r = q.take()) != STOP; ) {
                                    try { r.run(); } catch (RuntimeException e) { /* log, keep worker alive */ }
                                }
                            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                        });
                        workers.add(t); t.start();
                    }
                }
                boolean submit(Runnable r) { return q.offer(r); }          // false = rejected
                void shutdown() throws InterruptedException {
                    for (Thread t : workers) q.put(STOP);
                    for (Thread t : workers) t.join();
                }
            }
            ```
            Say out loud: the queue is bounded (back-pressure), a task's exception must not kill its worker, and shutdown drains queued work. Then map it to `ThreadPoolExecutor(core, max, keepAlive, unit, queue, factory, handler)`: threads grow from `core` to `max` only when the queue is **full**, so with an unbounded queue `max` is never used. Rejection policies: `AbortPolicy` (throw), `CallerRunsPolicy` (natural back-pressure), `DiscardPolicy`, `DiscardOldestPolicy`. In Java 21, for blocking I/O tasks, `Executors.newVirtualThreadPerTaskExecutor()` often replaces the pool.

            ### LRU cache
            `LinkedHashMap` with `accessOrder = true` moves an entry to the tail on every `get`/`put`; override `removeEldestEntry` to evict the head:
            ```java
            class Lru<K, V> extends LinkedHashMap<K, V> {
                private final int cap;
                Lru(int cap) { super(16, 0.75f, true); this.cap = cap; }
                @Override protected boolean removeEldestEntry(Map.Entry<K, V> e) { return size() > cap; }
            }
            ```
            Interviewers usually then ask for it by hand: a `HashMap<K, Node>` for O(1) lookup plus a doubly linked list with sentinel head and tail for O(1) move-to-front and evict-from-back. It isn't thread-safe: even `get` mutates the order. Simplest fix is one lock around every operation; at scale, shard by key hash into N locked LRUs, or use a library like Caffeine (whose W-TinyLFU policy also weighs how often keys are used).

            ### Rate limiter
            | algorithm | idea | trade-off |
            |---|---|---|
            | fixed window | count per minute | burst of 2× at the window edge |
            | sliding log | timestamps in a deque | exact, memory per request |
            | sliding window counter | weight previous window | close to exact, O(1) memory |
            | token bucket | tokens refill at rate r, up to capacity b | allows bursts up to b, smooth average |

            ```java
            class TokenBucket {
                private final long capacity, periodMs; private long tokens, last;
                TokenBucket(long capacity, long periodMs, long now) { this.capacity = capacity; this.periodMs = periodMs; tokens = capacity; last = now; }
                synchronized boolean tryAcquire(long now) {
                    long add = (now - last) / periodMs;
                    if (add > 0) { tokens = Math.min(capacity, tokens + add); last += add * periodMs; }
                    if (tokens > 0) { tokens--; return true; }
                    return false;
                }
            }
            // per user: buckets.computeIfAbsent(userId, id -> new TokenBucket(5, 1000, now)).tryAcquire(now)
            ```
            Pass `now` in (or a `Clock`/`LongSupplier`): tests become deterministic. Use `System.nanoTime` for intervals, because wall-clock time can jump. Across many servers the state moves to Redis with an atomic script.

            ### Pub-sub
            `ConcurrentHashMap<String, CopyOnWriteArrayList<Consumer<Event>>>`: subscribe adds to a list, publish iterates it. Copy-on-write suits many reads and rare subscriptions. Synchronous delivery is simple but a slow subscriber blocks the publisher; async delivery gives each subscriber its own queue or executor, which raises ordering (per subscriber FIFO?), back-pressure (bounded queue, drop or block) and failure (retry, dead-letter) questions.

            ### In-memory key-value store
            Core: `ConcurrentHashMap<String, Entry(value, expiresAt)>`. `get` checks expiry lazily and removes stale entries (`map.remove(k, entry)` so you don't delete a fresh value); a scheduled task sweeps the rest. Extras to mention: max size with eviction (LRU/LFU), atomic operations (`compute` for increments, compare-and-set), snapshots for persistence (copy-on-write or an append-only log), and transactions as a stretch.

            ### Trade-offs to say out loud
            - Bounded vs unbounded queues: memory safety vs rejected work.
            - Coarse lock vs sharding vs lock-free: simplicity vs throughput.
            - Exactness vs memory (sliding log vs counters).
            - Lazy vs eager expiry; sync vs async delivery.
            - Single process vs distributed (Redis, Kafka) and what breaks when a node dies.

            Use it when: any low-level design or machine-coding round; start simple, make it correct under threads, then scale.
        """),
        interview=[
            card("Design a thread pool. What are the parts and how does shutdown work?",
                 "A bounded BlockingQueue of tasks and N worker threads that loop on `take()` and run tasks inside try/catch. `submit` offers to the queue and rejects or blocks when full. Shutdown enqueues one poison pill per worker (or sets a flag and interrupts), then joins the workers.",
                 twists=["`ThreadPoolExecutor` has core 4, max 16 and an unbounded queue. How many threads run under heavy load?",
                         "What happens to a worker if a task throws and you didn't catch it?"], trap=True),
            card("Implement an LRU cache with O(1) get and put.",
                 "HashMap from key to node plus a doubly linked list ordered by recency, with sentinel head and tail. get: look up, move node to front. put: update or insert at front; if over capacity, remove the tail node and its map entry. In Java, `LinkedHashMap` with accessOrder=true and `removeEldestEntry` does this in a few lines.",
                 twists=["Why is a LinkedHashMap-based LRU not safe even for concurrent `get` calls?",
                         "What changes if eviction should be by frequency (LFU)?"]),
            card("Token bucket vs sliding window rate limiting?",
                 "Token bucket refills tokens at a fixed rate up to a capacity, allowing short bursts while capping the average. A sliding log keeps timestamps and is exact but costs memory per request; a sliding window counter approximates it in O(1). Fixed windows are simplest but allow double bursts at boundaries.",
                 twists=["How do you make a rate limiter unit-testable without `Thread.sleep`?",
                         "Why `System.nanoTime` and not `System.currentTimeMillis` for refill?"]),
            card("In a pub-sub system, how do you stop one slow subscriber from slowing everyone?",
                 "Deliver asynchronously: each subscriber gets its own bounded queue and thread (or executor), so publishers only enqueue. Then decide what happens when a queue fills: block, drop oldest, or move the subscriber to a dead-letter path.",
                 twists=["Why is CopyOnWriteArrayList a good fit for the subscriber list?"]),
            card("Design an in-memory key-value store with TTL.",
                 "ConcurrentHashMap from key to an entry holding value and expiry time. get removes and ignores expired entries (lazy expiry); a scheduled sweeper cleans keys nobody reads. Add a size cap with eviction, atomic compute-based operations, and an append-only log or snapshot for durability.",
                 twists=["Why use `map.remove(key, staleEntry)` rather than `map.remove(key)` when expiring?"]),
        ],
        checks=[
            predict(r"""
                import java.util.*;

                public class Main {
                    static class Lru<K, V> extends LinkedHashMap<K, V> {
                        private final int cap;
                        Lru(int cap) { super(16, 0.75f, true); this.cap = cap; }
                        @Override protected boolean removeEldestEntry(Map.Entry<K, V> e) { return size() > cap; }
                    }
                    public static void main(String[] args) {
                        Lru<String, Integer> recent = new Lru<>(2);
                        recent.put("NDLS", 1);
                        recent.put("BCT", 2);
                        recent.get("NDLS");
                        recent.put("HWH", 3);
                        System.out.println(recent.keySet());
                    }
                }
                """, ["[NDLS, HWH]", "[BCT, HWH]", "[NDLS, BCT]", "[NDLS, BCT, HWH]"], 0,
                    "The `get` moves NDLS to the most-recent end, so BCT is the eldest when HWH arrives and gets evicted."),
            fill("Fill the blank so reads count as use and the cache prints `[NDLS, HWH]`.", r"""
                import java.util.*;

                public class Main {
                    public static void main(String[] args) {
                        Map<String, Integer> lru = new LinkedHashMap<>(16, 0.75f, ____) {
                            @Override protected boolean removeEldestEntry(Map.Entry<String, Integer> e) { return size() > 2; }
                        };
                        lru.put("NDLS", 1);
                        lru.put("BCT", 2);
                        lru.get("NDLS");
                        lru.put("HWH", 3);
                        System.out.println(lru.keySet());
                    }
                }
                """, ["true", "false"], 0,
                 "`true` selects access order, so `get` refreshes NDLS. With `false` (insertion order) NDLS stays eldest and is evicted, giving `[BCT, HWH]`.",
                 expect="[NDLS, HWH]"),
            predict(r"""
                public class Main {
                    static class TokenBucket {
                        private final long capacity, periodMs;
                        private long tokens, last;
                        TokenBucket(long capacity, long periodMs, long now) {
                            this.capacity = capacity; this.periodMs = periodMs; this.tokens = capacity; this.last = now;
                        }
                        synchronized boolean tryAcquire(long now) {
                            long add = (now - last) / periodMs;
                            if (add > 0) { tokens = Math.min(capacity, tokens + add); last += add * periodMs; }
                            if (tokens > 0) { tokens--; return true; }
                            return false;
                        }
                    }
                    public static void main(String[] args) {
                        TokenBucket otp = new TokenBucket(3, 1000, 0);
                        StringBuilder sb = new StringBuilder();
                        for (long t : new long[]{0, 0, 0, 0, 1000, 1000, 5000}) sb.append(otp.tryAcquire(t) ? 'T' : 'F');
                        System.out.println(sb);
                    }
                }
                """, ["TTTFTFT", "TTTTTTT", "TTTFFFT", "TTTFTTT"], 0,
                    "Three tokens allow a burst of 3. At 1000 ms one token is back, so one more passes. At 5000 ms four periods have passed, refilling to the capacity of 3."),
            predict(r"""
                import java.util.*;
                import java.util.concurrent.*;
                import java.util.concurrent.atomic.AtomicLong;

                public class Main {
                    static final Runnable STOP = () -> {};
                    public static void main(String[] args) throws InterruptedException {
                        BlockingQueue<Runnable> q = new ArrayBlockingQueue<>(200);
                        List<Thread> workers = new ArrayList<>();
                        for (int i = 0; i < 3; i++) {
                            Thread t = new Thread(() -> {
                                try {
                                    for (Runnable r; (r = q.take()) != STOP; ) {
                                        try { r.run(); } catch (RuntimeException e) { }
                                    }
                                } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                            });
                            workers.add(t);
                            t.start();
                        }
                        AtomicLong sum = new AtomicLong();
                        q.put(() -> { throw new IllegalStateException("bad task"); });
                        for (int i = 1; i <= 100; i++) { int x = i; q.put(() -> sum.addAndGet(x)); }
                        for (Thread t : workers) q.put(STOP);
                        for (Thread t : workers) t.join();
                        System.out.println(sum.get());
                    }
                }
                """, ["5050", "Less than 5050, varies", "Error: IllegalStateException", "0"], 0,
                    "The failing task is caught so its worker keeps going. The poison pills sit behind all 100 tasks in the FIFO queue, and `join` waits for every worker, so the sum is exactly 5050."),
            predict(r"""
                import java.util.*;
                import java.util.function.Consumer;

                public class Main {
                    static final Map<String, List<Consumer<String>>> topics = new LinkedHashMap<>();
                    static void subscribe(String topic, Consumer<String> c) {
                        topics.computeIfAbsent(topic, k -> new ArrayList<>()).add(c);
                    }
                    static void publish(String topic, String msg) {
                        topics.getOrDefault(topic, List.of()).forEach(c -> c.accept(msg));
                    }
                    public static void main(String[] args) {
                        subscribe("score", m -> System.out.println("app: " + m));
                        subscribe("score", m -> System.out.println("tv: " + m));
                        subscribe("weather", m -> System.out.println("radio: " + m));
                        publish("score", "IND 287/4");
                        publish("toss", "AUS won");
                    }
                }
                """, ["app: IND 287/4\ntv: IND 287/4", "app: IND 287/4\ntv: IND 287/4\nradio: IND 287/4", "Error: NullPointerException", "tv: IND 287/4\napp: IND 287/4"], 0,
                    "Only the two score subscribers get the message, in subscription order. The toss topic has no subscribers; `getOrDefault` returns an empty list instead of null."),
            predict(r"""
                import java.util.*;
                import java.util.concurrent.ConcurrentHashMap;

                public class Main {
                    record Entry(String value, long expiresAt) {}
                    static final Map<String, Entry> store = new ConcurrentHashMap<>();
                    static void put(String k, String v, long ttl, long now) { store.put(k, new Entry(v, now + ttl)); }
                    static String get(String k, long now) {
                        Entry e = store.get(k);
                        if (e == null) return null;
                        if (now >= e.expiresAt()) { store.remove(k, e); return null; }
                        return e.value();
                    }
                    public static void main(String[] args) {
                        put("otp:98xxxx", "4821", 30_000, 0);
                        System.out.println(get("otp:98xxxx", 10_000) + " " + get("otp:98xxxx", 31_000) + " " + store.size());
                    }
                }
                """, ["4821 null 0", "4821 4821 1", "4821 null 1", "null null 0"], 0,
                    "At 10 s the OTP is live. At 31 s it has expired, so `get` removes it lazily and returns null, leaving the store empty."),
            concept("A `ThreadPoolExecutor` has core size 4, max size 16 and an unbounded `LinkedBlockingQueue`. Under a huge burst, how many threads run?",
                    ["4: extra threads are created only when the queue is full, and it never fills",
                     "16, created immediately", "Unlimited", "1 per submitted task"], 0,
                    "The executor prefers queueing over new threads beyond core. An unbounded queue never rejects an offer, so it never grows past core size, and the queue can grow until memory runs out."),
            concept("Why pass the current time into a rate limiter (or inject a Clock) instead of calling System.currentTimeMillis() inside it?",
                    ["Tests become deterministic and fast, and you can use a monotonic source", "It makes the limiter thread-safe",
                     "currentTimeMillis is deprecated", "It reduces memory per user"], 0,
                    "With time as an input, a test can step from 0 to 1000 ms instantly. In production you pass `System.nanoTime`-based time, which never jumps backwards."),
            order("Put a worker thread's loop in a hand-written thread pool in order.", [
                "Take the next task from the blocking queue, waiting if it is empty",
                "If the task is the poison pill, leave the loop",
                "Run the task inside try/catch so a failure doesn't kill the worker",
                "Record completion (latch, counter or metrics)",
                "Go back and take the next task",
            ], "The worker blocks on the queue, checks for shutdown, runs work defensively, records it, and repeats."),
            review("An AI wrote this per-user rate limiter for a payments API behind many request threads. What's wrong?", r"""
                private final Map<String, Integer> count = new HashMap<>();
                private long windowStart = System.currentTimeMillis();

                boolean allow(String user) {
                    if (System.currentTimeMillis() - windowStart > 60_000) { count.clear(); windowStart = System.currentTimeMillis(); }
                    int c = count.getOrDefault(user, 0);
                    if (c >= 100) return false;
                    count.put(user, c + 1);
                    return true;
                }
                """, ["Not thread-safe (HashMap, read-then-write, shared window), and the fixed window allows 2× bursts at the edge",
                      "Line 7: should be `c > 100`", "Line 1: Integer can't count above 127", "Nothing is wrong"], 0,
                   "Concurrent requests race on the map and the counters, so users can exceed the limit or the map can break. Use a ConcurrentHashMap of per-user token buckets (synchronised per bucket) and an injected monotonic clock."),
            review("An AI wrote this LRU `get`. The cache uses a HashMap plus an ArrayList of keys in recency order. What's the problem?", r"""
                V get(K key) {
                    if (!map.containsKey(key)) return null;
                    order.remove(key);     // ArrayList<K>
                    order.add(key);
                    return map.get(key);
                }
                """, ["Line 3: ArrayList.remove(Object) is O(n), so get isn't O(1); use a doubly linked list of nodes",
                      "Line 4: add should be at index 0", "Line 2: containsKey is O(n)", "Nothing is wrong"], 0,
                   "Removing an arbitrary element from an ArrayList searches and shifts, O(n) per call. A HashMap pointing at linked-list nodes lets you unlink and relink in O(1)."),
            scenario("During a flash sale, your service using `Executors.newFixedThreadPool(32)` slowly fills the heap and dies with OutOfMemoryError while CPU stays moderate. What's the likely cause and fix?",
                     ["Its LinkedBlockingQueue is unbounded; use a ThreadPoolExecutor with a bounded queue and a rejection policy like CallerRunsPolicy",
                      "32 threads is too few; use 3200", "The GC is broken; call System.gc()", "Use Hashtable for tasks"], 0,
                     "Tasks arrive faster than 32 threads finish them, and the unbounded queue holds them all. Bounding the queue applies back-pressure; CallerRunsPolicy slows the producers instead of losing work."),
        ],
        hook=hook(
            "A design round is like setting up a dhaba kitchen during a wedding rush: a fixed number of cooks (threads), an order rail that can only hold so many tickets (bounded queue), and a rule for what to tell guests when the rail is full.",
            "Interface first, simple and correct, then threads, then limits, saying each trade-off aloud.",
        ),
        docs=API + "java/util/concurrent/ThreadPoolExecutor.html",
    ),
    topic(
        "java-iv-dsa", "DSA in idiomatic Java", "interview", 3, 6, 35,
        covers=[
            "Adjacency lists with List<List<Integer>>, List<int[]> for weights, or flat arrays for very large graphs",
            "Sorting int[][] and objects with comparators (comparingInt, reversed, thenComparing, and the lambda inference trap)",
            "PriorityQueue with custom ordering for Dijkstra, with lazy deletion",
            "Map.merge, computeIfAbsent and getOrDefault for counting and grouping",
            "Avoiding int overflow in mid and sums (the historic binarySearch bug)",
            "Recursion depth limits and iterative rewrites with ArrayDeque",
        ],
        brief=md("""
            - Graph: `List<List<Integer>> g`; add a list per node first. Weighted: `List<List<int[]>>` holding `{to, w}`.
            - Sort: `Arrays.sort(a, Comparator.comparingInt(r -> r[0]))`; objects: `comparingInt(Student::marks).reversed().thenComparing(Student::name)`.
            - Dijkstra: `PriorityQueue<long[]>` ordered by distance; skip a popped entry if it's stale (`d > dist[u]`).
            - Counting: `freq.merge(x, 1, Integer::sum)`. Grouping: `groups.computeIfAbsent(k, z -> new ArrayList<>()).add(v)`. Reading: `getOrDefault(k, 0)`.
            - Middle: `lo + (hi - lo) / 2` or `(lo + hi) >>> 1`, never `(lo + hi) / 2`.
            - Sums: `long s = (long) a + b`. `long s = a + b` still overflows: the addition happens in `int`.
            - Recursion past about 10^4-10^5 levels risks `StackOverflowError`; use an explicit `ArrayDeque` stack.
            - **Trap:** `comparing(s -> s.marks()).reversed()` doesn't compile: the lambda's type becomes `Object`. Use a method reference or a typed lambda.
        """),
        deep=md(r"""
            The algorithm is the same in every language; what costs Java candidates time is the syntax around it. These idioms make the code short and correct.

            ### Graphs
            ```java
            int n = 5;
            List<List<Integer>> g = new ArrayList<>();
            for (int i = 0; i < n; i++) g.add(new ArrayList<>());
            for (int[] e : edges) { g.get(e[0]).add(e[1]); g.get(e[1]).add(e[0]); }   // undirected
            ```
            `new ArrayList<>(Collections.nCopies(n, new ArrayList<>()))` is a classic bug: every slot points to the same list. For weights store `int[]{to, w}`. For 10^6+ edges, quant and contest code uses flat arrays (`head[]`, `next[]`, `to[]`, `w[]`, sometimes called a forward star) to avoid millions of small objects.

            ### Comparators
            ```java
            record Student(String name, int marks) {}
            list.sort(Comparator.comparingInt(Student::marks).reversed()
                                .thenComparing(Student::name));     // marks high→low, ties by name
            ```
            `reversed()` applies to everything chained before it. Inference trap: in `Comparator.comparing(s -> s.marks()).reversed()`, the lambda's parameter type can't be inferred through the chained call, so `s` becomes `Object` and it fails to compile. Fix with a method reference, `(Student s) -> s.marks()`, or `Comparator.<Student>comparingInt(...)`. For arrays of `int[]` use `Integer.compare`, never subtraction.

            ### Dijkstra with PriorityQueue
            Java's `PriorityQueue` has no decrease-key. Push a new `{node, dist}` entry whenever a distance improves and skip stale entries when they come out:

            ```java
            long[] dist = new long[n];
            Arrays.fill(dist, Long.MAX_VALUE);
            dist[src] = 0;
            PriorityQueue<long[]> pq = new PriorityQueue<>(Comparator.comparingLong(a -> a[1]));
            pq.add(new long[]{src, 0});
            while (!pq.isEmpty()) {
                long[] cur = pq.poll();
                int u = (int) cur[0];
                if (cur[1] > dist[u]) continue;            // stale entry
                for (int[] e : g.get(u)) {
                    long nd = dist[u] + e[1];
                    if (nd < dist[e[0]]) { dist[e[0]] = nd; pq.add(new long[]{e[0], nd}); }
                }
            }
            ```
            O((V + E) log E). Use `long` distances: a path of 10^5 edges with weight 10^9 overflows `int`. Don't mark a node visited when you push it; only a pop finalises it.

            ### Maps that save lines
            | goal | idiom |
            |---|---|
            | count | `freq.merge(x, 1, Integer::sum)` |
            | group | `byCity.computeIfAbsent(city, k -> new ArrayList<>()).add(name)` |
            | read with default | `freq.getOrDefault(x, 0)` |
            | decrement and remove at zero | `freq.merge(x, -1, Integer::sum); if (freq.get(x) == 0) freq.remove(x);` |
            | sorted keys, floor/ceiling | `TreeMap.floorKey`, `ceilingEntry` |

            `merge` returning `null` from the function removes the key, so `freq.merge(x, -1, (a, b) -> a + b == 0 ? null : a + b)` does the decrement-and-remove in one call.

            ### Overflow
            `int` wraps silently. `(lo + hi) / 2` goes negative once `lo + hi` passes 2^31 - 1. The JDK's own `Arrays.binarySearch` had exactly this bug for about nine years until it was fixed in 2006. Use `lo + (hi - lo) / 2` or `(lo + hi) >>> 1` (unsigned shift reinterprets the wrapped sum correctly). For sums and products, widen **before** the operation: `long t = a + b + c` adds as `int` and only then widens; `long t = (long) a + b + c` is correct. `Math.addExact` and `Math.multiplyExact` throw instead of wrapping, which is useful in tests.

            ### Recursion depth
            The main thread's stack (often 512 KB to 1 MB by default, platform-dependent) holds a few thousand to tens of thousands of frames. A DFS on a path of 10^5 nodes can throw `StackOverflowError`. Options: rewrite with an explicit stack, or run the solution in `new Thread(null, this::solve, "solve", 1 << 26)` with a 64 MB stack. An iterative DFS:

            ```java
            Deque<Integer> stack = new ArrayDeque<>();
            boolean[] seen = new boolean[n];
            stack.push(0);
            while (!stack.isEmpty()) {
                int u = stack.pop();
                if (seen[u]) continue;
                seen[u] = true;
                for (int v : g.get(u)) if (!seen[v]) stack.push(v);
            }
            ```

            Use it when: every DSA round in Java; write the graph setup, comparator and Dijkstra skeleton from memory.
        """),
        interview=[
            card("How do you build an adjacency list in Java for n nodes, and what is the classic bug?",
                 "`List<List<Integer>> g = new ArrayList<>(); for (int i = 0; i < n; i++) g.add(new ArrayList<>());`, then add both directions for undirected edges. The bug is `Collections.nCopies(n, new ArrayList<>())`, which shares one list across all nodes.",
                 twists=["For 10^6 edges, why might you switch to flat int arrays?"], trap=True),
            card("How do you implement Dijkstra with Java's PriorityQueue, which has no decrease-key?",
                 "Push a new {node, distance} pair whenever a distance improves, and when popping, skip pairs whose distance is larger than the current best (lazy deletion). Use long distances and a comparator on the distance field.",
                 twists=["What goes wrong if you mark a node visited when you push it instead of when you pop it?",
                         "What breaks with `(a, b) -> (int) (a[1] - b[1])` for long distances?"]),
            card("Why is `(lo + hi) / 2` a bug, and what do you write instead?",
                 "When lo + hi exceeds Integer.MAX_VALUE it wraps negative, giving a negative index. Use `lo + (hi - lo) / 2` or `(lo + hi) >>> 1`. The JDK's own binarySearch shipped with this bug until 2006.",
                 twists=["`int a = 1_000_000_000; long t = a + a + a;` What is t?"], trap=True),
            card("Count word frequencies and group names by city in one line each.",
                 "`freq.merge(word, 1, Integer::sum)` and `byCity.computeIfAbsent(city, k -> new ArrayList<>()).add(name)`. Read counts with `freq.getOrDefault(word, 0)`.",
                 twists=["How does `merge` remove a key when a count drops to zero?"]),
            card("Your recursive DFS throws StackOverflowError on a 10^5-node chain. What are your options?",
                 "Rewrite iteratively with an ArrayDeque as the stack, or run the solver in a Thread created with a large stack size (e.g. 1 << 26 bytes). Increasing -Xss also works where you control the JVM flags.",
                 twists=["Does Java do tail-call optimisation?"]),
        ],
        checks=[
            predict(r"""
                int n = 5;
                int[][] edges = {{0, 1}, {0, 2}, {1, 3}, {2, 3}, {3, 4}};
                List<List<Integer>> g = new ArrayList<>();
                for (int i = 0; i < n; i++) g.add(new ArrayList<>());
                for (int[] e : edges) { g.get(e[0]).add(e[1]); g.get(e[1]).add(e[0]); }
                int[] dist = new int[n];
                Arrays.fill(dist, -1);
                Deque<Integer> q = new ArrayDeque<>();
                dist[0] = 0;
                q.offer(0);
                while (!q.isEmpty()) {
                    int u = q.poll();
                    for (int v : g.get(u)) if (dist[v] == -1) { dist[v] = dist[u] + 1; q.offer(v); }
                }
                System.out.println(Arrays.toString(dist));
                """, ["[0, 1, 1, 2, 3]", "[0, 1, 2, 3, 4]", "[0, 1, 1, 3, 4]", "[0, 1, 1, 2, 2]"], 0,
                    "BFS reaches 1 and 2 in one step, 3 in two (through either), and 4 in three."),
            predict(r"""
                List<List<Integer>> g = new ArrayList<>(Collections.nCopies(3, new ArrayList<>()));
                g.get(0).add(1);
                System.out.println(g);
                """, ["[[1], [1], [1]]", "[[1], [], []]", "Error: UnsupportedOperationException", "[[], [], []]"], 0,
                    "`nCopies` repeats the same reference three times, so all three slots share one list. Create a new list per node in a loop."),
            predict(r"""
                int n = 5;
                int[][] edges = {{0, 1, 4}, {0, 2, 1}, {2, 1, 2}, {1, 3, 1}, {2, 3, 5}, {3, 4, 3}};
                List<List<int[]>> g = new ArrayList<>();
                for (int i = 0; i < n; i++) g.add(new ArrayList<>());
                for (int[] e : edges) { g.get(e[0]).add(new int[]{e[1], e[2]}); g.get(e[1]).add(new int[]{e[0], e[2]}); }
                long[] dist = new long[n];
                Arrays.fill(dist, Long.MAX_VALUE);
                dist[0] = 0;
                PriorityQueue<long[]> pq = new PriorityQueue<>(Comparator.comparingLong(a -> a[1]));
                pq.add(new long[]{0, 0});
                while (!pq.isEmpty()) {
                    long[] cur = pq.poll();
                    int u = (int) cur[0];
                    if (cur[1] > dist[u]) continue;
                    for (int[] e : g.get(u)) {
                        long nd = dist[u] + e[1];
                        if (nd < dist[e[0]]) { dist[e[0]] = nd; pq.add(new long[]{e[0], nd}); }
                    }
                }
                System.out.println(Arrays.toString(dist));
                """, ["[0, 3, 1, 4, 7]", "[0, 4, 1, 5, 8]", "[0, 3, 1, 6, 9]", "[0, 4, 1, 6, 9]"], 0,
                    "0→2 costs 1, 2→1 brings node 1 to 3 (better than the direct 4), 1→3 gives 4 (better than 1+5), and 3→4 gives 7."),
            predict(r"""
                int lo = 2_000_000_000, hi = 2_100_000_000;
                System.out.println((lo + hi) / 2);
                System.out.println((lo + hi) >>> 1);
                System.out.println(lo + (hi - lo) / 2);
                """, ["-97483648\n2050000000\n2050000000", "2050000000\n2050000000\n2050000000",
                      "-97483648\n-97483648\n2050000000", "Error: ArithmeticException"], 0,
                    "`lo + hi` wraps to a negative int. `>>> 1` treats the wrapped bits as unsigned and halves correctly; `lo + (hi - lo) / 2` never overflows."),
            predict(r"""
                int a = 1_000_000_000;
                long t = a + a + a;
                long u = (long) a + a + a;
                System.out.println(t + " " + u);
                """, ["-1294967296 3000000000", "3000000000 3000000000", "-1294967296 -1294967296", "Error: ArithmeticException"], 0,
                    "In `t` the additions happen in int and wrap before the result is widened. Casting the first operand makes every addition long."),
            predict(r"""
                Map<String, Integer> freq = new TreeMap<>();
                for (String s : "upi card upi cash upi card".split(" ")) freq.merge(s, 1, Integer::sum);
                Map<Integer, List<String>> byCount = new TreeMap<>();
                freq.forEach((k, v) -> byCount.computeIfAbsent(v, z -> new ArrayList<>()).add(k));
                System.out.println(freq + " " + byCount + " " + freq.getOrDefault("wallet", 0));
                """, ["{card=2, cash=1, upi=3} {1=[cash], 2=[card], 3=[upi]} 0", "{upi=3, card=2, cash=1} {3=[upi], 2=[card], 1=[cash]} 0",
                      "{card=2, cash=1, upi=3} {1=[cash], 2=[card], 3=[upi]} null", "Error: NullPointerException"], 0,
                    "`merge` counts each word; TreeMaps print keys in sorted order; `computeIfAbsent` creates each group's list once; `getOrDefault` returns 0 for a missing key."),
            fill("Fill the blank so students sort by marks (high to low), ties by name, printing `[Meera 92, Arjun 85, Kabir 85]`.", r"""
                import java.util.*;

                public class Main {
                    record Student(String name, int marks) {
                        @Override public String toString() { return name + " " + marks; }
                    }
                    public static void main(String[] args) {
                        List<Student> list = new ArrayList<>(List.of(new Student("Kabir", 85), new Student("Meera", 92), new Student("Arjun", 85)));
                        list.sort(____.thenComparing(Student::name));
                        System.out.println(list);
                    }
                }
                """, ["Comparator.comparingInt(Student::marks).reversed()", "Comparator.comparingInt(s -> s.marks()).reversed()",
                      "Comparator.comparingInt(Student::marks)", "Comparator.comparing(Student::name).reversed()"], 0,
                 "The method reference keeps the type `Student` through `.reversed()`. With an untyped lambda, `s` is inferred as `Object` and `s.marks()` doesn't compile; without `reversed()` the order is low to high.",
                 expect="[Meera 92, Arjun 85, Kabir 85]"),
            order("Order the lines of an overflow-safe binary search that prints the index of fare 610.", [
                "int[] fares = {120, 250, 400, 610, 990};",
                "int lo = 0, hi = fares.length - 1, target = 610;",
                "while (lo <= hi) {",
                "    int mid = lo + (hi - lo) / 2;",
                "    if (fares[mid] == target) { System.out.println(mid); break; }",
                "    else if (fares[mid] < target) lo = mid + 1;",
                "    else hi = mid - 1;",
                "}",
            ], "`lo + (hi - lo) / 2` can't overflow. Each step compares the middle fare and throws away the half that can't hold the target; 610 is at index 3.",
                  expect="3"),
            concept("Why does `Comparator.comparing(s -> s.marks()).reversed()` fail to compile when sorting a `List<Student>`?",
                    ["The target type doesn't flow through the chained `.reversed()`, so `s` is inferred as Object",
                     "Records can't be compared", "`reversed()` only works on Integer comparators", "Lambdas can't call record accessors"], 0,
                    "Java infers lambda types from the target, but `comparing(...)` is the receiver of `.reversed()`, not the argument of `sort`. Use `Student::marks` or `(Student s) -> s.marks()`."),
            review("An AI wrote this Dijkstra for a delivery app's road graph. Some routes come out longer than the true shortest. What's wrong?", r"""
                boolean[] visited = new boolean[n];
                pq.add(new long[]{src, 0});
                visited[src] = true;
                while (!pq.isEmpty()) {
                    long[] cur = pq.poll();
                    int u = (int) cur[0];
                    for (int[] e : g.get(u)) {
                        if (!visited[e[0]]) {
                            visited[e[0]] = true;
                            dist[e[0]] = dist[u] + e[1];
                            pq.add(new long[]{e[0], dist[e[0]]});
                        }
                    }
                }
                """, ["Lines 8-9: a node is fixed the first time it is seen; a cheaper path found later is ignored",
                      "Line 2: the source distance should be 1", "Line 5: poll should be peek", "Nothing is wrong"], 0,
                   "Marking visited on push turns Dijkstra into a BFS that ignores weights. Relax with `if (dist[u] + w < dist[v])` and skip stale entries on pop instead."),
            scenario("A Java solution to a tree problem (n up to 2 × 10^5) passes random tests but fails with StackOverflowError on a test shaped like a long line. You have 10 minutes. What do you do?",
                     ["Run solve() in a new Thread with a large stack (e.g. 1 << 26), or switch the DFS to an explicit ArrayDeque stack",
                      "Catch StackOverflowError and return 0", "Use LinkedList instead of ArrayList for the graph", "Add memoisation"], 0,
                     "Depth, not work, is the problem: a path graph makes recursion 2 × 10^5 deep. A bigger thread stack is the 2-line fix; an iterative DFS is the robust one."),
        ],
        hook=hook(
            "Idiomatic Java DSA is a well-packed kit bag for a cricket match: the same few items (a list per node, a typed comparator, a PriorityQueue with lazy skips, merge for counts) in the same pockets every time, so you never search for them mid-over.",
            "Graph lists in a loop, compare don't subtract, widen before you add, skip stale heap entries.",
        ),
        docs=API + "java/util/PriorityQueue.html",
    ),
    # END TOPICS
]


MEDIA = {
    "java-iv-output": [
        diagram(
            "What runs when you write new Kid()",
            "Class initialisation happens once per class, parent first. Each object is then built parent part first: "
            "field initialisers and instance blocks run just before their own class's constructor body.",
            [
                box("bs", "Base static init", 0, 0, "once, first use", "muted"),
                box("ks", "Kid static init", 1, 0, "once, first use", "muted"),
                box("bi", "Base fields + {}", 2, 0, "every new", "plain"),
                box("bc", "Base() body", 3, 0, "every new", "object"),
                box("ki", "Kid fields + {}", 3, 1, "every new", "plain"),
                box("kc", "Kid() body", 4, 1, "every new", "object"),
                box("trap", "show() from Base()", 2, 1, "sees Kid fields = 0/null", "accent"),
            ],
            [
                arrow("bs", "ks"), arrow("ks", "bi"), arrow("bi", "bc"), arrow("bc", "ki"), arrow("ki", "kc"),
                arrow("bc", "trap", "overridden call", True),
            ],
        ),
    ],
    "java-iv-design-round": [
        diagram(
            "LRU cache: HashMap + doubly linked list",
            "The map finds a node in O(1). The list keeps recency: a hit moves the node next to head, "
            "and when the cache is full the node before tail is unlinked and removed from the map.",
            [
                box("map", "HashMap<K, Node>", 0, 0, "O(1) lookup", "name"),
                box("head", "head", 0, 2, "sentinel", "muted"),
                box("n1", "HWH", 1, 2, "most recent", "object"),
                box("n2", "NDLS", 2, 2, None, "object"),
                box("n3", "BCT", 3, 2, "least recent", "object"),
                box("tail", "tail", 4, 2, "sentinel", "muted"),
                box("evict", "evict on overflow", 3, 3, "unlink + map.remove", "accent"),
            ],
            [
                arrow("head", "n1"), arrow("n1", "n2"), arrow("n2", "n3"), arrow("n3", "tail"),
                arrow("map", "n1", None, True), arrow("map", "n2", None, True), arrow("map", "n3", None, True),
                arrow("n3", "evict"),
            ],
        ),
    ],
    "java-iv-dsa": [
        diagram(
            "Dijkstra with lazy deletion",
            "Java's PriorityQueue has no decrease-key. Every improvement pushes a new pair; when an old, larger pair "
            "for the same node is popped later, the check d > dist[u] skips it.",
            [
                box("pq", "PriorityQueue<long[]>", 0, 0, "{node, dist}, min first", "name"),
                box("pop", "poll()", 1, 0, "smallest dist", "plain"),
                box("stale", "d > dist[u]?", 2, 0, "old entry", "accent"),
                box("skip", "skip", 2, 1, "continue", "muted"),
                box("relax", "relax edges", 3, 0, "dist[u] + w < dist[v]", "plain"),
                box("push", "push {v, nd}", 3, 1, "new pair, old stays", "object"),
            ],
            [
                arrow("pq", "pop"), arrow("pop", "stale"), arrow("stale", "skip", "yes"),
                arrow("stale", "relax", "no"), arrow("relax", "push"), arrow("push", "pq", None, True),
            ],
        ),
    ],
}
