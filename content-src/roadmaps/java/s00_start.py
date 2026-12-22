from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 0,
    "id": "java-start",
    "title": "Getting started with Java",
    "goal": "Install the JDK, write and run a Java program, and know what the JVM does with it.",
}

TOPICS = [
    topic(
        "java-start-why", "What Java is and where it is used", "core", 2, 3, 12,
        covers=[
            "A compiled-to-bytecode, statically typed, garbage-collected language",
            "Where it runs: backends, Android, banks, big data (Spark, Kafka), trading systems",
            "JDK vs JRE vs JVM",
            "LTS releases: 8, 11, 17, 21 and why companies stay on them",
            "Java vs C++ vs Python trade-offs",
            "What Java interviews test: OOP, collections, concurrency, the JVM",
        ],
        brief=md("""
            - Java source is compiled by `javac` into **bytecode** (`.class` files). The **JVM** runs that bytecode and compiles hot parts to machine code while the program runs (**JIT**).
            - It is **statically typed** and **garbage-collected**: you create objects with `new` and never free them yourself.
            - **JDK** = tools to build Java (compiler, `jshell`, debugger) + the runtime. **JRE** = just the runtime. **JVM** = the engine inside that runs bytecode.
            - "Write once, run anywhere": the same `.class` files run on any OS with a JVM.
            - Long-term-support versions are 8, 11, 17 and **21**. Most service and product companies run 17 or 21 today; many banks still have Java 8 code.
            - Java powers bank backends, Android apps, big-data tools (Kafka, Spark, Elasticsearch) and many trading systems.
            - **Trap:** "Java is interpreted, so it's slow." The JIT makes long-running Java close to C++ speed; start-up and GC pauses are the real costs.
        """),
        deep=md("""
            ### Two steps: compile, then run on a VM
            ```java
            public class Hello {
                public static void main(String[] args) {
                    System.out.println("Hello, Java");
                }
            }
            ```

            `javac Hello.java` checks types and writes `Hello.class`, which contains **bytecode**: instructions for an imaginary stack machine, not for your CPU. `java Hello` starts the **Java Virtual Machine**, which loads the class, verifies the bytecode is safe, and runs it. At first the JVM interprets the bytecode; methods that run often are compiled to native machine code by the **JIT** (just-in-time) compiler, with optimisations based on how the program actually behaves.

            Because the `.class` file targets the JVM rather than a CPU, the same file runs on Windows, Linux and macOS.

            ### Garbage collection
            Every object lives on the **heap** and is created with `new`. When nothing refers to an object any more, the **garbage collector** reclaims its memory. You never call `free` or `delete`, so whole classes of C++ bugs (double free, use after free) can't happen. The price is that the GC decides when to do that work, which can pause threads; modern collectors (G1, ZGC) keep pauses short.

            ### JDK, JRE, JVM
            - **JVM:** the engine that loads, verifies and runs bytecode.
            - **JRE:** JVM + the standard class library, enough to run programs.
            - **JDK:** JRE + developer tools: `javac`, `jshell`, `jar`, `javadoc`, `jdb`, `jcmd`. Since Java 11 you simply install a JDK (Temurin, Oracle, Amazon Corretto, Microsoft Build of OpenJDK).

            ### Versions
            A new Java ships every six months. Every two years one is a **long-term support (LTS)** release: 8 (2014), 11, 17, **21** (2023), 25 (2025). Companies upgrade between LTS versions. Java 8 brought lambdas and streams; 17 brought records, sealed classes and text blocks; 21 brought virtual threads and pattern matching in switch. This track targets Java 21.

            ### Where Java runs
            - Backends of banks, payment companies and e-commerce (Spring Boot is everywhere).
            - Android apps (with Kotlin alongside).
            - Big data and streaming: Kafka, Spark, Hadoop, Flink, Elasticsearch.
            - Trading systems and exchanges, written in careful low-garbage Java.
            - Enterprise software that has been running for 20 years.

            ### Java next to C++ and Python
            Compared with C++, Java gives up some control and start-up speed for memory safety and a huge, stable ecosystem. Compared with Python, Java is more verbose but catches type errors at compile time and usually runs much faster on long jobs.

            ### What interviews check
            Indian service companies and product companies alike ask OOP (classes, inheritance, interfaces), the **collections framework** (how `HashMap` works inside), exceptions, **multithreading**, and at senior levels the **JVM** (memory areas, GC). This track follows that order.

            Use it when: building large backend services, Android apps, or data systems where many developers must work safely on the same code for years.
        """),
        interview=[
            card("What's the difference between JDK, JRE and JVM?",
                 "The JVM runs bytecode. The JRE is the JVM plus the standard libraries, enough to run programs. The JDK adds development tools like javac, jshell and jar. Developers install the JDK.",
                 twists=["Can you run a .class file with only a JRE? Can you compile one?"]),
            card("Is Java compiled or interpreted?",
                 "Both. javac compiles source to bytecode; the JVM first interprets it and then JIT-compiles frequently used methods to native code at run time, using profiling information.",
                 twists=["Why can a Java service get faster after it has been running for a few minutes?"], trap=True),
            card("What does 'platform independent' mean for Java?",
                 "Compiled bytecode doesn't target a CPU or OS, so the same .class files run on any machine with a JVM. The JVM itself is platform-specific.",
                 twists=["Is the JVM platform independent?"], trap=True),
            card("What does garbage collection give you and what does it cost?",
                 "Memory is reclaimed automatically once objects are unreachable, removing double-free and use-after-free bugs. The cost is CPU time and occasional pauses chosen by the collector, plus higher memory use.",
                 twists=["Can a Java program still have a memory leak?"]),
        ],
        checks=[
            concept("What does `javac` produce?", ["Bytecode in .class files", "A native .exe for your CPU", "Python bytecode", "Assembly code"], 0,
                    "javac compiles to JVM bytecode; the JVM later turns hot code into native code."),
            concept("Which do you install to write and compile Java programs?", ["The JDK", "Only the JVM", "Only the JRE", "A C++ compiler"], 0,
                    "The JDK includes javac and the other developer tools."),
            predict("""
                int x = Integer.MAX_VALUE;
                x = x + 1;
                System.out.println(x);
                """, ["-2147483648", "2147483648", "Error: ArithmeticException", "0"], 0,
                    "Java int overflow is defined: it wraps around silently to the minimum value."),
            predict("""
                System.out.println(10 / 0);
                """, ["Error: ArithmeticException", "Infinity", "0", "Error: CompileError"], 0,
                    "Integer division by zero throws ArithmeticException at run time."),
            predict("""
                System.out.println(10.0 / 0);
                """, ["Infinity", "Error: ArithmeticException", "NaN", "0.0"], 0,
                    "Floating-point division by zero gives Infinity, following IEEE 754."),
            scenario("A payments team runs a Java 8 service and wants virtual threads. What do they need?",
                     ["Upgrade to Java 21 (an LTS version that has them)", "Add a library to Java 8", "Switch the GC to ZGC", "Nothing; Java 8 has them"], 0,
                     "Virtual threads became final in Java 21."),
            concept("Why can a long-running Java service get faster after a few minutes?",
                    ["The JIT compiles hot methods to optimised native code", "The garbage collector deletes slow code",
                     "The JVM switches to C++", "Bytecode is recompiled by javac in the background"], 0,
                    "The JVM profiles the running program and JIT-compiles what runs most."),
            review("An AI explains Java memory to a junior. Which claim is wrong?", """
                // 1. Objects are created on the heap with `new`.
                // 2. The garbage collector frees unreachable objects.
                // 3. Because of GC, Java programs can never leak memory.
                // 4. You never call free() or delete in Java.
                """, ["Claim 3: objects still referenced by mistake (a static list, a cache) are never collected", "Claim 1",
                      "Claim 2", "Claim 4"], 0,
                     "GC frees only unreachable objects. Holding references you no longer need is a Java memory leak."),
            fill("Fill in the blank so it prints `Java 21`.", """
                int version = 21;
                System.out.println("Java " ____ version);
                """, ["+", "-", "*", ","], 0, "`+` with a String concatenates.", expect="Java 21"),
            predict("""
                System.out.println("1" + 2 + 3);
                System.out.println(1 + 2 + "3");
                """, ["123\n33", "6\n6", "123\n123", "15\n33"], 0,
                    "Evaluation is left to right: once a String is involved, + concatenates; before that, 1 + 2 is 3."),
            order("Put the lines in order so it prints `JAVA 21`.", [
                "String s = \"java\";",
                "s = s.toUpperCase();",
                "s = s + \" \" + 21;",
                "System.out.println(s);",
            ], "Strings are immutable: each step makes a new String that you store back in s.", expect="JAVA 21"),
        ],
        hook=hook(
            "Java is a recipe written in a universal kitchen language. javac translates your notes into that language once; every kitchen (JVM) in the world can cook it, and the chefs speed up the dishes they make every day.",
            "javac makes bytecode, the JVM runs it and JIT-compiles the hot parts.",
        ),
    ),
    topic(
        "java-start-first-program", "Your first program and how it runs", "core", 3, 4, 15,
        covers=[
            "A class with public static void main",
            "javac and java, and single-file source launch",
            "Bytecode, class files and the JVM",
            "jshell for quick experiments",
            "System.out.println, printf and String.format",
            "Reading input with Scanner and BufferedReader",
        ],
        brief=md("""
            - Every Java program needs a class with `public static void main(String[] args)`; the JVM calls it to start.
            - The file `Hello.java` holds `public class Hello`: a public class must match its file name.
            - Build and run: `javac Hello.java` then `java Hello`. Since Java 11, `java Hello.java` compiles in memory and runs a single file.
            - `jshell` is a REPL: type `2 + 3` and see `5` straight away.
            - Print: `System.out.println(x)` (adds a newline), `System.out.print(x)`, `System.out.printf("%.2f%n", x)`, and `String.format(...)` to build a string.
            - Read input: `Scanner sc = new Scanner(System.in); int n = sc.nextInt();` for small inputs; `BufferedReader` for big ones.
            - **Trap:** after `sc.nextInt()`, a following `sc.nextLine()` returns the rest of the current line, usually an empty string.
        """),
        deep=md("""
            ### Anatomy of the program
            ```java
            public class Hello {
                public static void main(String[] args) {
                    System.out.println("Hello, Java");
                }
            }
            ```

            - `public class Hello`: all code lives in classes. A public class must be in a file of the same name, `Hello.java`.
            - `public static void main(String[] args)`: `public` so the JVM can call it, `static` so it runs without creating an object, `void` because it returns nothing, and `args` holds command-line arguments.
            - `System.out.println`: `System` is a class, `out` is its static `PrintStream` field, `println` prints and adds a line break.

            ### Compiling and running
            ```text
            javac Hello.java      # writes Hello.class
            java Hello            # runs the class (no .class suffix)
            java Hello.java       # Java 11+: compile in memory and run, handy for one file
            ```

            Errors from `javac` are **compile-time** (types, syntax). Exceptions printed with a stack trace when you run are **run-time** errors. Exit status is 0 unless `System.exit(code)` is called or an uncaught exception ends the program (status 1).

            ### jshell
            `jshell` opens an interactive prompt where you can try a line of Java without writing a class:

            ```text
            jshell> "chai".toUpperCase()
            $1 ==> "CHAI"
            jshell> List.of(3, 1, 2).stream().sorted().toList()
            $2 ==> [1, 2, 3]
            ```

            ### Output
            - `println(x)` prints `x` and a line break; `print(x)` doesn't add one.
            - `printf("%s scored %.1f%n", name, score)` formats like C: `%d` integers, `%.2f` two decimals, `%s` strings, `%n` a platform line break.
            - `String.format(...)` (or `"...".formatted(...)` since Java 15) returns the formatted string instead of printing it.
            - For huge outputs, build the text in a `StringBuilder` and print once, or wrap output in a `PrintWriter`.

            ### Input
            `Scanner` is easy to use and slow:

            ```java
            Scanner sc = new Scanner(System.in);
            int age = sc.nextInt();        // input: 21⏎Asha Rao⏎
            String rest = sc.nextLine();   // "" : the rest of the line after 21
            String name = sc.nextLine();   // "Asha Rao"
            ```

            `nextInt()` reads the number but leaves the line break, so the first `nextLine()` returns an empty string. Call `sc.nextLine()` once to skip it. For hundreds of thousands of numbers, `Scanner` can be too slow for online judges; read lines with `BufferedReader` and split them, or use `StreamTokenizer`:

            ```java
            BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
            int n = Integer.parseInt(br.readLine().trim());
            ```

            Use it when: every program and every coding round. Know the main signature by heart, remember the `nextLine` trap, and switch to `BufferedReader` when input is large.
        """),
        interview=[
            card("Why is `main` public, static and void?",
                 "public so the JVM can call it from outside the class, static so it runs without creating an object first, and void because the program's exit status is set with System.exit, not a return value.",
                 twists=["What happens if you write `public void main(String[] args)` without static?",
                         "Can you overload main?"], trap=True),
            card("Why does `nextLine()` return an empty string after `nextInt()`?",
                 "nextInt reads only the digits and leaves the line break in the input; nextLine then reads up to that break, giving \"\". Call nextLine once to consume the leftover line break.",
                 twists=["Input is `5` then `Ravi Kumar`. Write the Scanner calls that read both."]),
            card("Scanner or BufferedReader?",
                 "Scanner is convenient and parses types, but it's slow because of regex-based parsing and a small buffer. BufferedReader reads whole lines fast; you parse them yourself. Use BufferedReader for large inputs.",
                 twists=["Your Java solution gets TLE on 10⁶ numbers but the algorithm is O(n). What do you change?"]),
            card("What does `java Hello.java` do differently from `java Hello`?",
                 "Since Java 11, passing a .java file runs it in source-file mode: the JVM compiles it in memory and runs it without writing a .class file. `java Hello` runs an already compiled class.",
                 twists=["Can source-file mode run a program spread across five files?"]),
        ],
        checks=[
            predict("""
                Scanner sc = new Scanner("21\\nAsha Rao\\n");
                int age = sc.nextInt();
                String name = sc.nextLine();
                System.out.println("[" + name + "]");
                """, ["[]", "[Asha Rao]", "[21]", "[Asha]"], 0,
                    "nextInt leaves the line break; nextLine returns what remains of that line, which is empty."),
            predict("""
                Scanner sc = new Scanner("21\\nAsha Rao\\n");
                int age = sc.nextInt();
                sc.nextLine();
                String name = sc.nextLine();
                System.out.println("[" + name + "]");
                """, ["[Asha Rao]", "[]", "[Asha]", "[21]"], 0,
                    "The extra nextLine consumes the leftover line break, so the next call reads the name."),
            predict("""
                Scanner sc = new Scanner("Asha Rao");
                System.out.println(sc.next());
                """, ["Asha", "Asha Rao", "Rao", "Error: NoSuchElementException"], 0,
                    "next() reads one token, stopping at whitespace."),
            predict("""
                System.out.printf("%.2f|%5d|%s%n", 3.14159, 42, "ok");
                """, ["3.14|   42|ok", "3.14159|42|ok", "3.1|42   |ok", "3.14|42|ok"], 0,
                    "%.2f rounds to two decimals; %5d right-aligns in width 5."),
            predict("""
                System.out.print("a");
                System.out.println("b");
                System.out.print("c");
                """, ["ab\nc", "a\nb\nc", "abc", "a\nbc"], 0,
                    "print adds no line break; println adds one after its text."),
            concept("Your file is `Main.java` and contains `public class App`. What does javac say?",
                    ["An error: a public class must be in a file named after it", "It compiles to App.class",
                     "It compiles to Main.class", "It compiles but java can't run it"], 0,
                    "Public top-level classes must match the file name."),
            concept("What happens if `main` is not static?",
                    ["The JVM can't launch it as the entry point (an error when you run it)", "It works the same",
                     "javac refuses any non-static method", "Java creates an object automatically and calls it"], 0,
                    "The JVM calls main without an instance, so a classic main must be static. (Java 25's instance main methods change this for simple programs.)"),
            review("An AI wrote this to read 10⁶ numbers and it times out on the judge. What's the main issue?", """
                Scanner sc = new Scanner(System.in);
                int n = sc.nextInt();
                long sum = 0;
                for (int i = 0; i < n; i++) sum += sc.nextInt();
                System.out.println(sum);
                """, ["Line 1: Scanner is too slow for 10⁶ tokens; use BufferedReader or StreamTokenizer",
                      "Line 3: sum must be an int", "Line 4: the loop should start at 1", "Nothing is wrong"], 0,
                     "The algorithm is fine; Scanner's parsing overhead is the bottleneck."),
            fill("Fill in so it prints `Total: 7`.", """
                int a = 3, b = 4;
                System.out.println(String.format("Total: %d", ____));
                """, ["a + b", "\"a + b\"", "a, b", "a.b"], 0, "%d needs one integer value: a + b is 7.", expect="Total: 7"),
            scenario("You want to check how `\"chai\".repeat(3)` behaves without writing a class. What's the quickest tool?",
                     ["jshell", "javac with a new project", "javadoc", "jar"], 0, "jshell runs single expressions interactively."),
            order("Put the lines in order: build a greeting with StringBuilder and print `Hi, Ravi!`.", [
                "StringBuilder sb = new StringBuilder();",
                "sb.append(\"Hi, \");",
                "sb.append(\"Ravi\").append('!');",
                "System.out.println(sb);",
            ], "Create the builder, append in order, then print it.", expect="Hi, Ravi!"),
        ],
        hook=hook(
            "`nextInt()` is a postman who takes the letter but leaves the envelope on the mat. The next `nextLine()` picks up that empty envelope first.",
            "After nextInt, call nextLine once before reading a full line.",
        ),
    ),
    topic(
        "java-start-types", "Primitives, variables and type rules", "core", 3, 4, 16,
        covers=[
            "The eight primitive types and their sizes",
            "int overflow wraps silently",
            "Widening and narrowing conversions, casts",
            "char is a 16-bit UTF-16 code unit",
            "var for local type inference",
            "Literals: underscores, the long L suffix, hex and binary",
        ],
        brief=md("""
            - Eight primitives: `byte` (8-bit), `short` (16), `int` (32), `long` (64), `float` (32), `double` (64), `char` (16-bit, unsigned), `boolean`.
            - Sizes are fixed on every platform, unlike C++.
            - `int` overflow **wraps** silently: `Integer.MAX_VALUE + 1` is `Integer.MIN_VALUE`. Use `Math.addExact` to get an exception instead.
            - **Widening** (int → long → double) is automatic; **narrowing** needs a cast and can lose data: `(int) 3.99` is `3`.
            - Integer division truncates: `7 / 2` is `3`. Write `7 / 2.0` or `(double) a / b`.
            - Literals: `1_000_000`, `3_000_000_000L` (needs the `L`), `0xFF`, `0b1010`, `3.5f` for float.
            - `var` (Java 10) infers a local variable's type: `var list = new ArrayList<String>();`.
            - **Trap:** `long ms = 24 * 60 * 60 * 1000 * 1000;` overflows as `int` before it is stored; write `1000L`.
        """),
        deep=md("""
            ### Primitives and their sizes
            Java fixes every primitive's size so programs behave the same everywhere:

            - `byte` 8-bit, -128 to 127
            - `short` 16-bit
            - `int` 32-bit, about ±2.1×10⁹
            - `long` 64-bit, about ±9.2×10¹⁸
            - `float` 32-bit and `double` 64-bit floating point
            - `char` 16-bit unsigned, a UTF-16 code unit
            - `boolean` true or false (not a number: `if (1)` doesn't compile)

            Primitives hold the value directly. Everything else (`String`, arrays, your classes) is a **reference** to an object on the heap.

            ### Overflow
            Unlike C++, overflow is defined: it wraps around.

            ```java
            int big = Integer.MAX_VALUE;   // 2147483647
            big++;                         // -2147483648, no error
            int a = 100_000, b = 100_000;
            long wrong = a * b;            // 1410065408: multiplied as int, then widened
            long right = (long) a * b;     // 10000000000
            ```

            The multiplication's type is decided by the operands, not the variable you store into. `Math.multiplyExact(a, b)` throws `ArithmeticException` on overflow, which is safer for money or ids.

            ### Conversions
            **Widening** goes to a type that holds every value: `byte → short → int → long → float → double` and `char → int`. It happens automatically. **Narrowing** needs a cast and may change the value:

            ```java
            double price = 99.99;
            int rupees = (int) price;      // 99: the fraction is cut, not rounded
            int big = 300;
            byte small = (byte) big;       // 44: only the low 8 bits are kept
            long id = 9_000_000_000L;
            float f = id;                  // allowed, but float keeps only ~7 digits
            ```

            Compound assignment hides a cast: `byte b = 10; b += 5;` compiles, but `b = b + 5;` doesn't, because `b + 5` is an `int`.

            ### Division and remainders
            `7 / 2` is `3`, `-7 / 2` is `-3`, and `-7 % 3` is `-1` (the sign follows the left side). For a real answer convert first: `(double) 7 / 2` is `3.5`. Integer division by zero throws `ArithmeticException`; floating division by zero gives `Infinity` or `NaN`.

            ### char
            A `char` is a 16-bit number. `'a' + 1` is the `int` 98; `(char) ('a' + 1)` is `'b'`. Characters outside the Basic Multilingual Plane, like most emoji, need two `char`s (a surrogate pair), so `"😀".length()` is 2.

            ### Literals
            Underscores make numbers readable: `1_00_000`. An integer literal is an `int` unless it ends in `L`; `3000000000` without `L` doesn't compile. Hex `0x1F`, binary `0b1010`, `3.5f` for a float, and `1e9` is a `double`.

            ### var
            `var` lets the compiler infer a local variable's type from its initialiser. It's still static typing:

            ```java
            var names = new ArrayList<String>();   // ArrayList<String>
            var count = 0;                          // int
            ```

            It only works for local variables with an initialiser, not fields or parameters. Use it when the type is obvious from the right side.

            Use it when: choosing a type for each value. `int` for counts, `long` for sums, ids and timestamps, `double` for measurements, and `BigDecimal` (later) for money.
        """),
        interview=[
            card("What are Java's primitive types?",
                 "byte, short, int, long (8, 16, 32, 64-bit integers), float and double (32 and 64-bit floating point), char (16-bit unsigned UTF-16 unit) and boolean. Everything else is a reference type.",
                 twists=["Is String a primitive?", "What's the size of a boolean?"], trap=True),
            card("What happens on int overflow in Java?",
                 "It wraps around silently, using two's complement; no exception is thrown. Math.addExact and multiplyExact throw ArithmeticException instead.",
                 twists=["`long x = 100000 * 100000;` What does x hold and why?"], trap=True),
            card("Why does `byte b = 10; b = b + 5;` fail but `b += 5;` compile?",
                 "b + 5 is promoted to int, and assigning an int to a byte needs an explicit cast. Compound assignment includes an implicit cast back to the variable's type.",
                 twists=["What does `byte b = 127; b += 1;` leave in b?"], trap=True),
            card("What does `var` do and where can't you use it?",
                 "It infers a local variable's static type from its initialiser. It can't be used for fields, method parameters or return types, or without an initialiser, and `var x = null;` doesn't compile.",
                 twists=["Is `var` dynamic typing like Python?"]),
        ],
        checks=[
            predict("""
                int a = 100_000, b = 100_000;
                long wrong = a * b;
                long right = (long) a * b;
                System.out.println(wrong + " " + right);
                """, ["1410065408 10000000000", "10000000000 10000000000", "Error: ArithmeticException", "-1 10000000000"], 0,
                    "a * b overflows as int before widening; casting one side first makes it long multiplication."),
            predict("""
                System.out.println((int) 3.99 + " " + (int) -3.99);
                """, ["3 -3", "4 -4", "3 -4", "4 -3"], 0, "A cast to int truncates towards zero."),
            predict("""
                byte b = (byte) 300;
                System.out.println(b);
                """, ["44", "300", "127", "Error: CompileError"], 0, "Only the low 8 bits are kept: 300 - 256 = 44."),
            predict("""
                byte b = 127;
                b += 1;
                System.out.println(b);
                """, ["-128", "128", "Error: CompileError", "127"], 0,
                    "Compound assignment casts back to byte, and 128 wraps to -128."),
            predict("""
                char c = 'a';
                System.out.println(c + 1);
                System.out.println((char) (c + 1));
                """, ["98\nb", "b\nb", "a1\nb", "98\n98"], 0, "char + int is an int (98); casting back gives the character 'b'."),
            predict("""
                System.out.println(7 / 2 + " " + -7 / 2 + " " + -7 % 3 + " " + 7 / 2.0);
                """, ["3 -3 -1 3.5", "3 -4 2 3.5", "3.5 -3.5 -1 3.5", "3 -3 1 3.5"], 0,
                    "Integer division truncates towards zero; % takes the left side's sign; a double operand gives 3.5."),
            predict("""
                System.out.println("😀".length());
                """, ["2", "1", "4", "Error: CompileError"], 0, "This emoji is outside the BMP and takes two UTF-16 chars."),
            review("An AI computes milliseconds in a year. Which line is wrong?", """
                long msPerDay = 24 * 60 * 60 * 1000;
                long msPerYear = 365 * 24 * 60 * 60 * 1000;
                System.out.println(msPerYear);
                """, ["Line 2: the product overflows as int before being stored; make one literal long (1000L)",
                      "Line 1: 24 * 60 is too big for int", "Line 3: println can't print long", "Nothing is wrong"], 0,
                     "365 days of ms is about 3.15·10¹⁰, past int's range. All operands are int, so it wraps first."),
            scenario("A billing job adds amounts with `int total` and a customer's yearly total shows as negative. What happened and what's the fix?",
                     ["int overflowed and wrapped; use long (or Math.addExact to fail loudly)", "The JVM has a bug with big numbers",
                      "Negative numbers come from the garbage collector", "Use float to store bigger numbers"], 0,
                     "Silent wraparound is Java's int overflow. float would lose precision; long or BigDecimal are right for money totals."),
            fill("Fill in the literal so it compiles and prints 3000000000.", """
                long big = ____;
                System.out.println(big);
                """, ["3_000_000_000L", "3_000_000_000", "3e9", "(int) 3e9"], 0,
                 "An integer literal is int by default; past int's range it needs the L suffix.", expect="3000000000"),
            concept("What type does `var x = 10 / 4.0;` give x?", ["double", "int", "float", "var"], 0, "A double operand makes the result double (2.5)."),
            order("Put the lines in order so it prints the average `2.5`.", [
                "int total = 10;",
                "int count = 4;",
                "double avg = (double) total / count;",
                "System.out.println(avg);",
            ], "Declare inputs, cast before dividing, then print.", expect="2.5"),
        ],
        hook=hook(
            "An int is an odometer with ten digits: push it past 2,147,483,647 and it flips to the most negative reading without a warning light. Java promises the flip; it just never tells you.",
            "int wraps silently; make one operand long before multiplying big numbers.",
        ),
    ),
    topic(
        "java-start-project", "Packages, project layout and the IDE", "core", 2, 3, 12,
        covers=[
            "Packages and the folder structure they need",
            "Imports, static imports and the default package",
            "The classpath",
            "IntelliJ IDEA and VS Code setups",
            "Running and debugging from the IDE",
            "Reading a stack trace",
        ],
        brief=md("""
            - A **package** groups related classes: `package com.shop.orders;` at the top of a file. The folders must match: `com/shop/orders/Order.java`.
            - Use another package's class with `import java.util.List;` or `import java.util.*;`. `java.lang` (String, Math, System) is imported automatically.
            - `import static java.lang.Math.max;` lets you write `max(a, b)`.
            - The **classpath** tells the JVM where to find `.class` files and jars (`-cp`). Build tools like Maven and Gradle manage it for you.
            - IntelliJ IDEA (Community is free) is the most common Java IDE; VS Code works with the Java extension pack.
            - A **stack trace** lists method calls from the failure point upwards: read the first line for the exception and the first line that names *your* code for the cause.
            - **Trap:** "Could not find or load main class": usually a wrong package/folder pair or a wrong classpath, not a code bug.
        """),
        deep=md("""
            ### Packages
            Packages are Java's namespaces. A class's full name includes its package: `java.util.ArrayList`, `com.shop.orders.Order`. Two classes can share a short name if their packages differ (`java.util.Date` and `java.sql.Date`).

            ```java
            // file: src/main/java/com/shop/orders/Order.java
            package com.shop.orders;

            public class Order {
                private final long id;
                public Order(long id) { this.id = id; }
                public long id() { return id; }
            }
            ```

            The folder path must match the package. Package names are lowercase and usually start with a reversed domain. A file with no `package` line is in the **default package**, fine for experiments and contest code but not for real projects (other packages can't import from it).

            ### Imports
            - `import java.util.List;` imports one class; `import java.util.*;` imports all public classes of that package (not sub-packages).
            - `java.lang` is always imported: `String`, `Math`, `Integer`, `System`.
            - `import static java.lang.Math.*;` lets you call `sqrt(x)` without the class name. Use it sparingly.
            - Imports are a compile-time convenience; they don't load or copy anything.

            ### The classpath
            When the JVM needs `com.shop.orders.Order`, it looks for `com/shop/orders/Order.class` under every directory and jar on the **classpath**:

            ```text
            javac -d out src/com/shop/orders/Order.java src/com/shop/App.java
            java -cp out com.shop.App
            ```

            In real projects Maven or Gradle compile into `target/` or `build/` and put every dependency jar on the classpath for you. (Since Java 9 there's also a module path, covered later.)

            ### The IDE
            IntelliJ IDEA Community Edition is free and the most widely used. It compiles as you type, suggests imports (Alt+Enter), runs a class with the green arrow next to `main`, and debugs with breakpoints. VS Code with the Extension Pack for Java is a lighter option. Learn three debugger moves early: set a breakpoint, step over, and inspect variables.

            ### Reading a stack trace
            ```text
            Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.length()" because "name" is null
                at com.shop.Greeter.greet(Greeter.java:7)
                at com.shop.App.main(App.java:5)
            ```

            The first line says what went wrong (and, since Java 14, the helpful message names the null variable). The next lines are the call chain from the failure point outwards: `greet` at line 7 failed, called from `main` at line 5. In long traces from frameworks, find the first line in your own package. "Caused by:" sections show the original exception that was wrapped.

            ### Common start-up errors
            - `Could not find or load main class com.shop.App`: wrong classpath, or you ran it from the wrong folder, or used `App` instead of the full name.
            - `class X is public, should be declared in a file named X.java`: file and class names differ.
            - `package com.shop does not exist`: the folder layout or the classpath doesn't match the package.

            Use it when: any project bigger than one file. Put code in packages from day one and let the IDE and build tool handle the classpath.
        """),
        interview=[
            card("Why does Java have packages?",
                 "To group related classes, avoid name clashes through fully qualified names, and control access: package-private members are visible only inside the same package.",
                 twists=["What's the access level of a field with no modifier?"]),
            card("Does `import java.util.*;` slow down your program?",
                 "No. Imports only tell the compiler where to look up short names; nothing extra is loaded at run time. A wildcard can cause ambiguity if two packages have the same class name.",
                 twists=["You import java.util.* and java.sql.*, then use Date. What happens?"], trap=True),
            card("What is the classpath?",
                 "The list of directories and jar files where the JVM and compiler look for classes. A class named com.a.B is found as com/a/B.class under one of them.",
                 twists=["'Could not find or load main class'. Name two likely causes."]),
            card("How do you read a stack trace?",
                 "The first line gives the exception type and message; the following lines are the call stack from where it was thrown outwards. Find the first frame in your own code, and look at any 'Caused by' for the root cause.",
                 twists=["The trace has 80 lines of Spring frames. Where do you look first?"]),
        ],
        checks=[
            concept("A file declares `package com.shop.orders;`. Where should it live?", ["com/shop/orders/ under the source root", "Anywhere; packages are labels only",
                                                                                          "In a folder named com.shop.orders", "Next to the JDK"], 0,
                    "The directory structure must mirror the package name."),
            predict("""
                System.out.println(Math.max(3, 9) + Math.abs(-2));
                """, ["11", "9", "Error: CompileError", "7"], 0, "java.lang.Math needs no import: max is 9, abs is 2."),
            predict("""
                List<Integer> nums = new ArrayList<>(List.of(3, 1, 2));
                Collections.sort(nums);
                System.out.println(nums);
                """, ["[1, 2, 3]", "[3, 1, 2]", "Error: CompileError", "123"], 0,
                    "java.util is imported (the wrapper adds it); Collections.sort sorts in place."),
            concept("Which package is imported automatically?", ["java.lang", "java.util", "java.io", "java.math"], 0, "String, Math, System and the wrappers live in java.lang."),
            scenario("You run `java App` and get 'Could not find or load main class App'. App.java starts with `package com.shop;`. What's the fix?",
                     ["Run it by its full name from the classpath root: `java -cp out com.shop.App`", "Rename the class to Main",
                      "Delete the package line and all imports", "Reinstall the JDK"], 0,
                     "A class in a package must be launched with its fully qualified name, from the classpath root."),
            predict("""
                String name = null;
                System.out.println(name.length());
                """, ["Error: NullPointerException", "0", "null", "Error: CompileError"], 0,
                    "Calling a method on null throws NullPointerException at run time."),
            review("An AI says this is the root cause of a crash. Which line actually is?", """
                Exception in thread "main" java.lang.IllegalStateException: report failed
                    at com.shop.Report.build(Report.java:40)
                    at com.shop.App.main(App.java:12)
                Caused by: java.lang.NumberFormatException: For input string: "12a"
                    at java.base/java.lang.Integer.parseInt(Integer.java:661)
                    at com.shop.Report.parseQty(Report.java:55)
                """, ["The 'Caused by' NumberFormatException from parseQty at Report.java:55", "App.java line 12",
                      "Integer.java line 661 is a JDK bug", "IllegalStateException is the root cause"], 0,
                     "The wrapped exception under 'Caused by' is the original failure: \"12a\" isn't a number."),
            concept("What does `import static java.lang.Math.sqrt;` let you write?", ["sqrt(x)", "Math.sqrt(x) only", "import sqrt", "java.sqrt(x)"], 0,
                    "A static import brings a static member's simple name into scope."),
            fill("Fill in so it prints `2.0`.", """
                System.out.println(____(4.0));
                """, ["Math.sqrt", "sqrt", "java.sqrt", "Math.pow"], 0,
                 "Without a static import, call the static method through its class.", expect="2.0"),
            scenario("Your project has `java.util.Date` and `java.sql.Date` both imported with wildcards, and `Date d` won't compile. What do you do?",
                     ["Import the one you need explicitly, or write the fully qualified name", "Rename your variable",
                      "Remove all imports", "Use var instead of Date"], 0,
                     "Two wildcard imports with the same simple name are ambiguous; a single-type import or the full name resolves it."),
            order("Put the lines in order to print the sum of 1..4 (`10`).", [
                "int sum = 0;",
                "for (int i = 1; i <= 4; i++) {",
                "    sum += i;",
                "}",
                "System.out.println(sum);",
            ], "Initialise, loop, close the loop, then print.", expect="10"),
        ],
        hook=hook(
            "Packages are a city's addresses: many houses are called 'Rose Villa', but only one is at com/shop/orders/RoseVilla. The classpath is the list of cities the postman is allowed to search.",
            "Folders must match packages, and you launch a class by its full name.",
        ),
    ),
]
