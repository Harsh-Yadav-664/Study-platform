from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 2,
    "id": "java-oop",
    "title": "Object-oriented Java",
    "goal": "Model problems with classes, interfaces and records, and answer every OOP interview question.",
}

TOPICS = [
    topic(
        "java-oop-classes", "Classes, objects and constructors", "core", 3, 4, 18,
        covers=[
            "Fields, methods, constructors and this",
            "The default constructor and when it disappears",
            "Constructor chaining with this(...)",
            "Static fields and static blocks, instance initialiser blocks",
            "Object creation order",
            "Access modifiers: public, protected, package-private, private",
            "final fields and immutability",
        ],
        brief=md("""
            - A **class** has **fields** (state), **methods** (behaviour) and **constructors** (set up each `new` object).
            - `this` is the current object: `this.name = name;` copies the parameter into the field.
            - Write no constructor and Java adds a no-arg **default constructor**. Write any constructor and the default is gone.
            - `this(...)` calls another constructor of the same class; it must be the first statement.
            - `static` fields belong to the class (one copy). A `static { }` block runs once when the class is first used. An instance block `{ }` runs on every `new`.
            - Creation order: static init (once), then the parent constructor, then field initialisers and instance blocks in source order, then the constructor body.
            - Access: `private` (this class) < no modifier (package) < `protected` (package + subclasses) < `public`.
            - A `final` field must be assigned exactly once, by the end of every constructor.
            - **Trap:** `final List<String> items` stops reassigning `items`, not `items.add(...)`.
        """),
        deep=md("""
            ### A class and its constructors
            ```java
            public class Ticket {
                private static int issued = 0;          // one copy for the whole class
                private final String pnr;               // set once per object
                private final String from, to;
                private String berth;                   // can change

                public Ticket(String from, String to) {
                    this(from, to, "SL");               // chain to the main constructor
                }

                public Ticket(String from, String to, String berth) {
                    issued++;
                    this.pnr = "PNR" + issued;
                    this.from = from;
                    this.to = to;
                    this.berth = berth;
                }

                public String pnr() { return pnr; }
                public static int issued() { return issued; }
            }
            ```

            `new Ticket("NDLS", "BCT")` allocates the object on the heap with every field at its default (`0`, `false`, `null`), then runs the constructor. The short constructor delegates with `this(...)`, so the setup logic lives in one place. `this(...)` (or `super(...)`) must be the first statement, and a constructor can have only one of them.

            ### The default constructor
            If a class declares no constructor at all, the compiler adds `public Ticket() { super(); }` (with the class's own access). The moment you add `Ticket(String from, String to)`, `new Ticket()` stops compiling. Frameworks such as JPA and Jackson often need a no-arg constructor, so this bites in real projects.

            ### Static and instance initialisation
            ```java
            class Rates {
                static final Map<String, Integer> FARE = new HashMap<>();
                static {                          // runs once, when Rates is first used
                    FARE.put("SL", 450);
                    FARE.put("3A", 1200);
                }
                int seats = 72;                   // field initialiser
                { System.out.println("coach ready"); }   // instance block, every new
            }
            ```

            The JVM initialises a class lazily: the first time you create an instance, call a static method or read a non-constant static field. Static field initialisers and static blocks run once, top to bottom.

            ### The full creation order
            For `new Child()` where `Child extends Parent`:
            1. Static init of `Parent`, then of `Child` (only the first time).
            2. `Child`'s constructor starts and immediately calls `super(...)`, so `Parent`'s field initialisers, instance blocks and constructor body run first.
            3. `Child`'s field initialisers and instance blocks, in source order.
            4. The rest of `Child`'s constructor body.

            With `this(...)` chaining, initialisers run once, in the constructor that calls `super`, not in both.

            ### Access modifiers
            | modifier | same class | same package | subclass elsewhere | anyone |
            |---|---|---|---|---|
            | `private` | yes | no | no | no |
            | none (package-private) | yes | yes | no | no |
            | `protected` | yes | yes | yes | no |
            | `public` | yes | yes | yes | yes |

            Top-level classes can only be `public` or package-private. `private` is per class, not per object: one `Ticket` can read another `Ticket`'s private `pnr` (that is how `equals` works).

            ### final fields
            A `final` field must be definitely assigned once on every constructor path, or the code doesn't compile. It makes the **reference** fixed, not the object behind it. Final fields also carry a memory-model guarantee: once the constructor finishes (and `this` didn't escape), every thread sees their values, which is the base of safe immutable classes.

            ### Edge cases
            - A parameter with the same name as a field shadows it: `name = name;` assigns the parameter to itself and leaves the field `null`.
            - A constructor has no return type. `public void Ticket() {}` is a method that happens to share the class name.
            - Static methods have no `this`, so they can't touch instance fields directly.

            Use it when: every time you model something with state. Keep fields `private`, make them `final` unless they must change, and route every constructor through one main one.
        """),
        interview=[
            card("What is the order of initialisation when you create an object?",
                 "Static initialisers run once when the class is first used, parent before child. On each `new`, the parent constructor runs first (via the implicit or explicit `super()`), then the child's field initialisers and instance blocks in source order, then the rest of the child constructor body.",
                 twists=["With `this(...)` chaining, how many times do instance initialiser blocks run?",
                         "A static block prints \"loaded\". You call a static final int constant of that class. Does it print?"]),
            card("When does Java give you a default constructor?",
                 "Only when the class declares no constructor at all. It takes no arguments, calls `super()`, and has the same access as the class.",
                 twists=["A JPA entity has only `User(String name)`. Why does loading it from the database fail?"], trap=True),
            card("What's the difference between `this` and `this(...)`?",
                 "`this` is a reference to the current object, used to reach fields and methods or pass the object along. `this(...)` calls another constructor of the same class and must be the first statement of a constructor.",
                 twists=["Can a constructor call both `this(...)` and `super(...)`?"]),
            card("What does `protected` allow that package-private doesn't?",
                 "Access from subclasses in other packages, through references of the subclass type. Package-private allows only the same package.",
                 twists=["Is a protected member visible to unrelated classes in the same package?"], trap=True),
            card("Does a `final` field make the object immutable?",
                 "No. It fixes the reference, so the field can't point elsewhere, but a mutable object behind it (a list, an array) can still change. Immutability needs final fields plus no way to change what they refer to.",
                 twists=["`private final int[] marks;` with a getter returning `marks`. Is the class immutable?"], trap=True),
        ],
        checks=[
            predict("""
                public class Main {
                    static class Coach {
                        static { System.out.println("static"); }
                        int seats = log("field");
                        { System.out.println("block"); }
                        Coach() { this(72); System.out.println("no-arg"); }
                        Coach(int s) { System.out.println("int"); }
                        static int log(String s) { System.out.println(s); return 0; }
                    }
                    public static void main(String[] args) {
                        new Coach();
                        new Coach();
                    }
                }
                """, ["static\nfield\nblock\nint\nno-arg\nfield\nblock\nint\nno-arg",
                      "static\nfield\nblock\nno-arg\nint\nfield\nblock\nno-arg\nint",
                      "static\nfield\nblock\nint\nfield\nblock\nno-arg\nstatic\nfield\nblock\nint\nno-arg",
                      "field\nblock\nstatic\nint\nno-arg\nfield\nblock\nint\nno-arg"], 0,
                    "The static block runs once. Initialisers run once per object, in the constructor that doesn't start with `this(...)`, before its body; then control returns to the no-arg body."),
            predict("""
                public class Main {
                    static class Point {
                        int x;
                        Point(int x) { this.x = x; }
                    }
                    public static void main(String[] args) {
                        Point p = new Point();
                        System.out.println(p.x);
                    }
                }
                """, ["Error: CompileError", "0", "null", "Error: NullPointerException"], 0,
                    "Declaring `Point(int x)` removes the default constructor, so `new Point()` doesn't compile."),
            predict("""
                public class Main {
                    static class User {
                        String name;
                        User(String name) { name = name; }
                    }
                    public static void main(String[] args) {
                        System.out.println(new User("Asha").name);
                    }
                }
                """, ["null", "Asha", "Error: CompileError", "Error: NullPointerException"], 0,
                    "The parameter shadows the field, so `name = name` assigns the parameter to itself. Use `this.name = name`."),
            predict("""
                public class Main {
                    static class Order {
                        static int count = 0;
                        int id;
                        Order() { count++; id = count; }
                    }
                    public static void main(String[] args) {
                        Order a = new Order();
                        Order b = new Order();
                        Order c = new Order();
                        System.out.println(a.id + " " + c.id + " " + Order.count);
                    }
                }
                """, ["1 3 3", "1 1 3", "3 3 3", "1 3 1"], 0,
                    "`count` is static, shared by all orders; `id` is a per-object snapshot taken at construction."),
            predict("""
                public class Main {
                    static class Account {
                        private final long balance;
                        Account(long b) { if (b > 0) balance = b; }
                    }
                    public static void main(String[] args) {
                        System.out.println(new Account(5).balance);
                    }
                }
                """, ["Error: CompileError", "5", "0", "Error: IllegalStateException"], 0,
                    "A final field must be assigned on every path through the constructor; when `b <= 0` it isn't, so javac rejects it."),
            concept("Inside `class Ticket`, a method compares `this.pnr` with `other.pnr`, where `pnr` is private and `other` is another Ticket. Does it compile?",
                    ["Yes: private is per class, not per object", "No: private fields of other objects are hidden",
                     "Only if pnr is also final", "Only through a getter"], 0,
                    "Access checks are done by class. Any code inside Ticket can read private members of any Ticket, which is how `equals` is usually written."),
            concept("Which modifier lets a subclass in another package use a member, but not unrelated classes in that package?",
                    ["protected", "package-private (no modifier)", "private", "public"], 0,
                    "protected = same package plus subclasses anywhere. Package-private stops at the package boundary."),
            review("An AI wrote this 'immutable' cart. What's the real problem?", """
                public final class Cart {
                    private final List<String> items;
                    public Cart(List<String> items) { this.items = items; }
                    public List<String> items() { return items; }
                }
                """, ["Line 3 and 4: the caller's list is stored and handed back, so anyone can change the cart",
                      "Line 1: a final class can't have fields", "Line 2: final fields must be public",
                      "Nothing is wrong: every field is final"], 0,
                     "final freezes the reference only. Copy on the way in (`List.copyOf(items)`) and the list you return is then unmodifiable."),
            scenario("An IRCTC-style booking class gives every ticket the PNR `PNR1`. The counter is declared `int counter = 0;` and the constructor does `counter++`. What's wrong?",
                     ["The counter is an instance field, so each ticket starts its own at 0; make it static (and thread-safe, e.g. AtomicInteger)",
                      "The constructor runs before fields are created", "PNRs must be generated in a static block",
                      "`counter++` is not allowed in a constructor"], 0,
                     "Each object gets its own copy of an instance field. A shared counter must be static; under concurrent bookings use AtomicInteger or a database sequence."),
            fill("Fill in so the two-argument constructor reuses the three-argument one and it prints `NDLS-BCT SL`.", """
                public class Main {
                    static class Ticket {
                        String from, to, berth;
                        Ticket(String from, String to) { ____(from, to, "SL"); }
                        Ticket(String from, String to, String berth) { this.from = from; this.to = to; this.berth = berth; }
                    }
                    public static void main(String[] args) {
                        Ticket t = new Ticket("NDLS", "BCT");
                        System.out.println(t.from + "-" + t.to + " " + t.berth);
                    }
                }
                """, ["this", "super", "Ticket", "new Ticket"], 0,
                 "`this(...)` calls another constructor of the same class. `new Ticket(...)` would build a second, separate object and leave this one empty.",
                 expect="NDLS-BCT SL"),
            order("Put the lines in order so it prints `2 orders, last #2`. (A local record holds each order.)", [
                "record Order(int no) {}",
                "List<Order> orders = new ArrayList<>();",
                "orders.add(new Order(1));",
                "orders.add(new Order(orders.size() + 1));",
                "Order last = orders.get(orders.size() - 1);",
                "System.out.println(orders.size() + \" orders, last #\" + last.no());",
            ], "Declare the type, make the list, add orders 1 then size+1, then read the last one.",
                expect="2 orders, last #2"),
        ],
        hook=hook(
            "A class is the architect's drawing of a flat; `new` builds one flat in the society. The society's water tank (static) is shared by every flat, but each flat has its own keys (instance fields). Foundation first (parent), then walls (initialisers), then the interior (constructor body).",
            "Static once per class, initialisers once per object, parent before child.",
        ),
    ),
    topic(
        "java-oop-inheritance", "Inheritance and polymorphism", "core", 3, 5, 22,
        covers=[
            "extends, super and the constructor rules",
            "Method overriding rules and @Override",
            "Dynamic dispatch, and static vs dynamic binding",
            "Overriding vs overloading vs hiding (static methods)",
            "Calling overridable methods from a constructor",
            "final classes and methods",
            "Composition over inheritance",
        ],
        brief=md("""
            - `class Dog extends Animal`: Dog inherits Animal's non-private members. One parent only; every class ends at `Object`.
            - Every constructor starts with `super(...)`. If you don't write one, the compiler inserts `super()`, which fails if the parent has no no-arg constructor.
            - **Overriding**: same name and parameters, return type the same or a subtype, access not narrower, no new checked exceptions. Put `@Override` on it so typos fail to compile.
            - **Dynamic dispatch**: `Animal a = new Dog(); a.sound();` runs Dog's version, picked at run time from the object.
            - **Overloading** (same name, different parameters) is chosen at compile time from the static types. **Static methods are hidden**, not overridden.
            - `final` method: can't be overridden. `final` class: can't be extended (`String`, `Integer`).
            - Prefer **composition** (hold an object, delegate) unless the child truly *is a* parent.
            - **Trap:** a parent constructor that calls an overridden method sees the child's fields still at `null`/`0`.
        """),
        deep=md("""
            ### extends and super
            ```java
            class Account {
                protected long balance;
                Account(long opening) { balance = opening; }
                void withdraw(long amt) {
                    if (amt > balance) throw new IllegalArgumentException("insufficient");
                    balance -= amt;
                }
            }

            class OverdraftAccount extends Account {
                private final long limit;
                OverdraftAccount(long opening, long limit) {
                    super(opening);                  // must come first
                    this.limit = limit;
                }
                @Override
                void withdraw(long amt) {
                    if (amt > balance + limit) throw new IllegalArgumentException("over limit");
                    balance -= amt;
                }
            }
            ```

            `super(opening)` runs the parent's constructor before anything else in the child. Omit it and the compiler writes `super()`; since `Account` has no no-arg constructor, that's a compile error. `super.withdraw(amt)` calls the parent's version from inside an override.

            Private members are not inherited (they exist inside the object but the child can't name them). Constructors are never inherited.

            ### Overriding rules
            An override must have the same name and parameter types. It may:
            - return a **subtype** of the parent's return type (covariant return): `Dog clone()` overriding `Animal clone()`;
            - widen access (`protected` to `public`), never narrow it;
            - throw fewer or narrower checked exceptions, never broader or new ones.

            `@Override` asks the compiler to prove you really override something. Without it, `public boolean equals(Account other)` or `toString()` spelled `tostring()` silently becomes a new method.

            ### Dynamic dispatch
            ```java
            Account a = new OverdraftAccount(100, 500);
            a.withdraw(300);   // OverdraftAccount.withdraw runs
            ```

            The compiler checks that `Account` has `withdraw(long)` (the **static type** decides what you may call). At run time the JVM looks at the **object's class** and runs the most specific override. This is **dynamic binding**. Static methods, private methods, final methods and field access are bound at compile time (**static binding**).

            ### Overriding vs overloading vs hiding
            ```java
            class Printer {
                static String kind() { return "printer"; }
                String show(Object o) { return "object"; }
                String show(String s) { return "string"; }
            }
            class Laser extends Printer {
                static String kind() { return "laser"; }    // hides, doesn't override
            }

            Printer p = new Laser();
            Object o = "hi";
            p.show(o);       // "object": overload picked from o's static type
            p.kind();        // "printer": static, picked from p's static type
            ```

            - **Overloading**: same name, different parameters, chosen at compile time.
            - **Overriding**: same signature in a subclass, chosen at run time.
            - **Hiding**: a static method with the same signature in a subclass. Which one runs depends only on the reference type, which is why calling static methods through instances is confusing.

            ### The constructor trap
            ```java
            class Base { Base() { greet(); } void greet() { System.out.println("base"); } }
            class Kid extends Base {
                String name = "Ravi";
                @Override void greet() { System.out.println("hi " + name); }
            }
            new Kid();   // prints "hi null"
            ```

            `Base()` runs before `Kid`'s field initialisers, but dispatch already goes to `Kid.greet`. Never call overridable methods from a constructor; make them `private` or `final`.

            ### final
            A `final` method can't be overridden, and a `final` class can't be extended. `String` is final so nobody can make a "String" that mutates or lies in `equals`, which keeps the string pool, `HashMap` keys and security checks safe.

            ### Composition over inheritance
            Inheritance couples the child to the parent's internals. A historic JDK example: `java.util.Stack extends Vector`, so a stack also has `add(index, x)` and `remove(index)` and can be broken from the middle. `Properties extends Hashtable` lets you `put` non-string values. Today you'd write a class that **holds** an `ArrayDeque` and exposes only `push`, `pop` and `peek`.

            Use inheritance when the child is a true subtype (Liskov: anywhere the parent works, the child works). Use composition when you just want to reuse code.

            Use it when: you have one interface of behaviour with several real variants (payment methods, shapes, notification channels). Override with `@Override`, call `super` only for real extension, and keep hierarchies shallow.
        """),
        interview=[
            card("What's the difference between overloading and overriding?",
                 "Overloading is several methods with the same name and different parameter lists, chosen by the compiler from the static argument types. Overriding is a subclass replacing a parent method with the same signature, chosen at run time from the object's class.",
                 twists=["`void pay(Object o)` and `void pay(String s)`; you call `pay(x)` where `Object x = \"upi\"`. Which runs?",
                         "Can you overload by return type alone?"], trap=True),
            card("Can you override a static method?",
                 "No. A static method with the same signature in a subclass hides the parent's. Which one runs depends on the reference type at compile time, not the object.",
                 twists=["`Parent p = new Child(); p.staticMethod();` Which version runs?"], trap=True),
            card("What are the rules for overriding a method?",
                 "Same name and parameter types; the return type may be a subtype (covariant); access can be the same or wider; it can't throw broader or new checked exceptions; final, static and private methods can't be overridden.",
                 twists=["The parent method is `protected`. Can the override be package-private?",
                         "The parent declares `throws IOException`. Can the override declare `throws Exception`?"]),
            card("What happens if a constructor calls an overridable method?",
                 "Dispatch goes to the subclass override while the subclass's fields are still unset, because the parent constructor runs before the child's initialisers. The override sees `null` or `0`.",
                 twists=["Why do frameworks warn about 'this-escape' in constructors (Java 21 has a javac lint for it)?"], trap=True),
            card("Why prefer composition over inheritance?",
                 "Inheritance ties the child to the parent's implementation and exposes every parent method; a change in the parent can break the child. Composition holds an object and exposes only what you choose, and you can swap the part at run time.",
                 twists=["Why is `java.util.Stack extends Vector` considered a design mistake?"]),
            card("Why is `String` final?",
                 "So no subclass can break its immutability or its equals/hashCode. That keeps the string pool, hash-based collections, class loading and security checks that rely on strings safe.",
                 twists=["Name another final class in java.lang."]),
        ],
        checks=[
            predict("""
                public class Main {
                    static class Animal { String sound() { return "..."; } }
                    static class Dog extends Animal { @Override String sound() { return "woof"; } }
                    public static void main(String[] args) {
                        Animal a = new Dog();
                        System.out.println(a.sound());
                    }
                }
                """, ["woof", "...", "Error: CompileError", "Error: ClassCastException"], 0,
                    "The call is checked against Animal but dispatched to the object's class, Dog."),
            predict("""
                public class Main {
                    static class Base {
                        Base() { greet(); }
                        void greet() { System.out.println("base"); }
                    }
                    static class Kid extends Base {
                        String name = "Ravi";
                        @Override void greet() { System.out.println("hi " + name); }
                    }
                    public static void main(String[] args) { new Kid(); }
                }
                """, ["hi null", "hi Ravi", "base", "Error: NullPointerException"], 0,
                    "Base() dispatches to Kid.greet before Kid's field initialiser has run, so name is still null."),
            predict("""
                public class Main {
                    static String pay(Object o) { return "object"; }
                    static String pay(String s) { return "string"; }
                    public static void main(String[] args) {
                        Object mode = "upi";
                        System.out.println(pay(mode) + " " + pay("card"));
                    }
                }
                """, ["object string", "string string", "object object", "string object"], 0,
                    "Overloads are chosen at compile time from the static type: `mode` is declared Object."),
            predict("""
                public class Main {
                    static class A { A() { System.out.print("A "); } }
                    static class B extends A { B() { System.out.print("B "); } }
                    static class C extends B { C() { System.out.println("C"); } }
                    public static void main(String[] args) { new C(); }
                }
                """, ["A B C", "C B A", "C", "A C"], 0,
                    "Each constructor calls super() first, so the chain runs from the top of the hierarchy down."),
            predict("""
                public class Main {
                    static class Account {
                        long balance;
                        Account(long opening) { balance = opening; }
                    }
                    static class Savings extends Account {
                        Savings() { System.out.println("savings"); }
                    }
                    public static void main(String[] args) { new Savings(); }
                }
                """, ["Error: CompileError", "savings", "Error: NullPointerException", "0"], 0,
                    "The compiler inserts super(), but Account has no no-arg constructor. Savings must call super(something)."),
            predict("""
                public class Main {
                    static class Shape { public String name() { return "shape"; } }
                    static class Circle extends Shape { String name() { return "circle"; } }
                    public static void main(String[] args) { System.out.println(new Circle().name()); }
                }
                """, ["Error: CompileError", "circle", "shape", "Error: IllegalAccessError"], 0,
                    "An override can't narrow access: public in Shape, package-private in Circle is rejected."),
            concept("`class Animal { Animal reproduce() {...} }`. Which override in `Dog extends Animal` compiles?",
                    ["`@Override Dog reproduce() {...}`", "`@Override Object reproduce() {...}`",
                     "`@Override private Animal reproduce() {...}`", "`@Override static Animal reproduce() {...}`"], 0,
                    "A covariant return (a subtype) is allowed. A wider return type, narrower access or static can't override."),
            review("An AI added a custom display for orders, but logs still show `Order@1b6d3586`. Why?", """
                class Order {
                    private final String id;
                    Order(String id) { this.id = id; }
                    public String tostring() { return "Order " + id; }
                }
                """, ["Line 4: `tostring` is a new method, not an override of `toString`; @Override would have caught it",
                      "Line 2: id must be public for toString to see it", "Line 3: constructors can't set final fields",
                      "Nothing is wrong; logs cache old output"], 0,
                     "Method names are case-sensitive. Always write @Override so a misspelled override fails to compile."),
            scenario("A team writes `ReadOnlyCart extends Cart` and overrides `add` to throw. Checkout code that takes a `Cart` now crashes when given a ReadOnlyCart. What's the better design?",
                     ["Don't make it a subclass: share a read-only interface (e.g. CartView) and let Cart add mutation; or wrap with composition",
                      "Catch the exception everywhere add is called", "Make add final in Cart", "Use protected instead of public on add"], 0,
                     "A subclass that refuses parent behaviour breaks the Liskov substitution principle. Model the read-only view as its own type."),
            fill("Fill in so the override extends the parent's behaviour and it prints `GST 18% + cess`.", """
                public class Main {
                    static class Tax { String label() { return "GST 18%"; } }
                    static class LuxuryTax extends Tax {
                        @Override String label() { return ____ + " + cess"; }
                    }
                    public static void main(String[] args) { System.out.println(new LuxuryTax().label()); }
                }
                """, ["super.label()", "this.label()", "label()", "Tax.label()"], 0,
                 "`super.label()` calls the parent's version. `this.label()` or `label()` would recurse forever, and `Tax.label()` isn't static.",
                 expect="GST 18% + cess"),
            order("Put the lines in order so it prints `kid+base`. (Local classes must be declared before use.)", [
                "class Base { String who() { return \"base\"; } }",
                "class Kid extends Base { String who() { return \"kid+\" + super.who(); } }",
                "Base b = new Kid();",
                "System.out.println(b.who());",
            ], "Declare the parent, then the child that extends it, then create through a base reference and call.",
                expect="kid+base"),
            concept("Which of these is bound at compile time (static binding)?",
                    ["A call to a private method", "A call to a public instance method through an interface",
                     "A call to an overridden method through a base reference", "A call to toString() on an Object variable"], 0,
                    "private, static and final methods (and field access) can't be overridden, so the compiler fixes the target."),
        ],
        hook=hook(
            "A remote control (the reference type) decides which buttons exist; the TV it points at (the object) decides what each button actually does. Swap in a new TV model and the same Volume button does the new model's thing.",
            "The reference decides what you may call; the object decides what runs.",
        ),
    ),
    topic(
        "java-oop-abstraction", "Abstract classes and interfaces", "core", 3, 5, 22,
        covers=[
            "Abstract classes vs interfaces, and how to choose",
            "Default and static methods in interfaces (Java 8)",
            "Private interface methods (Java 9)",
            "Interface constants are public static final",
            "Multiple inheritance of type",
            "The diamond problem with default methods and X.super.m()",
            "Functional interfaces and @FunctionalInterface",
        ],
        brief=md("""
            - An **abstract class** can't be instantiated; it may hold fields, constructors and finished methods, plus `abstract` methods that subclasses must write.
            - An **interface** is a contract. Its methods are `public abstract` unless marked `default`, `static` or `private`; its fields are `public static final` constants.
            - A class `extends` one class but `implements` many interfaces: **multiple inheritance of type**, not of state.
            - `default` methods (Java 8) let an interface add behaviour without breaking implementers. `private` methods (Java 9) share code between defaults.
            - Two interfaces with the same default method: the class must override it, and may call `A.super.m()`.
            - A **functional interface** has exactly one abstract method, so a lambda can implement it. `@FunctionalInterface` makes the compiler check that.
            - Choose an abstract class for shared state and code; an interface for a capability many unrelated classes can have.
            - **Trap:** a static interface method isn't inherited: call `Validator.check()`, not `impl.check()`.
        """),
        deep=md("""
            ### Abstract classes
            ```java
            abstract class Report {                 // template for every report
                private final String title;
                protected Report(String title) { this.title = title; }

                public final String render() {      // fixed algorithm
                    return "== " + title + " ==\\n" + body();
                }
                protected abstract String body();   // the step subclasses fill in
            }

            class SalesReport extends Report {
                SalesReport() { super("Sales"); }
                @Override protected String body() { return "Total: 4,20,000"; }
            }
            ```

            This is the **template method** pattern: the abstract class owns the flow, subclasses fill in steps. An abstract class can have constructors (called through `super`), private fields, and any access levels. An abstract method has no body and can't be `private`, `static` or `final`. A class with even one abstract method must itself be `abstract`; an abstract class may also have none.

            ### Interfaces
            ```java
            interface PaymentMethod {
                int MAX_RETRIES = 3;                         // public static final
                boolean pay(long paise);                     // public abstract
                default boolean payWithRetry(long paise) {   // shared behaviour
                    for (int i = 0; i < MAX_RETRIES; i++) if (pay(paise)) return log(true);
                    return log(false);
                }
                private boolean log(boolean ok) {            // helper, Java 9+
                    System.out.println(ok ? "paid" : "failed");
                    return ok;
                }
                static PaymentMethod alwaysOk() { return p -> true; }   // factory
            }
            ```

            Interfaces have no instance fields and no constructors. `default` methods were added in Java 8 so the JDK could grow old interfaces: `Iterable.forEach`, `Collection.stream`, `List.sort` and `Map.getOrDefault` were all added to interfaces that millions of classes already implemented, without breaking any of them. A static interface method belongs to the interface only: `PaymentMethod.alwaysOk()` works, `upi.alwaysOk()` doesn't compile.

            ### Choosing
            | | abstract class | interface |
            |---|---|---|
            | instance state | yes | no (constants only) |
            | constructors | yes | no |
            | how many per class | one | many |
            | method access | any | public, or private helpers |
            | use for | a family sharing code | a role many types can play |

            A common design uses both: an interface for the contract (`PaymentMethod`) and an abstract base class (`AbstractPaymentMethod`) with shared plumbing, the way `List` and `AbstractList` work in the JDK.

            ### Multiple inheritance and the diamond
            Java allows many interfaces because they carry no instance state, so the C++ "two copies of the base" problem can't happen. Default methods can still clash:

            ```java
            interface Upi  { default String route() { return "NPCI"; } }
            interface Card { default String route() { return "Visa/RuPay"; } }

            class SmartPay implements Upi, Card {
                @Override public String route() {             // required, or it won't compile
                    return Upi.super.route() + " then " + Card.super.route();
                }
            }
            ```

            The resolution rules, in order:
            1. **The class wins.** A method from the superclass chain beats any interface default.
            2. **The more specific interface wins.** If `B extends A` and both define the default, `B`'s is used.
            3. Otherwise the class must override and choose, using `X.super.m()`.

            ### Functional interfaces
            An interface with exactly one abstract method is **functional** and can be the target of a lambda or method reference: `Runnable`, `Comparator<T>`, `Function<T,R>`, `Predicate<T>`, `Supplier<T>`. Default and static methods don't count, and neither do abstract re-declarations of public `Object` methods: `Comparator` declares `equals(Object)` and is still functional. `@FunctionalInterface` is optional, but it makes adding a second abstract method a compile error instead of breaking every lambda later.

            ```java
            @FunctionalInterface
            interface Discount { long apply(long price); }

            Discount festive = p -> p * 90 / 100;
            System.out.println(festive.apply(500));   // 450
            ```

            Use it when: an interface for every role your code depends on (so you can swap implementations and mock them in tests), an abstract class only when implementations share real state or a fixed algorithm.
        """),
        interview=[
            card("Abstract class or interface: how do you choose?",
                 "Use an interface for a capability or contract that unrelated classes can implement, especially when a class needs several. Use an abstract class when implementations share state, constructors or a fixed algorithm. Since Java 8 interfaces can hold default behaviour, but still no instance state.",
                 twists=["If interfaces can have default methods now, why do we still need abstract classes?"]),
            card("How does Java handle the diamond problem with default methods?",
                 "A superclass method beats any interface default; a more specific sub-interface beats its parent. If two unrelated interfaces give the same default, the class must override the method, and it can call `A.super.m()` or `B.super.m()` to pick one.",
                 twists=["Interface B extends A and both have `default hi()`. A class implements both A and B. Which hi() runs?",
                         "Why doesn't Java allow a class to extend two classes?"], trap=True),
            card("What is a functional interface?",
                 "An interface with exactly one abstract method, so a lambda or method reference can implement it. Default and static methods don't count, nor do redeclared public Object methods like equals.",
                 twists=["Comparator has two abstract methods, compare and equals. Why is it still functional?"], trap=True),
            card("Why were default methods added in Java 8?",
                 "To evolve interfaces without breaking existing implementations. The JDK needed to add forEach, stream, sort and similar methods to Iterable, Collection, List and Map, which countless classes already implemented.",
                 twists=["You own a public interface used by 50 teams. How do you add a method safely?"]),
            card("Can an abstract class have a constructor? Can an interface?",
                 "An abstract class can, and subclasses call it with super(...) to set shared fields. An interface can't, because it has no instance state to initialise.",
                 twists=["If you can't instantiate an abstract class, when does its constructor run?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    interface Upi { default String route() { return "NPCI"; } }
                    interface Card { default String route() { return "RuPay"; } }
                    static class SmartPay implements Upi, Card { }
                    public static void main(String[] args) { System.out.println(new SmartPay().route()); }
                }
                """, ["Error: CompileError", "NPCI", "RuPay", "NPCIRuPay"], 0,
                    "Two unrelated defaults clash, and SmartPay doesn't override route(), so javac rejects the class."),
            predict("""
                public class Main {
                    interface A { default String hi() { return "A"; } }
                    interface B { default String hi() { return "B"; } }
                    static class C implements A, B {
                        public String hi() { return B.super.hi() + A.super.hi(); }
                    }
                    public static void main(String[] args) { System.out.println(new C().hi()); }
                }
                """, ["BA", "AB", "A", "Error: CompileError"], 0,
                    "The override resolves the clash and calls both defaults explicitly, B's first."),
            predict("""
                public class Main {
                    interface Greeter { default String hi() { return "interface"; } }
                    static class Parent { public String hi() { return "class"; } }
                    static class Child extends Parent implements Greeter { }
                    public static void main(String[] args) { System.out.println(new Child().hi()); }
                }
                """, ["class", "interface", "Error: CompileError", "classinterface"], 0,
                    "Rule 1: a method inherited from the superclass beats an interface default."),
            predict("""
                public class Main {
                    interface A { default String hi() { return "A"; } }
                    interface B extends A { default String hi() { return "B"; } }
                    static class C implements A, B { }
                    public static void main(String[] args) { System.out.println(new C().hi()); }
                }
                """, ["B", "A", "Error: CompileError", "AB"], 0,
                    "Rule 2: B is more specific than A because it extends A, so B's default wins; no clash."),
            predict("""
                public class Main {
                    interface Limits { int MAX_SEATS = 72; }
                    public static void main(String[] args) {
                        Limits.MAX_SEATS = 80;
                        System.out.println(Limits.MAX_SEATS);
                    }
                }
                """, ["Error: CompileError", "80", "72", "Error: IllegalAccessError"], 0,
                    "Interface fields are implicitly public static final, so they can't be reassigned."),
            predict("""
                public class Main {
                    interface Validator { static boolean check(String s) { return !s.isBlank(); } }
                    static class PanValidator implements Validator { }
                    public static void main(String[] args) { System.out.println(PanValidator.check("ABCDE1234F")); }
                }
                """, ["Error: CompileError", "true", "false", "Error: NoSuchMethodError"], 0,
                    "Static interface methods aren't inherited. Call Validator.check(...)."),
            predict("""
                public class Main {
                    static abstract class Report {
                        final String render() { return "[" + title() + "] " + body(); }
                        String title() { return "Report"; }
                        abstract String body();
                    }
                    public static void main(String[] args) {
                        Report r = new Report() { String body() { return "sales up"; } };
                        System.out.println(r.render());
                    }
                }
                """, ["[Report] sales up", "Error: CompileError", "[null] sales up", "Error: InstantiationException"], 0,
                    "You can't write `new Report()` alone, but an anonymous subclass that fills in body() is fine."),
            concept("Which of these is still a functional interface?", [
                "`interface Rule { boolean test(String s); boolean equals(Object o); }`",
                "`interface Rule { boolean test(String s); boolean check(String s); }`",
                "`interface Rule { default boolean test(String s) { return true; } }`",
                "`interface Rule { }`"], 0,
                "Abstract redeclarations of public Object methods (equals) don't count, so only test() counts. The second has two; the last two have none."),
            review("An AI wrote this to plug in fee rules with lambdas. Why does line 5 fail to compile?", """
                interface FeeRule {
                    long fee(long amount);
                    String name();
                }
                FeeRule flat = amount -> 10;
                """, ["Line 5: FeeRule has two abstract methods, so it isn't a functional interface and a lambda can't implement it",
                      "Line 2: interface methods need the public keyword", "Line 5: lambdas can't return a constant",
                      "Nothing is wrong"], 0,
                     "A lambda supplies one method body. Make name() a default method (or drop it) and add @FunctionalInterface to keep it that way."),
            scenario("Your team owns `interface Notifier { void send(String msg); }`, implemented by 40 classes in other teams' code. You need every notifier to support `sendBulk(List<String>)`. What's the least disruptive change?",
                     ["Add `default void sendBulk(List<String> msgs) { msgs.forEach(this::send); }`",
                      "Add `void sendBulk(List<String> msgs);` and ask every team to implement it",
                      "Turn Notifier into an abstract class", "Create Notifier2 and deprecate Notifier the same day"], 0,
                     "A default method gives every existing implementation working behaviour, and teams can still override it for a faster bulk path."),
            fill("Fill in so the class picks Upi's version and it prints `NPCI`.", """
                public class Main {
                    interface Upi { default String route() { return "NPCI"; } }
                    interface Card { default String route() { return "RuPay"; } }
                    static class SmartPay implements Upi, Card {
                        public String route() { return ____.route(); }
                    }
                    public static void main(String[] args) { System.out.println(new SmartPay().route()); }
                }
                """, ["Upi.super", "super", "Upi.this", "Upi"], 0,
                 "`X.super.m()` calls a specific interface's default. Plain `super` means the superclass (Object), and `Upi.route()` would need a static method.",
                 expect="NPCI"),
            order("Put the lines in order so it prints `450`.", [
                "interface Discount { int apply(int price); }",
                "Discount festive = p -> p * 90 / 100;",
                "int price = festive.apply(500);",
                "System.out.println(price);",
            ], "Declare the functional interface, implement it with a lambda, call it, print.", expect="450"),
        ],
        hook=hook(
            "An interface is a job description: 'can drive', 'can cook'. One person can match many job descriptions. An abstract class is a family recipe book with a few pages left blank: you can only be born into one family, but you inherit its kitchen.",
            "Interfaces say what you can do; abstract classes give you a half-built base.",
        ),
    ),
    topic(
        "java-oop-object-methods", "equals, hashCode, toString and compareTo", "interview", 3, 6, 28,
        covers=[
            "The equals contract: reflexive, symmetric, transitive, consistent, null",
            "instanceof vs getClass in equals",
            "The hashCode contract and why HashMap needs it",
            "Breaking a HashMap: equals without hashCode, mutable keys, constant hashCode",
            "toString for debugging",
            "Comparable vs Comparator, comparing/thenComparing/reversed",
            "Consistency between equals and compareTo (BigDecimal in HashSet vs TreeSet)",
        ],
        brief=md("""
            - `Object.equals` compares identity, like `==`. Override it for value equality, and always use `@Override public boolean equals(Object o)`.
            - **equals contract**: reflexive, symmetric, transitive, consistent, and `x.equals(null)` is `false`.
            - **hashCode contract**: equal objects must have equal hash codes. Unequal objects may share one.
            - `HashMap`/`HashSet` find the bucket by `hashCode`, then confirm with `equals`. Override only `equals` and lookups miss.
            - Never mutate a field used in `hashCode` while the object is a key.
            - `toString` is for logs; the default prints `ClassName@hexhash`. Records generate all three for you.
            - **Comparable** (`compareTo`) is the natural order inside the class; a **Comparator** is an order from outside: `Comparator.comparing(Student::marks).reversed().thenComparing(Student::name)`.
            - **Trap:** `TreeSet` uses `compareTo`, not `equals`: `BigDecimal` `1.0` and `1.00` are two items in a `HashSet` but one in a `TreeSet`.
        """),
        deep=md("""
            ### Writing equals and hashCode
            ```java
            public final class Pincode {
                private final String code;
                private final String city;

                public Pincode(String code, String city) { this.code = code; this.city = city; }

                @Override
                public boolean equals(Object o) {
                    if (this == o) return true;                    // reflexive, and fast
                    if (!(o instanceof Pincode other)) return false; // also handles null
                    return code.equals(other.code) && city.equals(other.city);
                }

                @Override
                public int hashCode() { return Objects.hash(code, city); }

                @Override
                public String toString() { return "Pincode[" + code + ", " + city + "]"; }
            }
            ```

            The contract, in plain words:
            - **Reflexive**: `x.equals(x)` is true.
            - **Symmetric**: `x.equals(y)` exactly when `y.equals(x)`.
            - **Transitive**: if `x` equals `y` and `y` equals `z`, then `x` equals `z`.
            - **Consistent**: same answer every time while the objects don't change.
            - **Null**: `x.equals(null)` is false, never an exception.

            ### instanceof or getClass?
            `instanceof` lets a subclass instance equal a parent instance. If the subclass adds a field to equality (`ColouredPoint` adds colour), symmetry breaks: `point.equals(colouredPoint)` is true but the reverse is false. Options: make the class `final` (as above, and as records are), or compare `getClass() == o.getClass()` so only identical classes can be equal. `getClass` breaks substitutability for harmless subclasses such as proxies, which is why ORMs prefer `instanceof` on final-ish entity classes.

            ### Why HashMap needs hashCode
            ```text
            put(key, v):  h = key.hashCode()  ->  spread  ->  bucket = h & (capacity - 1)
                          walk that bucket: same hash AND key.equals(existing)?  replace : append
            ```

            A lookup only looks inside one bucket. If two equal keys have different hash codes, they land in different buckets and `get` returns `null`. That's the whole reason for the rule "override `equals`, override `hashCode`".

            Three classic ways to break a hash map:
            1. **equals without hashCode**: equal objects get identity hash codes, so `contains` fails.
            2. **Mutable keys**: change a field after `put` and the entry sits in the bucket for its old hash, unreachable.
            3. **Constant hashCode** (`return 42;`): correct but every key lands in one bucket. Since Java 8 a bucket that grows past 8 entries turns into a red-black tree (once the table has at least 64 slots; before that the map resizes instead), so lookups degrade to O(log n) (fast when keys are `Comparable`) instead of the O(n) chain of Java 7. Attackers once used colliding `String` keys in request parameters to make servers crawl; this is why the treeify change exists.

            ### toString
            Override it in every domain class: logs and debugger views become readable. Never put secrets (passwords, full card numbers, Aadhaar) in it, since it ends up in logs.

            ### Comparable and Comparator
            ```java
            record Student(String name, int marks) implements Comparable<Student> {
                public int compareTo(Student o) { return Integer.compare(marks, o.marks); }
            }

            List<Student> ranks = new ArrayList<>(List.of(
                new Student("Meera", 91), new Student("Arjun", 97), new Student("Kabir", 91)));
            ranks.sort(Comparator.comparingInt(Student::marks).reversed()
                                 .thenComparing(Student::name));
            // Arjun 97, Kabir 91, Meera 91
            ```

            `compareTo` returns negative, zero or positive. Use `Integer.compare(a, b)`, never `a - b`, which overflows for large values of opposite signs and gives the wrong sign. `Comparator` is a functional interface with combinators: `comparing`, `comparingInt`, `thenComparing`, `reversed`, `nullsFirst`, `naturalOrder`.

            ### equals and compareTo should agree
            Sorted collections (`TreeSet`, `TreeMap`) treat `compareTo == 0` as "same element" and never call `equals`. `BigDecimal` is the famous exception in the JDK: `new BigDecimal("1.0").equals(new BigDecimal("1.00"))` is false (scale differs) but `compareTo` is 0. Put both in a `HashSet` and you get 2 elements; in a `TreeSet`, 1. When your ordering and equality disagree, document it, and compare money with `compareTo`.

            Use it when: any class used as a map key, in a set, or compared in tests. For plain data, use a `record` and get correct `equals`, `hashCode` and `toString` for free.
        """),
        interview=[
            card("Why must you override hashCode when you override equals?",
                 "Hash-based collections find the bucket from hashCode before calling equals. If two equal objects have different hash codes they land in different buckets, so contains, get and remove miss them, and a set can hold duplicates.",
                 twists=["You override only hashCode and not equals. What goes wrong?",
                         "Is it legal for two unequal objects to have the same hashCode?"], trap=True),
            card("How does HashMap.get work internally?",
                 "It computes the key's hashCode, spreads the high bits, picks a bucket with hash & (capacity - 1), then walks that bucket comparing the stored hash and calling equals. Since Java 8 a long bucket becomes a red-black tree, so worst case is O(log n).",
                 twists=["Every key's hashCode returns 42. Is the map still correct? How fast is it in Java 8 vs Java 7?"]),
            card("What happens if you mutate a key after putting it in a HashMap?",
                 "If the change affects hashCode, the entry stays in the bucket for its old hash. get with either the old or new value usually fails, and the entry effectively leaks until the map is rebuilt.",
                 twists=["Why are String and Integer good map keys?"], trap=True),
            card("Comparable vs Comparator?",
                 "Comparable is the class's own natural order through compareTo, so there's one per class. Comparator is an external, pluggable order; you can have many and chain them with comparing, thenComparing and reversed.",
                 twists=["Sort employees by department, then salary descending, then name, in one expression."]),
            card("What does 'consistent with equals' mean for compareTo?",
                 "compareTo returns 0 exactly when equals returns true. If not, sorted collections disagree with hash collections, because TreeSet and TreeMap use only compareTo. BigDecimal 1.0 vs 1.00 is the standard example.",
                 twists=["How many elements end up in a TreeSet after adding new BigDecimal(\"2.0\") and new BigDecimal(\"2.00\")?"], trap=True),
            card("instanceof or getClass() in equals?",
                 "instanceof allows subclasses to be equal to the parent, which breaks symmetry if a subclass adds state to equality. getClass() requires the exact same class. Making the class final (or a record) avoids the question.",
                 twists=["Point(1,2) and ColouredPoint(1,2,RED): write an equals that keeps symmetry."]),
        ],
        checks=[
            predict("""
                import java.util.*;
                public class Main {
                    static class Point {
                        final int x, y;
                        Point(int x, int y) { this.x = x; this.y = y; }
                        @Override public boolean equals(Object o) {
                            return o instanceof Point p && p.x == x && p.y == y;
                        }
                    }
                    public static void main(String[] args) {
                        Set<Point> seen = new HashSet<>();
                        seen.add(new Point(1, 2));
                        System.out.println(new Point(1, 2).equals(new Point(1, 2)) + " " + seen.contains(new Point(1, 2)));
                    }
                }
                """, ["true false", "true true", "false false", "Error: CompileError"], 0,
                    "equals says they're equal, but without hashCode each Point has its own identity hash and the set looks in the wrong bucket."),
            predict("""
                import java.util.*;
                public class Main {
                    static class Point {
                        int x, y;
                        Point(int x, int y) { this.x = x; this.y = y; }
                        @Override public boolean equals(Object o) { return o instanceof Point p && p.x == x && p.y == y; }
                        @Override public int hashCode() { return Objects.hash(x, y); }
                    }
                    public static void main(String[] args) {
                        Point p = new Point(1, 2);
                        Set<Point> set = new HashSet<>();
                        set.add(p);
                        p.x = 5;
                        System.out.println(set.contains(p) + " " + set.size());
                    }
                }
                """, ["false 1", "true 1", "false 0", "true 2"], 0,
                    "The entry is still stored under the hash of (1, 2). Looking up (5, 2) checks a different hash, so the set can't find its own element."),
            predict("""
                import java.math.BigDecimal;
                import java.util.*;
                public class Main {
                    public static void main(String[] args) {
                        BigDecimal a = new BigDecimal("1.0"), b = new BigDecimal("1.00");
                        Set<BigDecimal> hash = new HashSet<>(List.of(a, b));
                        Set<BigDecimal> tree = new TreeSet<>(List.of(a, b));
                        System.out.println(a.equals(b) + " " + a.compareTo(b) + " " + hash.size() + " " + tree.size());
                    }
                }
                """, ["false 0 2 1", "true 0 1 1", "false 0 2 2", "false -1 2 2"], 0,
                    "BigDecimal.equals compares scale too; compareTo compares only value. HashSet uses equals, TreeSet uses compareTo."),
            predict("""
                import java.util.*;
                public class Main {
                    static class Point {
                        final int x;
                        Point(int x) { this.x = x; }
                        public boolean equals(Point o) { return o.x == x; }
                    }
                    public static void main(String[] args) {
                        List<Point> list = List.of(new Point(1));
                        System.out.println(new Point(1).equals(new Point(1)) + " " + list.contains(new Point(1)));
                    }
                }
                """, ["true false", "true true", "false false", "Error: CompileError"], 0,
                    "`equals(Point)` overloads instead of overriding. Your direct call picks it, but contains calls equals(Object), which is still identity."),
            predict("""
                record Pin(String code, String city) {}
                Pin a = new Pin("110001", "Delhi");
                Pin b = new Pin("110001", "Delhi");
                System.out.println(a + " " + a.equals(b) + " " + (a == b) + " " + (a.hashCode() == b.hashCode()));
                """, ["Pin[code=110001, city=Delhi] true false true", "Pin@1b6d3586 true false true",
                      "Pin[code=110001, city=Delhi] true true true", "Pin(110001, Delhi) false false false"], 0,
                    "Records generate equals, hashCode and toString from their components. `==` still compares identity."),
            predict("""
                record Student(String name, int marks) {}
                List<Student> list = new ArrayList<>(List.of(
                    new Student("Meera", 91), new Student("Arjun", 97), new Student("Kabir", 91)));
                list.sort(Comparator.comparingInt(Student::marks).reversed().thenComparing(Student::name));
                System.out.println(list.stream().map(Student::name).toList());
                """, ["[Arjun, Kabir, Meera]", "[Arjun, Meera, Kabir]", "[Kabir, Meera, Arjun]", "[Meera, Kabir, Arjun]"], 0,
                    "Highest marks first; the 91s tie and are ordered by name ascending. reversed() applies only to the comparator built so far."),
            review("An AI wrote this compareTo to sort trades by quantity. What's the bug?", """
                record Trade(String symbol, int qty) implements Comparable<Trade> {
                    public int compareTo(Trade o) {
                        return this.qty - o.qty;
                    }
                }
                """, ["Line 3: subtraction overflows for large values of opposite sign and gives the wrong order; use Integer.compare(qty, o.qty)",
                      "Line 1: records can't implement Comparable", "Line 3: compareTo must return -1, 0 or 1 only",
                      "Nothing is wrong"], 0,
                     "For example qty = 2,000,000,000 and o.qty = -2,000,000,000 overflows int and comes out negative. Integer.compare never overflows."),
            concept("Which statement is guaranteed by the hashCode contract?",
                    ["If a.equals(b), then a.hashCode() == b.hashCode()", "If a.hashCode() == b.hashCode(), then a.equals(b)",
                     "Different objects always have different hash codes", "hashCode returns the memory address"], 0,
                    "Equal objects must share a hash code. Collisions between unequal objects are allowed and expected."),
            concept("`Point` uses `instanceof` in equals. `ColouredPoint extends Point` overrides equals to also compare colour. What breaks?",
                    ["Symmetry: point.equals(cp) is true but cp.equals(point) is false",
                     "Reflexivity: cp.equals(cp) becomes false", "Nothing; instanceof makes it safe", "hashCode stops compiling"], 0,
                    "The parent ignores colour and accepts the subclass; the subclass demands colour and rejects the parent."),
            scenario("A service caches results in a HashMap keyed by a request class whose hashCode is `return 1;`. Results are correct but latency jumps as the cache grows. What's happening?",
                     ["Every key lands in one bucket, so lookups walk a long chain or tree instead of hitting the right bucket directly",
                      "The map is losing entries because hash codes collide", "The GC is collecting the keys",
                      "HashMap is synchronised and threads are waiting"], 0,
                     "A constant hash is legal but turns the map into one bucket. Java 8 treeifies big buckets (O(log n)), but a real hash over the fields gives O(1)."),
            fill("Fill in so the most expensive item comes first and it prints `[Laptop, Phone, Pen]`.", """
                record Item(String name, int price) {}
                List<Item> cart = new ArrayList<>(List.of(new Item("Pen", 20), new Item("Laptop", 55000), new Item("Phone", 18000)));
                cart.sort(Comparator.comparingInt(Item::price)____);
                System.out.println(cart.stream().map(Item::name).toList());
                """, [".reversed()", "", ".thenComparing(Item::name)", ".naturalOrder()"], 0,
                 "comparingInt sorts ascending; .reversed() flips it to descending.", expect="[Laptop, Phone, Pen]"),
            order("Put the lines of this equals method in the usual safe order so it prints `true false`.", [
                "class Pin { final String code; Pin(String c) { code = c; }",
                "  @Override public boolean equals(Object o) {",
                "    if (!(o instanceof Pin other)) return false;",
                "    return code.equals(other.code); }",
                "  @Override public int hashCode() { return code.hashCode(); } }",
                "System.out.println(new Pin(\"560001\").equals(new Pin(\"560001\")) + \" \" + new Pin(\"560001\").equals(null));",
            ], "Type check first (it also rejects null), then compare fields; hashCode must match equals and closes the class; then use it.",
                expect="true false"),
        ],
        hook=hook(
            "A HashMap is a post office with numbered sorting bins. hashCode picks the bin; equals reads the full address inside it. Give two copies of the same letter different bin numbers and the postman will swear the second one never arrived.",
            "Equal objects, equal hash codes. Never change a key while it's in a map.",
        ),
    ),
    topic(
        "java-oop-records-sealed", "Records, sealed classes and enums", "interview", 3, 6, 26,
        covers=[
            "Records as immutable data carriers (Java 16)",
            "What a record generates and what it can't do",
            "Compact constructors and validation",
            "Shallow immutability of record components",
            "Sealed classes and interfaces with permits (Java 17)",
            "final, sealed and non-sealed subclasses",
            "Enums with fields, methods and EnumMap",
            "Exhaustive switch over sealed types and record patterns (Java 21)",
            "Data-oriented programming",
        ],
        brief=md("""
            - `record Money(long paise, String currency) {}` gives private final fields, a constructor, accessors `paise()` and `currency()`, and `equals`, `hashCode`, `toString`.
            - A record is `final`, can't extend a class or add instance fields; it can implement interfaces and add methods.
            - A **compact constructor** `Money { if (paise < 0) throw ...; }` validates or normalises parameters; fields are assigned after it.
            - Records are **shallowly** immutable: a `List` component can still be changed unless you copy it.
            - `sealed interface Payment permits Upi, Card, NetBanking {}` fixes the list of subtypes. Each must be `final`, `sealed` or `non-sealed`.
            - Enums are fixed sets of constants with fields and methods; `EnumMap` is the fast map for enum keys.
            - A `switch` over a sealed type needs no `default` if every subtype is covered, and Java 21 record patterns deconstruct: `case Upi(String vpa) -> ...`.
            - **Trap:** `this.paise = paise` inside a compact constructor doesn't compile; reassign the parameter instead.
        """),
        deep=md("""
            ### Records
            ```java
            public record Money(long paise, String currency) {
                public Money {                                   // compact canonical constructor
                    if (paise < 0) throw new IllegalArgumentException("negative amount");
                    currency = currency.toUpperCase();           // normalise the parameter
                }
                public Money plus(Money o) {
                    if (!currency.equals(o.currency)) throw new IllegalArgumentException("currency");
                    return new Money(paise + o.paise, currency);
                }
                public static Money rupees(long r) { return new Money(r * 100, "INR"); }
            }
            ```

            From the header the compiler generates: a `private final` field per component, the **canonical constructor**, a public accessor per component (`paise()`, not `getPaise()`), and `equals`, `hashCode` and `toString` (`Money[paise=500, currency=INR]`) based on all components. A record:
            - is implicitly `final` and extends `java.lang.Record`, so it can't extend anything else;
            - can't declare extra instance fields (static fields are fine);
            - can implement interfaces, add methods, nested types and extra constructors that delegate with `this(...)`;
            - may override an accessor or `toString`, for example to mask a card number.

            In a **compact constructor** you see the parameters, not the fields. Validate, reassign parameters to normalise them, and the compiler assigns the fields at the end. Writing `this.paise = ...` there is an error.

            Records are **shallowly** immutable. `record Batch(List<String> names)` keeps whatever list you pass; if the caller still holds it, they can change your record. Fix it with `names = List.copyOf(names);` in the compact constructor.

            ### Sealed hierarchies
            ```java
            public sealed interface PaymentResult permits Success, Failed, Pending {}
            public record Success(String txnId, long paise) implements PaymentResult {}
            public record Failed(String code, String reason) implements PaymentResult {}
            public record Pending(String txnId) implements PaymentResult {}
            ```

            `sealed ... permits` lists every allowed direct subtype. Each permitted subtype must say how it continues: `final` (records and enums already are), `sealed` (with its own permits) or `non-sealed` (open again for anyone). Permitted subtypes must live in the same module, or the same package if you don't use modules. When they're in the same file, `permits` can be left out.

            ### Exhaustive switch and record patterns (Java 21)
            ```java
            static String message(PaymentResult r) {
                return switch (r) {
                    case Success(String id, long paise) -> "Paid ₹" + paise / 100 + " (" + id + ")";
                    case Failed(String code, String reason) when code.equals("INSUFFICIENT_FUNDS") -> "Low balance";
                    case Failed f -> "Failed: " + f.reason();
                    case Pending p -> "Waiting for bank";
                };   // no default: the compiler knows these are all the cases
            }
            ```

            Because the type is sealed, the compiler can prove the switch covers everything. Add a new `Refunded` record to `permits` and every switch without a `default` stops compiling until you handle it: the compiler finds all the places to update. That's why you should **not** add a `default` to these switches. `when` adds a guard; order matters, since the more specific guarded case must come before `case Failed f`. Record patterns nest: `case Line(Point(var x1, var y1), Point p2)`.

            ### Enums with data, and EnumMap
            ```java
            enum Berth {
                LOWER(1), MIDDLE(2), UPPER(3);
                final int level;
                Berth(int level) { this.level = level; }
            }
            Map<Berth, Integer> free = new EnumMap<>(Berth.class);
            free.put(UPPER, 4); free.put(LOWER, 2);
            System.out.println(free);   // {LOWER=2, UPPER=4}: iteration follows declaration order
            ```

            `EnumMap` is backed by an array indexed by ordinal: compact, fast, and always ordered by declaration. `EnumSet` is the matching bit-set. (Enums get their own topic below.)

            ### Data-oriented programming
            Classic OOP puts each operation inside each class (`result.render()`). **Data-oriented programming** models data as plain immutable records grouped by sealed interfaces, and writes operations as functions that pattern-match over them. It fits when the set of data shapes is fixed and operations keep being added: API responses, events, ASTs in a compiler, order states. If instead new types keep arriving and operations are fixed, polymorphic methods are still the better fit.

            Use it when: DTOs, API responses, events, value objects (Money, Pincode) are records; closed sets of alternatives (payment results, shapes, commands) are sealed interfaces of records with exhaustive switches.
        """),
        interview=[
            card("What does a record give you, and what can't it do?",
                 "Private final fields, a canonical constructor, accessors, and equals/hashCode/toString from the components. It's implicitly final, can't extend a class, and can't declare instance fields beyond its components; it can implement interfaces and add methods and static members.",
                 twists=["Is a record with a `List` component immutable?", "Can a record have a no-arg constructor?"], trap=True),
            card("What is a compact constructor?",
                 "A canonical constructor written without the parameter list. It runs your validation or normalisation on the parameters, and the compiler assigns the fields at the end. You can reassign parameters but not the fields.",
                 twists=["Why does `this.amount = amount;` inside a compact constructor fail to compile?"]),
            card("What are sealed classes for?",
                 "They restrict which classes may extend or implement a type, using permits. That documents a closed set of alternatives and lets the compiler check switches over them for exhaustiveness.",
                 twists=["A permitted subclass is declared `non-sealed`. What does that allow?",
                         "Why shouldn't you add `default` to a switch over a sealed interface?"]),
            card("How do sealed types and pattern matching work together in Java 21?",
                 "A switch over a sealed type can list each permitted subtype, often with record patterns that pull out the components, and needs no default because the compiler knows the set is complete. Adding a subtype later turns every incomplete switch into a compile error.",
                 twists=["What happens at run time if a new subtype appears in a class file the switch wasn't compiled against?"]),
            card("Record vs Lombok @Value vs a normal class?",
                 "A record is a language feature for transparent, shallowly immutable data with all components public through accessors. Use a normal class when you need encapsulated state, inheritance, mutable fields or hidden fields. Lombok generates similar code but is an external annotation processor.",
                 twists=["Why are records bad JPA entities?"]),
        ],
        checks=[
            predict("""
                record Money(long paise, String currency) {}
                Money a = new Money(50000, "INR");
                System.out.println(a + " " + a.equals(new Money(50000, "INR")) + " " + a.paise());
                """, ["Money[paise=50000, currency=INR] true 50000", "Money(50000, INR) true 50000",
                      "Money[paise=50000, currency=INR] false 50000", "Error: CompileError"], 0,
                    "Records generate toString and component-wise equals; the accessor is named after the component."),
            predict("""
                record Money(long paise, String currency) {
                    Money {
                        if (paise < 0) throw new IllegalArgumentException("negative");
                        currency = currency.toUpperCase();
                    }
                }
                System.out.println(new Money(500, "inr"));
                System.out.println(new Money(-1, "inr"));
                """, ["Money[paise=500, currency=INR]\nError: IllegalArgumentException",
                      "Money[paise=500, currency=inr]\nError: IllegalArgumentException",
                      "Money[paise=500, currency=INR]\nMoney[paise=-1, currency=INR]", "Error: CompileError"], 0,
                    "The compact constructor normalises the parameter before fields are assigned, and rejects the negative amount."),
            predict("""
                record Batch(String name, List<String> students) {}
                List<String> names = new ArrayList<>(List.of("Asha"));
                Batch b = new Batch("CSE-A", names);
                names.add("Ravi");
                System.out.println(b.students());
                """, ["[Asha, Ravi]", "[Asha]", "Error: UnsupportedOperationException", "Error: CompileError"], 0,
                    "The record holds a reference to the caller's list. Copy with List.copyOf in a compact constructor to make it truly immutable."),
            concept("`sealed class Shape permits Circle {}`. Which declaration of Circle compiles?", [
                "`non-sealed class Circle extends Shape {}`", "`class Circle extends Shape {}`",
                "`abstract class Circle extends Shape {}`", "`class Circle {}` with no extends"], 0,
                "A permitted subclass must directly extend the sealed type and say how it continues: final, sealed or non-sealed. Records and enums are implicitly final."),
            predict("""
                public class Main {
                    sealed interface Shape permits Rect, Square {}
                    record Rect(int w, int h) implements Shape {}
                    record Square(int side) implements Shape {}
                    static int area(Shape s) {
                        return switch (s) {
                            case Rect(int w, int h) -> w * h;
                            case Square(int side) -> side * side;
                        };
                    }
                    public static void main(String[] args) {
                        System.out.println(area(new Rect(3, 4)) + area(new Square(5)));
                    }
                }
                """, ["37", "12", "Error: CompileError", "1225"], 0,
                    "The switch is exhaustive over the sealed interface, so no default is needed. Record patterns pull out the components: 12 + 25."),
            predict("""
                public class Main {
                    sealed interface Shape permits Rect, Square, Circle {}
                    record Rect(int w, int h) implements Shape {}
                    record Square(int side) implements Shape {}
                    record Circle(int r) implements Shape {}
                    static int area(Shape s) {
                        return switch (s) {
                            case Rect r -> r.w() * r.h();
                            case Square q -> q.side() * q.side();
                        };
                    }
                    public static void main(String[] args) { System.out.println(area(new Square(2))); }
                }
                """, ["Error: CompileError", "4", "Error: MatchException", "0"], 0,
                    "Circle is permitted but not handled, so the switch expression isn't exhaustive and doesn't compile. This is the safety net sealed types give you."),
            predict("""
                enum Berth { LOWER, MIDDLE, UPPER, SIDE_LOWER }
                Map<Berth, Integer> free = new EnumMap<>(Berth.class);
                free.put(Berth.SIDE_LOWER, 1);
                free.put(Berth.UPPER, 4);
                free.put(Berth.LOWER, 2);
                System.out.println(free);
                """, ["{LOWER=2, UPPER=4, SIDE_LOWER=1}", "{SIDE_LOWER=1, UPPER=4, LOWER=2}",
                      "{LOWER=2, MIDDLE=0, UPPER=4, SIDE_LOWER=1}", "{UPPER=4, LOWER=2, SIDE_LOWER=1}"], 0,
                    "EnumMap iterates in the enum's declaration order, whatever order you inserted in. Missing keys are simply absent."),
            predict("""
                record Point(int x, int y) {}
                record Line(Point from, Point to) {}
                Object o = new Line(new Point(0, 0), new Point(3, 4));
                if (o instanceof Line(Point(var x1, var y1), Point(var x2, var y2))) {
                    System.out.println((x2 - x1) + (y2 - y1));
                }
                """, ["7", "34", "Error: CompileError", "5"], 0,
                    "Nested record patterns deconstruct the line and both points in one test (Java 21). 3 + 4 = 7."),
            review("An AI wrote this record for an order. Which line lets the order change after it's created?", """
                public record Order(String id, List<String> items) {
                    public Order {
                        Objects.requireNonNull(id);
                        if (items.isEmpty()) throw new IllegalArgumentException("empty order");
                    }
                }
                """, ["Line 2-5: items is stored as given; add `items = List.copyOf(items);` so outside changes can't reach it",
                      "Line 1: records can't hold a List", "Line 3: requireNonNull can't be used in a constructor",
                      "Nothing is wrong: records are immutable"], 0,
                     "Records are only shallowly immutable. List.copyOf makes an unmodifiable snapshot (and rejects nulls)."),
            scenario("A UPI app models results as `sealed interface TxnResult permits Success, Failed, Pending`, handled by switches with no default across 30 files. Product asks for a new `Reversed` state. What happens when you add it to permits?",
                     ["Every switch that doesn't handle Reversed fails to compile, showing you each place to update",
                      "Existing switches silently ignore Reversed", "The app throws at start-up", "You must also add a default to every switch first"], 0,
                     "That's the point of exhaustive switches over sealed types: the compiler finds every missing case. A default would have hidden them."),
            fill("Fill in the keyword so only Credit and Debit can implement Txn, and it prints `-200`.", """
                public class Main {
                    sealed interface Txn ____ Credit, Debit {}
                    record Credit(int amt) implements Txn {}
                    record Debit(int amt) implements Txn {}
                    static int signed(Txn t) {
                        return switch (t) { case Credit c -> c.amt(); case Debit d -> -d.amt(); };
                    }
                    public static void main(String[] args) { System.out.println(signed(new Debit(200))); }
                }
                """, ["permits", "extends", "implements", "allows"], 0,
                 "`sealed ... permits A, B` lists the allowed subtypes.", expect="-200"),
            order("Put the lines in order so it prints `Total 240`.", [
                "record Item(String name, int qty, int price) {}",
                "List<Item> cart = List.of(new Item(\"Atta\", 2, 60), new Item(\"Dal\", 1, 120));",
                "int total = cart.stream().mapToInt(i -> i.qty() * i.price()).sum();",
                "System.out.println(\"Total \" + total);",
            ], "Declare the record, build the cart from it, sum qty x price, then print.", expect="Total 240"),
        ],
        hook=hook(
            "A record is a printed bank receipt: the fields are fixed the moment it's printed, and two receipts with the same details are the same receipt. A sealed interface is the bank's list of possible outcomes printed on the back: success, failed or pending, nothing else.",
            "Records hold data; sealed types close the list; switch must cover every case.",
        ),
    ),
    topic(
        "java-oop-nested", "Nested, inner, local and anonymous classes", "interview", 2, 5, 22,
        covers=[
            "Static nested vs inner (non-static) classes",
            "Creating them: new Outer.Nested() vs outer.new Inner()",
            "Inner classes hold the outer instance (memory leaks)",
            "Outer.this and shadowing",
            "Local and anonymous classes",
            "Effectively final captures",
            "Lambdas vs anonymous classes: this, shadowing, class files",
            "When to use each",
        ],
        brief=md("""
            - A **static nested** class just lives inside another for grouping; it has no outer object: `new Outer.Nested()`.
            - An **inner** class (no `static`) is tied to an outer object and can use its fields. Create it with `outer.new Inner()`; reach the outer object as `Outer.this`.
            - Every inner-class object keeps its outer object alive: a long-lived inner object can leak a big outer one.
            - A **local** class is declared inside a method; an **anonymous** class is declared and created in one expression: `new Runnable() { public void run() {...} }`.
            - Local, anonymous classes and lambdas can use local variables only if they're **effectively final** (never reassigned).
            - In a lambda, `this` means the enclosing object; in an anonymous class, it means the anonymous object.
            - Nested classes and their outer class can read each other's `private` members.
            - **Trap:** default to `static` nested. Make it inner only when it really needs the outer instance.
        """),
        deep=md("""
            ### Four kinds
            ```java
            public class Train {
                private final String number = "12951";
                private static int built = 0;

                static class Builder {                 // static nested: no Train needed
                    Train build() { built++; return new Train(); }
                }

                class Coach {                          // inner: belongs to one Train
                    String label(int n) { return number + "/C" + n; }   // reads the outer field
                }

                Runnable announcer() {
                    class Announcer implements Runnable {          // local class
                        public void run() { System.out.println("Train " + number); }
                    }
                    return new Announcer();
                }

                Comparator<String> byLength() {
                    return new Comparator<>() {                    // anonymous class
                        public int compare(String a, String b) { return Integer.compare(a.length(), b.length()); }
                    };
                }
            }

            Train t = new Train.Builder().build();
            Train.Coach c = t.new Coach();     // inner needs an outer instance
            ```

            ### Static nested vs inner
            A **static nested** class is just a top-level class with a longer name (`Train.Builder`) and access to the outer class's private static members. Use it for helpers that belong to the outer class: builders, `Map.Entry`-style nodes, private implementation classes. The JDK's `LinkedList.Node` and `HashMap.Node` are private static nested classes.

            An **inner** class gets a hidden field (`this$0`) pointing to its outer object, filled in when you write `outer.new Inner()` (or just `new Inner()` inside an instance method). That's how it reads `number`. Inside it, `this` is the inner object and `Train.this` is the outer one; use `Train.this.number` when names clash. Since Java 16 inner classes may also declare static members.

            ### The memory-leak problem
            Because every inner object points to its outer object, the outer object can't be garbage-collected while any inner object is reachable:

            ```java
            class ReportPage {
                private final byte[] pdf = new byte[50_000_000];   // 50 MB
                class Refresher implements Runnable { public void run() { /* ... */ } }
                void schedule(ScheduledExecutorService ex) {
                    ex.scheduleAtFixedRate(new Refresher(), 0, 1, TimeUnit.MINUTES);
                }
            }
            ```

            The executor holds the `Refresher` forever, which holds the `ReportPage`, which holds 50 MB. On Android the classic version is an inner `Handler` or listener holding a whole `Activity`. The fix: make the class `static` and pass only what it needs. (Recent javac versions drop the hidden reference when an inner class never touches the outer object, but anything that uses an outer member keeps it.)

            ### Local and anonymous classes, and captures
            Local and anonymous classes (and lambdas) can read local variables of the enclosing method, but only **effectively final** ones: declared once and never reassigned. The value is copied into the object, so letting the original change later would make the two copies disagree; Java forbids it instead.

            ```java
            int count = 0;
            Runnable r = () -> count++;      // compile error: count is not effectively final
            int[] box = {0};
            Runnable ok = () -> box[0]++;    // compiles: the reference never changes
            ```

            The array (or `AtomicInteger`) trick works, but it isn't thread-safe with a plain array, and it's often a sign you want a loop or a stream reduction instead.

            An anonymous class can extend a class or implement **one** interface, can have fields and several methods, but has no constructor (use an instance initialiser block).

            ### Lambdas vs anonymous classes
            | | lambda | anonymous class |
            |---|---|---|
            | target | functional interface only | any class or interface |
            | `this` | the enclosing object | the anonymous object |
            | own state | no fields | can have fields |
            | redeclare an enclosing local's name | not allowed | allowed (shadows) |
            | compiled to | `invokedynamic`, no `.class` file | `Outer$1.class` |
            | holds the outer object | only if it uses `this` or members | when created in instance code |

            ### When to use each
            - **Static nested**: helper types that belong to one class (builders, nodes, keys, DTOs for one API).
            - **Inner**: views over one outer object, e.g. an iterator over a custom collection.
            - **Local**: a helper used in one method that needs a name or several methods.
            - **Anonymous**: a one-off implementation of a non-functional interface or an abstract class.
            - **Lambda**: any functional interface. This is the default today.

            Use it when: keep helpers private and static, use lambdas for behaviour you pass around, and reach for inner classes only when the object truly can't exist without its outer instance.
        """),
        interview=[
            card("What's the difference between a static nested class and an inner class?",
                 "A static nested class has no link to an outer instance and is created with new Outer.Nested(). An inner class holds a hidden reference to its outer object, can use its instance members, and is created with outer.new Inner().",
                 twists=["Why is HashMap's Node class static?", "How can an inner class cause a memory leak?"]),
            card("Why must captured local variables be effectively final?",
                 "The lambda or inner object gets a copy of the value, and it may outlive the method or run on another thread. If the variable could change, the copy and the original would silently disagree, so Java forbids reassignment.",
                 twists=["`int[] counter = {0};` then the lambda does `counter[0]++`. Why does that compile?",
                         "Do the same rules apply to instance fields used in a lambda?"], trap=True),
            card("How do lambdas differ from anonymous classes?",
                 "Lambdas target only functional interfaces, have no state of their own, treat `this` as the enclosing object and can't shadow enclosing locals. Anonymous classes can extend classes, implement non-functional interfaces, have fields, and `this` is the anonymous object. Lambdas are linked through invokedynamic instead of generating a class file.",
                 twists=["Inside an anonymous Runnable, `toString()` is called with no receiver. Whose toString runs?"], trap=True),
            card("How do you reach the outer object's field when an inner class has a field with the same name?",
                 "Use `Outer.this.field`. Plain `field` or `this.field` refers to the inner class's own field.",
                 twists=["A method has a local `x`, the inner class has `x` and the outer class has `x`. Print all three."]),
        ],
        checks=[
            predict("""
                public class Main {
                    private String number = "12951";
                    class Coach {
                        String label(int n) { return number + "/C" + n; }
                    }
                    public static void main(String[] args) {
                        Main train = new Main();
                        Main.Coach c = train.new Coach();
                        System.out.println(c.label(3));
                    }
                }
                """, ["12951/C3", "null/C3", "Error: CompileError", "/C3"], 0,
                    "The inner Coach is created for one Main object and reads that object's private field."),
            predict("""
                public class Main {
                    private String number = "12951";
                    static class Coach {
                        String label() { return number; }
                    }
                    public static void main(String[] args) { System.out.println(new Coach().label()); }
                }
                """, ["Error: CompileError", "12951", "null", "Error: NullPointerException"], 0,
                    "A static nested class has no outer object, so it can't read an instance field."),
            predict("""
                int count = 0;
                Runnable r = () -> count++;
                r.run();
                System.out.println(count);
                """, ["Error: CompileError", "1", "0", "Error: IllegalStateException"], 0,
                    "count is modified inside the lambda, so it isn't effectively final; the capture doesn't compile."),
            predict("""
                int[] counter = {0};
                Runnable tick = () -> counter[0]++;
                tick.run(); tick.run(); tick.run();
                System.out.println(counter[0]);
                """, ["3", "0", "Error: CompileError", "1"], 0,
                    "The variable counter (the array reference) never changes, so it's effectively final; its contents can."),
            predict("""
                public class Main {
                    String name = "outer";
                    public String toString() { return name; }
                    void run() {
                        Runnable lam = () -> System.out.println(this);
                        Runnable anon = new Runnable() {
                            public void run() { System.out.println(this); }
                            public String toString() { return "anon"; }
                        };
                        lam.run();
                        anon.run();
                    }
                    public static void main(String[] args) { new Main().run(); }
                }
                """, ["outer\nanon", "anon\nanon", "outer\nouter", "anon\nouter"], 0,
                    "In a lambda, this is the enclosing Main. In an anonymous class, this is the anonymous object itself."),
            predict("""
                public class Main {
                    int x = 1;
                    class Inner {
                        int x = 2;
                        void show() {
                            int x = 3;
                            System.out.println(x + " " + this.x + " " + Main.this.x);
                        }
                    }
                    public static void main(String[] args) { new Main().new Inner().show(); }
                }
                """, ["3 2 1", "1 2 3", "3 3 3", "2 2 1"], 0,
                    "The local shadows the inner field, which shadows the outer field. this.x is the inner's; Main.this.x is the outer's."),
            predict("""
                Supplier<Integer> next = new Supplier<>() {
                    private int n = 0;
                    public Integer get() { return ++n; }
                };
                System.out.println(next.get() + " " + next.get() + " " + next.get());
                """, ["1 2 3", "1 1 1", "0 1 2", "Error: CompileError"], 0,
                    "An anonymous class can hold its own field, which survives between calls. A lambda can't have fields."),
            concept("You compile `Outer.java` with one inner class `Inner`, one anonymous class and one lambda. Which class files does javac write?",
                    ["Outer.class, Outer$Inner.class, Outer$1.class", "Outer.class only",
                     "Outer.class, Outer$Inner.class, Outer$1.class, Outer$Lambda$1.class", "Outer.class and Inner.class"], 0,
                    "Nested and anonymous classes get their own class files; a lambda is linked at run time through invokedynamic and gets no class file."),
            review("A dashboard page leaks memory: heap dumps show thousands of `ReportPage` objects. An AI wrote this. What's the cause?", """
                class ReportPage {
                    private final byte[] pdf = new byte[5_000_000];
                    class Refresher implements Runnable {
                        public void run() { System.out.println("refresh"); }
                    }
                    void open(ScheduledExecutorService ex) {
                        ex.scheduleAtFixedRate(new Refresher(), 0, 1, TimeUnit.MINUTES);
                    }
                }
                """, ["Line 3: Refresher is an inner class, so each scheduled task keeps its ReportPage (and 5 MB) alive forever; make it static and cancel the task on close",
                      "Line 2: byte arrays are never garbage-collected", "Line 7: scheduleAtFixedRate copies the page",
                      "Nothing is wrong; the GC will clean up"], 0,
                     "The executor holds the task, the inner task holds its outer page. Static nested classes carry no outer reference."),
            scenario("You're writing your own linked list for a DSA round. The interviewer asks why your `Node` class is `private static class Node`. Best answer?",
                     ["A node doesn't need the list object, so static avoids an extra hidden reference per node and keeps nodes independent",
                      "Static makes nodes faster to garbage-collect", "Non-static nested classes can't have fields",
                      "Static classes can't be accessed by the list"], 0,
                     "An inner Node would carry a pointer to the list in every node: wasted memory, and nodes couldn't be created without a list. The JDK does the same."),
            fill("Fill in to create a Coach for this train so it prints `C1 of 12951`.", """
                public class Main {
                    String number = "12951";
                    class Coach { String show() { return "C1 of " + number; } }
                    public static void main(String[] args) {
                        Main train = new Main();
                        Main.Coach c = train.____;
                        System.out.println(c.show());
                    }
                }
                """, ["new Coach()", "Coach()", "new Main.Coach()", "Coach.new()"], 0,
                 "An inner class instance is created through its outer object: `outer.new Inner()`.", expect="C1 of 12951"),
            order("Put the lines in order so it prints `Hello, Asha`.", [
                "String greeting = \"Hello, \";",
                "Function<String, String> greet = name -> greeting + name;",
                "String msg = greet.apply(\"Asha\");",
                "System.out.println(msg);",
            ], "The captured local must be declared (and never reassigned) before the lambda that uses it.", expect="Hello, Asha"),
        ],
        hook=hook(
            "An inner class is a child who always holds a parent's hand: wherever the child goes, the parent has to come too, so the parent can never leave. A static nested class is an adult who just lives in the same building.",
            "Default to static nested; inner classes keep their outer object alive.",
        ),
    ),
    topic(
        "java-oop-immutability", "Immutability and defensive copies", "interview", 3, 5, 24,
        covers=[
            "Making a class immutable step by step",
            "Defensive copies of mutable fields, in and out",
            "'Wither' methods that return a new object",
            "Unmodifiable views vs immutable collections (unmodifiableList, List.of, List.copyOf, Stream.toList)",
            "Why String and records are safe to share (and records are only shallow)",
            "Immutability and thread safety: final-field guarantees",
            "The builder pattern for many fields",
        ],
        brief=md("""
            - An **immutable** object can't change after construction. Recipe: `final` class, `private final` fields, no setters, copy mutable inputs in the constructor, never hand out your mutable internals.
            - To "change" one, return a new object: `price.withAmount(500)`.
            - `Collections.unmodifiableList(list)` is a **read-only view**: changes to the original still show through.
            - `List.of(...)` and `List.copyOf(list)` are truly **unmodifiable** snapshots; they reject `null`. `stream.toList()` is unmodifiable too.
            - `String`, `Integer`, `LocalDate` and `BigDecimal` are immutable, so they're safe as map keys and safe to share between threads.
            - Records have final fields but are only **shallowly** immutable.
            - Immutable objects need no locks: any thread can read them once constructed.
            - Many optional fields? Use a **builder**: `Order.builder().item("Atta").qty(2).build()`.
            - **Trap:** `List.of(1, 2).contains(null)` throws `NullPointerException`, it doesn't return false.
        """),
        deep=md("""
            ### The recipe
            ```java
            public final class Booking {                          // 1. no subclass can add mutable state
                private final String pnr;                         // 2. private final fields
                private final List<String> passengers;
                private final LocalDate journey;                  //    LocalDate is already immutable

                public Booking(String pnr, List<String> passengers, LocalDate journey) {
                    this.passengers = List.copyOf(passengers);    // 3. copy first, then validate the copy
                    if (this.passengers.isEmpty()) throw new IllegalArgumentException("no passengers");
                    this.pnr = Objects.requireNonNull(pnr);
                    this.journey = Objects.requireNonNull(journey);
                }

                public List<String> passengers() { return passengers; }   // 4. already unmodifiable
                public Booking withJourney(LocalDate d) {                  // 5. "change" = new object
                    return new Booking(pnr, passengers, d);
                }
            }
            ```

            1. **Make the class final** (or give it a private constructor with static factories), so a subclass can't add setters.
            2. **Make every field `private final`.**
            3. **Copy mutable inputs** in the constructor. Copy *before* validating: if you validate the caller's list and then copy it, another thread can change it in between.
            4. **Don't leak internals.** Return an unmodifiable collection, or a copy of an array (`marks.clone()`).
            5. **No setters.** Provide `withX` methods that return a new instance.
            6. **Don't let `this` escape** from the constructor (no registering listeners or starting threads there).

            ### Defensive copies, the historic example
            `java.util.Date` is mutable. Code from the Java 1.x era like `this.start = start;` let callers call `start.setTime(...)` later and silently move a booking. That's one reason Java 8 added `java.time`, whose `LocalDate`, `Instant` and `Duration` are all immutable. With immutable components you don't need defensive copies at all.

            ### Views vs immutable collections
            ```java
            List<String> base = new ArrayList<>(List.of("Atta"));
            List<String> view = Collections.unmodifiableList(base);
            List<String> snap = List.copyOf(base);
            base.add("Dal");
            System.out.println(view + " " + snap);   // [Atta, Dal] [Atta]
            ```

            | | writes through it | sees later changes to the source | allows null |
            |---|---|---|---|
            | `Collections.unmodifiableList(x)` | no | **yes** (it's a view) | yes |
            | `List.of(...)`, `List.copyOf(x)` | no | no | **no** |
            | `stream.toList()` (Java 16) | no | no | yes |
            | `Arrays.asList(arr)` | `set` only, not `add` | writes through to the array | yes |

            `List.of` and friends throw `NullPointerException` on null elements, and even on `contains(null)`. `List.copyOf` generally skips the copy when its argument is already an unmodifiable `List.of`-style list, so copying defensively is cheap.

            ### Why String and records are safe to share
            `String` is a final class with a private final array that no method ever modifies; "changing" methods return new strings. That makes the string pool possible, makes strings safe as `HashMap` keys (the hash is computed once and cached), and safe to pass to security checks (a file name checked can't be swapped afterwards).

            Records give you private final fields and no setters, but a `List` or array component is still the caller's object unless you copy it in a compact constructor.

            ### Thread safety
            An immutable object has no state to race on. The Java memory model adds a guarantee for `final` fields: once the constructor finishes, every thread that gets a reference to the object sees the final fields' values, even without `synchronized` or `volatile`, as long as `this` didn't escape during construction. That's why a config object or a price table built once and shared across request threads needs no locks.

            ### Builders for many fields
            Constructors with eight parameters are unreadable and easy to call in the wrong order (two `String`s swapped compile fine). A builder names each value:

            ```java
            Order o = new Order.Builder("ORD-77")
                    .item("Basmati rice").qty(2).express(true)
                    .build();                     // build() validates, then creates the immutable Order
            ```

            The builder is a mutable `static` nested class whose setters `return this`; `build()` copies its values into the immutable object. For small value types, a record with `withX` methods is simpler.

            Use it when: value objects (money, dates, IDs, configs), map keys, anything shared across threads. Make mutability the exception you justify.
        """),
        interview=[
            card("How do you make a class immutable?",
                 "Make the class final, all fields private final, provide no setters, copy mutable constructor arguments, never return mutable internals (return copies or unmodifiable views), and don't let `this` escape from the constructor.",
                 twists=["Your class has a `Date` field and a `List<String>` field. What exactly do you copy, and when?",
                         "Why copy before validating instead of after?"]),
            card("What's the difference between Collections.unmodifiableList and List.copyOf?",
                 "unmodifiableList is a read-only view over the original, so later changes to the original show through. List.copyOf makes an unmodifiable snapshot that no one can change, and it rejects null elements.",
                 twists=["You return Collections.unmodifiableList(items) from a getter. Is your class immutable?"], trap=True),
            card("Why are immutable objects thread-safe?",
                 "There's no state to change, so no races. The memory model guarantees that final fields are visible to every thread once the constructor has finished, provided `this` didn't escape during construction.",
                 twists=["Is a final reference to a HashMap shared by threads safe?"]),
            card("Why is String immutable?",
                 "So strings can be pooled and shared, used safely as hash keys with a cached hash code, passed to security-sensitive APIs without being changed afterwards, and shared across threads without locks.",
                 twists=["Why is char[] preferred over String for passwords in older advice?"]),
            card("When would you use the builder pattern?",
                 "When an object has many parameters, especially optional ones or several of the same type, so a constructor call would be unreadable or error-prone. The builder collects values with named methods and build() validates and creates an immutable object.",
                 twists=["Builder vs telescoping constructors vs a record with defaults: compare them."]),
        ],
        checks=[
            predict("""
                List<String> base = new ArrayList<>(List.of("Atta"));
                List<String> view = Collections.unmodifiableList(base);
                base.add("Dal");
                System.out.println(view);
                view.add("Ghee");
                """, ["[Atta, Dal]\nError: UnsupportedOperationException", "[Atta]\nError: UnsupportedOperationException",
                      "[Atta, Dal]", "[Atta, Dal, Ghee]"], 0,
                    "The view shows the original's new element, but writing through the view throws."),
            predict("""
                List<String> base = new ArrayList<>(List.of("Atta"));
                List<String> snap = List.copyOf(base);
                base.add("Dal");
                System.out.println(snap + " " + base);
                """, ["[Atta] [Atta, Dal]", "[Atta, Dal] [Atta, Dal]", "Error: UnsupportedOperationException", "[] [Atta, Dal]"], 0,
                    "List.copyOf takes a snapshot; later changes to base don't reach it."),
            predict("""
                List<Integer> ids = List.of(101, 102);
                System.out.println(ids.contains(101));
                System.out.println(ids.contains(null));
                """, ["true\nError: NullPointerException", "true\nfalse", "Error: NullPointerException", "true\nError: UnsupportedOperationException"], 0,
                    "List.of collections are null-hostile: even asking whether they contain null throws."),
            predict("""
                Integer[] arr = {1, 2, 3};
                List<Integer> fixed = Arrays.asList(arr);
                fixed.set(0, 9);
                System.out.println(arr[0]);
                fixed.add(4);
                """, ["9\nError: UnsupportedOperationException", "1\nError: UnsupportedOperationException", "9", "Error: UnsupportedOperationException"], 0,
                    "Arrays.asList is a fixed-size view over the array: set writes through, add throws."),
            predict("""
                import java.util.*;
                public class Main {
                    static final class Result {
                        private final int[] marks;
                        Result(int[] marks) { this.marks = marks; }
                        int[] marks() { return marks; }
                    }
                    public static void main(String[] args) {
                        int[] input = {70, 80};
                        Result r = new Result(input);
                        input[0] = 0;
                        r.marks()[1] = 100;
                        System.out.println(Arrays.toString(r.marks()));
                    }
                }
                """, ["[0, 100]", "[70, 80]", "[0, 80]", "[70, 100]"], 0,
                    "Both the caller's array and the getter's return value are the same array as the field. Copy in (`marks.clone()`) and copy out."),
            predict("""
                List<String> names = Stream.of("Asha", "Ravi").toList();
                System.out.println(names);
                names.add("Kabir");
                """, ["[Asha, Ravi]\nError: UnsupportedOperationException", "[Asha, Ravi]", "[Asha, Ravi, Kabir]", "Error: CompileError"], 0,
                    "Stream.toList() (Java 16) returns an unmodifiable list. Collect to an ArrayList if you need to add."),
            predict("""
                record Price(String item, int rupees) {
                    Price withRupees(int r) { return new Price(item, r); }
                }
                Price old = new Price("Chai", 20);
                Price now = old.withRupees(25);
                System.out.println(old.rupees() + " " + now.rupees());
                """, ["20 25", "25 25", "20 20", "Error: CompileError"], 0,
                    "A 'wither' returns a new object; the original never changes."),
            review("An AI wrote this immutable meeting slot. What still lets callers change it?", """
                public final class Slot {
                    private final Date start;
                    public Slot(Date start) {
                        if (start == null) throw new IllegalArgumentException();
                        this.start = start;
                    }
                    public Date start() { return start; }
                }
                """, ["Lines 5 and 7: Date is mutable; store and return copies (new Date(start.getTime())), or better, use java.time.Instant",
                      "Line 1: final classes can't be immutable", "Line 4: the null check makes it mutable",
                      "Nothing is wrong: the field is private and final"], 0,
                     "Anyone holding the Date (the caller, or anyone who called start()) can call setTime(). java.time types are immutable, which removes the problem."),
            scenario("A rate table (`Map<String, Integer>` of GST slabs) is built once at start-up and read by 200 request threads. Someone proposes wrapping every read in `synchronized`. Better option?",
                     ["Build it fully, wrap it with Map.copyOf, store it in a final field; immutable data needs no locks",
                      "Use synchronized on every get", "Use a plain HashMap and hope reads don't collide", "Copy the map for each request"], 0,
                     "An unmodifiable map published through a final field is visible to all threads after construction and can't change, so readers need no locking."),
            concept("Which is NOT needed to make a class immutable?",
                    ["Marking every method synchronized", "Making fields private and final",
                     "Copying mutable constructor arguments", "Preventing subclasses (final class or private constructor)"], 0,
                    "Immutable objects need no synchronisation at all; that's one of their benefits."),
            fill("Fill in so the builder's methods can be chained and it prints `Atta x2`.", """
                public class Main {
                    record Order(String item, int qty) {}
                    static class Builder {
                        private String item = "?"; private int qty = 1;
                        Builder item(String i) { item = i; return ____; }
                        Builder qty(int q) { qty = q; return this; }
                        Order build() { return new Order(item, qty); }
                    }
                    public static void main(String[] args) {
                        Order o = new Builder().item("Atta").qty(2).build();
                        System.out.println(o.item() + " x" + o.qty());
                    }
                }
                """, ["this", "new Builder()", "null", "item"], 0,
                 "Each setter returns the same builder. Returning a new Builder would drop the values set so far.", expect="Atta x2"),
            order("Put the lines in order so it prints `[Asha, Ravi] 2`.", [
                "List<String> input = new ArrayList<>(List.of(\"Asha\", \"Ravi\"));",
                "List<String> safe = List.copyOf(input);",
                "input.clear();",
                "System.out.println(safe + \" \" + safe.size());",
            ], "Copy before the caller clears its list; the snapshot keeps both names.", expect="[Asha, Ravi] 2"),
        ],
        hook=hook(
            "An immutable object is a laminated ID card: you can show it to anyone and nobody can scribble on it. Want a new address? You get a new card. A read-only view is a glass window: you can't touch what's inside, but the owner still can.",
            "Copy in, copy out, final everything; views are windows, not snapshots.",
        ),
    ),
    topic(
        "java-oop-casting", "Upcasting, downcasting and ClassCastException", "interview", 3, 5, 22,
        covers=[
            "Reference type vs object type",
            "What you can call through a base reference",
            "Upcasting (implicit) and downcasting (explicit)",
            "ClassCastException, and casts the compiler rejects",
            "instanceof checks and pattern matching (Java 16+), and null",
            "Type patterns in switch (Java 21)",
            "Fields are not polymorphic",
            "Static methods are hidden, not overridden",
            "Array covariance and ArrayStoreException",
        ],
        brief=md("""
            - A variable's **reference type** (declared type) decides what you may call; the **object's class** decides which override runs.
            - **Upcasting** (`Animal a = new Dog();`) is implicit and always safe. **Downcasting** (`Dog d = (Dog) a;`) is explicit and checked at run time.
            - A wrong downcast throws `ClassCastException`. A cast between unrelated classes (`(String) someInteger`) doesn't even compile.
            - Check first with pattern matching: `if (a instanceof Dog d) d.fetch();`. `null instanceof X` is `false`.
            - Java 21 `switch` can match types: `case Integer i when i > 0 -> ...`.
            - **Fields** are picked by the reference type, not the object: no polymorphism for fields.
            - **Static methods** are picked by the reference type too: they're hidden, not overridden.
            - Arrays are covariant: `Object[] o = new String[2]; o[0] = 1;` throws `ArrayStoreException`.
            - **Trap:** `List<Object> l = new ArrayList<String>();` doesn't compile: generics are not covariant like arrays.
        """),
        deep=md("""
            ### Two types for every reference
            ```java
            class Payment {
                String type = "payment";
                static String category() { return "generic"; }
                String describe() { return "payment"; }
            }
            class UpiPayment extends Payment {
                String type = "upi";                               // hides the field
                static String category() { return "instant"; }     // hides the static method
                @Override String describe() { return "upi"; }       // overrides
                String vpa() { return "asha@okbank"; }
            }

            Payment p = new UpiPayment();
            p.describe();     // "upi"      instance method: dispatched on the object
            p.type;           // "payment"  field: chosen by the reference type
            p.category();     // "generic"  static: chosen by the reference type
            // p.vpa();       // compile error: Payment has no vpa()
            ((UpiPayment) p).vpa();   // fine after a downcast
            ```

            The compiler only knows `p` is a `Payment`, so it only lets you call `Payment`'s members. At run time, only **instance method calls** look at the actual object. Fields and static methods are resolved at compile time from the declared type. Never give a subclass a field with the same name as a parent field: it creates two fields with one name.

            ### Upcasting and downcasting
            Upcasting goes from a subtype to a supertype. It needs no syntax and can't fail, which is what lets you write `List<Payment> all` and add any kind of payment.

            Downcasting goes the other way and needs an explicit cast, because the compiler can't prove it. The JVM checks it at run time:

            ```java
            Payment p = new Payment();
            UpiPayment u = (UpiPayment) p;     // ClassCastException at run time
            ```

            The compiler rejects casts that could never succeed: between two unrelated classes (`(String) Integer.valueOf(5)`), or from a `final` class to an interface it doesn't implement. A cast from a non-final class to any interface compiles, since some subclass might implement it. Casting `null` to anything succeeds and gives `null`.

            ### instanceof and pattern matching
            ```java
            if (p instanceof UpiPayment upi && upi.vpa().endsWith("@okbank")) {
                System.out.println("route to bank A");
            }

            if (!(p instanceof UpiPayment upi)) return;
            System.out.println(upi.vpa());     // upi is in scope here: the negative branch returned
            ```

            Pattern matching (Java 16) tests, casts and binds in one step. The variable is in scope only where the test is known to be true: after `&&`, in the `if` body, or after an early return on the negated test. It isn't in scope after `||`. `null instanceof Anything` is `false`, so the pattern also guards against null.

            ### Type patterns in switch (Java 21)
            ```java
            static String label(Object o) {
                return switch (o) {
                    case null -> "missing";
                    case Integer i when i > 100_000 -> "big amount " + i;
                    case Integer i -> "amount " + i;
                    case String s -> "text " + s;
                    default -> "other";
                };
            }
            ```

            Cases are tried top to bottom, and the compiler rejects a case that an earlier one fully covers (`case Integer i` before `case Integer i when ...`). Without `case null`, a null selector throws `NullPointerException`.

            ### Arrays are covariant, generics aren't
            `String[]` is a subtype of `Object[]`, so this compiles:

            ```java
            Object[] slots = new String[2];
            slots[0] = 42;        // ArrayStoreException: the array knows it's a String[]
            ```

            Arrays remember their element type at run time and check every store. Generics were designed later to catch this at compile time instead: `List<Object> l = new ArrayList<String>();` is a compile error. (Wildcards, covered with generics, give you the safe version.)

            ### When downcasts smell
            A chain of `instanceof` checks that picks behaviour by type usually means a method belongs on the type itself (polymorphism), or, for closed sets of data types, a sealed interface with an exhaustive `switch`. Downcasts are normal at boundaries: parsed JSON (`Map<String, Object>`), `equals(Object)`, old APIs that return `Object`.

            Use it when: declare variables by the most general type you need, let overriding do the type-specific work, and when you must narrow a type, use `instanceof` patterns instead of a bare cast.
        """),
        interview=[
            card("What's the difference between the reference type and the object type?",
                 "The reference (declared) type is what the compiler sees and decides which members you can call. The object type is the actual class created with new, and decides which override of an instance method runs.",
                 twists=["`Animal a = new Dog();` Can you call a Dog-only method on a? Which bark() runs if both define it?"]),
            card("When do you get a ClassCastException, and when is a cast a compile error?",
                 "A ClassCastException happens at run time when a downcast's target isn't the object's class or a supertype of it. The compiler rejects casts that can never work, such as between two unrelated classes or from a final class to an interface it doesn't implement.",
                 twists=["`Object o = \"hi\"; Integer i = (Integer) o;` Compile error or run-time error?",
                         "Does `(String) null` throw?"], trap=True),
            card("Are fields polymorphic in Java?",
                 "No. Field access uses the reference type at compile time. If a subclass declares a field with the same name, the parent's field is hidden, and which one you get depends on the variable's declared type.",
                 twists=["`Parent p = new Child(); p.name` vs `p.getName()` when both classes declare name and getName. What prints?"], trap=True),
            card("What does pattern matching for instanceof give you?",
                 "It tests the type, casts and binds a new variable in one step, so you can't cast to the wrong type by mistake. The variable is only in scope where the match is definitely true, such as after && or after an early return on the negated test.",
                 twists=["Why doesn't `if (o instanceof String s || s.isEmpty())` compile?"]),
            card("Why does `Object[] a = new String[1]; a[0] = 1;` fail?",
                 "Arrays are covariant, so the assignment compiles, but the array object knows its element type is String and checks each store at run time, throwing ArrayStoreException.",
                 twists=["Why did Java make generics invariant instead?"], trap=True),
        ],
        checks=[
            predict("""
                public class Main {
                    static class Payment {
                        String type = "payment";
                        String describe() { return "payment"; }
                    }
                    static class Upi extends Payment {
                        String type = "upi";
                        @Override String describe() { return "upi"; }
                    }
                    public static void main(String[] args) {
                        Payment p = new Upi();
                        System.out.println(p.type + " " + p.describe() + " " + ((Upi) p).type);
                    }
                }
                """, ["payment upi upi", "upi upi upi", "payment payment upi", "upi upi payment"], 0,
                    "Fields are chosen by the reference type; the overridden method is chosen by the object. After the cast, the reference type is Upi."),
            predict("""
                public class Main {
                    static class Parent { static String who() { return "parent"; } }
                    static class Child extends Parent { static String who() { return "child"; } }
                    public static void main(String[] args) {
                        Parent p = new Child();
                        System.out.println(p.who() + " " + Child.who());
                    }
                }
                """, ["parent child", "child child", "parent parent", "Error: CompileError"], 0,
                    "Static methods are hidden, not overridden: p.who() is compiled as Parent.who()."),
            predict("""
                Object o = "upi";
                Integer amount = (Integer) o;
                System.out.println(amount);
                """, ["Error: ClassCastException", "Error: CompileError", "null", "0"], 0,
                    "The cast compiles (o could hold an Integer) but fails at run time because the object is a String."),
            concept("Which cast does javac reject at compile time?", [
                "`(Runnable) \"abc\"`: String is final and doesn't implement Runnable",
                "`(Runnable) someObject` where someObject is declared Object",
                "`(UpiPayment) payment` where payment is declared Payment",
                "`(String) null`"], 0,
                "A cast compiles if it could succeed for some object. A final class that doesn't implement the interface can never be one; Object and Payment might hold the target type; null casts to anything."),
            predict("""
                public class Main {
                    static class Payment { }
                    static class Upi extends Payment { String vpa() { return "asha@okbank"; } }
                    public static void main(String[] args) {
                        Payment p = new Upi();
                        System.out.println(p.vpa());
                    }
                }
                """, ["Error: CompileError", "asha@okbank", "Error: ClassCastException", "null"], 0,
                    "The compiler only knows p is a Payment, and Payment has no vpa(). Downcast (or pattern-match) first."),
            predict("""
                Object o = null;
                String s = (String) o;
                System.out.println((o instanceof String) + " " + s);
                """, ["false null", "true null", "Error: NullPointerException", "Error: ClassCastException"], 0,
                    "Casting null always succeeds and gives null; instanceof is false for null."),
            predict("""
                Object[] slots = new String[2];
                slots[0] = "A1";
                System.out.println(slots[0]);
                slots[1] = 42;
                """, ["A1\nError: ArrayStoreException", "A1", "Error: CompileError", "A1\nError: ClassCastException"], 0,
                    "Arrays are covariant at compile time but check every store at run time; the array is really a String[]."),
            predict("""
                Object[] inputs = {250_000, 75, "refund", null, 3.5};
                for (Object o : inputs) {
                    String label = switch (o) {
                        case null -> "missing";
                        case Integer i when i > 100_000 -> "big";
                        case Integer i -> "small";
                        case String s -> "text";
                        default -> "other";
                    };
                    System.out.print(label + " ");
                }
                """, ["big small text missing other", "big big text missing other", "small small text missing other",
                      "big small text other other"], 0,
                    "Cases are tried in order; the guarded case catches 250000 first. case null handles the null element instead of throwing."),
            review("An AI wrote this to give a discount to card payments. What's the bug?", """
                for (Payment p : payments) {
                    if (p instanceof CardPayment) {
                        UpiPayment u = (UpiPayment) p;
                        u.applyDiscount(5);
                    }
                }
                """, ["Line 3: it checks for CardPayment but casts to UpiPayment, so it throws ClassCastException; use `if (p instanceof CardPayment c)`",
                      "Line 2: instanceof doesn't work on lists", "Line 1: you can't loop over a base type",
                      "Nothing is wrong"], 0,
                     "Separate check and cast can drift apart. Pattern matching binds the checked type, so the mismatch can't happen."),
            scenario("A service reads JSON into `Map<String, Object>` and does `int amt = (Integer) body.get(\"amount\");`. It works in tests but some production requests fail with `Long cannot be cast to class Integer`. Why, and what's the fix?",
                     ["Large numbers are parsed as Long (or BigInteger); cast to Number and call longValue(), or map the JSON to a typed class",
                      "The JSON parser is broken in production", "Use (int) instead of (Integer)", "Wrap the cast in a try-catch and use 0"], 0,
                     "Parsers like Jackson pick Integer when the value fits and Long when it doesn't. A typed DTO or Number avoids guessing the boxed type."),
            fill("Fill in so the check also binds a variable and it prints `5 chars`.", """
                Object o = "Chai!";
                if (o instanceof ____ && s.length() > 3) {
                    System.out.println(s.length() + " chars");
                }
                """, ["String s", "String", "(String) s", "s String"], 0,
                 "`instanceof String s` checks, casts and binds s; it's in scope after &&.", expect="5 chars"),
            order("Put the lines in order so it prints `asha@okbank`.", [
                "class Payment {}",
                "class Upi extends Payment { String vpa() { return \"asha@okbank\"; } }",
                "Payment p = new Upi();",
                "if (p instanceof Upi u) System.out.println(u.vpa());",
            ], "Declare the parent and child, upcast into a Payment variable, then pattern-match back down to call vpa().",
                expect="asha@okbank"),
        ],
        hook=hook(
            "A railway ticket says 'Passenger'; the person holding it might be a TTE, a child or a VIP. The gate only lets you do what the ticket says (the reference type). Pulling someone aside as a VIP (a downcast) works only if they really are one; otherwise security throws you out (ClassCastException).",
            "Methods follow the object; fields, statics and permissions follow the reference.",
        ),
    ),
    topic(
        "java-oop-enums", "Enums in depth", "interview", 3, 5, 22,
        covers=[
            "Enums are classes with a fixed set of instances",
            "Fields, constructors and methods on enums",
            "Constant-specific behaviour (a body per constant)",
            "values(), valueOf, name() vs toString()",
            "The ordinal trap (persisting ordinals)",
            "Enum constructors can't read the enum's own static fields",
            "The enum singleton",
            "Switch over enums, exhaustiveness and null",
            "EnumSet and EnumMap",
        ],
        brief=md("""
            - `enum Status { PLACED, PACKED, SHIPPED }` is a class with exactly three objects, created once when the class loads. Compare them with `==`.
            - Enums can have fields, constructors (always private) and methods, and implement interfaces. They can't extend a class: they already extend `Enum`.
            - A constant can have its own body: declare `abstract double fee(double amt);` and implement it per constant.
            - `values()` returns all constants in declaration order. `valueOf("PACKED")` needs the exact name, else `IllegalArgumentException`.
            - `name()` is the declared name and can't change; `toString()` defaults to it and can be overridden for display.
            - `ordinal()` is the position. Never store it: inserting a constant shifts every number.
            - `enum Registry { INSTANCE; }` is the safest singleton.
            - `switch` over an enum can be exhaustive without `default`, but a `null` value throws `NullPointerException`.
            - **Trap:** an enum constructor can't touch the enum's own static (non-constant) fields; they aren't initialised yet.
        """),
        deep=md("""
            ### What an enum really is
            ```java
            public enum PaymentMode {
                UPI("Instant", 0.0),
                CARD("Card", 1.8),
                NET_BANKING("Bank transfer", 0.9);

                private final String label;
                private final double feePercent;

                PaymentMode(String label, double feePercent) {   // implicitly private
                    this.label = label;
                    this.feePercent = feePercent;
                }
                public double fee(double amount) { return amount * feePercent / 100; }
                @Override public String toString() { return label; }
            }
            ```

            The compiler turns this into a class that extends `java.lang.Enum<PaymentMode>` with three `public static final` fields, each holding the one object for that constant, created in the class's static initialiser. Nobody can call `new PaymentMode(...)`, and reflection and deserialisation are blocked from making more, so `==` is a safe and fast comparison. Enums can implement interfaces (`PaymentMode implements FeePolicy`), but can't extend a class.

            ### Constant-specific behaviour
            ```java
            enum Op {
                PLUS  { int apply(int a, int b) { return a + b; } },
                MINUS { int apply(int a, int b) { return a - b; } },
                TIMES { int apply(int a, int b) { return a * b; } };

                abstract int apply(int a, int b);
            }
            Op.TIMES.apply(6, 7);   // 42
            ```

            Each body makes an anonymous subclass, so adding a constant forces you to implement `apply`: no forgotten `switch` branch. One subtlety: `Op.PLUS.getClass()` is that anonymous subclass, not `Op`; use `getDeclaringClass()` to get the enum type.

            ### values, valueOf, name, toString, ordinal
            - `values()` returns a fresh copy of the constants array in declaration order, so changing it doesn't affect the enum (and calling it in a hot loop allocates).
            - `valueOf("CARD")` matches the exact `name()`, case-sensitive. A miss throws `IllegalArgumentException`; `null` throws `NullPointerException`. Parsing user input? Normalise case and catch the exception, or build a lookup map.
            - `name()` is final and always the identifier. `toString()` is for humans and may be overridden, so parse with `name()`, display with `toString()`.
            - `ordinal()` is the zero-based position, and `compareTo` orders by it.

            ### The ordinal trap
            JPA's `@Enumerated` stores ordinals by default. Store `UPI=0, CARD=1, NET_BANKING=2`, then someone inserts `WALLET` after `UPI`: every existing `CARD` row now reads as `WALLET`. No error, just wrong data. Always persist `name()` (`@Enumerated(EnumType.STRING)`) or an explicit code field. Use `EnumMap`/`EnumSet` instead of arrays indexed by ordinal.

            ### Static fields inside an enum
            The constants are created first, in the static initialiser, before any other static field is assigned. So this doesn't compile:

            ```java
            enum Coach {
                SL, AC3;
                private static final Map<String, Coach> BY_CODE = new HashMap<>();
                Coach() { BY_CODE.put(name(), this); }   // error: illegal reference to static field
            }
            ```

            Fill such maps in a `static { for (Coach c : values()) ... }` block after the constants instead.

            ### The enum singleton
            ```java
            public enum AuditLog {
                INSTANCE;
                private final List<String> lines = new ArrayList<>();
                public synchronized void add(String s) { lines.add(s); }
            }
            ```

            One instance, created lazily and thread-safely by class initialisation, safe against reflection (`Constructor.newInstance` refuses enums) and against serialisation (enums are written by name and read back as the same constant). A class with a private constructor and a static field needs extra work for each of those. The downside: an enum can't extend a class, and singletons in general make testing harder than passing a dependency in.

            ### Switch over enums
            ```java
            int fare(Coach c) {
                return switch (c) {          // exhaustive: no default needed
                    case SL -> 450;
                    case AC3 -> 1200;
                };
            }
            ```

            A switch expression must cover every constant (or have `default`). If a constant is added later and the switch isn't recompiled, it throws `MatchException` at run time. A `null` selector throws `NullPointerException` unless you add `case null`. In the classic `case` label form, constants are written unqualified (`case SL:`); Java 21 also accepts `case Coach.SL`.

            ### EnumSet and EnumMap
            `EnumSet.of(SL, AC3)` and `EnumSet.range(...)` are bit sets: tiny and fast. `EnumMap` is an array keyed by ordinal and iterates in declaration order. Both are the right default for enum keys.

            Use it when: any fixed set of values known at compile time (statuses, modes, berth types, error codes), especially when each value carries data or behaviour.
        """),
        interview=[
            card("How are enums implemented in Java?",
                 "Each enum is a class extending java.lang.Enum, implicitly final unless a constant has a body, with a private constructor and one public static final instance per constant, created in the static initialiser. The JVM prevents any other instances, so == comparison is safe.",
                 twists=["Can an enum extend another class? Implement an interface?", "Is an enum with constant bodies still final?"]),
            card("Why is persisting `ordinal()` a bad idea?",
                 "The ordinal is just the declaration position. Inserting or reordering constants changes the numbers, so stored data silently maps to the wrong constants. Store name() or an explicit code instead, e.g. @Enumerated(EnumType.STRING) in JPA.",
                 twists=["Your DB stores status as 0, 1, 2. A new status is added in the middle. What breaks, and how do you migrate?"], trap=True),
            card("Why is an enum the best way to write a singleton?",
                 "Class initialisation makes it lazy and thread-safe, the JVM blocks reflective construction, and serialisation returns the same constant instead of a copy. A classic singleton needs extra code (readResolve, constructor guards) for each of these.",
                 twists=["How would you break a classic private-constructor singleton with reflection?"]),
            card("What does `valueOf` do with a wrong or null name?",
                 "It matches the constant's exact, case-sensitive name. An unknown name throws IllegalArgumentException; null throws NullPointerException.",
                 twists=["`PaymentMode.valueOf(\"upi\")` when the constant is UPI. What happens?"], trap=True),
            card("What is constant-specific behaviour in enums?",
                 "Each constant can have its own class body overriding a method, usually an abstract method declared in the enum. It's the strategy pattern with a fixed set of strategies, and the compiler forces every new constant to implement it.",
                 twists=["`Op.PLUS.getClass() == Op.class` when PLUS has a body. True or false?"], trap=True),
        ],
        checks=[
            predict("""
                enum Berth { LOWER, MIDDLE, UPPER }
                for (Berth b : Berth.values()) System.out.print(b.ordinal() + ":" + b + " ");
                System.out.println(Berth.UPPER.compareTo(Berth.LOWER) > 0);
                """, ["0:LOWER 1:MIDDLE 2:UPPER true", "1:LOWER 2:MIDDLE 3:UPPER true", "0:LOWER 1:MIDDLE 2:UPPER false", "LOWER MIDDLE UPPER true"], 0,
                    "values() follows declaration order, ordinals start at 0, and compareTo orders by ordinal."),
            predict("""
                enum Mode { UPI, CARD }
                System.out.println(Mode.valueOf("UPI"));
                System.out.println(Mode.valueOf("upi"));
                """, ["UPI\nError: IllegalArgumentException", "UPI\nUPI", "UPI\nnull", "Error: IllegalArgumentException"], 0,
                    "valueOf is an exact, case-sensitive match on name(); a miss throws."),
            predict("""
                enum Op {
                    PLUS { int apply(int a, int b) { return a + b; } },
                    TIMES { int apply(int a, int b) { return a * b; } };
                    abstract int apply(int a, int b);
                }
                System.out.println(Op.PLUS.apply(6, 7) + " " + Op.TIMES.apply(6, 7));
                """, ["13 42", "42 13", "Error: CompileError", "13 13"], 0,
                    "Each constant's body implements the abstract method its own way."),
            predict("""
                enum Op {
                    PLUS { int apply(int a, int b) { return a + b; } };
                    abstract int apply(int a, int b);
                }
                System.out.println((Op.PLUS.getClass() == Op.class) + " " + (Op.PLUS.getDeclaringClass() == Op.class));
                """, ["false true", "true true", "true false", "false false"], 0,
                    "A constant with a body is an instance of an anonymous subclass. getDeclaringClass() returns the enum type itself."),
            predict("""
                enum Coach { SL, AC3 }
                Coach c = null;
                String fare = switch (c) { case SL -> "450"; case AC3 -> "1200"; };
                System.out.println(fare);
                """, ["Error: NullPointerException", "null", "Error: CompileError", "450"], 0,
                    "Switching on a null enum throws NullPointerException unless there's a `case null`."),
            predict("""
                import java.util.*;
                public class Main {
                    enum Coach {
                        SL, AC3;
                        private static final Map<String, Coach> BY_NAME = new HashMap<>();
                        Coach() { BY_NAME.put(name(), this); }
                    }
                    public static void main(String[] args) { System.out.println(Coach.SL); }
                }
                """, ["Error: CompileError", "SL", "Error: NullPointerException", "Error: ExceptionInInitializerError"], 0,
                    "Enum constructors run before the enum's other static fields are initialised, so javac forbids touching them. Fill the map in a static block after the constants instead."),
            predict("""
                enum Coach {
                    SL("Sleeper"), AC3("3-tier AC");
                    private final String label;
                    Coach(String label) { this.label = label; }
                    @Override public String toString() { return label; }
                }
                System.out.println(Coach.AC3 + " / " + Coach.AC3.name() + " / " + Coach.valueOf("AC3").ordinal());
                """, ["3-tier AC / AC3 / 1", "AC3 / AC3 / 1", "3-tier AC / 3-tier AC / 1", "3-tier AC / AC3 / 2"], 0,
                    "toString is overridden for display; name() is always the identifier; valueOf matches name(), not toString()."),
            concept("Which statement about enum constructors is true?", [
                "They are always private, so `new Coach()` never compiles, even inside the enum",
                "They can be public if the enum is public", "They run every time you read a constant",
                "They run after all other static fields are initialised"], 0,
                "Enum constructors are implicitly private and run once per constant while the class initialises, before the enum's other static fields are set."),
            review("An AI mapped order status for the database like this. What's the risk?", """
                enum OrderStatus { PLACED, PACKED, SHIPPED, DELIVERED }

                int toDb(OrderStatus s) { return s.ordinal(); }
                OrderStatus fromDb(int v) { return OrderStatus.values()[v]; }
                """, ["Inserting or reordering a constant (say RETURNED after PACKED) silently changes what old rows mean; store name() or an explicit code",
                      "ordinal() is not guaranteed to be stable between JVM runs", "values() is too slow to call",
                      "Nothing is wrong"], 0,
                     "Ordinals are positions in the source file. They're stable between runs but not between versions of your code."),
            scenario("A team needs exactly one `RateLimiter` per JVM, safe against reflection and serialisation, with minimal code. What do you suggest?",
                     ["`enum RateLimiter { INSTANCE; ... }`", "A class with a public static field set in main",
                      "A class with a private constructor and no other protection", "Create a new RateLimiter in every request"], 0,
                     "The enum form gets lazy thread-safe init, reflection protection and serialisation safety from the JVM for free."),
            fill("Fill in so each constant must supply its own rule and it prints `0.0 18.0`.", """
                enum Mode {
                    UPI  { double fee(double amt) { return 0; } },
                    CARD { double fee(double amt) { return amt * 1.8 / 100; } };
                    ____ double fee(double amt);
                }
                System.out.println(Mode.UPI.fee(1000) + " " + Mode.CARD.fee(1000));
                """, ["abstract", "static", "final", "default"], 0,
                 "An abstract method in the enum forces every constant body to implement it.", expect="0.0 18.0"),
            order("Put the lines in order so it prints `PACKED 1`.", [
                "enum Status { PLACED, PACKED, SHIPPED }",
                "Status s = Status.PLACED;",
                "s = Status.values()[s.ordinal() + 1];",
                "System.out.println(s + \" \" + s.ordinal());",
            ], "Declare the enum, start at PLACED, move to the next constant, print it.", expect="PACKED 1"),
        ],
        hook=hook(
            "An enum is a restaurant menu printed and laminated: the dishes are fixed, each can carry its own price and recipe, and nobody can add a dish at the table. The position on the menu (ordinal) changes when the menu is reprinted, so never write it on a bill.",
            "Fixed instances, compare with ==, store the name, never the ordinal.",
        ),
    ),
]


MEDIA = {
    "java-oop-classes": [
        diagram(
            "What happens on new Child()",
            "Class initialisation happens once, the first time the class is used. Every new object then builds from the top of "
            "the hierarchy down: parent constructor first, then the child's initialisers, then the child's constructor body.",
            [
                box("new", "new Child()", 0, 0, "allocate, zero fields", "name"),
                box("static", "static init", 1, 0, "Parent, then Child, once", "muted"),
                box("parent", "Parent constructor", 2, 0, "via super(...)", "object"),
                box("init", "Child initialisers", 3, 0, "fields and { } blocks", "plain"),
                box("body", "Child constructor body", 4, 0, "the rest of the code", "accent"),
            ],
            [
                arrow("new", "static", "first use"), arrow("static", "parent"),
                arrow("parent", "init"), arrow("init", "body"),
            ],
        ),
    ],
    "java-oop-inheritance": [
        diagram(
            "Dynamic dispatch",
            "The compiler checks the call against the reference type. At run time the JVM starts at the object's class "
            "and walks up to the first class that defines the method.",
            [
                box("ref", "Animal a", 0, 0, "reference type", "name"),
                box("obj", "Dog object", 2, 0, "on the heap", "object"),
                box("call", "a.sound()", 0, 1, "compiles: Animal has it", "plain"),
                box("dog", "Dog.sound()", 2, 1, "override runs", "accent"),
                box("animal", "Animal.sound()", 4, 1, "used if Dog has none", "muted"),
            ],
            [
                arrow("ref", "obj", "points to"), arrow("call", "dog", "run time"),
                arrow("dog", "animal", "else go up", True),
            ],
        ),
    ],
    "java-oop-object-methods": [
        diagram(
            "How HashMap finds a key",
            "hashCode picks one bucket; equals confirms the match inside it. If equal keys had different hash codes, "
            "the lookup would search the wrong bucket and miss.",
            [
                box("key", "key", 0, 1, "Pincode(110001)", "name"),
                box("hash", "hashCode()", 1, 1, "then spread bits", "plain"),
                box("idx", "hash & (n - 1)", 2, 1, "bucket index", "plain"),
                box("b0", "bucket 0", 3, 0, "empty", "muted"),
                box("b1", "bucket 1", 3, 1, "2 entries", "object"),
                box("b2", "bucket 2", 3, 2, "empty", "muted"),
                box("eq", "equals()", 4, 1, "same hash and equal?", "accent"),
            ],
            [
                arrow("key", "hash"), arrow("hash", "idx"), arrow("idx", "b1"),
                arrow("b1", "eq", "walk entries"),
            ],
        ),
    ],
    "java-oop-records-sealed": [
        diagram(
            "A sealed result type",
            "The sealed interface lists every allowed subtype. Each is a final record, so a switch that covers all three "
            "needs no default, and adding a fourth makes every incomplete switch fail to compile.",
            [
                box("root", "PaymentResult", 2, 0, "sealed interface", "name"),
                box("ok", "Success", 0, 1, "record txnId, paise", "object"),
                box("fail", "Failed", 2, 1, "record code, reason", "object"),
                box("wait", "Pending", 4, 1, "record txnId", "object"),
                box("sw", "switch (result)", 2, 2, "exhaustive, no default", "accent"),
            ],
            [
                arrow("root", "ok", "permits"), arrow("root", "fail", "permits"), arrow("root", "wait", "permits"),
                arrow("ok", "sw", None, True), arrow("fail", "sw", None, True), arrow("wait", "sw", None, True),
            ],
        ),
    ],
    "java-oop-nested": [
        diagram(
            "How an inner class leaks its outer object",
            "Each inner-class object carries a hidden reference to its outer object. While anything long-lived holds the "
            "inner object, the outer object and everything it owns stay in memory.",
            [
                box("ex", "Executor", 0, 0, "lives forever", "muted"),
                box("task", "Refresher", 1, 0, "inner class object", "object"),
                box("page", "ReportPage", 2, 0, "outer object", "object"),
                box("pdf", "byte[] pdf", 3, 0, "5 MB", "accent"),
                box("fix", "static nested", 1, 1, "no outer reference", "name"),
            ],
            [
                arrow("ex", "task", "holds"), arrow("task", "page", "this$0"), arrow("page", "pdf"),
                arrow("task", "fix", "fix: make it", True),
            ],
        ),
    ],
    "java-oop-immutability": [
        diagram(
            "View vs snapshot",
            "An unmodifiable view reads through to the original list, so the owner's changes still show. "
            "List.copyOf makes a separate unmodifiable list that nothing can change.",
            [
                box("base", "ArrayList base", 0, 1, "owner can still add", "object"),
                box("view", "unmodifiableList(base)", 2, 0, "read-only view", "plain"),
                box("snap", "List.copyOf(base)", 2, 2, "own copy, frozen", "accent"),
                box("sees", "sees new items", 4, 0, "[Atta, Dal]", "muted"),
                box("fixed", "never changes", 4, 2, "[Atta]", "name"),
            ],
            [
                arrow("view", "base", "reads through", True), arrow("base", "snap", "copied once"),
                arrow("view", "sees"), arrow("snap", "fixed"),
            ],
        ),
    ],
    "java-oop-casting": [
        diagram(
            "One object, two types",
            "The variable's declared type decides what compiles and which field or static method you get. "
            "The object's class decides which overridden instance method runs.",
            [
                box("var", "Payment p", 0, 0, "reference type", "name"),
                box("obj", "Upi object", 2, 0, "object type", "object"),
                box("field", "p.type", 0, 1, "Payment's field", "muted"),
                box("stat", "p.category()", 0, 2, "Payment's static", "muted"),
                box("meth", "p.describe()", 2, 1, "Upi's override", "accent"),
                box("cast", "(Upi) p", 2, 2, "checked at run time", "plain"),
            ],
            [
                arrow("var", "obj", "points to"), arrow("var", "field", "compile time"),
                arrow("obj", "meth", "run time"), arrow("var", "cast", "downcast", True),
            ],
        ),
    ],
}
