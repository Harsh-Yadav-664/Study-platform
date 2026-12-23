from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 3,
    "id": "cpp-class",
    "title": "Classes and resource management",
    "goal": "Write classes that manage resources correctly using RAII and the rule of zero/three/five.",
}

TOPICS = [
    topic(
        "cpp-class-basics", "Classes, structs and access control", "core", 3, 4, 18,
        covers=[
            "class vs struct: only default access differs (members and base classes)",
            "Members and methods; public, private and protected",
            "The this pointer, and const member functions",
            "static data members and static member functions (inline static in C++17)",
            "friend functions and friend classes",
            "In-class (default) member initialisers",
        ],
        brief=md("""
            - `class` and `struct` are the same thing. The only difference: members and bases are **private** by default in a `class`, **public** in a `struct`.
            - Convention: `struct` for plain bundles of data, `class` when there is an invariant to protect.
            - `public` is for everyone, `private` only for the class's own members (and friends), `protected` also for derived classes.
            - `this` points to the object a method was called on. In a `const` method it points to const, so members can't change.
            - A `static` member belongs to the class, not to each object: `inline static int issued = 0;`. A static method has no `this`.
            - A `friend` function or class may touch private members. Friendship is granted, not taken or inherited.
            - Give members defaults where you declare them: `int runs = 0;`.
            - **Trap:** access control is per class, not per object: a method can read another object's private members of the same class.
        """),
        deep=md("""
            ### One concept, two keywords
            ```cpp
            struct Point { int x = 0, y = 0; };     // members public by default
            class Account {                          // members private by default
                long long balance_paise = 0;
            public:
                void deposit(long long p) { if (p > 0) balance_paise += p; }
                long long balance() const { return balance_paise; }
            };
            ```
            Inheritance follows the same rule: `struct D : B` is public inheritance, `class D : B` is private inheritance. Nothing else differs: both can have constructors, virtual functions and templates.

            ### Why private data
            A class exists to keep an **invariant**, a rule that is always true, like "a balance never goes negative". If `balance_paise` were public, any line in the program could break it. Making it private means the rule is enforced in one place, the member functions, and you can change the representation later (paise to a `Money` type) without touching callers.

            `protected` gives derived classes access too. Use it sparingly: it widens the set of code that can break your invariant to every subclass anyone ever writes.

            ### this and const methods
            A member function is called on an object; `this` is a pointer to it. `balance_paise += p` really means `this->balance_paise += p`. Returning `*this` by reference lets calls chain:

            ```cpp
            struct Cart {
                int items = 0;
                Cart& add(int n) { items += n; return *this; }
            };
            Cart c; c.add(2).add(3);      // c.items == 5
            ```

            If `add` returned `Cart` by value, the second `add` would change a temporary copy and `c.items` would be 2.

            Marking a method `const` (`long long balance() const`) makes `this` a `const Account*`. Only const methods can be called on a `const Account&`, which is how most objects are passed around, so mark every method that doesn't change state.

            ### static members
            ```cpp
            struct Ticket {
                inline static int issued = 0;     // one counter shared by all tickets (C++17)
                int no;
                Ticket() : no(++issued) {}
                static int count() { return issued; }   // no this; call as Ticket::count()
            };
            ```
            Before C++17 a non-const static data member had to be defined once in a `.cpp` file (`int Ticket::issued = 0;`), or you got an "undefined reference" at link time. `inline static` removes that. A static member function can't read `no`, because there is no object.

            ### friends
            ```cpp
            class Box {
                int secret = 42;
                friend int peek(const Box& b);   // a free function, granted access
                friend class Auditor;            // every member of Auditor gets access
            };
            int peek(const Box& b) { return b.secret; }
            ```
            The classic use is `operator<<` for printing, which must be a free function but needs private data. Friendship is not mutual (Box can't see Auditor's privates), not transitive and not inherited.

            ### Gotchas
            - Access is checked per class: `bool same(const Account& o) const { return balance_paise == o.balance_paise; }` is fine.
            - Access control is a compile-time check, not security. It doesn't hide bytes in memory.
            - An empty class still has `sizeof` at least 1, so two objects get different addresses.

            Use it when: data has a rule to protect (make it a `class` with private members), or is just a labelled bundle (make it a `struct` with public members).
        """),
        interview=[
            card("What is the difference between a class and a struct in C++?",
                 "Only default access: members and base classes are private by default in a `class` and public in a `struct`. Both support constructors, inheritance, virtual functions and templates.",
                 twists=["`class D : B {}` and `struct D : B {}`: what kind of inheritance does each give?",
                         "Can a struct have private members and virtual functions?"], trap=True),
            card("Why make data members private?",
                 "To protect the class's invariant and keep the representation changeable. Every change goes through member functions that check the rule, so a bug can't come from anywhere in the program.",
                 twists=["A teammate says getters and setters for every field are 'encapsulation'. Are they?"]),
            card("What is `this`, and what type does it have in a const member function?",
                 "A pointer to the object the method was called on. In a non-const method of `T` it is `T*`; in a const method it is `const T*`, so members can't be modified (except `mutable` ones).",
                 twists=["Why can't you call a non-const method on a `const T&`?"]),
            card("What does `static` mean on a member?",
                 "A static data member is one variable shared by the whole class, not one per object. A static member function has no `this` and can only use static members directly; you call it as `T::f()`.",
                 twists=["Why did pre-C++17 code get 'undefined reference to Ticket::issued'?",
                         "Can a static member function be virtual or const?"]),
            card("What are friend functions, and does friendship break encapsulation?",
                 "A friend is a function or class the class itself chooses to give private access. It is part of the class's interface, declared inside it, so it extends encapsulation rather than breaking it. Friendship isn't inherited, mutual or transitive.",
                 twists=["If A is a friend of B and B is a friend of C, can A read C's private members?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                class Wallet { int balance = 100; };
                int main() {
                    Wallet w;
                    std::cout << w.balance << "\\n";
                }
                """, ["Error: CompileError", "100", "0", "Error: RuntimeError"], 0,
                    "Members of a `class` are private by default, so `main` can't read `balance`. With `struct` it would print 100."),
            predict("""
                #include <iostream>
                struct Ticket {
                    inline static int issued = 0;
                    int no;
                    Ticket() : no(++issued) {}
                };
                int main() {
                    Ticket a, b, c;
                    std::cout << a.no << " " << c.no << " " << Ticket::issued << "\\n";
                }
                """, ["1 3 3", "1 1 1", "3 3 3", "0 2 3"], 0,
                    "`issued` is shared by all tickets. Each constructor bumps it, so the tickets get 1, 2, 3 and the counter ends at 3."),
            predict("""
                #include <iostream>
                struct Cart {
                    int items = 0;
                    Cart add(int n) { items += n; return *this; }
                };
                int main() {
                    Cart c;
                    c.add(2).add(3);
                    std::cout << c.items << "\\n";
                }
                """, ["2", "5", "3", "0"], 0,
                    "`add` returns a copy, so the second `add(3)` changes a temporary. Return `Cart&` to chain on the same object."),
            predict("""
                #include <iostream>
                class Box {
                    int secret = 42;
                    friend int peek(const Box& b);
                };
                int peek(const Box& b) { return b.secret; }
                int main() {
                    Box b;
                    std::cout << peek(b) << "\\n";
                }
                """, ["42", "Error: CompileError", "0", "Error: RuntimeError"], 0,
                    "The class named `peek` as a friend, so it may read the private member."),
            concept("Which is the only language difference between `class` and `struct`?",
                    ["Default access of members and bases", "Only classes can have constructors", "Only structs can be aggregates",
                     "Structs can't have virtual functions"], 0,
                    "Everything else is identical. A struct with a constructor or virtual function is perfectly legal."),
            concept("Inside `int balance() const`, what is the type of `this` in `class Account`?",
                    ["const Account*", "Account*", "Account&", "const Account&"], 0,
                    "A const member function sees the object through a pointer to const, so it can't modify members."),
            concept("Which is true about friendship?",
                    ["A class grants it; it is not inherited or transitive", "A derived class inherits its base's friends",
                     "If A is B's friend, B is automatically A's friend", "Any function can declare itself a friend of any class"], 0,
                    "Only the class can name its friends, and the grant stays exactly as written."),
            review("An AI wrote this account class for a payments app. The rule is 'balance never goes negative'. What's wrong?", """
                struct Account {
                    long long balance = 0;
                    bool withdraw(long long amt) {
                        if (amt > balance) return false;
                        balance -= amt;
                        return true;
                    }
                };
                """, ["Line 2: `balance` is public, so any code can set it negative and skip the check",
                      "Line 4: should throw instead of returning false", "Line 1: structs can't have member functions",
                      "Nothing is wrong"], 0,
                     "The check in `withdraw` only helps if it's the only way in. Make it a class with a private balance."),
            scenario("You write `operator<<` to print a `Student` whose name and marks are private. The compiler says the members are inaccessible. What's the usual fix?",
                     ["Declare the operator as a `friend` inside the class", "Make the operator a static member function",
                      "Make all members public", "Cast the object to `void*` first"], 0,
                     "`operator<<` must be a free function (the stream is on the left), so the class grants it friendship."),
            fill("Fill in the blank so each `Order` gets the next number and this prints `3`.", """
                #include <iostream>
                struct Order {
                    ____ int made = 0;
                    Order() { ++made; }
                };
                int main() {
                    Order a, b, c;
                    std::cout << Order::made << "\\n";
                }
                """, ["inline static", "static", "const", "mutable"], 0,
                 "A non-const static member needs `inline` to be initialised in the class. Plain `static` with an initialiser doesn't compile, `const` can't be incremented, and `mutable` isn't static.",
                 expect="3"),
            order("Put the lines in order so it prints `7`.", [
                "#include <iostream>",
                "struct Point {",
                "    int x = 0, y = 0;",
                "};",
                "int main() {",
                "    Point p{3, 4};",
                "    std::cout << p.x + p.y << \"\\n\";",
                "}",
            ], "The struct is declared before `main` uses it; the object is made before it is printed.", expect="7"),
        ],
        hook=hook(
            "A class is a bank locker. The bank (the class) decides who holds a key: its own staff (member functions) and anyone named on the form (friends). A struct is a notice board: everything is on display.",
            "Private data plus member functions means the rule is checked in one place.",
        ),
    ),
    topic(
        "cpp-class-ctors", "Constructors and initialisation", "core", 3, 5, 22,
        covers=[
            "Default, parameterised and delegating constructors",
            "Member initialiser lists and their order (declaration order!)",
            "explicit constructors and implicit conversions",
            "Default member initialisers vs constructor initialisation",
            "Aggregate and designated initialisation (C++20)",
            "= default and = delete",
            "The most vexing parse: `T t();` declares a function",
        ],
        brief=md("""
            - A constructor has the class's name and no return type. Declaring any constructor stops the compiler from generating the default one.
            - Initialise members in the **member initialiser list**: `Train(int c) : coaches(c) {}`. `const` and reference members can only be set there.
            - Members are initialised in **declaration order**, not in the order you list them.
            - A **delegating constructor** calls another: `Train() : Train(12) {}`.
            - A one-argument constructor is also an implicit conversion. Mark it **explicit** unless you want that.
            - Default member initialisers (`int seats = 1;`) apply unless a constructor's list sets the member.
            - Aggregates can use designated initialisers (C++20): `Booking b{.from = "NDLS", .seats = 2};`, in declaration order.
            - `= default` asks for the compiler's version; `= delete` forbids a call.
            - **Trap:** `Timer t();` declares a function, not an object. Write `Timer t;` or `Timer t{};`.
        """),
        deep=md("""
            ### Kinds of constructor
            ```cpp
            class Train {
                std::string name_;
                int coaches_;
            public:
                Train(std::string name, int coaches)          // parameterised
                    : name_(std::move(name)), coaches_(coaches) {}
                Train() : Train("Local", 12) {}               // delegating
            };
            ```
            Once you declare `Train(std::string, int)`, the compiler no longer writes `Train()` for you; add it yourself or write `Train() = default;`. A delegating constructor runs the target constructor fully first, then its own body. It can't also initialise members in the same list.

            ### The initialiser list, and its order
            Code in the body *assigns*; the list *initialises*. For a `std::string` member, assigning in the body means default-constructing it and then assigning, two steps instead of one. For `const` members, references and members without a default constructor, the list is the only option.

            The trap: members are initialised in the order they are **declared** in the class, whatever order the list shows.

            ```cpp
            struct Range {
                int hi;          // declared first, so initialised first
                int lo;
                Range(int x) : lo(x), hi(lo + 10) {}   // hi reads lo before lo is set: undefined
            };
            ```
            `-Wall` warns about this (`-Wreorder`). Write lists in declaration order and never make one member depend on a later one.

            ### explicit
            A constructor callable with one argument is a **converting constructor**:

            ```cpp
            struct Rupees { Rupees(int r) : paise(r * 100) {} long long paise; };
            void pay(Rupees amount);
            pay(50);            // compiles: 50 silently becomes Rupees(50)
            ```
            That is sometimes what you want (`std::string s = "hi";`), but often a bug: did the caller mean 50 rupees or 50 paise? `explicit Rupees(int r)` forces `pay(Rupees{50})`. Rule of thumb: make single-argument constructors explicit unless the conversion is lossless and obvious.

            ### Default member initialisers
            ```cpp
            struct Booking {
                std::string from, to;
                int seats = 1;
                bool tatkal = false;
            };
            ```
            Every constructor uses these unless its list sets the member. This keeps defaults in one place instead of repeated in five constructors, and it prevents uninitialised `int`s.

            ### Aggregates and designated initialisers
            A class with no user-declared constructors, no private or protected non-static data and no virtual functions is an **aggregate**: braces fill members in order. C++20 adds names:

            ```cpp
            Booking b{.from = "NDLS", .to = "BCT"};   // seats = 1, tatkal = false
            ```
            Designators must follow declaration order and can't be mixed with plain values. Skipped members get their default initialiser, or are value-initialised (zero) if they have none.

            ### = default and = delete
            ```cpp
            struct Id {
                Id() = default;
                Id(long long v) : v(v) {}
                Id(double) = delete;     // Id(3.5) is a compile error, not a silent truncation
                long long v = 0;
            };
            ```
            `= delete` works on any function, not just special members, so it is a neat way to forbid a dangerous overload.

            ### The most vexing parse
            `Timer t();` is read as a declaration of a function `t` returning `Timer`. Then `t.start()` fails with a confusing error. Use `Timer t;` or `Timer t{};`.

            Use it when: every class with state. Put defaults in the member declarations, use the list for the rest, and make one-argument constructors `explicit`.
        """),
        interview=[
            card("In what order are members initialised?",
                 "In the order they are declared in the class, regardless of the order in the member initialiser list. Base classes are initialised before members.",
                 twists=["`Range(int x) : lo(x), hi(lo + 10) {}` with `hi` declared first. What is `hi`?",
                         "Which warning flag catches a list written out of order?"], trap=True),
            card("Why use a member initialiser list instead of assigning in the constructor body?",
                 "The list initialises directly; the body can only assign after default construction. `const` members, references and members with no default constructor must be initialised in the list, and it avoids a wasted default construction.",
                 twists=["Your class has `const std::string id;`. Why does `Student(std::string s) { id = s; }` fail?"]),
            card("What does `explicit` do on a constructor?",
                 "It stops the constructor from being used for implicit conversions and copy-initialisation, so `Rupees r = 50;` and `pay(50)` no longer compile; you must write `Rupees{50}`.",
                 twists=["Why is `std::string`'s constructor from `const char*` not explicit, while `std::vector`'s size constructor is?"]),
            card("When does the compiler not generate a default constructor?",
                 "When you declare any other constructor, or when a member or base can't be default-constructed (a reference, a `const` member without initialiser, or a type with no default constructor). `= default` brings it back where possible.",
                 twists=["You add `Point(int x, int y)` and now `std::vector<Point> v(10);` fails. Why?"]),
            card("What is the most vexing parse?",
                 "A statement that could be an object definition or a function declaration is taken as a function declaration. `Widget w();` declares a function returning `Widget`. Brace initialisation `Widget w{};` avoids it.",
                 twists=["Is `std::vector<int> v(std::istream_iterator<int>(in), {});` safe from it?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Log { Log(const char* s) { std::cout << s; } };
                struct Pair {
                    Log b;
                    Log a;
                    Pair() : a("a"), b("b") {}
                };
                int main() {
                    Pair p;
                    std::cout << "\\n";
                }
                """, ["ba", "ab", "a", "Error: CompileError"], 0,
                    "Members are built in declaration order (`b` then `a`), whatever order the list shows."),
            predict("""
                #include <iostream>
                #include <string>
                struct Train {
                    std::string name;
                    int coaches;
                    Train(std::string n, int c) : name(n), coaches(c) { std::cout << "full "; }
                    Train() : Train("Local", 12) { std::cout << "default "; }
                };
                int main() {
                    Train t;
                    std::cout << t.name << " " << t.coaches << "\\n";
                }
                """, ["full default Local 12", "default full Local 12", "default Local 12", "full Local 12"], 0,
                    "The target constructor runs completely first, then the delegating constructor's body."),
            predict("""
                #include <iostream>
                struct Rupees {
                    explicit Rupees(int r) : paise(r * 100) {}
                    long long paise;
                };
                void pay(Rupees r) { std::cout << r.paise << "\\n"; }
                int main() {
                    pay(50);
                }
                """, ["Error: CompileError", "5000", "50", "0"], 0,
                    "`explicit` forbids the silent conversion from int. `pay(Rupees{50})` would print 5000."),
            predict("""
                #include <iostream>
                #include <string>
                struct Booking {
                    std::string from, to;
                    int seats = 1;
                    bool tatkal = false;
                };
                int main() {
                    Booking b{.from = "NDLS", .to = "BCT"};
                    std::cout << b.to << " " << b.seats << " " << b.tatkal << "\\n";
                }
                """, ["BCT 1 0", "BCT 0 0", "NDLS 1 0", "Error: CompileError"], 0,
                    "Skipped members use their default member initialisers. `bool` prints as 0 without `std::boolalpha`."),
            predict("""
                #include <iostream>
                struct Id {
                    Id(long long v) : v(v) {}
                    Id(double) = delete;
                    long long v;
                };
                int main() {
                    Id a(3.5);
                    std::cout << a.v << "\\n";
                }
                """, ["Error: CompileError", "3", "4", "3.5"], 0,
                    "Overload resolution picks the exact match `Id(double)`, which is deleted, so the call is an error instead of a silent truncation."),
            review("An AI wrote this to store a price band. What's wrong?", """
                struct Band {
                    int hi;
                    int lo;
                    Band(int base) : lo(base), hi(lo + 500) {}
                };
                """, ["Line 4: `hi` is initialised first (declaration order), so it reads an uninitialised `lo`",
                      "Line 4: initialiser lists can't use arithmetic", "Line 2: `int` members need `= 0`",
                      "Nothing is wrong"], 0,
                     "The list order is ignored. Compute from `base` (`hi(base + 500)`) or declare `lo` first."),
            concept("You add `Point(int x, int y)` to a struct. What happens to `Point p;`?",
                    ["It stops compiling: no default constructor is generated any more", "It still works; the default constructor is always generated",
                     "It calls `Point(0, 0)`", "It compiles but leaves x and y uninitialised"], 0,
                    "Declaring any constructor suppresses the implicit default one. Add `Point() = default;` to keep it."),
            concept("What does `Timer t();` declare?", ["A function named t that returns a Timer", "A default-constructed Timer",
                                                       "A value-initialised Timer", "A pointer to a Timer"], 0,
                    "The most vexing parse: anything that can be a function declaration is one. Use `Timer t;` or `Timer t{};`."),
            scenario("Your `Student` class has `const std::string roll_no;` and the constructor does `roll_no = r;` in its body. The build fails. What's the fix?",
                     ["Initialise it in the member initialiser list: `Student(std::string r) : roll_no(std::move(r)) {}`",
                      "Remove `const` from every member in the project", "Use `std::move` in the body", "Make the constructor `explicit`"], 0,
                     "A const member must be initialised, not assigned, and the list is where initialisation happens."),
            fill("Fill in the blank so `Point p;` uses the member defaults and prints `3`.", """
                #include <iostream>
                struct Point {
                    int x = 1, y = 2;
                    Point() ____;
                    Point(int a, int b) : x(a), y(b) {}
                };
                int main() {
                    Point p;
                    std::cout << p.x + p.y << "\\n";
                }
                """, ["= default", "= delete", "{ x = 0; }", ": x(5) {}"], 0,
                 "`= default` keeps the default member initialisers. The others delete the constructor or override a member.", expect="3"),
            order("Put the lines in order so it prints `NDLS 2`. Designated initialisers must follow declaration order.", [
                "struct Booking {",
                "    std::string from;",
                "    int seats = 1;",
                "};",
                "Booking b{.from = \"NDLS\", .seats = 2};",
                "std::cout << b.from << \" \" << b.seats << \"\\n\";",
            ], "The designators name `from` before `seats`, so the members must be declared in that order; swapping them is a compile error.", expect="NDLS 2"),
        ],
        hook=hook(
            "Building a house: the initialiser list is pouring concrete for each wall as it goes up, in the order the plan lists the walls. The constructor body is the decorator who comes in afterwards; by then, a wall you forgot is already standing.",
            "Members are built in declaration order, before the constructor body runs.",
        ),
    ),
    topic(
        "cpp-class-raii", "RAII: resources tied to lifetimes", "core", 3, 5, 22,
        covers=[
            "Acquire in the constructor, release in the destructor",
            "Files, locks, sockets and memory as resources",
            "Exception safety comes free with RAII (stack unwinding)",
            "std::lock_guard and std::unique_ptr as RAII examples",
            "Scope guards for one-off cleanup",
            "Why RAII beats try/finally",
            "A constructor that throws: members built so far are destroyed, the destructor doesn't run",
        ],
        brief=md("""
            - **RAII** (Resource Acquisition Is Initialisation): an object acquires a resource in its constructor and releases it in its destructor.
            - A resource is anything you must give back: heap memory, a file, a mutex lock, a socket, a database connection.
            - Destructors of local objects run whenever the scope ends: normal exit, `return`, `break` or an exception. So cleanup can't be skipped.
            - The standard library is full of RAII: `std::unique_ptr` frees memory, `std::lock_guard` unlocks, `std::ifstream` closes, `std::vector` frees its buffer.
            - For one-off cleanup, a **scope guard** runs a lambda in its destructor.
            - C++ has no `finally`, and doesn't need it: cleanup is written once in the type, not at every call site.
            - **Trap:** if a constructor throws, the destructor of that object does not run; only members already built are destroyed. Wrap each resource in its own RAII member.
        """),
        deep=md("""
            ### The idea
            Every resource gets an owner object whose lifetime matches the resource's. The constructor acquires, the destructor releases:

            ```cpp
            class File {
                std::FILE* f_;
            public:
                explicit File(const char* path) : f_(std::fopen(path, "r")) {
                    if (!f_) throw std::runtime_error("cannot open");
                }
                ~File() { std::fclose(f_); }
                File(const File&) = delete;              // one owner only
                File& operator=(const File&) = delete;
                std::FILE* get() const { return f_; }
            };
            ```
            Now `File f("marks.csv");` cannot leak: when `f` goes out of scope, the file closes, on every path out of the function.

            ### Why it gives exception safety for free
            When an exception is thrown, C++ **unwinds the stack**: it destroys every fully built local object between the `throw` and the matching `catch`, in reverse order of construction.

            ```cpp
            void transfer() {
                std::lock_guard<std::mutex> lock(ledger_mutex);   // locked
                auto buf = std::make_unique<char[]>(4096);         // allocated
                debit();        // throws
                credit();
            }   // on the throw: buf freed, then mutex unlocked
            ```
            Compare the manual version: `ledger_mutex.lock(); char* buf = new char[4096]; debit(); ... delete[] buf; ledger_mutex.unlock();`. One exception from `debit()` leaks the buffer and leaves the mutex locked forever, and every other thread that needs it hangs.

            ### try/finally vs RAII
            Java and Python put cleanup at the **use** site (`finally`, `with`). Every caller must remember it. RAII puts cleanup in the **type**, so it's written once and every user gets it automatically. Several resources compose too: they are released in reverse order with no nesting.

            ### Standard RAII types
            - `std::unique_ptr<T>` / `std::shared_ptr<T>`: heap memory (and, with a custom deleter, anything).
            - `std::lock_guard`, `std::scoped_lock` (several mutexes at once), `std::unique_lock` (can unlock early, works with condition variables).
            - `std::ifstream`, `std::ofstream`: files.
            - `std::vector`, `std::string`, every container: their buffers.
            - `std::jthread` (C++20): joins its thread in the destructor.

            A custom deleter wraps a C API handle:

            ```cpp
            auto closer = [](std::FILE* f) { if (f) std::fclose(f); };
            std::unique_ptr<std::FILE, decltype(closer)> fp(std::fopen("log.txt", "w"), closer);
            ```

            ### Scope guards
            For a one-off action, like rolling back a half-done change, a tiny template does it:

            ```cpp
            template <class F> struct ScopeExit { F f; ~ScopeExit() { f(); } };

            void apply_upi_batch() {
                begin_txn();
                ScopeExit rollback{[] { rollback_txn(); }};
                // ... work that may throw ...
            }
            ```
            Real code adds a "dismiss" flag so the guard does nothing after a successful commit.

            ### A throwing constructor
            If a constructor throws, the object never existed, so **its destructor does not run**. Members and bases that were already fully constructed *are* destroyed. That is why a class holding two raw pointers leaks if the second `new` throws, while a class holding two `unique_ptr`s doesn't: each member cleans itself.

            ### Rules of thumb
            - One resource per RAII object. A class with two raw resources is hard to make exception-safe.
            - Name your guards. `std::lock_guard<std::mutex>{m};` is a temporary destroyed at the semicolon, so nothing stays locked. Write `std::lock_guard lock(m);`.
            - Destructors must not throw (next topics).

            Use it when: anything must be released. If you write `delete`, `close`, `unlock` or `free` by hand outside a destructor, stop and wrap it.
        """),
        interview=[
            card("What is RAII?",
                 "Resource Acquisition Is Initialisation: tie each resource to an object's lifetime. The constructor acquires it and the destructor releases it, so it is released on every path out of the scope, including exceptions.",
                 twists=["Name three standard library types that are RAII wrappers.",
                         "Why is RAII sometimes called 'Scope-Bound Resource Management'?"]),
            card("Why doesn't C++ have `finally`?",
                 "Destructors do that job. Cleanup lives in the resource's type and runs automatically during normal exit and stack unwinding, so callers can't forget it and multiple resources need no nesting.",
                 twists=["Your function locks a mutex, allocates, then calls code that may throw. Show the leak and the fix."]),
            card("If a constructor throws, does the destructor run?",
                 "No: the object was never fully constructed. Members and base classes that were already constructed are destroyed in reverse order. So hold each resource in its own RAII member.",
                 twists=["A class does `a_ = new A; b_ = new B;` in its constructor and `new B` throws. What leaks?"], trap=True),
            card("What's wrong with `std::lock_guard<std::mutex>{m};`?",
                 "The guard has no name, so it is a temporary destroyed at the end of the statement: the mutex is locked and unlocked at once and the code after it runs unprotected. Name it: `std::lock_guard lock(m);`.",
                 twists=["And `std::lock_guard<std::mutex>(m);` with parentheses? (It declares a new variable named `m`.)",
                         "Why does `std::unique_lock` exist next to `std::lock_guard`?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <stdexcept>
                struct Guard {
                    const char* n;
                    Guard(const char* s) : n(s) { std::cout << "open " << n << "\\n"; }
                    ~Guard() { std::cout << "close " << n << "\\n"; }
                };
                int main() {
                    try {
                        Guard a("db");
                        Guard b("file");
                        throw std::runtime_error("disk full");
                    } catch (const std::exception&) {
                        std::cout << "caught\\n";
                    }
                }
                """, ["open db\nopen file\nclose file\nclose db\ncaught", "open db\nopen file\ncaught\nclose file\nclose db",
                      "open db\nopen file\nclose db\nclose file\ncaught", "open db\nopen file\ncaught"], 0,
                    "Unwinding destroys locals in reverse order before the handler runs."),
            predict("""
                #include <iostream>
                struct Part {
                    const char* n;
                    Part(const char* s) : n(s) {}
                    ~Part() { std::cout << "~" << n << " "; }
                };
                struct Car {
                    Part engine{"engine"};
                    Part wheels{"wheels"};
                    Car() { throw 1; }
                    ~Car() { std::cout << "~Car "; }
                };
                int main() {
                    try { Car c; } catch (int) { std::cout << "caught\\n"; }
                }
                """, ["~wheels ~engine caught", "~Car ~wheels ~engine caught", "~engine ~wheels caught", "caught"], 0,
                    "Car's destructor never runs because Car was never fully built, but its finished members are destroyed in reverse order."),
            predict("""
                auto closer = [](int* p) { std::cout << "freed " << *p << "\\n"; delete p; };
                {
                    std::unique_ptr<int, decltype(closer)> p(new int(7), closer);
                    std::cout << "using\\n";
                }
                std::cout << "after\\n";
                """, ["using\nfreed 7\nafter", "using\nafter\nfreed 7", "freed 7\nusing\nafter", "using\nafter"], 0,
                    "The custom deleter runs when `p` leaves its block, before `after`."),
            predict("""
                #include <iostream>
                template <class F> struct ScopeExit { F f; ~ScopeExit() { f(); } };
                int main() {
                    {
                        ScopeExit undo{[] { std::cout << "rollback\\n"; }};
                        std::cout << "work\\n";
                    }
                    std::cout << "done\\n";
                }
                """, ["work\nrollback\ndone", "rollback\nwork\ndone", "work\ndone\nrollback", "work\ndone"], 0,
                    "The guard's lambda runs in its destructor at the closing brace."),
            review("An AI wrote this to process a batch of payments. What's the real problem?", """
                void process(const std::vector<Payment>& batch) {
                    ledger_mutex.lock();
                    for (const auto& p : batch)
                        apply(p);          // may throw on a bad UPI id
                    ledger_mutex.unlock();
                }
                """, ["Line 4: if `apply` throws, the mutex is never unlocked and other threads deadlock",
                      "Line 3: the loop should use an index", "Line 2: `lock()` must be called on a pointer",
                      "Nothing is wrong"], 0,
                     "Use `std::lock_guard lock(ledger_mutex);` so unwinding unlocks it."),
            review("An AI wrote this report generator. What's wrong?", """
                std::string first_line(const char* path) {
                    std::FILE* f = std::fopen(path, "r");
                    if (!f) return "";
                    char buf[256];
                    if (!std::fgets(buf, sizeof buf, f)) return "";
                    std::fclose(f);
                    return buf;
                }
                """, ["Line 5: the early return leaks the open file; wrap it in an RAII owner",
                      "Line 3: should throw instead of returning", "Line 4: the buffer must be on the heap",
                      "Nothing is wrong"], 0,
                     "Every early exit must close the file by hand. An `std::ifstream` or a `unique_ptr` with `fclose` closes it on every path."),
            concept("Which of these is NOT an RAII type?", ["A raw pointer from `new`", "std::lock_guard", "std::ifstream", "std::vector"], 0,
                    "A raw pointer releases nothing when it goes out of scope; you must `delete` it yourself."),
            concept("Why is RAII considered better than try/finally?",
                    ["Cleanup is written once in the type, so no caller can forget it", "It runs faster than any finally block",
                     "It prevents exceptions from being thrown", "It needs no destructor"], 0,
                    "finally must be repeated at every use site; a destructor is written once and runs automatically."),
            scenario("A trading gateway opens a socket in a class constructor and closes it in a method `shutdown()` that callers sometimes forget. Connections pile up. What's the fix?",
                     ["Close the socket in the destructor and make the class non-copyable", "Call `shutdown()` from a timer",
                      "Make the socket a global", "Catch every exception in main"], 0,
                     "Tie the socket to the object's lifetime; deleting copy stops two objects closing the same socket."),
            fill("Fill in the blank so the mutex is held for the block and the program prints `42`.", """
                std::mutex m;
                int shared = 41;
                {
                    std::____<std::mutex> lock(m);
                    ++shared;
                }
                std::cout << shared << "\\n";
                """, ["lock_guard", "vector", "optional", "atomic"], 0,
                 "`std::lock_guard` locks in its constructor and unlocks in its destructor. The others can't be built from a mutex.", expect="42"),
            order("Put the lines in order so it prints `42` and then `freed`.", [
                "{",
                "    auto p = std::make_unique<int>(41);",
                "    ++*p;",
                "    std::cout << *p << \"\\n\";",
                "}",
                "std::cout << \"freed\\n\";",
            ], "The pointer lives in the block; when the block ends, its memory is released before `freed` prints.", expect="42\nfreed"),
        ],
        hook=hook(
            "RAII is a hotel key card that powers the room. Walk out for any reason, calmly or in a fire drill, and the lights and AC switch off by themselves. Nobody has to remember.",
            "Acquire in the constructor, release in the destructor, and every exit path is covered.",
        ),
    ),
    topic(
        "cpp-class-rule-of-five", "Copy, move and the rule of zero/three/five", "interview", 3, 6, 30,
        covers=[
            "The six special member functions and when the compiler generates them",
            "Copy constructor vs copy assignment; deep vs shallow copy",
            "The rule of three, the rule of five and the rule of zero",
            "Copy-and-swap idiom",
            "Self-assignment safety",
            "Deleting copy to make a type move-only",
            "A user-declared destructor or copy operation suppresses the implicit moves",
            "Guaranteed copy elision (C++17) for returned prvalues",
        ],
        brief=md("""
            - Six **special members**: default constructor, destructor, copy constructor, copy assignment, move constructor, move assignment.
            - `T b = a;` calls the **copy constructor** (b is new); `b = a;` calls **copy assignment** (b already exists).
            - The generated copy is member-wise. For a raw owning pointer that is a **shallow copy**: two objects free the same memory.
            - **Rule of three:** if you write a destructor, copy constructor or copy assignment, you need all three. **Rule of five:** add the two moves.
            - **Rule of zero:** hold resources in members that manage themselves (`std::vector`, `std::string`, `std::unique_ptr`) and write none of them.
            - Declaring a destructor or a copy operation stops the compiler generating moves; "moves" silently become copies.
            - Make a type move-only with `T(const T&) = delete;` and defaulted moves.
            - **Trap:** an assignment operator that frees its own buffer first breaks on `a = a`. Copy-and-swap is safe.
        """),
        deep=md("""
            ### The six and the generation rules
            - Declare nothing: you get all six (when the members allow them).
            - Declare any constructor: no default constructor.
            - Declare a destructor: copies are still generated (deprecated), but **no moves**.
            - Declare a copy constructor or copy assignment: **no moves**; the other copy is still generated (deprecated).
            - Declare a move constructor or move assignment: both copies are **deleted**, and the other move isn't generated.

            "No moves" doesn't mean moving fails: overload resolution falls back to the copy constructor, so `std::move(x)` quietly copies. That is a performance bug hiding in every class that adds an empty `~T() {}`.

            ### Shallow vs deep
            ```cpp
            class Buffer {
                int* data_;
                std::size_t n_;
            public:
                explicit Buffer(std::size_t n) : data_(new int[n]{}), n_(n) {}
                ~Buffer() { delete[] data_; }
            };
            Buffer a(10);
            Buffer b = a;   // generated copy: b.data_ == a.data_
            ```
            At the end of scope both destructors call `delete[]` on one pointer: a double free, undefined behaviour. The class broke the **rule of three**: it manages a resource in the destructor but left copying to the compiler. A deep copy allocates its own buffer:

            ```cpp
            Buffer(const Buffer& o) : data_(new int[o.n_]), n_(o.n_) {
                std::copy(o.data_, o.data_ + n_, data_);
            }
            ```

            ### Assignment, self-assignment and copy-and-swap
            The naive assignment frees first:

            ```cpp
            Buffer& operator=(const Buffer& o) {
                delete[] data_;                 // if &o == this, o.data_ is gone too
                data_ = new int[o.n_];          // and if this throws, data_ dangles
                std::copy(o.data_, o.data_ + o.n_, data_);
                n_ = o.n_;
                return *this;
            }
            ```
            Copy-and-swap fixes both problems in three lines:

            ```cpp
            friend void swap(Buffer& a, Buffer& b) noexcept {
                std::swap(a.data_, b.data_);
                std::swap(a.n_, b.n_);
            }
            Buffer& operator=(Buffer other) noexcept {   // by value: copy (or move) made here
                swap(*this, other);
                return *this;
            }                                             // other's destructor frees our old buffer
            ```
            If the copy throws, it throws before `*this` is touched (the **strong guarantee**). Self-assignment just copies and swaps. Taking the parameter by value means the same operator serves as both copy and move assignment. The cost: it always allocates, even when the existing buffer is big enough, so performance-critical containers write a hand-tuned version.

            ### Moves and the rule of five
            ```cpp
            Buffer(Buffer&& o) noexcept : data_(std::exchange(o.data_, nullptr)), n_(std::exchange(o.n_, 0)) {}
            ```
            A move steals the pointer and leaves the source empty but valid (its destructor must still work). Mark moves `noexcept`, or `std::vector` will copy instead of move when it grows.

            ### The rule of zero
            The best class writes none of the five:

            ```cpp
            class Buffer {
                std::vector<int> data_;      // copies deeply, moves cheaply, frees itself
            public:
                explicit Buffer(std::size_t n) : data_(n) {}
            };
            ```
            Write the special members only in a class whose single job is owning one resource. Everything else composes such classes.

            ### Move-only types
            Some things must have one owner: a socket, a file, a `unique_ptr`.

            ```cpp
            class Socket {
                int fd_ = -1;
            public:
                Socket(const Socket&) = delete;
                Socket& operator=(const Socket&) = delete;
                Socket(Socket&& o) noexcept : fd_(std::exchange(o.fd_, -1)) {}
                Socket& operator=(Socket&& o) noexcept { std::swap(fd_, o.fd_); return *this; }
                ~Socket() { if (fd_ != -1) ::close(fd_); }
            };
            ```

            ### Elision
            Since C++17, `T x = make();` where `make` returns `T(...)` builds the object directly in `x`: no copy or move runs, and none needs to exist. Returning a named local (`T t; return t;`) is usually elided too (NRVO), but that is optional; if not elided, it is moved.

            Use it when: by default, the rule of zero. Write the five only for a small owner class, and then write all of them (or delete copy).
        """),
        interview=[
            card("What are the rule of three, five and zero?",
                 "Three: a class that needs a custom destructor, copy constructor or copy assignment needs all three. Five: add move constructor and move assignment for efficiency. Zero: design classes so members manage resources and you write none of them.",
                 twists=["Your class only has `std::string` and `std::vector` members. Which of the five should you write?",
                         "Which rule does a class with a raw owning pointer and only a destructor break, and what bug follows?"]),
            card("When does the compiler not generate a move constructor?",
                 "When the class has a user-declared copy constructor, copy assignment, move assignment or destructor. Then `std::move(x)` falls back to copying.",
                 twists=["Adding `~Widget() {}` for logging made your code slower. Why?",
                         "Does `~Widget() = default;` also suppress the moves?"], trap=True),
            card("What is the difference between the copy constructor and copy assignment?",
                 "The copy constructor creates a new object from an existing one (`T b = a;`, pass by value). Copy assignment overwrites an existing object (`b = a;`) and must release what it held.",
                 twists=["Which one runs for `T c = a;`? And for `T c; c = a;`?"], trap=True),
            card("Explain copy-and-swap.",
                 "Assignment takes its parameter by value (making the copy, or a move), swaps the members with it, and lets the parameter's destructor free the old state. It handles self-assignment and gives the strong exception guarantee.",
                 twists=["What's the performance cost of copy-and-swap compared to reusing an existing buffer?"]),
            card("Why should move operations be `noexcept`?",
                 "Containers like `std::vector` use `std::move_if_noexcept` when they reallocate; if the move might throw and a copy exists, they copy to keep the strong guarantee. A throwing move makes growth slow.",
                 twists=["What happens to elements during `push_back` when the move constructor isn't noexcept?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct T {
                    T() {}
                    T(const T&) { std::cout << "copy-ctor "; }
                    T& operator=(const T&) { std::cout << "copy-assign "; return *this; }
                };
                int main() {
                    T a;
                    T b = a;
                    T c;
                    c = a;
                    std::cout << "\\n";
                }
                """, ["copy-ctor copy-assign", "copy-assign copy-assign", "copy-ctor copy-ctor", "copy-assign copy-ctor"], 0,
                    "`T b = a;` creates b, so it is a copy constructor despite the `=`. `c = a;` overwrites an existing object."),
            predict("""
                #include <iostream>
                #include <vector>
                struct Logged {
                    std::vector<int> v{1, 2, 3};
                    ~Logged() {}
                };
                int main() {
                    Logged a;
                    Logged b = std::move(a);
                    std::cout << a.v.size() << " " << b.v.size() << "\\n";
                }
                """, ["3 3", "0 3", "3 0", "Error: CompileError"], 0,
                    "The user-declared destructor suppresses the implicit move constructor, so `std::move(a)` copies. Delete the destructor (or `= default` the moves) and `a.v` would be empty."),
            predict("""
                #include <iostream>
                struct T {
                    T() { std::cout << "ctor "; }
                    T(const T&) { std::cout << "copy "; }
                    T(T&&) { std::cout << "move "; }
                };
                T make() { return T(); }
                int main() {
                    T x = make();
                    std::cout << "\\n";
                }
                """, ["ctor", "ctor move", "ctor copy", "ctor move move"], 0,
                    "C++17 guarantees elision for a returned prvalue: the object is built directly in x."),
            predict("""
                #include <iostream>
                #include <memory>
                struct Handle {
                    std::unique_ptr<int> p = std::make_unique<int>(5);
                };
                int main() {
                    Handle a;
                    Handle b = a;
                    std::cout << *b.p << "\\n";
                }
                """, ["Error: CompileError", "5", "0", "Error: RuntimeError"], 0,
                    "A `unique_ptr` member can't be copied, so Handle's copy constructor is deleted. `Handle b = std::move(a);` works."),
            review("An AI wrote this image buffer. Which problem is real?", """
                class Image {
                    unsigned char* px_;
                    int w_, h_;
                public:
                    Image(int w, int h) : px_(new unsigned char[w * h]{}), w_(w), h_(h) {}
                    ~Image() { delete[] px_; }
                };
                """, ["Copying an Image shares `px_`, so both destructors delete it (rule of three)",
                      "Line 5: `new[]` can't take `{}`", "Line 6: should be `delete` not `delete[]`", "Nothing is wrong"], 0,
                     "The generated copy is shallow. Delete copying, write deep copies, or store a `std::vector<unsigned char>`."),
            review("An AI wrote this assignment operator. What breaks?", """
                Buffer& Buffer::operator=(const Buffer& o) {
                    delete[] data_;
                    data_ = new int[o.n_];
                    std::copy(o.data_, o.data_ + o.n_, data_);
                    n_ = o.n_;
                    return *this;
                }
                """, ["`b = b;` deletes the source before copying from it", "Line 6: should return by value",
                      "Line 3: `new` can't use another object's size", "Nothing is wrong"], 0,
                     "On self-assignment `o.data_` is the buffer just freed. Copy-and-swap (or a self-check plus allocating first) fixes it."),
            concept("You declare only a move constructor in a class. What happens to copying?",
                    ["Copy constructor and copy assignment are defined as deleted", "They're generated as usual",
                     "Copies silently become moves", "Only copy assignment is deleted"], 0,
                    "Declaring a move operation deletes the implicit copy operations. Default them back if you want copies."),
            concept("Which class should follow the rule of zero?",
                    ["One whose members are std::string, std::vector and std::unique_ptr", "One that owns a raw `new[]` buffer",
                     "One that wraps a C file handle", "One that owns a socket descriptor"], 0,
                    "Members that manage themselves make the generated special members correct. The others need a small owner class."),
            scenario("Profiling shows `std::vector<Order>::push_back` copying every element when it grows, although Order has a move constructor. What's the likely cause?",
                     ["The move constructor isn't `noexcept`, so vector copies to keep its guarantee", "vector never moves elements",
                      "Order has too many members", "push_back always copies; use emplace_back"], 0,
                     "Reallocation uses move_if_noexcept. Mark the move constructor noexcept (or default it)."),
            fill("Fill in the blank so the copy-and-swap assignment works.", """
                Buffer& operator=(Buffer other) noexcept {
                    ____;
                    return *this;
                }
                """, ["swap(*this, other)", "*this = other", "delete this", "other = *this"], 0,
                 "Swap our state with the copy; the copy's destructor then frees our old buffer. `*this = other` would call this operator again forever."),
            order("Put the lines in order so ownership moves and it prints `1 5`.", [
                "auto a = std::make_unique<int>(5);",
                "auto b = std::move(a);",
                "std::cout << (a == nullptr) << \" \" << *b << \"\\n\";",
            ], "Create, move (a becomes null), then print.", expect="1 5"),
        ],
        hook=hook(
            "Photocopying a house key gives two people the same house; when one sells it, the other's key opens nothing. A deep copy builds a second house. A move hands over the only key and the old owner keeps an empty key ring.",
            "Own nothing raw: let members manage themselves and write none of the five.",
        ),
    ),
    topic(
        "cpp-class-operators", "Operator overloading", "interview", 3, 5, 25,
        covers=[
            "Member vs free (non-member) operator functions",
            "Arithmetic, compound assignment, comparison and stream operators",
            "The spaceship operator <=> and defaulted comparisons (C++20)",
            "operator[] const and non-const overloads",
            "Prefix vs postfix ++",
            "Conversion operators and explicit operator bool",
            "What not to overload (&&, ||, comma, unary &)",
        ],
        brief=md("""
            - An operator is a function named `operator+`, `operator==` and so on; one operand must be a class or enum.
            - Write `+=` as a member returning `T&`, then `+` as a **free** function built on it: `T operator+(T a, const T& b) { return a += b; }`.
            - Free binary operators let conversions apply to both sides: `5 + money` works only with a free `operator+`.
            - `operator<<` must be free (the stream is on the left) and return the stream so calls chain.
            - C++20: `auto operator<=>(const T&) const = default;` gives `<`, `<=`, `>`, `>=` and also a defaulted `==`, comparing members in declaration order.
            - Give `operator[]` a non-const version returning `T&` and a const one returning `const T&` (or a value).
            - Use `explicit operator bool()` so `if (x)` works but `int n = x;` doesn't.
            - **Trap:** overloaded `&&` and `||` are plain function calls, so both sides always run: short-circuiting is gone.
        """),
        deep=md("""
            ### The usual set for a value type
            ```cpp
            class Money {
                long long paise_ = 0;
            public:
                explicit Money(long long paise) : paise_(paise) {}
                long long paise() const { return paise_; }

                Money& operator+=(const Money& o) { paise_ += o.paise_; return *this; }
                auto operator<=>(const Money&) const = default;     // C++20

                friend Money operator+(Money a, const Money& b) { return a += b; }
                friend std::ostream& operator<<(std::ostream& os, const Money& m) {
                    return os << "Rs " << m.paise_ / 100 << "." << std::setw(2) << std::setfill('0') << m.paise_ % 100;
                }
            };
            ```
            - `+=` changes the left operand, so it is a member returning `*this` by reference.
            - `+` makes a new value. Taking `a` by value gives you a copy to add into, and the result is returned by value. It never returns a reference: there is nothing long-lived to refer to.
            - A **hidden friend** (a friend defined inside the class) is found only through argument-dependent lookup, which keeps overload sets small and error messages short.

            ### Member or free?
            Must be members: `=`, `[]`, `()`, `->` and conversion operators. Compound assignments (`+=`) usually are. Symmetric binary operators (`+`, `-`, `==`) are better free, because a member `operator+` only allows an implicit conversion on the right: with a converting constructor, `m + 5` compiles but `5 + m` doesn't. Comparisons are special in C++20: `a == b` also tries the reversed `b == a`, and `<`, `>` and friends are rewritten in terms of `<=>`, so member comparison operators work both ways.

            ### Defaulted comparisons
            ```cpp
            struct Version {
                int major, minor, patch;
                auto operator<=>(const Version&) const = default;
            };
            Version{1, 10, 0} > Version{1, 9, 5};   // true: compares major, then minor, then patch
            ```
            Defaulting `<=>` also declares a defaulted `operator==`. The result type is `std::strong_ordering` for ints; a `double` member makes it `std::partial_ordering`, because NaN is unordered. If you write `<=>` by hand (say, case-insensitive names), write `==` too: it isn't generated from a custom `<=>`, since `==` can often be done faster (compare lengths first).

            ### operator[] and const
            ```cpp
            class Row {
                std::vector<int> cells_;
            public:
                int&       operator[](std::size_t i)       { return cells_[i]; }
                const int& operator[](std::size_t i) const { return cells_[i]; }
            };
            ```
            The const overload is picked for a `const Row&`, which is how rows get passed around. Without it, read-only code can't index at all. C++23 also allows a multi-argument `operator[](i, j)` for matrices.

            ### ++ and --
            `T& operator++()` is prefix; `T operator++(int)` is postfix (the `int` is only a tag). Postfix must copy the old value, so prefer `++it` for iterators.

            ### Conversions
            `operator double() const` lets the object turn into a `double` silently, which makes overload resolution surprising. Mark it `explicit` unless the conversion is obvious and safe. `explicit operator bool()` is special: it is still used in conditions (`if`, `while`, `!`, `&&`), which is exactly what smart pointers and streams use.

            ### What not to overload
            - `&&`, `||`: lose short-circuiting; both operands are always evaluated.
            - `,`: surprising, and rarely helps.
            - Unary `&`: breaks code that takes addresses (`std::addressof` exists to work around it).
            - Anything whose meaning isn't obvious. `+` on two `Matrix` objects is clear; `+` that appends a student to a class is not.

            ### Gotchas
            - `operator<<` must take the stream by non-const reference and return it, or `std::cout << a << b` breaks.
            - Keep related operators consistent: if `a == b`, then `!(a != b)` and `a <= b`.

            Use it when: the type is a value with a natural notation (money, vectors, dates, big integers, iterators). Otherwise, a named function is clearer.
        """),
        interview=[
            card("Should `operator+` be a member or a free function?",
                 "Usually free, implemented with the member `operator+=`. A free function allows implicit conversions on both operands, so `5 + m` works as well as `m + 5`, and it doesn't need private access if built on `+=`.",
                 twists=["With a converting constructor and a member `operator+`, which of `m + 5` and `5 + m` compiles?",
                         "Why does `operator+` return by value and `operator+=` by reference?"]),
            card("What does `auto operator<=>(const T&) const = default;` give you?",
                 "Three-way comparison of all bases and members in declaration order, from which `<`, `<=`, `>` and `>=` are rewritten. It also implicitly declares a defaulted `operator==`.",
                 twists=["If you write `<=>` by hand, do you get `==` for free?",
                         "What ordering category do you get if a member is a `double`?"], trap=True),
            card("Why overload `operator[]` twice?",
                 "The non-const version returns a reference so you can write through it; the const version is the only one callable on a const object and returns a const reference or value.",
                 twists=["A function takes `const Matrix& m` and `m[0]` fails to compile. Why?"]),
            card("Why shouldn't you overload `&&` or `||`?",
                 "The overloads are ordinary function calls, so both operands are evaluated: short-circuiting is lost. Code like `p && p->ok()` stops being safe.",
                 twists=["Since C++17, is the evaluation order of the two operands of an overloaded `&&` defined? (Yes, left first, but both still run.)"], trap=True),
            card("What's the difference between prefix and postfix `++` overloads?",
                 "Prefix is `T& operator++()` and returns the updated object. Postfix is `T operator++(int)` and returns a copy of the old value, so it costs a copy.",
                 twists=["Why do style guides say to write `++it` in loops over iterators?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Version {
                    int major, minor, patch;
                    auto operator<=>(const Version&) const = default;
                };
                int main() {
                    Version a{1, 10, 0}, b{1, 9, 5};
                    std::cout << (a > b) << (a == b) << (a != Version{1, 10, 0}) << "\\n";
                }
                """, ["100", "010", "110", "Error: CompileError"], 0,
                    "Members compare in order: 1 == 1, then 10 > 9. A defaulted `<=>` also gives `==` and `!=`."),
            predict("""
                #include <iostream>
                struct Row {
                    int v[3]{1, 2, 3};
                    int& operator[](int i) { std::cout << "w"; return v[i]; }
                    const int& operator[](int i) const { std::cout << "r"; return v[i]; }
                };
                int main() {
                    Row r;
                    const Row& cr = r;
                    r[0] = 5;
                    int x = cr[0];
                    std::cout << " " << x << "\\n";
                }
                """, ["wr 5", "ww 5", "rr 1", "wr 1"], 0,
                    "Overloads are chosen by the constness of the object. `cr` refers to the same row, so it reads the 5."),
            predict("""
                #include <iostream>
                struct Money {
                    long long paise;
                    Money& operator+=(const Money& o) { paise += o.paise; return *this; }
                };
                Money operator+(Money a, const Money& b) { return a += b; }
                int main() {
                    Money tea{1500}, samosa{2000};
                    Money bill = tea + samosa;
                    std::cout << bill.paise << " " << tea.paise << "\\n";
                }
                """, ["3500 1500", "3500 3500", "1500 1500", "Error: CompileError"], 0,
                    "`a` is a copy, so `tea` is unchanged; the sum is returned by value."),
            predict("""
                #include <iostream>
                struct Counter {
                    int n = 0;
                    Counter& operator++() { ++n; return *this; }
                    Counter operator++(int) { Counter old = *this; ++n; return old; }
                };
                int main() {
                    Counter c;
                    Counter a = c++;
                    Counter b = ++c;
                    std::cout << a.n << b.n << c.n << "\\n";
                }
                """, ["022", "122", "012", "222"], 0,
                    "Postfix returns the old value (0) and bumps c to 1; prefix bumps c to 2 and returns it."),
            predict("""
                #include <iostream>
                struct Wallet {
                    int bal;
                    explicit operator bool() const { return bal > 0; }
                };
                int main() {
                    Wallet w{0};
                    int n = w + 1;
                    std::cout << n << "\\n";
                }
                """, ["Error: CompileError", "1", "2", "0"], 0,
                    "An explicit conversion is only used in conditions like `if (w)`; `w + 1` doesn't compile."),
            review("An AI wrote this `operator+` for a Money class. What's the bug?", """
                struct Money {
                    long long paise;
                    Money& operator+(const Money& o) {
                        paise += o.paise;
                        return *this;
                    }
                };
                """, ["Lines 3-4: `a + b` modifies `a`; `+` should return a new value", "Line 5: should return `this`",
                      "Line 3: operators can't be members", "Nothing is wrong"], 0,
                     "`total = price + tax;` would also change `price`. Implement `+=` that way and make `+` return a copy."),
            review("An AI wrote this print operator. What's wrong?", """
                struct Point { int x, y; };
                void operator<<(std::ostream& os, const Point& p) {
                    os << "(" << p.x << ", " << p.y << ")";
                }
                // used as: std::cout << p << "\\n";
                """, ["Line 2: it returns void, so the chained `<< \"\\n\"` doesn't compile", "Line 2: the stream must be passed by value",
                      "Line 1: Point needs a constructor", "Nothing is wrong"], 0,
                     "Return `std::ostream&` (the `os` passed in) so the next `<<` has a stream to work on."),
            concept("`Money` has a non-explicit `Money(long long)` constructor and a **member** `operator+`. Which compiles?",
                    ["`m + 500` only", "`500 + m` only", "Both", "Neither"], 0,
                    "A member operator needs the left operand to already be a Money. A free `operator+` would allow both."),
            concept("Why is overloading `&&` a bad idea?", ["Both operands are always evaluated: no short-circuit", "It can't be overloaded at all",
                                                           "It makes the program slower to compile", "It must return an int"], 0,
                    "An overloaded `&&` is a function call; both arguments are evaluated before the call."),
            scenario("You store trades in a `std::set<Trade>` ordered by price, then by time. What's the cleanest C++20 way to give Trade an ordering?",
                     ["Declare `price` then `time` first and default `operator<=>`", "Overload `operator&&`",
                      "Write a conversion `operator double()` returning the price", "Use `std::set` without a comparator; it compares addresses"], 0,
                     "Defaulted `<=>` compares members in declaration order, which is exactly price then time. Members declared later still take part as tie-breakers."),
            fill("Fill in the blank so the struct gets every comparison and prints `1`.", """
                #include <iostream>
                struct Score {
                    int runs, balls;
                    auto operator<=>(const Score&) const ____;
                };
                int main() {
                    std::cout << (Score{50, 30} < Score{50, 40}) << "\\n";
                }
                """, ["= default", "= delete", "{ return 0; }", "noexcept"], 0,
                 "`= default` compares runs, then balls. Deleted or undefined versions don't compile, and returning 0 isn't an ordering.", expect="1"),
            order("Put the lines in order so `std::cout << p` prints `(2, 3)`.", [
                "#include <iostream>",
                "struct P { int x, y; };",
                "std::ostream& operator<<(std::ostream& os, const P& p) {",
                "    return os << \"(\" << p.x << \", \" << p.y << \")\";",
                "}",
                "int main() { P p{2, 3}; std::cout << p << \"\\n\"; }",
            ], "Include, then the type, then the operator that uses it, then main.", expect="(2, 3)"),
        ],
        hook=hook(
            "Operators are the buttons on a calculator. Give your type buttons only when everyone already knows what pressing them does: `+` on two rupee amounts, yes; `+` to add a passenger to a train, no.",
            "Overload an operator only when its meaning is obvious; build `+` from `+=`.",
        ),
    ),
    topic(
        "cpp-class-destructors", "Destructors and object lifetime in depth", "interview", 3, 5, 25,
        covers=[
            "Order of construction and destruction (bases, members, the class body)",
            "Virtual destructors for polymorphic bases",
            "Destructors should not throw (they are noexcept by default)",
            "Temporaries and their lifetime; const& lifetime extension",
            "Object lifetime in containers (reallocation moves or copies)",
            "static and global object destruction order",
        ],
        brief=md("""
            - Construction goes outside-in: bases first, then members in declaration order, then the constructor body. Destruction is the exact reverse.
            - Deleting a derived object through a base pointer needs a **virtual destructor** in the base; otherwise it is undefined behaviour.
            - Destructors are `noexcept` by default. A throw that escapes one calls `std::terminate`.
            - A temporary dies at the end of the full expression (the `;`), unless bound directly to a `const T&` or `T&&` local, which extends it to the reference's scope.
            - When a `std::vector` grows, it relocates elements: moves if the move constructor is `noexcept`, otherwise copies. Old pointers and references die.
            - Statics are destroyed after `main` returns, in reverse order of construction. Order across files is unspecified.
            - **Trap:** a `std::string_view` or reference to a temporary string dangles as soon as the statement ends.
        """),
        deep=md("""
            ### The order, exactly
            ```cpp
            struct Engine { Engine() { std::cout << "E "; }  ~Engine() { std::cout << "~E "; } };
            struct Vehicle { Vehicle() { std::cout << "V "; } ~Vehicle() { std::cout << "~V "; } };
            struct Car : Vehicle {
                Engine e;
                Car()  { std::cout << "C "; }
                ~Car() { std::cout << "~C "; }
            };
            { Car c; }   // V E C ~C ~E ~V
            ```
            The constructor body runs last, so it can use every member. The destructor body runs first, so it too can still use every member. Locals in a scope die in reverse order of their definition, which is why RAII guards release in the right order.

            ### Virtual destructors
            ```cpp
            struct Shape { virtual double area() const = 0; ~Shape() = default; };   // not virtual
            struct Circle : Shape { std::vector<double> cache; double area() const override { return 0; } };
            Shape* s = new Circle;
            delete s;          // undefined: only ~Shape is called, cache leaks (or worse)
            ```
            Rule: a class meant to be deleted through a base pointer needs `virtual ~Base() = default;`. Most guides put it this way: a base destructor should be either public and virtual, or protected and non-virtual (then deleting through the base doesn't compile). `std::unique_ptr<Base>` needs the virtual destructor too. (`std::shared_ptr<Base>` created by `make_shared<Derived>` remembers the right deleter, but don't rely on it.)

            ### Never throw out of a destructor
            Destructors run during stack unwinding. If one throws while another exception is in flight, there are two exceptions and C++ calls `std::terminate`. Since C++11 destructors are implicitly `noexcept`, so even without another exception a throw ends the program. If cleanup can fail (flushing a file, committing a transaction), offer an explicit `close()` that reports errors and make the destructor a best-effort fallback that swallows them.

            ### Temporaries
            A temporary lives until the end of the **full expression**:

            ```cpp
            std::string full_name();
            const char* p = full_name().c_str();     // p dangles after the ;
            std::string_view v = full_name();        // v dangles too
            const std::string& r = full_name();      // fine: lifetime extended to r's scope
            auto s = full_name();                    // simplest: own a copy
            ```
            Extension applies only when the temporary is bound **directly** to a local reference. It does not pass through function returns: a function returning `const T&` to its parameter can hand back a reference to a dead temporary (`std::max(a, f())` is the classic case). The range-for loop `for (auto x : make().items())` dangles if `items()` returns a reference into the temporary; C++23 fixes this by extending temporaries in the range-for initialiser.

            ### Lifetime inside containers
            ```cpp
            std::vector<Order> v;
            v.push_back(a);
            Order* first = &v[0];
            v.push_back(b);        // may reallocate: every element is moved or copied, first dangles
            ```
            Reallocation constructs each element in new storage and destroys the old ones, so elements see extra constructor and destructor calls. It uses `std::move_if_noexcept`: if the move constructor can throw and a copy constructor exists, it copies. `reserve` up front avoids repeated relocation.

            ### Statics and globals
            Objects with static storage (globals, `static` members, function-local statics) are destroyed after `main` returns, in reverse order of the completion of their constructors. Within one file, globals are built top to bottom. Across files, the order is unspecified: the **static initialisation order fiasco**, and its mirror at shutdown. The usual cure is a function-local static:

            ```cpp
            Logger& logger() { static Logger l; return l; }   // built on first use, thread-safe since C++11
            ```
            If something may still log during shutdown, some code bases deliberately leak it: `static Logger* l = new Logger;`.

            Use it when: designing any base class, any API that returns references or views, or any code that keeps pointers into containers.
        """),
        interview=[
            card("In what order are bases, members and the class itself constructed and destroyed?",
                 "Construction: virtual bases, then direct bases in declaration order, then members in declaration order, then the constructor body. Destruction runs the destructor body first, then members in reverse, then bases in reverse.",
                 twists=["Can a destructor body still use the class's members?",
                         "A member is listed first in the initialiser list but declared last. When is it built?"]),
            card("Why does a polymorphic base class need a virtual destructor?",
                 "Deleting a derived object through a base pointer calls the static type's destructor unless it is virtual. Without it the behaviour is undefined; in practice the derived part's destructor never runs and its resources leak.",
                 twists=["Does `std::unique_ptr<Base>` holding a Derived need it?",
                         "What's the alternative to a public virtual destructor?"], trap=True),
            card("What happens if a destructor throws?",
                 "Destructors are implicitly `noexcept`, so an escaping exception calls `std::terminate`. Even with `noexcept(false)`, throwing during stack unwinding terminates. Report cleanup errors through an explicit `close()` instead.",
                 twists=["`try { X x; } catch (...) {}` and `~X()` throws. Is it caught?"], trap=True),
            card("How long does a temporary live?",
                 "Until the end of the full expression that created it. Binding it directly to a `const T&` or `T&&` local extends it to the reference's lifetime; binding through a function's return value does not.",
                 twists=["Is `std::string_view v = std::string(\"hi\") + \"!\";` safe?",
                         "Why is `const auto& m = std::max(a, f());` dangerous?"]),
            card("What is the static initialisation order fiasco?",
                 "Globals in different translation units are initialised in an unspecified order, so one global's constructor may use another that isn't built yet; destruction has the mirror problem. Function-local statics, built on first use, avoid it.",
                 twists=["Is a function-local static's initialisation thread-safe?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct M { M() { std::cout << "M "; } ~M() { std::cout << "~M "; } };
                struct B { B() { std::cout << "B "; } ~B() { std::cout << "~B "; } };
                struct D : B {
                    M m;
                    D() { std::cout << "D "; }
                    ~D() { std::cout << "~D "; }
                };
                int main() {
                    { D d; }
                    std::cout << "\\n";
                }
                """, ["B M D ~D ~M ~B", "D M B ~B ~M ~D", "M B D ~D ~B ~M", "B M D ~B ~M ~D"], 0,
                    "Bases, then members, then the body; destruction is the exact reverse."),
            predict("""
                #include <iostream>
                struct Base { virtual ~Base() { std::cout << "~Base "; } };
                struct Derived : Base { ~Derived() override { std::cout << "~Derived "; } };
                int main() {
                    Base* p = new Derived;
                    delete p;
                    std::cout << "\\n";
                }
                """, ["~Derived ~Base", "~Base", "~Base ~Derived", "Error: CompileError"], 0,
                    "With a virtual destructor, `delete` through the base runs the derived destructor, which then runs the base one."),
            predict("""
                #include <iostream>
                struct T { ~T() { std::cout << "~T "; } };
                T make() { return {}; }
                int main() {
                    make();
                    std::cout << "next ";
                    {
                        const T& r = make();
                        std::cout << "use ";
                    }
                    std::cout << "end\\n";
                }
                """, ["~T next use ~T end", "next use ~T ~T end", "~T next ~T use end", "next use end ~T ~T"], 0,
                    "The first temporary dies at its semicolon. The second is extended to the life of `r` and dies at the closing brace."),
            predict("""
                #include <iostream>
                struct X { ~X() { throw 1; } };
                int main() {
                    try { X x; } catch (...) { std::cout << "caught\\n"; }
                }
                """, ["Error: int", "caught", "Error: CompileError", "Error: RuntimeError"], 0,
                    "The destructor is implicitly noexcept, so the throw calls std::terminate before any handler runs."),
            predict("""
                #include <iostream>
                #include <vector>
                struct A {
                    A() {}
                    A(const A&) { std::cout << "copy "; }
                    A(A&&) { std::cout << "move "; }
                };
                int main() {
                    std::vector<A> v;
                    v.reserve(1);
                    v.emplace_back();
                    v.emplace_back();
                    std::cout << "\\n";
                }
                """, ["copy", "move", "copy copy", "copy move"], 0,
                    "The second emplace_back reallocates. The move constructor isn't noexcept, so the old element is copied. Add `noexcept` and it prints `move`."),
            predict("""
                #include <iostream>
                struct S {
                    const char* n;
                    ~S() { std::cout << "~" << n << " "; }
                };
                S g{"global"};
                int main() {
                    static S s{"local"};
                    std::cout << "main ";
                }
                """, ["main ~local ~global", "main ~global ~local", "~local main ~global", "main"], 0,
                    "Statics die after main in reverse order of construction; the function-local static was built last."),
            review("An AI wrote this plugin system. Which line causes undefined behaviour?", """
                struct Plugin {
                    virtual void run() = 0;
                    ~Plugin() {}
                };
                struct Upi : Plugin { std::string vpa; void run() override {} };
                std::unique_ptr<Plugin> p = std::make_unique<Upi>();
                """, ["Line 3: the base destructor isn't virtual, so destroying through `Plugin` skips `~Upi`",
                      "Line 6: make_unique can't create a derived type", "Line 2: pure virtual functions need a body",
                      "Nothing is wrong"], 0,
                     "unique_ptr<Plugin> calls `delete` on a Plugin*. Make it `virtual ~Plugin() = default;`."),
            review("An AI wrote this to log a user's display name. What's wrong?", """
                std::string display_name(const User& u);   // returns by value

                void log_user(const User& u) {
                    std::string_view name = display_name(u);
                    logger.write(name);
                }
                """, ["Line 4: the returned string is a temporary that dies at the `;`, so `name` dangles",
                      "Line 1: functions can't return std::string by value", "Line 5: string_view can't be printed",
                      "Nothing is wrong"], 0,
                     "A view doesn't own anything or extend lifetimes. Store `std::string name = ...` instead."),
            concept("Why are destructors implicitly `noexcept`?",
                    ["A throw during stack unwinding would mean two active exceptions, so it must terminate",
                     "Destructors can't contain any code that throws", "It makes destructors virtual", "It lets the compiler skip calling them"], 0,
                    "Cleanup runs while another exception may be in flight. noexcept makes the rule explicit."),
            scenario("A global `Logger` in log.cpp is used by the destructor of a global `Cache` in cache.cpp. The app sometimes crashes on exit. What's going on and what's a fix?",
                     ["Cross-file destruction order is unspecified; get the logger from a function-local static (or leak it)",
                      "The logger needs a virtual destructor", "Globals are never destroyed", "Mark Cache's destructor noexcept"], 0,
                     "Logger may already be destroyed. Constructing it on first use and keeping it alive (or leaking it) avoids the race."),
            fill("Fill in the blank so the base destructor is virtual and this prints `~Kid ~Parent`.", """
                #include <iostream>
                struct Parent { ____ ~Parent() { std::cout << "~Parent\\n"; } };
                struct Kid : Parent { ~Kid() { std::cout << "~Kid "; } };
                int main() {
                    Parent* p = new Kid;
                    delete p;
                }
                """, ["virtual", "static", "explicit", "mutable"], 0,
                 "`virtual` makes delete-through-base find `~Kid`. The other keywords aren't allowed on a destructor.",
                 expect="~Kid ~Parent"),
            order("Put the lines in order so it prints `ab ~b ~a`.", [
                "struct N { char c; N(char x) : c(x) { std::cout << c; } ~N() { std::cout << \" ~\" << c; } };",
                "{",
                "    N first('a');",
                "    N second('b');",
                "}",
                "std::cout << \"\\n\";",
            ], "Locals are destroyed in reverse order of definition, so `a` built first dies last.", expect="ab ~b ~a"),
        ],
        hook=hook(
            "Packing a tiffin box: rice first, then dal on top, then the lid. Unpacking is lid, dal, rice. C++ builds bases, then members, then the body, and takes them apart in exactly the reverse order.",
            "Destruction is construction in reverse; polymorphic bases need virtual destructors.",
        ),
    ),
    topic(
        "cpp-class-value-types", "Designing value types", "interview", 2, 5, 25,
        covers=[
            "Regular types: copyable, equality-comparable, default-constructible",
            "Invariants and private data",
            "Equality and hashing a class (std::hash specialisation); keep them consistent",
            "Immutable types (and why const data members hurt)",
            "Strong types instead of raw ints",
            "Passing and returning value types cheaply",
        ],
        brief=md("""
            - A **value type** is about its contents, not its identity: two `Money{500}` objects are interchangeable, like two ₹500 notes.
            - Aim for **regular** types: default-constructible, copyable, and with `==` that agrees with copying (a copy compares equal to the original).
            - Keep the **invariant** in private data checked by the constructor: a `Fraction` with a non-zero, normalised denominator.
            - To use a type in `unordered_map`, give it `==` and a `std::hash` specialisation. Equal objects must hash equal.
            - Immutable types expose no setters and return new values (`f.with_discount(10)`). Avoid `const` data members: they delete assignment.
            - **Strong types** (`struct AccountId { long long v; };`) turn swapped arguments into compile errors.
            - Pass small types (two words or less) by value, larger ones by `const&`; return by value and let elision work.
            - **Trap:** an `==` that ignores case with a hash that doesn't breaks every hash container.
        """),
        deep=md("""
            ### What "regular" means
            Built-in types set the standard: you can make an `int` without a value, copy it, assign it, compare it, and a copy is indistinguishable from the original. A type that behaves the same way works with every algorithm and container without surprises. In C++20 the `std::regular` concept spells it out: default-initialisable, copyable, and equality-comparable.

            ### Invariants live in the constructor
            ```cpp
            class Fraction {
                long long num_, den_;
            public:
                Fraction(long long n, long long d) : num_(n), den_(d) {
                    if (d == 0) throw std::invalid_argument("zero denominator");
                    if (den_ < 0) { num_ = -num_; den_ = -den_; }
                    long long g = std::gcd(num_, den_);
                    num_ /= g; den_ /= g;
                }
                bool operator==(const Fraction&) const = default;   // correct only because we normalise
            };
            ```
            Because every `Fraction` is normalised, member-wise equality is right: `Fraction(2, 4) == Fraction(1, 2)`. If the members were public, someone could write `f.den_ = 0` and every function would need to re-check.

            ### Hashing
            ```cpp
            struct Pin {                       // an Indian PIN code
                int code;
                bool operator==(const Pin&) const = default;
            };
            template <> struct std::hash<Pin> {
                std::size_t operator()(const Pin& p) const noexcept { return std::hash<int>{}(p.code); }
            };
            std::unordered_set<Pin> served{{110001}, {560001}};
            ```
            The one law: if `a == b` then `hash(a) == hash(b)`. Break it and lookups miss elements that are there. For several fields, combine their hashes (for example `h1 ^ (h2 + 0x9e3779b9 + (h1 << 6) + (h1 >> 2))`, the Boost recipe), or hash a tuple-like string of them. A hash of a constant is legal but turns every lookup into a linear scan.

            ### Immutability
            An immutable type has private data, no setters, and operations that return new objects:

            ```cpp
            class Fare {
                long long paise_;
            public:
                explicit Fare(long long p) : paise_(p) {}
                Fare with_discount(int pct) const { return Fare{paise_ * (100 - pct) / 100}; }
                long long paise() const { return paise_; }
            };
            ```
            Immutable values are safe to share between threads and easy to reason about. Don't get there with `const long long paise_;`: a `const` member deletes copy and move assignment, so the type can't be stored in a sorted `std::vector`, swapped, or reassigned. Private and unchanged gives the same safety without the cost.

            ### Strong types
            ```cpp
            void transfer(long long from, long long to, long long paise);
            transfer(amount, from_acct, to_acct);       // compiles; sends money to the wrong place
            ```
            Wrap each meaning in its own type:

            ```cpp
            struct AccountId { long long v; };
            struct Paise     { long long v; };
            void transfer(AccountId from, AccountId to, Paise amount);
            transfer(Paise{500}, AccountId{1}, AccountId{2});   // compile error
            ```
            The wrapper costs nothing at run time: it is the same 8 bytes in a register. The Mars Climate Orbiter was lost in 1999 because one team's software produced pound-force seconds and another expected newton-seconds; unit types (like `std::chrono::milliseconds`) prevent that class of bug.

            ### Passing and returning
            - Small, trivially copyable types (`Pin`, `Paise`, a pair of ints) pass by value: copying is cheaper than a pointer indirection.
            - Bigger types (`std::string`, `std::vector`, a struct of strings) pass by `const T&` when only read.
            - A **sink** parameter that will be stored can be taken by value and moved in: `Person(std::string name) : name_(std::move(name)) {}` costs one move for an rvalue argument and one copy for an lvalue.
            - Return by value. Guaranteed elision (C++17) or NRVO usually removes the copy, and a returned local is moved otherwise. Never `return std::move(local);`: it blocks NRVO.

            Use it when: modelling money, ids, coordinates, dates, scores, anything compared by content. Most classes in a well-designed program are value types.
        """),
        interview=[
            card("What is a regular type?",
                 "A type that behaves like `int`: default-constructible, copyable and assignable, with an `==` that agrees with copying, so a copy compares equal to its source. C++20 names it `std::regular`.",
                 twists=["Is a type with a `const` data member regular? Why not?"]),
            card("How do you use your own class as a key in `std::unordered_map`?",
                 "Give it an `operator==` and specialise `std::hash<T>` (or pass a hasher type as the third template argument). The hash must give equal values for objects that compare equal.",
                 twists=["Your `==` ignores case but your hash doesn't. What goes wrong?",
                         "Is `return 0;` a valid hash function? Is it a good one?"], trap=True),
            card("What is a strong type and why use one?",
                 "A thin struct wrapping a primitive to give it a distinct meaning, like `AccountId` or `Paise`. Mixing them up becomes a compile error, and it costs nothing at run time.",
                 twists=["`transfer(int from, int to, int amount)` was called with arguments in the wrong order. How do you make that impossible?"]),
            card("Why shouldn't you make data members `const` to get immutability?",
                 "A `const` member deletes copy and move assignment, so the type can't be reassigned, swapped, sorted in a vector or used with many algorithms. Make members private with no setters instead.",
                 twists=["`std::sort` on a vector of a struct with a const member fails to compile. Why?"], trap=True),
            card("How should a function take and return a value type?",
                 "Small trivially copyable types by value; larger ones by `const&` if only read; sink parameters by value and then `std::move`. Return by value and rely on elision.",
                 twists=["Why is `return std::move(result);` usually worse than `return result;`?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <unordered_set>
                struct Pin {
                    int code;
                    bool operator==(const Pin&) const = default;
                };
                template <> struct std::hash<Pin> {
                    std::size_t operator()(const Pin& p) const noexcept { return std::hash<int>{}(p.code); }
                };
                int main() {
                    std::unordered_set<Pin> s{{110001}, {110001}, {560001}};
                    std::cout << s.size() << "\\n";
                }
                """, ["2", "3", "1", "Error: CompileError"], 0,
                    "Equal PIN codes hash and compare equal, so the duplicate isn't stored."),
            predict("""
                #include <iostream>
                struct AccountId { long long v; };
                struct Paise { long long v; };
                void transfer(AccountId from, AccountId to, Paise amt) { std::cout << amt.v << "\\n"; }
                int main() {
                    transfer(Paise{500}, AccountId{1}, AccountId{2});
                }
                """, ["Error: CompileError", "500", "2", "1"], 0,
                    "The arguments are in the wrong order and the types don't match, so it doesn't compile. With raw ints it would have run."),
            predict("""
                #include <iostream>
                struct Rate { const double pct; };
                int main() {
                    Rate a{7.5}, b{8.0};
                    a = b;
                    std::cout << a.pct << "\\n";
                }
                """, ["Error: CompileError", "8", "7.5", "Error: RuntimeError"], 0,
                    "A const member deletes the copy assignment operator."),
            predict("""
                #include <iostream>
                #include <set>
                struct Cell {
                    int r, c;
                    auto operator<=>(const Cell&) const = default;
                };
                int main() {
                    std::set<Cell> s{{1, 2}, {0, 5}, {1, 2}};
                    std::cout << s.size() << " " << s.begin()->c << "\\n";
                }
                """, ["2 5", "3 5", "2 2", "3 2"], 0,
                    "Defaulted `<=>` gives set its `<`: {1, 2} appears once, and {0, 5} sorts first by row."),
            review("An AI wrote this fraction type for a maths quiz app. Users report `Fraction{1, 2} == Fraction{2, 4}` is false. What's the root cause?", """
                struct Fraction {
                    long long num, den;
                    bool operator==(const Fraction&) const = default;
                };
                """, ["It never normalises, so member-wise `==` compares 1/2 with 2/4 literally; public members also allow den = 0",
                      "Line 3: `= default` can't be used on `==`", "Line 2: should use int instead of long long", "Nothing is wrong"], 0,
                     "Make the members private and normalise in a constructor (divide by the gcd, keep den > 0); then default `==` is right."),
            review("An AI wrote this case-insensitive username key. What breaks?", """
                struct User {
                    std::string name;
                    bool operator==(const User& o) const { return lower(name) == lower(o.name); }
                };
                template <> struct std::hash<User> {
                    std::size_t operator()(const User& u) const noexcept { return std::hash<std::string>{}(u.name); }
                };
                """, ["Line 6: hashes the raw name, so \"Asha\" and \"asha\" are equal but hash differently",
                      "Line 3: `==` must be defaulted", "Line 5: std::hash can't be specialised", "Nothing is wrong"], 0,
                     "Equal objects must have equal hashes. Hash `lower(u.name)` too."),
            concept("Which property is NOT part of a regular type?", ["Its members are all public", "It is copyable",
                                                                    "It is default-constructible", "A copy compares equal to the original"], 0,
                    "Regularity is about behaviour, not access. A class with private data can be perfectly regular."),
            concept("What's the cheapest way to pass a `struct Pin { int code; };` to a function that only reads it?",
                    ["By value", "By const reference", "By pointer", "By rvalue reference"], 0,
                    "A 4-byte trivially copyable value fits in a register; a reference adds an indirection."),
            scenario("In a payment service, a bug sent money from account 500 because `transfer(amount, from, to)` was called with its arguments in the wrong order. All three are `long long`. What prevents a repeat at compile time?",
                     ["Wrap each meaning in its own type: AccountId and Paise", "Add a comment above transfer", "Use `int` instead of `long long`",
                      "Mark the parameters const"], 0,
                     "Distinct types make the wrong order a compile error at no run-time cost."),
            fill("Fill in the return type so the discount makes a new fare and prints `10000 9000`.", """
                #include <iostream>
                struct Fare {
                    long long paise;
                    ____ with_discount(int pct) const { return Fare{paise * (100 - pct) / 100}; }
                };
                int main() {
                    Fare f{10000};
                    Fare g = f.with_discount(10);
                    std::cout << f.paise << " " << g.paise << "\\n";
                }
                """, ["Fare", "void", "Fare&", "long"], 0,
                 "An immutable operation returns a new value. `Fare&` can't bind to the temporary, and `void` or `long` can't return a Fare.",
                 expect="10000 9000"),
            order("Put the lines in order so it prints `7`.", [
                "#include <iostream>",
                "struct Kg { double v; };",
                "Kg operator+(Kg a, Kg b) { return Kg{a.v + b.v}; }",
                "int main() {",
                "    Kg rice{5}, dal{2};",
                "    std::cout << (rice + dal).v << \"\\n\";",
                "}",
            ], "The unit type, then its operator, then main using both.", expect="7"),
        ],
        hook=hook(
            "A ₹500 note is a value: swap yours for your friend's and nothing changes. Your bank account is an identity: swapping it for someone else's changes everything. Design money, ids and scores like notes.",
            "Values are defined by contents: make them regular, hashable and hard to mix up.",
        ),
    ),
    topic(
        "cpp-class-unions-bitfields", "Nested classes, unions and bit-fields", "mastery", 1, 5, 25,
        covers=[
            "Nested and local classes (a nested class can access the enclosing class's privates)",
            "Unions and the active member rule; type punning through a union is UB in C++",
            "std::variant as the safe union (index, get, holds_alternative, visit)",
            "Bit-fields and their layout limits",
            "Anonymous unions in structs (tagged unions)",
            "When low-level layouts matter (protocols, hardware) and the portable alternative",
        ],
        brief=md("""
            - A **nested class** is a member: it can read the enclosing class's private members. A **local class** is defined inside a function.
            - A **union** stores one of its members at a time, all sharing the same bytes. Only the **active member** (the one last written) may be read.
            - Reading a different member to reinterpret bytes is **undefined in C++** (C allows it). Use `std::bit_cast` (C++20) or `std::memcpy`.
            - A union with a `std::string` member needs you to construct and destroy it by hand. Use **`std::variant`** instead: it tracks the active type and destroys it for you.
            - **Bit-fields** (`unsigned flags : 3;`) pack fields into bits. You can't take their address, and bit order and padding are implementation-defined.
            - An **anonymous union** inside a struct, with an enum tag, is the classic hand-made tagged union.
            - **Trap:** `std::get<std::string>(v)` on a variant holding an `int` throws `std::bad_variant_access`.
        """),
        deep=md("""
            ### Nested and local classes
            ```cpp
            class Train {
                int seats_ = 72;
            public:
                struct Inspector {                  // a member of Train
                    int count(const Train& t) const { return t.seats_; }   // private access is fine
                };
            };
            ```
            Nested classes group a helper with the class it serves: `std::vector<int>::iterator`, a linked list's `Node`. The reverse isn't true: `Train` has no special access to `Inspector`'s privates. A **local class**, defined inside a function, can't have static data members or member templates, and is mostly replaced by lambdas today.

            ### Unions
            ```cpp
            union Number { std::int32_t i; float f; };   // sizeof is the largest member (plus padding)
            Number n;
            n.i = 7;      // i is now the active member
            n.f = 2.5f;   // now f is active; i's value is gone
            ```
            Only the active member may be read. Reading `n.i` right after writing `n.f` is undefined behaviour in C++, even though it "works" on most compilers and is legal in C. To look at a float's bits, write `std::bit_cast<std::uint32_t>(f)` (C++20) or `std::memcpy` into an integer.

            If a member has a non-trivial constructor or destructor (`std::string`), the union's own default constructor and destructor are deleted. You must start the member's lifetime with placement `new` and end it with an explicit destructor call, while tracking which one is active. That is a lot of code to get wrong.

            ### The tagged union, by hand and by the library
            ```cpp
            struct Value {
                enum Kind { Int, Real } kind;
                union { int i; double d; };    // anonymous: members are used as v.i, v.d
            };
            ```
            Every reader must switch on `kind` first. `std::variant` does all of this safely:

            ```cpp
            std::variant<long long, std::string> payment = std::string("asha@upi");
            payment.index();                                      // 1
            std::holds_alternative<std::string>(payment);         // true
            std::get<std::string>(payment);                       // "asha@upi"
            std::get<long long>(payment);                         // throws std::bad_variant_access
            std::get_if<long long>(&payment);                     // nullptr: no exception
            ```
            `std::visit` calls a function with whichever alternative is active, and the compiler checks every alternative is handled:

            ```cpp
            template <class... F> struct overloaded : F... { using F::operator()...; };
            std::visit(overloaded{
                [](long long cash)        { std::cout << "cash " << cash; },
                [](const std::string& id) { std::cout << "via " << id; },
            }, payment);
            ```
            Since C++20 (P0608), converting `"hi"` into a `std::variant<bool, std::string>` picks the `std::string`; in C++17 it picked `bool`, a famous trap.

            ### Bit-fields
            ```cpp
            struct Flags {
                unsigned is_tatkal : 1;
                unsigned berth     : 3;    // 0-7
                unsigned coach_no  : 4;    // 0-15
            };
            ```
            The members share one or a few storage units, which saves space for millions of records. Rules: you can't take a bit-field's address or bind a non-const reference to it; an unsigned bit-field wraps modulo 2ⁿ (`berth = 7; ++berth;` gives 0); and the order of bits within a unit, padding and straddling are **implementation-defined**.

            ### When layout matters
            Network packets (an IPv4 header's 4-bit version and 4-bit header length), file formats and hardware registers have fixed bit layouts. Bit-fields look ideal, but because their order depends on the compiler and the machine's endianness, portable code reads bytes and uses shifts and masks:

            ```cpp
            std::uint8_t b = buf[0];
            unsigned version = b >> 4;       // high nibble
            unsigned ihl     = b & 0x0F;     // low nibble
            ```
            Bit-fields are fine when one compiler and one target are guaranteed (firmware for a single chip), or when the layout never leaves the program.

            Use it when: `std::variant` for "one of several types"; nested classes for helpers; bit-fields and unions only for memory-tight or hardware-facing code.
        """),
        interview=[
            card("What is the active member of a union, and what happens if you read another member?",
                 "The member most recently written (whose lifetime has started). Reading a different member is undefined behaviour in C++, unlike C. Use `std::bit_cast` or `memcpy` for type punning.",
                 twists=["Is `union { float f; uint32_t u; } x; x.f = 1.0f; return x.u;` legal C++?",
                         "How do you get the bit pattern of a float in C++20?"], trap=True),
            card("Why prefer `std::variant` to a union?",
                 "It records which alternative is active, constructs and destroys non-trivial members correctly, throws `bad_variant_access` on a wrong `get`, and `std::visit` forces you to handle every alternative.",
                 twists=["What does `std::get_if` return when the alternative doesn't match?",
                         "What does `std::variant<bool, std::string> v = \"hi\";` hold in C++17 vs C++20?"], trap=True),
            card("Can a nested class access the enclosing class's private members?",
                 "Yes. Since C++11 a nested class is a member and has the same access as other members. The enclosing class gets no special access to the nested class's privates.",
                 twists=["Does the enclosing class get access to the nested class's private members?"]),
            card("What are the limits of bit-fields?",
                 "You can't take their address or bind a non-const reference to them, and the bit order, padding and whether a field straddles units are implementation-defined. So they don't portably match a wire format.",
                 twists=["Would you parse an IPv4 header with bit-fields? What would you use instead?"]),
        ],
        checks=[
            predict("""
                std::variant<bool, std::string> v = "hi";
                std::cout << v.index() << "\\n";
                """, ["1", "0", "Error: CompileError", "2"], 0,
                    "Since C++20 the converting constructor won't narrow a pointer to bool, so it picks std::string (index 1). C++17 picked bool."),
            predict("""
                std::variant<int, std::string> v = 7;
                std::cout << std::get<std::string>(v) << "\\n";
                """, ["Error: std::bad_variant_access", "7", "Error: RuntimeError", "Error: CompileError"], 0,
                    "`std::get` checks the active alternative and throws when it doesn't match."),
            predict("""
                #include <iostream>
                #include <string>
                #include <variant>
                template <class... F> struct overloaded : F... { using F::operator()...; };
                int main() {
                    std::variant<int, std::string> pay = std::string("UPI");
                    std::visit(overloaded{[](int c) { std::cout << "cash " << c << "\\n"; },
                                          [](const std::string& s) { std::cout << "via " << s << "\\n"; }}, pay);
                }
                """, ["via UPI", "cash 0", "cash 3", "Error: CompileError"], 0,
                    "visit calls the lambda matching the active alternative, a std::string."),
            predict("""
                struct Seat { unsigned berth : 3; };
                Seat s{7};
                s.berth++;
                std::cout << s.berth << "\\n";
                """, ["0", "8", "7", "Error: CompileError"], 0,
                    "A 3-bit unsigned field holds 0-7; 8 wraps modulo 2³ to 0."),
            predict("""
                #include <iostream>
                class Train {
                    int seats = 72;
                public:
                    struct Inspector {
                        int count(const Train& t) const { return t.seats; }
                    };
                };
                int main() {
                    Train t;
                    std::cout << Train::Inspector{}.count(t) << "\\n";
                }
                """, ["72", "Error: CompileError", "0", "Error: RuntimeError"], 0,
                    "A nested class is a member, so it may read Train's private data."),
            predict("""
                struct Value {
                    enum Kind { Int, Real } kind;
                    union { int i; double d; };
                };
                Value v{Value::Real};
                v.d = 2.5;
                std::cout << (v.kind == Value::Real ? v.d : v.i) << "\\n";
                """, ["2.5", "2", "0", "Error: CompileError"], 0,
                    "The tag says Real, so the code reads `d`, the active member. (The `?:` result type is double.)"),
            concept("You need the raw bits of a `float` as a `uint32_t` in C++20. Which is well-defined?",
                    ["`std::bit_cast<std::uint32_t>(f)`", "Write the float into a union and read the uint32_t member",
                     "`*reinterpret_cast<std::uint32_t*>(&f)`", "`static_cast<std::uint32_t>(f)`"], 0,
                    "bit_cast copies the object representation. The union and pointer versions are UB; static_cast converts the value (2.5 to 2), not the bits."),
            concept("Which is true about bit-fields?",
                    ["Their bit order and padding are implementation-defined", "You can take their address with `&`",
                     "They always match network byte order", "They can't be unsigned"], 0,
                    "That is why portable protocol code uses shifts and masks instead."),
            review("An AI wrote this payload type. What's the real problem?", """
                union Payload {
                    int amount;
                    std::string note;
                    Payload() : amount(0) {}
                    ~Payload() {}
                };
                Payload p;
                p.note = "rent";
                """, ["Line 8: `note` was never constructed, so assigning to it is UB (and its destructor never runs)",
                      "Line 4: unions can't have constructors", "Line 2: int and string have different sizes",
                      "Nothing is wrong"], 0,
                     "Assignment needs a live string. You'd need placement new, a tag and a manual destructor call; `std::variant<int, std::string>` does all of it."),
            scenario("You're parsing a UDP packet whose first byte holds a 4-bit version (high nibble) and a 4-bit flags field. The code must run on x86 and ARM servers built with GCC and Clang. How do you read the two fields?",
                     ["Shift and mask the byte: `b >> 4` and `b & 0x0F`", "Cast the buffer to a struct of two 4-bit bit-fields",
                      "Read the byte through a union with a bit-field struct", "Use `std::variant<uint8_t, uint8_t>`"], 0,
                     "Shifts and masks have one meaning everywhere; bit-field order is left to the implementation."),
            fill("Fill in the blank so it prints `1` for a UPI handle.", """
                std::variant<long long, std::string> pay = std::string("asha@upi");
                std::cout << std::holds_alternative<____>(pay) << "\\n";
                """, ["std::string", "long long", "int", "const char*"], 0,
                 "holds_alternative asks whether that type is active. `int` and `const char*` aren't alternatives at all, so they don't compile.",
                 expect="1"),
            order("Put the lines in order so it prints `01`.", [
                "std::variant<int, std::string> v = 42;",
                "std::cout << v.index();",
                "v = std::string(\"UPI\");",
                "std::cout << v.index() << \"\\n\";",
            ], "The variant starts holding the int (index 0); assigning a string switches the active alternative to index 1.", expect="01"),
        ],
        hook=hook(
            "A union is one locker with a sign saying what is inside today. Swap the contents without changing the sign and the next person gets a surprise. `std::variant` is a locker that updates the sign itself and refuses to hand over the wrong thing.",
            "Read only the active member, or let std::variant track it for you.",
        ),
    ),
]

MEDIA = {
    "cpp-class-raii": [
        diagram(
            "RAII: every exit path runs the destructor",
            "The constructor acquires the resource. Whether the scope ends normally, by return, or by an exception during unwinding, the destructor releases it.",
            [
                box("ctor", "File f(path)", 0, 1, "constructor opens", "name"),
                box("body", "use f", 1, 1, "scope body", "plain"),
                box("ret", "end of scope", 2, 0, "or return / break", "plain"),
                box("thr", "exception", 2, 2, "stack unwinding", "muted"),
                box("dtor", "~File()", 3, 1, "closes the file", "accent"),
            ],
            [
                arrow("ctor", "body"), arrow("body", "ret"), arrow("body", "thr", "throw", True),
                arrow("ret", "dtor"), arrow("thr", "dtor"),
            ],
        ),
    ],
    "cpp-class-rule-of-five": [
        diagram(
            "Shallow copy vs deep copy",
            "The generated copy of a raw pointer member shares one heap block, so both destructors free it. A deep copy gives each object its own block.",
            [
                box("a", "Buffer a", 0, 0, "data_ -> block 1", "name"),
                box("b", "Buffer b = a", 0, 1, "shallow: same pointer", "name"),
                box("h", "heap block 1", 2, 0, "two owners: double free", "accent"),
                box("c", "Buffer c", 0, 3, "data_ -> block 2", "name"),
                box("d", "Buffer d(c)", 0, 4, "deep copy", "name"),
                box("h2", "heap block 2", 2, 3, "owned by c", "object"),
                box("h3", "heap block 3", 2, 4, "owned by d", "object"),
            ],
            [
                arrow("a", "h"), arrow("b", "h", "copied pointer", True),
                arrow("c", "h2"), arrow("d", "h3", "new + copy"),
            ],
        ),
    ],
    "cpp-class-destructors": [
        diagram(
            "Construction and destruction order",
            "For `struct Car : Vehicle { Engine e; }`: base, then members, then the body. Destruction runs the same steps in reverse.",
            [
                box("b", "1. Vehicle()", 0, 0, "base class", "name"),
                box("m", "2. Engine()", 1, 0, "member e", "object"),
                box("c", "3. Car() body", 2, 0, "constructor body", "plain"),
                box("dc", "4. ~Car() body", 2, 1, "destructor body", "plain"),
                box("dm", "5. ~Engine()", 1, 1, "member e", "object"),
                box("db", "6. ~Vehicle()", 0, 1, "base class", "name"),
            ],
            [
                arrow("b", "m"), arrow("m", "c"), arrow("c", "dc", "scope ends", True),
                arrow("dc", "dm"), arrow("dm", "db"),
            ],
        ),
    ],
    "cpp-class-unions-bitfields": [
        diagram(
            "struct vs union layout",
            "A struct gives each member its own bytes. A union overlays all members on the same bytes, so only the one last written holds a value.",
            [
                box("s", "struct {int i; float f;}", 0, 0, "members side by side", "name"),
                box("si", "i", 2, 0, "own bytes", "object"),
                box("sf", "f", 3, 0, "own bytes", "object"),
                box("u", "union {int i; float f;}", 0, 2, "members overlap", "name"),
                box("uf", "i or f", 2, 2, "same bytes, one active", "accent"),
                box("v", "std::variant<int, float>", 0, 3, "union plus a tag", "name"),
                box("vt", "index + storage", 2, 3, "knows what is active", "object"),
            ],
            [
                arrow("s", "si"), arrow("si", "sf", "next"),
                arrow("u", "uf"), arrow("v", "vt"),
            ],
        ),
    ],
}
