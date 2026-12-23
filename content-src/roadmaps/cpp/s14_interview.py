from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 14,
    "id": "cpp-interview",
    "title": "C++ interview rounds",
    "goal": "Handle C++ rapid-fire, implement-it-yourself and design rounds from startups to quant firms.",
}

TOPICS = [
    topic(
        "cpp-iv-rapid-fire", "Rapid-fire C++ theory", "interview", 3, 5, 25,
        covers=[
            "Pointer vs reference; struct vs class",
            "Virtual destructor and what a vtable costs",
            "new vs malloc, delete vs free (and never mixing them)",
            "Stack vs heap; the meanings of static",
            "const vs constexpr (and consteval, constinit); what inline really means",
            "RAII, the rule of zero/three/five and move semantics, one line each",
            "How to answer a rapid-fire round: one-line answer, then one example",
        ],
        brief=md("""
            - **Pointer vs reference:** a pointer holds an address and can be null or reseated; a reference is another name for an object, bound once, never reseated.
            - **struct vs class:** only the defaults differ: `struct` is public, `class` private.
            - **Virtual destructor:** needed to `delete` a derived object through a base pointer; without it, undefined behaviour.
            - **vtable cost:** a hidden pointer per object, an indirect call, lost inlining.
            - `new` allocates **and constructs**; `malloc` only allocates. Pair `new`/`delete`, `new[]`/`delete[]`, `malloc`/`free`.
            - **static:** local = lives for the whole program; namespace scope = internal linkage; member = one per class.
            - `const` = read-only; `constexpr` = usable at compile time; `inline` = may be defined in many translation units.
            - **RAII:** a destructor releases what the constructor acquired.
            - **Trap:** "a reference is just a const pointer". It has no address of its own and can't be null.
        """),
        deep=md("""
            Rapid-fire rounds test whether the basics are automatic. The winning pattern: **one precise sentence, then one tiny example or consequence**. Rambling is scored lower than a crisp answer.

            ### Pointer vs reference
            ```cpp
            int a = 1, b = 2;
            int& r = a;    // r IS a from now on
            r = b;         // copies 2 into a; r is not rebound
            int* p = &a;
            p = &b;        // p now points at b
            ```
            A pointer has its own storage, can be null, can do arithmetic and can point to pointers. A reference can't be null in a valid program, has no "rebinding" syntax, and `sizeof(r)` is the size of the object it names. Use a reference for "must exist" parameters and a pointer for "may be absent" (`std::optional<T&>` only arrives in C++26).

            ### struct vs class
            Only the default access differs, for members **and** for inheritance: `struct D : B` is public inheritance, `class D : B` is private. By convention `struct` marks plain data with no invariants.

            ### Virtual destructor and vtables
            If a class is meant to be deleted through a base pointer, give the base a `virtual` destructor; otherwise `delete base_ptr` on a derived object is undefined behaviour (in practice, the derived destructor never runs and its resources leak). The cost of virtual functions: each object of a polymorphic class carries a **vptr** (usually 8 bytes), each class has a **vtable** in read-only memory, and each virtual call is a load plus an indirect jump the compiler usually can't inline. `final` lets it devirtualise.

            ### new vs malloc
            | | `new T(args)` | `malloc(n)` |
            |---|---|---|
            | what | allocates and runs the constructor | raw bytes only |
            | failure | throws `std::bad_alloc` | returns `nullptr` |
            | size | from the type | you compute it |
            | release | `delete` (runs destructor) | `free` (no destructor) |
            | customise | overload `operator new` | swap the allocator |

            Mixing pairs (`free` on `new`, `delete` on `new[]`) is undefined behaviour. In modern code you rarely write either: use `std::make_unique`, `std::vector` and friends.

            ### Stack vs heap, and static
            Stack memory is the current function's frame: allocation is a pointer bump, freed automatically on return, limited in size (often 8 MB on Linux for the main thread). The heap (free store) is for objects whose size or lifetime isn't known at compile time; it is slower and shared between threads. `static` means three different things:
            - **static local:** initialised the first time control passes it (thread-safe since C++11), destroyed at program exit.
            - **static at namespace scope:** internal linkage, visible only in that translation unit (an unnamed namespace does the same).
            - **static member:** one per class, not per object; a static member function has no `this`.

            ### const, constexpr, consteval, constinit, inline
            - `const`: you promise not to modify it; the value may still be known only at run time.
            - `constexpr` variable: a compile-time constant. `constexpr` function: *can* run at compile time when given constant arguments.
            - `consteval` (C++20): *must* run at compile time. `constinit` (C++20): a static variable initialised at compile time, still mutable later; it kills the static-initialisation-order problem.
            - `inline`: today it means "this definition may appear in many translation units, and they are all the same" (the ODR exception). Whether the call is inlined is the optimiser's choice. `inline` variables (C++17) let you define globals in headers.

            ### The one-liners
            - **RAII:** tie a resource to an object's lifetime; the destructor releases it, so early returns and exceptions can't leak.
            - **Rule of zero:** let members (`std::string`, `std::vector`, `std::unique_ptr`) manage resources, write no special members.
            - **Rule of three/five:** if you write a destructor, copy constructor or copy assignment, you probably need all three, plus the move constructor and move assignment.
            - **Move semantics:** transfer a resource from an object that is about to die instead of copying it; `std::move` only casts to an rvalue, the move constructor does the work.

            Use it when: you have 30 seconds per question. Say the rule, say one consequence, stop.
        """),
        interview=[
            card("Pointer vs reference: give three differences.",
                 "A pointer is an object that can be null, reseated and used for arithmetic; a reference is an alias that must be bound at initialisation and can never be reseated or null. A pointer has its own address; taking the address of a reference gives the referenced object's address.",
                 twists=["`int& r = a; r = b;` What happens to `r`?",
                         "Is a reference 'just a const pointer'? What's wrong with that answer?"], trap=True),
            card("When does a class need a virtual destructor?",
                 "When objects of derived classes may be deleted through a pointer to the base. Then the base destructor must be virtual, or the delete is undefined behaviour. If deletion through the base must never happen, make the base destructor protected and non-virtual instead.",
                 twists=["`std::unique_ptr<Base> p = std::make_unique<Derived>();` Does Base need a virtual destructor?",
                         "Why don't STL containers have virtual destructors?"]),
            card("What does a virtual call cost?",
                 "A vptr in every object (usually 8 bytes), a load of the vtable entry and an indirect call. The bigger cost is that the compiler usually can't inline it, and the indirect branch can mispredict. `final`, or calling through a concrete type, lets the compiler devirtualise.",
                 twists=["A class has 40 virtual functions. How much bigger is each object than with one?"]),
            card("What's the difference between new and malloc?",
                 "`new` computes the size, allocates through `operator new`, runs the constructor and throws `std::bad_alloc` on failure. `malloc` returns raw untyped bytes or `nullptr` and runs no constructor. Each must be released with its own partner: `delete`, `delete[]` or `free`.",
                 twists=["What happens if you `free()` memory you got from `new`?",
                         "How would you make `new` return nullptr instead of throwing?"], trap=True),
            card("List the meanings of `static` in C++.",
                 "A static local lives for the whole program and is initialised once, thread-safely, on first use. A static function or variable at namespace scope has internal linkage. A static data member is shared by all objects; a static member function has no `this`.",
                 twists=["Is a function-local static initialised before `main` starts?"]),
            card("const vs constexpr vs consteval vs constinit?",
                 "`const` means read-only, possibly with a run-time value. `constexpr` means usable in constant expressions (a function *may* run at compile time). `consteval` functions *must* run at compile time. `constinit` forces compile-time initialisation of a static variable that stays mutable.",
                 twists=["Can a `constexpr` function be called with a value read from `std::cin`?"]),
        ],
        checks=[
            predict("""
                int a = 1, b = 2;
                int& r = a;
                r = b;
                r = 5;
                std::cout << a << " " << b << "\\n";
                """, ["5 2", "1 5", "2 5", "5 5"], 0,
                    "`r = b` copies b's value into a; references can't be reseated. Then `r = 5` writes a again."),
            predict("""
                #include <iostream>
                class Account { int balance = 100; };
                int main() {
                    Account acc;
                    std::cout << acc.balance << "\\n";
                }
                """, ["Error: CompileError", "100", "0"], 0,
                    "In a `class`, members are private by default, so `main` can't read `balance`. With `struct` it would print 100."),
            predict("""
                #include <iostream>
                int next_ticket() {
                    static int n = 0;
                    return ++n;
                }
                int main() {
                    next_ticket();
                    next_ticket();
                    std::cout << next_ticket() << "\\n";
                }
                """, ["3", "1", "0", "Error: CompileError"], 0,
                    "A static local is initialised once and keeps its value between calls: 1, 2, 3."),
            predict("""
                #include <cstdlib>
                #include <iostream>
                struct Seat { Seat() { std::cout << "ctor "; } ~Seat() { std::cout << "dtor "; } };
                int main() {
                    Seat* a = new Seat;
                    delete a;
                    void* raw = std::malloc(sizeof(Seat));
                    std::free(raw);
                    std::cout << "\\n";
                }
                """, ["ctor dtor", "ctor dtor ctor dtor", "ctor ctor dtor dtor", "dtor"], 0,
                    "`new` constructs and `delete` destroys. `malloc` and `free` only move raw bytes, so no constructor or destructor runs for them."),
            predict("""
                #include <iostream>
                struct Base { virtual ~Base() { std::cout << "~Base "; } };
                struct Upi : Base { ~Upi() override { std::cout << "~Upi "; } };
                int main() {
                    Base* p = new Upi;
                    delete p;
                    std::cout << "\\n";
                }
                """, ["~Upi ~Base", "~Base", "~Base ~Upi", "~Upi"], 0,
                    "With a virtual destructor, delete runs the most-derived destructor first, then the base one."),
            concept("`Base` has a non-virtual public destructor and `Derived` owns a `std::vector`. What does `Base* p = new Derived; delete p;` do?",
                    ["Undefined behaviour; in practice Derived's destructor is skipped", "Calls both destructors in reverse order",
                     "Compile error", "Calls only Derived's destructor"], 0,
                    "Deleting a derived object through a base pointer without a virtual destructor is undefined behaviour. Typically only ~Base runs and the vector leaks."),
            fill("Fill in the blank so the `static_assert` compiles and the program prints `16`.", """
                #include <iostream>
                ____ int sq(int x) { return x * x; }
                static_assert(sq(4) == 16);
                int main() { std::cout << sq(4) << "\\n"; }
                """, ["constexpr", "const", "inline", "static"], 0,
                 "Only a `constexpr` (or `consteval`) function can be evaluated inside `static_assert`. `const int` as a return type changes nothing, and `inline`/`static` are about linkage.", expect="16"),
            concept("What does `inline` on a function mean in modern C++?",
                    ["The definition may appear in several translation units without breaking the one-definition rule",
                     "The compiler must paste the body at every call", "The function runs at compile time", "The function has internal linkage"], 0,
                    "Inlining calls is the optimiser's decision. The language meaning of `inline` is the ODR exception that lets headers hold definitions."),
            order("Put what `new Ticket(42)` and the later `delete` do in order.", [
                "operator new allocates sizeof(Ticket) bytes",
                "the Ticket(int) constructor runs in that memory",
                "the expression yields a Ticket* to the caller",
                "delete runs ~Ticket() on the object",
                "operator delete returns the bytes to the allocator",
            ], "A new-expression is allocation then construction; a delete-expression is destruction then deallocation. If the constructor throws, the memory is freed automatically."),
            review("An AI wrote this RAII wrapper for a file handle. What's wrong?", """
                class File {
                    std::FILE* f_;
                public:
                    explicit File(const char* path) : f_(std::fopen(path, "r")) {}
                    ~File() { if (f_) std::fclose(f_); }
                    std::FILE* get() const { return f_; }
                };
                """, ["It can be copied: two copies will fclose the same FILE*", "Line 4: `explicit` stops it compiling",
                      "The destructor should call `delete f_`", "Nothing is wrong"], 0,
                     "Rule of three/five: a class with a custom destructor that owns a resource must also handle copying. Delete the copy operations (and add moves) or hold a `std::unique_ptr<FILE, ...>`."),
            scenario("An interviewer fires: \"stack or heap, which is faster and why?\" You have 15 seconds. Which answer scores best?",
                     ["Stack: allocation is a pointer bump, it's freed on return and stays hot in cache; heap needs an allocator call and may contend between threads",
                      "Heap, because it is bigger", "They are the same speed; only the size limit differs", "Stack, because it is stored in CPU registers"], 0,
                     "Name the mechanism (pointer bump vs allocator), then one consequence (cache, contention). Stack memory is ordinary RAM, not registers."),
            concept("Which statement about `std::move` is true?",
                    ["It only casts its argument to an rvalue; a move constructor or assignment does the actual move",
                     "It moves the object's bytes to a new address", "It always leaves the source empty", "It makes the source const"], 0,
                    "`std::move` is `static_cast<T&&>`. Whether anything moves depends on which overload that rvalue selects."),
        ],
        hook=hook(
            "A rapid-fire round is a cricket nets session with a bowling machine: ball after ball, no time to think. You don't invent a stroke for each one; you play the stroke you drilled. Each answer is one clean shot, a single, and back to your crease.",
            "One precise sentence, one example, then stop.",
        ),
    ),
    topic(
        "cpp-iv-implement", "Implement it yourself: vector, shared_ptr, string", "interview", 3, 7, 40,
        covers=[
            "A minimal vector: raw storage, placement new, geometric growth and moves",
            "A minimal unique_ptr (move-only) and shared_ptr (atomic reference count, control block)",
            "Copy-on-write vs small-string optimisation for std::string, and why C++11 banned COW",
            "Exception safety of your implementation: basic vs strong guarantee, move_if_noexcept",
            "What interviewers look for in these rounds",
            "Testing your implementation: self-assignment, aliasing, sanitizers, counting types",
        ],
        brief=md("""
            - **Vector** = pointer + size + capacity. Get raw bytes with `::operator new`, build elements with **placement new**, grow by **doubling** for amortised O(1) `push_back`.
            - On regrowth use `std::move_if_noexcept`: move only if the move can't throw, else copy, so a failure leaves the old buffer intact (**strong guarantee**).
            - **unique_ptr:** delete the copy operations, write moves with `std::exchange`, `delete` in the destructor.
            - **shared_ptr:** a pointer plus a control block with an **atomic** count; the last owner deletes. `make_shared` puts object and block in one allocation.
            - **String:** modern `std::string` uses **SSO** (short text inside the object); C++11 rules made **copy-on-write** non-conforming.
            - Test self-assignment, `v.push_back(v[0])`, and run under `-fsanitize=address,undefined`.
            - **Trap:** `new T[n]` for vector storage default-constructs n objects; use raw memory instead.
        """),
        deep=md("""
            "Write your own vector" or "write a shared_ptr" checks that you know what the library does for you. You won't be asked for allocators or iterators; you will be asked about growth, ownership, copies, moves and what happens when a constructor throws.

            ### A minimal vector
            ```cpp
            template <class T>
            class Vec {
                T* data_ = nullptr;
                std::size_t size_ = 0, cap_ = 0;

                void reallocate(std::size_t n) {
                    T* fresh = static_cast<T*>(::operator new(n * sizeof(T)));
                    std::size_t i = 0;
                    try {
                        for (; i < size_; ++i)
                            ::new (fresh + i) T(std::move_if_noexcept(data_[i]));
                    } catch (...) {
                        std::destroy(fresh, fresh + i);
                        ::operator delete(fresh);
                        throw;                      // old buffer untouched
                    }
                    std::destroy(data_, data_ + size_);
                    ::operator delete(data_);
                    data_ = fresh;
                    cap_ = n;
                }
            public:
                Vec() = default;
                ~Vec() { std::destroy(data_, data_ + size_); ::operator delete(data_); }
                Vec(const Vec& o) : Vec() {
                    reserve(o.size_);
                    for (std::size_t i = 0; i < o.size_; ++i) push_back(o.data_[i]);
                }
                Vec(Vec&& o) noexcept
                    : data_(std::exchange(o.data_, nullptr)),
                      size_(std::exchange(o.size_, 0)), cap_(std::exchange(o.cap_, 0)) {}
                Vec& operator=(Vec o) noexcept { swap(o); return *this; }   // copy-and-swap
                void swap(Vec& o) noexcept {
                    std::swap(data_, o.data_); std::swap(size_, o.size_); std::swap(cap_, o.cap_);
                }
                void reserve(std::size_t n) { if (n > cap_) reallocate(n); }
                void push_back(T x) {                    // by value: safe for v.push_back(v[0])
                    if (size_ == cap_) reallocate(cap_ ? 2 * cap_ : 1);
                    ::new (data_ + size_) T(std::move(x));
                    ++size_;
                }
                T& operator[](std::size_t i) { return data_[i]; }
                std::size_t size() const { return size_; }
            };
            ```
            Points to say out loud:
            - **Raw memory, not `new T[n]`.** That would need a default constructor and would build objects you don't have yet. Placement new builds exactly one object where you say.
            - **Geometric growth.** Doubling makes n pushes cost O(n) copies in total, so O(1) amortised. Growing by a fixed +1 or +10 makes it O(n²). libstdc++ doubles; MSVC grows by 1.5x, which lets freed blocks be reused.
            - **Aliasing.** `v.push_back(v[0])` passes a reference into the buffer that `reallocate` is about to free. Taking `x` by value copies it first. (The real `std::vector` takes `const T&` and handles this internally.)
            - **Copy-and-swap** gives a strong-guarantee assignment that is also safe for self-assignment, at the cost of one extra move.

            ### unique_ptr and shared_ptr
            A `unique_ptr` is small: copy operations `= delete`, a move constructor `p_(std::exchange(o.p_, nullptr))`, a move assignment that deletes the old pointer (guarding `this != &o`), `operator*`, `operator->`, `release`, `reset`.

            A `shared_ptr` needs a **control block**: the strong count, a weak count (for `weak_ptr`) and the deleter. The minimal version:
            ```cpp
            template <class T>
            class SharedPtr {
                T* p_ = nullptr;
                std::atomic<long>* n_ = nullptr;
                void drop() noexcept {
                    if (n_ && n_->fetch_sub(1, std::memory_order_acq_rel) == 1) { delete p_; delete n_; }
                }
            public:
                explicit SharedPtr(T* p) : p_(p) {
                    try { n_ = new std::atomic<long>(1); }
                    catch (...) { delete p; throw; }   // don't leak p if the block can't be made
                }
                SharedPtr(const SharedPtr& o) noexcept : p_(o.p_), n_(o.n_) {
                    if (n_) n_->fetch_add(1, std::memory_order_relaxed);
                }
                SharedPtr& operator=(SharedPtr o) noexcept {
                    std::swap(p_, o.p_); std::swap(n_, o.n_); return *this;
                }
                ~SharedPtr() { drop(); }
            };
            ```
            Increments can be `relaxed` (you already own a reference); the final decrement needs acquire-release so the deleting thread sees every other thread's writes. The count is atomic but the **pointed-to object is not protected**: two threads writing through copies of a `shared_ptr` still race. `std::make_shared` allocates object and control block together (one allocation, better locality), but the memory stays allocated until the last `weak_ptr` dies too.

            ### Strings: COW vs SSO
            Old libstdc++ strings were **copy-on-write**: copies shared one buffer with a count and split on the first write. C++11 made this non-conforming: non-const `operator[]` and `begin()` may not invalidate other references, and the hidden shared count is a data-race trap. GCC switched in version 5. Today all three major libraries use the **small-string optimisation**: a short string lives in a buffer inside the object (up to 15 chars in libstdc++ and MSVC, 22 in libc++), so it needs no heap allocation. The cost: moving an SSO string copies its bytes, and pointers into a short string are invalidated by a move.

            ### Exception safety
            - **Basic:** after an exception, nothing leaks and objects are valid.
            - **Strong:** the operation either completes or has no visible effect.
            - **No-throw:** destructors, swaps and moves should be `noexcept`.

            `std::vector` gives the strong guarantee for `push_back`, which is why it moves elements only when their move constructor is `noexcept`. Forget `noexcept` on your move constructor and every regrowth copies.

            ### What interviewers look for
            Correct ownership (no leak, no double free), the rule of five, `noexcept` moves, an amortised-complexity argument, and that you **name the cases you skipped** (allocators, iterators, `emplace_back`, `insert`).

            ### Testing it
            Use a counting type that logs constructions, copies, moves and destructions, and check the counts balance to zero. Test empty containers, self-assignment, `v.push_back(v[0])`, a type whose copy throws on the third copy, and a moved-from object. Build with `-fsanitize=address,undefined`.

            Use it when: the round says "implement" or "how does X work inside". Code the core, then list what you'd add.
        """),
        interview=[
            card("Why does std::vector double its capacity instead of adding a fixed amount?",
                 "Geometric growth makes the total copying work over n pushes O(n), so each push_back is amortised O(1). Adding a constant k gives about n²/(2k) copies, O(n²) in total. Any factor above 1 works; 1.5 lets the allocator reuse earlier blocks, 2 needs fewer reallocations.",
                 twists=["Your vector grows by +1000 each time. Is push_back still O(1) amortised?",
                         "Why might a growth factor of exactly 2 never reuse previously freed memory?"]),
            card("Your vector's element type has a move constructor that isn't noexcept. What does std::vector do on reallocation?",
                 "It copies instead of moving, through std::move_if_noexcept, if the type is copyable. A throwing move halfway through would leave both buffers partly moved-from, breaking the strong guarantee. If the type is move-only, it moves anyway and the guarantee weakens to basic.",
                 twists=["You added a move constructor and your program got no faster. What did you forget?"], trap=True),
            card("Implement shared_ptr: what goes in the control block and what must be atomic?",
                 "The strong count, the weak count and the deleter (and allocator). Only the counts are atomic: increments can be relaxed, the last decrement needs acquire-release before deleting. The pointed-to object is not synchronised by shared_ptr at all.",
                 twists=["Is `std::shared_ptr` thread-safe?",
                         "Why does make_shared memory stay allocated while a weak_ptr still exists?"], trap=True),
            card("Why is std::string no longer copy-on-write?",
                 "C++11 says non-const operator[], begin() and similar may not invalidate other references or iterators, which COW needs to do when it un-shares; it also made the shared count a concurrency cost. Libraries moved to SSO, which avoids heap allocation for short strings instead.",
                 twists=["After `std::string b = std::move(a);` with a 5-character `a`, is a pointer into a's old characters still valid?"]),
            card("What exception-safety guarantee does your copy-and-swap assignment give, and what does it cost?",
                 "Strong: the copy is made in the parameter before anything changes, then a noexcept swap commits. It is self-assignment safe without a check. The cost is always making a full copy even when the existing buffer is big enough to reuse.",
                 twists=["When would you write a non-copy-and-swap assignment for performance?"]),
            card("How would you test a container you just wrote in an interview?",
                 "A counting element type that tracks live objects and asserts zero at the end, plus edge cases: empty, one element, growth boundaries, self-assignment, pushing an element of itself, a type that throws on copy, and moved-from use. Then run under AddressSanitizer and UBSan.",
                 twists=["Which single test catches a missing destructor call in `reallocate`?"]),
        ],
        checks=[
            predict("""
                #include <cstddef>
                #include <iostream>
                struct Growth {
                    std::size_t size = 0, cap = 0, reallocs = 0;
                    void push() {
                        if (size == cap) { cap = cap ? 2 * cap : 1; ++reallocs; }
                        ++size;
                    }
                };
                int main() {
                    Growth g;
                    for (int i = 0; i < 9; ++i) g.push();
                    std::cout << g.cap << " " << g.reallocs << "\\n";
                }
                """, ["16 5", "9 9", "16 4", "8 4"], 0,
                    "Capacity goes 1, 2, 4, 8, 16: five reallocations for nine pushes. The ninth push finds 8 full and grows to 16."),
            predict("""
                #include <iostream>
                #include <vector>
                struct Ticket {
                    Ticket() = default;
                    Ticket(const Ticket&) { std::cout << "copy "; }
                    Ticket(Ticket&&) { std::cout << "move "; }
                };
                int main() {
                    std::vector<Ticket> v;
                    v.reserve(1);
                    v.emplace_back();
                    v.emplace_back();
                    std::cout << "\\n";
                }
                """, ["copy", "move", "copy copy", "(nothing)"], 0,
                    "The second emplace_back reallocates. The move constructor isn't noexcept, so vector copies the old element to keep the strong guarantee."),
            fill("Fill the blank so the reallocation moves instead of copies and the program prints `move`.", """
                #include <iostream>
                #include <vector>
                struct Ticket {
                    Ticket() = default;
                    Ticket(const Ticket&) { std::cout << "copy "; }
                    Ticket(Ticket&&) ____ { std::cout << "move "; }
                };
                int main() {
                    std::vector<Ticket> v;
                    v.reserve(1);
                    v.emplace_back();
                    v.emplace_back();
                    std::cout << "\\n";
                }
                """, ["noexcept", "noexcept(false)", "override"], 0,
                 "Marking the move constructor `noexcept` tells vector a move can't fail halfway, so it moves. `noexcept(false)` keeps copying; `override` on a constructor doesn't compile.", expect="move"),
            predict("""
                #include <iostream>
                #include <memory>
                int main() {
                    auto a = std::make_shared<int>(500);
                    auto b = a;
                    {
                        auto c = a;
                        std::cout << a.use_count() << " ";
                    }
                    std::cout << a.use_count() << " ";
                    b.reset();
                    std::cout << a.use_count() << "\\n";
                }
                """, ["3 2 1", "3 3 1", "1 1 1", "3 2 2"], 0,
                    "Three owners inside the block, c's destructor drops it to 2, reset on b drops it to 1."),
            predict("""
                #include <iostream>
                #include <utility>
                template <class T>
                class UniquePtr {
                    T* p_;
                public:
                    explicit UniquePtr(T* p) : p_(p) {}
                    ~UniquePtr() { delete p_; }
                    UniquePtr(const UniquePtr&) = delete;
                    UniquePtr(UniquePtr&& o) noexcept : p_(std::exchange(o.p_, nullptr)) {}
                    bool empty() const { return p_ == nullptr; }
                };
                int main() {
                    UniquePtr<int> a(new int(9));
                    UniquePtr<int> b = std::move(a);
                    std::cout << a.empty() << b.empty() << "\\n";
                }
                """, ["10", "01", "00", "Error: CompileError"], 0,
                    "The move constructor steals the pointer and nulls the source with std::exchange, so a is empty (1) and b is not (0)."),
            predict("""
                #include <iostream>
                template <class T>
                class UniquePtr {
                    T* p_;
                public:
                    explicit UniquePtr(T* p) : p_(p) {}
                    ~UniquePtr() { delete p_; }
                    UniquePtr(const UniquePtr&) = delete;
                };
                int main() {
                    UniquePtr<int> a(new int(9));
                    UniquePtr<int> b = a;
                    std::cout << "ok\\n";
                }
                """, ["Error: CompileError", "ok", "Error: RuntimeError"], 0,
                    "The copy constructor is deleted, so `b = a` is rejected at compile time. That is the whole point of a unique owner: no double delete is even possible."),
            review("An AI wrote this copy assignment for a hand-made shared pointer. What's wrong?", """
                SharedPtr& operator=(const SharedPtr& o) {
                    release();          // drop our reference, delete if last
                    ptr_ = o.ptr_;
                    count_ = o.count_;
                    ++*count_;
                    return *this;
                }
                """, ["Self-assignment as the last owner deletes the object, then increments freed memory",
                      "It should return by value", "`++*count_` should be `*count_++`", "Nothing is wrong"], 0,
                     "If `this == &o` and the count is 1, release() frees the object and count, then the code reads them. Increment o's count first, or use copy-and-swap."),
            review("An AI wrote this growth step for a custom vector. What's the problem?", """
                void push_back(const T& x) {
                    if (size_ == cap_) reallocate(cap_ + 8);
                    ::new (data_ + size_) T(x);
                    ++size_;
                }
                """, ["Fixed +8 growth makes n pushes O(n^2); also `x` may point into the buffer reallocate frees",
                      "Placement new can't be used with templates", "It should grow by exactly 1", "Nothing is wrong"], 0,
                     "Constant growth loses amortised O(1). And `v.push_back(v[0])` passes a reference into the old buffer, which is destroyed before `T(x)` runs."),
            concept("Why must a hand-written vector get storage with `::operator new(n * sizeof(T))` instead of `new T[n]`?",
                    ["`new T[n]` constructs n objects, which needs a default constructor and builds objects that don't exist yet",
                     "`new T[n]` is slower to call", "`::operator new` zeroes the memory", "`new T[n]` can't be freed"], 0,
                    "A vector's capacity is space, not objects. Raw memory plus placement new builds each element only when it is added."),
            concept("Which statement about `std::make_shared<T>()` is true?",
                    ["It does one allocation for the object and the control block together",
                     "It makes the object thread-safe", "It frees the object's memory as soon as the strong count hits zero, even with weak_ptrs alive",
                     "It is identical to `std::shared_ptr<T>(new T)` in every way"], 0,
                    "One allocation is faster and cache-friendlier. The trade-off: the whole block, object storage included, lives until the last weak_ptr goes."),
            order("Put a strong-guarantee reallocation in order.", [
                "allocate a new raw buffer of the larger capacity",
                "move_if_noexcept each element into the new buffer (on throw: destroy those built, free it, rethrow)",
                "destroy the elements in the old buffer",
                "free the old buffer",
                "point data_ at the new buffer and update the capacity",
            ], "Nothing in the old buffer is touched until every element has been placed in the new one, so a throw leaves the vector exactly as it was."),
            scenario("An interviewer says \"implement std::vector\". You have 30 minutes. What's the best plan?",
                     ["Agree the scope (push_back, operator[], size, growth, rule of five), code it with raw storage, then say what you skipped",
                      "Start with allocator support and iterators so it's complete", "Wrap a std::vector inside your class",
                      "Use new T[n] and std::copy to keep it short"], 0,
                     "They want ownership, growth and move semantics done right. Agree the scope first, and name allocators, iterators and emplace as known gaps."),
        ],
        hook=hook(
            "A vector is a kirana shop's shelf rack. When the rack fills, the owner doesn't add one shelf at a time; they buy a rack twice the size, carry the stock over, then sell off the old rack. And they only carry goods that won't break on the way: noexcept moves, or careful copies.",
            "Raw space, placement new, double the capacity, noexcept moves.",
        ),
    ),
    topic(
        "cpp-iv-design", "Design rounds in C++: LRU cache, thread-safe queue, logger", "interview", 3, 7, 40,
        covers=[
            "LRU cache with std::list and std::unordered_map, O(1) get and put via splice",
            "Thread-safe bounded queue: mutex, two condition variables, predicates and shutdown",
            "Asynchronous logger: producers enqueue, one writer thread drains, clean shutdown",
            "Rate limiter: token bucket vs fixed and sliding windows, with an injected clock",
            "Object pool: reuse objects, hand them out as unique_ptr with a returning deleter",
            "Trade-offs to discuss out loud: blocking vs dropping, lock granularity, lock-free, testing",
        ],
        brief=md("""
            - **LRU cache:** `std::list` of (key, value) in recency order plus `unordered_map<key, list::iterator>`. `splice` moves a node to the front in O(1) without invalidating iterators.
            - **Bounded queue:** one `mutex`, `not_full` and `not_empty` condition variables, always `wait` with a predicate, and a `close()` that wakes everyone.
            - **Async logger:** `log()` only enqueues; one background thread writes. The destructor closes the queue, lets it drain and joins.
            - **Rate limiter:** a token bucket refills at a fixed rate up to a burst size; pass the clock in so tests are deterministic.
            - **Object pool:** keep released objects in a free list; return a `unique_ptr` whose deleter puts the object back.
            - Say the trade-offs: block or drop when full, one lock or shards, what happens at shutdown.
            - **Trap:** an LRU `get` is a write (it reorders), so a reader lock alone is not enough.
        """),
        deep=md("""
            Design rounds want working core code plus a clear spoken account of the choices. Start by asking the limits: key and value types, capacity, single- or multi-threaded, what to do when full.

            ### LRU cache
            ```cpp
            class LruCache {
                using Entry = std::pair<int, std::string>;      // key, value
                std::size_t cap_;
                std::list<Entry> items_;                         // front = most recent
                std::unordered_map<int, std::list<Entry>::iterator> where_;
            public:
                explicit LruCache(std::size_t cap) : cap_(cap) {}   // reject cap 0 in real code
                std::optional<std::string> get(int key) {
                    auto it = where_.find(key);
                    if (it == where_.end()) return std::nullopt;
                    items_.splice(items_.begin(), items_, it->second);  // O(1), iterator stays valid
                    return it->second->second;
                }
                void put(int key, std::string value) {
                    if (auto it = where_.find(key); it != where_.end()) {
                        it->second->second = std::move(value);
                        items_.splice(items_.begin(), items_, it->second);
                        return;
                    }
                    if (items_.size() == cap_) {                 // evict least recent
                        where_.erase(items_.back().first);
                        items_.pop_back();
                    }
                    items_.emplace_front(key, std::move(value));
                    where_[key] = items_.begin();
                }
            };
            ```
            Why a list: `std::list` iterators survive insertions, erasures elsewhere and `splice`, so the map can store them. With capacity 0, `put` would call `back()` on an empty list (undefined behaviour): reject it in the constructor. Follow-ups: LFU (counts plus a list per frequency), TTL expiry, and thread safety. Since `get` reorders the list, use a plain `std::mutex`, then **shard** by key hash (N caches, N locks) to cut contention.

            ### Thread-safe bounded queue
            ```cpp
            template <class T>
            class BoundedQueue {
                std::mutex m_;
                std::condition_variable not_full_, not_empty_;
                std::deque<T> q_;
                std::size_t cap_;
                bool closed_ = false;
            public:
                explicit BoundedQueue(std::size_t cap) : cap_(cap) {}
                bool push(T x) {
                    std::unique_lock lk(m_);
                    not_full_.wait(lk, [&] { return q_.size() < cap_ || closed_; });
                    if (closed_) return false;
                    q_.push_back(std::move(x));
                    lk.unlock();
                    not_empty_.notify_one();
                    return true;
                }
                std::optional<T> pop() {
                    std::unique_lock lk(m_);
                    not_empty_.wait(lk, [&] { return !q_.empty() || closed_; });
                    if (q_.empty()) return std::nullopt;     // closed and drained
                    T x = std::move(q_.front());
                    q_.pop_front();
                    lk.unlock();
                    not_full_.notify_one();
                    return x;
                }
                void close() {
                    { std::lock_guard lk(m_); closed_ = true; }
                    not_full_.notify_all();
                    not_empty_.notify_all();
                }
            };
            ```
            The predicate form of `wait` loops for you, which handles **spurious wakeups** and stolen wakeups. Notifying after unlocking saves a woken thread from blocking straight away on the mutex. `pop` returns `std::optional` instead of a separate `empty()` + `front()`: two calls would race between them.

            ### Asynchronous logger
            ```cpp
            class AsyncLogger {
                BoundedQueue<std::string> q_{4096};   // declared BEFORE writer_: built first
                std::thread writer_;
            public:
                AsyncLogger() : writer_([this] { while (auto line = q_.pop()) std::fputs(line->c_str(), stdout); }) {}
                ~AsyncLogger() { q_.close(); writer_.join(); }   // drain, then stop
                void log(std::string line) { q_.push(std::move(line)); }
            };
            ```
            Members are constructed in declaration order, so the queue must come before the thread that uses it. Choices to name: block producers when full (no loss, but a slow disk stalls the hot path) or **drop and count** (trading systems usually do this); format on the caller or on the writer thread (formatting late means copying raw arguments); batching writes; flushing on crash.

            ### Rate limiter
            A **token bucket** holds up to `burst` tokens and gains `rate` per second; each request spends one. It allows short bursts and a steady average. A **fixed window** counter ("100 per minute") is simplest but lets 200 through around a window boundary. A **sliding log** of timestamps is exact but stores every request. For tests, pass `now` into `allow(now)` instead of reading the clock inside. For a per-user limiter (say, OTP requests per phone number), keep a map of buckets and evict idle ones.

            ### Object pool
            Allocation is slow on hot paths, so pre-create objects and recycle them:
            ```cpp
            template <class T>
            class ObjectPool {
                std::vector<std::unique_ptr<T>> free_;
            public:
                struct Return { ObjectPool* pool; void operator()(T* p) const { pool->free_.emplace_back(p); } };
                using Handle = std::unique_ptr<T, Return>;
                Handle acquire() {
                    if (free_.empty()) return Handle(new T(), Return{this});
                    T* p = free_.back().release();
                    free_.pop_back();
                    return Handle(p, Return{this});
                }
            };
            ```
            Say the catches: the pool must outlive every handle, reused objects carry old state (reset them), the free list's `emplace_back` can allocate inside a deleter (reserve up front), and this version is single-threaded.

            ### Trade-offs to say out loud
            - Block, drop, or overwrite oldest when full (back-pressure).
            - One coarse lock first; measure; then shards or a lock-free ring buffer.
            - Shutdown: who stops first, and are queued items processed or discarded?
            - Testing: a fake clock, deterministic thread tests (sum of all items), ThreadSanitizer.

            Use it when: the prompt names a system component. Clarify, code the core, then talk trade-offs.
        """),
        interview=[
            card("Design an LRU cache with O(1) get and put.",
                 "A doubly linked list (std::list) in recency order plus a hash map from key to list iterator. get looks up the iterator and splices the node to the front; put updates or inserts at the front and, when full, erases the back node and its map entry.",
                 twists=["Why can the map safely store list iterators but not vector indices?",
                         "What does your put do with capacity 0?"]),
            card("Make your LRU cache thread-safe. Would a std::shared_mutex with shared locks for get help?",
                 "No: get moves the entry to the front, which writes the list, so it needs an exclusive lock. Use one mutex, then shard the cache by key hash so different keys rarely contend. Approximate LRU (clock algorithm, sampled eviction) cuts the cost further.",
                 twists=["Which is the read-mostly operation in an LRU cache, if any?"], trap=True),
            card("Why must condition_variable::wait be called in a loop or with a predicate?",
                 "Wakeups can be spurious, and another thread may grab the item between the notify and this thread reacquiring the mutex. The predicate re-checks the real condition under the lock every time.",
                 twists=["Your queue uses `if (q.empty()) cv.wait(lk);`. Under what interleaving does pop() crash?"]),
            card("How do you shut down a producer-consumer pipeline cleanly?",
                 "Set a closed flag under the mutex, notify_all on both condition variables, let consumers drain what's left and return an empty optional when closed and empty, reject further pushes, then join the threads.",
                 twists=["What happens if the logger's destructor joins the writer thread without closing the queue first?"]),
            card("Token bucket vs fixed window rate limiting?",
                 "A token bucket refills continuously up to a burst cap, so it smooths traffic and allows controlled bursts. A fixed window just counts per interval, so up to twice the limit can pass around a boundary. Sliding logs are exact but cost memory per request.",
                 twists=["A limit is 5 OTPs per minute. How many can a fixed-window limiter let through in 2 seconds?"]),
            card("When does an object pool help, and what are its risks?",
                 "When allocation or construction is expensive and objects are short-lived on a hot path (orders, network buffers). Risks: stale state in recycled objects, handles outliving the pool, unbounded growth, and thread safety of the free list.",
                 twists=["Why return a unique_ptr with a custom deleter instead of a raw pointer from acquire()?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <list>
                #include <optional>
                #include <string>
                #include <unordered_map>
                class Lru {
                    using E = std::pair<int, std::string>;
                    std::size_t cap_;
                    std::list<E> items_;
                    std::unordered_map<int, std::list<E>::iterator> where_;
                public:
                    explicit Lru(std::size_t c) : cap_(c) {}
                    std::string get(int k) {
                        auto it = where_.find(k);
                        if (it == where_.end()) return "-";
                        items_.splice(items_.begin(), items_, it->second);
                        return it->second->second;
                    }
                    void put(int k, std::string v) {
                        if (auto it = where_.find(k); it != where_.end()) {
                            it->second->second = v;
                            items_.splice(items_.begin(), items_, it->second);
                            return;
                        }
                        if (items_.size() == cap_) { where_.erase(items_.back().first); items_.pop_back(); }
                        items_.emplace_front(k, v);
                        where_[k] = items_.begin();
                    }
                };
                int main() {
                    Lru c(2);
                    c.put(1, "pune");
                    c.put(2, "agra");
                    c.get(1);
                    c.put(3, "goa");
                    std::cout << c.get(1) << " " << c.get(2) << " " << c.get(3) << "\\n";
                }
                """, ["pune - goa", "- agra goa", "pune agra -", "pune agra goa"], 0,
                    "get(1) makes key 1 the most recent, so putting 3 evicts key 2, the least recently used."),
            predict("""
                #include <algorithm>
                #include <iostream>
                struct Bucket {
                    long tokens = 3, burst = 3, last = 0;    // 1 token per 100 ms
                    bool allow(long now) {
                        long add = (now - last) / 100;
                        if (add > 0) { tokens = std::min(burst, tokens + add); last += add * 100; }
                        if (tokens == 0) return false;
                        --tokens;
                        return true;
                    }
                };
                int main() {
                    Bucket b;
                    for (long t : {0, 0, 0, 0, 50, 120, 250}) std::cout << b.allow(t);
                    std::cout << "\\n";
                }
                """, ["1110011", "1111111", "1110001", "1110000"], 0,
                    "Three tokens allow the first burst of three; the fourth at t=0 and the one at t=50 find none. One token refills by t=100 (used at 120) and another by t=200 (used at 250)."),
            predict("""
                #include <condition_variable>
                #include <deque>
                #include <iostream>
                #include <mutex>
                #include <optional>
                #include <thread>
                class Q {
                    std::mutex m_;
                    std::condition_variable cv_;
                    std::deque<int> q_;
                    bool closed_ = false;
                public:
                    void push(int x) { { std::lock_guard lk(m_); q_.push_back(x); } cv_.notify_one(); }
                    void close() { { std::lock_guard lk(m_); closed_ = true; } cv_.notify_all(); }
                    std::optional<int> pop() {
                        std::unique_lock lk(m_);
                        cv_.wait(lk, [&] { return !q_.empty() || closed_; });
                        if (q_.empty()) return std::nullopt;
                        int x = q_.front(); q_.pop_front();
                        return x;
                    }
                };
                int main() {
                    Q q;
                    long sum = 0;
                    std::thread consumer([&] { while (auto x = q.pop()) sum += *x; });
                    for (int i = 1; i <= 100; ++i) q.push(i);
                    q.close();
                    consumer.join();
                    std::cout << sum << "\\n";
                }
                """, ["5050", "0", "a different number on every run", "Error: RuntimeError"], 0,
                    "close() lets the consumer drain everything already queued before pop returns nullopt, so all 100 items are summed. Thread timing changes the order, not the total."),
            fill("Fill the blank so `get` moves the found entry to the front in O(1).", """
                #include <iostream>
                #include <list>
                #include <string>
                #include <unordered_map>
                int main() {
                    std::list<std::pair<int, std::string>> items{{1, "a"}, {2, "b"}, {3, "c"}};
                    std::unordered_map<int, std::list<std::pair<int, std::string>>::iterator> where;
                    for (auto it = items.begin(); it != items.end(); ++it) where[it->first] = it;
                    auto it = where.find(3);
                    items.splice(items.begin(), items, ____);
                    for (auto& [k, v] : items) std::cout << v;
                    std::cout << "\\n";
                }
                """, ["it->second", "it", "it->first"], 0,
                 "splice needs the list iterator, which is the map entry's value. `it` is a map iterator and `it->first` is the key; neither compiles.", expect="cab"),
            review("An AI wrote this pop() for a thread-safe queue. What's wrong?", """
                int pop() {
                    std::unique_lock<std::mutex> lk(m_);
                    if (q_.empty()) cv_.wait(lk);
                    int x = q_.front();
                    q_.pop_front();
                    return x;
                }
                """, ["Line 3: `if` instead of a loop/predicate; a spurious or stolen wakeup reaches front() on an empty deque",
                      "Line 2: unique_lock can't be used with condition variables", "Line 4: should use `back()`", "Nothing is wrong"], 0,
                     "After waking, the queue may still be empty (spurious wakeup, or another consumer took the item). Use `cv_.wait(lk, [&]{ return !q_.empty(); })`."),
            review("An AI wrote this async logger. What breaks?", """
                class Logger {
                    std::thread writer_;
                    BoundedQueue<std::string> q_{1024};
                public:
                    Logger() : writer_([this] { while (auto s = q_.pop()) write(*s); }) {}
                    ~Logger() { q_.close(); writer_.join(); }
                };
                """, ["writer_ is declared first, so the thread can use q_ before q_ is constructed",
                      "The destructor should call detach()", "A lambda can't capture `this`", "Nothing is wrong"], 0,
                     "Members are constructed in declaration order regardless of the initialiser list. The thread starts while q_'s mutex and deque are still raw memory. Declare q_ first."),
            review("An AI wrote get() for an LRU cache. What's the problem?", """
                std::optional<std::string> get(int key) {
                    auto it = values_.find(key);          // unordered_map<int, std::string>
                    if (it == values_.end()) return std::nullopt;
                    order_.remove(key);                   // std::list<int>
                    order_.push_front(key);
                    return it->second;
                }
                """, ["`order_.remove(key)` scans the whole list, so get is O(n), not O(1)",
                      "It should return a reference to the value", "push_front invalidates the map", "Nothing is wrong"], 0,
                     "list::remove walks every node. Store list iterators in the map and use splice to move the node in O(1)."),
            scenario("You're designing the logger for a trading engine's hot path. The disk stalls for 200 ms. What should `log()` do when the queue is full?",
                     ["Drop the message and increment a dropped counter, so the trading thread never blocks",
                      "Block until there's space, so no line is lost", "Grow the queue without limit", "Write synchronously to disk instead"], 0,
                     "On a latency-critical path, blocking turns a disk stall into a trading stall. Dropping with a counter keeps latency bounded and makes the loss visible. In an audit log you'd choose differently, and say so."),
            concept("Why does an LRU cache use `std::list` instead of `std::vector` for the recency order?",
                    ["List iterators stay valid when other nodes move or are erased, and splice is O(1)",
                     "Lists use less memory per element", "Vectors can't store pairs", "Lists are cache-friendlier"], 0,
                    "The map stores positions; only a node-based list keeps those positions stable while entries move. Lists are actually worse for cache locality, a trade-off to mention."),
            concept("A fixed-window limiter allows 100 requests per minute. What's the most it can let through in any 2-second span?",
                    ["200: 100 in the last second of one window, 100 in the first second of the next", "100", "101", "It depends on the token rate"], 0,
                    "Counters reset at the boundary, so bursts on both sides combine. Token buckets or sliding windows avoid this."),
            order("Put a clean async-logger shutdown in order.", [
                "the destructor sets closed = true under the mutex",
                "it calls notify_all so the waiting writer wakes",
                "the writer pops and writes every line still queued",
                "pop() sees closed and empty, returns nullopt, and the writer loop ends",
                "the destructor's join() returns and the queue is destroyed",
            ], "Close, wake, drain, exit, join. Joining before closing would wait forever on an empty queue."),
        ],
        hook=hook(
            "An LRU cache is the UPI app's recent-contacts strip. Pay someone and they jump to the front; the strip has room for a few faces, so whoever you haven't paid the longest falls off the end. The phonebook (the map) tells you instantly where each face sits on the strip (the list).",
            "Map finds the node, list keeps the order, splice moves it, back gets evicted.",
        ),
    ),
    topic(
        "cpp-iv-output", "Tricky \"what does this print\" rounds", "interview", 3, 6, 35,
        covers=[
            "Order of construction and destruction: bases, members in declaration order, statics and globals",
            "Virtual calls from constructors and destructors call the current class's version",
            "Integer promotion and unsigned surprises: char arithmetic, signed vs unsigned comparison, size() - 1",
            "Static variables in functions: initialised once, on first call, destroyed in reverse order",
            "Copy vs move in returns: guaranteed elision, NRVO, implicit move, return std::move",
            "Default arguments with virtual functions come from the static type",
            "Object slicing and member initialiser order as bonus traps",
        ],
        brief=md("""
            - **Construction:** base classes, then members **in declaration order**, then the constructor body. Destruction is the exact reverse.
            - A **virtual call inside a constructor or destructor** calls that class's own version, never a derived override.
            - `char`, `short` and `unsigned char` are **promoted to int** in arithmetic: `'A' + 1` prints `66`.
            - Mixing signed and unsigned converts to unsigned: `-1 < 0u` is `false`; an empty vector's `size() - 1` is huge.
            - A **function-local static** is initialised on the first call only, with that call's arguments.
            - `return T{};` never copies (C++17). `return param;` moves. `return std::move(local);` blocks NRVO.
            - **Default arguments** are picked by the static type: `base_ref.show()` uses Base's default with Derived's body.
            - **Trap:** the member initialiser list's order doesn't matter; declaration order does.
        """),
        deep=md("""
            These rounds hand you 10-20 lines and ask for the exact output. Trace object lifetimes line by line, and know which rules are fixed by the standard and which are compiler choices.

            ### Construction and destruction order
            ```cpp
            struct M { const char* n; M(const char* s) : n(s) { std::cout << "M" << n << " "; }
                       ~M() { std::cout << "~M" << n << " "; } };
            struct B { B() { std::cout << "B "; } ~B() { std::cout << "~B "; } };
            struct D : B {
                M y{"y"}, x{"x"};
                D() : x("x"), y("y") { std::cout << "D "; }   // list order ignored
                ~D() { std::cout << "~D "; }
            };
            int main() { D d; std::cout << "| "; }
            // B My Mx D | ~D ~Mx ~My ~B
            ```
            Bases first (left to right, virtual bases before all), then members in declaration order, then the body. Destruction runs the body, then members in reverse, then bases. Because the list order is ignored, `S(int v) : b(v), a(b + 1)` with `a` declared first reads `b` before it is set: undefined behaviour. `-Wreorder` warns.

            Globals in one file are built top to bottom before `main` and destroyed in reverse after it. Function-local statics are built on first use and destroyed in reverse order of construction, mixed in with the globals. Across files, global order is unspecified: the **static initialisation order fiasco**. Fix it with a function-local static or `constinit`.

            ### Virtual calls during construction
            While `Base`'s constructor runs, the object *is* a `Base`: the vptr points at Base's vtable, and the Derived part doesn't exist yet. So a virtual call there runs `Base::hello`. The same holds in destructors, in reverse. Calling a **pure** virtual function this way is undefined behaviour (often "pure virtual method called" and an abort).

            ### Promotions and unsigned traps
            ```cpp
            unsigned char a = 200, b = 100;
            std::cout << a + b << " " << (-1 < 0u) << " " << ('A' + 1) << "\\n";   // 300 0 66
            std::vector<int> v;
            for (std::size_t i = 0; i < v.size() - 1; ++i) { /* runs ~forever */ }
            ```
            Types smaller than `int` become `int` before arithmetic, so `a + b` doesn't wrap. When `int` meets `unsigned int`, the int converts to unsigned: `-1` becomes the largest unsigned value. `size()` is unsigned, so `0 - 1` wraps. Write `i + 1 < v.size()`, or use `std::ssize(v)` (C++20). Signed overflow is undefined behaviour; unsigned wraps by rule.

            ### Statics inside functions
            ```cpp
            int first_seen(int x) { static int first = x; return first; }
            // first_seen(5) -> 5, first_seen(9) -> 5
            ```
            The initialiser runs once, on the first call, even with a different argument later. Initialisation is thread-safe (C++11 "magic statics"); later writes are not.

            ### Copies and moves in returns
            ```cpp
            T make() { return T{}; }                 // prvalue: guaranteed elision, nothing printed
            T pass(T t) { return t; }                // parameter: never elided, implicitly MOVED
            T named() { T t; return t; }             // NRVO: usually elided, but not guaranteed
            T bad() { T t; return std::move(t); }    // forces a move, NRVO impossible
            T global; T get() { return global; }     // not local: COPIED
            ```
            Since C++17, returning a prvalue of the same type constructs straight into the caller's object; the copy/move constructor needn't even exist. NRVO is an optimisation GCC and Clang do in simple cases, so interviewers who ask "what prints" about it are testing whether you know it's not guaranteed. Returning a local or parameter by name is treated as an rvalue first (implicit move); C++23 widened this further.

            ### Default arguments and virtual functions
            ```cpp
            struct Base { virtual void show(int n = 1) { std::cout << "Base" << n; } virtual ~Base() = default; };
            struct Derived : Base { void show(int n = 2) override { std::cout << "Derived" << n; } };
            Derived d; Base& r = d;
            r.show();   // Derived1
            ```
            Default arguments are filled in at compile time from the declaration the compiler sees (the static type); the function body is chosen at run time. Never give overrides different defaults.

            ### Slicing
            Passing a `Derived` to a function taking `Base` **by value** copies only the Base part, and the copy's vptr is Base's. Virtual calls on it run Base's version. Take polymorphic objects by reference or pointer.

            Use it when: you see objects with printing constructors, unsigned types, statics or virtuals. Trace lifetimes, then apply the rule.
        """),
        interview=[
            card("In what order are bases and members constructed, and does the initialiser list change it?",
                 "Virtual bases first, then direct bases left to right, then non-static members in declaration order, then the constructor body. The initialiser list's order changes nothing; destruction is exactly the reverse.",
                 twists=["`S(int v) : b(v), a(b + 1) {}` with `int a; int b;` declared in that order. What is a?",
                         "Why does the compiler insist destruction mirror construction?"], trap=True),
            card("What happens when a constructor calls a virtual function?",
                 "It calls the version from the class whose constructor is running, because the derived part hasn't been built and the vptr points to the current class's vtable. Calling a pure virtual function that way is undefined behaviour.",
                 twists=["Does the same apply in destructors?",
                         "How would you get derived-specific setup after construction? (factory function or a two-phase init)"]),
            card("Why does `if (-1 < 0u)` evaluate to false?",
                 "The usual arithmetic conversions turn the int into unsigned int when they meet, so -1 becomes UINT_MAX, which is not less than 0. Compilers warn with -Wsign-compare.",
                 twists=["`for (size_t i = 0; i < v.size() - 1; ++i)` with an empty v. What happens?"], trap=True),
            card("Which returns are guaranteed not to copy?",
                 "Returning a prvalue of the return type (`return T{};`) is guaranteed elision since C++17. Returning a local or parameter by name is at worst a move. NRVO for named locals is optional. `return std::move(local)` forces a move and disables NRVO.",
                 twists=["Why is `return std::move(x);` called a pessimisation?",
                         "Does `T f() { return T{}; }` compile if T's copy and move constructors are deleted?"]),
            card("A virtual function has default argument 1 in Base and 2 in Derived. What does `base_ref.f()` pass?",
                 "1. Default arguments are bound statically from the type of the expression, while the body is chosen dynamically, so Derived's body runs with Base's default.",
                 twists=["How would you design it so this can't confuse anyone? (non-virtual public function with the default, calling a virtual one)"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct M {
                    const char* n;
                    M(const char* s) : n(s) { std::cout << "M" << n << " "; }
                    ~M() { std::cout << "~M" << n << " "; }
                };
                struct B { B() { std::cout << "B "; } ~B() { std::cout << "~B "; } };
                struct D : B {
                    M y{"y"};
                    M x{"x"};
                    D() : x("x"), y("y") { std::cout << "D "; }
                    ~D() { std::cout << "~D "; }
                };
                int main() { D d; std::cout << "| "; }
                """, ["B My Mx D | ~D ~Mx ~My ~B", "B Mx My D | ~D ~My ~Mx ~B", "My Mx B D | ~B ~D ~Mx ~My", "B My Mx D | ~B ~My ~Mx ~D"], 0,
                    "Base, then members in declaration order (y before x, whatever the list says), then the body. Destruction reverses it exactly."),
            predict("""
                #include <iostream>
                struct Base {
                    Base() { hello(); }
                    virtual void hello() { std::cout << "Base "; }
                    virtual ~Base() = default;
                };
                struct Derived : Base {
                    Derived() { hello(); }
                    void hello() override { std::cout << "Derived "; }
                };
                int main() { Derived d; }
                """, ["Base Derived", "Derived Derived", "Base Base", "Derived Base"], 0,
                    "During Base's constructor the object is still only a Base, so Base::hello runs. Once Derived's constructor runs, the override is live."),
            predict("""
                unsigned char a = 200, b = 100;
                std::cout << a + b << " " << (-1 < 0u) << " " << ('A' + 1) << "\\n";
                """, ["300 0 66", "44 1 B", "300 1 66", "44 0 66"], 0,
                    "Small types promote to int, so 200 + 100 is 300 and 'A' + 1 is the int 66. In `-1 < 0u` the -1 converts to a huge unsigned value."),
            predict("""
                #include <iostream>
                int first_seen(int x) {
                    static int first = x;
                    return first;
                }
                int main() {
                    std::cout << first_seen(5) << " ";
                    std::cout << first_seen(9) << "\\n";
                }
                """, ["5 5", "5 9", "9 9", "0 9"], 0,
                    "The static's initialiser runs only on the first call. Later calls skip it, so 9 is ignored."),
            predict("""
                #include <iostream>
                struct L {
                    const char* n;
                    L(const char* s) : n(s) { std::cout << "+" << n; }
                    ~L() { std::cout << "-" << n; }
                };
                L g("g");
                void f() { static L s("s"); }
                int main() {
                    std::cout << "[main]";
                    f();
                    f();
                    std::cout << "[end]";
                }
                """, ["+g[main]+s[end]-s-g", "+g+s[main][end]-g-s", "+g[main]+s+s[end]-s-s-g", "+g[main]+s[end]-g-s"], 0,
                    "The global is built before main; the local static on the first call only. After main, statics are destroyed in reverse order of construction."),
            predict("""
                #include <iostream>
                #include <utility>
                struct T {
                    T() {}
                    T(const T&) { std::cout << "copy "; }
                    T(T&&) { std::cout << "move "; }
                };
                T make() { return T{}; }
                T pass(T t) { return t; }
                T bad() { T t; return std::move(t); }
                int main() {
                    T a = make();
                    std::cout << "| ";
                    T b = pass(T{});
                    std::cout << "| ";
                    T c = bad();
                    std::cout << "|\\n";
                }
                """, ["| move | move |", "| copy | move |", "move | move | move |", "| | |"], 0,
                    "A returned prvalue is built in place (guaranteed). A parameter can't be elided, so it is implicitly moved. `return std::move(t)` forces a move."),
            predict("""
                #include <iostream>
                struct Base {
                    virtual void show(int n = 1) { std::cout << "Base" << n << " "; }
                    virtual ~Base() = default;
                };
                struct Derived : Base {
                    void show(int n = 2) override { std::cout << "Derived" << n << " "; }
                };
                int main() {
                    Derived d;
                    Base& r = d;
                    r.show();
                    d.show();
                }
                """, ["Derived1 Derived2", "Derived2 Derived2", "Base1 Derived2", "Derived1 Derived1"], 0,
                    "The body is chosen at run time (Derived), but the default comes from the static type: Base& gives 1, Derived gives 2."),
            fill("Fill the blank so the virtual call reaches the derived class and the program prints `Paytm`.", """
                #include <iostream>
                struct Wallet { virtual const char* name() const { return "Wallet"; } virtual ~Wallet() = default; };
                struct Paytm : Wallet { const char* name() const override { return "Paytm"; } };
                void show(const Wallet____ w) { std::cout << w.name() << "\\n"; }
                int main() { Paytm p; show(p); }
                """, ["&", "", "*"], 0,
                 "By reference, the object keeps its dynamic type. By value it is sliced to a Wallet and prints `Wallet`; a pointer parameter won't accept `p` and fails to compile.", expect="Paytm"),
            review("An AI wrote this class for a cricket over. What's wrong?", """
                struct Over {
                    int balls_left;
                    int max_balls;
                    explicit Over(int n) : max_balls(n), balls_left(max_balls) {}
                };
                """, ["balls_left is initialised first (declaration order), from max_balls before it's set",
                      "explicit can't be used on a constructor with one parameter", "Members must be listed alphabetically", "Nothing is wrong"], 0,
                     "Members are initialised in declaration order, so balls_left reads an uninitialised max_balls: undefined behaviour. Initialise from `n`, or reorder the declarations."),
            review("An AI wrote this to print each pair of neighbouring scores. What's wrong?", """
                void neighbours(const std::vector<int>& runs) {
                    for (std::size_t i = 0; i < runs.size() - 1; ++i)
                        std::cout << runs[i] << "-" << runs[i + 1] << "\\n";
                }
                """, ["For an empty vector, runs.size() - 1 wraps to a huge value and the loop reads out of bounds",
                      "It skips the last element", "size_t can't be compared with size()", "Nothing is wrong"], 0,
                     "size() is unsigned, so 0 - 1 wraps. Write `i + 1 < runs.size()` or check for empty first."),
            scenario("An interviewer hands you 15 lines with printing constructors, a static and a virtual call, and asks for the output. What's the most reliable method?",
                     ["Trace each object's lifetime line by line: when it's built, copied, moved and destroyed, applying the fixed rules",
                      "Guess from what looks most natural", "Assume the compiler elides every copy",
                      "Say it is undefined behaviour"], 0,
                     "Write the events down in order, then apply the rules (declaration order, reverse destruction, static type for defaults). Only call it UB or unspecified when it truly is, and say which part."),
            order("Put the events of `{ Derived d; }` in order, where Derived : Base has members `a` then `b`.", [
                "Base constructor",
                "member a constructed",
                "member b constructed",
                "Derived constructor body",
                "Derived destructor body",
                "member b destroyed",
                "member a destroyed",
                "Base destructor",
            ], "Bases, members in declaration order, body; then the mirror image on the way out."),
        ],
        hook=hook(
            "Building an object is like a wedding pandal going up: the base platform first, then the poles in the order on the plan (not the order the contractor shouts them), then the decorations. Taking it down runs the plan backwards: decorations, poles in reverse, platform last.",
            "Base, members in declaration order, body; destroy in reverse.",
        ),
    ),
    topic(
        "cpp-iv-quant", "What quant and HFT firms ask in C++", "mastery", 2, 8, 45,
        covers=[
            "Latency-focused coding questions: SPSC ring buffer, order book, fast parsing",
            "Memory and cache questions: cache lines, false sharing, data layout, allocation on the hot path",
            "Templates and compile-time tricks: CRTP, constexpr tables, if constexpr, concepts",
            "Concurrency and atomics depth: memory orders, happens-before, CAS loops, ABA",
            "System knowledge: syscalls, context switches, core pinning, page faults, UDP multicast vs TCP, Nagle",
            "How to prepare and practise: build, measure, explain the numbers",
        ],
        brief=md("""
            - Expect to **write** a lock-free SPSC ring buffer, an order book, or a parser, then defend every choice.
            - Know the cost ladder: L1 hit ~1 ns, DRAM ~100 ns, context switch a few µs. A cache miss dwarfs most arithmetic.
            - **False sharing:** two threads writing different variables on one 64-byte line slow each other down; pad with `alignas(64)`.
            - Prefer flat arrays and integer prices (ticks) over `std::map<double, …>`; never allocate on the hot path.
            - Move work to compile time: **CRTP** instead of virtual calls, `constexpr` lookup tables, `if constexpr`.
            - Atomics: a **release** store paired with an **acquire** load that reads it creates happens-before. Know when `relaxed` is enough.
            - Systems: pin threads to cores, pre-fault memory, avoid syscalls in the loop; market data over UDP multicast, orders over TCP with `TCP_NODELAY`.
            - **Trap:** optimising without measuring. Say how you'd benchmark it.
        """),
        deep=md("""
            Trading firms ask C++ because their systems react to market data in microseconds. Rounds mix live coding with "why is this slow" and "what happens in hardware" questions. Correctness first, then latency, and always explain trade-offs with numbers.

            ### Latency-focused coding
            The classic: a **single-producer single-consumer ring buffer** between a market-data thread and a strategy thread.
            ```cpp
            template <class T, std::size_t N>          // N is a power of two
            class SpscRing {
                static_assert(N > 0 && (N & (N - 1)) == 0);
                std::array<T, N> buf_;
                alignas(64) std::atomic<std::size_t> head_{0};   // advanced by the consumer
                alignas(64) std::atomic<std::size_t> tail_{0};   // advanced by the producer
            public:
                bool push(const T& x) {
                    auto t = tail_.load(std::memory_order_relaxed);
                    if (t - head_.load(std::memory_order_acquire) == N) return false;   // full
                    buf_[t & (N - 1)] = x;
                    tail_.store(t + 1, std::memory_order_release);   // publish the slot
                    return true;
                }
                bool pop(T& out) {
                    auto h = head_.load(std::memory_order_relaxed);
                    if (h == tail_.load(std::memory_order_acquire)) return false;        // empty
                    out = buf_[h & (N - 1)];
                    head_.store(h + 1, std::memory_order_release);   // free the slot
                    return true;
                }
            };
            ```
            Talking points: indices only grow and wrap naturally because N divides 2^64; `& (N - 1)` replaces a division; each index sits on its own cache line; the release/acquire pairs make the slot's data visible before the index. A faster version caches the other side's index in a local member and rereads the atomic only when the ring looks full or empty.

            Other favourites: an **order book** (add, cancel, match at best price) where you discuss `std::map` (simple, O(log n), pointer-chasing) against arrays indexed by price tick (O(1), cache-friendly, needs a bounded price range), plus a hash map from order id to its location for O(1) cancel; **parsing** prices from a byte buffer with `std::from_chars` or a hand loop with no allocation or locale; a **fixed-size memory pool**.

            ### Memory and cache
            - A cache line is 64 bytes on x86 (128 on Apple M-series for some levels). Reading one int brings in its neighbours, so **contiguous data wins**.
            - **False sharing:** independent counters updated by different cores on one line make the line bounce between cores. Fix with `alignas(64)` per hot variable (`std::hardware_destructive_interference_size` exists, but GCC warns it may vary between builds).
            - **AoS vs SoA:** if the loop only reads prices, an array of prices beats an array of 80-byte order structs.
            - **Branches:** unpredictable branches cost a pipeline flush (~15-20 cycles). Sort data, or write branch-free code with arithmetic or `[[likely]]` hints.
            - No `new`, `std::string` building or `std::function` allocation on the hot path: pre-allocate, use pools and fixed buffers.

            ### Templates and compile-time work
            ```cpp
            template <class D> struct Strategy {
                void tick(int px) { static_cast<D*>(this)->on_tick(px); }   // no vtable
            };
            struct Momentum : Strategy<Momentum> { void on_tick(int px) { /* ... */ } };

            constexpr auto bits = [] {
                std::array<int, 256> t{};
                for (int i = 0; i < 256; ++i) t[i] = std::popcount(unsigned(i));
                return t;
            }();                                   // computed by the compiler
            ```
            **CRTP** gives polymorphism resolved at compile time, so calls can inline. `constexpr` tables move work out of run time. `if constexpr` and concepts pick code paths per type with no run-time branch. Know the costs too: code bloat and compile time.

            ### Concurrency and atomics depth
            - `seq_cst` (default): one global order for all seq_cst operations; on x86 a seq_cst store compiles to `xchg` (or `mov` plus `mfence`).
            - `acquire`/`release`: if an acquire load reads the value a release store wrote, everything before the store **happens-before** everything after the load.
            - `relaxed`: atomicity only, no ordering; fine for statistics counters.
            - x86 is strongly ordered (TSO), so missing acquire/release often "works" there and breaks on ARM. The compiler can also reorder, so the bug is real on x86 too.
            - **CAS loops:** `compare_exchange_weak` may fail spuriously; it reloads the expected value, so loop. **ABA:** a pointer changes A to B and back to A, and the CAS wrongly succeeds; fix with tagged pointers or hazard pointers.
            - Lock-free isn't automatically faster: a well-placed mutex can beat a contended CAS loop.

            ### System knowledge
            - A syscall costs roughly 100 ns or more; a context switch a few microseconds plus cold caches. Hot threads **busy-poll** on **pinned, isolated cores** (`taskset`, `isolcpus`) instead of sleeping.
            - **Page faults:** touch and lock memory at startup (`mlock`, huge pages) so the first real order doesn't fault.
            - **Networking:** exchanges publish market data over **UDP multicast** (fast, can drop, sequence numbers detect gaps); orders go over **TCP**. Disable **Nagle's algorithm** with `TCP_NODELAY` so small messages aren't held back. Kernel-bypass stacks skip the kernel's network path entirely.
            - Know NUMA (memory attached to another socket is slower) and what `perf stat` and `perf record` show.

            ### How to prepare
            Build the SPSC ring, an order book and a memory pool yourself; benchmark them with Google Benchmark or `perf`; break them with ThreadSanitizer. Practise explaining a number ("this went from 80 ns to 12 ns because the struct now fits one line"). Many firms add maths, probability and mental-arithmetic rounds, so prepare those alongside.

            Use it when: applying to trading firms or any low-latency team (ad tech, game engines, databases).
        """),
        interview=[
            card("Implement a single-producer single-consumer queue without locks. Which memory orders do you need?",
                 "A power-of-two ring with head and tail atomics on separate cache lines. Each side loads its own index relaxed, loads the other side's index with acquire, writes or reads the slot, then publishes its index with release. The release/acquire pairs make the slot contents visible before the index change.",
                 twists=["What breaks if the producer's tail store is relaxed?",
                         "Why does this design fail with two producers?"]),
            card("What is false sharing and how do you detect and fix it?",
                 "Different threads write different variables that share one cache line, so the line ping-pongs between cores even though no data is shared. perf c2c can detect it; fix by padding or aligning each hot variable to its own 64-byte line, or by keeping per-thread data apart.",
                 twists=["Two threads increment `counts[0]` and `counts[1]` of an `int counts[2]`. Why is it slower than one thread doing both?"], trap=True),
            card("How would you store price levels in a low-latency order book?",
                 "Use integer prices in ticks, never doubles. If the price band is bounded, use an array indexed by (price - base) / tick for O(1) access and cache-friendly scans, track the best bid and ask, and keep a hash map from order id to the order's location for O(1) cancel. std::map works but chases pointers and allocates per level.",
                 twists=["Why is `std::map<double, Level>` a bad key choice for prices?"]),
            card("What does CRTP buy you over virtual functions, and what does it cost?",
                 "The derived type is known at compile time, so calls are direct and can be inlined, with no vptr per object. You lose run-time polymorphism (no heterogeneous container of strategies without extra work), and get more template code and longer compiles.",
                 twists=["How would you store different CRTP strategies in one container?"]),
            card("Explain acquire and release semantics in one minute.",
                 "A release store makes all earlier writes in that thread visible to any thread whose acquire load reads that stored value. After the acquire load, that thread sees everything before the release. Without the pair, the compiler and CPU may reorder so the reader sees the flag before the data.",
                 twists=["Your code works on x86 without acquire/release but fails on ARM. Why?"], trap=True),
            card("Your strategy thread's p99 latency spikes every few seconds. What do you check?",
                 "Measure first: timestamps around the hot path, perf, and scheduler traces. Usual causes: page faults or allocations, logging or I/O in the loop, interrupts or other processes on that core, timer ticks, and CPU frequency changes. Fixes: pre-allocate and pre-fault, move I/O off-thread, pin and isolate the core, busy-poll.",
                 twists=["Why would pinning a thread to a core and busy-polling lower latency but raise power use?"]),
        ],
        checks=[
            predict("""
                #include <array>
                #include <atomic>
                #include <cstddef>
                #include <iostream>
                template <class T, std::size_t N>
                class SpscRing {
                    std::array<T, N> buf_{};
                    alignas(64) std::atomic<std::size_t> head_{0};
                    alignas(64) std::atomic<std::size_t> tail_{0};
                public:
                    bool push(const T& x) {
                        auto t = tail_.load(std::memory_order_relaxed);
                        if (t - head_.load(std::memory_order_acquire) == N) return false;
                        buf_[t & (N - 1)] = x;
                        tail_.store(t + 1, std::memory_order_release);
                        return true;
                    }
                    bool pop(T& out) {
                        auto h = head_.load(std::memory_order_relaxed);
                        if (h == tail_.load(std::memory_order_acquire)) return false;
                        out = buf_[h & (N - 1)];
                        head_.store(h + 1, std::memory_order_release);
                        return true;
                    }
                };
                int main() {
                    SpscRing<int, 4> r;
                    for (int i = 1; i <= 5; ++i) std::cout << r.push(i);
                    int x;
                    r.pop(x); std::cout << " " << x;
                    r.pop(x); std::cout << x;
                    std::cout << " " << r.push(6) << "\\n";
                }
                """, ["11110 12 1", "11111 12 1", "11110 45 1", "11110 12 0"], 0,
                    "Capacity is 4, so the fifth push fails. Pops come out in FIFO order (1, 2), which frees a slot for 6."),
            predict("""
                #include <array>
                #include <bit>
                #include <iostream>
                constexpr auto bits = [] {
                    std::array<int, 16> t{};
                    for (int i = 0; i < 16; ++i) t[i] = std::popcount(unsigned(i));
                    return t;
                }();
                static_assert(bits[15] == 4);
                int main() { std::cout << bits[7] << " " << bits[8] << "\\n"; }
                """, ["3 1", "7 8", "1 3", "Error: CompileError"], 0,
                    "The lambda runs at compile time to fill the table; the static_assert proves it. 7 is 0111 (three bits), 8 is 1000 (one bit)."),
            predict("""
                #include <iostream>
                template <class D>
                struct Strategy {
                    void tick(int px) { static_cast<D*>(this)->on_tick(px); }
                };
                struct Momentum : Strategy<Momentum> {
                    void on_tick(int px) { std::cout << "buy@" << px << " "; }
                };
                struct Reversion : Strategy<Reversion> {
                    void on_tick(int px) { std::cout << "sell@" << px << " "; }
                };
                int main() {
                    Momentum m; Reversion r;
                    m.tick(101); r.tick(99);
                }
                """, ["buy@101 sell@99", "Error: CompileError", "buy@101 buy@99", "sell@101 sell@99"], 0,
                    "CRTP: the base casts `this` to the derived type known at compile time, so each call goes straight to that class's on_tick with no vtable."),
            predict("""
                #include <atomic>
                #include <iostream>
                struct alignas(64) Counter { std::atomic<long> v{0}; };
                int main() {
                    Counter per_core[2];
                    std::cout << alignof(Counter) << " " << sizeof(Counter) % 64 << " "
                              << sizeof(per_core) / sizeof(Counter) << "\\n";
                }
                """, ["64 0 2", "8 0 2", "64 8 2", "8 8 2"], 0,
                    "alignas(64) raises the alignment to 64, and a type's size is always a multiple of its alignment, so each counter fills whole cache lines and two cores never share one."),
            predict("""
                int seq = -13;
                std::cout << (13 & 7) << " " << (seq % 8) << " " << (static_cast<unsigned>(seq) & 7u) << "\\n";
                """, ["5 -5 3", "5 3 3", "5 -5 -5", "6 -5 3"], 0,
                    "C++ `%` truncates toward zero, so -13 % 8 is -5: a negative ring index. Masking an unsigned value always lands in 0..7. Ring buffers use unsigned indices for this reason."),
            fill("Fill the blank so this lock-free `update` keeps the maximum seen and prints `42`.", """
                #include <atomic>
                #include <iostream>
                int main() {
                    std::atomic<int> best{10};
                    auto update = [&](int v) {
                        int old = best.load();
                        while (old < v && !best.compare_exchange_weak(old, ____)) {}
                    };
                    update(7); update(42); update(30);
                    std::cout << best.load() << "\\n";
                }
                """, ["v", "old", "old + 1"], 0,
                 "The CAS swaps in the new value only if best still equals `old`; on failure `old` is reloaded and the loop re-checks `old < v`. Writing `old` back changes nothing; `old + 1` just counts calls.", expect="42"),
            review("An AI wrote push() for an SPSC ring buffer. What's the bug?", """
                bool push(const Quote& q) {
                    auto t = tail_.load(std::memory_order_relaxed);
                    if (t - head_.load(std::memory_order_acquire) == N) return false;
                    buf_[t & (N - 1)] = q;
                    tail_.store(t + 1, std::memory_order_relaxed);
                    return true;
                }
                """, ["Line 5: the tail store must be release, or the consumer can see the new index before the quote's data",
                      "Line 2: the producer's own index must be loaded with seq_cst", "Line 4: `&` should be `%`", "Nothing is wrong"], 0,
                     "Relaxed gives no ordering: the write to the slot may become visible after the index. Release on the store, acquire on the consumer's load, fixes it, on every CPU."),
            review("An AI wrote this order book for a low-latency system. What's the biggest problem?", """
                struct Book {
                    std::map<double, long> bids;    // price -> quantity
                    void add(double price, long qty) { bids[price] += qty; }
                    void cancel(double price, long qty) {
                        if ((bids[price] -= qty) == 0) bids.erase(price);
                    }
                };
                """, ["double prices compare inexactly (100.1 may not equal a computed 100.1), and map nodes allocate and chase pointers",
                      "std::map can't hold long values", "add() should use insert()", "Nothing is wrong"], 0,
                     "Use integer ticks as keys so equal prices compare equal, and a flat array or pre-allocated structure so the hot path doesn't allocate or miss cache on every level."),
            concept("When does a `release` store in thread A create a happens-before edge to thread B?",
                    ["When B performs an acquire load that reads the value A stored (or a later value in its release sequence)",
                     "Always, as soon as the store executes", "Only if both threads use seq_cst", "When B performs any relaxed load of that variable"], 0,
                    "Synchronisation needs the pair: the acquire load must observe the released value. Then everything A did before the store is visible to B after the load."),
            concept("Why do exchanges usually publish market data over UDP multicast rather than TCP?",
                    ["One packet reaches every subscriber with no per-client connection or retransmission delay; sequence numbers detect gaps",
                     "UDP guarantees delivery order", "TCP can't carry binary data", "Multicast encrypts the data"], 0,
                    "Multicast scales to many listeners with the lowest latency. Losses are handled by sequence numbers and a separate recovery feed, while orders use TCP for reliability."),
            scenario("An interviewer asks you to make a correct but slow tick-processing loop faster. What do you do first?",
                     ["Measure: benchmark and profile to find where time goes, then fix the biggest cost and measure again",
                      "Rewrite it lock-free", "Add `inline` to every function", "Switch every container to std::list"], 0,
                     "Interviewers at trading firms want measurement-driven changes: perf counters, cache misses, allocations. Guessing optimisations is the classic trap."),
            order("Order these from fastest to slowest (typical modern server).", [
                "L1 cache hit",
                "L3 cache hit",
                "main memory (DRAM) access",
                "thread context switch",
                "SSD random read",
                "network round trip Mumbai to New York",
            ], "Roughly 1 ns, 10-20 ns, 100 ns, a few µs, ~100 µs, and well over 100 ms. Each step is about ten times or more worse than the one before."),
        ],
        hook=hook(
            "An HFT system is a Mumbai dabbawala run timed in nanoseconds: every tiffin (message) has a fixed slot on the rack (ring buffer), each runner owns one end of the line (single producer, single consumer), nobody stops to ask the way (no syscalls), and the route is planned before the day starts (compile time).",
            "Measure, keep data contiguous, no allocation or syscalls on the hot path, pair release with acquire.",
        ),
    ),
    topic(
        "cpp-iv-lld", "Object-oriented design rounds in C++", "interview", 3, 7, 40,
        covers=[
            "Clarify requirements first, then name the classes (nouns) and methods (verbs)",
            "Classic prompts: parking lot, elevator, library system",
            "Interfaces, ownership and lifetimes: abstract bases with virtual destructors, unique_ptr owners, ids instead of raw pointers",
            "Extending the design without rewriting: strategy and other open/closed hooks",
            "Writing the core code in the round: one working flow, then walk a use case",
            "Common mistakes: god classes, inheritance for data, dangling pointers, over-engineering, ignoring time and concurrency",
        ],
        brief=md("""
            - Spend the first minutes on **requirements**: what must it do, what scale, single- or multi-threaded, what's out of scope.
            - Nouns become classes (`ParkingLot`, `Spot`, `Ticket`), verbs become methods (`park`, `leave`).
            - Put what varies behind an **interface**: an abstract class with a **virtual destructor**, owned by a `std::unique_ptr`.
            - Decide **ownership** out loud: the lot owns its spots by value; a ticket refers to a spot by id or index, never by a pointer into a growing vector.
            - Extend by adding classes, not editing old ones: a new `PricingPolicy` for weekend rates.
            - Code one flow end to end, then walk a use case through it.
            - **Trap:** a deep inheritance tree for things that only differ in data. Use an enum or a field.
        """),
        deep=md("""
            Low-level design rounds (common at Amazon, Flipkart, Uber, Swiggy and most product startups) give you 45-60 minutes to turn a vague prompt into classes and working core code. They grade structure, clarity and C++ ownership as much as the final program.

            ### Step 1: requirements
            Ask before drawing anything. For a parking lot: vehicle types? spot sizes? multiple levels? how is the fee computed? payment in scope? many entry gates at once? Write the agreed list down; it is your contract and lets you say "out of scope" later.

            ### Step 2: classes and relationships
            Underline the nouns: lot, level, spot, vehicle, ticket, gate, payment. Keep only those with behaviour or identity. A `Vehicle` hierarchy (`Car`, `Bike`, `Truck`) with no differing behaviour is just a `Size` enum. Then mark relationships: the lot **owns** spots; a ticket **refers to** a spot; the lot **uses** a pricing policy.

            ### Step 3: core code
            ```cpp
            enum class Size { Bike, Car, Truck };
            struct Spot { int id; Size size; bool free = true; };
            struct Ticket { int id; std::size_t spot; Size size; long entry_min; };

            class PricingPolicy {                         // the part expected to change
            public:
                virtual ~PricingPolicy() = default;
                virtual long fee(Size s, long minutes) const = 0;
            };
            class HourlyPricing : public PricingPolicy {
            public:
                long fee(Size s, long minutes) const override {
                    long hours = std::max(1L, (minutes + 59) / 60);   // a started hour counts
                    long rate = s == Size::Bike ? 10 : s == Size::Car ? 30 : 80;
                    return hours * rate;
                }
            };

            class ParkingLot {
                std::vector<Spot> spots_;                    // fixed after construction
                std::unordered_map<int, Ticket> active_;     // ticket id -> ticket
                std::unique_ptr<PricingPolicy> pricing_;
                int next_id_ = 1;
            public:
                ParkingLot(std::vector<Spot> spots, std::unique_ptr<PricingPolicy> p)
                    : spots_(std::move(spots)), pricing_(std::move(p)) {}

                std::optional<Ticket> park(Size s, long now) {
                    for (std::size_t i = 0; i < spots_.size(); ++i)
                        if (spots_[i].free && spots_[i].size >= s) {
                            spots_[i].free = false;
                            Ticket t{next_id_++, i, s, now};
                            active_.emplace(t.id, t);
                            return t;
                        }
                    return std::nullopt;                     // lot full for this size
                }
                std::optional<long> leave(int ticket_id, long now) {
                    auto it = active_.find(ticket_id);
                    if (it == active_.end()) return std::nullopt;   // unknown or reused ticket
                    spots_[it->second.spot].free = true;
                    long fee = pricing_->fee(it->second.size, now - it->second.entry_min);
                    active_.erase(it);
                    return fee;
                }
            };
            ```
            Points to say: time is passed in (`now`) so it's testable; `std::optional` covers "full" and "bad ticket" without exceptions; the lot owns its policy through `unique_ptr`, so the policy's base **must** have a virtual destructor; tickets store an index, safe because `spots_` never grows. For O(1) parking, keep a free list per size instead of a linear scan. With several gates, guard `park`/`leave` with a mutex or per-level locks.

            ### Elevator and library in brief
            - **Elevator:** `Elevator` (current floor, direction, a sorted `std::set` of stops), `Controller` that assigns hall calls to cars, and a direction-sweep rule: keep going while stops remain ahead, then reverse (like a disk's SCAN). A state enum (`Idle`, `MovingUp`, `MovingDown`, `DoorsOpen`) beats a class per state at this size. Discuss the assignment strategy as an interface (nearest car, least busy).
            - **Library:** separate `Book` (title, author, ISBN) from `BookCopy` (a physical copy with its own id and status). `Member` borrows a copy, creating a `Loan` with due date; a `FinePolicy` computes late fees; reservations queue members per ISBN. Mixing book and copy into one class is the most common miss.

            ### Extending without rewriting
            Point to the seams: weekend or EV-charging pricing is a new `PricingPolicy`; a new spot type is an enum value plus a rule; a display board can subscribe to events (observer). That is the open/closed principle in practice: new behaviour in new code.

            ### Ownership and lifetimes
            Every object has one clear owner: values in containers, `unique_ptr` for polymorphic parts, `shared_ptr` only when ownership is truly shared. Non-owning links are ids, references with a clearly longer-lived target, or raw observer pointers documented as such.

            ### Common mistakes
            - One giant `System` class doing everything.
            - Inheritance where an enum or field would do; deep hierarchies that explode (`ElectricTruck`, `ElectricBike` …).
            - Raw `new` without an owner, or pointers into vectors that later grow.
            - Patterns for show: a factory, singleton and visitor nobody needs.
            - Forgetting time, failure paths (lot full, lost ticket) and concurrent gates.
            - Coding before the interviewer agrees on requirements.

            Use it when: the prompt is "design X" with code expected. Requirements, classes, ownership, one working flow, extensions.
        """),
        interview=[
            card("Design a parking lot. What do you ask first?",
                 "Vehicle and spot types, number of levels and gates, how fees are computed, whether payment and reservations are in scope, and whether several gates operate concurrently. Then confirm the list before naming classes.",
                 twists=["The interviewer says 'just start coding'. What do you still confirm in one sentence?"]),
            card("In your design, who owns what?",
                 "The lot owns levels and spots by value in containers, owns its pricing policy through a unique_ptr to an interface, and owns active tickets in a map. Tickets refer to spots by id or index, never by owning pointer.",
                 twists=["Why is a `Spot*` stored in a ticket dangerous if spots live in a std::vector?",
                         "When would shared_ptr be justified in this design?"]),
            card("How does your design support a new weekend pricing rule?",
                 "Pricing is a PricingPolicy interface; weekend pricing is a new subclass injected into the lot. No existing class changes, which is the open/closed principle. The fee calculation is also testable in isolation.",
                 twists=["Where would you put a rule that EV spots cost extra only between 6 and 10 pm?"]),
            card("Should Car, Bike and Truck be subclasses of Vehicle?",
                 "Only if they behave differently. If they differ just by size, an enum or field is simpler and avoids a hierarchy that explodes when a second dimension (electric, handicapped) arrives. Prefer composition for independent dimensions.",
                 twists=["Adding 'electric' to Car, Bike and Truck subclasses doubles your classes. What design avoids that?"], trap=True),
            card("How would you schedule an elevator's stops?",
                 "Keep stops in a sorted set and sweep: serve every stop ahead in the current direction, then reverse (SCAN). A controller assigns hall calls to cars by a pluggable strategy such as nearest car moving the right way.",
                 twists=["What starvation problem does 'always go to the nearest stop' cause?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <optional>
                #include <vector>
                enum class Size { Bike, Car, Truck };
                struct Spot { int id; Size size; bool free = true; };
                std::optional<int> park(std::vector<Spot>& spots, Size s) {
                    for (auto& sp : spots)
                        if (sp.free && sp.size >= s) { sp.free = false; return sp.id; }
                    return std::nullopt;
                }
                int main() {
                    std::vector<Spot> spots{{1, Size::Bike}, {2, Size::Car}, {3, Size::Car}};
                    auto a = park(spots, Size::Car);
                    auto b = park(spots, Size::Truck);
                    auto c = park(spots, Size::Car);
                    auto d = park(spots, Size::Bike);
                    std::cout << a.value_or(-1) << " " << b.value_or(-1) << " "
                              << c.value_or(-1) << " " << d.value_or(-1) << "\\n";
                }
                """, ["2 -1 3 1", "1 -1 2 3", "2 3 -1 1", "2 -1 3 -1"], 0,
                    "A car fits spots of size Car or bigger: 2, then 3. No spot is truck-sized. The bike takes the remaining bike spot 1."),
            predict("""
                #include <iostream>
                #include <iterator>
                #include <optional>
                #include <set>
                class Elevator {
                    int floor_;
                    bool up_ = true;
                    std::set<int> stops_;
                public:
                    explicit Elevator(int f) : floor_(f) {}
                    void request(int f) { if (f != floor_) stops_.insert(f); }
                    std::optional<int> next() {
                        if (stops_.empty()) return std::nullopt;
                        if (up_) {
                            auto it = stops_.upper_bound(floor_);
                            if (it == stops_.end()) { up_ = false; return next(); }
                            floor_ = *it; stops_.erase(it); return floor_;
                        }
                        auto it = stops_.lower_bound(floor_);
                        if (it == stops_.begin()) { up_ = true; return next(); }
                        floor_ = *--it; stops_.erase(it); return floor_;
                    }
                };
                int main() {
                    Elevator e(3);
                    for (int f : {5, 1, 7, 2}) e.request(f);
                    while (auto f = e.next()) std::cout << *f << " ";
                }
                """, ["5 7 2 1", "2 1 5 7", "1 2 5 7", "2 5 1 7"], 0,
                    "Going up from 3, it serves stops above in order (5, 7), then reverses and serves the rest going down (2, 1): a SCAN sweep."),
            predict("""
                #include <iostream>
                #include <optional>
                #include <string>
                #include <vector>
                struct Copy { int id; std::string isbn; bool on_loan = false; };
                class Library {
                    std::vector<Copy> copies_;
                public:
                    void add(int id, std::string isbn) { copies_.push_back({id, std::move(isbn)}); }
                    std::optional<int> borrow(const std::string& isbn) {
                        for (auto& c : copies_)
                            if (c.isbn == isbn && !c.on_loan) { c.on_loan = true; return c.id; }
                        return std::nullopt;
                    }
                    void give_back(int id) { for (auto& c : copies_) if (c.id == id) c.on_loan = false; }
                };
                int main() {
                    Library lib;
                    lib.add(1, "978-gita");
                    lib.add(2, "978-gita");
                    std::cout << lib.borrow("978-gita").value_or(-1) << " ";
                    std::cout << lib.borrow("978-gita").value_or(-1) << " ";
                    std::cout << lib.borrow("978-gita").value_or(-1) << " ";
                    lib.give_back(1);
                    std::cout << lib.borrow("978-gita").value_or(-1) << "\\n";
                }
                """, ["1 2 -1 1", "1 1 1 1", "1 2 -1 2", "1 2 3 1"], 0,
                    "One book (ISBN) has two physical copies. When both are out, borrowing fails until copy 1 comes back. Separating Book from BookCopy is what makes this work."),
            fill("Fill the blank so a car takes the first free spot of exact size and the program prints `3`.", """
                #include <iostream>
                #include <vector>
                enum class Size { Bike, Car, Truck };
                struct Spot { int id; Size size; bool free = true; };
                int main() {
                    std::vector<Spot> spots{{1, Size::Bike}, {2, Size::Truck}, {3, Size::Car}};
                    for (auto& sp : spots)
                        if (sp.free && sp.size ____ Size::Car) { std::cout << sp.id << "\\n"; break; }
                }
                """, ["==", ">=", "<="], 0,
                 "`==` finds the car spot (3). `>=` would waste the truck spot (2) on a car; `<=` would squeeze the car into the bike spot (1).", expect="3"),
            review("An AI wrote this for the parking lot's pricing. What's wrong?", """
                class PricingPolicy {
                public:
                    virtual long fee(Size s, long minutes) const = 0;
                };
                class WeekendPricing : public PricingPolicy {
                    std::vector<long> surcharges_;
                public:
                    long fee(Size s, long minutes) const override;
                };
                // ParkingLot holds std::unique_ptr<PricingPolicy> pricing_;
                """, ["PricingPolicy has no virtual destructor, so destroying a WeekendPricing through the unique_ptr is undefined behaviour",
                      "Pure virtual functions can't be const", "unique_ptr can't hold an abstract type", "Nothing is wrong"], 0,
                     "unique_ptr<Base> calls `delete` on a Base*. Without `virtual ~PricingPolicy() = default;` the derived destructor (and the vector's) never runs reliably."),
            review("An AI wrote this to hand out tickets. What's the bug?", """
                struct Ticket { int id; Spot* spot; };
                class Lot {
                    std::vector<Spot> spots_;
                    int next_id_ = 1;
                public:
                    void add_spot(Spot s) { spots_.push_back(s); }
                    Ticket park(int i) { spots_[i].free = false; return {next_id_++, &spots_[i]}; }
                };
                """, ["add_spot after park can reallocate spots_, leaving tickets with dangling Spot pointers",
                      "Tickets should be returned by pointer", "push_back can't take a Spot by value", "Nothing is wrong"], 0,
                     "A vector that grows moves its elements, invalidating pointers to them. Store an index or id in the ticket, or keep spots in stable storage."),
            concept("In a library system, why model `Book` and `BookCopy` as separate classes?",
                    ["A title (ISBN) has many physical copies, each with its own id, status and loan history",
                     "To use inheritance between them", "C++ needs one class per table", "Copies are cheaper to construct"], 0,
                    "Availability, loans and fines belong to a copy; title, author and reservations belong to the book. One class can't represent 'two copies, one on loan'."),
            concept("You need vehicles that are Car/Bike/Truck and also electric or not. What's the better model?",
                    ["A vehicle with a Size enum and an `electric` flag (or a fuel component), not a subclass per combination",
                     "Six subclasses: ElectricCar, ElectricBike, ...", "Multiple inheritance from Car and Electric", "A template parameter per combination"], 0,
                    "Independent dimensions multiply subclasses. Composition (fields or components) keeps one class and adds options without new types."),
            scenario("Ten minutes into an LLD round you realise you've been coding without agreeing on fees or gates. What now?",
                     ["Pause, state your assumptions about fees and gates, get agreement, then adjust the code",
                      "Keep coding and explain at the end", "Start over from scratch silently", "Ask for a different problem"], 0,
                     "Interviewers grade communication. A quick, explicit assumption check costs a minute and keeps the design aligned with what they want."),
            scenario("The interviewer adds: \"Now there are four entry gates working at the same time.\" What's the most important change?",
                     ["Make park/leave atomic for a spot (mutex per lot or level, or atomic claim of a spot) so two gates can't take one spot",
                      "Create one ParkingLot object per gate", "Make every member static", "Add a virtual function per gate"], 0,
                     "Two gates scanning at once can both see a spot free and both claim it. Protect the claim with a lock or a compare-and-swap on the spot's state."),
            order("Put the steps of a strong LLD round in order.", [
                "ask clarifying questions and agree the requirements",
                "list the main classes and their responsibilities",
                "decide relationships and ownership (who owns, who refers)",
                "write interfaces for the parts that will change",
                "code the core flow end to end",
                "walk a use case through it and discuss extensions",
            ], "Requirements before classes, ownership before code, and a walkthrough to finish. Skipping the first step is the most common reason candidates fail."),
        ],
        hook=hook(
            "An LLD round is like planning a society's parking for a wedding: first ask how many guests, cars and bikes, and whether valets are allowed (requirements). Then decide who holds which keys (ownership) and give each car a token number, not the actual spot's keys, so the slip still makes sense when spots are rearranged.",
            "Requirements, nouns to classes, one owner each, interfaces where things change, code one flow.",
        ),
    ),
    topic(
        "cpp-iv-systems", "Operating systems questions in C++ rounds", "interview", 3, 6, 35,
        covers=[
            "Processes vs threads: separate vs shared address spaces, fork and copy-on-write, cost of each",
            "Virtual memory, pages and the TLB: page tables, page faults, huge pages",
            "System calls and their cost: user to kernel mode, buffering, vDSO",
            "Memory-mapped files: mmap, the page cache, MAP_SHARED vs MAP_PRIVATE",
            "Signals: handlers, async-signal-safety, sig_atomic_t, what can't be caught",
            "What happens when you run a program: fork, exec, loader, static init, main, exit",
        ],
        brief=md("""
            - A **process** has its own address space; **threads** in a process share it. `fork()` copies the address space lazily with **copy-on-write**.
            - **Virtual memory:** every address is translated through page tables (4 KiB pages on x86-64). The **TLB** caches recent translations; a miss costs a page-table walk.
            - A **page fault** maps a page on first touch (minor) or reads it from disk (major).
            - A **syscall** switches to kernel mode and costs about 100 ns or more. Buffer I/O to make fewer calls.
            - `mmap` maps a file (or anonymous memory) into your address space; `MAP_SHARED` writes are seen by others, `MAP_PRIVATE` writes are copy-on-write.
            - Signal handlers may only call **async-signal-safe** functions and set a `volatile std::sig_atomic_t` flag. `SIGKILL` and `SIGSTOP` can't be caught.
            - **Trap:** output printed without a newline before `fork()` appears twice: the unflushed buffer is copied too.
        """),
        deep=md("""
            C++ roles at systems, infrastructure and trading companies always include an OS round. Answers score best when they connect the concept to code you'd write.

            ### Processes vs threads
            | | process | thread |
            |---|---|---|
            | address space | its own | shared with the process |
            | create | `fork` (+ `exec`) | `std::thread` (`clone` on Linux) |
            | crash isolation | yes | one bad write kills all threads |
            | communication | pipes, sockets, shared memory | ordinary variables plus synchronisation |
            | switch cost | higher (address-space switch, TLB effects) | lower |

            `fork()` doesn't copy memory up front: parent and child share pages marked read-only, and a page is copied only when one side writes (**copy-on-write**). After `fork`, a write in the child is invisible to the parent:
            ```cpp
            int balance = 100;
            pid_t pid = fork();
            if (pid == 0) { balance -= 30; _exit(0); }   // child's own copy
            waitpid(pid, nullptr, 0);
            std::cout << balance << "\\n";              // 100
            ```
            A parent that never calls `wait` leaves a **zombie** (finished child whose exit status hasn't been collected). A child whose parent dies is adopted by init (an **orphan**). Forking a multithreaded process copies only the calling thread, so locks held by other threads stay locked in the child forever; call `exec` soon after.

            ### Virtual memory, pages and the TLB
            Each process sees a private virtual address space. The MMU translates virtual pages to physical frames through a multi-level page table (4 levels on x86-64, 5 on newer chips). Walking it costs several memory accesses, so the **TLB** caches translations; it holds only a few thousand entries. Code that jumps randomly across gigabytes misses the TLB constantly. **Huge pages** (2 MiB or 1 GiB) cover more memory per entry. Memory is allocated lazily: `new char[1 << 30]` reserves addresses, and each page gets a physical frame at its first touch (a **minor page fault**). Reading a page that must come from disk is a **major fault**, costing microseconds to milliseconds. Low-latency code pre-touches and `mlock`s memory at startup.

            ### System calls
            `read`, `write`, `open`, `mmap`, `futex` are requests to the kernel. The CPU switches to kernel mode, the kernel validates arguments, does the work and returns: roughly 100 ns to a few µs, more with security mitigations. That's why `std::ifstream` and `stdio` buffer: reading a file one byte per `read()` call is thousands of times slower than reading 64 KiB blocks. Some calls avoid the kernel entirely through the **vDSO** (`clock_gettime` on Linux). `strace -c` counts the syscalls a program makes.

            ### Memory-mapped files
            `mmap` maps a file into the address space; pages load on demand from the **page cache**, and later accesses are plain memory reads with no syscall. It shines for large files read at random (databases, search indexes, model weights). `MAP_SHARED` writes go back to the file and are seen by other processes; `MAP_PRIVATE` writes are copy-on-write and stay private. An anonymous `MAP_SHARED` region survives `fork` as truly shared memory:
            ```cpp
            int* shared = static_cast<int*>(mmap(nullptr, sizeof(int), PROT_READ | PROT_WRITE,
                                                 MAP_SHARED | MAP_ANONYMOUS, -1, 0));
            ```
            Pitfalls: if the file shrinks while mapped, touching the lost pages raises `SIGBUS`; errors arrive as signals, not return codes; 32-bit address spaces can't map huge files.

            ### Signals
            A signal interrupts a process asynchronously: `SIGINT` (Ctrl+C), `SIGTERM` (polite stop), `SIGSEGV` (bad memory access), `SIGPIPE` (writing to a closed socket), `SIGCHLD` (child exited). `SIGKILL` and `SIGSTOP` can't be caught or ignored. A handler can run between any two instructions, even inside `malloc`, so it may only call **async-signal-safe** functions (`write`, `_exit`, not `printf`, `new` or `std::cout`). The standard pattern sets a flag and lets the main loop react:
            ```cpp
            volatile std::sig_atomic_t stop = 0;
            void on_term(int) { stop = 1; }
            ```
            Prefer `sigaction` to `signal` for portable semantics, and `signalfd` or the self-pipe trick to turn signals into ordinary events.

            ### What happens when you run `./app`
            The shell calls `fork`; the child calls `execve("./app")`. The kernel replaces the child's memory with the program's ELF segments and, for a dynamically linked binary, starts the dynamic loader (`ld-linux`), which maps shared libraries (libstdc++, libc) and resolves symbols. Control reaches `_start`, the C runtime sets up and runs global constructors, then calls `main`. When `main` returns, `exit` runs static destructors and flushes stdio, the kernel frees the process's memory and files, and the shell's `waitpid` collects the exit status.

            Use it when: a C++ answer touches threads, memory, files or startup. Tie each OS fact to code.
        """),
        interview=[
            card("Process vs thread: what's shared and what does it cost?",
                 "Threads share the address space, heap, globals and file descriptors, each with its own stack and registers. Processes have separate address spaces, so they're isolated but communicate through IPC. Creating and switching processes costs more because of the address-space and TLB work.",
                 twists=["After fork, the child changes a global. Does the parent see it? And with a thread?",
                         "Why is calling fork in a multithreaded program risky?"]),
            card("What is the TLB and why does it matter for performance?",
                 "A small cache of virtual-to-physical page translations. A hit makes translation nearly free; a miss forces a multi-level page-table walk. Large, randomly accessed working sets miss often, which huge pages reduce.",
                 twists=["How can switching from 4 KiB to 2 MiB pages speed up a hash table over 8 GiB?"]),
            card("Why are system calls expensive, and how do you avoid paying for many?",
                 "Each one switches to kernel mode, validates arguments and returns, costing far more than a function call and disturbing caches. Batch work with buffering (stdio, ifstream, writev), use mmap for file access, and use the vDSO for clocks.",
                 twists=["A program reads a 1 GB file with `read(fd, &c, 1)` in a loop. Estimate the problem."], trap=True),
            card("When would you use mmap instead of read?",
                 "For large files accessed randomly or shared between processes: pages load on demand from the page cache and later accesses need no syscalls. For simple sequential streaming, buffered read is just as fast and has simpler error handling.",
                 twists=["What happens if another process truncates a file you have mapped?"]),
            card("What may a signal handler do?",
                 "Only async-signal-safe operations: set a volatile sig_atomic_t or lock-free atomic flag, call write or _exit. printf, malloc, new, std::cout and locking mutexes can deadlock or corrupt state because the handler may interrupt them mid-operation.",
                 twists=["Why can't you catch SIGKILL?",
                         "Your handler logs with std::cout and the program hangs once a week. Why?"], trap=True),
            card("What happens between typing ./app and main() running?",
                 "The shell forks and the child execs the binary; the kernel maps its ELF segments and starts the dynamic loader, which maps shared libraries and resolves symbols; _start runs the C runtime setup and global constructors; then main is called.",
                 twists=["Where do global objects' constructors run, and what if one throws?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <sys/wait.h>
                #include <unistd.h>
                int balance = 100;
                int main() {
                    pid_t pid = fork();
                    if (pid == 0) {
                        balance -= 30;
                        std::cout << "child " << balance << std::endl;
                        _exit(0);
                    }
                    waitpid(pid, nullptr, 0);
                    std::cout << "parent " << balance << "\\n";
                }
                """, ["child 70\nparent 100", "child 70\nparent 70", "parent 100\nchild 70", "child 70"], 0,
                    "fork gives the child its own (copy-on-write) copy of memory, so its write never reaches the parent. waitpid makes the order fixed."),
            predict("""
                #include <iostream>
                #include <thread>
                int balance = 100;
                int main() {
                    std::thread t([] { balance -= 30; });
                    t.join();
                    std::cout << balance << "\\n";
                }
                """, ["70", "100", "130", "Error: RuntimeError"], 0,
                    "Threads share the process's globals. The write happens before join returns, so main sees 70."),
            predict("""
                #include <cstdio>
                #include <sys/wait.h>
                #include <unistd.h>
                int main() {
                    std::printf("UPI ");
                    pid_t pid = fork();
                    if (pid == 0) return 0;
                    waitpid(pid, nullptr, 0);
                    std::printf("done\\n");
                }
                """, ["UPI UPI done", "UPI done", "UPI done UPI", "done"], 0,
                    "\"UPI \" was still in the stdio buffer at fork, so both processes own a copy and each flushes it at exit. Flush before fork to avoid this."),
            predict("""
                #include <csignal>
                #include <iostream>
                volatile std::sig_atomic_t got = 0;
                void on_usr1(int) { got = 1; }
                int main() {
                    std::signal(SIGUSR1, on_usr1);
                    std::cout << got;
                    std::raise(SIGUSR1);
                    std::cout << got << "\\n";
                }
                """, ["01", "00", "11", "Error: RuntimeError"], 0,
                    "raise delivers the signal synchronously; the handler finishes before raise returns, so the flag reads 1 afterwards. Without a handler, SIGUSR1 would kill the process."),
            predict("""
                #include <iostream>
                #include <sys/mman.h>
                #include <sys/wait.h>
                #include <unistd.h>
                int main() {
                    int* shared = static_cast<int*>(mmap(nullptr, sizeof(int), PROT_READ | PROT_WRITE,
                                                         MAP_SHARED | MAP_ANONYMOUS, -1, 0));
                    *shared = 1;
                    int local = 1;
                    pid_t pid = fork();
                    if (pid == 0) { *shared = 42; local = 42; _exit(0); }
                    waitpid(pid, nullptr, 0);
                    std::cout << *shared << " " << local << "\\n";
                }
                """, ["42 1", "1 1", "42 42", "1 42"], 0,
                    "The MAP_SHARED page is the same physical memory in both processes, so the child's write shows. The ordinary local was copied on write and stays 1 in the parent."),
            fill("Fill the blank so the child's write stays private and the parent prints `1`.", """
                #include <iostream>
                #include <sys/mman.h>
                #include <sys/wait.h>
                #include <unistd.h>
                int main() {
                    int* p = static_cast<int*>(mmap(nullptr, sizeof(int), PROT_READ | PROT_WRITE,
                                                    MAP_ANONYMOUS | ____, -1, 0));
                    *p = 1;
                    pid_t pid = fork();
                    if (pid == 0) { *p = 42; _exit(0); }
                    waitpid(pid, nullptr, 0);
                    std::cout << *p << "\\n";
                }
                """, ["MAP_PRIVATE", "MAP_SHARED"], 0,
                 "MAP_PRIVATE mappings are copy-on-write across fork, like ordinary memory. MAP_SHARED would let the parent see 42.", expect="1"),
            review("An AI wrote this Ctrl+C handler for a data-ingest service. What's wrong?", """
                std::vector<std::string> pending;
                void on_sigint(int) {
                    std::cout << "Shutting down, " << pending.size() << " rows pending\\n";
                    pending.clear();
                    std::exit(0);
                }
                """, ["It calls functions that aren't async-signal-safe (cout, vector::clear, exit); set a sig_atomic_t flag instead",
                      "Signal handlers must return int", "SIGINT can't be handled", "Nothing is wrong"], 0,
                     "The signal can arrive while the main code is inside cout or the allocator, so the handler can deadlock or corrupt them. Set a flag and shut down from the main loop."),
            review("An AI wrote this to count lines in a 2 GB log file on Linux. What's the problem?", """
                long count_lines(int fd) {
                    long lines = 0;
                    char c;
                    while (read(fd, &c, 1) == 1)
                        if (c == '\\n') ++lines;
                    return lines;
                }
                """, ["One syscall per byte: about two billion kernel round trips; read large blocks or mmap the file",
                      "read() can't be used on log files", "char should be unsigned char", "Nothing is wrong"], 0,
                     "Each read() is a user-kernel switch. Reading 64 KiB at a time (or using a buffered stream or mmap) cuts the calls by tens of thousands of times."),
            concept("What does the TLB cache?",
                    ["Recent virtual-page to physical-frame translations", "Recently used data bytes", "The kernel's list of open files",
                     "Branch targets"], 0,
                    "Data lives in L1/L2/L3. The TLB only speeds up address translation; a miss means walking the page tables."),
            concept("Right after `fork()`, how much memory has been copied for the child?",
                    ["Almost none: pages are shared read-only and copied only when either process writes (copy-on-write)",
                     "The whole address space, byte for byte", "Only the heap", "Only the stack"], 0,
                    "The kernel copies page tables and marks pages copy-on-write. That's why fork followed by exec is cheap even for big processes."),
            scenario("A service's latency is fine on average but the first request after deploy takes 40 ms. Logs show huge numbers of minor page faults at that moment. What's the likely fix?",
                     ["Touch (pre-fault) and lock the large buffers at startup so the first request doesn't map pages",
                      "Switch the code from threads to processes", "Disable the TLB", "Use smaller pages"], 0,
                     "Memory is mapped lazily, so the first touch of each page faults. Warming up at startup (and mlock or huge pages) moves that cost out of the request path."),
            order("Put the steps of running `./app` from a shell in order.", [
                "the shell calls fork()",
                'the child calls execve("./app")',
                "the kernel maps the ELF segments and starts the dynamic loader",
                "the loader maps shared libraries and resolves symbols",
                "_start runs C runtime setup and global constructors",
                "main() runs",
                "exit runs static destructors, then the parent's waitpid collects the status",
            ], "fork, exec, load, link, initialise, main, exit. Global constructors run before main; their destructors run after it."),
        ],
        hook=hook(
            "A process is a separate flat in a housing society; threads are family members sharing one flat. fork is building an identical flat next door where furniture is only duplicated when someone moves it (copy-on-write). A signal is the doorbell: whoever answers should just note it on the fridge (a flag), not start cooking (unsafe calls).",
            "Processes isolate, threads share; translations hit the TLB; syscalls cost; handlers set a flag.",
        ),
    ),
    topic(
        "cpp-iv-review", "Find the bug: reviewing C++ code", "interview", 3, 6, 35,
        covers=[
            "Dangling references, pointers, views and iterators (returning locals, erase in a loop, string_view to temporaries)",
            "Leaks and double frees: raw new with exceptions, unclear ownership",
            "Data races: unsynchronised shared writes, check-then-act",
            "Integer overflow and narrowing: signed overflow is UB, unsigned wraps, brace initialisation rejects narrowing",
            "Wrong use of move: use after move, std::move on const, return std::move",
            "Spotting these in AI-written code, with warnings and sanitizers to confirm",
        ],
        brief=md("""
            - **Dangling:** never return a reference, pointer or `string_view` to a local or a temporary; `erase` invalidates the iterator you erased with.
            - **Leaks and double frees:** raw `new` leaks if anything throws before `delete`; two owners means two deletes. Use `std::unique_ptr` and pass ownership with `std::move`.
            - **Data races:** two threads touching one non-atomic variable, at least one writing, is undefined behaviour. Use `std::atomic` or a mutex.
            - **Overflow:** signed overflow is UB; `(lo + hi) / 2` can overflow. Unsigned arithmetic wraps by rule. `int x{2.5};` doesn't compile (narrowing).
            - **Move:** a moved-from object is valid but unspecified; `std::move` on a `const` object silently copies.
            - Confirm with `-Wall -Wextra`, AddressSanitizer, UBSan and ThreadSanitizer.
            - **Trap:** "it printed the right answer" proves nothing for undefined behaviour.
        """),
        deep=md("""
            Bug-hunt rounds show you 10-30 lines (now often "an AI wrote this") and ask what's wrong. Scan in a fixed order: **lifetimes, ownership, threads, arithmetic, moves**. Name the line, the failure, and the fix.

            ### Dangling references, views and iterators
            ```cpp
            const std::string& city() { std::string c = "Pune"; return c; }    // dangling: c dies here
            std::string_view tag() { return std::string("UPI-") + "42"; }      // view of a dead temporary
            auto counter() { int n = 0; return [&n] { return ++n; }; }        // lambda captures a dead local
            ```
            Iterators die too: `push_back` may reallocate a vector and invalidate every iterator, pointer and reference into it; `erase` invalidates the erased position and everything after it. The safe erase loop uses the iterator `erase` returns, or the C++20 one-liner:
            ```cpp
            std::erase_if(scores, [](int s) { return s < 0; });
            ```
            Range-for over a temporary's member is a classic too: `for (char c : make_order().id)` destroys the order before the loop body runs (fixed in C++23, which extends the temporary's life).

            ### Leaks and double frees
            ```cpp
            Order* o = new Order(in);
            validate(*o);          // throws: o leaks
            book.add(o);           // book now owns o...
            delete o;              // ...and this frees it: dangling inside book, then a double free
            ```
            Fix with clear ownership: `auto o = std::make_unique<Order>(in); validate(*o); book.add(std::move(o));`. Other sources: `delete` instead of `delete[]`, a class with a raw owning pointer and the default copy constructor (two objects, one pointer, two deletes), `shared_ptr` cycles that never reach zero (break them with `weak_ptr`).

            ### Data races
            A data race is two threads accessing the same memory without synchronisation, with at least one write. It's undefined behaviour, not "sometimes a wrong count". Also watch **check-then-act**:
            ```cpp
            if (!cache.contains(key)) cache[key] = load(key);   // two threads can both load and insert
            ```
            Each call may be locked internally and the pair is still racy. Hold one lock around the whole check-and-insert. ThreadSanitizer finds races at run time.

            ### Integer overflow and narrowing
            - Signed overflow is UB, so the compiler may assume `i + 1 > i` and delete your overflow check. Use wider types (`int64_t` for paise totals), `std::midpoint(lo, hi)` (C++20), or `lo + (hi - lo) / 2`.
            - Unsigned overflow wraps modulo 2^N, which is defined but often wrong: an unsigned stock counter decremented at 0 jumps to about four billion.
            - Mixed signed/unsigned comparisons convert to unsigned (`-1 > 0u` is true).
            - Narrowing: `int qty = 2.7;` silently truncates; `int qty{2.7};` is a compile error. Brace initialisation is the guard.

            ### Wrong use of move
            ```cpp
            names.push_back(std::move(name));
            log(name);                         // bug: name is valid but unspecified (usually empty)
            const std::string id = "T1";
            auto copy = std::move(id);         // copies: const T&& can't bind to the move constructor
            ```
            Also: `return std::move(local);` blocks NRVO; moving from something still needed later in a loop; and a move constructor that isn't `noexcept`, so `std::vector` copies instead. Standard types define some moved-from states: a moved-from `unique_ptr` is guaranteed null; a moved-from `std::string` is only "valid but unspecified".

            ### Reviewing AI-written C++
            AI assistants produce code that compiles and passes the happy path, and they repeat a recognisable set of mistakes: references to locals, `int` for sizes and money, `(lo + hi) / 2`, raw `new` without an owner, missing virtual destructors, erase-in-loop, a shared `std::map` touched from threads without a lock, and `std::move` sprinkled on returns and const objects. Read it like a reviewer: ask who owns each resource, how long each reference lives, which threads touch what, and what the largest input does. Then prove it: build with `-Wall -Wextra -Wconversion`, run the tests under `-fsanitize=address,undefined` and, for threaded code, `-fsanitize=thread`. GCC 13's `-Wdangling-reference` and clang-tidy catch some of these statically.

            Use it when: shown code and asked "what's wrong" or "would you approve this PR". Lifetimes, ownership, threads, arithmetic, moves, then tools.
        """),
        interview=[
            card("Spot the bug: `const std::string& name() { std::string n = load(); return n; }`",
                 "It returns a reference to a local that is destroyed when the function returns, so the caller holds a dangling reference: undefined behaviour. Return std::string by value; NRVO or a move makes it cheap.",
                 twists=["Would returning `std::string_view` fix it?",
                         "Why might this 'work' in a debug build and fail in release?"], trap=True),
            card("How do you erase elements from a vector while iterating?",
                 "Use `it = v.erase(it)` and only increment when you didn't erase, or better `std::erase_if(v, pred)` in C++20 (erase-remove idiom before that). Calling erase(it) and then ++it uses an invalidated iterator.",
                 twists=["Is the same loop safe for std::list? For std::unordered_map?"]),
            card("A function does `new`, calls something that may throw, then `delete`. What's wrong and how do you fix it?",
                 "If the call throws, delete never runs and the object leaks. Hold it in std::unique_ptr (make_unique) so the destructor frees it on any exit, and transfer ownership explicitly with std::move when storing it.",
                 twists=["The function also stores the raw pointer in a container that deletes it later. What second bug appears?"]),
            card("Is incrementing a shared `int` from two threads just a risk of a wrong count?",
                 "No, it's a data race, which is undefined behaviour: the compiler may keep the value in a register, tear it, or reorder around it. Use std::atomic<int> (fetch_add) or a mutex.",
                 twists=["`if (!m.contains(k)) m[k] = v;` with each call individually locked. Still a bug?"], trap=True),
            card("What's wrong with `int mid = (lo + hi) / 2;` and how do you fix it?",
                 "lo + hi can exceed INT_MAX for large indices, and signed overflow is undefined behaviour. Use `lo + (hi - lo) / 2` or std::midpoint(lo, hi).",
                 twists=["Why can't you check for signed overflow after it happens with `if (a + b < a)`?"]),
            card("What does `std::move` on a const object do?",
                 "It produces a const rvalue, which can't bind to the move constructor's `T&&`, so overload resolution picks the copy constructor. It compiles and silently copies.",
                 twists=["Why does clang-tidy flag `return std::move(local);`?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <utility>
                struct Order {
                    Order() {}
                    Order(const Order&) { std::cout << "copy\\n"; }
                    Order(Order&&) noexcept { std::cout << "move\\n"; }
                };
                int main() {
                    const Order a;
                    Order b = std::move(a);
                }
                """, ["copy", "move", "Error: CompileError", "(nothing)"], 0,
                    "std::move(a) is a `const Order&&`, which can't bind to `Order&&`, so the copy constructor wins. Moving from const silently copies."),
            predict("""
                #include <iostream>
                int main() {
                    int qty{2.5};
                    std::cout << qty << "\\n";
                }
                """, ["Error: CompileError", "2", "3", "2.5"], 0,
                    "Brace initialisation rejects narrowing conversions such as double to int. `int qty = 2.5;` would compile and quietly store 2."),
            predict("""
                #include <cstdint>
                #include <iostream>
                int main() {
                    std::uint32_t stock = 0;
                    --stock;
                    std::cout << stock << "\\n";
                }
                """, ["4294967295", "-1", "0", "Error: RuntimeError"], 0,
                    "Unsigned arithmetic wraps modulo 2^32. It's defined behaviour, which is why the bug is silent: an empty shelf suddenly shows four billion items."),
            fill("Fill the blank so the counter is race-free and the program always prints `200000`.", """
                #include <iostream>
                #include <thread>
                int main() {
                    std::____<int> hits{0};
                    auto work = [&] { for (int i = 0; i < 100000; ++i) hits++; };
                    std::thread a(work), b(work);
                    a.join(); b.join();
                    std::cout << hits << "\\n";
                }
                """, ["atomic", "optional", "reference_wrapper"], 0,
                 "std::atomic<int> makes each ++ an indivisible read-modify-write. A plain int here would be a data race (undefined behaviour); the other two types don't support ++ and fail to compile.", expect="200000"),
            review("An AI wrote this helper for a booking service. What's wrong?", """
                const std::string& seat_label(int coach, int seat) {
                    std::string label = "B" + std::to_string(coach) + "-" + std::to_string(seat);
                    return label;
                }
                """, ["Returns a reference to a local that dies at return: the caller gets a dangling reference",
                      "std::to_string can't take an int", "The function should be static", "Nothing is wrong"], 0,
                     "Return `std::string` by value. Copy elision or a move makes that cheap, and the caller owns a live string."),
            review("An AI wrote this to drop failed UPI transactions. What's the bug?", """
                void drop_failed(std::vector<Txn>& txns) {
                    for (auto it = txns.begin(); it != txns.end(); ++it)
                        if (it->status == Status::Failed)
                            txns.erase(it);
                }
                """, ["erase invalidates `it`, and the loop then increments it: undefined behaviour (and skips elements)",
                      "begin() should be cbegin()", "erase only works on std::list", "Nothing is wrong"], 0,
                     "Use `it = txns.erase(it)` without incrementing after an erase, or simply `std::erase_if(txns, [](const Txn& t) { return t.status == Status::Failed; });`."),
            review("An AI wrote this order intake. Which answer names every problem?", """
                void place(OrderBook& book, const Order& in) {
                    Order* o = new Order(in);
                    validate(*o);        // throws std::invalid_argument on a bad price
                    book.add(o);         // OrderBook stores Order* and deletes them in its destructor
                    delete o;
                }
                """, ["Leaks if validate throws; and deleting o leaves book with a dangling pointer it will delete again",
                      "Only the leak on throw", "Only the double free", "Nothing is wrong"], 0,
                     "Two owners and no exception safety. Use `auto o = std::make_unique<Order>(in);`, validate, then `book.add(std::move(o))` with the book holding unique_ptrs."),
            review("An AI wrote this to collect player names. What's wrong?", """
                std::vector<std::string> squad;
                void add_player(std::string name) {
                    squad.push_back(std::move(name));
                    std::cout << "Added " << name << " (" << name.size() << " letters)\\n";
                }
                """, ["It uses `name` after moving from it; its value is unspecified (usually empty)",
                      "push_back can't take an rvalue", "name should be a const reference to allow the move", "Nothing is wrong"], 0,
                     "After std::move, the string is valid but its contents are unspecified. Print first, or print `squad.back()`."),
            review("An AI wrote this binary search over exam roll numbers. What's the issue?", """
                int find(const std::vector<int>& rolls, int target) {
                    int lo = 0, hi = static_cast<int>(rolls.size()) - 1;
                    while (lo <= hi) {
                        int mid = (lo + hi) / 2;
                        if (rolls[mid] == target) return mid;
                        if (rolls[mid] < target) lo = mid + 1; else hi = mid - 1;
                    }
                    return -1;
                }
                """, ["`lo + hi` can overflow int for huge vectors (signed overflow is UB); use lo + (hi - lo) / 2 or std::midpoint",
                      "The loop should be `lo < hi`", "It should return a size_t", "Nothing is wrong"], 0,
                     "With more than about a billion elements, lo + hi passes INT_MAX. `lo + (hi - lo) / 2` can't overflow. (Using size_t indices brings its own 'hi = mid - 1 at 0' trap.)"),
            concept("Which tool is designed to catch data races at run time?",
                    ["ThreadSanitizer (-fsanitize=thread)", "AddressSanitizer (-fsanitize=address)", "-Wall -Wextra", "gdb"], 0,
                    "TSan tracks happens-before between memory accesses. ASan finds out-of-bounds and use-after-free; warnings are static; gdb only shows what one run did."),
            scenario("A teammate asks you to approve an AI-generated PR that passes all tests. It shares a std::unordered_map between request threads. What do you do?",
                     ["Check how every thread accesses the map; require a lock (or a concurrent design) and run the tests under ThreadSanitizer before approving",
                      "Approve: the tests pass", "Ask for more comments in the code", "Replace unordered_map with map"], 0,
                     "Races rarely show in unit tests. Reason about who touches shared state, then prove it with TSan. std::map is no more thread-safe than unordered_map."),
            order("Put a solid review pass over unfamiliar C++ in order.", [
                "build with -Wall -Wextra -Wconversion and read every warning",
                "trace ownership: who allocates and who frees each resource",
                "check lifetimes of references, views and iterators",
                "check which threads touch shared data and how it's synchronised",
                "check integer types, overflow and edge inputs (empty, max)",
                "run the tests under AddressSanitizer, UBSan and ThreadSanitizer",
            ], "Cheap automatic checks first, then reasoning about ownership, lifetimes, threads and arithmetic, then dynamic tools to confirm what you suspect."),
        ],
        hook=hook(
            "Reviewing C++ is like a TTE checking a train: every passenger (object) needs a valid ticket (owner), nobody sits in a seat that was already released (dangling), no two passengers hold the same berth (double free), and no two people grab the same seat at once (data race).",
            "Lifetimes, ownership, threads, arithmetic, moves; then let the sanitizers confirm.",
        ),
    ),
]

MEDIA = {
    "cpp-iv-implement": [
        diagram(
            "Inside a vector and a shared_ptr",
            "A vector object is three words pointing at raw heap space, built only up to size. Two shared_ptr copies point at the same object and the same control block, whose atomic count decides who deletes.",
            [
                box("vec", "Vec<T> object", 0, 0, "data_ size_=3 cap_=4", "name"),
                box("buf", "heap buffer", 2, 0, "3 built + 1 raw slot", "object"),
                box("a", "SharedPtr a", 0, 2, "on the stack", "name"),
                box("b", "SharedPtr b", 0, 3, "copy of a", "name"),
                box("cb", "control block", 2, 2, "strong=2 weak=0", "accent"),
                box("obj", "T object", 2, 3, "deleted at strong=0", "object"),
            ],
            [
                arrow("vec", "buf", "data_"),
                arrow("a", "cb"), arrow("b", "cb"),
                arrow("a", "obj", dashed=True), arrow("b", "obj", dashed=True),
            ],
        ),
    ],
    "cpp-iv-design": [
        diagram(
            "LRU cache: map finds, list orders",
            "The hash map stores list iterators, so a lookup jumps straight to a node; splice moves it to the front in O(1). When full, the back node is evicted and its key erased from the map.",
            [
                box("k3", "key 3", 1, 0, None, "name"),
                box("k1", "key 1", 2, 0, None, "name"),
                box("k2", "key 2", 3, 0, None, "name"),
                box("n3", "3: goa", 1, 2, "front, most recent", "accent"),
                box("n1", "1: pune", 2, 2, None, "object"),
                box("n2", "2: agra", 3, 2, "back, least recent", "object"),
                box("ev", "evict on put", 4, 2, "when size == cap", "muted"),
            ],
            [
                arrow("k3", "n3"), arrow("k1", "n1"), arrow("k2", "n2"),
                arrow("n3", "n1", "next"), arrow("n1", "n2", "next"),
                arrow("n2", "ev", dashed=True),
            ],
        ),
    ],
    "cpp-iv-output": [
        diagram(
            "Construction and destruction order",
            "For struct D : B with members y then x. The top row is construction, the bottom row destruction: an exact mirror. The initialiser list's order never changes it.",
            [
                box("b1", "B()", 0, 0, "base first", "accent"),
                box("y1", "y built", 1, 0, "declared first", "object"),
                box("x1", "x built", 2, 0, "declared second", "object"),
                box("d1", "D() body", 3, 0, None, "name"),
                box("d2", "~D() body", 3, 2, None, "name"),
                box("x2", "x destroyed", 2, 2, None, "object"),
                box("y2", "y destroyed", 1, 2, None, "object"),
                box("b2", "~B()", 0, 2, "base last", "accent"),
            ],
            [
                arrow("b1", "y1"), arrow("y1", "x1"), arrow("x1", "d1"),
                arrow("d1", "d2", "scope ends", dashed=True),
                arrow("d2", "x2"), arrow("x2", "y2"), arrow("y2", "b2"),
            ],
        ),
    ],
    "cpp-iv-quant": [
        diagram(
            "SPSC ring buffer between two threads",
            "Each index lives on its own cache line and has exactly one writer. The producer writes the slot, then publishes tail with release; the consumer acquires tail, reads the slot, then releases head.",
            [
                box("prod", "producer thread", 0, 1, "market data", "name"),
                box("tail", "tail_", 1, 0, "own 64-byte line", "accent"),
                box("ring", "slots [N]", 2, 1, "index & (N - 1)", "object"),
                box("head", "head_", 3, 0, "own 64-byte line", "accent"),
                box("cons", "consumer thread", 4, 1, "strategy", "name"),
            ],
            [
                arrow("prod", "ring", "write slot"),
                arrow("prod", "tail", "release"),
                arrow("ring", "cons", "read slot"),
                arrow("cons", "head", "release"),
            ],
        ),
    ],
    "cpp-iv-systems": [
        diagram(
            "From a virtual address to memory",
            "Every load and store is translated. A TLB hit is nearly free; a miss walks the page tables; a page that isn't mapped yet raises a page fault and the kernel maps it.",
            [
                box("va", "virtual address", 0, 1, "what your pointer holds", "name"),
                box("tlb", "TLB", 1, 1, "cached translations", "accent"),
                box("pa", "physical address", 3, 1, "then the caches / DRAM", "object"),
                box("walk", "page table walk", 1, 2, "4 or 5 levels", "plain"),
                box("pf", "page fault", 1, 3, "page not present", "muted"),
                box("kern", "kernel maps page", 3, 3, "zero-fill or disk read", "plain"),
            ],
            [
                arrow("va", "tlb"),
                arrow("tlb", "pa", "hit"),
                arrow("tlb", "walk", "miss"),
                arrow("walk", "pa", "fill TLB"),
                arrow("walk", "pf", "not present"),
                arrow("pf", "kern"),
                arrow("kern", "walk", "retry", dashed=True),
            ],
        ),
    ],
}
