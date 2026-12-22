from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 0,
    "id": "cpp-start",
    "title": "Getting started with C++",
    "goal": "Write, compile and run a real C++ program, and know what the compiler and linker do.",
}

TOPICS = [
    topic(
        "cpp-start-why", "What C++ is and where it is used", "core", 2, 3, 12,
        covers=[
            "A compiled, statically typed language with zero-cost abstractions",
            "Where it runs: games, browsers, databases, trading systems, embedded, ML runtimes",
            "C++ vs C vs Java vs Python: control, speed and safety trade-offs",
            "The standards: C++98, 11, 14, 17, 20, 23 and what 'modern C++' means",
            "Undefined behaviour: the compiler trusts you",
            "What C++ interviews test: memory, objects, the STL, performance",
        ],
        brief=md("""
            - C++ is **compiled** to machine code ahead of time and **statically typed**: types are checked before the program runs.
            - Its promise is **zero-cost abstractions**: a `std::vector` or a lambda costs about what the hand-written version would.
            - It runs where speed or control matters: game engines, browsers (Chrome), databases, trading systems, embedded devices, and the runtimes under ML libraries (PyTorch's core).
            - Versions are named by year: C++11 started **modern C++** (move semantics, `auto`, smart pointers); then 14, 17, 20, 23. This track targets **C++20**.
            - You manage lifetimes. There is no garbage collector, so memory bugs are possible.
            - Breaking a rule (reading past an array, signed overflow) is **undefined behaviour**: anything may happen, including "it works on my machine".
            - **Trap:** "C++ is C with classes." Modern C++ code looks and behaves very differently from C.
        """),
        deep=md("""
            ### Compiled, typed, and close to the machine
            A Python program is run by an interpreter; a C++ program is turned into a native executable before it ever runs. The compiler sees every type, so `int count = "five";` is rejected at build time, not discovered by a user at 2 a.m. The resulting binary talks to the operating system directly, with no virtual machine in between. That is the main reason C++ is used where every microsecond or every kilobyte counts.

            ### Zero-cost abstractions
            Bjarne Stroustrup's rule for the language is: what you don't use, you don't pay for, and what you do use, you couldn't hand-code any better. So you get high-level tools (classes, templates, `std::vector`, `std::sort`, lambdas) that compile down to the same instructions you would write by hand. Compare:

            ```cpp
            std::vector<int> v{5, 2, 9};
            std::sort(v.begin(), v.end());   // as fast as a hand-written sort, usually faster
            ```

            ### Where you meet it
            - **Games and graphics:** Unreal Engine, most console games.
            - **Browsers and databases:** Chrome, Firefox, MySQL, MongoDB, RocksDB.
            - **Finance:** trading systems and exchanges, where latency is money.
            - **Systems and embedded:** cars, routers, cameras, compilers (LLVM).
            - **AI infrastructure:** the fast cores of PyTorch, TensorFlow and llama.cpp are C++.
            - **Contests:** most competitive programmers use C++ for speed and its standard library.

            ### C++ next to C, Java and Python
            C gives you the machine with very few tools. Java gives you safety and a garbage collector, paid for with a runtime. Python gives you speed of writing, paid for with speed of running. C++ sits close to C in control and close to Java in expressiveness, but the safety is your job: nothing stops you from keeping a pointer to memory that has been freed.

            ### Standards and "modern C++"
            The language is defined by an ISO standard named after its year. C++98 was the first. **C++11** changed how people write it: `auto`, range-for loops, lambdas, `std::unique_ptr`, move semantics. C++17 added `std::optional` and structured bindings; C++20 added concepts, ranges and `std::format`; C++23 added `std::print` and `std::expected`. Tutorials that start with `char*` strings and manual `new`/`delete` everywhere are teaching 1998.

            ### Undefined behaviour
            The standard lists things a program must never do: read an array out of bounds, overflow a signed integer, use an object after it is destroyed. If you do, the behaviour is **undefined**: the compiler may assume it never happens and optimise accordingly, so the bug can show up somewhere else, or only in release builds. Tools like AddressSanitizer exist because of this.

            ### What interviews look for
            Product companies and especially trading firms ask C++ to check that you understand **memory** (stack, heap, lifetimes), **objects** (constructors, destructors, copying and moving), the **STL** and its costs, and **performance**. This track builds those in that order.

            Use it when: you need predictable speed, low memory use, or control over hardware, or you're interviewing for systems, game, embedded or trading roles.
        """),
        interview=[
            card("Why would a team choose C++ over Java or Python?",
                 "For predictable performance and control: no garbage-collection pauses, direct memory layout, and zero-cost abstractions that compile to tight machine code. The cost is that the programmer is responsible for lifetimes and safety.",
                 twists=["A trading firm says Java's GC is 'not deterministic enough'. What do they mean?",
                         "Name one thing C++ makes your job, that Java does for you."]),
            card("What does 'zero-cost abstraction' mean?",
                 "Using a high-level feature costs no more at run time than the equivalent hand-written low-level code. `std::vector` indexing compiles to plain pointer arithmetic; a templated function is as fast as one written for each type.",
                 twists=["Is `std::function` a zero-cost abstraction? Why not always?"]),
            card("What is undefined behaviour?",
                 "Code the standard gives no meaning, like signed integer overflow or reading out of bounds. The compiler may assume it never happens, so the program can do anything: crash, give wrong answers, or appear to work until the optimisation level changes.",
                 twists=["Your program works with -O0 and gives a wrong answer with -O2. What's the first thing you suspect?",
                         "Is unsigned integer overflow undefined in C++?"], trap=True),
            card("What does 'modern C++' mean?",
                 "C++11 and later: RAII with smart pointers instead of manual delete, `auto`, range-for, lambdas, move semantics, and the standard library used instead of raw arrays and C strings.",
                 twists=["A tutorial uses `char name[50]` and `new int[n]` everywhere. What would you change?"]),
        ],
        checks=[
            concept("Which statement about C++ is true?",
                    ["It compiles to native machine code before it runs", "It always runs inside a virtual machine like the JVM",
                     "It frees unused memory automatically with a garbage collector", "It checks types only while the program runs"], 0,
                    "C++ is compiled ahead of time to native code and checks types at compile time. There's no GC and no VM."),
            predict("""
                unsigned int x = 0;
                x = x - 1;
                std::cout << (x > 1000000u) << "\\n";
                """, ["1", "0", "-1", "Error: CompileError"], 0,
                    "Unsigned arithmetic wraps around: 0 - 1 becomes the largest unsigned value, so the comparison is true and prints 1. (Signed overflow would be undefined.)"),
            concept("Which of these is undefined behaviour in C++?",
                    ["Overflowing a signed `int`", "Overflowing an `unsigned int`", "Dividing two `double`s that gives infinity", "Comparing two pointers into the same array"], 0,
                    "Signed overflow is undefined; unsigned wraps by definition; floating-point division follows IEEE rules."),
            scenario("Your team builds a market-data handler that must react in microseconds, every time, with no pauses. Which property of C++ matters most here?",
                     ["No garbage collector, so there are no collection pauses", "C++ code is shorter than Python code",
                      "C++ checks array bounds automatically", "C++ programs start faster because they are interpreted"], 0,
                     "Deterministic latency is the point: with no GC, the program decides when memory work happens."),
            concept("Which version is usually said to start 'modern C++'?", ["C++11", "C++98", "C++03", "C++26"], 0,
                    "C++11 brought auto, lambdas, smart pointers, move semantics and range-for, which changed how C++ is written."),
            predict("""
                std::vector<int> v{3, 1, 2};
                std::sort(v.begin(), v.end());
                for (int x : v) std::cout << x;
                std::cout << "\\n";
                """, ["123", "312", "321", "Error: CompileError"], 0,
                    "`std::sort` sorts ascending; the range-for prints each element."),
            review("An AI wrote this to read the last score. What's wrong?", """
                int scores[3] = {70, 85, 90};
                int last = scores[3];
                std::cout << last << "\\n";
                """, ["Line 2: index 3 is past the end; reading it is undefined behaviour", "Line 1: arrays need `new`",
                      "Line 3: `std::cout` can't print an int", "Nothing is wrong"], 0,
                     "Valid indices are 0 to 2. C++ doesn't check; reading `scores[3]` is undefined and may print garbage or crash."),
            scenario("A tutorial you found teaches C++ with `char name[50]`, `strcpy` and `new`/`delete` everywhere. What should you take from it?",
                     ["It teaches 1990s style; prefer std::string, std::vector and smart pointers", "It's the fastest style, so copy it",
                      "These features were removed in C++20", "It's fine as long as you compile with -O2"], 0,
                     "Those features still exist, but modern C++ uses std::string, containers and RAII so memory is managed for you."),
            fill("Fill in the blank so the program prints `6`.", """
                std::vector<int> v{1, 2, 3};
                int total = 0;
                for (int x : v) total ____ x;
                std::cout << total << "\\n";
                """, ["+=", "=", "-=", "*="], 0,
                 "`+=` adds each element to the running total: 1 + 2 + 3 = 6.", expect="6"),
            concept("What does `std::vector` give you over a plain C array?",
                    ["It knows its size and can grow", "It is always faster", "It checks bounds on `[]`", "It lives in a garbage-collected heap"], 0,
                    "A vector tracks size and grows as needed. `[]` is still unchecked (use `.at()` for checks), and it is not garbage collected."),
            order("Put the lines in order so the program prints `C++20`.", [
                "#include <iostream>",
                "int main() {",
                "    std::cout << \"C++\" << 20 << \"\\n\";",
                "    return 0;",
                "}",
            ], "Includes first, then `main`, its body, and the closing brace.", expect="C++20"),
        ],
        hook=hook(
            "C++ is a race car with no automatic gearbox and no traction control. In the right hands it is the fastest thing on the track; one careless move and it spins. Modern C++ adds the safety features back without slowing the car.",
            "C++ gives you speed and control; your job is to manage lifetimes safely.",
        ),
    ),
    topic(
        "cpp-start-toolchain", "From source file to running program", "core", 3, 4, 15,
        covers=[
            "Preprocessor, compiler, assembler, linker: the four steps",
            "Translation units, header files and #include",
            "Object files and linking; 'undefined reference' vs compile errors",
            "g++ and clang++ command lines: -std=c++20, -O2, -Wall -Wextra, -g",
            "Warnings are bugs waiting",
            "Compiler Explorer to see generated code",
        ],
        brief=md("""
            - Building is four steps: the **preprocessor** pastes in `#include`s and expands macros, the **compiler** turns each `.cpp` into assembly, the **assembler** makes an **object file** (`.o`), and the **linker** joins object files and libraries into one executable.
            - Each `.cpp` file is compiled alone as a **translation unit**. Headers (`.h`/`.hpp`) share declarations between them.
            - A **compile error** means the code in one file is wrong. An **"undefined reference"** is a **link error**: something was declared but its definition was never compiled in.
            - A good everyday command: `g++ -std=c++20 -O2 -Wall -Wextra -o app main.cpp`. Add `-g` for debugging, `-fsanitize=address,undefined` to catch memory bugs.
            - Treat warnings as errors in waiting; many point at real bugs.
            - **Trap:** putting a function's *definition* in a header included by two `.cpp` files gives "multiple definition" at link time unless it's `inline`.
        """),
        deep=md("""
            ### The four steps
            When you run `g++ main.cpp -o app`, four programs run in a row:

            1. **Preprocessor.** Handles lines starting with `#`. `#include <vector>` is replaced by the whole text of that header; `#define` macros are expanded; `#ifdef` blocks are kept or dropped. The output is one big file of plain C++.
            2. **Compiler.** Parses that file, checks types, optimises, and produces assembly for your CPU. Type errors and syntax errors come from here.
            3. **Assembler.** Turns assembly into machine code in an **object file** (`main.o`). It has holes where it calls functions defined elsewhere.
            4. **Linker.** Takes all object files and libraries, fills each hole with the address of the real function, and writes the executable.

            You can stop after each step: `-E` (preprocess only), `-S` (assembly), `-c` (object file).

            ### Translation units and headers
            Every `.cpp` is compiled on its own, knowing nothing about the others. To call a function from another file, the compiler only needs its **declaration**; the **definition** can live elsewhere. Headers carry declarations:

            ```cpp
            // math.hpp
            #pragma once
            int square(int x);          // declaration

            // math.cpp
            #include "math.hpp"
            int square(int x) { return x * x; }   // definition

            // main.cpp
            #include <iostream>
            #include "math.hpp"
            int main() { std::cout << square(7) << "\\n"; }
            ```

            Build with `g++ main.cpp math.cpp -o app`, or separately with `g++ -c main.cpp`, `g++ -c math.cpp`, `g++ main.o math.o -o app`. Separate compilation is why big projects rebuild only the files that changed.

            ### Reading errors
            - `error: 'sqaure' was not declared in this scope` is a **compile** error: a typo or a missing `#include`.
            - `undefined reference to 'square(int)'` is a **link** error: you declared it but didn't compile `math.cpp` in, or the signatures differ.
            - `multiple definition of 'square'` is a link error too: a non-inline definition in a header got compiled into two object files.

            Read the **first** error; later ones are often caused by it.

            ### Flags worth knowing
            - `-std=c++20` picks the language version.
            - `-O0` (default) for debugging, `-O2` for real builds, `-O3` for aggressive optimisation.
            - `-Wall -Wextra` turn on the useful warnings; `-Werror` makes them errors in CI.
            - `-g` keeps debug information for gdb.
            - `-fsanitize=address,undefined` adds run-time checks for memory bugs and undefined behaviour.

            ### See what the compiler made
            Compiler Explorer (godbolt.org) shows the assembly for any snippet side by side. It's the fastest way to settle "is this really free?" questions, which interviewers at performance-focused firms love.

            Use it when: an error message mentions "undefined reference", a build is slow, or you need to prove what an abstraction costs.
        """),
        interview=[
            card("What happens when you compile a C++ program?",
                 "The preprocessor expands includes and macros, the compiler turns each translation unit into assembly and then the assembler into object files, and the linker combines object files and libraries into an executable, resolving each symbol to its definition.",
                 twists=["Which step reports 'undefined reference to foo()'?", "Which step expands `#define MAX 10`?"]),
            card("What's the difference between a declaration and a definition?",
                 "A declaration says a name exists and its type (`int square(int);`). A definition creates it: a function body or the storage of a variable. A name can be declared many times but defined only once in the program (the one definition rule).",
                 twists=["Why can a header contain `int square(int);` but not `int square(int x) { return x*x; }` without `inline`?"], trap=True),
            card("Why are C++ builds split into object files?",
                 "So each translation unit compiles independently and only changed files are rebuilt; the linker then joins them. It also allows linking prebuilt libraries without their source.",
                 twists=["You change one header included by 200 files. Why does the whole project rebuild?"]),
            card("Which compiler flags do you use day to day?",
                 "`-std=c++20` for the language version, `-Wall -Wextra` for warnings, `-O2` for release builds, `-g` for debugging, and `-fsanitize=address,undefined` while testing to catch memory errors and undefined behaviour.",
                 twists=["What does -O2 change that could make a bug appear only in release builds?"]),
        ],
        checks=[
            concept("You get `undefined reference to 'parse(std::string)'`. Which step failed?",
                    ["The linker: a definition of parse was never compiled in", "The preprocessor: a header is missing",
                     "The compiler: parse has a syntax error", "The program at run time"], 0,
                    "'Undefined reference' is a link error. The declaration was seen, but no object file had the definition."),
            concept("What does the preprocessor do with `#include <vector>`?",
                    ["Pastes the header's text into the file", "Links the vector library", "Downloads the vector package", "Compiles vector.cpp separately"], 0,
                    "Includes are textual: the header's contents are copied in before compilation."),
            predict("""
                #define SQUARE(x) x * x
                std::cout << SQUARE(1 + 2) << "\\n";
                """, ["5", "9", "3", "Error: CompileError"], 0,
                    "Macros paste text: `1 + 2 * 1 + 2` is 5, not 9. This is why macros need parentheses, or better, a constexpr function."),
            predict("""
                #include <iostream>
                constexpr int square(int x) { return x * x; }
                int main() {
                    std::cout << square(1 + 2) << "\\n";
                }
                """, ["9", "5", "3", "Error: CompileError"], 0,
                    "A function gets its argument as a value: square(3) is 9. Functions don't have the macro's paste problem."),
            scenario("You put `int helper() { return 42; }` in `util.hpp` and include it from `a.cpp` and `b.cpp`. The build fails at the very end. Why?",
                     ["The function is defined in two object files: a multiple-definition link error", "Headers can't contain functions at all",
                      "`helper` needs to be declared static in main", "You forgot -std=c++20"], 0,
                     "Each .cpp gets its own copy of the definition. Mark it `inline` or move the body to a single .cpp."),
            concept("Which flag set is a good default while learning?", ["-std=c++20 -Wall -Wextra -g", "-O3 -w", "-std=c++98", "-fpermissive"], 0,
                    "Warnings on, debug info on, a modern standard. -w hides warnings and -fpermissive accepts broken code."),
            review("An AI says this header is fine to include everywhere. What's the problem?", """
                // config.hpp
                int retries = 3;
                int timeout_ms() { return 500; }
                """, ["Both a variable and a function are defined in a header: two .cpp files including it break the link",
                      "Headers can't declare ints", "500 must be a constexpr", "Nothing is wrong"], 0,
                     "Definitions in headers need `inline` (or `constexpr`/`static`) to avoid multiple definitions."),
            concept("Which g++ flag stops after making an object file, without linking?", ["-c", "-E", "-S", "-g"], 0,
                    "`-c` compiles and assembles but doesn't link. `-E` stops after preprocessing, `-S` after making assembly, `-g` adds debug info."),
            scenario("The program prints the right answer when built with -O0 but a wrong one with -O2. What do you try first?",
                     ["Rebuild with -fsanitize=address,undefined and run the failing input", "Ship the -O0 build",
                      "Report a compiler bug", "Add more print statements until it works"], 0,
                     "Optimisation-dependent bugs are usually undefined behaviour in your code. Sanitizers find most of them fast."),
            concept("Why are object files linked instead of compiling the whole project as one file?",
                    ["Only changed files need recompiling, which keeps big builds fast", "Linking makes code run faster than compiling",
                     "C++ forbids more than one function per file", "Object files are portable across CPUs"], 0,
                    "Separate compilation is about build speed and reusing libraries."),
            predict("""
                #include <iostream>
                int twice(int x);
                int main() { std::cout << twice(21) << "\\n"; }
                int twice(int x) { return 2 * x; }
                """, ["42", "21", "Error: CompileError", "0"], 0,
                    "The declaration above `main` is enough to call it; the definition later in the same file is linked in."),
        ],
        hook=hook(
            "Building C++ is a kitchen line: the prep cook (preprocessor) chops and pastes in recipes, the chef (compiler) cooks each dish on its own, and the waiter (linker) puts every dish on one tray. 'Undefined reference' is the waiter finding a dish nobody cooked.",
            "Compile errors are inside one file; 'undefined reference' means a definition never got linked in.",
        ),
    ),
    topic(
        "cpp-start-first-program", "Your first program: main, output and input", "core", 3, 4, 15,
        covers=[
            "int main() and its return value",
            "std::cout, std::cin, std::endl vs \"\\n\"",
            "Namespaces and std::; why `using namespace std;` is avoided in headers",
            "Reading numbers and whole lines (std::getline) and the leftover-newline trap",
            "Formatting output: std::setw, std::setprecision, C++20 std::format",
            "Fast input for big data: ios::sync_with_stdio(false), cin.tie(nullptr)",
        ],
        brief=md("""
            - Every program starts at `int main()`. Returning `0` means success; reaching the end of `main` returns 0 for you.
            - Print with `std::cout << "Total: " << n << "\\n";` and read with `std::cin >> n;`.
            - `std::endl` prints a newline **and flushes** the stream, which is slow in loops. Prefer `"\\n"`.
            - `std::` is the standard library's **namespace**. `using namespace std;` is fine in a small `.cpp` or a contest, never in a header.
            - `std::cin >> x` stops at whitespace. For a whole line use `std::getline(std::cin, line)`. After `cin >> n`, the newline is still waiting, so a following `getline` reads an empty line.
            - Format with `std::setprecision(2) << std::fixed` from `<iomanip>`, or C++20 `std::format("{:.2f}", x)`.
            - For huge inputs add `std::ios::sync_with_stdio(false); std::cin.tie(nullptr);` at the start of `main`.
            - **Trap:** mixing `cin >> n` and `getline` without skipping the leftover newline.
        """),
        deep=md("""
            ### The smallest real program
            ```cpp
            #include <iostream>

            int main() {
                std::cout << "Hello, C++\\n";
                return 0;
            }
            ```

            `#include <iostream>` brings in the stream objects. `main` is where the operating system starts your program; its `int` return value is the exit status (0 means success, anything else is an error code a script can check). In `main` only, falling off the end returns 0.

            ### Output
            `std::cout` is the standard output stream; `<<` pushes values into it, left to right, and works for numbers, strings and characters:

            ```cpp
            int apples = 3;
            double price = 12.5;
            std::cout << apples << " apples cost " << apples * price << "\\n";   // 3 apples cost 37.5
            ```

            `std::endl` writes `'\\n'` and then **flushes**, forcing the buffered text out to the terminal or file. Flushing thousands of times is a classic reason a contest solution gets "time limit exceeded". Use `"\\n"` and let the stream flush when it needs to. `std::cerr` is the error stream and is unbuffered.

            ### Namespaces
            Everything in the standard library lives in the namespace `std`, so its names don't clash with yours. You can write `std::cout` each time, or `using namespace std;` to drop the prefix. In a header that line leaks into every file that includes it, which can cause confusing clashes, so keep it to small `.cpp` files and contest code. A middle ground is `using std::cout;`.

            ### Input
            `std::cin >> x` skips leading whitespace and reads one value of `x`'s type. It stops at the next space or newline, so reading a name like "Asha Rao" into a `std::string` gives only "Asha".

            ```cpp
            int age;
            std::string name;
            std::cin >> age;              // input: 21⏎Asha Rao⏎
            std::getline(std::cin, name); // reads "" : the ⏎ after 21 was still waiting
            ```

            Fix it by discarding the rest of the line first: `std::cin >> std::ws;` (skip whitespace) or `std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\\n');`. Check that reading worked with `if (!(std::cin >> age))`.

            ### Formatting
            From `<iomanip>`: `std::fixed << std::setprecision(2)` prints `3.14159` as `3.14`; `std::setw(5)` pads the next value to width 5. C++20 adds `std::format` from `<format>`, which works like Python's f-strings:

            ```cpp
            std::cout << std::format("{} scored {:.1f}%\\n", "Ravi", 87.456);  // Ravi scored 87.5%
            ```

            C++23 adds `std::print`, which formats and prints in one call.

            ### Fast I/O
            By default C++ streams stay in sync with C's `printf`/`scanf` and flush `cout` before every `cin` read. For a million numbers that costs a lot. Two lines at the start of `main` remove it:

            ```cpp
            std::ios::sync_with_stdio(false);
            std::cin.tie(nullptr);
            ```

            After this, don't mix `printf` and `cout` in the same program.

            Use it when: every program. Default to `"\\n"`, check input succeeded, and add the fast-I/O lines whenever input can be large.
        """),
        interview=[
            card("What's the difference between `std::endl` and `\"\\n\"`?",
                 "Both end the line, but `std::endl` also flushes the stream. Flushing on every line is slow when output is large, so `\"\\n\"` is preferred; flush explicitly only when the output must appear immediately.",
                 twists=["A solution printing 10⁶ lines with endl gets TLE. What one change likely fixes it?"]),
            card("Why is `using namespace std;` discouraged?",
                 "It pulls every standard name into the current scope, risking clashes (your `count`, `distance` or `data` vs the library's) and, in a header, forces that on every file that includes it.",
                 twists=["Is it acceptable in a contest solution? In a header file?"], trap=True),
            card("Why does `getline` return an empty string after `cin >> n`?",
                 "`cin >> n` leaves the newline that followed the number in the buffer, and `getline` reads up to that newline, giving an empty line. Skip it with `cin >> std::ws` or `cin.ignore(...)` first.",
                 twists=["The user types `5` then `Ravi Kumar`. Write the two lines that read both correctly."]),
            card("What do `sync_with_stdio(false)` and `cin.tie(nullptr)` do?",
                 "The first stops C++ streams syncing with C stdio, removing a lot of overhead; the second stops `cin` flushing `cout` before each read. Together they make stream I/O fast enough for large inputs, as long as you don't mix C and C++ I/O.",
                 twists=["After adding them, output from printf and cout appears out of order. Why?"]),
            card("What does `main`'s return value mean?",
                 "It's the process exit status: 0 for success, non-zero for failure, which shells and CI scripts check. Reaching the end of `main` without a return gives 0.",
                 twists=["What exit status does a program have that ends `main` without `return`?"]),
        ],
        checks=[
            predict("""
                int a = 7, b = 2;
                std::cout << a / b << " " << a % b << "\\n";
                """, ["3 1", "3.5 1", "3 0", "4 1"], 0, "Integer division drops the fraction: 7 / 2 is 3, remainder 1."),
            predict("""
                std::cout << std::fixed << std::setprecision(2) << 3.14159 << "\\n";
                """, ["3.14", "3.1", "3.14159", "3.142"], 0, "`fixed` with precision 2 means exactly two digits after the point."),
            predict("""
                std::istringstream in("21\\nAsha Rao\\n");
                int age;
                std::string name;
                in >> age;
                std::getline(in, name);
                std::cout << "[" << name << "]\\n";
                """, ["[]", "[Asha Rao]", "[Asha]", "[21]"], 0,
                    "The newline after 21 is still in the stream, so getline reads an empty line."),
            predict("""
                std::istringstream in("21\\nAsha Rao\\n");
                int age;
                std::string name;
                in >> age >> std::ws;
                std::getline(in, name);
                std::cout << "[" << name << "]\\n";
                """, ["[Asha Rao]", "[]", "[Asha]", "[ Asha Rao]"], 0,
                    "`std::ws` skips the leftover whitespace, so getline reads the whole next line."),
            predict("""
                std::istringstream in("Asha Rao");
                std::string name;
                in >> name;
                std::cout << name << "\\n";
                """, ["Asha", "Asha Rao", "Rao", "Error: CompileError"], 0, "`>>` into a string stops at the first whitespace."),
            predict("""
                std::cout << std::format("{} scored {:.1f}", "Ravi", 87.456) << "\\n";
                """, ["Ravi scored 87.5", "Ravi scored 87.4", "Ravi scored 87.456", "{} scored {:.1f}"], 0,
                    "`{:.1f}` rounds to one decimal place: 87.456 becomes 87.5."),
            review("An AI wrote this to print a million numbers fast. Why does it time out?", """
                int main() {
                    for (int i = 0; i < 1000000; i++)
                        std::cout << i << std::endl;
                }
                """, ["Line 3: `std::endl` flushes on every line; use \"\\n\" (and fast I/O)", "Line 2: `int` can't hold 1000000",
                      "Line 1: main must return a value", "Nothing; this is as fast as C++ gets"], 0,
                     "A million flushes is a million trips to the OS. `\"\\n\"` keeps the output buffered."),
            scenario("A file `scores.txt` has 2 million numbers. Your C++ reader with `cin >>` is slower than your friend's. What do you add first?",
                     ["`std::ios::sync_with_stdio(false); std::cin.tie(nullptr);` at the start of main",
                      "`using namespace std;`", "`std::endl` after each read", "A call to `system(\"pause\")`"], 0,
                     "Unsyncing from C stdio and untying cin from cout is the standard fix for slow stream input."),
            concept("Where is `using namespace std;` a bad idea?", ["In a header file", "In a short contest solution", "Inside a function body in a .cpp", "In a test file"], 0,
                    "A header passes the using-directive to every includer, causing name clashes far away."),
            fill("Fill in the blank so the program prints `5 items`.", """
                int n = 5;
                std::cout << n ____ " items\\n";
                """, ["<<", ">>", "+", ","], 0, "`<<` inserts into an output stream; `>>` is for input.", expect="5 items"),
            order("Put the lines in order: read two numbers from the stream and print their sum (prints `30`).", [
                "std::istringstream in(\"10 20\");",
                "int a, b;",
                "in >> a >> b;",
                "std::cout << a + b << \"\\n\";",
            ], "Create the stream, declare the variables, read into them, then print.", expect="30"),
            concept("What does a non-zero return from `main` usually mean?", ["The program failed; scripts can check it", "The program printed something",
                                                                              "The program used too much memory", "Nothing; it is ignored"], 0,
                    "The return value is the exit status. Shells, CI and scripts treat non-zero as failure."),
        ],
        hook=hook(
            "`cin >>` is a cashier who takes one item at a time and stops at every gap. `getline` takes the whole basket up to the end of the line, even if the basket is empty because the last customer left their bag (the newline) behind.",
            "Use \"\\n\" not endl, and skip the leftover newline before getline.",
        ),
    ),
    topic(
        "cpp-start-types-intro", "Variables and the built-in types", "core", 3, 4, 16,
        covers=[
            "int, long long, double, char, bool and their usual sizes",
            "Signed vs unsigned and the mixed-comparison trap",
            "Initialisation forms: =, (), {} and narrowing checks with braces",
            "auto and when it helps",
            "Integer overflow: undefined for signed, wraps for unsigned",
            "Integer division and casting to double",
        ],
        brief=md("""
            - Common types: `int` (usually 32-bit, about ±2.1×10⁹), `long long` (64-bit, about ±9.2×10¹⁸), `double` (64-bit floating point), `char` (1 byte), `bool`.
            - Exact sizes are platform-dependent; use `<cstdint>` types like `int64_t` when it matters.
            - `unsigned` types can't be negative and **wrap around**; `signed` overflow is **undefined behaviour**.
            - Comparing signed with unsigned converts the signed one: `-1 < 1u` is **false**.
            - Prefer brace initialisation `int x{3.7};`: it refuses narrowing (compile error), while `int x = 3.7;` silently gives 3.
            - `auto x = expr;` takes the type of `expr`. `auto big = 10'000'000'000;` is a `long`/`long long`; `auto n = 5;` is an `int`.
            - `7 / 2` is `3`. Cast first for a real answer: `7.0 / 2` or `static_cast<double>(a) / b`.
            - **Trap:** `int a = 100000, b = 100000; long long c = a * b;` overflows before the assignment, because `a * b` is computed as `int`.
        """),
        deep=md("""
            ### The built-in types
            - `bool`: 1 byte, `true` or `false`.
            - `char`: 1 byte, a character or a small integer.
            - `int`: usually 4 bytes, about -2.1×10⁹ to 2.1×10⁹.
            - `long long`: 8 bytes, about ±9.2×10¹⁸.
            - `double`: 8 bytes, about 15-16 significant digits.

            The standard only fixes minimums (`int` is at least 16 bits), so when a size matters, use `int32_t`, `int64_t`, `uint8_t` from `<cstdint>`. `sizeof(x)` tells you the size in bytes on your platform.

            ### Signed, unsigned and wraparound
            An `unsigned int` holds 0 to about 4.29×10⁹ and **wraps**: `0u - 1` is 4294967295. A signed `int` that overflows is **undefined behaviour**: the compiler may assume it never happens.

            The nasty part is mixed arithmetic. When a signed and an unsigned value meet, the signed one is converted to unsigned:

            ```cpp
            std::vector<int> v;                // empty
            for (int i = 0; i < v.size() - 1; i++) { ... }   // v.size() - 1 wraps to a huge number
            ```

            `v.size()` is unsigned (`size_t`), so `0 - 1` becomes about 1.8×10¹⁹ and the loop reads memory that doesn't exist. Write `i + 1 < v.size()` or cast the size to a signed type. Compiling with `-Wall -Wextra` warns about signed/unsigned comparisons.

            ### Initialisation
            C++ has several ways to give a variable its first value:

            ```cpp
            int a = 3.7;    // copy-init: silently becomes 3
            int b(3.7);     // direct-init: also 3
            int c{3.7};     // brace-init: compile error, narrowing
            int d{};        // value-init: 0
            int e;          // uninitialised: reading it is undefined
            ```

            Braces catch accidental narrowing, so many style guides prefer them. A local variable without an initialiser holds garbage; always initialise.

            ### auto
            `auto` deduces the type from the initialiser. It removes noise (`auto it = scores.begin();`) and prevents silent conversions (`auto total = price * qty;` keeps the real type). But it follows the literal: `auto n = 5;` is an `int`, and `auto x = 0;` used later for big sums will overflow. Use `auto total = 0LL;` or say the type.

            ### Overflow before assignment
            ```cpp
            int a = 100000, b = 100000;
            long long wrong = a * b;                       // int * int overflows first: undefined
            long long right = 1LL * a * b;                 // 10000000000
            ```

            The type of `a * b` is decided by `a` and `b`, not by where you store it. In contests this single bug costs more points than almost anything else, which is why many people use `long long` by default for sums and products.

            ### Integer division
            `7 / 2` is `3` and `-7 / 2` is `-3` (division truncates towards zero). `%` keeps the sign of the left side: `-7 % 3` is `-1`. For a real result convert one side first: `static_cast<double>(7) / 2` is `3.5`. `static_cast<double>(7 / 2)` is `3.0`, because the division already happened.

            Use it when: picking a type for every variable. Default to `int` for small counts, `long long` for sums, products and ids, `double` for measurements, and initialise everything.
        """),
        interview=[
            card("Why can `-1 < 1u` be false?",
                 "In a comparison between signed and unsigned of the same rank, the signed value is converted to unsigned. -1 becomes the largest unsigned value, which is greater than 1.",
                 twists=["Why does `for (int i = 0; i < v.size() - 1; ++i)` crash on an empty vector?",
                         "What warning flag catches this?"], trap=True),
            card("Is integer overflow undefined behaviour?",
                 "Signed overflow is undefined; unsigned overflow is defined and wraps modulo 2ⁿ. Because signed overflow is undefined, compilers can optimise assuming it never happens.",
                 twists=["`long long x = a * b;` with two ints that multiply past 2³¹. Is the result safe?"], trap=True),
            card("Why prefer brace initialisation?",
                 "`T x{value};` rejects narrowing conversions at compile time (like double to int), works for every type including aggregates and containers, and `T x{};` gives a zero/default value instead of garbage.",
                 twists=["What does `int n{2.5};` do? And `int n = 2.5;`?"]),
            card("What's the range of `int` and when do you need `long long`?",
                 "`int` is usually 32-bit, about ±2.1×10⁹. Anything that can exceed that (sums of many values, products, timestamps in ms, ids) needs `long long` (64-bit, about ±9.2×10¹⁸).",
                 twists=["n ≤ 10⁵ and each value ≤ 10⁹. Can you store the sum in an int?"]),
            card("What does `auto` deduce for `auto x = 5;` and why might that matter?",
                 "`int`, because 5 is an int literal. If `x` later accumulates large sums it overflows; write `auto x = 0LL;` or name the type.",
                 twists=["What type is `auto y = 5 / 2.0;`?"]),
        ],
        checks=[
            predict("""
                int a = 100000, b = 100000;
                long long c = 1LL * a * b;
                std::cout << c << "\\n";
                """, ["10000000000", "1410065408", "-727379968", "Error: CompileError"], 0,
                    "`1LL *` makes the multiplication happen in long long, so there's no overflow."),
            predict("""
                std::cout << (-1 < 1u) << "\\n";
                """, ["0", "1", "-1", "Error: CompileError"], 0,
                    "-1 is converted to unsigned and becomes huge, so the comparison is false (prints 0)."),
            predict("""
                std::cout << 7 / 2 << " " << -7 / 2 << " " << -7 % 3 << "\\n";
                """, ["3 -3 -1", "3 -4 2", "3.5 -3.5 -1", "4 -3 1"], 0,
                    "Division truncates towards zero; % keeps the sign of the left operand."),
            predict("""
                int x = 7, y = 2;
                std::cout << static_cast<double>(x) / y << " " << static_cast<double>(x / y) << "\\n";
                """, ["3.5 3", "3.5 3.5", "3 3", "3 3.5"], 0,
                    "Casting before dividing gives 3.5; casting after gives 3 (shown as 3)."),
            predict("""
                std::cout << sizeof(char) << " " << sizeof(long long) << "\\n";
                """, ["1 8", "1 4", "2 8", "4 8"], 0, "char is always 1 byte; long long is 8 bytes on mainstream platforms."),
            predict("""
                int d{};
                double r{};
                std::cout << d << " " << r << "\\n";
                """, ["0 0", "garbage", "Error: CompileError", "1 1"], 0, "Empty braces value-initialise to zero."),
            predict("""
                int n{2.5};
                std::cout << n << "\\n";
                """, ["Error: CompileError", "2", "3", "2.5"], 0, "Brace initialisation refuses narrowing from double to int."),
            review("An AI wrote this to sum ages. On an empty vector it crashes. Which line is the bug?", """
                long long total = 0;
                for (int i = 0; i <= ages.size() - 1; i++)
                    total += ages[i];
                """, ["Line 2: `ages.size() - 1` wraps to a huge unsigned number when the vector is empty",
                      "Line 1: total should be an int", "Line 3: `+=` doesn't work on long long", "Nothing is wrong"], 0,
                     "size() is unsigned. Use `i < ages.size()` or a range-for loop."),
            scenario("A contest says n ≤ 2·10⁵ and each a[i] ≤ 10⁹. You store the sum of all a[i] in an `int`. What happens on big tests?",
                     ["The sum can reach 2·10¹⁴ and overflow; use long long", "It works because int is 64-bit",
                      "The compiler converts it to long long automatically", "It throws an overflow exception"], 0,
                     "int tops out near 2.1·10⁹. Signed overflow is undefined and gives wrong answers."),
            fill("Fill in the type so the product fits.", """
                ____ a = 3000000000LL;
                std::cout << a * 2 << "\\n";
                """, ["long long", "int", "short", "char"], 0,
                 "3·10⁹ doesn't fit in int; long long holds it and the product.", expect="6000000000"),
            concept("What type does `auto x = 5 / 2.0;` give x?", ["double", "int", "float", "long"], 0,
                    "One operand is a double, so the result is double (2.5)."),
            order("Put the lines in order so it prints the average `2.5`.", [
                "int total = 10;",
                "int count = 4;",
                "double avg = static_cast<double>(total) / count;",
                "std::cout << avg << \"\\n\";",
            ], "Declare the inputs, convert before dividing, then print.", expect="2.5"),
        ],
        hook=hook(
            "An unsigned counter is a car odometer: roll it back from 000000 and it shows 999999. A signed int that overflows is a speedometer that snaps: the standard says nothing about what you'll see.",
            "Use long long for sums and products, and never compare signed with unsigned without thinking.",
        ),
    ),
]
