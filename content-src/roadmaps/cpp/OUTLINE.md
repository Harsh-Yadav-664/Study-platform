# C++ roadmap outline

From the first program to what startups, FAANG and quant/HFT firms ask. Topic ids start with `cpp-`.
Format (parsed by `content-src/roadmaps/outline.py`): `## <stage file> · <title>`, a `Goal:` line,
then `### <topic id> · <title> · <tier>` and the covers as `-` bullets. Tiers: core, interview, mastery.
Targets C++20, with C++23 marked where it matters. Snippets are compiled with g++ -std=c++20 -O2.

## s00_start · Getting started with C++
Goal: Write, compile and run a real C++ program, and know what the compiler and linker do.

### cpp-start-why · What C++ is and where it is used · core
- a compiled, statically typed language with zero-cost abstractions
- where it runs: games, browsers, databases, trading systems, embedded, ML runtimes
- C++ vs C vs Java vs Python: control, speed, safety trade-offs
- the standards: C++98, 11, 14, 17, 20, 23, 26 and why "modern C++" means 11+
- undefined behaviour exists: the compiler trusts you
- what interviews test: memory, objects, STL, performance

### cpp-start-toolchain · From source file to running program · core
- preprocessor, compiler, assembler, linker: the four steps
- translation units, header files and #include
- object files and linking; "undefined reference" vs compile errors
- g++/clang++ command lines: -std=c++20, -O2, -Wall -Wextra, -g
- warnings are bugs waiting: treat them seriously
- compiler explorer to see generated code

### cpp-start-first-program · Your first program: main, output and input · core
- int main() and its return value
- std::cout, std::cin, std::endl vs "\n"
- namespaces and std::; why `using namespace std;` is avoided in headers
- reading numbers and lines (std::getline), the leftover newline trap
- formatting output: std::setw, std::setprecision, C++20 std::format
- fast IO for big inputs: ios::sync_with_stdio(false), cin.tie(nullptr)

### cpp-start-types-intro · Variables and the built-in types · core
- int, long long, double, char, bool and their usual sizes
- signed vs unsigned and the mixed-comparison trap
- initialisation forms: =, (), {} and narrowing checks with braces
- auto and when it helps
- integer overflow: undefined for signed, wraps for unsigned
- integer division and the cast to double

## s01_basics · Language basics
Goal: Use operators, control flow, functions and the standard string and vector confidently.

### cpp-basics-operators · Operators, precedence and conversions · core
- arithmetic, comparison, logical, bitwise operators
- precedence traps: `a & b == c`, `x << 1 + 1`
- implicit conversions and integral promotion
- static_cast and the four named casts overview
- ++i vs i++
- short-circuit evaluation and order of evaluation (unsequenced modifications)

### cpp-basics-control · Control flow · core
- if / else, switch with fall-through and [[fallthrough]]
- for, while, do-while, range-based for
- break, continue, and goto (why not)
- if with initialiser (C++17) and switch with initialiser
- loops over containers by reference vs by value
- infinite loops and off-by-one errors

### cpp-basics-functions · Functions, overloading and default arguments · core
- declaration vs definition, forward declarations
- pass by value, by reference, by const reference
- return by value and copy elision
- overloading rules and ambiguity
- default arguments and where they live
- inline functions and the ODR at a glance
- recursion and stack depth

### cpp-basics-strings · std::string and std::string_view · core
- std::string operations: size, substr, find, append, compare
- strings are mutable and own their characters
- C strings, null terminators and why std::string is safer
- std::string_view: a non-owning view, and the dangling-view trap
- char arithmetic, isdigit/tolower and signed char pitfalls
- string streams for parsing

### cpp-basics-vector · std::vector and arrays · core
- std::vector basics: push_back, size, indexing, at()
- C arrays vs std::array vs std::vector
- 2D vectors and initialising them
- size_t loops and the `i < v.size() - 1` underflow trap
- reserve vs resize
- passing vectors to functions without copying

### cpp-basics-scope · Scope, lifetime and storage duration · core
- block scope, namespace scope, shadowing
- automatic, static, thread-local and dynamic storage
- static local variables and their one-time initialisation
- global variables and why to avoid them
- header guards and #pragma once
- namespaces, anonymous namespaces and internal linkage

### cpp-basics-enums · enum, enum class and constants · core
- unscoped enums leak names and convert to int
- enum class: scoped and strongly typed
- choosing the underlying type
- converting enums to strings
- constexpr constants vs #define
- flags with enums and bit operations

### cpp-basics-numbers · Integers, floating point and numeric limits · interview
- fixed-width types: int32_t, int64_t, uint8_t
- std::numeric_limits and overflow checks
- floating point: precision, NaN, comparing with tolerance
- long double, __int128 in contests
- integer division and modulo with negatives
- <cmath> functions and their traps (pow on integers)

### cpp-basics-bits · Bit manipulation and <bit> · interview
- AND, OR, XOR, shifts and their undefined cases
- set, clear, toggle and test a bit
- popcount, countl_zero, bit_width (C++20)
- powers of two tricks
- std::bitset
- signed shift pitfalls

### cpp-basics-files · File and stream I/O · core
- ifstream, ofstream, fstream
- reading a file line by line
- checking stream state: good, fail, eof
- binary I/O
- redirecting input in contests (freopen)
- RAII closes files for you

## s02_memory · Memory, pointers and references
Goal: Know exactly where objects live, how pointers and references work, and how memory bugs happen.

### cpp-mem-stack-heap · Stack, heap and object lifetime · core
- stack frames and automatic objects
- the heap (free store), new and delete
- lifetime ends at scope exit; destructors run in reverse order
- dangling pointers and references to dead locals
- memory layout of a process: text, data, bss, heap, stack
- stack overflow from deep recursion or big arrays

### cpp-mem-pointers · Pointers and pointer arithmetic · core
- address-of and dereference
- nullptr vs NULL vs 0
- pointer arithmetic on arrays and one-past-the-end
- pointers to pointers, pointers to const vs const pointers
- void* and why it loses type information
- function pointers

### cpp-mem-references · References vs pointers · core
- a reference is an alias that must be bound once
- references cannot be null or reseated
- const references extend temporary lifetime
- returning references to locals: the classic bug
- when to use a pointer vs a reference in an API
- references to arrays and decay

### cpp-mem-dynamic · new, delete and memory bugs · interview
- new/delete vs new[]/delete[] mismatch
- memory leaks, double free, use-after-free
- placement new
- out-of-memory: std::bad_alloc and nothrow new
- tools: AddressSanitizer and Valgrind
- why modern code rarely writes delete

### cpp-mem-arrays-decay · Arrays, decay and C-style strings · interview
- array-to-pointer decay when passed to functions
- sizeof on arrays vs pointers
- buffer overflows and why strcpy is dangerous
- multidimensional arrays in memory (row-major)
- std::array and std::span as safer options
- string literals are const char arrays

### cpp-mem-const · const correctness · interview
- const variables, const pointers, pointers to const
- const member functions and the this pointer
- mutable members
- constexpr vs const
- const_cast and when it is undefined behaviour
- why const correctness matters in APIs and interviews

### cpp-mem-casts · The four casts and type punning · interview
- static_cast for safe conversions
- dynamic_cast for checked downcasts
- const_cast only to drop const added on top
- reinterpret_cast and why it is dangerous
- C-style casts try all of them
- std::bit_cast (C++20) for type punning

## s03_classes · Classes and resource management
Goal: Write classes that manage resources correctly using RAII and the rule of zero/three/five.

### cpp-class-basics · Classes, structs and access control · core
- class vs struct: only default access differs
- members, methods, public/private/protected
- the this pointer
- static members and static methods
- friend functions and classes
- in-class member initialisers

### cpp-class-ctors · Constructors and initialisation · core
- default, parameterised and delegating constructors
- member initialiser lists and their order (declaration order!)
- explicit constructors and implicit conversions
- default member initialisers vs constructor init
- aggregate and designated initialisation (C++20)
- = default and = delete

### cpp-class-raii · RAII: resources tied to lifetimes · core
- acquire in the constructor, release in the destructor
- files, locks, sockets, memory as resources
- exception safety comes free with RAII
- std::lock_guard and std::unique_ptr as RAII examples
- scope guards
- why RAII beats try/finally

### cpp-class-rule-of-five · Copy, move and the rule of zero/three/five · interview
- the special member functions and when the compiler generates them
- copy constructor and copy assignment, deep vs shallow copy
- the rule of three, the rule of five, the rule of zero
- copy-and-swap idiom
- self-assignment safety
- deleting copy to make a type move-only

### cpp-class-operators · Operator overloading · interview
- member vs free operator functions
- arithmetic, comparison and stream operators
- the spaceship operator <=> and defaulted comparisons (C++20)
- operator[] const and non-const overloads
- conversion operators and explicit
- what not to overload (&&, ||, comma)

### cpp-class-destructors · Destructors and object lifetime in depth · interview
- order of construction and destruction (members, bases)
- virtual destructors for polymorphic bases
- destructors should not throw
- temporaries and their lifetime
- object lifetime in containers (reallocation moves/copies)
- static and global object destruction order

### cpp-class-value-types · Designing value types · interview
- regular types: copyable, comparable, default-constructible
- invariants and private data
- equality and hashing a class (std::hash specialisation)
- immutable types
- strong types instead of raw ints
- passing and returning value types cheaply

### cpp-class-unions-bitfields · Nested classes, unions and bit-fields · mastery
- nested and local classes
- unions and the active member rule
- std::variant as the safe union
- bit-fields and their layout limits
- anonymous unions in structs
- when low-level layouts matter (protocols, hardware)

## s04_modern · Modern C++ essentials
Goal: Use move semantics, smart pointers, lambdas and C++17/20 vocabulary types the way modern code does.

### cpp-mod-move · Move semantics and rvalue references · interview
- lvalues, rvalues, xvalues in plain words
- rvalue references T&&
- std::move is only a cast
- move constructor and move assignment, noexcept moves
- moved-from state: valid but unspecified
- why vector reallocation needs noexcept move

### cpp-mod-forwarding · Perfect forwarding and universal references · mastery
- forwarding references vs rvalue references
- reference collapsing rules
- std::forward
- emplace_back and perfect forwarding
- forwarding pitfalls: braced init, overloaded functions
- auto&& in range loops

### cpp-mod-smart-pointers · Smart pointers: unique_ptr, shared_ptr, weak_ptr · core
- unique_ptr: single owner, move-only, zero overhead
- make_unique and make_shared
- shared_ptr reference counting and its control block
- weak_ptr to break cycles
- custom deleters
- when raw pointers are still fine (non-owning)
- thread safety of the reference count

### cpp-mod-lambdas · Lambdas and std::function · core
- lambda syntax and captures by value/reference
- capture this and the dangling capture trap
- mutable lambdas, generic lambdas (auto params)
- immediately invoked lambdas
- std::function cost vs templates
- lambdas with STL algorithms

### cpp-mod-auto · auto, decltype and type deduction · interview
- auto deduction rules and dropping references/const
- decltype and decltype(auto)
- structured bindings
- trailing return types
- CTAD (class template argument deduction)
- when auto hides bugs

### cpp-mod-vocabulary · optional, variant, any, tuple · interview
- std::optional for "maybe a value"
- std::variant and std::visit as type-safe unions
- std::any and its cost
- std::pair and std::tuple, std::tie
- std::expected (C++23) for errors as values
- choosing between them

### cpp-mod-ranges · Ranges, views and std::span · mastery
- std::span as a view over contiguous memory
- ranges algorithms (std::ranges::sort)
- views: filter, transform, take and laziness
- the pipe syntax
- dangling views and borrowed ranges
- C++23 additions: zip, enumerate, to

### cpp-mod-init · Uniform initialisation and initializer_list traps · interview
- braces vs parentheses
- std::vector<int>(3, 1) vs {3, 1}
- initializer_list constructors win overload resolution
- most vexing parse
- aggregate initialisation rules
- auto x{1} deduction

### cpp-mod-utilities · chrono, random and filesystem · core
- std::chrono durations, clocks and time points
- measuring elapsed time
- <random>: engines and distributions vs rand()
- seeding with random_device and mt19937
- std::filesystem paths and directory walks
- error_code overloads

## s05_templates · Templates and generic programming
Goal: Read and write templates, constrain them with concepts, and answer template interview questions.

### cpp-tpl-basics · Function and class templates · core
- template parameters: types, values, templates
- instantiation and why templates live in headers
- template argument deduction
- explicit instantiation
- default template arguments
- compile errors in templates and how to read them

### cpp-tpl-specialisation · Specialisation and overloading of templates · interview
- full specialisation
- partial specialisation of class templates
- function template overloading vs specialisation
- tag dispatch
- std::vector<bool> as a cautionary specialisation
- when to prefer overloading

### cpp-tpl-variadic · Variadic templates and fold expressions · interview
- parameter packs and pack expansion
- recursion vs fold expressions (C++17)
- sizeof...
- perfect-forwarding packs
- writing a type-safe print
- std::make_unique and emplace as examples

### cpp-tpl-traits · Type traits and SFINAE · mastery
- std::is_integral and friends
- enable_if and SFINAE in plain words
- if constexpr as the modern replacement
- void_t detection idiom
- type transformations: remove_reference, decay
- compile-time branching

### cpp-tpl-concepts · Concepts and requires (C++20) · interview
- defining and using concepts
- requires clauses and requires expressions
- standard concepts: integral, same_as, invocable
- better error messages
- constrained auto
- concepts vs SFINAE

### cpp-tpl-constexpr · constexpr, consteval and compile-time computation · mastery
- constexpr functions and variables
- consteval and constinit
- compile-time tables
- static_assert
- what is allowed in constexpr in C++20
- trade-offs: compile time vs run time

### cpp-tpl-crtp · CRTP and static polymorphism · mastery
- the curiously recurring template pattern
- static vs dynamic polymorphism
- mixins
- deducing this (C++23) as a simpler CRTP
- uses in low-latency code
- pitfalls

## s06_stl · The STL inside out
Goal: Pick the right container, know its complexity and internals, and use algorithms instead of hand loops.

### cpp-stl-vector-internals · std::vector internals · interview
- size vs capacity, growth factor and amortised O(1) push_back
- reallocation invalidates pointers and iterators
- reserve, shrink_to_fit
- emplace_back vs push_back
- erase-remove idiom and std::erase (C++20)
- vector<bool> quirks

### cpp-stl-sequence · deque, list, forward_list, array · interview
- deque's chunked layout and its iterator rules
- list: O(1) splice, poor cache use
- forward_list for minimal overhead
- std::array fixed size on the stack
- when a vector still wins
- iterator invalidation table

### cpp-stl-associative · map, set and their red-black trees · interview
- ordered containers as balanced BSTs
- O(log n) operations, ordered iteration
- lower_bound, upper_bound, equal_range
- multimap and multiset
- custom comparators and strict weak ordering
- operator[] inserts on a miss

### cpp-stl-unordered · unordered_map and hashing · interview
- buckets, load factor, rehashing
- average O(1), worst-case O(n)
- custom hash functions and hashing pairs
- anti-hash tests in contests and splitmix64
- iteration order is unspecified
- reserve to avoid rehashes

### cpp-stl-adapters · stack, queue, priority_queue · core
- adapters over underlying containers
- priority_queue is a max-heap by default
- min-heap with greater<>
- custom comparators for structs
- heap algorithms: make_heap, push_heap
- no iteration or decrease-key

### cpp-stl-iterators · Iterators and iterator invalidation · interview
- iterator categories: input to random access, contiguous
- begin/end, rbegin/rend, cbegin
- invalidation rules per container
- inserters and stream iterators
- writing a simple custom iterator
- ranges and sentinels

### cpp-stl-algorithms · Algorithms: sort, search, transform, accumulate · core
- std::sort (introsort) and its comparator rules
- stable_sort, partial_sort, nth_element
- binary search family
- transform, accumulate, reduce
- count_if, find_if, any_of, all_of
- unique, reverse, rotate, next_permutation

### cpp-stl-strings-streams · Strings, streams and formatting in depth · interview
- small string optimisation
- stringstream parsing
- std::format and std::print (C++23)
- to_string, stoi and their exceptions
- char_traits and wide strings briefly
- performance of string concatenation

### cpp-stl-choosing · Choosing a container · core
- complexity table for every container
- vector by default, and why
- ordered vs unordered lookups
- when to use deque or list
- memory overhead per element
- C++23 flat_map and flat_set as sorted vectors

## s07_oop · Object-oriented C++
Goal: Explain inheritance, virtual dispatch and its cost, and design class hierarchies that hold up.

### cpp-oop-inheritance · Inheritance and access · core
- public, protected, private inheritance
- constructors and destructors in hierarchies
- name hiding and using-declarations
- is-a vs has-a: composition first
- final classes and methods
- protected members and encapsulation

### cpp-oop-virtual · Virtual functions and vtables · interview
- dynamic dispatch through vptr and vtable
- override and final
- pure virtual functions and abstract classes
- calling virtual functions in constructors
- cost of virtual calls and devirtualisation
- virtual destructor rule

### cpp-oop-slicing · Object slicing, upcasting and downcasting · interview
- slicing when copying derived into base
- dynamic_cast and RTTI
- static_cast downcasts and their danger
- typeid
- polymorphic containers with pointers
- covariant return types

### cpp-oop-multiple · Multiple and virtual inheritance · mastery
- diamond problem
- virtual base classes
- object layout with multiple bases
- this-pointer adjustment
- interfaces as pure abstract classes
- when to avoid multiple inheritance

### cpp-oop-patterns · Design patterns in C++ · interview
- singleton (Meyers) and why it is debated
- factory and abstract factory
- observer, strategy, visitor
- pimpl idiom
- type erasure (how std::function works)
- SOLID principles in C++

## s08_errors · Errors and exception safety
Goal: Handle failure the C++ way and reason about exception-safety guarantees.

### cpp-err-exceptions · Exceptions: throw, try, catch · core
- throwing and catching by reference
- standard exception hierarchy
- stack unwinding and destructors
- rethrowing and std::exception_ptr
- custom exception types
- cost model: zero-cost happy path

### cpp-err-safety · Exception safety guarantees and noexcept · interview
- no-throw, strong, basic guarantees
- noexcept specifier and operator
- what happens when noexcept throws (terminate)
- strong guarantee via copy-and-swap
- noexcept moves and containers
- destructors are implicitly noexcept

### cpp-err-alternatives · Error codes, optional and expected · interview
- error codes and std::error_code
- std::optional for absent values
- std::expected (C++23)
- assertions and contracts
- -fno-exceptions in games and low-latency code
- choosing a strategy per codebase

## s09_concurrency · Concurrency and the memory model
Goal: Write correct multithreaded C++ and explain atomics, memory ordering and data races.

### cpp-conc-threads · std::thread, join and detach · core
- creating threads, passing arguments
- join vs detach, std::jthread (C++20)
- thread lifetime and exceptions
- hardware_concurrency
- thread-local storage
- why threads are expensive to create

### cpp-conc-mutex · Mutexes, locks and deadlocks · interview
- data races are undefined behaviour
- std::mutex, lock_guard, unique_lock, scoped_lock
- deadlock and lock ordering
- shared_mutex for readers/writers
- recursive_mutex and why it is a smell
- lock granularity

### cpp-conc-condvar · Condition variables and producer-consumer · interview
- waiting with a predicate
- spurious wakeups
- notify_one vs notify_all
- bounded blocking queue
- semaphores and latches (C++20)
- futures, promises and std::async

### cpp-conc-atomics · Atomics and memory ordering · mastery
- std::atomic and lock-free guarantees
- sequential consistency vs acquire/release vs relaxed
- happens-before in plain words
- compare_exchange and ABA
- false sharing and alignas(64)
- double-checked locking done right

### cpp-conc-patterns · Thread pools and lock-free patterns · mastery
- thread pool design
- work stealing
- SPSC and MPMC queues
- spin locks and when they make sense
- parallel algorithms (execution policies)
- coroutines (C++20) for async I/O

### cpp-conc-coroutines · Coroutines (C++20) · mastery
- co_await, co_yield, co_return
- promise types and coroutine handles
- generators with std::generator (C++23)
- coroutines for async I/O
- lifetime traps with references
- libraries: cppcoro, asio

## s10_internals · Undefined behaviour and how C++ really works
Goal: Recognise undefined behaviour, understand the object model, linkage and the ABI.

### cpp-int-ub · Undefined behaviour catalogue · interview
- signed overflow, null and dangling dereference
- out-of-bounds access, uninitialised reads
- strict aliasing
- unsequenced modifications
- how optimisers exploit UB
- UBSan and why "it works on my machine" means nothing

### cpp-int-layout · Object layout, alignment and padding · interview
- sizeof, alignof and padding rules
- reordering members to save space
- empty base optimisation and [[no_unique_address]]
- standard layout and trivially copyable types
- endianness
- #pragma pack and its costs

### cpp-int-linkage · Linkage, ODR and the build model · mastery
- internal vs external linkage
- the one definition rule and violations
- inline variables (C++17)
- static initialisation order fiasco
- name mangling and extern "C"
- static vs dynamic libraries

### cpp-int-elision · Copy elision, RVO and temporaries · interview
- guaranteed copy elision (C++17)
- NRVO and when it fails
- returning std::move is a pessimisation
- temporary materialisation
- lifetime extension rules
- measuring copies with a noisy class

### cpp-int-modules · Modules and modern build (C++20) · mastery
- why headers are slow
- import and export
- module partitions
- interaction with templates
- tool support today
- precompiled headers as the old answer

### cpp-int-lookup · Name lookup, ADL and overload resolution · mastery
- unqualified vs qualified lookup
- argument-dependent lookup (ADL)
- overload resolution ranking
- hidden friends
- why std::swap is called with `using std::swap;`
- templates and two-phase lookup

## s11_performance · Performance engineering
Goal: Make C++ fast for real: caches, allocation, profiling and measurement.

### cpp-perf-cache · CPU caches and data-oriented design · interview
- cache lines, locality, prefetching
- arrays of structs vs structs of arrays
- why linked lists are slow
- branch prediction and branchless code
- measuring with perf
- big-O vs constant factors

### cpp-perf-alloc · Allocation costs, pools and arenas · mastery
- why malloc is slow on the hot path
- object pools and arenas
- std::pmr allocators
- small buffer optimisation
- reserve and reuse
- fragmentation

### cpp-perf-tools · Profiling, benchmarking and sanitizers · interview
- perf, gprof, VTune overview
- Google Benchmark and DoNotOptimize
- -O2 vs -O3, -march=native, LTO
- AddressSanitizer, UBSan, ThreadSanitizer
- micro-benchmark pitfalls
- reading assembly on Compiler Explorer

### cpp-perf-simd · SIMD and auto-vectorisation · mastery
- what SIMD does
- helping the compiler vectorise
- intrinsics overview
- alignment for SIMD
- std::simd (experimental)
- when it pays off

### cpp-perf-inlining · Inlining, LTO and profile-guided optimisation · mastery
- what inlining buys and costs
- [[likely]] and [[unlikely]]
- link-time optimisation
- profile-guided optimisation
- -ffast-math and its risks
- reading compiler optimisation reports

## s12_lowlatency · Low-latency C++ for trading and real-time systems
Goal: Answer what HFT and quant firms ask about latency, determinism and the hot path.

### cpp-ll-principles · What low latency means and how it is measured · mastery
- latency vs throughput, tail latency (p99, p99.9)
- the hot path and the cold path
- measuring with rdtsc and steady_clock
- warm-up, jitter and determinism
- no allocation, no locks, no system calls on the hot path
- inlining and avoiding virtual calls

### cpp-ll-queues · Lock-free ring buffers and message passing · mastery
- SPSC ring buffer design
- power-of-two capacity and masking
- memory ordering in the ring buffer
- cache-line padding to stop false sharing
- busy polling vs blocking
- disruptor-style designs

### cpp-ll-systems · CPU pinning, NUMA and the network path · mastery
- thread affinity and isolated cores
- NUMA awareness
- huge pages and TLB misses
- kernel bypass (overview: DPDK, Solarflare)
- avoiding page faults: prefaulting, mlock
- logging off the hot path

### cpp-ll-orderbook · Building an order book in C++ · mastery
- limit order book structure
- price levels and FIFO queues
- choosing containers for speed
- add, cancel, match operations and their complexity
- integer prices instead of floating point
- testing for correctness and latency

### cpp-ll-networking · Sockets, epoll and the network path · mastery
- TCP vs UDP for market data and orders
- sockets API basics
- non-blocking I/O and epoll
- multicast market data
- Nagle's algorithm and TCP_NODELAY
- serialisation formats for speed

## s13_tooling · Tools of a C++ engineer
Goal: Build, debug and test C++ projects the way teams do.

### cpp-tool-cmake · Build systems and CMake · core
- targets, libraries and executables
- include directories and linking
- Debug vs Release builds
- package managers: vcpkg, Conan
- compile_commands.json for tools
- common CMake mistakes

### cpp-tool-debug · Debugging with gdb and core dumps · core
- breakpoints, stepping, backtraces
- inspecting variables and memory
- core dumps
- debugging optimised code
- watchpoints for memory corruption
- IDE debuggers

### cpp-tool-testing · Unit testing and static analysis · interview
- GoogleTest and Catch2 basics
- test fixtures and parameterised tests
- mocking interfaces
- clang-tidy and cppcheck
- -Werror and CI
- fuzzing with libFuzzer

### cpp-tool-guidelines · Core Guidelines and code review in C++ · interview
- the C++ Core Guidelines in a page
- a review checklist: ownership, lifetimes, const, errors
- reviewing AI-written C++ for memory bugs
- modernising old C++ safely
- naming and style conventions
- static analysis in CI

## s14_interview · C++ interview rounds
Goal: Handle C++ rapid-fire, implement-it-yourself and design rounds from startups to quant firms.

### cpp-iv-rapid-fire · Rapid-fire C++ theory · interview
- pointer vs reference, struct vs class
- virtual destructor, vtable cost
- new vs malloc, delete vs free
- stack vs heap, static keyword meanings
- const and constexpr, inline
- RAII, rule of five, move semantics in one line each

### cpp-iv-implement · Implement it yourself: vector, shared_ptr, string · interview
- a minimal vector with growth and moves
- a minimal unique_ptr and shared_ptr
- a copy-on-write vs SSO string discussion
- exception safety of your implementation
- what interviewers look for in these rounds
- testing your implementation

### cpp-iv-design · Design rounds in C++: LRU cache, thread-safe queue, logger · interview
- LRU cache with list and unordered_map
- thread-safe bounded queue
- asynchronous logger
- rate limiter
- object pool
- trade-offs to discuss out loud

### cpp-iv-output · Tricky "what does this print" rounds · interview
- order of construction and destruction
- virtual calls from constructors
- integer promotion and unsigned surprises
- static variables in functions
- copy vs move in returns
- default arguments with virtual functions

### cpp-iv-quant · What quant and HFT firms ask in C++ · mastery
- latency-focused coding questions
- memory and cache questions
- templates and compile-time tricks
- concurrency and atomics depth
- system knowledge: Linux, networking basics
- how to prepare and practise

### cpp-iv-lld · Object-oriented design rounds in C++ · interview
- clarify requirements and name the classes
- parking lot, elevator, library system
- interfaces, ownership and lifetimes in the design
- extending the design without rewriting
- writing the core code in the round
- common mistakes

### cpp-iv-systems · Operating systems questions in C++ rounds · interview
- processes vs threads
- virtual memory, pages and the TLB
- system calls and their cost
- memory-mapped files
- signals
- what happens when you run a program

### cpp-iv-review · Find the bug: reviewing C++ code · interview
- dangling references and iterators
- leaks and double frees
- data races
- integer overflow and narrowing
- wrong use of move
- spotting these in AI-written code
