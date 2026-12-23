from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 13,
    "id": "cpp-tool",
    "title": "Tools of a C++ engineer",
    "goal": "Build, debug and test C++ projects the way teams do.",
}

TOPICS = [
    topic(
        "cpp-tool-cmake", "Build systems and CMake", "core", 3, 5, 25,
        covers=[
            "targets, libraries and executables",
            "include directories and linking: target_include_directories, target_link_libraries, PUBLIC / PRIVATE / INTERFACE",
            "Debug vs Release builds: CMAKE_BUILD_TYPE, RelWithDebInfo, NDEBUG, --config for multi-config generators",
            "package managers: vcpkg, Conan (and FetchContent)",
            "compile_commands.json for tools",
            "common CMake mistakes",
        ],
        brief=md("""
            - CMake doesn't build code; it **generates** a build (Ninja, Make, Visual Studio) from `CMakeLists.txt`. Configure with `cmake -S . -B build`, build with `cmake --build build`.
            - Everything is a **target**: `add_executable(app main.cpp)` or `add_library(core src/core.cpp)`.
            - Attach settings to targets: `target_include_directories`, `target_link_libraries`, `target_compile_features(app PRIVATE cxx_std_20)`.
            - **PRIVATE** = only this target needs it; **INTERFACE** = only users need it; **PUBLIC** = both.
            - Build types: **Debug** (`-g`, no optimisation), **Release** (`-O3 -DNDEBUG`), **RelWithDebInfo** (`-O2 -g -DNDEBUG`). `NDEBUG` switches `assert` off.
            - Get libraries with **vcpkg** or **Conan**, then `find_package(fmt REQUIRED)` and link `fmt::fmt`.
            - `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` writes **compile_commands.json** for clangd and clang-tidy.
            - **Trap:** leaving `CMAKE_BUILD_TYPE` empty with Make or Ninja gives an unoptimised build with no `-g`: neither fast nor debuggable.
        """),
        deep=md("""
            ### Why a build system at all
            One file builds with one `g++` line. A real project has hundreds of `.cpp` files, third-party libraries, tests, and has to build on Linux, macOS and Windows. A build system works out what depends on what and rebuilds only what changed. **CMake** is the de facto standard for C++: it reads `CMakeLists.txt` and **generates** files for a real build tool (Ninja, Make, Visual Studio, Xcode). Bazel (Google) and Meson are the other names you will hear.

            ### Targets: the modern way
            Old CMake set global variables. Modern CMake (3.x) is built on **targets** and their properties:

            ```cmake
            cmake_minimum_required(VERSION 3.20)
            project(upi_ledger LANGUAGES CXX)

            add_library(ledger src/ledger.cpp src/txn.cpp)
            target_include_directories(ledger PUBLIC include)
            target_compile_features(ledger PUBLIC cxx_std_20)

            find_package(fmt CONFIG REQUIRED)
            target_link_libraries(ledger PRIVATE fmt::fmt)

            add_executable(ledger_cli app/main.cpp)
            target_link_libraries(ledger_cli PRIVATE ledger)
            ```

            `ledger_cli` links `ledger`, and because `ledger`'s include directory and C++20 requirement are **PUBLIC**, `ledger_cli` gets them too. `fmt` is **PRIVATE**: only `ledger`'s own `.cpp` files use it, so users of `ledger` don't see its headers on their include path. (A static library's private dependencies are still linked into the final program; CMake handles that.)

            | keyword | this target uses it | targets that link this one get it |
            |---|---|---|
            | `PRIVATE` | yes | no |
            | `INTERFACE` | no | yes (header-only libraries) |
            | `PUBLIC` | yes | yes |

            Rule of thumb: if a library's **public header** includes `<fmt/core.h>`, `fmt` must be PUBLIC; if only its `.cpp` does, PRIVATE.

            ### Configure, build, test
            ```bash
            cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
            cmake --build build -j 8
            ctest --test-dir build --output-on-failure
            ```
            Always build **out of source** (`build/`), so you can delete it and start again.

            ### Debug vs Release
            With GCC and Clang the build types add these flags:

            | type | flags | use |
            |---|---|---|
            | Debug | `-g` | stepping in a debugger |
            | Release | `-O3 -DNDEBUG` | shipping, benchmarks |
            | RelWithDebInfo | `-O2 -g -DNDEBUG` | profiling, production crash dumps |
            | MinSizeRel | `-Os -DNDEBUG` | embedded, small binaries |

            `NDEBUG` turns every `assert` into nothing, so code inside an `assert` must never have side effects. Single-config generators (Make, Ninja) choose the type at configure time with `CMAKE_BUILD_TYPE`; multi-config ones (Visual Studio, Xcode, Ninja Multi-Config) choose at build time: `cmake --build build --config Release`. Setting `CMAKE_BUILD_TYPE` there does nothing.

            ### Dependencies
            - **vcpkg** (Microsoft): a `vcpkg.json` manifest lists packages; point CMake at its toolchain file and `find_package` just works.
            - **Conan** (JFrog): a `conanfile.txt`/`conanfile.py`, binary caches, profiles per compiler. Popular in companies with many internal packages.
            - **FetchContent** (built into CMake): downloads a source dependency at configure time. Fine for small things like GoogleTest; slow for big ones.
            Never copy random `.a` files into the repo: they break when the compiler or flags change.

            ### compile_commands.json
            Tools like **clangd** (editor autocomplete), **clang-tidy** and code indexers need the exact flags each file is compiled with. `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` writes them to `build/compile_commands.json` (Make and Ninja generators). Symlink it to the repo root so editors find it.

            ### Common mistakes
            - Global `include_directories()`, `link_libraries()` or editing `CMAKE_CXX_FLAGS` instead of per-target commands: settings leak into every target.
            - Hard-coding `-std=c++20` or `-O2` in flags instead of `target_compile_features` and build types.
            - `file(GLOB ...)` for sources: new files aren't picked up until you re-run CMake.
            - Linking a library by file path (`/usr/lib/libssl.so`) instead of its imported target (`OpenSSL::SSL`): you lose its include paths and dependencies.
            - Marking everything PUBLIC: every user recompiles when a private header changes, and include paths bloat.
            - Forgetting that `assert` vanishes in Release, then shipping a check that only ever ran in Debug.

            Use it when: a project has more than a couple of files, any third-party library, or must build on more than one machine.
        """),
        interview=[
            card("What's the difference between PUBLIC, PRIVATE and INTERFACE in `target_link_libraries`?",
                 "PRIVATE: only this target uses the dependency. INTERFACE: only targets that link this one need it (typical for header-only libraries). PUBLIC: both. It decides which include paths, definitions and link flags propagate to consumers.",
                 twists=["Your library's header includes `<nlohmann/json.hpp>`, but you linked it PRIVATE. What breaks, and where?",
                         "Why not just make everything PUBLIC?"]),
            card("What do Debug and Release builds change?",
                 "Debug adds `-g` and no optimisation, so the debugger maps code exactly. Release adds `-O3 -DNDEBUG`: fast, and every `assert` is compiled out. RelWithDebInfo (`-O2 -g -DNDEBUG`) keeps symbols for profiling and crash dumps.",
                 twists=["A bug happens only in Release. Name three likely causes.",
                         "`cmake -DCMAKE_BUILD_TYPE=Release` with Visual Studio still gives a Debug build. Why?"], trap=True),
            card("What is compile_commands.json and who uses it?",
                 "A JSON list of every source file with the exact compiler command used for it. clangd, clang-tidy, IDEs and code-search tools read it to see the same include paths and macros the compiler sees. CMake writes it with `CMAKE_EXPORT_COMPILE_COMMANDS=ON`.",
                 twists=["clangd shows red squiggles on `#include \"ledger.hpp\"` but the build works. What's the likely fix?"]),
            card("How do you add a third-party library to a CMake project?",
                 "Install it with a package manager (vcpkg or Conan) or FetchContent, then `find_package(Lib CONFIG REQUIRED)` and `target_link_libraries(app PRIVATE Lib::Lib)`. Link the imported target, not a file path, so include paths and transitive dependencies come with it.",
                 twists=["Why is checking a prebuilt `.a` file into git a bad idea?"]),
            card("Why does modern CMake prefer `target_*` commands over `include_directories` and `CMAKE_CXX_FLAGS`?",
                 "Target commands scope settings to one target and propagate them through PUBLIC/INTERFACE in a controlled way. Global commands leak into every target, including third-party ones, which makes builds fragile and hard to reason about.",
                 twists=["A teammate adds `-Werror` to `CMAKE_CXX_FLAGS` and a vendored library stops compiling. What would you do instead?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                int main() {
                #ifdef NDEBUG
                    std::cout << "asserts off\\n";
                #else
                    std::cout << "asserts on\\n";
                #endif
                }
                """, ["asserts on", "asserts off", "Error: CompileError"], 0,
                    "The checker compiles with `g++ -std=c++20 -O2` and nothing else. Optimisation flags never define `NDEBUG`; CMake's Release and RelWithDebInfo types add `-DNDEBUG`.",
                    prompt="This is compiled with `g++ -std=c++20 -O2` only. What does it print?"),
            predict("""
                #include <cassert>
                #include <iostream>
                int main() {
                    int processed = 0;
                    assert(++processed == 1);
                    std::cout << processed << "\\n";
                }
                """, ["1", "0", "2", "Error: CompileError"], 0,
                    "Without `NDEBUG` the assert runs and increments `processed`, so 1 prints. In a CMake Release build the whole `assert` vanishes and it would print 0: never put side effects in an assert.",
                    prompt="Compiled with `g++ -std=c++20 -O2` (no `-DNDEBUG`). What does it print?"),
            concept("Library `ledger` has `ledger.hpp`, which includes `<fmt/core.h>`. How should `ledger` link `fmt`?",
                    ["PUBLIC, because users of ledger.hpp also need fmt's headers", "PRIVATE, because only ledger's .cpp files call fmt",
                     "INTERFACE, because ledger itself never uses fmt", "It doesn't matter; CMake copies headers automatically"], 0,
                    "Anything a public header includes is part of the library's interface, so the dependency must propagate: PUBLIC."),
            review("An AI wrote this CMakeLists.txt. What's the most important problem?", """
                cmake_minimum_required(VERSION 3.20)
                project(shop)
                set(CMAKE_CXX_FLAGS "-std=c++20 -O2")
                include_directories(include)
                file(GLOB SRC src/*.cpp)
                add_executable(shop ${SRC})
                target_link_libraries(shop /usr/lib/x86_64-linux-gnu/libssl.so)
                """, ["Line 7: links a hard-coded file path instead of the OpenSSL::SSL imported target",
                      "Line 2: project() must list a version number",
                      "Line 6: executables can't take a variable as source list",
                      "Nothing is wrong"], 0,
                   "A raw path breaks on other machines and drops OpenSSL's include paths and its libcrypto dependency. Use `find_package(OpenSSL REQUIRED)` and link `OpenSSL::SSL`. Lines 3-5 are also old-style habits worth fixing."),
            scenario("You configure with `cmake -S . -B build` (Ninja, no build type) and your benchmark is 6x slower than a colleague's. What's going on?",
                     ["CMAKE_BUILD_TYPE is empty, so no optimisation flags were added", "Ninja is slower than Make at run time",
                      "CMake always builds Debug unless you edit CMakeLists.txt", "Your CPU doesn't support -O2"], 0,
                     "With single-config generators an empty build type adds no `-O` flag. Pass `-DCMAKE_BUILD_TYPE=Release` (or set a default in CMakeLists.txt)."),
            fill("Fill in the blank so C++20 is required for `core` and every target that links it, without touching global flags.", """
                add_library(core src/core.cpp)
                target_compile_features(core ____ cxx_std_20)
                """, ["PUBLIC", "PRIVATE", "GLOBAL", "REQUIRED"], 0,
                 "PUBLIC applies the feature to `core` and propagates it to targets that link `core`. PRIVATE would not propagate; GLOBAL and REQUIRED aren't valid here."),
            concept("Which build type keeps debug symbols but is still optimised and has asserts off?",
                    ["RelWithDebInfo", "Debug", "Release", "MinSizeRel"], 0,
                    "RelWithDebInfo is `-O2 -g -DNDEBUG` with GCC/Clang: close to production speed, and crash dumps still have function names and lines."),
            scenario("clangd in VS Code underlines every `#include \"core/ledger.hpp\"` in red, but `cmake --build build` succeeds. What do you do?",
                     ["Configure with -DCMAKE_EXPORT_COMPILE_COMMANDS=ON and point clangd at build/compile_commands.json",
                      "Move every header next to main.cpp", "Reinstall the compiler", "Add the headers to add_executable"], 0,
                     "clangd guesses flags when it has no compilation database. compile_commands.json gives it the real include paths."),
            order("Put the commands in the order a new teammate runs them to build and test the project.", [
                "git clone https://example.com/irctc-sim.git",
                "cd irctc-sim",
                "cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug",
                "cmake --build build -j 8",
                "ctest --test-dir build --output-on-failure",
            ], "Get the code, configure (generate the build), compile, then run the tests the build produced."),
            concept("You use the Visual Studio generator. How do you get a Release build?",
                    ["cmake --build build --config Release", "cmake -DCMAKE_BUILD_TYPE=Release, and that's all",
                     "Add -O3 to CMAKE_CXX_FLAGS", "Release isn't available on Windows"], 0,
                    "Multi-config generators hold every configuration at once; you pick one at build time with `--config`. `CMAKE_BUILD_TYPE` is ignored there."),
            concept("Why is `file(GLOB SRC src/*.cpp)` discouraged for listing sources?",
                    ["Files added later aren't built until CMake is re-run", "GLOB is removed in CMake 3.20",
                     "It compiles headers twice", "It only works on Linux"], 0,
                    "The glob runs at configure time. Add `payment.cpp` and an ordinary build won't see it. List files explicitly (or use CONFIGURE_DEPENDS, which has costs)."),
        ],
        hook=hook(
            "CMake is a wedding planner, not the cook. It writes the schedule (which dish needs which ingredients, who gets served what) and hands it to the kitchen staff, Ninja or Make, who do the cooking.",
            "Targets own their settings; PUBLIC shares them, PRIVATE keeps them.",
        ),
    ),
    topic(
        "cpp-tool-debug", "Debugging with gdb and core dumps", "core", 2, 5, 25,
        covers=[
            "breakpoints, stepping, backtraces: break, run, next, step, finish, continue, bt, frame",
            "inspecting variables and memory: print, ptype, info locals, x, ptr@n, pretty printers",
            "core dumps: ulimit -c, coredumpctl, gcore, keeping symbols",
            "debugging optimised code: <optimized out>, inlining, -Og, RelWithDebInfo",
            "watchpoints for memory corruption (and when a sanitizer is the better tool)",
            "IDE debuggers: VS Code, CLion, Visual Studio, lldb",
        ],
        brief=md("""
            - Compile with `-g` (and ideally `-O0` or `-Og`), then `gdb ./app`.
            - `break file.cpp:42` (or `b func`), `run`, then `next` (step over), `step` (step into), `finish` (run to the end of this function), `continue`.
            - `bt` prints the **backtrace**: the chain of calls that led here. `frame 2` (or `up`/`down`) moves between them.
            - `print x`, `info locals`, `ptype x`; `p *arr@5` shows 5 elements; `x/8xb ptr` dumps raw bytes.
            - A **core dump** is a snapshot of a crashed process. Enable with `ulimit -c unlimited` (or `coredumpctl` on systemd), then `gdb ./app core`.
            - Optimised builds show `<optimized out>` and jump around; use `-Og` or RelWithDebInfo.
            - `watch -l obj.total` stops the moment anything writes that memory.
            - **Trap:** a binary built without `-g` gives a backtrace of `??` and addresses; keep the symbols of every build you ship.
        """),
        deep=md("""
            ### A first session
            ```cpp
            // fare.cpp: g++ -std=c++20 -g -O0 fare.cpp -o fare
            int fare(int km, int age) {
                int base = km * 2;
                return age >= 60 ? base / 2 : base;
            }
            ```
            ```text
            $ gdb ./fare
            (gdb) break fare            # or: b fare.cpp:3
            (gdb) run
            (gdb) info args             # km = 140, age = 61
            (gdb) next                  # run one line, stepping over calls
            (gdb) print base            # $1 = 280
            (gdb) finish                # run until fare() returns; shows "Value returned is 140"
            ```
            The core commands: `run`, `break`/`tbreak` (one-shot), `continue`, `next`, `step`, `finish`, `until` (leave a loop), `bt`, `frame N`, `up`, `down`, `print`, `display` (print after every step), `info locals`, `info breakpoints`, `delete`. A **conditional breakpoint** saves hours: `break ledger.cpp:88 if amount < 0`. For C++, `catch throw` stops at the moment any exception is thrown, before the stack unwinds.

            ### Backtraces
            `bt` lists frames from the innermost (frame 0, where you stopped) outwards to `main`. `bt full` adds each frame's locals. When a program crashes with a segfault, the first thing to do is `bt`: the top frame often shows the null pointer or the bad index.

            ### Looking at data
            - `print v` on a `std::vector` shows `std::vector of length 3 = {10, 20, 30}` thanks to libstdc++'s **pretty printers**.
            - `p *ptr@n` prints `n` elements starting at `ptr`; `p arr[4]@3` prints three from index 4.
            - `x/16xb buf` examines 16 bytes in hex; `x/4dw` four 4-byte words as decimals.
            - `ptype obj` shows the full type, useful for templates.
            - `p obj.size()` calls functions in the live process; with optimised code they may have been inlined away.

            ### Core dumps
            A core dump is the memory image of a process at the instant it died. You can debug a crash that happened on a server at 3 a.m. without reproducing it.

            ```text
            $ ulimit -c unlimited           # allow cores in this shell
            $ ./orders                      # Segmentation fault (core dumped)
            $ gdb ./orders core             # or: coredumpctl gdb orders  (systemd)
            (gdb) bt
            ```
            Where cores go is set by `/proc/sys/kernel/core_pattern`; on most modern distros systemd-coredump collects them and `coredumpctl list` shows them. `gcore <pid>` snapshots a running process without killing it (good for a hung service). The binary you open must be the **exact** build that crashed, with its symbols. Teams ship stripped binaries and keep the debug info separately (`objcopy --only-keep-debug`, build IDs, `debuginfod` servers).

            ### Optimised code
            At `-O2` the compiler keeps values in registers, deletes variables, inlines functions and reorders lines. So gdb shows `<optimized out>`, steps seem to jump backwards, and inlined frames appear in `bt` without their own stack frame. Options:
            - Debug with `-O0 -g` when you can reproduce locally.
            - `-Og` (GCC) optimises only in ways that keep debugging usable.
            - Ship **RelWithDebInfo** (`-O2 -g`) so crash dumps still name functions and lines.
            - Add `-fno-omit-frame-pointer` for reliable stack traces in profilers.
            If a bug appears only at `-O2`, suspect undefined behaviour first, and run the sanitizers.

            ### Watchpoints for corruption
            Something keeps changing `order.total` and you can't see what. `watch order.total` stops on every write and shows old and new values plus the line that wrote it. `watch -l` watches the **address**, so it keeps working after the variable's scope ends (useful when a dangling pointer writes into freed memory). `rwatch` stops on reads, `awatch` on both. x86 CPUs have only four hardware debug registers, so you can watch only a few small locations at full speed; beyond that gdb falls back to single-stepping, which is painfully slow.

            For heap corruption and use-after-free, **AddressSanitizer** (`-fsanitize=address -g`) is often faster: it stops at the bad access and prints where the memory was allocated and freed. Use gdb when you need to see *why* a value is wrong; ASan when memory is being misused.

            ### IDE debuggers and lldb
            Every IDE drives the same engines: **VS Code** (C/C++ extension with gdb, or CodeLLDB), **CLion** (gdb or lldb), **Visual Studio** on Windows (its own debugger; crash dumps are `.dmp` minidumps). On macOS the system debugger is **lldb**; the commands are close (`b`, `r`, `n`, `s`, `bt`, `frame variable`). IDEs are faster for clicking through frames; the command line wins over SSH, on servers and inside containers. Knowing both is expected. `rr` (record and replay, Linux) lets you run a failing execution backwards with `reverse-continue`, which turns flaky bugs into repeatable ones.

            Use it when: a crash, a wrong value or a hang can't be explained from reading code and logs in five minutes.
        """),
        interview=[
            card("Your service segfaults in production once a day. How do you investigate?",
                 "Enable core dumps (or collect them with systemd-coredump), keep the exact binary and its debug symbols, load the core in gdb and start with `bt` and `frame`/`info locals`. Then reproduce with AddressSanitizer and UBSan, since many such crashes are use-after-free, out-of-bounds or a data race.",
                 twists=["The core file opens but `bt` shows only `??`. What went wrong at build time?",
                         "The service hangs instead of crashing. How do you get the same information without killing it?"]),
            card("What's the difference between `next`, `step` and `finish` in gdb?",
                 "`next` runs the current line and steps over any calls in it. `step` goes into the first called function. `finish` runs until the current function returns and prints its return value.",
                 twists=["`step` on a line calling `std::sort` drops you into libstdc++ headers. How do you avoid that?"]),
            card("What is a watchpoint and when would you use one?",
                 "A breakpoint on data: gdb stops whenever a memory location is written (`watch`), read (`rwatch`) or either (`awatch`). It finds who corrupts a value when the writer isn't obvious, such as a stray pointer.",
                 twists=["Why can watching a large array make the program crawl?",
                         "The variable goes out of scope and gdb deletes your watchpoint. How do you keep watching that memory?"]),
            card("Why is debugging an `-O2` build hard, and what do you do about it?",
                 "The optimiser removes variables, inlines functions and reorders code, so values show as `<optimized out>` and stepping jumps around. Reproduce at `-O0`/`-Og` if you can; otherwise use RelWithDebInfo symbols, read the disassembly, and suspect UB if behaviour differs between levels.",
                 twists=["A bug disappears when you add a `printf`. What does that suggest?"], trap=True),
        ],
        checks=[
            predict("""
                #include <iostream>
                void leaf() { std::cout << "leaf "; }
                void mid() { std::cout << "mid> "; leaf(); std::cout << "<mid"; }
                int main() { mid(); std::cout << "\\n"; }
                """, ["mid> leaf <mid", "leaf mid> <mid", "mid> <mid leaf", "leaf <mid mid>"], 0,
                    "`mid` prints, calls `leaf`, then finishes. If you broke in `leaf`, `bt` would list `leaf` (frame 0), `mid` (frame 1), `main` (frame 2)."),
            predict("""
                int balance = 500;
                int& wallet = balance;
                auto pay = [&](int amount) { wallet -= amount; };
                pay(120);
                pay(80);
                std::cout << balance << "\\n";
                """, ["300", "500", "380", "420"], 0,
                    "`wallet` is another name for `balance`, so both payments change it: 500 - 120 - 80 = 300. `watch balance` would stop twice inside the lambda, even though the lambda never says `balance`."),
            predict("""
                #include <iostream>
                #include <source_location>
                void log(const char* msg, std::source_location loc = std::source_location::current()) {
                    std::cout << loc.line() << ": " << msg << "\\n";
                }
                int main() {
                    log("payment failed");
                }
                """, ["7: payment failed", "3: payment failed", "4: payment failed", "Error: CompileError"], 0,
                    "A defaulted `source_location::current()` captures the caller's position, line 7. This is how logging macros (and C++20 code without macros) record where an error happened, like a debugger's line info."),
            concept("You stopped at a breakpoint inside a loop and want to run until the current function returns and see its result. Which command?",
                    ["finish", "next", "step", "until"], 0,
                    "`finish` runs to the end of the current function and prints the returned value. `until` only leaves the current loop."),
            fill("Fill in the gdb command that stops whenever any code writes to `order.total`, even after `order` goes out of scope.", """
                (gdb) ____ order.total
                """, ["watch -l", "break", "print", "display"], 0,
                 "`watch -l` sets a watchpoint on the location (address), so it survives the end of the variable's scope. `break` needs a line or function, `print` and `display` only show values."),
            scenario("Production crashed. `gdb ./server core` works but `bt` shows only `?? ()` lines and hex addresses. What's the most likely cause?",
                     ["The shipped binary had no debug symbols, and they weren't kept anywhere", "Core dumps can't contain a stack",
                      "gdb only reads cores from Debug builds", "The crash happened in the kernel"], 0,
                     "Without symbols gdb can't map addresses to functions. Build with `-g` (RelWithDebInfo), strip for shipping, and archive the debug info by build ID."),
            scenario("A value is wrong only in the `-O2` build; in gdb it shows `<optimized out>`. What is your best first move?",
                     ["Rebuild with sanitizers (-fsanitize=address,undefined) and rerun the failing case", "Add `volatile` to every variable",
                      "Ship the -O0 build instead", "Assume a compiler bug and file a report"], 0,
                     "Behaviour that changes with optimisation is usually undefined behaviour in your code. Sanitizers point at it directly; compiler bugs are rare."),
            review("An AI wrote this and says 'it crashes randomly, gdb shows garbage in `name`'. What's the bug?", """
                #include <iostream>
                #include <string>
                const char* customer_name(int id) {
                    std::string name = "cust-" + std::to_string(id);
                    return name.c_str();
                }
                int main() {
                    std::cout << customer_name(42) << "\\n";
                }
                """, ["Line 5: returns a pointer into a local string that is destroyed when the function returns",
                      "Line 4: std::to_string can't take an int", "Line 8: cout can't print a const char*", "Nothing is wrong"], 0,
                   "The pointer dangles as soon as `name` dies. gdb would show whatever reused that memory. Return `std::string` by value; ASan reports this as stack-use-after-return or use-after-free."),
            order("Put the steps of a gdb session for a crash in order.", [
                "g++ -std=c++20 -g -O0 orders.cpp -o orders",
                "gdb ./orders",
                "(gdb) run",
                "(gdb) bt",
                "(gdb) frame 1",
                "(gdb) info locals",
            ], "Build with symbols, start gdb, run until the crash, see the call chain, pick the interesting frame, then look at its variables."),
            concept("Why can you usually set only a few hardware watchpoints at once on x86?",
                    ["The CPU has only four debug address registers", "gdb limits it to save memory",
                     "Linux allows one watchpoint per thread", "Watchpoints need a core dump"], 0,
                    "Hardware watchpoints use the CPU's debug registers (DR0-DR3). When they run out, gdb single-steps the program in software, which is very slow."),
            concept("A long-running service is hung (not crashed). How do you get a core dump without stopping it for long?",
                    ["Run `gcore <pid>` and debug the resulting file", "Send it SIGKILL and read the core",
                     "Set `ulimit -c unlimited` in your own shell", "Restart it under gdb"], 0,
                    "`gcore` attaches briefly, writes a core of the live process and detaches. SIGKILL never produces a core, and `ulimit` in your shell doesn't affect a process already running."),
        ],
        hook=hook(
            "A debugger is the cricket third umpire: freeze the frame, rewind ball by ball, zoom on the crease. A core dump is the photo finish taken at the instant the stumps flew.",
            "Build with -g, start with bt, and watch the memory that changes.",
        ),
    ),
    topic(
        "cpp-tool-testing", "Unit testing and static analysis", "interview", 3, 5, 30,
        covers=[
            "GoogleTest and Catch2 basics: TEST, EXPECT_* vs ASSERT_*, TEST_CASE, CHECK vs REQUIRE, SECTION, running under ctest",
            "test fixtures and parameterised tests: TEST_F, SetUp/TearDown, a fresh fixture per test, TEST_P, Catch2 GENERATE",
            "mocking interfaces: a virtual interface or template seam, gMock MOCK_METHOD and EXPECT_CALL, fakes vs mocks",
            "clang-tidy and cppcheck (on top of -Wall -Wextra and friends)",
            "-Werror and CI: warnings as errors for your own code, sanitizer builds, compiler matrix",
            "fuzzing with libFuzzer: LLVMFuzzerTestOneInput, -fsanitize=fuzzer,address, corpus, regression tests",
        ],
        brief=md("""
            - **GoogleTest**: `TEST(Fare, SeniorHalf) { EXPECT_EQ(fare(100, 61), 100); }`. **Catch2**: `TEST_CASE("senior half") { REQUIRE(fare(100, 61) == 100); }`.
            - `EXPECT_*` / `CHECK` record a failure and carry on; `ASSERT_*` / `REQUIRE` stop the current test.
            - **Fixtures** (`TEST_F`): a fresh object per test, with `SetUp`/`TearDown`. **Parameterised** tests (`TEST_P`, Catch2 `GENERATE`) run one body over a table of inputs.
            - To **mock**, code against an interface (virtual or template); gMock's `MOCK_METHOD` + `EXPECT_CALL` checks the calls.
            - **clang-tidy** and **cppcheck** find bugs the compiler accepts: use-after-move, needless copies, missing `override`.
            - In CI: `-Wall -Wextra -Werror` on your own targets, plus ASan/UBSan and TSan builds.
            - **libFuzzer** throws millions of generated inputs at a function and keeps the ones that crash.
            - **Trap:** `ASSERT_*` only works in functions returning `void`; in a helper that returns a value it won't compile.
        """),
        deep=md("""
            ### GoogleTest in one screen
            ```cpp
            #include <gtest/gtest.h>
            #include "fare.hpp"

            TEST(Fare, SeniorGetsHalf) {
                EXPECT_EQ(fare(140, 61), 140);   // failure is recorded, test continues
            }
            TEST(Fare, RejectsNegativeDistance) {
                EXPECT_THROW(fare(-5, 30), std::invalid_argument);
            }
            ```
            Link `GTest::gtest_main` (it supplies `main`), then in CMake `include(GoogleTest)` and `gtest_discover_tests(fare_tests)` so `ctest` runs every test by name. Useful flags: `--gtest_filter=Fare.*`, `--gtest_repeat=100`, `--gtest_shuffle` (finds tests that secretly depend on each other).

            `EXPECT_*` keeps going after a failure, so one run shows every broken check. `ASSERT_*` returns from the current function at once; use it when continuing would crash (`ASSERT_NE(ptr, nullptr)` before `ptr->...`). Because it expands to a plain `return;`, it only compiles in functions returning `void`. For floating point use `EXPECT_DOUBLE_EQ` or `EXPECT_NEAR`, never `EXPECT_EQ`.

            **Catch2** (v3) is the other common choice: `TEST_CASE`, natural expressions (`REQUIRE(a == b)` prints both sides), `CHECK` (continue) vs `REQUIRE` (stop), and `SECTION`s. Each leaf `SECTION` runs the test case again from the top, so shared setup sits above the sections. **doctest** is a lighter Catch2-like library.

            ### Fixtures and parameterised tests
            ```cpp
            class CartTest : public ::testing::Test {
            protected:
                void SetUp() override { cart.add("rice", 2); }
                Cart cart;
            };
            TEST_F(CartTest, TotalCountsItems) { EXPECT_EQ(cart.count(), 2); }
            ```
            GoogleTest constructs a **new fixture object for every test**: constructor, `SetUp`, the test body, `TearDown`, destructor. Tests never see each other's state, which is the point.

            ```cpp
            class GstTest : public ::testing::TestWithParam<std::pair<int, int>> {};
            TEST_P(GstTest, RoundsToNearestRupee) {
                auto [paise, want] = GetParam();
                EXPECT_EQ(gst_rupees(paise), want);
            }
            INSTANTIATE_TEST_SUITE_P(Edges, GstTest,
                ::testing::Values(std::pair{149, 1}, std::pair{150, 2}, std::pair{0, 0}));
            ```
            Each value becomes its own named test. In Catch2, `auto x = GENERATE(1, 10, 100);` does the same inside one test case.

            ### Mocking
            You can only mock what you can swap. Put the dependency behind a **seam**: a small virtual interface (runtime) or a template parameter (compile time, zero cost).
            ```cpp
            struct PaymentGateway {
                virtual ~PaymentGateway() = default;
                virtual bool charge(const std::string& upi_id, int paise) = 0;
            };
            struct MockGateway : PaymentGateway {
                MOCK_METHOD(bool, charge, (const std::string&, int), (override));
            };
            TEST(Checkout, ChargesOnce) {
                MockGateway gw;
                EXPECT_CALL(gw, charge("asha@okbank", 49900)).WillOnce(::testing::Return(true));
                EXPECT_TRUE(checkout(gw, "asha@okbank", 49900));
            }
            ```
            A **fake** is a working lightweight version (an in-memory database); a **mock** checks *which calls* happened. Over-mocking ties tests to implementation details: prefer fakes and real objects, and mock only at boundaries (network, clock, payment provider).

            ### Static analysis
            Start with compiler warnings: `-Wall -Wextra -Wpedantic -Wshadow -Wconversion`. Then:
            - **clang-tidy** reads `compile_commands.json` and runs hundreds of checks: `bugprone-use-after-move`, `performance-unnecessary-copy-initialization`, `modernize-use-override`, `cppcoreguidelines-*`. Many come with automatic fixes (`-fix`). CMake can run it during the build via `CMAKE_CXX_CLANG_TIDY`.
            - **cppcheck** works even without a compilation database and is good at null dereferences, leaks and out-of-bounds indexes in older code.
            Neither proves code correct; they catch patterns cheaply.

            ### -Werror and CI
            `-Werror` makes every warning fail the build, so warnings can't pile up. Apply it to **your own** targets only (`target_compile_options(app PRIVATE -Werror)` or CMake 3.24's `CMAKE_COMPILE_WARNING_AS_ERROR`), never to third-party code, and pin the compiler version in CI: a new GCC adds warnings and would break the build overnight. A good pipeline builds with GCC and Clang, runs tests in Debug with **ASan + UBSan**, runs a **TSan** job for threaded code, and runs clang-tidy on changed files.

            ### Fuzzing
            ```cpp
            extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size) {
                parse_ticket(std::string_view(reinterpret_cast<const char*>(data), size));
                return 0;
            }
            ```
            Build with `clang++ -g -O1 -fsanitize=fuzzer,address fuzz_ticket.cpp ticket.cpp` (GCC has no libFuzzer) and run `./a.out corpus/`. libFuzzer mutates inputs, watches which code paths they reach, and keeps the interesting ones; ASan turns silent memory errors into crashes. Every crash it finds becomes a saved input file: add it as a regression test. Google's OSS-Fuzz runs this continuously for open-source projects. Parsers, decoders and anything reading untrusted bytes deserve a fuzzer.

            Use it when: always for tests and warnings; fuzzing for any code that parses input from outside.
        """),
        interview=[
            card("What's the difference between `EXPECT_EQ` and `ASSERT_EQ` in GoogleTest?",
                 "`EXPECT_EQ` records a failure and lets the test continue, so you see every broken check. `ASSERT_EQ` records it and returns from the current function at once; use it when the rest would crash, like dereferencing a pointer you just checked.",
                 twists=["Why does `ASSERT_EQ` inside `int helper()` fail to compile?",
                         "A test has five `EXPECT_EQ`s and the first fails. How many failures can the report show?"], trap=True),
            card("How do you unit-test code that calls a payment API or reads the clock?",
                 "Put the dependency behind a seam: a small virtual interface or a template parameter, passed in (dependency injection). In tests pass a fake or a gMock mock that returns fixed answers and checks the calls.",
                 twists=["The class does `auto now = std::chrono::system_clock::now();` inside a method. What would you change so a test can control time?",
                         "When is a mock worse than a fake?"]),
            card("What does a test fixture give you, and in what order do its parts run?",
                 "Shared setup for a group of tests, but a fresh object per test: constructor, `SetUp`, test body, `TearDown`, destructor. Tests stay independent because none sees another's state.",
                 twists=["Two tests pass alone but one fails when run after the other. What's the likely cause and which GoogleTest flag exposes it?"]),
            card("What do clang-tidy and cppcheck catch that the compiler doesn't?",
                 "Patterns that are legal but wrong or slow: use after `std::move`, needless copies, missing `override`, suspicious integer conversions, leaks and null dereferences on some paths. clang-tidy also auto-fixes modernisation (`nullptr`, `override`, range-for).",
                 twists=["clang-tidy reports nothing on a file with obvious issues. What setup step is probably missing?"]),
            card("What is fuzzing and when is it worth it?",
                 "Automatically generating huge numbers of inputs, guided by code coverage, to find crashes and sanitizer errors. libFuzzer calls `LLVMFuzzerTestOneInput` with each input. It pays off for parsers, decoders, protocol handlers and anything reading untrusted data.",
                 twists=["Why build the fuzz target with AddressSanitizer too?",
                         "The fuzzer found a crash. What do you do with the input file after fixing the bug?"]),
            card("Should CI use `-Werror`?",
                 "Yes for your own code, so warnings never accumulate, but scope it per target and pin the compiler version. Never apply it to third-party code, and plan compiler upgrades as their own change.",
                 twists=["After a GCC upgrade every PR fails on a new warning in vendored code. What was set up wrong?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                int failures = 0;
                #define EXPECT_EQ(a, b) if ((a) != (b)) { ++failures; std::cout << "expect failed\\n"; }
                #define ASSERT_EQ(a, b) if ((a) != (b)) { ++failures; std::cout << "assert failed\\n"; return; }
                void test_fare() {
                    EXPECT_EQ(2 + 2, 5);
                    ASSERT_EQ(1, 2);
                    EXPECT_EQ(3, 4);
                }
                int main() {
                    test_fare();
                    std::cout << failures << "\\n";
                }
                """, ["expect failed\nassert failed\n2", "expect failed\nassert failed\nexpect failed\n3", "expect failed\n1", "assert failed\n1"], 0,
                    "These toy macros behave like GoogleTest's: an EXPECT failure is recorded and the test carries on; an ASSERT failure records and returns, so the third check never runs.",
                    prompt="These toy macros mimic GoogleTest. What does it print?"),
            predict("""
                #include <iostream>
                #include <vector>
                struct CartTest {
                    std::vector<int> cart;
                    CartTest() { std::cout << "C "; }
                    void SetUp() { cart.push_back(100); std::cout << "S "; }
                    void TearDown() { std::cout << "T "; }
                    ~CartTest() { std::cout << "D "; }
                };
                template <class Body> void run(Body body) {
                    CartTest t;
                    t.SetUp();
                    body(t);
                    t.TearDown();
                }
                int main() {
                    run([](CartTest& t) { t.cart.push_back(50); std::cout << t.cart.size() << " "; });
                    run([](CartTest& t) { std::cout << t.cart.size() << " "; });
                    std::cout << "\\n";
                }
                """, ["C S 2 T D C S 1 T D", "C S 2 T D C S 3 T D", "C S 2 S 3 T D", "S C 2 D T S C 1 D T"], 0,
                    "Like GoogleTest's TEST_F, each test gets a brand-new fixture: constructor, SetUp, body, TearDown, destructor. The second test sees size 1, not the first test's item."),
            predict("""
                #include <iostream>
                int to_rupees(int paise) { return (paise + 50) / 100; }
                struct Case { int paise, want; };
                int main() {
                    Case cases[] = {{149, 1}, {150, 2}, {-150, -2}};
                    for (auto [paise, want] : cases)
                        std::cout << (to_rupees(paise) == want ? "ok " : "FAIL ");
                    std::cout << "\\n";
                }
                """, ["ok ok FAIL", "ok ok ok", "ok FAIL FAIL", "FAIL ok ok"], 0,
                    "A table-driven (parameterised) test: -150 + 50 = -100, and -100 / 100 is -1, not -2. Integer division truncates toward zero, so 'add half then divide' fails for negatives. Edge cases belong in the table."),
            predict("""
                #include <iostream>
                #include <string>
                struct Gateway {
                    virtual ~Gateway() = default;
                    virtual bool charge(const std::string& user, int paise) = 0;
                };
                struct MockGateway : Gateway {
                    int calls = 0;
                    std::string last;
                    bool charge(const std::string& user, int paise) override {
                        ++calls;
                        last = user + ":" + std::to_string(paise);
                        return paise <= 50000;
                    }
                };
                bool checkout(Gateway& g, const std::string& user, int paise) {
                    if (paise <= 0) return false;
                    return g.charge(user, paise);
                }
                int main() {
                    MockGateway m;
                    std::cout << checkout(m, "asha", 0) << checkout(m, "asha", 120000)
                              << checkout(m, "ravi", 4999) << " " << m.calls << " " << m.last << "\\n";
                }
                """, ["001 2 ravi:4999", "001 3 ravi:4999", "011 2 ravi:4999", "001 2 asha:120000"], 0,
                    "The zero-amount checkout returns before calling the gateway, so only two charges are recorded. Since C++17 the operands of a `<<` chain are evaluated left to right, so `m.calls` is read after all three checkouts."),
            predict("""
                #include <iostream>
                #include <string>
                int digits(int n) {
                    int count = 0;
                    while (n > 0) { n /= 10; ++count; }
                    return count;
                }
                int main() {
                    for (int i = 0; i <= 1000; ++i) {
                        if (digits(i) != (int)std::to_string(i).size()) {
                            std::cout << "first failure: " << i << "\\n";
                            return 0;
                        }
                    }
                    std::cout << "all pass\\n";
                }
                """, ["first failure: 0", "all pass", "first failure: 10", "first failure: 1000"], 0,
                    "Checking a property against a trusted reference over many inputs is the idea behind fuzzing and property tests. `digits(0)` returns 0, but \"0\" has one digit. Hand-written tests often start at 1 and miss it."),
            concept("Which statement about GoogleTest fixtures is true?",
                    ["Each TEST_F gets a newly constructed fixture object", "All TEST_Fs in a suite share one fixture object",
                     "SetUp runs once per test suite, before the first test", "TearDown runs only if the test passed"], 0,
                    "A fresh fixture per test keeps tests independent. Once-per-suite setup exists separately as the static `SetUpTestSuite`."),
            review("An AI wrote these tests. They pass with `ctest` but fail randomly with `--gtest_shuffle`. Why?", """
                static Cart g_cart;

                TEST(Cart, AddItem) {
                    g_cart.add("atta", 1);
                    EXPECT_EQ(g_cart.count(), 1);
                }
                TEST(Cart, StartsEmpty) {
                    EXPECT_EQ(g_cart.count(), 0);
                }
                """, ["Line 1: tests share a global cart, so results depend on the order they run in",
                      "Line 4: add() must be called inside SetUp()", "Line 9: EXPECT_EQ can't compare counts",
                      "Nothing is wrong"], 0,
                   "StartsEmpty passes only if it runs before AddItem. Give each test its own state: a local `Cart` or a TEST_F fixture."),
            review("An AI wrote this check for a GST calculation. What's the problem?", """
                TEST(Gst, EighteenPercent) {
                    double tax = gst(0.1 + 0.2, 0.18);
                    EXPECT_EQ(tax, 0.054);
                }
                """, ["Line 3: comparing doubles exactly; use EXPECT_NEAR or EXPECT_DOUBLE_EQ",
                      "Line 2: gst() can't take a double", "Line 3: EXPECT_EQ arguments are in the wrong order",
                      "Nothing is wrong"], 0,
                   "0.1 + 0.2 isn't exactly 0.3 in binary floating point, so exact equality is fragile. `EXPECT_DOUBLE_EQ` allows 4 ULPs; `EXPECT_NEAR(tax, 0.054, 1e-9)` states the tolerance. For money, integer paise avoid the issue."),
            scenario("You want a unit test for `OrderService::place()`, which creates its own `HttpClient` inside the method and calls a real payment server. What's the right first change?",
                     ["Pass the client in through an interface (or template parameter) so a test can supply a fake",
                      "Point the test at the production payment server", "Make HttpClient a global variable",
                      "Skip testing OrderService; test only HttpClient"], 0,
                     "A dependency created inside a method can't be replaced. Injecting it creates the seam that a fake or gMock mock plugs into."),
            scenario("After CI upgraded from GCC 13 to GCC 14, every build fails on a new warning in a vendored JSON library. What should have been set up differently?",
                     ["-Werror only on your own targets, with the compiler version pinned and upgraded deliberately",
                      "Turn off all warnings", "Never upgrade compilers", "Use -w on your own code instead"], 0,
                     "Warnings-as-errors is for code you own. Third-party code should build with its own flags (or as a system include), and compiler upgrades should be their own reviewed change."),
            fill("Fill in the GoogleTest macro for a test that uses the `CartTest` fixture class.", """
                ____(CartTest, RemovingLastItemEmptiesCart) {
                    cart.remove("rice");
                    EXPECT_TRUE(cart.empty());
                }
                """, ["TEST_F", "TEST", "TEST_P", "TEST_CASE"], 0,
                 "`TEST_F` uses a fixture class and gives the body access to its members. `TEST` has no fixture, `TEST_P` needs a parameterised fixture, and `TEST_CASE` is Catch2."),
            order("A bug report says senior-citizen fares are wrong. Put the test-driven fix in order.", [
                "Write a unit test that reproduces the wrong fare",
                "Run it and watch it fail",
                "Fix the fare calculation",
                "Run the test and watch it pass",
                "Run the whole suite with sanitizers in CI before merging",
            ], "A failing test first proves you've reproduced the bug; seeing it pass proves the fix; the full suite proves nothing else broke. The test stays as a regression guard."),
        ],
        hook=hook(
            "Tests are a cricket net session: a bowling machine (the fixture) is reset for every batter, a fake bowler throws exactly the deliveries you choose (the mock), and the fuzzer is a bowler who never gets tired and tries every weird ball.",
            "Fresh state per test, fake the boundaries, fuzz what reads outside input.",
        ),
    ),
    topic(
        "cpp-tool-guidelines", "Core Guidelines and code review in C++", "interview", 3, 5, 30,
        covers=[
            "the C++ Core Guidelines in a page: RAII, no naked new/delete, raw pointers don't own, rule of zero/five, initialise everything, const by default",
            "a review checklist: ownership, lifetimes, const, errors (plus integer types and threads)",
            "reviewing AI-written C++ for memory bugs: dangling views, iterator invalidation, missing virtual destructors, escaping references",
            "modernising old C++ safely: tests first, one kind of change per commit, clang-tidy modernize-* fixes",
            "naming and style conventions: pick one style, enforce it with clang-format, reserved identifiers",
            "static analysis in CI: clang-tidy config, sanitizers, checking only changed code on legacy projects",
        ],
        brief=md("""
            - The **C++ Core Guidelines** (Stroustrup and Sutter) are the community's rulebook. The heart: **RAII** for every resource, no naked `new`/`delete`, a raw `T*` never owns, rule of zero (or all five), initialise every variable, `const` by default.
            - Review in this order: **ownership** (who frees it?), **lifetimes** (can a reference, view or iterator outlive its object?), **const**, **errors** (thrown, returned, or silently ignored?).
            - AI-written C++ compiles and looks clean but often returns a `string_view` to a temporary, `push_back`s while iterating, or forgets a virtual destructor.
            - Modernise with tests first, one kind of change per commit, using clang-tidy's `modernize-*` auto-fixes.
            - Pick one naming style and let **clang-format** enforce layout; never start names with `_` + capital or contain `__`.
            - **Trap:** code that "works in testing" can still be UB; a dangling reference often reads correct values until memory is reused.
        """),
        deep=md("""
            ### The Core Guidelines in a page
            The guidelines (isocpp.github.io/CppCoreGuidelines) have hundreds of rules grouped by letter: P philosophy, I interfaces, F functions, C classes, R resources, ES expressions, CP concurrency, E errors, SF source files, NL naming. The ones that prevent most real bugs:

            | rule | in plain words |
            |---|---|
            | R.1 | manage resources with RAII handles |
            | R.11 | don't call `new` / `delete` yourself; use `make_unique`, containers |
            | R.3, I.11 | a raw `T*` or `T&` never owns and never transfers ownership |
            | R.20, R.21 | `unique_ptr` for ownership; `shared_ptr` only when ownership is really shared |
            | F.16 | pass cheap types by value, others by `const&` |
            | F.20 | return values instead of output parameters |
            | C.20, C.21 | rule of zero; if you define one of copy/move/destructor, handle all five |
            | C.35 | a base class destructor is public + virtual, or protected + non-virtual |
            | ES.20 | always initialise an object |
            | Con.1 | make objects immutable (`const`) by default |
            | CP.20 | lock with RAII (`std::scoped_lock`), never bare `lock()`/`unlock()` |

            Ownership in signatures then reads like documentation:
            ```cpp
            void print(const Ticket& t);              // borrows, can't change
            void reprice(Ticket& t);                  // borrows, may change
            void archive(std::unique_ptr<Ticket> t);  // takes ownership (R.32)
            Ticket* find(int pnr);                    // may be null, never owns
            ```

            ### A review checklist
            1. **Ownership**: every `new` has an owner; prefer values, containers and `unique_ptr`. Who frees this on every path, including exceptions?
            2. **Lifetimes**: can a reference, pointer, `string_view`, `span`, iterator or lambda capture outlive what it points to? Watch for returning views of locals, capturing `[&]` in a callback or thread that runs later, and iterators kept across `push_back`/`erase`.
            3. **const**: parameters, member functions and locals `const` unless they must change. Missing `const` hides intent and blocks use with const objects.
            4. **Errors**: is failure thrown, returned (`std::expected`, error code) or ignored? Mark must-check results `[[nodiscard]]`. Destructors and move operations should be `noexcept`.
            5. **Types and arithmetic**: signed/unsigned mixing, `size_t` counting down past zero, `int` overflow on large sums (use `long long` or `int64_t` for paise totals), narrowing.
            6. **Threads**: shared data protected by one mutex or made atomic; no data races.

            ### Reviewing AI-written C++
            Assistants write fluent C++ that compiles; the bugs are in lifetimes. The usual suspects:
            ```cpp
            std::string_view label(int id) {
                return "order-" + std::to_string(id);   // view of a temporary: dangles at once
            }
            for (auto& item : cart) if (item.free_gift) cart.push_back(gift);  // may reallocate: UB
            std::thread([&] { send(receipt); }).detach();   // receipt may be gone when it runs
            ```
            Also: missing virtual destructors on polymorphic bases, `std::move` on a `const` object (silently copies), `map[key]` used to *look up* (it inserts), and unchecked `.front()` on an empty container. Ask for, or write, a test that runs the code under ASan and UBSan; it catches most of these in seconds. Treat AI output like a confident junior's PR: read every line that touches memory.

            ### Modernising old C++ safely
            Legacy code (C++98 billing systems are everywhere) works, so the goal is to change form without changing behaviour:
            1. Add **characterisation tests** that pin today's outputs, even odd ones.
            2. Turn on warnings and run clang-tidy's `modernize-*` checks: `use-nullptr`, `use-override`, `loop-convert`, `make-unique`, `use-using`, `use-auto`. Many fix themselves with `-fix`.
            3. One kind of change per commit (all `NULL` → `nullptr`, then all `typedef` → `using`), so reviews are easy and bisecting works.
            4. Replace owning raw pointers with `unique_ptr`, C arrays with `std::array`/`std::vector`/`std::span`, macros with `constexpr`, C casts with named casts.
            5. Build and test with sanitizers after each step. Watch for ABI changes if the code is a shared library others link against.

            ### Naming and style
            There is no single official style; consistency inside a codebase matters more than which one. Common choices: the Core Guidelines and standard library use `snake_case`; Google style uses `CamelCase` types, `snake_case` variables, `kConstant` and trailing `_` for members. Layout (indentation, braces, line length) should never be argued in review: commit a `.clang-format` file and run clang-format on save or in CI. Identifiers that start with `_` and a capital letter, or contain `__` anywhere, are reserved for the implementation.

            ### Static analysis in CI
            Commit a `.clang-tidy` file listing checks (`bugprone-*`, `cppcoreguidelines-*`, `performance-*`, `modernize-*`, minus noisy ones) and `WarningsAsErrors` for the ones you trust. On a big legacy codebase thousands of findings would block everyone, so check only changed lines (`clang-tidy-diff.py`) and ratchet: new code must be clean. Add sanitizer test jobs, and commercial tools (Coverity, PVS-Studio, CodeQL) or MSVC's Core Guidelines checker where available.

            Use it when: reviewing any C++ PR, yours, a colleague's or an AI's.
        """),
        interview=[
            card("What do you look for first when reviewing a C++ pull request?",
                 "Ownership and lifetimes: who owns each resource and frees it on every path, and whether any reference, pointer, view, iterator or captured variable can outlive its object. Then const-correctness, error handling, integer types and thread safety. Style is for clang-format.",
                 twists=["The PR's tests all pass. Name a memory bug that can still be hiding.",
                         "Which sanitizers would you ask the author to run, and what does each find?"]),
            card("What does 'a raw pointer never owns' mean in modern C++?",
                 "A `T*` only observes; ownership is shown by `unique_ptr`, `shared_ptr`, containers or values. So no function deletes a pointer it was handed, and nobody has to guess who frees it (Core Guidelines R.3, I.11).",
                 twists=["A legacy API returns `Order*` that the caller must delete. How do you wrap it at the boundary?",
                         "Is `void archive(std::unique_ptr<Ticket> t)` taking ownership or borrowing? How can you tell from the signature?"]),
            card("An AI assistant wrote a function returning `std::string_view`. What do you check?",
                 "What the view points into. If it's a local string or a temporary (like the result of `+` or `std::to_string`), it dangles the moment the function returns. Return `std::string`, or a view only into data that outlives the caller.",
                 twists=["The code 'works' in every test. Why isn't that proof it's correct?"], trap=True),
            card("How would you modernise a 15-year-old C++ module without breaking it?",
                 "Pin behaviour with characterisation tests, enable warnings and clang-tidy's modernize-* checks, apply one kind of change per commit (often automatically), run tests and sanitizers after each, and watch for ABI changes in shared libraries.",
                 twists=["Why not convert every raw pointer to `shared_ptr` in one big PR?"]),
            card("When must a base class destructor be virtual?",
                 "When objects are deleted through a base-class pointer. Otherwise only the base destructor runs, which is undefined behaviour and leaks the derived part. If deletion through the base must never happen, make the destructor protected and non-virtual (Core Guidelines C.35).",
                 twists=["`std::unique_ptr<Base> p = std::make_unique<Derived>();` and Base has no virtual destructor. What happens when p goes out of scope?"]),
            card("Your team inherits a codebase where clang-tidy reports 6,000 warnings. How do you introduce it into CI?",
                 "Commit a `.clang-tidy` with a focused set of checks, run it only on changed lines so new code must be clean, and fix old findings gradually, starting with bug-finding checks. Failing every build on day one just gets the tool turned off.",
                 twists=["Which check families would you enable first, and why?"]),
        ],
        checks=[
            predict("""
                #include <iostream>
                struct Wallet {
                    int bal = 100;
                    int& balance() { std::cout << "mut "; return bal; }
                    int balance() const { std::cout << "const "; return bal; }
                };
                int main() {
                    Wallet w;
                    const Wallet& view = w;
                    w.balance();
                    view.balance();
                    std::cout << "\\n";
                }
                """, ["mut const", "mut mut", "const const", "Error: CompileError"], 0,
                    "Overloading on `const` picks the const version for a const object or reference. Code that reviews well gives read-only access through `const` members, so const objects can still be used."),
            predict("""
                #include <iostream>
                int main() {
                    int seats{3.7};
                    std::cout << seats << "\\n";
                }
                """, ["Error: CompileError", "3", "4", "3.7"], 0,
                    "Brace initialisation forbids narrowing, and narrowing a constant double to int is an error in GCC (ES.23 prefers `{}` partly for this). With `int seats = 3.7;` it would quietly become 3."),
            predict("""
                std::vector<int> v{1, 2, 3};
                for (std::size_t i = 0, n = v.size(); i < n; ++i)
                    v.push_back(v[i] * 10);
                for (int x : v) std::cout << x << ' ';
                std::cout << '\\n';
                """, ["1 2 3 10 20 30", "1 2 3 10 20 30 100 200 300", "10 20 30", "1 2 3"], 0,
                    "Indexing re-reads `v[i]` after each push_back, so reallocation is harmless, and the size is captured once in `n`. The same loop written with a range-for or held iterators would be undefined behaviour."),
            predict("""
                std::map<std::string, int> stock{{"rice", 5}};
                if (stock["dal"] == 0) std::cout << "out ";
                std::cout << stock.size() << "\\n";
                """, ["out 2", "out 1", "2", "Error: std::out_of_range"], 0,
                    "`operator[]` inserts a value-initialised entry when the key is missing, so a lookup grows the map. Use `find`, `contains` (C++20) or `at` for read-only lookups; `[]` doesn't even compile on a const map."),
            predict("""
                #include <iostream>
                #include <memory>
                struct Ticket {
                    int pnr;
                    explicit Ticket(int p) : pnr(p) {}
                    ~Ticket() { std::cout << "free " << pnr << "\\n"; }
                };
                void archive(std::unique_ptr<Ticket> t) { std::cout << "archive " << t->pnr << "\\n"; }
                int main() {
                    auto a = std::make_unique<Ticket>(101);
                    auto b = std::make_unique<Ticket>(202);
                    archive(std::move(a));
                    std::cout << (a ? "a owns" : "a empty") << "\\n";
                    std::cout << "end\\n";
                }
                """, ["archive 101\nfree 101\na empty\nend\nfree 202", "archive 101\na empty\nend\nfree 202\nfree 101",
                      "archive 101\nfree 101\na owns\nend\nfree 202", "archive 101\nfree 101\na empty\nend"], 0,
                    "Taking `unique_ptr` by value means the function takes ownership (R.32): ticket 101 is freed when `archive` returns, and `a` is left empty. `b` is freed at the end of main. No `delete` anywhere."),
            review("An AI wrote this helper for an order screen. What's wrong?", """
                #include <string>
                #include <string_view>
                std::string_view order_label(int id) {
                    return "order-" + std::to_string(id);
                }
                """, ["Line 4: returns a view into a temporary string that is destroyed immediately",
                      "Line 4: string literals can't be added to std::string", "Line 3: string_view can't be a return type",
                      "Nothing is wrong"], 0,
                   "The `std::string` built on line 4 dies at the end of the return statement, so the caller gets a dangling view. Return `std::string`. Some compilers warn about this, but don't count on a warning."),
            review("An AI wrote this plugin system. What's the most serious problem?", """
                struct Plugin {
                    virtual void run() = 0;
                };
                struct UpiPlugin : Plugin {
                    std::vector<std::string> log;
                    void run() override { log.push_back("paid"); }
                };
                void use() {
                    Plugin* p = new UpiPlugin;
                    p->run();
                    delete p;
                }
                """, ["Line 1: Plugin has no virtual destructor, so `delete p` is undefined behaviour",
                      "Line 6: override must be written before the return type", "Line 10: can't call a pure virtual function",
                      "Nothing is wrong"], 0,
                   "Deleting a derived object through a base pointer without a virtual destructor is UB; in practice `log` would never be destroyed and leaks. Add `virtual ~Plugin() = default;` (C.35), and replace `new`/`delete` with `std::unique_ptr<Plugin>` (R.11)."),
            review("An AI wrote this to add a free gift to a cart. What's wrong?", """
                void add_gifts(std::vector<Item>& cart, const Item& gift) {
                    for (auto& item : cart) {
                        if (item.price_paise > 99900)
                            cart.push_back(gift);
                    }
                }
                """, ["Line 4: push_back can reallocate and invalidate the range-for's iterators",
                      "Line 2: auto& can't bind to vector elements", "Line 3: comparing paise needs a double",
                      "Nothing is wrong"], 0,
                   "When `push_back` grows the vector, the loop's hidden iterators point into freed memory: undefined behaviour. Count first, or collect gifts in a separate vector and append after the loop."),
            scenario("You're asked to replace raw owning pointers in a 15-year-old railway reservation module that has no tests. What do you do first?",
                     ["Write characterisation tests that pin the module's current outputs", "Convert every pointer to shared_ptr in one PR",
                      "Rewrite the module from scratch in modern C++", "Run clang-format on it"], 0,
                     "Without tests you can't tell whether a refactor changed behaviour. Pin today's behaviour first, then change one kind of thing per commit."),
            concept("Which name is reserved for the compiler and standard library, so your own code must not declare it?",
                    ["_TotalPaise", "total_paise_", "kTotalPaise", "TotalPaise"], 0,
                    "Identifiers that begin with an underscore followed by a capital letter, or that contain a double underscore anywhere, are reserved everywhere. A trailing underscore (Google's member style) and a `k` prefix are fine."),
            fill("Fill in the blank so the program owns the int without any `new` or `delete` and prints 42.", """
                #include <iostream>
                #include <memory>
                int main() {
                    auto p = ____<int>(42);
                    std::cout << *p << "\\n";
                }
                """, ["std::make_unique", "new", "std::unique_ptr", "std::malloc"], 0,
                 "`std::make_unique<int>(42)` creates the int and its owner in one step (R.11, R.20). `new<int>` and `std::malloc<int>` aren't valid syntax, and `std::unique_ptr<int>(42)` doesn't compile because 42 isn't a pointer.",
                 expect="42"),
            order("Put the steps of safely modernising a legacy module in order.", [
                "Add characterisation tests that pin current behaviour",
                "Enable warnings and clang-tidy modernize-* checks for the module",
                "Apply one kind of change (say NULL to nullptr) in its own commit",
                "Build and run the tests with ASan and UBSan",
                "Review and merge, then start the next kind of change",
            ], "Tests first, so you can tell whether anything changed; tools find the candidates; small single-purpose commits keep review and bisecting easy; sanitizers catch what tests miss."),
        ],
        hook=hook(
            "Reviewing C++ is checking a hotel's room keys: who holds each key (ownership), whether a key still opens a room after checkout (lifetimes), which rooms are view-only (const), and what happens when a guest doesn't pay (errors).",
            "Ownership, lifetimes, const, errors: in that order, every review.",
        ),
    ),
]

MEDIA = {
    "cpp-tool-cmake": [
        diagram(
            "What PUBLIC and PRIVATE pass along",
            "ledger_cli links ledger and inherits its PUBLIC include path and C++20 requirement. "
            "fmt is PRIVATE to ledger, so its headers never reach ledger_cli's include path.",
            [
                box("app", "ledger_cli", 0, 0, "executable", "name"),
                box("lib", "ledger", 2, 0, "library", "object"),
                box("fmt", "fmt::fmt", 4, 0, "imported target", "muted"),
                box("pub", "include/ + cxx_std_20", 2, 1, "PUBLIC: users get it", "accent"),
                box("priv", "fmt headers", 4, 1, "PRIVATE: stays inside", "plain"),
            ],
            [
                arrow("app", "lib", "links"), arrow("lib", "fmt", "PRIVATE"),
                arrow("lib", "pub"), arrow("pub", "app", "inherited", True), arrow("fmt", "priv"),
            ],
        ),
    ],
    "cpp-tool-debug": [
        diagram(
            "From a crash to a backtrace",
            "The core file is a snapshot of the dead process. gdb needs the exact binary that crashed and its debug "
            "symbols to turn addresses into function names and line numbers.",
            [
                box("crash", "process crashes", 0, 0, "SIGSEGV, abort", "name"),
                box("core", "core file", 1, 0, "memory snapshot", "object"),
                box("bin", "exact binary", 1, 1, "same build ID", "plain"),
                box("sym", "debug symbols", 2, 1, "-g, kept aside", "plain"),
                box("gdb", "gdb ./app core", 2, 0, "or coredumpctl gdb", "plain"),
                box("bt", "bt, frame, locals", 3, 0, "where and why", "accent"),
            ],
            [
                arrow("crash", "core", "ulimit -c"), arrow("core", "gdb"), arrow("bin", "gdb"),
                arrow("sym", "gdb"), arrow("gdb", "bt"),
            ],
        ),
    ],
    "cpp-tool-testing": [
        diagram(
            "A C++ pull request's CI pipeline",
            "Each stage catches a different class of bug. Cheap checks run first so a broken build fails in minutes.",
            [
                box("pr", "pull request", 0, 0, "new commit", "name"),
                box("build", "build GCC + Clang", 1, 0, "-Wall -Wextra -Werror", "plain"),
                box("unit", "unit tests", 2, 0, "ctest, GoogleTest", "plain"),
                box("asan", "ASan + UBSan job", 3, 0, "memory errors, UB", "object"),
                box("tsan", "TSan job", 3, 1, "data races", "object"),
                box("tidy", "clang-tidy", 2, 1, "changed files", "plain"),
                box("merge", "merge", 4, 0, "all green", "accent"),
            ],
            [
                arrow("pr", "build"), arrow("build", "unit"), arrow("unit", "asan"), arrow("unit", "tsan"),
                arrow("build", "tidy"), arrow("asan", "merge"), arrow("tsan", "merge", None, True),
                arrow("tidy", "merge", None, True),
            ],
        ),
    ],
    "cpp-tool-guidelines": [
        diagram(
            "Ownership written in the signature",
            "A reviewer can read who owns what from parameter types alone. Only the owning forms ever free the object.",
            [
                box("q", "who owns the Ticket?", 0, 2, "ask in every review", "name"),
                box("cref", "const Ticket&", 2, 0, "borrows, read-only", "plain"),
                box("ref", "Ticket&", 2, 1, "borrows, may change", "plain"),
                box("raw", "Ticket*", 2, 2, "observes, may be null", "muted"),
                box("uniq", "unique_ptr<Ticket>", 2, 3, "takes ownership", "accent"),
                box("shared", "shared_ptr<Ticket>", 2, 4, "shares ownership", "object"),
            ],
            [
                arrow("q", "cref"), arrow("q", "ref", "borrow"), arrow("q", "raw"),
                arrow("q", "uniq", "own"), arrow("q", "shared"),
            ],
        ),
    ],
}
