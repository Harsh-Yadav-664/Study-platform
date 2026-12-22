from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 4,
    "id": "cpp-modern",
    "title": "Modern C++ essentials",
    "goal": "Use move semantics, smart pointers, lambdas and C++17/20 vocabulary types the way modern code does.",
}

TOPICS = [
    # ------------------------------------------------------------------ move semantics
    topic(
        "cpp-mod-move", "Move semantics and rvalue references", "interview", 3, 5, 25,
        covers=[
            "lvalues, rvalues and xvalues in plain words",
            "rvalue references T&&",
            "std::move is only a cast",
            "Move constructor and move assignment, noexcept moves",
            "Moved-from state: valid but unspecified",
            "Why vector reallocation needs a noexcept move",
            "When the compiler generates moves (and when a destructor stops it)",
        ],
        brief=md("""
            - An **lvalue** has a name and an address you can take (`x`, `v[0]`). An **rvalue** is a temporary about to die (`x + 1`, `std::string("hi")`). An **xvalue** is an lvalue you've marked "done with" via `std::move`.
            - `T&&` is an **rvalue reference**: it binds only to rvalues, so a function taking it knows it may steal the guts.
            - `std::move(x)` moves nothing. It is a **cast** to `T&&`; the move constructor or move assignment does the stealing.
            - A move constructor takes the pointer from the source and leaves the source empty: O(1) instead of copying every byte.
            - A **moved-from** object is valid but unspecified: you may destroy it or assign to it, not rely on its value.
            - Mark moves `noexcept`: `std::vector` only moves elements during growth if the move can't throw; otherwise it copies.
            - **Trap:** `std::move` on a `const` object silently copies, because `const T&&` can't bind to `T&&`.
        """),
        deep=md("""
            ### Why moving exists
            Copying a `std::vector<int>` of a million elements allocates a new buffer and copies a million ints. If the source is a temporary that is about to be destroyed anyway, that work is wasted: we could just take its buffer pointer. Move semantics (C++11) gives the language a way to say "this object is expiring, steal from it".

            ### Value categories in plain words
            - **lvalue**: an expression that names an object that lives on. `x`, `*p`, `v[0]`, a function returning `T&`.
            - **prvalue** (pure rvalue): a temporary value with no identity yet. `42`, `x + 1`, `std::string("upi")`, a function returning `T` by value.
            - **xvalue** (expiring value): a real object that you have said may be pillaged. `std::move(x)`, a function returning `T&&`.

            prvalues and xvalues together are **rvalues**. The rule that trips people up: **a named rvalue reference is an lvalue**. Inside `void f(std::string&& s)`, the expression `s` has a name, so it's an lvalue; to pass it on as an rvalue you write `std::move(s)` again.

            ### std::move is a cast
            ```cpp
            // roughly what the library does
            template <class T>
            constexpr std::remove_reference_t<T>&& move(T&& t) noexcept {
                return static_cast<std::remove_reference_t<T>&&>(t);
            }
            ```
            No memory is touched. The cast only changes which overload gets picked: `T(T&&)` instead of `T(const T&)`. If the type has no move constructor, or the object is `const`, the copy constructor is chosen and you get a copy with no warning.

            ### Writing the move operations
            ```cpp
            class Buffer {
                int* data_ = nullptr;
                std::size_t size_ = 0;
            public:
                explicit Buffer(std::size_t n) : data_(new int[n]{}), size_(n) {}
                ~Buffer() { delete[] data_; }

                Buffer(Buffer&& other) noexcept
                    : data_(std::exchange(other.data_, nullptr)),
                      size_(std::exchange(other.size_, 0)) {}

                Buffer& operator=(Buffer&& other) noexcept {
                    if (this != &other) {
                        delete[] data_;                       // free what we own first
                        data_ = std::exchange(other.data_, nullptr);
                        size_ = std::exchange(other.size_, 0);
                    }
                    return *this;
                }
            };
            ```
            Two things make it correct: the source is left with `nullptr` so its destructor doesn't free the stolen buffer, and the old buffer of the target is released before taking the new one. `std::exchange` sets a new value and returns the old one in a single step.

            In real code, prefer the **rule of zero**: hold a `std::vector<int>` or `std::unique_ptr<int[]>` and let the compiler generate correct moves for you.

            ### When moves are generated
            The compiler writes a move constructor and move assignment only if you declare **none** of: copy constructor, copy assignment, move operations, or destructor. Adding an empty `~Order() {}` for logging silently turns every move of `Order` into a copy. Write `Order(Order&&) = default;` (and the rest of the five) if you need a destructor.

            ### Moved-from state
            The standard library promises a moved-from object is **valid but unspecified**: its invariants hold, so you can destroy it, assign a new value, or call functions with no preconditions (`clear()`, `size()`), but don't assume it's empty. A few types do promise more: a moved-from `std::unique_ptr` is null, and a vector built by the move constructor leaves the source empty.

            ### noexcept and std::vector
            When a vector grows, it allocates a bigger buffer and transfers the old elements. If transferring element 7 of 10 throws, a **copy** leaves the old buffer intact (strong guarantee), but a half-done **move** has already gutted elements 0 to 6. So `vector` uses `std::move_if_noexcept`: it moves only if the move constructor is `noexcept` (or the type can't be copied). Forget `noexcept` and every reallocation copies.

            ### Edge cases
            - `return local;` already moves (or elides); `return std::move(local);` can block elision.
            - Moving a `std::array<int, 1000>` still copies 1000 ints: there's no heap buffer to steal.
            - Self-move-assignment (`x = std::move(x)`) must leave `x` valid; the `this != &other` check handles it.

            Use it when: an object owns a heap resource and you hand it to a new owner, such as pushing a big string into a container or returning a buffer from a factory.
        """),
        interview=[
            card("What does `std::move` actually do?",
                 "Nothing at run time. It is a `static_cast` to an rvalue reference, which lets overload resolution pick the move constructor or move assignment. The move operation does the stealing.",
                 twists=["After `auto b = std::move(a);` where `a` is a `const std::string`, was anything moved?",
                         "Write `std::move` yourself in one line."], trap=True),
            card("What is the difference between an lvalue and an rvalue?",
                 "An lvalue names an object that persists and you can take its address. An rvalue is a temporary or an object marked as expiring. Rvalue references `T&&` bind only to rvalues.",
                 twists=["Inside `void f(Widget&& w)`, is the expression `w` an lvalue or an rvalue?",
                         "Is `v[0]` an lvalue? Is `x + 1`?"], trap=True),
            card("Why should move constructors be `noexcept`?",
                 "Containers like `std::vector` give the strong exception guarantee when they grow. They can only keep it with moves that can't throw, so they use `move_if_noexcept` and fall back to copying if your move might throw.",
                 twists=["You profile a `vector<Order>` and see copies during `push_back`. The class has a move constructor. What's missing?"]),
            card("What state is an object in after it has been moved from?",
                 "Valid but unspecified for library types: you can destroy it or assign to it, but shouldn't read its value. `unique_ptr` is a documented exception: it is guaranteed null.",
                 twists=["Is it legal to call `s.size()` on a moved-from `std::string`? Is it useful?"]),
            card("When does the compiler not generate a move constructor?",
                 "When the class declares a copy constructor, copy assignment, move assignment or a destructor. Then rvalues fall back to the copy constructor.",
                 twists=["Adding `~Trade() { log(); }` made the program slower. Why?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <utility>
                struct Noisy {
                    Noisy() {}
                    Noisy(const Noisy&) { std::cout << "copy "; }
                    Noisy(Noisy&&) noexcept { std::cout << "move "; }
                };
                int main() {
                    Noisy a;
                    Noisy b = a;
                    Noisy c = std::move(a);
                    const Noisy d;
                    Noisy e = std::move(d);
                    std::cout << "\\n";
                }
                """, ["copy move copy", "copy move move", "move move move", "copy copy copy"], 0,
                    "`std::move(d)` on a const object gives `const Noisy&&`, which can't bind to `Noisy&&`, so the copy constructor runs."),
            predict("""
                #include <iostream>
                #include <utility>
                void f(int&) { std::cout << "L"; }
                void f(int&&) { std::cout << "R"; }
                int main() {
                    int x = 1;
                    int&& r = 2;
                    f(x);
                    f(3);
                    f(r);
                    f(std::move(x));
                    std::cout << "\\n";
                }
                """, ["LRLR", "LRRR", "LLLR", "RRLR"], 0,
                    "`r` is declared as `int&&` but has a name, so the expression `r` is an lvalue and picks `f(int&)`."),
            fill("Fill in the blank so growing the vector moves the old element instead of copying it (prints `m`).", """
                #include <iostream>
                #include <vector>
                struct A {
                    A() {}
                    A(const A&) { std::cout << "c"; }
                    A(A&&) ____ { std::cout << "m"; }
                };
                int main() {
                    std::vector<A> v;
                    v.reserve(1);
                    v.emplace_back();
                    v.emplace_back();
                    std::cout << "\\n";
                }
                """, ["noexcept", "noexcept(false)", "const"], 0,
                 "On reallocation the vector uses `move_if_noexcept`: a move that may throw is skipped in favour of the copy. `const` on a constructor doesn't compile.", expect="m"),
            concept("Which of these expressions is an lvalue?",
                    ["`v[0]` for a `std::vector<int> v`", "`x + 1`", "`std::string(\"upi\")`", "`std::move(x)`"], 0,
                    "`v[0]` returns `int&`, a named, addressable object. `x + 1` and the temporary string are prvalues; `std::move(x)` is an xvalue."),
            review("An AI wrote this move constructor for a buffer class. What's wrong?", """
                class Buffer {
                    int* data_;
                    std::size_t n_;
                public:
                    explicit Buffer(std::size_t n) : data_(new int[n]), n_(n) {}
                    Buffer(Buffer&& other) noexcept : data_(other.data_), n_(other.n_) {}
                    ~Buffer() { delete[] data_; }
                };
                """, ["Line 6: `other.data_` isn't set to nullptr, so both destructors delete the same array",
                      "Line 6: move constructors can't be noexcept", "Line 7: should be `delete` not `delete[]`",
                      "Nothing is wrong"], 0,
                     "After the move both objects point at one array; the second destructor is a double free. Use `std::exchange(other.data_, nullptr)`."),
            review("An AI wrote this move assignment. What's the bug?", """
                Buffer& operator=(Buffer&& other) noexcept {
                    data_ = other.data_;
                    n_ = other.n_;
                    other.data_ = nullptr;
                    other.n_ = 0;
                    return *this;
                }
                """, ["Line 2: the buffer this object already owned is never freed: a leak",
                      "Line 4: setting the source to nullptr causes a double free", "Line 6: must return by value",
                      "Nothing is wrong"], 0,
                     "Move assignment replaces an existing value. Free (or swap out) the old buffer first, and guard self-assignment."),
            scenario("Your `Trade` class was cheap to put in a `std::vector`. A teammate added `~Trade() { audit_log(id); }` and now pushing trades is 5x slower. What happened?",
                     ["The user-declared destructor stopped the implicit move operations, so every move became a copy",
                      "Destructors always run twice inside vectors", "The vector now reallocates on every push_back",
                      "audit_log is called on every copy assignment"], 0,
                     "Declaring a destructor suppresses the implicit move constructor and move assignment. Add `= default` moves (rule of five) or move the logging elsewhere."),
            concept("What may you safely do with a `std::string` after `std::string t = std::move(s);`?",
                    ["Assign a new value to `s` or let it be destroyed", "Rely on `s` being empty",
                     "Rely on `s` still holding its old text", "Nothing; touching `s` is undefined behaviour"], 0,
                    "A moved-from library object is valid but unspecified. Operations without preconditions (assignment, `clear()`, destruction) are fine."),
            concept("Why does `std::vector` copy instead of move during growth when the move constructor isn't `noexcept`?",
                    ["To keep the strong exception guarantee: a failed copy leaves the old buffer untouched",
                     "Moves are slower than copies for most types", "The standard forbids moving inside containers",
                     "Because the elements are const during reallocation"], 0,
                    "If a move threw halfway, some old elements would already be gutted and the vector couldn't roll back."),
            predict("""
                std::vector<int> a{1, 2, 3};
                std::vector<int> b = std::move(a);
                a = {7};
                std::cout << b.size() << " " << a.size() << " " << a[0] << "\\n";
                """, ["3 1 7", "3 0 7", "0 1 7", "3 3 7"], 0,
                    "`b` took the buffer. Assigning to the moved-from `a` is always allowed and gives it a fresh value."),
            order("Put the lines in order so the program prints `upi reset`.", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    std::string a = \"upi\";",
                "    std::string b = std::move(a);",
                "    a = \"reset\";",
                "    std::cout << b << \" \" << a << \"\\n\";",
                "}",
            ], "Move the text into `b`, then give the moved-from `a` a new value before using it.", expect="upi reset"),
        ],
        hook=hook(
            "Copying is photocopying every page of a file. Moving is handing over the folder: the new owner gets everything instantly and your desk is left with an empty slot. `std::move` is only the sticky note that says \"you may take this folder\".",
            "std::move only casts; the move constructor steals; mark it noexcept.",
        ),
    ),
    # ------------------------------------------------------------------ perfect forwarding
    topic(
        "cpp-mod-forwarding", "Perfect forwarding and universal references", "mastery", 2, 5, 25,
        covers=[
            "Forwarding (universal) references vs rvalue references",
            "Reference collapsing rules",
            "std::forward and how it differs from std::move",
            "emplace_back and perfect forwarding",
            "Forwarding pitfalls: braced init lists and overloaded functions",
            "Forwarding the same argument twice",
            "auto&& in range loops",
        ],
        brief=md("""
            - In `template <class T> void f(T&& x)`, `T&&` is a **forwarding reference**: it binds to lvalues *and* rvalues. With a concrete type (`std::string&&`) or a wrapper (`std::vector<T>&&`) it's a plain rvalue reference.
            - Passing an lvalue deduces `T = U&`; passing an rvalue deduces `T = U`.
            - **Reference collapsing:** `& &`, `& &&`, `&& &` become `&`; only `&& &&` stays `&&`.
            - `std::forward<T>(x)` casts back to the original category: lvalue in, lvalue out; rvalue in, rvalue out. `std::move` always gives an rvalue.
            - `emplace_back(args...)` forwards args straight to the constructor, building the element in place.
            - Braced lists `{1, 2}` and overloaded function names can't be deduced, so forwarding them fails to compile.
            - `for (auto&& x : range)` binds to anything, including proxy elements like `vector<bool>`'s.
            - **Trap:** forwarding the same argument twice: the first call may move it away.
        """),
        deep=md("""
            ### The problem
            A wrapper (a factory, a logger, `emplace_back`) takes arguments and passes them on. Take them by `const T&` and rvalues get copied. Take them by `T&` and temporaries won't bind. Writing every combination of `const&`/`&&` overloads explodes with more parameters. Perfect forwarding solves it with one template.

            ### Forwarding references
            ```cpp
            template <class T>
            void wrapper(T&& arg) {            // forwarding reference
                target(std::forward<T>(arg));
            }
            ```
            `T&&` is a forwarding reference only when `T` is a template parameter of this very function and is being deduced, with nothing around it. `const T&&`, `std::vector<T>&&` and `std::string&&` are all plain rvalue references. `auto&&` is also a forwarding reference.

            ### Deduction plus collapsing
            - `int i; wrapper(i);` deduces `T = int&`, so the parameter is `int& &&`, which collapses to `int&`.
            - `wrapper(5);` deduces `T = int`, so the parameter is `int&&`.

            Collapsing rule: if either side is `&`, the result is `&`. That way `T` itself remembers whether the caller passed an lvalue.

            ### std::forward
            Inside `wrapper`, `arg` has a name, so it's an lvalue whatever was passed. `std::forward<T>(arg)` restores the original category: it's `static_cast<T&&>(arg)`. With `T = int&` that's `int&` (lvalue); with `T = int` it's `int&&` (rvalue).

            ```cpp
            void target(int&)  { std::cout << "L"; }
            void target(int&&) { std::cout << "R"; }

            int i = 0;
            wrapper(i);    // L
            wrapper(5);    // R   (with std::move it would be R for both; with plain arg, L for both)
            ```

            Rule of thumb: `std::move` on rvalue references, `std::forward<T>` on forwarding references.

            ### Variadic forwarding and emplace
            ```cpp
            template <class T, class... Args>
            std::unique_ptr<T> make(Args&&... args) {
                return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
            }
            ```
            This is how `std::make_unique`, `std::make_shared` and `emplace_back` work. `v.emplace_back(1, 2)` constructs a `Point(1, 2)` directly in the vector's memory; `v.push_back(Point{1, 2})` builds a temporary, then moves it in. For cheap-to-move types the difference is small; for types that can't move at all, only `emplace` works.

            Two emplace subtleties:
            - `emplace` calls constructors directly, even `explicit` ones. `vector<unique_ptr<int>> v; v.emplace_back(new int(5));` compiles, but if the vector's growth throws, the raw pointer leaks. Prefer `v.push_back(std::make_unique<int>(5))`.
            - Emplacing an existing object (`v.emplace_back(p)`) is just a copy; no magic.

            ### Pitfalls
            - **Braced lists:** `wrapper({1, 2, 3})` fails: a braced list has no type, so `T` can't be deduced. Write `wrapper(std::vector{1, 2, 3})`.
            - **Overloaded functions and templates:** `call(std::toupper, c)` fails when the name is overloaded. Pass a lambda: `call([](int c) { return std::toupper(c); }, c)`.
            - **Forwarding twice:** `T(std::forward<A>(a)); log(std::forward<A>(a));` may log a moved-from object. Forward only on the last use.
            - **Greedy overloads:** a constructor `template <class T> Person(T&& name)` beats the copy constructor for a non-const `Person&` argument, so copying a `Person` tries to build a name from a `Person`. Constrain it with a concept.
            - **Bit-fields** can't bind to a reference at all.

            ### auto&& in range loops
            `for (auto&& x : range)` is the safe generic loop: it binds to real elements by reference and to proxy temporaries too. `std::vector<bool>` hands out proxy objects, so `for (auto& b : flags)` doesn't compile while `auto&&` does. Careful: even `for (auto b : flags) b = false;` writes into the vector, because copying a proxy still refers to the same bit.

            Use it when: writing a generic wrapper, factory or container method that should pass arguments on exactly as it got them.
        """),
        interview=[
            card("What is a forwarding (universal) reference?",
                 "A `T&&` parameter where `T` is deduced for that function (or `auto&&`). It binds to both lvalues and rvalues; for lvalues `T` becomes `U&` and reference collapsing makes the parameter `U&`.",
                 twists=["Which of these is a forwarding reference: `template<class T> void f(std::vector<T>&&)`, `template<class T> void f(T&&)`, `void f(std::string&&)`?",
                         "Inside a class template `Box<T>`, is the parameter of `void put(T&& x)` a forwarding reference?"], trap=True),
            card("State the reference collapsing rules.",
                 "Any combination involving an lvalue reference collapses to an lvalue reference (`& &`, `& &&`, `&& &` give `&`). Only `&& &&` gives `&&`.",
                 twists=["If `T` is deduced as `int&`, what is `T&&`?"]),
            card("What's the difference between `std::move` and `std::forward`?",
                 "`std::move` unconditionally casts to an rvalue. `std::forward<T>` casts to an rvalue only if the original argument was an rvalue, which it learns from `T`. Use forward with forwarding references, move with rvalue references.",
                 twists=["What happens if you use `std::move` inside a forwarding wrapper and a caller passes an lvalue they still need?"]),
            card("Why can `emplace_back` be faster than `push_back`, and when is it not?",
                 "It forwards constructor arguments and builds the element in place, skipping a temporary and a move. When you already have an object, both just copy or move it, and for cheap moves the gain is negligible.",
                 twists=["Why does `v.emplace_back(new Widget)` on a `vector<unique_ptr<Widget>>` risk a leak?"], trap=True),
            card("Name two things perfect forwarding can't forward.",
                 "Braced initializer lists (no type to deduce) and the name of an overloaded function or function template (no single address). Bit-fields can't be bound to references either.",
                 twists=["`make<std::vector<int>>({1, 2, 3})` won't compile. Fix it."]),
        ],
        checks=[
            fill("Fill in the blank so `wrap(i)` calls the lvalue overload and `wrap(5)` the rvalue one (prints `LR`).", """
                #include <iostream>
                #include <utility>
                void f(int&) { std::cout << "L"; }
                void f(int&&) { std::cout << "R"; }
                template <class T>
                void wrap(T&& x) { f(____); }
                int main() {
                    int i = 0;
                    wrap(i);
                    wrap(5);
                    std::cout << "\\n";
                }
                """, ["std::forward<T>(x)", "x", "std::move(x)"], 0,
                 "Plain `x` is always an lvalue (prints LL); `std::move` always makes an rvalue (RR). Only `std::forward<T>` keeps the original category.", expect="LR"),
            predict("""
                #include <iostream>
                #include <type_traits>
                template <class T>
                void show(T&&) { std::cout << std::is_lvalue_reference_v<T>; }
                int main() {
                    int x = 0;
                    const int c = 1;
                    show(x);
                    show(c);
                    show(42);
                    show(std::move(x));
                    std::cout << "\\n";
                }
                """, ["1100", "1010", "1111", "0000"], 0,
                    "Lvalues (`x`, `c`) deduce `T` as a reference type (`int&`, `const int&`); rvalues deduce plain `int`."),
            concept("Which parameter is a forwarding reference?",
                    ["`template <class T> void f(T&& x)`", "`template <class T> void f(std::vector<T>&& v)`",
                     "`template <class T> void f(const T&& x)`", "`void f(std::string&& s)`"], 0,
                    "Only a bare `T&&` with `T` deduced for that call (or `auto&&`). Anything else around `T` makes it an ordinary rvalue reference."),
            concept("`T` is deduced as `std::string&`. What is the parameter type `T&&`?",
                    ["`std::string&`", "`std::string&&`", "`std::string`", "It doesn't compile"], 0,
                    "`& &&` collapses to `&`. That's how a forwarding reference binds to lvalues."),
            predict("""
                #include <iostream>
                #include <vector>
                struct P {
                    P(int, int) { std::cout << "make "; }
                    P(const P&) { std::cout << "copy "; }
                    P(P&&) noexcept { std::cout << "move "; }
                };
                int main() {
                    std::vector<P> v;
                    v.reserve(4);
                    v.push_back(P{1, 2});
                    v.emplace_back(3, 4);
                    std::cout << "\\n";
                }
                """, ["make move make", "make make", "make copy make", "make move make move"], 0,
                    "`push_back` needs an existing `P`, so the temporary is built and then moved in. `emplace_back` forwards `3, 4` to the constructor in place."),
            predict("""
                #include <iostream>
                #include <vector>
                template <class T>
                void take(T&& x) { std::cout << "ok\\n"; }
                int main() {
                    take(std::vector<int>{1, 2, 3});
                    take({1, 2, 3});
                }
                """, ["Error: CompileError", "ok\nok", "ok", "ok\nError: RuntimeError"], 0,
                    "A braced list has no type, so `T` can't be deduced for `take({1, 2, 3})` and the whole program fails to compile.",
                    ),
            fill("Fill in the loop variable so the loop flips every flag (prints `010`).", """
                std::vector<bool> flags{true, false, true};
                for (____ f : flags) f = !f;
                for (bool f : flags) std::cout << f;
                std::cout << "\\n";
                """, ["auto&&", "auto&", "bool"], 0,
                 "`vector<bool>` returns proxy temporaries: `auto&` can't bind to them (compile error), `bool` copies the value so nothing changes. `auto&&` binds to the proxy.", expect="010"),
            review("An AI wrote this factory that builds an object and logs the argument. What's wrong?", """
                template <class T, class A>
                T make_logged(A&& arg) {
                    T obj(std::forward<A>(arg));
                    std::cout << "built from " << std::forward<A>(arg) << "\\n";
                    return obj;
                }
                """, ["Line 4: `arg` may already have been moved into `obj`, so the log reads a moved-from value",
                      "Line 2: `A&&` only accepts rvalues", "Line 5: returning a local by value copies it",
                      "Nothing is wrong"], 0,
                     "Forward an argument only on its last use. Log first, or log with plain `arg` before forwarding."),
            review("An AI added this constructor so `Person` accepts any string-like name. Copying a non-const `Person` now fails to compile. Why?", """
                class Person {
                    std::string name_;
                public:
                    template <class S>
                    explicit Person(S&& name) : name_(std::forward<S>(name)) {}
                    Person(const Person&) = default;
                };
                Person a("Asha");
                Person b(a);
                """, ["Line 5: for a non-const `Person&`, the template is a better match than the copy constructor",
                      "Line 6: defaulted copy constructors can't coexist with templates", "Line 8: string literals can't be forwarded",
                      "Nothing is wrong"], 0,
                     "`S = Person&` gives an exact match, while the copy constructor needs a const conversion. Constrain the template, e.g. `requires std::constructible_from<std::string, S>`."),
            scenario("In a code review someone writes `orders.emplace_back(new Order(id));` on a `std::vector<std::unique_ptr<Order>>`. What do you suggest?",
                     ["`orders.push_back(std::make_unique<Order>(id));` so nothing leaks if growth throws",
                      "Nothing: emplace_back is always the best choice", "Use `orders.emplace_back(*new Order(id));`",
                      "Switch to `std::vector<Order*>` to avoid the overhead"], 0,
                     "If the vector's reallocation throws before the `unique_ptr` is built, the raw `new` is never owned and leaks. `make_unique` makes ownership immediate."),
            order("Put the lines in order to write a perfect-forwarding factory that prints `xxx`.", [
                "#include <bits/stdc++.h>",
                "template <class T, class... Args>",
                "std::unique_ptr<T> build(Args&&... args) {",
                "    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));",
                "}",
                "int main() { std::cout << *build<std::string>(3, 'x') << \"\\n\"; }",
            ], "The template header comes before the function, and `std::forward<Args>(args)...` expands once per argument.", expect="xxx"),
        ],
        hook=hook(
            "A courier who repacks every parcel loses the \"fragile\" sticker. A perfect courier hands each parcel over exactly as received: the fragile ones stay fragile (rvalues), the ordinary ones stay ordinary (lvalues). `std::forward<T>` is that courier.",
            "Forwarding reference in, std::forward<T> out, and only on the last use.",
        ),
    ),
    # ------------------------------------------------------------------ smart pointers
    topic(
        "cpp-mod-smart-pointers", "Smart pointers: unique_ptr, shared_ptr, weak_ptr", "core", 3, 5, 25,
        covers=[
            "unique_ptr: single owner, move-only, zero overhead",
            "make_unique and make_shared",
            "shared_ptr reference counting and its control block",
            "weak_ptr to break cycles",
            "Custom deleters",
            "When raw pointers are still fine (non-owning)",
            "Thread safety of the reference count",
            "enable_shared_from_this and the two-control-block bug",
        ],
        brief=md("""
            - A smart pointer **owns** a heap object and deletes it in its destructor (RAII). No `delete` in your code.
            - `std::unique_ptr<T>`: exactly one owner. It can be **moved, not copied**, and with the default deleter it costs the same as a raw pointer.
            - `std::shared_ptr<T>`: shared ownership through a **reference count** in a separate **control block**. The object dies when the last `shared_ptr` goes.
            - `std::weak_ptr<T>` watches a shared object without owning it. Use it to **break cycles**; call `lock()` to get a `shared_ptr` or null.
            - Create with `std::make_unique<T>(args)` / `std::make_shared<T>(args)`: no naked `new`, and `make_shared` uses one allocation.
            - Custom deleters let a `unique_ptr` close a `FILE*` or a socket.
            - Raw pointers and references are still right for **non-owning** access.
            - The count is updated atomically; the pointed-to object is not protected.
            - **Trap:** building two `shared_ptr`s from the same raw pointer gives two control blocks and a double delete.
        """),
        deep=md("""
            ### unique_ptr: the default
            ```cpp
            auto p = std::make_unique<Order>(101, 250);   // owns one Order
            auto q = std::move(p);                        // ownership moves; p is now null
            // auto r = q;                                // compile error: copying is deleted
            ```
            `unique_ptr` is move-only, so the type system enforces one owner. With the default deleter it holds just one pointer, and `*q` or `q->` compile to a plain dereference. Return it from factories, store it in containers (`std::vector<std::unique_ptr<Shape>>`), and pass it by value to a function that should take ownership. `std::unique_ptr<T[]>` exists for arrays, though `std::vector` is usually better.

            ### shared_ptr and the control block
            ```cpp
            auto a = std::make_shared<Ticket>("PNR4521");
            auto b = a;                         // count 2
            {
                auto c = a;                     // count 3
            }                                   // count 2
            ```
            A `shared_ptr` holds two pointers: one to the object and one to a **control block** that stores the strong count, the weak count and the deleter. `make_shared` puts the object and the control block in one allocation (faster, better locality); `shared_ptr<T>(new T)` needs two. The flip side: with `make_shared` the object's memory can't be returned until the last `weak_ptr` is gone too, because they share a block.

            Copying a `shared_ptr` does an **atomic** increment, which is far more expensive than copying a raw pointer on a hot path. Pass `const T&` or `T*` to functions that only use the object; pass `shared_ptr` by value only when the function keeps a share.

            ### weak_ptr and cycles
            Two objects that hold `shared_ptr`s to each other never reach count zero, so neither is freed:

            ```cpp
            struct Node {
                std::shared_ptr<Node> next;
                std::weak_ptr<Node> prev;     // back link doesn't own
            };
            ```
            Make one direction weak (child to parent, observer to subject, cache to entry). Use it with `if (auto sp = w.lock()) { ... }`; `lock()` returns null once the object is gone, and `expired()` tells you without locking.

            ### Custom deleters
            ```cpp
            auto close_file = [](std::FILE* f) { if (f) std::fclose(f); };
            std::unique_ptr<std::FILE, decltype(close_file)> f(std::fopen("log.txt", "w"), close_file);
            ```
            A stateless lambda deleter adds no size to `unique_ptr`. For `shared_ptr` the deleter lives in the control block, so it isn't part of the type: `shared_ptr<FILE>` works with any deleter.

            ### Raw pointers are fine when they don't own
            Modern style is: owning means smart pointer, non-owning means `T*` or `T&`. A function `void draw(const Shape& s)` or an observer `Shape* selected` doesn't care how the object is owned. What's banned is a raw pointer that someone must remember to `delete`.

            ### Thread safety
            The reference count is atomic, so different threads may copy and destroy their own `shared_ptr`s to the same object safely. That's all. The object itself needs its own locking, and one `shared_ptr` *variable* written by one thread while another reads it is a data race (C++20 has `std::atomic<std::shared_ptr<T>>` for that).

            ### The double control block bug
            ```cpp
            Ticket* raw = new Ticket("X");
            std::shared_ptr<Ticket> s1(raw);
            std::shared_ptr<Ticket> s2(raw);    // second control block: double delete later
            ```
            The same happens with `std::shared_ptr<Self>(this)` inside a member function. Inherit from `std::enable_shared_from_this<Self>` and call `shared_from_this()`, which finds the existing control block (it throws `std::bad_weak_ptr` if no `shared_ptr` owns the object yet).

            Use it when: an object lives on the heap. Pick `unique_ptr` first; reach for `shared_ptr` only when ownership truly is shared, such as a cache entry held by several sessions.
        """),
        interview=[
            card("unique_ptr vs shared_ptr: when do you use which?",
                 "`unique_ptr` by default: one owner, move-only, no overhead. `shared_ptr` only when several parts of the program must keep the object alive and none of them is the clear owner; it costs a control block and atomic count updates.",
                 twists=["Can you convert a `unique_ptr` into a `shared_ptr`? The other way?",
                         "A factory returns `shared_ptr<Widget>`. Why might `unique_ptr` be a better return type?"]),
            card("What's in a `shared_ptr`'s control block, and why prefer `make_shared`?",
                 "The strong count, the weak count, the deleter and allocator (and the object itself with `make_shared`). `make_shared` does one allocation instead of two and can't leak between `new` and the `shared_ptr` constructor.",
                 twists=["When can `make_shared` keep memory alive longer than `shared_ptr<T>(new T)`?"]),
            card("How does `weak_ptr` break a reference cycle?",
                 "It points at the control block without adding to the strong count, so the cycle no longer keeps the count above zero. You call `lock()` to get a temporary `shared_ptr`, which is null if the object is gone.",
                 twists=["Parent holds `shared_ptr<Child>`, child holds `shared_ptr<Parent>`. What happens at the end of main?"]),
            card("Is `shared_ptr` thread-safe?",
                 "Its reference counting is: copies in different threads update the count atomically. Access to the pointed-to object isn't synchronised, and reading and writing the same `shared_ptr` object from two threads is a data race.",
                 twists=["Two threads each call `p->balance += 10` through their own `shared_ptr` copies. Is that safe?"], trap=True),
            card("What goes wrong with `std::shared_ptr<T>(this)`?",
                 "It creates a new control block unrelated to the one already owning the object, so the object gets deleted twice. Use `enable_shared_from_this` and `shared_from_this()`.",
                 twists=["Why does `shared_from_this()` throw if called inside the constructor?"], trap=True),
            card("How big is a `unique_ptr<int>` compared with an `int*`?",
                 "The same size with the default or any stateless deleter, and dereferencing costs the same. A stateful deleter (a function pointer, a capturing lambda) adds its size.",
                 twists=["Why is a `shared_ptr` usually twice the size of a raw pointer?"]),
        ],
        checks=[
            predict("""
                auto a = std::make_shared<int>(5);
                auto b = a;
                {
                    auto c = a;
                    std::cout << a.use_count() << " ";
                }
                std::cout << a.use_count() << "\\n";
                """, ["3 2", "3 3", "1 1", "2 1"], 0,
                    "Three owners inside the block; `c` is destroyed at the closing brace, leaving two."),
            predict("""
                auto p = std::make_unique<int>(7);
                auto q = p;
                std::cout << *q << "\\n";
                """, ["Error: CompileError", "7", "Error: RuntimeError", "0"], 0,
                    "`unique_ptr`'s copy constructor is deleted. Write `auto q = std::move(p);` to transfer ownership."),
            predict("""
                auto p = std::make_unique<int>(7);
                auto q = std::move(p);
                std::cout << (p == nullptr) << " " << *q << "\\n";
                """, ["1 7", "0 7", "1 0", "Error: CompileError"], 0,
                    "A moved-from `unique_ptr` is guaranteed to be null; `q` owns the int now."),
            fill("Fill in the type of the back link so both nodes are destroyed (prints `A B end`).", """
                #include <iostream>
                #include <memory>
                #include <string>
                struct Node {
                    std::string name;
                    std::shared_ptr<Node> next;
                    std::____<Node> prev;
                    explicit Node(std::string n) : name(std::move(n)) {}
                    ~Node() { std::cout << name << " "; }
                };
                int main() {
                    {
                        auto a = std::make_shared<Node>("A");
                        auto b = std::make_shared<Node>("B");
                        a->next = b;
                        b->prev = a;
                    }
                    std::cout << "end\\n";
                }
                """, ["weak_ptr", "shared_ptr", "unique_ptr"], 0,
                 "With `shared_ptr` both ways the cycle keeps both counts at 1 and nothing is destroyed. `unique_ptr` can't be assigned from a `shared_ptr`. `weak_ptr` doesn't own, so A dies, then B.", expect="A B end"),
            predict("""
                std::weak_ptr<int> w;
                {
                    auto s = std::make_shared<int>(42);
                    w = s;
                    std::cout << *w.lock() << " ";
                }
                std::cout << w.expired() << " " << (w.lock() == nullptr) << "\\n";
                """, ["42 1 1", "42 0 0", "42 1 0", "Error: RuntimeError"], 0,
                    "When `s` dies the count hits zero and the int is freed. The weak pointer notices: `expired()` is true and `lock()` gives null."),
            predict("""
                #include <iostream>
                #include <memory>
                int main() {
                    auto del = [](int* p) { std::cout << "free " << *p << "\\n"; delete p; };
                    {
                        std::unique_ptr<int, decltype(del)> p(new int(7), del);
                        std::cout << "using " << *p << "\\n";
                    }
                    std::cout << "done\\n";
                }
                """, ["using 7\nfree 7\ndone", "using 7\ndone\nfree 7", "free 7\nusing 7\ndone", "using 7\ndone"], 0,
                    "The custom deleter runs when `p` leaves its scope, before `done` is printed."),
            review("An AI wrote this to share one config between two services. What's the bug?", """
                Config* cfg = new Config(load("app.toml"));
                std::shared_ptr<Config> for_api(cfg);
                std::shared_ptr<Config> for_worker(cfg);
                """, ["Lines 2-3: two separate control blocks own the same object, so it's deleted twice",
                      "Line 1: `new` can't be used with shared_ptr", "Line 3: shared_ptr can't be constructed from a raw pointer",
                      "Nothing is wrong"], 0,
                     "Each constructor from a raw pointer starts a new count. Make one `shared_ptr` (ideally with `make_shared`) and copy it."),
            review("An AI wrote this pricing function, called millions of times per second in a trading engine. What's the main problem?", """
                double mid_price(std::shared_ptr<OrderBook> book) {
                    return (book->best_bid() + book->best_ask()) / 2.0;
                }
                """, ["Line 1: taking shared_ptr by value does an atomic increment and decrement every call; take `const OrderBook&`",
                      "Line 2: `->` on a shared_ptr is slower than on a raw pointer", "Line 2: integer division loses precision",
                      "Nothing is wrong"], 0,
                     "The function doesn't keep a share, so it shouldn't touch the count. Atomic operations on a contended cache line are expensive."),
            concept("Which statement about `shared_ptr` and threads is true?",
                    ["Copies in different threads update the count safely, but the object itself is not protected",
                     "Every access through a shared_ptr is protected by an internal mutex",
                     "shared_ptr may never be used from more than one thread",
                     "The reference count is not atomic, so copies need a lock"], 0,
                    "Only the control block's counts are atomic. Data races on the object, or on one shared_ptr variable, are still yours to prevent."),
            scenario("A `Session` object registers a callback with a timer, passing `std::shared_ptr<Session>(this)` so the timer keeps it alive. The program crashes when the session ends. What's the fix?",
                     ["Inherit `std::enable_shared_from_this<Session>` and pass `shared_from_this()`",
                      "Pass `this` as a raw pointer and delete it in the timer", "Wrap `this` in a `unique_ptr` instead",
                      "Increase the reference count manually"], 0,
                     "`shared_ptr(this)` starts a second control block, so the session gets deleted twice. `shared_from_this()` shares the existing block."),
            concept("A function only reads a `Widget` and doesn't keep it. Which parameter type is best?",
                    ["`const Widget&`", "`std::shared_ptr<Widget>`", "`std::unique_ptr<Widget>`", "`std::shared_ptr<Widget>&&`"], 0,
                    "Ownership doesn't concern this function. A const reference works with any caller, whatever smart pointer they use."),
            order("Put the lines in order to transfer ownership and print `owned 1`.", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    auto p = std::make_unique<int>(9);",
                "    std::unique_ptr<int> q = std::move(p);",
                "    std::cout << (q ? \"owned \" : \"empty \") << (p == nullptr) << \"\\n\";",
                "}",
            ], "Create the owner, move it into `q`, then check both: `q` owns, `p` is null.", expect="owned 1"),
        ],
        hook=hook(
            "A `unique_ptr` is a house key with no copies: hand it over and you no longer have it. A `shared_ptr` is a flat where each flatmate has a key and the last one out locks up. A `weak_ptr` is the neighbour's phone number: you can check if anyone's home, but you can't keep the flat.",
            "unique_ptr first, shared_ptr only for real sharing, weak_ptr for back links.",
        ),
    ),
    # ------------------------------------------------------------------ lambdas
    topic(
        "cpp-mod-lambdas", "Lambdas and std::function", "core", 3, 5, 25,
        covers=[
            "Lambda syntax and captures by value and by reference",
            "Init captures (C++14) and moving into a lambda",
            "Capturing this and the dangling capture trap",
            "mutable lambdas and generic lambdas (auto parameters)",
            "Immediately invoked lambdas",
            "std::function cost vs templates",
            "Lambdas with STL algorithms",
        ],
        brief=md("""
            - `[captures](params) -> ret { body }` creates a **closure object**: an unnamed class with an `operator()`.
            - `[x]` copies `x` when the lambda is **created**; `[&x]` refers to the live `x`. `[=]` and `[&]` capture whatever is used.
            - **Init captures** make new members: `[n = 0]`, `[buf = std::move(buf)]`.
            - By-value captures are `const` inside the body unless the lambda is `mutable`.
            - `auto` parameters make a **generic lambda**: `[](auto a, auto b) { return a < b; }`.
            - `[this]` captures a pointer, not a copy of the object; `[*this]` (C++17) copies it.
            - An **immediately invoked** lambda initialises a `const` with complex logic: `const int n = [&] { ... }();`.
            - `std::function` can hold any callable but adds type erasure, a possible heap allocation and an indirect call. Templates or `auto` keep the lambda inlinable.
            - **Trap:** returning or storing a lambda that captured locals by reference leaves it dangling.
        """),
        deep=md("""
            ### What a lambda is
            ```cpp
            int fee = 20;
            auto with_fee = [fee](int amount) { return amount + fee; };
            std::cout << with_fee(500);          // 520
            ```
            The compiler turns this into roughly `struct __L { int fee; int operator()(int amount) const { return amount + fee; } };` and constructs one object. So a capture is a **data member**, captured at the moment the lambda is created, and a call is an ordinary (usually inlined) member function call.

            ### Captures
            - `[fee]` copies; later changes to `fee` aren't seen.
            - `[&fee]` stores a reference; the lambda sees changes and must not outlive `fee`.
            - `[=]` / `[&]` capture by default every local the body uses. Being explicit is easier to review.
            - **Init capture** (C++14): `[total = 0LL]`, `[name = std::string("Ravi")]`, `[p = std::move(ptr)]`. It's the only way to move a move-only object such as a `unique_ptr` into a lambda.
            - Globals and `static` locals aren't captured; they're used directly.

            ### mutable
            `operator()` is `const` by default, so copies can't be modified. `mutable` removes the const:

            ```cpp
            auto next_token = [n = 0]() mutable { return ++n; };
            next_token(); next_token();
            std::cout << next_token();           // 3
            auto copy = next_token;              // copies the closure, including n == 3
            ```
            Each copy of the closure has its own state. Passing a stateful lambda by value to an algorithm means the algorithm's copy changes, not yours.

            ### Capturing this
            In a member function, `[this]` captures the object's address. If the lambda runs after the object is destroyed (a callback, a thread, a timer), it reads freed memory. Options: `[*this]` copies the whole object (C++17), or capture a `shared_ptr` from `shared_from_this()` to keep the object alive. Implicitly capturing `this` through `[=]` is deprecated in C++20; write `[=, this]` so it's visible.

            ### The dangling capture
            ```cpp
            std::function<int()> make_counter() {
                int count = 0;
                return [&count] { return ++count; };   // count dies when the function returns
            }
            ```
            This compiles and may even appear to work. Capture by value (`[count]() mutable`) or use an init capture.

            ### Generic lambdas and templated lambdas
            `[](auto x) { ... }` is a template `operator()`. C++20 also allows explicit template parameters: `[]<class T>(const std::vector<T>& v) { return v.size(); }`. A lambda with no captures converts to a plain function pointer, which is how you pass one to a C API.

            ### Immediately invoked lambdas
            ```cpp
            const int berth_limit = [&] {
                if (coach == "SL") return 72;
                if (coach == "3A") return 64;
                return 48;
            }();
            ```
            The variable stays `const` even though its value needs branches.

            ### std::function vs templates
            Every lambda has its own unique type. `std::function<int(int)>` can store any callable with that signature by **type erasure**: it hides the real type behind an indirect call, and it may allocate on the heap if the closure is too big for its small internal buffer. That cost blocks inlining. So:
            - take callables as a template parameter or `auto` (`void for_each_trade(auto&& f)`) when the call is on a hot path,
            - use `std::function` when you must store callables of different types in one place, such as a map of event handlers.
            Calling an empty `std::function` throws `std::bad_function_call`. C++23 adds `std::move_only_function` for move-only captures.

            ### With STL algorithms
            ```cpp
            std::vector<std::pair<std::string, int>> runs{{"Rohit", 45}, {"Virat", 82}, {"Gill", 45}};
            std::sort(runs.begin(), runs.end(), [](const auto& a, const auto& b) {
                if (a.second != b.second) return a.second > b.second;   // most runs first
                return a.first < b.first;                                 // then by name
            });
            // Virat 82, Gill 45, Rohit 45
            ```
            Comparators must be a strict weak ordering: use `<` or `>`, never `<=`, or `std::sort` can crash.

            Use it when: an algorithm, a callback or a one-off computation needs a small piece of behaviour right where it's used.
        """),
        interview=[
            card("What does the compiler generate for a lambda?",
                 "A unique unnamed class (the closure type) with the captures as data members and an `operator()` that is `const` unless the lambda is `mutable`. The lambda expression creates one object of that class.",
                 twists=["Why can two lambdas with identical code not be assigned to each other?",
                         "Why does a capture-less lambda convert to a function pointer but a capturing one doesn't?"]),
            card("Capture by value vs by reference: when is each captured?",
                 "Both are set up when the lambda is created. By value takes a copy at that moment; by reference stores a reference, so the lambda sees later changes and dangles if the variable dies first.",
                 twists=["`int x = 1; auto f = [x] { return x; }; x = 5;` What does `f()` return?"], trap=True),
            card("Why is `std::function` slower than passing a lambda to a template?",
                 "`std::function` erases the type: it calls through an indirection that usually can't be inlined and may heap-allocate large closures. A template sees the exact closure type, so the call is inlined like a normal function.",
                 twists=["When is `std::function` still the right tool?"]),
            card("How do you move a `unique_ptr` into a lambda?",
                 "Use an init capture: `[p = std::move(ptr)] { use(*p); }`. The lambda then becomes move-only, so it can't be stored in `std::function` (use C++23 `std::move_only_function`).",
                 twists=["Why does storing that lambda in `std::function<void()>` fail to compile?"]),
            card("What is the danger of `[this]` in a callback?",
                 "It captures only a pointer. If the object is destroyed before the callback runs, the lambda uses a dangling pointer. Capture `[*this]` for a copy or a `shared_ptr` from `shared_from_this()` to extend the lifetime.",
                 twists=["Does `[=]` inside a member function copy the object?"], trap=True),
        ],
        checks=[
            predict("""
                int x = 1;
                auto by_value = [x] { return x; };
                auto by_ref = [&x] { return x; };
                x = 5;
                std::cout << by_value() << by_ref() << "\\n";
                """, ["15", "55", "11", "51"], 0,
                    "The by-value lambda copied `x` (1) when it was created; the by-reference one reads the current 5."),
            predict("""
                int c = 0;
                auto f = [c]() mutable { return ++c; };
                f();
                f();
                std::cout << f() << " " << c << "\\n";
                """, ["3 0", "3 3", "1 0", "Error: CompileError"], 0,
                    "`mutable` lets the closure change its own copy of `c`. The outer `c` is untouched."),
            predict("""
                int c = 0;
                auto f = [c]() { return ++c; };
                std::cout << f() << "\\n";
                """, ["Error: CompileError", "1", "0", "Error: RuntimeError"], 0,
                    "Without `mutable`, `operator()` is const, so the copied `c` can't be incremented."),
            predict("""
                auto counter = [n = 0]() mutable { return ++n; };
                auto copy = counter;
                counter();
                counter();
                std::cout << counter() << " " << copy() << "\\n";
                """, ["3 1", "3 4", "1 1", "3 3"], 0,
                    "`copy` was made while `n` was 0, and each closure has its own `n`."),
            predict("""
                auto add = [](auto a, auto b) { return a + b; };
                std::cout << add(2, 3) << " " << add(std::string("chai"), "wala") << " " << add(1.5, 1) << "\\n";
                """, ["5 chaiwala 2.5", "5 chaiwala 2", "Error: CompileError", "5 chai 2.5"], 0,
                    "A generic lambda is a template `operator()`: each call instantiates it for the argument types."),
            fill("Fill in the comparator so the scores come out highest first (prints `82 45 12`).", """
                std::vector<int> runs{45, 12, 82};
                std::sort(runs.begin(), runs.end(), ____);
                for (int r : runs) std::cout << r << " ";
                std::cout << "\\n";
                """, ["[](int a, int b) { return a > b; }", "[](int a, int b) { return a < b; }", "[](int a, int b) { return b < b; }"], 0,
                 "`std::sort` puts `a` before `b` when the comparator is true, so `a > b` sorts descending. A comparator that's always false leaves the order unspecified.", expect="82 45 12"),
            review("An AI wrote this counter factory. What's wrong?", """
                std::function<int()> make_counter() {
                    int count = 0;
                    return [&count] { return ++count; };
                }
                """, ["Line 3: the lambda captures `count` by reference, but `count` dies when the function returns",
                      "Line 1: a lambda can't be returned as std::function", "Line 3: `++count` needs `mutable`",
                      "Nothing is wrong"], 0,
                     "Calling the returned counter uses a dead local: undefined behaviour. Use `[count]() mutable { return ++count; }`."),
            review("An AI wrote this in a `Downloader` member function. Users report crashes after closing the window. Why?", """
                void Downloader::start() {
                    pool_.submit([this] {
                        auto data = fetch(url_);
                        on_done(data);
                    });
                }
                """, ["Line 2: `[this]` captures only a pointer; if the Downloader is destroyed first, the task uses freed memory",
                      "Line 2: lambdas can't be passed to a thread pool", "Line 3: `url_` must be captured explicitly by value",
                      "Nothing is wrong"], 0,
                     "Keep the object alive with `[self = shared_from_this()]` or copy what the task needs (`[url = url_]`)."),
            concept("Why can passing a lambda to a template be faster than passing it as `std::function`?",
                    ["The template knows the exact closure type, so the call can be inlined",
                     "Templates run lambdas on another thread", "std::function copies the arguments twice",
                     "std::function is checked for null on every call and that's all"], 0,
                    "Type erasure hides the type behind an indirect call (and possibly a heap allocation). A template keeps the real type visible to the optimiser."),
            scenario("You need a map from event names (\"payment_ok\", \"refund\") to handlers written as different lambdas. What do you store?",
                     ["`std::map<std::string, std::function<void(const Event&)>>`", "`std::map<std::string, auto>`",
                      "`std::map<std::string, decltype([]{})>`", "Raw `void*` pointers to each lambda"], 0,
                     "Each lambda has its own type, so a container of different ones needs type erasure. This is exactly the job of `std::function`."),
            predict("""
                std::string coach = "3A";
                const int berths = [&] {
                    if (coach == "SL") return 72;
                    if (coach == "3A") return 64;
                    return 48;
                }();
                std::cout << berths << "\\n";
                """, ["64", "72", "48", "Error: CompileError"], 0,
                    "The lambda runs immediately (note the `()` after the body) and its result initialises the const."),
            order("Put the lines in order so the program prints `2` (the number of UPI payments over 500).", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    std::vector<int> upi{120, 650, 900, 499};",
                "    int limit = 500;",
                "    auto over = [limit](int amt) { return amt > limit; };",
                "    std::cout << std::count_if(upi.begin(), upi.end(), over) << \"\\n\";",
                "}",
            ], "The lambda must be created after `limit` exists, and used after it's created.", expect="2"),
        ],
        hook=hook(
            "A lambda is a lunchbox packed in the morning. `[x]` packs a copy of today's food: it stays the same even if the kitchen changes. `[&x]` packs a note saying \"the fridge at home\": fine at lunch, useless if the house is gone.",
            "Captures are packed when the lambda is made; by-reference captures must not outlive what they point to.",
        ),
    ),
    # ------------------------------------------------------------------ auto and deduction
    topic(
        "cpp-mod-auto", "auto, decltype and type deduction", "interview", 3, 5, 22,
        covers=[
            "auto deduction rules: dropping references and top-level const",
            "auto&, const auto& and auto&& to keep references",
            "decltype and decltype(auto)",
            "Structured bindings",
            "Trailing return types",
            "CTAD (class template argument deduction)",
            "When auto hides bugs",
        ],
        brief=md("""
            - `auto x = expr;` deduces like a template parameter taken by value: **references and top-level `const` are dropped**. `auto a = r;` copies even if `r` is `const int&`.
            - Keep them with `auto&`, `const auto&`, or `auto&&` (binds to anything).
            - `decltype(name)` gives the declared type; `decltype((name))` with extra parentheses gives a reference (`int&`).
            - `decltype(auto)` deduces exactly the type of the expression, references included. Useful for forwarding return values.
            - **Structured bindings:** `auto [key, value] = pair;` and `for (const auto& [name, marks] : results)`.
            - **Trailing return types:** `auto f(A a, B b) -> decltype(a + b)`.
            - **CTAD** (C++17): `std::vector v{1, 2, 3};` deduces `vector<int>`; `std::pair p{1, 2.5};` deduces `pair<int, double>`.
            - **Trap:** `auto total = 0;` is an `int`, so summing `long long` amounts into it truncates.
        """),
        deep=md("""
            ### The auto rules
            `auto` uses the same rules as deducing `T` in `template <class T> void f(T param)`:

            ```cpp
            int x = 1;
            const int cx = 2;
            const int& rx = x;

            auto a = cx;        // int        (top-level const dropped)
            auto b = rx;        // int        (reference and const dropped: a copy)
            auto& c = rx;       // const int& (const kept because c is a reference)
            const auto& d = x;  // const int&
            auto&& e = x;       // int&       (forwarding: lvalue gives a reference)
            auto&& f = 42;      // int&&
            auto p = &cx;       // const int* (the const is not top-level here, so it stays)
            ```
            The everyday consequence: `for (auto s : names)` copies every string. Write `for (const auto& s : names)` to read and `for (auto& s : names)` to modify.

            ### decltype
            `decltype(e)` asks "what type is this?" without evaluating `e`:
            - For a plain name, it's the declared type: `decltype(x)` is `int`, `decltype(rx)` is `const int&`.
            - For any other expression it adds `&` if the expression is an lvalue: `decltype((x))` is `int&`, `decltype(x + 1)` is `int`.

            `decltype(auto)` applies those rules to the initialiser or return expression. It's used for functions that must return exactly what they forward:

            ```cpp
            decltype(auto) at(std::vector<int>& v, std::size_t i) { return v[i]; }   // returns int&
            at(v, 0) = 9;                                                            // writes into v
            ```
            Danger: `decltype(auto) f() { int x = 5; return (x); }` returns `int&` to a dead local because of the parentheses.

            ### Structured bindings
            ```cpp
            std::map<std::string, int> menu{{"chai", 10}, {"samosa", 15}};
            for (const auto& [item, price] : menu)
                std::cout << item << "=" << price << " ";      // chai=10 samosa=15

            auto [quot, rem] = std::pair{17 / 5, 17 % 5};      // 3 and 2
            ```
            They work on arrays, tuple-like types (`pair`, `tuple`, `array`) and structs with public members. The qualifiers apply to a hidden whole object: `auto [a, b] = p;` copies `p`, `auto& [a, b] = p;` refers into it. Before C++20, structured bindings couldn't be captured by lambdas; C++20 allows it.

            ### Trailing return types
            `auto add(A a, B b) -> decltype(a + b)` lets the return type mention the parameters. Since C++14 you can often just write `auto add(A a, B b)` and let the body decide, but the trailing form is still used for lambdas with an explicit return type and in SFINAE-style code.

            ### CTAD
            Since C++17 class templates deduce their arguments from constructor calls: `std::pair p{1, 2.5}`, `std::lock_guard lock(mtx)`, `std::array a{1, 2, 3}`. One surprise: `std::vector w{v};` where `v` is a `vector<int>` makes a **copy** (`vector<int>`), not a vector containing one vector. Deduction guides let a library control how CTAD works for its type.

            ### When auto hides bugs
            - **Wrong literal type:** `auto sum = 0;` is `int`. Use `0LL` or name the type.
            - **Unsigned surprises:** `auto gap = a.size() - b.size();` is `size_t`; if `b` is longer it wraps to a huge number.
            - **Proxies:** `auto bit = flags[3];` for `vector<bool>` is a proxy that refers into the vector, and `auto row = matrix_expression;` in libraries like Eigen can hold references to temporaries.
            - **Accidental copies:** `auto` drops references, so `auto cfg = get_config();` copies if it returns `const Config&`.

            Good rule: `auto` when the type is obvious from the right-hand side or unspeakable (lambdas, iterators), a named type when the exact type is the point (money, sizes, counters).

            Use it when: declaring iterators, lambdas, results of `make_unique`, or loop variables; write the type out when its width or signedness matters.
        """),
        interview=[
            card("What type does `auto` deduce from a `const int&`?",
                 "`int`: `auto` drops references and top-level const, so you get a copy. Use `const auto&` to keep the reference.",
                 twists=["`for (auto s : names)` over a vector of long strings is slow. Why?",
                         "What's the type of `auto p = &cx;` when `cx` is `const int`?"], trap=True),
            card("What's the difference between `decltype(x)` and `decltype((x))`?",
                 "For a plain variable name, `decltype` gives its declared type (`int`). With extra parentheses it's treated as an lvalue expression and gives `int&`.",
                 twists=["Why can `return (x);` in a `decltype(auto)` function be a bug?"], trap=True),
            card("When would you use `decltype(auto)`?",
                 "When a function must return exactly the type of an expression, reference or not, usually a wrapper that forwards another function's result or an element accessor.",
                 twists=["`auto get(std::vector<int>& v) { return v[0]; }`. Can callers write `get(v) = 5`?"]),
            card("What does CTAD deduce for `std::vector w{v};` if `v` is `std::vector<int>`?",
                 "`std::vector<int>`, a copy of `v`. The copy deduction candidate is preferred over making a vector of vectors.",
                 twists=["How do you make a `vector<vector<int>>` holding `v` with CTAD? (`std::vector<std::vector<int>> w{v};` or `std::vector w{v, v}`.)"], trap=True),
            card("How do structured bindings work under the hood?",
                 "The compiler creates one hidden variable from the initialiser (with the `auto`, `auto&` or `const auto&` you wrote) and the names refer to its members or `get<i>` results. So `auto [a, b] = p;` copies `p` once and `auto& [a, b] = p;` aliases it.",
                 twists=["Can you modify a map's key through `for (auto& [k, v] : m)`?"]),
        ],
        checks=[
            predict("""
                int x = 1;
                int& r = x;
                auto a = r;
                a = 5;
                auto& b = r;
                b = 7;
                std::cout << x << " " << a << "\\n";
                """, ["7 5", "5 5", "7 7", "1 5"], 0,
                    "`auto a = r` drops the reference and copies; `auto& b = r` keeps it, so writing through `b` changes `x`."),
            predict("""
                int x = 0;
                std::cout << std::is_same_v<decltype(x), int> << std::is_same_v<decltype((x)), int&> << "\\n";
                """, ["11", "10", "01", "00"], 0,
                    "A bare name gives the declared type; parentheses make it an lvalue expression, which gives `int&`."),
            predict("""
                std::map<std::string, int> menu{{"samosa", 15}, {"chai", 10}};
                for (const auto& [item, price] : menu) std::cout << item << "=" << price << " ";
                std::cout << "\\n";
                """, ["chai=10 samosa=15", "samosa=15 chai=10", "Error: CompileError", "item=chai price=10"], 0,
                    "`std::map` iterates in key order, and the bindings name the pair's `first` and `second`."),
            predict("""
                std::pair<int, int> p{1, 2};
                auto [a, b] = p;
                a = 9;
                auto& [c, d] = p;
                d = 8;
                std::cout << p.first << p.second << "\\n";
                """, ["18", "98", "12", "92"], 0,
                    "`auto [a, b]` binds to a copy of `p`; `auto& [c, d]` binds to `p` itself."),
            predict("""
                std::vector v{1, 2, 3};
                std::vector w{v};
                std::cout << w.size() << "\\n";
                """, ["3", "1", "Error: CompileError", "0"], 0,
                    "CTAD prefers the copy: `w` is a `vector<int>` copy of `v`, not a vector holding one vector."),
            fill("Fill in the return type so `at(v, 0) = 9;` writes into the vector (prints `9`).", """
                #include <iostream>
                #include <vector>
                ____ at(std::vector<int>& v, std::size_t i) { return v[i]; }
                int main() {
                    std::vector<int> v{1, 2, 3};
                    at(v, 0) = 9;
                    std::cout << v[0] << "\\n";
                }
                """, ["decltype(auto)", "auto", "int"], 0,
                 "`v[i]` is an `int&`; `decltype(auto)` keeps it. Plain `auto` or `int` returns a temporary, and assigning to it doesn't compile.", expect="9"),
            review("An AI wrote this to total a day's UPI transactions, in paise. Big days give wrong totals. Why?", """
                long long day_total(const std::vector<long long>& txns) {
                    auto total = 0;
                    for (auto t : txns) total += t;
                    return total;
                }
                """, ["Line 2: `auto total = 0` makes an int, so large totals don't fit",
                      "Line 3: `auto t` should be `auto& t`, so values are lost", "Line 4: returning an int as long long overflows",
                      "Nothing is wrong"], 0,
                     "`0` is an `int` literal. Each `+=` converts the result back to `int`. Write `long long total = 0;` or `auto total = 0LL;`."),
            review("An AI wrote this helper. What's wrong?", """
                decltype(auto) best_score() {
                    int best = 97;
                    return (best);
                }
                """, ["Line 3: the parentheses make the return type `int&` to a local that dies",
                      "Line 1: decltype(auto) can't be used as a return type", "Line 3: should use std::move(best)",
                      "Nothing is wrong"], 0,
                     "`decltype((best))` is `int&`, so the function returns a dangling reference. Drop the parentheses or return `int`."),
            scenario("A report shows a negative balance difference as 18446744073709551611. The code is `auto diff = paid.size() - due.size();`. What's going on?",
                     ["`size()` is unsigned, so `auto` made `diff` a size_t and the negative result wrapped",
                      "auto always deduces unsigned types", "The vectors are corrupted", "The output stream formats negative numbers wrongly"], 0,
                     "`auto` faithfully copies the unsigned type. Convert first: `auto diff = std::ssize(paid) - std::ssize(due);` (C++20)."),
            concept("Which declaration does NOT copy the string returned by `const std::string& name()`?",
                    ["`const auto& n = name();`", "`auto n = name();`", "`std::string n = name();`", "`auto n{name()};`"], 0,
                    "Plain `auto` drops the reference and makes a copy. `const auto&` binds to the returned reference."),
            concept("What does a trailing return type let you do?",
                    ["Name the return type in terms of the parameters, e.g. `-> decltype(a + b)`",
                     "Return two values at once", "Skip writing a return statement", "Make the function constexpr"], 0,
                    "Parameters are in scope after the parameter list, so the return type can depend on them."),
            order("Put the lines in order so it prints `Asha 91`.", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    std::pair p{std::string(\"Asha\"), 91};",
                "    auto& [name, marks] = p;",
                "    std::cout << name << \" \" << marks << \"\\n\";",
                "}",
            ], "CTAD deduces the pair type, the structured binding names its parts, then they're printed.", expect="Asha 91"),
        ],
        hook=hook(
            "`auto` is a photocopier at the office door: whatever you hand it, you get a fresh copy, without the \"original, handle with care\" stamp. If you want the original, you must ask for a reference with `auto&`.",
            "auto copies and drops const and &; add & when you mean the original.",
        ),
    ),
    # ------------------------------------------------------------------ vocabulary types
    topic(
        "cpp-mod-vocabulary", "optional, variant, any, tuple", "interview", 3, 5, 25,
        covers=[
            "std::optional for \"maybe a value\"",
            "std::variant and std::visit as type-safe unions",
            "std::any and its cost",
            "std::pair and std::tuple, std::tie",
            "std::expected (C++23) for errors as values",
            "Choosing between them",
        ],
        brief=md("""
            - `std::optional<T>` holds a `T` or nothing: a clear return type for "not found". Use `has_value()`, `*opt`, `value_or(x)`. `value()` on an empty one throws `std::bad_optional_access`.
            - `std::variant<A, B, C>` holds exactly one of its types and remembers which (`index()`). Read it with `std::visit` or `std::get_if`; a wrong `std::get` throws `std::bad_variant_access`.
            - `std::any` holds a value of any copyable type. It needs an exact `any_cast` and may allocate: rarely the right tool.
            - `std::pair` and `std::tuple` group values without naming them. Unpack with structured bindings; `std::tie(a, b) = ...` assigns to existing variables, and tuples compare lexicographically.
            - `std::expected<T, E>` (C++23) holds a result or an error, so failures are returned, not thrown.
            - **Trap:** `if (opt)` on a `std::optional<bool>` asks "is there a value?", not "is it true?".
        """),
        deep=md("""
            ### optional: maybe a value
            ```cpp
            std::optional<int> seat_for(int pnr) {
                if (pnr == 4521) return 17;
                return std::nullopt;
            }
            auto s = seat_for(99);
            std::cout << s.value_or(-1);           // -1
            if (auto t = seat_for(4521)) std::cout << *t;   // 17
            ```
            It stores the value inline (no heap), plus a flag, so `sizeof(optional<T>)` is about `sizeof(T)` plus alignment. `*opt` on an empty optional is undefined behaviour; `opt.value()` checks and throws. Compared with sentinels like `-1` or `nullptr`, the type itself tells the caller that "nothing" is possible. C++23 adds monadic chaining: `opt.and_then(f).transform(g).or_else(h)`.

            Optional can't hold a reference (`optional<T&>` doesn't compile until C++26); use `T*` or `optional<std::reference_wrapper<T>>`.

            ### variant: one of several types
            ```cpp
            #include <variant>
            template <class... Fs> struct overloaded : Fs... { using Fs::operator()...; };

            using Payment = std::variant<int, std::string>;   // cash in paise, or a UPI id
            Payment p = std::string("asha@upi");
            std::visit(overloaded{
                [](int paise) { std::cout << "cash " << paise; },
                [](const std::string& id) { std::cout << "upi " << id; },
            }, p);                                           // upi asha@upi
            ```
            A variant is a **tagged union**: storage big enough for the largest alternative plus an index. No heap. `std::visit` forces you to handle every alternative (miss one and it won't compile), which is why variants plus visit are a good fit for messages, AST nodes and state machines. `std::holds_alternative<int>(p)` and `std::get_if<int>(&p)` check without throwing. A default-constructed variant holds its first alternative; put `std::monostate` first if you need an "empty" state.

            Historic trap: before C++20, `std::variant<std::string, bool> v = "hi";` chose `bool` (pointer to bool is a standard conversion). C++20 fixed the converting constructor so it picks `std::string`. Older compilers still show the old behaviour.

            ### any: a box for anything
            `std::any` stores any copyable type with type erasure. `std::any_cast<T>(a)` needs the exact type (`int` is not `long`) and throws `std::bad_any_cast` otherwise. Big values go on the heap. Because nothing is checked at compile time, prefer `variant` whenever you know the set of types; `any` suits plug-in properties or bridging to scripting languages.

            ### pair, tuple and tie
            ```cpp
            std::tuple<int, std::string, double> t{7, "pune", 2.5};
            std::cout << std::get<1>(t);                      // pune
            auto [id, city, km] = t;                          // structured bindings

            int a = 1, b = 2;
            std::tie(a, b) = std::pair{b, a};                 // swap via tie: a = 2, b = 1
            ```
            Tuples compare element by element, which makes multi-key comparisons short: `return std::tie(x.marks, y.name) > std::tie(y.marks, x.name);`. For anything that lives beyond a few lines, a struct with named members reads far better than `get<2>`.

            ### expected: errors as values (C++23)
            ```cpp
            std::expected<int, std::string> parse_amount(std::string_view s);
            auto r = parse_amount("12x");
            if (!r) std::cout << r.error();     // "bad digit"
            else    std::cout << *r;
            ```
            `expected<T, E>` holds either the value or an error object. It's like optional with a reason, and makes failure part of the function's type without exceptions, which matters in code built with `-fno-exceptions`. On C++20 you can get the same from `tl::expected` or a `variant<T, Error>`.

            ### Choosing
            - Might be missing, no reason needed: `optional`.
            - Can fail and the caller needs to know why: `expected` (or exceptions if failure is rare and the codebase uses them).
            - One of a fixed set of types: `variant` with `visit`.
            - Unknown set of types: `any` (rare) or a base class with virtual functions.
            - Two or three short-lived values: `pair`/`tuple` with structured bindings; otherwise a named struct.

            Use it when: designing a function's return type or a message type, so that "missing", "failed" and "which kind" are visible in the type instead of hidden in magic values.
        """),
        interview=[
            card("Why return `std::optional<T>` instead of a sentinel like -1 or nullptr?",
                 "The type documents that no value is possible and the caller must handle it; it works for types with no spare sentinel value; and `value_or` makes the default explicit. It has no heap cost.",
                 twists=["`find_index` returns `-1` when the item is missing and a caller uses it as an index. How would optional have prevented that?"]),
            card("How is `std::variant` different from a C union?",
                 "It knows which alternative is active, constructs and destroys non-trivial members correctly, and throws `bad_variant_access` (or returns null from `get_if`) when you ask for the wrong one. A union does none of that.",
                 twists=["What is the size of a `variant<int, double>` roughly made of?",
                         "What's in a default-constructed `std::variant<int, std::string>`?"]),
            card("When would you choose `std::any` over `std::variant`?",
                 "Only when the set of types isn't known at compile time, such as user-defined plug-in properties. Variant is checked by the compiler, never heap-allocates and is faster.",
                 twists=["`std::any a = 5; std::any_cast<long>(a);` What happens?"], trap=True),
            card("What problem does `std::expected` solve?",
                 "It returns either a value or a typed error, so failure is explicit in the signature and handled without exceptions. Unlike optional, the caller learns why it failed.",
                 twists=["Your firm compiles with -fno-exceptions. How do you report a parse error from a function?"]),
            card("What does `std::variant<std::string, bool> v = \"hi\";` hold?",
                 "In C++20, a `std::string`. Before C++20 it held `bool`, because a `const char*` converting to `bool` beat the user-defined conversion to string.",
                 twists=["Why did the old rule pick bool?"], trap=True),
        ],
        checks=[
            predict("""
                auto seat_for = [](int pnr) -> std::optional<int> {
                    if (pnr == 4521) return 17;
                    return std::nullopt;
                };
                std::cout << seat_for(4521).value_or(-1) << " " << seat_for(7).value_or(-1) << " " << seat_for(7).has_value() << "\\n";
                """, ["17 -1 0", "17 0 0", "17 -1 1", "Error: std::bad_optional_access"], 0,
                    "`value_or` returns the value if present, else the fallback."),
            predict("""
                std::optional<int> o;
                std::cout << o.value() << "\\n";
                """, ["Error: std::bad_optional_access", "0", "Error: CompileError", "A random number"], 0,
                    "`value()` checks and throws when empty. (`*o` wouldn't check: that's undefined behaviour.)"),
            predict("""
                #include <iostream>
                #include <string>
                #include <variant>
                #include <vector>
                template <class... Fs> struct overloaded : Fs... { using Fs::operator()...; };
                int main() {
                    using Payment = std::variant<int, std::string>;
                    std::vector<Payment> ps{250, std::string("asha@upi"), 99};
                    for (const auto& p : ps)
                        std::visit(overloaded{
                            [](int paise) { std::cout << "cash " << paise << " "; },
                            [](const std::string& id) { std::cout << "upi " << id << " "; },
                        }, p);
                    std::cout << "\\n";
                }
                """, ["cash 250 upi asha@upi cash 99", "upi 250 upi asha@upi upi 99", "cash 250 cash 0 cash 99", "Error: CompileError"], 0,
                    "`std::visit` calls the lambda that matches the alternative held by each variant."),
            predict("""
                std::variant<int, double> v = 3.5;
                std::cout << v.index() << std::endl;   // endl flushes before the throw
                std::cout << std::get<int>(v) << "\\n";
                """, ["1\nError: std::bad_variant_access", "1\n3", "0\n3", "Error: CompileError"], 0,
                    "The variant holds a double (index 1). Asking for an int throws; it never converts."),
            predict("""
                std::variant<std::string, bool> v = "hi";
                std::cout << v.index() << "\\n";
                """, ["0", "1", "Error: CompileError", "2"], 0,
                    "Since C++20 the converting constructor picks `std::string`. Before C++20 this famously chose `bool`."),
            predict("""
                int a = 1, b = 2;
                std::tie(a, b) = std::pair{b, a};
                std::tuple t{3, std::string("b")};
                std::cout << a << b << " " << (t < std::tuple{3, std::string("c")}) << "\\n";
                """, ["21 1", "12 1", "21 0", "22 1"], 0,
                    "`tie` assigns to the existing variables. Tuples compare element by element: 3 == 3, then \"b\" < \"c\"."),
            fill("Fill in the index so the program prints `pune`.", """
                std::tuple<int, std::string, double> t{7, "pune", 2.5};
                std::cout << std::get<____>(t) << "\\n";
                """, ["1", "0", "2"], 0,
                 "Tuple indices start at 0: 0 is the int, 1 the string, 2 the double.", expect="pune"),
            review("An AI wrote this to decide the theme. Users with dark mode switched off still get the dark theme. Why?", """
                struct Settings { std::optional<bool> dark_mode; };
                std::string theme(const Settings& s) {
                    if (s.dark_mode) return "dark";
                    return "light";
                }
                """, ["Line 3: `if (s.dark_mode)` tests whether a value exists, not whether it's true",
                      "Line 1: optional can't hold bool", "Line 4: should return std::optional<std::string>",
                      "Nothing is wrong"], 0,
                     "A stored `false` is still a value. Write `if (s.dark_mode.value_or(false))` or `if (s.dark_mode == true)`."),
            review("An AI wrote this lookup. What's the problem?", """
                int find_user(const std::vector<std::string>& ids, const std::string& id) {
                    for (int i = 0; i < (int)ids.size(); ++i)
                        if (ids[i] == id) return i;
                    return -1;
                }
                // caller
                std::cout << names[find_user(ids, "ravi")];
                """, ["The -1 sentinel is used as an index when the user is missing; return std::optional<int> instead",
                      "Line 2: the cast to int is undefined behaviour", "Line 3: strings can't be compared with ==",
                      "Nothing is wrong"], 0,
                     "Nothing forces the caller to check for -1. An optional makes the missing case part of the type."),
            concept("What does `std::any_cast<long>(a)` do when `a` holds an `int`?",
                    ["Throws `std::bad_any_cast`: the type must match exactly", "Converts the int to long", "Returns 0", "Doesn't compile"], 0,
                    "`any` checks the stored type id at run time and does no conversions."),
            scenario("You're writing a parser for amounts like \"499.00\" in a codebase built with -fno-exceptions, and callers need to know why parsing failed. Which return type fits best?",
                     ["`std::expected<long long, ParseError>` (or a C++20 equivalent)", "`long long` with -1 on failure",
                      "`std::optional<long long>`", "`std::any`"], 0,
                     "Callers need the reason, so optional isn't enough, and exceptions are off. expected carries the value or a typed error."),
            order("Put the lines in order so the program prints `21 -1`.", [
                "#include <bits/stdc++.h>",
                "std::optional<int> parse_age(const std::string& s) {",
                "    if (s.empty() || !std::all_of(s.begin(), s.end(), [](unsigned char c) { return std::isdigit(c); })) return std::nullopt;",
                "    return std::stoi(s);",
                "}",
                "int main() { std::cout << parse_age(\"21\").value_or(-1) << \" \" << parse_age(\"x\").value_or(-1) << \"\\n\"; }",
            ], "Reject bad input first with `std::nullopt`, then convert. `value_or` supplies the fallback.", expect="21 -1"),
        ],
        hook=hook(
            "Think of courier parcels. `optional` is a box that may be empty. `variant` is a box with a label saying which one item is inside. `any` is an unlabelled box you must guess exactly to open. `expected` is a box with either your order or a note saying why it couldn't be delivered.",
            "Put \"missing\", \"failed\" and \"which kind\" in the type, not in magic values.",
        ),
    ),
    # ------------------------------------------------------------------ ranges and span
    topic(
        "cpp-mod-ranges", "Ranges, views and std::span", "mastery", 2, 5, 25,
        covers=[
            "std::span as a view over contiguous memory",
            "Ranges algorithms (std::ranges::sort) and projections",
            "Views: filter, transform, take, and laziness",
            "The pipe syntax",
            "Dangling views and borrowed ranges",
            "C++23 additions: zip, enumerate, to",
        ],
        brief=md("""
            - `std::span<T>` is a pointer plus a length over **contiguous** memory: one parameter type that accepts a C array, `std::array` or `std::vector`, with no copy. `std::span<const T>` for read-only.
            - `std::ranges::sort(v)` takes the whole container instead of `begin()`/`end()`, and accepts a **projection**: `std::ranges::sort(students, {}, &Student::marks)`.
            - **Views** (`std::views::filter`, `transform`, `take`, `drop`, `reverse`, `iota`, `keys`) are **lazy**: nothing runs until you iterate.
            - Compose them with the **pipe**: `v | std::views::filter(even) | std::views::transform(square)`.
            - A view stores references to its source, so it must not outlive it. Ranges algorithms return `std::ranges::dangling` instead of an iterator into a temporary.
            - C++23 adds `views::zip`, `views::enumerate` and `std::ranges::to<std::vector>()`.
            - **Trap:** returning a view over a local container from a function leaves it dangling.
        """),
        deep=md("""
            ### std::span
            ```cpp
            int total(std::span<const int> xs) {
                int t = 0;
                for (int x : xs) t += x;
                return t;
            }
            int raw[] = {1, 2, 3};
            std::vector<int> v{10, 20, 30, 40};
            total(raw);                          // 6
            total(v);                            // 100
            total(std::span(v).subspan(1, 2));   // 20 + 30 = 50
            ```
            A span doesn't own anything; it's like `string_view` for arrays of any type. It replaces the C habit of passing `(int* data, size_t n)` and it doesn't decay, so it keeps the size. `std::span<int, 4>` has a size fixed at compile time. It only works for contiguous memory: a `std::list` or `std::deque` can't become a span. And like any view, it dangles if the vector reallocates or dies.

            ### Ranges algorithms
            Every classic algorithm has a `std::ranges::` version that takes a range and checks its requirements with concepts, so errors point at your call instead of 200 lines inside `<algorithm>`:

            ```cpp
            struct Student { std::string name; int marks; };
            std::ranges::sort(students, std::ranges::greater{}, &Student::marks);   // highest marks first
            auto it = std::ranges::find(students, "Asha", &Student::name);
            ```
            The third argument is a **projection**: the algorithm compares `marks` instead of whole students. No hand-written lambda comparator needed.

            ### Views and laziness
            A view is a cheap object describing a computation. Building it does no work; iterating it pulls one element at a time through the stages:

            ```cpp
            std::vector<int> v{1, 2, 3, 4, 5, 6};
            auto evens_squared = v
                | std::views::filter([](int x) { return x % 2 == 0; })
                | std::views::transform([](int x) { return x * x; });
            for (int x : evens_squared) std::cout << x << " ";   // 4 16 36
            ```
            Laziness makes infinite ranges usable: `std::views::iota(1) | std::views::filter(is_prime) | std::views::take(10)` stops after ten primes. It also means work is repeated if you iterate a view twice, and a `transform` lambda runs every time an element is read. Useful adaptors: `take`, `drop`, `take_while`, `reverse`, `keys` and `values` (for maps), `split`, `join`, `iota`.

            Two practical points:
            - `filter_view` caches its first `begin()`, so iterate it through a non-const reference, and don't modify the elements in a way that changes the predicate.
            - Views are not containers. To keep the result, copy it: in C++20 with `std::vector<int> out(r.begin(), r.end())` (for a common range) or a loop; in C++23 with `auto out = r | std::ranges::to<std::vector>();`.

            ### Dangling views and borrowed ranges
            ```cpp
            std::vector<int> scores();
            auto it = std::ranges::max_element(scores());   // it is std::ranges::dangling
            // *it  -> compile error, not a crash
            ```
            When you pass a temporary container, the iterator would point into a dead vector, so the library returns a `dangling` placeholder that can't be dereferenced. Types whose iterators stay valid after the range object dies (`span`, `string_view`, `iota_view`) are **borrowed ranges** and return real iterators.

            The library can't save you from this one:
            ```cpp
            auto evens() {
                std::vector<int> v{1, 2, 3, 4};
                return v | std::views::filter([](int x) { return x % 2 == 0; });   // refers to v
            }                                                                      // v is gone
            ```
            Return the vector, or take the source by reference from the caller.

            ### C++23 additions
            - `std::views::zip(a, b)` walks two ranges together and yields tuples.
            - `std::views::enumerate(v)` yields `(index, element)` pairs.
            - `std::ranges::to<Container>()` collects a view.
            - Also `chunk`, `slide`, `stride`, `cartesian_product`, `std::ranges::fold_left`.
            On a C++20 compiler, use an index loop or the range-v3 library for these.

            Use it when: writing functions over "some contiguous ints" (span), sorting or searching with a key (projections), or expressing a filter-map pipeline without temporary vectors (views).
        """),
        interview=[
            card("What is `std::span` and why use it in a function signature?",
                 "A non-owning view of contiguous elements: a pointer and a size. One `span<const T>` parameter accepts arrays, `std::array` and `std::vector` without copying, and keeps the length that a raw pointer loses.",
                 twists=["Can you pass a `std::list<int>` to a `std::span<int>` parameter?",
                         "What happens to a span over a vector after `push_back` causes reallocation?"], trap=True),
            card("What does it mean that views are lazy?",
                 "Creating a view only records the steps. Elements are computed one at a time while you iterate, so nothing is stored, infinite ranges work, and `take(3)` stops the work early.",
                 twists=["A `transform` view's lambda logs each call. You iterate the view twice. How many log lines per element?"]),
            card("What is `std::ranges::dangling`?",
                 "The type a ranges algorithm returns instead of an iterator when you pass it a temporary non-borrowed range, so dereferencing the result is a compile error rather than a use-after-free.",
                 twists=["Why does `std::ranges::find(std::string_view(\"abc\"), 'b')` return a real iterator?"]),
            card("What is a projection in a ranges algorithm?",
                 "A callable applied to each element before comparing, such as a member pointer `&Order::price`. It saves writing a comparator lambda that extracts the key.",
                 twists=["Sort a vector of trades by quantity, descending, in one call."]),
        ],
        checks=[
            predict("""
                std::vector<int> v{1, 2, 3, 4, 5, 6};
                for (int x : v | std::views::filter([](int x) { return x % 2 == 0; })
                               | std::views::transform([](int x) { return x * x; }))
                    std::cout << x << " ";
                std::cout << "\\n";
                """, ["4 16 36", "1 9 25", "2 4 6", "1 4 9 16 25 36"], 0,
                    "The filter keeps 2, 4, 6; transform squares them."),
            predict("""
                std::vector<int> v{1, 2, 3, 4};
                auto r = v | std::views::transform([](int x) { std::cout << "f" << x << " "; return x * 10; })
                           | std::views::take(2);
                std::cout << "built ";
                for (int y : r) std::cout << y << " ";
                std::cout << "\\n";
                """, ["built f1 10 f2 20", "f1 f2 f3 f4 built 10 20", "f1 f2 built 10 20", "built 10 20"], 0,
                    "Views are lazy: the lambda runs only while iterating, and `take(2)` stops after two elements."),
            predict("""
                #include <algorithm>
                #include <functional>
                #include <iostream>
                #include <string>
                #include <vector>
                struct Student { std::string name; int marks; };
                int main() {
                    std::vector<Student> s{{"Ravi", 78}, {"Asha", 91}, {"Kabir", 85}};
                    std::ranges::sort(s, std::ranges::greater{}, &Student::marks);
                    for (const auto& st : s) std::cout << st.name << " ";
                    std::cout << "\\n";
                }
                """, ["Asha Kabir Ravi", "Ravi Kabir Asha", "Asha Ravi Kabir", "Error: CompileError"], 0,
                    "The projection `&Student::marks` makes the sort compare marks, and `greater` puts the highest first."),
            predict("""
                #include <array>
                #include <iostream>
                #include <span>
                #include <vector>
                int total(std::span<const int> xs) {
                    int t = 0;
                    for (int x : xs) t += x;
                    return t;
                }
                int main() {
                    int raw[] = {1, 2, 3};
                    std::vector<int> v{10, 20, 30, 40};
                    std::array<int, 2> a{5, 5};
                    std::cout << total(raw) << " " << total(v) << " " << total(a) << " "
                              << total(std::span(v).subspan(1, 2)) << "\\n";
                }
                """, ["6 100 10 50", "6 100 10 30", "6 100 10 70", "Error: CompileError"], 0,
                    "One span parameter accepts all three containers. `subspan(1, 2)` is the elements at 1 and 2: 20 + 30."),
            predict("""
                #include <algorithm>
                #include <iostream>
                #include <vector>
                std::vector<int> scores() { return {40, 90, 70}; }
                int main() {
                    auto it = std::ranges::max_element(scores());
                    std::cout << *it << "\\n";
                }
                """, ["Error: CompileError", "90", "Error: RuntimeError", "40"], 0,
                    "With a temporary vector, `ranges::max_element` returns `std::ranges::dangling`, which can't be dereferenced. Store the vector in a variable first."),
            predict("""
                for (int x : std::views::iota(1) | std::views::filter([](int n) { return n % 7 == 0; }) | std::views::take(3))
                    std::cout << x << " ";
                std::cout << "\\n";
                """, ["7 14 21", "Error: Timeout", "1 2 3", "7"], 0,
                    "`iota(1)` is infinite, but laziness plus `take(3)` stops the loop after three matches."),
            fill("Fill in the view so the loop prints the last two overs' runs: `9 14`.", """
                std::vector<int> overs{4, 7, 9, 14};
                for (int r : overs | std::views::____(2)) std::cout << r << " ";
                std::cout << "\\n";
                """, ["drop", "take", "reverse"], 0,
                 "`drop(2)` skips the first two elements; `take(2)` would keep them. `reverse` takes no argument.", expect="9 14"),
            review("An AI wrote this helper. What's wrong?", """
                auto even_ids() {
                    std::vector<int> ids = load_ids();
                    return ids | std::views::filter([](int x) { return x % 2 == 0; });
                }
                for (int id : even_ids()) std::cout << id;
                """, ["Line 3: the view refers to `ids`, which is destroyed when the function returns",
                      "Line 3: filter can't be used with a lambda", "Line 5: views can't be used in range-for",
                      "Nothing is wrong"], 0,
                     "A view over an lvalue container just refers to it. Return the vector (or the filtered copy) instead."),
            concept("Which argument can NOT be passed to a `std::span<const int>` parameter?",
                    ["A `std::list<int>`", "An `int[5]` array", "A `std::vector<int>`", "A `std::array<int, 3>`"], 0,
                    "A span needs contiguous memory. A list's nodes are scattered, so there's no single pointer and length."),
            concept("Why does `std::ranges::find(std::string_view(\"irctc\"), 't')` return a usable iterator even though the argument is a temporary?",
                    ["`string_view` is a borrowed range: its iterators point into the original characters, not into the view object",
                     "Ranges algorithms always copy their argument", "Temporaries live until the end of main", "It doesn't; it returns dangling"], 0,
                    "The characters live in the string literal; the view object dying doesn't invalidate them."),
            scenario("Your team's compiler supports C++20 but not C++23. You want `for (auto [i, x] : std::views::enumerate(v))`. What do you do?",
                     ["Use an index loop (or range-v3) until the compiler supports C++23 `views::enumerate`",
                      "Add `#include <ranges23>`", "Use `std::views::zip` instead, which is in C++20", "Compile with -std=c++20 -fenumerate"], 0,
                     "`enumerate`, `zip` and `ranges::to` arrived in C++23. Libraries like range-v3 offer them earlier."),
            order("Put the lines in order so it prints the doubled odd scores: `2 6 10`.", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    std::vector<int> v{1, 2, 3, 4, 5};",
                "    auto odd = [](int x) { return x % 2 == 1; };",
                "    for (int x : v | std::views::filter(odd) | std::views::transform([](int x) { return 2 * x; }))",
                "        std::cout << x << \" \";",
                "}",
            ], "Define the data and the predicate, then pipe filter before transform, and print inside the loop.", expect="2 6 10"),
        ],
        hook=hook(
            "A view is a pair of tinted glasses over your data: put on the \"evens only\" pair and the \"times ten\" pair and you see a different list, but nothing on the table changed, and you only see what you look at. Take the table away and the glasses show nothing.",
            "Views are lazy windows onto data that must stay alive; span is the window for contiguous arrays.",
        ),
    ),
    # ------------------------------------------------------------------ initialisation
    topic(
        "cpp-mod-init", "Uniform initialisation and initializer_list traps", "interview", 3, 5, 22,
        covers=[
            "Braces vs parentheses",
            "std::vector<int>(3, 1) vs {3, 1}",
            "initializer_list constructors win overload resolution",
            "The most vexing parse",
            "Aggregate and designated initialisation rules",
            "auto x{1} vs auto x = {1} deduction",
        ],
        brief=md("""
            - Braces `T x{...}` work for every type, **reject narrowing** (`int n{2.5}` is an error) and avoid the vexing parse.
            - But if a class has an `std::initializer_list` constructor, **braces prefer it**: `std::vector<int>(3, 1)` is `{1, 1, 1}`; `std::vector<int>{3, 1}` is `{3, 1}`.
            - Empty braces `T x{}` call the default constructor (value-initialise), not the initializer_list one.
            - **Most vexing parse:** `Timer t();` declares a function. Write `Timer t;` or `Timer t{};`.
            - **Aggregates** (no user constructors, public members) take `Seat s{12, 'C'};`; missing members are value-initialised (zero). C++20 **designated initialisers** `Seat s{.row = 12, .price = 500};` must follow declaration order.
            - `auto x{1};` is `int`; `auto y = {1};` is `std::initializer_list<int>`.
            - **Trap:** `std::vector<int> v{n};` makes one element equal to `n`, not `n` zeros.
        """),
        deep=md("""
            ### Why braces were added
            C++11 introduced brace initialisation so one syntax works everywhere: scalars, arrays, structs, containers, members, temporaries. Two real benefits:

            ```cpp
            int a = 7.9;     // compiles, a == 7: silent truncation
            int b{7.9};      // error: narrowing conversion
            int c{};         // 0, never garbage
            ```

            ### The initializer_list rule
            If a class has a constructor taking `std::initializer_list<T>` and the braced list can be converted to it, overload resolution picks it over every other constructor, even a better-matching one:

            ```cpp
            std::vector<int> a(3, 1);    // three elements: 1 1 1
            std::vector<int> b{3, 1};    // two elements: 3 1
            std::string s1(3, 'a');      // "aaa"
            std::string s2{3, 'a'};      // two chars: '\\x03' and 'a'
            ```
            The exception is empty braces: `std::vector<int> v{};` calls the default constructor. To pass an empty list explicitly, write `v({})` or `v{{}}`.

            For your own classes, adding an `initializer_list` constructor later can silently change what existing `T{a, b}` code does. Design classes so that `T(a, b)` and `T{a, b}` mean the same, or avoid that constructor.

            ### Most vexing parse
            ```cpp
            struct Timer { void start() {} };
            Timer t();          // declares a function t returning Timer
            t.start();          // error: t is a function
            Timer u{};          // an object
            ```
            The rule is "if it can be read as a declaration, it is one". The classic long form is `std::vector<int> v(std::istream_iterator<int>(std::cin), std::istream_iterator<int>());`, which also declares a function. Braces never parse as a function declaration.

            ### Aggregate initialisation
            An **aggregate** is an array or a class with no user-declared constructors, no private or protected non-static data members, no virtual functions and no virtual, private or protected bases. Aggregates take braces in member order:

            ```cpp
            struct Seat { int row; char col; int price; };
            Seat s{12, 'C'};                      // price is 0
            Seat t{.row = 3, .price = 500};       // C++20 designated: col is 0
            // Seat u{.price = 500, .row = 3};    // error: out of declaration order
            ```
            Members you leave out get their default member initialiser, or zero. In C++20, aggregates can also be initialised with parentheses: `Seat v(1, 'A', 300);`, which allows narrowing, as parentheses always have. Designated initialisers make config structs readable (`ServerConfig cfg{.port = 8080, .threads = 4};`) but, unlike C, don't allow reordering or mixing with positional values.

            ### auto with braces
            ```cpp
            auto a{1};        // int (rule changed in C++17; before, initializer_list)
            auto b = {1};     // std::initializer_list<int>
            auto c = {1, 2};  // std::initializer_list<int>
            // auto d{1, 2};  // error
            ```
            `initializer_list` elements are const and live in a hidden array; you can't move out of them. That's why `std::vector<std::unique_ptr<int>> v{std::make_unique<int>(1)};` doesn't compile: the list would have to be copied.

            ### Rules of thumb
            - Use `{}` for values, aggregates and to guard against narrowing.
            - Use `()` when you mean a specific non-list constructor of a container: sizes, counts, `(n, value)`.
            - Use `T x{};` to get a zero/default value.

            Use it when: creating containers with a size, writing config structs, or reviewing code where `{n}` and `(n)` might have been confused.
        """),
        interview=[
            card("What's the difference between `std::vector<int> v(3, 1)` and `std::vector<int> v{3, 1}`?",
                 "Parentheses call the (count, value) constructor: three 1s. Braces prefer the initializer_list constructor: two elements, 3 and 1.",
                 twists=["What does `std::string s{65, 'B'}` contain?", "What does `std::vector<int> v{5}` contain?"], trap=True),
            card("What is the most vexing parse?",
                 "A statement that could be an object definition or a function declaration is treated as a function declaration, e.g. `Widget w();`. Use `Widget w;` or `Widget w{};`.",
                 twists=["Why does `std::lock_guard<std::mutex> lock(std::mutex());` not lock anything?"]),
            card("What are the benefits and the danger of brace initialisation?",
                 "Benefits: one syntax for everything, no narrowing, no vexing parse, zeroing with `{}`. Danger: if the type has an initializer_list constructor, braces call it instead of the constructor you expected.",
                 twists=["A library adds an initializer_list constructor to a class. Which existing code can change meaning?"]),
            card("What do `auto a{1};` and `auto b = {1};` deduce?",
                 "Since C++17, `a` is `int` and `b` is `std::initializer_list<int>`. `auto c{1, 2};` is an error.",
                 twists=["Why can't you build a `vector<unique_ptr<int>>` from a braced list of `make_unique` calls?"], trap=True),
            card("What makes a type an aggregate, and what do designated initialisers add?",
                 "No user-declared constructors, all non-static data members public, no virtual functions or virtual/private bases. Designated initialisers (C++20) name members, `{.port = 80}`, in declaration order, and the rest get their defaults.",
                 twists=["Can you write `{.b = 1, .a = 2}` for `struct S { int a, b; };`?"]),
        ],
        checks=[
            predict("""
                std::vector<int> a(3, 1), b{3, 1};
                std::cout << a.size() << b.size() << " " << a[0] << b[0] << "\\n";
                """, ["32 13", "33 11", "23 31", "32 11"], 0,
                    "Parentheses: three copies of 1. Braces: the initializer_list constructor, elements 3 and 1."),
            predict("""
                std::string s1(3, 'a'), s2{3, 'a'};
                std::cout << s1 << "|" << s2.size() << "\\n";
                """, ["aaa|2", "aaa|3", "aaa|1", "Error: CompileError"], 0,
                    "`s2{3, 'a'}` is a list of two chars: `'\\x03'` and `'a'`."),
            predict("""
                #include <iostream>
                struct Timer { void start() { std::cout << "go\\n"; } };
                int main() {
                    Timer t();
                    t.start();
                }
                """, ["Error: CompileError", "go", "Error: RuntimeError", ""], 0,
                    "`Timer t();` declares a function named `t`, so `t.start()` doesn't compile. Use `Timer t;` or `Timer t{};`."),
            predict("""
                auto x{1};
                auto y = {1, 2};
                std::cout << std::is_same_v<decltype(x), int> << y.size() << "\\n";
                """, ["12", "02", "11", "Error: CompileError"], 0,
                    "Since C++17, `auto x{1}` is an `int`; `auto y = {1, 2}` is an `initializer_list<int>` of size 2."),
            predict("""
                #include <iostream>
                struct Seat { int row; char col; int price; };
                int main() {
                    Seat s{12, 'C'};
                    Seat t{.row = 3, .price = 500};
                    std::cout << s.price << " " << int(t.col) << " " << t.price << "\\n";
                }
                """, ["0 0 500", "garbage 0 500", "Error: CompileError", "0 67 500"], 0,
                    "Members left out of aggregate initialisation are value-initialised to zero."),
            predict("""
                #include <initializer_list>
                #include <iostream>
                struct W {
                    W() { std::cout << "default "; }
                    W(int, int) { std::cout << "pair "; }
                    W(std::initializer_list<int>) { std::cout << "list "; }
                };
                int main() {
                    W a(1, 2);
                    W b{1, 2};
                    W c{};
                    std::cout << "\\n";
                }
                """, ["pair list default", "pair pair default", "pair list list", "list list default"], 0,
                    "Braces with elements prefer the initializer_list constructor; empty braces call the default constructor."),
            fill("Fill in the initialiser so the vector has five elements, all 2 (prints `5 2`).", """
                std::vector<int> v____;
                std::cout << v.size() << " " << v[0] << "\\n";
                """, ["(5, 2)", "{5, 2}", "(2, 5)"], 0,
                 "`(5, 2)` is the count-and-value constructor. `{5, 2}` makes the two elements 5 and 2; `(2, 5)` makes two 5s.", expect="5 2"),
            review("An AI wrote this to make a score table of `n` zeros. Why does `scores[3]` crash for n = 10?", """
                std::vector<int> make_scores(int n) {
                    std::vector<int> scores{n};
                    return scores;
                }
                """, ["Line 2: braces call the initializer_list constructor, so the vector has one element equal to n",
                      "Line 3: returning a vector copies it and loses elements", "Line 1: n should be size_t",
                      "Nothing is wrong"], 0,
                     "`{n}` is a list with one element. Use `std::vector<int> scores(n);` for n zeros."),
            review("An AI wrote this test. It compiles but prints nothing and the timer never runs. Why?", """
                struct Stopwatch {
                    Stopwatch() { std::cout << "started\\n"; }
                };
                void test_latency() {
                    Stopwatch sw();
                    run_orders();
                }
                """, ["Line 5: `Stopwatch sw();` declares a function, so no object is created",
                      "Line 2: constructors can't print", "Line 6: run_orders must be called first",
                      "Nothing is wrong"], 0,
                     "The most vexing parse. `Stopwatch sw;` or `Stopwatch sw{};` creates the object."),
            scenario("You switch a config struct to C++20 designated initialisers and write `ServerConfig c{.port = 8080, .host = \"0.0.0.0\"};`, but `host` is declared before `port`. What happens?",
                     ["It fails to compile: designators must follow declaration order", "It compiles; order doesn't matter",
                      "It compiles but swaps the values", "It compiles with a runtime warning"], 0,
                     "Unlike C, C++ requires designated initialisers in declaration order. Write `.host` first."),
            concept("Why doesn't `std::vector<std::unique_ptr<int>> v{std::make_unique<int>(1)};` compile?",
                    ["initializer_list elements are const, so they must be copied, and unique_ptr can't be copied",
                     "make_unique can't be called inside braces", "vectors can't hold unique_ptr", "Braces always narrow pointers"], 0,
                    "The list's hidden array is const. Use `v.push_back(std::make_unique<int>(1));` instead."),
            order("Put the lines in order so it prints `3 0` (a zero-initialised 3x3 grid).", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    int n = 3;",
                "    std::vector<std::vector<int>> grid(n, std::vector<int>(n));",
                "    std::cout << grid.size() << \" \" << grid[2][2] << \"\\n\";",
                "}",
            ], "Parentheses give `n` rows, each a vector of `n` zeros. Braces here would build lists instead.", expect="3 0"),
        ],
        hook=hook(
            "Braces are a shopping list and parentheses are an order form. Hand a shopkeeper the list {3, 1} and you get those two items. Fill the form (3, 1) and you get three of item 1. C++ picks the list whenever it can read one.",
            "Braces mean \"these elements\" when a list constructor exists; parentheses mean \"call this constructor\".",
        ),
    ),
    # ------------------------------------------------------------------ chrono, random, filesystem
    topic(
        "cpp-mod-utilities", "chrono, random and filesystem", "core", 2, 5, 22,
        covers=[
            "std::chrono durations, clocks and time points",
            "Measuring elapsed time with steady_clock",
            "<random>: engines and distributions vs rand()",
            "Seeding with random_device and mt19937; reproducible seeds",
            "std::filesystem paths and directory walks",
            "error_code overloads vs exceptions",
        ],
        brief=md("""
            - `std::chrono` types carry their unit: `std::chrono::milliseconds`, `seconds`, `minutes`. Literals: `using namespace std::chrono_literals; auto d = 1h + 30min;`.
            - Lossless conversions are implicit; lossy ones need `duration_cast` (truncates), `floor`, `ceil` or `round`.
            - Clocks: `steady_clock` never jumps (measure intervals), `system_clock` is wall time (timestamps). `high_resolution_clock` is usually an alias of one of them.
            - Use `<random>`: an **engine** (`std::mt19937`) makes bits, a **distribution** (`uniform_int_distribution<int>(1, 6)`) shapes them. Avoid `rand() % n`.
            - Seed once with `std::random_device{}()`, or with a fixed number to reproduce a run.
            - `std::filesystem::path` splits and joins paths (`p / "x.txt"`, `filename()`, `extension()`); `directory_iterator` and `recursive_directory_iterator` walk folders.
            - Every filesystem call throws `filesystem_error` unless you pass a `std::error_code&`.
            - **Trap:** timing code with `system_clock`: an NTP adjustment can make the elapsed time negative.
        """),
        deep=md("""
            ### chrono: durations
            A `std::chrono::duration<Rep, Period>` is a count plus a unit fixed at compile time, so you can't add seconds to milliseconds by mistake:

            ```cpp
            using namespace std::chrono_literals;
            auto slot = 1h + 30min;                                    // minutes, value 90
            std::chrono::milliseconds ms = 2s;                         // fine: 2000 ms, no loss
            // std::chrono::seconds s = 1999ms;                        // error: would lose precision
            auto s  = std::chrono::duration_cast<std::chrono::seconds>(1999ms);   // 1 (truncates)
            auto up = std::chrono::ceil<std::chrono::seconds>(1999ms);           // 2
            std::cout << slot.count();                                 // 90
            ```
            Pass durations around as typed values (`void wait_for(std::chrono::milliseconds timeout)`) instead of a bare `int` whose unit lives in a comment. C++20 adds calendar types (`year_month_day`), time zones (`zoned_time`) and `std::format` support for durations and time points.

            ### Clocks and measuring time
            ```cpp
            auto start = std::chrono::steady_clock::now();
            run_matching_engine();
            auto took = std::chrono::steady_clock::now() - start;
            std::cout << std::chrono::duration_cast<std::chrono::microseconds>(took).count() << " us\\n";
            ```
            - `steady_clock` is monotonic: it never goes backwards. Use it for elapsed time, timeouts and rate limiting.
            - `system_clock` follows the wall clock and can be adjusted by the OS or NTP. Use it for timestamps written in logs or databases.
            - `high_resolution_clock` is usually just an alias for one of those; don't rely on it.

            For benchmarks, run the code many times and look at the distribution, not one sample. Low-latency shops go further with CPU timestamp counters, covered later in this track.

            ### random: engines and distributions
            `rand()` is a weak generator with a small range (`RAND_MAX` can be 32767), and `rand() % 6` is biased when the range isn't a multiple of 6. `<random>` separates the jobs:

            ```cpp
            std::mt19937 rng(std::random_device{}());          // seed once
            std::uniform_int_distribution<int> dice(1, 6);      // closed range [1, 6]
            std::uniform_real_distribution<double> u(0.0, 1.0); // [0, 1)
            int roll = dice(rng);
            ```
            - Create the engine once and reuse it; constructing a new seeded engine per call is slow and can repeat values.
            - `std::mt19937` (32-bit) and `std::mt19937_64` are good general engines. Their output sequence is fixed by the standard, so the same seed gives the same numbers on every compiler.
            - Distributions are **not** specified bit-for-bit, so `uniform_int_distribution` may give different numbers on GCC and MSVC with the same seed. For cross-platform reproducibility, write your own mapping.
            - `std::random_device` asks the system for entropy; use it for seeding, not as the generator. None of these are suitable for cryptography (tokens, OTPs): use the OS or a crypto library.
            - In contests, seed with `steady_clock::now().time_since_epoch().count()` so anti-hash tests can't predict you.

            ### filesystem
            ```cpp
            namespace fs = std::filesystem;
            fs::path p = "/data/irctc/tickets/pnr_4521.json";
            p.filename();      // "pnr_4521.json"
            p.stem();          // "pnr_4521"
            p.extension();     // ".json"
            p.parent_path();   // "/data/irctc/tickets"
            fs::path q = fs::path("logs") / "2026" / "dec.txt";   // joins with the right separator

            for (const auto& entry : fs::recursive_directory_iterator("reports"))
                if (entry.is_regular_file() && entry.path().extension() == ".csv")
                    std::cout << entry.path().string() << "\\n";
            ```
            Printing a `path` with `<<` puts it in quotes (`"pnr_4521.json"`); call `.string()` for plain text. On Windows the native separator is `\\`; `.generic_string()` always uses `/`. Directory iteration order is unspecified, so sort the paths if order matters.

            ### error_code overloads
            Every filesystem operation exists in two forms: one throws `std::filesystem::filesystem_error`, the other takes `std::error_code& ec` and reports through it:

            ```cpp
            std::error_code ec;
            auto size = fs::file_size("missing.log", ec);
            if (ec) std::cout << "failed: " << ec.message() << "\\n";   // size is uintmax_t(-1)
            ```
            Use the throwing form when failure is exceptional, and the `error_code` form for expected failures (a file that may not exist) or in code built without exceptions. Remember that the file system can change between your check and your use: `if (fs::exists(p)) read(p);` can still fail.

            Use it when: timing code, adding timeouts, generating test data or simulations, or reading and organising files and folders.
        """),
        interview=[
            card("Which clock do you use to measure how long something took, and why?",
                 "`std::chrono::steady_clock`, because it's monotonic. `system_clock` follows wall time and can jump when the clock is adjusted, giving wrong or negative intervals.",
                 twists=["Your latency logs show a request that took -40 ms. What's the likely bug?"], trap=True),
            card("What's wrong with `rand() % 6 + 1`?",
                 "`rand()` is a low-quality generator with a possibly small range, and the modulo is biased when RAND_MAX + 1 isn't a multiple of 6. Use `std::mt19937` with `std::uniform_int_distribution<int>(1, 6)`.",
                 twists=["Why does calling `srand(time(0))` inside the function that rolls the dice give repeated numbers?"]),
            card("Does the same seed give the same random numbers on every platform?",
                 "For the engines, yes: `mt19937`'s sequence is defined by the standard. Distributions aren't specified exactly, so `uniform_int_distribution` may map those bits differently on different standard libraries.",
                 twists=["A simulation must reproduce results across Linux and Windows builds. What do you do?"], trap=True),
            card("How does chrono stop unit bugs?",
                 "Units are part of the type. Mixing units converts automatically only when nothing is lost; lossy conversions need `duration_cast`, `floor`, `ceil` or `round`, so a seconds-vs-milliseconds mix-up can't compile silently.",
                 twists=["Why does `std::chrono::seconds s = 1500ms;` not compile?"]),
            card("When do you use the `error_code` overload of a filesystem function?",
                 "When failure is an expected outcome (a file that may be missing, a permission problem you want to report) or when exceptions are disabled. The throwing overload suits truly exceptional failures.",
                 twists=["Why is `if (fs::exists(p)) fs::remove(p);` still not safe?"]),
        ],
        checks=[
            predict("""
                using namespace std::chrono_literals;
                auto slot = 1h + 30min;
                std::cout << std::chrono::duration_cast<std::chrono::minutes>(slot).count() << " "
                          << std::chrono::duration_cast<std::chrono::hours>(slot).count() << "\\n";
                """, ["90 1", "90 1.5", "90 2", "1 90"], 0,
                    "1 h 30 min is 90 minutes; casting to hours truncates to 1."),
            predict("""
                using namespace std::chrono_literals;
                std::chrono::seconds s = 1999ms;
                std::cout << s.count() << "\\n";
                """, ["Error: CompileError", "1", "2", "1999"], 0,
                    "Converting milliseconds to seconds loses precision, so it isn't implicit. Use `duration_cast`, `floor`, `ceil` or `round`."),
            fill("Fill in the function so 2500 ms rounds UP to whole seconds (prints `3`).", """
                using namespace std::chrono_literals;
                std::cout << std::chrono::____<std::chrono::seconds>(2500ms).count() << "\\n";
                """, ["ceil", "floor", "duration_cast"], 0,
                 "`ceil` rounds up; `floor` and `duration_cast` both give 2 for a positive value.", expect="3"),
            predict("""
                std::mt19937 g;
                g.discard(9999);
                std::cout << g() << "\\n";
                """, ["4123659995", "A different number on every run", "0", "Error: CompileError"], 0,
                    "A default-seeded mt19937 is fully specified: the standard itself says its 10000th output is 4123659995."),
            predict("""
                std::mt19937 a(42), b(42);
                int same = 0;
                for (int i = 0; i < 5; ++i) same += (a() == b());
                std::cout << same << "\\n";
                """, ["5", "0", "1", "A different number on every run"], 0,
                    "Two engines with the same seed produce the same sequence, which is how you make a test or simulation reproducible."),
            predict("""
                std::filesystem::path p = "/data/irctc/tickets/pnr_4521.json";
                std::cout << p.filename().string() << " " << p.stem().string() << " " << p.extension().string() << "\\n";
                """, ["pnr_4521.json pnr_4521 .json", "pnr_4521.json pnr_4521 json", "/data/irctc/tickets pnr_4521 .json", "Error: CompileError"], 0,
                    "`filename` is the last component, `stem` drops the extension, `extension` includes the dot."),
            predict("""
                std::filesystem::path p = "reports/q3.csv";
                std::cout << p.filename() << "\\n";
                """, ["\"q3.csv\"", "q3.csv", "reports/q3.csv", "Error: CompileError"], 0,
                    "`operator<<` for a path writes it quoted. Use `.string()` for plain text."),
            predict("""
                std::error_code ec;
                auto size = std::filesystem::file_size("/no/such/file.log", ec);
                std::cout << static_cast<bool>(ec) << " " << (size == static_cast<std::uintmax_t>(-1)) << "\\n";
                """, ["1 1", "0 0", "1 0", "Error: RuntimeError"], 0,
                    "The error_code overload doesn't throw: it sets `ec` and returns `uintmax_t(-1)`."),
            review("An AI wrote this dice roller for a ludo game. What are the problems?", """
                int roll() {
                    std::srand(std::time(nullptr));
                    return std::rand() % 6 + 1;
                }
                """, ["Line 2 reseeds every call, so calls in the same second return the same value; line 3's modulo is biased",
                      "Line 3: rand() returns a double", "Line 2: srand needs a string seed", "Nothing is wrong"], 0,
                     "Seed once and reuse a `std::mt19937` with `uniform_int_distribution<int>(1, 6)`. For real OTPs, use a cryptographic source."),
            review("An AI wrote this to log how long each order takes. Some log lines show negative durations. Why?", """
                auto t0 = std::chrono::system_clock::now();
                process(order);
                auto t1 = std::chrono::system_clock::now();
                log_ms(std::chrono::duration_cast<std::chrono::milliseconds>(t1 - t0).count());
                """, ["Lines 1 and 3: system_clock can be adjusted while running; use steady_clock for intervals",
                      "Line 4: duration_cast rounds negative numbers", "Line 2: process must be inlined", "Nothing is wrong"], 0,
                     "Wall-clock time can move backwards after an NTP correction. `steady_clock` is monotonic."),
            scenario("A Monte Carlo pricing test must give the same numbers on the Linux CI and on a Windows laptop. It uses `std::mt19937 rng(7)` and `std::normal_distribution<double>`. The results differ. Why?",
                     ["The engine is identical, but distributions are not specified bit-for-bit across standard libraries",
                      "mt19937 gives different numbers on Windows", "Seed 7 is too small", "Floating point is random on Windows"], 0,
                     "Engines are fully specified; distributions only promise the right statistics. Implement the transform yourself for exact reproducibility."),
            concept("You need a password-reset token for a banking app. Which source is right?",
                    ["A cryptographic generator from the OS or a crypto library", "`std::mt19937` seeded with `random_device`",
                     "`rand()` seeded with the current time", "`std::uniform_int_distribution` over `steady_clock`"], 0,
                    "mt19937 is fast and statistically good, but its future outputs can be predicted from past ones. Security tokens need a cryptographically secure source."),
            order("Put the lines in order so it times a loop and prints `500500 1`.", [
                "#include <bits/stdc++.h>",
                "int main() {",
                "    auto start = std::chrono::steady_clock::now();",
                "    long long sum = 0; for (int i = 1; i <= 1000; ++i) sum += i;",
                "    auto took = std::chrono::steady_clock::now() - start;",
                "    std::cout << sum << \" \" << (took >= std::chrono::nanoseconds(0)) << \"\\n\";",
                "}",
            ], "Read the clock, do the work, read it again, then report. A steady clock never gives a negative interval.", expect="500500 1"),
        ],
        hook=hook(
            "`steady_clock` is a stopwatch: once started, it only moves forward. `system_clock` is the clock on the station wall: someone can climb up and reset it. Time your race with the stopwatch, and write the departure time from the wall clock.",
            "steady_clock for how long, system_clock for when; seed one engine once.",
        ),
    ),
]

MEDIA = {
    "cpp-mod-move": [
        diagram(
            "Copy vs move of a std::string",
            "A copy allocates a new buffer and copies every character. A move takes the source's pointer and leaves the source empty but valid.",
            [
                box("a", "a", 0, 0, "std::string", "name"),
                box("buf", "\"long UPI note...\"", 2, 0, "heap buffer", "object"),
                box("b", "b = a", 0, 1, "copy", "name"),
                box("buf2", "\"long UPI note...\"", 2, 1, "new buffer, copied", "object"),
                box("c", "c = std::move(a)", 0, 2, "move", "accent"),
                box("empty", "a: empty", 4, 2, "valid, unspecified", "muted"),
            ],
            [
                arrow("a", "buf", "owns", True), arrow("b", "buf2", "owns"),
                arrow("c", "buf", "takes pointer"), arrow("c", "empty", "source left"),
            ],
        ),
    ],
    "cpp-mod-smart-pointers": [
        diagram(
            "shared_ptr, weak_ptr and the control block",
            "Every shared_ptr points at the object and at one control block holding the counts. make_shared puts the object and the block in one allocation.",
            [
                box("s1", "shared_ptr a", 0, 0, "strong", "name"),
                box("s2", "shared_ptr b", 0, 1, "strong", "name"),
                box("w", "weak_ptr w", 0, 2, "doesn't own", "muted"),
                box("cb", "control block", 2, 1, "strong 2, weak 1", "accent"),
                box("obj", "Ticket", 4, 1, "the object", "object"),
            ],
            [
                arrow("s1", "cb"), arrow("s2", "cb"), arrow("w", "cb", "observes", True),
                arrow("cb", "obj", "deletes at strong = 0"),
            ],
        ),
    ],
    "cpp-mod-lambdas": [
        diagram(
            "What a lambda becomes",
            "The compiler writes a class: captures become data members, the body becomes a const operator(). Capturing by reference stores a reference that must not dangle.",
            [
                box("src", "[fee, &total](int x)", 0, 0, "lambda expression", "name"),
                box("cls", "closure class", 2, 0, "unique unnamed type", "accent"),
                box("m1", "int fee", 2, 1, "copy made at creation", "object"),
                box("m2", "int& total", 2, 2, "refers to a local", "object"),
                box("op", "operator()(int) const", 4, 0, "the body", "plain"),
                box("local", "total (local)", 4, 2, "must outlive closure", "muted"),
            ],
            [
                arrow("src", "cls", "compiles to"), arrow("cls", "m1"), arrow("cls", "m2"),
                arrow("cls", "op"), arrow("m2", "local", "reference", True),
            ],
        ),
    ],
    "cpp-mod-ranges": [
        diagram(
            "A lazy view pipeline",
            "Nothing runs when the pipeline is built. Each loop step pulls one element through filter and transform; take stops the pull after three results.",
            [
                box("v", "std::vector v", 0, 0, "the data, owned", "object"),
                box("f", "filter(even)", 1, 0, "skips odd values", "plain"),
                box("t", "transform(sq)", 2, 0, "squares on read", "plain"),
                box("k", "take(3)", 3, 0, "stops early", "plain"),
                box("loop", "for (int x : ...)", 4, 0, "pulls one by one", "accent"),
                box("note", "views hold references", 2, 1, "v must stay alive", "muted"),
            ],
            [
                arrow("v", "f"), arrow("f", "t"), arrow("t", "k"), arrow("k", "loop"),
                arrow("note", "v", None, True),
            ],
        ),
    ],
}
