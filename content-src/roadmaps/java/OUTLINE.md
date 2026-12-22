# Java roadmap outline

From the first class to what service companies, product startups, FAANG and fintech/quant firms ask.
Topic ids start with `java-`. Targets Java 21 (LTS); newer features are marked with their version.
Snippets run with `java` in single-file source mode. Format as in content-src/roadmaps/cpp/OUTLINE.md.

## s00_start · Getting started with Java
Goal: Install the JDK, write and run a Java program, and know what the JVM does with it.

### java-start-why · What Java is and where it is used · core
- a compiled-to-bytecode, statically typed, garbage-collected language
- where it runs: backends, Android, banks, big data (Spark, Kafka), trading systems
- JDK vs JRE vs JVM
- LTS releases: 8, 11, 17, 21 and why companies stay on them
- Java vs C++ vs Python trade-offs
- what Java interviews test: OOP, collections, concurrency, JVM

### java-start-first-program · Your first program and how it runs · core
- a class with public static void main
- javac and java, and single-file source launch
- bytecode, class files and the JVM
- jshell for quick experiments
- System.out.println, printf and String.format
- reading input with Scanner and BufferedReader

### java-start-types · Primitives, variables and type rules · core
- the eight primitive types and their sizes
- int overflow wraps silently
- widening and narrowing conversions, casts
- char is a 16-bit UTF-16 code unit
- var for local type inference
- literals: underscores, long L suffix, hex and binary

### java-start-project · Packages, project layout and the IDE · core
- packages and the folder structure they need
- imports, static imports and the default package
- the classpath
- IntelliJ IDEA and VS Code setups
- running and debugging from the IDE
- reading a stack trace

## s01_basics · Language basics
Goal: Use operators, control flow, methods, strings and arrays without surprises.

### java-basics-operators · Operators and evaluation · core
- arithmetic, integer division and modulo with negatives
- compound assignment hides a cast (`b += 1` on a byte)
- ++i vs i++
- == vs equals
- bitwise and shift operators, >>> vs >>
- short-circuit && and || vs & and |

### java-basics-control · Control flow and switch · core
- if/else, loops, labelled break and continue
- enhanced for over arrays and Iterables
- classic switch fall-through
- switch expressions with -> and yield (Java 14)
- pattern matching in switch (Java 21)
- ternary operator and its type rules

### java-basics-methods · Methods, overloading and pass-by-value · core
- Java is always pass-by-value (references are values too)
- overloading and resolution with boxing and varargs
- static vs instance methods
- varargs
- recursion and StackOverflowError
- return types and void

### java-basics-strings · Strings, immutability and the string pool · core
- String is immutable and final
- string literals and the string pool, intern()
- == vs equals on strings
- StringBuilder for building strings in loops
- common methods: substring, indexOf, split, strip, chars
- text blocks (Java 15)

### java-basics-arrays · Arrays and the Arrays class · core
- creating, default values, length
- multidimensional and jagged arrays
- Arrays.sort, binarySearch, fill, copyOf, asList trap
- arrays are covariant (ArrayStoreException)
- printing arrays with Arrays.toString
- array vs ArrayList

### java-basics-wrappers · Wrapper classes, boxing and caching · interview
- autoboxing and unboxing
- Integer cache from -128 to 127 and the == trap
- NullPointerException from unboxing null
- parseInt vs valueOf
- BigInteger and BigDecimal for exact numbers
- why money must not be a double

### java-basics-chars · char, Unicode and code points · interview
- char is a UTF-16 code unit, not a character
- surrogate pairs and emoji
- codePointAt and codePoints()
- Character methods: isDigit, isLetter
- char arithmetic: 'a' + 1 is an int
- String.length() vs number of code points

### java-basics-keywords · static, final and other keywords in depth · interview
- static fields, methods, blocks and nested classes
- final variables, parameters, methods and classes
- effectively final
- transient, volatile, synchronized at a glance
- this and super
- instanceof and the new pattern form

## s02_oop · Object-oriented Java
Goal: Model problems with classes, interfaces and records, and answer every OOP interview question.

### java-oop-classes · Classes, objects and constructors · core
- fields, methods, constructors, this
- constructor chaining with this(...)
- static fields and blocks, instance initialiser blocks
- object creation order
- access modifiers: public, protected, package-private, private
- final fields and immutability

### java-oop-inheritance · Inheritance and polymorphism · core
- extends, super and constructor rules
- method overriding rules and @Override
- dynamic dispatch and static vs dynamic binding
- overriding vs overloading vs hiding (static methods)
- final classes and methods
- composition over inheritance

### java-oop-abstraction · Abstract classes and interfaces · core
- abstract classes vs interfaces
- default and static methods in interfaces
- private interface methods
- multiple inheritance of type
- the diamond problem with default methods
- functional interfaces

### java-oop-object-methods · equals, hashCode, toString and compareTo · interview
- the equals contract
- the hashCode contract and why HashMap needs it
- breaking a HashMap with a bad hashCode
- toString for debugging
- Comparable vs Comparator
- consistency between equals and compareTo

### java-oop-records-sealed · Records, sealed classes and enums · interview
- records as immutable data carriers
- compact constructors and validation
- sealed classes and permits (Java 17)
- enums with fields, methods and EnumMap
- exhaustive switch over sealed types
- data-oriented programming

### java-oop-nested · Nested, inner, local and anonymous classes · interview
- static nested vs inner classes
- inner classes hold the outer instance (memory leaks)
- local and anonymous classes
- effectively final captures
- lambdas vs anonymous classes
- when to use each

### java-oop-immutability · Immutability and defensive copies · interview
- making a class immutable step by step
- defensive copies of mutable fields
- unmodifiable vs immutable collections
- why String and records are safe to share
- immutability and thread safety
- builder pattern for many fields

### java-oop-casting · Upcasting, downcasting and ClassCastException · interview
- reference type vs object type
- what you can call through a base reference
- downcasting and ClassCastException
- instanceof checks and pattern matching
- fields are not polymorphic
- static methods are hidden, not overridden

### java-oop-enums · Enums in depth · interview
- enums are classes with fixed instances
- fields, constructors and methods on enums
- constant-specific behaviour
- values(), valueOf and the ordinal trap
- enum singleton
- switch over enums

## s03_core_api · The core API
Goal: Know the java.lang and java.util classes every program and interview uses.

### java-api-object · The Object class and identity · interview
- methods every object inherits
- reference equality vs logical equality
- clone and why it is avoided
- finalize is deprecated; use cleaners and try-with-resources
- getClass vs instanceof
- pattern matching for instanceof (Java 16)

### java-api-time · Dates and times with java.time · core
- LocalDate, LocalDateTime, ZonedDateTime, Instant
- Duration vs Period
- formatting and parsing
- time zones and daylight saving
- why Date and Calendar are legacy
- clocks for testable code

### java-api-math · Math, random numbers and big numbers · core
- Math methods and Math.floorMod
- overflow-checked math: Math.addExact
- Random vs ThreadLocalRandom vs SecureRandom
- BigInteger operations
- BigDecimal rounding modes and scale
- floating-point comparison

### java-api-optional · Optional and null handling · interview
- why null is a problem
- Optional.of, ofNullable, empty
- map, flatMap, orElse vs orElseGet
- Optional is for return types, not fields
- Objects.requireNonNull
- NullPointerException helpful messages

### java-api-regex · Regular expressions with Pattern and Matcher · core
- compiling a Pattern once
- matches vs find
- groups and named groups
- replaceAll with references
- split with regex and its traps
- catastrophic backtracking

### java-api-reflection · Reflection and annotations · mastery
- Class objects and loading by name
- reading fields and calling methods reflectively
- annotations and retention policies
- how frameworks (Spring, JUnit) use them
- reflection cost and module restrictions
- writing a tiny annotation processor at runtime

## s04_exceptions · Exceptions and resource handling
Goal: Handle errors the Java way and close resources reliably.

### java-exc-basics · Checked and unchecked exceptions · core
- Throwable, Exception, RuntimeException, Error
- checked vs unchecked and the debate
- try, catch, finally
- multi-catch
- throwing and rethrowing
- custom exceptions

### java-exc-resources · try-with-resources and AutoCloseable · core
- AutoCloseable and Closeable
- closing order and suppressed exceptions
- finally vs try-with-resources
- return inside finally (don't)
- exceptions in constructors
- wrapping exceptions with causes

### java-exc-practice · Exception best practices and traps · interview
- don't swallow exceptions
- exception cost: stack trace capture
- exceptions for control flow
- which exceptions to catch
- logging and rethrowing once
- interview output questions with finally

## s05_generics · Generics
Goal: Write and read generic code, and explain erasure and wildcards.

### java-gen-basics · Generic classes and methods · core
- type parameters on classes and methods
- the diamond operator
- bounded type parameters
- generic methods and inference
- raw types and why to avoid them
- generic interfaces

### java-gen-erasure · Type erasure and its consequences · interview
- what the compiler erases
- no new T(), no T[] creation
- overloads that clash after erasure
- bridge methods
- reifiable vs non-reifiable types
- heap pollution and @SafeVarargs

### java-gen-wildcards · Wildcards and PECS · interview
- ? extends and ? super
- producer extends, consumer super
- List<Object> vs List<?>
- Collections.copy as a PECS example
- recursive bounds: <T extends Comparable<? super T>>
- reading wildcard-heavy signatures

### java-gen-advanced · Advanced generics: recursive bounds and type tokens · mastery
- recursive generics in builders and Comparable
- type tokens and Class<T>
- generic singletons and factories
- why Java has no generic arrays
- capture conversion and helper methods
- reading library signatures (Collectors, Stream)

## s06_collections · Collections inside out
Goal: Choose the right collection and explain how ArrayList, HashMap and friends work inside.

### java-col-overview · The Collections framework · core
- Collection, List, Set, Queue, Map hierarchy
- interfaces vs implementations
- Iterable and Iterator
- List.of, Set.of, Map.of immutables
- Collections utility class
- sequenced collections (Java 21)

### java-col-lists · ArrayList and LinkedList internals · interview
- ArrayList: backing array, growth by 1.5x, amortised add
- LinkedList: nodes, poor cache use, O(n) get
- remove(int) vs remove(Object) trap
- subList views
- when LinkedList is the right choice (almost never)
- RandomAccess marker

### java-col-hashmap · HashMap internals · interview
- buckets, hash spreading and index calculation
- collisions: linked lists that become red-black trees (treeify at 8)
- load factor 0.75 and resizing
- null keys and values
- mutable keys break maps
- HashMap vs Hashtable vs ConcurrentHashMap

### java-col-ordered · LinkedHashMap, TreeMap and building an LRU cache · interview
- insertion order vs access order
- removeEldestEntry for an LRU cache
- TreeMap as a red-black tree
- floorKey, ceilingKey, headMap, tailMap
- NavigableSet and TreeSet
- comparator consistency with equals

### java-col-sets · Sets and their implementations · core
- HashSet is a HashMap underneath
- LinkedHashSet and TreeSet
- set operations: retainAll, addAll, removeAll
- EnumSet
- equals/hashCode rules for elements
- choosing a set

### java-col-queues · Queue, Deque and PriorityQueue · interview
- Queue and Deque methods: offer/poll/peek vs add/remove/element
- ArrayDeque as stack and queue
- PriorityQueue as a binary heap
- custom comparators and max-heaps
- iteration order of PriorityQueue is not sorted
- blocking queues preview

### java-col-iteration · Iteration, fail-fast iterators and comparators · interview
- ConcurrentModificationException and modCount
- removing while iterating with Iterator.remove or removeIf
- fail-fast vs fail-safe iterators
- Comparator.comparing, thenComparing, reversed
- sorting stability
- Collections.sort vs List.sort

### java-col-choosing · Choosing a collection: the complexity table · core
- time complexity of every common operation
- memory overhead of boxed elements
- ArrayList by default
- HashMap vs TreeMap vs LinkedHashMap
- ArrayDeque over Stack and LinkedList
- primitive collections when it matters

### java-col-special · EnumMap, WeakHashMap, IdentityHashMap and utilities · mastery
- EnumMap and EnumSet speed
- WeakHashMap for caches keyed by objects
- IdentityHashMap and when identity matters
- Collections.unmodifiableX vs List.copyOf
- synchronized wrappers and their limits
- Arrays and Collections helpers worth knowing

## s07_functional · Lambdas and streams
Goal: Write clear functional-style Java with lambdas and streams, and know when not to.

### java-fn-lambdas · Lambdas and functional interfaces · core
- lambda syntax and target typing
- java.util.function: Function, Predicate, Supplier, Consumer, BiFunction
- method references: static, bound, unbound, constructor
- effectively final captures
- primitive specialisations to avoid boxing
- composing functions

### java-fn-streams · Streams: map, filter, reduce · core
- creating streams
- intermediate vs terminal operations, laziness
- map, filter, flatMap, distinct, sorted, limit
- reduce and its identity
- IntStream and boxed()
- streams are single-use

### java-fn-collectors · Collectors and grouping · interview
- toList, toSet, toMap and the duplicate key trap
- groupingBy and counting
- partitioningBy
- joining
- downstream collectors: mapping, summingInt
- Stream.toList() (Java 16) is unmodifiable

### java-fn-parallel · Parallel streams and their pitfalls · mastery
- how parallel streams split work (ForkJoinPool)
- when they help and when they hurt
- side effects and shared state
- ordering and findAny vs findFirst
- custom thread pools for parallel work
- measuring before switching

### java-fn-advanced · Custom collectors, Spliterators and gatherers · mastery
- writing a Collector with Collector.of
- Spliterator basics
- infinite streams: iterate and generate
- takeWhile and dropWhile
- stream gatherers (Java 24) at a glance
- readability limits of streams

## s08_jvm · The JVM inside
Goal: Explain class loading, memory areas, JIT and garbage collection like a senior engineer.

### java-jvm-memory · JVM memory areas · interview
- heap, stack, metaspace, code cache
- what lives where: objects, locals, class metadata
- StackOverflowError vs OutOfMemoryError
- -Xms, -Xmx and other key flags
- object header and compressed oops
- escape analysis and stack allocation

### java-jvm-classloading · Class loading and initialisation · interview
- loading, linking, initialisation
- the class loader hierarchy and delegation
- static initialiser order
- ClassNotFoundException vs NoClassDefFoundError
- lazy holder singleton
- modules (JPMS) at a glance

### java-jvm-gc · Garbage collection · interview
- reachability and GC roots
- generational hypothesis: young and old generations
- G1 (default), ZGC, Shenandoah, Parallel
- stop-the-world pauses and tuning goals
- reading GC logs
- weak, soft and phantom references

### java-jvm-jit · JIT compilation and performance · mastery
- interpreter, C1 and C2
- warm-up and tiered compilation
- inlining and deoptimisation
- benchmarking with JMH
- GraalVM and native images
- why micro-benchmarks lie

### java-jvm-leaks · Memory leaks and diagnosing them · interview
- how a GC'd language still leaks
- static collections, listeners, ThreadLocals, caches
- heap dumps and tools: jmap, jcmd, VisualVM, JFR
- OutOfMemoryError types
- off-heap memory
- a leak-hunting checklist

### java-jvm-bytecode · Bytecode and javap · mastery
- the stack-based bytecode model
- reading javap -c output
- how string concatenation compiles (invokedynamic)
- how lambdas compile
- autoboxing in bytecode
- why this helps answer tricky interview questions

### java-jvm-tuning · JVM tuning and containers · mastery
- heap sizing and GC choice
- container awareness and memory limits
- JIT and GC flags that matter
- Java Flight Recorder in production
- startup time: CDS and AOT
- tuning by measurement

## s09_concurrency · Concurrency
Goal: Write thread-safe Java and explain the memory model, locks, executors and virtual threads.

### java-conc-threads · Threads and their lifecycle · core
- Thread vs Runnable vs Callable
- thread states
- start vs run
- join, sleep, interrupt
- daemon threads
- thread names and uncaught exception handlers

### java-conc-sync · synchronized, volatile and the memory model · interview
- race conditions
- synchronized methods and blocks, intrinsic locks
- volatile: visibility, not atomicity
- happens-before rules
- double-checked locking with volatile
- wait, notify and why they are low-level

### java-conc-locks · Locks, atomics and concurrent collections · interview
- ReentrantLock, tryLock, fairness
- ReadWriteLock and StampedLock
- AtomicInteger, LongAdder, compare-and-set
- ConcurrentHashMap internals (CAS, no global lock)
- CopyOnWriteArrayList
- BlockingQueue and producer-consumer

### java-conc-executors · Executors, futures and CompletableFuture · interview
- why thread pools
- ExecutorService types and shutdown
- Future and its blocking get
- CompletableFuture chaining: thenApply, thenCompose, allOf
- ForkJoinPool and work stealing
- sizing a pool for CPU vs I/O work

### java-conc-virtual · Virtual threads and structured concurrency (Java 21) · interview
- platform vs virtual threads
- thread-per-request again
- pinning with synchronized (fixed in Java 24)
- structured concurrency (preview)
- scoped values
- when virtual threads don't help

### java-conc-problems · Deadlock, livelock and classic problems · interview
- deadlock conditions and prevention
- livelock and starvation
- dining philosophers
- printing odd/even with two threads
- thread-safe singleton
- detecting deadlocks with thread dumps

### java-conc-jmm · The Java Memory Model in depth · mastery
- safe publication
- final field semantics
- VarHandles and memory order modes
- false sharing and @Contended
- lock-free algorithms with CAS
- why most code should use higher-level tools

### java-conc-patterns · Concurrency patterns for interviews · interview
- bounded buffer with BlockingQueue
- rate limiter (token bucket)
- scheduled executors for periodic jobs
- read-heavy caches
- parallel aggregation with CompletableFuture
- testing concurrent code

### java-conc-reactive · Reactive streams and non-blocking services · mastery
- the Reactive Streams interfaces and back-pressure
- Project Reactor: Mono and Flux
- Spring WebFlux vs Spring MVC
- when virtual threads make reactive unnecessary
- debugging reactive chains
- interview questions on blocking vs non-blocking

## s10_io · I/O, files and networking
Goal: Read and write files, talk HTTP and serialise data.

### java-io-files · Files with java.nio.file · core
- Path and Files
- reading and writing text and lines
- walking directories
- buffered streams vs Files helpers
- character encodings
- the old java.io classes

### java-io-serialization · Serialization and JSON · interview
- Java serialization and why it is a security risk
- Serializable, serialVersionUID, transient
- JSON with Jackson or Gson
- records and JSON
- binary formats: Protobuf
- versioning data

### java-io-http · HTTP clients and networking · core
- java.net.http.HttpClient
- sync vs async requests
- sockets basics
- timeouts and retries
- URL encoding
- REST calls in interviews

### java-io-nio · NIO: channels, buffers, selectors and memory-mapped files · mastery
- ByteBuffer and its position/limit
- channels and non-blocking I/O
- selectors for many connections
- memory-mapped files
- direct buffers
- why Netty exists

## s11_modern · Modern Java, version by version
Goal: Use the features from Java 8 to 21 and know which version brought what.

### java-mod-8-11 · Java 8 to 11: the big shift · core
- lambdas, streams, Optional, java.time (8)
- default methods (8)
- modules (9), var (10)
- HttpClient and String methods (11)
- what an "upgrade from 8" involves
- interview question: what changed in Java 8

### java-mod-17-21 · Java 17 to 21: records, sealed types, patterns · interview
- records, sealed classes, text blocks
- pattern matching for instanceof and switch
- record patterns
- sequenced collections
- virtual threads
- what's after 21 (string templates were withdrawn; unnamed variables, stream gatherers)

### java-mod-next · After Java 21: features in Java 22 to 25 · mastery
- unnamed variables and patterns
- the Foreign Function and Memory API
- stream gatherers
- scoped values and structured concurrency status
- compact source files and instance main methods
- how to follow preview features safely

## s12_design · Design in Java
Goal: Apply SOLID and the common design patterns, and pass low-level design rounds.

### java-des-solid · SOLID principles in Java · interview
- single responsibility
- open/closed with interfaces
- Liskov substitution and its violations
- interface segregation
- dependency inversion
- code smells that break them

### java-des-creational · Creational patterns: singleton, factory, builder · interview
- thread-safe singleton options (enum singleton)
- factory method and abstract factory
- builder for many parameters
- static factory methods
- prototype
- dependency injection instead of singletons

### java-des-behavioural · Strategy, observer, decorator and friends · interview
- strategy with lambdas
- observer and listeners
- decorator (java.io streams)
- adapter and facade
- template method
- chain of responsibility

### java-des-lld · Low-level design rounds in Java · interview
- clarify requirements, find the nouns and verbs
- parking lot, elevator, splitwise, BookMyShow-style booking
- class diagrams in words
- concurrency in the design (booking the same seat)
- extensibility questions
- writing the core classes in the round

### java-des-architecture · Layered, hexagonal and clean architecture in Java services · interview
- controller, service, repository layers
- domain models vs DTOs
- ports and adapters
- where validation belongs
- testing each layer
- when the structure is overkill

## s13_ecosystem · The Java ecosystem
Goal: Build, test and ship Java the way teams do, including the Spring basics interviews expect.

### java-eco-build · Maven and Gradle · core
- project layout
- dependencies and scopes
- the build lifecycle
- multi-module projects
- dependency conflicts
- building a runnable jar

### java-eco-testing · JUnit 5 and Mockito · core
- writing tests with JUnit 5
- assertions and parameterised tests
- mocking with Mockito
- test doubles: stubs, mocks, spies
- testing exceptions and time
- coverage and what it doesn't tell you

### java-eco-spring · Spring and Spring Boot basics · interview
- inversion of control and dependency injection
- beans, scopes and the application context
- @Component, @Service, @Repository, @Autowired
- a REST controller with Spring Boot
- configuration and profiles
- what Spring interview questions look like

### java-eco-data · JDBC, JPA and Hibernate basics · interview
- JDBC connections and prepared statements (SQL injection)
- connection pools
- JPA entities and repositories
- lazy vs eager loading and the N+1 problem
- transactions and @Transactional
- when to write plain SQL

### java-eco-logging · Logging and observability · core
- SLF4J and Logback
- log levels and structured logs
- MDC for request ids
- metrics with Micrometer
- tracing basics
- never log secrets

### java-eco-spring-depth · Spring in depth: AOP, transactions and security · interview
- proxies and AOP
- @Transactional propagation and self-invocation trap
- Spring Security filter chain basics
- validation with Bean Validation
- exception handling with @ControllerAdvice
- testing Spring with slices

### java-eco-microservices · Microservices, messaging and Kafka basics · interview
- REST API design
- service discovery and config
- Kafka topics, partitions and consumer groups
- idempotency and retries
- circuit breakers
- observability across services

## s14_interview · Java interview rounds
Goal: Handle rapid-fire theory, tricky output questions and coding rounds in Java.

### java-iv-rapid-fire · Rapid-fire Java theory · interview
- JDK/JRE/JVM, final/finally/finalize
- == vs equals, String vs StringBuilder vs StringBuffer
- abstract class vs interface
- checked vs unchecked
- HashMap vs ConcurrentHashMap
- why main is static

### java-iv-output · Tricky "what does this print" rounds · interview
- static and instance initialisation order
- string pool and ==
- Integer caching
- overloading with null and boxing
- finally overriding return
- char arithmetic

### java-iv-coding · Coding rounds in Java: fast idioms · interview
- fast input with BufferedReader and StreamTokenizer
- collections you reach for: HashMap, ArrayDeque, PriorityQueue
- sorting arrays of objects and int[][]
- avoiding boxing in hot loops
- StringBuilder output
- common compile and runtime traps under time pressure

### java-iv-fintech · What banks, fintech and trading firms ask in Java · mastery
- low-latency Java: GC-free code, object pooling
- off-heap memory and Chronicle-style libraries
- primitive collections
- BigDecimal for money
- concurrency depth
- JVM tuning questions

### java-iv-review · Find the bug: reviewing Java code · interview
- equals without hashCode
- ConcurrentModificationException
- resource leaks
- unsafe publication and races
- BigDecimal and double mistakes
- spotting these in AI-written Java

### java-iv-design-round · Implementation design rounds in Java · interview
- design a thread pool
- design an LRU cache
- design a rate limiter
- design a pub-sub system
- design an in-memory key-value store
- trade-offs to say out loud

### java-iv-dsa · DSA in idiomatic Java · interview
- adjacency lists with List<List<Integer>> or arrays
- sorting int[][] and objects with comparators
- PriorityQueue with custom ordering for Dijkstra
- Map.merge, computeIfAbsent and getOrDefault
- avoiding Integer overflow in mid and sums
- recursion depth limits and iterative rewrites
