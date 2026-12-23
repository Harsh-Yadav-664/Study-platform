from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 11,
    "id": "java-mod",
    "title": "Modern Java, version by version",
    "goal": "Use the features from Java 8 to 21 and know which version brought what.",
}

TOPICS = [
    topic(
        "java-mod-8-11", "Java 8 to 11: the big shift", "core", 3, 5, 25,
        covers=[
            "Lambdas, method references, streams, Optional and java.time (Java 8)",
            "Default and static interface methods (Java 8), and the diamond rule",
            "Modules and JShell (9), List.of and friends (9), var (10)",
            "HttpClient, new String methods and Files.readString (11)",
            "What an upgrade from Java 8 involves: removed Java EE modules, encapsulated internals, old flags",
            "Interview question: what changed in Java 8",
        ],
        brief=md("""
            - **Java 8 (2014)** changed how Java is written: **lambdas** and method references, the **Stream API**, `Optional`, `CompletableFuture` and **`java.time`** (`LocalDate`, `Instant`) replacing `Date`/`Calendar`.
            - Java 8 also added **default and static methods** in interfaces, so `Collection` could gain `stream()` without breaking every implementation. **Metaspace** replaced PermGen.
            - **Java 9:** the module system (`module-info.java`), `jshell`, immutable `List.of`, `Set.of`, `Map.of`, private interface methods. G1 became the default GC.
            - **Java 10:** `var` for local variables. It is compile-time inference, not dynamic typing.
            - **Java 11 (LTS):** standard `HttpClient`, `isBlank`, `strip`, `lines`, `repeat`, `Files.readString`, `java File.java` launch. JAXB, JAX-WS and CORBA were removed.
            - An upgrade from 8 mostly breaks on removed modules, reflection into JDK internals, old libraries and old JVM flags, not on your own code.
            - **Trap:** `List.of(...)` is immutable and rejects `null`; `add` throws `UnsupportedOperationException`.
        """),
        deep=md("""
            ### Java 8: the release that changed the style
            Before 8, passing behaviour meant an anonymous class. After 8 it is one line:

            ```java
            List<String> stations = List.of("NDLS", "BCT", "MAS", "HWH");
            stations.stream()
                    .filter(s -> s.length() == 3)
                    .map(String::toLowerCase)          // method reference
                    .forEach(System.out::println);     // bct  mas  hwh (one per line)
            ```

            The pieces that arrived together:
            - **Lambdas and functional interfaces** (`Function`, `Predicate`, `Supplier`, `Consumer` in `java.util.function`).
            - **Streams**: lazy pipelines of `filter`, `map`, `collect`, with `parallel()` for free (and its traps).
            - **`Optional<T>`**: a return type that says "maybe no value". `Optional.ofNullable(user).map(User::city).orElse("unknown")`.
            - **`java.time`**: immutable, thread-safe `LocalDate`, `LocalDateTime`, `ZonedDateTime`, `Instant`, `Duration`. `SimpleDateFormat` was not thread-safe; `DateTimeFormatter` is.
            - **`CompletableFuture`** for composing async work.
            - Under the hood: Metaspace (native memory) replaced PermGen, and `HashMap` buckets turn into red-black trees when one bucket gets too many keys.

            ### Default methods and the diamond rule
            ```java
            interface Upi  { default String pay() { return "UPI"; } }
            interface Card { default String pay() { return "Card"; } }
            class Kiosk implements Upi, Card {
                public String pay() { return Upi.super.pay() + "+" + Card.super.pay(); }
            }
            // new Kiosk().pay() -> "UPI+Card"
            ```

            Without the override, `Kiosk` does not compile: two unrelated defaults clash. The resolution rules are short: (1) a method from a **class** (even inherited) beats any interface default; (2) a more **specific** interface beats the one it extends; (3) otherwise you must override and may pick one with `X.super.m()`. Interfaces also got `static` methods (8) and `private` helpers (9).

            ### Java 9 and 10
            - **Modules (JPMS):** a `module-info.java` declares what a module `requires` and `exports`. Packages not exported are hidden even from reflection. The JDK itself is split into modules (`java.base`, `java.sql`, `java.net.http`...), and `jlink` builds a small runtime with only the modules you need. Most applications still run on the classpath, where all code is in the **unnamed module**.
            - **Collection factories:** `List.of`, `Set.of`, `Map.of` (9) and `List.copyOf` (10) give immutable collections. `Set.of(1, 1)` throws `IllegalArgumentException` for the duplicate.
            - **`jshell`**, `Stream.takeWhile`/`dropWhile`, `Optional.ifPresentOrElse` and `Optional.stream()` (9).
            - **`var` (10):** `var orders = new HashMap<String, List<Order>>();`. The type is fixed at compile time. Allowed for locals with an initialiser, loop variables and (11) lambda parameters; not for fields, parameters or return types. `var x = null;` and `var a = {1, 2};` don't compile. `var` is a reserved type name, not a keyword, so `var var = 1;` is legal.

            ### Java 11: the first LTS after 8
            ```java
            HttpClient client = HttpClient.newHttpClient();
            HttpRequest req = HttpRequest.newBuilder(URI.create("https://example.com/status")).build();
            HttpResponse<String> res = client.send(req, HttpResponse.BodyHandlers.ofString());
            // client.sendAsync(req, ...) returns a CompletableFuture instead
            ```

            - `java.net.http.HttpClient` supports HTTP/2 and async calls, replacing `HttpURLConnection` for new code.
            - String: `isBlank()`, `strip()` (Unicode-aware `trim`), `lines()`, `repeat(n)`. `Files.readString`/`writeString`, `Predicate.not`, `Optional.isEmpty`.
            - `java Hello.java` runs a single source file without `javac`.
            - Removed (JEP 320): JAXB (`javax.xml.bind`), JAX-WS, JavaBeans Activation, CORBA, Common Annotations. JavaFX now ships separately.

            ### What "upgrading from Java 8" really involves
            | Breaks | Typical symptom | Fix |
            |---|---|---|
            | Removed Java EE modules | `ClassNotFoundException: javax.xml.bind.JAXBException` | add the Jakarta library as a dependency |
            | Reflection into JDK internals (encapsulated by default since 16, strictly since 17) | `InaccessibleObjectException` | upgrade the library; `--add-opens` only as a stop-gap |
            | Old libraries (Lombok, Mockito, ByteBuddy, ASM) | build or test failures on new class-file versions | upgrade them |
            | Old JVM flags | `Unrecognized VM option 'MaxPermSize=256m'`, CMS removed in 14 | delete them; GC logs use `-Xlog:gc*` |
            | Code parsing `java.version` as `1.8` | wrong version checks | use `Runtime.version().feature()` |
            | Spring Boot 3 | needs Java 17 and the `javax` → `jakarta` rename | migrate packages |

            Do it in steps: compile and test on the new JDK with `--release` set, run the test suite, then raise the target. Your own business logic rarely changes; dependencies and start-up flags do.

            ### The interview answer to "what changed in Java 8?"
            Lambdas and functional interfaces, method references, streams, `Optional`, `java.time`, default and static interface methods, `CompletableFuture`, Metaspace replacing PermGen, and `HashMap` tree bins. A strong answer adds why: functional style for collections, and default methods so old interfaces could grow without breaking implementers.

            Use it when: reading code from any Indian bank or service company (much of it still targets 8 or 11), and when an interviewer asks you to date a feature.
        """),
        interview=[
            card("What changed in Java 8?",
                 "Lambdas, method references and functional interfaces; the Stream API; Optional; java.time; default and static interface methods; CompletableFuture. Under the hood, Metaspace replaced PermGen and HashMap buckets can become trees under heavy collisions.",
                 twists=["Which Java 8 feature exists mainly so that old interfaces like Collection could gain new methods?",
                         "Name one Java 8 change that is in the JVM, not the language."]),
            card("Why were default methods added, and what happens when two interfaces give the same default?",
                 "So interfaces could evolve (Collection.stream(), Iterable.forEach) without breaking existing implementations. If two unrelated interfaces provide the same default, the class must override it and can call one with X.super.m(). A method inherited from a class always wins over a default.",
                 twists=["A class extends Base (which has pay()) and implements Upi (default pay()). Which pay() runs?"], trap=True),
            card("Does `var` make Java dynamically typed?",
                 "No. The compiler infers one static type from the initialiser and fixes it. `var x = 5; x = \"hi\";` doesn't compile. var only works for local variables with an initialiser, loop variables and lambda parameters.",
                 twists=["What type does `var list = new ArrayList<>();` get?", "Is `var var = 1;` legal?"], trap=True),
            card("Your team must move a Java 8 service to Java 21. What breaks first?",
                 "Usually not the business code: removed Java EE modules (JAXB, JAX-WS), libraries that reflect into JDK internals (blocked since 16/17), old versions of Lombok, Mockito or ByteBuddy, removed JVM flags such as MaxPermSize or CMS, and Spring Boot 3's javax-to-jakarta rename.",
                 twists=["After the upgrade the service fails at start-up with `Unrecognized VM option`. Where do you look?"]),
            card("What problem does the module system solve, and do you need module-info.java?",
                 "It gives strong encapsulation (unexported packages are hidden, even from reflection) and reliable configuration (missing modules fail at start-up), and lets jlink build small runtimes. Applications can stay on the classpath in the unnamed module; most do.",
                 twists=["Why did many libraries break on Java 16/17 even though apps don't use modules?"]),
            card("What did Java 11 bring that you use day to day?",
                 "The standard HttpClient (HTTP/2, sync and async), String.isBlank/strip/lines/repeat, Files.readString and writeString, var in lambda parameters, and single-file `java Hello.java` launch. It was also the LTS most companies moved to after 8.",
                 twists=["What's the difference between `trim()` and `strip()`?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        System.out.println(new Kiosk().pay());
                        System.out.println(new Counter().pay());
                    }
                }
                interface Upi { default String pay() { return "UPI"; } }
                interface Card { default String pay() { return "Card"; } }
                class Kiosk implements Upi, Card {
                    public String pay() { return Card.super.pay() + "+" + Upi.super.pay(); }
                }
                class Till { public String pay() { return "Till"; } }
                class Counter extends Till implements Upi { }
                """, ["Card+UPI\nTill", "UPI+Card\nUPI", "Card+UPI\nUPI", "Error: CompileError"], 0,
                    "Kiosk picks both defaults explicitly in its own order. Counter inherits pay() from the class Till, and a class method always beats an interface default."),
            predict("""
                var list = new ArrayList<>();
                list.add(1);
                list.add("IRCTC");
                System.out.println(list);
                """, ["[1, IRCTC]", "Error: CompileError", "Error: ClassCastException", "[1]"], 0,
                    "With an empty diamond and `var`, the inferred type is `ArrayList<Object>`, so both adds compile. That's why `var` with `<>` is a code smell."),
            predict("""
                var count = 10;
                count = "ten";
                System.out.println(count);
                """, ["Error: CompileError", "ten", "10", "Error: ClassCastException"], 0,
                    "`var` infers `int` once, at compile time. Assigning a String later is a type error."),
            predict("""
                List<String> stops = List.of("Pune", "Lonavala");
                System.out.println(stops.size());
                stops.add("Mumbai");
                """, ["2\nError: UnsupportedOperationException", "3", "2\n3", "Error: CompileError"], 0,
                    "`List.of` returns an unmodifiable list. The call compiles (it's a List) but throws at run time."),
            predict("""
                System.out.println("  chai  ".strip() + "|" + "ab".repeat(3));
                System.out.println("   ".isBlank() + " " + "   ".isEmpty());
                System.out.println("a\\nb\\nc".lines().count());
                """, ["chai|ababab\ntrue false\n3", "chai|ababab\ntrue true\n3", "  chai  |ababab\ntrue false\n1", "chai|ab3\ntrue false\n3"], 0,
                    "Java 11 String methods: strip removes surrounding whitespace, repeat copies, isBlank ignores whitespace while isEmpty checks length 0, lines splits on line breaks."),
            predict("""
                var due = java.time.LocalDate.of(2024, 1, 31).plusMonths(1);
                System.out.println(due);
                """, ["2024-02-29", "2024-03-02", "2024-02-31", "Error: DateTimeException"], 0,
                    "java.time clamps to the last valid day of the month; 2024 is a leap year, so it's 29 February."),
            predict("""
                String city = null;
                String shown = Optional.ofNullable(city).map(String::toUpperCase).orElse("GUEST");
                System.out.println(shown);
                """, ["GUEST", "null", "Error: NullPointerException", "NULL"], 0,
                    "ofNullable(null) is empty, map is skipped, and orElse supplies the fallback. `Optional.of(null)` would have thrown."),
            concept("Which of these was NOT added in Java 8?",
                    ["`var` for local variables", "Default methods in interfaces", "`java.time`", "`Optional`"], 0,
                    "`var` arrived in Java 10. The other three are Java 8."),
            review("An AI wrote this date helper for a busy Spring service. What's wrong?", """
                public class Dates {
                    private static final SimpleDateFormat FMT = new SimpleDateFormat("dd-MM-yyyy");

                    public static String show(Date d) {
                        return FMT.format(d);
                    }
                }
                """, ["Line 2: SimpleDateFormat is not thread-safe, so concurrent requests can corrupt dates; use java.time's DateTimeFormatter",
                      "Line 2: the pattern should be DD-mm-YYYY", "Line 4: static methods can't be called from Spring beans", "Nothing is wrong"], 0,
                   "SimpleDateFormat keeps mutable state. A shared static instance gives wrong dates under load. `DateTimeFormatter.ofPattern(\"dd-MM-yyyy\")` with `LocalDate` is immutable and safe to share."),
            scenario("After moving a Java 8 billing service to Java 17, start-up fails with `ClassNotFoundException: javax.xml.bind.JAXBException`. What's the fix?",
                     ["Add JAXB (Jakarta XML Binding) as a library dependency; it was removed from the JDK in Java 11",
                      "Add `--add-opens java.base/java.lang=ALL-UNNAMED`", "Switch the garbage collector back to Parallel GC", "Downgrade only the JRE to 8"], 0,
                     "JEP 320 removed the Java EE modules (JAXB, JAX-WS, JAF, CORBA) in Java 11. They now come from Maven like any other library."),
            fill("Fill in the blank so blank or whitespace-only entries are dropped and it prints `[UPI, IRCTC]`.", """
                List<String> raw = List.of("UPI", "  ", "", "IRCTC");
                List<String> clean = raw.stream().filter(Predicate.not(String::____)).toList();
                System.out.println(clean);
                """, ["isBlank", "isEmpty", "strip", "trim"], 0,
                 "`isBlank` (Java 11) is true for empty and whitespace-only strings. `isEmpty` keeps the `\"  \"` entry, and strip/trim return a String, not a boolean.",
                 expect="[UPI, IRCTC]"),
            order("Put the lines in order so it prints `HWH,MAS`.", [
                "var codes = List.of(\"NDLS\", \"MAS\", \"HWH\");",
                "var picked = codes.stream().filter(c -> c.length() == 3).sorted().toList();",
                "System.out.println(String.join(\",\", picked));",
            ], "Declare, build the stream pipeline, then print. sorted() orders HWH before MAS.", expect="HWH,MAS"),
        ],
        hook=hook(
            "Java 8 was the year the old shop got UPI. The counter still works the same way, but everyone now pays with a tap (lambdas), the queue moves itself (streams), and \"no change\" is a printed slip (Optional), not a shrug (null).",
            "8 = lambdas, streams, Optional, java.time, default methods. 9 = modules, 10 = var, 11 = HttpClient.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/migrate/index.html",
    ),
    topic(
        "java-mod-17-21", "Java 17 to 21: records, sealed types, patterns", "interview", 3, 6, 35,
        covers=[
            "The road from 11 to 17: switch expressions (14), text blocks (15), records and instanceof patterns (16), sealed classes (17)",
            "Records: canonical and compact constructors, accessors, shallow immutability, what you can't add",
            "Sealed classes and interfaces: permits, and final / sealed / non-sealed subclasses",
            "Text blocks: incidental indentation, the trailing newline, \\ and \\s escapes",
            "Pattern matching for instanceof (flow scoping) and for switch: guards with when, case null, dominance, exhaustiveness",
            "Record patterns and nested deconstruction (21)",
            "Sequenced collections: getFirst, getLast, addFirst, reversed, putFirst (21)",
            "Virtual threads: what they speed up, pinning in 21, never pool them",
            "What's after 21: string templates withdrawn, unnamed variables, stream gatherers",
        ],
        brief=md("""
            - **Java 17 and 21 are LTS**; Spring Boot 3 needs 17+.
            - **Records (16):** `record Seat(String coach, int no) {}` is a final class with final fields, accessors `no()`, `equals`, `hashCode`, `toString`. Validate in a **compact constructor**. Immutability is shallow.
            - **Sealed types (17):** `sealed interface Payment permits Upi, Card` fixes the subtypes; each is `final`, `sealed` or `non-sealed`.
            - **Text blocks (15):** `\"\"\"` multi-line strings; the closing quotes set the stripped margin.
            - **Patterns:** `if (o instanceof String s)` (16); `switch` with type and **record patterns**, `when` guards and `case null` (21). A switch over a sealed type needs no `default`.
            - **Sequenced collections (21):** `getFirst()`, `getLast()`, `reversed()` on lists, deques, `LinkedHashSet`, `LinkedHashMap`.
            - **Virtual threads (21):** cheap threads for blocking I/O, not for CPU work.
            - **Trap:** string templates (`STR."..."`) were a preview in 21 and 22 and then withdrawn. They are not in Java.
        """),
        deep=md('''
            ### From 11 to 17
            | Version | Final feature |
            |---|---|
            | 14 | switch expressions (`case X ->`, `yield`), helpful NullPointerException messages |
            | 15 | text blocks |
            | 16 | records, pattern matching for `instanceof`, `Stream.toList()` |
            | 17 (LTS) | sealed classes, JDK internals strongly encapsulated |

            ### Records
            ```java
            record Amount(long paise, String currency) {
                Amount {                                   // compact constructor
                    if (paise < 0) throw new IllegalArgumentException("negative");
                    currency = currency.toUpperCase();     // reassign the parameter, not the field
                }
                static Amount inr(long p) { return new Amount(p, "inr"); }
                String rupees() { return paise / 100 + "." + String.format("%02d", paise % 100); }
            }
            // Amount.inr(12345) prints Amount[paise=12345, currency=INR]; rupees() is "123.45"
            ```

            A record is a **final** class that extends `java.lang.Record`. You get private final fields, one public accessor per component (`paise()`, not `getPaise()`), the canonical constructor, and `equals`/`hashCode`/`toString` built from all components. You may add static fields, static and instance methods, extra constructors that call `this(...)`, and interfaces. You may not add instance fields or extend another class. Fields are assigned at the end of the compact constructor.

            Immutability is **shallow**: a `List` component can still be changed through the original list. Copy it with `List.copyOf` in the compact constructor. An array component is worse: `equals` compares arrays by reference.

            ### Sealed types plus switch: closed hierarchies
            ```java
            sealed interface Payment permits Upi, Card, Cash {}
            record Upi(String vpa, long paise) implements Payment {}
            record Card(long paise, boolean intl) implements Payment {}
            record Cash(long paise) implements Payment {}

            static long fee(Payment p) {
                return switch (p) {
                    case Upi u -> 0;
                    case Card(long amt, boolean intl) when intl -> amt * 3 / 100;
                    case Card c -> c.paise() / 100;
                    case Cash c -> 5;
                };                                   // no default: the compiler knows the list
            }
            ```

            Permitted subtypes must live in the same module (the same package on the classpath); `permits` can be left out when they are in the same file. Each must say `final`, `sealed` or `non-sealed` (records and enums are implicitly final). Add `record Wallet(...) implements Payment` and every `switch` without a `default` stops compiling. That is the feature: the compiler finds every place that must handle the new case. A lazy `default ->` throws that safety away.

            ### Pattern matching rules
            - `instanceof` patterns use **flow scoping**: after `if (!(o instanceof String s)) return;`, `s` is in scope below.
            - **Dominance:** `case CharSequence cs` before `case String s` is a compile error, because the second can never match. Put specific cases first, and guarded cases before the unguarded case of the same type.
            - **Null:** a `switch` on `null` throws `NullPointerException` unless it has `case null` (or `case null, default ->`).
            - **Exhaustiveness:** a switch that uses patterns must cover every value, through a sealed hierarchy, an enum or `default`.

            ### Record patterns (21)
            They deconstruct and can nest: `if (o instanceof Trip(Station(var from), Station(var to)))` binds `from` and `to` in one step. `var` infers each component's type.

            ### Text blocks
            The closing `"""` sets the margin: the common indentation is stripped. If it sits on its own line, the string ends with `\\n`. A `\\` at the end of a line joins lines; `\\s` keeps a trailing space.

            ### Sequenced collections (21)
            `SequencedCollection` gave one API for "has an order": `getFirst`, `getLast`, `addFirst`, `addLast`, `removeFirst`, `removeLast`, `reversed()` (a view, not a copy). `SequencedMap` adds `firstEntry`, `lastEntry`, `pollFirstEntry`, `putFirst`, `putLast`. Before 21, the last element of a `LinkedHashSet` needed a full iteration. Calling `addFirst` on an unmodifiable list still throws.

            ### Virtual threads (21)
            ```java
            try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
                for (String pnr : pnrs) ex.submit(() -> irctcStatus(pnr));   // 10,000 blocking calls, fine
            }   // close() waits for all tasks
            ```

            A virtual thread is a `Thread` scheduled by the JVM onto a few carrier threads. When it blocks on I/O it unmounts, so the carrier runs another one. Rules:
            - They help **throughput of blocking work** (HTTP, JDBC, files). A single request is not faster, and CPU-bound work gains nothing.
            - **Never pool them.** Create one per task; limit a scarce resource with a `Semaphore` or the connection pool.
            - In Java 21, blocking inside `synchronized` **pins** the carrier. Use `ReentrantLock` on hot paths. Java 24 (JEP 491) removed that pinning.
            - Millions of threads means millions of `ThreadLocal` copies; keep them small.
            - Spring Boot 3.2+: `spring.threads.virtual.enabled=true`.

            ### Previews in 21 and what came next
            Java 21 also previewed string templates, unnamed variables, unnamed classes, scoped values and structured concurrency. String templates were **withdrawn** in 23 for a redesign. Unnamed variables (`_`) became final in 22 and stream gatherers in 24; the next topic covers them.

            Use it when: modelling a fixed set of cases (payment types, order states, AST nodes), writing DTOs and value objects, and answering "what's new since 11?"
        '''),
        interview=[
            card("What does a record give you, and what can't it do?",
                 "A final class with private final fields, a canonical constructor, accessors named after the components, and equals/hashCode/toString over all components. It can add methods, static members, extra constructors and interfaces, but no instance fields and no superclass. Its immutability is shallow.",
                 twists=["A record has a `List<String>` component. Is it immutable? How do you make it so?",
                         "Two records hold equal `int[]` arrays. Are the records equal?"], trap=True),
            card("Why combine sealed interfaces with switch, and why avoid `default` there?",
                 "Sealed types give the compiler the full list of subtypes, so a pattern switch is checked for exhaustiveness. Adding a subtype then breaks every switch that doesn't handle it, at compile time. A `default` branch silences that check and turns a compile error into a runtime bug.",
                 twists=["A teammate adds `record Wallet(...) implements Payment`. Which code breaks, and is that good?",
                         "What three modifiers can a permitted subclass have?"]),
            card("Is this legal? `if (!(o instanceof String s)) return; System.out.println(s.length());`",
                 "Yes. Pattern variables use flow scoping: `s` is definitely assigned wherever the match is known to be true, which includes the code after an early return on the negated test.",
                 twists=["Why does `if (o instanceof String s || s.isEmpty())` not compile?"], trap=True),
            card("What are virtual threads and when would you not use them?",
                 "Lightweight threads managed by the JVM and mounted on a small pool of carrier threads; a blocked virtual thread unmounts. They raise throughput for blocking I/O. They don't help CPU-bound work, shouldn't be pooled, and in Java 21 they pin the carrier when they block inside `synchronized`.",
                 twists=["Will switching to virtual threads make one slow API call faster?",
                         "Your service uses 10 DB connections. You move to virtual threads. Does DB throughput go up?"], trap=True),
            card("What happens when you switch on a null reference?",
                 "Without a `case null` label, it throws NullPointerException, as switch always has. From Java 21 you can add `case null ->` or `case null, default ->` to handle it.",
                 twists=["Does a `default` branch catch null?"], trap=True),
            card("Are string templates part of Java 21?",
                 "Only as a preview (with `--enable-preview`) in 21 and 22. They were withdrawn in Java 23 and are not in the language. Use `formatted`, `String.format` or a builder.",
                 twists=["What did `STR.\"Hi \\{name}\"` mean, and can you ship it?"], trap=True),
        ],
        checks=[
            predict("""
                public class Main {
                    record Seat(String coach, int no) {}
                    public static void main(String[] args) {
                        var a = new Seat("S4", 32);
                        var b = new Seat("S4", 32);
                        System.out.println(a);
                        System.out.println(a.equals(b) + " " + (a == b));
                    }
                }
                """, ["Seat[coach=S4, no=32]\ntrue false", "Seat@1b6d3586\nfalse false", "Seat(coach=S4, no=32)\ntrue true", "Seat[coach=S4, no=32]\ntrue true"], 0,
                    "Records generate `toString` as `Name[comp=value, ...]` and value-based `equals`. `==` still compares references, and these are two objects."),
            predict("""
                public class Main {
                    record Amount(long paise) {
                        Amount {
                            if (paise < 0) throw new IllegalArgumentException("negative");
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Amount(500).paise());
                        System.out.println(new Amount(-1).paise());
                    }
                }
                """, ["500\nError: IllegalArgumentException", "500\n-1", "Error: CompileError", "500\n0"], 0,
                    "The compact constructor runs on every construction, before the fields are assigned. The second call throws before anything is printed for it."),
            predict("""
                import java.util.*;

                public class Main {
                    sealed interface Payment permits Upi, Card, Cash {}
                    record Upi(String vpa, long paise) implements Payment {}
                    record Card(long paise, boolean intl) implements Payment {}
                    record Cash(long paise) implements Payment {}

                    static long fee(Payment p) {
                        return switch (p) {
                            case Upi u -> 0;
                            case Card(long amt, boolean intl) when intl -> amt * 3 / 100;
                            case Card c -> c.paise() / 100;
                            case Cash c -> 5;
                        };
                    }

                    public static void main(String[] args) {
                        List<Payment> ps = List.of(new Upi("a@okaxis", 10000), new Card(10000, true),
                                                   new Card(10000, false), new Cash(10000));
                        StringBuilder sb = new StringBuilder();
                        for (Payment p : ps) sb.append(fee(p)).append(' ');
                        System.out.println(sb.toString().trim());
                    }
                }
                """, ["0 300 100 5", "0 100 100 5", "0 300 300 5", "Error: CompileError"], 0,
                    "The guarded Card case matches only international cards (3%). Other cards fall to the unguarded `case Card c` (1%). No default is needed because Payment is sealed."),
            predict("""
                Object o = "UPI";
                String s = switch (o) {
                    case CharSequence cs -> "text";
                    case String str -> "string";
                    default -> "other";
                };
                System.out.println(s);
                """, ["Error: CompileError", "text", "string", "other"], 0,
                    "`case String` is dominated by `case CharSequence`: every String is a CharSequence, so the second label could never match. The compiler rejects it."),
            predict("""
                var overs = new ArrayList<>(List.of(4, 6, 1, 0));
                overs.addFirst(2);
                System.out.println(overs.getFirst() + " " + overs.getLast());
                System.out.println(overs.reversed());
                var m = new LinkedHashMap<String, Integer>();
                m.put("Rohit", 45);
                m.put("Virat", 82);
                m.putFirst("Gill", 12);
                System.out.println(m.firstEntry() + " " + m.lastEntry().getKey());
                """, ["2 0\n[0, 1, 6, 4, 2]\nGill=12 Virat", "4 0\n[0, 1, 6, 4]\nRohit=45 Virat", "2 0\n[2, 4, 6, 1, 0]\nGill=12 Virat", "Error: CompileError"], 0,
                    "Java 21's sequenced methods: addFirst inserts at index 0, reversed() is a reversed view, and putFirst on a LinkedHashMap puts the entry at the front."),
            predict('''
                String t = """
                    Train: 12951
                      Coach: B2
                    """;
                System.out.print(t.lines().count() + "|" + t);
                ''', ["2|Train: 12951\n  Coach: B2", "3|Train: 12951\n  Coach: B2", "2|    Train: 12951\n      Coach: B2", "2|Train: 12951\nCoach: B2"], 0,
                    "The closing quotes set the margin, so four spaces are stripped from every line and the extra two on the Coach line stay. The string ends with one newline, giving two lines."),
            concept("Which of these can you NOT put inside a record?",
                    ["A private instance field that isn't a component", "A static factory method", "An instance method", "An `implements Comparable<...>` clause"], 0,
                    "A record's state is exactly its components. Static fields, methods and interfaces are fine; extra instance fields and `extends` are not."),
            review("An AI wrote this to check the live status of 10,000 bank UPI endpoints (each call blocks on HTTP for about a second). What's the main problem?", """
                ExecutorService pool = Executors.newFixedThreadPool(10_000);
                for (String bank : banks) {
                    pool.submit(() -> checkStatus(bank));
                }
                pool.shutdown();
                """, ["Line 1: 10,000 platform threads cost gigabytes of stack and OS scheduling; use Executors.newVirtualThreadPerTaskExecutor()",
                      "Line 3: lambdas can't capture the loop variable `bank`", "Line 5: shutdown() cancels the running tasks", "Nothing is wrong"], 0,
                   "Each platform thread is an OS thread with its own stack. Virtual threads are made for exactly this: many tasks that mostly wait. (shutdown() lets submitted tasks finish; the enhanced-for variable is effectively final.)"),
            review("An AI wrote this cache key for match scorecards. Lookups never hit. Why?", """
                record Scorecard(String team, int[] runs) {}

                Set<Scorecard> seen = new HashSet<>();
                seen.add(new Scorecard("IND", new int[]{4, 6, 1}));
                boolean hit = seen.contains(new Scorecard("IND", new int[]{4, 6, 1}));
                """, ["Line 1: a record's equals and hashCode use the array's identity, so equal contents are different keys; use List<Integer> or override both",
                      "Line 3: records can't be stored in a HashSet", "Line 4: arrays can't be record components", "Nothing is wrong"], 0,
                   "Generated equals compares each component with its own equals, and arrays inherit Object.equals (reference identity). Use an immutable List, or override equals/hashCode with Arrays.equals and Arrays.hashCode."),
            scenario("A Spring Boot 3.2 order service on Java 21 has a HikariCP pool of 10 connections. You enable virtual threads expecting more orders per second, but throughput stays flat. What's going on?", [
                "Every request still waits for one of 10 DB connections; virtual threads remove thread limits, not the connection limit",
                "Virtual threads are slower than platform threads", "Spring ignores the setting unless you also enable preview features",
                "HikariCP doesn't work with virtual threads at all"], 0,
                "Virtual threads lift the cap on concurrent waiting requests. If the bottleneck is a pool of 10 connections (or the database itself), more threads just queue for them."),
            fill("Fill in the blank so only international cards are charged 3% and it prints `300 100`.", """
                public class Main {
                    record Card(long paise, boolean intl) {}
                    static long fee(Card c) {
                        return switch (c) {
                            case Card(long amt, boolean intl) ____ intl -> amt * 3 / 100;
                            case Card k -> k.paise() / 100;
                        };
                    }
                    public static void main(String[] args) {
                        System.out.println(fee(new Card(10000, true)) + " " + fee(new Card(10000, false)));
                    }
                }
                """, ["when", "if", "&&", "where"], 0,
                 "A guard on a case label is written with the contextual keyword `when`.", expect="300 100"),
            order("Put the lines in order so it prints `452 group of 3`.", [
                "record Booking(String pnr, int seats) {}",
                "Object o = new Booking(\"4521873390\", 3);",
                "if (o instanceof Booking(String pnr, int seats) && seats > 2) {",
                "    System.out.println(pnr.substring(0, 3) + \" group of \" + seats);",
                "}",
            ], "A local record must be declared before it is used. The record pattern deconstructs `o` and binds pnr and seats, which the && condition can already use.",
                  expect="452 group of 3"),
        ],
        hook=hook(
            "Think of a railway reservation chart. A record is the printed ticket: fixed fields, nobody edits it. A sealed type is the list of coach classes the railway runs, SL, 3A, 2A, 1A and nothing else, so the ticket checker's rulebook can cover every class and gets reprinted when a new one is added.",
            "Records hold data, sealed types close the list, pattern switch handles every case. Virtual threads are for waiting, not computing.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/language/java-language-changes-release.html",
    ),
    topic(
        "java-mod-next", "After Java 21: features in Java 22 to 25", "mastery", 1, 5, 30,
        covers=[
            "Unnamed variables and patterns with `_` (final in 22)",
            "The Foreign Function and Memory API: Arena, MemorySegment, downcalls, replacing JNI (final in 22)",
            "Stream gatherers: gather(), windowFixed, windowSliding, fold, scan, mapConcurrent (final in 24)",
            "Scoped values (final in 25) and structured concurrency (still a preview)",
            "Compact source files, instance main methods and java.lang.IO (final in 25)",
            "Other changes worth naming: multi-file source launch (22), module imports and flexible constructor bodies (25), Java 25 as the next LTS",
            "How to follow preview and incubator features safely",
        ],
        brief=md("""
            - **Java 25 (September 2025) is the LTS after 21.** Releases still come every six months; the next LTS is 29.
            - **Unnamed variables (22):** `_` for things you must declare but never use: `catch (NumberFormatException _)`, `case Card(var amt, _)`, `(k, _) -> k`.
            - **FFM API (22):** call C functions and manage off-heap memory with `Linker`, `Arena` and `MemorySegment`, without JNI glue code.
            - **Stream gatherers (24):** `stream.gather(...)` adds custom intermediate steps; built-ins include `windowFixed`, `windowSliding`, `fold`, `scan`, `mapConcurrent`.
            - **Scoped values (25):** immutable per-call context, a safer `ThreadLocal`. **Structured concurrency** is still a preview.
            - **Compact source files (25):** a file with just `void main() { IO.println("hi"); }` runs with `java Hello.java`.
            - Preview features need `--enable-preview` at compile and run time and can change or vanish.
            - **Trap:** `_` is not a variable you can read. `System.out.println(_)` never compiles.
        """),
        deep=md('''
            ### Unnamed variables and patterns (22)
            `_` marks a declaration whose value you will never use. It documents intent and silences "unused" warnings.

            ```java
            try { qty = Integer.parseInt(input); } catch (NumberFormatException _) { qty = 1; }
            for (var _ : tickets) count++;
            map.forEach((pnr, _) -> System.out.println(pnr));
            switch (payment) {
                case Card(var amt, _) -> charge(amt);     // ignore the intl flag
                case Upi _, Cash _   -> charge(0);        // several patterns, no bindings
            }
            ```

            Allowed for locals, try-with-resources, loop variables, catch parameters, lambda parameters and pattern components. Not for fields or method parameters. You can declare several `_` in one scope, and you can never read one. In Java 9-21, `_` was a reserved keyword, so the same code fails there.

            ### Foreign Function and Memory API (22)
            JNI needed C glue code, a header generator and great care. FFM does it in Java:

            ```java
            Linker linker = Linker.nativeLinker();
            MethodHandle strlen = linker.downcallHandle(
                    linker.defaultLookup().find("strlen").orElseThrow(),
                    FunctionDescriptor.of(ValueLayout.JAVA_LONG, ValueLayout.ADDRESS));
            try (Arena arena = Arena.ofConfined()) {
                MemorySegment s = arena.allocateFrom("LogicForge");   // C string, off-heap
                long n = (long) strlen.invokeExact(s);                 // 10
            }                                                          // memory freed here
            ```

            - An **`Arena`** owns memory and frees it when closed. `ofConfined` is single-thread, `ofShared` multi-thread, `ofAuto` GC-managed, `global` never freed.
            - A **`MemorySegment`** is bounds-checked and lifetime-checked: reading past the end or after close throws instead of corrupting memory.
            - Native access is "restricted": run with `--enable-native-access=ALL-UNNAMED` (or a module name) or you get a warning, which later releases plan to make an error.
            - `jextract` generates bindings from a C header. Quant shops, ML runtimes and database drivers use this to reach C and C++ libraries.

            ### Stream gatherers (24)
            Streams had a fixed set of intermediate steps. `gather` lets you add your own, and `java.util.stream.Gatherers` ships the common ones:

            ```java
            List.of(1, 4, 0, 6, 2, 1, 4).stream().gather(Gatherers.windowFixed(3)).toList();
            // [[1, 4, 0], [6, 2, 1], [4]]        overs of three balls; the last window is partial
            Stream.of(4, 6, 1, 0).gather(Gatherers.windowSliding(2)).toList();
            // [[4, 6], [6, 1], [1, 0]]
            Stream.of(4, 0, 6).gather(Gatherers.scan(() -> 0, Integer::sum)).toList();
            // [4, 4, 10]                        running score
            urls.stream().gather(Gatherers.mapConcurrent(20, this::fetch)).toList();
            // up to 20 calls at once on virtual threads, results kept in order
            ```

            `fold` gives one final result, like `reduce` but with a different result type. A custom `Gatherer` has an initializer (state), an integrator (per element; it can stop early), an optional combiner (parallel) and a finisher (flush state at the end).

            ### Scoped values and structured concurrency
            ```java
            static final ScopedValue<String> USER = ScopedValue.newInstance();

            ScopedValue.where(USER, "harsh").run(() -> service.placeOrder());
            // anywhere inside placeOrder(): USER.get() is "harsh"; after run() returns, it is unbound
            ```

            Compared with `ThreadLocal`: the value is immutable, it is bound only for the duration of `run`/`call` (no forgotten `remove()`), and child threads in a structured scope share it cheaply, which matters with millions of virtual threads. Final in **25**.

            **Structured concurrency** treats a group of subtasks as one unit: fork them in a `StructuredTaskScope`, `join()`, and if one fails the others are cancelled. It was redesigned in 25 (`StructuredTaskScope.open()` with joiners) and is still a preview there; don't build production code on it yet.

            ### Compact source files and instance main (25)
            ```java
            // Hello.java: the whole file
            void main() {
                String name = IO.readln("Name? ");
                IO.println("Namaste, " + name);
            }
            ```

            No class, no `static`, no `String[] args`. The file becomes an implicit class, all of `java.base` is imported, and `java.lang.IO` gives simple console I/O. It is for beginners and scripts; any class may also use an instance `main`.

            ### Other changes worth naming
            | Version | Change |
            |---|---|
            | 22 | `java` can launch a program spread over several source files |
            | 23 | Markdown in doc comments (`///`); ZGC is generational by default |
            | 24 | `synchronized` no longer pins virtual threads; Security Manager permanently disabled; Class-File API |
            | 25 | `import module java.sql;`; statements before `super(...)` in constructors; compact object headers as an option |

            ### Following preview features safely
            - A JEP moves through **preview** (language and JVM features) or an **incubator module** (APIs, such as the Vector API in `jdk.incubator.vector`) before it is final. Each round may change it.
            - Preview code needs `--enable-preview --release N` to compile and `--enable-preview` to run, and its class files run only on that exact feature release.
            - Never ship previews in a library or long-lived service. String templates were previewed twice and then withdrawn.
            - Track the JEP pages and release notes; try previews in a side branch or a scratch file.

            Use it when: an interviewer asks "what's new after 21?", when you choose between 21 and 25 for a new service, or when Java must call native code.
        '''),
        interview=[
            card("What's new in Java since 21 that you'd actually use?",
                 "Unnamed variables with `_` (22), the FFM API for native code and off-heap memory (22), stream gatherers (24), virtual threads that no longer pin in `synchronized` (24), and in the Java 25 LTS scoped values, compact source files with instance main, module imports and flexible constructor bodies.",
                 twists=["Which of these is still a preview in 25: scoped values or structured concurrency?",
                         "Why might a team on Java 21 upgrade to 25 for virtual threads alone?"]),
            card("Why replace JNI with the FFM API?",
                 "JNI needs C glue code compiled per platform and crashes the JVM on mistakes. FFM describes native functions and memory in Java with bounds- and lifetime-checked segments owned by arenas, and jextract can generate the bindings from headers.",
                 twists=["What happens if you read a MemorySegment after its confined arena is closed?",
                         "Which flag stops the restricted-method warning?"]),
            card("What problem do stream gatherers solve?",
                 "Streams had no way to add custom intermediate operations, so windowing, running totals or stateful de-duplication needed collectors or loops that broke laziness. `gather` takes a Gatherer with its own state, can stop early, and keeps the pipeline lazy.",
                 twists=["What does `windowFixed(3)` give for seven elements?",
                         "How is `mapConcurrent` different from `parallel().map(...)`?"]),
            card("How is a ScopedValue different from a ThreadLocal?",
                 "A scoped value is immutable and bound only for the extent of a `run`/`call`, so there's nothing to `remove()` and no leak into pooled threads. It is cheap to share with child tasks in a structured scope. A ThreadLocal is mutable, lives until removed, and is copied into each inheriting thread.",
                 twists=["What does `USER.get()` do outside any binding?"], trap=True),
            card("Can you use `_` as a variable name?",
                 "Not as a readable variable. Since Java 9 it was a keyword; since Java 22 it declares an unnamed variable or pattern that can never be referenced. It works for locals, catch and lambda parameters and pattern components, but not fields or method parameters.",
                 twists=["Is it legal to declare two `_` variables in the same block?"], trap=True),
            card("Your team wants to use a preview feature in a shared library. What do you say?",
                 "No. Preview classes need --enable-preview and run only on the exact JDK feature release that compiled them, and the feature may change or be withdrawn, as string templates were. Try it in a scratch branch and wait for the final version.",
                 twists=["The library compiles with --enable-preview on JDK 25. What happens to a user on JDK 26?"]),
        ],
        checks=[
            predict("""
                int _ = 5;
                System.out.println(_);
                """, ["Error: CompileError", "5", "_", "0"], 0,
                    "An unnamed variable can never be read, so this fails on Java 22+. On Java 9-21 `_` is a reserved keyword and the declaration fails too."),
            predict("""
                List<Integer> balls = List.of(1, 4, 0, 6, 2, 1, 4);
                List<List<Integer>> overs = new ArrayList<>();
                for (int i = 0; i < balls.size(); i += 3)
                    overs.add(balls.subList(i, Math.min(i + 3, balls.size())));
                System.out.println(overs);
                """, ["[[1, 4, 0], [6, 2, 1], [4]]", "[[1, 4, 0], [6, 2, 1]]", "[[1, 4, 0], [4, 0, 6], [0, 6, 2]]", "Error: IndexOutOfBoundsException"], 0,
                    "This is the hand-written version of `gather(Gatherers.windowFixed(3))`. Both keep the last, shorter window; Math.min stops subList from running past the end.",
                    prompt="Before Java 24 you chunked a list by hand. What does this print? (Gatherers.windowFixed(3) gives the same.)"),
            concept("Which of these was still a preview feature in JDK 25?",
                    ["Structured concurrency", "Scoped values", "Stream gatherers", "The Foreign Function and Memory API"], 0,
                    "Scoped values became final in 25, gatherers in 24 and FFM in 22. Structured concurrency got a redesigned API in 25 but stayed a preview."),
            concept("In Java 22+, where can you NOT use `_` as an unnamed variable?",
                    ["As a method parameter", "As a catch parameter", "As an enhanced-for loop variable", "As a lambda parameter"], 0,
                    "Unnamed variables cover locals, loop variables, catch and lambda parameters, resources and pattern components. Method parameters are part of the method's signature and must be named."),
            concept("A file `Hello.java` contains only `void main() { IO.println(\"hi\"); }`. What does `java Hello.java` need on JDK 25?",
                    ["Nothing extra; compact source files and instance main are final in 25", "`--enable-preview`", "A `public class Hello` wrapper", "`static` on main"], 0,
                    "JEP 512 made compact source files and instance main methods final in Java 25, with java.lang.IO for console I/O. In 21 to 24 this was a preview."),
            review("An AI wrote this FFM helper (Java 22+). What goes wrong when the caller uses the result?", """
                static MemorySegment greeting() {
                    try (Arena arena = Arena.ofConfined()) {
                        return arena.allocateFrom("Namaste");
                    }
                }
                // caller: System.out.println(greeting().getString(0));
                """, ["Line 2-4: the arena closes on return and frees the segment, so getString throws IllegalStateException; let the caller own the arena",
                      "Line 3: allocateFrom can't take a String", "Line 2: confined arenas can't be used in try-with-resources", "Nothing is wrong"], 0,
                   "A segment lives only as long as its arena. FFM checks that, so the access fails with an exception instead of reading freed memory as C would. Pass an Arena in, or use Arena.ofAuto() when GC-timed freeing is fine."),
            review("An AI wrote this request handler using scoped values (Java 25). What's the bug?", """
                static final ScopedValue<String> USER = ScopedValue.newInstance();

                void handle(Request r) {
                    ScopedValue.where(USER, r.user()).run(() -> orders.place(r));
                    audit.log("placed by " + USER.get());
                }
                """, ["Line 5: USER is bound only inside run(), so get() here throws NoSuchElementException",
                      "Line 1: scoped values must not be static", "Line 4: run() starts a new thread, so place() can't see USER", "Nothing is wrong"], 0,
                   "A scoped value is bound for the duration of run/call and unbound after it returns. Move the audit call inside the lambda, or capture r.user() in a local variable."),
            scenario("A quant team has a fast C++ option-pricing library with a C interface and wants to call it from a Java 25 trading service without writing JNI glue. What do you suggest?", [
                "Use the FFM API, generating bindings with jextract, and run with --enable-native-access for that module",
                "Rewrite the library in Java first; Java can't call C", "Use virtual threads so the C code runs inside the JVM",
                "Call it with Runtime.exec once per price"], 0,
                "FFM (final in 22) calls native functions through method handles and manages native memory safely. jextract turns the C header into Java bindings."),
            scenario("A teammate compiled your shared payments library with `--enable-preview` on JDK 25 to use structured concurrency. A client service runs JDK 26. What happens?", [
                "The client can't load those classes: preview class files run only on the exact feature release that compiled them, with --enable-preview",
                "It works, because newer JDKs run older class files", "It works if the client adds --enable-preview", "It works but prints a warning"], 0,
                "Preview class files are tied to one feature release. That, plus the chance the API changes again, is why previews never go into libraries."),
            fill("Fill in the blank so the result is `[[4, 6], [6, 1], [1, 0]]` (runs in each pair of consecutive balls). Java 24+.", """
                List<List<Integer>> pairs = Stream.of(4, 6, 1, 0)
                        .gather(Gatherers.____(2))
                        .toList();
                """, ["windowSliding", "windowFixed", "scan", "fold"], 0,
                 "windowSliding(2) moves one element at a time and overlaps. windowFixed(2) would give [[4, 6], [1, 0]], and scan/fold take a seed and a function, not a size."),
            order("Before scoped values, request context lived in a ThreadLocal that you had to clean up by hand. Put the lines in order so it prints `handling harsh` and then `null`.", [
                "ThreadLocal<String> user = new ThreadLocal<>();",
                "user.set(\"harsh\");",
                "try {",
                "    System.out.println(\"handling \" + user.get());",
                "} finally {",
                "    user.remove();",
                "}",
                "System.out.println(user.get());",
            ], "Set, use inside try, remove in finally so a pooled thread never carries the old user. ScopedValue.where(...).run(...) does this clean-up for you.",
                  expect="handling harsh\nnull"),
        ],
        hook=hook(
            "New Java features arrive like new metro lines. A line runs trial trips with passengers who opted in (preview), may get rerouted, and only then opens to everyone (final). One line, string templates, ran trials twice and was shut before opening.",
            "22: `_` and FFM. 24: gatherers. 25 LTS: scoped values and compact main. Preview means it can still change.",
        ),
        docs="https://openjdk.org/projects/jdk/25/",
    ),
]

MEDIA = {
    "java-mod-8-11": [
        diagram(
            "The long-term support releases",
            "A new Java ships every six months; every few years one is a long-term support (LTS) release that companies standardise on. "
            "Most Indian enterprise code targets 8, 11 or 17, and new services start on 21 or 25.",
            [
                box("j8", "Java 8 LTS", 0, 0, "2014: lambdas, streams", "muted"),
                box("j11", "Java 11 LTS", 1, 0, "2018: HttpClient, var", "muted"),
                box("j17", "Java 17 LTS", 2, 0, "2021: sealed classes", "plain"),
                box("j21", "Java 21 LTS", 3, 0, "2023: virtual threads", "accent"),
                box("j25", "Java 25 LTS", 4, 0, "2025: compact main", "object"),
            ],
            [arrow("j8", "j11"), arrow("j11", "j17"), arrow("j17", "j21"), arrow("j21", "j25")],
        ),
    ],
    "java-mod-17-21": [
        diagram(
            "A sealed hierarchy feeding an exhaustive switch",
            "Payment permits exactly three records. Because the compiler knows the full list, switch (p) needs no default. "
            "Add a fourth record and every such switch stops compiling until it handles the new case.",
            [
                box("pay", "sealed Payment", 2, 0, "permits Upi, Card, Cash", "name"),
                box("upi", "record Upi", 1, 1, "implicitly final", "object"),
                box("card", "record Card", 2, 1, "implicitly final", "object"),
                box("cash", "record Cash", 3, 1, "implicitly final", "object"),
                box("sw", "switch (p)", 2, 2, "3 cases, no default", "accent"),
                box("new", "record Wallet", 4, 2, "added later", "muted"),
            ],
            [
                arrow("upi", "pay", "implements"), arrow("card", "pay"), arrow("cash", "pay"),
                arrow("pay", "sw", "checked for exhaustiveness"), arrow("new", "sw", "compile error until handled", True),
            ],
        ),
    ],
    "java-mod-next": [
        diagram(
            "How a JDK feature becomes final",
            "Language and JVM features go through preview rounds; APIs can start as incubator modules. Each round may change the design. "
            "Most reach final, but some are withdrawn, so only final features belong in production code.",
            [
                box("jep", "JEP proposed", 0, 1, "design discussed", "name"),
                box("inc", "Incubator module", 1, 0, "e.g. Vector API", "muted"),
                box("pre", "Preview rounds", 1, 2, "--enable-preview", "plain"),
                box("fin", "Final", 3, 1, "e.g. gatherers in 24", "accent"),
                box("wd", "Withdrawn", 3, 3, "e.g. string templates", "muted"),
            ],
            [
                arrow("jep", "inc", "APIs"), arrow("jep", "pre", "language, JVM"),
                arrow("inc", "fin"), arrow("pre", "fin", "after 1-5 rounds"), arrow("pre", "wd", "redesign", True),
            ],
        ),
    ],
}
