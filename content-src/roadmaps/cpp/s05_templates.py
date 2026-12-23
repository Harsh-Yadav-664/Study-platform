from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 5,
    "id": "cpp-templates",
    "title": "Templates and generic programming",
    "goal": "Read and write templates, constrain them with concepts, and answer template interview questions.",
}

TOPICS = [
    # ------------------------------------------------------------------ basics
    topic(
        "cpp-tpl-basics", "Function and class templates", "core", 3, 4, 20,
        covers=[
            "Template parameters: types, values (non-type) and templates (template template parameters)",
            "Instantiation, and why template definitions live in headers",
            "Template argument deduction, including CTAD for class templates (C++17)",
            "Explicit instantiation and extern template",
            "Default template arguments",
            "Compile errors in templates and how to read them (required from here, typename for dependent names)",
        ],
        brief=md("""
            - A **template** is a recipe: `template <typename T> T biggest(T a, T b)`. The compiler stamps out a real function for each type you use.
            - Parameters can be **types** (`typename T`), **values** (`int N`, as in `std::array<int, 5>`) or **templates** (`template <typename...> class C`).
            - Code is generated only on use (**instantiation**), and the compiler needs the full body to do it. That's why template definitions go in **headers**.
            - **Deduction** reads `T` from the arguments: `biggest(3, 7)` makes `T = int`. `biggest(3, 7.5)` fails: `T` can't be both. Write `biggest<double>(3, 7.5)`.
            - Since C++17 class templates deduce too: `std::vector v{1, 2, 3};` is a `vector<int>`.
            - Defaults work: `template <typename T, typename Cmp = std::less<T>>`.
            - `template int biggest<int>(int, int);` is an **explicit instantiation**: it forces that version to be compiled in this file.
            - **Trap:** putting a template's body in a `.cpp` and only its declaration in the header gives "undefined reference" at link time.
        """),
        deep=md("""
            ### A recipe, not a function
            A template is not code that runs. It's a pattern the compiler fills in when you use it with concrete types.

            ```cpp
            template <typename T>
            T biggest(T a, T b) { return a > b ? a : b; }

            biggest(3, 7);       // compiler writes biggest<int>
            biggest(2.5, 1.5);   // and, separately, biggest<double>
            ```

            `typename` and `class` mean exactly the same thing in a parameter list. Each **instantiation** is a separate function (or class) with its own machine code, so templates cost nothing at run time but can grow the binary ("code bloat").

            ### Three kinds of parameter
            ```cpp
            template <typename T, std::size_t N>             // a type and a value
            struct Ring { T slots[N]; };

            template <template <typename...> class C>        // a template
            C<int> make_three() { return C<int>{1, 2, 3}; }

            Ring<double, 64> prices;                         // 64 doubles, size fixed at compile time
            auto v = make_three<std::vector>();              // std::vector<int>{1, 2, 3}
            ```

            Non-type parameters must be compile-time constants: integers, enums, pointers, and since C++20 floating-point values and simple "structural" class types.

            ### Instantiation and the header rule
            A call like `biggest(3, 7)` makes the compiler generate `biggest<int>` right there, in that translation unit. To do that it needs the body. If the body sits in `math.cpp` and `main.cpp` only sees the declaration, `main.cpp` compiles a call to `biggest<int>`, nobody generates it, and the linker reports `undefined reference to int biggest<int>(int, int)`. So template definitions go in headers. Including them in many files is fine: identical instantiations are merged at link time.

            Two more rules worth knowing:
            - `Counter<int>` and `Counter<double>` are **unrelated types**. They don't share static members and you can't assign one to the other.
            - A member function of a class template is instantiated only if it's used. A member that wouldn't compile for `T = int` is harmless until someone calls it.

            ### Explicit instantiation
            If you know every type in advance you can keep the body in a `.cpp`:

            ```cpp
            // math.cpp
            template <typename T> T biggest(T a, T b) { return a > b ? a : b; }
            template int biggest<int>(int, int);          // generate this one here

            // math.hpp
            template <typename T> T biggest(T a, T b);
            extern template int biggest<int>(int, int);   // C++11: others don't instantiate it
            ```

            Big codebases use `extern template` to cut build times: the version is compiled once instead of in every file.

            ### Deduction
            The compiler matches each argument to its parameter. Rules that trip people up:
            - Each deduction must agree. `biggest(3, 7.5)` gives `int` from one argument and `double` from the other, so it fails. Implicit conversions are not considered while deducing.
            - By-value parameters drop references and top-level `const`, and arrays decay to pointers: passing `"hi"` deduces `const char*`.
            - The return type is never deduced from how you use the result. `T parse(std::string)` must be called as `parse<int>("42")`.
            - **CTAD** (C++17) deduces class arguments from constructors: `std::pair p{1, 2.5};` is `pair<int, double>`.

            ### Default arguments
            ```cpp
            template <typename T = int, std::size_t N = 4>
            struct Buffer { T data[N]; static constexpr std::size_t size = N; };

            Buffer<> a;           // Buffer<int, 4>
            Buffer<char, 16> b;
            ```

            `std::set<T, Compare = std::less<T>, Alloc = std::allocator<T>>` is the same idea.

            ### Reading template errors
            Template errors are long because the compiler prints the whole chain that led to the failure. Read them like this:
            1. Find the first `error:` line. It says what failed, often "no match for operator<" or "has no member named".
            2. Follow the `required from here` lines down to the one in **your** file. That's the call that passed the wrong type.
            3. Ask: which operation does the template need that my type lacks?

            Inside a template, a name that depends on `T` and names a type needs `typename`: `typename T::value_type x;`. Without it the compiler assumes a value and gives a baffling error. C++20 concepts (later in this stage) turn most of these walls of text into one line.

            Use it when: the same logic applies to many types and you want it checked and optimised at compile time, with no run-time dispatch.
        """),
        interview=[
            card("Why do template definitions usually go in header files?",
                 "Code for a template is generated where it's used, and the compiler needs the full definition in that translation unit to generate it. With only a declaration visible, the call compiles but nothing defines that instantiation, so the link fails.",
                 twists=["You moved a template's body into a .cpp to tidy the header. The build fails at the last step. Why, and name two fixes?",
                         "How can you keep a template's body out of the header?"]),
            card("Are `Stack<int>` and `Stack<double>` the same type?",
                 "No. Each instantiation is an independent type: separate static members, separate code, and no conversion between them unless you write one.",
                 twists=["A class template has `static int created;`. Do `Stack<int>` and `Stack<long>` share the counter?"], trap=True),
            card("Why does `std::max(3, 4.5)` not compile?",
                 "`std::max` takes two parameters of the same `T`. Deduction gets `int` from one argument and `double` from the other and fails, because conversions aren't considered while deducing. Write `std::max<double>(3, 4.5)` or convert one argument.",
                 twists=["Would `std::max(3, 4)` and `std::max(3L, 4)` both compile?"]),
            card("What's the difference between `typename` and `class` in `template <typename T>`?",
                 "None in a parameter list. `typename` has a second job: inside a template it marks a dependent name as a type, as in `typename T::iterator it;`.",
                 twists=["Why does `T::value_type x;` fail inside a template while `typename T::value_type x;` works?"], trap=True),
            card("What is explicit instantiation and why would a big project use `extern template`?",
                 "`template class Stack<int>;` forces that instantiation to be compiled in one file. `extern template class Stack<int>;` in the header tells every other file not to instantiate it, so the work is done once, which cuts compile time and object size.",
                 twists=["Your 400-file project instantiates `Matrix<double>` everywhere and builds take 20 minutes. What can you try?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                template <typename T>
                T biggest(T a, T b) { return a > b ? a : b; }
                int main() {
                    std::cout << biggest(3, 7) << biggest('a', 'z') << biggest(2.5, 1.5) << "\\n";
                }
                """, ["7z2.5", "7122.5", "3a1.5", "Error: CompileError"], 0,
                    "Three instantiations: int, char and double. The char version returns a char, so it prints as `z`, not its code."),
            predict("""
                #include <iostream>
                template <typename T>
                T biggest(T a, T b) { return a > b ? a : b; }
                int main() {
                    std::cout << biggest(3, 7.5) << "\\n";
                }
                """, ["Error: CompileError", "7.5", "7", "3"], 0,
                    "`T` is deduced as `int` from 3 and `double` from 7.5. The deductions conflict, so there's no matching function."),
            fill("Fill in the blank so the call compiles and prints `7.5`.", """
                #include <iostream>
                template <typename T>
                T biggest(T a, T b) { return a > b ? a : b; }
                int main() {
                    std::cout << biggest____(3, 7.5) << "\\n";
                }
                """, ["<double>", "<int>", "<long>"], 0,
                 "Naming `T` explicitly skips deduction; 3 converts to 3.0. With `<int>` or `<long>`, 7.5 is truncated to 7.", expect="7.5"),
            predict("""
                #include <iostream>
                template <typename T>
                struct Counter {
                    static int made;
                    Counter() { ++made; }
                };
                template <typename T> int Counter<T>::made = 0;
                int main() {
                    Counter<int> a, b;
                    Counter<double> c;
                    std::cout << Counter<int>::made << Counter<double>::made << "\\n";
                }
                """, ["21", "33", "30", "Error: CompileError"], 0,
                    "Each instantiation is its own type with its own static member: two ints were made, one double."),
            predict("""
                #include <iostream>
                template <typename T>
                struct Box {
                    T value;
                    void shout() { value.no_such_member(); }
                    int one() const { return 1; }
                };
                int main() {
                    Box<int> b{5};
                    std::cout << b.one() << "\\n";
                }
                """, ["1", "Error: CompileError", "5", "0"], 0,
                    "Members of a class template are instantiated only when used. `shout` is never called, so its broken body is never compiled for `int`."),
            predict("""
                #include <iostream>
                template <typename T = int, int N = 4>
                struct Buffer {
                    T data[N];
                    static constexpr int size = N;
                };
                int main() {
                    std::cout << Buffer<>::size << " " << Buffer<char, 16>::size << "\\n";
                }
                """, ["4 16", "16 4", "0 16", "Error: CompileError"], 0,
                    "`Buffer<>` uses both defaults (int, 4). The second names both arguments."),
            predict("""
                #include <iostream>
                #include <vector>
                #include <list>
                template <template <typename...> class C>
                C<int> make_three() { return C<int>{4, 5, 6}; }
                int main() {
                    auto v = make_three<std::vector>();
                    auto l = make_three<std::list>();
                    std::cout << v.size() + l.size() << " " << v[1] << "\\n";
                }
                """, ["6 5", "3 5", "6 4", "Error: CompileError"], 0,
                    "A template template parameter takes the container template itself; the function picks `int`. Each container holds 3 items."),
            review("An AI split this template into a header and a .cpp. `main.cpp` calls `clamp_to(15, 0, 10)`. What happens?", """
                // clamp.hpp
                template <typename T> T clamp_to(T x, T lo, T hi);

                // clamp.cpp
                #include "clamp.hpp"
                template <typename T> T clamp_to(T x, T lo, T hi) {
                    return x < lo ? lo : (x > hi ? hi : x);
                }
                """, ["Link error: clamp_to<int> is never instantiated, because main.cpp can't see the body",
                      "Compile error in clamp.cpp: templates can't be defined in .cpp files",
                      "It works, but runs slower than a header-only version",
                      "Nothing is wrong"], 0,
                     "main.cpp compiles a call to `clamp_to<int>` but can't generate it; clamp.cpp has the body but never uses `int`. Move the body to the header, or add `template int clamp_to<int>(int, int, int);` in clamp.cpp."),
            concept("Inside `template <typename C> void show(const C& c)`, which line declares an iterator correctly?",
                    ["typename C::const_iterator it = c.begin();", "C::const_iterator it = c.begin();",
                     "template C::const_iterator it = c.begin();", "class C::const_iterator it = c.begin();"], 0,
                    "`C::const_iterator` depends on `C`, so the compiler assumes it's a value unless you say `typename`. (Writing `auto it = c.begin();` avoids the issue.)"),
            scenario("A teammate's build log shows 300 lines ending in `required from here` at `orders.cpp:42`, and the first error says `no match for 'operator<'`. What's the quickest diagnosis?",
                     ["The type passed at orders.cpp:42 has no `operator<`, which the template needs", "The compiler has a bug; upgrade it",
                      "The template's header is missing a semicolon", "The linker couldn't find std::sort"], 0,
                     "Read the first error for what failed and the `required from here` line in your code for who caused it. Usually a type is missing an operation, here a comparison."),
            concept("What does `template int biggest<int>(int, int);` do?",
                    ["Forces `biggest<int>` to be generated in this translation unit", "Declares a new non-template function named biggest",
                     "Specialises `biggest` with a different body for int", "Tells other files not to instantiate `biggest<int>`"], 0,
                    "That's explicit instantiation. A specialisation starts with `template <>` and has its own body; `extern template` is the 'don't instantiate here' form."),
            order("Put the lines in order so the program prints `12`.", [
                "#include <iostream>",
                "template <typename T, int N>",
                "T times(T x) { return x * N; }",
                "int main() {",
                "    std::cout << times<int, 4>(3) << \"\\n\";",
                "}",
            ], "The template header comes right before the function it introduces; `N` is a value parameter fixed at compile time.", expect="12"),
        ],
        hook=hook(
            "A template is a cookie cutter. The cutter itself isn't a cookie; every time you press it into a new dough (int, double, string) you get a separate cookie. And the baker has to hold the cutter in hand, which is why it lives in the header.",
            "Templates are recipes the compiler fills in per type; put the whole recipe in the header.",
        ),
    ),
    # ------------------------------------------------------------------ specialisation
    topic(
        "cpp-tpl-specialisation", "Specialisation and overloading of templates", "interview", 2, 5, 25,
        covers=[
            "Full (explicit) specialisation with template <>",
            "Partial specialisation of class templates, and how the most specialised match is chosen",
            "Function template overloading vs specialisation: specialisations don't take part in overload resolution",
            "Tag dispatch: choosing an implementation at compile time with empty tag types",
            "std::vector<bool> as a cautionary specialisation (proxy references, no bool*, data races)",
            "When to prefer overloading, and customisation points like std::hash",
        ],
        brief=md("""
            - The general template is the **primary**. A **full specialisation** replaces it for one exact set of arguments: `template <> struct Name<int> { ... };`.
            - A **partial specialisation** covers a family: `template <typename T> struct Name<T*>`. Only class (and variable) templates can do this, not functions.
            - When several match, the **most specialised** wins; if none is clearly better, it's an ambiguity error.
            - For functions, **overload** instead. Specialisations are ignored during overload resolution: the compiler picks the best primary first, then checks for its specialisations.
            - A plain non-template function beats a template when both match equally well.
            - **Tag dispatch** passes an empty type like `std::random_access_iterator_tag{}` so overloading picks the right algorithm at compile time.
            - `std::vector<bool>` is specialised to pack bits; `v[i]` returns a proxy, not a `bool&`.
            - **Trap:** `auto x = v[0];` on a `vector<bool>` is a proxy that still writes into `v`.
        """),
        deep=md("""
            ### Full specialisation
            The primary template handles every type. A full specialisation gives one exact type its own definition, which can be completely different inside.

            ```cpp
            template <typename T>
            struct TypeName { static const char* get() { return "something"; } };

            template <>
            struct TypeName<int> { static const char* get() { return "int"; } };

            TypeName<int>::get();      // "int"
            TypeName<double>::get();   // "something"
            ```

            The primary must be declared before the specialisation, and the specialisation must be visible before the first use that would otherwise instantiate the primary.

            ### Partial specialisation
            A partial specialisation still has parameters but restricts their shape:

            ```cpp
            template <typename T> struct IsPointer      { static constexpr bool value = false; };
            template <typename T> struct IsPointer<T*>  { static constexpr bool value = true;  };

            template <typename T> struct Describe                 { static constexpr int code = 0; };
            template <typename T> struct Describe<std::vector<T>> { static constexpr int code = 1; };
            ```

            `IsPointer<const char*>` matches `T*` with `T = const char`. The compiler collects every specialisation that matches and picks the most specialised one, meaning the one whose pattern is strictly narrower. With `Pair<T, int>` and `Pair<int, U>`, the argument list `Pair<int, int>` matches both and neither is narrower, so it doesn't compile. This is how `std::is_pointer`, `std::unique_ptr<T[]>` and many traits are written.

            ### Functions: overload, don't specialise
            Function templates can be fully specialised but **never partially**. And a full specialisation does not take part in overload resolution. The compiler first chooses among the primary templates (and plain functions), and only then asks "does the winner have a specialisation for these arguments?". This produces a famous surprise:

            ```cpp
            template <class T> void f(T)  { std::cout << "A"; }
            template <>        void f<int*>(int*) { std::cout << "C"; }  // specialises f(T)
            template <class T> void f(T*) { std::cout << "B"; }

            int x = 0;
            f(&x);   // prints B
            ```

            `f(T*)` is the better primary for a pointer, and the specialisation belongs to `f(T)`, so it's never considered. Declare the specialisation after `f(T*)` as `template <> void f<int>(int*)` and it specialises `f(T*)` instead, and the call prints C. The order of declarations changed the meaning. That's the argument for writing a plain overload: `void f(int*)` always takes part, and a non-template wins a tie against a template.

            ### Tag dispatch
            Sometimes the algorithm should depend on a property of the type. The standard library has long done this with empty **tag** types and overloading:

            ```cpp
            template <typename It>
            void jump(It& it, int n, std::random_access_iterator_tag) { it += n; }   // O(1)

            template <typename It>
            void jump(It& it, int n, std::input_iterator_tag) { while (n--) ++it; } // O(n)

            template <typename It>
            void jump(It& it, int n) {
                jump(it, n, typename std::iterator_traits<It>::iterator_category{});
            }
            ```

            A `std::list` iterator's tag is `bidirectional_iterator_tag`, which derives from `input_iterator_tag` through `forward_iterator_tag`, so it lands on the step-by-step version. A vector iterator gets the O(1) version. The choice costs nothing at run time. Today `if constexpr` and concepts do the same job more directly, but you'll read tag dispatch in older libraries.

            ### `std::vector<bool>`: a specialisation that broke the rules
            C++98 specialised `vector<bool>` to store one bit per element. Saving memory sounds nice, but it changed the interface:
            - `v[i]` returns a proxy object, `std::vector<bool>::reference`, because you can't point to a single bit. `bool& r = v[0];` doesn't compile.
            - `auto x = v[0];` copies the proxy, and assigning to `x` writes into the vector.
            - There's no `bool* data()`, so you can't pass it to a C API.
            - Neighbouring elements share a byte. Two threads writing `v[3]` and `v[4]` is a **data race**, though the same code on `vector<char>` is fine.
            - Generic code that works for every `vector<T>` can break for `T = bool`.

            Use `std::vector<char>` or `std::vector<std::uint8_t>` for flags, `std::bitset<N>` when the size is fixed, and keep `vector<bool>` for when memory really is the bottleneck. The lesson: a specialisation should keep the promises of the primary template.

            ### When to use which
            - Class templates: specialise (fully or partially).
            - Function templates: overload, or forward to a class template you can specialise.
            - Customising the standard library: specialise `std::hash<YourType>` so it works in `unordered_map`; for `swap`, write an overload in your own namespace so argument-dependent lookup finds it.

            Use it when: one type (or a family of types) needs different storage or a different algorithm, and you want the choice made at compile time.
        """),
        interview=[
            card("What's the difference between full and partial specialisation?",
                 "A full specialisation (`template <>`) fixes every template argument and gives that exact case its own definition. A partial specialisation keeps some parameters but restricts the pattern, like `Foo<T*>` or `Foo<std::vector<T>>`. Only class and variable templates can be partially specialised.",
                 twists=["Can you partially specialise a function template? What do you do instead?",
                         "Write the pattern for 'any std::pair whose second type is int'."], trap=True),
            card("Why is it usually better to overload a function template than to specialise it?",
                 "Specialisations don't take part in overload resolution; the compiler picks a primary template first and only then looks for its specialisations. So which specialisation applies can depend on declaration order. An overload always competes, and a non-template wins ties.",
                 twists=["Given `f(T)`, `f(T*)` and `template<> f<int*>(int*)`, which runs for `f(&x)` with `int x`?"], trap=True),
            card("What's wrong with `std::vector<bool>`?",
                 "It's specialised to pack bits, so `operator[]` returns a proxy instead of `bool&`, there's no `bool*` data pointer, `auto x = v[i]` writes through, and adjacent elements can't be written from different threads safely. It doesn't meet the normal container guarantees.",
                 twists=["Why does `bool& r = flags[0];` fail to compile when `flags` is a vector<bool>?",
                         "Two threads set different indexes of a `vector<bool>`. Is that safe? With `vector<char>`?"]),
            card("What is tag dispatch?",
                 "Choosing an implementation at compile time by passing an empty tag object, such as an iterator category, so ordinary overload resolution picks the right function. `std::advance` uses it to do `it += n` for random-access iterators and a loop otherwise.",
                 twists=["Why does a `std::list` iterator pick the `input_iterator_tag` overload even though its tag is `bidirectional_iterator_tag`?"]),
            card("How do you make your own `Point` usable as a key in `std::unordered_map`?",
                 "Provide equality (`operator==`) and a hash: either specialise `std::hash<Point>` with an `operator()` returning `std::size_t`, or pass a hasher type as the map's third template argument.",
                 twists=["Is adding a specialisation to namespace std allowed? Is adding a new function overload there allowed?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                template <typename T> struct IsPointer     { static constexpr bool value = false; };
                template <typename T> struct IsPointer<T*> { static constexpr bool value = true; };
                int main() {
                    std::cout << IsPointer<int>::value << IsPointer<int*>::value
                              << IsPointer<const char*>::value << "\\n";
                }
                """, ["011", "010", "001", "Error: CompileError"], 0,
                    "`const char*` matches `T*` with `T = const char`, so the partial specialisation is chosen."),
            predict("""
                #include <iostream>
                template <class T> void f(T)  { std::cout << "A"; }
                template <class T> void f(T*) { std::cout << "B"; }
                template <> void f<int>(int*) { std::cout << "C"; }
                int main() {
                    int x = 0;
                    f(&x);
                    std::cout << "\\n";
                }
                """, ["C", "B", "A", "Error: CompileError"], 0,
                    "Overload resolution picks the primary `f(T*)`. The specialisation declared after it specialises `f(T*)` for `T = int`, so it runs."),
            predict("""
                #include <iostream>
                template <class T> void f(T)  { std::cout << "A"; }
                template <> void f<int*>(int*) { std::cout << "C"; }
                template <class T> void f(T*) { std::cout << "B"; }
                int main() {
                    int x = 0;
                    f(&x);
                    std::cout << "\\n";
                }
                """, ["B", "C", "A", "Error: CompileError"], 0,
                    "This time the specialisation was declared before `f(T*)` existed, so it specialises `f(T)`. Overload resolution still prefers the primary `f(T*)`, which has no specialisation for int."),
            predict("""
                #include <iostream>
                void g(int) { std::cout << "plain "; }
                template <class T> void g(T) { std::cout << "tmpl "; }
                int main() {
                    g(1);
                    g(1L);
                    g('a');
                    std::cout << "\\n";
                }
                """, ["plain tmpl tmpl", "plain plain plain", "tmpl tmpl tmpl", "plain tmpl plain"], 0,
                    "For `int` both match exactly and the non-template wins the tie. For `long` and `char` the template gives an exact match, which beats a conversion or promotion to int."),
            predict("""
                #include <iostream>
                template <class T, class U> void h(T, U) { std::cout << "general\\n"; }
                template <class T> void h<T, int>(T, int) { std::cout << "partial\\n"; }
                int main() { h(1.5, 2); }
                """, ["Error: CompileError", "partial", "general", "Error: RuntimeError"], 0,
                    "Function templates can't be partially specialised. Write an overload `template <class T> void h(T, int)` instead."),
            predict("""
                #include <iostream>
                #include <vector>
                int main() {
                    std::vector<bool> flags{true, true};
                    auto x = flags[0];
                    x = false;
                    std::vector<int> nums{1, 1};
                    auto y = nums[0];
                    y = 0;
                    std::cout << flags[0] << flags[1] << " " << nums[0] << "\\n";
                }
                """, ["01 1", "11 1", "01 0", "11 0"], 0,
                    "For `vector<int>`, `auto` copies the int. For `vector<bool>`, `auto` copies a proxy that still refers to the bit, so `x = false` changes `flags[0]`."),
            fill("Fill in the blank to write a partial specialisation for every `std::vector`.", """
                #include <iostream>
                #include <vector>
                template <typename T> struct Kind { static constexpr const char* name = "other"; };
                template <typename T> struct Kind<____> { static constexpr const char* name = "vector"; };
                int main() {
                    std::cout << Kind<int>::name << " " << Kind<std::vector<double>>::name << "\\n";
                }
                """, ["std::vector<T>", "T", "std::vector<int>", "std::vector"], 0,
                 "The pattern `std::vector<T>` matches any vector and deduces T. `T` alone specialises nothing, `vector<int>` leaves T unused, and `std::vector` without arguments isn't a type.",
                 expect="other vector"),
            predict("""
                #include <iostream>
                #include <iterator>
                #include <list>
                #include <vector>
                template <typename It>
                const char* how(std::random_access_iterator_tag) { return "jump"; }
                template <typename It>
                const char* how(std::input_iterator_tag) { return "walk"; }
                template <typename It>
                const char* how() { return how<It>(typename std::iterator_traits<It>::iterator_category{}); }
                int main() {
                    std::cout << how<std::vector<int>::iterator>() << " "
                              << how<std::list<int>::iterator>() << "\\n";
                }
                """, ["jump walk", "walk walk", "jump jump", "Error: CompileError"], 0,
                    "A list iterator's tag is `bidirectional_iterator_tag`, which derives from `input_iterator_tag`, so it converts to the `walk` overload."),
            order("Put the lines in order so the program prints `item kg`.", [
                "#include <iostream>",
                "template <typename T>",
                "struct Unit { static constexpr const char* name = \"item\"; };",
                "template <>",
                "struct Unit<double> { static constexpr const char* name = \"kg\"; };",
                "int main() { std::cout << Unit<int>::name << \" \" << Unit<double>::name << \"\\n\"; }",
            ], "The primary template must come first; the full specialisation (`template <>`) follows it and must be seen before `main` uses it.", expect="item kg"),
            review("An AI wrote this to mark visited cells from 8 threads, each thread handling its own range of indexes. What's wrong?", """
                std::vector<bool> visited(grid_size, false);
                std::vector<std::thread> pool;
                for (int t = 0; t < 8; ++t)
                    pool.emplace_back([&, t] {
                        for (int i = t * chunk; i < (t + 1) * chunk; ++i)
                            if (is_open(i)) visited[i] = true;
                    });
                for (auto& th : pool) th.join();
                """, ["Line 1: vector<bool> packs bits, so writes to neighbouring indexes from different threads race",
                      "Line 4: the lambda must capture `t` by reference",
                      "Line 8: join must be called inside the loop that creates the threads",
                      "Nothing is wrong: each thread writes different indexes"], 0,
                     "Elements of `vector<bool>` share bytes, so they aren't separate memory locations. Use `std::vector<char>` (or `std::uint8_t`) so each flag is its own byte."),
            concept("Given `template <class T, class U> struct P {};` plus partial specialisations `P<T, int>` and `P<int, U>`, what happens with `P<int, int> p;`?",
                    ["Compile error: both specialisations match and neither is more specialised", "The primary template is used",
                     "`P<T, int>` wins because it was declared first", "`P<int, U>` wins because int comes first"], 0,
                    "The compiler picks the most specialised match. These two overlap without one containing the other, so the use is ambiguous. Add `P<int, int>` to settle it."),
            scenario("You store `struct Cell { int row, col; };` as a key in `std::unordered_map<Cell, int>` and get a wall of errors about `std::hash<Cell>`. What's the standard fix?",
                     ["Define `operator==` for Cell and specialise `std::hash<Cell>`", "Switch to `std::vector<Cell>`",
                      "Add `#include <functional>` and it will work", "Make Cell's members public"], 0,
                     "Unordered containers need a hash and equality for the key. Specialising `std::hash` for your own type is explicitly allowed (or pass a hasher as the third template argument)."),
        ],
        hook=hook(
            "A primary template is the standard school uniform. A full specialisation is the one student with a medical exemption; a partial specialisation is the rule for the whole sports team. vector<bool> is the student who changed the uniform so much it stopped fitting the lockers.",
            "Specialise class templates; overload functions; keep a specialisation's promises.",
        ),
    ),
    # ------------------------------------------------------------------ variadic
    topic(
        "cpp-tpl-variadic", "Variadic templates and fold expressions", "interview", 2, 5, 25,
        covers=[
            "Parameter packs (template and function) and pack expansion patterns",
            "Recursion (C++11 style) vs fold expressions (C++17), left vs right folds, empty packs",
            "sizeof... to count a pack",
            "Perfect-forwarding packs with Args&&... and std::forward<Args>(args)...",
            "Writing a type-safe print, and why it beats printf",
            "std::make_unique and emplace_back as real examples",
        ],
        brief=md("""
            - `template <typename... Ts> void f(Ts... args)` takes **zero or more** arguments of any types. `Ts` and `args` are **parameter packs**.
            - `sizeof...(args)` counts them at compile time.
            - `pattern...` **expands** the pattern once per element: `g(h(args)...)` calls `h` on each; `g(h(args...))` calls `h` once with all.
            - C++11 style: peel off the first argument and recurse, with a base case.
            - C++17 **fold expressions** do it in one line: `(args + ...)`, `(... + args)`, `(0 + ... + args)`.
            - An empty pack in a unary fold only works for `&&` (true), `||` (false) and `,`. `(args + ...)` with no args doesn't compile.
            - Forward a pack with `Args&&... args` and `std::forward<Args>(args)...`. That's how `std::make_unique` and `emplace_back` build objects in place.
            - **Trap:** forwarding the same pack twice. The first use may move from the arguments.
        """),
        deep=md("""
            ### Packs and expansion
            ```cpp
            template <typename... Ts>          // template parameter pack
            std::size_t count(Ts... args) {    // function parameter pack
                return sizeof...(args);
            }
            count(1, 'a', 2.5);   // 3, with Ts = int, char, double
            count();              // 0
            ```

            A pack can't be used on its own. You **expand** it by writing a pattern followed by `...`, and the compiler repeats the pattern once per element, separated by commas. Where the `...` goes decides what repeats:

            ```cpp
            g(args...);          // g(a1, a2, a3)
            g(h(args)...);       // g(h(a1), h(a2), h(a3))
            g(h(args...));       // g(h(a1, a2, a3))
            g(args + 1 ...);     // g(a1 + 1, a2 + 1, a3 + 1)  (space before ... avoids a parse problem)
            ```

            Packs expand in function arguments, braced initialisers, template argument lists, base class lists and lambda captures.

            ### Recursion: the C++11 way
            Before C++17 the usual trick was to handle the first argument and recurse on the rest, with a non-variadic base case:

            ```cpp
            void show() { std::cout << "\\n"; }                 // base case: nothing left

            template <typename First, typename... Rest>
            void show(const First& first, const Rest&... rest) {
                std::cout << first << ' ';
                show(rest...);                                 // one fewer argument
            }
            ```

            It works, but each step is a separate instantiation, and forgetting the base case gives a confusing error.

            ### Fold expressions (C++17)
            A fold applies a binary operator across the whole pack. For a pack `a, b, c`:

            - `(args op ...)` is a **right fold**: `a op (b op c)`.
            - `(... op args)` is a **left fold**: `(a op b) op c`.
            - `(args op ... op init)` is `a op (b op (c op init))`.
            - `(init op ... op args)` is `((init op a) op b) op c`.

            For `+` the direction doesn't matter; for `-` it does: with 10, 3, 2, `(... - xs)` is `(10 - 3) - 2 = 5` and `(xs - ...)` is `10 - (3 - 2) = 9`.

            With an empty pack, a unary fold is allowed only for `&&` (gives `true`), `||` (gives `false`) and `,` (gives `void()`). Anything else fails to compile, so give an init value: `(0 + ... + args)`.

            The **comma fold** runs an expression for each element in order, which replaces most recursion:

            ```cpp
            template <typename... Args>
            void push_all(std::vector<int>& v, Args... args) {
                (v.push_back(args), ...);
            }
            ```

            ### A type-safe print
            `printf("%d", some_double)` compiles and prints garbage, because `printf` trusts the format string. A variadic template knows every argument's type:

            ```cpp
            template <typename First, typename... Rest>
            void print(const First& first, const Rest&... rest) {
                std::cout << first;
                ((std::cout << ", " << rest), ...);
                std::cout << '\\n';
            }
            print("Rohit", 264, 33.0);   // Rohit, 264, 33
            ```

            C++20's `std::format` and C++23's `std::print` are built on the same idea: variadic templates, with the format string checked at compile time.

            ### Perfect forwarding a pack
            `Args&&... args` in a deduced context is a pack of **forwarding references**. `std::forward<Args>(args)...` passes each one on as it came: lvalues as lvalues, temporaries as rvalues so they can be moved.

            ```cpp
            template <typename T, typename... Args>
            std::unique_ptr<T> my_make_unique(Args&&... args) {
                return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
            }
            auto p = my_make_unique<std::string>(5, '*');   // "*****"
            ```

            `vector::emplace_back(Args&&...)` does the same: it forwards the arguments to `T`'s constructor and builds the element directly in the vector's memory, with no temporary. `push_back` takes an already built `T`.

            Pitfalls:
            - Forwarding the same pack twice. After `T a(std::forward<Args>(args)...);` an rvalue argument may already be moved from.
            - A braced list has no type, so `v.emplace_back({1, 2})` can't deduce `Args`.
            - `emplace_back` uses direct initialisation, so it can call `explicit` constructors that `push_back` would reject. Handy, and occasionally a surprise.

            C++26 adds pack indexing (`Ts...[0]`), which removes the last common reason to recurse.

            Use it when: a function must accept any number of arguments of any types, such as logging, formatting, factories and container emplace.
        """),
        interview=[
            card("How would you write a function that sums any number of arguments?",
                 "With a C++17 fold expression: `template <typename... T> auto sum(T... xs) { return (xs + ... + 0); }`. The `+ 0` init makes the empty call legal; without it `sum()` doesn't compile.",
                 twists=["What does `(xs + ...)` do when the pack is empty?", "Write it in C++11 without folds."], trap=True),
            card("What's the difference between `f(g(args)...)` and `f(g(args...))`?",
                 "The first calls `g` once per argument and passes all the results to `f`. The second calls `g` once with every argument and passes that single result to `f`.",
                 twists=["Where would you put `...` to call `std::to_string` on each argument and collect them into a vector?"]),
            card("Explain how `emplace_back` differs from `push_back`.",
                 "`push_back` takes an existing `T` (copying or moving it in). `emplace_back` takes constructor arguments as a forwarding pack and constructs the `T` in place inside the vector. For cheap-to-move types the difference is small; for types that can't be moved or copied, only emplace works.",
                 twists=["Why does `v.emplace_back({1, 2})` fail to compile when `v.push_back({1, 2})` works?",
                         "Can `emplace_back` call an explicit constructor that `push_back` can't?"]),
            card("Why is a variadic template print safer than printf?",
                 "`printf` only knows types from the format string, so a mismatch is undefined behaviour at run time. A variadic template is instantiated with the real type of each argument, so it always calls the right output operation, and errors are caught at compile time.",
                 twists=["A logging macro using printf crashes in production when someone logs a std::string with %s. Why?"]),
            card("What does `sizeof...(Args)` return, and when is it computed?",
                 "The number of elements in the pack, as a `std::size_t` constant computed at compile time. It doesn't evaluate the arguments and has nothing to do with their byte sizes.",
                 twists=["For `f(1, 2.0, \"three\")`, is `sizeof...(args)` 3 or the total bytes of the arguments?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                template <typename... Ts>
                std::size_t count(Ts... args) { return sizeof...(args); }
                int main() {
                    std::cout << count(1, 'a', 2.5) << " " << count() << "\\n";
                }
                """, ["3 0", "13 0", "3 1", "Error: CompileError"], 0,
                    "`sizeof...` counts elements, not bytes, and an empty pack is allowed."),
            predict("""
                #include <iostream>
                template <typename... T> int left(T... xs)  { return (... - xs); }
                template <typename... T> int right(T... xs) { return (xs - ...); }
                int main() {
                    std::cout << left(10, 3, 2) << " " << right(10, 3, 2) << "\\n";
                }
                """, ["5 9", "9 5", "5 5", "-5 9"], 0,
                    "Left fold: (10 - 3) - 2 = 5. Right fold: 10 - (3 - 2) = 9."),
            predict("""
                #include <iostream>
                template <typename... T> int total(T... xs) { return (xs + ...); }
                int main() {
                    std::cout << total(1, 2, 3) << "\\n";
                    std::cout << total() << "\\n";
                }
                """, ["Error: CompileError", "6\\n0", "6", "0"], 0,
                    "A unary `+` fold over an empty pack is ill-formed, so `total()` doesn't compile. Write `(xs + ... + 0)`."),
            predict("""
                #include <iostream>
                template <typename... B> bool all(B... bs) { return (bs && ...); }
                int main() {
                    std::cout << all() << all(true, true) << all(true, false) << "\\n";
                }
                """, ["110", "010", "Error: CompileError", "111"], 0,
                    "`&&` is one of the three operators allowed on an empty unary fold; it gives `true`."),
            fill("Fill in the blank so `sum_sq(1, 2, 3)` prints `14`.", """
                #include <iostream>
                int sq(int x) { return x * x; }
                template <typename... T> int sum(T... xs) { return (0 + ... + xs); }
                template <typename... T> int sum_sq(T... xs) { return sum(____); }
                int main() { std::cout << sum_sq(1, 2, 3) << "\\n"; }
                """, ["sq(xs)...", "sq(xs...)", "xs...", "sq(xs)"], 0,
                 "`sq(xs)...` expands to `sq(1), sq(2), sq(3)`. `sq(xs...)` calls sq with three arguments (no such function), `xs...` sums to 6, and an unexpanded pack doesn't compile.",
                 expect="14"),
            predict("""
                #include <iostream>
                void show() { std::cout << "end\\n"; }
                template <typename First, typename... Rest>
                void show(const First& first, const Rest&... rest) {
                    std::cout << first << "(" << sizeof...(rest) << ") ";
                    show(rest...);
                }
                int main() { show('x', 42, "hi"); }
                """, ["x(2) 42(1) hi(0) end", "x(3) 42(2) hi(1) end", "hi(0) 42(1) x(2) end", "Error: CompileError"], 0,
                    "Each call prints its first argument and how many remain, then recurses on the rest; the plain `show()` ends it."),
            predict("""
                #include <iostream>
                template <typename First, typename... Rest>
                void print(const First& first, const Rest&... rest) {
                    std::cout << first;
                    ((std::cout << ", " << rest), ...);
                    std::cout << "\\n";
                }
                int main() { print("Rohit", 264, 33.5); }
                """, ["Rohit, 264, 33.5", "Rohit264, 33.5", "33.5, 264, Rohit", "Error: CompileError"], 0,
                    "The comma fold runs the expression for each remaining argument from left to right."),
            review("An AI wrote this factory to build two copies of an object. Called as `make_two<std::string>(std::string(5, 'x'))`, the second string is often empty. Why?", """
                template <typename T, typename... Args>
                std::pair<T, T> make_two(Args&&... args) {
                    T first(std::forward<Args>(args)...);
                    T second(std::forward<Args>(args)...);
                    return {first, second};
                }
                """, ["Line 4: the arguments are forwarded a second time, but the rvalue was already moved from on line 3",
                      "Line 2: `Args&&...` only accepts lvalues",
                      "Line 5: returning a pair copies, which empties the strings",
                      "Nothing is wrong"], 0,
                     "`std::forward` turns the temporary into an rvalue, so constructing `first` moves its contents out. Forward on the last use only; construct `second` as a copy of `first`."),
            concept("Why does `std::vector<std::pair<int, int>> v; v.emplace_back({1, 2});` fail to compile?",
                    ["A braced list has no type, so the forwarding pack `Args&&...` can't be deduced", "pair has no constructor taking two ints",
                     "emplace_back only accepts a single argument", "Braced lists are banned in C++20"], 0,
                    "Template deduction can't deduce a type from `{1, 2}`. Write `v.emplace_back(1, 2)` (forwarded to pair's constructor) or `v.push_back({1, 2})`."),
            concept("In `std::forward<Args>(args)...`, what does `std::forward` preserve?",
                    ["Whether each argument was an lvalue or an rvalue", "The order of evaluation of the arguments",
                     "The const-ness only, never the value category", "The arguments' addresses on the stack"], 0,
                    "With a forwarding reference, `Args` records whether the caller passed an lvalue or an rvalue; `std::forward<Args>` restores that so temporaries can be moved and named objects are copied."),
            scenario("Your trading gateway logs with `printf(\"order %d qty %d\\n\", id, qty)`. Someone changes `id` to `std::uint64_t` and logs show garbage on some platforms. What's the lasting fix?",
                     ["Switch to a type-safe formatter (variadic template, std::format or a library like fmt)", "Cast every argument to int",
                      "Use %ld everywhere", "Increase the log buffer size"], 0,
                     "A format specifier that doesn't match the argument type is undefined behaviour. Variadic-template formatters use the real types, so they can't mismatch."),
            order("Put the lines in order so the program prints `6`.", [
                "#include <iostream>",
                "template <typename... T>",
                "int sum(T... xs) {",
                "    return (0 + ... + xs);",
                "}",
                "int main() { std::cout << sum(1, 2, 3) << \"\\n\"; }",
            ], "Template header, then the function with a binary fold, then main calling it with three ints.", expect="6"),
        ],
        hook=hook(
            "A parameter pack is a train of carriages of different kinds. `...` is the instruction 'do this to every carriage'. A fold is the ticket checker walking from one end to the other, adding up as they go; which end they start from matters only for minus.",
            "Put `...` right after the pattern you want repeated; give folds an init value if the pack may be empty.",
        ),
    ),
    # ------------------------------------------------------------------ traits
    topic(
        "cpp-tpl-traits", "Type traits and SFINAE", "mastery", 2, 6, 30,
        covers=[
            "std::is_integral and friends: type questions answered at compile time (_v and _t helpers)",
            "enable_if and SFINAE in plain words, and the immediate-context rule",
            "if constexpr as the modern replacement for most SFINAE",
            "The void_t detection idiom with decltype and std::declval",
            "Type transformations: remove_reference, remove_const, remove_cvref, decay, conditional",
            "Compile-time branching: tag dispatch, enable_if, if constexpr, concepts; noexcept moves and vector growth",
        ],
        brief=md("""
            - A **type trait** answers a question about a type at compile time: `std::is_integral_v<T>`, `std::is_pointer_v<T>`, `std::is_same_v<A, B>`.
            - Transformations give a new type: `std::remove_reference_t<int&>` is `int`; `std::decay_t<const int&>` is `int`; `std::decay_t<int[3]>` is `int*`.
            - **SFINAE**: if plugging types into a template's *signature* fails, that overload is silently dropped instead of being an error.
            - `std::enable_if_t<cond, int> = 0` uses this to switch an overload on or off.
            - Only the signature counts. An error inside the body is a real error.
            - **void_t detection**: a partial specialisation on `std::void_t<decltype(expr)>` tests "does this expression compile?".
            - `if constexpr` (C++17) drops the untaken branch in a template, which replaces most `enable_if` code. C++20 concepts replace most of the rest.
            - **Trap:** `std::remove_const_t<const int*>` is still `const int*`: the pointer isn't const, what it points to is.
        """),
        deep=md("""
            ### Questions about types
            The `<type_traits>` header is a library of compile-time questions. Each trait is a class template with a `value`; since C++17 every one has a `_v` shortcut.

            ```cpp
            static_assert(std::is_integral_v<int>);
            static_assert(std::is_integral_v<bool> && std::is_integral_v<char>);   // yes, both
            static_assert(!std::is_integral_v<double>);
            static_assert(!std::is_integral_v<int&>);         // a reference isn't an integer type
            static_assert(std::is_base_of_v<std::exception, std::runtime_error>);
            ```

            There's no magic. A trait is a primary template plus specialisations, exactly as in the specialisation topic:

            ```cpp
            template <typename T> struct is_ptr : std::false_type {};
            template <typename T> struct is_ptr<T*> : std::true_type {};
            ```

            Traits that matter in real code: `is_trivially_copyable` (safe to `memcpy`, so you can send the struct over a socket as bytes), `is_nothrow_move_constructible` (decides whether `std::vector` moves or copies during growth), `is_invocable` (can I call this?), `is_convertible`.

            ### Transformations
            Transformations compute a type. Their shortcut ends in `_t`.

            - `remove_reference_t<int&>` and `remove_reference_t<int&&>` are `int`.
            - `remove_const_t<const int>` is `int`, but `remove_const_t<const int*>` is unchanged: the `const` belongs to the pointee. `remove_const_t<int* const>` is `int*`.
            - `remove_cvref_t<const int&>` (C++20) is `int`.
            - `decay_t<T>` is what passing by value does: drop references and `const`/`volatile`, turn arrays into pointers and functions into function pointers. `std::thread` and `std::make_pair` decay their arguments for storage.
            - `conditional_t<cond, A, B>` picks a type: `conditional_t<(N <= 255), std::uint8_t, std::uint32_t>`.

            ### SFINAE in plain words
            **Substitution Failure Is Not An Error.** During overload resolution the compiler tries each candidate template by substituting the deduced types into its declaration. If that makes the declaration invalid (a type that doesn't exist, an expression that doesn't compile), the candidate is removed from the list. Only if no candidate is left do you get an error.

            `std::enable_if<cond, T>` has a member `type` only when `cond` is true, so it's a switch for SFINAE:

            ```cpp
            template <typename T, std::enable_if_t<std::is_integral_v<T>, int> = 0>
            std::string describe(T) { return "integer"; }

            template <typename T, std::enable_if_t<std::is_floating_point_v<T>, int> = 0>
            std::string describe(T) { return "floating"; }

            describe(7);     // "integer"
            describe(2.5);   // "floating"
            describe("x");   // error: both candidates were removed
            ```

            Two rules catch people out:
            - Substitution failure only counts in the **immediate context**: the signature, return type and template parameters. If the body fails, the overload was already chosen and you get a hard error.
            - Two overloads written as `template <typename T, typename = std::enable_if_t<...>>` differ only in a default argument, so they're the same template declared twice. Use the `std::enable_if_t<..., int> = 0` form above.

            ### The void_t detection idiom
            `std::void_t<...>` (C++17) is `void` whatever you put in it, as long as everything in it is valid. That lets a partial specialisation ask "does this expression compile?":

            ```cpp
            template <typename T, typename = void>
            struct has_size : std::false_type {};

            template <typename T>
            struct has_size<T, std::void_t<decltype(std::declval<const T&>().size())>> : std::true_type {};

            has_size<std::vector<int>>::value;   // true
            has_size<int>::value;                // false
            ```

            `std::declval<T>()` pretends to make a `T` inside `decltype`, which never runs the code. For `int`, the expression is invalid, the specialisation is dropped by SFINAE, and the primary (`false`) is used. Concepts' `requires` expressions do this in one line today, but you'll read `void_t` in every pre-C++20 library.

            ### if constexpr
            Inside a template, `if constexpr (cond)` evaluates `cond` at compile time and **discards** the other branch, which is then never instantiated:

            ```cpp
            template <typename T>
            long long measure(const T& x) {
                if constexpr (std::is_integral_v<T>) return x;
                else return static_cast<long long>(x.size());
            }
            measure(42);                  // 42
            measure(std::string("abc"));  // 3
            ```

            With a plain `if`, both branches must compile for every `T`, so `measure(42)` fails on `x.size()`. One function with `if constexpr` replaces a pair of `enable_if` overloads and reads like ordinary code. (Discarding only works inside a template; in a normal function both branches are still checked.)

            ### Choosing a technique
            - Pick a different **type**: `std::conditional_t`.
            - Pick code inside one function: `if constexpr`.
            - Pick between whole overloads: C++20 concepts; before that, `enable_if` or tag dispatch.
            - Detect a member or an operation: `requires` in C++20; `void_t` before.

            ### A trait you rely on without knowing
            When a `std::vector` grows, it must move or copy the old elements into the new block. If a move could throw halfway, the old data would be lost, so it uses `std::move_if_noexcept`: it moves only when `std::is_nothrow_move_constructible_v<T>` is true (or the type can't be copied). Forget `noexcept` on your move constructor and every growth copies. That's a classic interview question at performance-focused firms.

            Use it when: generic code must behave differently for different kinds of types, or must reject types it can't handle.
        """),
        interview=[
            card("What is SFINAE?",
                 "Substitution Failure Is Not An Error: when substituting deduced types into a function template's declaration makes it invalid, that template is quietly removed from overload resolution instead of causing an error. `enable_if` and the void_t idiom are built on it.",
                 twists=["Your enable_if overload compiles, but an error inside its body still breaks the build. Why didn't SFINAE remove it?",
                         "Why do two overloads that differ only in `typename = enable_if_t<...>` give a redefinition error?"], trap=True),
            card("What does `std::decay_t` do, and where does the library use it?",
                 "It applies by-value conversions: removes references and cv-qualifiers, turns arrays into pointers and functions into function pointers. `std::thread`, `std::make_pair` and `std::bind` decay their arguments so they store values, not references.",
                 twists=["What is `std::decay_t<const char(&)[6]>`?"]),
            card("Why should a move constructor be `noexcept`?",
                 "Containers like `std::vector` use `std::move_if_noexcept` when they reallocate: if moving could throw, they copy instead to keep the strong exception guarantee. A missing `noexcept` silently turns every growth into copies.",
                 twists=["Your vector of big objects grows slowly; profiling shows copy constructors during push_back. What one word might fix it?"]),
            card("How does `if constexpr` differ from a normal `if` inside a template?",
                 "Its condition is a compile-time constant, and the branch not taken is discarded, so it's never instantiated for that type. A normal `if` still compiles both branches, so code valid only for some types fails.",
                 twists=["Does `if constexpr` discard the other branch in a non-template function?"], trap=True),
            card("How would you check at compile time whether a type has a `size()` member?",
                 "In C++20, a concept: `requires(const T& t) { t.size(); }`. Before that, the void_t idiom: a primary `has_size<T, void> : false_type` and a partial specialisation on `std::void_t<decltype(std::declval<const T&>().size())>` deriving from `true_type`.",
                 twists=["Why is `std::declval` needed there instead of `T()`?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                #include <type_traits>
                int main() {
                    std::cout << std::is_integral_v<int> << std::is_integral_v<double>
                              << std::is_integral_v<bool> << std::is_integral_v<char>
                              << std::is_integral_v<int&> << "\\n";
                }
                """, ["10110", "10010", "10111", "11110"], 0,
                    "`bool` and `char` are integral types. `int&` is a reference type, not an integral type; `remove_reference_t` first if you mean the referred type."),
            predict("""
                #include <iostream>
                #include <type_traits>
                int main() {
                    std::cout << std::is_same_v<std::remove_const_t<const int*>, int*>
                              << std::is_same_v<std::remove_const_t<int* const>, int*> << "\\n";
                }
                """, ["01", "11", "10", "00"], 0,
                    "In `const int*` the `const` applies to the int, not the pointer, so there's no top-level const to remove. `int* const` is a const pointer, and removing it gives `int*`."),
            predict("""
                #include <iostream>
                #include <type_traits>
                int main() {
                    std::cout << std::is_same_v<std::decay_t<const int&>, int>
                              << std::is_same_v<std::decay_t<int[3]>, int*>
                              << std::is_same_v<std::decay_t<int(double)>, int (*)(double)> << "\\n";
                }
                """, ["111", "100", "110", "Error: CompileError"], 0,
                    "`decay_t` does what passing by value does: drops `const&`, turns an array into a pointer and a function into a function pointer."),
            predict("""
                #include <iostream>
                #include <string>
                #include <type_traits>
                template <typename T, std::enable_if_t<std::is_integral_v<T>, int> = 0>
                std::string describe(T) { return "integer"; }
                template <typename T, std::enable_if_t<std::is_floating_point_v<T>, int> = 0>
                std::string describe(T) { return "floating"; }
                int main() {
                    std::cout << describe(5) << " " << describe(2.5) << " " << describe('c') << "\\n";
                }
                """, ["integer floating integer", "integer floating floating", "integer integer integer", "Error: CompileError"], 0,
                    "For each call, the overload whose condition is false fails substitution and is dropped. `char` is an integral type."),
            predict("""
                #include <iostream>
                #include <string>
                #include <type_traits>
                template <typename T, std::enable_if_t<std::is_integral_v<T>, int> = 0>
                std::string describe(T) { return "integer"; }
                template <typename T, std::enable_if_t<std::is_floating_point_v<T>, int> = 0>
                std::string describe(T) { return "floating"; }
                int main() {
                    std::cout << describe(std::string("hi")) << "\\n";
                }
                """, ["Error: CompileError", "integer", "floating", "hi"], 0,
                    "Both candidates are removed by SFINAE, so no viable function is left. SFINAE removes candidates; it doesn't make the call succeed."),
            predict("""
                #include <iostream>
                #include <string>
                #include <type_traits>
                #include <utility>
                #include <vector>
                template <typename T, typename = void>
                struct has_size : std::false_type {};
                template <typename T>
                struct has_size<T, std::void_t<decltype(std::declval<const T&>().size())>> : std::true_type {};
                int main() {
                    std::cout << has_size<std::vector<int>>::value << has_size<int>::value
                              << has_size<std::string>::value << "\\n";
                }
                """, ["101", "111", "100", "Error: CompileError"], 0,
                    "For `int`, `declval<const int&>().size()` is invalid, so the specialisation is dropped and the primary (false) applies."),
            fill("Fill in the blank so `measure(42) + measure(std::string(\"abc\"))` compiles and prints `45`.", """
                #include <iostream>
                #include <string>
                #include <type_traits>
                template <typename T>
                long long measure(const T& x) {
                    ____ (std::is_integral_v<T>) return x;
                    else return static_cast<long long>(x.size());
                }
                int main() { std::cout << measure(42) + measure(std::string("abc")) << "\\n"; }
                """, ["if constexpr", "if", "constexpr if"], 0,
                 "`if constexpr` discards the branch that doesn't apply, so `x.size()` is never compiled for int. A plain `if` compiles both branches; `constexpr if` is not valid syntax.",
                 expect="45"),
            predict("""
                #include <iostream>
                #include <vector>
                struct Slow {
                    Slow() = default;
                    Slow(const Slow&) { std::cout << "copy "; }
                    Slow(Slow&&) { std::cout << "move "; }
                };
                struct Fast {
                    Fast() = default;
                    Fast(const Fast&) { std::cout << "copy "; }
                    Fast(Fast&&) noexcept { std::cout << "move "; }
                };
                int main() {
                    std::vector<Slow> a; a.reserve(1); a.emplace_back(); a.emplace_back();
                    std::vector<Fast> b; b.reserve(1); b.emplace_back(); b.emplace_back();
                    std::cout << "\\n";
                }
                """, ["copy move", "move move", "copy copy", "move copy"], 0,
                    "The second `emplace_back` reallocates. Without `noexcept` on the move constructor, vector copies the old element to keep its exception guarantee; with it, vector moves."),
            review("An AI wrote these two overloads to handle integers and floats. The file fails to compile. Why?", """
                template <typename T, typename = std::enable_if_t<std::is_integral_v<T>>>
                void store(T v) { /* write as int64 */ }

                template <typename T, typename = std::enable_if_t<std::is_floating_point_v<T>>>
                void store(T v) { /* write as double */ }
                """, ["They differ only in a default template argument, so the second redefines the first",
                      "enable_if_t needs a second argument to compile",
                      "is_floating_point_v doesn't exist; it's is_float_v",
                      "Nothing is wrong"], 0,
                     "Default template arguments aren't part of a template's signature, so both declare `template <typename T, typename> void store(T)`. Use `std::enable_if_t<cond, int> = 0` as the parameter, or C++20 `requires`."),
            concept("`first_char(5)` picks this template and then the build fails inside it. Why didn't SFINAE remove it?", code="""
                template <typename T>
                auto first_char(const T& s) { return s[0]; }
                """, options=["The error is in the body, not the signature; SFINAE only covers the immediate context",
                      "SFINAE doesn't work with auto return types in any case", "int has an operator[], so the error is elsewhere",
                      "SFINAE was removed in C++20"], answer=0,
                     why="With a deduced `auto` return type the body has to be instantiated, and errors there are hard errors. Put the requirement in the signature (`-> decltype(s[0])`, enable_if, or a concept)."),
            scenario("Your market-data handler copies `struct Tick` into a ring buffer with `std::memcpy`. A teammate adds a `std::string venue;` member. How do you make sure this mistake is caught at compile time next time?",
                     ["Add `static_assert(std::is_trivially_copyable_v<Tick>);` next to the memcpy", "Add a comment above the struct",
                      "Compile with -O3", "Use `sizeof(Tick)` in the memcpy call"], 0,
                     "memcpy is only valid for trivially copyable types; a std::string member breaks that. The static_assert turns a silent memory bug into a build error."),
            order("Put the lines in order to write a trait that is true only for `std::vector`s, then print `01`.", [
                "#include <iostream>",
                "#include <type_traits>",
                "#include <vector>",
                "template <typename T> struct is_vector : std::false_type {};",
                "template <typename T> struct is_vector<std::vector<T>> : std::true_type {};",
                "int main() { std::cout << is_vector<int>::value << is_vector<std::vector<char>>::value << \"\\n\"; }",
            ], "The primary (false) must come before its partial specialisation (true), and both before main uses them.", expect="01"),
        ],
        hook=hook(
            "Type traits are the security desk that checks ID cards before the event. SFINAE is the guard who quietly sends a guest with the wrong pass to another door instead of calling the police; if constexpr is a single door that opens one way or the other depending on the pass.",
            "Traits ask questions about types; SFINAE drops overloads whose signature fails; if constexpr drops branches.",
        ),
    ),
    # ------------------------------------------------------------------ concepts
    topic(
        "cpp-tpl-concepts", "Concepts and requires (C++20)", "interview", 3, 5, 25,
        covers=[
            "Defining concepts and using them: type-constraint, requires clause, trailing requires, abbreviated templates",
            "requires clauses vs requires expressions (simple, type, compound and nested requirements)",
            "Standard concepts: integral, floating_point, same_as, convertible_to, derived_from, invocable, totally_ordered, ranges",
            "Better error messages at the call site",
            "Constrained auto for variables, parameters and return types",
            "Concepts vs SFINAE, overloading by subsumption, and what concepts do not check",
        ],
        brief=md("""
            - A **concept** is a named compile-time yes/no about types: `template <typename T> concept Numeric = std::integral<T> || std::floating_point<T>;`
            - Use it four ways: `template <Numeric T>`, `requires Numeric<T>` after the template header, a trailing `requires`, or `void f(Numeric auto x)`.
            - A **requires expression** lists code that must compile: `requires(T c) { c.size(); { c.begin() } -> std::input_or_output_iterator; }`.
            - The standard library ships many: `std::integral`, `std::same_as`, `std::convertible_to`, `std::derived_from`, `std::invocable<F, Args...>`, `std::totally_ordered`, `std::ranges::range`.
            - A failed constraint gives one clear error at **your** call, not 200 lines from inside the library.
            - `std::integral auto n = count();` constrains a deduced type.
            - When two overloads both match, the **more constrained** one wins (`signed_integral` beats `integral`).
            - **Trap:** inside a requires expression, `T::value > 0;` only checks that the expression *compiles*. Write `requires (T::value > 0);` to test its value.
        """),
        deep=md("""
            ### A concept is a named predicate
            ```cpp
            #include <concepts>

            template <typename T>
            concept Numeric = std::integral<T> || std::floating_point<T>;

            static_assert(Numeric<int> && Numeric<double> && !Numeric<std::string>);
            ```

            `Numeric<T>` is a compile-time `bool`. Its power comes from attaching it to templates.

            ### Four spellings of the same constraint
            ```cpp
            template <Numeric T> T twice(T x) { return x * 2; }                  // type-constraint
            template <typename T> requires Numeric<T> T twice2(T x) { return x * 2; }   // requires clause
            template <typename T> T twice3(T x) requires Numeric<T> { return x * 2; }   // trailing
            auto twice4(Numeric auto x) { return x * 2; }                        // abbreviated (C++20)
            ```

            The abbreviated form is a template too: each `auto` parameter becomes a hidden template parameter. A trailing `requires` also works on member functions of class templates, so `void sort() requires std::totally_ordered<T>` exists only when the elements can be compared.

            ### requires expressions
            A **requires clause** (`requires Numeric<T>`) takes a boolean. A **requires expression** produces one, by checking that code would compile:

            ```cpp
            template <typename T>
            concept Container = requires(T c, const T cc) {
                typename T::value_type;                              // type requirement
                c.begin();                                           // simple requirement
                c.end();
                { cc.size() } -> std::convertible_to<std::size_t>;  // compound: compiles, and result fits
                requires std::copyable<typename T::value_type>;     // nested: evaluated as a bool
            };
            ```

            The parameters (`c`, `cc`) are never created; nothing runs. The common mistake is a simple requirement that should be nested: `T::value > 0;` passes as long as the comparison is valid, whatever the value. Use `requires (T::value > 0);` to test it. When you need an inline constraint you may see `requires requires (T t) { t.size(); }`: a clause whose condition is an expression. It works, but a named concept reads better.

            ### Standard concepts worth knowing
            - Core language, in `<concepts>`: `same_as`, `derived_from`, `convertible_to`, `integral`, `signed_integral`, `floating_point`, `copyable`, `movable`, `regular`, `equality_comparable`, `totally_ordered`, `invocable<F, Args...>`, `predicate<F, Args...>`.
            - Iterators and ranges, in `<iterator>` and `<ranges>`: `std::random_access_iterator`, `std::sortable`, `std::ranges::range`, `std::ranges::random_access_range`.

            Prefer these over home-made versions: they encode details you'd forget, like `totally_ordered` requiring all of `< > <= >= == !=`.

            ### Errors you can read
            `std::sort(lst.begin(), lst.end())` on a `std::list` fails deep inside the library with dozens of lines about `operator-`. `std::ranges::sort(lst)` is constrained, so the compiler says the constraint `random_access_range` wasn't satisfied for `std::list<int>`, pointing at your call. Concepts move the error to the boundary, where the caller can act on it.

            ### Constrained auto
            ```cpp
            std::integral auto n = parse_count(line);    // compile error if parse_count returns double
            std::floating_point auto mean() { return total / count; }
            auto add = [](std::integral auto a, std::integral auto b) { return a + b; };
            ```

            It documents intent and catches a silent type change at the point it happens.

            ### Overloading by constraint: subsumption
            ```cpp
            void kind(std::integral auto)        { std::cout << "integral "; }
            void kind(std::signed_integral auto) { std::cout << "signed "; }
            kind(5);    // signed: both match, this one is more constrained
            kind(5u);   // integral
            ```

            `std::signed_integral` is defined as `std::integral<T> && std::is_signed_v<T>`, so the compiler can see it implies `integral`. This only works through **named concepts**. Two clauses that each spell out `std::is_integral_v<T>` are different atomic constraints to the compiler, so neither subsumes the other and the call is ambiguous.

            ### Concepts vs SFINAE
            Anything `enable_if` did, a concept does more clearly:
            - The constraint is in the declaration, readable as English.
            - Overloads rank by subsumption instead of needing mutually exclusive conditions.
            - Errors name the failed concept.
            - Builds are often faster than heavy SFINAE.

            What concepts **don't** do: check the template's body. If `Container` only requires `size()` and the body also calls `c[0]`, a `std::list` passes the concept and then fails inside the body with the old kind of error. Constraints guard the door; they don't inspect the room. Keep them honest by listing every operation the body uses.

            Use it when: writing any template in C++20. Constrain every template parameter you can, starting with the standard concepts.
        """),
        interview=[
            card("What problem do C++20 concepts solve?",
                 "They let a template state its requirements on types in its declaration. Calls with unsuitable types fail at the call with a short message naming the unmet concept, overloads can be chosen by which constraints hold, and the code reads better than enable_if.",
                 twists=["Name two things concepts give you that enable_if doesn't.",
                         "Does a concept make the compiler verify that the template body only uses what the concept lists?"], trap=True),
            card("What's the difference between a requires clause and a requires expression?",
                 "A requires clause attaches a boolean constraint to a template: `requires Numeric<T>`. A requires expression is itself a boolean that checks whether some code is valid: `requires(T t) { t.size(); }`. `requires requires (T t) { ... }` is a clause whose condition is an expression.",
                 twists=["Why does `requires { T::value > 0; }` accept a type whose value is -5?"], trap=True),
            card("Two overloads, one constrained with `std::integral`, one with `std::signed_integral`. Which does `f(5)` call?",
                 "The `signed_integral` one. Both are viable, and `signed_integral` subsumes `integral` because it's defined as `integral<T> && is_signed_v<T>`, so it is more constrained.",
                 twists=["What happens if both overloads spell out `std::is_integral_v<T>` directly instead of using named concepts?",
                         "And `f(5u)`?"]),
            card("How would you constrain a function to accept only callables that take an int?",
                 "`template <std::invocable<int> F> void run(F f);` or `void run(std::invocable<int> auto f);`. Add a result check with `std::invoke_result_t` or `std::predicate<F, int>` if it must return bool.",
                 twists=["Which standard concept would you use for a comparator passed to a sort?"]),
            card("Concepts or SFINAE in new code?",
                 "Concepts. They express the same constraints more readably, rank overloads by subsumption, give better errors and usually compile faster. SFINAE remains for C++17 codebases and for reading older libraries.",
                 twists=["Your company is stuck on C++17. What gives you the closest thing to concepts?"]),
        ],
        checks=[
            predict("""
                #include <concepts>
                #include <iostream>
                #include <string>
                template <typename T>
                concept Numeric = std::integral<T> || std::floating_point<T>;
                int main() {
                    std::cout << Numeric<int> << Numeric<std::string> << Numeric<double> << Numeric<bool> << "\\n";
                }
                """, ["1011", "1010", "1111", "Error: CompileError"], 0,
                    "A concept is a compile-time bool. `bool` counts as an integral type, so it satisfies Numeric."),
            predict("""
                #include <concepts>
                #include <iostream>
                void kind(std::integral auto)        { std::cout << "integral "; }
                void kind(std::signed_integral auto) { std::cout << "signed "; }
                int main() {
                    kind(5);
                    kind(5u);
                    std::cout << "\\n";
                }
                """, ["signed integral", "integral integral", "signed signed", "Error: CompileError"], 0,
                    "For 5 both match and `signed_integral` subsumes `integral`, so it wins. For 5u only `integral` is satisfied."),
            predict("""
                #include <iostream>
                #include <type_traits>
                template <typename T> requires std::is_integral_v<T>
                void h(T) { std::cout << "A\\n"; }
                template <typename T> requires std::is_integral_v<T> && std::is_signed_v<T>
                void h(T) { std::cout << "B\\n"; }
                int main() { h(5); }
                """, ["Error: CompileError", "B", "A", "A\\nB"], 0,
                    "Without named concepts, the two `is_integral_v<T>` are separate atomic constraints, so neither overload subsumes the other and the call is ambiguous."),
            predict("""
                #include <iostream>
                template <typename T>
                concept CheckedOnly = requires { T::value > 0; };
                template <typename T>
                concept Positive = requires { requires (T::value > 0); };
                struct Neg { static constexpr int value = -5; };
                int main() { std::cout << CheckedOnly<Neg> << Positive<Neg> << "\\n"; }
                """, ["10", "00", "11", "01"], 0,
                    "A simple requirement only checks that `T::value > 0` compiles. The nested `requires (...)` evaluates it, and -5 > 0 is false."),
            predict("""
                #include <concepts>
                #include <iostream>
                auto twice(std::integral auto x) { return x * 2; }
                int main() {
                    std::cout << twice(21) << " " << twice('a') << "\\n";
                }
                """, ["42 194", "42 aa", "42 97", "Error: CompileError"], 0,
                    "`char` satisfies `std::integral`. `x * 2` promotes the char to int, so 'a' (97) becomes 194 and prints as a number."),
            predict("""
                #include <concepts>
                #include <iostream>
                int main() {
                    std::integral auto n = 2.5;
                    std::cout << n << "\\n";
                }
                """, ["Error: CompileError", "2", "2.5", "3"], 0,
                    "The deduced type is double, which doesn't satisfy `std::integral`, so the declaration is rejected. No silent conversion."),
            fill("Fill in the standard concept so `apply` accepts only things callable with an int, and the program prints `21`.", """
                #include <concepts>
                #include <iostream>
                template <std::____<int> F>
                int apply(F f) { return f(20); }
                int main() { std::cout << apply([](int x) { return x + 1; }) << "\\n"; }
                """, ["invocable", "integral", "same_as", "floating_point"], 0,
                 "`std::invocable<F, int>` holds when `f(20)` would compile. The others either take one argument or don't describe a lambda.",
                 expect="21"),
            predict("""
                #include <iostream>
                #include <ranges>
                #include <vector>
                void show(const std::ranges::range auto& r) {
                    for (const auto& x : r) std::cout << x << ' ';
                    std::cout << "| ";
                }
                void show(const auto& x) { std::cout << x << " | "; }
                int main() {
                    show(std::vector<int>{1, 2});
                    show(7);
                    std::cout << "\\n";
                }
                """, ["1 2 | 7 |", "1 2 | 7 | |", "7 | 1 2 |", "Error: CompileError"], 0,
                    "The vector satisfies `range`, and the constrained overload beats the unconstrained one. `int` isn't a range, so the plain version handles it. Output is stripped of the trailing space."),
            review("An AI wrote this concept and function. A colleague calls `first_two(std::list<int>{1, 2, 3})`. What happens?", """
                template <typename T>
                concept Sized = requires(const T& c) { { c.size() } -> std::convertible_to<std::size_t>; };

                template <Sized C>
                auto first_two(const C& c) { return c[0] + c[1]; }
                """, ["The list satisfies Sized, then fails inside the body: the concept doesn't require `operator[]`",
                      "The concept rejects the list at the call with a clear error",
                      "It compiles and walks the list to index 1",
                      "Nothing is wrong"], 0,
                     "Concepts only check what they list; the body isn't checked against them. Require indexing too, or use `std::ranges::random_access_range`."),
            concept("Which statement about C++20 concepts is NOT true?",
                    ["The compiler checks that the template body uses only operations the concept lists",
                     "A more constrained overload is preferred when several match",
                     "A concept can be used as `void f(Concept auto x)`",
                     "A failed constraint is reported at the call site"], 0,
                    "C++20 concepts constrain callers only. There's no definition checking: the body can use anything, and errors there are ordinary template errors."),
            scenario("Users of your internal `Matrix<T>` library complain that `Matrix<std::string>` produces 300 lines of errors from deep inside `multiply`. What's the best change?",
                     ["Constrain T with a concept for the arithmetic it needs, so misuse fails at the declaration with one message",
                      "Add a comment saying T must be numeric", "Wrap the body in try/catch", "Make multiply a macro"], 0,
                     "A concept on the class or function states the requirement up front; the error names the unmet concept at the user's line."),
            order("Put the lines in order so the program defines a concept, uses it, and prints `9`.", [
                "#include <concepts>",
                "#include <iostream>",
                "template <typename T>",
                "concept Number = std::integral<T> || std::floating_point<T>;",
                "Number auto square(Number auto x) { return x * x; }",
                "int main() { std::cout << square(3) << \"\\n\"; }",
            ], "Includes, then the concept (template header plus definition), then a function constrained by it, then main.", expect="9"),
        ],
        hook=hook(
            "A concept is the height bar at an amusement-park ride: 'you must be this tall'. Without it, a child gets on and the ride breaks halfway through (a 300-line error). With it, the attendant stops them at the gate with one clear sentence. The bar checks height, though, not whether the rider keeps their hands inside.",
            "Concepts check types at the call; list every operation your template body uses.",
        ),
    ),
    # ------------------------------------------------------------------ constexpr
    topic(
        "cpp-tpl-constexpr", "constexpr, consteval and compile-time computation", "mastery", 2, 5, 25,
        covers=[
            "constexpr variables and constexpr functions (may run at compile time, not must)",
            "consteval (immediate functions) and constinit (compile-time initialised, not const)",
            "Compile-time lookup tables with std::array",
            "static_assert as a compile-time test",
            "What C++20 allows in constexpr: loops, virtual calls, try blocks, transient new/delete, std::vector and std::string; UB is rejected",
            "std::is_constant_evaluated and the trade-offs: build time vs run time, limits, binary size",
        ],
        brief=md("""
            - A `constexpr` **variable** must be initialised with a constant expression and is `const`: `constexpr int max_orders = 512;`.
            - A `constexpr` **function** *can* run at compile time. It does when the result is needed as a constant (a `constexpr` variable, an array size, a template argument, `static_assert`); otherwise it may just run at run time.
            - `consteval` (C++20) functions **must** run at compile time; calling one with a run-time value is an error.
            - `constinit` (C++20) forces a global or static to be initialised at compile time but leaves it **modifiable**.
            - Build lookup tables at compile time (`constexpr auto squares = make_squares();`) and test with `static_assert(fact(5) == 120);`.
            - C++20 constexpr allows loops, `virtual` calls, `try` blocks and even `std::vector`, as long as memory is freed before evaluation ends.
            - Undefined behaviour during constant evaluation is a **compile error**, not a silent bug.
            - **Trap:** marking a function `constexpr` doesn't make a call with a run-time argument free.
        """),
        deep=md("""
            ### constexpr variables
            ```cpp
            constexpr int lot_size = 75;                 // known at compile time, const
            std::array<double, lot_size> prices{};       // usable as a size
            int n = 5;
            constexpr int m = n * 2;                     // error: n isn't a constant
            ```

            A plain `const int n = 5;` also works in constant expressions (a const integer with a constant initialiser), but `constexpr` states the intent and is checked.

            ### constexpr functions: can, not must
            ```cpp
            constexpr long long fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }

            constexpr long long f10 = fact(10);   // computed by the compiler: 3628800
            static_assert(fact(5) == 120);       // a test that runs while compiling

            int k;
            std::cin >> k;
            long long fk = fact(k);              // normal run-time call
            ```

            The same function serves both worlds. The compiler is *required* to evaluate it at compile time only in a **constant context**: initialising a `constexpr` variable, an array bound, a template argument, a `case` label, `static_assert`. Anywhere else it may or may not, as an optimisation.

            ### consteval and constinit (C++20)
            `consteval` makes an **immediate function**: every call must produce a constant.

            ```cpp
            consteval int kb(int n) { return n * 1024; }
            constexpr int buf = kb(64);   // fine
            int x = 3;
            kb(x);                        // error: x is not a constant
            ```

            `std::format` uses this: its format-string type has a `consteval` constructor, which is how `std::format("{:d}", "text")` is rejected at compile time.

            `constinit` applies to variables with static or thread storage duration (globals, `static` locals, `thread_local`). It guarantees compile-time initialisation, which rules out the **static initialisation order fiasco** where one global reads another that hasn't been set up yet. It does not make the variable const:

            ```cpp
            constinit int order_seq = 1000;   // set before main runs
            int next_id() { return ++order_seq; }
            ```

            ### Compile-time tables
            ```cpp
            constexpr std::array<int, 10> make_squares() {
                std::array<int, 10> a{};
                for (int i = 0; i < 10; ++i) a[i] = i * i;
                return a;
            }
            constexpr auto squares = make_squares();
            static_assert(squares[9] == 81);
            ```

            The table is baked into the binary's read-only data; at run time it's just a load. Real uses: CRC and hash tables, bit-count lookups, factorials modulo a prime in contests, chess move masks, protocol field offsets in trading gateways.

            ### What C++20 allows inside constexpr
            Since C++14 you have loops, local variables and several `return`s. C++20 added:
            - `virtual` function calls and `dynamic_cast`;
            - `try`/`catch` blocks (but actually throwing makes the call non-constant);
            - `new`/`delete`, as long as everything allocated is freed before the evaluation ends ("transient" allocation). That's why `std::vector` and `std::string` work inside a constexpr function, though you can't keep one as a `constexpr` variable;
            - changing the active member of a union, and uninitialised locals (as long as they aren't read).

            Still not allowed: `reinterpret_cast`, calls to non-constexpr functions and I/O. Before C++23 a constexpr function couldn't even contain `goto` or a `static` local; C++23 allows them in the body as long as they aren't reached during constant evaluation. Most importantly, **undefined behaviour is not allowed**: signed overflow, reading out of bounds, or using a dead object during constant evaluation is a compile error. Running your function through `static_assert` is a free UB detector for the inputs you test.

            `std::is_constant_evaluated()` (C++20) returns `true` when the current evaluation is a compile-time one, so a function can pick a constexpr-friendly algorithm there and a faster intrinsic at run time. C++23's `if consteval` is a cleaner spelling. Careful: `int b = f();` for a local is not a constant context, so inside `f` it returns false.

            ### Trade-offs
            - Work moves from every run to every build. Big tables or deep recursion slow compiles, and compilers cap the effort (GCC's `-fconstexpr-steps`, `-fconstexpr-depth`).
            - Large tables grow the binary. A 10 MB table might be better computed once at start-up.
            - Debugging constant evaluation is harder: no debugger, only compiler errors.
            - In return: zero run-time cost, values checked by the compiler, and UB caught early.

            Use it when: a value is fixed once the code is written (sizes, tables, configuration, unit conversions) or a check can run in the compiler instead of in production.
        """),
        interview=[
            card("Does `constexpr` on a function guarantee compile-time evaluation?",
                 "No. It allows it. Evaluation is forced only when the result is used in a constant context, such as a constexpr variable, an array bound, a template argument or static_assert. With a run-time argument it is an ordinary call. `consteval` is the keyword that forces compile time.",
                 twists=["`constexpr auto h = hash(\"BTCUSD\");` vs `auto h = hash(user_input);` Which is computed by the compiler?"], trap=True),
            card("What's the difference between constexpr, consteval and constinit?",
                 "`constexpr` on a function means it may run at compile time; on a variable, it's a compile-time constant. `consteval` functions must run at compile time. `constinit` makes a static-storage variable initialise at compile time but leaves it mutable.",
                 twists=["Can a constinit variable be changed at run time? Can a constexpr one?",
                         "Which of the three helps with the static initialisation order fiasco?"]),
            card("Can you use `std::vector` in a constexpr function?",
                 "Since C++20, yes, as long as all its memory is freed before the constant evaluation ends. You can build and use a vector inside the function and return a value computed from it, but you can't keep a `constexpr std::vector` variable.",
                 twists=["Why does `constexpr std::vector<int> v{1, 2, 3};` at namespace scope fail?"]),
            card("What happens if a constexpr function hits undefined behaviour during compile-time evaluation?",
                 "The compiler must reject it: the expression isn't a constant expression. So signed overflow or an out-of-bounds read in a static_assert'd call becomes a compile error instead of a hidden run-time bug.",
                 twists=["How can static_assert act as a cheap UB detector for your parser?"]),
            card("When would you not compute something at compile time?",
                 "When it slows the build a lot, bloats the binary (a huge table), hits the compiler's step limits, or depends on data only known at run time. Then compute once at start-up and cache it.",
                 twists=["A 50 MB constexpr table makes CI builds take 8 minutes longer. What are your options?"]),
        ],
        checks=[
            predict("""
                #include <array>
                #include <iostream>
                constexpr long long fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }
                int main() {
                    constexpr long long f = fact(10);
                    static_assert(fact(5) == 120);
                    std::array<int, fact(3)> slots{};
                    std::cout << f << " " << slots.size() << "\\n";
                }
                """, ["3628800 6", "3628800 3", "Error: CompileError", "120 6"], 0,
                    "The compiler evaluates fact for the constexpr variable, the static_assert and the array size. 3! = 6 slots."),
            fill("Fill in the blank so the program compiles and prints `10`.", """
                #include <iostream>
                int main() {
                    ____ int n = 5;
                    constexpr int m = n * 2;
                    std::cout << m << "\\n";
                }
                """, ["const", "static", "auto", "const volatile"], 0,
                 "A `const` integer initialised with a constant can be used in constant expressions. A non-const, a static or a volatile variable can't.",
                 expect="10"),
            predict("""
                #include <iostream>
                consteval int kb(int n) { return n * 1024; }
                int main() {
                    int x = 3;
                    std::cout << kb(x) << "\\n";
                }
                """, ["Error: CompileError", "3072", "3", "0"], 0,
                    "A consteval function must be evaluated at compile time, and `x` is a run-time variable. With `constexpr int x = 3;` it would print 3072."),
            predict("""
                #include <iostream>
                constinit int order_seq = 1000;
                int next_id() { return ++order_seq; }
                int main() {
                    next_id();
                    std::cout << next_id() << "\\n";
                }
                """, ["1002", "1001", "1000", "Error: CompileError"], 0,
                    "constinit only fixes how the variable is initialised; it's not const, so it can be incremented."),
            predict("""
                #include <array>
                #include <iostream>
                constexpr std::array<int, 10> make_squares() {
                    std::array<int, 10> a{};
                    for (int i = 0; i < 10; ++i) a[i] = i * i;
                    return a;
                }
                constexpr auto squares = make_squares();
                int main() {
                    static_assert(squares[3] == 9);
                    std::cout << squares[7] + squares[1] << "\\n";
                }
                """, ["50", "49", "64", "Error: CompileError"], 0,
                    "Loops and writes to a local array are fine in constexpr since C++14. 49 + 1 = 50."),
            predict("""
                #include <iostream>
                #include <limits>
                int main() {
                    constexpr int big = std::numeric_limits<int>::max() + 1;
                    std::cout << big << "\\n";
                }
                """, ["Error: CompileError", "-2147483648", "2147483648", "0"], 0,
                    "Signed overflow is undefined behaviour, and UB is never allowed in a constant expression, so the compiler rejects it."),
            predict("""
                #include <iostream>
                #include <vector>
                constexpr int total() {
                    std::vector<int> v{1, 2, 3};
                    v.push_back(4);
                    int s = 0;
                    for (int x : v) s += x;
                    return s;
                }
                int main() {
                    static_assert(total() == 10);
                    std::cout << total() << "\\n";
                }
                """, ["10", "6", "Error: CompileError", "4"], 0,
                    "C++20 allows allocation during constant evaluation if it is freed before the end. The vector dies when total returns."),
            predict("""
                #include <iostream>
                #include <type_traits>
                constexpr int where() { return std::is_constant_evaluated() ? 1 : 2; }
                int main() {
                    constexpr int a = where();
                    int b = where();
                    std::cout << a << b << "\\n";
                }
                """, ["12", "11", "22", "21"], 0,
                    "Initialising a constexpr variable is a constant context, so the first call sees true. A plain local `int b` is not, so the second sees false, even if the optimiser folds it."),
            review("An AI wrote this order-routing code with the comment shown. What's wrong?", """
                constexpr std::uint64_t fnv1a(std::string_view s) {
                    std::uint64_t h = 1469598103934665603ull;
                    for (char c : s) { h ^= static_cast<unsigned char>(c); h *= 1099511628211ull; }
                    return h;
                }
                std::string symbol = read_symbol(socket);
                auto h = fnv1a(symbol);   // constexpr, so hashed at compile time: zero cost
                """, ["Line 7: the comment is wrong; symbol is only known at run time, so fnv1a runs at run time",
                      "Line 3: unsigned multiplication overflow is undefined, so it can't be constexpr",
                      "Line 1: std::string_view can't be used in constexpr functions",
                      "Nothing is wrong"], 0,
                     "constexpr permits compile-time evaluation; it doesn't make a run-time input known in advance. (Unsigned arithmetic wraps by definition, so line 3 is fine.)"),
            concept("Which of these is still NOT allowed in a C++20 constexpr function evaluated at compile time?",
                    ["reinterpret_cast", "a virtual function call", "a try/catch block that doesn't throw", "new and delete inside the call"], 0,
                    "C++20 opened up virtual calls, try blocks and transient allocation. reinterpret_cast is still banned in constant expressions."),
            scenario("At start-up, a global `Config` in `config.cpp` sometimes reads a global `default_port` from `net.cpp` before it's set, and gets 0. What's the C++20 fix for `default_port`?",
                     ["Declare it `constinit` so it's initialised at compile time, before any dynamic initialisation", "Make it `volatile`",
                      "Move both into one .cpp file and hope the order holds", "Add a sleep at the start of main"], 0,
                     "That's the static initialisation order fiasco. constinit guarantees constant initialisation and makes the compiler reject a non-constant initialiser."),
            order("Put the lines in order so the program prints `256`.", [
                "#include <iostream>",
                "constexpr int pow2(int n) { return n == 0 ? 1 : 2 * pow2(n - 1); }",
                "static_assert(pow2(10) == 1024);",
                "int main() {",
                "    constexpr int v = pow2(8);",
                "    std::cout << v << \"\\n\";",
                "}",
            ], "The function must be defined before the static_assert and main use it; the static_assert sits at namespace scope as a compile-time test.", expect="256"),
        ],
        hook=hook(
            "constexpr is cooking dal the night before a cricket match: the work happens before guests arrive, and serving is instant. consteval is a dish that can only be made the night before. constinit is putting the dal in the fridge ready by morning, while you can still add salt later.",
            "constexpr may run at compile time, consteval must, constinit only fixes the start value.",
        ),
    ),
    # ------------------------------------------------------------------ crtp
    topic(
        "cpp-tpl-crtp", "CRTP and static polymorphism", "mastery", 2, 5, 25,
        covers=[
            "The curiously recurring template pattern: struct D : Base<D>, and why it compiles",
            "Static vs dynamic polymorphism: cost, flexibility, no common base type",
            "Mixins: adding behaviour (comparisons, counters, enable_shared_from_this)",
            "Deducing this (C++23) as a simpler CRTP",
            "Uses in low-latency code: inlined hooks in feed handlers and policies",
            "Pitfalls: wrong derived type, infinite recursion, deleting through the base, longer builds",
        ],
        brief=md("""
            - **CRTP**: a class inherits from a template instantiated with itself: `struct Square : Shape<Square>`.
            - The base calls the derived class with `static_cast<Derived&>(*this).impl()`. The call is resolved at compile time and can be inlined.
            - That's **static polymorphism**: no `virtual`, no vtable pointer, no indirect call. The price: `Shape<Square>` and `Shape<Circle>` are unrelated types, so you can't keep them in one `vector<Shape*>`.
            - **Mixins** use CRTP to bolt on features: comparison operators from `<`, per-class instance counters, `std::enable_shared_from_this`.
            - C++23 **deducing this** (`void f(this auto& self)`) gives the same effect without templating the base.
            - Trading and game engines use it for hot-path hooks that must not pay for virtual calls.
            - **Trap:** `struct Circle : Shape<Square>` (copy-paste) compiles and casts to the wrong type. Guard with a private base constructor and `friend Derived;`.
        """),
        deep=md("""
            ### The pattern
            ```cpp
            template <typename Derived>
            struct Shape {
                double area() const { return static_cast<const Derived&>(*this).area_impl(); }
                double twice_area() const { return 2 * area(); }
            };

            struct Square : Shape<Square> {
                double side;
                explicit Square(double s) : side(s) {}
                double area_impl() const { return side * side; }
            };

            Square sq{4};
            sq.twice_area();   // 32, with no virtual call anywhere
            ```

            Why does this compile when `Square` isn't finished when `Shape<Square>` is named? Naming the base instantiates the class `Shape<Square>`, which only needs `Derived` as a name. The **bodies** of its member functions are instantiated later, when they're called, and by then `Square` is complete. The `static_cast` is safe because the object really is a `Square`.

            ### Static vs dynamic polymorphism
            With `virtual`:
            - each object carries a vtable pointer, each call loads it and jumps indirectly;
            - the compiler usually can't inline across the call (unless it can devirtualise, for example with `final`);
            - you can store different types behind one base pointer and choose at run time.

            With CRTP:
            - the call target is known at compile time, so it inlines into one straight block of code;
            - no vtable pointer, no indirect jump;
            - but there's no common base: `Shape<Square>` and `Shape<Circle>` are different types. Code that works on "any shape" must itself be a template (`template <typename D> void draw(const Shape<D>&)`), and the type set is fixed at compile time. If you need a run-time mix, use `virtual`, or `std::variant` with `std::visit`.

            ### Mixins
            A mixin is a small CRTP base that adds behaviour based on what the derived class provides:

            ```cpp
            template <typename D>
            struct Ordered {
                friend bool operator>(const D& a, const D& b)  { return b < a; }
                friend bool operator<=(const D& a, const D& b) { return !(b < a); }
                friend bool operator>=(const D& a, const D& b) { return !(a < b); }
            };
            struct Price : Ordered<Price> {
                long paise;
                friend bool operator<(const Price& a, const Price& b) { return a.paise < b.paise; }
            };
            ```

            C++20's `operator<=>` makes this particular mixin unnecessary, but the idea is general. A `Counted<D>` mixin with a `static int alive;` gives each derived class its own counter, because each `Counted<D>` is a separate class. The standard library's `std::enable_shared_from_this<T>` is CRTP: `struct Session : std::enable_shared_from_this<Session>`.

            ### Deducing this (C++23)
            C++23 lets a member function take the object as an explicit, deduced parameter. The base no longer needs to be a template:

            ```cpp
            struct Shape {
                template <typename Self>
                double twice_area(this const Self& self) { return 2 * self.area_impl(); }
            };
            struct Square : Shape {
                double side;
                double area_impl() const { return side * side; }
            };
            ```

            `Self` is deduced as `Square` at the call, so the same static dispatch happens with less ceremony, and the wrong-derived-type bug can't happen. It also collapses `const`/non-`const`/`&&` overload sets into one function. (Needs a recent compiler, such as GCC 14 or Clang 18, with `-std=c++23`.)

            ### In low-latency code
            A market-data handler might process millions of messages a second. A virtual `on_trade()` per message costs an indirect call and blocks inlining. A CRTP base keeps the parsing loop generic and calls the strategy's hooks directly:

            ```cpp
            template <typename Strategy>
            struct FeedHandler {
                void on_packet(const Packet& p) {
                    for (const Msg& m : p) static_cast<Strategy&>(*this).on_trade(m);   // inlined
                }
            };
            struct Momentum : FeedHandler<Momentum> { void on_trade(const Msg&); };
            ```

            Measure before switching: a `final` class often lets the compiler devirtualise anyway.

            ### Pitfalls
            - **Wrong derived type.** `struct Circle : Shape<Square>` compiles, and `static_cast<const Square&>(*this)` on a Circle is undefined behaviour. Guard it: give `Shape` a private constructor and `friend Derived;`, so only the real `Derived` can construct its base.
            - **Infinite recursion.** If the base's `run()` calls `static_cast<D&>(*this).run()` and `D` forgot to define `run`, the call finds the base's own `run` and recurses forever. Use distinct names like `run_impl`.
            - **Deleting through the base.** There's no virtual destructor, so `delete` through a `Shape<Square>*` is undefined. Make the base destructor `protected`.
            - **Build cost.** Every derived class instantiates the base again, and errors are template errors.

            Use it when: the set of types is known at compile time and the calls are on a hot path, or you want to add the same behaviour to many classes without virtual functions.
        """),
        interview=[
            card("What is CRTP and why would you use it?",
                 "A class derives from a template instantiated with itself, `class D : public Base<D>`, so the base can call the derived class's members with `static_cast<D&>(*this)`. It gives compile-time (static) polymorphism with inlinable calls and no vtable, and lets you reuse behaviour as mixins.",
                 twists=["Why does `Base<D>` compile even though D is incomplete at that point?",
                         "Name a CRTP class in the standard library."]),
            card("CRTP vs virtual functions: when would you pick each?",
                 "CRTP when the types are known at compile time and calls are hot: there's no indirect call and the compiler can inline. Virtual functions when you need to store different types behind one interface and choose at run time, or keep compile times and binary size down.",
                 twists=["You need a `std::vector` holding squares and circles and calling area() on each. Can CRTP alone do it?"], trap=True),
            card("How do you stop someone writing `class Circle : public Shape<Square>`?",
                 "Make `Shape`'s constructor private and declare `friend Derived;`. Then only `Square` can construct a `Shape<Square>` base, so the wrong pairing fails to compile instead of producing undefined behaviour.",
                 twists=["What exactly goes wrong at run time if the mistake isn't caught?"]),
            card("What does C++23 deducing this change for CRTP?",
                 "A member function can take `this` as a deduced explicit parameter, `void f(this auto& self)`, so the base learns the real derived type at each call without being a template. It removes the static_cast and the wrong-derived bug, and merges const and non-const overloads.",
                 twists=["Rewrite `template <class D> struct Base { void hi() { static_cast<D&>(*this).name(); } };` with deducing this."]),
            card("What can go wrong if the derived class forgets to implement the hook?",
                 "If the hook has the same name as the base's interface function, the cast finds the base function itself and recurses until the stack overflows. Using distinct names (`area` calls `area_impl`) turns that into a compile error.",
                 twists=["Why is a compile error better here than a test that catches the crash?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                template <typename Derived>
                struct Shape {
                    double area() const { return static_cast<const Derived&>(*this).area_impl(); }
                    double twice_area() const { return 2 * area(); }
                };
                struct Square : Shape<Square> {
                    double side;
                    explicit Square(double s) : side(s) {}
                    double area_impl() const { return side * side; }
                };
                struct Rect : Shape<Rect> {
                    double w, h;
                    Rect(double a, double b) : w(a), h(b) {}
                    double area_impl() const { return w * h; }
                };
                int main() {
                    std::cout << Square{4}.area() << " " << Rect{2, 3}.twice_area() << "\\n";
                }
                """, ["16 12", "16 6", "8 12", "Error: CompileError"], 0,
                    "Each base calls its own derived class's area_impl through the static_cast; no virtual functions are involved."),
            predict("""
                #include <iostream>
                template <typename D>
                struct Counted {
                    static inline int alive = 0;
                    Counted() { ++alive; }
                    ~Counted() { --alive; }
                };
                struct Order : Counted<Order> {};
                struct Trade : Counted<Trade> {};
                int main() {
                    Order a, b;
                    { Order c; Trade t; }
                    Trade u;
                    std::cout << Counted<Order>::alive << " " << Counted<Trade>::alive << "\\n";
                }
                """, ["2 1", "3 2", "3 1", "4 2"], 0,
                    "Counted<Order> and Counted<Trade> are separate classes with separate counters. c and t were destroyed at the end of their block."),
            predict("""
                #include <iostream>
                template <typename D>
                struct Ordered {
                    friend bool operator>(const D& a, const D& b)  { return b < a; }
                    friend bool operator>=(const D& a, const D& b) { return !(a < b); }
                };
                struct Price : Ordered<Price> {
                    long paise;
                    explicit Price(long p) : paise(p) {}
                    friend bool operator<(const Price& a, const Price& b) { return a.paise < b.paise; }
                };
                int main() {
                    Price chai{1500}, samosa{2000};
                    std::cout << (samosa > chai) << (chai >= samosa) << "\\n";
                }
                """, ["10", "01", "11", "Error: CompileError"], 0,
                    "The mixin defines > and >= using the derived class's <. 2000 > 1500 is true; 1500 >= 2000 is false."),
            fill("Fill in the base class argument so the program prints `9`.", """
                #include <iostream>
                template <typename Derived>
                struct Shape {
                    double area() const { return static_cast<const Derived&>(*this).area_impl(); }
                };
                struct Square : Shape<____> {
                    double side = 3;
                    double area_impl() const { return side * side; }
                };
                int main() { std::cout << Square{}.area() << "\\n"; }
                """, ["Square", "Shape<Square>", "void"], 0,
                 "CRTP passes the derived class itself. With `Shape<Square>` the cast targets a type the object isn't, and `void` can't be a reference target; both fail to compile.",
                 expect="9"),
            predict("""
                #include <iostream>
                template <typename D>
                struct Shape {
                    double area() const { return static_cast<const D&>(*this).area_impl(); }
                private:
                    Shape() = default;
                    friend D;
                };
                struct Square : Shape<Square> {
                    double area_impl() const { return 4; }
                };
                struct Circle : Shape<Square> {
                    double area_impl() const { return 3; }
                };
                int main() {
                    Circle c;
                    std::cout << c.area() << "\\n";
                }
                """, ["Error: CompileError", "3", "4", "0"], 0,
                    "Only Square is a friend of Shape<Square>, so Circle can't call the private base constructor and can't be created. The copy-paste bug becomes a compile error instead of undefined behaviour."),
            predict("""
                #include <iostream>
                #include <memory>
                struct Session : std::enable_shared_from_this<Session> {
                    std::shared_ptr<Session> self() { return shared_from_this(); }
                };
                int main() {
                    auto s = std::make_shared<Session>();
                    auto t = s->self();
                    std::cout << s.use_count() << "\\n";
                }
                """, ["2", "1", "3", "Error: CompileError"], 0,
                    "enable_shared_from_this is a CRTP base. shared_from_this shares ownership with the existing shared_ptr, so there are two owners, not a second control block."),
            review("An AI added a new feed type by copying an existing class. Tests sometimes print nonsense prices. What's the bug?", """
                template <typename D>
                struct Feed {
                    double mid() const { return static_cast<const D&>(*this).mid_impl(); }
                };
                struct NseFeed : Feed<NseFeed> { double bid, ask; double mid_impl() const { return (bid + ask) / 2; } };
                struct BseFeed : Feed<NseFeed> { double last; double mid_impl() const { return last; } };
                """, ["Line 6: BseFeed derives from Feed<NseFeed>, so mid() casts a BseFeed to NseFeed: undefined behaviour",
                      "Line 3: static_cast must be dynamic_cast here",
                      "Line 5: mid_impl must be virtual",
                      "Nothing is wrong"], 0,
                     "The base trusts its template argument. A private constructor plus `friend D;` in Feed makes this a compile error; C++23 deducing this avoids it entirely."),
            review("An AI wrote this CRTP base for jobs. A new job type forgot to add its own `run`. What happens when it's called?", """
                template <typename D>
                struct Job {
                    void run() { static_cast<D&>(*this).run(); }
                };
                struct Backup : Job<Backup> {
                    void run() { /* copies files */ }
                };
                struct Cleanup : Job<Cleanup> {};
                // Cleanup{}.run();
                """, ["Cleanup::run is the base's run, which calls itself forever until the stack overflows",
                      "It fails to compile because Cleanup has no run",
                      "It calls Backup::run by mistake",
                      "Nothing happens: the call is optimised away"], 0,
                     "Name lookup in Cleanup finds the inherited Job<Cleanup>::run, so the cast calls the same function again. Name the hook differently (`run_impl`) so a missing hook is a compile error."),
            concept("Which of these can CRTP alone NOT do?",
                    ["Keep squares and circles in one `std::vector<Shape*>` and call area() on each at run time",
                     "Call the derived class's method without a virtual call",
                     "Give each derived class its own static counter",
                     "Let the compiler inline the derived class's method into the base's code"], 0,
                    "Shape<Square> and Shape<Circle> share no base type, so there's no single pointer type. Use virtual functions or std::variant for a run-time mix."),
            scenario("Profiling your exchange gateway shows 8% of time in indirect calls to `virtual void on_message(const Msg&)` on one handler class, which is the only implementation in that build. What do you try first?",
                     ["Mark the handler class `final` (or switch to a CRTP base) so the calls can be devirtualised and inlined, then measure",
                      "Rewrite the gateway in assembly", "Add more threads", "Replace the handler with std::function"], 0,
                     "With one known type, the compiler can resolve the call statically if it is allowed to. `final` is the cheapest change; CRTP makes it guaranteed. std::function also calls indirectly."),
            concept("What does C++23 'deducing this' let a base class do?",
                    ["Learn the real derived type at each call through `this auto& self`, without being a template", "Make every function virtual automatically",
                     "Deduce template arguments of the derived class's constructor", "Call private members of the derived class"], 0,
                    "An explicit object parameter `this Self& self` is deduced as the type of the object it's called on, which is what CRTP's template argument was for."),
            order("Put the lines in order to write a CRTP base and derived class that print `hi Asha`.", [
                "#include <iostream>",
                "template <typename D> struct Greeter {",
                "    void greet() const { std::cout << \"hi \" << static_cast<const D&>(*this).name() << \"\\n\"; }",
                "};",
                "struct Person : Greeter<Person> { const char* name() const { return \"Asha\"; } };",
                "int main() { Person{}.greet(); }",
            ], "The base template comes first, then the derived class that names itself as the argument, then main.", expect="hi Asha"),
        ],
        hook=hook(
            "CRTP is a form that says 'fill in your own name here' and the derived class writes its own name on it. Because the name is printed on the form before the office opens, nobody has to look it up at the counter, which is why it's fast. Write someone else's name and the office trusts you anyway.",
            "Static polymorphism: the base knows the derived type at compile time, so calls inline; guard the template argument.",
        ),
    ),
]


MEDIA = {
    "cpp-tpl-basics": [
        diagram(
            "One template, one function per type",
            "Each call deduces T and the compiler stamps out a separate function from the recipe in the header. "
            "The three instantiations are unrelated functions with their own machine code.",
            [
                box("c1", "biggest(3, 7)", 0, 0, "call in main.cpp", "name"),
                box("c2", "biggest(2.5, 1.5)", 0, 1, "call in main.cpp", "name"),
                box("c3", "biggest('a', 'z')", 0, 2, "call in main.cpp", "name"),
                box("tpl", "template biggest<T>", 1, 3, "recipe in the header", "muted"),
                box("i1", "biggest<int>", 2, 0, "generated code", "object"),
                box("i2", "biggest<double>", 2, 1, "generated code", "object"),
                box("i3", "biggest<char>", 2, 2, "generated code", "object"),
                box("obj", "main.o", 4, 1, "all three inside", "accent"),
            ],
            [
                arrow("c1", "i1", "T = int"), arrow("c2", "i2", "T = double"), arrow("c3", "i3", "T = char"),
                arrow("tpl", "i1", None, True), arrow("tpl", "i2", None, True), arrow("tpl", "i3", None, True),
                arrow("i1", "obj"), arrow("i2", "obj"), arrow("i3", "obj"),
            ],
        ),
    ],
    "cpp-tpl-specialisation": [
        diagram(
            "Which version of Kind<X> is used?",
            "The compiler collects every specialisation that matches and uses the most specialised one; "
            "if none matches, the primary template is used.",
            [
                box("q1", "Kind<double>", 0, 0, None, "name"),
                box("q2", "Kind<bool>", 0, 1, None, "name"),
                box("q3", "Kind<int*>", 0, 2, None, "name"),
                box("q4", "Kind<vector<char>>", 0, 3, None, "name"),
                box("p", "primary Kind<T>", 3, 0, "the general case", "muted"),
                box("f", "full Kind<bool>", 3, 1, "template <>", "accent"),
                box("pp", "partial Kind<T*>", 3, 2, "any pointer", "object"),
                box("pv", "partial Kind<vector<T>>", 3, 3, "any vector", "object"),
            ],
            [
                arrow("q1", "p", "no special match"), arrow("q2", "f", "exact match"),
                arrow("q3", "pp", "T = int"), arrow("q4", "pv", "T = char"),
            ],
        ),
    ],
    "cpp-tpl-variadic": [
        diagram(
            "Left fold vs right fold for 10, 3, 2",
            "The position of ... decides the grouping. For + and * it makes no difference; for - and / it does.",
            [
                box("lf", "(... - xs)", 0, 0, "left fold", "name"),
                box("lx", "(10 - 3) - 2", 2, 0, "group from the left", "plain"),
                box("lr", "5", 4, 0, None, "accent"),
                box("rf", "(xs - ...)", 0, 1, "right fold", "name"),
                box("rx", "10 - (3 - 2)", 2, 1, "group from the right", "plain"),
                box("rr", "9", 4, 1, None, "accent"),
            ],
            [arrow("lf", "lx", "expands to"), arrow("lx", "lr"), arrow("rf", "rx", "expands to"), arrow("rx", "rr")],
        ),
    ],
    "cpp-tpl-traits": [
        diagram(
            "What std::decay_t does",
            "decay_t applies the conversions of passing by value: references and const go, arrays become pointers, "
            "functions become function pointers.",
            [
                box("a", "const int&", 0, 0, "reference to const", "name"),
                box("b", "int[3]", 0, 1, "array", "name"),
                box("c", "int(double)", 0, 2, "function type", "name"),
                box("a2", "int", 3, 0, None, "object"),
                box("b2", "int*", 3, 1, None, "object"),
                box("c2", "int(*)(double)", 3, 2, "function pointer", "object"),
            ],
            [arrow("a", "a2", "decay_t"), arrow("b", "b2", "decay_t"), arrow("c", "c2", "decay_t")],
        ),
    ],
    "cpp-tpl-crtp": [
        diagram(
            "CRTP call vs virtual call",
            "With CRTP the base casts to the derived type it was given, so the call target is known at compile time and inlines. "
            "A virtual call loads the vtable pointer and jumps indirectly at run time.",
            [
                box("cb", "Shape<Square>::area", 0, 0, "static_cast to Square", "name"),
                box("cd", "Square::area_impl", 3, 0, "direct call, inlined", "accent"),
                box("vb", "shape->area()", 0, 1, "virtual call", "name"),
                box("vt", "vtable", 2, 1, "load pointer", "muted"),
                box("vd", "Square::area", 3, 1, "indirect jump", "object"),
            ],
            [arrow("cb", "cd", "compile time"), arrow("vb", "vt", "run time", True), arrow("vt", "vd", None, True)],
        ),
    ],
}
