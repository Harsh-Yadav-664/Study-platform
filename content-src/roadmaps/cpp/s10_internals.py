from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 10,
    "id": "cpp-int",
    "title": "Undefined behaviour and how C++ really works",
    "goal": "Recognise undefined behaviour, understand the object model, linkage and the ABI.",
}

TOPICS = [
    topic(
        "cpp-int-ub", "Undefined behaviour catalogue", "interview", 3, 5, 32,
        covers=[
            "UB vs unspecified vs implementation-defined behaviour",
            "Signed overflow, null and dangling dereference",
            "Out-of-bounds access, uninitialised reads",
            "Strict aliasing and the safe ways to reinterpret bytes (memcpy, std::bit_cast)",
            "Unsequenced modifications and what C++17 fixed",
            "How optimisers exploit UB: deleted checks, infinite loops, time travel",
            "UBSan, ASan, constexpr tests, and why 'it works on my machine' means nothing",
        ],
        brief=md("""
            - **Undefined behaviour (UB)**: the standard puts no requirement on the program at all. Not "it crashes", not "random value": anything, including working perfectly until the next compiler upgrade.
            - The usual suspects: **signed overflow** (`INT_MAX + 1`), dereferencing **null** or a **dangling** pointer, **out-of-bounds** indexing, reading an **uninitialised** local, data races.
            - **Strict aliasing**: reading an object through a pointer to an unrelated type (`*(int*)&f`) is UB. Use `std::memcpy` or C++20 `std::bit_cast`.
            - **Unsequenced writes**: `i++ + i++` is UB. C++17 fixed the order for `<<`, `=` and `[]`, not for `+`.
            - Optimisers assume UB never happens, so they delete checks and rewrite loops around that assumption.
            - Find it with `-fsanitize=undefined,address` and `constexpr` tests. Passing tests prove nothing.
            - **Trap:** `if (a + b < a)` as an overflow check is itself UB, and the compiler may delete it. Check before adding: `b > 0 && a > INT_MAX - b`.
        """),
        deep=md("""
            ### Three kinds of "not fully specified"
            - **Implementation-defined**: the compiler must pick one behaviour and document it. `sizeof(long)` is 8 on Linux x86-64 and 4 on Windows.
            - **Unspecified**: one of several valid outcomes, not documented and allowed to differ each time. The order in which `f(a(), b())` evaluates `a()` and `b()` is unspecified.
            - **Undefined**: no rules at all. The compiler may assume it never happens and optimise on that basis. A program with UB on some input has no guaranteed behaviour on that input, even for the lines *before* the UB runs.

            ### The catalogue
            | UB | Example | Safe version |
            |---|---|---|
            | Signed overflow | `int x = INT_MAX; ++x;` | check first, use a wider type, or unsigned |
            | Null dereference | `int* p = nullptr; *p;` | check, or use a reference |
            | Dangling pointer or reference | `*p` after `delete p`; reference to a dead local | RAII, smart pointers, return by value |
            | Out of bounds | `v[v.size()]`, `arr[-1]` | `.at()`, range-for, `std::span` |
            | Uninitialised read | `int sum; sum += x;` | `int sum = 0;` |
            | Strict aliasing | `*(std::uint32_t*)&f` | `std::bit_cast`, `std::memcpy` |
            | Unsequenced writes | `i = i++ + ++i;` | one change per statement |
            | Data race | two threads `++count` on a plain `int` | `std::atomic`, a mutex |

            Less famous ones interviewers like: shifting by a negative amount or by at least the type's width (`1 << 32` for a 32-bit `int`), `INT_MIN / -1`, falling off the end of a non-`void` function, modifying a `const` object or a string literal, and a loop with no side effects that never ends.

            ### How optimisers use UB
            The compiler reasons "this can't happen in a valid program, so I may assume it doesn't".

            ```cpp
            int first(int* p) {
                int x = *p;          // p was dereferenced, so p is not null...
                if (p == nullptr)    // ...so this is always false
                    return -1;       // and the check is deleted
                return x;
            }

            bool grows(int a) { return a + 1 > a; }   // folded to `return true;`

            for (int i = 1; i > 0; i *= 2) { /* ... */ }   // i can't "become negative", so: infinite loop at -O2
            ```

            This is real history. In 2009 a Linux kernel driver read a field through a pointer and checked that pointer for null on the next line; GCC deleted the check, and the bug became an exploitable hole (CVE-2009-1897). The kernel now builds with `-fno-delete-null-pointer-checks` and `-fwrapv` (which makes signed overflow wrap). Because UB anywhere on a path makes the whole path meaningless, compilers can even move effects earlier ("time travel"): a `printf` before the UB may never appear.

            ### Strict aliasing
            The compiler assumes an `int*` and a `float*` never point at the same object, so it keeps values in registers across writes through the other type. Reading one type's bytes as another through a cast pointer breaks that. Only `char`, `unsigned char` and `std::byte` may inspect any object's bytes.

            ```cpp
            float f = 1.0f;
            // std::uint32_t bad = *reinterpret_cast<std::uint32_t*>(&f);   // UB
            auto bits = std::bit_cast<std::uint32_t>(f);                    // C++20, well-defined
            std::cout << std::hex << bits << "\\n";                          // 3f800000
            ```

            Before C++20, `std::memcpy(&bits, &f, sizeof f);` does the same and compiles to one move. Type punning through a `union` is legal in C, not in C++.

            ### Sequencing, before and after C++17
            Two unsequenced writes to one scalar, or a write and an unrelated read, is UB. C++17 gave an order to `<<` and `>>`, `=` (right side first), `a[b]`, `.` and `->`, and function arguments became *indeterminately* sequenced (some order, no interleaving).

            ```cpp
            int i = 5;
            std::cout << i << ' ' << i++ << ' ' << i;   // C++17: always "5 5 6"
            i = i++ + 1;                               // C++17: defined, i becomes 6 + 1 = 7
            int bad = i++ + i++;                       // still UB: + has no order
            ```

            ### Finding it
            - Build tests with `-fsanitize=address,undefined -g -O1`. UBSan prints messages like `signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'`.
            - ThreadSanitizer finds races; MemorySanitizer (clang) finds uninitialised reads; Valgrind works without recompiling.
            - **constexpr is a UB detector**: constant evaluation must reject UB, so `constexpr int x = INT_MAX + 1;` fails to compile.
            - Turn on `-Wall -Wextra`, run clang-tidy, fuzz parsers, and build with two compilers.

            "It works on my machine" only means this compiler, at this flag, on this input, did something you liked. A new optimisation level, an inlined caller or a compiler update can change it.

            Use it when: code behaves differently between Debug and Release, between compilers, or only for one customer's input.
        """),
        interview=[
            card("What is undefined behaviour, and how is it different from unspecified and implementation-defined behaviour?",
                 "Implementation-defined behaviour has one documented choice per compiler (`sizeof(long)`). Unspecified behaviour picks one of several valid outcomes without documenting it (argument evaluation order). Undefined behaviour has no requirements at all: the compiler may assume it never happens, so the whole execution that reaches it is meaningless.",
                 twists=["Is the order of evaluating `f(a(), b())` undefined, unspecified or implementation-defined?",
                         "Can UB affect code that ran *before* the faulty line? How?"], trap=True),
            card("Why might the compiler delete `if (a + b < a) overflow();`, and how do you write it correctly?",
                 "Signed overflow is UB, so the compiler may assume `a + b` never wraps; for positive `b` the condition is then always false and is removed. Check before the operation: `if (b > 0 ? a > INT_MAX - b : a < INT_MIN - b)`, or use a wider type, or GCC/Clang's `__builtin_add_overflow`.",
                 twists=["Does the same check work for `unsigned` values? Why?",
                         "What does `-fwrapv` change, and why does the Linux kernel use it?"]),
            card("What is strict aliasing? How do you read the bits of a `float` safely?",
                 "The rule that an object may only be accessed through its own type (or a compatible one), plus `char`, `unsigned char` and `std::byte`. So `*(uint32_t*)&f` is UB because the optimiser assumes the two pointers can't alias. Use `std::bit_cast<std::uint32_t>(f)` in C++20, or `std::memcpy` into a `uint32_t`.",
                 twists=["Is type punning through a union allowed in C++? In C?",
                         "Why can the compiler keep a value in a register across a write through a `float*` when it reads through an `int*`?"]),
            card("Is `i = i++ + 1;` undefined behaviour in C++20?",
                 "No. Since C++17 the right side of `=` is fully evaluated, side effects included, before the assignment, so `i` ends up as old `i` plus 1. But `i++ + i++` and `++i + i` are still UB, because `+` does not order its operands.",
                 twists=["`std::cout << i << i++;` in C++11 vs C++17: what changed?",
                         "Is `f(i++, i++)` UB in C++20?"], trap=True),
            card("A trading system works in testing and gives one wrong fill price in production after a compiler upgrade. How do you hunt for UB?",
                 "Reproduce with the production input, then rebuild with `-fsanitize=undefined,address` and run it; add ThreadSanitizer if threads share data. Compare builds with `-O0` and `-O2` and with another compiler, read warnings with `-Wall -Wextra`, and run clang-tidy. Fix the UB rather than lowering the optimisation level.",
                 twists=["Why is 'build it with -O0 in production' not a fix?"]),
        ],
        checks=[
            concept("Which of these is NOT undefined behaviour?",
                    ["Adding 1 to the largest `unsigned int`", "Adding 1 to `INT_MAX`",
                     "Reading a local `int` that was never assigned", "Dereferencing `v.end()`"], 0,
                    "Unsigned arithmetic wraps modulo 2^N by definition. Signed overflow, uninitialised reads and dereferencing an end iterator are UB."),
            predict("""
                constexpr int limit = INT_MAX;
                constexpr int next = limit + 1;
                std::cout << next << "\\n";
                """, ["Error: CompileError", "-2147483648", "2147483648", "0"], 0,
                    "Constant evaluation must reject UB, so signed overflow in a `constexpr` initialiser is a compile error. That makes `constexpr` tests a free UB detector."),
            review("An AI wrote this overflow check for adding UPI wallet balances (both values are non-negative). What's wrong?", """
                bool add_overflows(int a, int b) {
                    return a + b < a;
                }
                """, ["Line 2: the overflow itself is UB, so the compiler may fold the check to `false`",
                      "Line 2: it should be `<=`", "Line 1: the function must be `constexpr`", "Nothing is wrong"], 0,
                     "Detect before you add: `return a > INT_MAX - b;` for non-negative `b`. The wrapped result the code relies on doesn't exist in C++."),
            predict("""
                int a = INT_MAX, b = 10;
                if (b > 0 && a > INT_MAX - b) std::cout << "overflow\\n";
                else std::cout << a + b << "\\n";
                """, ["overflow", "-2147483639", "2147483657", "Error: RuntimeError"], 0,
                    "`INT_MAX - b` can't overflow for positive `b`, so the check is safe and runs before any addition."),
            predict("""
                int i = 5;
                std::cout << i << ' ' << i++ << ' ' << i << "\\n";
                """, ["5 5 6", "6 5 6", "5 6 6", "6 6 6"], 0,
                    "Since C++17 the operands of `<<` are evaluated left to right, so this is well-defined: 5, then 5 (post-increment), then 6."),
            concept("Which line is still undefined behaviour in C++20?",
                    ["`int r = i++ + i++;`", "`std::cout << i << i++;`", "`i = i++ + 1;`", "`a[i] = i++;`"], 0,
                    "C++17 ordered `<<`, `=` and `[]`. Built-in `+` still leaves its operands unsequenced, so two writes to `i` there are UB."),
            fill("Fill in the blank so the program prints the IEEE-754 bits of 1.0f, `3f800000`, without undefined behaviour.", """
                float f = 1.0f;
                auto bits = ____<std::uint32_t>(f);
                std::cout << std::hex << bits << "\\n";
                """, ["std::bit_cast", "static_cast", "reinterpret_cast", "const_cast"], 0,
                 "`std::bit_cast` copies the object representation into the new type. `static_cast` converts the value (prints 1); `reinterpret_cast` and `const_cast` don't compile for a float to an integer value.",
                 expect="3f800000"),
            concept("At -O2, what may the compiler do with this function?", ["Delete the null check, because `*p` already ran", "Move the null check above `*p`",
                     "Insert a bounds check", "Nothing; compilers never remove written checks"], 0,
                    "Dereferencing a null pointer is UB, so after `*p` the compiler may assume `p != nullptr` and drop the test. Check before you dereference.",
                    code="""
                    int read_qty(int* p) {
                        int q = *p;
                        if (p == nullptr) return 0;
                        return q;
                    }
                    """),
            review("An AI wrote this to total a cricket team's runs. What's wrong?", """
                int total(const std::vector<int>& runs) {
                    int sum;
                    for (int r : runs) sum += r;
                    return sum;
                }
                """, ["Line 2: `sum` is uninitialised, so the first `+=` reads an indeterminate value (UB)",
                      "Line 3: range-for copies the vector", "Line 1: should take the vector by value", "Nothing is wrong"], 0,
                     "Locals of built-in type start indeterminate. `int sum = 0;` fixes it; `-Wall` and MemorySanitizer can catch it."),
            scenario("Your exam-results service passes every test in Debug. In Release, one school's report shows a nonsense rank. What do you do first?",
                     ["Rebuild the tests with `-fsanitize=address,undefined` and run that school's data", "Ship the Debug build",
                      "Add `volatile` to every variable in the ranking code", "Assume a compiler bug and file a report"], 0,
                     "Debug/Release differences are the classic sign of UB. Sanitizers point at the exact line; compiler bugs are rare by comparison."),
            review("An AI wrote this to print every IRCTC berth number. What's wrong?", """
                void print_all(const std::vector<int>& berths) {
                    for (std::size_t i = 0; i <= berths.size(); ++i)
                        std::cout << berths[i] << "\\n";
                }
                """, ["Line 2: `<=` reads one element past the end, which is UB",
                      "Line 2: `std::size_t` can't index a vector", "Line 3: `\\n` doesn't flush", "Nothing is wrong"], 0,
                     "Valid indices are 0 to size-1. `[]` isn't checked, so the extra read is UB; use `<` or a range-for."),
            order("Put the lines in order so the program checks before adding and prints `overflow`.", [
                "#include <climits>",
                "#include <iostream>",
                "int main() {",
                "    int a = INT_MAX, b = 1;",
                "    if (b > 0 && a > INT_MAX - b) std::cout << \"overflow\\n\";",
                "    else std::cout << a + b << \"\\n\";",
                "}",
            ], "The check must come before any addition; the `else` branch only runs when the sum fits.", expect="overflow"),
        ],
        hook=hook(
            "UB is a promise you made to the compiler, like a lease that says you'll never light a fire indoors. The landlord, trusting you, skips the smoke detectors. Light one candle and nobody owes you anything: not a warning, not a crash, not even the same result twice.",
            "The compiler assumes UB never happens; checks that rely on it get deleted.",
        ),
    ),
    topic(
        "cpp-int-layout", "Object layout, alignment and padding", "interview", 2, 4, 28,
        covers=[
            "sizeof, alignof and padding rules",
            "Reordering members to save space",
            "Empty base optimisation and [[no_unique_address]] (C++20)",
            "Standard-layout and trivially copyable types (and why POD is deprecated)",
            "Endianness and std::endian (C++20)",
            "#pragma pack and its costs",
            "alignas for cache lines and SIMD",
        ],
        brief=md("""
            - `sizeof(T)`: bytes one object takes. `alignof(T)`: the address multiple it must start on. `sizeof` is always a multiple of `alignof`, so arrays stay aligned.
            - Members sit in declaration order. The compiler adds **padding** before a member to align it and at the end to round the size up.
            - On x86-64, `{char; int; char;}` is 12 bytes, `{int; char; char;}` is 8. Sort members from largest alignment to smallest.
            - An empty class has `sizeof` 1, but as a base it can take 0 bytes (**EBO**); as a member, use C++20 `[[no_unique_address]]`.
            - **Standard-layout**: C-compatible layout, `offsetof` works. **Trivially copyable**: `memcpy` copies it correctly.
            - **Endianness**: byte order in memory. x86 and almost all ARM are little-endian; network order is big-endian. Check `std::endian::native`.
            - `#pragma pack(1)` removes padding but costs speed and can make pointers to members misaligned.
            - **Trap:** `memcpy`-ing a struct onto the network bakes in your compiler's padding, sizes and endianness. Serialise field by field.
        """),
        deep=md("""
            ### The two rules
            Every type has an alignment, a power of two. On x86-64 Linux: `char` 1, `short` 2, `int` and `float` 4, `double`, `long` and pointers 8, `long double` 16. The compiler places each member at the next offset that is a multiple of its alignment, then rounds the total size up to a multiple of the struct's own alignment (the largest member alignment).

            ```cpp
            struct Order {            // x86-64 offsets
                char side;            // 0        then 7 bytes padding
                double price;         // 8
                std::int32_t qty;     // 16       then 4 bytes padding
            };
            std::cout << offsetof(Order, price) << ' ' << offsetof(Order, qty)
                      << ' ' << sizeof(Order) << "\\n";   // 8 16 24
            ```

            Eleven of those 24 bytes are padding. The tail padding exists because in `Order book[2]`, `book[1].price` must also land on a multiple of 8.

            ### Reordering
            The compiler may not reorder members with the same access specifier, so you must. Largest alignment first:

            ```cpp
            struct OrderPacked { double price; std::int32_t qty; char side; };   // 8 + 4 + 1 + 3 = 16
            ```

            For 10 million orders in memory that is 80 MB saved and more orders per cache line. Group hot fields together too: the ones read on every message should share the first 64-byte cache line. `-Wpadded` (GCC/Clang) warns about every padding byte; `pahole` prints the layout of a compiled binary.

            ### Empty classes, EBO and `[[no_unique_address]]`
            Two distinct objects must have distinct addresses, so an empty class has `sizeof` at least 1, and as a member it costs a whole aligned slot. As a **base class** it can occupy zero bytes: the **empty base optimisation**. That is how `std::unique_ptr<T>` with the default deleter, and `std::vector` with `std::allocator`, stay the size of their pointers. C++20 adds the attribute for members:

            ```cpp
            struct Empty {};
            struct Plain { Empty e; int x; };                         // 8 on x86-64
            struct Slim  { [[no_unique_address]] Empty e; int x; };   // 4 on GCC/Clang
            ```

            MSVC ignores the standard attribute for ABI reasons; it has `[[msvc::no_unique_address]]`.

            ### Type categories that matter
            | Trait | Means | You may |
            |---|---|---|
            | `std::is_standard_layout_v<T>` | one access level for data, no virtuals, no virtual bases, simple inheritance | use `offsetof`, share with C, cast to the first member |
            | `std::is_trivially_copyable_v<T>` | copy and move and destructor are trivial | copy with `memcpy`, `std::bit_cast`, send bytes within one process |
            | `std::is_trivial_v<T>` | trivially copyable plus a trivial default constructor | leave it uninitialised in a buffer |

            **POD** used to mean trivial plus standard-layout; C++20 deprecated `std::is_pod` because the two halves answer different questions. A `virtual` function breaks both, because the hidden vtable pointer changes layout and copying.

            ### Endianness
            A `std::uint32_t` holding `0x11223344` is stored as bytes `44 33 22 11` on a little-endian CPU and `11 22 33 44` on a big-endian one. Shifts and masks work on **values**, so `(x >> 24) & 0xFF` is `0x11` everywhere; only code that looks at memory bytes (casts, `memcpy`, `write`) sees endianness. C++20 gives `std::endian::native`; C++23 adds `std::byteswap`. Network protocols (TCP/IP headers) are big-endian, so code uses `htonl`/`ntohl` or explicit shifts.

            ### `#pragma pack` and `alignas`
            `#pragma pack(push, 1)` drops padding, useful for matching an exchange's binary wire format. The costs: misaligned loads are slower on x86 and can trap on some ARM and embedded CPUs; atomics on misaligned data are not atomic; and `int* p = &packed.len;` creates a misaligned pointer, which is UB to use (GCC warns with `-Waddress-of-packed-member`). Prefer reading a wire format with `std::memcpy` from a byte buffer into a normal struct.

            `alignas` goes the other way: `struct alignas(64) Counter { long hits; };` gives each counter its own cache line so two threads updating neighbours don't fight (false sharing), and `alignas(32)` lets AVX code use aligned loads.

            Use it when: you hold millions of small objects, share structs with C or hardware, define a wire format, or tune a hot loop.
        """),
        interview=[
            card("What is `sizeof(S)` for `struct S { char a; int b; char c; };` on x86-64, and how would you shrink it?",
                 "12: `a` at 0, three padding bytes, `b` at 4, `c` at 8, then three tail-padding bytes so the size is a multiple of `alignof(int)` = 4. Reorder to `{int b; char a; char c;}` and it becomes 8.",
                 twists=["Why is there padding at the *end* of the struct? What would break without it?",
                         "Can the compiler reorder the members for you? When?"], trap=True),
            card("What is the empty base optimisation, and what does `[[no_unique_address]]` add?",
                 "An empty class must have a non-zero size as a complete object, but as a base subobject it may take zero bytes. `std::unique_ptr` with a stateless deleter uses this to stay one pointer wide. C++20 `[[no_unique_address]]` lets an empty *member* overlap other members, so you get the saving without inheriting.",
                 twists=["Why is `sizeof` of an empty struct 1 and not 0?",
                         "Why is `std::unique_ptr<T, void(*)(T*)>` bigger than `std::unique_ptr<T>`?"]),
            card("What's the difference between standard-layout and trivially copyable?",
                 "Standard-layout is about *where* members are: C-compatible layout, so `offsetof` and C interop work. Trivially copyable is about *how* the object copies: no user-provided copy, move or destructor, so `memcpy` is a valid copy. A class can be one without the other, which is why C++20 deprecated the combined 'POD' trait.",
                 twists=["Give a type that is trivially copyable but not standard-layout.",
                         "Does adding a non-virtual member function change either property?"]),
            card("What is endianness, and how do you write code that doesn't care about it?",
                 "The order in which a multi-byte value's bytes are stored. Work with values through shifts and masks, and convert explicitly at the boundary: build each wire field byte by byte or use `htonl`/`ntohl`. Only code that reinterprets memory as bytes sees the difference; `std::endian::native` tells you which you are on.",
                 twists=["Does `(x >> 8) & 0xFF` give different results on big- and little-endian machines?"], trap=True),
            card("A colleague adds `#pragma pack(1)` to every struct to save memory. What do you say?",
                 "It saves padding but makes members misaligned: slower loads, possible traps on strict-alignment CPUs, non-atomic atomics, and UB if anyone takes a normal pointer to a packed member. Reordering fields usually recovers most of the space for free; keep packing for wire formats, and even there prefer `memcpy` out of a byte buffer.",
                 twists=["Why might `std::atomic<int>` inside a packed struct stop being atomic?"]),
        ],
        checks=[
            predict("""
                struct Ball { char type; int speed; char result; };
                std::cout << sizeof(Ball) << "\\n";
                """, ["12", "6", "8", "16"], 0,
                    "`type` at 0, 3 padding bytes, `speed` at 4, `result` at 8, then 3 tail bytes to reach a multiple of 4.",
                    prompt="On x86-64 Linux, what does this print?"),
            predict("""
                struct Ball { int speed; char type; char result; };
                std::cout << sizeof(Ball) << "\\n";
                """, ["8", "6", "12", "16"], 0,
                    "Putting the 4-byte member first lets the two chars share the next 4-byte slot: 4 + 1 + 1 + 2 tail padding.",
                    prompt="On x86-64 Linux, what does this print?"),
            predict("""
                struct Order { char side; double price; std::int32_t qty; };
                std::cout << offsetof(Order, price) << ' ' << offsetof(Order, qty)
                          << ' ' << sizeof(Order) << "\\n";
                """, ["8 16 24", "1 9 13", "8 16 20", "4 12 16"], 0,
                    "`price` needs an 8-byte boundary, so 7 bytes of padding follow `side`. After `qty` ends at 20, the size rounds up to 24, a multiple of 8.",
                    prompt="On x86-64 Linux, what does this print?"),
            concept("Which statement does the C++ standard guarantee for every complete type `T`?",
                    ["`sizeof(T)` is a multiple of `alignof(T)`", "`sizeof(T)` equals the sum of its members' sizes",
                     "`alignof(double)` is 8", "Members are reordered to minimise padding"], 0,
                    "Arrays have no gaps between elements, so every element is aligned only if the size is a multiple of the alignment. The rest varies by platform or is false."),
            predict("""
                struct Empty {};
                struct Plain { Empty e; int x; };
                struct Slim  { [[no_unique_address]] Empty e; int x; };
                std::cout << sizeof(Empty) << ' ' << sizeof(Plain) << ' ' << sizeof(Slim) << "\\n";
                """, ["1 8 4", "0 4 4", "1 5 4", "1 8 8"], 0,
                    "An empty class is 1 byte. As a plain member it costs a 4-byte-aligned slot; with `[[no_unique_address]]` GCC lets it overlap `x`.",
                    prompt="With GCC on x86-64, what does this print?"),
            fill("On x86-64, fill in the missing first member so `sizeof(Trade)` is 16.", """
                struct Trade {
                    ____
                    std::int32_t qty;
                    char side;
                };
                std::cout << sizeof(Trade) << "\\n";
                """, ["double price;", "char flag;", "std::int16_t lot;", "long double px;"], 0,
                 "`double` gives 8 + 4 + 1 = 13, rounded up to 16. A `char` or `int16_t` first gives 12; `long double` needs 16-byte alignment and gives 32.",
                 expect="16"),
            review("An AI wrote this to send a fill report to a trading partner's server written in Java. What's the real problem?", """
                struct Fill { char side; double price; std::int32_t qty; };

                std::vector<char> encode(const Fill& f) {
                    std::vector<char> out(sizeof(Fill));
                    std::memcpy(out.data(), &f, sizeof(Fill));
                    return out;
                }
                """, ["Line 5: the bytes include compiler padding and this CPU's endianness, so the format is not portable",
                      "Line 5: `memcpy` on a struct is undefined behaviour",
                      "Line 4: `std::vector<char>` can't hold binary data", "Nothing is wrong"], 0,
                     "`Fill` is trivially copyable, so the copy itself is fine, but the 24 bytes include 11 padding bytes and little-endian numbers. Write each field at a fixed offset in an agreed byte order."),
            review("An AI wrote this to parse a packed exchange header. What's wrong?", """
                #pragma pack(push, 1)
                struct Header { char type; std::uint32_t len; };
                #pragma pack(pop)

                std::uint32_t body_len(const Header& h) {
                    const std::uint32_t* p = &h.len;
                    return *p;
                }
                """, ["Line 6: `&h.len` is a misaligned `uint32_t*` (offset 1); dereferencing it is UB and can trap",
                      "Line 2: `#pragma pack` can't be used on structs", "Line 7: should return by reference", "Nothing is wrong"], 0,
                     "Packing put `len` at offset 1. Read it by value (`return h.len;`, which the compiler handles) or `memcpy` it out of the buffer."),
            scenario("Your order book keeps 20 million `Order` structs and uses 480 MB. Each is `{char side; double price; int32 qty; char tif;}`. What's the cheapest fix?",
                     ["Reorder to `{double price; int32 qty; char side; char tif;}` to cut it from 24 to 16 bytes",
                      "Add `#pragma pack(1)` everywhere", "Switch to `std::list<Order>`", "Store each order with `new`"], 0,
                     "Reordering removes padding with no cost to speed: 160 MB saved. Packing would save a little more but makes `price` misaligned on every read."),
            predict("""
                std::uint32_t x = 0x11223344;
                std::cout << std::hex << ((x >> 24) & 0xFF) << ' ' << (x & 0xFF) << "\\n";
                """, ["11 44", "44 11", "11 22", "33 44"], 0,
                    "Shifts and masks act on the value, not on memory, so this prints `11 44` on every machine, big- or little-endian."),
            order("Put the lines in order so each counter gets its own 64-byte cache line and the program prints `64 64`.", [
                "#include <iostream>",
                "struct alignas(64) Counter {",
                "    long hits = 0;",
                "};",
                "int main() {",
                "    std::cout << alignof(Counter) << ' ' << sizeof(Counter) << \"\\n\";",
                "}",
            ], "`alignas(64)` raises the alignment, and the size rounds up to a multiple of it, so two counters in an array never share a cache line.", expect="64 64"),
            concept("Which statement about byte order is true?",
                    ["Network protocols like TCP/IP use big-endian byte order", "x86-64 is big-endian",
                     "`std::endian::native` is always `std::endian::little`", "Endianness changes the result of `x + 1`"], 0,
                    "IP headers are big-endian ('network byte order'). x86 is little-endian; `std::endian::native` reports whatever the target uses; arithmetic on values never sees byte order."),
        ],
        hook=hook(
            "A struct is a train coach where a passenger with a big suitcase may only sit at a seat number divisible by the suitcase size. Seat the small passengers first and you waste seats waiting for the big ones' numbers. Seat the big ones first and nobody leaves a gap.",
            "Members go in declaration order, each at a multiple of its alignment: largest first.",
        ),
    ),
    topic(
        "cpp-int-linkage", "Linkage, ODR and the build model", "mastery", 2, 5, 34,
        covers=[
            "The build model: preprocess, compile each translation unit, link",
            "Internal vs external linkage (static, unnamed namespaces, namespace-scope const)",
            "The one definition rule and its violations",
            "inline functions and inline variables (C++17)",
            "Static initialisation order fiasco and its fixes (function-local static, constinit)",
            "Name mangling and extern \"C\"",
            "Static vs dynamic libraries, link order and ABI",
        ],
        brief=md("""
            - Each `.cpp` plus its `#include`s is one **translation unit (TU)**, compiled alone into an object file; the **linker** joins them.
            - **External linkage**: the name is visible to other TUs (normal functions and globals). **Internal linkage**: private to its TU (`static`, an unnamed `namespace {}`, and non-`inline` `const`/`constexpr` variables at namespace scope).
            - **ODR**: one definition of each non-inline function or variable in the whole program; inline functions, classes and templates may repeat across TUs but must be token-for-token identical.
            - `inline` today means "may be defined in many TUs". C++17 **inline variables** let a header define a global safely.
            - Globals in different TUs initialise in an unspecified order: the **static initialisation order fiasco**. Fix with a function-local static or C++20 `constinit`.
            - C++ **mangles** names to encode types; `extern "C"` turns that off for C interop (no overloading then).
            - **Trap:** an ODR violation across TUs often compiles, links and silently runs the wrong code.
        """),
        deep=md("""
            ### The build model
            1. The **preprocessor** pastes every `#include` in and expands macros. A 20-line `main.cpp` that includes `<iostream>` becomes tens of thousands of lines.
            2. The **compiler** translates that TU into an object file (`main.o`). It sees only this TU: a function declared but defined elsewhere becomes an unresolved symbol.
            3. The **linker** matches every unresolved symbol to exactly one definition across all object files and libraries. Zero matches: `undefined reference`. Two strong definitions: `multiple definition`.
            4. At start-up, the **dynamic loader** maps shared libraries (`.so`, `.dll`) and resolves their symbols.

            Headers carry **declarations** to every TU; exactly one TU carries each **definition**. Templates and inline functions are the exception: their full definition must be visible where they are used, so they live in headers.

            ### Linkage
            | Declared at namespace scope as | Linkage |
            |---|---|
            | `int hits;` or `void log();` | external |
            | `static int hits;` or `static void log();` | internal |
            | anything inside `namespace { ... }` | internal |
            | `const int limit = 10;` or `constexpr double pi = 3.14;` | internal (a C++ rule; in C it's external) |
            | `inline constexpr int limit = 10;` | external, one shared object |
            | `extern const int limit;` | external declaration |

            Prefer an unnamed namespace for helpers in a `.cpp`; it also works for classes, which `static` can't mark. Local variables have **no linkage**.

            ### The one definition rule
            Two kinds of violation:
            - Two non-inline definitions of `int parse(const char*)` in two `.cpp` files: the linker reports a duplicate. Common cause: a function body in a header without `inline`.
            - Two *different* definitions of an inline function or class with the same name in two TUs (say `struct Config` with one extra field in one file, or a header compiled with different `#define`s). The program is **ill-formed, no diagnostic required**. The linker keeps one copy of each inline function and throws the rest away, so code in one TU may run the other TU's version, or read the wrong field offsets. Unnamed namespaces for TU-private types and identical build flags prevent it; `-flto` with `-Wodr` can catch some cases.

            ### inline functions and inline variables
            The compiler inlines whatever it likes regardless of the keyword. What `inline` guarantees is ODR permission: the same definition may appear in every TU, and they all refer to one entity with one address. C++17 extended this to variables:

            ```cpp
            // prices.hpp
            inline int max_orders = 500;                 // one object program-wide
            struct Stats { static inline int count = 0; };   // no definition needed in a .cpp
            ```

            `static constexpr` data members are implicitly inline since C++17. Before it, `static const int N = 5;` in a class needed `const int S::N;` in one `.cpp` the moment someone took its address or bound a reference to it.

            ### The static initialisation order fiasco
            Within one TU, globals initialise in the order they are defined. Across TUs the order is unspecified. If `registry.cpp` has `Registry g_registry;` and `plugin.cpp` has `bool ok = g_registry.add("upi");`, the second may run first and use an unconstructed object. Fixes:

            ```cpp
            Registry& registry() {          // construct on first use
                static Registry r;          // thread-safe since C++11 ("magic statics")
                return r;
            }

            constinit int max_retries = 3;  // C++20: must be constant-initialised, so it is ready
                                            // before any dynamic initialisation runs
            ```

            `constexpr` globals and `constinit` ones are initialised at compile time and never take part in the race. The mirror problem exists at exit (destruction order), which is why some code leaks a `static Registry* r = new Registry;` on purpose.

            ### Name mangling and `extern "C"`
            To support overloading and namespaces, C++ encodes the signature into the symbol: on GCC/Clang `int lf::area(int, int)` becomes `_ZN2lf4areaEii` (`c++filt` turns it back). C has no mangling. So a C library's `checksum` is invisible to C++ code that declared `uint32_t checksum(const char*);` without `extern "C"`: the linker looks for `_Z8checksumPKc` and fails. C headers wrap declarations:

            ```cpp
            #ifdef __cplusplus
            extern "C" {
            #endif
            uint32_t checksum(const char* data);
            #ifdef __cplusplus
            }
            #endif
            ```

            An `extern "C"` function can't be overloaded, and an exception must never escape through C code.

            ### Static vs dynamic libraries
            | | Static (`.a`, `.lib`) | Dynamic (`.so`, `.dll`, `.dylib`) |
            |---|---|---|
            | When linked | build time, copied into the binary | load time or `dlopen` |
            | Update | rebuild the app | replace the file (if ABI unchanged) |
            | Size | bigger binary, no runtime dependency | smaller, shared between processes |
            | Pitfalls | link order (GNU ld reads archives left to right: `g++ main.o -lfoo`, not `-lfoo main.o`) | ABI breaks, `-fPIC`, symbol visibility, finding the file at run time |

            **ABI** is the binary contract: layout of classes, mangling, calling conventions. Adding a member to a class exported from a `.so` breaks every caller compiled against the old header. GCC 5 changed `std::string`'s layout and kept both versions behind `_GLIBCXX_USE_CXX11_ABI` for exactly this reason. Libraries that must stay stable hide data behind a pointer (the pimpl idiom).

            Use it when: you see `undefined reference` or `multiple definition`, a global is used before it exists, you call C, or you ship a library.
        """),
        interview=[
            card("What's the difference between internal and external linkage? How do you give something internal linkage?",
                 "A name with external linkage refers to the same entity from every translation unit; one with internal linkage is private to its TU, so other TUs can reuse the name. Get internal linkage with `static` at namespace scope or an unnamed namespace; namespace-scope `const` and `constexpr` variables also have it by default in C++.",
                 twists=["Why can two `.cpp` files both define `const int limit = 10;` without a linker error, but not `int limit = 10;`?",
                         "Which is better for a helper class used in one `.cpp`: `static` or an unnamed namespace? Why?"]),
            card("What is the one definition rule, and what happens when you break it?",
                 "Every non-inline function and variable has exactly one definition in the program; inline functions, classes and templates may be defined in several TUs if the definitions are identical. Duplicate non-inline definitions give a linker error. Different inline or class definitions with the same name are ill-formed with no diagnostic required: the linker silently keeps one, so code can run the wrong version.",
                 twists=["Two `.cpp` files each define a different `struct Node` at namespace scope. It links. What can go wrong?",
                         "Why does a function body in a header cause `multiple definition`, but a template in a header doesn't?"], trap=True),
            card("What is the static initialisation order fiasco, and how do you avoid it?",
                 "Globals with dynamic initialisation in different TUs initialise in an unspecified order, so one global's constructor can use another that isn't built yet. Replace the global with a function returning a function-local static (constructed on first use, thread-safe since C++11), or make it `constexpr`/`constinit` so it's initialised at compile time.",
                 twists=["Is the initialisation order of two globals in the *same* `.cpp` file defined?",
                         "What does `constinit` guarantee that `const` doesn't?"]),
            card("Why does calling a C library function from C++ give `undefined reference` unless you write `extern \"C\"`?",
                 "C++ mangles the parameter types into the symbol name (`_Z8checksumPKc`), while the C library exports a plain `checksum`. `extern \"C\"` tells the compiler to use C linkage and the unmangled name. The cost: no overloading of that name, and exceptions must not cross into C.",
                 twists=["Can you have two `extern \"C\"` functions named `area` with different parameters?"]),
            card("What does the `inline` keyword actually mean in modern C++?",
                 "It permits the same definition in many TUs and makes them one entity; it is not an order to inline, which the optimiser decides on its own. C++17 extended it to variables, so a header can define `inline int max_orders = 500;` and every TU shares one object.",
                 twists=["Are `static constexpr` data members inline? Since when?"], trap=True),
            card("Static or dynamic library: when would you choose each, and what is an ABI break?",
                 "Static libraries are copied in at link time: one self-contained binary, no version clashes, but a rebuild to update. Dynamic libraries are loaded at run time: shared between processes and replaceable, but they depend on a stable ABI. An ABI break is a change to the binary contract, such as a class layout or a mangled signature, that makes old compiled callers misbehave even though the source still compiles.",
                 twists=["Why did GCC keep two `std::string` layouts after GCC 5?",
                         "Why does `g++ -lfoo main.o` fail where `g++ main.o -lfoo` works with a static `libfoo.a`?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Noisy {
                    Noisy(const char* n) { std::cout << n << ' '; }
                };
                Noisy b("b");
                Noisy a("a");
                int main() { std::cout << "main\\n"; }
                """, ["b a main", "a b main", "main", "main b a"], 0,
                    "Within one translation unit, globals are initialised in definition order, all before `main`. Only the order *across* TUs is unspecified."),
            predict("""
                #include <iostream>
                struct Config {
                    Config() { std::cout << "load "; }
                    int port = 8080;
                };
                Config& config() {
                    static Config c;
                    return c;
                }
                int main() {
                    std::cout << "start ";
                    int p = config().port;
                    int q = config().port;
                    std::cout << p + q << "\\n";
                }
                """, ["start load 16160", "load start 16160", "start load load 16160", "start 16160"], 0,
                    "A function-local static is built the first time control passes its declaration, once. That's why it fixes the initialisation order fiasco."),
            predict("""
                #include <iostream>
                extern "C" int area(int w) { return w * w; }
                extern "C" int area(int w, int h) { return w * h; }
                int main() { std::cout << area(2, 3) << "\\n"; }
                """, ["Error: CompileError", "6", "4", "Error: RuntimeError"], 0,
                    "`extern \"C\"` drops mangling, so both functions would be the symbol `area`. C has no overloading, and neither do C-linkage functions."),
            predict("""
                #include <iostream>
                struct Booking {
                    static inline int count = 0;
                    Booking() { ++count; }
                };
                int main() {
                    Booking a, b, c;
                    std::cout << Booking::count << "\\n";
                }
                """, ["3", "0", "1", "Error: CompileError"], 0,
                    "A C++17 `static inline` data member is defined right in the class, so it needs no separate definition in a `.cpp` and is shared by all objects."),
            fill("Fill in the initialiser. `constinit` must accept it, and the program prints `64`.", """
                #include <iostream>
                constexpr int square(int x) { return x * x; }
                int from_config() { return 8; }
                constinit int table_size = ____;
                int main() { std::cout << table_size << "\\n"; }
                """, ["square(8)", "square(from_config())", "from_config() * 8", "square(8) + from_config() - 8"], 0,
                 "`constinit` demands constant initialisation, so the value is ready before any dynamic initialiser in any TU runs. Anything that calls the non-`constexpr` `from_config()` is rejected at compile time.",
                 expect="64"),
            concept("Which of these, written at namespace scope in a header included by two `.cpp` files, causes a `multiple definition` linker error?",
                    ["`int retries = 3;`", "`const int retries = 3;`", "`inline int retries = 3;`", "`constexpr int retries = 3;`"], 0,
                    "A plain global has external linkage and gets defined in both TUs. `const` and `constexpr` give internal linkage (two private copies); `inline` merges the copies into one."),
            review("An AI put this helper in `money.hpp`, which three `.cpp` files include. What goes wrong?", """
                #pragma once
                #include <cstdint>

                std::int64_t to_paise(double rupees) {
                    return static_cast<std::int64_t>(rupees * 100 + 0.5);
                }
                """, ["Line 4: a non-inline function defined in a header gives `multiple definition` at link time",
                      "Line 1: `#pragma once` stops the other `.cpp` files from seeing it",
                      "Line 5: `static_cast` can't convert `double`", "Nothing is wrong"], 0,
                     "`#pragma once` only stops double inclusion within one TU. Each of the three TUs still compiles its own definition. Mark it `inline` (or move the body to a `.cpp`)."),
            review("An AI split a plugin system across two files. What's the bug?", """
                // registry.cpp
                std::map<std::string, Handler> g_handlers;

                // upi_plugin.cpp
                extern std::map<std::string, Handler> g_handlers;
                bool registered = (g_handlers["upi"] = handle_upi, true);
                """, ["Line 6: `registered` may initialise before `g_handlers` is constructed (initialisation order fiasco)",
                      "Line 5: `extern` makes a second copy of the map",
                      "Line 2: a global `std::map` needs `inline`", "Nothing is wrong"], 0,
                     "Order across TUs is unspecified, so the plugin can insert into a map that hasn't been built yet. Return the map from a function with a local `static` instead."),
            scenario("Your C++ service calls `checksum` from a C library. Linking fails with `undefined reference to 'checksum(char const*)'`, but `nm` shows the library exports `checksum`. What's wrong?",
                     ["The C header was included without `extern \"C\"`, so C++ looks for a mangled name",
                      "The library must be renamed to `.cpp`", "`checksum` needs to be `inline`", "Add `-O0` to the link"], 0,
                     "The message prints the demangled C++ signature: the linker wanted `_Z8checksumPKc`. Wrap the declarations in `extern \"C\" { ... }`."),
            order("Put the steps of building `app` from `main.cpp`, `util.cpp` and `libfmt.a` in order.", [
                "The preprocessor expands every #include and macro in main.cpp",
                "The compiler turns that translation unit into main.o",
                "util.cpp goes through the same two steps into util.o",
                "The linker resolves symbols across main.o, util.o and libfmt.a",
                "The linker writes the executable app",
            ], "Each TU is preprocessed and compiled alone; only the linker sees all of them together, which is why an ODR violation between TUs can slip through."),
            concept("Two TUs each define `inline int fee() { return X; }`, but one is compiled with `-DX=5` and the other with `-DX=10`. What does the standard say?",
                    ["Ill-formed, no diagnostic required: the program may call either body from anywhere",
                     "Linker error: multiple definition", "Each TU always calls its own version", "Compile error in the second TU"], 0,
                    "Inline definitions must be identical. The linker keeps one copy without checking, so calls from both TUs may return 5, or 10, depending on build details."),
            scenario("Your team ships `libpricing.so`. You add a private `double cache_;` member to the exported `Quote` class and release only the new `.so`. Old apps that use `Quote` start crashing. Why?",
                     ["The class layout changed (an ABI break), so old binaries allocate and access `Quote` with the old size and offsets",
                      "Private members are not allowed in shared libraries", "The new `.so` needs `-O3`", "`double` members can't be exported"], 0,
                     "Callers compiled against the old header bake in `sizeof(Quote)` and member offsets. Recompile them, or keep exported classes stable behind a pointer (pimpl)."),
        ],
        hook=hook(
            "Each `.cpp` is a student writing an exam alone in a sealed room, allowed only the notes (headers) on the desk. The linker is the examiner who staples the answer sheets into one booklet. If two students answer the same question differently and nobody checks, the examiner just keeps whichever sheet lands on top.",
            "Compile alone, link together: one definition each, identical when repeated.",
        ),
    ),
    topic(
        "cpp-int-elision", "Copy elision, RVO and temporaries", "interview", 3, 5, 30,
        covers=[
            "Guaranteed copy elision for prvalues (C++17)",
            "NRVO, when it fails, and the implicit move on return",
            "Returning std::move(local) is a pessimisation",
            "Temporary materialisation and returning non-movable types",
            "When temporaries die and lifetime extension rules",
            "Measuring copies with a noisy class",
        ],
        brief=md("""
            - **Copy elision**: the object is built straight in its final place; no copy or move runs.
            - **C++17 guarantees it for prvalues**: `return T{...};` and `T t = T{...};` call one constructor. The type needs no copy or move constructor.
            - **NRVO** (`T t; ...; return t;`) is allowed but optional. It fails when different named objects are returned on different paths, or you return a parameter or a member.
            - When NRVO doesn't happen, `return local;` still **moves** automatically. So `return std::move(local);` only adds a move and blocks NRVO.
            - Temporaries die at the end of the full expression. Binding one directly to `const T&` or `T&&` **extends its life**; a function returning a reference doesn't.
            - Count copies with a noisy class that prints in each special member.
            - **Trap:** `return cond ? a : b;` with two locals *copies*: a conditional expression is not a plain name, so neither NRVO nor the implicit move applies.
        """),
        deep=md("""
            ### Prvalues are recipes, not objects
            Since C++17 a **prvalue** (like `T{}` or a call returning `T` by value) is not an object yet; it's an instruction for initialising one. The object is created only where the prvalue finally lands: the variable, the parameter, or a temporary when you need one. This step is **temporary materialisation**. So copies between prvalues simply don't exist:

            ```cpp
            T make() { return T(); }    // builds directly in the caller's object
            T t = make();               // one constructor, one destructor, guaranteed
            T u = T(T(T()));            // still exactly one constructor
            ```

            Under the hood the caller passes a hidden pointer to the space for the result, and `make` constructs into it. Because no copy is ever requested, a type with deleted copy *and* move constructors can still be returned by value:

            ```cpp
            struct Pin {
                explicit Pin(int v) : v(v) {}
                Pin(const Pin&) = delete;
                Pin(Pin&&) = delete;
                int v;
            };
            Pin make_pin() { return Pin(7); }    // OK since C++17
            Pin p = make_pin();                   // p.v == 7
            ```

            `std::atomic`, `std::mutex` and lock guards can now be produced by factories this way.

            ### NRVO and when it fails
            Returning a *named* local can also be elided (**named RVO**), but it's optional, and the copy or move constructor must still be usable. GCC and Clang do it for the simple case even at `-O0`; MSVC traditionally did it only in optimised builds. It fails when:
            - different named objects are returned on different paths (`if (c) return a; return b;`; GCC 13 also gives up when each lives in its own scope),
            - you return a function **parameter** (it lives in the caller's frame layout, not in the return slot),
            - you return a member, an array element, a global or a `static`,
            - you wrap the name in anything: `return std::move(t);`, `return (cond ? a : b);`, `return t.value();`.

            When NRVO isn't done but you returned a plain local or parameter name, the language applies an **implicit move**: the return is treated as an rvalue first. C++20 widened this to rvalue-reference locals, and C++23 simplified the rules again.

            With a noisy class (`ctor`, `copy`, `move`, `dtor` printing), GCC 13 at `-O2` shows:

            | Function body | Printed by `T t = f();` |
            |---|---|
            | `return T();` | `ctor dtor` |
            | `T x; return x;` | `ctor dtor` (NRVO) |
            | `T x; return std::move(x);` | `ctor move dtor dtor` |
            | `T a, b; if (c) return a; return b;` | `ctor ctor move dtor dtor dtor` |
            | `T a, b; return c ? a : b;` | `ctor ctor copy dtor dtor dtor` |

            ### `return std::move(x)` is a pessimisation
            `std::move(x)` is an xvalue, not a name, so NRVO is off and you are guaranteed a move where there would have been nothing. GCC and Clang warn with `-Wpessimizing-move` and `-Wredundant-move`. Use `std::move` on return only for things that aren't locals: a member (`return std::move(buffer_);` in a `&&`-qualified getter), or one element of a local aggregate. For the ternary case, write two `return` statements.

            ### When temporaries die
            A temporary is destroyed at the end of the **full expression** that created it (roughly, at the `;`):

            ```cpp
            std::cout << Tag("a").get() << ' ';   // prints "a ", then "~a " at the ;
            ```

            Binding a temporary *directly* to a `const T&` or `T&&` local extends its life to the reference's scope; that includes binding to a member of a temporary (`const int& v = make().v;`). It does **not** extend through:
            - a function that returns a reference: `const std::string& s = std::max(a(), b());` dangles at the `;`, and so does `const auto& n = get_user().name();` when `name()` returns a reference to a member,
            - a `std::string_view` or `std::span`: they aren't references, so `std::string_view sv = std::string("UPI") + "-ID";` dangles,
            - a reference member bound in a constructor's initialiser list,
            - the range of a range-for in C++20: `for (auto& x : make_order().items())` uses a dead temporary (C++23 extends temporaries in the range expression).

            ### Measure, don't guess
            Give the class static counters and print them:

            ```cpp
            struct C {
                static inline int copies = 0, moves = 0;
                C() = default;
                C(const C&) { ++copies; }
                C(C&&) noexcept { ++moves; }
            };
            std::vector<C> v; v.reserve(4);
            C c;
            v.push_back(c);              // copy
            v.push_back(C{});            // move
            v.emplace_back();            // built in place: neither
            v.push_back(std::move(c));   // move
            std::cout << C::copies << ' ' << C::moves << "\\n";   // 1 2
            ```

            `-fno-elide-constructors` turns off the optional elisions so you can see what NRVO was saving you (the C++17 guaranteed ones stay).

            Use it when: writing factories, returning large objects, reviewing `std::move`, or chasing a dangling reference.
        """),
        interview=[
            card("What is RVO vs NRVO, and which one does C++17 guarantee?",
                 "RVO elides the copy when you return a prvalue (`return T{...};`); NRVO elides it when you return a named local. C++17 made the prvalue case mandatory, and the type doesn't even need a copy or move constructor. NRVO is still optional, though all major compilers do it in the simple case.",
                 twists=["Can you return a type with deleted copy and move constructors by value? When?",
                         "Does `T t = T(T(T()));` call a move constructor in C++17?"]),
            card("Why is `return std::move(result);` usually wrong?",
                 "`std::move(result)` is not a plain name, so it disables NRVO and forces a move where the compiler would have built `result` directly in the caller. And if NRVO doesn't happen, returning a plain local already moves implicitly. So it can only add work. `-Wpessimizing-move` flags it.",
                 twists=["When *is* `std::move` in a return statement correct?",
                         "Does `return std::move(param);` for a by-value parameter help?"], trap=True),
            card("List cases where NRVO can't happen.",
                 "Returning different named objects on different paths, returning a by-value parameter, returning a member, global, static or array element, and returning any expression around the name, like `std::move(x)` or `cond ? a : b`. In the first two the implicit move still applies; with a ternary of lvalues you get a copy.",
                 twists=["`T a, b; return c ? a : b;` calls which constructor: copy or move? Why?"], trap=True),
            card("When does binding a temporary to a `const&` extend its lifetime, and when does it dangle?",
                 "When the temporary (or a member of it) is bound directly to a local `const T&` or `T&&`, it lives as long as the reference. It does not extend through a function returning a reference (`std::max`, a getter on a temporary), into a `string_view` or `span`, into a reference member set in a constructor, or for a range-for over a temporary's member in C++20.",
                 twists=["Is `const std::string& s = std::max(std::string(\"a\"), std::string(\"b\"));` safe?",
                         "What did C++23 change about `for (auto& x : make().items())`?"]),
            card("What is temporary materialisation?",
                 "In C++17 a prvalue is not an object, just an initialiser. It becomes a real temporary object only when something needs one, such as binding a reference, accessing a member, or discarding the value. Until then it flows through returns and initialisations without copies, which is why elision of prvalues is guaranteed.",
                 twists=["Why can `std::atomic<int> a = std::atomic<int>(5);` compile in C++17 but not C++14?"]),
            card("How would you prove how many copies your code makes?",
                 "Write a noisy class whose constructors, assignments and destructor print or bump static counters, and run the code with it in place of the real type. Compare with `-fno-elide-constructors` to see what optional elision saves. For real types, profile and look for copy constructors in the hot path.",
                 twists=["Why might a copy count differ between GCC and Clang for the same code?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct T {
                    T() { std::cout << "ctor "; }
                    T(const T&) { std::cout << "copy "; }
                    T(T&&) noexcept { std::cout << "move "; }
                    ~T() { std::cout << "dtor "; }
                };
                T make() { return T(); }
                int main() {
                    { T t = make(); }
                    std::cout << "\\n";
                }
                """, ["ctor dtor", "ctor move dtor dtor", "ctor copy dtor dtor", "ctor move move dtor dtor dtor"], 0,
                    "Returning a prvalue is guaranteed copy elision in C++17: the object is built directly in `t`. No compiler may print a move here."),
            predict("""
                #include <iostream>
                #include <utility>
                struct T {
                    T() { std::cout << "ctor "; }
                    T(const T&) { std::cout << "copy "; }
                    T(T&&) noexcept { std::cout << "move "; }
                    ~T() { std::cout << "dtor "; }
                };
                T make() { T t; return std::move(t); }
                int main() {
                    { T t = make(); }
                    std::cout << "\\n";
                }
                """, ["ctor move dtor dtor", "ctor dtor", "ctor copy dtor dtor", "Error: CompileError"], 0,
                    "`std::move(t)` isn't a plain name, so NRVO can't apply and a move is forced. Plain `return t;` prints `ctor dtor` here."),
            predict("""
                #include <iostream>
                struct T {
                    T() { std::cout << "ctor "; }
                    T(const T&) { std::cout << "copy "; }
                    T(T&&) noexcept { std::cout << "move "; }
                    ~T() { std::cout << "dtor "; }
                };
                T pick(bool c) {
                    T a, b;
                    return c ? a : b;
                }
                int main() {
                    { T t = pick(true); }
                    std::cout << "\\n";
                }
                """, ["ctor ctor copy dtor dtor dtor", "ctor ctor move dtor dtor dtor", "ctor ctor dtor dtor", "ctor dtor"], 0,
                    "The conditional of two lvalues is an lvalue, not a name, so there's no NRVO and no implicit move: it copies. Write `if (c) return a; return b;` to get a move."),
            predict("""
                #include <iostream>
                struct Pin {
                    explicit Pin(int v) : v(v) {}
                    Pin(const Pin&) = delete;
                    Pin(Pin&&) = delete;
                    int v;
                };
                Pin make() {
                    Pin p(7);
                    return p;
                }
                int main() { std::cout << make().v << "\\n"; }
                """, ["Error: CompileError", "7", "0", "Error: RuntimeError"], 0,
                    "NRVO is optional, so returning a named local still needs a usable copy or move constructor. `return Pin(7);` would compile, because prvalue elision is guaranteed."),
            fill("Fill in the body so the non-copyable, non-movable `Pin` can be returned and the program prints `7`.", """
                #include <iostream>
                #include <utility>
                struct Pin {
                    explicit Pin(int v) : v(v) {}
                    Pin(const Pin&) = delete;
                    Pin(Pin&&) = delete;
                    int v;
                };
                Pin make() { ____ }
                int main() {
                    Pin p = make();
                    std::cout << p.v << "\\n";
                }
                """, ["return Pin(7);", "Pin p(7); return p;", "Pin p(7); return std::move(p);", "return std::move(Pin(7));"], 0,
                 "Only a prvalue return is guaranteed to need no constructor. The named versions need a move constructor, and `std::move(Pin(7))` turns the prvalue into an xvalue, which also needs one.",
                 expect="7"),
            predict("""
                #include <iostream>
                struct Tag {
                    const char* n;
                    Tag(const char* s) : n(s) {}
                    ~Tag() { std::cout << "~" << n << ' '; }
                    const char* get() const { return n; }
                };
                int main() {
                    std::cout << Tag("a").get() << ' ';
                    std::cout << "end\\n";
                }
                """, ["a ~a end", "~a a end", "a end ~a", "a end"], 0,
                    "A temporary lives until the end of the full expression that created it, so it is destroyed right after the first statement's output, before `end`."),
            predict("""
                #include <iostream>
                #include <utility>
                #include <vector>
                struct C {
                    static inline int copies = 0, moves = 0;
                    C() = default;
                    C(const C&) { ++copies; }
                    C(C&&) noexcept { ++moves; }
                };
                int main() {
                    std::vector<C> v;
                    v.reserve(4);
                    C c;
                    v.push_back(c);
                    v.push_back(C{});
                    v.emplace_back();
                    v.push_back(std::move(c));
                    std::cout << C::copies << ' ' << C::moves << "\\n";
                }
                """, ["1 2", "1 3", "2 2", "0 3"], 0,
                    "Pushing the lvalue copies; pushing a temporary or `std::move(c)` moves; `emplace_back()` constructs in place. `reserve` stops reallocation moves from muddying the count."),
            review("An AI wrote this report builder. Clang-tidy complains. Why?", """
                std::string build_report(const std::vector<Trade>& trades) {
                    std::string out;
                    for (const auto& t : trades) out += format(t);
                    return std::move(out);
                }
                """, ["Line 4: `std::move` blocks NRVO and forces a move; `return out;` is better",
                      "Line 4: without `std::move` the string would be copied",
                      "Line 3: `out +=` reallocates every time", "Nothing is wrong"], 0,
                     "Plain `return out;` gets NRVO, and even without it the return would move implicitly. `std::move` here can only add a move."),
            review("An AI wrote this to log a passenger's name. What's wrong?", """
                struct Passenger {
                    std::string name_;
                    const std::string& name() const { return name_; }
                };
                Passenger load(int pnr);

                void log_name(int pnr) {
                    const std::string& n = load(pnr).name();
                    std::cout << n << "\\n";
                }
                """, ["Line 8: the `Passenger` temporary dies at the `;`, so `n` dangles",
                      "Line 3: getters must return by value", "Line 5: `load` must return a reference", "Nothing is wrong"], 0,
                     "Lifetime extension applies only when the temporary itself is bound to the reference. Here a function returns a reference into it, so nothing is extended. Bind `auto p = load(pnr);` first, or return by value."),
            concept("In which line is the temporary's lifetime extended, so the reference stays valid?",
                    ["`const std::string& s = std::string(\"UPI\");`",
                     "`std::string_view sv = std::string(\"UPI\") + \"-ID\";`",
                     "`const std::string& m = std::max(std::string(\"a\"), std::string(\"b\"));`",
                     "`const auto& n = load(pnr).name();` where `name()` returns `const std::string&`"], 0,
                    "Only a temporary bound directly to a reference is extended. `string_view` isn't a reference, and `std::max` returns a reference to one of its dying arguments."),
            scenario("A profiler shows a 2 MB `OrderBook` copy constructor in `choose_book`, which ends with `return is_nse ? nse_book : bse_book;` (both are locals). What's the fix?",
                     ["Use `if (is_nse) return nse_book; return bse_book;` so each return moves",
                      "Add `-O3`", "Return `const OrderBook&` to the locals", "Mark the copy constructor `inline`"], 0,
                     "A conditional of two lvalues is an lvalue, so it copies. Separate returns of plain names get the implicit move. Returning a reference to a local would dangle."),
            order("Put the lines in order so the factory relies only on guaranteed elision and the program prints `ctor dtor`.", [
                "#include <iostream>",
                "struct T { T() { std::cout << \"ctor \"; } ~T() { std::cout << \"dtor\\n\"; } };",
                "T make() {",
                "    return T();",
                "}",
                "int main() { T t = make(); }",
            ], "`return T();` returns a prvalue, so `t` is constructed directly: one constructor, one destructor.", expect="ctor dtor"),
        ],
        hook=hook(
            "Copy elision is a tailor who stitches the suit while you're standing in it, instead of making one on a dummy and then moving it onto you. Give the tailor a recipe (`return T{}`) and it always works; hand over a finished suit by name and the tailor may or may not be able to skip the fitting.",
            "Return prvalues or plain names; never return std::move(local).",
        ),
    ),
    topic(
        "cpp-int-modules", "Modules and modern build (C++20)", "mastery", 1, 4, 26,
        covers=[
            "Why headers are slow and leaky (textual inclusion, macros, repeated parsing)",
            "import, export and the global module fragment",
            "Module partitions and implementation units",
            "Interaction with templates, macros and the ODR (module linkage)",
            "Tool support today: compilers, CMake, import std (C++23)",
            "Precompiled headers, unity builds and ccache as the old answers",
        ],
        brief=md("""
            - `#include` pastes text. Every TU re-parses the same headers, so N files times M headers is the real cost of a build, and macros leak from one header into the next.
            - A **module** is compiled once into a binary interface (BMI); `import lf.money;` loads it instead of re-parsing text.
            - `export module lf.money;` starts an interface unit; only names marked `export` are visible to importers. Old `#include`s go in the **global module fragment** after `module;`.
            - Macros don't cross `import` (header units like `import <vector>;` are the exception). Non-exported names get **module linkage** and can't clash with other modules.
            - **Partitions** (`lf.money:fees`) split a big module; `import std;` (C++23) brings the whole standard library.
            - Templates still need their definitions in the interface, but they're parsed once.
            - **Trap:** modules need build-system support (module dependency scanning, e.g. CMake 3.28+ with Ninja). Many projects still use precompiled headers instead.
        """),
        deep=md("""
            ### Why headers are slow and leaky
            `#include <vector>` copies thousands of lines into the TU. A project with 500 `.cpp` files that each include `<string>`, `<vector>` and `<map>` parses those same headers 500 times. Including `<iostream>` alone adds tens of thousands of lines after preprocessing; heavy template libraries can make one TU take seconds before a single line of your code is compiled.

            Textual inclusion also means a header's meaning depends on what came before it. A macro defined anywhere earlier rewrites everything after it:

            ```cpp
            #define max(a, b) ((a) > (b) ? (a) : (b))   // from an old C header (windows.h does this)
            #include <algorithm>
            int m = std::max(3, 5);                     // macro expands here: compile error
            ```

            And headers need include guards or `#pragma once`, plus discipline about `using namespace` and helper names, because everything leaks into every includer.

            ### Modules: the three kinds of unit
            ```cpp
            // money.cppm: the primary module interface unit
            module;                          // global module fragment: legacy #includes only
            #include <cstdint>
            export module lf.money;          // everything below belongs to lf.money

            export namespace lf {
                std::int64_t to_paise(double rupees);
                template <class T> T clamp_fee(T fee) { return fee < T{0} ? T{0} : fee; }
            }
            namespace lf::detail { int round_mode = 1; }   // not exported: importers can't name it
            ```

            ```cpp
            // money.cpp: a module implementation unit (implicitly imports the interface)
            module;
            #include <cstdint>
            module lf.money;
            std::int64_t lf::to_paise(double r) { return static_cast<std::int64_t>(r * 100 + 0.5); }
            ```

            ```cpp
            // main.cpp
            import lf.money;
            import std;                       // C++23 standard library module
            int main() { std::println("{}", lf::to_paise(12.5)); }   // 1250
            ```

            The compiler turns the interface into a **BMI** (`.gcm` on GCC, `.pcm` on Clang, `.ifc` on MSVC) once; importers read that. BMIs are compiler- and flag-specific, so you ship the interface source, not the BMI.

            ### Partitions
            A large module can be split into partitions, which are invisible outside it:

            ```cpp
            export module lf.money:fees;       // interface partition
            export int upi_fee(int amount);

            export module lf.money;            // primary interface
            export import :fees;               // re-export the partition
            ```

            `module lf.money:detail;` (no `export`) is an implementation partition that other units of the same module can `import :detail;`.

            ### Templates, macros and the ODR
            - **Templates**: the importer still instantiates them, so their definitions must be in the interface (or reachable from it). What you save is the parsing, not the instantiation. C++98's `export template` is unrelated and was removed in C++11.
            - **Macros**: `import` never brings macros, and macros defined before an `import` don't change the module. Configuration that used to be `#define` before `#include` becomes a constant or a template parameter. `import <vector>;` (a **header unit**) does export macros, as a bridge, and support for it is the weakest part of the ecosystem.
            - **ODR**: non-exported names declared in a module have **module linkage**, so two modules can each have an internal `detail::round_mode` with no clash. Import order doesn't matter, unlike `#include` order.

            ### Tool support today
            - MSVC has the most mature support; Clang 16+ works well with CMake; GCC improved a lot in 14 and added `import std;` in 15.
            - Build systems must scan sources first to learn which module each file provides and needs, then compile in dependency order. CMake supports this since 3.28 with the Ninja and Visual Studio generators (not Unix Makefiles); `import std;` support in CMake came later and was still marked experimental at first.
            - Costs: the dependency order reduces parallelism, IDE and tool support (clang-tidy, code completion) lags, and a library has to offer a module interface before you can `import` it. Microsoft has reported that `import std;` builds faster than `#include <iostream>` alone.

            Mixing is allowed: a module's global module fragment can `#include` legacy headers, and old code can keep including while new code imports.

            ### The old answers, still everywhere
            - **Precompiled headers**: put stable, heavy headers (standard library, Boost, Qt) in `pch.h`, compile it once, and have every TU start with it. CMake: `target_precompile_headers(app PRIVATE <vector> <string>)`. Downsides: one PCH per TU, it must come first, it hides missing includes, and editing it rebuilds everything.
            - **Unity (jumbo) builds**: concatenate many `.cpp` files into one TU so headers are parsed once. Fast, but unnamed-namespace and `static` names from different files can collide (`CMAKE_UNITY_BUILD`).
            - **ccache / sccache**: cache object files keyed by preprocessed input, so unchanged files cost nothing on rebuild; distributed builds (distcc, Incredibuild, remote execution in Bazel) spread the rest.

            Use it when: build times hurt, macros from one library break another, or you're starting a new codebase on a toolchain that supports modules well.
        """),
        interview=[
            card("Why are C++ builds slow, and how do modules help?",
                 "`#include` pastes header text into every TU, so the same large headers are preprocessed and parsed once per `.cpp` file. A module is compiled once into a binary interface, and every `import` reads that instead. Modules also stop macros and non-exported names from leaking between components.",
                 twists=["If modules parse each interface once, why don't they remove template instantiation cost?",
                         "Why can a module build be *less* parallel than a header build?"]),
            card("What's the difference between `export module m;`, `module m;` and `module;` at the top of a file?",
                 "`export module m;` starts the primary interface unit, the file whose exported declarations importers see. `module m;` starts an implementation unit of `m`, which implicitly imports its interface. A bare `module;` opens the global module fragment, where only preprocessor directives such as legacy `#include`s may appear before the module declaration.",
                 twists=["Where must `#include <cstdint>` go in a module interface unit, and why not after `export module`?"]),
            card("Do macros cross an `import`?",
                 "No. Importing a named module never brings its macros, and macros you define before the `import` don't change the module's meaning. The exception is a header unit (`import <vector>;`), which does make the header's macros available, as a migration bridge.",
                 twists=["A library relies on users writing `#define LIB_NO_EXCEPTIONS` before including it. What happens when it becomes a module?"], trap=True),
            card("What are module partitions for?",
                 "They split one big module into several files (`export module lf.money:fees;`) that are invisible outside the module. The primary interface re-exports interface partitions with `export import :fees;`; implementation partitions hold internal code that other units of the same module import.",
                 twists=["Can code outside module `lf.money` write `import lf.money:fees;`?"]),
            card("Your team can't adopt modules yet. How do you cut build times?",
                 "Precompile stable heavy headers, use ccache or a distributed cache, trim includes (forward declarations, include-what-you-use), move template-heavy code out of widely included headers, use pimpl for classes that change often, and consider unity builds with care. Measure with `-ftime-trace` (Clang) to find the expensive headers first.",
                 twists=["What can go wrong when you turn on a unity build?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #define max(a, b) ((a) > (b) ? (a) : (b))
                #include <algorithm>
                int main() { std::cout << std::max(3, 5) << "\\n"; }
                """, ["Error: CompileError", "5", "3", "Error: RuntimeError"], 0,
                    "The macro rewrites `max(` everywhere after it, including inside `<algorithm>` and in `std::max(3, 5)`. Headers leak macros like this; modules don't."),
            predict("""
                #include <iostream>
                // rate.hpp, pasted twice by two different #includes:
                #ifndef RATE_HPP
                #define RATE_HPP
                struct Rate { int bps = 25; };
                #endif
                #ifndef RATE_HPP
                #define RATE_HPP
                struct Rate { int bps = 25; };
                #endif
                int main() { std::cout << Rate{}.bps << "\\n"; }
                """, ["25", "Error: CompileError", "50", "0"], 0,
                    "The include guard skips the second copy, so `Rate` is defined once. Without the guard, the second paste is a redefinition error."),
            predict("""
                #include <iostream>
                #define PRICE_SCALE 100
                int scale() { return PRICE_SCALE; }
                #undef PRICE_SCALE
                #define PRICE_SCALE 1000
                int main() { std::cout << scale() << ' ' << PRICE_SCALE << "\\n"; }
                """, ["100 1000", "1000 1000", "100 100", "Error: CompileError"], 0,
                    "Macros are replaced as the text is read, so the same token means different things at different points. That's why header inclusion order can change behaviour."),
            concept("Why is a project with 400 `.cpp` files that all include `<vector>`, `<string>` and `<map>` slow to build?",
                    ["Those headers are preprocessed and parsed again in every one of the 400 TUs",
                     "The linker parses headers once per object file", "`<vector>` is compiled at run time",
                     "Headers disable optimisation"], 0,
                    "Each TU is compiled alone, so shared headers are reprocessed per file. Modules, PCH and unity builds all attack that repetition."),
            order("Put the lines of this module interface unit in order.", [
                "module;",
                "#include <cstdint>",
                "export module lf.money;",
                "export namespace lf {",
                "    std::int64_t to_paise(double rupees);",
                "}",
            ], "The global module fragment (`module;` plus legacy `#include`s) comes first, then the module declaration, then the exported declarations."),
            fill("Fill in the keyword that `main.cpp` uses to use the module `lf.money`.", """
                ____ lf.money;
                int main() { return lf::to_paise(1.5) == 150 ? 0 : 1; }
                """, ["import", "export", "#include", "using"], 0,
                 "`import` loads the module's compiled interface. `export` marks declarations inside a module, and `#include` would need a header file."),
            review("An AI wrote this module and a caller. The caller doesn't compile. Why?", """
                // fees.cppm
                export module lf.fees;
                export int upi_fee(int amount) { return amount > 2000 ? 5 : 0; }
                int gst(int fee) { return fee * 18 / 100; }

                // main.cpp
                import lf.fees;
                int total(int amount) { return upi_fee(amount) + gst(upi_fee(amount)); }
                """, ["Line 4: `gst` isn't exported, so `main.cpp` can't name it",
                      "Line 2: module names can't contain a dot", "Line 7: `import` needs angle brackets", "Nothing is wrong"], 0,
                     "Only exported declarations are visible to importers. Add `export` to `gst`, or keep it as an internal helper and don't call it from outside."),
            review("An AI converted a header into a module interface. What's wrong?", """
                export module lf.orders;
                #include <vector>
                #include <string>

                export struct Order { std::string symbol; int qty; };
                export std::vector<Order> load_orders();
                """, ["Lines 2-3: legacy `#include`s belong in the global module fragment (`module;` before `export module`), not in the module purview",
                      "Line 5: structs can't be exported", "Line 6: functions returning `std::vector` can't be exported", "Nothing is wrong"], 0,
                     "Including after the module declaration attaches the standard library's declarations to your module, which breaks with other users of those headers. Put them after `module;`, or `import std;`."),
            concept("Which is true about module partitions?",
                    ["They are visible only to units of the same module; the primary interface re-exports the ones meant for users",
                     "Any file can `import lf.money:fees;`", "Each partition is a separate module with its own name",
                     "Partitions replace the need for an interface unit"], 0,
                    "`lf.money:fees` is part of `lf.money`. Outside code imports `lf.money`, and sees the partition only if the interface writes `export import :fees;`."),
            concept("A template is declared and defined in a module's interface and exported. What does importing save compared to including a header?",
                    ["Parsing the template's source again in every TU; each importer still instantiates it for its own types",
                     "All instantiations; the module contains machine code for every `T`", "Nothing; templates can't be in modules",
                     "Linking; templates in modules never need the linker"], 0,
                    "A module stores the parsed template, not code for every possible type. Instantiation still happens in the importer, which is why template-heavy code stays costly."),
            scenario("Your team wants C++20 modules. The build uses CMake 3.20 with the Unix Makefiles generator. What's the first change?",
                     ["Move to CMake 3.28+ with the Ninja (or Visual Studio) generator so module dependencies are scanned",
                      "Rename every `.cpp` to `.cppm` and keep Makefiles", "Add `-O3`", "Nothing; any build system supports modules"], 0,
                     "Modules must be built in dependency order, which needs a scanning step. CMake's support starts at 3.28 and works with Ninja and Visual Studio, not Makefiles."),
            scenario("A 3-million-line codebase builds in 40 minutes, uses three compilers, and can't move to modules this year. What gives the most for the least risk?",
                     ["Precompile stable third-party headers and add ccache, then trim includes in the worst headers found by `-ftime-trace`",
                      "Put every header in one giant precompiled header and edit it often", "Turn off optimisation in release builds",
                      "Inline every function into headers"], 0,
                     "PCH for stable heavy headers and an object cache are low-risk and work on every compiler. A PCH that changes often rebuilds everything, which defeats it."),
        ],
        hook=hook(
            "Headers are a recipe book photocopied fresh for every cook, every day, with everyone's sticky notes (macros) copied in too. A module is the one laminated copy on the wall: printed once, read by all, and nobody's sticky notes end up on it.",
            "Include pastes text every time; import reads a compiled interface once.",
        ),
    ),
    topic(
        "cpp-int-lookup", "Name lookup, ADL and overload resolution", "mastery", 2, 5, 34,
        covers=[
            "The pipeline: name lookup, then overload resolution, then access checking",
            "Unqualified vs qualified lookup and name hiding",
            "Argument-dependent lookup (ADL) and when it is suppressed",
            "Overload resolution ranking: exact, promotion, conversion, user-defined",
            "Hidden friends",
            "Why std::swap is called with `using std::swap;` (and std::ranges::swap)",
            "Templates and two-phase lookup (dependent names, this->, typename)",
        ],
        brief=md("""
            - A call `f(x)` is resolved in order: **name lookup** finds candidates, **overload resolution** picks the best, then **access** is checked.
            - **Qualified** (`std::max`, `::f`) looks only in that scope. **Unqualified** searches outward and stops at the first scope that has the name, so a derived class's `m(double)` hides the base's `m(int)`.
            - **ADL**: an unqualified call also searches the namespaces of the arguments' types. That's how `std::cout << s` finds `std::operator<<`. Parentheses `(f)(x)` or a qualified name turn it off.
            - Ranking: exact match > promotion (`char`→`int`, `float`→`double`) > conversion (`int`→`long`) > user-defined conversion. Ties are ambiguous.
            - **Hidden friends** are friend functions defined in the class: only ADL finds them.
            - Generic code writes `using std::swap; swap(a, b);` so a type's own `swap` wins.
            - **Trap:** `notify("hi")` picks `notify(bool)` over `notify(const std::string&)`: pointer to `bool` is a standard conversion, which beats a user-defined one.
        """),
        deep=md("""
            ### Three steps, always in this order
            1. **Name lookup** collects every declaration the name could mean.
            2. **Overload resolution** (after template argument deduction) picks the best viable function.
            3. **Access checking** happens last. A `private` overload can win step 2 and then fail step 3; it doesn't fall back to the public one.

            ### Unqualified and qualified lookup
            Qualified lookup (`lf::fee`, `Base::f`, `::f`) searches exactly the named scope. Unqualified lookup walks outward: the block, enclosing blocks, the class and its bases, the enclosing namespaces, the global namespace. It **stops at the first scope where the name exists**, even if the overload there is a worse match:

            ```cpp
            struct Base { void add(int) { std::cout << "Base::add\\n"; } };
            struct Ledger : Base { void add(double) { std::cout << "Ledger::add\\n"; } };
            Ledger l;
            l.add(1);              // Ledger::add: Base::add is hidden, 1 converts to double
            ```

            Write `using Base::add;` inside `Ledger` to bring both into one overload set. The same hiding happens with namespaces: an `operator<<` declared in your namespace hides every global `operator<<` from code inside it.

            ### Argument-dependent lookup
            For an unqualified function call, the compiler also searches the namespaces (and classes) associated with each argument's type: its namespace, its base classes' namespaces, and those of its template arguments.

            ```cpp
            namespace upi {
                struct Txn { int amt; };
                void print(const Txn& t) { std::cout << "upi " << t.amt << "\\n"; }
            }
            upi::Txn t{50};
            print(t);     // finds upi::print through ADL
            (print)(t);   // error: parentheses switch ADL off
            ```

            ADL is why operators work at all: `std::cout << name` must find `std::operator<<(std::ostream&, const std::string&)` without you writing `std::`. It's skipped when the name is qualified or parenthesised, or when ordinary lookup finds a class member, a block-scope function declaration, or something that isn't a function. Its downside is surprise: `find(v.begin(), v.end(), x)` may compile without `std::` because the iterators' type pulls in `std`. C++20 also lets ADL work with explicit template arguments, so `get<0>(t)` finds a `get` in `t`'s namespace.

            ### Overload resolution ranking
            Each argument's conversion is ranked, and the winner must be at least as good on every argument and better on one:

            | Rank | Examples |
            |---|---|
            | Exact match | same type, adding `const`, array to pointer |
            | Promotion | `char`, `short`, `bool` to `int`; `float` to `double` |
            | Conversion | `int` to `long` or `double`, `double` to `int`, pointer to `bool`, `Derived*` to `Base*` |
            | User-defined | a converting constructor or conversion operator (`const char*` to `std::string`) |
            | Ellipsis | `f(...)` |

            Consequences worth knowing:
            - With `f(int)`, `f(long)`, `f(double)`: `f('a')` and `f(true)` pick `int` (promotion), `f(2.5f)` picks `double`.
            - With only `g(long)` and `g(double)`, `g(5)` is **ambiguous**: both are conversions.
            - `notify("hi")` with `notify(bool)` and `notify(const std::string&)` calls `bool`.
            - Tie-breakers: a non-template beats a template **only when they match equally well**. With `k(long)` and `template<class T> k(T)`, `k(1)` picks the template, an exact match. Then the more specialised template wins, then better reference binding (an rvalue prefers `T&&`; `const&` loses to `&` for a non-const lvalue).
            - `f(0)` with `f(int)` and `f(char*)` picks `int`; that's why `nullptr` exists.

            ### Hidden friends
            A friend function *defined* inside a class body is not visible to ordinary or qualified lookup at all; only ADL finds it, so it is considered only when an argument is of that class:

            ```cpp
            namespace irctc {
            struct Pnr {
                long id;
                friend std::ostream& operator<<(std::ostream& os, const Pnr& p) { return os << "PNR " << p.id; }
            };
            }
            ```

            Benefits: overload sets stay small (faster compiles, shorter error messages listing candidates), no implicit conversion can sneak an unrelated type into the call, and nobody can call it as `irctc::operator<<`. C++20's standard library uses them widely.

            ### `using std::swap; swap(a, b);`
            Generic code wants a type's own cheap `swap` if it has one (found by ADL), and `std::swap` otherwise. `std::swap(a, b)` is qualified, so it never sees the custom one; plain `swap(a, b)` fails for `int`. The two-step gets both. C++20's `std::ranges::swap`, `std::ranges::begin` and friends are **customisation point objects** that do this dance for you.

            ### Templates and two-phase lookup
            - **Phase 1**, at the template's definition: **non-dependent** names (not involving `T`) are looked up and bound right there. A `show(1)` inside a template binds to whichever `show` is visible above the template, even if a better one is declared later.
            - **Phase 2**, at instantiation: **dependent** names (`swap(a, b)` where `a` is a `T`) are resolved, with ADL from the point of instantiation.
            - Members of a **dependent base class** are not found by unqualified lookup, because `Base<T>` could be specialised to have anything. Write `this->audit()`, `Base<T>::audit()` or `using Base<T>::audit;`.
            - Dependent types need `typename` (`typename T::value_type`, relaxed a little in C++20), and dependent member templates need `template` (`obj.template get<0>()`).

            MSVC skipped phase 1 for years; code that compiled there broke on GCC. `/permissive-` turns on conforming lookup.

            Use it when: a call picks the "wrong" overload, an operator isn't found, a template compiles on one compiler only, or you design a library's customisation points.
        """),
        interview=[
            card("What is argument-dependent lookup, and why does C++ need it?",
                 "For an unqualified function call, the compiler also looks in the namespaces associated with the argument types. Without it, `std::cout << s` couldn't find `std::operator<<` unless you wrote `std::operator<<(std::cout, s)`. It lets a type's operators and customisation functions live next to the type.",
                 twists=["How do you call a function *without* ADL kicking in?",
                         "Why might `find(v.begin(), v.end(), 3)` compile without `std::`?"]),
            card("Why do generic algorithms write `using std::swap; swap(a, b);` instead of `std::swap(a, b);`?",
                 "The unqualified call lets ADL find a type's own `swap` (often a cheap pointer swap), while the using-declaration keeps `std::swap` as the fallback for types that don't have one, including built-ins. `std::swap(a, b)` is qualified, so it always uses the generic three-move version. C++20's `std::ranges::swap` packages the same logic.",
                 twists=["What is a customisation point object?"], trap=True),
            card("A derived class adds `void add(double)`. Now `ledger.add(1)` no longer calls the base's `add(int)`. Why?",
                 "Unqualified lookup stops at the first scope that declares the name. `Ledger::add` hides every `Base::add`, so overload resolution only sees the `double` version and converts `1`. Add `using Base::add;` to merge the overload sets.",
                 twists=["Does the same hiding happen for virtual functions with different parameters?"], trap=True),
            card("Rank the conversions overload resolution prefers. Which overload does `notify(\"hi\")` pick between `notify(bool)` and `notify(const std::string&)`?",
                 "Exact match, then promotion, then standard conversion, then user-defined conversion, then ellipsis. `const char*` to `bool` is a standard conversion, `const char*` to `std::string` is user-defined, so `notify(bool)` wins. Add a `const char*` overload or use `std::string_view`.",
                 twists=["With `g(long)` and `g(double)`, what does `g(5)` do?",
                         "Does a non-template always beat a template?"], trap=True),
            card("What is a hidden friend, and why do library authors like them?",
                 "A friend function defined inside the class body. It isn't found by ordinary or qualified lookup, only by ADL when an argument has the class type. That keeps overload sets small, speeds compilation, gives shorter error messages and blocks surprising implicit conversions.",
                 twists=["Can you call a hidden friend as `ns::swap(a, b)`?"]),
            card("Why does calling a base class member from a class template sometimes fail to compile?",
                 "If the base depends on a template parameter (`Base<T>`), unqualified lookup doesn't search it during phase one, because a specialisation of `Base<T>` might not have that member. Use `this->member()` or `Base<T>::member()` to make the name dependent so it's looked up at instantiation.",
                 twists=["What's the difference between dependent and non-dependent names in two-phase lookup?",
                         "When do you need `typename` and when `template` inside a template?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                namespace upi {
                    struct Txn { int amt; };
                    void print(const Txn& t) { std::cout << "upi " << t.amt << "\\n"; }
                }
                int main() {
                    upi::Txn t{50};
                    print(t);
                }
                """, ["upi 50", "Error: CompileError", "50", "Error: RuntimeError"], 0,
                    "`print` isn't visible in `main`, but the argument's type lives in `upi`, so ADL searches there and finds `upi::print`."),
            predict("""
                #include <iostream>
                void f(int)    { std::cout << "int "; }
                void f(long)   { std::cout << "long "; }
                void f(double) { std::cout << "double "; }
                int main() {
                    f('a'); f(2.5f); f(true);
                    std::cout << "\\n";
                }
                """, ["int double int", "int double long", "long double int", "Error: CompileError"], 0,
                    "`char` and `bool` promote to `int`, and `float` promotes to `double`. Promotions beat every other conversion."),
            predict("""
                #include <iostream>
                void k(long) { std::cout << "long\\n"; }
                template <class T> void k(T) { std::cout << "template\\n"; }
                int main() { k(1); }
                """, ["template", "long", "Error: CompileError", "long\ntemplate"], 0,
                    "The template deduces `T = int`, an exact match; `long` needs a conversion. A non-template only wins a tie, and this isn't one."),
            predict("""
                #include <iostream>
                struct Base { void add(int) { std::cout << "Base::add\\n"; } };
                struct Ledger : Base { void add(double) { std::cout << "Ledger::add\\n"; } };
                int main() {
                    Ledger l;
                    l.add(1);
                }
                """, ["Ledger::add", "Base::add", "Error: CompileError", "Ledger::add\nBase::add"], 0,
                    "Lookup stops at `Ledger`, which declares `add`, so `Base::add` is hidden and `1` converts to `double`. `using Base::add;` would make `Base::add(int)` win."),
            predict("""
                #include <iostream>
                #include <string>
                void notify(bool) { std::cout << "bool\\n"; }
                void notify(const std::string&) { std::cout << "string\\n"; }
                int main() { notify("Ticket confirmed"); }
                """, ["bool", "string", "Error: CompileError", "bool\nstring"], 0,
                    "A string literal decays to `const char*`. Pointer to `bool` is a standard conversion, which outranks the user-defined conversion to `std::string`."),
            fill("Fill in the blank so `reorder` uses the account's own `swap` and the program prints `bank::swap 21`.", """
                #include <iostream>
                #include <utility>
                namespace bank {
                struct Acct {
                    int bal;
                    friend void swap(Acct& a, Acct& b) noexcept {
                        std::cout << "bank::swap ";
                        std::swap(a.bal, b.bal);
                    }
                };
                }
                template <class T> void reorder(T& a, T& b) { ____ }
                int main() {
                    bank::Acct x{1}, y{2};
                    reorder(x, y);
                    std::cout << x.bal << y.bal << "\\n";
                }
                """, ["using std::swap; swap(a, b);", "std::swap(a, b);", "bank::swap(a, b);", "::swap(a, b);"], 0,
                 "The unqualified call finds the hidden friend through ADL. `std::swap` ignores it (prints just `21`), and a hidden friend can't be named with `bank::` or `::`.",
                 expect="bank::swap 21"),
            predict("""
                #include <iostream>
                template <class T> struct Store {
                    void audit() { std::cout << "audit\\n"; }
                };
                template <class T> struct Cache : Store<T> {
                    void run() { audit(); }
                };
                int main() { Cache<int>{}.run(); }
                """, ["Error: CompileError", "audit", "Error: RuntimeError", "audit\naudit"], 0,
                    "`Store<T>` is a dependent base, so unqualified lookup doesn't search it in phase one, and `audit` isn't found. `this->audit()` fixes it."),
            concept("Which call does NOT use argument-dependent lookup?",
                    ["`(print)(t);`", "`print(t);`", "`std::cout << t;`", "`swap(a, b);` after `using std::swap;`"], 0,
                    "Parenthesising the function name turns ADL off, as does qualifying it. Operators and plain unqualified calls use ADL."),
            review("An AI wrote this generic helper for a high-frequency order book. What's the issue?", """
                template <class T>
                void rotate_three(T& a, T& b, T& c) {
                    std::swap(a, b);
                    std::swap(b, c);
                }
                """, ["Lines 3-4: qualified `std::swap` ignores a type's own cheaper `swap`; use `using std::swap; swap(a, b);`",
                      "Line 2: templates can't take references", "Line 4: `std::swap` can't be called twice", "Nothing is wrong"], 0,
                     "For a type with a custom `swap` (say one that swaps two pointers), `std::swap` does three full moves instead. The two-step lets ADL pick the custom one."),
            review("An AI added a printer for `irctc::Pnr`. It works in `main`, but fails to compile inside `namespace irctc::report`, which has its own `operator<<` for `Summary`. Why?", """
                namespace irctc { struct Pnr { long id; }; }

                std::ostream& operator<<(std::ostream& os, const irctc::Pnr& p) {
                    return os << "PNR " << p.id;
                }
                """, ["Line 3: it's in the global namespace; the `operator<<` in `irctc::report` hides it, and ADL only searches `irctc`",
                      "Line 3: `operator<<` must be a member of `Pnr`", "Line 4: it must return by value", "Nothing is wrong"], 0,
                     "Put the operator in `irctc` next to the type (or make it a hidden friend) so ADL always finds it, whatever names nearer scopes declare."),
            scenario("A typo in `std::cout << order` gives a 400-line error listing every `operator<<` in your codebase as a candidate, and builds are slow. What helps?",
                     ["Make each type's `operator<<` a hidden friend, so it's only a candidate when that type is an argument",
                      "Move all `operator<<`s to the global namespace", "Add `using namespace std;` everywhere", "Mark them `inline`"], 0,
                     "Namespace-scope operators join every overload set that can see them. Hidden friends are found only by ADL for their own type, which shrinks candidate lists and compile time."),
            order("Put the lines in order: a hidden-friend `operator<<` and a program that prints `PNR 4512`.", [
                "#include <iostream>",
                "namespace irctc {",
                "struct Pnr {",
                "    long id;",
                "    friend std::ostream& operator<<(std::ostream& os, const Pnr& p) { return os << \"PNR \" << p.id; }",
                "};",
                "}",
                "int main() { std::cout << irctc::Pnr{4512} << \"\\n\"; }",
            ], "The friend is defined inside `Pnr`, so only ADL finds it, and the call in `main` has a `Pnr` argument.", expect="PNR 4512"),
        ],
        hook=hook(
            "Finding a function is like finding a person at a wedding. You search the nearest table first and stop at the first person with that name, even if their cousin two tables away fits better. ADL is asking the guest you came with: they bring their whole family's table into the search.",
            "Lookup finds names, overload resolution picks one, access is checked last.",
        ),
    ),
]

MEDIA = {
    "cpp-int-layout": [
        diagram(
            "Where padding goes in struct Order",
            "x86-64 layout of {char side; double price; int32_t qty;}: 13 bytes of data, 24 bytes of object. Reordering to {price, qty, side} makes it 16.",
            [
                box("side", "side (char)", 0, 0, "offset 0, 1 byte", "name"),
                box("pad1", "padding", 1, 0, "offsets 1-7", "muted"),
                box("price", "price (double)", 2, 0, "offset 8, 8 bytes", "name"),
                box("qty", "qty (int32_t)", 3, 0, "offset 16, 4 bytes", "name"),
                box("pad2", "tail padding", 4, 0, "offsets 20-23", "muted"),
                box("rule", "start at k * alignof", 2, 2, "size % alignof == 0", "accent"),
            ],
            [arrow("side", "pad1"), arrow("pad1", "price"), arrow("price", "qty"), arrow("qty", "pad2"),
             arrow("rule", "price", "why the gap", dashed=True)],
        ),
    ],
    "cpp-int-linkage": [
        diagram(
            "From source files to a running program",
            "Each translation unit is preprocessed and compiled alone; only the linker sees them together, and shared libraries join at load time.",
            [
                box("main", "main.cpp", 0, 0, "+ its headers", "name"),
                box("util", "util.cpp", 0, 2, "+ its headers", "name"),
                box("mo", "main.o", 2, 0, "compiled alone", "object"),
                box("uo", "util.o", 2, 2, "compiled alone", "object"),
                box("lib", "libfmt.a", 2, 4, "static archive", "muted"),
                box("link", "linker", 3, 2, "one definition each", "accent"),
                box("app", "app", 4, 2, "executable", "object"),
                box("so", "libssl.so", 4, 4, "loaded at start-up", "muted"),
            ],
            [arrow("main", "mo", "preprocess + compile"), arrow("util", "uo", "preprocess + compile"),
             arrow("mo", "link"), arrow("uo", "link"), arrow("lib", "link"), arrow("link", "app"),
             arrow("so", "app", "dynamic loader", dashed=True)],
        ),
    ],
    "cpp-int-elision": [
        diagram(
            "How a returned object is built in place",
            "The caller reserves space for the result and passes its address; with guaranteed elision (or NRVO) the callee constructs straight into it.",
            [
                box("caller", "caller's frame", 0, 1, "T t = make();", "name"),
                box("slot", "space for t", 1, 1, "uninitialised bytes", "muted"),
                box("callee", "make()", 3, 1, "return T(...);", "name"),
                box("obj", "T object", 1, 3, "built once, in place", "object"),
            ],
            [arrow("caller", "slot"), arrow("slot", "callee", "hidden pointer"),
             arrow("callee", "obj", "constructs into"), arrow("obj", "slot", "same address", dashed=True)],
        ),
    ],
    "cpp-int-lookup": [
        diagram(
            "How the compiler resolves f(x)",
            "Lookup builds the candidate set (ordinary lookup plus ADL), overload resolution picks the best match, and access is checked only at the end.",
            [
                box("call", "f(x)", 0, 1, "unqualified call", "name"),
                box("ord", "ordinary lookup", 1, 0, "stops at first scope", "plain"),
                box("adl", "ADL", 1, 2, "x's namespaces", "plain"),
                box("set", "candidate set", 2, 1, "+ template deduction", "object"),
                box("best", "overload resolution", 3, 1, "exact > promo > conv", "accent"),
                box("acc", "access check", 4, 1, "private? error now", "muted"),
            ],
            [arrow("call", "ord"), arrow("call", "adl"), arrow("ord", "set"), arrow("adl", "set"),
             arrow("set", "best"), arrow("best", "acc")],
        ),
    ],
}
