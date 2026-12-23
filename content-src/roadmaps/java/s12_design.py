from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 12,
    "id": "java-des",
    "title": "Design in Java",
    "goal": "Apply SOLID and the common design patterns, and pass low-level design rounds.",
}

TOPICS = [
    topic(
        "java-des-solid", "SOLID principles in Java", "interview", 3, 5, 25,
        covers=[
            "Single responsibility: one reason to change, meaning one group of people asking for changes",
            "Open/closed with interfaces: add a new implementation instead of editing a switch",
            "Liskov substitution and its violations (Square/Rectangle, UnsupportedOperationException, Stack extends Vector)",
            "Interface segregation: small role interfaces instead of one fat interface",
            "Dependency inversion: business code depends on interfaces; constructor injection wires them",
            "Code smells that break them: god class, type switches everywhere, shotgun surgery, refused bequest, new-ing infrastructure inside logic",
            "When sealed types plus an exhaustive switch beat open/closed (closed set of types, growing set of operations)",
        ],
        brief=md("""
            - **S**ingle responsibility: a class has one reason to change. `OrderService` that prices, saves and emails has three; split them.
            - **O**pen/closed: add behaviour by adding a class (a new `PaymentMethod`), not by editing an `if/else` chain in old code.
            - **L**iskov substitution: a subtype must work anywhere its parent is expected, with no surprises. `Square extends Rectangle` breaks code that sets width and height separately.
            - **I**nterface segregation: clients shouldn't depend on methods they don't use. Prefer `Readable` + `Writable` over one 12-method `Storage`.
            - **D**ependency inversion: business code depends on interfaces (`OrderRepository`), and concrete classes (`JdbcOrderRepository`) are passed in through the constructor.
            - Smells: a god class, the same `switch (type)` in five files, one change touching many classes, a subclass that throws `UnsupportedOperationException`.
            - **Trap:** SOLID is a guide, not a goal. An interface with one implementation and no test double is often just noise.
        """),
        deep=md("""
            ### Single responsibility
            "One reason to change" means one *source* of change requests. A class that the finance team (GST rules), the DBA (table layout) and marketing (email wording) all want changed will be edited for unrelated reasons, and every edit risks breaking the other two jobs.

            ```java
            // Before: pricing, persistence and notification in one place
            class OrderService {
                long total(Order o) { /* GST, coupons */ }
                void save(Order o)  { /* JDBC */ }
                void email(Order o) { /* SMTP */ }
            }
            // After: PriceCalculator, OrderRepository, OrderNotifier, and a small
            // OrderService that coordinates them.
            ```

            ### Open/closed
            Code should be open to new behaviour and closed to edits. The usual Java tool is an interface plus one class per variant:

            ```java
            interface PaymentMethod { long feePaise(long amountPaise); }
            record Upi() implements PaymentMethod  { public long feePaise(long a) { return 0; } }
            record Card() implements PaymentMethod { public long feePaise(long a) { return a * 2 / 100; } }
            // Adding EMI = one new class. No existing class is edited or retested.
            ```

            The opposite trade-off exists. If the set of types is fixed (a `sealed interface Shape permits Circle, Square`) and you keep adding *operations* (area, perimeter, draw), Java 21's exhaustive `switch` over a sealed type is cleaner: the compiler finds every switch you forgot. Interfaces make new types cheap; sealed types plus switch make new operations cheap. Interviewers like hearing that you know both.

            ### Liskov substitution
            A subtype must keep the parent's promises: it may not demand more from callers (stronger preconditions), deliver less (weaker postconditions) or break invariants.

            ```java
            static int resize(Rectangle r) { r.setWidth(5); r.setHeight(4); return r.area(); }
            // Rectangle -> 20. Square, whose setters keep both sides equal -> 16.
            ```

            Java's own library has examples:
            - `List.of(...)` and `Collections.unmodifiableList(...)` throw `UnsupportedOperationException` on `add`. The `List` docs call `add` an *optional operation*, a compromise to keep the interface count low; code that receives a `List` and adds to it can still blow up.
            - `Stack extends Vector`, so a stack exposes `add(0, x)` and `get(i)`, which break stack behaviour. `ArrayDeque` is the modern choice.
            - `java.sql.Timestamp extends Date`, and the docs warn that `equals` is not symmetric between them.

            The fix is usually composition, a different hierarchy, or not promising the operation in the first place (separate read-only and mutable types).

            ### Interface segregation
            ```java
            interface Printer { void print(Doc d); }
            interface Scanner { Doc scan(); }
            interface Fax     { void fax(Doc d, String no); }
            class OfficeMachine implements Printer, Scanner, Fax { ... }
            class HomePrinter implements Printer { ... }   // no fake fax()
            ```

            One fat `Machine` interface would force `HomePrinter` to write `fax()` that throws, which is an LSP smell too. The JDK leans this way: `Runnable`, `Comparable`, `AutoCloseable` and `Iterable` each have one abstract method.

            ### Dependency inversion
            High-level policy (place an order) should not depend on low-level detail (MySQL, Twilio). Both depend on an abstraction that the *policy* owns:

            ```java
            interface OrderRepository { void save(Order o); }
            class OrderService {
                private final OrderRepository repo;
                OrderService(OrderRepository repo) { this.repo = repo; }   // constructor injection
            }
            ```

            In tests you pass an in-memory fake; in production Spring passes `JdbcOrderRepository`. **Dependency injection** is the technique (someone else hands you the dependency); **dependency inversion** is the principle (point the dependency at an abstraction). You can do DI with concrete classes and still violate DIP.

            ### Smells that signal a broken principle
            | Smell | Principle it usually breaks |
            |---|---|
            | God class of 3,000 lines | SRP |
            | Same `switch (type)` or `instanceof` chain in many places | OCP |
            | One business change edits ten files (shotgun surgery) | SRP, OCP |
            | Subclass method that throws `UnsupportedOperationException` (refused bequest) | LSP, ISP |
            | Empty methods to satisfy an interface | ISP |
            | `new MySqlClient()` or a static `Db.query` inside business logic | DIP |

            Use it when: code will live for years, has several developers, or needs unit tests with fakes. For a 100-line script, keep it simple.
        """),
        interview=[
            card("Explain SOLID with one Java example each.",
                 "SRP: split `OrderService` into pricing, repository and notifier. OCP: add a `PaymentMethod` class instead of editing a switch. LSP: `Square extends Rectangle` breaks callers that set sides independently. ISP: `Printer` and `Fax` instead of one `Machine`. DIP: `OrderService` takes an `OrderRepository` interface in its constructor.",
                 twists=["Which SOLID principle does Java's `List.of(...).add(x)` throwing violate, and why did the JDK accept it?",
                         "Give an example where following OCP makes the code worse."]),
            card("Why is Square extends Rectangle a Liskov violation when a square is a rectangle in maths?",
                 "LSP is about behaviour, not taxonomy. A mutable `Rectangle` promises that `setWidth` leaves the height alone; `Square` can't keep that promise, so code written for rectangles gives wrong answers. Immutable shapes, or no inheritance between them, remove the problem.",
                 twists=["Would it still be a violation if both classes were immutable records?"], trap=True),
            card("What's the difference between dependency injection and dependency inversion?",
                 "Inversion is the principle: high-level code depends on an abstraction it owns, and the low-level class implements it. Injection is a technique: dependencies are passed in (constructor, setter) rather than created inside. Injecting a concrete `MySqlRepo` is DI without DIP.",
                 twists=["Is Spring's `@Autowired` field injection the same as DIP?"], trap=True),
            card("When would you choose a sealed interface with a switch over the open/closed 'one class per variant' approach?",
                 "When the set of variants is fixed and owned by you, but new operations keep arriving. An exhaustive switch over a sealed type puts each operation in one place, and the compiler flags every switch when a variant is added. With an open set of variants (plugins, payment providers), interfaces win.",
                 twists=["What is the 'expression problem' and how does Java 21 change the trade-off?"]),
            card("How do you spot SRP violations in a code review?",
                 "The class name needs 'And' or 'Manager' to describe it, its imports mix layers (JDBC, HTTP, SMTP), different teams' requests keep landing in it, and its tests need lots of unrelated setup. Split along the reasons for change.",
                 twists=["A class has one public method but 2,000 lines. Can it still break SRP?"]),
        ],
        checks=[
            predict("""
                import java.util.*;

                public class Main {
                    interface Discount { long apply(long paise); }
                    public static void main(String[] args) {
                        List<Discount> rules = List.of(p -> p - 5000, p -> p * 90 / 100);
                        long price = 100000;
                        for (Discount d : rules) price = d.apply(price);
                        System.out.println(price);
                    }
                }
                """, ["85500", "85000", "90000", "95000"], 0,
                    "Rules run in list order: 100000 - 5000 = 95000, then 90% of that is 85500. A new rule is a new list entry; no existing code changes."),
            predict("""
                public class Main {
                    static class Rect {
                        int w, h;
                        void setW(int w) { this.w = w; }
                        void setH(int h) { this.h = h; }
                        int area() { return w * h; }
                    }
                    static class Square extends Rect {
                        @Override void setW(int w) { this.w = w; this.h = w; }
                        @Override void setH(int h) { this.w = h; this.h = h; }
                    }
                    static int resize(Rect r) { r.setW(5); r.setH(4); return r.area(); }
                    public static void main(String[] args) {
                        System.out.println(resize(new Rect()) + " " + resize(new Square()));
                    }
                }
                """, ["20 16", "20 20", "16 16", "20 25"], 0,
                    "Square's setH also changes the width, so the last call wins: 4 x 4 = 16. Code written for Rect silently gets the wrong area: a Liskov violation."),
            predict("""
                import java.util.*;

                public class Main {
                    static void addFee(List<String> lines) { lines.add("Convenience fee"); }
                    public static void main(String[] args) {
                        List<String> a = new ArrayList<>(List.of("Ticket"));
                        addFee(a);
                        System.out.println(a.size());
                        addFee(List.of("Ticket"));
                        System.out.println("done");
                    }
                }
                """, ["2\nError: UnsupportedOperationException", "2\ndone", "Error: UnsupportedOperationException", "2\nError: IllegalStateException"], 0,
                    "`List.of` returns an unmodifiable list. It is a `List`, but `add` throws: the 'optional operation' compromise that makes some `List`s unsafe to substitute."),
            concept("An `InvoiceService` computes GST, writes rows with JDBC and formats a PDF. Which change shows the SRP problem most clearly?",
                    ["The finance team changes a GST slab and the PDF tests start failing", "The class has more than three methods",
                     "The class is not final", "It doesn't implement an interface"], 0,
                    "SRP is about reasons to change. A tax change breaking PDF output means unrelated responsibilities are tangled together."),
            concept("Which statement about dependency inversion is true?",
                    ["The interface should be owned by the high-level module that uses it", "It means always using a DI framework",
                     "Low-level classes should create the high-level ones", "Every class needs its own interface"], 0,
                    "The policy layer declares the abstraction it needs (`OrderRepository`) and infrastructure implements it. Frameworks are optional; one-implementation interfaces everywhere are not required."),
            review("An AI wrote this order service. What's the design problem?", """
                class OrderService {
                    private final MySqlOrderRepository repo = new MySqlOrderRepository("jdbc:mysql://prod-db/shop");
                    private final TwilioSms sms = new TwilioSms(System.getenv("TWILIO_KEY"));

                    void place(Order o) {
                        repo.save(o);
                        sms.send(o.phone(), "Order placed");
                    }
                }
                """, ["Lines 2-3: it builds concrete infrastructure itself, so it can't be unit-tested without a real DB and SMS account",
                      "Line 5: methods must be public", "Line 6: save should return a boolean",
                      "Nothing is wrong: final fields make it safe"], 0,
                     "That breaks dependency inversion. Take `OrderRepository` and `Notifier` interfaces in the constructor; tests pass fakes and production wires the real ones."),
            review("An AI made birds follow 'clean OOP'. What breaks?", """
                interface Bird { void eat(); void fly(); }

                class Sparrow implements Bird {
                    public void eat() { }
                    public void fly() { }
                }
                class Penguin implements Bird {
                    public void eat() { }
                    public void fly() { throw new UnsupportedOperationException("penguins can't fly"); }
                }
                """, ["Line 9: code that takes any Bird and calls fly() blows up for Penguin; split into Bird and FlyingBird",
                      "Line 1: interfaces can't have two methods", "Line 4: empty methods don't compile",
                      "Nothing is wrong: throwing is the right way to refuse"], 0,
                     "A subtype that refuses an inherited operation breaks Liskov, and the root cause is a fat interface (ISP). Put `fly` in a `FlyingBird` interface only birds that fly implement."),
            scenario("A `PaymentProcessor` has `switch (method)` for UPI, card and netbanking, and the same switch is copied in the fee, refund and receipt code. Product wants wallet payments next sprint. What do you propose?",
                     ["A `PaymentMethod` interface with fee/refund/receipt methods and one class per method, so wallets are one new class",
                      "Add a `case \"WALLET\"` to each switch; it's only four places", "Convert the strings to an int code",
                      "Move all the switches into one 4,000-line utility class"], 0,
                     "The repeated switch is the classic OCP smell (shotgun surgery). With an open set of payment providers, polymorphism keeps each one in one class."),
            scenario("Your team lead says 'every class must have an interface, that's SOLID'. A `GstRates` value class has one implementation and is never mocked. What's a sound reply?",
                     ["Interfaces earn their place at boundaries you swap or fake (DB, network, clock); a pure value class doesn't need one",
                      "Agree: DIP requires an interface per class", "Make GstRates abstract instead", "Mark it @FunctionalInterface"], 0,
                     "DIP targets volatile dependencies. Interfaces on stable, pure classes add indirection with no benefit; that's over-engineering, not SOLID."),
            fill("Fill in the field type so `OrderService` depends only on the abstraction and it prints `SMS:A12 placed`.", """
                public class Main {
                    interface Notifier { String send(String msg); }
                    static class Sms implements Notifier { public String send(String m) { return "SMS:" + m; } }
                    static class OrderService {
                        private final ____ notifier;
                        OrderService(Notifier n) { this.notifier = n; }
                        String place(String id) { return notifier.send(id + " placed"); }
                    }
                    public static void main(String[] args) {
                        System.out.println(new OrderService(new Sms()).place("A12"));
                    }
                }
                """, ["Notifier", "Sms", "Object", "var"], 0,
                 "The field and the constructor both use the interface. `Sms` can't accept a plain `Notifier`, `Object` has no `send`, and `var` isn't allowed on fields.",
                 expect="SMS:A12 placed"),
            order("Put the lines in order so it prints `UPI=0`, `CARD=200`, `EMI=300` on three lines. Adding EMI touched no existing line.", [
                "interface PaymentMethod { long fee(long paise); }",
                "Map<String, PaymentMethod> methods = new LinkedHashMap<>();",
                "methods.put(\"UPI\", p -> 0);",
                "methods.put(\"CARD\", p -> p * 2 / 100);",
                "methods.put(\"EMI\", p -> p * 3 / 100);",
                "methods.forEach((name, m) -> System.out.println(name + \"=\" + m.fee(10000)));",
            ], "The local interface must be declared before the map uses it, the map before the puts, and a `LinkedHashMap` prints in insertion order, which pins UPI, CARD, EMI.",
                expect="UPI=0\nCARD=200\nEMI=300"),
        ],
        hook=hook(
            "A kirana store where one person is cashier, stock-keeper and delivery boy works until Diwali rush. SOLID is hiring: one job per person (S), new counters instead of rebuilding the shop (O), a stand-in who can really do the job (L), job cards that list only that job (I), and the owner who hires 'a delivery person', not 'Raju only' (D).",
            "One reason to change, extend by adding, subtypes keep promises, small interfaces, depend on abstractions.",
        ),
    ),
    topic(
        "java-des-creational", "Creational patterns: singleton, factory, builder", "interview", 3, 5, 25,
        covers=[
            "Thread-safe singleton options: eager static final, synchronized getter, double-checked locking with volatile, lazy holder, enum singleton",
            "Why the enum singleton resists reflection and serialization attacks",
            "Factory method (a subclass or method decides which class to create) and abstract factory (a family of related objects)",
            "Builder for many parameters: telescoping constructors vs JavaBeans setters vs builder, validation in build()",
            "Static factory methods: names, caching, returning a subtype (of, from, valueOf, getInstance)",
            "Prototype: copy a configured object; clone() is shallow, prefer copy constructors",
            "Dependency injection instead of singletons: one instance, passed in, swappable in tests",
        ],
        brief=md("""
            - **Singleton**, simplest thread-safe form: `private static final Config INSTANCE = new Config();`. Class initialisation runs once, under a JVM lock.
            - Lazy options: the **holder idiom** (a nested class holds the instance) or **double-checked locking**, which needs a `volatile` field.
            - **Enum singleton** (`enum Registry { INSTANCE; }`) is safe against reflection and serialization for free.
            - **Factory method**: a method decides which class to create (`Collection.iterator()`). **Abstract factory**: one object creates a matching family (dark button + dark dialog).
            - **Builder** replaces a 9-argument constructor: named steps, an immutable result, checks in `build()`. See `HttpRequest.newBuilder()`.
            - **Static factory methods** have names and can cache or return a subtype: `Duration.ofMinutes(5)`, `Integer.valueOf(7)`, `List.of()`.
            - **Prototype**: copy a configured object. `clone()` is shallow; prefer a copy constructor.
            - Prefer one instance **injected** through constructors over a global `getInstance()`.
            - **Trap:** double-checked locking without `volatile` can hand another thread a half-built object.
        """),
        deep=md("""
            ### Singleton: five ways, ranked
            ```java
            // 1. Eager: thread-safe because class initialisation happens once, under a lock
            final class Gst { static final Gst INSTANCE = new Gst(); private Gst() {} }

            // 2. Lazy holder: Holder is initialised only when get() first touches it
            final class Config {
                private Config() {}
                private static class Holder { static final Config I = new Config(); }
                static Config get() { return Holder.I; }
            }

            // 3. Double-checked locking: volatile is mandatory
            final class Pool {
                private static volatile Pool inst;
                static Pool get() {
                    Pool p = inst;
                    if (p == null) {
                        synchronized (Pool.class) {
                            p = inst;
                            if (p == null) inst = p = new Pool();
                        }
                    }
                    return p;
                }
            }

            // 4. enum: one line, the JVM guarantees one instance
            enum Registry { INSTANCE; void register(String id) { } }
            ```
            A plain `synchronized static get()` also works; an uncontended lock is cheap, but every call pays it.

            Without `volatile` in option 3, the write of the reference can become visible before the constructor's field writes, so another thread sees a non-null object with default fields. Since Java 5, `volatile` forbids that reordering.

            Ordinary singletons have two holes. Reflection can call a private constructor (`setAccessible(true)`), and deserialization makes a new object unless you add `readResolve()`. An enum closes both: `Constructor.newInstance` refuses enum types, and enum deserialization returns the existing constant. The cost is that an enum can't extend another class (it can implement interfaces).

            ### Factory method and abstract factory
            A **factory method** lets a method, often overridden in a subclass, decide which concrete class to create. Every `Collection` has `iterator()`: `ArrayList` returns its own iterator class, `HashSet` another, and callers only see `Iterator`.

            ```java
            interface Notifier { void send(String to, String msg); }
            static Notifier forChannel(String ch) {
                return switch (ch) {
                    case "sms"   -> new SmsNotifier();
                    case "email" -> new EmailNotifier();
                    default -> throw new IllegalArgumentException("unknown channel " + ch);
                };
            }
            ```

            An **abstract factory** creates a *family* that must match: a `PaymentKit` with `gateway()`, `refunds()` and `invoices()`, where `IndiaKit` returns UPI, GST invoices and Razorpay-style refunds, and `EuKit` returns SEPA and VAT. Code that asks one kit for everything can't mix an Indian invoice with a European gateway.

            ### Builder
            Nine constructor arguments of type `String, String, int, int, boolean...` invite swapped values. Setters fix readability but leave an object half-built and mutable. A builder gives both readability and immutability:

            ```java
            Ticket t = Ticket.builder()
                    .from("NDLS").to("BCT")
                    .passengers(2).berth("LOWER")
                    .build();             // build() checks: from != to, passengers 1..6
            ```

            Each setter returns `this` so calls chain; `build()` validates once and passes everything to a private constructor. JDK examples: `StringBuilder`, `HttpRequest.newBuilder()`, `Locale.Builder`, `Stream.builder()`. Lombok's `@Builder` generates one.

            ### Static factory methods
            A static method that returns an instance, instead of a public constructor:
            - It has a **name**: `Duration.ofSeconds(90)` beats `new Duration(90, 0)`.
            - It can **cache**: `Integer.valueOf` reuses objects for -128..127; `Boolean.valueOf` never allocates.
            - It can **return a subtype** you never see: `List.of()` returns hidden immutable classes, and `EnumSet.noneOf` picks a small or large implementation by enum size.

            Naming conventions: `of`, `from`, `valueOf`, `getInstance`, `newInstance`, `create`. The cost: a class with only private constructors can't be subclassed.

            ### Prototype
            Make a new object by copying a configured one. Java's `Cloneable` is awkward: `Object.clone()` is protected, throws a checked exception, and copies fields **shallowly**, so a cloned object shares its lists with the original. A copy constructor (`new Template(other)`) or a record built from the old one's fields is clearer and copies only what you decide.

            ### Dependency injection instead of singletons
            `Config.get()` buried inside a method is a hidden global: tests can't swap it and every class is tied to it. Create one instance at start-up and pass it through constructors. Spring beans are singleton-scoped by default, but that means one per container, injected, not a GoF singleton with a static getter.

            Use it when: a builder for 4+ parameters or optional ones, a static factory when a name or caching helps, an enum when a true global really is one-per-JVM.
        """),
        interview=[
            card("How do you write a thread-safe singleton in Java?",
                 "Simplest: a `private static final` field initialised eagerly, which the JVM's class-initialisation lock makes safe. For laziness, the holder idiom or double-checked locking with a `volatile` field. For full safety against reflection and serialization, an enum with one constant.",
                 twists=["Why does double-checked locking break without `volatile`?",
                         "Two class loaders load your singleton class. How many instances exist?"]),
            card("Why is the enum singleton considered the best singleton?",
                 "The JVM guarantees each enum constant is created once, reflection can't call an enum constructor, and deserialization returns the existing constant instead of a copy. You get all that with one line. Its limit: it can't extend a class.",
                 twists=["Is an enum singleton lazily created?"]),
            card("Builder vs telescoping constructors vs setters: when do you use a builder?",
                 "When there are many parameters, especially optional ones or several of the same type. Telescoping constructors are unreadable and easy to swap arguments in; setters leave the object mutable and possibly half-built. A builder gives named steps, validation in `build()` and an immutable result.",
                 twists=["Does a record with 10 components still need a builder?"]),
            card("Give three advantages of static factory methods over constructors.",
                 "They have descriptive names (`Duration.ofMinutes`), they can return cached instances (`Integer.valueOf`), and they can return any subtype, including hidden ones (`List.of`). They can also return `Optional` or null-safe defaults, which a constructor can't.",
                 twists=["What does `Integer.valueOf(127) == Integer.valueOf(127)` print, and `128`?"], trap=True),
            card("Why are singletons considered an anti-pattern by many teams?",
                 "They are global mutable state: dependencies are hidden in method bodies, tests can't replace them, and state leaks between tests. Create one instance at start-up and inject it; you keep 'only one' without the static access.",
                 twists=["Spring beans are singletons by default. Is that the same pattern?"], trap=True),
            card("What is the difference between factory method and abstract factory?",
                 "Factory method is one method that decides which single product class to create, often overridden by subclasses. Abstract factory is an object with several creation methods that return a matching family of products, so you swap the whole family by swapping the factory.",
                 twists=["Which one is `Collection.iterator()`?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    static class Config {
                        static { System.out.println("Config loaded"); }
                        private Config() { System.out.println("ctor"); }
                        private static class Holder { static final Config INSTANCE = new Config(); }
                        static Config get() { return Holder.INSTANCE; }
                        static String name() { return "cfg"; }
                    }
                    public static void main(String[] args) {
                        System.out.println(Config.name());
                        System.out.println("before get");
                        System.out.println(Config.get() == Config.get());
                    }
                }
                """, ["Config loaded\ncfg\nbefore get\nctor\ntrue",
                      "Config loaded\nctor\ncfg\nbefore get\ntrue",
                      "cfg\nbefore get\nConfig loaded\nctor\ntrue",
                      "Config loaded\ncfg\nbefore get\nctor\nctor\nfalse"], 0,
                    "Calling `name()` initialises `Config` but not `Holder`. The constructor runs only when `get()` first touches `Holder`, and only once, so both calls return the same object."),
            predict("""
                public class Main {
                    record Money(long paise) {
                        static final Money ZERO = new Money(0);
                        static Money of(long p) { return p == 0 ? ZERO : new Money(p); }
                    }
                    public static void main(String[] args) {
                        System.out.println((Money.of(0) == Money.of(0)) + " " + (Money.of(5) == Money.of(5)) + " " + Money.of(5).equals(Money.of(5)));
                    }
                }
                """, ["true false true", "true true true", "false false true", "true false false"], 0,
                    "The static factory caches `ZERO`, so the same object comes back. Other amounts are new objects: `==` is false, but record `equals` compares the field."),
            predict("""
                import java.util.*;

                public class Main {
                    static class Template implements Cloneable {
                        String title;
                        List<String> tags = new ArrayList<>();
                        @Override public Template clone() {
                            try { return (Template) super.clone(); }
                            catch (CloneNotSupportedException e) { throw new AssertionError(e); }
                        }
                    }
                    public static void main(String[] args) {
                        Template invoice = new Template();
                        invoice.title = "Invoice";
                        invoice.tags.add("gst");
                        Template receipt = invoice.clone();
                        receipt.title = "Receipt";
                        receipt.tags.add("paid");
                        System.out.println(invoice.title + " " + invoice.tags);
                    }
                }
                """, ["Invoice [gst, paid]", "Invoice [gst]", "Receipt [gst, paid]", "Error: CloneNotSupportedException"], 0,
                    "`Object.clone()` copies fields shallowly. `title` is reassigned on the copy only, but both objects point at the same `ArrayList`, so the original gets `paid` too."),
            predict("""
                public class Main {
                    record Ticket(String from, String to, int passengers) { }
                    static class Builder {
                        private String from, to;
                        private int passengers = 1;
                        Builder from(String f) { from = f; return this; }
                        Builder to(String t) { to = t; return this; }
                        Builder passengers(int n) { passengers = n; return this; }
                        Ticket build() {
                            if (from == null || to == null) throw new IllegalStateException("route missing");
                            return new Ticket(from, to, passengers);
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Builder().from("NDLS").to("BCT").build());
                        System.out.println(new Builder().from("MAS").passengers(3).build());
                    }
                }
                """, ["Ticket[from=NDLS, to=BCT, passengers=1]\nError: IllegalStateException",
                      "Ticket[from=NDLS, to=BCT, passengers=1]\nTicket[from=MAS, to=null, passengers=3]",
                      "Ticket[from=NDLS, to=BCT, passengers=0]\nError: IllegalStateException",
                      "Error: IllegalStateException"], 0,
                    "The default of 1 passenger fills the gap in the first ticket. The second has no destination, so `build()` refuses to create an invalid object."),
            concept("Why does double-checked locking need the field to be `volatile`?",
                    ["Without it, another thread may see the reference before the constructor's writes, a half-built object",
                     "Without it, two threads can both enter the synchronized block at once",
                     "`volatile` makes the constructor run faster",
                     "`volatile` stops the garbage collector from freeing the singleton"], 0,
                    "The Java memory model lets the reference write be reordered ahead of field writes unless the field is `volatile`. The lock still allows only one thread inside at a time."),
            concept("Which is NOT an advantage of a static factory method over a public constructor?",
                    ["It lets other classes subclass yours more easily", "It can have a descriptive name",
                     "It can return a cached instance", "It can return a hidden subtype"], 0,
                    "The opposite: if the constructors are private and only factories are public, the class can't be subclassed. Names, caching and subtype returns are the real advantages."),
            review("An AI wrote this lazy singleton for a payment gateway client. What's wrong?", """
                public final class GatewayClient {
                    private static GatewayClient instance;
                    private GatewayClient() { /* opens HTTP pool, loads keys */ }

                    public static GatewayClient get() {
                        if (instance == null) {
                            synchronized (GatewayClient.class) {
                                if (instance == null) instance = new GatewayClient();
                            }
                        }
                        return instance;
                    }
                }
                """, ["Line 2: the field isn't volatile, so a thread can see a partly constructed client",
                      "Line 3: a private constructor stops get() from creating it",
                      "Line 7: synchronizing on the class object doesn't compile",
                      "Nothing is wrong: the second null check makes it safe"], 0,
                     "Classic broken double-checked locking. Add `volatile`, or use the holder idiom or an enum and drop the locking code altogether."),
            review("An AI wrote this builder for exam results. What's the bug?", """
                public final class Result {
                    private final String roll;
                    private final List<Integer> marks;
                    private Result(Builder b) { roll = b.roll; marks = b.marks; }
                    public List<Integer> marks() { return marks; }

                    public static class Builder {
                        private String roll;
                        private final List<Integer> marks = new ArrayList<>();
                        public Builder roll(String r) { roll = r; return this; }
                        public Builder mark(int m) { marks.add(m); return this; }
                        public Result build() { return new Result(this); }
                    }
                }
                """, ["Line 4: the Result shares the builder's list, so reusing the builder changes a built Result; copy with List.copyOf",
                      "Line 7: the builder must not be static",
                      "Line 11: returning this from a setter doesn't compile",
                      "Nothing is wrong: the fields are final"], 0,
                     "`final` stops reassigning the field, not changing the list. Calling `mark()` after `build()`, or `result.marks().add(...)`, mutates the 'immutable' result. `List.copyOf(b.marks)` fixes both, and `build()` should also check that `roll` is set."),
            scenario("Unit tests for `CheckoutService` hit the real tax server because the code calls `TaxClient.getInstance()` inside `checkout()`. What's the cleanest fix?",
                     ["Pass a `TaxClient` (or a `TaxRates` interface) into `CheckoutService`'s constructor and give tests a fake",
                      "Add a static `setInstanceForTests` method to `TaxClient`", "Make `getInstance()` synchronized",
                      "Catch the network exception in the tests"], 0,
                    "The hidden global is the problem. Constructor injection makes the dependency visible and swappable; a static test setter leaks state between tests."),
            scenario("An app must run in India (UPI gateway, GST invoice, INR formatting) and in Europe (SEPA, VAT invoice, EUR). A bug once produced a GST invoice for a SEPA payment. Which pattern prevents that mix-up?",
                     ["Abstract factory: a `RegionKit` that creates the gateway, invoice and formatter together",
                      "Singleton: one global gateway", "Prototype: clone the Indian objects for Europe",
                      "Builder: one builder with 30 optional fields"], 0,
                    "An abstract factory hands out a whole matching family, so code that gets everything from one kit can't combine pieces from two regions."),
            fill("Fill the blank so the chain keeps its state and prints `MAS->SBC x2`.", """
                public class Main {
                    static class Builder {
                        String from, to; int n = 1;
                        Builder from(String f) { from = f; return this; }
                        Builder to(String t) { to = t; return this; }
                        Builder seats(int s) { n = s; return ____; }
                        String build() { return from + "->" + to + " x" + n; }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Builder().from("MAS").to("SBC").seats(2).build());
                    }
                }
                """, ["this", "new Builder()", "null", "Builder"], 0,
                 "Returning `this` keeps chaining on the same object. A new builder loses `from` and `to`, `null` throws on the next call, and a bare type name doesn't compile.",
                 expect="MAS->SBC x2"),
            order("Order the lines so it prints `1 Ticket[from=NDLS, to=BCT, seats=4]`: a prototype-style copy that changes one field.", [
                "record Ticket(String from, String to, int seats) { }",
                "var draft = new Ticket(\"NDLS\", \"BCT\", 1);",
                "var family = new Ticket(draft.from(), draft.to(), 4);",
                "System.out.println(draft.seats() + \" \" + family);",
            ], "The local record must be declared before use, the copy needs the draft, and the print needs both. Records are immutable, so copying with one changed component is the safe prototype.",
                expect="1 Ticket[from=NDLS, to=BCT, seats=4]"),
        ],
        hook=hook(
            "Aadhaar gives one number per person, however many offices ask (singleton). The passport office decides which booklet you get (factory). A Subway counter takes your order step by step and only hands it over at the end (builder). A photocopy of a form that names your locker still opens the same locker (shallow prototype).",
            "Singleton: one, prefer injected. Factory: decide the class. Builder: many params, build() checks. Prototype: copy deep enough.",
        ),
    ),
    topic(
        "java-des-behavioural", "Strategy, observer, decorator and friends", "interview", 3, 5, 28,
        covers=[
            "Strategy with lambdas: swap an algorithm by passing a functional interface (Comparator is the JDK's strategy)",
            "Observer and listeners: subscribe, notify, unsubscribe; leaks, ConcurrentModificationException, slow listeners",
            "Decorator: wrap an object of the same interface to add behaviour (java.io streams, Collections.unmodifiableList)",
            "Adapter (make one interface look like another, InputStreamReader) and facade (one simple entry to a subsystem)",
            "Template method: a final skeleton in the base class with overridable steps (AbstractList, HttpServlet)",
            "Chain of responsibility: pass a request along handlers until one deals with it (servlet filters)",
            "Command: an action as an object (Runnable), which enables queues and undo",
        ],
        brief=md("""
            - **Strategy**: pass the algorithm in. In modern Java it's a lambda: `list.sort(Comparator.comparingInt(Order::amount))`.
            - **Observer**: a subject keeps a list of listeners and calls each on an event. Remove listeners you no longer need, or they leak.
            - **Decorator**: wrap an object behind the same interface to add behaviour. `new BufferedReader(new InputStreamReader(in))` stacks decorators and an adapter.
            - **Adapter** converts one interface into another; **facade** hides a whole subsystem behind one simple class (`booking.book(...)`).
            - **Template method**: the base class fixes the steps in a `final` method; subclasses fill in some steps.
            - **Chain of responsibility**: each handler handles the request or passes it on: servlet filters, approval limits.
            - **Command**: wrap an action in an object (`Runnable`) so you can queue, log or undo it.
            - **Trap:** removing a listener while looping over an `ArrayList` of listeners throws `ConcurrentModificationException`; use `CopyOnWriteArrayList`.
        """),
        deep=md("""
            ### Strategy: an interface you pass in
            Strategy pulls a varying algorithm out into its own type. Since Java 8 most strategies are one-method interfaces, so a lambda or method reference is enough:

            ```java
            record Player(String name, int runs, int balls) { }
            Comparator<Player> byRuns = Comparator.comparingInt(Player::runs).reversed();
            Comparator<Player> byStrikeRate = Comparator.comparingDouble(p -> -100.0 * p.runs() / p.balls());
            squad.sort(byRuns.thenComparing(Player::name));   // the sort algorithm never changes
            ```
            A full class is still worth it when the strategy has state, several methods or needs a name in logs (`FlatFee`, `PercentFee`, `SlabFee` for a payment gateway).

            ### Observer: tell everyone who asked
            ```java
            class ScoreFeed {
                private final List<Consumer<Integer>> listeners = new CopyOnWriteArrayList<>();
                Runnable subscribe(Consumer<Integer> l) { listeners.add(l); return () -> listeners.remove(l); }
                void runScored(int r) { listeners.forEach(l -> l.accept(r)); }
            }
            ```
            Returning an unsubscribe handle makes cleanup easy. The real-world problems:
            - **Leaks**: a long-lived subject holds short-lived listeners (a closed screen) forever.
            - **Modification during notify**: a listener that unsubscribes itself while you loop over an `ArrayList` triggers `ConcurrentModificationException`. `CopyOnWriteArrayList` iterates a snapshot.
            - **One slow or throwing listener** blocks or breaks the rest; catch per listener or notify on an executor.
            `java.util.Observable` is deprecated since Java 9. Today you see listeners, `java.beans.PropertyChangeListener`, `Flow` (reactive streams) or an event bus.

            ### Decorator: same interface, extra behaviour
            A decorator implements the interface and holds another instance of it, adding work before or after delegating. `java.io` is built this way:

            ```java
            InputStream in = new BufferedInputStream(new GZIPInputStream(new FileInputStream("log.gz")));
            ```
            `Collections.unmodifiableList` and `synchronizedList` are decorators too. Order matters: wrapping is function composition, so `Large(Elaichi(chai))` and `Elaichi(Large(chai))` can price differently. Unlike subclassing, decorators combine at runtime without a class for every combination.

            A decorator must forward **every** method. `FilterInputStream.read(byte[], int, int)` calls the wrapped stream directly, so a subclass that counts bytes by overriding only `read()` misses bulk reads.

            ### Adapter and facade
            An **adapter** makes an existing class fit the interface callers expect. `InputStreamReader` adapts a byte `InputStream` to a character `Reader`; `Arrays.asList` adapts an array to `List`. In apps, you wrap a vendor's SMS SDK in your own `Notifier` so the vendor's types stay at the edge.

            A **facade** gives one simple entry point to many classes: `TicketBooking.book(user, show, seats)` calls seat locking, pricing, payment and email in the right order. Callers that need fine control can still use the parts.

            | Pattern | Interface after | Purpose |
            |---|---|---|
            | Adapter | different from the wrapped one | make it fit |
            | Decorator | same as the wrapped one | add behaviour |
            | Facade | new, simpler | hide a subsystem |
            | Proxy | same as the wrapped one | control access (lazy, remote, security) |

            ### Template method
            The base class owns the algorithm's order; subclasses supply steps:

            ```java
            abstract class Report {
                final String run() { return header() + body() + footer(); }   // fixed order
                String header() { return "["; }                                  // hook with default
                abstract String body();                                          // must supply
                String footer() { return "]"; }
            }
            ```
            JDK examples: `AbstractList` (write `get` and `size`, get iteration, `contains` and `equals` free), `HttpServlet.service` calling `doGet`/`doPost`. Make the skeleton `final`, and never call overridable steps from a constructor: the subclass's fields aren't assigned yet. A strategy passed in is often more flexible than a template base class, because a class gets only one superclass.

            ### Chain of responsibility
            Each handler either handles the request or passes it to the next. Servlet `Filter`s, Spring Security's filter chain and approval limits work this way:

            ```java
            interface Approver { String approve(int amount); }
            Approver director = a -> "director";
            Approver manager  = a -> a <= 50_000 ? "manager" : director.approve(a);
            Approver lead     = a -> a <= 5_000 ? "lead" : manager.approve(a);
            lead.approve(20_000);   // "manager"
            ```
            Add a handler without touching the others; make sure the last one always answers.

            ### Command
            A command is an action stored as an object: `Runnable`, `Callable`, or your own `interface Command { void run(); void undo(); }`. Executors queue commands, and a text editor keeps a `Deque<Command>` for undo.

            Use it when: behaviour varies (strategy), many parts react to one event (observer), features stack (decorator), or a vendor API needs to fit yours (adapter).
        """),
        interview=[
            card("How has the strategy pattern changed since Java 8?",
                 "Most strategies are functional interfaces now, so you pass a lambda or method reference instead of writing a class per algorithm. `Comparator` is the everyday example: `sort` stays the same, and the comparator you pass decides the order.",
                 twists=["When would you still write a strategy as a full class instead of a lambda?"]),
            card("Explain the decorator pattern using java.io.",
                 "Each stream class wraps another of the same base type and adds one feature: `BufferedInputStream` adds buffering, `GZIPInputStream` decompression, `DataInputStream` typed reads. You stack them at runtime instead of having a class for every combination.",
                 twists=["Your counting decorator overrides only `read()`, yet bulk reads aren't counted. Why?",
                         "Is `Collections.unmodifiableList` a decorator or a proxy?"]),
            card("Adapter vs decorator vs facade vs proxy?",
                 "Adapter changes the interface to fit a caller. Decorator keeps the interface and adds behaviour. Proxy keeps the interface and controls access (lazy loading, remote calls, security). Facade puts a new, simpler interface in front of a whole subsystem.",
                 twists=["Is `InputStreamReader` an adapter or a decorator?"], trap=True),
            card("What problems do you hit with the observer pattern in production?",
                 "Memory leaks from listeners never removed, `ConcurrentModificationException` when a listener unsubscribes during notification, one slow or throwing listener blocking the rest, and unclear threading. Fixes: unsubscribe handles or weak references, `CopyOnWriteArrayList`, per-listener try/catch, async dispatch.",
                 twists=["Why was `java.util.Observable` deprecated?"]),
            card("Template method vs strategy: which do you prefer?",
                 "Template method uses inheritance: the base class fixes the steps and subclasses override some. Strategy uses composition: the varying part is passed in. Strategy is usually more flexible (change at runtime, combine several, no single-superclass limit); template method fits when the skeleton must be enforced, as in `HttpServlet`.",
                 twists=["What goes wrong if a base class constructor calls one of the template's abstract steps?"], trap=True),
        ],
        checks=[
            predict("""
                import java.util.*;

                public class Main {
                    record Player(String name, int runs, int balls) { }
                    public static void main(String[] args) {
                        List<Player> squad = new ArrayList<>(List.of(
                            new Player("Rohit", 45, 30), new Player("Virat", 45, 40), new Player("Gill", 60, 50)));
                        Comparator<Player> byRuns = Comparator.comparingInt(Player::runs).reversed();
                        Comparator<Player> byStrikeRate = Comparator.comparingDouble(p -> -100.0 * p.runs() / p.balls());
                        squad.sort(byRuns.thenComparing(Player::name));
                        System.out.println(squad.stream().map(Player::name).toList());
                        squad.sort(byStrikeRate);
                        System.out.println(squad.get(0).name());
                    }
                }
                """, ["[Gill, Rohit, Virat]\nRohit", "[Gill, Virat, Rohit]\nRohit", "[Rohit, Virat, Gill]\nGill", "[Gill, Rohit, Virat]\nGill"], 0,
                    "Runs descending puts Gill first; Rohit and Virat tie on 45 and `thenComparing` orders them by name. Strike rates are 150, 112.5 and 120, and the negated key sorts the highest first: Rohit."),
            predict("""
                import java.util.*;
                import java.util.function.*;

                public class Main {
                    static final List<Consumer<Integer>> listeners = new ArrayList<>();
                    public static void main(String[] args) {
                        Consumer<Integer> once = new Consumer<>() {
                            public void accept(Integer runs) { System.out.println("once " + runs); listeners.remove(this); }
                        };
                        listeners.add(once);
                        listeners.add(r -> System.out.println("board " + r));
                        listeners.add(r -> System.out.println("app " + r));
                        for (Consumer<Integer> l : listeners) l.accept(4);
                    }
                }
                """, ["once 4\nError: ConcurrentModificationException", "once 4\nboard 4\napp 4", "once 4\napp 4", "Error: ConcurrentModificationException"], 0,
                    "The first listener prints, then removes itself from the list being iterated. The iterator's next call sees the changed list and throws. A `CopyOnWriteArrayList` would let the loop finish."),
            predict("""
                public class Main {
                    interface Item { int paise(); String label(); }
                    record Chai() implements Item {
                        public int paise() { return 2000; }
                        public String label() { return "chai"; }
                    }
                    record Elaichi(Item in) implements Item {
                        public int paise() { return in.paise() + 500; }
                        public String label() { return in.label() + "+elaichi"; }
                    }
                    record Large(Item in) implements Item {
                        public int paise() { return in.paise() * 2; }
                        public String label() { return in.label() + "+large"; }
                    }
                    public static void main(String[] args) {
                        Item a = new Large(new Elaichi(new Chai()));
                        Item b = new Elaichi(new Large(new Chai()));
                        System.out.println(a.label() + "=" + a.paise());
                        System.out.println(b.label() + "=" + b.paise());
                    }
                }
                """, ["chai+elaichi+large=5000\nchai+large+elaichi=4500",
                      "chai+elaichi+large=4500\nchai+large+elaichi=5000",
                      "large+elaichi+chai=5000\nelaichi+large+chai=4500",
                      "chai+elaichi+large=5000\nchai+large+elaichi=5000"], 0,
                    "Each decorator delegates inward first, so labels build from the core outward. Order matters: (2000 + 500) x 2 = 5000, but 2000 x 2 + 500 = 4500."),
            predict("""
                public class Main {
                    static abstract class Report {
                        final String run() { return header() + body() + footer(); }
                        String header() { return "["; }
                        abstract String body();
                        String footer() { return "]"; }
                    }
                    static class Gst extends Report { String body() { return "GST 18%"; } }
                    static class Daily extends Report {
                        String body() { return "sales 42"; }
                        @Override String footer() { return " | end]"; }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Gst().run());
                        System.out.println(new Daily().run());
                    }
                }
                """, ["[GST 18%]\n[sales 42 | end]", "[GST 18%]\n[sales 42]", "GST 18%\nsales 42 | end", "Error: CompileError"], 0,
                    "`run()` is the fixed skeleton. `Gst` fills only the required step; `Daily` also overrides the `footer` hook. Being `final`, `run()` itself can't be overridden."),
            concept("`InputStreamReader` wraps an `InputStream` and exposes a `Reader`. Which pattern is it?",
                    ["Adapter: it turns a byte-stream interface into a character-stream interface", "Decorator: it adds buffering",
                     "Facade: it hides the whole I/O package", "Observer: it notifies on new bytes"], 0,
                    "The interface changes from `InputStream` to `Reader`, which is the adapter's job. `BufferedReader` wrapping a `Reader` keeps the interface: that's a decorator."),
            concept("Which statement about decorators is true?",
                    ["They share the wrapped object's interface, so they can be stacked in any order", "They must extend the class they decorate",
                     "The wrapping order never changes the result", "They work only with abstract classes"], 0,
                    "Decorators implement the same interface and hold a delegate, which is what makes stacking possible. Since each one runs before or after delegating, order can change the result."),
            review("An AI wrote this decorator to count bytes uploaded. What's wrong?", """
                class CountingInputStream extends FilterInputStream {
                    long count;
                    CountingInputStream(InputStream in) { super(in); }

                    @Override public int read() throws IOException {
                        int b = super.read();
                        if (b != -1) count++;
                        return b;
                    }
                }
                // used as: new CountingInputStream(fileStream).readAllBytes()
                """, ["It overrides only read(); FilterInputStream's bulk read(byte[], int, int) goes straight to the wrapped stream, so bulk reads aren't counted",
                      "Line 3: FilterInputStream has no constructor taking an InputStream",
                      "Line 6: super.read() causes infinite recursion",
                      "Nothing is wrong"], 0,
                     "A decorator must cover every path the callers use. Override `read(byte[], int, int)` too (and `skip`), adding the returned count when it's positive."),
            review("An AI used template method for importers. What does `new CsvImporter(\"upi.csv\")` log, and why?", """
                abstract class Importer {
                    Importer() { System.out.println("starting " + source()); }
                    abstract String source();
                }

                class CsvImporter extends Importer {
                    private final String file;
                    CsvImporter(String file) { this.file = file; }
                    String source() { return file; }
                }
                """, ["`starting null`: the base constructor calls an overridable method before the subclass assigns `file`",
                      "`starting upi.csv`: fields are set before any constructor runs",
                      "It doesn't compile: abstract classes can't have constructors",
                      "It throws NullPointerException on line 2"], 0,
                     "The superclass constructor runs first, while `file` still holds its default `null`. Never call overridable steps from a constructor; call the template method after construction."),
            scenario("You switch SMS vendors twice a year, and each vendor's SDK has different method names and exception types. Business code calls `smsSdk.sendTextV2(...)` in 30 places. What do you introduce?",
                     ["Your own `Notifier` interface plus one adapter class per vendor; business code sees only `Notifier`",
                      "A decorator around each call site", "A singleton holding the current SDK", "Copy the SDK's source into the project"], 0,
                    "An adapter converts the vendor's interface into the one your code owns. Switching vendors becomes one new adapter and one wiring change."),
            scenario("Every API request must pass auth, then rate limiting, then input validation, and each step may reject it with a different error. Teams keep adding steps. Which structure fits?",
                     ["Chain of responsibility: a list of handlers, each rejects or passes to the next", "Template method with one 400-line base class",
                      "Observer: notify all checks at once and ignore results", "Prototype: clone a validated request"], 0,
                    "This is the servlet filter model. Each check stays small, order is explicit, and adding a check means adding a handler."),
            fill("Fill in the strategy so the cheapest order comes first and it prints `B`.", """
                record Order(String id, int amount) { }
                var orders = new ArrayList<>(List.of(new Order("A", 300), new Order("B", 100), new Order("C", 200)));
                Comparator<Order> strategy = Comparator.comparingInt(____);
                orders.sort(strategy);
                System.out.println(orders.get(0).id());
                """, ["Order::amount", "o -> -o.amount()", "Order::id", "o -> o.id().length()"], 0,
                 "`comparingInt` needs a function returning an int key. Negating the amount puts the dearest first, `Order::id` returns a String and doesn't compile, and equal id lengths leave the list as it was.",
                 expect="B"),
            order("Order the lines so the approval chain prints `lead manager director`.", [
                "interface Approver { String approve(int amount); }",
                "Approver manager = a -> a <= 50000 ? \"manager\" : \"director\";",
                "Approver lead = a -> a <= 5000 ? \"lead\" : manager.approve(a);",
                "System.out.println(lead.approve(2000) + \" \" + lead.approve(20000) + \" \" + lead.approve(90000));",
            ], "A lambda can only use a local variable already declared, so `manager` must exist before `lead`, and the interface before both. Each handler answers or passes the request up.",
                expect="lead manager director"),
        ],
        hook=hook(
            "A Mumbai dabbawala network: you choose the route (strategy), the office bell rings for everyone who signed up (observer), each tiffin gets wrapped in another cloth with a label (decorator), a plug converter for a foreign charger (adapter), one dispatcher who handles the whole delivery for you (facade), and a complaint that goes clerk, supervisor, manager until someone fixes it (chain).",
            "Pass the algorithm, notify subscribers, wrap with the same interface, convert the interface, simplify the subsystem, pass it along.",
        ),
    ),
    topic(
        "java-des-lld", "Low-level design rounds in Java", "interview", 3, 6, 40,
        covers=[
            "Clarify requirements and scope first, then find the nouns (classes) and verbs (methods)",
            "Classic problems: parking lot, elevator, Splitwise, BookMyShow-style seat booking",
            "Class diagrams in words: has-a, is-a, uses, and multiplicities",
            "Concurrency in the design: booking the same seat, in one JVM (locks, putIfAbsent) and across servers (DB constraint, row lock, optimistic version, TTL holds)",
            "Extensibility questions: new vehicle type, new pricing, new split type, answered with strategies and enums",
            "Writing the core classes in the round: enums, records, one service, in-memory repositories, a tiny demo",
            "How the round is graded and how to spend 45-60 minutes",
        ],
        brief=md("""
            - Spend the first 5 minutes asking questions: scale, actors, must-have vs nice-to-have. Write the agreed scope down.
            - **Nouns become classes, verbs become methods**: "a *driver* *parks* a *vehicle* in a *spot*" gives `Vehicle`, `Spot`, `ParkingLot.park(vehicle)`.
            - Describe relationships in words: `ParkingLot` has many `Floor`s, a `Floor` has many `Spot`s, `Car` is a `Vehicle`, `Gate` uses a `FeeStrategy`.
            - Know the classics: parking lot, elevator, Splitwise, BookMyShow, plus a vending machine or rate limiter.
            - Concurrency is where FAANG rounds go deep: two users, one seat. One JVM: `putIfAbsent` or a lock. Many servers: a unique constraint or row lock in the database.
            - Expect "now add X": keep varying rules (pricing, allocation, split type) behind interfaces.
            - Write real code: enums, records, a service, a small `main`.
            - **Trap:** jumping into code before agreeing on scope, then building the wrong system well.
        """),
        deep=md("""
            ### How the round runs
            A typical 45-60 minute plan: requirements (5 min), entities and relationships (10), core code (20-25), concurrency and extensions (10). Interviewers grade clarity of requirements, sensible class boundaries, working code for the main flow, and how calmly you handle "what if".

            ### Requirements first
            For a parking lot, ask before drawing anything: How many floors? Which vehicle types? Spot sizes? Hourly or flat pricing? Multiple entry gates at once? Payment in scope? Say what you will *not* build ("no reservations, no payment gateway") so time goes to what matters.

            ### Nouns, verbs and a diagram in words
            From "a driver enters at a gate, gets a ticket for a free spot that fits the vehicle, and pays on exit", you get:

            - `ParkingLot` 1 has * `Floor`; `Floor` 1 has * `Spot`
            - `Spot` has a `SpotSize`; holds 0..1 `Vehicle`
            - `Vehicle` is a record with a `VehicleType`; `Car`/`Bike` subclasses are rarely needed
            - `Ticket` links `Vehicle`, `Spot`, entry time
            - `ParkingLot` uses an `AllocationStrategy` (nearest, smallest fitting) and a `FeeStrategy` (hourly, weekend surge)

            Saying "is-a", "has-a" and "uses" with counts is enough; nobody expects perfect UML.

            ### The classics in one line each
            | Problem | Core classes | Where it gets hard |
            |---|---|---|
            | Parking lot | `ParkingLot`, `Floor`, `Spot`, `Ticket`, `FeeStrategy` | many gates assigning the same spot |
            | Elevator | `Elevator`, `Request`, `Controller`, state `IDLE/UP/DOWN` | scheduling: finish one direction first (SCAN), pick which lift serves a call |
            | Splitwise | `User`, `Expense`, `Split` (equal, exact, percent), `BalanceSheet` | rounding paise, simplifying debts |
            | BookMyShow | `Movie`, `Theatre`, `Screen`, `Show`, `ShowSeat` (AVAILABLE/HELD/BOOKED) | two users grabbing the same seats, hold expiry |

            For Splitwise, store money as `long` paise and give the leftover paise of `10000 / 3` to someone explicitly; `double` loses money. To simplify debts, compute each person's net balance, then repeatedly match the largest creditor with the largest debtor (two heaps), which needs at most n-1 payments.

            ### Concurrency: the same seat, twice
            Inside one JVM, booking several seats must be all-or-nothing:

            ```java
            enum SeatState { AVAILABLE, HELD, BOOKED }
            final class ShowSeats {
                private final Map<String, SeatState> state = new HashMap<>();
                synchronized boolean hold(List<String> seats) {
                    boolean allFree = seats.stream()
                        .allMatch(s -> state.getOrDefault(s, SeatState.AVAILABLE) == SeatState.AVAILABLE);
                    if (!allFree) return false;
                    seats.forEach(s -> state.put(s, SeatState.HELD));
                    return true;
                }
            }
            ```
            One lock per show keeps different shows independent. For a single key, `ConcurrentHashMap.putIfAbsent(seat, user) == null` is atomic. A plain `HashMap` with `if (!map.containsKey(seat)) map.put(...)` is a check-then-act race.

            Real systems run many app servers, so in-memory locks aren't enough. Then:
            - a **unique constraint** on `(show_id, seat_id)` in the bookings table, so the second insert fails;
            - `SELECT ... FOR UPDATE` (pessimistic row lock) inside a transaction;
            - an **optimistic** `version` column: `UPDATE ... WHERE version = ?` and retry if no row changed;
            - a **hold with TTL** (for example Redis `SET seat:42:A7 user NX EX 600`) so unpaid holds expire after 10 minutes.

            Mention idempotency too: a payment callback that arrives twice must not book twice.

            ### Extensibility questions
            "Add EV charging spots", "weekend pricing", "split by shares": the interviewer is checking open/closed. Keep the varying rule behind an interface (`FeeStrategy`, `SplitStrategy`, `AllocationStrategy`) and choose it by configuration. Enums work well for fixed sets (`SpotSize`), with a `Map<VehicleType, Set<SpotSize>>` for which vehicle fits where.

            ### Writing the code in the round
            Write what compiles and runs, in this order: enums and records, the main service with two or three methods, an in-memory repository behind an interface, custom exceptions for invalid states (`SpotUnavailableException`), and a few lines of `main` that exercise the flow. Skip getters and setters; records give them. Name things from the problem's words. Say out loud what you'd add with more time (persistence, tests, metrics).

            Use it when: the round says "design the classes", "machine coding" or "LLD". Flipkart, Swiggy and many Indian startups run 60-90 minute machine-coding rounds where working code matters more than diagrams.
        """),
        interview=[
            card("Design a parking lot. Where do you start?",
                 "With questions: floors, vehicle and spot types, pricing model, number of gates, whether payment is in scope. Then entities (`ParkingLot`, `Floor`, `Spot`, `Vehicle`, `Ticket`), relationships, and the main flows `park` and `exit`, with allocation and fee rules as strategies.",
                 twists=["Two gates try to assign the last spot at the same moment. What happens in your design?",
                         "How would you add monthly passes without touching the fee code?"]),
            card("How do you stop two users booking the same seat in a BookMyShow-style system?",
                 "In one process, an atomic operation per seat (`putIfAbsent`) or a lock per show that checks and holds all requested seats together. Across servers, the database decides: a unique constraint on (show, seat), a row lock with `SELECT ... FOR UPDATE`, or an optimistic version check, plus a time-limited hold so unpaid seats are released.",
                 twists=["Why isn't `synchronized` enough once you run three app servers?",
                         "A user asks for 4 seats; 3 are free. What should happen?"], trap=True),
            card("How does an elevator decide which floor to serve next?",
                 "Common answer: keep moving in the current direction while there are requests ahead (SCAN/LOOK), then reverse. Requests sit in sorted sets per direction. With several lifts, a controller assigns each hall call to the lift with the lowest estimated arrival cost.",
                 twists=["Lift at floor 5 going up, requests at 2, 8, 6, 1, 9. In what order are they served?"]),
            card("In Splitwise, how do you minimise the number of payments?",
                 "Compute each person's net balance (paid minus owed). Repeatedly settle the largest creditor against the largest debtor using two heaps; each step zeroes at least one person, so at most n-1 payments. Finding the true minimum is NP-hard in general, so this greedy is the expected answer.",
                 twists=["Why should balances be stored in paise as `long`, not `double`?"]),
            card("What do interviewers look for in an LLD round?",
                 "Clear requirements and scope, classes with single responsibilities, sensible use of interfaces where rules vary, working code for the main flow, and good answers on concurrency and extensions. Over-engineering with ten patterns scores worse than a clean, runnable core.",
                 twists=["The interviewer says 'just code it'. Do you still ask questions?"]),
        ],
        checks=[
            predict("""
                import java.util.*;

                public class Main {
                    enum Size { BIKE, CAR, TRUCK }
                    record Spot(String id, Size size) { }
                    static final List<Spot> free = new ArrayList<>(List.of(
                        new Spot("T1", Size.TRUCK), new Spot("C2", Size.CAR), new Spot("B1", Size.BIKE), new Spot("C1", Size.CAR)));
                    static String park(Size v) {
                        Optional<Spot> best = free.stream()
                            .filter(s -> s.size().compareTo(v) >= 0)
                            .min(Comparator.comparing(Spot::size).thenComparing(Spot::id));
                        best.ifPresent(free::remove);
                        return best.map(Spot::id).orElse("FULL");
                    }
                    public static void main(String[] args) {
                        System.out.println(park(Size.CAR) + " " + park(Size.BIKE) + " " + park(Size.BIKE) + " " + park(Size.TRUCK) + " " + park(Size.TRUCK));
                    }
                }
                """, ["C1 B1 C2 T1 FULL", "C2 B1 C1 T1 FULL", "C1 B1 T1 C2 FULL", "C1 B1 FULL T1 FULL"], 0,
                    "The rule picks the smallest spot that fits, ties broken by id. The second bike gets a car spot (C2) because no bike spot is left, and the second truck finds nothing."),
            predict("""
                import java.util.*;

                public class Main {
                    static final Map<String, Long> net = new TreeMap<>();
                    static void expense(String paidBy, long paise, String... among) {
                        long share = paise / among.length;
                        net.merge(paidBy, paise, Long::sum);
                        for (String p : among) net.merge(p, -share, Long::sum);
                    }
                    public static void main(String[] args) {
                        expense("Asha", 30000, "Asha", "Ravi", "Meena");
                        expense("Ravi", 9000, "Ravi", "Meena");
                        System.out.println(net);
                        System.out.println(net.values().stream().mapToLong(Long::longValue).sum());
                    }
                }
                """, ["{Asha=20000, Meena=-14500, Ravi=-5500}\n0", "{Asha=20000, Ravi=-5500, Meena=-14500}\n0",
                      "{Asha=30000, Meena=-14500, Ravi=-1000}\n14500", "{Asha=20000, Meena=-14500, Ravi=-5500}\n-39000"], 0,
                    "Asha paid 30000 and owes 10000: +20000. Ravi owes 10000 and 4500 but paid 9000: -5500. Meena owes 14500. A `TreeMap` prints keys sorted, and net balances always sum to zero."),
            predict("""
                import java.util.concurrent.*;
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) {
                        ConcurrentHashMap<String, String> seats = new ConcurrentHashMap<>();
                        AtomicInteger wins = new AtomicInteger();
                        try (ExecutorService pool = Executors.newFixedThreadPool(8)) {
                            for (int i = 0; i < 100; i++) {
                                String user = "user" + i;
                                pool.submit(() -> { if (seats.putIfAbsent("A1", user) == null) wins.incrementAndGet(); });
                            }
                        }
                        System.out.println(wins.get() + " " + seats.size());
                    }
                }
                """, ["1 1", "100 1", "8 1", "It varies from run to run"], 0,
                    "`putIfAbsent` is atomic: exactly one thread sees `null` and wins; the rest get the winner's name back. Closing the executor (Java 19+) waits for all tasks before printing."),
            predict("""
                TreeSet<Integer> requests = new TreeSet<>(List.of(2, 8, 6, 1, 9));
                int current = 5;
                List<Integer> route = new ArrayList<>(requests.tailSet(current, false));
                route.addAll(requests.headSet(current, false).descendingSet());
                System.out.println(route);
                """, ["[6, 8, 9, 2, 1]", "[6, 8, 9, 1, 2]", "[1, 2, 6, 8, 9]", "[6, 2, 8, 1, 9]"], 0,
                    "Going up from floor 5, the lift serves everything above in rising order, then reverses and serves the floors below in falling order: the SCAN/LOOK idea, made easy by a sorted set."),
            concept("The interviewer says 'Design Splitwise'. What should your first two minutes produce?",
                    ["Agreed scope: users, groups, split types, whether debt simplification and currencies are in", "A full class diagram with 15 classes",
                     "The database schema", "A choice of web framework"], 0,
                    "Requirements decide everything else. Five questions up front prevent building features nobody asked for and missing the one they wanted."),
            concept("Why is an in-memory `synchronized` block NOT enough to prevent double booking in production?",
                    ["Each app server has its own JVM and its own lock, so two servers can book the same seat", "`synchronized` doesn't work on methods",
                     "`synchronized` is slower than a database", "Locks are released when the GC runs"], 0,
                    "A Java lock only coordinates threads in one process. With several servers, the shared database (constraint, row lock, version check) or a shared store like Redis must make the final decision."),
            review("An AI wrote this seat booking for a movie app. What's the bug?", """
                class BookingService {
                    private final Map<String, String> booked = new HashMap<>();

                    boolean book(String seat, String user) {
                        if (booked.containsKey(seat)) return false;
                        booked.put(seat, user);
                        return true;
                    }
                }
                // called from many request threads at once
                """, ["Lines 5-6: check-then-act on a shared HashMap; two threads can both pass the check and double-book (and HashMap isn't thread-safe)",
                      "Line 2: the map should be a TreeMap", "Line 4: it should return void",
                      "Nothing is wrong: put overwrites safely"], 0,
                     "Two threads can both see the seat free before either writes. Use `ConcurrentHashMap.putIfAbsent(seat, user) == null`, or a lock, and in a multi-server setup let the database enforce uniqueness."),
            review("An AI wrote the equal split for an expense app. What's wrong?", """
                Map<String, Double> split(double amount, List<String> people) {
                    Map<String, Double> shares = new HashMap<>();
                    for (String p : people) shares.put(p, amount / people.size());
                    return shares;
                }
                // split(100.0, List.of("A", "B", "C"))
                """, ["It uses double for money; 100/3 gives 33.333..., and shares can't be paid exactly or sum back. Use long paise and hand out the leftover paise",
                      "Line 3: dividing by people.size() throws if size is 3", "Line 2: HashMap can't hold Double values",
                      "Nothing is wrong"], 0,
                     "Store money as integer paise (or `BigDecimal`). 10000 paise / 3 = 3333 each with 1 left over, which you give to one person so the total stays exactly 10000."),
            scenario("Mid-round, the interviewer adds: 'Now support EV spots with chargers, and EVs pay a charging fee.' Your `ParkingLot.park` has `if (vehicle is Car) ... else if (Bike)`. What's the strong answer?",
                     ["Move fit and fee rules into strategies (`AllocationStrategy`, `FeeStrategy`) and a vehicle-to-spot-type map, so EV is new config plus one fee rule",
                      "Add another `else if` for EV", "Create `ElectricCarParkingLot extends ParkingLot`", "Say EVs are out of scope"], 0,
                    "The interviewer is testing open/closed. Rules that vary belong behind interfaces; the core `park` flow shouldn't change for each new vehicle."),
            scenario("BookMyShow: users pick seats, then have 10 minutes to pay. Many abandon payment. What design keeps seats from being stuck?",
                     ["Hold seats with an expiry time (status HELD until T, or a TTL key); a payment after expiry fails, and expired holds go back to AVAILABLE",
                      "Mark seats BOOKED on selection and refund later", "Never hold; check availability only at payment time",
                      "Run a nightly job to free seats"], 0,
                    "A time-limited hold gives the payer a fair window while making sure abandoned seats return quickly. The payment step must check the hold is still valid."),
            fill("Fill the blank so the first booking succeeds and the second is rejected, printing `booked` then `already taken`.", """
                var seats = new java.util.concurrent.ConcurrentHashMap<String, String>();
                for (String user : List.of("Asha", "Ravi")) {
                    boolean ok = seats.putIfAbsent("A1", user) == ____;
                    System.out.println(ok ? "booked" : "already taken");
                }
                """, ["null", "user", "\"A1\"", "true"], 0,
                 "`putIfAbsent` returns the previous value, or `null` when the key was free. Comparing with `user` or the seat id is always false here, and comparing a String with `true` doesn't compile.",
                 expect="booked\nalready taken"),
            order("Put the steps of a 60-minute LLD round in the order that scores best.", [
                "Ask questions and write down the agreed scope",
                "List the nouns and verbs: entities and their actions",
                "Describe classes and relationships (has-a, is-a, uses)",
                "Write the core classes and a runnable main flow",
                "Discuss concurrency, edge cases and extensions",
            ], "Scope drives the entities, entities drive the classes, and code comes before the 'what if' discussion, which builds on it."),
        ],
        hook=hook(
            "Planning a cousin's wedding: first ask how many guests and what budget (requirements), list the people and jobs (nouns and verbs), decide who reports to whom (relationships), book the hall (code), then handle two families wanting the same date (concurrency) and the surprise sangeet (extension).",
            "Scope, nouns and verbs, relationships, runnable code, then concurrency and 'what if'.",
        ),
    ),
    topic(
        "java-des-architecture", "Layered, hexagonal and clean architecture in Java services", "interview", 2, 5, 28,
        covers=[
            "Controller, service, repository layers: what each one owns, and package by feature vs by layer",
            "Domain models vs DTOs: why you don't return entities from controllers",
            "Ports and adapters (hexagonal): the domain owns interfaces; REST, database, payment and clock are adapters",
            "Clean architecture's dependency rule: source code dependencies point inward",
            "Where validation belongs: format at the edge, business rules in the domain, uniqueness in the database",
            "Testing each layer: domain unit tests, services with fakes, web slices, repositories against a real database",
            "When the structure is overkill, and how to grow into it",
        ],
        brief=md("""
            - **Controller** speaks HTTP (parse, validate format, map errors to status codes). **Service** runs the use case and business rules. **Repository** loads and saves.
            - Return **DTOs** (often records) from controllers, not entities: no leaked `passwordHash`, a stable API, no lazy-loading surprises.
            - **Hexagonal / ports and adapters**: the domain declares interfaces (`PaymentGateway`, `OrderRepository`, even `Clock`); REST controllers, JPA and a Razorpay client are adapters around it.
            - **Clean architecture** rule: dependencies point inward. Domain code never imports Spring, JPA or HTTP types.
            - Validation: request format at the edge, invariants in domain constructors, uniqueness as a database constraint.
            - Test the domain with plain unit tests, services with fakes, and adapters against the real thing (Testcontainers).
            - **Trap:** four layers of mapping for a 3-screen CRUD app. Structure should match the size of the problem.
        """),
        deep=md("""
            ### Classic layers
            ```
            HTTP -> Controller -> Service -> Repository -> Database
            ```
            - **Controller**: turns JSON into a request DTO, checks format (`@Valid`), calls one service method, maps the result or exception to a response and status code. No business rules, no SQL.
            - **Service**: one method per use case (`placeOrder`, `cancelOrder`), transaction boundaries, business rules, calls to other ports.
            - **Repository**: persistence only.

            Prefer **package by feature** (`order/`, `payment/`, each with its controller, service, repository) over package by layer (`controllers/`, `services/`): related code sits together and package-private hides internals.

            ### Domain models vs DTOs
            A domain object holds behaviour and protects its invariants; a DTO is a plain shape for the wire.

            ```java
            record User(long id, String name, String email, String passwordHash) { }
            record UserResponse(String name, String email) {
                static UserResponse from(User u) { return new UserResponse(u.name(), u.email()); }
            }
            ```
            Returning the entity directly leaks fields (`passwordHash`, internal flags), ties your public API to the table layout, and with JPA can trigger lazy loading or infinite recursion during JSON serialisation. Map by hand or with MapStruct.

            ### Ports and adapters
            Alistair Cockburn's hexagonal architecture puts the domain in the middle. The domain defines **ports**, interfaces in its own terms; **adapters** connect them to the outside world.

            ```java
            // inside the domain
            interface PaymentGateway { PaymentResult charge(OrderId id, Money amount); }
            interface OrderRepository { Optional<Order> find(OrderId id); void save(Order o); }

            final class CheckoutService {
                private final PaymentGateway gateway;
                private final OrderRepository orders;
                private final java.time.Clock clock;   // time is a port too
                CheckoutService(PaymentGateway g, OrderRepository r, java.time.Clock c) { gateway = g; orders = r; clock = c; }
            }
            // outside: RazorpayGateway implements PaymentGateway, JpaOrderRepository implements OrderRepository,
            // OrderController and a Kafka listener call CheckoutService.
            ```
            Driving adapters (REST, CLI, message consumers) call into the domain; driven adapters (database, payment, email) are called by it. Swapping Postgres for DynamoDB, or the gateway for a fake in tests, touches only adapters.

            **Clean architecture** (Robert C. Martin) draws the same idea as circles: entities, then use cases, then interface adapters, then frameworks. The **dependency rule** says source code imports only point inward, so the domain compiles without Spring on the classpath.

            ### Where validation belongs
            | Kind | Example | Where |
            |---|---|---|
            | Format | email shape, field present, length | request DTO at the edge (Bean Validation) |
            | Invariant | amount > 0, seat count 1..6 | domain constructor (record compact constructor) |
            | Business rule | coupon not expired, user under credit limit | service or domain method |
            | Uniqueness | one account per phone number | database unique constraint (and a friendly check) |

            ```java
            record Amount(long paise) {
                Amount { if (paise <= 0) throw new IllegalArgumentException("amount must be positive"); }
            }
            ```
            An invalid `Amount` can't exist, so no later code needs to recheck it. A "check then insert" for uniqueness races under load; only the database constraint is final.

            ### Testing each layer
            - **Domain**: plain JUnit, no mocks, milliseconds per test. Most tests live here.
            - **Service**: in-memory fake repositories and a `Clock.fixed(...)`; mocks only for verifying calls to the outside.
            - **Controller**: a web slice (`@WebMvcTest`) checks JSON, status codes and validation with the service mocked.
            - **Repository**: against a real database (`@DataJpaTest` with Testcontainers), because SQL and mappings are exactly what can break.
            - A few end-to-end tests for the critical paths.

            ### When it's overkill
            A three-screen admin tool with simple CRUD doesn't need ports for everything. Signs of over-structure: the same fields mapped through four classes, interfaces that will only ever have one implementation and no fake, and changes that touch six files for one new column. Start with clear layers, package by feature, and extract a port when you need a second adapter or a test double. Grow the structure when the domain logic grows.

            Use it when: business rules are rich, the service will live for years, or several inputs and outputs (REST, Kafka, batch jobs) share the same logic.
        """),
        interview=[
            card("What belongs in the controller, the service and the repository?",
                 "Controller: HTTP concerns (parsing, format validation, status codes, DTO mapping). Service: use cases, business rules and transaction boundaries. Repository: reading and writing persistent data. Business logic in controllers or SQL in services are the usual smells.",
                 twists=["Where should `@Transactional` go, and why not on the controller?"]),
            card("Why not return JPA entities straight from REST controllers?",
                 "It leaks internal fields, couples the public API to the database schema, and can trigger lazy loading (N+1 queries or `LazyInitializationException`) or infinite recursion on bidirectional relations during serialisation. A response DTO fixes the shape and the contents.",
                 twists=["Name one case where returning the entity is acceptable."], trap=True),
            card("Explain hexagonal architecture.",
                 "The domain sits in the centre and defines ports, interfaces in its own language for what it needs (repository, payment, clock) and what it offers (use cases). Adapters implement or call those ports: REST controllers, JPA repositories, Kafka consumers, a payment client. Dependencies point from adapters to the domain, so infrastructure can be swapped or faked.",
                 twists=["Is a Spring `JpaRepository` interface a port or an adapter?",
                         "Why is `java.time.Clock` worth injecting?"]),
            card("Where does validation go in a layered Java service?",
                 "Format checks at the edge on the request DTO, invariants in domain constructors so invalid objects can't exist, business rules in the service or domain, and uniqueness enforced by a database constraint, since an application-level check races.",
                 twists=["A user registers the same phone number from two devices at once. Which layer stops the duplicate?"], trap=True),
            card("When is clean or hexagonal architecture overkill?",
                 "For small CRUD apps, prototypes and short-lived tools where there's little business logic: the extra interfaces and mappings cost more than they save. Start with clear layers and package by feature, and add ports when a second adapter or a real need for fakes shows up.",
                 twists=["How would you convince a team to move an existing layered app towards ports and adapters gradually?"]),
        ],
        checks=[
            predict("""
                import java.util.*;

                public class Main {
                    static class DuplicateException extends RuntimeException { }
                    static class Repo {
                        private final Set<String> phones = new HashSet<>();
                        boolean exists(String p) { return phones.contains(p); }
                        void save(String p) { phones.add(p); }
                    }
                    static class Service {
                        private final Repo repo;
                        Service(Repo r) { repo = r; }
                        void register(String phone) {
                            if (repo.exists(phone)) throw new DuplicateException();
                            repo.save(phone);
                        }
                    }
                    static class Controller {
                        private final Service svc;
                        Controller(Service s) { svc = s; }
                        int post(String phone) {
                            if (phone == null || !phone.matches("\\\\d{10}")) return 400;
                            try { svc.register(phone); return 201; }
                            catch (DuplicateException e) { return 409; }
                        }
                    }
                    public static void main(String[] args) {
                        Controller c = new Controller(new Service(new Repo()));
                        System.out.println(c.post("9876543210") + " " + c.post("9876543210") + " " + c.post("98765"));
                    }
                }
                """, ["201 409 400", "201 201 400", "201 409 201", "Error: DuplicateException"], 0,
                    "The controller checks format (400) and maps the service's domain exception to 409. The service owns the duplicate rule; the repository only stores. Each layer has one job."),
            predict("""
                public class Main {
                    record User(long id, String name, String email, String passwordHash) { }
                    record UserResponse(String name, String email) {
                        static UserResponse from(User u) { return new UserResponse(u.name(), u.email()); }
                    }
                    public static void main(String[] args) {
                        User u = new User(7, "Asha", "asha@example.in", "$2a$10$abc");
                        System.out.println(UserResponse.from(u));
                    }
                }
                """, ["UserResponse[name=Asha, email=asha@example.in]",
                      "UserResponse[name=Asha, email=asha@example.in, passwordHash=$2a$10$abc]",
                      "User[id=7, name=Asha, email=asha@example.in, passwordHash=$2a$10$abc]",
                      "Error: CompileError"], 0,
                    "The DTO has only the fields the API should expose, so the hash never leaves the service. Its record `toString` prints just those two components."),
            predict("""
                import java.time.*;

                public class Main {
                    static String fee(Clock clock) {
                        int h = LocalTime.now(clock).getHour();
                        return (h >= 22 || h < 6) ? "night surge" : "normal";
                    }
                    public static void main(String[] args) {
                        Instant t = Instant.parse("2026-12-23T18:30:00Z");
                        System.out.println(fee(Clock.fixed(t, ZoneId.of("Asia/Kolkata"))));
                        System.out.println(fee(Clock.fixed(t, ZoneOffset.UTC)));
                    }
                }
                """, ["night surge\nnormal", "normal\nnormal", "normal\nnight surge", "night surge\nnight surge"], 0,
                    "18:30 UTC is midnight in India (UTC+5:30), so the surge applies there, while in UTC it's 18:30. Injecting a `Clock` turns time into a port that tests can fix."),
            predict("""
                public class Main {
                    record Amount(long paise) {
                        Amount { if (paise <= 0) throw new IllegalArgumentException("amount must be positive"); }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Amount(500));
                        System.out.println(new Amount(-1));
                    }
                }
                """, ["Amount[paise=500]\nError: IllegalArgumentException", "Amount[paise=500]\nAmount[paise=-1]",
                      "Error: IllegalArgumentException", "Amount[paise=500]\nError: CompileError"], 0,
                    "The compact constructor guards the invariant, so a non-positive `Amount` can never be created. Later layers can trust every `Amount` they receive."),
            concept("In ports and adapters, which import would break the dependency rule?",
                    ["`CheckoutService` (domain) imports `RazorpayClient` (adapter)", "`RazorpayGateway` (adapter) imports `PaymentGateway` (port)",
                     "`OrderController` imports `CheckoutService`", "`JpaOrderRepository` imports the domain `Order`"], 0,
                    "Dependencies must point inward. Adapters may import the domain, but the domain must not know any adapter; it talks to `PaymentGateway`, which Razorpay's adapter implements."),
            concept("Users can register one account per phone number. Where is the duplicate finally prevented under concurrent sign-ups?",
                    ["A unique constraint on the phone column in the database", "A regex on the request DTO",
                     "An `if (repo.exists(phone))` check in the service", "The controller's try/catch"], 0,
                    "Two requests can both pass an application check before either inserts. Only the database constraint is atomic; the service check just gives a friendlier error in the common case."),
            review("An AI wrote this Spring endpoint. What's the main design problem?", """
                @RestController
                class UserController {
                    @Autowired UserRepository repo;   // JPA repository of User entities

                    @GetMapping("/users/{id}")
                    User get(@PathVariable long id) {
                        return repo.findById(id).orElseThrow();
                    }
                }
                // User has fields: id, name, email, passwordHash, List<Order> orders (lazy)
                """, ["Line 7: it returns the JPA entity, leaking passwordHash and risking lazy-loading errors or N+1 queries during JSON serialisation; return a DTO",
                      "Line 5: GET mappings can't take a path variable", "Line 3: repositories can't be autowired",
                      "Nothing is wrong: Spring hides private fields"], 0,
                     "Serialisers use getters, so `passwordHash` and `orders` are written out, loading orders lazily or failing outside the session. Map to a `UserResponse` record. Field injection and skipping the service layer are smaller smells."),
            review("An AI defined this port in the domain package. What's wrong with it?", """
                package shop.order.domain;

                import java.sql.ResultSet;

                public interface OrderRepository {
                    ResultSet findByCustomer(String customerId);
                    void save(Order order);
                }
                """, ["Line 6: the port leaks a JDBC type into the domain; return List<Order> (or Optional<Order>) in domain terms",
                      "Line 5: interfaces can't live in a domain package", "Line 7: save must return the saved id",
                      "Nothing is wrong: ResultSet is part of the JDK"], 0,
                     "A port should speak the domain's language. Returning `ResultSet` ties every caller to JDBC and makes an in-memory fake or a NoSQL adapter impossible."),
            scenario("A college fest team needs an internal admin page to edit 3 tables, used by 4 volunteers for two weeks. A teammate proposes full hexagonal architecture with ports for everything. What do you say?",
                     ["It's overkill: a simple controller-service-repository app (or even a generated admin) is enough for short-lived CRUD",
                      "Agree: every app needs ports and adapters", "Use microservices, one per table", "Skip the database and use static fields"], 0,
                    "Structure pays off with rich logic and a long life. For a short-lived CRUD tool, extra layers cost time and give nothing back."),
            scenario("Which testing mix fits a layered order service best?",
                     ["Many fast domain unit tests, service tests with fakes, a web slice for controllers, repository tests on a real database via Testcontainers, a few end-to-end tests",
                      "Only end-to-end tests through the UI", "Mock everything, including the database queries, in every test",
                      "Only repository tests, since the database is the source of truth"], 0,
                    "Test each layer with the cheapest test that can catch its bugs: pure logic in unit tests, HTTP mapping in slices, and SQL against a real database."),
            fill("Fill the blank so the response DTO prints `UserDto[name=Asha, email=asha@example.in]`.", """
                record User(String name, String email, String passwordHash) { }
                record UserDto(String name, String email) { }
                User u = new User("Asha", "asha@example.in", "$2a$10$xyz");
                UserDto dto = new UserDto(u.name(), ____);
                System.out.println(dto);
                """, ["u.email()", "u.passwordHash()", "u.name()", "email"], 0,
                 "The DTO copies only the public fields. Passing the hash would leak it, `u.name()` puts the wrong value in, and a bare `email` isn't a variable in scope.",
                 expect="UserDto[name=Asha, email=asha@example.in]"),
            order("Order the lines so the composition root wires a repository into a use case and it prints `[ORD-7]`.", [
                "interface OrderRepo { void save(String id); List<String> all(); }",
                "OrderRepo repo = new OrderRepo() { final List<String> store = new ArrayList<>(); public void save(String id) { store.add(id); } public List<String> all() { return store; } };",
                "Consumer<String> placeOrder = id -> repo.save(id.toUpperCase());",
                "placeOrder.accept(\"ord-7\");",
                "System.out.println(repo.all());",
            ], "Declare the port, then build the adapter, then the use case that captures it. Run the use case before printing what the repository holds.",
                expect="[ORD-7]"),
        ],
        hook=hook(
            "A railway station: the booking counter talks to passengers (controller), the reservation rules decide who gets a berth (service and domain), and the charting office keeps the records (repository). The rules don't care if the record is a paper register or a server; any office that follows the form can plug in (ports and adapters).",
            "Edges adapt, the core decides, dependencies point inward, and keep it as small as the problem.",
        ),
    ),
]

MEDIA = {
    "java-des-behavioural": [
        diagram(
            "Decorators wrap, adapters convert",
            "Each java.io decorator keeps the InputStream interface and adds one feature, so they stack. "
            "InputStreamReader is an adapter: it turns bytes into characters, and BufferedReader decorates that Reader.",
            [
                box("file", "FileInputStream", 0, 0, "raw bytes", "object"),
                box("gzip", "GZIPInputStream", 1, 0, "decorator: unzip", "plain"),
                box("buf", "BufferedInputStream", 2, 0, "decorator: buffer", "plain"),
                box("isr", "InputStreamReader", 3, 0, "adapter: bytes to chars", "accent"),
                box("br", "BufferedReader", 4, 0, "decorator: readLine()", "plain"),
                box("app", "your code", 4, 1, "sees a Reader", "name"),
            ],
            [
                arrow("file", "gzip", "wrapped by"), arrow("gzip", "buf", "wrapped by"),
                arrow("buf", "isr", "wrapped by"), arrow("isr", "br", "wrapped by"), arrow("br", "app"),
            ],
        ),
    ],
    "java-des-lld": [
        diagram(
            "Parking lot classes in one picture",
            "Solid arrows are has-a or creates; dashed arrows are uses. The rules that change most "
            "(which spot fits, how much to charge) sit behind strategy interfaces.",
            [
                box("lot", "ParkingLot", 1, 0, "park(), exit()", "accent"),
                box("floor", "Floor", 0, 1, "1 lot has * floors", "object"),
                box("spot", "Spot", 0, 2, "SpotSize, 0..1 Vehicle", "object"),
                box("ticket", "Ticket", 2, 1, "vehicle, spot, entry time", "object"),
                box("vehicle", "Vehicle", 1, 2, "record: number, type", "name"),
                box("alloc", "AllocationStrategy", 3, 0, "smallest fitting spot", "muted"),
                box("fee", "FeeStrategy", 3, 1, "hourly, weekend surge", "muted"),
            ],
            [
                arrow("lot", "floor", "has"), arrow("floor", "spot", "has"), arrow("lot", "ticket", "issues"),
                arrow("ticket", "vehicle"), arrow("ticket", "spot"),
                arrow("lot", "alloc", "uses", True), arrow("lot", "fee", "uses", True),
            ],
        ),
    ],
    "java-des-architecture": [
        diagram(
            "Ports and adapters",
            "The domain owns the port interfaces. Driving adapters on the left call the use cases; driven adapters on the right "
            "implement the ports. Every dependency points toward the domain.",
            [
                box("rest", "OrderController", 0, 0, "driving adapter", "plain"),
                box("kafka", "Kafka listener", 0, 2, "driving adapter", "plain"),
                box("uc", "CheckoutService", 2, 1, "use case + domain", "accent"),
                box("portpay", "PaymentGateway", 3, 0, "port (interface)", "name"),
                box("portrepo", "OrderRepository", 3, 2, "port (interface)", "name"),
                box("razor", "RazorpayGateway", 4, 0, "driven adapter", "object"),
                box("jpa", "JpaOrderRepository", 4, 2, "driven adapter", "object"),
            ],
            [
                arrow("rest", "uc", "calls"), arrow("kafka", "uc", "calls"),
                arrow("uc", "portpay", "uses"), arrow("uc", "portrepo", "uses"),
                arrow("razor", "portpay", "implements", True), arrow("jpa", "portrepo", "implements", True),
            ],
        ),
    ],
}
