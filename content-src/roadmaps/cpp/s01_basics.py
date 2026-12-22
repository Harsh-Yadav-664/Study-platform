from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 1,
    "id": "cpp-basics",
    "title": "Language basics",
    "goal": "Use operators, control flow, functions and the standard string and vector confidently.",
}

TOPICS = []

# ---------------------------------------------------------------- operators
TOPICS += [
    topic(
        "cpp-basics-operators", "Operators, precedence and conversions", "core", 3, 5, 20,
        covers=[
            "Arithmetic, comparison, logical and bitwise operators",
            "Precedence traps: `a & b == c`, `x << 1 + 1`, `1 < x < 3`",
            "Implicit conversions and integral promotion",
            "static_cast and an overview of the four named casts",
            "++i vs i++",
            "Short-circuit evaluation and order of evaluation (unsequenced modifications)",
        ],
        brief=md("""
            - Arithmetic `+ - * / %`, comparison `== != < <= > >=` (and C++20 `<=>`), logical `&& || !`, bitwise `& | ^ ~ << >>`.
            - Bitwise `&` and `|` bind **weaker** than `==`: `a & 1 == 0` means `a & (1 == 0)`. Bracket bit tests: `(a & 1) == 0`.
            - Shifts bind weaker than `+`: `x << 1 + 1` is `x << 2`.
            - `1 < x < 3` compiles but means `(1 < x) < 3`, which is always true.
            - Types smaller than `int` (`char`, `short`, `bool`) are **promoted** to `int` before arithmetic. Mixing `int` and `double` converts to `double`.
            - Convert on purpose with `static_cast<double>(n)`. The other named casts are `const_cast`, `dynamic_cast`, `reinterpret_cast`.
            - `i++` gives the old value, `++i` the new one.
            - `&&` and `||` **short-circuit**: the right side runs only if needed.
            - **Trap:** `i++ + i++` modifies `i` twice without ordering: undefined behaviour.
        """),
        deep=md("""
            ### The operator families
            ```cpp
            int a = 17, b = 5;
            std::cout << a / b << " " << a % b << "\\n";   // 3 2   (integer division drops the fraction)
            std::cout << (a > b && b > 0) << "\\n";        // 1     (bool prints as 1/0)
            std::cout << (a & b) << " " << (a | b) << "\\n"; // 1 21 (bit by bit)
            ```
            Logical operators work on truth values and give `bool`. Bitwise operators work on every bit of an integer and give an integer. `2 && 1` is `true`; `2 & 1` is `0`.

            ### Precedence: the three traps that bite
            From tight to loose, roughly: unary (`! ~ ++ -`) > `* / %` > `+ -` > `<< >>` > `< <= > >=` > `== !=` > `&` > `^` > `|` > `&&` > `||` > `?:` and assignment.

            1. **Bitwise below equality.** `if (flags & MASK == MASK)` tests `flags & (MASK == MASK)`, that is `flags & 1`. Always write `(flags & MASK) == MASK`.
            2. **Shift below plus.** `1 << n + 1` is `1 << (n + 1)`. Fine if you meant it; a bug if you meant `(1 << n) + 1`.
            3. **Comparison chains.** `1 < x < 3` is `(1 < x) < 3`. The left part is `0` or `1`, both less than 3, so it is always true. Write `1 < x && x < 3`.

            Stream output adds a fourth: `std::cout << a & b;` parses as `(std::cout << a) & b` and fails to compile. Put expressions in brackets when printing them.

            ### Promotion and the usual arithmetic conversions
            Before arithmetic, `bool`, `char`, `signed char`, `unsigned char` and `short` are **promoted** to `int`. So adding two `char`s gives an `int`:
            ```cpp
            char x = 100, y = 100;
            auto s = x + y;      // int, value 200: no char overflow
            ```
            When the two operands still differ, the "smaller" one converts to the "bigger" one: `int` to `long long`, integers to `double`. The dangerous rule: when `int` meets `unsigned int`, the `int` converts to `unsigned`. That's why `-1 < 1u` is `false`. C++20 adds `std::cmp_less(-1, 1u)` and friends in `<utility>`, which compare by value. Narrowing (double to int, long long to int) happens silently with `=`, but `{}` initialisation refuses it.

            ### The four named casts
            - `static_cast<T>(x)`: ordinary, checked-at-compile-time conversions. `static_cast<double>(total) / count`.
            - `const_cast`: adds or removes `const`.
            - `dynamic_cast`: checked downcast in a class hierarchy (needs virtual functions).
            - `reinterpret_cast`: reinterprets bits or pointers; almost never what you want.

            C-style `(int)x` tries these in turn and silently picks one, which hides mistakes. Prefer named casts; they're also easy to grep. Stage 2 covers all four in depth.

            ### ++i vs i++
            ```cpp
            int i = 5;
            int a = i++;   // a = 5, i = 6
            int b = ++i;   // i = 7, b = 7
            ```
            For an `int` both cost the same after optimisation. For iterators and class types, `i++` must make a copy of the old value, so `++it` is the habit in loops.

            ### Short-circuit and order of evaluation
            `p != nullptr && p->ok()` is safe: if `p` is null, the right side never runs. `||` stops at the first true.

            For most other operators, the order in which operands are evaluated is **unspecified**: in `f() + g()` either may run first. Modifying the same variable twice with no ordering between the two writes is **undefined behaviour**:
            ```cpp
            int i = 1;
            int bad = i++ + i++;   // UB: two unsequenced writes to i
            ```
            C++17 fixed some cases: `<<`, `>>`, assignment (right side first), `.` and `->`, and `[]` now have a defined order, so `std::cout << i++ << i++` is legal and prints left to right. Function arguments are still evaluated in an unspecified order (each argument fully before the next starts, though). The safe habit: one side effect per variable per statement.

            Use it when: always bracket mixed bitwise/comparison expressions, convert with `static_cast` before dividing, and keep `++` on its own line when the value matters.
        """),
        interview=[
            card("What does `if (x & 1 == 0)` actually test?",
                 "`==` binds tighter than `&`, so it is `x & (1 == 0)`, which is `x & 0`, always 0. The branch never runs. The intent needs brackets: `(x & 1) == 0`.",
                 twists=["Your 'is even' check never fires but compiles cleanly without -Wall. Why?",
                         "Which binds tighter in C++: `<<` or `+`?"], trap=True),
            card("What's the difference between `++i` and `i++`?",
                 "`++i` increments and yields the new value (as an lvalue); `i++` yields a copy of the old value and then increments. For built-in ints the generated code is the same when the value is unused; for iterators and class types `i++` has to construct a temporary copy.",
                 twists=["Why do style guides say `++it` in loops over containers?",
                         "What does `int a = i++ + ++i;` print? (Trick: it's undefined.)"]),
            card("What is integral promotion?",
                 "Before arithmetic, operands narrower than `int` (`bool`, `char`, `short` and their unsigned forms when they fit) are converted to `int`. So `char + char` is an `int` and can't overflow a char.",
                 twists=["`unsigned char a = 200, b = 100; auto c = a + b;` What type and value is c?"]),
            card("Why is `-1 < 1u` false?",
                 "With `int` and `unsigned int` the usual arithmetic conversions turn the `int` into `unsigned`, so -1 becomes 4294967295 (for 32-bit unsigned) which is greater than 1. Use `std::cmp_less` (C++20) or cast deliberately.",
                 twists=["A loop `for (int i = 0; i < v.size() - k; ++i)` misbehaves when k > size. Explain with conversions."], trap=True),
            card("Is `std::cout << i++ << i++;` undefined behaviour?",
                 "Not since C++17: the operands of `<<` are sequenced left to right, so with `i = 5` it prints `56`. Before C++17 it was undefined. `i++ + i++` is still undefined, because `+` has no such ordering.",
                 twists=["Which operators got a guaranteed evaluation order in C++17?"], trap=True),
            card("Why prefer `static_cast` over a C-style cast?",
                 "`static_cast` only allows sensible conversions and fails to compile otherwise; a C-style cast silently falls back to `const_cast` or `reinterpret_cast`, hiding bugs. Named casts are also searchable in a codebase.",
                 twists=["Which of the four named casts can remove `const`?"]),
        ],
        checks=[
            predict("""
                int a = 6;
                std::cout << (a & 2 == 2) << " " << ((a & 2) == 2) << "\\n";
                """, ["0 1", "1 1", "2 1", "1 0"], 0,
                    "`2 == 2` is evaluated first and gives 1, so the first is `6 & 1` = 0. With brackets, `6 & 2` is 2, which equals 2."),
            predict("""
                int x = 5;
                std::cout << (1 < x < 3) << " " << (1 < x && x < 3) << "\\n";
                """, ["1 0", "0 0", "1 1", "Error: CompileError"], 0,
                    "`(1 < 5)` is 1, and `1 < 3` is true. The chain is always true; the `&&` form says what was meant."),
            predict("""
                int i = 5;
                int a = i++;
                int b = ++i;
                std::cout << a << " " << b << " " << i << "\\n";
                """, ["5 7 7", "6 7 7", "5 6 6", "6 6 7"], 0,
                    "`i++` gives 5 then makes i 6; `++i` makes i 7 and gives 7."),
            predict("""
                std::cout << 6 & 3;
                """, ["Error: CompileError", "2", "6", "63"], 0,
                    "`<<` binds tighter than `&`, so this is `(std::cout << 6) & 3`: there's no `&` between a stream and an int."),
            concept("Which expression is **undefined behaviour** in C++20?",
                    ["`int r = i++ + i++;`", "`std::cout << i++ << i++;`", "`i = i + 1;`", "`bool ok = p && p->valid();`"], 0,
                    "`+` doesn't order its operands, so `i` is written twice unsequenced. C++17 made `<<` evaluate left to right, and `&&` always did."),
            predict("""
                char x = 100, y = 100;
                auto s = x + y;
                std::cout << s << " " << std::is_same_v<decltype(s), int> << "\\n";
                """, ["200 1", "-56 0", "200 0", "Error: CompileError"], 0,
                    "Both chars are promoted to int before adding, so the result is an int holding 200."),
            review("An AI wrote this to check if a permission bit is set. What's wrong?", """
                const unsigned WRITE = 4;
                bool canWrite(unsigned perms) {
                    return perms & WRITE == WRITE;
                }
                """, ["Line 3: `==` binds tighter than `&`; needs `(perms & WRITE) == WRITE`",
                      "Line 1: constants can't be unsigned", "Line 3: `&` should be `&&`", "Nothing is wrong"], 0,
                     "As written it computes `perms & 1`, testing bit 0 instead of bit 2."),
            fill("Fill in the cast so this prints `3.5`.", """
                int total = 7, count = 2;
                std::cout << ____(total) / count << "\\n";
                """, ["static_cast<double>", "static_cast<int>", "static_cast<long>", "static_cast<char>"], 0,
                 "Converting one operand to double makes the division a floating-point one.", expect="3.5"),
            predict("""
                int calls = 0;
                auto check = [&] { ++calls; return true; };
                bool r1 = false && check();
                bool r2 = true || check();
                std::cout << r1 << r2 << " " << calls << "\\n";
                """, ["01 0", "01 2", "01 1", "00 0"], 0,
                    "Both right-hand sides are skipped: `false && …` is already false, `true || …` already true."),
            scenario("A bill-splitting feature shows ₹0 per person for small bills: `double share = amount / people;` where both are `int`. What's going on?",
                     ["Integer division happens first; the result is converted to double only afterwards", "double can't hold rupees",
                      "The compiler rounds doubles down to zero", "people must be unsigned"], 0,
                     "The right side is computed in `int` (e.g. 50 / 60 = 0). Cast one operand: `static_cast<double>(amount) / people`."),
            concept("What does `std::cmp_less(-1, 1u)` (C++20) return?",
                    ["true", "false", "It doesn't compile", "It is undefined"], 0,
                    "The `std::cmp_*` functions compare the mathematical values, so -1 < 1 is true, unlike the raw `-1 < 1u`."),
            order("Put the lines in order so the program prints `8 9`.", [
                "int n = 3;",
                "int shifted = 1 << n;",
                "int next = shifted + 1;",
                "std::cout << shifted << \" \" << next << \"\\n\";",
            ], "Shift first, then add: `1 << 3` is 8, plus 1 is 9.", expect="8 9"),
        ],
        hook=hook(
            "Precedence is like BODMAS in school maths, but the C++ version has more rungs, and the bitwise operators sit surprisingly low, below `==`. When in doubt, brackets are free.",
            "Bracket every bit test and never write one variable twice in one expression.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/operator_precedence",
    ),
]

# ---------------------------------------------------------------- control flow
TOPICS += [
    topic(
        "cpp-basics-control", "Control flow", "core", 3, 4, 18,
        covers=[
            "if / else, and switch with fall-through and [[fallthrough]]",
            "for, while, do-while and range-based for",
            "break, continue, and goto (and why not)",
            "if and switch with an initialiser (C++17)",
            "Looping over containers by reference vs by value",
            "Infinite loops and off-by-one errors",
        ],
        brief=md("""
            - In a condition, any non-zero number or non-null pointer is true.
            - `switch` works on integers, chars and enums, not strings. Without `break`, execution **falls through** into the next case; mark intended fall-through with `[[fallthrough]];`.
            - `for (init; cond; step)`, `while (cond)`, and `do { … } while (cond);` which always runs once.
            - Range-for: `for (const auto& x : v)` reads without copying; `for (auto& x : v)` modifies; `for (auto x : v)` copies each element.
            - C++17 lets you scope a variable to the `if`: `if (auto it = m.find(k); it != m.end()) { … }`.
            - `break` leaves the innermost loop or switch, `continue` jumps to the next iteration. `goto` exists; avoid it.
            - `for (int i = 0; i < n; ++i)` runs exactly n times; `<=` runs n + 1.
            - **Trap:** `for (unsigned i = n; i >= 0; --i)` never ends: an unsigned is always ≥ 0.
        """),
        deep=md("""
            ### if, else and what counts as true
            Conditions convert to `bool`: `0`, `0.0`, `nullptr` and `false` are false; everything else is true. That is why `if (count)` and `if (ptr)` work. It is also why `if (x = 5)` compiles: it assigns 5 and tests 5, which is true. `-Wall` warns; read the warning.

            ### switch and fall-through
            ```cpp
            int plan = 2;                    // 1 basic, 2 plus, 3 pro
            switch (plan) {
                case 3: std::cout << "priority-support ";
                        [[fallthrough]];
                case 2: std::cout << "hd ";
                        [[fallthrough]];
                case 1: std::cout << "ads-free\\n"; break;
                default: std::cout << "unknown plan\\n";
            }
            // prints: hd ads-free
            ```
            Each `case` is just a label; control jumps there and keeps going until `break`. Deliberate fall-through, as above, is useful for "this tier gets everything the lower tier gets". `[[fallthrough]]` tells readers (and `-Wimplicit-fallthrough`) it's on purpose.

            Rules that surprise people:
            - The value must be an integer, `char` or enum. `switch` on a `std::string` doesn't compile; use `if`/`else` or a map.
            - Case labels must be compile-time constants and distinct.
            - You can't jump past a variable's initialisation into its scope: declaring `int y = 5;` under one case and having a later case label in the same block is a compile error. Wrap the case body in `{ }`.

            ### Loops
            ```cpp
            for (int i = 0; i < 3; ++i) std::cout << i;      // 012
            int n = 10;
            while (n > 1) n /= 2;                             // 10 → 5 → 2 → 1
            do { std::cout << "menu\\n"; } while (false);    // runs once
            ```
            `do-while` suits "do it, then ask if again" (menus, retry loops). The range-for walks any container or array:

            ```cpp
            std::vector<int> fares{40, 55, 60};
            for (int f : fares) f += 5;          // changes copies: fares unchanged
            for (int& f : fares) f += 5;         // changes the elements: 45 60 65
            for (const auto& name : names) { }   // read big elements without copying
            ```
            For `std::string` or other heavy elements, `for (auto s : names)` copies every string. `const auto&` is the default to reach for.

            ### break, continue, goto
            `break` exits the innermost loop or `switch` only. To leave nested loops, put them in a function and `return`, or use a flag. `goto label;` jumps anywhere in the function; it makes control flow hard to follow and can't jump over initialisations. Most style guides ban it, though it does appear in C code for cleanup.

            ### Initialisers in if and switch (C++17)
            ```cpp
            std::map<std::string, int> stock{{"rice", 12}, {"dal", 0}};
            if (auto it = stock.find("dal"); it != stock.end() && it->second > 0)
                std::cout << "in stock\\n";
            else
                std::cout << "out of stock\\n";     // it is still in scope here
            ```
            The variable lives only for the `if`/`else`, so it can't be misused later. `switch (auto s = read_status(); s) { … }` works the same way.

            ### Off-by-one and loops that never stop
            - `i <= n` vs `i < n`: count the iterations on a tiny case (n = 1) before trusting a loop.
            - Unsigned counters can't go negative: `for (std::size_t i = v.size() - 1; i >= 0; --i)` loops forever (and crashes on an empty vector). Count down with `for (std::size_t i = v.size(); i-- > 0; )` or use reverse iterators.
            - A `while` whose variable never changes inside the body never stops. A floating-point counter `for (double x = 0; x != 1.0; x += 0.1)` can skip past 1.0 and run forever.
            - A loop that never ends and does nothing observable (no I/O, no volatile or atomic access, no synchronisation) is undefined behaviour: the compiler may assume it terminates. (C++26 carves out trivial loops like `while (true);`.)

            Use it when: prefer range-for with `const auto&` for reading, `auto&` for writing, and an index loop only when you need the index.
        """),
        interview=[
            card("What is switch fall-through and how do you make it explicit?",
                 "Without `break`, execution continues into the next case's statements. When that's intended, write `[[fallthrough]];` (C++17) as the last statement of the case so readers and `-Wimplicit-fallthrough` know it's deliberate.",
                 twists=["A ticket-pricing switch charges students the adult fare as well. What's the likely bug?"]),
            card("Why does `for (unsigned i = n; i >= 0; --i)` never terminate?",
                 "An unsigned value is never negative, so `i >= 0` is always true; after 0, `--i` wraps to the maximum value and the loop continues (and probably indexes out of bounds).",
                 twists=["How do you loop backwards over a vector safely with `size_t`?"], trap=True),
            card("What's the difference between `for (auto x : v)`, `for (auto& x : v)` and `for (const auto& x : v)`?",
                 "The first copies each element (changes don't stick, heavy elements cost a copy). The second binds a reference, so you can modify elements. The third binds a read-only reference: no copy, no modification.",
                 twists=["Why is `for (auto& x : std::vector<bool>{…})` a compile error?"]),
            card("Why can't you switch on a `std::string`?",
                 "`switch` needs an integral or enum condition compared against compile-time constant labels, which allows jump tables. Strings aren't integral; use an `if` chain, a `std::map`/`unordered_map` to a handler, or switch on an enum parsed from the string.",
                 twists=["How would you dispatch commands like \"add\", \"del\", \"list\" efficiently?"]),
            card("What does C++17's `if (init; cond)` give you?",
                 "A variable scoped to the `if` and its `else`, so a lookup result like an iterator or lock can't leak into the rest of the function.",
                 twists=["Rewrite `auto it = m.find(k); if (it != m.end()) use(*it);` so `it` doesn't outlive the check."]),
        ],
        checks=[
            predict("""
                int day = 2;
                switch (day) {
                    case 1: std::cout << "A";
                    case 2: std::cout << "B";
                    case 3: std::cout << "C"; break;
                    default: std::cout << "D";
                }
                std::cout << "\\n";
                """, ["BC", "B", "BCD", "ABC"], 0,
                    "Control jumps to `case 2`, prints B, falls through to case 3, prints C, then hits `break`."),
            predict("""
                std::vector<int> fares{40, 55, 60};
                for (int f : fares) f += 5;
                std::cout << fares[0] << " ";
                for (int& f : fares) f += 5;
                std::cout << fares[0] << "\\n";
                """, ["40 45", "45 50", "45 45", "40 40"], 0,
                    "The first loop changes copies. The second binds references and changes the vector."),
            predict("""
                int n = 10;
                do {
                    std::cout << n << " ";
                } while (n < 5);
                std::cout << "end\\n";
                """, ["10 end", "end", "10 10 10 end", "Error: CompileError"], 0,
                    "A do-while runs its body once before checking the condition."),
            predict("""
                std::string cmd = "add";
                switch (cmd) {
                    case "add": std::cout << "adding\\n"; break;
                }
                """, ["Error: CompileError", "adding", "", "Error: RuntimeError"], 0,
                    "switch needs an integral or enum value; std::string isn't one."),
            predict("""
                int count = 0;
                for (int i = 1; i <= 10; ++i) {
                    if (i % 3 == 0) continue;
                    if (i > 7) break;
                    ++count;
                }
                std::cout << count << "\\n";
                """, ["5", "7", "4", "6"], 0,
                    "i = 1, 2, 4, 5, 7 are counted (3 and 6 skipped); at i = 8 the loop breaks."),
            review("An AI wrote this to print a vector backwards. What's wrong?", """
                void printBackwards(const std::vector<int>& v) {
                    for (std::size_t i = v.size() - 1; i >= 0; --i)
                        std::cout << v[i] << " ";
                }
                """, ["Line 2: `i >= 0` is always true for size_t, so it never stops (and an empty v starts at a huge index)",
                      "Line 1: v should be passed by value", "Line 3: `v[i]` should be `v.at(i)` for speed", "Nothing is wrong"], 0,
                     "Unsigned counters wrap from 0 to the maximum value. Use `for (std::size_t i = v.size(); i-- > 0; )`."),
            concept("Which statement about `[[fallthrough]]` is true?",
                    ["It documents deliberate fall-through and silences the warning", "It makes the next case run even after `break`",
                     "It's required for every case without a break, or the code won't compile", "It works only on enum switches"], 0,
                    "It's an attribute for readers and the compiler's `-Wimplicit-fallthrough`; it doesn't change behaviour."),
            scenario("A UPI app's retry screen must show the 'Try again?' prompt at least once, then repeat while the user taps Yes. Which loop fits best?",
                     ["do-while", "for with a fixed count", "range-for", "a switch with fall-through"], 0,
                     "do-while runs the body first and checks afterwards, which is exactly 'show once, repeat on Yes'."),
            fill("Fill in the blank so the loop prints `0123`.", """
                for (int i = 0; i ____ 4; ++i) std::cout << i;
                std::cout << "\\n";
                """, ["<", "<=", ">", ">="], 0,
                 "`i < 4` runs for 0, 1, 2, 3. `<=` would also print 4.", expect="0123"),
            predict("""
                std::map<std::string, int> stock{{"rice", 12}, {"dal", 0}};
                if (auto it = stock.find("dal"); it != stock.end() && it->second > 0)
                    std::cout << "in stock\\n";
                else
                    std::cout << "out of stock\\n";
                """, ["out of stock", "in stock", "Error: CompileError", "Error: std::out_of_range"], 0,
                    "dal is found but its count is 0, so the condition is false and the else branch runs."),
            concept("Why does this fail to compile?\n\n`switch (x) { case 1: int y = 5; break; case 2: break; }`",
                    ["Jumping to `case 2` would skip `y`'s initialisation while `y` is still in scope", "switch can't contain declarations at all",
                     "`break` is missing after case 2's label", "Case labels must be in descending order"], 0,
                    "Wrap the case body in braces, `case 1: { int y = 5; … break; }`, so y's scope ends before the next label."),
            order("Put the lines in order so it prints the first multiple of 7 above 20: `21`.", [
                "int n = 20;",
                "while (true) {",
                "    ++n;",
                "    if (n % 7 == 0) break;",
                "}",
                "std::cout << n << \"\\n\";",
            ], "Increment, test, break on the first hit, then print outside the loop.", expect="21"),
        ],
        hook=hook(
            "A switch is a lift that stops at your floor and keeps going down unless someone presses stop (`break`). Sometimes you want it to keep going, like a premium plan that also gets everything below it; say so with `[[fallthrough]]`.",
            "Every case ends in break or [[fallthrough]]; read with const auto&.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/statements",
    ),
]

# ---------------------------------------------------------------- functions
TOPICS += [
    topic(
        "cpp-basics-functions", "Functions, overloading and default arguments", "core", 3, 5, 20,
        covers=[
            "Declaration vs definition, and forward declarations",
            "Pass by value, by reference, by const reference",
            "Return by value and copy elision (guaranteed for prvalues since C++17)",
            "Overloading rules and ambiguity",
            "Default arguments and where they live",
            "inline functions and the one definition rule at a glance",
            "Recursion and stack depth",
        ],
        brief=md("""
            - A **declaration** `int area(int w, int h);` lets you call a function; the **definition** has the body. Declare before use (a forward declaration or a header).
            - **By value** `f(int x)` copies. **By reference** `f(int& x)` lets the function change the caller's variable. **By const reference** `f(const std::string& s)` reads big objects without copying.
            - Return by value freely: `return std::string(…);` constructs straight into the caller (guaranteed copy elision, C++17).
            - **Overloads** share a name and differ in parameters. The compiler picks the best match; if two match equally, it's an **ambiguity** error. Return type alone can't overload.
            - **Default arguments** go in the declaration once: `int fare(int km, int rate = 12);`.
            - `inline` lets a function be defined in a header included by many files.
            - Each call uses stack space; very deep recursion (around 10⁵-10⁶ frames) can overflow the stack.
            - **Trap:** a non-const reference parameter can't take a temporary: `show(std::string&)` rejects `show("hi")`.
        """),
        deep=md("""
            ### Declaring and defining
            ```cpp
            #include <iostream>
            int fare(int km, int rate = 12);          // declaration (often in a header)

            int main() { std::cout << fare(10) << " " << fare(10, 15) << "\\n"; }   // 120 150

            int fare(int km, int rate) { return km * rate; }   // definition: no default repeated
            ```
            The compiler reads top to bottom, so a function must be declared before the call. Repeating the default in the definition is a compile error ("default argument given for parameter 2"). Defaults must be trailing: once a parameter has a default, all parameters after it need one.

            ### Three ways to pass
            ```cpp
            void addBonus(int score)        { score += 10; }  // copy: caller unchanged
            void addBonusRef(int& score)    { score += 10; }  // alias: caller changed
            int  total(const std::vector<int>& marks);         // no copy, read-only
            ```
            Rules of thumb:
            - Small cheap types (`int`, `double`, `char`, pointers, `std::string_view`): pass by value.
            - Big types you only read (`std::string`, `std::vector`, your structs): `const T&`.
            - When the function must change the caller's object: `T&`. Prefer returning a new value when that reads better.
            - When the function keeps its own copy anyway (a constructor storing a name): pass by value and `std::move` it in (stage 4).

            A `const T&` parameter can bind to a temporary (`total({90, 85})` works); a plain `T&` can't, which is why `void show(std::string& s)` rejects `show("hi")`.

            ### Returning
            Return objects by value. When you `return Ticket{…};` (a prvalue), C++17 guarantees no copy or move happens: the object is built directly in the caller's variable. Returning a named local (`Ticket t; …; return t;`) usually gets **NRVO** (named return value optimisation), which compilers do but aren't required to; if they don't, the object is moved, not copied. Never return a reference or pointer to a local variable: it dies when the function returns.

            ### Overloading
            ```cpp
            void f(int)    { std::cout << "int "; }
            void f(double) { std::cout << "double "; }
            f('a');   // int    (char → int is a promotion)
            f(3.0f);  // double (float → double is a promotion)
            f(true);  // int    (bool → int is a promotion)
            ```
            The compiler ranks each candidate: **exact match** > **promotion** (char/short/bool to int, float to double) > **conversion** (int to long, int to double, double to int) > user-defined conversion. If the best two tie, the call is ambiguous. With only `f(long)` and `f(double)`, the call `f(5)` is ambiguous: int → long and int → double are both plain conversions. Functions can't differ by return type alone, and default arguments can make overloads ambiguous too (`g(int)` vs `g(int, int = 0)` for `g(1)`).

            ### inline and the ODR
            The **one definition rule** says a non-inline function has exactly one definition in the whole program. `inline` (and functions defined inside a class body, and templates, and `constexpr` functions) relax that: the same definition may appear in every translation unit that includes the header, and the linker keeps one. Today `inline` is about linkage, not a command to inline the code; the optimiser decides that.

            ### Recursion
            ```cpp
            int digitSum(int n) { return n < 10 ? n : n % 10 + digitSum(n / 10); }
            // digitSum(9875) == 29
            ```
            Each call pushes a stack frame. Default stacks are a few MB (often 8 MB on Linux, 1 MB on Windows), so a recursive DFS over a 10⁶-node path graph can crash with a stack overflow. Convert deep recursion to a loop with an explicit stack, or raise the limit when you control the environment. There's no guaranteed tail-call optimisation in C++, though `-O2` often does it.

            Use it when: pass `const T&` for big read-only arguments, return values by value, and keep overload sets small enough that a reader can predict the winner.
        """),
        interview=[
            card("When do you pass by value, by reference and by const reference?",
                 "By value for cheap types or when the function needs its own copy; by `const T&` for large objects it only reads; by `T&` when it must modify the caller's object. Passing a big vector by value copies every element on each call.",
                 twists=["A function takes `std::vector<int> v` and is called 10⁵ times in a loop. What's the cost and the fix?",
                         "Why can `void f(const std::string&)` accept `f(\"hi\")` but `void f(std::string&)` can't?"]),
            card("What is copy elision, and when is it guaranteed?",
                 "The compiler constructs a returned object directly in the caller's storage, skipping copy/move. Since C++17 it's guaranteed when returning a prvalue like `return T{…};`. Returning a named local (NRVO) is allowed but not guaranteed; if skipped, the local is moved.",
                 twists=["A copy constructor that prints a message: does `T make() { return T(); } T t = make();` print it in C++17?"]),
            card("Why is `f(5)` ambiguous with overloads `f(long)` and `f(double)`?",
                 "int → long and int → double are both standard conversions of the same rank, and neither is better, so overload resolution fails. Adding `f(int)` or calling `f(5L)` fixes it.",
                 twists=["Which wins for `f('x')` between `f(int)` and `f(double)`, and why?"], trap=True),
            card("Can you overload on return type?",
                 "No. Overloads must differ in their parameter lists (types, count, or qualifiers like const on member functions). `int f(); double f();` is a redeclaration error.",
                 twists=["How would you get 'one name, different result types' anyway? (templates or an out-parameter)"], trap=True),
            card("Where do default arguments go?",
                 "In the declaration the caller sees, usually the header, and only once. They're filled in at the call site at compile time, so changing a default needs callers recompiled. They must be trailing.",
                 twists=["Why is a default argument on a virtual function a trap? (The default comes from the static type.)"]),
            card("What does `inline` mean in modern C++?",
                 "That the function may be defined in several translation units (for example in a header) without breaking the one definition rule. Whether the call is actually inlined is up to the optimiser.",
                 twists=["Two .cpp files include a header with a non-inline function body. What error do you get, and at which step?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                void addBonus(int score) { score += 10; }
                void addBonusRef(int& score) { score += 10; }
                int main() {
                    int s = 50;
                    addBonus(s);
                    std::cout << s << " ";
                    addBonusRef(s);
                    std::cout << s << "\\n";
                }
                """, ["50 60", "60 70", "60 60", "50 50"], 0,
                    "By value changes a copy; by reference changes the caller's variable."),
            predict("""
                #include <iostream>
                void f(int) { std::cout << "int "; }
                void f(double) { std::cout << "double "; }
                int main() { f('a'); f(3.0f); f(true); std::cout << "\\n"; }
                """, ["int double int", "Error: CompileError", "double double int", "int double double"], 0,
                    "char → int, float → double and bool → int are all promotions, which beat conversions."),
            predict("""
                #include <iostream>
                void f(long) { std::cout << "long\\n"; }
                void f(double) { std::cout << "double\\n"; }
                int main() { f(5); }
                """, ["Error: CompileError", "long", "double", "Error: RuntimeError"], 0,
                    "int → long and int → double are both conversions of equal rank, so the call is ambiguous."),
            predict("""
                #include <iostream>
                struct Ticket {
                    Ticket() { std::cout << "make "; }
                    Ticket(const Ticket&) { std::cout << "copy "; }
                };
                Ticket book() { return Ticket(); }
                int main() {
                    Ticket t = book();
                    std::cout << "\\n";
                }
                """, ["make", "make copy", "make copy copy", "copy"], 0,
                    "Returning a prvalue is guaranteed copy elision in C++17: the Ticket is built straight into t."),
            predict("""
                #include <iostream>
                int fare(int km, int rate = 12);
                int main() { std::cout << fare(10) << " " << fare(10, 15) << "\\n"; }
                int fare(int km, int rate) { return km * rate; }
                """, ["120 150", "150 150", "Error: CompileError", "120 120"], 0,
                    "The default sits in the declaration; the second call overrides it."),
            review("An AI wrote this helper. What's the bug?", """
                const std::string& greeting(const std::string& name) {
                    std::string msg = "Namaste, " + name;
                    return msg;
                }
                """, ["Line 3: returns a reference to a local that is destroyed when the function returns",
                      "Line 1: name should be passed by value", "Line 2: `+` can't join a literal and a std::string", "Nothing is wrong"], 0,
                     "The caller gets a dangling reference. Return `std::string` by value; elision or a move makes it cheap."),
            review("An AI wrote this to total a big list of exam scores. It is called inside a loop 100,000 times. What would you change?", """
                long long total(std::vector<int> marks) {
                    long long s = 0;
                    for (int m : marks) s += m;
                    return s;
                }
                """, ["Line 1: pass `const std::vector<int>&` to avoid copying the vector on every call",
                      "Line 2: s should be int", "Line 3: the loop should use an index", "Nothing is wrong"], 0,
                     "By-value copies every element on each call; a const reference reads the caller's vector directly."),
            concept("Which pair of declarations is a compile error?",
                    ["`int f();` and `double f();`", "`int f(int);` and `int f(double);`", "`int f(int);` and `int f(int, int);`",
                     "`int f(int&);` and `int f(const int&);`"], 0,
                    "Overloads can't differ only in return type. The others differ in their parameter lists."),
            fill("Fill in the parameter type so the function can't modify `v` and doesn't copy it.", """
                #include <iostream>
                #include <vector>
                int first(____ v) { return v.front(); }
                int main() { std::vector<int> v{7, 8}; std::cout << first(v) << "\\n"; }
                """, ["const std::vector<int>&", "std::vector<int>", "std::vector<int>&", "std::vector<int>*"], 0,
                 "`const T&` gives read-only access to the caller's object without a copy. The pointer version doesn't compile with `v.front()`."),
            scenario("A recursive DFS passes on random trees but crashes on a test where the tree is a single path of 10⁶ nodes. Most likely cause?",
                     ["Stack overflow from 10⁶ nested calls; switch to an explicit stack", "The vector ran out of capacity",
                      "Integer overflow in the node ids", "The compiler doesn't allow recursion that deep in -O2"], 0,
                     "Each call uses a stack frame; a path graph makes the recursion depth equal to n."),
            predict("""
                #include <iostream>
                int digitSum(int n) { return n < 10 ? n : n % 10 + digitSum(n / 10); }
                int main() { std::cout << digitSum(9875) << "\\n"; }
                """, ["29", "9875", "5", "Error: CompileError"], 0,
                    "5 + 7 + 8 + 9 = 29: each call peels off the last digit."),
            order("Put the lines in order: declare first, use in main, define last. It prints `25`.", [
                "#include <iostream>",
                "int square(int x);",
                "int main() { std::cout << square(5) << \"\\n\"; }",
                "int square(int x) { return x * x; }",
            ], "The declaration must come before the call; the definition can come anywhere.", expect="25"),
        ],
        hook=hook(
            "Passing by value is handing someone a photocopy of your marksheet; by reference is handing over the original; by const reference is letting them read the original through glass.",
            "Small things by value, big things by const&, and never return a reference to a local.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/overload_resolution",
    ),
]

# ---------------------------------------------------------------- strings
TOPICS += [
    topic(
        "cpp-basics-strings", "std::string and std::string_view", "core", 3, 5, 20,
        covers=[
            "std::string operations: size, substr, find, append, compare",
            "Strings are mutable and own their characters",
            "C strings, null terminators, and why std::string is safer",
            "std::string_view: a non-owning view, and the dangling-view trap",
            "char arithmetic, isdigit/tolower, and the signed-char pitfall",
            "String streams for parsing",
        ],
        brief=md("""
            - `std::string` (from `<string>`) owns its characters and grows as needed: `s.size()`, `s[i]`, `s += "x"`, `s.append(…)`, `s.substr(pos, len)`.
            - `s.find("ra")` returns the index or `std::string::npos` when not found.
            - Strings are **mutable**: `s[0] = 'K';` changes it in place. Compare with `==` and `<` (dictionary order by character code).
            - C strings are `char` arrays ending in `'\\0'`. `"ab" + "cd"` doesn't compile; `"Seat " + 5` is pointer arithmetic, not concatenation.
            - `std::string_view` is a cheap **view** (pointer + length) into characters someone else owns. Great for read-only parameters; dangerous if the owner dies first.
            - `c - '0'` turns a digit char into its number. Call `std::isdigit`/`std::tolower` with `static_cast<unsigned char>(c)`.
            - Parse with `std::istringstream`: `in >> word >> amount`.
            - **Trap:** `s.substr(pos)` with `pos > size()` throws `std::out_of_range`.
        """),
        deep=md("""
            ### The everyday operations
            ```cpp
            std::string s = "kirana";
            s.size();             // 6
            s.find("ra");         // 2
            s.find('x');          // std::string::npos (the largest size_t)
            s.rfind('a');         // 5: last occurrence
            s.substr(2, 3);       // "ran": start at 2, take up to 3 chars
            s += " store";        // "kirana store"
            s.insert(0, "My ");   // "My kirana store"
            s.replace(0, 2, "Our"); // "Our kirana store"
            s.erase(0, 4);        // "kirana store"
            ```
            `substr(pos, len)` clamps `len` to what's left but throws `std::out_of_range` if `pos > size()`. Always compare `find`'s result with `npos`, never with `-1` or `0`, and store it in `std::size_t` (or `auto`). C++20 adds `s.starts_with("ki")` and `s.ends_with("re")`; C++23 adds `s.contains("ran")`.

            Comparison is lexicographic by character code: `"Zebra" < "apple"` because `'Z'` (90) < `'a'` (97). `s.compare(t)` returns negative, zero or positive.

            ### Owning and mutable
            A `std::string` manages a buffer on the heap (or, for short strings, inside the object itself: the small string optimisation, covered in stage 6). Copying a string copies all its characters; assigning, appending and erasing modify it in place. That's different from Python and Java, where strings are immutable.

            ### C strings
            A string literal like `"UPI"` is a `const char[4]`: three letters plus the `'\\0'` terminator. Functions like `strlen` walk until they see `'\\0'`, so they're O(n) and can't hold embedded zeros:
            ```cpp
            const char* c = "ab\\0cd";
            std::string s1 = c;             // size 2: stops at the \\0
            std::string s2("ab\\0cd", 5);   // size 5: length given explicitly
            ```
            C strings have no size and no bounds, which is how buffer overflows happen (`strcpy` into a too-small array). Two classic mistakes:
            ```cpp
            auto a = "ab" + "cd";          // compile error: adding two pointers
            std::string seat = "Seat " + 12; // compiles! pointer + 12: past the literal's end (UB)
            ```
            Make one side a `std::string` (`std::string("Seat ") + std::to_string(5)`), or use C++14's `"Seat "s` literal with `using namespace std::string_literals;`.

            ### std::string_view
            `std::string_view` (C++17, `<string_view>`) is a pointer and a length. It can look at a `std::string`, a literal, or part of either, without copying:
            ```cpp
            std::size_t countDigits(std::string_view s) {
                std::size_t n = 0;
                for (char c : s) n += std::isdigit(static_cast<unsigned char>(c)) != 0;
                return n;
            }
            countDigits("PNR 4521983");   // no std::string is built
            ```
            `remove_prefix`/`remove_suffix` and `substr` on a view are O(1). The catch: it doesn't own anything. If the characters die, the view dangles:
            ```cpp
            std::string_view bad = std::string("temp") + "!"; // the temporary string dies at the ;
            std::string_view name() { std::string s = "Ravi"; return s; }  // dangles
            ```
            Use `string_view` for parameters you only read; return and store `std::string`. A view also isn't guaranteed to be null-terminated, so don't pass `sv.data()` to C functions expecting one.

            ### chars are small integers
            `'7' - '0'` is `7`; `'a' + 1` is the int `98`, and `char('a' + 1)` is `'b'`. Letters are contiguous in ASCII, so `c - 'a'` gives a 0-25 index, the basis of many frequency-count tricks. The `<cctype>` functions (`isdigit`, `isalpha`, `tolower`, `toupper`) take an `int` that must be representable as `unsigned char` or be EOF. On most platforms `char` is signed, so a byte like `'é'` in UTF-8 is negative and passing it directly is undefined. Cast first: `std::tolower(static_cast<unsigned char>(c))`, and note it returns an `int`.

            ### Parsing with string streams
            ```cpp
            std::istringstream in("UPI 250 120 30");
            std::string tag; int x, sum = 0;
            in >> tag;
            while (in >> x) sum += x;      // stops when extraction fails
            // tag == "UPI", sum == 400
            ```
            `std::ostringstream` builds strings, and `std::getline(in, field, ',')` splits on a delimiter.

            Use it when: `std::string` to own text, `std::string_view` to read it in parameters, `istringstream` to split it.
        """),
        interview=[
            card("What's the difference between `std::string` and `std::string_view`?",
                 "`std::string` owns and can modify its characters; copying it copies them. `std::string_view` is a non-owning pointer + length into characters owned elsewhere: O(1) to copy and slice, but it dangles if the owner is destroyed or reallocates.",
                 twists=["Why is returning a `string_view` to a local `std::string` a bug?",
                         "Is it safe to keep a `string_view` into a `std::string` and then `+=` to that string?"], trap=True),
            card("What does `find` return when the substring isn't there?",
                 "`std::string::npos`, the largest value of `std::size_t`. Compare against `npos`; storing the result in an `int` and testing `== -1` happens to work through conversion but hides the type mismatch.",
                 twists=["Why is `if (s.find(\"x\"))` a bug?"], trap=True),
            card("Why does `std::string s = \"Seat \" + 5;` compile and what does it do?",
                 "`\"Seat \"` decays to `const char*`, so `+ 5` is pointer arithmetic: it points 5 characters into the literal, at the terminator, and `s` becomes empty. A larger number points past the end, which is undefined. Use `std::string(\"Seat \") + std::to_string(5)` or `std::format`.",
                 twists=["Why does `\"ab\" + \"cd\"` fail to compile while `\"ab\" + 1` compiles?"]),
            card("Why should you cast to `unsigned char` before calling `std::tolower`?",
                 "The `<cctype>` functions require a value representable as `unsigned char` (or EOF). Plain `char` is often signed, so non-ASCII bytes are negative, which is undefined behaviour for these functions.",
                 twists=["A name with 'é' crashes your lowercasing routine on one machine only. Why?"]),
            card("How do you split a comma-separated line in C++?",
                 "Wrap it in `std::istringstream` and call `std::getline(in, field, ',')` in a loop; or scan with `find` and `substr` / `string_view` slices for speed. C++20 ranges also offer `std::views::split`.",
                 twists=["What does the loop give for an input ending in a comma, like \"a,b,\"?"]),
        ],
        checks=[
            predict("""
                std::string s = "kirana";
                std::cout << s.find("ra") << " " << (s.find("x") == std::string::npos) << " " << s.substr(1, 3) << "\\n";
                """, ["2 1 ira", "2 0 ira", "3 1 ira", "2 1 ir"], 0,
                    "\"ra\" starts at index 2; \"x\" isn't found so find returns npos; substr(1, 3) takes 3 chars from index 1."),
            predict("""
                std::string s = "abc";
                std::cout << s.substr(5) << "\\n";
                """, ["Error: std::out_of_range", "", "abc", "Error: RuntimeError"], 0,
                    "A start position past size() throws std::out_of_range. (A start equal to size() gives an empty string.)"),
            predict("""
                const char* c = "ab\\0cd";
                std::string s1 = c;
                std::string s2("ab\\0cd", 5);
                std::cout << s1.size() << " " << s2.size() << "\\n";
                """, ["2 5", "5 5", "2 2", "6 5"], 0,
                    "Building from a `const char*` stops at the first '\\0'; giving the length keeps all 5 chars."),
            predict("""
                char c = '7';
                std::cout << (c - '0') * 2 << " " << 'a' + 1 << " " << char('a' + 1) << "\\n";
                """, ["14 98 b", "14 b b", "77 98 b", "Error: CompileError"], 0,
                    "Char arithmetic is int arithmetic: '7' - '0' is 7, 'a' + 1 is the int 98, and casting back gives 'b'."),
            predict("""
                std::istringstream in("UPI 250 120 30");
                std::string tag;
                int x, sum = 0;
                in >> tag;
                while (in >> x) sum += x;
                std::cout << tag << " " << sum << "\\n";
                """, ["UPI 400", "UPI 250", "UPI 430", "Error: CompileError"], 0,
                    "The first `>>` reads the word, then the loop reads numbers until extraction fails at the end."),
            review("An AI wrote this to build a seat label for an IRCTC ticket. What's wrong?", """
                std::string seatLabel(int seatNo) {
                    std::string label = "Seat " + seatNo;
                    return label;
                }
                """, ["Line 2: `\"Seat \" + seatNo` is pointer arithmetic, not concatenation",
                      "Line 3: should return a reference", "Line 1: seatNo must be a string already", "Nothing is wrong"], 0,
                     "The literal decays to a pointer and moves seatNo characters forward, past the end for big numbers. Use `\"Seat \" + std::to_string(seatNo)`."),
            review("An AI wrote this to keep the first word of a message. What's the problem?", """
                std::string_view firstWord(const std::string& msg) {
                    std::string word = msg.substr(0, msg.find(' '));
                    return word;
                }
                """, ["Line 3: the view points into `word`, which is destroyed when the function returns",
                      "Line 2: substr can't take npos as a length", "Line 1: string_view can't be a return type", "Nothing is wrong"], 0,
                     "Return `std::string`, or return `std::string_view(msg).substr(0, …)` so the view points into the caller's string."),
            concept("Which comparison is true for `std::string` values?",
                    ["`\"Zebra\" < \"apple\"`", "`\"apple\" < \"Apple\"`", "`\"9\" < \"10\"`", "`\"abc\" < \"ab\"`"], 0,
                    "Comparison is by character code: 'Z' (90) comes before 'a' (97). \"9\" < \"10\" is false because '9' > '1': text compares character by character, not as numbers."),
            fill("Fill in the blank so the view drops `PNR ` and prints `4521983 7`.", """
                std::string_view sv = "PNR 4521983";
                sv.____(4);
                std::cout << sv << " " << sv.size() << "\\n";
                """, ["remove_prefix", "remove_suffix", "substr", "resize"], 0,
                 "remove_prefix(4) moves the start forward by 4 in O(1). `substr` returns a new view and leaves sv unchanged.", expect="4521983 7"),
            scenario("Your log parser takes `const std::string&` and is called with string literals millions of times, building a temporary std::string each call. What's the cheapest fix?",
                     ["Take `std::string_view` instead", "Take `std::string` by value", "Take `char*` and call strlen", "Make the strings static"], 0,
                     "A view binds to literals and strings without allocating; the function only reads, so it doesn't need ownership."),
            predict("""
                std::string s = "UPI Lite";
                for (char& c : s) c = std::tolower(static_cast<unsigned char>(c));
                s[0] = 'U';
                std::cout << s << "\\n";
                """, ["Upi lite", "upi lite", "UPI Lite", "Error: CompileError"], 0,
                    "Strings are mutable: the loop lowercases every char in place, then index 0 is set back to 'U'."),
            order("Put the lines in order so it prints `rice|dal|atta|`.", [
                "std::istringstream in(\"rice,dal,atta\");",
                "std::string item;",
                "while (std::getline(in, item, ','))",
                "    std::cout << item << \"|\";",
                "std::cout << \"\\n\";",
            ], "Make the stream, declare the field, read up to each comma, print each field.", expect="rice|dal|atta|"),
        ],
        hook=hook(
            "A `std::string` is your own notebook: you can write in it and it goes where you go. A `string_view` is pointing at a line in someone else's notebook. Fast, free, and useless once they leave with it.",
            "Own text with std::string; read it with string_view; never keep a view longer than its owner.",
        ),
        docs="https://en.cppreference.com/w/cpp/string/basic_string",
    ),
]

# ---------------------------------------------------------------- vector and arrays
TOPICS += [
    topic(
        "cpp-basics-vector", "std::vector and arrays", "core", 3, 5, 20,
        covers=[
            "std::vector basics: push_back, size, indexing, at()",
            "C arrays vs std::array vs std::vector",
            "2D vectors and how to initialise them",
            "size_t loops and the `i < v.size() - 1` underflow trap",
            "reserve vs resize",
            "Passing vectors to functions without copying",
        ],
        brief=md("""
            - `std::vector<int> v;` is a growable array: `v.push_back(5)`, `v.size()`, `v[i]`, `v.back()`, `v.pop_back()`.
            - `v[i]` is unchecked (out of range is undefined behaviour); `v.at(i)` checks and throws `std::out_of_range`.
            - `std::vector<int> v(3, 7)` is `{7, 7, 7}`; `std::vector<int> v{3, 7}` is `{3, 7}`.
            - C array `int a[5]`: fixed size, no `.size()`, decays to a pointer. `std::array<int, 5>`: fixed size, knows its size, copyable. `std::vector`: size chosen at run time.
            - 2D grid: `std::vector<std::vector<int>> g(rows, std::vector<int>(cols, 0));`.
            - `size()` is unsigned: on an empty vector `v.size() - 1` is huge.
            - `reserve(n)` sets aside capacity (size unchanged); `resize(n)` changes the size, adding zeros.
            - Pass as `const std::vector<int>&` to read, `std::vector<int>&` to modify.
            - **Trap:** `push_back` may reallocate, invalidating pointers, references and iterators to elements.
        """),
        deep=md("""
            ### The basics
            ```cpp
            std::vector<int> fares;          // empty
            fares.push_back(40);
            fares.push_back(55);
            fares.emplace_back(60);          // constructs in place; same as push_back for ints
            std::cout << fares.size() << " " << fares[1] << " " << fares.back() << "\\n"; // 3 55 60
            fares.pop_back();                // removes 60
            ```
            A vector keeps its elements **contiguous** in one heap buffer, so indexing is O(1) and iteration is cache-friendly. It tracks two numbers: **size** (elements in use) and **capacity** (room before it must grow). When `push_back` finds no room, it allocates a bigger buffer (typically 1.5x or 2x), moves the elements over and frees the old one. That's why `push_back` is amortised O(1), and why any pointer, reference or iterator into the old buffer becomes **dangling**:

            ```cpp
            std::vector<int> v{1, 2, 3};
            int& first = v[0];
            v.push_back(4);       // may reallocate
            // using `first` now is undefined behaviour if it did
            ```
            Keep indices instead of references when the vector may grow.

            ### Checked and unchecked access
            `v[i]` does no bounds check: `v[v.size()]` is undefined behaviour, which may print garbage or crash much later. `v.at(i)` throws `std::out_of_range`. `front()`/`back()` on an empty vector are undefined too. In debug builds, `-D_GLIBCXX_ASSERTIONS` (libstdc++) turns on checks for `[]`.

            ### Parentheses vs braces
            ```cpp
            std::vector<int> a(3, 7);   // {7, 7, 7}: count, value
            std::vector<int> b{3, 7};   // {3, 7}:    the elements
            std::vector<int> c(5);      // five zeros
            ```
            Braces prefer the `initializer_list` constructor whenever they can. Stage 4 covers this trap in full.

            ### Three kinds of array
            - `int a[5]`: size fixed at compile time, can't be assigned or compared as a whole, and forgets its size when passed (use `std::size(a)` only where it's declared).
            - `std::array<int, 5>`: size fixed at compile time, copies with `=`, compares with `==`, knows `.size()`.
            - `std::vector<int>`: size chosen at run time and can grow; copies, compares and knows `.size()`.

            A C array passed to a function **decays** to a pointer and loses its length. `std::array` lives wherever you declare it (on the stack for a local) with zero overhead, and works with STL algorithms. Variable-length arrays like `int a[n];` with a runtime `n` aren't standard C++; g++ accepts them as an extension, and a big `n` can overflow the stack. Use a vector.

            ### 2D grids
            ```cpp
            int rows = 3, cols = 4;
            std::vector<std::vector<int>> grid(rows, std::vector<int>(cols, 0));
            grid[2][3] = 9;
            ```
            Each row is its own heap buffer. For performance-critical grids, one flat `std::vector<int> g(rows * cols)` indexed as `g[r * cols + c]` is faster: one allocation, contiguous memory.

            ### The unsigned size trap
            `size()` returns `std::size_t`, which is unsigned. On an empty vector, `v.size() - 1` wraps to about 1.8·10¹⁹:
            ```cpp
            for (int i = 0; i < v.size() - 1; ++i)   // empty v: compares against a huge number
                if (v[i] > v[i + 1]) …               // reads out of bounds
            ```
            Write `i + 1 < v.size()` instead, or use C++20's `std::ssize(v)`, which returns a signed size.

            ### reserve vs resize
            ```cpp
            std::vector<int> v;
            v.reserve(1000);   // capacity ≥ 1000, size still 0: v[0] is UB
            v.resize(3);       // size 3, elements {0, 0, 0}
            ```
            Use `reserve` when you know roughly how many elements you'll `push_back`; it avoids repeated reallocations. Use `resize` (or the size constructor) when you want to index straight away. Mixing them up is a classic bug: `reserve(n)` then `v[i] = x` writes past the size.

            ### Passing to functions
            `void f(std::vector<int> v)` copies every element. Pass `const std::vector<int>&` to read and `std::vector<int>&` to modify. Returning a vector by value is cheap: it's moved or elided, never deep-copied. C++20's `std::span<const int>` (stage 4) accepts a vector, a `std::array` or a C array alike.

            Use it when: `std::vector` by default for any list, `std::array` for small fixed sizes known at compile time, C arrays only for interop.
        """),
        interview=[
            card("How does `std::vector::push_back` stay amortised O(1)?",
                 "When size reaches capacity, the vector allocates a buffer a constant factor larger (1.5x or 2x depending on the library) and moves the elements. Each element is moved O(1) times on average across all pushes, so the total cost of n pushes is O(n).",
                 twists=["What would push_back's complexity be if capacity grew by +10 each time instead?",
                         "Why does a reference to v[0] become invalid after a push_back?"]),
            card("What's the difference between `reserve` and `resize`?",
                 "`reserve(n)` only raises capacity; size and contents stay the same, so indexing the new space is UB. `resize(n)` changes the size, value-initialising new elements (zeros for int) or destroying extra ones.",
                 twists=["`v.reserve(5); v[0] = 1;` compiles. Is it correct?"], trap=True),
            card("`std::vector<int> v(3, 7)` vs `std::vector<int> v{3, 7}`?",
                 "Parentheses call the (count, value) constructor: three sevens. Braces prefer the initializer_list constructor: two elements, 3 and 7.",
                 twists=["What does `std::vector<int> v{5};` contain? And `v(5)`?"], trap=True),
            card("When would you use `std::array` over `std::vector`?",
                 "When the size is a small compile-time constant: `std::array` stores elements inline (no heap allocation), has zero overhead over a C array, but still copies, compares and knows its size.",
                 twists=["Why isn't `int a[n]` with a run-time `n` portable C++?"]),
            card("What's wrong with `for (int i = 0; i < v.size() - 1; ++i)`?",
                 "`v.size()` is unsigned, so on an empty vector `v.size() - 1` wraps to a huge number and the loop reads out of bounds. It also compares signed with unsigned. Use `i + 1 < v.size()` or `std::ssize(v) - 1`.",
                 twists=["Which C++20 function gives you a signed size?"]),
        ],
        checks=[
            predict("""
                std::vector<int> a(3, 7);
                std::vector<int> b{3, 7};
                std::cout << a.size() << " " << b.size() << " " << a[0] << " " << b[0] << "\\n";
                """, ["3 2 7 3", "2 2 3 3", "3 3 7 7", "2 3 3 7"], 0,
                    "Parentheses mean (count, value); braces list the elements."),
            predict("""
                std::vector<int> v{10, 20, 30};
                try {
                    std::cout << v.at(1) << " ";
                    std::cout << v.at(3) << " ";
                } catch (const std::out_of_range&) {
                    std::cout << "caught";
                }
                std::cout << "\\n";
                """, ["20 caught", "20 0 ", "20 30 ", "caught"], 0,
                    "`at(1)` prints 20; `at(3)` is past the end, so it throws std::out_of_range before printing, and the handler runs."),
            predict("""
                std::vector<int> v;
                v.reserve(10);
                std::cout << v.size() << " " << (v.capacity() >= 10);
                v.resize(3);
                std::cout << " " << v.size() << " " << v[2] << "\\n";
                """, ["0 1 3 0", "10 1 3 0", "0 1 3 10", "10 0 3 0"], 0,
                    "reserve leaves size at 0; resize(3) makes three value-initialised (zero) ints."),
            predict("""
                std::vector<int> empty;
                std::cout << (empty.size() - 1 > 1000000) << "\\n";
                """, ["1", "0", "-1", "Error: RuntimeError"], 0,
                    "size() is unsigned; 0 - 1 wraps to the largest size_t, which is far above a million."),
            predict("""
                std::vector<std::vector<int>> g(2, std::vector<int>(3, 0));
                g[1][2] = 5;
                std::cout << g.size() << " " << g[0].size() << " " << g[0][2] + g[1][2] << "\\n";
                """, ["2 3 5", "3 2 5", "2 3 10", "2 3 0"], 0,
                    "Two rows of three zeros; only g[1][2] was changed, so the sum is 5."),
            review("An AI wrote this to find whether marks ever drop between consecutive tests. What's the bug?", """
                bool everDrops(const std::vector<int>& marks) {
                    for (int i = 0; i < marks.size() - 1; ++i)
                        if (marks[i + 1] < marks[i]) return true;
                    return false;
                }
                """, ["Line 2: for an empty vector, `marks.size() - 1` wraps to a huge number and the loop reads out of bounds",
                      "Line 3: should compare with `<=`", "Line 1: marks should be passed by value", "Nothing is wrong"], 0,
                     "Write `i + 1 < marks.size()` so an empty vector simply skips the loop."),
            review("An AI wrote this to collect order ids. What's wrong?", """
                std::vector<int> ids;
                ids.reserve(3);
                for (int i = 0; i < 3; ++i)
                    ids[i] = 100 + i;
                """, ["Line 4: reserve doesn't change the size, so `ids[i]` writes past the end (UB)",
                      "Line 2: reserve must be called after the loop", "Line 4: `100 + i` overflows", "Nothing is wrong"], 0,
                     "Use `push_back(100 + i)`, or `resize(3)` / `std::vector<int> ids(3)` before indexing."),
            concept("You hold `int& top = scores[0];` and then call `scores.push_back(99);`. What is true?",
                    ["If the vector reallocated, `top` now dangles and using it is UB", "`top` is updated to the new buffer automatically",
                     "push_back never reallocates when a reference is held", "push_back throws because a reference exists"], 0,
                    "Reallocation moves elements to a new buffer and frees the old one; references don't follow."),
            fill("Fill in the type so `copy = a` works and copies all elements.", """
                ____ a{1, 2, 3};
                auto copy = a;
                copy[0] = 9;
                std::cout << a[0] << copy[0] << copy.size() << "\\n";
                """, ["std::array<int, 3>", "int[3]"], 0,
                 "std::array copies like a value. With a C array, `auto copy = a` decays to a pointer and copy.size() doesn't compile.", expect="193"),
            scenario("Your contest solution builds a 2000 x 2000 grid as `vector<vector<int>>` and is close to the time limit. What's a common speed-up?",
                     ["Store it in one flat vector of size rows*cols and index r*cols + c", "Switch to std::list",
                      "Use at() everywhere for safety", "Pass the grid by value to each function"], 0,
                     "One allocation and contiguous rows mean fewer cache misses than 2000 separate row buffers."),
            concept("Which type knows its size, can be copied with `=`, and allocates nothing on the heap?",
                    ["std::array<int, 8>", "int[8]", "std::vector<int>", "int*"], 0,
                    "std::array stores its elements inline; vector uses the heap; a C array can't be assigned or asked its size after decay."),
            order("Put the lines in order so it prints `3 60`.", [
                "std::vector<int> fares;",
                "fares.push_back(40);",
                "fares.push_back(55);",
                "fares.push_back(60);",
                "std::cout << fares.size() << \" \" << fares.back() << \"\\n\";",
            ], "Create the vector, push the three fares in order, then print size and the last element.", expect="3 60"),
        ],
        hook=hook(
            "A vector is a train that adds coaches as passengers arrive. When the platform runs out, the whole train is rebuilt on a longer platform, and anyone holding a ticket that says 'coach 1, old platform' is standing in the wrong place.",
            "Vector by default; at() when unsure; never hold references across push_back.",
        ),
        docs="https://en.cppreference.com/w/cpp/container/vector",
    ),
]

# ---------------------------------------------------------------- scope and lifetime
TOPICS += [
    topic(
        "cpp-basics-scope", "Scope, lifetime and storage duration", "core", 2, 4, 18,
        covers=[
            "Block scope, namespace scope, and shadowing",
            "Automatic, static, thread-local and dynamic storage duration",
            "static local variables and their one-time (thread-safe) initialisation",
            "Global variables and why to avoid them",
            "Header guards and #pragma once",
            "Namespaces, anonymous namespaces and internal linkage",
        ],
        brief=md("""
            - **Scope** is where a name is visible; **lifetime** (storage duration) is how long the object exists.
            - A name declared in `{ }` is visible only inside it. An inner name with the same spelling **shadows** the outer one; `::x` reaches the global.
            - **Automatic**: locals, created at the declaration, destroyed at the closing brace in reverse order.
            - **Static**: globals and `static` locals, alive for the whole program. A `static` local is initialised once, the first time control reaches it (thread-safe since C++11).
            - **Thread-local**: one copy per thread. **Dynamic**: `new`/`delete` or smart pointers decide.
            - Avoid mutable globals: any code can change them.
            - Guard headers with `#pragma once` or `#ifndef X / #define X / #endif`.
            - An anonymous namespace (or `static` at file scope) gives a name **internal linkage**: private to its `.cpp`.
            - **Trap:** returning a pointer or reference to an automatic local: its lifetime ends at the return.
        """),
        deep=md("""
            ### Scope
            ```cpp
            int x = 1;                      // namespace (global) scope
            int main() {
                int x = 2;                  // shadows the global
                {
                    int x = 3;              // shadows main's x
                    std::cout << x << ::x;  // 31: ::x is the global
                }
                std::cout << x << "\\n";    // 2
            }
            ```
            The loop variable in `for (int i = 0; …)` belongs to the loop; using `i` after it is a compile error. Shadowing is legal but a common source of bugs (a member named `count` hidden by a parameter `count`); `-Wshadow` warns.

            ### Storage duration: how long objects live
            - **Automatic.** Ordinary locals and parameters. Constructed when the declaration runs, destroyed when the block ends, in reverse order of construction. Usually on the stack, so creating them is almost free.
            - **Static.** Globals, namespace-scope variables, `static` data members and `static` locals. They exist for the whole run. Globals are initialised before `main` starts and destroyed after it returns, in reverse order.
            - **Thread-local.** `thread_local int hits = 0;` gives each thread its own copy, initialised before that thread first uses it and destroyed when the thread exits. Useful for per-thread caches and counters without locking.
            - **Dynamic.** Created with `new` and alive until `delete`. Modern code wraps it in `std::unique_ptr` or a container so the deletion is automatic (stage 2).

            Destruction order of locals is easy to see with a type that prints:
            ```cpp
            struct Noisy {
                char n;
                Noisy(char c) : n(c) { std::cout << "+" << n << " "; }
                ~Noisy() { std::cout << "-" << n << " "; }
            };
            { Noisy a('a'); Noisy b('b'); }   // +a +b -b -a
            ```
            This reverse order is what makes RAII work: later objects may depend on earlier ones, so they go first.

            ### static locals
            ```cpp
            int nextToken() {
                static int counter = 0;   // initialised once, on the first call
                return ++counter;
            }
            // nextToken(), nextToken(), nextToken() → 1 2 3
            ```
            The variable keeps its value between calls. Since C++11 the first-time initialisation is thread-safe: if two threads call it at once, one initialises and the other waits. That's the basis of the "Meyers singleton". The value itself isn't protected afterwards; `++counter` from two threads is still a data race.

            ### Why globals hurt
            A mutable global can be changed by any function in any file, so reasoning about a bug means reading the whole program. Tests can't run in parallel or in isolation. Initialisation order between globals in **different** `.cpp` files is unspecified (the "static initialisation order fiasco"): a global in `a.cpp` that uses one from `b.cpp` may see it before it's constructed. Prefer passing values as parameters, a `static` local inside a function, or `constexpr` constants (which are fine as globals because they never change).

            ### Header guards
            Including the same header twice in one translation unit would define its classes twice. Guards stop the second paste:
            ```cpp
            // ledger.hpp
            #pragma once                 // supported by every major compiler
            // or the portable form:
            #ifndef LEDGER_HPP
            #define LEDGER_HPP
            struct Entry { int amount; };
            #endif
            ```
            Guards protect one translation unit; they don't stop multiple-definition **link** errors across `.cpp` files (that's `inline`'s job).

            ### Namespaces and linkage
            Namespaces group names to avoid clashes: `namespace upi { int fee(int amt); }` is called as `upi::fee(500)`. Names with **external linkage** (ordinary functions and globals) are visible to the linker from every `.cpp`. Put helpers that only one file needs in an **anonymous namespace**:
            ```cpp
            namespace {
                int roundToPaise(double r) { return static_cast<int>(r * 100 + 0.5); }
            }
            ```
            Its names have **internal linkage**: two files can each have their own `roundToPaise` without a clash. `static` on a namespace-scope function does the same (the older spelling). Never put an anonymous namespace in a header: every includer gets its own private copy.

            Use it when: keep variables in the smallest scope, prefer automatic storage, and reach for `static` locals or anonymous namespaces before globals.
        """),
        interview=[
            card("What's the difference between scope and lifetime?",
                 "Scope is the region of code where a name can be used; lifetime is the time during which the object exists. A `static` local has block scope but lives for the whole program; a heap object has no name of its own and lives until it's deleted.",
                 twists=["Give an example of an object that is alive but not in scope.",
                         "Can an object be in scope but already dead? (A dangling reference's referent.)"]),
            card("What happens with a `static` local variable?",
                 "It's initialised the first time control passes its declaration and keeps its value across calls until the program ends. Since C++11 that initialisation is thread-safe; later reads and writes are not automatically synchronised.",
                 twists=["Two threads call a function containing `static Config cfg = load();` at the same time. How many times does `load()` run?"]),
            card("In what order are local objects destroyed?",
                 "In reverse order of construction, when their scope ends (including when an exception unwinds the stack). That guarantees an object can safely use anything constructed before it.",
                 twists=["`{ Lock l(m); File f(path); }`: which destructor runs first and why does it matter?"]),
            card("What is the static initialisation order fiasco?",
                 "The order in which globals in different translation units are dynamically initialised is unspecified, so a global that uses another file's global during its own initialisation may see it unconstructed. Fix it with a function-local static (construct on first use) or `constinit`/`constexpr` constants.",
                 twists=["Why doesn't `constexpr int kMax = 100;` suffer from it?"], trap=True),
            card("What does an anonymous namespace do?",
                 "It gives everything inside it internal linkage, so those names are private to the translation unit and can't clash with the same names in other files. It's the modern replacement for file-scope `static`.",
                 twists=["Why is putting an anonymous namespace in a header a bad idea?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                int x = 1;
                int main() {
                    int x = 2;
                    {
                        int x = 3;
                        std::cout << x << ::x;
                    }
                    std::cout << x << "\\n";
                }
                """, ["312", "322", "333", "Error: CompileError"], 0,
                    "The innermost x is 3, `::x` is the global 1, and after the block main's x (2) is visible again."),
            predict("""
                #include <iostream>
                int nextToken() {
                    static int counter = 0;
                    return ++counter;
                }
                int main() {
                    nextToken();
                    nextToken();
                    std::cout << nextToken() << "\\n";
                }
                """, ["3", "1", "0", "Error: CompileError"], 0,
                    "The static local is initialised once and keeps its value across calls."),
            predict("""
                #include <iostream>
                struct Noisy {
                    char n;
                    Noisy(char c) : n(c) { std::cout << "+" << n << " "; }
                    ~Noisy() { std::cout << "-" << n << " "; }
                };
                int main() {
                    { Noisy a('a'); Noisy b('b'); }
                    std::cout << "\\n";
                }
                """, ["+a +b -b -a", "+a +b -a -b", "+a -a +b -b", "+b +a -a -b"], 0,
                    "Locals are destroyed in reverse order of construction when the block ends."),
            predict("""
                #include <iostream>
                struct Banner { Banner() { std::cout << "init "; } };
                void visit() {
                    static Banner b;
                    std::cout << "visit ";
                }
                int main() { visit(); visit(); std::cout << "\\n"; }
                """, ["init visit visit", "init visit init visit", "visit visit", "init init visit visit"], 0,
                    "The static local is constructed the first time control reaches it, and never again."),
            predict("""
                for (int i = 0; i < 3; ++i) {}
                std::cout << i << "\\n";
                """, ["Error: CompileError", "3", "2", "0"], 0,
                    "`i` is scoped to the for statement; it doesn't exist after the loop."),
            review("An AI wrote this counter for a multi-file project, in `stats.hpp`. What's the problem?", """
                #pragma once
                namespace {
                    int requestCount = 0;
                }
                inline void record() { ++requestCount; }
                """, ["Line 2: an anonymous namespace in a header gives every .cpp its own private counter",
                      "Line 1: #pragma once is not allowed with namespaces", "Line 5: inline functions can't modify variables", "Nothing is wrong"], 0,
                     "Each translation unit gets a separate `requestCount`, so counts never add up. (And the inline `record` now differs per file, an ODR problem.) Use `inline int requestCount = 0;` in a named namespace, or keep it in one .cpp."),
            review("An AI wrote this to cache a computed price list. What's wrong?", """
                const std::vector<int>* priceList() {
                    std::vector<int> prices{40, 55, 60};
                    return &prices;
                }
                """, ["Line 3: returns the address of an automatic local that dies at the return",
                      "Line 1: the return type must be a reference", "Line 2: vectors can't be local", "Nothing is wrong"], 0,
                     "Make `prices` a `static const std::vector<int>` (built once, lives forever) or return the vector by value."),
            concept("Which variable has **static** storage duration?",
                    ["A `static int hits` inside a function", "A parameter `int n`", "A local `std::string s` in main", "An object made with `new`"], 0,
                    "Static locals live for the whole program. Parameters and locals are automatic; `new` gives dynamic storage."),
            concept("What do header guards (or `#pragma once`) prevent?",
                    ["The same header being pasted twice into one translation unit", "Multiple-definition link errors across .cpp files",
                     "Slow compilation of templates", "Name clashes between namespaces"], 0,
                    "Guards act within one translation unit. Definitions repeated across .cpp files need `inline` or moving to one .cpp."),
            scenario("A web service counts requests per worker thread and later sums them, without any locking. Which declaration fits?",
                     ["`thread_local long long hits = 0;`", "`static long long hits = 0;` inside the handler", "A global `long long hits = 0;`",
                      "`long long hits = 0;` as a local in the handler"], 0,
                     "thread_local gives each thread its own counter, so no data race; the others are shared (racy) or reset on every call."),
            fill("Fill in the keyword so the counter keeps its value between calls and prints `1 2 3`.", """
                #include <iostream>
                int tick() {
                    ____ int n = 0;
                    return ++n;
                }
                int main() {
                    std::cout << tick() << " ";
                    std::cout << tick() << " ";
                    std::cout << tick() << "\\n";
                }
                """, ["static", "const", "auto", "register"], 0,
                 "A static local is initialised once. `const` can't be incremented, `auto` resets each call, and `register` was removed in C++17.", expect="1 2 3"),
            order("Put the lines of `ledger.hpp` in order using a portable include guard.", [
                "#ifndef LEDGER_HPP",
                "#define LEDGER_HPP",
                "struct Entry { int amount; };",
                "#endif",
            ], "Test the macro, define it, then the contents, then close the guard."),
        ],
        hook=hook(
            "Scope is which rooms can hear a name being called; lifetime is how long the person is in the building. A static local is a security guard who arrives on the first day and stays until closing; an automatic local is a visitor signed out at the door.",
            "Smallest scope, automatic storage, and nothing that outlives what it points to.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/storage_duration",
    ),
]

# ---------------------------------------------------------------- enums and constants
TOPICS += [
    topic(
        "cpp-basics-enums", "enum, enum class and constants", "core", 2, 4, 16,
        covers=[
            "Unscoped enums leak their names and convert to int",
            "enum class: scoped and strongly typed",
            "Choosing the underlying type",
            "Converting enums to strings",
            "constexpr constants vs #define",
            "Flags with enums and bit operations",
        ],
        brief=md("""
            - `enum Color { Red, Green, Blue };` is **unscoped**: `Red` lands in the surrounding scope and converts to `int` (0, 1, 2) silently.
            - `enum class Status { Ok, Failed };` is **scoped**: write `Status::Ok`, and there's no implicit conversion to int. Use `static_cast<int>(s)`.
            - Pick the storage: `enum class Http : std::uint16_t { Ok = 200, NotFound = 404 };`. An `enum class` defaults to `int`.
            - C++ has no built-in enum-to-string. Write a `switch` that returns `std::string_view` (C++20 `using enum` shortens it).
            - Prefer `constexpr int kMaxSeats = 72;` over `#define MAX_SEATS 72`: it has a type, a scope and shows up in the debugger.
            - Flags: give each enumerator one bit (1, 2, 4, …) and combine with `|`, test with `&`. For `enum class`, write the operators.
            - **Trap:** two unscoped enums with an enumerator of the same name in one scope don't compile.
        """),
        deep=md("""
            ### Unscoped enums
            ```cpp
            enum Color { Red, Green, Blue };      // 0, 1, 2
            int x = Green + 1;                    // 2: converts to int silently
            Color c = static_cast<Color>(2);      // Blue
            ```
            The enumerators live in the enclosing scope. Two enums with a `Red` each (a traffic light and a fruit) in the same namespace clash. They also compare and add with plain integers without complaint, which hides mistakes like `if (color == 404)`.

            ### enum class
            ```cpp
            enum class Status { Ok, Failed, Pending };
            Status s = Status::Failed;
            // if (s == 1) …                 // compile error: no Status == int
            // std::cout << s;               // compile error: no operator<< for Status
            std::cout << static_cast<int>(s) << "\\n";   // 1
            ```
            Names are scoped (`Status::Ok`), so two enums can both have `Ok`. Comparisons and arithmetic only work between values of the same enum. You can still convert deliberately with `static_cast`, and C++23 adds `std::to_underlying(s)`.

            ### The underlying type
            Every enum is stored as some integer type. An `enum class` uses `int` unless you say otherwise; an unscoped enum without a stated type uses an implementation-chosen type big enough for its values. Name it when size or range matters:
            ```cpp
            enum class Http : std::uint16_t { Ok = 200, NotFound = 404, ServerError = 500 };
            enum class Side : char { Buy = 'B', Sell = 'S' };   // one byte, readable in a hex dump
            ```
            A fixed type is what lets an unscoped enum be forward-declared (an `enum class` always can be, as `enum class Side : char;`), and it keeps struct layouts stable for network protocols, which is why trading-system message structs do it.

            ### Enum to string
            C++20 and C++23 have no reflection (C++26 adds it), so the standard trick is a `switch`:
            ```cpp
            std::string_view name(Status s) {
                using enum Status;                // C++20: no need to write Status:: below
                switch (s) {
                    case Ok:      return "Ok";
                    case Failed:  return "Failed";
                    case Pending: return "Pending";
                }
                return "?";                       // a cast can produce values outside the list
            }
            ```
            Leaving out `default` is deliberate: with `-Wall`, adding a new enumerator makes the compiler warn about the unhandled case. For contiguous values starting at 0, a `constexpr std::array<std::string_view, 3>` indexed by the value works too.

            ### constexpr instead of #define
            ```cpp
            #define MAX_SEATS 72            // text replacement: no type, no scope
            constexpr int kMaxSeats = 72;   // a real int constant, usable at compile time
            ```
            A macro ignores namespaces and scopes, can collide with any identifier of the same spelling in any header, and disappears before the compiler sees the code, so error messages and debuggers show `72`, not a name. `constexpr` constants have a type, obey scope, and can be used as array sizes and template arguments. In a header, a namespace-scope `constexpr` variable is fine: it's `const`, so each file gets its own copy without link errors, and `inline constexpr` (C++17) makes it one shared object. Keep macros for include guards and conditional compilation.

            ### Flags
            ```cpp
            enum Perm : unsigned { Read = 1, Write = 2, Exec = 4 };
            unsigned p = Read | Exec;            // 5 (binary 101)
            bool canWrite = (p & Write) != 0;    // false
            p |= Write;                          // grant
            p &= ~Exec;                          // revoke
            ```
            Unscoped enums make this easy because they convert to integers. With `enum class` you get type safety but must define `operator|` and `operator&` yourself (a few lines each, using `std::underlying_type_t`). Either way, each enumerator must be a distinct power of two, and combined values like `Read | Write` (3) aren't named enumerators, so a `switch` on them won't match.

            Use it when: `enum class` for any closed set of states, unscoped enums only for quick bit flags, and `constexpr` for every named constant.
        """),
        interview=[
            card("What's the difference between `enum` and `enum class`?",
                 "Unscoped `enum` puts enumerators in the surrounding scope and converts them implicitly to integers. `enum class` scopes the names (`Status::Ok`), has no implicit conversion, and defaults its underlying type to `int`.",
                 twists=["Why does `if (status == 0)` compile with one and not the other?",
                         "Two libraries both define an unscoped enum with `None`. What happens when you include both?"]),
            card("Why prefer `constexpr` constants to `#define`?",
                 "A `constexpr` constant has a type, respects scope and namespaces, and is visible to the debugger and error messages. A macro is raw text substitution that ignores scope and can silently collide with other names.",
                 twists=["`#define SIZE 10` in one header breaks `std::vector::size()`-style code elsewhere. Why? (Hint: a macro named `size`.)"], trap=True),
            card("How do you print an `enum class` value's name?",
                 "Write a function that switches over the enumerators and returns a `std::string_view`; avoid a `default` so the compiler warns when a new enumerator is added. Standard reflection only arrives in C++26.",
                 twists=["Why might the switch still need a `return` after it?"]),
            card("How would you represent combinable permission flags?",
                 "Give each flag a distinct power of two and combine with `|`, test with `&`, clear with `& ~`. With an `enum class`, define the bitwise operators via `std::underlying_type_t`, or use `std::bitset` when the set is fixed.",
                 twists=["Why can't `Read = 1, Write = 2, Exec = 3` work as flags?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                enum Color { Red, Green, Blue };
                int main() {
                    std::cout << Green + 1 << " " << (Blue == 2) << "\\n";
                }
                """, ["2 1", "3 1", "Error: CompileError", "Green1 1"], 0,
                    "Unscoped enumerators convert to int silently: Green is 1 and Blue is 2."),
            predict("""
                #include <iostream>
                enum class Status { Ok, Failed };
                int main() {
                    std::cout << Status::Failed << "\\n";
                }
                """, ["Error: CompileError", "1", "Failed", "Status::Failed"], 0,
                    "A scoped enum doesn't convert to int, so there's no `<<` for it. Cast with `static_cast<int>` or write a name function."),
            predict("""
                #include <iostream>
                #include <type_traits>
                enum class Status { Ok, Failed };
                enum class Http : int { Ok = 200, NotFound = 404 };
                int main() {
                    std::cout << static_cast<int>(Status::Failed) << " "
                              << static_cast<int>(Http::NotFound) << " "
                              << std::is_same_v<std::underlying_type_t<Status>, int> << "\\n";
                }
                """, ["1 404 1", "1 1 1", "0 404 0", "Error: CompileError"], 0,
                    "Enumerators count from 0 unless given values; an enum class's underlying type defaults to int. Both enums can have `Ok` because the names are scoped."),
            predict("""
                #include <iostream>
                enum Light { Red, Green };
                enum Fruit { Apple, Red };
                int main() { std::cout << Apple << "\\n"; }
                """, ["Error: CompileError", "0", "1", "Apple"], 0,
                    "Unscoped enumerators share the enclosing scope, so the second `Red` conflicts with the first."),
            predict("""
                #include <iostream>
                enum Perm : unsigned { Read = 1, Write = 2, Exec = 4 };
                int main() {
                    unsigned p = Read | Exec;
                    std::cout << p << " " << ((p & Write) != 0) << " ";
                    p |= Write;
                    p &= ~Exec;
                    std::cout << p << "\\n";
                }
                """, ["5 0 3", "5 1 3", "7 0 3", "5 0 7"], 0,
                    "1 | 4 is 5 with no Write bit; adding Write gives 7, removing Exec leaves 3."),
            predict("""
                #include <iostream>
                #include <string_view>
                enum class Status { Ok, Failed, Pending };
                std::string_view name(Status s) {
                    using enum Status;
                    switch (s) {
                        case Ok: return "Ok";
                        case Failed: return "Failed";
                        case Pending: return "Pending";
                    }
                    return "?";
                }
                int main() { std::cout << name(Status::Pending) << "\\n"; }
                """, ["Pending", "2", "?", "Error: CompileError"], 0,
                    "C++20's `using enum` lets the case labels drop the `Status::` prefix; the switch maps the value to its name."),
            review("An AI wrote this config. What would you change first?", """
                #define TIMEOUT 30
                #define RETRIES 3
                int waitFor(int seconds) { return seconds * RETRIES; }
                """, ["Lines 1-2: use `constexpr int` constants; macros have no type or scope and can clash with any identifier",
                      "Line 3: multiplying ints overflows", "Line 1: 30 should be 30.0", "Nothing is wrong"], 0,
                     "A macro named `TIMEOUT` silently rewrites every `TIMEOUT` token in every file that sees it, including enum members and other libraries' names."),
            review("An AI wrote these permission flags. What's the bug?", """
                enum Perm : unsigned { Read = 1, Write = 2, Exec = 3 };
                bool canExec(unsigned p) { return (p & Exec) != 0; }
                """, ["Line 1: Exec = 3 isn't a single bit, so `p & Exec` is true for Read or Write alone",
                      "Line 2: should use `&&`", "Line 1: enums can't have an underlying type", "Nothing is wrong"], 0,
                     "Flags must be distinct powers of two: 1, 2, 4. 3 is Read | Write."),
            concept("Which statement about `enum class` is **NOT** true?",
                    ["Its values convert to int automatically in arithmetic", "Its enumerators are accessed as `Type::Name`",
                     "Its underlying type defaults to int", "You can choose its underlying type, e.g. `: std::uint8_t`"], 0,
                    "There's no implicit conversion; you need `static_cast` (or C++23 `std::to_underlying`)."),
            scenario("An order-entry message for an exchange must lay out a side field as one byte, 'B' or 'S'. How do you model it?",
                     ["`enum class Side : char { Buy = 'B', Sell = 'S' };`", "`bool isBuy;`", "`std::string side;`", "`#define BUY 'B'`"], 0,
                     "A fixed one-byte underlying type keeps the struct layout exact and still gives type safety."),
            fill("Fill in the blank so the scoped enum prints as its number `2`.", """
                #include <iostream>
                enum class Level { Low, Mid, High };
                int main() { std::cout << ____(Level::High) << "\\n"; }
                """, ["static_cast<int>", "static_cast<Level>", "std::to_string", "sizeof"], 0,
                 "An explicit cast to int gives the underlying value. `std::to_string` has no overload for the enum, so it doesn't compile.", expect="2"),
            order("Put the lines in order so the program prints `201`.", [
                "#include <iostream>",
                "enum class Http : int { Ok = 200, Created = 201 };",
                "constexpr Http kLast = Http::Created;",
                "int main() { std::cout << static_cast<int>(kLast) << \"\\n\"; }",
            ], "The enum must be declared before the constant that uses it, and both before main.", expect="201"),
        ],
        hook=hook(
            "An unscoped enum is a group of people all shouting their names in a crowded hall: easy to call, easy to confuse. `enum class` gives each family its own room with a nameplate: `Status::Ok` and `Http::Ok` never mix.",
            "Use enum class for states, constexpr for constants, and powers of two for flags.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/enum",
    ),
]

# ---------------------------------------------------------------- numbers
TOPICS += [
    topic(
        "cpp-basics-numbers", "Integers, floating point and numeric limits", "interview", 3, 5, 24,
        covers=[
            "Fixed-width types: int32_t, int64_t, uint8_t (and that uint8_t prints as a char)",
            "std::numeric_limits and checking for overflow before it happens",
            "Floating point: precision, NaN, infinity, comparing with a tolerance",
            "long double, and __int128 in contests",
            "Integer division and modulo with negatives; an always non-negative mod",
            "<cmath> functions and their traps (pow on integers, double to integer conversion)",
        ],
        brief=md("""
            - `int` is only guaranteed 16 bits (32 on every mainstream platform). For an exact size use `<cstdint>`: `std::int32_t`, `std::int64_t`, `std::uint8_t`.
            - `std::uint8_t` and `std::int8_t` are character types: `std::cout << std::uint8_t{65}` prints `A`. Print `+x` for the number.
            - `std::numeric_limits<T>::max()`/`min()`/`lowest()`/`epsilon()` from `<limits>`. Check `a > max - b` **before** adding.
            - `double` has about 15-17 significant digits: `0.1 + 0.2 == 0.3` is false. Compare with a tolerance.
            - `NaN != NaN`; test with `std::isnan`. Dividing a non-zero double by `0.0` gives ±infinity, not a crash.
            - `/` truncates toward zero and `%` takes the sign of the dividend: `-7 / 2 == -3`, `-7 % 2 == -1`. A non-negative mod is `((a % m) + m) % m`.
            - `std::pow` works in `double`; for integers write a loop or fast power.
            - **Trap:** `long long x = 1e18 + 1;` is computed in `double` and loses the `+ 1`.
        """),
        deep=md("""
            ### How big is an int?
            The standard sets minimum ranges: `short` and `int` at least 16 bits, `long` at least 32, `long long` at least 64. On every desktop and server platform today, `int` is 32 bits and `long long` is 64; `long` is 64 on Linux/macOS but 32 on Windows. That last difference has broken real code moved between systems. When the size matters (file formats, network messages, hashing), use the fixed-width types from `<cstdint>`:

            ```cpp
            std::int32_t  qty   = 2'000'000'000;   // ' separates digits (C++14)
            std::int64_t  paise = 9'000'000'000'000LL;
            std::uint8_t  flags = 0b1010'0001;
            ```

            Since C++20 every signed integer type is two's complement (the `intN_t` types always were), so `int32_t` holds −2³¹ to 2³¹−1. Overflow is still **undefined**; the representation rule doesn't change that.

            `std::uint8_t` is (on every real platform) a typedef for `unsigned char`, so streams print it as a character:
            ```cpp
            std::uint8_t level = 65;
            std::cout << level << " " << +level << "\\n";   // A 65   (unary + promotes to int)
            ```

            ### numeric_limits and overflow checks
            ```cpp
            #include <limits>
            std::numeric_limits<int>::max();        // 2147483647
            std::numeric_limits<double>::lowest();  // most negative double (min() is the smallest positive one!)
            std::numeric_limits<double>::epsilon(); // ~2.22e-16: gap between 1.0 and the next double
            ```
            Signed overflow is UB, so you can't add and then look at the result. Check first:
            ```cpp
            bool addWouldOverflow(int a, int b) {
                if (b > 0) return a > std::numeric_limits<int>::max() - b;
                return a < std::numeric_limits<int>::min() - b;
            }
            ```
            GCC and Clang also offer `__builtin_add_overflow(a, b, &out)`, and `-fsanitize=undefined` reports overflow at run time. The everyday fix is simpler: compute in a wider type. `1LL * a * b` multiplies in `long long` before overflow can happen; `long long r = a * b;` with `int a, b` overflows first and converts after.

            ### Floating point
            A `double` is a 64-bit IEEE 754 number: 53 bits of mantissa, about 15-17 significant decimal digits. Most decimals like 0.1 have no exact binary form:
            ```cpp
            std::cout << std::setprecision(17) << 0.1 + 0.2 << "\\n";   // 0.30000000000000004
            bool same = std::abs((0.1 + 0.2) - 0.3) < 1e-9;           // true
            ```
            Choose the tolerance to fit the scale of your numbers; for values of very different sizes use a relative check like `std::abs(a - b) <= 1e-9 * std::max(std::abs(a), std::abs(b))`. Integers are exact in a double only up to 2⁵³ (about 9·10¹⁵), so `long long` values above that lose their low digits when converted. That's the reason `long long x = 1e18 + 1;` stores 10¹⁸: `1e18` is a double literal and the `+ 1` vanishes in rounding.

            Special values: `1.0 / 0.0` is `inf`, `0.0 / 0.0` and `std::sqrt(-1.0)` are **NaN**. NaN compares unequal to everything including itself, so `x == x` is false for NaN; use `std::isnan(x)`. Integer division by zero, by contrast, is undefined behaviour (typically a crash). Never store money in a `double`: use integer paise or cents.

            ### long double and __int128
            `long double` is at least as precise as `double`: 80-bit extended on x86 Linux with GCC, but the same as `double` with MSVC. Don't rely on it portably. In contests, GCC and Clang provide `__int128` (128-bit integers) for products that overflow 64 bits, for example `a * b % m` with `a, b, m` near 10¹⁸:
            ```cpp
            long long mulmod(long long a, long long b, long long m) {
                return static_cast<long long>(static_cast<__int128>(a) * b % m);
            }
            ```
            It's not standard C++, `std::cout` can't print it directly, and MSVC doesn't have it.

            ### Division and modulo with negatives
            Since C++11, `/` truncates toward zero and `a % b` has the sign of `a`, so `(a / b) * b + a % b == a` always holds:
            ```cpp
            -7 / 2   // -3      (Python gives -4)
            -7 % 2   // -1      (Python gives 1)
             7 % -2  //  1
            ```
            That breaks code like `hash % buckets` with a negative hash, or "is odd" checks written as `x % 2 == 1` (false for −3). Use `x % 2 != 0`, and for a mathematical mod in `[0, m)` write `((a % m) + m) % m`. `INT_MIN / -1` and `INT_MIN % -1` overflow: undefined.

            ### <cmath> traps
            - `std::pow(10, 2)` computes in `double`. Results are usually exact for small cases, but `static_cast<int>(std::pow(x, k))` has historically produced 99 for 100 on some compilers, and it's useless above 2⁵³. Write integer power by repeated multiplication or fast exponentiation.
            - Converting a double to an integer **truncates toward zero** (`static_cast<int>(-2.7)` is −2); use `std::floor`, `std::ceil`, `std::round` or `std::llround` to choose. Converting a double that's out of the integer's range is UB.
            - `std::abs(INT_MIN)` overflows. `std::abs` on a `long long` needs the `long long` overload (include `<cstdlib>`/`<cmath>`; don't call C's `abs`, which takes `int`).
            - `std::sqrt` of a perfect square can come back as 4.9999999 after earlier arithmetic: when you need an integer square root, adjust: `long long r = std::sqrt(n); while (r * r > n) --r; while ((r + 1) * (r + 1) <= n) ++r;`.

            Use it when: fixed-width types for formats, `long long` for sums and products, integers for money, and a tolerance whenever you compare doubles.
        """),
        interview=[
            card("Why is `0.1 + 0.2 == 0.3` false, and how do you compare doubles?",
                 "0.1, 0.2 and 0.3 have no exact binary representation, so their rounded sum differs from the rounded 0.3 in the last bit. Compare with a tolerance: absolute `|a − b| < eps` for numbers near 1, relative `|a − b| <= eps·max(|a|, |b|)` across scales.",
                 twists=["Why is `epsilon()` itself usually the wrong tolerance?",
                         "Which double comparison always returns false even for the same variable?"]),
            card("What do `-7 / 2` and `-7 % 2` give in C++?",
                 "−3 and −1: division truncates toward zero and the remainder takes the dividend's sign (guaranteed since C++11). Python gives −4 and 1 because it floors.",
                 twists=["Why is `if (x % 2 == 1)` a wrong odd test?", "Write a mod that's always in [0, m)."], trap=True),
            card("How do you detect integer overflow in C++?",
                 "Check before the operation, because signed overflow is undefined after the fact: `a > INT_MAX - b` for addition. Or compute in a wider type, use `__builtin_add_overflow`/`__builtin_mul_overflow` on GCC/Clang, and catch mistakes in testing with `-fsanitize=undefined`.",
                 twists=["`int a = 50000, b = 50000; long long c = a * b;` What's wrong and how do you fix it in one token?"], trap=True),
            card("Why does `std::cout << std::uint8_t{65}` print `A`?",
                 "`uint8_t` is a typedef for `unsigned char` on real platforms, and streams treat char types as characters. Print `+x` or `static_cast<int>(x)` to see the number.",
                 twists=["A byte parser reads `std::int8_t` values from `std::cin >> v` and gets wrong numbers. Why?"]),
            card("When would you use `__int128`?",
                 "In contests or GCC/Clang-only code, to hold intermediate products beyond 64 bits, such as `a * b % m` with operands near 10¹⁸. It's a compiler extension, not standard, and has no stream operator.",
                 twists=["What's the portable alternative for 64-bit mulmod? (Split into halves or use a binary multiply loop.)"]),
            card("Why is `long long x = 1e18 + 1;` wrong?",
                 "`1e18` is a double, so the sum is done in double, which can't represent 10¹⁸ + 1 (doubles are exact only up to 2⁵³). The `+ 1` is lost. Write integer literals: `1'000'000'000'000'000'001LL` or `1000000000000000000LL + 1`.",
                 twists=["Is `int n = 1e9;` safe? Is `int n = 1e10;`?"], trap=True),
        ],
        checks=[
            predict("""
                std::cout << -7 / 2 << " " << -7 % 2 << " " << 7 % -2 << "\\n";
                """, ["-3 -1 1", "-4 1 -1", "-3 1 1", "-4 -1 1"], 0,
                    "Division truncates toward zero; the remainder has the sign of the left operand."),
            predict("""
                int a = -7, m = 3;
                std::cout << a % m << " " << ((a % m) + m) % m << "\\n";
                """, ["-1 2", "2 2", "-1 -1", "1 2"], 0,
                    "`-7 % 3` is -1; adding m and taking % again maps it into [0, 3)."),
            predict("""
                std::cout << (0.1 + 0.2 == 0.3) << " " << (std::abs(0.1 + 0.2 - 0.3) < 1e-9) << "\\n";
                """, ["0 1", "1 1", "0 0", "1 0"], 0,
                    "The exact comparison fails by one rounding step; the tolerance comparison succeeds."),
            predict("""
                double n = std::numeric_limits<double>::quiet_NaN();
                std::cout << (n == n) << (n != n) << std::isnan(n) << "\\n";
                """, ["011", "100", "111", "001"], 0,
                    "NaN is unequal to everything, itself included. `std::isnan` is the reliable test."),
            predict("""
                std::uint8_t level = 65;
                std::cout << level << " " << +level << "\\n";
                """, ["A 65", "65 65", "A A", "65 A"], 0,
                    "uint8_t is unsigned char, which streams print as a character; unary + promotes it to int."),
            predict("""
                long long a = 1e18 + 1;
                std::cout << a % 10 << "\\n";
                """, ["0", "1", "Error: CompileError", "8"], 0,
                    "The addition is done in double, which can't represent 10¹⁸ + 1, so a is exactly 10¹⁸."),
            review("An AI wrote this to compute the total value of an order book. What's the bug?", """
                long long notional(int price, int qty) {
                    long long total = price * qty;
                    return total;
                }
                """, ["Line 2: `price * qty` is computed in int and can overflow before it's stored in long long",
                      "Line 1: price should be double", "Line 3: returning a long long copies it", "Nothing is wrong"], 0,
                     "Widen first: `1LL * price * qty` or `static_cast<long long>(price) * qty`."),
            review("An AI wrote this to check if a number is odd. Which input breaks it?", """
                bool isOdd(int x) {
                    return x % 2 == 1;
                }
                """, ["Negative odd numbers: -3 % 2 is -1, so it returns false",
                      "Zero: 0 % 2 is undefined", "Large even numbers overflow", "Nothing is wrong"], 0,
                     "The remainder takes the dividend's sign. Test `x % 2 != 0` instead."),
            concept("What does `std::numeric_limits<double>::min()` return?",
                    ["The smallest positive normalised double (about 2.2e-308)", "The most negative double", "0.0", "-infinity"], 0,
                    "For floating types `min()` is the smallest positive normal value; use `lowest()` for the most negative one."),
            scenario("A wallet app stores balances as `double` rupees. After many small UPI transfers, a user's ₹100.00 shows as ₹99.99999999. What's the fix?",
                     ["Store amounts as integer paise (e.g. int64_t) and format for display", "Use float to save memory",
                      "Round to 2 decimals after every operation and keep double", "Use long double"], 0,
                     "Decimal money isn't exact in binary floating point. Integers in the smallest unit are exact."),
            fill("Fill in the blank so the product is computed in 64 bits and `c` holds 2500000000.", """
                int a = 50000, b = 50000;
                long long c = ____ * a * b;
                std::cout << c << "\\n";
                """, ["1LL", "1", "static_cast<int>(1LL)"], 0,
                 "`1LL * a` is long long, so the rest of the multiplication happens in 64 bits. With an int on the left the whole product is int and overflows (UB) before it is widened for `c`."),
            order("Put the lines in order: it checks for overflow before adding and prints `overflow`.", [
                "int a = std::numeric_limits<int>::max();",
                "int b = 1;",
                "if (a > std::numeric_limits<int>::max() - b)",
                "    std::cout << \"overflow\\n\";",
                "else",
                "    std::cout << a + b << \"\\n\";",
            ], "Set up the values, test against max - b, and add only when it's safe.", expect="overflow"),
        ],
        hook=hook(
            "An integer is a cash counter: exact to the last paisa, but it has only so many digits before it rolls over. A double is a measuring tape: it covers huge distances, but every reading is rounded to the nearest mark.",
            "Integers for counting and money, doubles for measuring, and never == on doubles.",
        ),
        docs="https://en.cppreference.com/w/cpp/types/numeric_limits",
    ),
]

# ---------------------------------------------------------------- bits
TOPICS += [
    topic(
        "cpp-basics-bits", "Bit manipulation and <bit>", "interview", 3, 5, 24,
        covers=[
            "AND, OR, XOR, NOT, shifts, and their undefined cases",
            "Set, clear, toggle and test a bit",
            "popcount, countl_zero, countr_zero, bit_width, has_single_bit (C++20 <bit>)",
            "Powers-of-two tricks: n & (n - 1), x & -x, subset enumeration",
            "std::bitset",
            "Signed shift pitfalls and promotion of small types",
        ],
        brief=md("""
            - `&` both bits, `|` either, `^` exactly one, `~` flips all. `x << k` multiplies by 2ᵏ, `x >> k` divides by 2ᵏ rounding down.
            - Bit `i`: set `x |= 1u << i`, clear `x &= ~(1u << i)`, toggle `x ^= 1u << i`, test `(x >> i) & 1u`.
            - A shift count that's negative or ≥ the width is **undefined**: `1 << 40` is UB, `1LL << 40` is fine.
            - `n & (n - 1)` clears the lowest set bit, so `n > 0 && (n & (n - 1)) == 0` tests a power of two. `x & -x` isolates the lowest set bit.
            - `<bit>` (C++20): `std::popcount`, `std::countl_zero`, `std::countr_zero`, `std::bit_width`, `std::has_single_bit`. Unsigned types only.
            - `std::bitset<N>`: fixed-size bits with `count()`, `test()`, `flip()`.
            - `a ^ a == 0`, so XOR cancels pairs.
            - **Trap:** `~` and shifts promote small types: `~std::uint8_t{15}` is the int `-16`, not 240.
        """),
        deep=md("""
            ### The operators
            ```cpp
            unsigned a = 0b1100, b = 0b1010;
            a & b    // 0b1000 = 8
            a | b    // 0b1110 = 14
            a ^ b    // 0b0110 = 6
            ~a       // every bit flipped: 4294967283 for a 32-bit unsigned
            a << 2   // 0b110000 = 48  (× 4)
            a >> 2   // 0b11 = 3       (÷ 4, rounding down)
            ```
            Do bit work on **unsigned** types. The rules are simpler, and `<bit>` insists on it.

            ### What's undefined, what changed in C++20
            - Shift count negative, or ≥ the width of the (promoted) left operand: **undefined**. `1 << 32` with 32-bit int is UB; `1u << 31` is fine; `1LL << 40` is fine.
            - Since C++20 signed integers are two's complement and shifts of signed values are defined: `-1 << 1` is `-2`, `-8 >> 1` is `-4` (arithmetic shift, sign bit copied in), and `1 << 31` gives `INT_MIN`. Before C++20 left-shifting a negative value was UB and right-shifting it was implementation-defined, so older code and many interviewers still treat them as unsafe.
            - The literal `1` is an `int`. In `x |= 1 << i` with `long long x` and `i` up to 62, the shift is done in int: UB for `i ≥ 32`. Write `1LL << i` (or `1ULL << i`).

            ### Promotion surprises
            Small types are promoted to `int` before `~`, `<<` and friends:
            ```cpp
            std::uint8_t c = 0b0000'1111;
            auto t = ~c;                       // int, value -16, not 240
            std::uint8_t back = ~c;            // 240 after converting back to 8 bits
            ```
            Interviewers like this one because it combines bit operations with conversions.

            ### Set, clear, toggle, test
            ```cpp
            unsigned f = 0;
            f |= 1u << 3;          // set bit 3      → 8
            f |= 1u << 0;          // set bit 0      → 9
            f &= ~(1u << 3);       // clear bit 3    → 1
            f ^= 1u << 5;          // toggle bit 5   → 33
            bool on = (f >> 5) & 1u;   // test bit 5 → true
            ```
            Precedence again: `f & 1u << 5 == 0` parses badly. Bracket each step.

            ### Classic tricks
            - `n & (n - 1)` drops the lowest set bit. Repeating it counts set bits in O(number of ones) (Kernighan's method). `n > 0 && (n & (n - 1)) == 0` means n is a power of two.
            - `x & -x` keeps only the lowest set bit (12 → 4). It's the step inside a Fenwick tree.
            - XOR facts: `a ^ a == 0`, `a ^ 0 == a`, order doesn't matter. So XOR-ing every value in `{4, 7, 4, 9, 7}` leaves 9, in O(n) time and O(1) space.
            - Subsets as bitmasks: with n ≤ 20 items, `for (int mask = 0; mask < (1 << n); ++mask)` visits every subset; bit i says whether item i is in. Submasks of `m`: `for (int s = m; s; s = (s - 1) & m)`.
            - `x >> 1` for unsigned is floor division by 2; for negative signed values it rounds toward −∞, unlike `/ 2` which rounds toward 0 (`-7 >> 1` is −4, `-7 / 2` is −3).

            ### <bit> in C++20
            ```cpp
            std::popcount(13u);                 // 3   (1101)
            std::countr_zero(12u);              // 2   trailing zeros of 1100
            std::countl_zero(std::uint32_t{1}); // 31  leading zeros in 32 bits
            std::bit_width(10u);                // 4   bits needed for 1010 (floor(log2) + 1)
            std::has_single_bit(64u);           // true: power of two
            std::bit_ceil(5u);                  // 8   next power of two ≥ 5
            std::bit_floor(10u);                // 8
            std::rotl(std::uint8_t{0b1000'0001}, 1); // 0b0000'0011
            ```
            They compile to single CPU instructions (`popcnt`, `lzcnt`, `tzcnt`) where available. Passing an `int` doesn't compile; cast to unsigned. Older code uses GCC's `__builtin_popcount` and `__builtin_clz`, which are undefined for 0 (`clz`/`ctz`), while the standard functions handle 0.

            ### std::bitset
            ```cpp
            std::bitset<8> seats(13);       // 00001101
            seats.count();                  // 3 booked
            seats.test(2);                  // true
            seats.flip(1);                  // 00001111
            std::cout << seats << "\\n";    // prints the bits, highest first
            ```
            The size is fixed at compile time. It's compact (one bit per flag), supports `& | ^ << >>` on whole sets, and is a common speed-up in contests: `bitset<N>` operations work 64 bits at a time, so an O(n²) DP over booleans becomes O(n²/64). `test()` checks bounds and throws; `[]` doesn't. For a size chosen at run time, use `std::vector<bool>` or `boost::dynamic_bitset`.

            ### Where it shows up
            Permission and feature flags, network protocol headers, chess engines (bitboards), Bloom filters, hash functions, low-latency order books that pack fields into one 64-bit word, and DP over subsets in interviews (travelling salesman for n ≤ 16, assignment problems).

            Use it when: sets of up to 64 small flags, power-of-two arithmetic, or subset enumeration. Use unsigned types and `<bit>` functions rather than hand-rolled loops.
        """),
        interview=[
            card("How do you check whether a number is a power of two?",
                 "`n > 0 && (n & (n - 1)) == 0`: a power of two has exactly one set bit, and `n - 1` flips that bit and all bits below it. In C++20, `std::has_single_bit(n)` for unsigned n.",
                 twists=["Why does the check need `n > 0`?", "What does `n & (n - 1)` do to 12, and why is that useful for counting bits?"]),
            card("Find the one number that appears once when every other appears twice.",
                 "XOR all the values: pairs cancel because `a ^ a = 0` and XOR is commutative and associative, leaving the single value. O(n) time, O(1) extra space.",
                 twists=["Now every number appears three times except one. (Count each bit position mod 3.)",
                         "Two numbers appear once and the rest twice. How do you find both? (Split by the lowest set bit of their XOR.)"]),
            card("Which shifts are undefined behaviour in C++20?",
                 "Shifting by a negative amount or by at least the bit width of the promoted left operand. Shifting negative signed values is defined since C++20 (two's complement); before C++20 left-shifting a negative was UB.",
                 twists=["`long long mask = 1 << 40;` Is it fine? Why not?", "Is `-1 >> 1` implementation-defined in C++20?"], trap=True),
            card("What does `x & -x` compute?",
                 "The lowest set bit of x as a value (12 → 4), because in two's complement `-x` is `~x + 1`, which flips every bit above the lowest one. Fenwick trees use it to step between nodes.",
                 twists=["Write `x & -x` without using negation."]),
            card("What's `~` applied to a `std::uint8_t` holding 15?",
                 "The `uint8_t` is promoted to `int` first, so `~` flips 32 bits and gives the int −16. Assigning back to a `uint8_t` truncates to 240.",
                 twists=["Why does `if (~c == 240)` fail for `std::uint8_t c = 15`?"], trap=True),
            card("When would you reach for `std::bitset`?",
                 "For a fixed-size set of flags known at compile time: it packs bits densely, supports whole-set `& | ^` and shifts that work a machine word at a time, and offers `count`, `test`, `set`, `reset`. That gives a ~64x speed-up for boolean DP or reachability in contests.",
                 twists=["How would you compute subset-sum reachability up to 10⁵ with a bitset in one loop?"]),
        ],
        checks=[
            predict("""
                unsigned f = 0;
                f |= 1u << 3;
                f |= 1u << 0;
                f &= ~(1u << 3);
                f ^= 1u << 5;
                std::cout << f << " " << ((f >> 5) & 1u) << "\\n";
                """, ["33 1", "41 1", "33 0", "9 1"], 0,
                    "Set bits 3 and 0 (9), clear bit 3 (1), toggle bit 5 on (33), and bit 5 tests true."),
            predict("""
                int x = 12;
                std::cout << (x & -x) << " " << (x & (x - 1)) << "\\n";
                """, ["4 8", "8 4", "4 11", "12 0"], 0,
                    "12 is 1100: `x & -x` keeps the lowest set bit (4); `x & (x - 1)` clears it (8)."),
            order("Every ticket id appears twice except one. Put the lines in order so it prints the unpaired id `9`.", [
                "int ids[] = {4, 7, 4, 9, 7};",
                "int r = 0;",
                "for (int v : ids) r ^= v;",
                "std::cout << r << \"\\n\";",
            ], "Start from 0 (XOR's identity), XOR every id so pairs cancel, then print what's left.", expect="9"),
            predict("""
                std::cout << std::popcount(13u) << " " << std::countr_zero(12u) << " "
                          << std::bit_width(10u) << " " << std::bit_ceil(5u) << "\\n";
                """, ["3 2 4 8", "3 2 3 8", "2 2 4 4", "3 3 4 8"], 0,
                    "13 = 1101 has 3 ones; 12 = 1100 has 2 trailing zeros; 10 = 1010 needs 4 bits; the next power of two ≥ 5 is 8."),
            predict("""
                std::cout << std::popcount(13) << "\\n";
                """, ["Error: CompileError", "3", "-3", "Error: RuntimeError"], 0,
                    "The <bit> functions are constrained to unsigned integer types; `13` is an int."),
            predict("""
                std::uint8_t c = 0b00001111;
                auto t = ~c;
                std::uint8_t back = ~c;
                std::cout << t << " " << +back << "\\n";
                """, ["-16 240", "240 240", "-16 -16", "15 240"], 0,
                    "c is promoted to int before `~`, so t is the int -16; storing it back in 8 bits keeps 240."),
            predict("""
                std::bitset<8> seats(13);
                seats.flip(1);
                std::cout << seats << " " << seats.count() << " " << seats.test(7) << "\\n";
                """, ["00001111 4 0", "11110000 4 0", "00001101 3 0", "00001111 4 1"], 0,
                    "13 is 00001101; flipping bit 1 gives 00001111, four ones, and bit 7 is clear."),
            review("An AI wrote this to set bit `i` (0 ≤ i < 64) of a 64-bit mask. What's wrong?", """
                void setBit(unsigned long long& mask, int i) {
                    mask |= 1 << i;
                }
                """, ["Line 2: `1 << i` is an int shift, undefined for i ≥ 32; use `1ULL << i`",
                      "Line 2: should be `&=`", "Line 1: mask must be passed by value", "Nothing is wrong"], 0,
                     "The literal 1 is an int, so the shift happens in 32 bits before being widened."),
            review("An AI wrote this power-of-two check. Which input gives the wrong answer?", """
                bool isPowerOfTwo(int n) {
                    return (n & (n - 1)) == 0;
                }
                """, ["n = 0: it returns true, but 0 isn't a power of two",
                      "n = 1: it returns false", "n = 1024: it returns false", "Nothing is wrong"], 0,
                     "0 & -1 is 0. Add `n > 0 &&` (and note n = INT_MIN would make `n - 1` overflow)."),
            concept("In C++20, which of these is still **undefined behaviour** for a 32-bit `int x = 1`?",
                    ["`x << 32`", "`-x << 1`", "`-8 >> 1`", "`x << 31`"], 0,
                    "Shift counts must be below the width. Shifting negative or into the sign bit became defined in C++20."),
            scenario("A booking system tracks which of 64 seats in a coach are taken and must answer 'how many free?' millions of times per second. What's a good representation?",
                     ["One `std::uint64_t` mask, answering with `64 - std::popcount(mask)`", "A `std::vector<std::string>` of seat names",
                      "A `std::map<int, bool>`", "64 separate bool variables"], 0,
                     "One word holds every seat and popcount is a single instruction."),
            fill("Fill in the loop step so it lists every non-empty submask of 0b101 and prints `5 4 1`.", """
                int mask = 0b101;
                for (int s = mask; s; s = ____) std::cout << s << " ";
                std::cout << "\\n";
                """, ["(s - 1) & mask", "s - 1", "s >> 1", "s & (s - 1)"], 0,
                 "Subtracting 1 and masking jumps to the next smaller submask. Plain `s - 1` visits non-submasks like 3 and 2.", expect="5 4 1"),
        ],
        hook=hook(
            "An unsigned int is a row of light switches. OR flips one on, AND with a hole-punched card turns one off, XOR toggles it, and popcount just counts how many lights are lit.",
            "Unsigned types, bracketed tests, 1ULL for wide shifts, and <bit> instead of loops.",
        ),
        docs="https://en.cppreference.com/w/cpp/header/bit",
    ),
]

# ---------------------------------------------------------------- files and streams
TOPICS += [
    topic(
        "cpp-basics-files", "File and stream I/O", "core", 2, 4, 18,
        covers=[
            "ifstream, ofstream and fstream (and their open modes)",
            "Reading a file line by line, and the `while (!eof())` bug",
            "Checking stream state: good, fail, eof, bad, clear",
            "Binary I/O with read and write",
            "Redirecting input in contests (freopen)",
            "RAII closes files for you",
        ],
        brief=md("""
            - `<fstream>` gives `std::ifstream` (read), `std::ofstream` (write) and `std::fstream` (both). They work like `cin`/`cout`: `in >> x`, `out << x`.
            - Check that opening worked: `if (!in) { … }`. A missing file doesn't throw.
            - `std::ofstream` **truncates** by default; open with `std::ios::app` to append, `std::ios::binary` for raw bytes.
            - Read lines with `while (std::getline(in, line)) { … }`. Loop on the read itself, not on `eof()`.
            - Stream state flags: `fail()` (a read didn't work), `eof()` (hit the end), `bad()` (I/O error). After a failure every read does nothing until you call `clear()`.
            - Binary: `out.write(reinterpret_cast<const char*>(&x), sizeof x)` and `in.read(…)`.
            - Contests that read from a file: `freopen("input.txt", "r", stdin);` then keep using `cin`.
            - The destructor flushes and closes the file: no `close()` needed when the stream goes out of scope.
            - **Trap:** `while (!in.eof()) { in >> x; … }` runs one extra time with a failed read.
        """),
        deep=md("""
            ### Opening and writing
            ```cpp
            #include <fstream>
            {
                std::ofstream out("orders.csv");              // creates or truncates
                if (!out) { std::cerr << "cannot open\\n"; return 1; }
                out << "id,amount\\n" << 1 << ',' << 250 << '\\n';
            }                                                 // flushed and closed here
            std::ofstream log("app.log", std::ios::app);      // appends
            ```
            Open modes combine with `|`: `std::ios::in`, `out`, `app` (always write at the end), `trunc`, `binary`, `ate` (start at the end). An `fstream` opened with `in | out` on a file that doesn't exist fails rather than creating it; add `trunc` or create it with an `ofstream` first. Paths are relative to the program's **current working directory**, not the source file, which is why "it works in my IDE but not from the terminal" happens. C++17's `std::filesystem` (stage 4) builds and checks paths.

            ### Reading
            ```cpp
            std::ifstream in("orders.csv");
            std::string line;
            std::getline(in, line);                 // skip the header
            while (std::getline(in, line)) {        // stops cleanly at the end
                std::istringstream row(line);
                std::string id, amount;
                std::getline(row, id, ',');
                std::getline(row, amount, ',');
                // …
            }
            ```
            `std::getline` and `>>` return the stream, and a stream converts to `false` once a read fails, so the read itself is the loop condition. That's the correct shape for every input loop: `while (in >> x)`, `while (std::getline(in, line))`.

            ### The eof() bug
            ```cpp
            while (!in.eof()) {   // wrong
                in >> x;          // on the last pass this read fails…
                total += x;       // …and x (set to 0 since C++11) is used anyway
                ++count;          // count is one too many if the file ends with a newline
            }
            ```
            `eof()` becomes true only **after** a read tries to go past the end. If the file ends with `"30\\n"`, reading 30 stops at the newline without hitting the end, so the loop runs once more, the read fails, and the body uses a stale value.

            ### Stream state
            Every stream carries flags:
            - `good()`: nothing went wrong yet.
            - `eof()`: a read reached the end of input.
            - `fail()`: a read couldn't produce a value (letters where a number was expected), or the file didn't open. Also true when `bad()` is.
            - `bad()`: a real I/O error (disk failure).

            Once `fail` is set, every later read silently does nothing. Recover with `in.clear()`, then skip the bad input (`in.ignore(…)` or read it into a string):
            ```cpp
            std::istringstream in("5 x 7");
            int a = 0, b = 0;
            in >> a >> b;            // a = 5; reading b fails on "x", b becomes 0
            in.clear();              // reset the flags
            std::string junk;
            in >> junk >> b;         // junk = "x", b = 7
            ```
            You can ask a stream to throw instead with `in.exceptions(std::ios::failbit | std::ios::badbit);`, but most code checks the state.

            ### Binary I/O
            Text mode writes numbers as digits; binary mode writes their bytes:
            ```cpp
            std::int64_t price = 99'500;
            std::ofstream out("tick.bin", std::ios::binary);
            out.write(reinterpret_cast<const char*>(&price), sizeof price);

            std::int64_t back = 0;
            std::ifstream in("tick.bin", std::ios::binary);
            in.read(reinterpret_cast<char*>(&back), sizeof back);
            ```
            It's compact and fast (market-data recorders store ticks this way), but the bytes depend on the machine: endianness and the struct's padding change between platforms. Use fixed-width types, write fields one by one, and document the byte order. `in.gcount()` tells how many bytes the last `read` got. On Windows, forgetting `std::ios::binary` translates `\\n` bytes and corrupts the data.

            ### Contests and redirection
            Judges give input on stdin, but some (older USACO problems, some college judges) use files. Keep your `cin` code and redirect:
            ```cpp
            #ifndef ONLINE_JUDGE
            freopen("input.txt", "r", stdin);
            freopen("output.txt", "w", stdout);
            #endif
            ```
            From the shell, `./app < input.txt > output.txt` does the same without code changes.

            ### RAII
            A stream opens its file in the constructor and closes it in the destructor, flushing pending output first. When the stream goes out of scope (normally or because an exception is thrown), the file is closed. Call `close()` only when you need the file closed earlier, for example before reopening it or reading back what you wrote in the same scope. Holding an `ofstream` open while another part of the program reads the same file is a common reason the reader sees an empty file: the data is still in the buffer.

            Use it when: loop on the read, check the stream after opening, scope streams tightly so RAII flushes them.
        """),
        interview=[
            card("Why is `while (!file.eof())` the wrong way to read a file?",
                 "`eof()` only becomes true after a read has failed at the end, so the loop body runs one extra time with a failed read and uses a stale or zeroed value. Loop on the read itself: `while (file >> x)` or `while (std::getline(file, line))`.",
                 twists=["A program counts 4 lines in a 3-line file that ends with a newline. Explain."], trap=True),
            card("What happens to a stream after a failed read?",
                 "Its `failbit` is set and every later operation does nothing until `clear()` is called; the bad characters are still in the buffer, so you also need to skip them (`ignore` or read them into a string).",
                 twists=["The user types 'abc' for an age prompt and your retry loop spins forever. Why?"]),
            card("Do you need to call `close()` on an `ofstream`?",
                 "Usually not: the destructor flushes and closes it when it goes out of scope, which also covers exceptions. Close explicitly only when the file must be finished before the stream's scope ends, such as reading it back or renaming it.",
                 twists=["You write to a file and read it back in the same function, but the read sees nothing. What's going on?"]),
            card("What are the pitfalls of binary file I/O in C++?",
                 "Byte layout depends on the platform: endianness, the sizes of types like `long`, and struct padding. Use fixed-width types, write fields individually in a documented byte order, and open with `std::ios::binary` so no newline translation happens.",
                 twists=["Why is `out.write((char*)&order, sizeof(Order))` risky for a struct with a `std::string` member?"], trap=True),
        ],
        checks=[
            predict("""
                std::istringstream in("10 20 30\\n");
                int x, n = 0;
                while (!in.eof()) { in >> x; ++n; }
                std::cout << n << "\\n";
                """, ["4", "3", "Error: RuntimeError", "0"], 0,
                    "After reading 30, the newline is still there, so eof isn't set yet. The loop runs a fourth time with a failed read."),
            predict("""
                std::istringstream in("10 20 30");
                int x, sum = 0;
                while (in >> x) sum += x;
                std::cout << sum << " " << in.eof() << in.fail() << "\\n";
                """, ["60 11", "60 10", "60 01", "50 11"], 0,
                    "The read is the loop condition, so the failed read at the end stops the loop. Both eof and fail are then set."),
            predict("""
                std::istringstream in("5 x 7");
                int a = 0, b = 0;
                in >> a >> b;
                std::cout << a << " " << b << " " << in.fail() << " ";
                in.clear();
                std::string junk;
                in >> junk >> b;
                std::cout << junk << " " << b << "\\n";
                """, ["5 0 1 x 7", "5 7 0 x 7", "5 0 1 7 0", "5 0 0 x 7"], 0,
                    "Reading b fails on 'x' (b becomes 0, failbit set). After clear(), the 'x' is read as a string and 7 into b."),
            predict("""
                #include <fstream>
                #include <iostream>
                #include <string>
                int main() {
                    { std::ofstream out("log.txt"); out << "first\\n"; }
                    { std::ofstream out("log.txt"); out << "second\\n"; }
                    { std::ofstream out("log.txt", std::ios::app); out << "third\\n"; }
                    std::ifstream in("log.txt");
                    std::string line;
                    while (std::getline(in, line)) std::cout << line << " ";
                    std::cout << "\\n";
                }
                """, ["second third", "first second third", "third", "first third"], 0,
                    "The second ofstream truncates the file; the third appends. Each block's destructor flushes and closes."),
            predict("""
                std::istringstream in("roll,name\\n1,Asha\\n2,Ravi\\n");
                std::string line;
                std::getline(in, line);
                int count = 0;
                while (std::getline(in, line)) {
                    std::cout << line.substr(line.find(',') + 1) << ";";
                    ++count;
                }
                std::cout << count << "\\n";
                """, ["Asha;Ravi;2", "name;Asha;Ravi;3", "Asha;Ravi;3", "1,Asha;2,Ravi;2"], 0,
                    "The first getline skips the header; the loop reads two data rows and prints the field after each comma."),
            review("An AI wrote this to load scores from a file. What's the biggest problem?", """
                std::vector<int> loadScores(const std::string& path) {
                    std::ifstream in(path);
                    std::vector<int> scores;
                    int s;
                    while (!in.eof()) {
                        in >> s;
                        scores.push_back(s);
                    }
                    return scores;
                }
                """, ["Line 5: looping on eof() adds a bogus extra score, and a missing file loops forever",
                      "Line 2: ifstream must be closed manually", "Line 9: returning a vector copies it", "Nothing is wrong"], 0,
                     "If the file can't open, eof() never becomes true and the loop never ends. Use `while (in >> s)` and check `if (!in)` after opening."),
            review("An AI saves an order to disk like this. What's risky?", """
                struct Order { int id; std::string symbol; double price; };
                void save(const Order& o, std::ofstream& out) {
                    out.write(reinterpret_cast<const char*>(&o), sizeof(Order));
                }
                """, ["Line 3: it writes the std::string's internal pointer, not its characters; the file is useless after the program ends",
                      "Line 3: sizeof can't be used on structs", "Line 1: double can't be written in binary", "Nothing is wrong"], 0,
                     "Only trivially copyable types can be dumped as raw bytes. Write each field, with the string's length and characters."),
            concept("You open `std::ifstream in(\"data.txt\");` but the file doesn't exist. What happens?",
                    ["The stream is in a failed state; `if (!in)` is true", "A std::runtime_error is thrown", "The file is created empty",
                     "The program crashes immediately"], 0,
                    "Streams report errors through their state flags unless you enable exceptions with `exceptions()`."),
            concept("Which open mode keeps existing content and writes new data at the end?",
                    ["`std::ios::app`", "`std::ios::trunc`", "`std::ios::in`", "`std::ios::binary`"], 0,
                    "`app` positions every write at the end; a plain ofstream truncates."),
            scenario("Your solution reads with `cin` and passes on the judge, but the new college contest platform gives input in `input.txt`. Quickest change?",
                     ["Add `freopen(\"input.txt\", \"r\", stdin);` at the start of main", "Rewrite every read to use ifstream",
                      "Copy the file into a string literal", "Use scanf instead of cin"], 0,
                     "freopen points stdin at the file, so the rest of the code is unchanged."),
            fill("Fill in the condition so the loop counts the lines and prints `3`.", """
                std::istringstream in("a\\nb\\nc");
                std::string line;
                int n = 0;
                while (____) ++n;
                std::cout << n << "\\n";
                """, ["std::getline(in, line)", "!in.eof() && std::getline(in, line).good()", "std::getline(in, line, 'b')"], 0,
                 "The read itself is the condition: it's true for each line read and false once there's nothing left.", expect="3"),
            order("Put the lines in order so it writes a value with ostringstream and prints `PNR:4521,3.5`.", [
                "std::ostringstream out;",
                "out << \"PNR:\" << 4521;",
                "out << ',' << 3.5;",
                "std::cout << out.str() << \"\\n\";",
            ], "Create the stream, write the pieces in order, then take the string out.", expect="PNR:4521,3.5"),
        ],
        hook=hook(
            "A stream is a conveyor belt with a warning light. When a read jams (letters where a number should be), the light turns on and the belt stops until someone presses reset (`clear()`). And `eof()` only lights up after you've reached for an item that isn't there.",
            "Loop on the read, check the stream after opening, let scope close the file.",
        ),
        docs="https://en.cppreference.com/w/cpp/io/basic_fstream",
    ),
]

# ---------------------------------------------------------------- diagrams
MEDIA = {
    "cpp-basics-vector": [
        diagram(
            "What a std::vector looks like in memory",
            "The vector object itself is small: a pointer to a heap buffer plus its size and capacity. "
            "Elements sit side by side in the buffer. When size reaches capacity, push_back allocates a bigger buffer, "
            "moves the elements and frees the old one, so old pointers and references dangle.",
            [
                box("v", "std::vector<int> v", 0, 0, "on the stack", "name"),
                box("meta", "ptr | size 3 | cap 4", 0, 1, "three words", "plain"),
                box("e0", "40", 1, 2, "v[0]", "object"),
                box("e1", "55", 2, 2, "v[1]", "object"),
                box("e2", "60", 3, 2, "v[2]", "object"),
                box("spare", "(spare)", 4, 2, "capacity, not size", "muted"),
                box("grow", "new buffer, cap 8", 2, 4, "after the 5th push_back", "accent"),
            ],
            [
                arrow("v", "meta"), arrow("meta", "e0", "points to"),
                arrow("e0", "e1"), arrow("e1", "e2"), arrow("e2", "spare"),
                arrow("e1", "grow", "elements moved on growth", True),
            ],
        ),
    ],
    "cpp-basics-strings": [
        diagram(
            "std::string owns, std::string_view only looks",
            "A string owns its characters and frees them when it dies. A string_view is just a pointer and a length into "
            "someone else's characters: copying or slicing it is free, but it dangles if the owner goes away.",
            [
                box("s", "std::string s", 0, 0, "owner", "name"),
                box("buf", "\"PNR 4521983\"", 2, 0, "characters on the heap", "object"),
                box("sv", "std::string_view sv", 0, 2, "ptr + length 7", "name"),
                box("part", "\"4521983\"", 2, 2, "the same bytes", "object"),
                box("dead", "s destroyed", 4, 1, "sv now dangles", "accent"),
            ],
            [
                arrow("s", "buf", "owns"), arrow("sv", "part", "views"),
                arrow("part", "buf", "inside", True), arrow("buf", "dead", "freed", True),
            ],
        ),
    ],
    "cpp-basics-scope": [
        diagram(
            "The four storage durations",
            "Where an object lives decides how long it lives. Automatic objects end at the closing brace, static ones at program exit, "
            "thread-local ones when their thread ends, and dynamic ones only when something deletes them.",
            [
                box("auto", "automatic", 0, 0, "locals, parameters", "name"),
                box("auto_l", "until the closing }", 2, 0, "reverse order", "plain"),
                box("stat", "static", 0, 1, "globals, static locals", "name"),
                box("stat_l", "until the program ends", 2, 1, "init once", "plain"),
                box("tls", "thread-local", 0, 2, "thread_local", "name"),
                box("tls_l", "until the thread ends", 2, 2, "one per thread", "plain"),
                box("dyn", "dynamic", 0, 3, "new / make_unique", "name"),
                box("dyn_l", "until deleted", 2, 3, "owner decides", "accent"),
            ],
            [
                arrow("auto", "auto_l"), arrow("stat", "stat_l"), arrow("tls", "tls_l"), arrow("dyn", "dyn_l"),
            ],
        ),
    ],
    "cpp-basics-bits": [
        diagram(
            "Set, clear, toggle and test bit i",
            "Each operation combines the value with a mask that has only bit i set (or, for clear, every bit except i). "
            "Using an unsigned 1 (1u, or 1ULL for 64-bit values) keeps the shift defined.",
            [
                box("x", "x = 0b1001", 0, 1, "bits 3 and 0 set", "name"),
                box("mask", "1u << i", 1, 0, "only bit i set", "object"),
                box("set", "x |= mask", 3, 0, "turn bit i on", "plain"),
                box("clear", "x &= ~mask", 3, 1, "turn bit i off", "plain"),
                box("toggle", "x ^= mask", 3, 2, "flip bit i", "plain"),
                box("test", "(x >> i) & 1u", 3, 3, "read bit i", "accent"),
            ],
            [
                arrow("x", "set"), arrow("x", "clear"), arrow("x", "toggle"), arrow("x", "test"),
                arrow("mask", "set", dashed=True),
            ],
        ),
    ],
}
