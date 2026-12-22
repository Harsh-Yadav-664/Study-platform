from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 7,
    "id": "cpp-oop",
    "title": "Object-oriented C++",
    "goal": "Explain inheritance, virtual dispatch and its cost, and design class hierarchies that hold up.",
}

TOPICS = [
    topic(
        "cpp-oop-inheritance", "Inheritance and access", "core", 3, 4, 18,
        covers=[
            "public, protected and private inheritance",
            "Constructors and destructors in hierarchies: base first, destroyed in reverse",
            "Passing arguments to a base constructor in the member initialiser list",
            "Name hiding and using-declarations",
            "is-a vs has-a: prefer composition",
            "final classes and final methods",
            "protected members and what they do to encapsulation",
        ],
        brief=md("""
            - `struct Savings : public Account` means a `Savings` **is an** `Account`: it gets Account's members and converts to `Account&` anywhere.
            - Inheritance access caps what outsiders see: **public** keeps base access as is, **protected** turns public into protected, **private** turns both into private and hides the is-a relationship. `class` defaults to private, `struct` to public.
            - Construction runs **base first, then members in declaration order, then the derived body**. Destruction is the exact reverse.
            - Pass base arguments in the initialiser list: `Savings(int id) : Account(id) {}`.
            - A derived member with the same name **hides every** base overload; `using Base::name;` brings them back.
            - Inherit for is-a; for has-a, hold a member (**composition**).
            - `final` on a class stops further derivation; on a virtual function it stops further overriding.
            - **Trap:** `class Car : Engine {}` is *private* inheritance, so `Engine& e = car;` fails outside the class.
        """),
        deep=md("""
            ### What inheritance gives you
            A derived class contains a **base-class subobject** plus its own members. With public inheritance, a `Savings` object can be used anywhere an `Account&` or `Account*` is expected, because the base part is really there.

            ```cpp
            struct Account {
                int id;
                explicit Account(int i) : id(i) {}
                int number() const { return id; }
            };
            struct Savings : Account {           // struct: public by default
                double rate;
                Savings(int i, double r) : Account(i), rate(r) {}
            };
            Savings s(101, 3.5);
            const Account& a = s;                // fine: a Savings is an Account
            std::cout << a.number() << "\\n";     // 101
            ```

            A base without a default constructor **must** be initialised in the derived initialiser list; you can't assign it later in the body.

            ### The three kinds of inheritance
            The inheritance keyword is a ceiling on what the base's members become inside the derived class:
            - **public:** public stays public, protected stays protected.
            - **protected:** public and protected both become protected.
            - **private:** public and protected both become private.

            Private members of the base are always there in memory, just not reachable by name from the derived class. Private inheritance also hides the conversion: outside the class, `Logger& l = service;` is an "inaccessible base" error. It means "implemented in terms of", and composition usually says that more clearly. A `using`-declaration can re-publish a single member: `using Counter::count;` inside a privately derived class makes `count` public again.

            ### Order of construction and destruction
            1. Base classes, in the order they are listed after the colon.
            2. Data members, in the order they are **declared** (not the order in the initialiser list; `-Wall` warns if they differ).
            3. The derived constructor's body.

            Destruction runs the derived destructor body, then members in reverse, then bases in reverse. So when a derived destructor runs, every member and base is still alive, and when a base destructor runs, the derived part is already gone.

            ### Name hiding
            Name lookup stops at the first scope that has the name. A derived `void show(double)` hides **all** base functions called `show`, whatever their parameters:

            ```cpp
            struct Base    { void show(int)    { std::cout << "int\\n"; } };
            struct Derived : Base {
                using Base::show;                 // without this, d.show(5) picks show(double)
                void show(double) { std::cout << "double\\n"; }
            };
            Derived d;
            d.show(5);                            // int
            ```

            This bites when you add an overload to a derived class and old calls silently change meaning.

            ### Composition first
            Ask "is every X a Y, everywhere a Y is used?" If not, use a member. An `Order` is not a `Customer`; it **has** a customer ID. A `Stack` is not a `std::vector`; inheriting publicly would expose `insert` and `erase` and let callers break the stack. Standard containers also lack virtual destructors, so they were never meant to be bases. Composition keeps the interface small, lets you swap the part later, and avoids tight coupling to a base class's internals.

            ### final
            `struct Token final { ... };` makes any `: Token` a compile error. `void pay() final;` on a virtual function stops further overriding. Both document intent and let the compiler **devirtualise** calls it can now resolve at compile time.

            ### protected: use sparingly
            `protected` data is visible to every class that will ever derive from you, so it's almost as exposed as public data and invariants become hard to keep. Prefer private data with protected *functions* that derived classes call. One subtle rule: a derived class can touch a protected member only through objects of its own type (or further derived), not through an arbitrary `Base&`.

            Use it when: there is a true is-a relationship and callers will treat derived objects through the base interface. Otherwise, compose.
        """),
        interview=[
            card("What's the difference between public, protected and private inheritance?",
                 "They cap the access of inherited members: public keeps it, protected makes the base's public members protected, private makes public and protected members private. Only public inheritance lets outside code convert a `Derived*` to `Base*`; the other two hide the is-a relationship.",
                 twists=["`class Car : Engine {}`: can `main` write `Engine* e = &car;`?",
                         "When would you ever use private inheritance instead of a member?"], trap=True),
            card("In what order are constructors and destructors called in a class hierarchy?",
                 "Bases first (in the order listed), then members in declaration order, then the derived constructor body. Destruction is the exact reverse: derived body, members in reverse, then bases.",
                 twists=["The initialiser list says `: b(1), a(2)` but `a` is declared first. Which is built first?",
                         "Inside a base destructor, does the derived part still exist?"]),
            card("What is name hiding and how do you fix it?",
                 "A name declared in a derived class hides every base member with that name, regardless of parameters, so a base overload stops being found. Add `using Base::name;` in the derived class to bring the base overloads into overload resolution.",
                 twists=["You add `void log(std::string)` to a derived class and `obj.log(42)` stops compiling. Why?"]),
            card("Composition or inheritance: how do you decide?",
                 "Inherit only for a real is-a relationship where the derived type can stand in for the base everywhere (and usually through virtual functions). For has-a or implemented-in-terms-of, hold a member: smaller interface, looser coupling, easier to change.",
                 twists=["Why is `class Stack : public std::vector<int>` a bad idea?"]),
            card("What does `final` do?",
                 "On a class it forbids deriving from it; on a virtual function it forbids overriding it further. It states intent and lets the compiler devirtualise calls through that type.",
                 twists=["Can you mark a non-virtual member function `final`?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Engine  { Engine()  { std::cout << "E"; } ~Engine()  { std::cout << "e"; } };
                struct Vehicle { Vehicle() { std::cout << "V"; } ~Vehicle() { std::cout << "v"; } };
                struct Car : Vehicle {
                    Engine eng;
                    Car()  { std::cout << "C"; }
                    ~Car() { std::cout << "c"; }
                };
                int main() {
                    { Car car; }
                    std::cout << "\\n";
                }
                """, ["VECcev", "CEVvec", "VECvec", "EVCcev"], 0,
                    "Base first, then members, then the body: V E C. Destruction reverses it: c e v."),
            predict("""
                #include <iostream>
                struct Base { void show(int) { std::cout << "Base int\\n"; } };
                struct Derived : Base { void show(double) { std::cout << "Derived double\\n"; } };
                int main() {
                    Derived d;
                    d.show(5);
                }
                """, ["Derived double", "Base int", "Error: CompileError"], 0,
                    "Derived::show hides Base::show completely, so the only candidate is show(double) and 5 converts to 5.0."),
            fill("Fill in the blank so `d.show(5)` calls the base version and prints `Base int`.", """
                #include <iostream>
                struct Base { void show(int) { std::cout << "Base int\\n"; } };
                struct Derived : Base {
                    ____
                    void show(double) { std::cout << "Derived double\\n"; }
                };
                int main() {
                    Derived d;
                    d.show(5);
                }
                """, ["using Base::show;", "friend struct Base;", "Base show;"], 0,
                 "A using-declaration brings the base overloads into the derived scope, so show(int) is the exact match.", expect="Base int"),
            predict("""
                #include <iostream>
                struct Logger { void log() const { std::cout << "logged\\n"; } };
                struct Service : private Logger {
                    void run() const { log(); }
                };
                int main() {
                    Service s;
                    s.run();
                    const Logger& l = s;
                    l.log();
                }
                """, ["Error: CompileError", "logged\nlogged", "logged"], 0,
                    "Private inheritance makes Logger an inaccessible base outside Service, so the conversion to `const Logger&` doesn't compile."),
            predict("""
                #include <iostream>
                struct Counter {
                    int count() const { return 3; }
                    void reset() {}
                };
                struct ReadOnlyCounter : private Counter {
                    using Counter::count;
                };
                int main() {
                    ReadOnlyCounter r;
                    std::cout << r.count() << "\\n";
                }
                """, ["3", "Error: CompileError", "0"], 0,
                    "The using-declaration in the public section re-publishes `count`; `reset` stays private. That's the one tidy use of private inheritance."),
            predict("""
                #include <iostream>
                struct Token final { int value = 1; };
                struct SpecialToken : Token {};
                int main() {
                    SpecialToken t;
                    std::cout << t.value << "\\n";
                }
                """, ["Error: CompileError", "1", "0"], 0,
                    "A `final` class can't be used as a base, so `: Token` is rejected."),
            predict("""
                #include <iostream>
                struct Base { protected: int x = 0; };
                struct Derived : Base {
                    void touch(Base& other) { other.x = 5; }
                };
                int main() {
                    Derived d;
                    Base b;
                    d.touch(b);
                    std::cout << "done\\n";
                }
                """, ["Error: CompileError", "done", "5"], 0,
                    "A derived class may use a protected member only through its own type. `other` is a plain Base, so `other.x` is inaccessible."),
            review("An AI wrote this stack for a bracket checker. What's the real design problem?", """
                #include <vector>
                class CharStack : public std::vector<char> {
                public:
                    void push(char c) { push_back(c); }
                    char pop() { char c = back(); pop_back(); return c; }
                };
                """, ["Line 2: public inheritance exposes insert, erase and [] so callers can break stack order; hold a vector member instead",
                      "Line 4: push_back can't be called from a derived class", "Line 5: pop must return void", "Nothing is wrong"], 0,
                     "A stack is not a vector. Composition keeps the interface to push and pop; std::vector also has no virtual destructor, so it isn't designed as a base."),
            scenario("For an IRCTC-style booking app, a teammate writes `class Ticket : public Passenger` because a ticket needs the passenger's name and age. What do you suggest?",
                     ["Give Ticket a Passenger (or passenger ID) member: a ticket has a passenger, it isn't one",
                      "Keep it, inheritance saves typing", "Use private inheritance so nobody notices", "Make Passenger final"], 0,
                     "One passenger can hold many tickets and a ticket can't stand in for a passenger. That's has-a, so compose."),
            concept("With `class D : protected B`, what happens to B's public member function `f()`?",
                    ["It becomes protected in D: D and classes derived from D can call it, outside code can't",
                     "It stays public", "It becomes private and even D can't call it", "It is not inherited at all"], 0,
                    "Protected inheritance lowers public members to protected. Private base members are never accessible by name."),
            concept("What does marking a virtual function `final` do?",
                    ["Classes further down can't override it, and calls through that class can be devirtualised",
                     "It makes the function pure virtual", "It makes the function non-virtual everywhere", "It stops the class from being copied"], 0,
                    "`final` on a virtual function ends the overriding chain. It's only allowed on virtual functions."),
            order("Put the lines in order so the program prints `101 7`.", [
                "#include <iostream>",
                "struct Account { int id; explicit Account(int i) : id(i) {} };",
                "struct Savings : Account { int rate; Savings(int i, int r) : Account(i), rate(r) {} };",
                "int main() {",
                "    Savings s(101, 7);",
                "    std::cout << s.id << \" \" << s.rate << \"\\n\";",
                "}",
            ], "The base must be defined before the derived class, and the derived constructor passes `i` to Account in its initialiser list.", expect="101 7"),
        ],
        hook=hook(
            "A franchise outlet is-a branch of the brand: same menu, same rules, customers can treat it as the brand. A dhaba that buys masala from a supplier has-a supplier; it doesn't become the supplier.",
            "Inherit for is-a and a shared interface; hold a member for has-a.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/derived_class",
    ),
    topic(
        "cpp-oop-virtual", "Virtual functions and vtables", "interview", 3, 5, 24,
        covers=[
            "Dynamic dispatch through the vptr and vtable",
            "override and final",
            "Pure virtual functions and abstract classes",
            "Calling virtual functions in constructors and destructors",
            "Default arguments are bound by the static type",
            "Cost of virtual calls and devirtualisation",
            "The virtual destructor rule",
        ],
        brief=md("""
            - Through a base pointer or reference, a `virtual` function is picked by the object's **dynamic type**; a non-virtual one by the **static type**.
            - Usual implementation: one **vtable** (function-pointer array) per class, one hidden **vptr** per object. A call loads the vptr, loads the slot, calls indirectly.
            - Write `override` on every override so a signature typo is a compile error.
            - `virtual void draw() const = 0;` is **pure virtual**; a class with one is **abstract** and can't be instantiated.
            - Inside a constructor or destructor, virtual calls go to **that class's** version, not the derived one.
            - Default arguments come from the **static** type, even when the body comes from the derived class.
            - Cost: an indirect call and, mainly, no **inlining**. `final` and known types allow devirtualisation.
            - **Trap:** deleting a derived object through a `Base*` whose destructor isn't virtual is undefined behaviour. Polymorphic base means `virtual ~Base() = default;`.
        """),
        deep=md("""
            ### Static vs dynamic dispatch
            ```cpp
            struct Payment {
                virtual ~Payment() = default;
                virtual std::string channel() const { return "generic"; }
                std::string currency() const { return "INR"; }       // not virtual
            };
            struct Upi : Payment {
                std::string channel() const override { return "UPI"; }
                std::string currency() const { return "INR (UPI)"; } // hides, doesn't override
            };
            Upi u;
            const Payment& p = u;
            std::cout << p.channel() << " " << p.currency() << "\\n"; // UPI INR
            ```
            `channel` is looked up at run time from the object; `currency` is decided at compile time from the type of `p`. Calling directly on `u` (not through a pointer or reference) needs no lookup at all.

            ### How it's usually built
            The standard doesn't mandate vtables, but every mainstream compiler uses them. For each class with virtual functions the compiler emits one table of function pointers, one slot per virtual function (plus RTTI info). Every object of such a class carries a hidden pointer, the **vptr**, usually at offset 0, set by the constructor. A derived class's table copies the base's slots and replaces the ones it overrides. So `p.channel()` becomes roughly `p.vptr[slot_of_channel](&p)`. One table per class, one pointer per object: adding the first virtual function grows every object by a pointer.

            ### override and final
            Without `override`, getting the signature slightly wrong (a missing `const`, `int` vs `long`) declares a **new** function that hides the base one, and dispatch silently keeps calling the base. With `override`, the compiler checks that something is actually overridden. `final` ends the chain: no class below can override that function.

            ### Pure virtual and abstract classes
            `= 0` says "derived classes must provide this". A class with any pure virtual function is **abstract**: you can hold pointers and references to it but can't create one. A derived class that doesn't override every pure virtual is abstract too. A pure virtual function may still have a body, which derived classes can call as `Base::f()`; a pure virtual **destructor** must have one, because every derived destructor calls it.

            ### Virtual calls during construction and destruction
            While `Base`'s constructor runs, the derived part doesn't exist yet, so the object's dynamic type is `Base` and the vptr points at Base's table. A virtual call there runs `Base`'s version. The same happens in reverse in destructors. Calling a **pure** virtual this way is undefined (often a "pure virtual method called" crash). If derived classes need setup logic, use a factory function that constructs, then calls `init()`.

            ### Default arguments
            Defaults are filled in at the call site from the declaration the compiler sees, which is the static type. `base_ref.greet()` uses the base's default value but runs the derived body. Don't give overrides different defaults.

            ### What a virtual call costs
            The call itself is a couple of loads and an indirect branch, usually a few cycles when the branch predictor guesses right. The bigger cost is what the compiler **can't** do: it can't inline an unknown function, so it can't optimise across the call or vectorise a loop around it. In a hot loop over millions of mixed objects, cache misses on vtables and mispredicted branches add up. The fixes, in order:
            - Measure first; most code never notices.
            - Let the compiler **devirtualise**: it can when it knows the dynamic type (a local object, a `final` class or function, link-time optimisation seeing every derived class).
            - Group objects by type and process each group, or use compile-time polymorphism (templates, CRTP) or `std::variant` when the set of types is closed.

            ### The virtual destructor rule
            ```cpp
            std::unique_ptr<Payment> p = std::make_unique<Upi>();
            ```
            When `p` dies it calls `delete` on a `Payment*`. If `~Payment` is virtual, `~Upi` runs first, then `~Payment`. If it isn't, the behaviour is undefined: in practice `Upi`'s members (strings, buffers, sockets) are never destroyed. Rule: a base class meant to be used polymorphically gets a public virtual destructor; a base not meant for that gets a protected non-virtual one so `delete base_ptr` can't compile. (`std::shared_ptr<Base>(new Derived)` happens to remember the right deleter, but don't rely on that.)

            Use it when: the set of types is open (plugins, user-added shapes, new payment channels) and callers should depend only on the base interface.
        """),
        interview=[
            card("How do virtual functions work under the hood?",
                 "Each polymorphic class has a vtable of function pointers and every object stores a vptr to its class's table, set during construction. A virtual call loads the vptr, picks the slot for that function, and makes an indirect call, so the object's dynamic type decides which body runs.",
                 twists=["How many vtables exist if you create a million `Upi` objects?",
                         "Where does the vptr point while the base constructor is running?"]),
            card("Why should a polymorphic base class have a virtual destructor?",
                 "Because deleting a derived object through a base pointer calls the base destructor; if it isn't virtual that's undefined behaviour and the derived part is never cleaned up. With a virtual destructor the derived destructor runs first, then the base one.",
                 twists=["`std::unique_ptr<Base> p = std::make_unique<Derived>();` and Base has no virtual destructor. What leaks?",
                         "When is a protected non-virtual destructor the better choice?"], trap=True),
            card("What happens if you call a virtual function from a constructor?",
                 "It dispatches to the version of the class whose constructor is running, because the derived part isn't built yet. Calling a pure virtual function that way is undefined behaviour.",
                 twists=["Java calls the derived override from a base constructor. Why does C++ refuse?"], trap=True),
            card("What does `override` buy you?",
                 "A compile-time check that the function really overrides a base virtual. Without it, a mismatched signature silently creates a new, hiding function and calls keep going to the base version.",
                 twists=["The base has `virtual void send() const;` and you write `void send() override;`. What happens?"]),
            card("What do virtual calls cost, and how can you avoid the cost?",
                 "An indirect call that usually predicts well, but it blocks inlining and the optimisations that follow, and may miss cache on the vtable. Avoid it in hot paths with `final`, known concrete types, grouping by type, templates/CRTP or `std::variant` when the set of types is closed.",
                 twists=["Can a pure virtual function have a body? Who would call it?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <string>
                struct Animal {
                    virtual ~Animal() = default;
                    virtual std::string sound() const { return "..."; }
                    std::string kind() const { return "animal"; }
                };
                struct Dog : Animal {
                    std::string sound() const override { return "woof"; }
                    std::string kind() const { return "dog"; }
                };
                int main() {
                    Dog d;
                    const Animal& a = d;
                    std::cout << a.sound() << " " << a.kind() << "\\n";
                }
                """, ["woof animal", "woof dog", "... animal", "... dog"], 0,
                    "`sound` is virtual, so the Dog body runs. `kind` isn't, so the static type Animal decides."),
            predict("""
                #include <iostream>
                struct Base {
                    Base() { hello(); }
                    virtual ~Base() = default;
                    virtual void hello() const { std::cout << "Base\\n"; }
                };
                struct Derived : Base {
                    void hello() const override { std::cout << "Derived\\n"; }
                };
                int main() {
                    Derived d;
                    d.hello();
                }
                """, ["Base\nDerived", "Derived\nDerived", "Derived", "Base\nBase"], 0,
                    "During Base's constructor the object is still a Base, so `hello()` runs Base's version. After construction, it's a Derived."),
            predict("""
                #include <iostream>
                struct Shape {
                    virtual ~Shape() = default;
                    virtual void draw() const { std::cout << "shape\\n"; }
                };
                struct Circle : Shape {
                    void draw() override { std::cout << "circle\\n"; }
                };
                int main() {
                    Circle c;
                    const Shape& s = c;
                    s.draw();
                }
                """, ["Error: CompileError", "circle", "shape"], 0,
                    "Circle::draw is missing `const`, so it doesn't override anything; `override` turns that into a compile error. Without `override` it would silently print `shape`."),
            predict("""
                #include <iostream>
                struct Shape {
                    virtual ~Shape() = default;
                    virtual double area() const = 0;
                };
                int main() {
                    Shape s;
                    std::cout << s.area() << "\\n";
                }
                """, ["Error: CompileError", "0", "Error: RuntimeError"], 0,
                    "Shape has a pure virtual function, so it's abstract and can't be instantiated."),
            predict("""
                #include <iostream>
                #include <memory>
                struct Notifier {
                    virtual ~Notifier() { std::cout << "~Notifier\\n"; }
                };
                struct Sms : Notifier {
                    ~Sms() override { std::cout << "~Sms\\n"; }
                };
                int main() {
                    std::unique_ptr<Notifier> n = std::make_unique<Sms>();
                }
                """, ["~Sms\n~Notifier", "~Notifier", "~Notifier\n~Sms", "~Sms"], 0,
                    "The virtual destructor dispatches to ~Sms, which then calls the base destructor automatically."),
            predict("""
                #include <iostream>
                #include <string>
                struct Base {
                    virtual ~Base() = default;
                    virtual void greet(std::string who = "base") const { std::cout << "Base " << who << "\\n"; }
                };
                struct Derived : Base {
                    void greet(std::string who = "derived") const override { std::cout << "Derived " << who << "\\n"; }
                };
                int main() {
                    Derived d;
                    const Base& b = d;
                    b.greet();
                }
                """, ["Derived base", "Derived derived", "Base base", "Base derived"], 0,
                    "The body is chosen at run time (Derived), but the default argument is filled in at compile time from the static type (Base)."),
            review("An AI wrote this order-export hierarchy. Memory grows every time an export runs. Why?", """
                struct Exporter {
                    ~Exporter() {}
                    virtual void run() = 0;
                };
                struct CsvExporter : Exporter {
                    std::vector<std::string> rows;
                    void run() override { rows.assign(100000, "row"); }
                };
                void job() {
                    Exporter* e = new CsvExporter;
                    e->run();
                    delete e;
                }
                """, ["Line 2: the destructor isn't virtual, so `delete e` is undefined and ~CsvExporter (and `rows`) never runs",
                      "Line 3: pure virtual functions can't be called through a pointer", "Line 7: assign leaks the old strings", "Nothing is wrong"], 0,
                     "Deleting through a base pointer needs `virtual ~Exporter() = default;`. Better still, use std::unique_ptr so there's no manual delete."),
            concept("A program creates 1,000 objects of class `Upi`, which has 3 virtual functions. How many vtables and vptrs exist for Upi, typically?",
                    ["One vtable for the class, one vptr in each of the 1,000 objects", "1,000 vtables and 1,000 vptrs",
                     "3 vtables, one per virtual function", "No vptrs: the compiler resolves virtual calls at compile time"], 0,
                    "The table is per class and shared; each object only stores a pointer to it."),
            scenario("A quant team's pricer loops over 50 million options each tick and calls `opt->price()` through a `std::vector<std::unique_ptr<Option>>`. Profiling shows the virtual calls dominate. What's the best first move?",
                     ["Group options by concrete type (or use std::variant / templates) so the calls can be inlined",
                      "Add more virtual functions to spread the cost", "Switch to `std::shared_ptr`", "Mark `price()` as `inline` in the base class"], 0,
                     "The cost is lost inlining plus scattered memory. Knowing the type at compile time (or batching by type) lets the compiler inline and vectorise. `inline` doesn't devirtualise anything."),
            fill("Fill in the blank so `Shape` becomes abstract and the program prints `1 4`.", """
                #include <iostream>
                #include <type_traits>
                struct Shape {
                    virtual ~Shape() = default;
                    virtual double area() const ____;
                };
                struct Square : Shape {
                    double area() const override { return 4; }
                };
                int main() {
                    Square sq;
                    const Shape& s = sq;
                    std::cout << std::is_abstract_v<Shape> << " " << s.area() << "\\n";
                }
                """, ["= 0", "{ return 0; }", "= default"], 0,
                 "`= 0` makes the function pure virtual and the class abstract. A body would make Shape concrete (prints `0 4`), and `= default` isn't allowed on an ordinary function.", expect="1 4"),
            concept("When can the compiler turn `p->send()` into a direct (even inlined) call?",
                    ["When it can prove the dynamic type, e.g. the class or `send` is `final`, or it sees the object being created",
                     "Whenever `send` is short", "Only at -O0", "Never; virtual calls are always indirect"], 0,
                    "Devirtualisation needs proof of the exact type. `final`, local objects and link-time optimisation give the compiler that proof."),
            order("Put the lines in order so the program prints `sms`.", [
                "#include <iostream>",
                "struct Notifier { virtual ~Notifier() = default; virtual void send() const = 0; };",
                "struct Sms : Notifier { void send() const override { std::cout << \"sms\\n\"; } };",
                "int main() {",
                "    Sms s;",
                "    const Notifier& n = s;",
                "    n.send();",
                "}",
            ], "The interface comes before the class that implements it; the object exists before a reference binds to it, and the call goes through the base reference.", expect="sms"),
        ],
        hook=hook(
            "A vtable is a restaurant's speed-dial card stuck on each delivery bag. The rider (the caller) doesn't know which kitchen made the food, but pressing button 2 on the card reaches the right one. Every bag from the same kitchen carries the same card.",
            "Virtual call: follow the object's vptr to its class table, then call the slot.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/virtual",
    ),
    topic(
        "cpp-oop-slicing", "Object slicing, upcasting and downcasting", "interview", 3, 5, 22,
        covers=[
            "Slicing when copying a derived object into a base object",
            "Upcasting is implicit and safe; downcasting needs a check",
            "dynamic_cast and RTTI: nullptr for pointers, std::bad_cast for references",
            "static_cast downcasts and their danger",
            "typeid and type_info",
            "Polymorphic containers hold pointers (std::unique_ptr), not values",
            "Covariant return types and the clone idiom",
        ],
        brief=md("""
            - **Slicing:** copying a `Circle` into a `Shape` *object* keeps only the Shape part. The copy's vptr is Shape's, so virtual calls run Shape's versions.
            - It happens on pass-by-value, `std::vector<Shape>`, and `Shape s = circle;`. Use references or pointers.
            - **Upcast** (Derived to Base) is implicit and always safe. **Downcast** (Base to Derived) needs proof.
            - `dynamic_cast<Circle*>(p)` checks at run time using **RTTI**: `nullptr` if wrong. On a reference it throws `std::bad_cast`. Needs a polymorphic base.
            - `static_cast<Circle*>(p)` doesn't check; if `p` isn't really a Circle, using it is undefined.
            - `typeid(*p)` gives the dynamic type only for polymorphic classes.
            - Store polymorphic objects as `std::vector<std::unique_ptr<Shape>>`.
            - An override may return a pointer to a more derived class (**covariant return**), which makes `clone()` work.
            - **Trap:** a `catch (std::exception e)` slices too; catch by `const&`.
        """),
        deep=md("""
            ### Why slicing happens
            A `Shape` variable has room for exactly a `Shape`. When you copy a `Circle` into it, the `Shape` copy constructor runs and copies the base part; the radius has nowhere to go. The new object is a genuine `Shape`, with Shape's vptr, so it forgets it was ever a circle.

            ```cpp
            struct Shape  { virtual ~Shape() = default; virtual std::string name() const { return "shape"; } };
            struct Circle : Shape { double r = 5; std::string name() const override { return "circle"; } };

            void byValue(Shape s)      { std::cout << s.name() << "\\n"; }   // sliced: "shape"
            void byRef(const Shape& s) { std::cout << s.name() << "\\n"; }   // "circle"

            std::vector<Shape> bag;
            bag.push_back(Circle{});           // stored as a plain Shape
            ```

            A quieter version is **partial assignment**: with `Shape& a = c1;` then `a = c2;`, only the Shape part of `c2` is assigned into `c1`, leaving a half-updated object. Ways to prevent slicing:
            - Pass polymorphic objects by `const&` or pointer; keep them in containers of `std::unique_ptr<Base>`.
            - Make the base abstract (no `Shape` object can exist to slice into).
            - Delete or protect the base copy operations if the hierarchy isn't meant to be copied by value.
            - Catch exceptions by `const&`.

            ### Upcasts and downcasts
            Converting `Circle*` to `Shape*` is an **upcast**: always valid, implicit. Going back needs the programmer to know the dynamic type.

            ```cpp
            Shape* s = getShape();
            if (auto* c = dynamic_cast<Circle*>(s)) {    // nullptr if s isn't a Circle
                std::cout << c->r << "\\n";
            }
            Circle& cr = dynamic_cast<Circle&>(*s);        // throws std::bad_cast if wrong
            ```

            `dynamic_cast` uses **RTTI** (run-time type information) stored alongside the vtable, so it only works when the base has at least one virtual function; on a non-polymorphic base it doesn't compile. It also handles cross-casts between sibling bases under multiple inheritance. It costs a walk over the class hierarchy, typically far more than a virtual call, and some codebases build with `-fno-rtti`, which disables it.

            `static_cast<Circle*>(s)` does the pointer arithmetic with no check. It's fine when you know the type for certain (an enum tag you checked, CRTP where the base is always given its derived type). If you're wrong, the behaviour is undefined: you'll read fields that aren't there.

            A lot of `dynamic_cast` in a codebase is a design smell: code asking "what are you?" usually wants a virtual function that does the job.

            ### typeid
            `typeid(expr)` returns a `const std::type_info&`. For an lvalue of polymorphic type it reports the **dynamic** type; for anything else, the static type. Compare with `==`; don't rely on `.name()`, whose text is implementation-defined (g++ prints mangled names). `typeid(*p)` on a null pointer to a polymorphic type throws `std::bad_typeid`. To use a type as a map key, wrap it in `std::type_index`.

            ### Polymorphic containers
            ```cpp
            std::vector<std::unique_ptr<Payment>> methods;
            methods.push_back(std::make_unique<Upi>());
            methods.push_back(std::make_unique<Card>());
            for (const auto& m : methods) m->pay(499);
            ```
            Each element is one pointer; the objects live on the heap and keep their real types. The container owns them, so nothing leaks. The cost is a heap allocation per object and scattered memory, which matters in hot loops.

            ### Covariant returns and clone
            You can't copy a `Shape&` into a new object of the right type with a copy constructor, because you don't know the type. A virtual `clone()` does it, and an override may narrow the return type to its own class:

            ```cpp
            struct Shape  { virtual ~Shape() = default; virtual Shape* clone() const = 0; };
            struct Circle : Shape { Circle* clone() const override { return new Circle(*this); } };
            ```
            Covariance only works for raw pointers and references, not for `std::unique_ptr`; modern code returns `std::unique_ptr<Shape>` from a public non-virtual `clone()` that wraps a private virtual one.

            Use it when: you must keep heterogeneous objects together or copy them without knowing their types; reach for `dynamic_cast` only at boundaries where the type genuinely isn't known.
        """),
        interview=[
            card("What is object slicing?",
                 "Copying a derived object into a base-class object copies only the base part; the derived members are dropped and the copy's dynamic type is the base. It happens with pass-by-value, containers of base objects and assignment, and is avoided with references, pointers or an abstract base.",
                 twists=["Why does `catch (std::exception e)` lose the message of a `std::runtime_error`'s subclass?",
                         "`std::vector<Shape> v; v.push_back(Circle{});` compiles. What's wrong?"], trap=True),
            card("dynamic_cast vs static_cast for downcasting?",
                 "`dynamic_cast` checks the real type at run time using RTTI and returns `nullptr` (pointers) or throws `std::bad_cast` (references); it needs a polymorphic base. `static_cast` doesn't check, so a wrong downcast is undefined behaviour; use it only when the type is guaranteed.",
                 twists=["What does `dynamic_cast` need from the base class to compile?",
                         "Your build uses `-fno-rtti`. Which of the two still works?"]),
            card("What does `typeid` return for a base pointer to a derived object?",
                 "`typeid(*p)` gives the derived (dynamic) type if the class is polymorphic; otherwise it gives the static base type. `typeid(p)` itself is just the pointer type.",
                 twists=["`typeid(*p)` where p is a null `Shape*` and Shape is polymorphic. What happens?"], trap=True),
            card("How do you copy an object you only have through a base reference?",
                 "Give the hierarchy a virtual `clone()`; each class returns a copy of itself. With covariant return types an override can return `Circle*` instead of `Shape*`; with smart pointers, return `std::unique_ptr<Shape>` instead.",
                 twists=["Why can't `clone()` return `std::unique_ptr<Circle>` as a covariant override?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <string>
                struct Shape {
                    virtual ~Shape() = default;
                    virtual std::string name() const { return "shape"; }
                };
                struct Circle : Shape {
                    std::string name() const override { return "circle"; }
                };
                void byValue(Shape s) { std::cout << s.name() << " "; }
                void byRef(const Shape& s) { std::cout << s.name() << "\\n"; }
                int main() {
                    Circle c;
                    byValue(c);
                    byRef(c);
                }
                """, ["shape circle", "circle circle", "shape shape", "circle shape"], 0,
                    "Pass-by-value builds a new Shape from the Circle (slicing); the reference still refers to the Circle."),
            predict("""
                #include <iostream>
                #include <string>
                #include <vector>
                struct Shape {
                    virtual ~Shape() = default;
                    virtual std::string name() const { return "shape"; }
                };
                struct Circle : Shape {
                    std::string name() const override { return "circle"; }
                };
                int main() {
                    std::vector<Shape> shapes;
                    shapes.push_back(Circle{});
                    std::cout << shapes[0].name() << "\\n";
                }
                """, ["shape", "circle", "Error: CompileError"], 0,
                    "A vector of Shape stores Shape objects; the Circle was sliced on the way in."),
            predict("""
                #include <iostream>
                #include <string>
                struct Payment { virtual ~Payment() = default; };
                struct Upi : Payment { std::string vpa = "asha@okbank"; };
                struct Card : Payment {};
                int main() {
                    Card card;
                    Payment* p = &card;
                    Upi* u = dynamic_cast<Upi*>(p);
                    std::cout << (u == nullptr) << "\\n";
                }
                """, ["1", "0", "Error: std::bad_cast"], 0,
                    "The object is a Card, so the checked pointer downcast to Upi* returns nullptr."),
            predict("""
                #include <iostream>
                struct Payment { virtual ~Payment() = default; };
                struct Upi : Payment {};
                struct Card : Payment {};
                int main() {
                    Card card;
                    Payment& p = card;
                    Upi& u = dynamic_cast<Upi&>(p);
                    (void)u;
                }
                """, ["Error: std::bad_cast", "Error: CompileError", "Nothing is printed and it exits normally"], 0,
                    "A reference can't be null, so a failed `dynamic_cast` to a reference throws std::bad_cast; uncaught, it ends the program."),
            predict("""
                #include <iostream>
                struct Base { int id = 1; };
                struct Derived : Base { int extra = 2; };
                int main() {
                    Derived d;
                    Base* b = &d;
                    Derived* back = dynamic_cast<Derived*>(b);
                    std::cout << back->extra << "\\n";
                }
                """, ["Error: CompileError", "2", "Error: std::bad_cast"], 0,
                    "Base has no virtual functions, so it isn't polymorphic and `dynamic_cast` can't downcast from it."),
            predict("""
                #include <iostream>
                #include <typeinfo>
                struct A {};
                struct B : A {};
                struct P { virtual ~P() = default; };
                struct Q : P {};
                int main() {
                    B b;
                    A* a = &b;
                    Q q;
                    P* p = &q;
                    std::cout << (typeid(*a) == typeid(B)) << (typeid(*p) == typeid(Q)) << "\\n";
                }
                """, ["01", "11", "00", "10"], 0,
                    "`typeid` sees the dynamic type only for polymorphic classes. A has no virtual function, so `typeid(*a)` is A."),
            predict("""
                #include <iostream>
                struct Shape {
                    virtual ~Shape() = default;
                    virtual Shape* clone() const = 0;
                    virtual int sides() const = 0;
                };
                struct Square : Shape {
                    Square* clone() const override { return new Square(*this); }
                    int sides() const override { return 4; }
                };
                int main() {
                    Square sq;
                    Square* copy = sq.clone();
                    const Shape& s = sq;
                    Shape* other = s.clone();
                    std::cout << copy->sides() << other->sides() << "\\n";
                    delete copy;
                    delete other;
                }
                """, ["44", "Error: CompileError", "40"], 0,
                    "Returning `Square*` where the base returns `Shape*` is a legal covariant override, and either call makes a real Square."),
            review("An AI wrote this to apply a cashback offer only to UPI payments. What's wrong?", """
                void applyCashback(Payment* p) {
                    auto* upi = static_cast<Upi*>(p);
                    if (upi) {
                        upi->cashback += 20;
                    }
                }
                """, ["Line 2: static_cast doesn't check the type; for a Card it gives a bogus pointer and line 4 is undefined. Use dynamic_cast (or a virtual function)",
                      "Line 3: the null check should be `upi != 0`", "Line 4: `+=` can't be used on a member", "Nothing is wrong"], 0,
                     "`static_cast` never returns nullptr for a non-null input, so the check doesn't protect anything. `dynamic_cast` returns nullptr for a non-Upi."),
            scenario("You're writing a checkout that keeps the user's saved methods (UPI, card, net banking) in one list and calls `pay(amount)` on each. How should the list be declared?",
                     ["`std::vector<std::unique_ptr<PaymentMethod>>` with a virtual `pay`",
                      "`std::vector<PaymentMethod>` and push derived objects in", "`std::vector<void*>` and cast each element",
                      "Three separate vectors with a `dynamic_cast` on each call"], 0,
                     "Pointers keep each object's real type and avoid slicing; unique_ptr makes the vector own and free them."),
            fill("Fill in the blank so the program counts the circles and prints `2`.", """
                #include <iostream>
                #include <memory>
                #include <vector>
                struct Shape { virtual ~Shape() = default; };
                struct Circle : Shape {};
                struct Square : Shape {};
                int main() {
                    std::vector<std::unique_ptr<Shape>> shapes;
                    shapes.push_back(std::make_unique<Circle>());
                    shapes.push_back(std::make_unique<Square>());
                    shapes.push_back(std::make_unique<Circle>());
                    int circles = 0;
                    for (const auto& s : shapes)
                        if (____<Circle*>(s.get())) ++circles;
                    std::cout << circles << "\\n";
                }
                """, ["dynamic_cast", "reinterpret_cast", "const_cast"], 0,
                 "Only `dynamic_cast` checks the real type and gives nullptr for the Square. `reinterpret_cast` never returns null here (prints 3), and `const_cast` can't change the type.", expect="2"),
            concept("When is `static_cast` from `Base*` to `Derived*` correct?",
                    ["When the object is guaranteed to be a Derived, e.g. a type tag was checked or CRTP fixes it",
                     "Always, because it checks the type at compile time", "Only if Base has a virtual destructor", "Never; only dynamic_cast can downcast"], 0,
                    "static_cast downcasts are legal and fast, but unchecked. They're right only when correctness is guaranteed some other way."),
            order("Put the lines in order so the program prints `5`.", [
                "#include <iostream>",
                "struct Shape { virtual ~Shape() = default; };",
                "struct Circle : Shape { int r = 5; };",
                "int main() {",
                "    Circle c;",
                "    Shape* s = &c;",
                "    if (auto* p = dynamic_cast<Circle*>(s)) std::cout << p->r << \"\\n\";",
                "}",
            ], "Define the base, then the derived class; upcast implicitly, then downcast with a check before using the result.", expect="5"),
        ],
        hook=hook(
            "Slicing is photocopying a full-colour cricket scorecard on a black-and-white machine: you get a real scorecard, but the colour coding is gone for good. Pass the original (a reference) if you need the colours.",
            "Polymorphism lives behind references and pointers; copying into a base object slices it.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/dynamic_cast",
    ),
    topic(
        "cpp-oop-multiple", "Multiple and virtual inheritance", "mastery", 2, 6, 28,
        covers=[
            "Multiple inheritance and ambiguous names",
            "The diamond problem: two copies of the shared base",
            "Virtual base classes: one shared subobject, built first by the most-derived class",
            "Object layout with multiple bases: one vptr per polymorphic base",
            "this-pointer adjustment and thunks",
            "Interfaces as pure abstract classes; cross-casting between them",
            "When to avoid multiple inheritance",
        ],
        brief=md("""
            - A class can have several bases: `struct Report : Printable, Saveable`. Bases are built left to right.
            - If two bases have a member with the same name, using it unqualified is **ambiguous**; write `obj.Camera::id`.
            - **Diamond:** `Camera` and `Phone` both derive from `Device`; `SmartPhone : Camera, Phone` then holds **two** Device subobjects.
            - `struct Camera : virtual Device` makes Device a **virtual base**: one shared copy. The **most-derived** class constructs it, before any other base, and intermediate classes' arguments to it are ignored.
            - Layout: each base is a subobject at its own offset, each polymorphic base with its own vptr. Converting `Report*` to `Saveable*` may **adjust the pointer**.
            - Multiple inheritance of **interfaces** (pure abstract, no data) is the clean, common use.
            - **Trap:** virtual inheritance doesn't come free: access to the virtual base goes through an extra indirection, and every class down the chain must handle its constructor.
        """),
        deep=md("""
            ### Several bases
            ```cpp
            struct Printable { virtual ~Printable() = default; virtual void print() const = 0; };
            struct Saveable  { virtual ~Saveable()  = default; virtual void save()  const = 0; };
            struct Report : Printable, Saveable {
                void print() const override { std::cout << "print\\n"; }
                void save()  const override { std::cout << "save\\n"; }
            };
            ```
            A `Report` converts to both `Printable&` and `Saveable&`. Bases are constructed in the order they are listed, destroyed in reverse. If both bases declared a member `id`, `r.id` would be ambiguous even if only one is accessible; you'd qualify it as `r.Printable::id`, or add a `using` declaration to pick one.

            ### The diamond
            ```cpp
            struct Device { int id; explicit Device(int i) : id(i) {} };
            struct Camera : Device { Camera() : Device(1) {} };
            struct Phone  : Device { Phone()  : Device(2) {} };
            struct SmartPhone : Camera, Phone {};
            ```
            A `SmartPhone` now contains two separate `Device` subobjects with ids 1 and 2. `s.id` doesn't compile (which one?), and converting `SmartPhone*` to `Device*` is ambiguous too. Sometimes two copies are what you want (two independent counters); usually they're a bug.

            ### Virtual base classes
            Writing `struct Camera : virtual Device` and `struct Phone : virtual Device` asks for **one** shared Device. Since neither Camera nor Phone owns it alone, the rule is:
            - The **most-derived** class (the one you actually create) initialises every virtual base, directly in its own initialiser list, even though it isn't a direct base.
            - Virtual bases are built **first**, before any non-virtual base.
            - The `Device(1)` and `Device(2)` in Camera and Phone are **skipped** when they're used as part of a SmartPhone; they run only when you create a plain Camera or Phone.
            - If the most-derived class doesn't mention the virtual base, its default constructor is used, and the code fails to compile if there isn't one.

            ```cpp
            struct Camera : virtual Device { Camera() : Device(1) {} };
            struct Phone  : virtual Device { Phone()  : Device(2) {} };
            struct SmartPhone : Camera, Phone { SmartPhone() : Device(3) {} };
            SmartPhone s;   // s.id == 3, one Device
            Camera c;       // c.id == 1
            ```

            The standard library's `std::basic_iostream` is the classic real example: it derives from `basic_istream` and `basic_ostream`, which share a virtual `basic_ios` base, so a `std::fstream` has one stream state.

            ### What the object looks like
            For `Report`, a typical layout (Itanium ABI, used by g++ and clang on Linux and macOS) is:
            1. the `Printable` subobject at offset 0, with its vptr,
            2. the `Saveable` subobject after it, with a **second** vptr,
            3. Report's own members.

            Converting `Report*` to `Saveable*` therefore **adds an offset**: the two pointers hold different addresses for the same object. The compiler does this automatically (and keeps null as null). When you call `save()` through the `Saveable*`, the vtable entry is a small **thunk** that subtracts the offset to get back the `Report*` `this` before jumping to `Report::save`. `dynamic_cast<void*>(ptr)` always gives the start of the most-derived object. One consequence: never `reinterpret_cast` or C-style cast between bases of a multiply derived object, or cast through `void*`, because no adjustment happens.

            Virtual bases sit at an offset that depends on the most-derived class, so the offset is looked up at run time (stored in the vtable). Each access to a virtual-base member pays that extra load, and each object carries extra vptrs.

            ### Interfaces
            A class with only pure virtual functions and a virtual destructor, and no data, is C++'s **interface**. Inheriting several interfaces plus at most one implementation base gives the useful part of multiple inheritance with none of the diamond pain, much like Java's `implements`. `dynamic_cast` can **cross-cast** from one interface to a sibling (`Printable*` to `Saveable*`) when the object implements both.

            ### When to avoid it
            - Two bases that both carry data or state: use composition.
            - Any diamond you didn't design deliberately.
            - When one base exists only to share code: prefer a member or a free function.
            - Hot paths where the pointer adjustments and extra indirections matter.

            Use it when: a type genuinely plays several independent roles (printable, serialisable, observable), expressed as interfaces.
        """),
        interview=[
            card("What is the diamond problem and how does C++ solve it?",
                 "When two classes derive from the same base and a fourth class derives from both, the fourth contains two copies of the base, so names and conversions are ambiguous. Declaring the shared base `virtual` in the middle classes gives one shared subobject.",
                 twists=["With virtual inheritance, who calls the shared base's constructor?",
                         "Camera passes `Device(1)` and Phone passes `Device(2)`. Which id does a SmartPhone get?"], trap=True),
            card("Why can converting a pointer to a base change its address?",
                 "With multiple inheritance each base is a subobject at its own offset, so `Saveable* s = &report;` points into the middle of the object. The compiler adds the offset on conversion and vtable thunks undo it when an override is called through that base.",
                 twists=["Why is `reinterpret_cast<Saveable*>(&report)` wrong while `static_cast` is fine?",
                         "How do you get the start address of the full object from a `Saveable*`?"]),
            card("What does virtual inheritance cost?",
                 "Extra hidden pointers or offsets per object, an indirection to reach the virtual base's members, a more complex constructor protocol (the most-derived class initialises it), and harder-to-reason-about layout. Use it only when one shared base is really needed.",
                 twists=["Why can't the compiler put a virtual base at a fixed offset?"]),
            card("How do you write an interface in C++?",
                 "A class with a virtual destructor and only pure virtual functions, no data members. Classes implement several interfaces through multiple inheritance, and code depends only on the interface type.",
                 twists=["Given a `Printable*`, how do you check whether the object is also `Saveable`?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <string>
                struct Person { std::string name = "Riya"; };
                struct Employee : Person {};
                struct Student : Person {};
                struct Intern : Employee, Student {};
                int main() {
                    Intern i;
                    std::cout << i.name << "\\n";
                }
                """, ["Error: CompileError", "Riya", "RiyaRiya"], 0,
                    "Intern has two Person subobjects, so `i.name` is ambiguous and doesn't compile."),
            predict("""
                #include <iostream>
                struct Device { Device() { std::cout << "D"; } };
                struct Camera : virtual Device { Camera() { std::cout << "C"; } };
                struct Phone : virtual Device { Phone() { std::cout << "P"; } };
                struct SmartPhone : Camera, Phone { SmartPhone() { std::cout << "S\\n"; } };
                int main() {
                    SmartPhone s;
                }
                """, ["DCPS", "DCDPS", "CPDS", "SCPD"], 0,
                    "One shared Device, built first; then the bases left to right, then the body. Without `virtual` it would print DCDPS."),
            predict("""
                #include <iostream>
                struct Device { int id; explicit Device(int i) : id(i) {} };
                struct Camera : virtual Device { Camera() : Device(1) {} };
                struct Phone : virtual Device { Phone() : Device(2) {} };
                struct SmartPhone : Camera, Phone { SmartPhone() : Device(3) {} };
                int main() {
                    SmartPhone s;
                    Camera c;
                    std::cout << s.id << " " << c.id << "\\n";
                }
                """, ["3 1", "1 1", "2 1", "1 2"], 0,
                    "The most-derived class initialises the virtual base, so SmartPhone's Device(3) wins. A plain Camera is its own most-derived class and uses Device(1)."),
            fill("This SmartPhone has two separate Device subobjects. Fill in the blank so it prints Phone's id, `2`.", """
                #include <iostream>
                struct Device { int id; explicit Device(int i) : id(i) {} };
                struct Camera : Device { Camera() : Device(1) {} };
                struct Phone : Device { Phone() : Device(2) {} };
                struct SmartPhone : Camera, Phone {};
                int main() {
                    SmartPhone s;
                    std::cout << s.____::id << "\\n";
                }
                """, ["Phone", "Camera", "Device", "SmartPhone"], 0,
                 "Qualifying with the path picks one copy. `Device::id` or `SmartPhone::id` is still ambiguous, and `Camera::id` gives 1.", expect="2"),
            predict("""
                #include <iostream>
                struct Printable { virtual ~Printable() = default; virtual void print() const = 0; };
                struct Saveable { virtual ~Saveable() = default; virtual void save() const = 0; };
                struct Report : Printable, Saveable {
                    void print() const override { std::cout << "print "; }
                    void save() const override { std::cout << "save\\n"; }
                };
                int main() {
                    Report r;
                    const Printable* p = &r;
                    p->print();
                    if (auto* s = dynamic_cast<const Saveable*>(p)) s->save();
                    else std::cout << "no\\n";
                }
                """, ["print save", "print no", "Error: CompileError", "print Error: std::bad_cast"], 0,
                    "`dynamic_cast` can cross-cast between sibling bases: it finds the full Report and then its Saveable part."),
            predict("""
                #include <iostream>
                struct Printable { virtual ~Printable() = default; };
                struct Saveable { virtual ~Saveable() = default; };
                struct Report : Printable, Saveable {};
                int main() {
                    Report r;
                    Saveable* s = &r;
                    std::cout << (dynamic_cast<void*>(s) == static_cast<void*>(&r)) << "\\n";
                }
                """, ["1", "0", "Error: CompileError"], 0,
                    "`dynamic_cast<void*>` always returns the address of the most-derived object, undoing any base-pointer adjustment."),
            concept("`Report` derives from `Printable` then `Saveable`, both polymorphic. On g++, `Saveable* s = &report;` typically...",
                    ["points a few bytes into the object, at the Saveable subobject; the compiler adds that offset",
                     "holds exactly the same address as `&report`", "copies the Saveable part into a new object", "needs an explicit reinterpret_cast"], 0,
                    "Each base is a subobject at its own offset. Implicit and static_cast conversions apply the offset; reinterpret_cast wouldn't."),
            concept("How many vptrs does a typical `Report : Printable, Saveable` object hold if both bases have virtual functions?",
                    ["Two: one in each polymorphic base subobject", "One, shared by the whole object", "None; vptrs are per class", "Three: one per class involved"], 0,
                    "In the common ABIs the primary base shares the object's vptr and every further polymorphic base brings its own."),
            review("An AI modelled a college ERP like this. A teaching assistant ends up with two different names after `ta.Student::name = \"Kabir\";`. What's the fix?", """
                struct Person  { std::string name; };
                struct Student : Person { int roll; };
                struct Staff   : Person { int empId; };
                struct TeachingAssistant : Student, Staff {};
                """, ["Lines 2-3: derive `virtual Person` (or better, give TA a Person member and roles) so there's only one name",
                      "Line 1: `name` must be private", "Line 4: the base order must be Staff, Student", "Nothing is wrong"], 0,
                     "Without virtual inheritance there are two Person subobjects. A virtual base shares one; composition with role objects is often cleaner still."),
            scenario("You're designing a trading gateway: `Order` objects must be loggable, serialisable to the exchange format and comparable. A teammate proposes `Order : Logger, Serializer, Comparator`, where each base holds buffers and config. What do you suggest?",
                     ["Keep Order's data in Order; implement small pure interfaces (or free functions) and hold shared services as members",
                      "Make all three bases virtual to be safe", "Use private inheritance from all three", "Merge all three into one huge base class"], 0,
                     "Data-carrying bases multiply layout and lifetime problems. Interfaces with no data, plus composition for services, keep the type simple and fast."),
            concept("In a hierarchy with a virtual base, which constructor initialises the virtual base?",
                    ["The constructor of the most-derived class being created", "The first class that inherits it virtually",
                     "Every class in the chain, in order", "None; virtual bases are always default-constructed"], 0,
                    "Only the most-derived class knows the full layout, so it builds the shared base first; intermediate initialisers are ignored."),
            order("Put the lines in order so the program prints `9`.", [
                "#include <iostream>",
                "struct Device { int id; explicit Device(int i) : id(i) {} };",
                "struct Camera : virtual Device { Camera() : Device(1) {} };",
                "struct Phone : Camera { Phone() : Device(9) {} };",
                "int main() {",
                "    Phone p;",
                "    std::cout << p.id << \"\\n\";",
                "}",
            ], "Phone isn't a direct child of Device, but as the most-derived class it initialises the virtual base itself, so Camera's Device(1) is skipped.", expect="9"),
        ],
        hook=hook(
            "A joint family house: two siblings each inherit from the same grandparent. Without virtual inheritance each sibling builds a separate copy of the ancestral house; with it, both live in the one house, and whoever owns the whole property today decides how it's set up.",
            "A virtual base is shared once, and the most-derived class builds it first.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/derived_class#Virtual_base_classes",
    ),
    topic(
        "cpp-oop-patterns", "Design patterns in C++", "interview", 3, 6, 32,
        covers=[
            "Singleton (Meyers) and why it is debated",
            "Factory and abstract factory",
            "Observer, strategy and visitor (classic and std::variant + std::visit)",
            "The pimpl idiom",
            "Type erasure and how std::function works",
            "SOLID principles in C++",
        ],
        brief=md("""
            - **Meyers singleton:** `static T& instance() { static T t; return t; }`: built on first use, thread-safe since C++11, but debated as hidden global state.
            - **Factory:** returns `std::unique_ptr<Base>`, picking the type from data. **Abstract factory:** makes a family of matching objects.
            - **Strategy:** pass behaviour in, as an interface, a template parameter or a `std::function`.
            - **Observer:** a subject keeps callbacks and calls them on change; watch for dangling observers.
            - **Visitor:** add operations over a fixed set of types; in modern C++ use `std::variant` + `std::visit`.
            - **Pimpl:** hide members behind `std::unique_ptr<Impl>` to cut compile times and keep the ABI stable.
            - **Type erasure:** a value type that wraps anything fitting an interface via a hidden virtual base; `std::function` works this way.
            - **SOLID** applies; templates are a second way to depend on abstractions.
            - **Trap:** with pimpl, defaulting the destructor in the header fails to compile: `Impl` is incomplete there. Define it in the .cpp.
        """),
        deep=md("""
            Patterns are names for designs that keep coming back. Interviewers want the trade-offs and the modern C++ spelling, not UML.

            ### Singleton
            ```cpp
            class Config {
            public:
                static Config& instance() { static Config c; return c; }   // built on first call
                Config(const Config&) = delete;
                Config& operator=(const Config&) = delete;
            private:
                Config() = default;
            };
            ```
            Since C++11 the local static is initialised exactly once even if several threads call `instance()` together ("magic statics"), and lazy construction avoids the static initialisation order problem between translation units. The debate: it's a global in disguise. Every function can reach it, so dependencies are invisible, tests can't swap in a fake, and destruction order at exit can still bite. Prefer passing the dependency in; keep singletons for truly process-wide things (a logger, a hardware handle).

            ### Factory and abstract factory
            ```cpp
            std::unique_ptr<PaymentMethod> makePayment(std::string_view kind) {
                if (kind == "upi")  return std::make_unique<Upi>();
                if (kind == "card") return std::make_unique<Card>();
                throw std::invalid_argument("unknown payment method");
            }
            ```
            Callers depend on `PaymentMethod` only; adding net banking touches one function. A registry (`std::unordered_map<std::string, std::function<std::unique_ptr<PaymentMethod>()>>`) lets plugins register themselves. An **abstract factory** is an interface whose methods create a family that must match: an `ExchangeFactory` with `makeEncoder()` and `makeFeedParser()`, implemented once for NSE and once for BSE, so you can't mix one exchange's encoder with another's parser.

            ### Strategy
            The algorithm is a parameter. Three spellings:
            - interface + virtual call (choose at run time, one indirection),
            - template parameter (`template <class Pricing> int checkout(int amt, Pricing p)`, chosen at compile time, inlinable, what `std::sort`'s comparator is),
            - `std::function<int(int)>` (any callable, run-time choice, possible heap allocation).

            ### Observer
            A subject keeps a list of callbacks and calls them when something happens (a live cricket score feed notifying the scoreboard, the commentary panel and the stats engine). The C++ hazard is **lifetime**: an observer destroyed without unsubscribing leaves a dangling pointer or a lambda capturing a dead `this`. Return a subscription token whose destructor unsubscribes, or hold `std::weak_ptr`s. Also decide what happens if a callback subscribes or unsubscribes during notification.

            ### Visitor
            The classic form uses double dispatch: each node has `accept(Visitor&)`, which calls `v.visit(*this)`, so the right overload is picked for both the node type and the visitor. It makes adding operations easy (new visitor) and adding types hard (every visitor changes). When the set of types is closed, `std::variant` does the same job without a hierarchy:

            ```cpp
            template <class... Fs> struct overloaded : Fs... { using Fs::operator()...; };
            using Txn = std::variant<Upi, Card>;
            int total(const Txn& t) {
                return std::visit(overloaded{
                    [](const Upi& u)  { return u.amount; },
                    [](const Card& c) { return c.amount + c.fee; }}, t);
            }
            ```
            Forgetting a case is a compile error, values sit inline (no heap, no vptr), and the compiler can inline each branch.

            ### Pimpl
            ```cpp
            // widget.hpp
            class Widget {
            public:
                Widget();
                ~Widget();                       // declared here...
                void render();
            private:
                struct Impl;                     // incomplete type
                std::unique_ptr<Impl> impl_;
            };
            // widget.cpp
            struct Widget::Impl { /* heavy members, third-party headers */ };
            Widget::Widget() : impl_(std::make_unique<Impl>()) {}
            Widget::~Widget() = default;         // ...defined where Impl is complete
            ```
            Changing private members no longer recompiles every file that includes the header, and a library can keep its binary interface stable across versions. The cost is a heap allocation and an extra indirection per call. Moves must also be declared in the header and defaulted in the .cpp.

            ### Type erasure
            You want a value type that holds "anything drawable" without a common base class. Inside, a private abstract `Concept` and a template `Model<T>` that forwards to the wrapped object:
            ```cpp
            class Drawable {
                struct Concept { virtual ~Concept() = default; virtual std::string draw() const = 0; };
                template <class T> struct Model : Concept {
                    T obj;
                    explicit Model(T o) : obj(std::move(o)) {}
                    std::string draw() const override { return obj.draw(); }
                };
                std::unique_ptr<Concept> self_;
            public:
                template <class T> Drawable(T obj) : self_(std::make_unique<Model<T>>(std::move(obj))) {}
                std::string draw() const { return self_->draw(); }
            };
            ```
            `std::function`, `std::any` and `std::move_only_function` (C++23) work this way. Implementations add **small-buffer optimisation**: small callables live inside the object, larger ones on the heap. So `std::function` is flexible but not zero-cost: an indirect call it can't inline and maybe an allocation.

            ### SOLID in C++
            - **Single responsibility:** a class has one reason to change (`OrderBook` shouldn't also write logs to disk).
            - **Open/closed:** add behaviour by adding types (virtual functions, templates, variant cases), not by editing a giant `switch`.
            - **Liskov substitution:** a derived class must honour the base's contract. A `Square` deriving from a `Rectangle` with independent `setWidth`/`setHeight` breaks callers.
            - **Interface segregation:** many small interfaces beat one fat base.
            - **Dependency inversion:** high-level code depends on an abstraction you pass in (an interface reference or a template parameter), not on concrete globals.

            Use it when: a pattern names a problem you actually have; otherwise plain functions and values are the better design.
        """),
        interview=[
            card("How do you write a thread-safe singleton in modern C++, and why are singletons controversial?",
                 "Return a function-local static by reference (Meyers singleton); C++11 guarantees its initialisation happens once even with concurrent callers. It's controversial because it's hidden global state: dependencies are invisible, tests can't replace it, and destruction order at exit is hard to control.",
                 twists=["Why is the old `if (!instance) instance = new T;` pattern broken with threads?",
                         "How would you make code that uses a singleton testable without removing it?"]),
            card("What is the pimpl idiom and what does it cost?",
                 "The class holds only a pointer (usually `std::unique_ptr<Impl>`) to a privately defined implementation struct. Headers stop exposing private members, so builds are faster and the ABI stays stable; the cost is a heap allocation and an indirection per call.",
                 twists=["Why does `~Widget() = default;` in the header fail to compile with `unique_ptr<Impl>`?"], trap=True),
            card("How does std::function store any callable?",
                 "By type erasure: it holds a pointer to an internal abstract base whose templated derived class wraps the concrete callable and forwards calls to it. Small callables are kept in an internal buffer (small-buffer optimisation); bigger ones are heap-allocated.",
                 twists=["Why might a template parameter be faster than a `std::function` argument for a comparator?",
                         "You copy a `std::function` holding a mutable lambda. Do the copies share state?"]),
            card("Classic visitor vs std::variant + std::visit?",
                 "Classic visitor uses double dispatch over a class hierarchy, so new types need every visitor updated. `std::variant` suits a closed set of types: values stored inline, no virtual calls, and `std::visit` fails to compile if a case is missing.",
                 twists=["When would you still choose a virtual hierarchy over a variant?"]),
            card("Give an example of a Liskov substitution violation.",
                 "A `Square` derived from a `Rectangle` that has independent `setWidth` and `setHeight`: code that sets width 5 and height 10 and expects area 50 breaks when given a Square. Derived types must keep the base's promises.",
                 twists=["A `ReadOnlyFile` derives from `File` and throws in `write()`. Is that OK?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                class Registry {
                public:
                    static Registry& instance() { static Registry r; return r; }
                    int next() { return ++count_; }
                    Registry(const Registry&) = delete;
                    Registry& operator=(const Registry&) = delete;
                private:
                    Registry() { std::cout << "init "; }
                    int count_ = 0;
                };
                int main() {
                    std::cout << "start ";
                    Registry::instance().next();
                    std::cout << Registry::instance().next() << "\\n";
                }
                """, ["start init 2", "init start 2", "start init 1", "start init init 2"], 0,
                    "The local static is built on the first call to `instance()`, after `start` is printed, and only once; both calls share one counter."),
            predict("""
                #include <functional>
                #include <iostream>
                using Pricing = std::function<int(int)>;
                int checkout(int amount, const Pricing& rule) { return rule(amount); }
                int main() {
                    Pricing festive = [](int a) { return a - a / 10; };
                    Pricing flatOff = [](int a) { return a > 500 ? a - 50 : a; };
                    std::cout << checkout(1000, festive) << " " << checkout(400, flatOff) << "\\n";
                }
                """, ["900 400", "900 350", "1000 400", "100 350"], 0,
                    "The strategy is passed in: 10% off 1000 is 900, and the flat offer only applies above 500."),
            predict("""
                #include <functional>
                #include <iostream>
                #include <vector>
                class ScoreFeed {
                    std::vector<std::function<void(int)>> subs_;
                public:
                    void subscribe(std::function<void(int)> f) { subs_.push_back(std::move(f)); }
                    void publish(int runs) { for (auto& f : subs_) f(runs); }
                };
                int main() {
                    ScoreFeed feed;
                    int total = 0;
                    feed.subscribe([&total](int r) { total += r; });
                    feed.subscribe([](int r) { if (r == 6) std::cout << "SIX! "; });
                    feed.publish(4);
                    feed.publish(6);
                    std::cout << total << "\\n";
                }
                """, ["SIX! 10", "10", "SIX! 6", "SIX! SIX! 10"], 0,
                    "Both observers get every event: the first keeps the running total (10), the second reacts only to a six."),
            predict("""
                #include <iostream>
                #include <variant>
                #include <vector>
                template <class... Fs> struct overloaded : Fs... { using Fs::operator()...; };
                struct Upi { int amount; };
                struct Card { int amount; int fee; };
                int main() {
                    std::vector<std::variant<Upi, Card>> txns{Upi{100}, Card{200, 4}, Upi{50}};
                    int total = 0;
                    for (const auto& t : txns)
                        total += std::visit(overloaded{
                            [](const Upi& u) { return u.amount; },
                            [](const Card& c) { return c.amount + c.fee; }}, t);
                    std::cout << total << "\\n";
                }
                """, ["354", "350", "304", "Error: CompileError"], 0,
                    "`std::visit` calls the lambda matching each alternative: 100 + (200 + 4) + 50 = 354."),
            predict("""
                #include <functional>
                #include <iostream>
                int main() {
                    int n = 0;
                    auto counter = [n]() mutable { return ++n; };
                    std::function<int()> f = counter;
                    f();
                    f();
                    std::function<int()> g = f;
                    std::cout << f() << g() << counter() << "\\n";
                }
                """, ["331", "343", "111", "345"], 0,
                    "std::function stores its own copy of the lambda. Copying `f` copies its state (n is 2), so f and g each reach 3, while the original `counter` was never called and returns 1."),
            predict("""
                #include <iostream>
                #include <memory>
                #include <string>
                #include <vector>
                class Drawable {
                    struct Concept {
                        virtual ~Concept() = default;
                        virtual std::string draw() const = 0;
                        virtual std::unique_ptr<Concept> copy() const = 0;
                    };
                    template <class T> struct Model : Concept {
                        T obj;
                        explicit Model(T o) : obj(std::move(o)) {}
                        std::string draw() const override { return obj.draw(); }
                        std::unique_ptr<Concept> copy() const override { return std::make_unique<Model>(obj); }
                    };
                    std::unique_ptr<Concept> self_;
                public:
                    template <class T> Drawable(T obj) : self_(std::make_unique<Model<T>>(std::move(obj))) {}
                    Drawable(const Drawable& o) : self_(o.self_->copy()) {}
                    std::string draw() const { return self_->draw(); }
                };
                struct Circle { std::string draw() const { return "O"; } };
                struct Line { std::string draw() const { return "-"; } };
                int main() {
                    std::vector<Drawable> canvas{Circle{}, Line{}, Circle{}};
                    for (const auto& d : canvas) std::cout << d.draw();
                    std::cout << "\\n";
                }
                """, ["O-O", "OOO", "---", "Error: CompileError"], 0,
                    "Circle and Line share no base class, yet one vector holds both: each is wrapped in a Model<T> behind the hidden Concept interface."),
            review("An AI wrote this lazy singleton for a trading app's market-data cache. Several threads call `get()` at startup. What's wrong?", """
                class Cache {
                public:
                    static Cache* get() {
                        if (instance == nullptr)
                            instance = new Cache();
                        return instance;
                    }
                private:
                    Cache() = default;
                    static inline Cache* instance = nullptr;
                };
                """, ["Lines 4-5: two threads can both see nullptr and race to create it (a data race); use a function-local static",
                      "Line 10: `static inline` members aren't allowed", "Line 9: private constructors can't be called from a static function", "Nothing is wrong"], 0,
                     "Unsynchronised check-then-create is a data race and may build two caches. `static Cache c; return c;` is initialised exactly once, thread-safely."),
            concept("Your header has `class Widget { struct Impl; std::unique_ptr<Impl> p_; public: Widget(); };` and nothing else. A file that destroys a Widget fails to compile. Why?",
                    ["The implicit destructor is generated in that file, where Impl is incomplete, so unique_ptr can't delete it",
                     "unique_ptr can't hold a struct", "Impl must be public", "Pimpl requires shared_ptr"], 0,
                    "Declare `~Widget();` in the header and define `Widget::~Widget() = default;` in the .cpp, after Impl's definition."),
            scenario("A food-delivery backend reads `\"payment\": \"upi\"` from each restaurant's config and must create the right payment handler; new methods are added every quarter. Which design fits best?",
                     ["A factory (or registry of creator functions) returning `std::unique_ptr<PaymentMethod>`",
                      "A Meyers singleton per payment method", "Copy-paste the checkout code for each method", "A visitor over every restaurant"], 0,
                     "The type is chosen from data at run time and callers should only see the interface. A registry lets new methods plug in without editing callers."),
            fill("Fill in the blank so the factory compiles and prints `upi`.", """
                #include <iostream>
                #include <memory>
                #include <string>
                struct PaymentMethod {
                    virtual ~PaymentMethod() = default;
                    virtual std::string name() const = 0;
                };
                struct Upi : PaymentMethod { std::string name() const override { return "upi"; } };
                std::unique_ptr<PaymentMethod> makeDefault() {
                    return ____;
                }
                int main() {
                    std::cout << makeDefault()->name() << "\\n";
                }
                """, ["std::make_unique<Upi>()", "new Upi()", "Upi()"], 0,
                 "`std::make_unique<Upi>()` gives a unique_ptr<Upi>, which converts to unique_ptr<PaymentMethod>. A raw `new` doesn't convert implicitly (the constructor is explicit), and `Upi()` is an object, not a pointer.", expect="upi"),
            concept("`Square` derives publicly from `Rectangle`, overriding `setWidth` to also set the height. Which SOLID principle does this break?",
                    ["Liskov substitution: code written for Rectangle stops working when given a Square",
                     "Single responsibility", "Interface segregation", "Dependency inversion"], 0,
                    "A caller that sets width and height independently gets the wrong area from a Square, so a Square can't stand in for a Rectangle."),
            order("Put the lines in order so this strategy example prints `400`.", [
                "#include <iostream>",
                "struct Discount { virtual ~Discount() = default; virtual int apply(int amount) const = 0; };",
                "struct Festive : Discount { int apply(int amount) const override { return amount - amount / 5; } };",
                "int main() {",
                "    Festive festive;",
                "    const Discount& rule = festive;",
                "    std::cout << rule.apply(500) << \"\\n\";",
                "}",
            ], "The strategy interface comes first, then a concrete strategy; main picks one and calls it through the interface.", expect="400"),
        ],
        hook=hook(
            "Patterns are the standard plays in cricket: a field set for a spinner, a slip cordon for swing. A captain doesn't invent them each match, but sets one only when the pitch calls for it.",
            "Use a pattern when it names your problem; prefer values and functions otherwise.",
        ),
        docs="https://en.cppreference.com/w/cpp/utility/functional/function",
    ),
]

MEDIA = {
    "cpp-oop-inheritance": [
        diagram(
            "Build and tear-down order",
            "A Car with base Vehicle and member Engine: bases first, then members in declaration order, then the body. "
            "Destruction runs the same steps in reverse.",
            [
                box("b1", "1. Vehicle()", 0, 0, "base first", "object"),
                box("b2", "2. Engine eng", 1, 0, "members, declared order", "object"),
                box("b3", "3. Car() body", 2, 0, "derived last", "accent"),
                box("d1", "4. ~Car() body", 2, 1, "derived first", "accent"),
                box("d2", "5. ~Engine()", 1, 1, "members, reversed", "object"),
                box("d3", "6. ~Vehicle()", 0, 1, "base last", "object"),
            ],
            [
                arrow("b1", "b2"), arrow("b2", "b3"), arrow("b3", "d1", "object dies", True),
                arrow("d1", "d2"), arrow("d2", "d3"),
            ],
        ),
    ],
    "cpp-oop-virtual": [
        diagram(
            "How a virtual call finds its body",
            "The reference leads to the object, the object's hidden vptr leads to its class's vtable, and the slot for channel() "
            "holds Upi's function. While Payment's constructor runs, the vptr points at Payment's table instead.",
            [
                box("ref", "const Payment& p", 0, 1, "static type Payment", "name"),
                box("obj", "Upi object", 1, 1, "vptr + members", "object"),
                box("vt", "Upi vtable", 2, 1, "one per class", "accent"),
                box("s0", "slot 0: ~Upi", 3, 0, None, "plain"),
                box("s1", "slot 1: Upi::channel", 3, 1, "runs for p.channel()", "plain"),
                box("pv", "Payment vtable", 2, 2, "vptr while Payment() runs", "muted"),
            ],
            [
                arrow("ref", "obj", "refers to"), arrow("obj", "vt", "vptr"), arrow("vt", "s0"), arrow("vt", "s1"),
                arrow("obj", "pv", "during base ctor", True),
            ],
        ),
    ],
    "cpp-oop-slicing": [
        diagram(
            "What slicing keeps",
            "Copying a Circle into a Shape object runs Shape's copy constructor: only the base part is copied, "
            "and the new object has Shape's vptr, so it behaves as a plain Shape.",
            [
                box("c", "Circle c", 0, 0, "the original", "name"),
                box("cs", "Shape part", 1, 0, "vptr -> Circle table", "object"),
                box("cr", "radius = 5", 2, 0, "Circle's own data", "object"),
                box("s", "Shape s = c;", 0, 2, "a new Shape object", "name"),
                box("ss", "Shape part", 1, 2, "vptr -> Shape table", "accent"),
                box("lost", "radius", 2, 2, "not copied", "muted"),
            ],
            [
                arrow("c", "cs"), arrow("cs", "cr"), arrow("cs", "ss", "copied"),
                arrow("cr", "lost", "dropped", True), arrow("s", "ss"),
            ],
        ),
    ],
    "cpp-oop-multiple": [
        diagram(
            "The diamond with a virtual base",
            "Camera and Phone both inherit Device virtually, so a SmartPhone holds one shared Device. "
            "SmartPhone, the most-derived class, constructs it before Camera and Phone. Without virtual there would be two Devices.",
            [
                box("dev", "Device", 2, 0, "one shared subobject", "accent"),
                box("cam", "Camera", 1, 1, ": virtual Device", "plain"),
                box("ph", "Phone", 3, 1, ": virtual Device", "plain"),
                box("sp", "SmartPhone", 2, 2, "builds Device first", "name"),
            ],
            [
                arrow("sp", "cam"), arrow("sp", "ph"),
                arrow("cam", "dev", "virtual"), arrow("ph", "dev", "virtual"),
            ],
        ),
    ],
    "cpp-oop-patterns": [
        diagram(
            "Type erasure inside a Drawable",
            "The Drawable value owns a pointer to a hidden interface. A templated Model wraps each concrete type and forwards "
            "draw() to it, so Circle and Line need no common base. std::function is built the same way.",
            [
                box("d", "Drawable", 0, 1, "a value you copy", "name"),
                box("con", "Concept", 1, 1, "hidden virtual base", "accent"),
                box("mc", "Model<Circle>", 2, 0, "wraps a Circle", "object"),
                box("ml", "Model<Line>", 2, 2, "wraps a Line", "object"),
                box("c", "Circle", 3, 0, "no base class", "muted"),
                box("l", "Line", 3, 2, "no base class", "muted"),
            ],
            [
                arrow("d", "con", "owns"), arrow("con", "mc", "is one of", True), arrow("con", "ml", "is one of", True),
                arrow("mc", "c", "forwards draw()"), arrow("ml", "l", "forwards draw()"),
            ],
        ),
    ],
}
