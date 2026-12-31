from lib import use

USES = {
    "cpp-start-why": use(
        where=[
            "Game studios write engines in C++ so a frame of physics, animation and rendering fits in 16 milliseconds, with no garbage collector pausing mid-fight.",
            "Trading firms pick C++ for order gateways because they control every allocation and copy, which keeps reaction times in microseconds.",
            "Interviewers for C++ roles open with why C++ over Java or Python; a clear answer about control, speed and undefined behaviour sets the tone.",
        ],
        try_it="Write the same loop that sums 1 to 500 million in Python and in C++ (compile with `g++ -O2`). Time both with your terminal's time command and note the gap, then write two lines on what C++ gave up to get it.",
    ),
    "cpp-start-toolchain": use(
        where=[
            "A college lab project split into `main.cpp` and `utils.cpp` fails with 'undefined reference'; knowing it is a link error, not a compile error, tells you to add the missing file.",
            "Embedded teams build firmware with exact flags like `-Os -Wall -Wextra`, and the warnings flag real bugs such as an unused return value before hardware ever runs.",
            "Performance engineers paste hot functions into Compiler Explorer to check the compiler produced the tight loop they expected.",
        ],
        try_it="Split a tiny program into `main.cpp`, `math.h` and `math.cpp`. Compile with `g++ -c` for each file, then link the object files. Now leave `math.o` out of the link and read the 'undefined reference' error so you recognise it next time.",
    ),
    "cpp-start-first-program": use(
        where=[
            "Competitive programmers add `ios::sync_with_stdio(false)` and use `\"\\n\"` instead of `endl`, which can cut input time on a million-line test from seconds to milliseconds.",
            "A lab assignment that reads a number then a full name with `getline` skips the name; knowing the leftover newline trap fixes it in one line.",
            "Command-line tools print aligned tables with `std::setw` or `std::format` so logs and reports stay readable.",
        ],
        try_it="Write a tool that asks your age with `cin`, then your full name with `getline`, and see the skipped input. Fix it with `cin.ignore`. Then print a neat two-column table of three expenses using `std::setw` and `std::setprecision(2)`.",
    ),
    "cpp-start-types-intro": use(
        where=[
            "Contest problems with sums up to 10^18 fail hidden tests when a total is kept in `int`; switching to `long long` is often the whole fix.",
            "A loop comparing `int i` with `v.size()` warns about signed vs unsigned; interviewers ask why `-1 < v.size()` can be false.",
            "Average calculations in college labs print 2 instead of 2.5 because of integer division until one value is cast to `double`.",
        ],
        try_it="Multiply 100000 by 100000 in an `int` and in a `long long` and print both. Then print `-1 < (unsigned)1` and `7 / 2` versus `7 / 2.0`. Compile with `-Wall -Wextra` and read every warning g++ gives you.",
    ),
    "cpp-basics-operators": use(
        where=[
            "Driver and embedded code tests status bits with `(reg & MASK) == MASK`; missing brackets silently test the wrong thing because `==` binds tighter than `&`.",
            "Code review catches lines like `a[i] = i++`, which modify a variable twice in one expression and behave differently across compilers.",
            "Interview output rounds love `x << 1 + 1` and `1 < x < 3`, which only make sense once you know precedence and conversions.",
        ],
        try_it="Write five one-line expressions from this topic's traps, such as `5 & 4 == 4` and `1 < x < 3` with `x = 10`. Predict each result on paper, run them, and compile with `-Wall` to see which ones g++ warns about.",
    ),
    "cpp-basics-control": use(
        where=[
            "Game input handlers use `switch` on a key code; a missing `break` lets jump fall into crouch, which `[[fallthrough]]` and `-Wimplicit-fallthrough` make visible.",
            "Looping over a vector of big structs by value copies every element; `const auto&` in range-for removes the copies in data processing code.",
            "Contest solutions die on off-by-one loop bounds, so checking the first and last iteration is a habit judges reward.",
        ],
        try_it="Write a small menu program that reads a command letter in a loop and uses `switch` with an initialiser to handle add, list and quit for a to-do list kept in a vector. Leave out one `break`, compile with `-Wimplicit-fallthrough`, and fix it.",
    ),
    "cpp-basics-functions": use(
        where=[
            "Passing a 10,000-element vector by value to a helper in a contest copies it on every call; `const&` removes the copy and the time limit error.",
            "Interviewers show a function returning a reference to a local variable and ask what happens; recognising the dangling return is the expected answer.",
            "Recursive flood fill on a 2000 by 2000 grid in a lab overflows the stack, which pushes you to an explicit stack.",
        ],
        try_it="Write `sum(std::vector<int> v)` and `sum(const std::vector<int>& v)`, call each 1000 times on a vector of a million ints, and time both with `std::chrono`. Then write a recursive function and find the depth where it crashes on your laptop.",
    ),
    "cpp-basics-strings": use(
        where=[
            "Log parsers in backend services split lines with `find` and `substr`, and switch to `string_view` to avoid copying every field.",
            "A `string_view` returned from a function that built a temporary string reads garbage; this dangling view is a common bug in AI-written code.",
            "String problems in interviews, like palindromes and anagrams, need `tolower` and char arithmetic done right, including the signed-char trap.",
        ],
        try_it="Open a text file you own, such as notes or a chat export, read it line by line and count words per line with a `std::istringstream`. Then find the longest word using `string_view` slices, making sure the owning string outlives every view.",
    ),
    "cpp-basics-vector": use(
        where=[
            "Grid problems in contests build `vector<vector<int>> g(n, vector<int>(m))`; getting the initialisation right saves debugging time in a timed round.",
            "Code that keeps a reference to `v[0]` and then calls `push_back` reads freed memory after reallocation; AddressSanitizer catches it at once.",
            "Data loaders call `reserve` before filling a vector with a known count, avoiding repeated reallocations on large files.",
        ],
        try_it="Take a reference to `v[0]`, call `push_back` 100 times, then read the reference. Build with `-fsanitize=address -g` and read the heap-use-after-free report. Then time filling a vector of 10 million ints with and without `reserve`.",
    ),
    "cpp-basics-scope": use(
        where=[
            "A function-local `static` config loader runs once, safely, even if two threads call it first; servers use it for lazy setup.",
            "Large projects hit duplicate symbol link errors from helpers in headers; anonymous namespaces or `static` give them internal linkage.",
            "A missing header guard in a lab project causes redefinition errors once two files include the same header.",
        ],
        try_it="Write a function with a `static int calls` counter and print it each call. Then put a helper function in a header without guards, include it twice, read the error, and fix it with `#pragma once` and an anonymous namespace.",
    ),
    "cpp-basics-enums": use(
        where=[
            "Robot controllers track modes like Idle, Moving and Fault with `enum class`, so a mode cannot be mixed up with a plain sensor reading.",
            "Game engines pack permissions or render flags into one integer with power-of-two enum values and bit operations.",
            "Replacing `#define MAX 100` with `constexpr int` gives a typed constant the debugger can show, which code reviewers ask for.",
        ],
        try_it="Model a traffic light as `enum class Light : uint8_t` with a `next()` function and a `to_string` switch. Then define file permission flags Read, Write, Exec as powers of two and print which flags a value like 5 has.",
    ),
    "cpp-basics-numbers": use(
        where=[
            "Billing and wallet code stores money as integer paise, not `double`, because 0.1 + 0.2 is not exactly 0.3.",
            "Contest problems need modulo with negative numbers; `((a % m) + m) % m` keeps answers non-negative where plain `%` fails a hidden test.",
            "Sensor code checks `std::isnan` and compares floats with a tolerance, since a single NaN can poison an entire control loop.",
        ],
        try_it="Add 0.1 ten times in a `double`, compare with 1.0 using `==` and then with a tolerance. Print `int64_t` max from `std::numeric_limits`, print a `uint8_t` with value 65 and see it show as a letter, and compute `-7 % 3`.",
    ),
    "cpp-basics-bits": use(
        where=[
            "Subset problems in contests and interviews enumerate all subsets of up to 20 items with a bitmask loop from 0 to `(1 << n) - 1`.",
            "Chess engines store a board as 64-bit bitboards and count pieces with `popcount` in one instruction.",
            "Network and file-format code reads flag bits from headers with masks and shifts, using unsigned types to avoid sign surprises.",
        ],
        try_it="List every subset of five things you need to pack for a trip, with a bitmask loop. Then use `std::popcount` and `std::countr_zero` from `<bit>` on a few numbers and check `n & (n - 1)` to detect powers of two.",
    ),
    "cpp-basics-files": use(
        where=[
            "Config loaders in tools and games read key=value lines from a file and must check that the file opened before trusting any value.",
            "Lab programs written as `while (!f.eof())` process the last line twice; looping on `getline` fixes it.",
            "Contest setups use `freopen` or redirects to read test input from a file while debugging locally.",
        ],
        try_it="Export a CSV you own, like a bank statement or a sheet of marks, read it with `ifstream` and `getline`, and print the row count and the sum of one numeric column. Write the result to a new file with `ofstream`.",
    ),
    "cpp-mem-stack-heap": use(
        where=[
            "Declaring `int grid[5000][5000]` inside `main` crashes a contest solution with a stack overflow; moving it to global or heap storage fixes it.",
            "Embedded firmware on a microcontroller with 8 KB of stack avoids deep recursion and large locals because the stack size is fixed.",
            "Interviewers ask stack vs heap and when destructors run; answering with lifetime and reverse destruction order shows real understanding.",
        ],
        try_it="Write a class that prints in its constructor and destructor, create three on the stack in one block and one with `new`, and watch the order. Then declare a huge local array, find the size that crashes on your laptop, and check `ulimit -s` on Linux or WSL.",
    ),
    "cpp-mem-pointers": use(
        where=[
            "C libraries for cameras, sockets and drivers hand you raw pointers and lengths, so you walk buffers with pointer arithmetic up to one-past-the-end.",
            "Plugin and callback systems in older engines store function pointers to call user code on events.",
            "Interviewers probe `const int*` vs `int* const` and what dereferencing an uninitialised pointer does.",
        ],
        try_it="Write a function that takes `const int* begin, const int* end` and returns the max, then call it on an array. Add a callback parameter as a function pointer that decides the comparison, and pass two different functions to it.",
    ),
    "cpp-mem-references": use(
        where=[
            "APIs take `const std::string&` for big inputs and a pointer when 'no object' is a valid answer, which is how library authors signal intent.",
            "A getter returning a reference to a local string crashes a backend service intermittently; reviewers spot it from the signature.",
            "Range-for by value over a vector of records silently edits copies, so a 'mark all as done' loop changes nothing.",
        ],
        try_it="Write a loop that tries to double every number in a vector with `for (auto x : v)`, print the vector, then fix it with `auto&`. Then write a function returning `const std::string&` to a local and compile with `-Wall` to see the warning.",
    ),
    "cpp-mem-dynamic": use(
        where=[
            "Long-running servers leak a little memory on an error path that skips `delete`; after days the process is killed, and LeakSanitizer points at the line.",
            "Mixing `new[]` with `delete` corrupts the heap in old codebases, a bug interviewers ask you to spot on sight.",
            "Game and database code uses placement new to build objects in preallocated memory without a heap call per object.",
        ],
        try_it="Write a small program with one leak, one double free and one use-after-free, each in its own function. Build with `g++ -fsanitize=address -g` and run each, reading which line ASan names. Then rewrite all three with `std::make_unique` and check ASan is silent.",
    ),
    "cpp-mem-arrays-decay": use(
        where=[
            "A helper that uses `sizeof(arr)` inside a function returns 8, the pointer size, not the array size; passing the length or `std::span` fixes it.",
            "Security bugs in C-style code come from `strcpy` and `sprintf` overflowing fixed buffers, which is why reviews flag them.",
            "Image processing stores pixels row-major in one flat array for speed, unlike `vector<vector>`, which scatters rows across the heap.",
        ],
        try_it="Print `sizeof(arr)` in `main` and inside a function the array is passed to. Then rewrite the function to take `std::span<const int>` and print `.size()`. Finally overflow a `char buf[8]` with `strcpy` under `-fsanitize=address` and read the report.",
    ),
    "cpp-mem-const": use(
        where=[
            "Library classes mark getters `const` so users can call them on const references; a missing `const` breaks every caller passing `const T&`.",
            "Caches inside a const lookup function use a `mutable` member, so the logical state stays read-only while memoised results are stored.",
            "Interviewers ask the difference between `const` and `constexpr` and what `const_cast` on a truly const object does.",
        ],
        try_it="Write a `Temperature` class with a getter that is not `const`, then pass the object as `const Temperature&` to a print function and read the compile error. Fix it, add a `mutable` call counter, and print how many times the getter ran.",
    ),
    "cpp-mem-casts": use(
        where=[
            "Network code reading raw packet bytes into a `float` uses `std::bit_cast` or `memcpy` rather than `reinterpret_cast`, which breaks strict aliasing under -O2.",
            "Game entity code uses `dynamic_cast` to check whether a base pointer is really an Enemy before calling enemy logic.",
            "Code reviews replace C-style casts with named casts so each dangerous conversion is easy to search for.",
        ],
        try_it="Use `std::bit_cast<std::uint32_t>(1.0f)` to print the bits of a float in hex, and compare with a `memcpy` version. Then build a small `Shape` hierarchy and use `dynamic_cast` to count how many shapes in a vector are circles.",
    ),
    "cpp-class-basics": use(
        where=[
            "A bank account class keeps the balance private and exposes `deposit` and `withdraw`, so the rule 'balance never goes negative' is checked in one place.",
            "Game code uses plain structs for data like positions and classes for objects with rules, following the default-access difference.",
            "A `static` member counts live objects across a program, which interviewers use to test static vs instance members.",
        ],
        try_it="Write a `Wallet` class for your own monthly budget: private balance, `spend(amount, category)` that refuses overspending, and a `static` count of wallets. Use it for three of your real expenses and print what was refused.",
    ),
    "cpp-class-ctors": use(
        where=[
            "A class that uses member `b` to initialise member `a` reads garbage when `b` is declared later; warnings with `-Wreorder` flag the trap.",
            "Marking single-argument constructors `explicit` stops a function taking `Meters` from silently accepting a plain int in physics code.",
            "Interview output rounds include `Widget w();`, which declares a function, not an object.",
        ],
        try_it="Write a `Date` class with a validating constructor, a delegating default constructor for today's date, and an `explicit` one taking days since 2000. Then reorder the member initialiser list against the declarations, compile with `-Wall`, and read the warning.",
    ),
    "cpp-class-raii": use(
        where=[
            "Servers wrap sockets and file descriptors in RAII classes, so an exception or early return still closes them and the process never runs out of handles.",
            "Multithreaded code uses `std::lock_guard`, so a mutex is unlocked even when the function throws halfway.",
            "Game engines tie GPU buffers and textures to object lifetimes, so leaving a level frees exactly what it used.",
        ],
        try_it="Write a `Timer` class that records `steady_clock::now()` in its constructor and prints elapsed milliseconds in its destructor. Put one at the top of a few of your functions, including one that returns early and one that throws, and check every exit prints.",
    ),
    "cpp-class-rule-of-five": use(
        where=[
            "A class holding a raw `char*` gets a shallow copy by default, so two objects free the same buffer; the rule of three or switching to `std::string` fixes it.",
            "Socket and file handle wrappers delete their copy operations and keep moves, so ownership can be passed but never duplicated.",
            "Interviewers ask you to write copy assignment and check whether you handle self-assignment and exception safety.",
        ],
        try_it="Write a `Buffer` class owning `new char[n]` with only a destructor, copy it, and run under `-fsanitize=address` to see the double free. Fix it with copy-and-swap, then rewrite it with `std::vector<char>` and delete all five special members you wrote.",
    ),
    "cpp-class-operators": use(
        where=[
            "Physics and graphics code overloads `+`, `-` and `*` on a `Vec2` so formulas read like maths in a game loop.",
            "Writing `operator<<` for your types makes logging and debugging output one line instead of printing fields by hand.",
            "Defaulting `operator<=>` in C++20 gives a struct all six comparisons, so it can go straight into `std::sort` or `std::set`.",
        ],
        try_it="Write a `Money` type in paise with `+=`, `+` built from it, `<=>` defaulted and `operator<<` printing rupees. Sort a vector of your last five purchases and print the total.",
    ),
    "cpp-class-destructors": use(
        where=[
            "Deleting a `Derived` through a `Base*` without a virtual destructor skips the derived cleanup, leaking memory in plugin systems.",
            "A destructor that throws during stack unwinding calls `std::terminate`, which is why database and file wrappers never throw from destructors.",
            "Interview output rounds print construction and destruction order across bases and members and expect the exact reverse sequence.",
        ],
        try_it="Build a `Base` with one member and a `Derived` with another, all printing in constructors and destructors. Predict the output, then delete a `Derived` through a `Base*` with and without `virtual ~Base()` under `-fsanitize=address`.",
    ),
    "cpp-class-value-types": use(
        where=[
            "Passing `UserId` and `OrderId` as distinct strong types instead of raw `int` stops a payments function from receiving arguments in the wrong order.",
            "Using a custom struct as a key in `unordered_map` needs a `std::hash` specialisation that agrees with `operator==`.",
            "Geometry and finance code passes small value types by value, which is cheap and avoids aliasing bugs.",
        ],
        try_it="Make a `Point` struct with `==` and a `std::hash` specialisation, store the cells you visit in a small grid walk in an `unordered_set<Point>`, and print how many unique cells were visited. Then add strong `Meters` and `Seconds` types and try mixing them.",
    ),
    "cpp-class-unions-bitfields": use(
        where=[
            "Protocol parsers in networking and robotics map header flags with bit-fields or masks, knowing layout is compiler-specific and not portable.",
            "Interpreters and JSON libraries store 'int or string or list' values in `std::variant` and dispatch with `std::visit`.",
            "Embedded code uses tagged unions to save memory on devices with a few kilobytes of RAM.",
        ],
        try_it="Write a tiny calculator token type as `std::variant<double, char>`, tokenise an expression like `3 + 4 * 2`, and print each token with `std::visit`. Then print `sizeof` a struct with three small bit-fields against one with plain ints.",
    ),
    "cpp-mod-move": use(
        where=[
            "Returning a large `std::vector` of parsed records from a loader function moves it instead of copying millions of elements.",
            "A move constructor without `noexcept` makes `std::vector` copy elements on growth, which profilers show as a surprise hot spot in game asset code.",
            "Interviewers ask what `std::move` actually does and what state a moved-from string is in.",
        ],
        try_it="Write a class that prints on copy and on move, push 10 of them into a vector without `reserve`, and count copies. Then mark the move constructor `noexcept` and run again to see the copies turn into moves.",
    ),
    "cpp-mod-forwarding": use(
        where=[
            "Factory functions like `make_unique` and logging wrappers forward arguments with `std::forward`, so temporaries are moved and named objects are copied.",
            "`emplace_back` builds objects in place inside a vector, saving a temporary in tight loops that build many records.",
            "Template interview questions ask the difference between `T&&` in a template and `std::string&&` in a normal function.",
        ],
        try_it="Write `template <class... Args> Widget make_widget(Args&&... args)` that forwards to a constructor which prints whether it got an lvalue or rvalue string. Call it with a named string and with a temporary, then replace `std::forward` with `std::move` and see what changes.",
    ),
    "cpp-mod-smart-pointers": use(
        where=[
            "Game scene graphs own child nodes with `unique_ptr` and point back to parents with raw pointers or `weak_ptr`, so trees free themselves without cycles.",
            "Caches hand out `shared_ptr` to entries so an item stays alive while any request still uses it.",
            "Interviewers ask how a `shared_ptr` cycle leaks and how `weak_ptr` breaks it.",
        ],
        try_it="Build two `Person` objects that hold `shared_ptr` to each other, print in destructors and see that nothing is printed at exit. Then change one link to `weak_ptr` and confirm both destructors run. Use `std::make_unique` for a third owner-only object.",
    ),
    "cpp-mod-lambdas": use(
        where=[
            "Sorting a list of students by marks then name uses a lambda comparator passed straight to `std::sort`.",
            "GUI and network callbacks that capture a local by reference crash later when the local is gone; capturing by value or `shared_ptr` fixes it.",
            "Hot paths in trading code take callbacks as template parameters rather than `std::function` to avoid indirect calls and allocations.",
        ],
        try_it="Load a list of your expenses into a vector of structs and use lambdas with `std::sort`, `std::count_if` and `std::accumulate` to sort by amount, count items over 500 and total one category. Then write a lambda with an init capture that counts its own calls.",
    ),
    "cpp-mod-auto": use(
        where=[
            "Writing `auto it = m.find(key)` instead of the full iterator type keeps STL-heavy code readable in contests.",
            "A loop with `for (auto x : records)` edits copies; `auto&` is the fix reviewers ask for in data processing code.",
            "Structured bindings like `for (auto& [name, score] : scores)` make map loops clear in backend code.",
        ],
        try_it="Fill a `std::map<std::string, int>` with your weekly screen time per app, loop with structured bindings, and increase each value by 10 percent. First do it with `auto [k, v]`, see nothing change, then fix it with `auto&`.",
    ),
    "cpp-mod-vocabulary": use(
        where=[
            "A config lookup returns `std::optional<int>` instead of -1, so 'not set' cannot be mistaken for a real value.",
            "Parsers return `std::expected<Value, Error>` so callers must handle the failure, not silently continue with garbage.",
            "Event systems in games store different event kinds in a `std::variant` and handle them with `std::visit`.",
        ],
        try_it="Write `std::optional<int> parse_age(std::string_view)` that rejects non-numbers and values above 150, and test it on five inputs you type. Then return a `std::pair` of min and max from a vector and unpack it with structured bindings.",
    ),
    "cpp-mod-ranges": use(
        where=[
            "Data pipelines filter and transform a list lazily with `views::filter | views::transform`, avoiding temporary vectors.",
            "Functions that take `std::span<const float>` accept a vector, an array or part of a buffer, which sensor and audio code relies on.",
            "Sorting structs by one field with `std::ranges::sort(v, {}, &Item::price)` uses projections instead of a custom comparator.",
        ],
        try_it="Put your last ten purchase amounts in a vector, then with one pipe chain take the ones over 200, convert them to rupees with tax added, and print the first three. Sort by a field with a projection, and write a function taking `std::span`.",
    ),
    "cpp-mod-init": use(
        where=[
            "Code that writes `std::vector<int> v{10, 0}` gets two elements, not ten zeros, which causes subtle sizing bugs in grid code.",
            "Brace initialisation catches narrowing like `int x{3.7}` at compile time, so a lost fraction in pricing code is caught early.",
            "Interview output rounds ask what `auto x{1}` and `auto x = {1}` deduce.",
        ],
        try_it="Print the size and contents of `std::vector<int>(3, 1)`, `std::vector<int>{3, 1}` and `std::string(3, 'a')`. Then try `int x{3.7};` and read the error. Write down which form you will use for each case from now on.",
    ),
    "cpp-mod-utilities": use(
        where=[
            "Benchmarks and game loops time frames with `steady_clock`, because `system_clock` can jump when the system time changes.",
            "Simulations and tests seed `mt19937` with a fixed value so a failing run can be repeated exactly.",
            "Build and cleanup tools walk folders with `std::filesystem` to find large or duplicate files.",
        ],
        try_it="Write a tool with `std::filesystem::recursive_directory_iterator` that lists the ten largest files in your Downloads folder, timed with `steady_clock`. Then add a random 'pick one file to review' using `mt19937` and `uniform_int_distribution`.",
    ),
    "cpp-tpl-basics": use(
        where=[
            "A generic `clamp` or `Matrix<T>` in a maths library works for float, double and int without copy-pasting code.",
            "Putting a template definition in a `.cpp` file causes 'undefined reference' at link time, a classic lab project error.",
            "Reading long template errors from the 'required from here' line saves time when STL code fails to compile.",
        ],
        try_it="Write `template <class T> class Stats` that collects values and returns mean, min and max. Use it with your daily step counts as `int` and your sleep hours as `double`. Then move the definition to a `.cpp` file and read the link error.",
    ),
    "cpp-tpl-specialisation": use(
        where=[
            "Serialisation libraries specialise a `Serializer<T>` for strings or custom types while keeping one generic version for numbers.",
            "Making your own type work in `unordered_map` means specialising `std::hash`, a standard customisation point.",
            "Interviewers ask why `std::vector<bool>` is unusual and why you cannot take a `bool*` to its elements.",
        ],
        try_it="Write `template <class T> struct TypeName` returning \"unknown\", then specialise it for `int`, `double` and `std::string`, and print names for several variables. Then try `bool* p = &vb[0]` on a `std::vector<bool>` and read the error.",
    ),
    "cpp-tpl-variadic": use(
        where=[
            "Logging libraries take any number of mixed arguments with a variadic template, checked at compile time, unlike `printf` format strings.",
            "`emplace_back` and `make_unique` forward a whole pack of constructor arguments, which you need to understand to write your own factories.",
            "Event systems in games store and invoke callbacks with arbitrary argument lists.",
        ],
        try_it="Write `log(args...)` using a fold expression over `<<` that prints all arguments separated by spaces, and use it in a small program of yours. Add `sum(args...)` with a fold and an init value, and print `sizeof...(args)`.",
    ),
    "cpp-tpl-traits": use(
        where=[
            "Serialisation code chooses a fast `memcpy` path only for trivially copyable types, using `std::is_trivially_copyable_v` in an `if constexpr`.",
            "Generic maths functions reject strings at compile time with `std::is_arithmetic_v`, giving clear errors instead of strange runtime results.",
            "Library code detects whether a type has a `.size()` member with the `void_t` idiom.",
        ],
        try_it="Write `to_text(const T& x)` that uses `if constexpr` with `std::is_integral_v`, `std::is_floating_point_v` and `std::is_same_v<T, std::string>` to format each case differently. Call it on values from your own data, then add a `static_assert` for unsupported types.",
    ),
    "cpp-tpl-concepts": use(
        where=[
            "Maths libraries constrain templates with `std::floating_point` so passing an int gives a one-line error at the call site.",
            "Algorithms written for `std::ranges::random_access_range` reject `std::list` before compiling deep inside the body.",
            "Overloading by concept picks a faster path for contiguous ranges and a general one for everything else.",
        ],
        try_it="Write a concept `Numeric` with `std::integral || std::floating_point`, then `average(const std::vector<T>&)` constrained by it. Call it with a vector of strings, read the error, and compare it with the error from an unconstrained version.",
    ),
    "cpp-tpl-constexpr": use(
        where=[
            "Embedded firmware builds CRC or sine lookup tables at compile time with `constexpr`, so they live in flash and cost nothing at startup.",
            "Trading systems precompute price-to-index tables at compile time to remove work from the hot path.",
            "`static_assert` checks a protocol struct size at compile time, so a wrong layout fails the build instead of the network.",
        ],
        try_it="Write a `constexpr` function that builds a `std::array` of the first 20 squares or a CRC table, and check two entries with `static_assert`. Then write a `consteval` function and try calling it with a runtime value read from `cin`.",
    ),
    "cpp-tpl-crtp": use(
        where=[
            "Low-latency feed handlers use CRTP so the base calls the derived `on_trade` hook directly, letting the compiler inline it with no virtual call.",
            "Adding comparison or counting behaviour to many classes through a CRTP mixin avoids repeating the same code.",
            "Interviewers at quant firms ask for static vs dynamic polymorphism and the trade-off of no common base type.",
        ],
        try_it="Write a `Shape` hierarchy twice: once with virtual `area()` and once with CRTP. Fill a vector of a million squares for each, sum the areas, and time both with `-O2`. Note the difference and whether a mixed container is still possible.",
    ),
    "cpp-stl-vector-internals": use(
        where=[
            "Game code that stores pointers to vector elements breaks after a `push_back` reallocates; using indices or `reserve` up front avoids it.",
            "Removing all expired orders with a loop of `erase` is O(n^2); `std::erase_if` does it in one pass in trading and server code.",
            "Interviewers ask why `push_back` is amortised O(1) and what happens to capacity after `clear`.",
        ],
        try_it="Push 100 ints into a vector and print `size` and `capacity` each time capacity changes, to see the growth factor of your compiler. Then remove all odd numbers from a million-element vector with a naive erase loop and with `std::erase_if`, and time both.",
    ),
    "cpp-stl-sequence": use(
        where=[
            "A sliding-window maximum in contests uses `std::deque` for O(1) pushes and pops at both ends.",
            "An LRU cache moves a node to the front with `list::splice` in O(1) without invalidating iterators held in a map.",
            "Embedded code uses `std::array` for fixed buffers so nothing touches the heap.",
        ],
        try_it="Insert one million ints at the back of a `vector`, `deque` and `list`, then sum each, timing both steps. Then use `list::splice` to move an element from the middle to the front and check that an iterator to it still works.",
    ),
    "cpp-stl-associative": use(
        where=[
            "An order book keeps price levels in a `std::map` so the best bid is the first or last element and iteration is in price order.",
            "Contest problems asking for the smallest value at least x use `set::lower_bound`, which is O(log n), unlike `std::lower_bound` on a set.",
            "Checking `m[key]` in read-only code silently inserts empty entries; `find` or `contains` avoids it.",
        ],
        try_it="Load dates and amounts from your bank statement or a sheet you keep into a `std::map<std::string, int>` keyed by date, then use `lower_bound` and `upper_bound` to total spending between two dates you choose. Print entries in order.",
    ),
    "cpp-stl-unordered": use(
        where=[
            "Counting word or error frequencies across a large log uses `unordered_map` for average O(1) updates.",
            "Codeforces hacks target `unordered_map` with anti-hash tests; a splitmix64 hash with a random seed keeps the solution fast.",
            "Using a pair as a key needs a custom hash, a common stumbling point in grid and graph problems.",
        ],
        try_it="Count word frequencies in a long text file you own using `unordered_map`, then print the top ten. Time it against `std::map`, and add `reserve` to see if it gets faster. Then key a map by `std::pair<int,int>` with your own hash.",
    ),
    "cpp-stl-adapters": use(
        where=[
            "Dijkstra's shortest path uses a min-heap `priority_queue` with `greater<>` and skips stale entries, the lazy deletion trick.",
            "Task schedulers pop the most urgent job from a `priority_queue` with a custom comparator on deadline.",
            "Bracket matching and undo features use `std::stack`; interviewers check you know `pop` returns nothing.",
        ],
        try_it="List your tasks for this week with a priority and a deadline, put them in a `priority_queue` with a comparator struct, and pop them in order. Then write a bracket checker with `std::stack` and run it on a few lines of your own code.",
    ),
    "cpp-stl-iterators": use(
        where=[
            "Erasing from a vector while looping with an iterator skips elements or crashes unless you use the iterator `erase` returns.",
            "`std::advance` on a `list` is O(n), which explains a slow loop in code that assumed random access.",
            "Reading numbers from a file straight into a vector with `istream_iterator` keeps small tools short.",
        ],
        try_it="Read all numbers from a file you create with `std::istream_iterator<int>` into a vector, then remove the negatives with an iterator loop using the return value of `erase`. Build with `-D_GLIBCXX_DEBUG` and break the loop on purpose to see the check fire.",
    ),
    "cpp-stl-algorithms": use(
        where=[
            "Finding the median of a million latencies uses `nth_element` in O(n) instead of a full sort.",
            "`std::accumulate(v.begin(), v.end(), 0)` on `long long` values overflows because the init is `int`; using `0LL` is a classic contest fix.",
            "Binary search on the answer in contests uses `partition_point` or `lower_bound` instead of a hand-written loop.",
        ],
        try_it="Put a month of your daily expenses or step counts in a vector, then use `sort`, `nth_element` for the median, `accumulate` with `0LL` for the total, `max_element` and `count_if` for days above a limit. Print each answer.",
    ),
    "cpp-stl-strings-streams": use(
        where=[
            "Parsing large CSV or market data files with `std::from_chars` is much faster than `stoi` and does not throw on bad input.",
            "`\"Total: \" + 5` compiles but points into the string literal; reviewers catch it in logging code.",
            "`std::format` builds aligned report lines in C++20 tools without stream state flags.",
        ],
        try_it="Read a CSV you exported, such as transactions, parse each amount with `std::from_chars`, and print a summary with `std::format`. Time parsing with `stoi` against `from_chars` on a file of a million numbers you generate.",
    ),
    "cpp-stl-choosing": use(
        where=[
            "A leaderboard needs ordered ranks, so a `std::map` or sorted vector beats `unordered_map` despite slower lookups.",
            "Read-mostly config tables load once into a sorted vector and use binary search, which is faster and smaller than a map.",
            "System design rounds ask which container you would use for an LRU, an order book or a sliding window, and why.",
        ],
        try_it="Store a million random keys in a `std::map`, an `unordered_map` and a sorted `vector`, then look up 100,000 keys in each and time them. Write down which you would use for your own project and why.",
    ),
    "cpp-oop-inheritance": use(
        where=[
            "A game's `Enemy` base holds health and position while `Archer` and `Knight` add behaviour, passing values to the base in the initialiser list.",
            "A `Car` that inherits from `Engine` is a design smell; reviewers ask for composition because a car has an engine.",
            "A derived method with the same name hides all base overloads, causing surprising compile errors fixed by `using Base::f;`.",
        ],
        try_it="Model three kinds of accounts you know, like savings, current and wallet, with a base class holding the balance and derived classes adding rules. Print constructor and destructor order, then add a same-named method in a derived class and see the hiding error.",
    ),
    "cpp-oop-virtual": use(
        where=[
            "Plugin systems call `process()` on a base pointer and the vtable sends it to each plugin's own version.",
            "A virtual call inside a constructor runs the base version, a bug that bites when setup code calls an overridable hook.",
            "Low-latency code marks classes `final` so the compiler can devirtualise and inline calls.",
        ],
        try_it="Write an abstract `Notifier` with pure virtual `send` and two implementations that print differently, then call through a `std::vector<std::unique_ptr<Notifier>>`. Add `override` to a misspelled method to see the compile error, and call a virtual from a constructor to watch which version runs.",
    ),
    "cpp-oop-slicing": use(
        where=[
            "Storing shapes as `std::vector<Shape>` slices off the derived parts, so every shape draws as the base; `vector<unique_ptr<Shape>>` fixes it.",
            "Catching exceptions by value slices custom exception types, losing their extra details in error logs.",
            "Editors and games use a virtual `clone()` to copy polymorphic objects for undo or duplicate features.",
        ],
        try_it="Put a `Circle` and a `Square` into a `std::vector<Shape>` and print their names through a virtual, then into a `std::vector<std::unique_ptr<Shape>>`. Add a virtual `clone()` and duplicate the second container.",
    ),
    "cpp-oop-multiple": use(
        where=[
            "A class implementing both `Drawable` and `Serializable` interfaces uses multiple inheritance from pure abstract bases without the diamond trouble.",
            "Old GUI frameworks built diamond hierarchies and needed virtual base classes to avoid two copies of a shared base.",
            "Interviewers ask what the diamond problem is and how virtual inheritance changes construction order.",
        ],
        try_it="Build a diamond: `Device`, then `Printer` and `Scanner`, then `Copier`. Print `sizeof` and a counter in `Device`'s constructor to see two copies, then make the inheritance virtual and check there is one. Try calling a shared method to see the ambiguity error first.",
    ),
    "cpp-oop-patterns": use(
        where=[
            "A pricing engine swaps calculation rules at runtime with the strategy pattern, keeping each rule testable on its own.",
            "Libraries use pimpl so changing private members does not force every user to recompile.",
            "Low-level design rounds ask for factory and observer in C++, with ownership expressed through smart pointers.",
        ],
        try_it="Write a tiny event system for a habit tracker: observers that print, log to a file and count streaks, registered with a subject. Then add a strategy for how points are awarded and swap it at runtime.",
    ),
    "cpp-err-exceptions": use(
        where=[
            "A config loader throws `std::runtime_error` with the file name on a missing key, and `main` catches by const reference to print it cleanly.",
            "Handlers ordered base-first catch everything in the base block, so a specific network error never reaches its own handler.",
            "Services wrap thread entry points in try/catch because an uncaught exception there calls `std::terminate`.",
        ],
        try_it="Write a function that reads a number from a file you name, throwing a custom exception derived from `std::runtime_error` for a missing file and another for bad text. Catch them in the right order in `main` and print clear messages for each case.",
    ),
    "cpp-err-safety": use(
        where=[
            "A settings update applies changes to a copy and swaps only on success, so a failure mid-way never leaves half-updated settings.",
            "Marking move constructors `noexcept` lets `std::vector` move elements on growth instead of copying them.",
            "Interviewers ask for the basic vs strong guarantee and which one your copy assignment gives.",
        ],
        try_it="Write a class with a `std::vector` member and an `update` that can throw halfway. Show the object is left broken, then rewrite it with copy-and-swap and show it is unchanged after a throw. Print `noexcept(...)` for your move constructor.",
    ),
    "cpp-err-alternatives": use(
        where=[
            "Game engines and embedded code build with `-fno-exceptions`, so functions return error codes or `expected` values instead.",
            "`std::from_chars` reports failure through an error code, which high-volume parsers prefer to catching exceptions.",
            "`[[nodiscard]]` on a function returning a status makes the compiler warn when a caller ignores a failed write.",
        ],
        try_it="Write a `parse_amount` function three ways: throwing, returning `std::optional`, and returning `std::expected` with an error enum (or a struct if your compiler lacks C++23). Use each on five strings you type and decide which you prefer in your own tools.",
    ),
    "cpp-conc-threads": use(
        where=[
            "A photo resizer splits a folder across threads, one per core from `hardware_concurrency`, cutting a ten-minute job to a few minutes.",
            "Forgetting to join a `std::thread` crashes the program at exit with `std::terminate`; `std::jthread` joins itself.",
            "Passing a reference to a thread needs `std::ref`, a detail interviewers check when you write a quick parallel sum.",
        ],
        try_it="Sum a vector of 100 million numbers in one thread and then split across `std::thread::hardware_concurrency()` threads, each writing its own partial sum. Time both with `steady_clock`. Then remove a `join` and watch the terminate message.",
    ),
    "cpp-conc-mutex": use(
        where=[
            "Two threads updating a shared counter lose increments without a mutex, and ThreadSanitizer reports the data race.",
            "Transferring money between two accounts locks both with `std::scoped_lock` so opposite transfers never deadlock.",
            "Read-heavy caches use `shared_mutex` so many readers proceed while a writer waits.",
        ],
        try_it="Increment a shared `int` from four threads a million times each, print the result and run with `-fsanitize=thread`. Fix it with `std::mutex` and `lock_guard`. Then write a two-account transfer that deadlocks with nested locks, and fix it with `std::scoped_lock`.",
    ),
    "cpp-conc-condvar": use(
        where=[
            "A download manager feeds URLs to worker threads through a bounded queue, with condition variables so workers sleep instead of spinning.",
            "Waiting with `cv.wait(lock, pred)` handles spurious wakeups that break a plain `wait` in production servers.",
            "Interviewers ask you to write a producer-consumer queue with clean shutdown on a whiteboard.",
        ],
        try_it="Write a bounded queue with a mutex and two condition variables, one producer thread that reads lines from a text file you own, and two consumers that count words. Add a shutdown flag so all threads exit cleanly, and check with `-fsanitize=thread`.",
    ),
    "cpp-conc-atomics": use(
        where=[
            "Metrics counters in servers use `std::atomic<uint64_t>` with relaxed ordering, cheap enough to bump on every request.",
            "Two atomic counters on the same cache line slow each other down through false sharing; `alignas(64)` separates them.",
            "Quant interviews ask what acquire and release guarantee and how a CAS loop can suffer from ABA.",
        ],
        try_it="Have four threads increment four counters in a plain array of `std::atomic<long>` 50 million times each, then put each counter in an `alignas(64)` struct and repeat. Time both runs and see the false sharing cost on your laptop.",
    ),
    "cpp-conc-patterns": use(
        where=[
            "Image and build tools submit thousands of small tasks to a fixed thread pool instead of starting a thread per task.",
            "A pool deadlocks when tasks wait on other tasks in the same pool, a starvation bug seen in real services.",
            "`std::sort(std::execution::par, ...)` parallelises large sorts with one argument in data processing code.",
        ],
        try_it="Write a small thread pool whose `submit` returns a `std::future`, and use it to hash or count lines in every file of a folder you own. Compare the time with a single-threaded loop, and try `std::execution::par` on a big sort.",
    ),
    "cpp-conc-coroutines": use(
        where=[
            "Network servers built on asio handle thousands of connections on one thread, each request written as a straight-line coroutine.",
            "Generators produce values lazily, such as lines from a huge file, without loading everything into memory.",
            "A coroutine that takes a reference parameter dangles once it suspends and the caller's object is gone, a frequent review finding.",
        ],
        try_it="Write a hand-made generator coroutine with `co_yield` that yields Fibonacci numbers, or use `std::generator` if your compiler has C++23. Then make a generator that yields lines of a file you own and print the first five, using `-std=c++20`.",
    ),
    "cpp-int-ub": use(
        where=[
            "A signed overflow check like `if (x + 1 < x)` is deleted by the optimiser at -O2, so the guard in billing code never fires.",
            "Code that 'works on my machine' crashes on the judge or in production because of an uninitialised read; UBSan and ASan expose it.",
            "Interviewers ask what undefined behaviour is and why compilers may assume it never happens.",
        ],
        try_it="Write a function with an overflow check `x + 1 < x` for `int`, compile at `-O0` and `-O2`, and compare results for `INT_MAX`. Then run three small UB snippets, overflow, out-of-bounds and a null dereference, under `-fsanitize=undefined,address`.",
    ),
    "cpp-int-layout": use(
        where=[
            "Reordering struct members from largest to smallest shrinks a million-element particle array in a game, so more fits in cache.",
            "Binary file and network formats need fixed layout and known endianness, so code checks `std::endian` and `static_assert(sizeof(...))`.",
            "Lock-free code aligns hot counters with `alignas(64)` to give each its own cache line.",
        ],
        try_it="Write a struct with `char, double, char, int` members, print `sizeof` and `alignof`, then reorder the members and print again. Use `offsetof` to see the padding, and check your machine's `std::endian::native`.",
    ),
    "cpp-int-linkage": use(
        where=[
            "Two files defining the same global helper produce 'multiple definition' link errors; `inline` or an unnamed namespace fixes it.",
            "Calling a C library from C++ needs `extern \"C\"` so the linker finds unmangled names.",
            "Globals in different files that depend on each other at startup hit the static initialisation order fiasco; a function-local static fixes it.",
        ],
        try_it="Create two `.cpp` files that each define `int counter = 0;`, link them and read the error. Fix it with `inline` in a header. Then run `nm -C` on an object file to see mangled names, and add an `extern \"C\"` function to compare.",
    ),
    "cpp-int-elision": use(
        where=[
            "Returning a big result object from a factory builds it directly in the caller's space with no copy, so returning by value is fine in hot code.",
            "Writing `return std::move(local);` blocks NRVO and adds a move, a pessimisation code reviewers remove.",
            "Interview output rounds count how many times a copy constructor runs when returning objects.",
        ],
        try_it="Write a noisy class that prints on construction, copy and move. Return it from functions written four ways: a prvalue, a named local, `return std::move(local)`, and a choice between two locals. Predict the output, then run and compare.",
    ),
    "cpp-int-modules": use(
        where=[
            "Large codebases spend most build time re-parsing the same headers; modules parse them once and cut rebuild time.",
            "A macro defined in one header leaks into every file that includes it, while modules keep macros contained.",
            "Teams today speed up builds with precompiled headers and ccache while compiler support for modules matures.",
        ],
        try_it="Time compiling a file that includes `<iostream>`, `<vector>`, `<map>` and `<algorithm>` ten times. Then create a precompiled header for them with g++ and time again. If your compiler supports it, write a tiny module with `export` and `import` it.",
    ),
    "cpp-int-lookup": use(
        where=[
            "Writing `using std::swap; swap(a, b);` lets ADL find a faster custom swap for your type in generic code.",
            "A template base class member is invisible without `this->`, a two-phase lookup error that surprises many students.",
            "Overload resolution picks an unexpected function when an int argument matches both a long and a double version.",
        ],
        try_it="Define a type in your own namespace with a custom `swap` that prints, then call `swap` the ADL way and the `std::swap` way. Write a template class that derives from a template base and use a base member without `this->` to see the error.",
    ),
    "cpp-perf-cache": use(
        where=[
            "Game engines store particle positions as structs of arrays, so a loop updating x values reads contiguous memory.",
            "Iterating a 2D array column by column instead of row by row can be several times slower in image processing.",
            "A linked list of a million nodes loses to a vector for summing because each node is a cache miss.",
        ],
        try_it="Sum a 4000 by 4000 array row by row and then column by column, and time both with `-O2`. Then sum a million ints in a `vector` and in a `std::list`. Write down how many times slower the cache-unfriendly versions are on your laptop.",
    ),
    "cpp-perf-alloc": use(
        where=[
            "Trading systems allocate all order objects at startup from a pool so the hot path never calls `new`.",
            "Parsers and compilers use an arena that frees everything at once when a request or file is done.",
            "`std::pmr::monotonic_buffer_resource` on a stack buffer lets a short-lived vector avoid the heap entirely.",
        ],
        try_it="Allocate and free a million small objects with `new` and `delete`, then with a simple free-list pool you write, and time both. Then build a `std::pmr::vector<int>` on a `monotonic_buffer_resource` over a stack array and compare.",
    ),
    "cpp-perf-tools": use(
        where=[
            "A slow export feature is traced with `perf` and a flame graph to the one function that takes most of the time.",
            "A micro-benchmark shows 0 nanoseconds because the optimiser deleted the loop; `DoNotOptimize` keeps it honest.",
            "CI runs tests under ASan and UBSan to catch memory bugs before release.",
        ],
        try_it="Take a slow-ish program of yours, compile with `-O2 -g`, and profile it with `perf record` and `perf report` on Linux or WSL, or gprof with `-pg`. Find the top function, change it, and measure again with the median of five runs.",
    ),
    "cpp-perf-simd": use(
        where=[
            "Audio and image filters process 8 floats at once with AVX2, making a blur or volume change several times faster.",
            "A loop does not vectorise because two pointers might alias; restructuring it lets the compiler use SIMD.",
            "ML inference runtimes use intrinsics with runtime dispatch to pick the best instruction set on each CPU.",
        ],
        try_it="Write a loop adding two float arrays of 10 million elements and compile with `-O3 -fopt-info-vec` to see if it vectorises. Time `-O2` against `-O3 -march=native`, then add a loop-carried dependency and see vectorisation fail.",
    ),
    "cpp-perf-inlining": use(
        where=[
            "Marking an error-handling function `[[gnu::cold]]` or the branch `[[unlikely]]` keeps the hot path compact in parsers.",
            "Profile-guided optimisation speeds up compilers and browsers by laying out code by real usage.",
            "`-ffast-math` speeds up a physics loop but can change results with NaN checks, which teams must test.",
        ],
        try_it="Build a small program of yours with plain `-O2`, then with `-flto`, then with `-fprofile-generate`, run it, rebuild with `-fprofile-use`, and time all three. Note which change helped and by how much.",
    ),
    "cpp-ll-principles": use(
        where=[
            "A trading gateway with a 5 microsecond average but a 2 millisecond p99.9 loses money on its busiest moments, so firms track tail latency with histograms.",
            "Moving logging, allocation and locks off the hot path is the first fix when a market data handler shows jitter.",
            "Robot control loops warm caches and avoid system calls so each cycle finishes in a predictable time.",
        ],
        try_it="Time 100,000 calls of a small function of yours with `steady_clock`, store each duration, and print p50, p99, p99.9 and max instead of the average. Then add a `new` or `cout` inside the function and see which percentiles move.",
    ),
    "cpp-ll-queues": use(
        where=[
            "Market data handlers pass messages from the network thread to the strategy thread through an SPSC ring buffer with no locks.",
            "Audio apps move samples from a capture thread to a processing thread with a lock-free ring, since a lock could cause audible glitches.",
            "HFT interviews ask you to write an SPSC queue and explain release on publish and acquire on read.",
        ],
        try_it="Write an SPSC ring buffer with power-of-two capacity, atomic head and tail, and `alignas(64)` on each index. Pass 10 million ints from one thread to another, check the sum, run under `-fsanitize=thread`, and compare its speed with a mutex-protected `std::queue`.",
    ),
    "cpp-ll-systems": use(
        where=[
            "Trading servers pin the strategy thread to an isolated core so the scheduler never moves it and caches stay warm.",
            "On two-socket servers, memory allocated on the far NUMA node adds latency, so firms allocate where the thread runs.",
            "Logging in low-latency systems writes binary records to a queue, and a background thread formats them later.",
        ],
        try_it="On Linux or WSL, run a busy loop timing benchmark of yours normally and then under `taskset -c 2`, recording p99 latency each time. Then check `nproc` and `lscpu` to see your cores, hyperthreads and NUMA nodes.",
    ),
    "cpp-ll-orderbook": use(
        where=[
            "Exchanges and trading firms match orders with price-time priority, keeping a FIFO of orders at each price level.",
            "Storing prices as integer ticks avoids floating point errors when comparing bids and asks.",
            "Quant interviews ask you to code add, cancel and match, and to justify the container for price levels.",
        ],
        try_it="Write a mini order book with `std::map` for bids and asks, a `std::deque` per level and an `unordered_map` from order id to its location. Feed it 20 orders you make up, including cancels and crossing orders, and print trades and the best bid and ask.",
    ),
    "cpp-ll-networking": use(
        where=[
            "Exchanges send market data over UDP multicast, and handlers track sequence numbers to detect and recover from gaps.",
            "Order entry over TCP sets `TCP_NODELAY` so small orders are not delayed by Nagle's algorithm.",
            "Chat and game servers use non-blocking sockets with epoll to serve thousands of clients from one thread.",
        ],
        try_it="On Linux or WSL, write a TCP echo server with `socket`, `bind`, `listen` and `accept`, then make it non-blocking with epoll so two terminals running `nc localhost 9000` can chat with it at once. Set `TCP_NODELAY` on accepted sockets.",
    ),
    "cpp-tool-cmake": use(
        where=[
            "Open-source C++ projects ship a `CMakeLists.txt`, so knowing targets and `target_link_libraries` is what lets you build and contribute.",
            "Release builds without `NDEBUG` keep asserts and run slower; a wrong `CMAKE_BUILD_TYPE` is a common surprise.",
            "Editors like VS Code and clangd need `compile_commands.json` for correct autocomplete and errors.",
        ],
        try_it="Turn one of your multi-file C++ programs into a CMake project with a library target and an executable target that links it. Build Debug and Release, export `compile_commands.json`, and open the folder in your editor to check autocomplete works.",
    ),
    "cpp-tool-debug": use(
        where=[
            "A server crashes overnight; loading the core dump in gdb shows the backtrace and the bad pointer without reproducing the crash.",
            "A watchpoint on a variable finds which line silently corrupts it in a large game codebase.",
            "Debugging Release builds shows `<optimized out>`, so teams use RelWithDebInfo or `-Og` for debuggable speed.",
        ],
        try_it="Write a program that crashes by dereferencing a bad pointer deep in a call chain, build with `-g`, and run it under `gdb` to get `bt` and `info locals`. On Linux or WSL, enable core dumps with `ulimit -c unlimited` and open the core file.",
    ),
    "cpp-tool-testing": use(
        where=[
            "Teams add GoogleTest or Catch2 tests to CI so a change that breaks a parser fails before merge.",
            "Fuzzing a file parser with libFuzzer and ASan finds crashes on inputs no human would write.",
            "clang-tidy in CI flags bugs like use-after-move and missing `override` automatically on every pull request.",
        ],
        try_it="Add Catch2 or GoogleTest to one of your programs and write five tests for a function, including edge cases like empty input and overflow. Then run `clang-tidy` on the file and fix one real warning it reports.",
    ),
    "cpp-tool-guidelines": use(
        where=[
            "Code reviews at companies follow rules like no naked `new`, raw pointers do not own and const by default to keep large codebases safe.",
            "AI-generated C++ often has dangling `string_view`s and iterator invalidation, which a short review checklist catches before merge.",
            "Modernising old code safely means tests first and one kind of change per commit, using clang-tidy modernize fixes.",
        ],
        try_it="Ask an AI tool for a small C++ class managing a list of tasks, then review it against this topic's checklist: ownership, lifetimes, const, errors. Note every issue you find, then confirm any memory bugs with `-fsanitize=address` and fix them.",
    ),
    "cpp-iv-rapid-fire": use(
        where=[
            "First rounds at product companies fire 15 quick questions in ten minutes, like pointer vs reference, and expect a one-line answer each.",
            "Campus placement tests include C++ theory MCQs on `static`, `const` and virtual destructors.",
            "A clear one-line answer followed by one example signals depth and saves time for harder questions.",
        ],
        try_it="Write the topic's ten questions on cards or in a note, set a two-minute timer, and answer each out loud in one sentence plus one example. Record yourself on your phone, listen back, and rewrite any answer that took more than 20 seconds.",
    ),
    "cpp-iv-implement": use(
        where=[
            "Systems and quant interviews ask you to write a minimal vector or `unique_ptr` and then probe growth, moves and exception safety.",
            "Writing your own `shared_ptr` shows you understand atomic reference counts and the control block.",
            "Interviewers test your implementation with self-assignment and aliasing cases, so testing them yourself matters.",
        ],
        try_it="Implement a minimal `Vec<T>` with raw storage, placement new, geometric growth and `push_back`, in 40 minutes. Test it with a counting type that tracks constructions and destructions, and run the tests under `-fsanitize=address` to confirm no leaks.",
    ),
    "cpp-iv-design": use(
        where=[
            "LRU cache is one of the most asked design questions; using `std::list` with `splice` and an `unordered_map` gives O(1) get and put.",
            "A thread-safe bounded queue with shutdown is asked at systems and trading firms to test condition variables.",
            "A rate limiter with an injected clock is easy to test, which interviewers reward when they ask about testing.",
        ],
        try_it="Implement an LRU cache with capacity 3 using `std::list` and `std::unordered_map`, and use it to cache your five most recent searches typed from the keyboard. Print the cache after each one, then add a token bucket rate limiter with an injected clock.",
    ),
    "cpp-iv-output": use(
        where=[
            "Online assessments and campus tests show a snippet with constructors, virtual calls and statics and ask for the exact output.",
            "Questions like `cout << (-1 < v.size())` or `char` arithmetic test promotion and unsigned surprises.",
            "Default arguments on virtual functions taken from the static type are a favourite trick in product company rounds.",
        ],
        try_it="Write five small snippets covering construction order, a virtual call from a constructor, a static local, `size() - 1` on an empty vector and a virtual with a default argument. Predict each output on paper, run them, and note every wrong guess.",
    ),
    "cpp-iv-quant": use(
        where=[
            "Quant firms ask for an SPSC queue or an order book and then ask where latency comes from in your code.",
            "Questions on false sharing, cache lines and allocation on the hot path test whether you have measured real code.",
            "Systems questions like UDP multicast vs TCP, Nagle and page faults come up for low-latency C++ roles.",
        ],
        try_it="Pick one project from this track, like the ring buffer or the order book, measure its p50 and p99 latency, change one thing such as padding or a container, and measure again. Write a three-line explanation of the numbers, as you would say it in an interview.",
    ),
    "cpp-iv-lld": use(
        where=[
            "Low-level design rounds give a parking lot or elevator and expect classes, ownership and one working flow in C++ within 45 minutes.",
            "Using ids instead of raw pointers between objects avoids dangling references when vehicles leave a parking lot.",
            "Interviewers extend the design mid-round, such as adding electric slots, to see if strategy hooks avoid a rewrite.",
        ],
        try_it="Design a library system in 30 minutes: list the nouns and verbs, write the classes with `unique_ptr` owners and ids, and code one flow, borrowing a book. Then add a late-fee rule as a strategy without changing the existing classes.",
    ),
    "cpp-iv-systems": use(
        where=[
            "Interviewers ask processes vs threads and what fork with copy-on-write costs, often for backend and systems roles.",
            "Questions on page faults, the TLB and huge pages come up for performance roles at databases and trading firms.",
            "Explaining what happens from typing `./a.out` to `main` returning shows you understand the loader and static initialisation.",
        ],
        try_it="On Linux or WSL, read a large file of yours with `read` in a loop and then with `mmap`, timing both. Run each under `strace -c` to count system calls, and write one line on why the counts differ.",
    ),
    "cpp-iv-review": use(
        where=[
            "Code review rounds hand you 30 lines and ask for every bug, such as a `string_view` to a temporary and erase inside a loop.",
            "Senior interviews include check-then-act data races and use-after-move to test whether you read code for lifetimes.",
            "Reviewing AI-written C++ before shipping catches leaks and dangling references that compile without warnings.",
        ],
        try_it="Write or ask an AI for 30 lines of C++ containing five bugs from this topic's list, without noting where. Find them by reading, then confirm with `-Wall -Wextra`, `-fsanitize=address,undefined` and a separate `-fsanitize=thread` build.",
    ),
}
