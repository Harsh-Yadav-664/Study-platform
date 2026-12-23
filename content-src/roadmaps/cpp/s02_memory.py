from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 2,
    "id": "cpp-mem",
    "title": "Memory, pointers and references",
    "goal": "Know exactly where objects live, how pointers and references work, and how memory bugs happen.",
}

TOPICS = [
    topic(
        "cpp-mem-stack-heap", "Stack, heap and object lifetime", "core", 3, 4, 18,
        covers=[
            "Stack frames and automatic objects",
            "The heap (free store), new and delete",
            "Lifetime ends at scope exit; destructors run in reverse order of construction",
            "Dangling pointers and references to dead locals",
            "Memory layout of a process: text, data, bss, heap, stack",
            "Stack overflow from deep recursion or big local arrays",
            "The standard's words: automatic, dynamic, static and thread storage duration",
        ],
        brief=md("""
            - Each call gets a **stack frame** with its locals and return address. Locals are **automatic**: created when declared, destroyed when their scope ends.
            - Stack allocation just moves the stack pointer, so it is nearly free, but the space is small: about **8 MB** on Linux, **1 MB** on Windows.
            - `new` puts an object on the **heap** (the *free store*). It lives until you `delete` it.
            - Objects in one scope are destroyed in **reverse order** of construction.
            - A pointer or reference to a local that has gone out of scope **dangles**; using it is undefined behaviour.
            - A process is laid out as **text** (code), **data** (initialised globals), **bss** (zeroed globals), **heap** (grows up) and **stack** (grows down).
            - Very deep recursion or a huge local array overflows the stack and crashes.
            - **Trap:** in `std::vector<int> v(1000);` the vector object is on the stack, but its 1000 ints are on the heap.
        """),
        deep=md("""
            ### Where an object lives decides when it dies
            The standard talks about **storage duration**, not "stack" and "heap":

            - **automatic**: locals and parameters. On every real compiler they live in the stack frame.
            - **dynamic**: anything made with `new`. It lives on the heap until `delete`.
            - **static**: globals, `static` locals and `static` members. They live for the whole program.
            - **thread**: `thread_local` objects, one per thread.

            ### Stack frames
            Calling a function pushes a frame: return address, saved registers, parameters that don't fit in registers, and locals. Returning pops it by moving the stack pointer back. That is why automatic objects are fast and why they vanish together. The order matters:

            ```cpp
            struct Tag {
                char c;
                Tag(char x) : c(x) { std::cout << "+" << c; }
                ~Tag() { std::cout << "-" << c; }
            };
            void f() {
                Tag a('a');
                { Tag b('b'); Tag c('c'); }   // inner scope ends: -c then -b
                Tag d('d');
            }                                 // -d then -a
            // f() prints +a+b+c-c-b+d-d-a
            ```

            Last built, first destroyed. A later object may depend on an earlier one, so it must go first.

            ### The heap
            `new T(args)` asks the allocator for memory (usually through `malloc`), then runs the constructor. `delete p` runs the destructor, then returns the memory. Nothing ties the object to a scope:

            ```cpp
            int* make() {
                int* p = new int(42);
                return p;            // fine: the int outlives make()
            }
            int* q = make();
            std::cout << *q << "\\n";  // 42
            delete q;                // your job, exactly once
            ```

            Heap allocation costs more than stack allocation: the allocator searches free lists, may take a lock, and can fragment memory over time. Low-latency code (games, trading) avoids allocating in hot loops for this reason.

            Many types mix both. A `std::vector` or `std::string` object is three pointers or so, sitting wherever you declared it, and it owns a heap buffer for the elements (short strings may fit inside the object itself, the *small string optimisation*).

            ### Dangling: the bug the stack makes easy
            ```cpp
            int* counter() {
                int count = 0;
                return &count;       // count dies when counter() returns
            }
            ```

            The address still points into the old frame. The next call reuses that memory, so `*counter()` may print 0, garbage, or crash. g++ warns (`-Wreturn-local-addr`), but only for direct cases. A lambda capturing a local by reference and stored for later is the same bug in disguise.

            ### Process memory layout
            A typical Linux x86-64 process, from low to high addresses:

            - **text**: machine code; **rodata**: string literals and other constants (read-only).
            - **data**: globals and statics with an initial value, e.g. `int limit = 10;`.
            - **bss**: globals and statics that start at zero, e.g. `static int hits[1000000];`. It takes no space in the executable file; the loader zero-fills it.
            - **heap**: grows upward. Large allocations and shared libraries come from separate `mmap` regions.
            - **stack**: at the top, grows downward, one per thread.

            Address space layout randomisation (ASLR) shifts the bases each run, so never print or rely on addresses.

            ### Stack overflow
            Each frame uses stack, so recursion 10⁶ levels deep, or a local `int grid[2000][2000]` (16 MB), crashes with a segmentation fault. It is common in contests: DFS on a path-shaped tree of 10⁶ nodes. Fixes: make the big array `static`, global or a `std::vector`; turn deep recursion into a loop with an explicit `std::vector` stack; raise the limit (`ulimit -s`) only as a last resort.

            Use it when: deciding where data goes. Default to automatic objects and containers; reach for dynamic lifetime only when an object must outlive its scope or its size is known only at run time.
        """),
        interview=[
            card("What is the difference between the stack and the heap?",
                 "The stack holds automatic objects in per-call frames; allocation is a pointer bump and objects die at scope exit, in reverse order. The heap (free store) holds objects created with `new`; they live until `delete`, allocation is slower and the programmer, or an owning object, manages the lifetime.",
                 twists=["Why is stack allocation faster than heap allocation?",
                         "Does the C++ standard mention a stack or a heap at all? What does it say instead?"]),
            card("In `void f() { std::vector<int> v(1000); }`, where do the 1000 ints live?",
                 "On the heap. The vector object itself (a few pointers) is automatic and lives in `f`'s frame; its constructor allocates the element buffer on the heap, and its destructor frees it when `f` returns.",
                 twists=["Then why can a short `std::string` avoid the heap entirely?"], trap=True),
            card("What happens if a function returns the address of a local variable?",
                 "The local is destroyed when the function returns, so the pointer dangles. Dereferencing it is undefined behaviour: it may seem to work until the next call overwrites the old frame.",
                 twists=["The program prints the right value in a debug build and garbage with -O2. Why might both happen?"]),
            card("Name the segments of a process's memory and what goes in each.",
                 "Text holds code and read-only data such as string literals; data holds initialised globals and statics; bss holds zero-initialised ones; the heap grows up for dynamic allocations; the stack grows down for call frames.",
                 twists=["Why does a 400 MB zero-initialised global array not make the executable 400 MB?"]),
            card("Your recursive DFS crashes on a 10⁶-node chain but works on random trees. Why, and how do you fix it?",
                 "A chain makes the recursion 10⁶ frames deep and overflows the stack (about 8 MB on Linux, 1 MB on Windows). Rewrite it with an explicit `std::vector` stack, or reduce frame size; raising the stack limit is a workaround, not a fix.",
                 twists=["Would marking the function `inline` fix it?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Tag {
                    char c;
                    Tag(char x) : c(x) { std::cout << "+" << c; }
                    ~Tag() { std::cout << "-" << c; }
                };
                int main() {
                    Tag a('a');
                    { Tag b('b'); Tag c('c'); }
                    Tag d('d');
                }
                """, ["+a+b+c-c-b+d-d-a", "+a+b+c-b-c+d-a-d", "+a+b+c+d-d-c-b-a", "+a+b-b+c-c+d-d-a"], 0,
                    "The inner scope ends first, destroying c then b (reverse order). At the end of main, d goes before a."),
            predict("""
                int* p = nullptr;
                {
                    p = new int(42);
                }
                std::cout << *p << "\\n";
                delete p;
                """, ["42", "0", "Error: RuntimeError", "Error: CompileError"], 0,
                    "Only the pointer variable is scoped. The int was created with `new`, so it lives until `delete`."),
            concept("In `void f() { std::vector<int> v(1000); }`, where are the 1000 ints stored?",
                    ["On the heap; only the vector object is in f's stack frame", "All in f's stack frame",
                     "In the bss segment", "In the text segment, next to the code"], 0,
                    "The vector object is a small handle (pointers to its buffer); the buffer itself is a heap allocation."),
            review("An AI wrote this helper for a UPI app. What's wrong?", """
                int* makeCounter() {
                    int count = 0;
                    return &count;
                }
                int* c = makeCounter();
                *c += 1;
                """, ["Line 3: returns the address of a local that dies when the function returns",
                      "Line 2: count must be declared static const", "Line 6: `*c += 1` is not valid C++", "Nothing is wrong"], 0,
                     "Using `c` is undefined behaviour. Return the int by value, or make it `static` if it really must persist."),
            review("An AI wrote this grid DP for a contest. It crashes before printing anything. Why?", """
                long long solve(int n, int m) {
                    long long dp[3000][3000] = {};
                    dp[0][0] = 1;
                    // ... fill dp ...
                    return dp[n - 1][m - 1];
                }
                """, ["Line 2: a 72 MB local array overflows the stack; use std::vector or a static/global array",
                      "Line 2: `= {}` leaves the array uninitialised", "Line 5: n - 1 is out of range when n is 3000",
                      "Nothing is wrong; contests allow 256 MB"], 0,
                     "3000 × 3000 × 8 bytes is about 72 MB. The memory limit counts the heap and globals, but the stack is still only a few MB."),
            concept("Which segment holds `static int hits[1000000];` declared at file scope with no initialiser?",
                    ["bss", "data", "text", "the stack"], 0,
                    "Zero-initialised statics go in bss, which the loader zero-fills; it takes no space in the executable file."),
            scenario("Your recursive DFS passes on random trees but crashes with a segmentation fault when the tree is a single path of 10⁶ nodes. What is going on?",
                     ["Recursion 10⁶ deep overflows the stack; rewrite DFS with an explicit stack",
                      "The heap ran out; call delete more often", "Integer overflow in the node ids",
                      "The tree has a cycle the code doesn't detect"], 0,
                     "Each call uses a frame; a path makes the depth equal to n. An iterative DFS keeps its stack in a heap-backed vector."),
            fill("Fill in the blank so the string outlives any scope and is freed by the `delete`.", """
                std::string* s = ____ std::string("UPI");
                std::cout << s->size() << "\\n";
                delete s;
                """, ["new", "&", "*", "static"], 0,
                 "`new` creates the object on the heap and returns its address. `&` can't take the address of a temporary.", expect="3"),
            order("Put the lines in order so the program prints `open work close`.", [
                "#include <iostream>",
                "struct Guard { Guard() { std::cout << \"open \"; } ~Guard() { std::cout << \"close\\n\"; } };",
                "int main() {",
                "    Guard g;",
                "    std::cout << \"work \";",
                "}",
            ], "The constructor runs at the declaration, the body prints, and the destructor runs as main's scope ends.", expect="open work close"),
            predict("""
                #include <iostream>
                int nextTicket() {
                    static int n = 100;
                    return ++n;
                }
                int main() {
                    nextTicket();
                    nextTicket();
                    std::cout << nextTicket() << "\\n";
                }
                """, ["103", "101", "100", "Error: CompileError"], 0,
                    "A `static` local has static storage duration: it is initialised once and keeps its value between calls."),
            concept("Why is creating a local `int` much cheaper than `new int`?",
                    ["The stack frame is reserved by moving one pointer; new calls the allocator",
                     "Local ints are stored in CPU registers only", "new always makes a system call",
                     "The compiler copies heap ints twice"], 0,
                    "A function reserves its whole frame with one stack-pointer adjustment. The allocator must find a free block and track it."),
        ],
        hook=hook(
            "The stack is a pile of plates in a dhaba kitchen: each order adds a plate on top and clears it when done, last in, first out. The heap is the cold store at the back: you can keep things there as long as you like, but someone has to remember to clear them out.",
            "Locals die at the closing brace, in reverse order; heap objects die only when someone deletes them.",
        ),
    ),
    topic(
        "cpp-mem-pointers", "Pointers and pointer arithmetic", "core", 3, 5, 20,
        covers=[
            "Address-of (&) and dereference (*)",
            "nullptr vs NULL vs 0",
            "Pointer arithmetic on arrays and the one-past-the-end pointer",
            "Pointers to pointers; pointer to const vs const pointer",
            "void* and why it loses type information",
            "Function pointers",
            "Uninitialised pointers and checking for null",
        ],
        brief=md("""
            - `&x` takes the address of `x`; `*p` follows pointer `p` to its object.
            - Use `nullptr` for "points nowhere". `NULL` is a macro and `0` is an int, so they can pick the wrong overload.
            - `p + 1` moves by one **element**, not one byte. `p[i]` means `*(p + i)`.
            - You may form the **one-past-the-end** pointer `a + n` and compare with it, but never dereference it.
            - `int** pp` points to a pointer. Read declarations right to left: `const int* p` is a pointer to a const int (can move, can't write); `int* const p` is a const pointer (can write, can't move).
            - `void*` holds any object address but forgets the type: no `*` or arithmetic until you `static_cast` it back.
            - `int (*op)(int, int) = add;` is a **function pointer**; call `op(2, 3)`.
            - **Trap:** an uninitialised pointer is not null. It holds garbage, so `if (p)` tells you nothing. Initialise to `nullptr`.
        """),
        deep=md("""
            ### The two operators
            ```cpp
            int fare = 120;
            int* p = &fare;   // p holds fare's address
            *p += 30;         // follow p and change fare
            std::cout << fare << "\\n";   // 150
            ```

            `*` in a declaration means "pointer to"; `*` in an expression means "dereference". A pointer has its own storage, so it can be reassigned, copied, and stored in containers.

            ### nullptr, NULL and 0
            `nullptr` (C++11) has its own type, `std::nullptr_t`, which converts to any pointer type and to nothing else. `NULL` is an implementation-defined macro, usually `0` or a compiler built-in, and `0` is an `int`. That matters for overloads:

            ```cpp
            void notify(int userId);
            void notify(const char* message);
            notify(0);        // calls the int version
            notify(nullptr);  // calls the pointer version
            notify(NULL);     // int version, or ambiguous: depends on the compiler
            ```

            Dereferencing a null pointer is undefined behaviour, not a guaranteed crash.

            ### Pointer arithmetic
            Arithmetic is defined only inside one array (or one object treated as an array of one), from the first element up to **one past the last**:

            ```cpp
            int a[] = {10, 20, 30, 40};
            int* p = a + 1;                 // points at 20
            std::cout << *(p + 2) << "\\n";  // 40
            std::cout << p[1] << "\\n";      // 30, same as *(p + 1)
            std::cout << (a + 4) - p << "\\n";  // 3, a std::ptrdiff_t
            ```

            `a + 4` is valid to compute and compare (that is what `end()` iterators are built on), but `*(a + 4)` is out of bounds. Going below the first element, or comparing pointers into different arrays with `<`, is undefined or unspecified; `std::less<T*>` gives a safe total order when you need one, e.g. as a map key.

            ### Pointers to pointers and const
            ```cpp
            int x = 1, y = 2;
            int* p = &x;
            int** pp = &p;
            *pp = &y;     // changes p itself
            **pp = 7;     // changes y
            ```

            You meet `T**` in C APIs that hand back a pointer through a parameter (`int make(Widget** out)`), and in `char** argv`. In C++ a reference to a pointer (`Widget*& out`) or a return value is usually clearer.

            For `const`, read right to left from the name:

            - `const int* p` (same as `int const* p`): pointer to const int. `p = &y` is fine; `*p = 5` is an error.
            - `int* const p = &x`: const pointer to int. `*p = 5` is fine; `p = &y` is an error.
            - `const int* const p`: neither.

            ### void*
            Any object pointer converts to `void*` implicitly, which is how `malloc`, `memcpy` and C callbacks stay generic. The price: the compiler no longer knows what is there. You can't dereference a `void*` or do arithmetic on it in standard C++, and converting back needs `static_cast<int*>(v)`. Casting it to the wrong type compiles fine and is undefined behaviour. Templates give the same genericity with the type kept.

            ### Function pointers
            A function name converts to a pointer to that function:

            ```cpp
            int add(int a, int b) { return a + b; }
            int mul(int a, int b) { return a * b; }

            using BinOp = int (*)(int, int);
            BinOp op = add;
            std::cout << op(3, 4) << "\\n";   // 7
            op = mul;
            std::cout << op(3, 4) << "\\n";   // 12
            ```

            They power C callbacks (`qsort`, signal handlers, plugin tables). A lambda with no captures converts to a function pointer too. Calls through a pointer usually can't be inlined, which is one reason `std::sort` with a lambda beats `qsort`.

            ### Edge cases interviewers like
            - `int* a, b;` declares one pointer and one `int`. Write one declaration per line.
            - Deleting or dereferencing an uninitialised pointer is undefined. Always initialise: `int* p = nullptr;`.
            - `sizeof(p)` is the size of the pointer, not of what it points to.

            Use it when: you need an optional, reseatable link to an object, a C API, or a callback. For ownership, use smart pointers; for a required parameter, use a reference.
        """),
        interview=[
            card("What is the difference between `nullptr`, `NULL` and `0`?",
                 "`nullptr` has type `std::nullptr_t` and converts only to pointer types. `NULL` is an implementation-defined macro and `0` is an `int`, so with overloads `f(int)` and `f(char*)`, `f(NULL)` may call the int version or be ambiguous, while `f(nullptr)` always picks the pointer.",
                 twists=["Why did C++11 add a new keyword when `0` already worked as a null pointer?"]),
            card("Explain `const int* p`, `int* const p` and `const int* const p`.",
                 "Read right to left. The first is a pointer to a const int: it can point elsewhere but can't modify the int. The second is a const pointer to int: it always points at the same int but can modify it. The third can do neither.",
                 twists=["Is `int const* p` the same as `const int* p` or `int* const p`?",
                         "Does `const int* p = &x;` make `x` itself const?"], trap=True),
            card("What does `p + 1` mean when `p` is an `int*`?",
                 "It points to the next `int`, i.e. `sizeof(int)` bytes further on. Arithmetic is scaled by the element size, and it is only defined within one array, up to one past the end.",
                 twists=["Why is it legal to compute `a + n` for an array of n elements but not to dereference it?"]),
            card("Why can't you dereference a `void*`?",
                 "Because `void*` carries no type: the compiler doesn't know the size or type of the object there. You must `static_cast` it back to the right pointer type, and getting that type wrong is undefined behaviour.",
                 twists=["In C you can assign `malloc`'s result to `int*` directly. Why does C++ need a cast?"]),
            card("When would you use a function pointer instead of a template or `std::function`?",
                 "When talking to a C API, building a table of handlers chosen at run time, or keeping a callback small and type-erased without allocation. Templates inline better; `std::function` can hold capturing lambdas but costs an indirection and sometimes a heap allocation.",
                 twists=["Can a lambda that captures a variable be passed to `qsort`? Why not?"]),
        ],
        checks=[
            predict("""
                int x = 10;
                int* p = &x;
                *p += 5;
                std::cout << x << "\\n";
                """, ["15", "10", "5", "Error: CompileError"], 0,
                    "`*p` is `x` itself, so adding through the pointer changes x."),
            predict("""
                int a[] = {10, 20, 30, 40};
                int* p = a + 1;
                std::cout << *(p + 2) << " " << p[1] << " " << (a + 4 - p) << "\\n";
                """, ["40 30 3", "30 20 3", "40 30 4", "50 30 3"], 0,
                    "p points at 20; p + 2 at 40; p[1] is 30. Subtracting pointers counts elements: from index 1 to 4 is 3."),
            predict("""
                #include <iostream>
                void show(int) { std::cout << "int\\n"; }
                void show(int*) { std::cout << "pointer\\n"; }
                int main() {
                    show(0);
                    show(nullptr);
                }
                """, ["int\npointer", "pointer\npointer", "int\nint", "Error: CompileError"], 0,
                    "The literal 0 is an int, so it picks show(int). nullptr only converts to pointers."),
            predict("""
                int x = 1, y = 2;
                int* p = &x;
                int** pp = &p;
                *pp = &y;
                **pp = 7;
                std::cout << x << " " << y << " " << *p << "\\n";
                """, ["1 7 7", "7 2 7", "7 7 7", "1 2 7"], 0,
                    "`*pp = &y` repoints p at y; `**pp = 7` writes through p into y. x is untouched."),
            fill("Fill in a type so `p` can move to `b` but can never change the ints it points at.", """
                int a = 1, b = 2;
                ____ p = &a;
                p = &b;
                std::cout << *p << "\\n";
                """, ["const int*", "int* const", "const int* const", "int&"], 0,
                 "`const int*` is a pointer to const: reseatable, read-only. `int* const` can't be reassigned, so `p = &b` fails.", expect="2"),
            predict("""
                int x = 5;
                void* v = &x;
                std::cout << *v << "\\n";
                """, ["Error: CompileError", "5", "0", "Error: RuntimeError"], 0,
                    "A `void*` has no pointee type, so `*v` doesn't compile. `*static_cast<int*>(v)` would print 5."),
            predict("""
                #include <iostream>
                int add(int a, int b) { return a + b; }
                int mul(int a, int b) { return a * b; }
                int main() {
                    int (*op)(int, int) = add;
                    std::cout << op(3, 4) << " ";
                    op = mul;
                    std::cout << op(3, 4) << "\\n";
                }
                """, ["7 12", "7 7", "12 12", "Error: CompileError"], 0,
                    "`op` is a function pointer; assigning `mul` repoints it, so the second call multiplies."),
            review("An AI wrote this to total an array of scores. What's wrong?", """
                int total(const int* a, int n) {
                    int s = 0;
                    for (const int* p = a; p <= a + n; ++p)
                        s += *p;
                    return s;
                }
                """, ["Line 3: `<=` dereferences a + n, one past the end; use `<`", "Line 1: `const int*` stops `s` from changing",
                      "Line 4: `*p` should be `&p`", "Nothing is wrong"], 0,
                     "One-past-the-end may be formed and compared but never dereferenced. The loop reads one element too many."),
            review("An AI wrote this to find the first score above 90. What's wrong?", """
                int* firstTopper(int* scores, int n) {
                    int* best;
                    for (int i = 0; i < n; ++i)
                        if (scores[i] > 90) { best = &scores[i]; break; }
                    return best;
                }
                """, ["Line 2: best is uninitialised, so with no topper it returns garbage; start with nullptr",
                      "Line 4: `&scores[i]` copies the score", "Line 1: arrays can't be passed as int*", "Nothing is wrong"], 0,
                     "An uninitialised pointer holds an indeterminate value; even reading it is undefined. Initialise to nullptr so callers can check."),
            scenario("A teammate ports a C ranking module to C++ and keeps `qsort` with a `int cmp(const void*, const void*)` comparator. It is 2-3x slower than `std::sort` with a lambda on the same data. Why?",
                     ["qsort calls the comparator through a function pointer on void*, which blocks inlining",
                      "qsort is always O(n²)", "std::sort runs on multiple threads by default", "void* comparisons copy each element"], 0,
                     "std::sort is a template: the lambda's code is inlined into the sort loop with the real types. qsort makes an indirect call per comparison."),
            concept("What does `int* a, b;` declare?",
                    ["a is an int pointer and b is a plain int", "Both a and b are int pointers",
                     "a is an int and b is a pointer", "It doesn't compile"], 0,
                    "The `*` binds to the name, not the type. Declare one variable per line to avoid this."),
            order("Put the lines in order so the program prints `5 3`.", [
                "#include <iostream>",
                "void swapInts(int* a, int* b) {",
                "    int t = *a;",
                "    *a = *b;",
                "    *b = t;",
                "}",
                "int main() { int x = 3, y = 5; swapInts(&x, &y); std::cout << x << \" \" << y << \"\\n\"; }",
            ], "Save *a first, overwrite it with *b, then put the saved value in *b. The caller passes addresses.", expect="5 3"),
        ],
        hook=hook(
            "A pointer is a locker key with a number on it. The key is not your bag: you can copy it, swap it for another, or have a key to nothing (nullptr). Use a key for a locker that was emptied and you get someone else's things, or nothing at all.",
            "A pointer is an address with a type; always know what it points at and whether it is still alive.",
        ),
    ),
    topic(
        "cpp-mem-references", "References vs pointers", "core", 3, 4, 18,
        covers=[
            "A reference is an alias that must be bound once, at initialisation",
            "References cannot be null or reseated; assignment writes through",
            "const references (and T&&) extend a temporary's lifetime; function returns don't",
            "Returning references to locals: the classic bug",
            "When to use a pointer vs a reference in an API",
            "References to arrays keep the size; passing by value decays",
            "Range-for by value vs by reference",
        ],
        brief=md("""
            - `int& r = x;` makes `r` another name for `x`, bound at initialisation, forever.
            - `r = y;` does **not** rebind `r`: it copies y's value into x.
            - A valid reference is never null. `int& r = *p;` with a null `p` is already undefined behaviour.
            - `const T&` can bind to a temporary and **extends its life** to the reference's scope: `const std::string& s = make();` is safe. A plain `T&` can't bind to a temporary at all.
            - Returning a reference to a local (or to a parameter bound to a temporary) dangles.
            - APIs: `const T&` for big read-only inputs, `T&` for required in/out parameters, `T*` or `std::optional` when "nothing" is valid.
            - `int (&a)[5]` binds to a whole array and keeps its size; a plain array parameter decays to a pointer.
            - **Trap:** `for (auto x : v) x *= 2;` changes copies. Write `auto&` to change the elements.
        """),
        deep=md("""
            ### An alias, not an object
            A reference is a second name for an existing object. Once bound, every use of the reference is a use of that object:

            ```cpp
            int a = 1, b = 2;
            int& r = a;    // r is a
            r = b;         // a = 2; r still refers to a
            r = 10;        // a = 10
            std::cout << a << " " << b << "\\n";   // 10 2
            ```

            The standard doesn't say whether a reference takes storage; when it is a member or must survive across calls, compilers implement it as a hidden pointer. But you can't take its address (`&r` is the address of `a`), make an array of references, or have a reference to a reference. `sizeof(r)` gives the size of the referred-to type.

            Rules that follow from "alias":

            - It must be initialised: `int& r;` does not compile.
            - It can't be reseated. A class with a reference member therefore has no usable copy assignment by default.
            - It can't be null in a valid program. Code like `int& r = *p;` with `p == nullptr` is undefined at that line, not later.

            ### Binding to temporaries
            A non-const lvalue reference refuses temporaries, which protects you from changing something that is about to vanish. A `const` reference (or an rvalue reference `T&&`) accepts them and **extends the temporary's lifetime** to match the reference:

            ```cpp
            std::string make() { return "IRCTC"; }

            const std::string& s = make();   // OK: the temporary lives as long as s
            std::string& t = make();         // error: can't bind to a temporary
            ```

            The extension happens only when the temporary binds **directly** to the reference. It does not pass through a function that returns a reference:

            ```cpp
            const int& bigger(const int& a, const int& b) { return a > b ? a : b; }
            const int& m = bigger(3, 7);     // the temporaries 3 and 7 die at the ;
            std::cout << m;                  // dangling: undefined behaviour
            ```

            `std::max` and `std::min` return `const T&` and have exactly this trap. Store the result by value: `int m = std::max(3, 7);`.

            ### Returning references
            Returning a reference is fine when the object outlives the call: an element of a container you were given, a member of `*this`, a static. Returning a reference to a local is always wrong:

            ```cpp
            const std::string& greet(const std::string& name) {
                std::string msg = "Namaste, " + name;
                return msg;    // msg is destroyed here
            }
            ```

            Return `std::string` by value instead; copy elision and moves make it cheap.

            References also dangle when the object they point into moves. `int& first = v[0]; v.push_back(4);` may reallocate the vector's buffer and leave `first` pointing at freed memory.

            ### Pointer or reference in an API?
            - **`const T&`**: read-only input that is expensive to copy (`const std::vector<Order>&`). For strings, `std::string_view` is often better.
            - **`T&`**: a required output or in/out parameter. The caller can't pass null by mistake.
            - **`T*`**: "may be absent", or a link that must be reseated later. For return values, `std::optional<T>` usually says "may be absent" more clearly.
            - **By value**: small types (`int`, `double`, iterators, `string_view`), or when you'd copy anyway.

            The Google style guide once required pointers for out-parameters so `f(&x)` showed the mutation at the call site; current guidance accepts references. Know both arguments.

            ### References to arrays
            ```cpp
            template <std::size_t N>
            std::size_t count(const int (&arr)[N]) { return N; }

            int marks[] = {90, 85, 77, 64, 98};
            std::cout << count(marks) << "\\n";   // 5
            ```

            The parentheses matter: `const int (&arr)[N]` is a reference to an array of N ints, while `const int& arr[N]` would be an (illegal) array of references. This is how `std::size` works. A by-value parameter `int arr[]` decays to `int*` and loses N.

            ### Range-for
            `for (auto x : v)` copies each element; `for (auto& x : v)` aliases it; `for (const auto& x : v)` reads without copying. Use `const auto&` for strings and structs, plain `auto` for ints.

            Use it when: a function needs a required object to read or change. Use a pointer when "no object" is a legal state or the link must change.
        """),
        interview=[
            card("What are the differences between a pointer and a reference?",
                 "A reference must be initialised, can't be null and can't be reseated; it is used with object syntax and is an alias. A pointer is an object of its own: it can be null, reassigned, incremented and pointed to.",
                 twists=["Can you have a pointer to a reference? A reference to a pointer?",
                         "What does `sizeof` give for a reference?"]),
            card("Why does `const std::string& s = make();` work but `std::string& s = make();` doesn't?",
                 "A non-const lvalue reference can't bind to a temporary. A const reference can, and binding directly extends the temporary's lifetime to the reference's scope.",
                 twists=["Does lifetime extension still apply if the temporary passes through a function that returns `const T&`?"]),
            card("Is `const int& m = std::max(3, 7);` safe?",
                 "No. `std::max` returns a reference to one of its arguments, which are temporaries that die at the end of the statement, so `m` dangles. Store the result by value.",
                 twists=["Why is `int m = std::max(3, 7);` fine?"], trap=True),
            card("When would you take a parameter by pointer rather than by reference?",
                 "When the argument is optional (null is meaningful) or the callee must store and later repoint it. For required parameters use a reference; for read-only large inputs use `const T&`.",
                 twists=["What would you return instead of a pointer to mean 'maybe a value'?"]),
            card("Does `int& r = *p;` with `p == nullptr` crash on that line?",
                 "It is undefined behaviour on that line, but often nothing visible happens until `r` is used, because forming the reference may not touch memory. That is why a 'null reference' bug is reported far from its cause.",
                 twists=["Can a function that takes `int&` check whether it received a null reference?"], trap=True),
        ],
        checks=[
            predict("""
                int a = 1, b = 2;
                int& r = a;
                r = b;
                r = 10;
                std::cout << a << " " << b << "\\n";
                """, ["10 2", "1 10", "2 10", "10 10"], 0,
                    "`r = b` copies b's value into a; it doesn't rebind r. Then `r = 10` sets a to 10."),
            predict("""
                int x = 5;
                int& r;
                r = x;
                std::cout << r << "\\n";
                """, ["Error: CompileError", "5", "0", "Error: RuntimeError"], 0,
                    "A reference must be bound when it is declared; `int& r;` is ill-formed."),
            fill("Fill in the type so the temporary returned by `make()` is kept alive and the program prints `5`.", """
                #include <iostream>
                #include <string>
                std::string make() { return "IRCTC"; }
                int main() {
                    ____ s = make();
                    std::cout << s.size() << "\\n";
                }
                """, ["const std::string&", "std::string&", "std::string*", "int&"], 0,
                 "A const reference binds to the temporary and extends its lifetime; a plain `std::string&` refuses temporaries.", expect="5"),
            predict("""
                #include <iostream>
                template <std::size_t N>
                std::size_t count(const int (&arr)[N]) { return N; }
                int main() {
                    int marks[] = {90, 85, 77, 64, 98};
                    std::cout << count(marks) << "\\n";
                }
                """, ["5", "1", "2", "Error: CompileError"], 0,
                    "A reference to an array doesn't decay; the template deduces N = 5."),
            predict("""
                std::vector<int> fares{100, 200, 300};
                for (int f : fares) f += 10;
                for (int& f : fares) f *= 2;
                std::cout << fares[0] << " " << fares[2] << "\\n";
                """, ["200 600", "220 620", "110 310", "100 300"], 0,
                    "The first loop changes copies; the second aliases each element and doubles it."),
            review("An AI wrote this greeting helper. What's wrong?", """
                const std::string& greet(const std::string& name) {
                    std::string msg = "Namaste, " + name;
                    return msg;
                }
                """, ["Line 3: returns a reference to a local that is destroyed on return",
                      "Line 1: `name` should be taken by value", "Line 2: `+` can't join a literal and a string",
                      "Nothing is wrong; const references extend lifetimes"], 0,
                     "Lifetime extension only applies when a temporary binds directly to a reference you declare. Return std::string by value."),
            review("An AI wrote this to keep the best score. What's wrong?", """
                const int& best = std::max(currentScore(), 90);
                updateLeaderboard();
                std::cout << best << "\\n";
                """, ["Line 1: std::max returns a reference to a temporary that dies at the end of the line",
                      "Line 1: std::max needs two variables of the same name", "Line 3: best is copied too late",
                      "Nothing is wrong"], 0,
                     "Both arguments are temporaries; the returned reference dangles after the statement. Write `int best = std::max(...)`."),
            review("An AI wrote this while building a list of orders. What's wrong?", """
                std::vector<int> orders{101, 102, 103};
                int& first = orders[0];
                orders.push_back(104);
                std::cout << first << "\\n";
                """, ["Line 3: push_back may reallocate, leaving `first` dangling",
                      "Line 2: a reference can't bind to a vector element", "Line 4: first prints 104",
                      "Nothing is wrong"], 0,
                     "If the vector grows past its capacity it moves its elements to a new buffer; old references, pointers and iterators dangle."),
            concept("For `double d = 1.5; double& r = d;`, what is `sizeof(r)`?",
                    ["sizeof(double)", "sizeof(double*)", "0, references take no space", "It doesn't compile"], 0,
                    "sizeof applied to a reference gives the size of the referred-to type."),
            scenario("You're designing `findSeat(const Train& t)` for a booking service. Sometimes no seat is free. What should it return?",
                     ["std::optional<Seat> (or a pointer that may be null)", "Seat& and return a reference to a dummy seat",
                      "Seat& and let callers catch a null reference", "void, and print a message"], 0,
                     "A reference can't express 'nothing'. Use std::optional for a value, or a pointer when the seat lives elsewhere."),
            order("Put the lines in order so the program prints `72`.", [
                "int a = 1, b = 2;",
                "int& r = a;",
                "r = b;",
                "r += 5;",
                "std::cout << a << b << \"\\n\";",
            ], "Bind r to a, copy b into a (2), add 5 (7). b stays 2.", expect="72"),
        ],
        hook=hook(
            "A reference is a nickname. If your friend Rahul is called 'Captain' in the hostel, telling 'Captain' something tells Rahul; you can't later decide 'Captain' means someone else. A pointer is a slip of paper with a room number: you can cross it out and write another, or leave it blank.",
            "A reference is the object under another name, bound once; a pointer is a separate thing that holds an address.",
        ),
    ),
    topic(
        "cpp-mem-dynamic", "new, delete and memory bugs", "interview", 3, 5, 25,
        covers=[
            "new/delete vs new[]/delete[] and the mismatch",
            "Memory leaks, double free and use-after-free",
            "Placement new and explicit destructor calls",
            "Out of memory: std::bad_alloc and nothrow new",
            "Tools: AddressSanitizer and Valgrind",
            "Why modern code rarely writes delete: unique_ptr, make_unique, containers",
            "delete on nullptr is safe; delete on a non-heap pointer is not",
        ],
        brief=md("""
            - `new T` pairs with `delete p`; `new T[n]` pairs with `delete[] p`. Mixing them is undefined behaviour.
            - **Leak**: losing the last pointer before `delete` (often an early `return` or an exception). **Double free**: deleting twice. **Use-after-free**: touching memory after `delete`.
            - `delete nullptr` does nothing, so `delete p; p = nullptr;` makes a second delete harmless (but hides the logic bug).
            - **Placement new** `new (buf) T(...)` builds an object in memory you already have; you must call `p->~T()` yourself.
            - When memory runs out, `new` throws `std::bad_alloc`; `new (std::nothrow) T` returns `nullptr` instead.
            - Catch these bugs with **AddressSanitizer** (`-fsanitize=address -g`, about 2x slower) or **Valgrind** (no rebuild, 20-50x slower).
            - Modern C++ rarely writes `delete`: use `std::make_unique`, `std::vector` and other owners that free in their destructors.
            - **Trap:** "my program didn't crash, so there's no use-after-free." Freed memory often still holds the old bytes.
        """),
        deep=md("""
            ### What new and delete actually do
            `new Order{...}` does two things: it calls `operator new` to get raw memory (normally via `malloc`), then runs the constructor. `delete p` runs the destructor, then calls `operator delete`. The array forms do the same for every element, and for types with destructors `new[]` usually stores the element count just before the array so `delete[]` knows how many destructors to run. That is why the forms must match:

            ```cpp
            auto* one = new Order{};
            auto* many = new Order[50];
            delete one;      // correct
            delete[] many;   // correct
            // delete many;  // undefined: wrong deallocation function, destructors skipped
            ```

            ### The three classic bugs
            **Leak.** Memory you can no longer reach and never free:

            ```cpp
            bool handle(int n) {
                int* buf = new int[n];
                if (n > 1000) return false;   // leaks buf
                parse(buf, n);                // if this throws, leaks too
                delete[] buf;
                return true;
            }
            ```

            One leak per request in a long-running server ends with the process killed by the OS.

            **Double free.** Two pointers to the same object, both deleted:

            ```cpp
            int* p = new int(5);
            int* q = p;
            delete p;
            delete q;   // undefined: corrupts the allocator, often aborts
            ```

            **Use-after-free.** Reading or writing an object after its `delete`. The allocator may have handed that memory to someone else, so a stale pointer silently corrupts another object. Use-after-free is one of the most exploited bug classes in browsers; it is a big part of why Chrome and Android invest in memory-safe languages and hardened allocators.

            ### Placement new
            Sometimes you already have memory: a buffer from a pool, shared memory, or a slot in your own container. Placement new constructs an object there without allocating:

            ```cpp
            alignas(Point) unsigned char buf[sizeof(Point)];
            Point* p = new (buf) Point(3, 4);   // no heap allocation
            std::cout << p->x + p->y << "\\n";  // 7
            p->~Point();                        // you must destroy it yourself
            // never `delete p`: the memory didn't come from new
            ```

            The buffer must be large enough and suitably aligned (`alignas`). This is how `std::vector` builds elements in its spare capacity and how low-latency systems recycle message objects. C++20's `std::construct_at` and `std::destroy_at` are safer spellings of the same thing.

            ### Running out of memory
            ```cpp
            try {
                auto* huge = new char[std::size_t(1) << 62];
            } catch (const std::bad_alloc&) {
                std::cout << "no memory\\n";
            }
            char* maybe = new (std::nothrow) char[std::size_t(1) << 62];
            if (!maybe) std::cout << "got nullptr\\n";
            ```

            On Linux, small allocations rarely fail because of **overcommit**: the kernel promises memory and kills the process later (the OOM killer) if it can't deliver. Requests larger than the address space or a container limit do fail at once.

            ### Finding the bugs
            - **AddressSanitizer**: compile with `g++ -fsanitize=address -g -fno-omit-frame-pointer`. It reports heap-use-after-free, double free, buffer overflows and (via LeakSanitizer) leaks, with the stack traces of both the bad access and the original free. Slowdown is roughly 2x, so it fits in CI.
            - **UndefinedBehaviorSanitizer** (`-fsanitize=undefined`) catches signed overflow, bad shifts and misaligned access.
            - **Valgrind memcheck**: `valgrind --leak-check=full ./app`. No rebuild needed, but 20-50x slower. Not available on Windows; MSVC has its own ASan.

            ### Why modern code rarely writes delete
            Every manual `delete` is a promise that every path through the code, including exceptions, reaches it exactly once. Owning types keep that promise for you:

            ```cpp
            auto buf = std::make_unique<int[]>(n);   // freed on every return and throw
            std::vector<int> scores(n);              // same, plus size and growth
            ```

            The C++ Core Guidelines say to avoid explicit `new` and `delete` in application code. You still need to understand them: interviews ask, legacy code uses them, and smart pointers, containers and allocators are built on top of them.

            Use it when: writing an owning type, a pool or a container yourself. Everywhere else, let `unique_ptr`, `shared_ptr` and containers own the memory.
        """),
        interview=[
            card("What happens if you allocate with `new[]` and free with `delete`?",
                 "Undefined behaviour. In practice the wrong deallocation function is called with the wrong pointer, and only one destructor runs, so it can leak, corrupt the heap or crash. Always pair `new[]` with `delete[]`, or use `std::vector` / `std::unique_ptr<T[]>`.",
                 twists=["For `new int[10]` freed with `delete`, it 'works' on your machine. Is the code correct?"], trap=True),
            card("Explain leak, double free and use-after-free, and how you'd find each.",
                 "A leak is memory never freed after its last pointer is lost; a double free deletes the same block twice; a use-after-free touches memory after it was freed. AddressSanitizer reports all three with stack traces; Valgrind finds them without recompiling.",
                 twists=["Which of the three is most dangerous for security, and why?",
                         "Why might a use-after-free never crash in testing?"]),
            card("What is placement new and when is it used?",
                 "It constructs an object in memory you already own, without allocating: `new (buf) T(args)`. You must ensure size and alignment and call the destructor explicitly. Containers, memory pools and shared-memory systems use it.",
                 twists=["Why must you never call `delete` on a pointer from placement new?"]),
            card("What does `new` do when memory runs out?",
                 "It throws `std::bad_alloc`. `new (std::nothrow) T` returns `nullptr` instead. On Linux with overcommit, small allocations often succeed and the process is killed later when the memory is touched.",
                 twists=["Is checking `if (p == nullptr)` after a plain `new` useful?"], trap=True),
            card("Why does modern C++ code rarely contain `delete`?",
                 "Because ownership is given to RAII types such as `std::unique_ptr`, `std::shared_ptr` and containers, whose destructors free memory on every path, including exceptions. Manual delete is easy to skip or repeat.",
                 twists=["Your function has three returns and can throw. How many places need `delete` if you use raw `new`? With `unique_ptr`?"]),
        ],
        checks=[
            concept("What is wrong with `int* a = new int[100]; delete a;`?",
                    ["It's undefined behaviour: new[] must be paired with delete[]", "Nothing; delete frees arrays too",
                     "It frees only the first element but is otherwise defined", "It doesn't compile"], 0,
                    "The array and single-object forms may use different bookkeeping. The mismatch is undefined even when it seems to work."),
            review("An AI wrote this request handler. What's wrong?", """
                bool handle(int n) {
                    int* buf = new int[n];
                    if (n > 1000) return false;
                    parse(buf, n);
                    delete[] buf;
                    return true;
                }
                """, ["Line 3: the early return (and any throw from parse) leaks buf; use std::vector<int> buf(n)",
                      "Line 5: should be `delete buf`", "Line 2: new can't take a variable size", "Nothing is wrong"], 0,
                     "Every path must reach delete[]. A vector or make_unique<int[]> frees on every return and exception."),
            review("An AI wrote this cleanup code. What's wrong?", """
                int* p = new int(5);
                int* q = p;
                delete p;
                delete q;
                """, ["Line 4: q points to the same int, so it is freed twice", "Line 2: copying a pointer copies the int",
                      "Line 3: should be delete[] p", "Nothing is wrong"], 0,
                     "Two pointers, one object. The second delete is a double free, which is undefined and often aborts."),
            review("An AI wrote this order queue. What's wrong?", """
                std::vector<Order*> pending;
                Order* o = new Order{101, 499};
                pending.push_back(o);
                delete o;
                std::cout << pending.front()->amount << "\\n";
                """, ["Line 5: reads an Order after it was deleted (use-after-free)", "Line 3: push_back copies the Order",
                      "Line 2: braces can't initialise an Order", "Nothing is wrong"], 0,
                     "The vector holds a copy of the pointer, not of the object. Store std::unique_ptr<Order> or Order values."),
            predict("""
                #include <iostream>
                #include <new>
                struct Point {
                    int x, y;
                    Point(int a, int b) : x(a), y(b) { std::cout << "built "; }
                    ~Point() { std::cout << "gone"; }
                };
                int main() {
                    alignas(Point) unsigned char buf[sizeof(Point)];
                    Point* p = new (buf) Point(3, 4);
                    std::cout << p->x + p->y << " ";
                    p->~Point();
                    std::cout << "\\n";
                }
                """, ["built 7 gone", "built 7", "7 gone", "Error: CompileError"], 0,
                    "Placement new runs the constructor in buf; the destructor runs only because we call it explicitly."),
            predict("""
                #include <iostream>
                #include <new>
                int main() {
                    char* p = new (std::nothrow) char[std::size_t(1) << 62];
                    std::cout << (p == nullptr) << "\\n";
                    delete[] p;
                }
                """, ["1", "0", "Error: std::bad_alloc", "Error: CompileError"], 0,
                    "4 EiB can't be allocated. The nothrow form returns nullptr instead of throwing, and delete[] on nullptr is a no-op."),
            predict("""
                #include <iostream>
                #include <memory>
                struct Ticket { ~Ticket() { std::cout << "freed\\n"; } };
                int main() {
                    {
                        auto t = std::make_unique<Ticket>();
                        std::cout << "using\\n";
                    }
                    std::cout << "after\\n";
                }
                """, ["using\nfreed\nafter", "using\nafter\nfreed", "freed\nusing\nafter", "using\nafter"], 0,
                    "unique_ptr deletes its object when it goes out of scope, so `freed` prints at the inner closing brace."),
            scenario("A payments service crashes once a day in production with a corrupted-heap abort. You can rebuild it. What is the most effective first step?",
                     ["Build with -fsanitize=address -g and replay traffic; ASan reports the bad access and where the memory was freed",
                      "Add `p = nullptr` after every delete and hope", "Increase the server's RAM", "Switch to -O0 permanently"], 0,
                     "ASan catches heap-use-after-free and double free at the moment they happen, with both stack traces."),
            concept("What does `delete p;` do when `p` is `nullptr`?",
                    ["Nothing; it's safe", "Undefined behaviour", "Throws std::bad_alloc", "Crashes with a segfault"], 0,
                    "Deleting a null pointer is defined as a no-op, so you never need `if (p) delete p;`."),
            concept("Which statement about Valgrind and AddressSanitizer is true?",
                    ["ASan needs a rebuild and is much faster; Valgrind runs the existing binary but far slower",
                     "Valgrind is a compiler flag", "ASan only finds leaks", "Both only work on Windows"], 0,
                    "ASan instruments code at compile time (~2x slowdown). Valgrind emulates the CPU at run time (20-50x)."),
            fill("Fill in the blank to free the array correctly.", """
                int n = 5;
                int* marks = new int[n];
                // ... use marks ...
                ____ marks;
                """, ["delete[]", "delete", "free(marks);", "marks.clear();"], 0,
                 "Memory from new[] must be returned with delete[]. free() is for malloc, and raw arrays have no clear()."),
            order("Put the lines in order to allocate, use and free a dynamic array so it prints `60`.", [
                "int n = 3;",
                "int* marks = new int[n]{10, 20, 30};",
                "std::cout << marks[0] + marks[1] + marks[2] << \"\\n\";",
                "delete[] marks;",
            ], "Allocate with new[], use, then delete[] last; using the array after delete[] would be use-after-free.", expect="60"),
        ],
        hook=hook(
            "Heap memory is a hotel room. new is check-in, delete is check-out. Forget to check out and you pay forever (a leak). Check out twice and the front desk panics (double free). Walk back in after check-out and you might be in someone else's room (use-after-free).",
            "Every new needs exactly one matching delete on every path; let an owner do it for you.",
        ),
    ),
    topic(
        "cpp-mem-arrays-decay", "Arrays, decay and C-style strings", "interview", 2, 5, 22,
        covers=[
            "Array-to-pointer decay when passed to functions",
            "sizeof on arrays vs pointers; std::size",
            "Buffer overflows and why strcpy and sprintf are dangerous",
            "Multidimensional arrays in memory (row-major); vector<vector> is not contiguous",
            "std::array and std::span as safer options",
            "String literals are const char arrays ending in '\\0'",
            "Built-in arrays can't be assigned or returned",
        ],
        brief=md("""
            - An array **decays** to a pointer to its first element in most expressions. A parameter `int a[10]` is really `int* a`.
            - So `sizeof(a)` gives the array size in its own scope, but the pointer size inside a function it was passed to.
            - `std::size(a)` (C++17) gives the element count and refuses to compile on a pointer.
            - `strcpy`, `strcat` and `sprintf` write until the source ends, not until the buffer ends: classic **buffer overflows**. Use `std::string`, or `snprintf` with the buffer size.
            - `int g[3][4]` is one block of 12 ints, **row-major**: `g[r][c]` is element `r * 4 + c`.
            - `std::array<int, N>` keeps its size, copies by value and has `.at()`. `std::span<T>` (C++20) is a non-owning pointer-plus-length view.
            - `"UPI"` has type `const char[4]`: three letters and a `'\\0'`. Modifying a literal is undefined.
            - **Trap:** `char* s = "hi";` is ill-formed since C++11; g++ only warns. Use `const char*` or `std::string`.
        """),
        deep=md("""
            ### Decay
            A built-in array is a fixed block of elements, and its size is part of its type: `int marks[5]` has type `int[5]`. But an array expression converts to a pointer to its first element almost everywhere: when passed to a function, assigned to a pointer, or used in arithmetic. The exceptions are `sizeof`, `&marks`, `decltype`, binding to a reference, and initialising a `char` array from a string literal.

            ```cpp
            double average(int marks[]) {          // really: int* marks
                int n = sizeof(marks) / sizeof(marks[0]);   // pointer size / int size, NOT 5
                // ...
            }
            int marks[5] = {70, 82, 91, 66, 88};
            std::cout << sizeof(marks) / sizeof(marks[0]) << "\\n";   // 5, array still whole here
            std::cout << std::size(marks) << "\\n";                   // 5, and won't compile on a pointer
            ```

            g++ warns about `sizeof` on an array parameter (`-Wsizeof-array-argument`), but nothing stops the code. Pass `(const int* data, std::size_t n)`, a reference to the array, or a `std::span`.

            `marks` and `&marks` hold the same address but have different types: `int*` versus `int (*)[5]`. So `marks + 1` moves one int further, while `&marks + 1` moves a whole array of five ints.

            Arrays can't be assigned (`b = a;` doesn't compile) or returned from functions. Wrap them in a struct, or use `std::array`, which can.

            ### C strings and overflows
            A C string is a `char` array ending in a zero byte. Every function that handles one trusts that byte and knows nothing about the buffer size:

            ```cpp
            void saveName(const char* input) {
                char name[16];
                std::strcpy(name, input);   // input of 16+ chars writes past name
            }
            ```

            Writing past the end overwrites whatever sits next on the stack: other locals, saved registers, the return address. That is a **stack buffer overflow**, the bug behind the 1988 Morris worm and countless exploits since. Stack canaries, ASLR and non-executable stacks make attacks harder; they don't make the code correct.

            Safer options, best first: `std::string name = input;`, or `std::snprintf(buf, sizeof buf, "%s", input)`, which truncates and always terminates. `strncpy` is a poor fix: it does not write the terminator when it truncates.

            String literals are arrays of **const** char with the terminator counted: `sizeof("UPI")` is 4 and `std::strlen("UPI")` is 3. They usually live in read-only memory, so writing to one is undefined and typically segfaults. `char s[] = "hi";` is different: it copies the literal into your own modifiable array.

            ### Multidimensional arrays
            `int g[3][4]` is an array of 3 arrays of 4 ints, stored as one contiguous block, row after row:

            ```cpp
            const int R = 3, C = 4;
            std::vector<int> flat(R * C);
            for (int r = 0; r < R; ++r)
                for (int c = 0; c < C; ++c)
                    flat[r * C + c] = r * 10 + c;   // same layout as int g[3][4]
            std::cout << flat[6] << "\\n";           // row 1, col 2: 12
            ```

            Looping row by row walks memory in order, which the CPU cache loves; looping column by column jumps `C` ints each step and can be several times slower on large grids. Passing `g` to a function needs every size but the first: `void show(int g[][4], int rows)`.

            `std::vector<std::vector<int>>` is **not** one block: each row is a separate heap allocation. For hot numeric code (image processing, DP tables, quant pricing grids) one flat `std::vector` with `r * C + c` indexing is the standard fix.

            ### std::array and std::span
            ```cpp
            std::array<int, 3> a{1, 2, 3};
            auto b = a;            // real copy
            b[0] = 99;             // a is unchanged
            a.at(3);               // throws std::out_of_range

            int sum(std::span<const int> xs) {   // accepts arrays, vectors, std::array
                int s = 0;
                for (int x : xs) s += x;
                return s;
            }
            ```

            `std::array` is a struct wrapping a built-in array: same speed, no decay, knows its size, can be copied, compared and returned. `std::span` carries a pointer and a length, so the callee can't lose the size, and `subspan` gives slices without copying. A span doesn't own anything: if the vector behind it grows or dies, the span dangles.

            Use it when: you need a fixed-size buffer (`std::array`), a function over "some contiguous ints" (`std::span`), or text (`std::string`). Raw arrays and `char*` belong at C API boundaries.
        """),
        interview=[
            card("What is array-to-pointer decay?",
                 "The implicit conversion of an array expression to a pointer to its first element, which happens in most expressions, including passing it to a function. The size information is lost, so the function must get the length some other way.",
                 twists=["Name two contexts where an array does NOT decay.",
                         "In `void f(int a[100])`, what is the type of `a`?"]),
            card("Why does `sizeof(arr) / sizeof(arr[0])` give the wrong count inside a function?",
                 "Because the parameter is a pointer, so `sizeof(arr)` is the pointer's size. It works only where the array itself is in scope. Use `std::size`, which fails to compile on pointers, or pass a span or the length.",
                 twists=["On a 64-bit system, what does it give for an `int` array parameter, and why?"], trap=True),
            card("Why is `strcpy` dangerous, and what would you use instead?",
                 "It copies until the source's terminator with no idea of the destination's size, so a long input overflows the buffer and corrupts memory. Use `std::string`, or `snprintf` with the buffer size; `strncpy` can leave the result unterminated.",
                 twists=["Is `strncpy(dst, src, sizeof dst)` a complete fix?"]),
            card("How is `int g[3][4]` laid out, and how does that compare with `vector<vector<int>>`?",
                 "Contiguously in row-major order: `g[r][c]` is at offset `r * 4 + c`. A vector of vectors stores each row in its own heap block, so rows aren't adjacent; a flat vector with manual indexing restores contiguity and cache-friendliness.",
                 twists=["Why can iterating a big matrix by columns be several times slower than by rows?"]),
            card("What do `std::array` and `std::span` fix?",
                 "`std::array` keeps the size in the type, doesn't decay, and can be copied and returned. `std::span` passes a pointer and length together as a non-owning view, so functions accept any contiguous sequence without losing the size.",
                 twists=["What happens to a `std::span` over a vector after the vector reallocates?"]),
        ],
        checks=[
            predict("""
                int marks[10] = {};
                std::cout << sizeof(marks) / sizeof(marks[0]) << " " << std::size(marks) << "\\n";
                """, ["10 10", "2 10", "10 2", "1 10"], 0,
                    "In its own scope the array hasn't decayed: sizeof gives the whole array, so both give 10."),
            review("An AI wrote this to average marks. What's wrong?", """
                double average(int marks[]) {
                    int n = sizeof(marks) / sizeof(marks[0]);
                    int total = 0;
                    for (int i = 0; i < n; ++i) total += marks[i];
                    return double(total) / n;
                }
                """, ["Line 2: marks is a pointer here, so n is pointer size / int size, not the length",
                      "Line 5: double(total) truncates", "Line 4: total should be a double", "Nothing is wrong"], 0,
                     "The array decayed when passed. Take `std::span<const int>` or pass the length."),
            review("An AI wrote this to store a passenger name. What's wrong?", """
                void saveName(const char* input) {
                    char name[16];
                    std::strcpy(name, input);
                    store(name);
                }
                """, ["Line 3: an input of 16 or more characters overflows name", "Line 2: arrays need new",
                      "Line 1: input should be char*", "Nothing is wrong"], 0,
                     "strcpy doesn't know the buffer size. Use std::string, or snprintf(name, sizeof name, \"%s\", input)."),
            predict("""
                std::cout << sizeof("UPI") << " " << std::strlen("UPI") << "\\n";
                """, ["4 3", "3 3", "3 4", "8 3"], 0,
                    "The literal is a const char[4]: three letters plus the terminating '\\0'. strlen stops before the terminator."),
            predict("""
                const int R = 3, C = 4;
                std::vector<int> flat(R * C);
                for (int r = 0; r < R; ++r)
                    for (int c = 0; c < C; ++c)
                        flat[r * C + c] = r * 10 + c;
                std::cout << flat[6] << " " << flat[11] << "\\n";
                """, ["12 23", "20 23", "6 11", "21 32"], 0,
                    "Row-major: index 6 is row 1, column 2 (12); index 11 is row 2, column 3 (23)."),
            predict("""
                std::array<int, 3> a{1, 2, 3};
                auto b = a;
                b[0] = 99;
                std::cout << a[0] << " " << b[0] << " " << b.size() << "\\n";
                """, ["1 99 3", "99 99 3", "1 99 1", "Error: CompileError"], 0,
                    "std::array copies its elements on assignment, unlike a decayed built-in array."),
            predict("""
                #include <iostream>
                #include <span>
                #include <vector>
                int sum(std::span<const int> xs) {
                    int s = 0;
                    for (int x : xs) s += x;
                    return s;
                }
                int main() {
                    int raw[] = {1, 2, 3};
                    std::vector<int> v{10, 20};
                    std::cout << sum(raw) << " " << sum(v) << " " << sum(std::span(raw).subspan(1)) << "\\n";
                }
                """, ["6 30 5", "6 30 6", "6 30 3", "Error: CompileError"], 0,
                    "A span accepts arrays and vectors. subspan(1) views {2, 3}, which sums to 5."),
            concept("For `int a[5]`, how do `a + 1` and `&a + 1` differ?",
                    ["a + 1 moves one int; &a + 1 moves past the whole 5-int array", "They are the same pointer",
                     "&a + 1 doesn't compile", "a + 1 moves one byte; &a + 1 moves one int"], 0,
                    "`a` decays to int*, while `&a` has type int (*)[5], so arithmetic on it steps by the size of the whole array."),
            predict("""
                std::array<int, 3> seats{11, 12, 13};
                std::cout << seats.at(3) << "\\n";
                """, ["Error: std::out_of_range", "13", "0", "Error: CompileError"], 0,
                    "at() checks the index and throws std::out_of_range; operator[] would be unchecked undefined behaviour."),
            fill("Fill in the blank so it prints the number of marks, `5`.", """
                int marks[] = {70, 82, 91, 66, 88};
                std::cout << ____(marks) << "\\n";
                """, ["std::size", "sizeof", "std::strlen", "std::addressof"], 0,
                 "std::size gives the element count (and won't compile on a pointer). sizeof gives bytes, not elements.", expect="5"),
            scenario("A security audit flags `char msg[32]; sprintf(msg, \"Dear %s, your PNR is %s\", name, pnr);` in a booking service. What is the right fix?",
                     ["Build the message in a std::string (or snprintf with sizeof msg)", "Make msg 64 bytes",
                      "Use strcpy instead of sprintf", "Mark msg as static"], 0,
                     "A bigger buffer just moves the limit. std::string grows as needed; snprintf at least never writes past the buffer."),
            order("Put the lines in order so it prints `100 3`.", [
                "int marks[] = {72, 88, 95};",
                "std::span<int> view(marks);",
                "view[0] = 100;",
                "std::cout << marks[0] << \" \" << view.size() << \"\\n\";",
            ], "The span views the array without copying, so writing through it changes marks.", expect="100 3"),
        ],
        hook=hook(
            "Handing an array to a function is like telling a friend 'the train starts at coach S1' without saying how many coaches it has. They know where it begins, not where it ends. std::span hands over the start and the count together.",
            "Arrays forget their size when passed; send the length along or use std::span.",
        ),
    ),
    topic(
        "cpp-mem-const", "const correctness", "interview", 3, 4, 20,
        covers=[
            "const variables, const pointers and pointers to const",
            "const member functions and the type of this",
            "Overloading on const (const and non-const versions of a getter)",
            "mutable members for caches and mutexes",
            "constexpr vs const (and C++20 consteval, constinit)",
            "const_cast and when writing through it is undefined behaviour",
            "Why const correctness matters in APIs and interviews",
        ],
        brief=md("""
            - `const int limit = 72;` can't be changed after initialisation. The value may come from run time.
            - `const int* p` can't write through `p`; `int* const p` can't be repointed. Read right to left.
            - A **const member function** (`int total() const;`) promises not to change the object: inside it, `this` is a `const T*`. Only const functions can be called on a const object or through a `const T&`.
            - You can overload on const: `T& operator[](size_t)` and `const T& operator[](size_t) const`, as `std::vector` does.
            - `mutable` members may change even in const functions: caches, counters, `std::mutex`.
            - `constexpr` means "usable at compile time": `constexpr int n = 12 * 12;` can size an array. `const` only means "read-only".
            - `const_cast` removes const. Writing through the result is **undefined** if the object was defined const.
            - **Trap:** `const int* p = &x;` doesn't make `x` const. Others can still change it, and `*p` sees the change.
        """),
        deep=md("""
            ### What const promises
            `const` is a promise checked by the compiler: this name will not be used to modify the object. It's about the access path, not the object itself:

            ```cpp
            int stock = 10;
            const int* view = &stock;   // read-only view
            stock = 4;                  // fine: stock itself isn't const
            std::cout << *view << "\\n"; // 4
            ```

            Rules for pointers, read from the name outwards: `const int* p` (pointer to const), `int* const p` (const pointer), `const int* const p` (both). The same applies to references, except a reference is already unreseatable, so only `const int&` is meaningful.

            ### const member functions
            Mark every member function that doesn't change the object's observable state as `const`:

            ```cpp
            class Order {
                std::vector<int> items_;
            public:
                int total() const {          // this is const Order*
                    int s = 0;
                    for (int x : items_) s += x;
                    return s;
                }
                void add(int price) { items_.push_back(price); }
            };

            void printInvoice(const Order& o) {
                std::cout << o.total();      // OK: total() is const
                // o.add(10);                // error: add() isn't const
            }
            ```

            Forget the `const` on `total()` and `printInvoice` won't compile, and neither will any caller that holds a `const Order&`. This is why const correctness is "viral": it has to be right from the bottom up, and retrofitting it into a big codebase is painful.

            Overloading on const lets a container give writable access to non-const callers and read-only access to const ones:

            ```cpp
            int& at(std::size_t i) { return data_[i]; }
            const int& at(std::size_t i) const { return data_[i]; }
            ```

            Top-level const on a by-value parameter (`void f(const int x)`) doesn't change the function's signature; it only stops the body changing its own copy.

            ### mutable
            Some members aren't part of the observable state: a cached result, a hit counter, a mutex that guards the data. Mark them `mutable` so const functions may change them:

            ```cpp
            class PriceBook {
                mutable std::mutex m_;
                mutable int lookups_ = 0;
            public:
                int price(int id) const {
                    std::lock_guard lock(m_);   // locking changes the mutex
                    ++lookups_;
                    return /* ... */ 0;
                }
            };
            ```

            Since C++11 the standard library assumes a const member function is safe to call from several threads at once. If it modifies a mutable member, protect that member (a mutex or an atomic).

            ### constexpr, consteval, constinit
            - `const`: read-only after initialisation, initialiser may be run-time (`const int n = readInt();`).
            - `constexpr` variable: must be initialised by a constant expression; it is also const. A `constexpr` function *can* run at compile time when its arguments are constants, and otherwise runs at run time.
            - `consteval` (C++20) function: must run at compile time.
            - `constinit` (C++20): a static or thread-local variable must be initialised at compile time, but stays modifiable. It prevents the "static initialisation order fiasco".

            ```cpp
            constexpr int square(int x) { return x * x; }
            constexpr int cells = square(12);   // computed by the compiler
            int grid[cells];                    // OK: a constant expression
            ```

            ### const_cast
            `const_cast` adds or removes const. Removing it is legitimate when the object was not originally const, for example passing a `const char*` to an old C function that never writes but forgot the `const` in its signature. Writing through it is undefined when the object was defined const:

            ```cpp
            const int MAX_SEATS = 72;
            int* p = const_cast<int*>(&MAX_SEATS);
            *p = 80;   // undefined: the compiler may have put 72 in read-only memory or inlined it
            ```

            ### Why interviewers care
            A `const` signature is documentation the compiler enforces: `void send(const Message& m)` tells every reader that `m` isn't modified, and lets callers pass temporaries. Taking `std::string&` for a read-only argument rejects string literals and temporaries outright. Quant and systems interviews often ask candidates to fix exactly this in a code review.

            Use it when: always. Make variables, parameters and member functions `const` by default and drop it only where mutation is the point.
        """),
        interview=[
            card("What does a `const` member function guarantee?",
                 "That calling it doesn't modify the object's non-mutable members: inside it `this` has type `const T*`. It's the only kind of member function you can call on a const object or through a const reference.",
                 twists=["Your `printInvoice(const Order&)` won't compile when it calls `o.total()`. What's the likely cause?",
                         "Can a const member function modify anything at all?"]),
            card("What is `mutable` for?",
                 "Members that aren't part of the object's logical state, such as caches, statistics or a mutex, so const member functions may change them. Since const functions are expected to be thread-safe to call concurrently, mutable state needs synchronisation.",
                 twists=["Why is a `std::mutex` member usually declared mutable?"]),
            card("What's the difference between `const` and `constexpr`?",
                 "`const` means read-only after initialisation; the value may be known only at run time. `constexpr` on a variable means its value is a compile-time constant, usable for array sizes and template arguments. `constexpr` functions may run at compile time, `consteval` ones must.",
                 twists=["Is `const int n = std::rand();` legal? And with `constexpr`?"]),
            card("When is `const_cast` undefined behaviour?",
                 "When you use it to modify an object that was originally defined const. Removing const from a pointer to a non-const object is fine, for example to call a legacy API that doesn't write but lacks const.",
                 twists=["The program prints 72 after you wrote 80 through a const_cast pointer. How can that happen?"], trap=True),
            card("Why should `int countVowels(std::string& s)` take `const std::string&` instead?",
                 "It doesn't modify `s`, and a non-const reference refuses string literals and temporaries, so `countVowels(\"Bengaluru\")` won't compile. `const std::string&` (or `std::string_view`) accepts both and documents the intent.",
                 twists=["Would `std::string_view` be even better here? When would it be wrong?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Wallet {
                    int bal = 500;
                    int balance() { return bal; }
                };
                int main() {
                    const Wallet w;
                    std::cout << w.balance() << "\\n";
                }
                """, ["Error: CompileError", "500", "0", "Error: RuntimeError"], 0,
                    "balance() isn't marked const, so it can't be called on a const object. Add `const` after the parameter list."),
            predict("""
                #include <iostream>
                struct Cache {
                    mutable int hits = 0;
                    int get() const { ++hits; return 42; }
                };
                int main() {
                    const Cache c;
                    c.get();
                    c.get();
                    std::cout << c.get() << " " << c.hits << "\\n";
                }
                """, ["42 3", "42 0", "42 2", "Error: CompileError"], 0,
                    "mutable lets a const function change hits. Since C++17 the operands of << are evaluated left to right, so the third get() runs before hits is read."),
            predict("""
                #include <iostream>
                constexpr int square(int x) { return x * x; }
                int main() {
                    constexpr int cells = square(12);
                    int grid[cells] = {};
                    std::cout << std::size(grid) << "\\n";
                }
                """, ["144", "12", "Error: CompileError", "0"], 0,
                    "square(12) is evaluated at compile time, so cells is a constant expression that can size an array."),
            fill("Fill in the keyword so this compiles and prints `7`.", """
                #include <iostream>
                int readCount() { return 7; }
                int main() {
                    ____ int n = readCount();
                    std::cout << n << "\\n";
                }
                """, ["const", "constexpr", "constinit", "consteval"], 0,
                 "readCount() isn't constexpr, so only plain const accepts a run-time initialiser. constinit needs static storage; consteval is for functions.", expect="7"),
            predict("""
                int stock = 10;
                const int* view = &stock;
                stock = 4;
                std::cout << *view << "\\n";
                """, ["4", "10", "Error: CompileError", "0"], 0,
                    "A pointer to const restricts writes through that pointer only. stock itself can change, and *view sees it."),
            concept("Inside `int Order::total() const`, what is the type of `this`?",
                    ["const Order*", "Order*", "Order* const", "const Order&"], 0,
                    "A const member function sees the object through a pointer to const, so it can't modify non-mutable members."),
            review("An AI wrote this to raise a limit at run time. What's wrong?", """
                const int MAX_SEATS = 72;
                void expand() {
                    int* p = const_cast<int*>(&MAX_SEATS);
                    *p = 80;
                }
                """, ["Line 4: writing to an object defined const is undefined behaviour", "Line 3: const_cast can't take a pointer",
                      "Line 1: const globals can't be read in functions", "Nothing is wrong; const_cast exists for this"], 0,
                     "MAX_SEATS may live in read-only memory or be inlined as 72 everywhere. If it must change, don't make it const."),
            review("An AI wrote this utility. A teammate says it won't work with `countVowels(\"Bengaluru\")`. Why?", """
                int countVowels(std::string& s) {
                    int n = 0;
                    for (char c : s)
                        if (std::string("aeiou").find(c) != std::string::npos) ++n;
                    return n;
                }
                """, ["Line 1: a non-const reference can't bind to the temporary string; take const std::string& or string_view",
                      "Line 4: find returns -1, not npos", "Line 3: you can't loop over a std::string", "Nothing is wrong"], 0,
                     "The literal becomes a temporary std::string, which only a const reference (or by-value parameter) can accept."),
            scenario("Code review: `class Order` has `int total()`, and the new `void printInvoice(const Order& o)` fails to compile on `o.total()`. What do you change?",
                     ["Mark total() as const, since it doesn't modify the order", "Take Order& in printInvoice",
                      "const_cast o inside printInvoice", "Copy o into a non-const Order first"], 0,
                     "The right fix is at the source: total() is a read-only query. The other options weaken the API or copy for nothing."),
            concept("Which statement about `constexpr` and `const` is true?",
                    ["`const int n = std::rand();` is legal, but the constexpr version isn't",
                     "constexpr variables can be modified later", "const variables are always computed at compile time",
                     "constexpr functions can never run at run time"], 0,
                    "const only forbids later changes; constexpr requires a compile-time value. constexpr functions run at run time when given run-time arguments."),
            concept("Are `void log(int x)` and `void log(const int x)` different overloads?",
                    ["No; top-level const on a by-value parameter isn't part of the signature", "Yes; one takes a const int",
                     "Only if both are defined in the same file", "It doesn't compile"], 0,
                    "Declaring both is a redeclaration of the same function. The const only affects the body's own copy."),
            order("Put the lines in order so it prints `9`.", [
                "int a = 5, b = 9;",
                "const int* p = &a;",
                "p = &b;",
                "std::cout << *p << \"\\n\";",
            ], "A pointer to const can be repointed; then it reads b.", expect="9"),
        ],
        hook=hook(
            "const is a glass display case in a jewellery shop. Customers can look at the necklace, but only staff with the key (non-const access) can take it out. A mutable member is the price tag the shop may update without opening the case.",
            "Make it const unless it must change; const functions are the read-only face of a class.",
        ),
    ),
    topic(
        "cpp-mem-casts", "The four casts and type punning", "interview", 2, 5, 22,
        covers=[
            "static_cast for well-defined conversions (numbers, enums, void*, up and known downcasts)",
            "dynamic_cast for checked downcasts; nullptr vs std::bad_cast; needs a polymorphic type",
            "const_cast only to drop const that was added on top",
            "reinterpret_cast and why it is dangerous (strict aliasing, alignment)",
            "C-style casts try const, static and reinterpret casts in turn",
            "std::bit_cast (C++20) and memcpy for type punning",
        ],
        brief=md("""
            - **`static_cast<T>(x)`**: conversions the compiler can check: `int` to `double`, enum to `int`, `void*` back to `T*`, base to derived when you *know* the type.
            - **`dynamic_cast<Derived*>(base)`**: checks at run time. Returns `nullptr` on failure for pointers, throws `std::bad_cast` for references. The base must have a virtual function.
            - **`const_cast`**: adds or removes `const`; nothing else. Writing to a truly const object is still undefined.
            - **`reinterpret_cast`**: reinterprets bits as another pointer or integer type. Reading through the result usually breaks **strict aliasing** or alignment rules.
            - A **C-style cast** `(T)x` silently tries `const_cast`, then `static_cast`, then `reinterpret_cast`, so it can do something far more dangerous than you meant.
            - For type punning (a float's bits as an int), use **`std::bit_cast`** (C++20) or `std::memcpy`.
            - **Trap:** `static_cast` a `Payment*` to `Upi*` when it actually points to a `Card` compiles fine and is undefined behaviour.
        """),
        deep=md("""
            ### Why four casts
            C has one cast that does everything. C++ split it so each cast says what you mean and the compiler can stop you doing more. A named cast is also easy to grep for in code review.

            ### static_cast
            For conversions with a defined meaning:

            ```cpp
            int total = 7, count = 2;
            double avg = static_cast<double>(total) / count;   // 3.5
            int code = static_cast<int>('A');                  // 65
            enum class Coach { S1 = 1, B1 = 2 };
            int c = static_cast<int>(Coach::B1);               // 2
            void* raw = &total;
            int* back = static_cast<int*>(raw);                // void* back to its real type
            ```

            It can also downcast in a class hierarchy, but with **no** check. If you're wrong about the dynamic type, behaviour is undefined. Use it for downcasts only when the type is guaranteed by design (for example, in the CRTP pattern).

            ### dynamic_cast
            A checked downcast using run-time type information. The source type must be **polymorphic** (have at least one virtual function, usually the virtual destructor):

            ```cpp
            struct Payment { virtual ~Payment() = default; };
            struct Upi : Payment { std::string vpa; };
            struct Card : Payment { };

            void refund(Payment* p) {
                if (auto* u = dynamic_cast<Upi*>(p)) {
                    // p really is a Upi
                } else {
                    // nullptr: it's something else
                }
            }
            Card card;
            Payment& r = card;
            dynamic_cast<Upi&>(r);   // throws std::bad_cast: references can't be null
            ```

            It costs a walk over type information, much slower than a plain pointer cast, so it doesn't belong in hot loops. A design that needs many `dynamic_cast`s often wants a virtual function instead. Some codebases (LLVM, many games) compile with `-fno-rtti` and use their own type tags.

            ### const_cast
            Adds or removes `const` (and `volatile`), never changes the type. Legitimate use: calling a C API that doesn't modify its argument but was declared without `const`. Writing through the result to an object that was defined `const` is undefined.

            ### reinterpret_cast
            Treats a pointer as a pointer to an unrelated type, or a pointer as an integer:

            ```cpp
            float f = 3.5f;
            auto bits = *reinterpret_cast<std::uint32_t*>(&f);   // undefined: strict aliasing
            ```

            The **strict aliasing** rule says you may access an object only through its own type (or a few exceptions: `char`, `unsigned char`, `std::byte`, the signed/unsigned variant). The optimiser relies on it, so code like the above can give stale or wrong values at `-O2`. Casting a byte buffer to `Packet*` can also violate **alignment**, which crashes on some ARM CPUs, and the `Packet` object's lifetime never started. Valid uses are narrow: converting a pointer to `std::uintptr_t` for hashing or logging, and talking to hardware or OS APIs.

            ### C-style casts
            `(T)expr` tries, in order: `const_cast`, `static_cast`, `static_cast` followed by `const_cast`, `reinterpret_cast`, and `reinterpret_cast` followed by `const_cast`. The first that compiles wins. So `(Upi*)p` might silently become a `reinterpret_cast` if `Upi` isn't related to `p`'s type (for example, when a header was only forward-declared), and `(char*)name` silently drops const. Functional casts `int(x)` behave the same. Modern style uses named casts.

            ### Type punning done right
            ```cpp
            float f = 1.0f;
            auto bits = std::bit_cast<std::uint32_t>(f);   // C++20: same size, trivially copyable
            std::cout << std::hex << bits << "\\n";          // 3f800000 on IEEE-754 floats

            std::uint32_t b2;
            std::memcpy(&b2, &f, sizeof b2);               // pre-C++20 equivalent
            ```

            Both are well-defined, and compilers turn them into a single register move. For network or file bytes, `memcpy` from the buffer into a properly declared struct (then fix byte order) instead of casting the buffer pointer.

            Use it when: `static_cast` for normal conversions, `dynamic_cast` when the type is truly unknown, `const_cast` at legacy boundaries, `bit_cast` for bits, and `reinterpret_cast` only when you can explain exactly which rule makes it legal.
        """),
        interview=[
            card("Name the four C++ casts and what each is for.",
                 "`static_cast` for compile-time-checked conversions; `dynamic_cast` for run-time-checked downcasts in polymorphic hierarchies; `const_cast` to add or remove const; `reinterpret_cast` to reinterpret a pointer or integer as an unrelated type. `std::bit_cast` (C++20) is the safe tool for reading an object's bits as another type.",
                 twists=["Which of them can fail at run time, and how does each report failure?"]),
            card("What does `dynamic_cast` return when the cast fails?",
                 "`nullptr` for a pointer target and a thrown `std::bad_cast` for a reference target, since a reference can't be null. It only compiles for downcasts from a polymorphic type.",
                 twists=["Why does `dynamic_cast` on a class with no virtual functions fail to compile?",
                         "Your team builds with `-fno-rtti`. What happens to dynamic_cast?"]),
            card("Why are C-style casts discouraged?",
                 "A C-style cast tries const_cast, static_cast and reinterpret_cast combinations until one compiles, so it can silently strip const or reinterpret unrelated pointers. Named casts state the intent and fail to compile when the intent is wrong.",
                 twists=["`(Derived*)basePtr` compiles but behaves strangely after a header change. What might have happened?"], trap=True),
            card("How do you read a float's bit pattern as a 32-bit integer correctly?",
                 "`std::bit_cast<std::uint32_t>(f)` in C++20, or `std::memcpy` into a `uint32_t` before that. Dereferencing a `reinterpret_cast<uint32_t*>(&f)` breaks strict aliasing and is undefined.",
                 twists=["Isn't memcpy slow? What does the compiler actually emit?", "Is using a union for this legal in C++?"]),
            card("When is `static_cast` downcasting acceptable?",
                 "When the program's design guarantees the dynamic type, for example in CRTP or after checking a type tag. It has no run-time check, so a wrong guess is undefined behaviour rather than a nullptr.",
                 twists=["What's the cost difference between static_cast and dynamic_cast for a downcast?"]),
        ],
        checks=[
            predict("""
                int a = 7, b = 2;
                std::cout << static_cast<double>(a) / b << " " << static_cast<double>(a / b) << "\\n";
                """, ["3.5 3", "3.5 3.5", "3 3", "3 3.5"], 0,
                    "Converting a before dividing gives real division; converting the result of int division keeps the truncated 3."),
            predict("""
                #include <iostream>
                struct Payment { virtual ~Payment() = default; };
                struct Upi : Payment { };
                struct Card : Payment { };
                int main() {
                    Payment* p = new Card;
                    std::cout << (dynamic_cast<Upi*>(p) == nullptr) << " " << (dynamic_cast<Card*>(p) != nullptr) << "\\n";
                    delete p;
                }
                """, ["1 1", "0 1", "1 0", "Error: std::bad_cast"], 0,
                    "p points to a Card, so the cast to Upi* gives nullptr and the cast to Card* succeeds."),
            predict("""
                #include <iostream>
                struct Payment { virtual ~Payment() = default; };
                struct Upi : Payment { };
                struct Card : Payment { };
                int main() {
                    Card card;
                    Payment& r = card;
                    Upi& u = dynamic_cast<Upi&>(r);
                    std::cout << "converted\\n";
                }
                """, ["Error: std::bad_cast", "converted", "Error: CompileError", "Error: RuntimeError"], 0,
                    "A failed dynamic_cast to a reference can't return null, so it throws std::bad_cast, uncaught here."),
            predict("""
                #include <iostream>
                struct Base { int id = 1; };
                struct Derived : Base { int extra = 2; };
                int main() {
                    Base* b = new Derived;
                    Derived* d = dynamic_cast<Derived*>(b);
                    std::cout << (d != nullptr) << "\\n";
                    delete b;
                }
                """, ["Error: CompileError", "1", "0", "Error: std::bad_cast"], 0,
                    "dynamic_cast downcasts need a polymorphic source type. Base has no virtual function, so it doesn't compile."),
            predict("""
                float f = 1.0f;
                std::cout << std::hex << std::bit_cast<std::uint32_t>(f) << "\\n";
                """, ["3f800000", "1", "0", "Error: CompileError"], 0,
                    "IEEE-754 single precision stores 1.0 as sign 0, exponent 127, mantissa 0: 0x3f800000."),
            predict("""
                std::cout << static_cast<int>('A') << " " << static_cast<char>(98) << "\\n";
                """, ["65 b", "A 98", "65 98", "a b"], 0,
                    "static_cast converts between char and int using the character codes ('A' is 65, 98 is 'b')."),
            fill("Fill in the cast so the average prints `3.5`.", """
                int total = 7, count = 2;
                std::cout << ____<double>(total) / count << "\\n";
                """, ["static_cast", "reinterpret_cast", "const_cast", "dynamic_cast"], 0,
                 "Number conversions are static_cast's job; the other three don't accept int to double at all.", expect="3.5"),
            concept("Which casts can a C-style cast `(T)x` end up performing?",
                    ["const_cast, static_cast, reinterpret_cast, or combinations with const_cast",
                     "Only static_cast", "dynamic_cast first, then static_cast", "Only reinterpret_cast"], 0,
                    "It tries them in a fixed order and uses the first that compiles. It never performs a dynamic_cast."),
            review("An AI wrote this to print a float's raw bits. What's wrong?", """
                float price = 3.5f;
                std::uint32_t bits = *reinterpret_cast<std::uint32_t*>(&price);
                std::cout << bits << "\\n";
                """, ["Line 2: reading a float through a uint32_t* breaks strict aliasing; use std::bit_cast",
                      "Line 2: should use static_cast", "Line 1: 3.5f isn't a valid float", "Nothing is wrong"], 0,
                     "It is undefined and can miscompile at -O2. std::bit_cast<std::uint32_t>(price) is defined and just as fast."),
            review("An AI wrote this refund handler. What's wrong?", """
                void refund(Payment* p) {
                    auto* u = static_cast<Upi*>(p);
                    sendToVpa(u->vpa, p->amount);
                }
                """, ["Line 2: if p is really a Card, the unchecked downcast is undefined; use dynamic_cast and check for nullptr",
                      "Line 2: static_cast can't convert pointers", "Line 3: p->amount needs a cast too", "Nothing is wrong"], 0,
                     "static_cast trusts you. dynamic_cast (or a virtual refund() on Payment) handles every payment type safely."),
            scenario("A market-data handler reads `Quote* q = reinterpret_cast<Quote*>(buf + offset);` from a received byte buffer. It works on x86 but crashes on an ARM server and gives odd values at -O3. What's the robust fix?",
                     ["memcpy the bytes into a local Quote (then fix byte order)", "Add `volatile` to q",
                      "Use a C-style cast instead", "Compile with -O0"], 0,
                     "The buffer may be misaligned for Quote and no Quote object exists there. memcpy is defined, and compilers turn it into plain loads."),
            order("Put the lines in order so it prints `99 99`.", [
                "double price = 99.99;",
                "int rupees = static_cast<int>(price);",
                "int paise = static_cast<int>((price - rupees) * 100 + 0.5);",
                "std::cout << rupees << \" \" << paise << \"\\n\";",
            ], "Truncate to whole rupees, then round the fractional part to paise before printing.", expect="99 99"),
        ],
        hook=hook(
            "The four casts are four keys on a warden's ring. static_cast opens the normal doors, dynamic_cast checks your ID first, const_cast opens the glass case, and reinterpret_cast is the master key that opens walls too. A C-style cast is grabbing the whole ring and trying keys until a door opens.",
            "Use the weakest cast that does the job; for bits use std::bit_cast.",
        ),
    ),
]


MEDIA = {
    "cpp-mem-stack-heap": [
        diagram(
            "Where things live in a running program",
            "A typical Linux x86-64 layout, high addresses at the top. The stack grows down, the heap grows up; ASLR shifts every base each run.",
            [
                box("stack", "stack", 1, 0, "frames; grows down", "accent"),
                box("heap", "heap", 1, 1, "new / malloc; grows up", "object"),
                box("bss", "bss", 1, 2, "zeroed globals, statics", "plain"),
                box("data", "data", 1, 3, "initialised globals", "plain"),
                box("text", "text + rodata", 1, 4, "code, string literals", "muted"),
                box("loc", "int count;", 3, 0, "local in a function", "name"),
                box("dyn", "new int(42)", 3, 1, "lives until delete", "name"),
                box("zero", "static int hits[N];", 3, 2, "no initialiser", "name"),
                box("init", "int limit = 10;", 3, 3, "global", "name"),
                box("lit", "\"UPI\"", 3, 4, "const char[4]", "name"),
            ],
            [
                arrow("loc", "stack"), arrow("dyn", "heap"), arrow("zero", "bss"),
                arrow("init", "data"), arrow("lit", "text"),
            ],
        ),
    ],
    "cpp-mem-pointers": [
        diagram(
            "A pointer to a pointer",
            "Each box is an object in memory. pp holds p's address, p holds y's address. Writing *pp changes p; writing **pp changes y.",
            [
                box("pp", "pp", 0, 0, "int** = &p", "name"),
                box("p", "p", 2, 0, "int* = &y", "name"),
                box("y", "y", 4, 0, "int = 7", "object"),
                box("x", "x", 4, 1, "int = 1 (old target)", "muted"),
            ],
            [arrow("pp", "p", "*pp"), arrow("p", "y", "*p"), arrow("p", "x", "before *pp = &y", True)],
        ),
    ],
    "cpp-mem-arrays-decay": [
        diagram(
            "int g[2][2] is one row-major block",
            "The grid you picture (top) is stored as one contiguous run (bottom): row 0, then row 1. g[r][c] sits at offset r * 2 + c.",
            [
                box("a00", "g[0][0]", 0, 0, "row 0", "name"),
                box("a01", "g[0][1]", 1, 0, "row 0", "name"),
                box("a10", "g[1][0]", 0, 1, "row 1", "name"),
                box("a11", "g[1][1]", 1, 1, "row 1", "name"),
                box("m0", "offset 0", 0, 3, "g[0][0]", "object"),
                box("m1", "offset 1", 1, 3, "g[0][1]", "object"),
                box("m2", "offset 2", 2, 3, "g[1][0]", "object"),
                box("m3", "offset 3", 3, 3, "g[1][1]", "object"),
            ],
            [
                arrow("a00", "m0", None, True), arrow("a01", "m1", None, True),
                arrow("a10", "m2", None, True), arrow("a11", "m3", None, True),
            ],
        ),
    ],
    "cpp-mem-const": [
        diagram(
            "Read const declarations right to left",
            "Where const sits decides what is locked: the int being pointed at, the pointer itself, or both.",
            [
                box("d1", "const int* p", 0, 0, "pointer to const int", "name"),
                box("r1", "p = &b  OK", 2, 0, "*p = 5  error", "object"),
                box("d2", "int* const p", 0, 1, "const pointer to int", "name"),
                box("r2", "*p = 5  OK", 2, 1, "p = &b  error", "object"),
                box("d3", "const int* const p", 0, 2, "both locked", "name"),
                box("r3", "read only", 2, 2, "no repoint, no write", "accent"),
            ],
            [arrow("d1", "r1"), arrow("d2", "r2"), arrow("d3", "r3")],
        ),
    ],
    "cpp-mem-casts": [
        diagram(
            "Which cast do I need?",
            "Start from what you are trying to do. If none fits, the conversion probably needs a redesign, not a stronger cast.",
            [
                box("n1", "number or enum", 0, 0, "int to double, enum", "plain"),
                box("c1", "static_cast", 2, 0, "checked at compile time", "name"),
                box("n2", "downcast, type unknown", 0, 1, "Payment* to Upi*", "plain"),
                box("c2", "dynamic_cast", 2, 1, "nullptr or bad_cast", "name"),
                box("n3", "drop added const", 0, 2, "legacy C API", "plain"),
                box("c3", "const_cast", 2, 2, "never write true consts", "name"),
                box("n4", "bits as another type", 0, 3, "float to uint32_t", "plain"),
                box("c4", "std::bit_cast", 2, 3, "C++20, or memcpy", "accent"),
                box("n5", "raw address games", 0, 4, "pointer to integer", "plain"),
                box("c5", "reinterpret_cast", 2, 4, "last resort", "muted"),
            ],
            [arrow("n1", "c1"), arrow("n2", "c2"), arrow("n3", "c3"), arrow("n4", "c4"), arrow("n5", "c5")],
        ),
    ],
}
