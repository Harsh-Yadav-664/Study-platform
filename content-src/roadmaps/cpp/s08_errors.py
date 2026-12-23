from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 8,
    "id": "cpp-errors",
    "title": "Errors and exception safety",
    "goal": "Handle failure the C++ way and reason about exception-safety guarantees.",
}

TOPICS = [
    topic(
        "cpp-err-exceptions", "Exceptions: throw, try, catch", "core", 3, 5, 24,
        covers=[
            "Throwing by value and catching by (const) reference",
            "The standard exception hierarchy: logic_error, runtime_error and friends",
            "Handler order: the first matching catch wins, so derived types go first; catch (...)",
            "Stack unwinding runs destructors of every fully built local object",
            "A throwing constructor: no destructor for that object, but its built members are destroyed",
            "Rethrowing with throw; versus throw e;",
            "std::exception_ptr, current_exception and rethrow_exception",
            "Custom exception types derived from std::runtime_error",
            "Cost model: zero-cost happy path, expensive throw",
            "An uncaught exception calls std::terminate",
        ],
        brief=md("""
            - `throw std::runtime_error("UPI timeout");` throws a copy of the object. Catch it **by reference**: `catch (const std::exception& e)`, then `e.what()`.
            - Catching by value **slices** a derived exception down to the base type.
            - The standard types all derive from `std::exception`: `logic_error` (bugs: `out_of_range`, `invalid_argument`) and `runtime_error` (outside world: `overflow_error`, `system_error`), plus `bad_alloc`, `bad_cast`.
            - Handlers are tried **top to bottom**; the first match wins. Put derived types first, `catch (...)` last.
            - On the way out, **stack unwinding** runs destructors of every fully built local. That's why RAII makes cleanup automatic.
            - If a constructor throws, that object's destructor never runs; its finished members and bases are destroyed.
            - `throw;` rethrows the same object. `throw e;` throws a sliced copy.
            - `std::exception_ptr` carries an exception to another thread or a later point.
            - Happy path: nearly free. A throw: microseconds.
            - **Trap:** `throw new MyError(...)` throws a *pointer*, so `catch (const MyError&)` never matches and the object leaks.
        """),
        deep=md("""
            ### How a throw travels
            `throw expr;` copies (or moves) `expr` into a special exception object that lives outside the normal stack. The runtime then walks back up the call stack looking for a `try` block whose `catch` matches the object's type. Every function it leaves gets its locals destroyed in reverse order of construction: this is **stack unwinding**. When a handler matches, unwinding stops and the handler runs. If none matches, `std::terminate` is called and the program aborts (whether the stack is unwound first is up to the implementation; with g++ it isn't, so destructors and buffered output are lost).

            ```cpp
            struct Guard {
                const char* name;
                ~Guard() { std::cout << "release " << name << "\\n"; }
            };
            void pay() {
                Guard lock{"wallet lock"};
                throw std::runtime_error("bank timeout");
            }
            int main() {
                try {
                    Guard log{"log file"};
                    pay();
                } catch (const std::exception& e) {
                    std::cout << "failed: " << e.what() << "\\n";
                }
            }
            // release wallet lock
            // release log file
            // failed: bank timeout
            ```

            Both guards are released **before** the handler runs. That is the whole point of RAII: no `finally` is needed.

            ### Catch by reference
            Matching allows a derived type to bind to a base handler. By value, the handler gets a copy of only the base part (slicing), and virtual calls such as `what()` see the base class. By reference, the original object is used. Use `const&` unless you need to modify the exception before rethrowing.

            Handler order matters: the first match wins, with no "best match" search. `catch (const std::exception&)` placed above `catch (const std::out_of_range&)` swallows everything and the second handler is dead code (g++ warns).

            ### The standard hierarchy
            | type | meaning | thrown by |
            |---|---|---|
            | `std::logic_error` | a bug the caller could have avoided | |
            | `std::out_of_range` | index or key outside the valid range | `vector::at`, `map::at`, `stoi` (too big) |
            | `std::invalid_argument` | input with the wrong form | `stoi("abc")` |
            | `std::runtime_error` | a failure only seen at run time | your I/O code |
            | `std::system_error` | an OS error with an `error_code` | `std::thread`, `<filesystem>` |
            | `std::bad_alloc` | `new` couldn't get memory | `new`, containers |

            ### Custom exception types
            Derive from `std::runtime_error` (or `logic_error`) so callers can catch your type or any standard base, and so `what()` works for free:

            ```cpp
            class PaymentError : public std::runtime_error {
            public:
                PaymentError(const std::string& msg, int code)
                    : std::runtime_error(msg), code_(code) {}
                int code() const noexcept { return code_; }
            private:
                int code_;
            };
            ```

            Keep exception types cheap and safe to copy: the copy constructor of an exception must not throw. `runtime_error` stores its message in a reference-counted buffer for that reason.

            ### Constructors that throw
            An object only exists once its constructor finishes. If the constructor throws, its destructor does **not** run, but every base and member that was already built is destroyed. So a class that grabs two raw resources in its constructor leaks the first when the second throws; holding each in its own RAII member (`std::unique_ptr`, `std::vector`) fixes it.

            ### Rethrowing and exception_ptr
            Inside a handler, `throw;` rethrows the **same** exception object, keeping its full dynamic type. `throw e;` copies `e` by its static type, slicing a derived exception. Use `throw;` to log and pass on.

            `std::exception_ptr p = std::current_exception();` grabs the in-flight exception as a shared handle. Later, perhaps on another thread, `std::rethrow_exception(p)` throws it again. `std::promise` and `std::async` use this to carry a worker's exception into `future::get()`. `std::make_exception_ptr(e)` builds one without throwing.

            ### The cost model
            g++ and Clang use **table-based** ("zero-cost") exceptions: the normal path runs no extra instructions; the compiler stores unwind tables beside the code. A throw is slow: it allocates the exception object, searches the tables and runs destructors, typically thousands of times the cost of a return. It also grows binary size. So use exceptions for **rare** failures (a lost connection, a corrupt file), not for outcomes you expect often (a wrong PIN, a key not in a map).

            Use it when: the failure is rare, can't be handled where it is detected, and a caller several frames up knows what to do.
        """),
        interview=[
            card("Why should you catch exceptions by reference?",
                 "Catching by value copies the exception, slicing a derived type to the handler's type, so virtual functions like `what()` and extra data are lost; the copy can also throw. Catching by `const&` binds to the original object with its full dynamic type.",
                 twists=["`catch (std::exception e)` is given a `PaymentError`. What does `e.what()` call?",
                         "Is there ever a reason to catch by non-const reference?"]),
            card("What is stack unwinding?",
                 "While an exception propagates to a handler, every function it leaves has its fully constructed local objects destroyed in reverse order. It's what makes RAII clean up locks, files and memory on the error path.",
                 twists=["A constructor throws halfway through. Which destructors run?",
                         "If no handler exists at all, are destructors guaranteed to run?"], trap=True),
            card("What's the difference between `throw;` and `throw e;` inside a catch block?",
                 "`throw;` rethrows the current exception object itself, with its full dynamic type. `throw e;` throws a new copy of `e`'s static type, so a derived exception caught as `const std::exception& e` is sliced to `std::exception`.",
                 twists=["What happens if `throw;` runs when no exception is being handled?"], trap=True),
            card("What are 'zero-cost' exceptions and are they really free?",
                 "With table-based unwinding the non-throwing path has no extra instructions; unwind info sits in side tables. Throwing is expensive (allocation, table search, unwinding), and the tables add binary size, and the possibility of a throw can limit some optimisations.",
                 twists=["An API throws `NotFound` for 40% of lookups. What's wrong with that design?"]),
            card("How do you move an exception from a worker thread to the main thread?",
                 "In the worker, catch with `catch (...)` and store `std::current_exception()` in a `std::exception_ptr`; in the main thread call `std::rethrow_exception(p)`. `std::async` and `std::promise::set_exception` do exactly this for you.",
                 twists=["What happens if an exception escapes a `std::thread`'s function?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <stdexcept>
                struct Guard {
                    char c;
                    ~Guard() { std::cout << c; }
                };
                void pay() {
                    Guard g{'b'};
                    throw std::runtime_error("x");
                }
                int main() {
                    try {
                        Guard g{'a'};
                        pay();
                    } catch (const std::exception&) {
                        std::cout << "C";
                    }
                    std::cout << "\\n";
                }
                """, ["baC", "abC", "Cba", "C"], 0,
                    "Unwinding destroys `b` as `pay` exits, then `a` as the try block exits, and only then does the handler run."),
            predict("""
                #include <iostream>
                struct Base { virtual const char* name() const { return "Base"; } virtual ~Base() = default; };
                struct Timeout : Base { const char* name() const override { return "Timeout"; } };
                int main() {
                    try { throw Timeout{}; }
                    catch (Base b) { std::cout << b.name() << "\\n"; }
                    try { throw Timeout{}; }
                    catch (const Base& b) { std::cout << b.name() << "\\n"; }
                }
                """, ["Base\nTimeout", "Timeout\nTimeout", "Base\nBase", "Error: CompileError"], 0,
                    "The by-value handler copies only the Base part (slicing). The reference binds to the real Timeout object."),
            predict("""
                #include <iostream>
                #include <stdexcept>
                #include <vector>
                int main() {
                    std::vector<int> marks{91, 78};
                    try {
                        std::cout << marks.at(5);
                    } catch (const std::exception&) {
                        std::cout << "general\\n";
                    } catch (const std::out_of_range&) {
                        std::cout << "range\\n";
                    }
                }
                """, ["general", "range", "Error: std::out_of_range", "Error: CompileError"], 0,
                    "Handlers are tried in order and `out_of_range` is a `std::exception`, so the first one wins. The second handler is dead code (g++ warns)."),
            predict("""
                #include <iostream>
                #include <stdexcept>
                void relay(bool copy) {
                    try { throw std::out_of_range("seat"); }
                    catch (const std::exception& e) {
                        if (copy) throw e;
                        throw;
                    }
                }
                int main() {
                    for (bool copy : {false, true}) {
                        try { relay(copy); }
                        catch (const std::out_of_range&) { std::cout << "range "; }
                        catch (const std::exception&) { std::cout << "base "; }
                    }
                    std::cout << "\\n";
                }
                """, ["range base", "range range", "base base", "base range"], 0,
                    "`throw;` rethrows the original out_of_range. `throw e;` copies by the static type `std::exception`, so the outer code only sees a base exception."),
            predict("""
                #include <iostream>
                #include <stdexcept>
                struct Part {
                    char c;
                    Part(char ch) : c(ch) { std::cout << c; }
                    ~Part() { std::cout << (char)(c - 32); }
                };
                struct Train {
                    Part engine{'e'};
                    Part coach{'c'};
                    Train() { throw std::runtime_error("no driver"); }
                    ~Train() { std::cout << "T"; }
                };
                int main() {
                    try { Train t; } catch (...) { std::cout << "!"; }
                    std::cout << "\\n";
                }
                """, ["ecCE!", "ecTCE!", "ec!", "ecEC!"], 0,
                    "Both members are fully built, so they are destroyed in reverse (C then E). Train itself never finished construction, so ~Train never runs."),
            predict("""
                #include <iostream>
                #include <string>
                int main() {
                    int pin = std::stoi("12a4");
                    int amount = std::stoi("rupees");
                    std::cout << pin + amount << "\\n";
                }
                """, ["Error: std::invalid_argument", "12", "Error: std::out_of_range", "0"], 0,
                    '`stoi("12a4")` parses the leading 12 and stops. `stoi("rupees")` finds no digits and throws `std::invalid_argument`, which nobody catches, so the program terminates.'),
            predict("""
                #include <exception>
                #include <iostream>
                #include <stdexcept>
                int main() {
                    std::exception_ptr saved;
                    try { throw std::runtime_error("IRCTC busy"); }
                    catch (...) { saved = std::current_exception(); }
                    std::cout << "later: ";
                    try { std::rethrow_exception(saved); }
                    catch (const std::runtime_error& e) { std::cout << e.what() << "\\n"; }
                }
                """, ["later: IRCTC busy", "later: std::exception", "IRCTC busy", "Error: std::runtime_error"], 0,
                    "`current_exception` keeps the exception alive in a shared handle; `rethrow_exception` throws that same object again."),
            fill("Fill in the blank so the log line is written and the caller still sees the original `out_of_range`.", """
                #include <iostream>
                #include <stdexcept>
                void lookup() {
                    try { throw std::out_of_range("PNR"); }
                    catch (const std::exception& e) {
                        std::cout << "log ";
                        ____
                    }
                }
                int main() {
                    try { lookup(); }
                    catch (const std::out_of_range&) { std::cout << "range\\n"; }
                    catch (...) { std::cout << "other\\n"; }
                }
                """, ["throw;", "throw e;", "throw std::exception(e);"], 0,
                 "Only a bare `throw;` rethrows the same object. The other two build a new object of type `std::exception`, which the out_of_range handler won't match.",
                 expect="log range"),
            review("An AI wrote this error path for a ticket booking service. What's the real bug?", """
                #include <iostream>
                #include <stdexcept>
                void book(int seats) {
                    if (seats <= 0)
                        throw new std::invalid_argument("seats must be positive");
                    // ...
                }
                int main() {
                    try { book(0); }
                    catch (const std::exception& e) { std::cout << e.what() << "\\n"; }
                }
                """, ["Line 5: it throws a pointer, so the reference handler never matches, the program terminates and the object leaks",
                      "Line 5: invalid_argument has no string constructor",
                      "Line 10: what() must be called on a copy",
                      "Nothing is wrong"], 0,
                     "Throw objects, not pointers: `throw std::invalid_argument(...)`. A `std::invalid_argument*` only matches a pointer handler, and someone would have to `delete` it."),
            scenario("Your UPI payment service throws `InsufficientBalance` from its hot path. Profiling shows 30% of requests take that path and p99 latency is bad. What do you change?",
                     ["Return a result (status enum, optional or expected) for this common outcome; keep exceptions for rare failures",
                      "Catch the exception closer to the throw so it's cheaper",
                      "Mark the function noexcept so the throw is free",
                      "Switch from runtime_error to logic_error"], 0,
                     "A throw costs far more than a return because of allocation, table lookup and unwinding. A routine business outcome isn't exceptional; model it in the return type."),
            concept("What does 'zero-cost exceptions' mean for g++ on x86-64?",
                    ["Code that doesn't throw runs no extra instructions; the cost is paid when throwing and in unwind tables",
                     "Throwing is as cheap as returning", "Exceptions are compiled away in -O2 builds",
                     "try blocks are free but each catch adds a branch on the happy path"], 0,
                    "Unwind information is kept in side tables read only during a throw. Throwing is slow and the tables cost binary size."),
            order("Put the lines in order: a custom exception type, thrown and caught through its standard base. It prints `UPI-504 gateway timeout`.", [
                "#include <iostream>",
                "#include <stdexcept>",
                "struct UpiError : std::runtime_error { int code; UpiError(int c, const char* m) : std::runtime_error(m), code(c) {} };",
                "int main() {",
                "    try { throw UpiError(504, \"gateway timeout\"); }",
                "    catch (const UpiError& e) { std::cout << \"UPI-\" << e.code << \" \" << e.what() << \"\\n\"; }",
                "}",
            ], "The type must be declared before main, the throw sits in the try block and the handler follows it. Deriving from runtime_error gives `what()` for free.",
                  expect="UPI-504 gateway timeout"),
        ],
        hook=hook(
            "A fire alarm in a mall: you don't finish your shopping. Every shop you walk past on the way out locks its shutter behind you (destructors), and you stop at the first exit with a marshal trained for this alarm (the matching catch).",
            "Throw by value, catch by const reference, let destructors clean up.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/exceptions",
    ),
    topic(
        "cpp-err-safety", "Exception safety guarantees and noexcept", "interview", 3, 5, 26,
        covers=[
            "The guarantees: no-throw, strong (commit or roll back), basic (no leaks, invariants hold), none",
            "The noexcept specifier, conditional noexcept(cond), and noexcept as part of the function type (C++17)",
            "The noexcept(expr) operator: a compile-time question that never evaluates expr",
            "An exception leaving a noexcept function calls std::terminate; the compiler does not check it",
            "Strong guarantee via copy-and-swap: change a copy, commit with a non-throwing swap",
            "noexcept moves and containers: vector moves on growth only if the move can't throw (move_if_noexcept)",
            "Destructors are implicitly noexcept; a second exception during unwinding terminates",
            "When to mark noexcept: moves, swap, destructors, simple getters",
        ],
        brief=md("""
            - **No-throw**: never fails (destructors, `swap`, moves). **Strong**: succeeds, or state is exactly as before. **Basic**: no leaks and invariants hold, but the value may have changed.
            - `void f() noexcept;` promises no exception escapes. `noexcept(cond)` makes the promise conditional.
            - The **`noexcept(expr)` operator** answers at compile time whether `expr` is declared non-throwing. It never runs `expr`.
            - If an exception does leave a `noexcept` function, `std::terminate` is called. The compiler doesn't stop you calling throwing code inside.
            - Strong guarantee recipe: **copy and swap**. Work on a copy, then commit with a swap that can't throw.
            - `std::vector` **moves** elements when it grows only if the move constructor is `noexcept` (or the type can't be copied). Otherwise it copies, to keep `push_back` strong.
            - Destructors are implicitly `noexcept`. A throwing destructor ends the program.
            - **Trap:** a hand-written move constructor without `noexcept` quietly turns every vector reallocation into copies.
        """),
        deep=md("""
            ### The guarantees
            Every function that can fail leaves the program in some state. Exception safety names that state.

            | guarantee | after a throw | typical examples |
            |---|---|---|
            | **no-throw** | never throws | destructors, `swap`, moves of most types, `vector::size` |
            | **strong** | state exactly as before the call | `vector::push_back`, `map::insert` of one element |
            | **basic** | no leaks, invariants hold, value unspecified | inserting a range into a vector in the middle |
            | none | anything, including leaks | raw `new`/`delete` code with no RAII |

            Basic is the minimum every function should give, and RAII gets you there almost for free. Strong costs extra work, so give it where a half-done change would hurt: a bank transfer, a config reload, a booking.

            ### noexcept, the specifier
            `noexcept` on a declaration is a promise: no exception will leave this function. `noexcept(true)` means the same, `noexcept(false)` means "may throw", and any constant expression works in between:

            ```cpp
            template <class T>
            void swap_slots(T& a, T& b) noexcept(std::is_nothrow_move_constructible_v<T> &&
                                                 std::is_nothrow_move_assignable_v<T>);
            ```

            Since C++17 `noexcept` is part of the function **type**: a `void(*)() noexcept` pointer can't point at a function that may throw (the reverse is fine). The old `throw()` spec was removed from the standard in C++20.

            ### noexcept, the operator
            `noexcept(expr)` yields a `bool` constant: `true` if `expr` calls nothing that may throw. Like `sizeof`, it never evaluates `expr`. Writing `noexcept(noexcept(a.swap(b)))` looks odd but just says "I throw exactly when `a.swap(b)` would".

            ### Breaking the promise
            The compiler doesn't verify `noexcept`. A `noexcept` function may call a throwing one; if the exception really reaches the `noexcept` boundary, `std::terminate` is called. Whether the stack is unwound first is implementation-defined, and no outer `catch` gets a chance. That's the trade: callers and the optimiser can rely on "no exception" and skip the unwinding machinery.

            ### Strong guarantee by copy-and-swap
            ```cpp
            void Playlist::add_all(const std::vector<std::string>& songs) {
                std::vector<std::string> next = songs_;       // 1. copy (may throw)
                for (const auto& s : songs) {
                    if (s.empty()) throw std::invalid_argument("blank title");
                    next.push_back(s);                        // 2. change the copy (may throw)
                }
                songs_.swap(next);                            // 3. commit (never throws)
            }
            ```
            If anything throws in steps 1-2, `songs_` was never touched. The same shape gives a strong copy assignment operator:

            ```cpp
            Buffer& operator=(Buffer other) noexcept {   // the copy happens at the call site
                swap(*this, other);
                return *this;
            }
            ```
            The cost: a full copy every time, even when the target already had enough room. That's why `std::vector`'s own copy assignment doesn't promise strong; it reuses existing storage.

            ### noexcept moves and containers
            When a vector grows it builds a new buffer and transfers the old elements. If moving element 3 of 5 threw, the old buffer would already be gutted and `push_back` couldn't roll back. So the vector uses `std::move_if_noexcept`: it moves only when the move constructor is `noexcept` or the type has no copy constructor; otherwise it copies.

            ```cpp
            struct Order {
                std::string id;
                Order(Order&& o) noexcept : id(std::move(o.id)) {}  // without noexcept: copies on growth
                Order(const Order&) = default;
            };
            static_assert(std::is_nothrow_move_constructible_v<Order>);
            ```

            A defaulted or implicit move constructor is `noexcept` automatically when every member's move is, which is one more reason to follow the rule of zero. `std::deque`, `std::optional` and `std::swap` read the same trait.

            ### Destructors
            A destructor is implicitly `noexcept` unless a base or member destructor is `noexcept(false)`. Throwing out of it calls `std::terminate`. Even a destructor declared `noexcept(false)` terminates the program if it throws while another exception is already unwinding the stack. Report cleanup failures another way: an explicit `close()` that can throw (as `std::fstream` offers), a log line, or an error flag.

            ### What to mark
            Mark move constructors, move assignments, `swap`, and small functions that obviously can't fail. Don't mark a function that allocates or calls user code just to look fast: if it ever throws, the program dies.

            Use it when: a failure halfway would leave data inconsistent, or your type will live in standard containers.
        """),
        interview=[
            card("Explain the basic, strong and no-throw exception-safety guarantees.",
                 "Basic: after a throw there are no leaks and invariants hold, but the object's value may have changed. Strong: the operation either completes or has no effect at all (commit or roll back). No-throw: it never fails. Destructors, `swap` and moves should be no-throw because the other two are built on them.",
                 twists=["Which guarantee does `std::vector::push_back` give, and when does it lose it?",
                         "Why can't you build the strong guarantee without at least one no-throw operation?"]),
            card("What happens if an exception escapes a `noexcept` function?",
                 "`std::terminate` is called. No outer handler runs, and whether the stack is unwound first is implementation-defined. The compiler doesn't check the promise; it only warns about an obvious direct `throw`.",
                 twists=["Will the compiler reject a `noexcept` function that calls `std::stoi`?",
                         "Why is it useful that `noexcept` violations terminate instead of propagating?"], trap=True),
            card("Why does `noexcept` on a move constructor matter for `std::vector`?",
                 "On reallocation the vector uses `std::move_if_noexcept`. If the move could throw and the type is copyable, it copies instead so `push_back` keeps the strong guarantee. A missing `noexcept` therefore turns every growth into a full copy.",
                 twists=["Your class has a `= default` move constructor and a `std::string` member. Is the move `noexcept`?",
                         "What would break if vector always moved, even with a move that can throw?"]),
            card("Can a destructor throw?",
                 "Destructors are implicitly `noexcept`, so a throw ends the program through `std::terminate`. You can declare `noexcept(false)`, but a throw during stack unwinding still terminates, and containers assume destructors don't throw. Report cleanup errors through an explicit `close()` or logging instead.",
                 twists=["How does `std::fstream` let you detect a failed close if its destructor can't throw?"], trap=True),
            card("Write a copy assignment operator that gives the strong guarantee.",
                 "Take the parameter by value so the copy is made before anything changes, swap members with `*this` using a non-throwing swap, and return `*this`. If the copy throws, `*this` was never touched.",
                 twists=["What does copy-and-swap cost compared with reusing the existing buffer?",
                         "Why does by-value copy-and-swap also handle self-assignment without a check?"]),
            card("What does `noexcept(noexcept(x.swap(y)))` mean?",
                 "The inner `noexcept` is the operator: a compile-time `bool` saying whether `x.swap(y)` may throw, without calling it. The outer one is the specifier using that `bool`, so the function is non-throwing exactly when that swap is.",
                 twists=["Does `noexcept(log_and_return())` call the function?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                int counted() { std::cout << "called "; return 1; }
                void pay() noexcept {}
                void refund() {}
                int main() {
                    std::cout << noexcept(pay()) << noexcept(refund())
                              << noexcept(counted()) << noexcept(1 + 1) << "\\n";
                }
                """, ["1001", "called 1001", "1111", "1000"], 0,
                    "The operator only checks declarations and never evaluates its operand, so `counted` isn't called. `refund` and `counted` aren't declared `noexcept`; `1 + 1` can't throw."),
            predict("""
                #include <iostream>
                #include <vector>
                struct A { A() = default; A(const A&) { std::cout << "copy"; } A(A&&) { std::cout << "move"; } };
                struct B { B() = default; B(const B&) { std::cout << "copy"; } B(B&&) noexcept { std::cout << "move"; } };
                template <class T> void grow() {
                    std::vector<T> v;
                    v.reserve(1);
                    v.emplace_back();
                    v.emplace_back();   // capacity 1 is full: reallocates
                    std::cout << "\\n";
                }
                int main() { grow<A>(); grow<B>(); }
                """, ["copy\nmove", "move\nmove", "copy\ncopy", "move\ncopy"], 0,
                    "On reallocation the vector moves the old element only if the move constructor is `noexcept`. A's move may throw, so A is copied."),
            predict("""
                #include <iostream>
                #include <stdexcept>
                struct Logger {
                    ~Logger() { throw std::runtime_error("disk full"); }
                };
                int main() {
                    try { Logger l; }
                    catch (const std::exception& e) { std::cout << "caught " << e.what() << "\\n"; }
                }
                """, ["Error: std::runtime_error", "caught disk full", "Error: CompileError", ""], 0,
                    "The destructor is implicitly `noexcept`, so the throw calls `std::terminate` before the handler can run. g++ warns that the throw will always terminate."),
            predict("""
                #include <iostream>
                #include <string>
                #include <type_traits>
                #include <utility>
                struct Heavy { Heavy() = default; Heavy(Heavy&&) {} Heavy& operator=(Heavy&&) { return *this; } };
                template <class T>
                void swap_slots(T& a, T& b) noexcept(std::is_nothrow_move_constructible_v<T>) {
                    T t = std::move(a); a = std::move(b); b = std::move(t);
                }
                int main() {
                    int x = 1, y = 2;
                    std::string s, u;
                    Heavy h, k;
                    std::cout << noexcept(swap_slots(x, y)) << noexcept(swap_slots(s, u))
                              << noexcept(swap_slots(h, k)) << "\\n";
                }
                """, ["110", "111", "100", "000"], 0,
                    "Conditional `noexcept` follows the trait: `int` and `std::string` move without throwing; `Heavy`'s hand-written move has no `noexcept`."),
            predict("""
                #include <iostream>
                #include <stdexcept>
                #include <string>
                #include <vector>
                struct Cart {
                    std::vector<std::string> items;
                    void add_basic(const std::vector<std::string>& more) {
                        for (const auto& m : more) {
                            if (m.empty()) throw std::invalid_argument("blank");
                            items.push_back(m);
                        }
                    }
                    void add_strong(const std::vector<std::string>& more) {
                        auto next = items;
                        for (const auto& m : more) {
                            if (m.empty()) throw std::invalid_argument("blank");
                            next.push_back(m);
                        }
                        items.swap(next);
                    }
                };
                int main() {
                    Cart a{{"rice"}}, b{{"rice"}};
                    std::vector<std::string> more{"dal", "", "atta"};
                    try { a.add_basic(more); } catch (const std::exception&) {}
                    try { b.add_strong(more); } catch (const std::exception&) {}
                    std::cout << a.items.size() << " " << b.items.size() << "\\n";
                }
                """, ["2 1", "1 1", "2 2", "4 1"], 0,
                    "The basic version keeps `dal` when the blank item throws: valid but changed. The strong version only touched its copy, so `b` is exactly as before."),
            fill("Fill in the blank so the vector moves the old element when it grows.", """
                #include <iostream>
                #include <vector>
                struct Seat {
                    Seat() = default;
                    Seat(const Seat&) { std::cout << "copy"; }
                    Seat(Seat&&) ____ { std::cout << "move"; }
                };
                int main() {
                    std::vector<Seat> v;
                    v.reserve(1);
                    v.emplace_back();
                    v.emplace_back();
                    std::cout << "\\n";
                }
                """, ["noexcept", "noexcept(false)", "noexcept(1 > 2)"], 0,
                 "`move_if_noexcept` uses the move only when it is declared non-throwing. `noexcept(false)` and `noexcept(1 > 2)` both evaluate to \"may throw\", so the vector copies.",
                 expect="move"),
            review("An AI wrote this copy assignment for a byte buffer. What's the real problem?", """
                class Buffer {
                    char* data_ = nullptr;
                    std::size_t size_ = 0;
                public:
                    Buffer& operator=(const Buffer& o) {
                        if (this == &o) return *this;
                        delete[] data_;
                        data_ = new char[o.size_];
                        size_ = o.size_;
                        std::copy(o.data_, o.data_ + o.size_, data_);
                        return *this;
                    }
                    ~Buffer() { delete[] data_; }
                };
                """, ["Line 8: if `new` throws, `data_` still points at freed memory, so the destructor deletes it twice",
                      "Line 6: the self-assignment check is wrong",
                      "Line 10: std::copy can't copy char arrays",
                      "Nothing is wrong"], 0,
                     "Freeing before allocating breaks even the basic guarantee. Allocate into a temporary first, then delete and assign, or use copy-and-swap (or just a `std::vector<char>`)."),
            review("An AI wrote this RAII wrapper for a temporary report file. What's wrong?", """
                class TempReport {
                    std::FILE* f_;
                public:
                    explicit TempReport(const char* path) : f_(std::fopen(path, "w")) {
                        if (!f_) throw std::runtime_error("open failed");
                    }
                    ~TempReport() {
                        if (std::fclose(f_) != 0)
                            throw std::runtime_error("flush failed");
                    }
                };
                """, ["Line 9: the destructor is implicitly noexcept, so a failed close terminates the program",
                      "Line 5: constructors can't throw",
                      "Line 4: fopen must be called in the body, not the initializer list",
                      "Nothing is wrong"], 0,
                     "Throwing from a destructor calls `std::terminate`, and during unwinding even `noexcept(false)` wouldn't save it. Offer a `close()` that can throw and have the destructor only log or ignore."),
            scenario("A trading app keeps one million `Order` objects in a `std::vector`. `Order` has a hand-written move constructor. A profile shows every reallocation spending its time in `Order`'s copy constructor. What's the likely fix?",
                     ["Mark the move constructor (and move assignment) `noexcept`",
                      "Switch to `std::list` so nothing is ever copied",
                      "Make the copy constructor `explicit`",
                      "Call `shrink_to_fit` after each insert"], 0,
                     "Without `noexcept`, `move_if_noexcept` picks the copy to protect the strong guarantee. Marking the move `noexcept` (if it truly can't throw) lets the vector move. `reserve` up front also helps."),
            concept("Which statement about `noexcept` is true?",
                    ["An exception reaching a `noexcept` boundary calls `std::terminate`",
                     "The compiler refuses to compile a `noexcept` function that calls a throwing one",
                     "The exception is turned into an error code",
                     "An outer `catch (...)` still catches it"], 0,
                    "`noexcept` is a promise the compiler trusts but doesn't check. Breaking it at run time ends the program."),
            concept("What does the strong guarantee promise?",
                    ["If the call throws, the program state is exactly as before the call",
                     "The call never throws",
                     "If it throws, nothing leaks but values may have changed",
                     "Any exception is caught and logged inside the call"], 0,
                    "Strong means commit or roll back. 'Nothing leaks, values may change' is the basic guarantee; 'never throws' is no-throw."),
            order("Put the statements in order to update a seat list with the strong guarantee. It prints `4 3`.", [
                "std::vector<int> seats{1, 2, 3};",
                "std::vector<int> draft = seats;",
                "draft.push_back(4);",
                "seats.swap(draft);",
                "std::cout << seats.size() << \" \" << draft.size() << \"\\n\";",
            ], "Copy first, change only the copy, then commit with a swap that can't throw. After the swap `draft` holds the old three seats.",
                  expect="4 3"),
        ],
        hook=hook(
            "Editing an exam result sheet: you don't scribble on the only copy. You photocopy it, make every correction on the photocopy, and only when it's all correct do you swap it into the file. If you mess up, the original was never touched.",
            "Do the risky work on a copy; commit with something that can't fail.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/noexcept_spec",
    ),
    topic(
        "cpp-err-alternatives", "Error codes, optional and expected", "interview", 3, 5, 26,
        covers=[
            "Plain error codes and [[nodiscard]]; std::error_code, std::errc and error categories",
            "Library APIs that report through error codes: from_chars, filesystem overloads taking error_code&",
            "std::optional for a value that may be absent, value_or, and bad_optional_access",
            "std::expected<T, E> (C++23): a value or an error, unexpected, and_then / transform / or_else",
            "Assertions and contracts: assert and NDEBUG, static_assert, C++26 contracts (pre, post, contract_assert)",
            "-fno-exceptions in games, embedded and low-latency code, and what it changes",
            "Choosing a strategy per codebase: expected outcomes, rare failures, bugs",
        ],
        brief=md("""
            - **Error codes**: return a status the caller must check. Add `[[nodiscard]]` so ignoring it warns.
            - `std::error_code` carries a number plus a category; compare it with `std::errc` values portably. `<filesystem>` functions have overloads taking `std::error_code&` that never throw.
            - `std::from_chars` returns `{ptr, ec}` instead of throwing: the fastest way to parse numbers.
            - `std::optional<T>` means "maybe a value, no reason given". `value_or(d)` is safe; `.value()` on empty throws `std::bad_optional_access`.
            - `std::expected<T, E>` (**C++23**) holds a value **or** an error explaining why. Chain steps with `and_then` / `transform`.
            - `assert` catches **bugs** in debug builds and vanishes under `NDEBUG`; `static_assert` checks at compile time. C++26 adds contracts.
            - Games, embedded and HFT code often build with `-fno-exceptions`; then `throw` and `try` don't compile.
            - **Trap:** putting work inside `assert(...)`: release builds skip the whole expression.
        """),
        deep=md("""
            Exceptions are one tool. C++ also has return-based errors, and most real codebases mix them on purpose.

            ### Error codes
            The C way: return an `int` or `enum`, put the result in an out-parameter. Cheap and explicit, but easy to ignore. `[[nodiscard]]` makes the compiler warn when a caller drops the return value:

            ```cpp
            enum class PayStatus { ok, insufficient, bank_down };
            [[nodiscard]] PayStatus pay(int paise);
            pay(5000);   // warning: ignoring return value
            ```

            `std::error_code` (from `<system_error>`) is the standard, extensible version: an `int` value plus a pointer to an `error_category` that knows what the number means (`generic_category` for POSIX `errno`, `system_category` for the OS). Compare against `std::errc` enumerators, which match by meaning rather than raw number:

            ```cpp
            std::error_code ec;
            auto n = std::filesystem::file_size("/no/such/dir/ticket.pdf", ec);
            std::cout << bool(ec) << (ec == std::errc::no_such_file_or_directory)
                      << (n == static_cast<std::uintmax_t>(-1)) << "\\n";   // 111
            ```

            Most `<filesystem>` functions come in pairs: one throws `filesystem_error`, the other takes `std::error_code&` and never throws. `std::from_chars` goes further and only reports through `std::errc`:

            ```cpp
            int v = 0;
            std::string_view s = "42abc";
            auto [p, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
            // v == 42, ec == std::errc{}, p points at 'a'
            ```
            On failure it leaves `v` untouched and sets `ec` to `invalid_argument` or `result_out_of_range`. No locale, no allocation, no exceptions: this is what competitive programmers and trading systems use to parse numbers.

            ### std::optional: maybe a value
            Use `optional<T>` when "nothing" is a normal answer and the reason doesn't matter: a seat lookup that finds nobody, the first match in a list.

            ```cpp
            std::optional<int> seat_of(const std::map<std::string, int>& chart, const std::string& name) {
                auto it = chart.find(name);
                if (it == chart.end()) return std::nullopt;
                return it->second;
            }
            int s = seat_of(chart, "Ravi").value_or(-1);
            ```
            `*opt` on an empty optional is undefined behaviour; `.value()` throws `std::bad_optional_access`. C++23 adds `and_then`, `transform` and `or_else` to optional too.

            ### std::expected: a value or a reason (C++23)
            `std::expected<T, E>` (header `<expected>`, needs `-std=c++23`) holds either a `T` or an error `E`. You return a plain `T` on success and `std::unexpected(err)` on failure. Unlike an exception, the possibility of failure is in the type, so callers can't forget it exists.

            ```cpp
            enum class FareError { bad_format, too_high };
            std::expected<int, FareError> parse_fare(std::string_view s) {
                int v = 0;
                auto [p, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
                if (ec != std::errc{} || p != s.data() + s.size()) return std::unexpected(FareError::bad_format);
                if (v > 100000) return std::unexpected(FareError::too_high);
                return v;
            }
            auto total = parse_fare("450").transform([](int f) { return f + 30; });  // expected holding 480
            ```
            `has_value()` or `if (r)` tests it, `*r` reads the value (UB if it holds an error), `r.error()` reads the error (UB if it holds a value), and `r.value()` throws `std::bad_expected_access<E>` on an error. `and_then` chains steps that can fail; `transform` maps the value; `or_else` handles the error. Before C++23, `tl::expected` and Boost.Outcome filled the same role.

            ### Assertions and contracts
            `assert(cond)` from `<cassert>` aborts with file and line when `cond` is false, but only while `NDEBUG` is undefined. Release builds usually define it, so the whole expression disappears, side effects included. Assert **invariants and bugs** ("this index is in range because I just checked"), never user input or I/O results. `static_assert(sizeof(Packet) == 64)` checks at compile time and costs nothing at run time. C++26 adds **contracts**: `pre(...)` and `post(...)` on declarations and `contract_assert(...)` in bodies, with the build choosing whether violations are ignored, observed or enforced.

            ### -fno-exceptions
            Google's C++ style guide bans exceptions, Unreal Engine builds without them by default, and many embedded and low-latency teams turn them off. Reasons: binary size, predictable latency, and old code that isn't exception-safe. With `-fno-exceptions`, g++ rejects `throw` and `try` ("exception handling disabled"), and a standard library failure such as `bad_alloc` can't be caught, so it ends the program. These codebases use error codes, `expected`-style types and asserts throughout.

            ### Choosing a strategy
            | situation | tool |
            |---|---|
            | absence is normal and needs no reason | `std::optional` |
            | failure is common or expected, and the caller needs the reason | `std::expected` or an error code |
            | failure is rare and handled far up the stack | exception |
            | the program has a bug | `assert` / contract, then crash |
            | constructor or operator can't complete | exception (no return value to use) |
            | exceptions banned in the codebase | error codes, `expected`, factory functions |

            The worst choice is mixing them at random. Pick a rule per layer (for example, exceptions inside, error codes at a C API boundary) and convert at the edges.

            Use it when: the failure is part of normal flow (user typed a bad amount, record not found) or exceptions aren't allowed.
        """),
        interview=[
            card("When would you use `std::optional` rather than `std::expected`?",
                 "Use `optional` when absence is a normal, self-explaining result, such as a lookup that finds nothing. Use `expected<T, E>` when the caller needs to know why it failed, such as which validation rule a payment broke.",
                 twists=["A function returns `std::optional<User>` and callers keep asking why it's empty. What should change?"]),
            card("Exceptions or `std::expected`: how do you decide?",
                 "Expected for outcomes that happen often and that the immediate caller handles, because it's cheap and visible in the type. Exceptions for rare failures that must travel many frames to a handler, and where there's no return value, like constructors. Many codebases use both with a clear rule per layer.",
                 twists=["Why can't a constructor report failure through `std::expected`, and what's the usual workaround?",
                         "What does a throw cost compared with returning an `expected` on the error path?"]),
            card("What's the difference between `std::error_code` and `std::error_condition`?",
                 "`error_code` is the exact, platform-specific error (value plus category, such as an OS errno). `error_condition` is a portable meaning you compare against, such as `std::errc::no_such_file_or_directory`. Comparing a code with an `errc` value goes through the category's mapping, so portable code checks conditions.",
                 twists=["Why is comparing `ec.value() == 2` a bad way to check for a missing file?"]),
            card("Can you put a function call with side effects inside `assert`?",
                 "No. When `NDEBUG` is defined, `assert(expr)` expands to nothing, so `expr` isn't evaluated and the side effect disappears in release builds. Do the work first, store the result, then assert on the stored value.",
                 twists=["`assert(queue.pop() == expected_id);` passes every test in debug. What happens in production?"], trap=True),
            card("Why do some game engines and trading firms compile with `-fno-exceptions`?",
                 "To cut binary size and unwind tables, keep latency predictable with no hidden throw paths, and because large legacy code isn't exception-safe. The cost is that every failure must be returned, standard library errors end the program, and `throw`/`try` no longer compile.",
                 twists=["With `-fno-exceptions`, what happens when `new` can't allocate?",
                         "Which standard library features become awkward without exceptions?"]),
        ],
        checks=[
            predict("""
                #include <charconv>
                #include <iostream>
                #include <string_view>
                int main() {
                    int v = 0, w = 7;
                    std::string_view s = "42abc", t = "abc";
                    auto [p, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
                    std::cout << v << " " << (ec == std::errc{}) << " " << (p - s.data()) << "\\n";
                    auto r = std::from_chars(t.data(), t.data() + t.size(), w);
                    std::cout << w << " " << (r.ec == std::errc::invalid_argument) << "\\n";
                }
                """, ["42 1 2\n7 1", "42 0 5\n0 1", "Error: std::invalid_argument", "42 1 2\n0 1"], 0,
                    "`from_chars` stops at the first non-digit and points `p` there. On failure it sets `ec` and leaves the target unchanged, so `w` is still 7. It never throws."),
            predict("""
                #include <iostream>
                #include <map>
                #include <optional>
                #include <string>
                std::optional<int> seat_of(const std::map<std::string, int>& chart, const std::string& name) {
                    auto it = chart.find(name);
                    if (it == chart.end()) return std::nullopt;
                    return it->second;
                }
                int main() {
                    std::map<std::string, int> chart{{"Asha", 14}, {"Kabir", 0}};
                    auto a = seat_of(chart, "Kabir");
                    auto b = seat_of(chart, "Ravi");
                    std::cout << a.has_value() << " " << a.value_or(-1) << " "
                              << b.has_value() << " " << b.value_or(-1) << "\\n";
                }
                """, ["1 0 0 -1", "0 -1 0 -1", "1 0 0 0", "1 14 0 -1"], 0,
                    "Seat 0 is a real value, so `a` holds 0. That's the point of optional over a sentinel: 0 and 'not found' stay different."),
            predict("""
                #include <iostream>
                #include <optional>
                int main() {
                    std::optional<int> otp;
                    std::cout << otp.value() << "\\n";
                }
                """, ["Error: std::bad_optional_access", "0", "Error: RuntimeError", "Error: CompileError"], 0,
                    "`.value()` checks and throws `std::bad_optional_access` on an empty optional; nothing catches it. `*otp` would skip the check and be undefined behaviour."),
            predict("""
                #define NDEBUG
                #include <cassert>
                #include <iostream>
                int main() {
                    int checks = 0, seats = 0;
                    assert(++checks > 0 && seats > 0);
                    std::cout << "booked " << checks << "\\n";
                }
                """, ["booked 0", "booked 1", "Error: RuntimeError", "Error: CompileError"], 0,
                    "With `NDEBUG` defined, `assert` expands to nothing: the condition isn't checked and `++checks` never runs."),
            fill("Fill in the blank so a missing file is reported without an exception.", """
                #include <filesystem>
                #include <iostream>
                #include <system_error>
                int main() {
                    std::error_code ec;
                    auto n = std::filesystem::file_size("/no/such/dir/ticket.pdf", ____);
                    if (ec) std::cout << "missing\\n";
                    else std::cout << n << "\\n";
                }
                """, ["ec", "&ec", "std::error_code{}"], 0,
                 "The non-throwing overload takes an `std::error_code&` lvalue and fills it in. A pointer doesn't match any overload, and a temporary can't bind to a non-const reference.",
                 expect="missing"),
            review("An AI wrote this C++23 helper for a UPI amount field. What's the real bug?", """
                std::expected<long, std::string> parse_paise(std::string_view s);

                long to_rupees(std::string_view s) {
                    auto r = parse_paise(s);
                    return *r / 100;
                }
                """, ["Line 5: `*r` on an expected that holds an error is undefined behaviour; check `r` or use `value_or`/`value()`",
                      "Line 1: expected can't hold a std::string error",
                      "Line 5: integer division should be `/ 100.0`",
                      "Nothing is wrong"], 0,
                     "Dereferencing doesn't check. Test `if (!r)` and handle `r.error()`, or return the expected itself (`r.transform(...)`) so the caller decides."),
            review("An AI wrote this to save an order. What's the problem?", """
                enum class SaveStatus { ok, disk_full, locked };
                SaveStatus save_order(const Order& o);

                void checkout(const Order& o) {
                    save_order(o);
                    send_confirmation_sms(o);
                }
                """, ["Line 5: the status is ignored, so a failed save still sends a confirmation; mark it `[[nodiscard]]` and check it",
                      "Line 1: enum class can't be returned from a function",
                      "Line 6: SMS should be sent before saving",
                      "Nothing is wrong"], 0,
                     "Error codes only work if callers check them. `[[nodiscard]]` on the enum or function makes dropping the result a warning."),
            scenario("You join a low-latency trading team whose build uses `-fno-exceptions`. Your new order parser needs to report malformed messages. What fits?",
                     ["Return an expected-style result (or status code plus out-parameter) and handle it at the call site",
                      "Throw std::invalid_argument and catch it in main",
                      "Call assert on each field so bad messages crash in debug",
                      "Return 0 for bad prices, since prices are never 0"], 0,
                     "With exceptions disabled `throw` doesn't compile. A malformed message from an exchange is normal input, not a bug, so assert is wrong too, and a sentinel hides errors."),
            scenario("An exam-results service validates roll numbers. About 15% of lookups use a mistyped roll number, and the UI must say whether it was badly formatted or simply not found. Which return type fits best?",
                     ["std::expected<Result, LookupError> with an enum for the two reasons",
                      "std::optional<Result>",
                      "Result, throwing an exception on any failure",
                      "Result*, returning nullptr on failure"], 0,
                     "Failure is common and the caller needs the reason. Optional and nullptr lose the reason; a 15% throw rate wastes time on unwinding."),
            concept("What does `assert` from `<cassert>` do in a build with `NDEBUG` defined?",
                    ["Nothing: the condition isn't evaluated at all",
                     "It throws std::logic_error instead of aborting",
                     "It checks the condition but only logs a warning",
                     "It is turned into a static_assert"], 0,
                    "`assert` is a macro that expands to nothing under `NDEBUG`. That's why it's for bugs only, never for validating input."),
            concept("With g++ and `-fno-exceptions`, what happens to code containing `try { ... } catch (...) {}`?",
                    ["It fails to compile: exception handling is disabled",
                     "It compiles and the catch block is ignored",
                     "It compiles and works normally",
                     "It compiles, but throws become error codes"], 0,
                    "g++ reports \"exception handling disabled, use '-fexceptions' to enable\". Code in such builds reports errors through return values."),
            order("Put the lines of this lambda in order. It parses a fare strictly and prints `250 -1`.", [
                "auto parse = [](std::string_view s) -> std::optional<int> {",
                "    int v = 0;",
                "    auto [p, ec] = std::from_chars(s.data(), s.data() + s.size(), v);",
                "    if (ec != std::errc{} || p != s.data() + s.size()) return std::nullopt;",
                "    return v;",
                "};",
                "std::cout << parse(\"250\").value_or(-1) << \" \" << parse(\"25o\").value_or(-1) << \"\\n\";",
            ], "Declare the target, parse, reject anything that failed or left characters unread, then return the value. `\"25o\"` parses 25 but stops early, so it's rejected.",
                  expect="250 -1"),
        ],
        hook=hook(
            "A railway enquiry counter has three answers. \"Here is your seat\" (a value), \"No seat\" (optional: empty), or \"No seat, because the train is cancelled\" (expected: an error with a reason). A fire alarm in the station is different: everyone drops what they're doing, and that's an exception.",
            "Normal failure goes in the return type; rare disaster throws; bugs assert.",
        ),
        docs="https://en.cppreference.com/w/cpp/utility/expected",
    ),
]

MEDIA = {
    "cpp-err-exceptions": [
        diagram(
            "Stack unwinding from pay() to the handler",
            "pay() throws. Its local lock is destroyed, then main's try block exits and the log is destroyed. "
            "Only after both destructors run does the matching catch get control.",
            [
                box("thr", "throw in pay()", 0, 0, "runtime_error", "accent"),
                box("g1", "~Guard wallet lock", 1, 0, "pay's local", "object"),
                box("g2", "~Guard log file", 2, 0, "try block's local", "object"),
                box("h", "catch (const exception&)", 3, 0, "first match wins", "name"),
                box("none", "no matching catch", 1, 1, "std::terminate", "muted"),
            ],
            [
                arrow("thr", "g1", "unwind"), arrow("g1", "g2", "unwind"), arrow("g2", "h", "handled"),
                arrow("thr", "none", "if nobody catches", True),
            ],
        ),
    ],
    "cpp-err-safety": [
        diagram(
            "Copy-and-swap gives the strong guarantee",
            "All the work that can throw happens on a copy. The original is only touched by a swap that cannot throw, "
            "so a failure at any earlier step leaves it exactly as it was.",
            [
                box("orig", "songs_", 0, 0, "original, untouched", "name"),
                box("copy", "next = songs_", 1, 0, "may throw", "object"),
                box("edit", "next.push_back(...)", 2, 0, "may throw", "object"),
                box("swap", "songs_.swap(next)", 3, 0, "noexcept commit", "accent"),
                box("fail", "throw before swap", 2, 1, "songs_ unchanged", "muted"),
            ],
            [
                arrow("orig", "copy", "copy"), arrow("copy", "edit", "change copy"), arrow("edit", "swap", "commit"),
                arrow("edit", "fail", "on error", True),
            ],
        ),
    ],
    "cpp-err-alternatives": [
        diagram(
            "Picking an error strategy",
            "Ask what kind of failure it is. A bug gets an assert. A normal outcome goes in the return type, "
            "optional if no reason is needed, expected if it is. A rare failure handled far away throws.",
            [
                box("q", "Something went wrong", 0, 2, None, "name"),
                box("bug", "A bug in our code?", 1, 0, "assert / contract", "muted"),
                box("norm", "A normal outcome?", 1, 2, "return it", "plain"),
                box("rare", "Rare, handled far up?", 1, 4, "throw", "accent"),
                box("opt", "std::optional", 2, 1, "no reason needed", "object"),
                box("exp", "std::expected", 2, 3, "caller needs why", "object"),
            ],
            [
                arrow("q", "bug"), arrow("q", "norm"), arrow("q", "rare"),
                arrow("norm", "opt", "absent"), arrow("norm", "exp", "with reason"),
            ],
        ),
    ],
}
