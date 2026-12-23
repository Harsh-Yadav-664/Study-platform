from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 8,
    "id": "java-jvm",
    "title": "The JVM inside",
    "goal": "Explain class loading, memory areas, JIT and garbage collection like a senior engineer.",
}

TOPICS = [
    topic(
        "java-jvm-memory", "JVM memory areas", "interview", 3, 5, 28,
        covers=[
            "Heap, thread stacks, metaspace and code cache (plus the PC register and native stacks)",
            "What lives where: objects and arrays on the heap, locals and references in stack frames, class metadata in metaspace",
            "StackOverflowError vs OutOfMemoryError, and why both are Errors",
            "-Xms, -Xmx, -Xss, -XX:MaxMetaspaceSize and other key flags",
            "Object header (mark word + class pointer), alignment, and compressed oops",
            "Escape analysis: scalar replacement and lock elision instead of true stack allocation",
        ],
        brief=md("""
            - **Heap**: every object and array, shared by all threads, cleaned by the GC. `-Xms` start, `-Xmx` max.
            - **Thread stack**: one per thread, one **frame** per method call holding local variables, references and an operand stack. Sized with `-Xss`.
            - **Metaspace** (Java 8+, native memory, replaced PermGen): class metadata, method bytecode. Capped by `-XX:MaxMetaspaceSize`.
            - **Code cache**: native code written by the JIT.
            - A local `Order o = new Order()` puts the reference `o` on the stack and the `Order` object on the heap.
            - Too-deep recursion throws **StackOverflowError**; a full heap or metaspace throws **OutOfMemoryError**. Both extend `Error`, so `catch (Exception e)` misses them.
            - 64-bit HotSpot: 12-byte object header, padded to 8 bytes, so `new Object()` takes 16 bytes.
            - **Compressed oops** keep references at 4 bytes for heaps under about 32 GB.
            - **Trap:** "Primitives live on the stack." Only *local* primitives do; an `int` field lives inside its object on the heap.
        """),
        deep=md("""
            ### The runtime data areas
            | Area | One per | Holds | Error when full |
            |---|---|---|---|
            | Heap | JVM | objects, arrays, the String pool | `OutOfMemoryError: Java heap space` |
            | Stack | thread | frames: locals, references, operand stack | `StackOverflowError` |
            | Metaspace | JVM | class metadata, method bytecode, constant pools | `OutOfMemoryError: Metaspace` |
            | Code cache | JVM | JIT-compiled native code | JIT stops compiling (a warning) |
            | PC register, native stack | thread | current instruction, JNI frames | |

            Static fields belong to the class, but in HotSpot (Java 8+) their values are stored with the `Class` object on the heap; only the class's *description* sits in metaspace. Since Java 7 the String pool is on the heap too.

            ### What lives where
            ```java
            void checkout(int qty) {              // qty: in this frame
                Cart cart = new Cart();           // reference in frame, Cart object on heap
                cart.items = new ArrayList<>();   // field inside the Cart; the list on heap
                long total = cart.total();        // new frame for total(), popped on return
            }
            ```

            When `checkout` returns, its frame is gone. The `Cart` stays on the heap until the GC finds nothing points to it. Java passes everything by value: a method gets a copy of the reference, so it can change the object but not the caller's variable.

            ### Two different failures
            - **StackOverflowError**: the thread's stack has no room for another frame, almost always unbounded or very deep recursion. Default stack is about 1 MB on 64-bit Linux; `-Xss` changes it for new threads.
            - **OutOfMemoryError**: an allocation can't be satisfied. The message tells you which area: `Java heap space`, `GC overhead limit exceeded`, `Metaspace`, `unable to create native thread`, `Direct buffer memory`, `Requested array size exceeds VM limit`.

            Both extend `VirtualMachineError`, which extends `Error`. After one of them the JVM may be in a bad state, so log it and let the process restart instead of catching and carrying on.

            ### Flags you should know
            | Flag | Meaning |
            |---|---|
            | `-Xms2g` / `-Xmx2g` | initial / maximum heap |
            | `-Xss512k` | stack size per thread |
            | `-XX:MaxMetaspaceSize=256m` | cap metaspace (unlimited by default) |
            | `-XX:MaxRAMPercentage=75` | max heap as a share of RAM or container limit |
            | `-XX:+HeapDumpOnOutOfMemoryError` | write a heap dump when OOM happens |
            | `-XX:ReservedCodeCacheSize=256m` | code cache size |

            ### The object header and compressed oops
            Every heap object starts with a **mark word** (8 bytes: identity hash, lock state, GC age) and a **class pointer** (4 bytes when compressed). Then come the fields, and the total is rounded up to a multiple of 8. So `new Object()` is 16 bytes and an `Integer` is also 16 bytes (12 header + 4 value) for a 4-byte number, which is why `List<Integer>` costs about four to five times an `int[]`. Java 24 added an experimental option for 8-byte **compact object headers**.

            **Compressed oops** store a reference as a 32-bit offset scaled by 8, which addresses 32 GB. Above roughly 32 GB the JVM switches to 64-bit references and every reference doubles in size, so a 31 GB heap can hold more data than a 34 GB one. Keep `-Xmx` below about 31 GB unless you need far more.

            ### Escape analysis
            The C2 JIT checks whether an object **escapes** the method (is stored in a field, returned or passed somewhere it might be kept). If it doesn't, HotSpot doesn't allocate it at all: **scalar replacement** turns its fields into local values in registers. It can also drop locks on objects no other thread can see (**lock elision**). HotSpot doesn't put whole objects on the stack; scalar replacement gives the same benefit.

            ```java
            int distance(int x, int y) {
                Point p = new Point(x, y);   // never escapes: often no heap allocation once JIT-compiled
                return Math.abs(p.x()) + Math.abs(p.y());
            }
            ```

            Use it when: sizing a service's memory, reading an OOM message, explaining why a recursive solution crashed on a deep input, or estimating how much heap a million boxed objects will take.
        """),
        interview=[
            card("Walk me through where `Order o = new Order(5);` puts things in memory.",
                 "The reference `o` lives in the current method's stack frame. The `Order` object, including its `int` field holding 5, lives on the heap. The `Order` class's metadata (methods, field layout) is in metaspace.",
                 twists=["If `Order` has a `static int count`, where is that value in HotSpot 21?",
                         "Is it true that primitives always live on the stack?"], trap=True),
            card("What's the difference between StackOverflowError and OutOfMemoryError?",
                 "StackOverflowError means one thread ran out of stack, usually from deep or infinite recursion. OutOfMemoryError means an allocation failed in the heap, metaspace, direct memory or when creating a native thread. Both are Errors, not Exceptions.",
                 twists=["Will `catch (Exception e)` catch either of them?", "Can you get an OutOfMemoryError while the heap is half empty?"]),
            card("What replaced PermGen in Java 8 and why does it matter?",
                 "Metaspace, which lives in native memory and grows as needed instead of having a small fixed size. You see fewer `PermGen space` errors, but a class-loader leak can now eat native memory without limit unless you set `-XX:MaxMetaspaceSize`.",
                 twists=["Your service hits `OutOfMemoryError: Metaspace` after every hot redeploy. What's leaking?"]),
            card("What are compressed oops and why do people keep the heap below 32 GB?",
                 "With compressed oops, references are 32-bit offsets scaled by 8, enough to address about 32 GB. Past that the JVM must use 64-bit references, so every reference doubles and a slightly bigger heap can hold less data.",
                 twists=["Why might a 31 GB heap fit more objects than a 34 GB heap?"], trap=True),
            card("Does Java allocate objects on the stack?",
                 "Not as such. HotSpot's C2 uses escape analysis; when an object never escapes a method it is scalar-replaced, so its fields live in registers or the frame and no heap allocation happens. The language itself has no stack allocation.",
                 twists=["What makes an object 'escape'?", "Why does a tiny `Point` in a hot loop often cost nothing after warm-up?"]),
            card("How big is an `Integer` object, and what does that mean for `List<Integer>`?",
                 "On 64-bit HotSpot with compressed pointers, 16 bytes: a 12-byte header plus the 4-byte value, already a multiple of 8. A `List<Integer>` also stores a 4-byte reference per element, so it uses about 20 bytes per number against 4 for an `int[]`.",
                 twists=["How would you store 10 million scores in memory cheaply?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    static int depth = 0;
                    static void dive() { depth++; dive(); }
                    public static void main(String[] args) {
                        try {
                            dive();
                        } catch (StackOverflowError e) {
                            System.out.println("caught, deep: " + (depth > 1000));
                        }
                    }
                }
                """, ["caught, deep: true", "caught, deep: false", "Error: StackOverflowError", "Error: OutOfMemoryError"], 0,
                    "The recursion has no base case, so the stack fills after thousands of frames and StackOverflowError is thrown. It's caught by name, so the message prints."),
            predict("""
                public class Main {
                    static int f(int n) { return f(n + 1) + 1; }
                    public static void main(String[] args) {
                        try {
                            f(0);
                        } catch (Exception e) {
                            System.out.println("handled");
                        }
                        System.out.println("done");
                    }
                }
                """, ["Error: StackOverflowError", "handled\ndone", "done", "Error: CompileError"], 0,
                    "StackOverflowError is an Error, not an Exception, so the catch block doesn't match and the program dies."),
            predict("""
                try {
                    int[] huge = new int[Integer.MAX_VALUE];
                } catch (OutOfMemoryError e) {
                    System.out.println(e.getMessage());
                }
                """, ["Requested array size exceeds VM limit", "Java heap space", "Error: NegativeArraySizeException", "GC overhead limit exceeded"], 0,
                    "HotSpot refuses arrays this long whatever the heap size, and the OOM message says so. This is one OOM that a bigger -Xmx can't fix."),
            predict("""
                public class Main {
                    static void change(int[] arr, int n) {
                        arr[0] = 99;
                        n = 99;
                        arr = new int[]{-1};
                    }
                    public static void main(String[] args) {
                        int[] a = {1, 2};
                        int n = 1;
                        change(a, n);
                        System.out.println(a[0] + " " + n);
                    }
                }
                """, ["99 1", "-1 1", "99 99", "1 1"], 0,
                    "The method gets copies of the reference and the int. Writing through the reference changes the shared array on the heap; reassigning the copies changes nothing for the caller."),
            concept("In Java 21 on HotSpot, where is the metadata of a loaded class (its methods and field layout) kept?",
                    ["Metaspace, in native memory", "The heap's old generation", "PermGen", "The thread stack of the thread that loaded it"], 0,
                    "PermGen was removed in Java 8. Class metadata moved to metaspace, which is native memory outside the Java heap."),
            concept("A team raises -Xmx from 31 GB to 34 GB and finds they can cache fewer objects. Why?",
                    ["Above about 32 GB compressed oops turn off, so every reference grows from 4 to 8 bytes",
                     "The GC reserves the extra 3 GB for itself", "Heaps over 32 GB must use ZGC", "Metaspace grows with the heap"], 0,
                    "Compressed oops address about 32 GB. Past that, references and class pointers get bigger, eating the extra space."),
            concept("What does HotSpot's escape analysis usually do with an object that never leaves a hot method?",
                    ["Scalar-replaces it: its fields become locals, so no heap allocation happens", "Allocates it in metaspace",
                     "Makes it immortal so the GC skips it", "Moves it to the old generation at once"], 0,
                    "HotSpot doesn't stack-allocate whole objects; it removes the allocation and keeps the fields in registers or the frame."),
            review("An AI wrote this to count nodes in a singly linked list of up to 2 million orders. What's the real problem?", """
                int size(Node n) {
                    if (n == null) return 0;
                    return 1 + size(n.next);
                }
                """, ["Line 3: one stack frame per node, so a long list throws StackOverflowError; loop instead",
                      "Line 2: null check should be n.next == null", "Line 3: it counts one node too many", "Nothing is wrong"], 0,
                   "Java doesn't eliminate tail calls, and this isn't even a tail call. Two million frames won't fit in a default stack; an iterative loop uses constant stack."),
            review("An AI wrote this container setup for a Spring Boot service. What will go wrong?", """
                # Kubernetes: memory limit 4Gi
                java -Xms4g -Xmx4g -jar orders.jar
                """, ["The heap alone takes the whole limit; metaspace, thread stacks, code cache and direct buffers push the process over and it gets OOM-killed",
                      "-Xms and -Xmx must differ", "Spring Boot ignores -Xmx", "Nothing is wrong"], 0,
                   "The JVM's footprint is heap plus non-heap memory. Leave headroom: for example -XX:MaxRAMPercentage=75 or an -Xmx well under the limit."),
            scenario("A ticket-booking service creates a new platform thread per request. During a sale it dies with `OutOfMemoryError: unable to create native thread`, though heap use is 40%. What's going on?",
                     ["Each platform thread needs its own native stack; the OS or container ran out of threads or memory for them. Use a bounded pool or virtual threads",
                      "The heap is too small; raise -Xmx", "Metaspace is full of thread classes", "The GC is too slow; switch to ZGC"], 0,
                     "Thread stacks live outside the heap. This OOM is about native resources, so a bigger heap can make it worse."),
            fill("Fill in the flag so the service's heap can grow to at most 2 GB.", """
                java ____ -jar payments.jar
                """, ["-Xmx2g", "-Xms2g", "-Xss2g", "-XX:MaxMetaspaceSize=2g"], 0,
                 "-Xmx sets the maximum heap. -Xms is the starting size, -Xss is per-thread stack, and MaxMetaspaceSize caps class metadata."),
            order("Put the lines in order so it prints `chai garam / coffee`.", [
                "StringBuilder a = new StringBuilder(\"chai\");",
                "StringBuilder b = a;",
                "a.append(\" garam\");",
                "a = new StringBuilder(\"coffee\");",
                "System.out.println(b + \" / \" + a);",
            ], "b and a point to the same heap object until a is reassigned, so the append must happen before the reassignment.",
                expect="chai garam / coffee"),
        ],
        hook=hook(
            "Think of the JVM as a restaurant. The heap is the shared dining hall where every dish (object) sits, the stack is each waiter's notepad of current orders, metaspace is the menu book, and the code cache is the chef's memorised fast recipes.",
            "Objects on the heap, frames on the stack, classes in metaspace.",
        ),
        docs="https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html#jvms-2.5",
    ),
    topic(
        "java-jvm-classloading", "Class loading and initialisation", "interview", 2, 5, 26,
        covers=[
            "Loading, linking (verify, prepare, resolve) and initialisation, and what triggers initialisation",
            "The class loader hierarchy (bootstrap, platform, application) and parent-first delegation",
            "Static initialiser order: textual order, parent before child, then instance initialisers and constructors",
            "ClassNotFoundException vs NoClassDefFoundError (and ExceptionInInitializerError)",
            "Lazy holder singleton and why it is thread-safe",
            "Modules (JPMS) at a glance: module-info, requires, exports",
        ],
        brief=md("""
            - Phases: **loading** (find bytes, make a `Class`), **linking** (verify, set statics to defaults, resolve) and **initialisation** (run static initialisers, `<clinit>`).
            - Initialisation is lazy: it happens on first `new`, static method call, or read of a non-constant static field. A `static final int MAX = 10` constant does not trigger it.
            - Loaders: **bootstrap** (core `java.base`, shown as `null`), **platform**, **application**. Each asks its parent first (**delegation**).
            - Order: parent statics, child statics, then per object: parent instance blocks and constructor, child instance blocks and constructor. Static parts run once.
            - **ClassNotFoundException** (checked): loading by name (`Class.forName`) found nothing. **NoClassDefFoundError**: present at compile time, but can't be loaded or initialised now.
            - The **lazy holder** idiom gives a thread-safe lazy singleton with no locks.
            - **Trap:** a class's identity is its name plus its loader. The same class loaded by two loaders gives `ClassCastException: Foo cannot be cast to Foo`.
        """),
        deep=md("""
            ### Three phases
            1. **Loading**: a class loader finds the bytes (a jar, a directory, the network, generated code) and creates a `Class` object.
            2. **Linking**: **verification** checks the bytecode can't break the JVM (stack heights, types, no jumps into the middle of instructions); **preparation** allocates static fields and sets them to `0`, `false` or `null`; **resolution** turns symbolic names into direct references, usually lazily.
            3. **Initialisation**: the JVM runs `<clinit>`, which is every static field initialiser and `static {}` block in source order. The JVM holds a lock while doing this, so it runs exactly once even with many threads.

            A class is initialised on first: `new`, call of a static method, read or write of a static field that isn't a compile-time constant, `Class.forName(name)`, initialisation of a subclass, or being the main class. These do **not** initialise it: reading a `static final` constant (javac copies the value into the caller), creating an array `new Config[10]`, `ClassLoader.loadClass`, or reading a parent's static field through a subclass name (only the parent is initialised).

            ```java
            class Config {
                static final int MAX = 10;          // constant: inlined at compile time
                static String name = "irctc";       // needs <clinit>
                static { System.out.println("Config init"); }
            }
            System.out.println(Config.MAX);   // 10, no init yet
            System.out.println(Config.name);  // "Config init", then irctc
            ```

            ### The loader hierarchy
            | Loader | Loads | `getClassLoader()` |
            |---|---|---|
            | Bootstrap | `java.base` and other core modules | `null` |
            | Platform | other JDK modules (`java.sql`, ...) | `platform` |
            | Application (system) | your classpath and module path | `app` |

            Before loading a class itself, a loader asks its parent. That's why your own `java.lang.String` can never replace the real one, and why every part of the program sees the same core classes. Servers like Tomcat deliberately break this for web apps (child-first) so each app can bring its own library versions; plugin systems and hot-reload tools create their own loaders too.

            ### Initialisation order with inheritance
            ```java
            class Parent { static { p("Ps"); } { p("Pi"); } Parent() { p("Pc"); } }
            class Child extends Parent { static { p("Cs"); } { p("Ci"); } Child() { p("Cc"); } }
            new Child();  // Ps Cs Pi Pc Ci Cc
            new Child();  // Pi Pc Ci Cc   (statics never run again)
            ```

            Inside one class, static field initialisers and static blocks run top to bottom. A static block that reads a field declared further down sees its default value.

            ### The two "class not found" problems
            - **ClassNotFoundException** (checked): you asked for a class by its *name* at run time (`Class.forName`, `loadClass`, a JDBC driver, a framework reading config) and no loader found it. Fix the name or the classpath.
            - **NoClassDefFoundError** (an `Error`): the code was compiled against the class, but at run time the JVM can't define it: the jar is missing from the deployed classpath, or the class's static initialiser failed earlier. The first failure is thrown as **ExceptionInInitializerError**; every later use of that class gets `NoClassDefFoundError: Could not initialize class ...`. Always scroll up the log to find the first error.

            ### Lazy holder singleton
            ```java
            final class Registry {
                private Registry() { }
                private static class Holder { static final Registry INSTANCE = new Registry(); }
                static Registry get() { return Holder.INSTANCE; }
            }
            ```

            `Holder` isn't initialised until `get()` first touches it, and the JVM's initialisation lock makes the creation thread-safe. No `synchronized`, no `volatile`. An `enum` with one constant is the other safe singleton and also survives serialisation.

            ### Modules (JPMS), Java 9+
            A `module-info.java` names a module, what it **requires** and which packages it **exports**. Packages that aren't exported are hidden even if their classes are `public`, and deep reflection into them needs `opens`. The JDK itself is split into modules, which allows `jlink` to build a small custom runtime. Most application code still runs on the classpath (the "unnamed module"), but you see JPMS in errors like `module java.base does not "opens java.lang" to unnamed module`.

            Use it when: debugging "class not found" in a deployment, ordering static setup, writing a singleton, or explaining why a plugin's class can't be cast to your interface.
        """),
        interview=[
            card("What happens between `javac` producing `Order.class` and your first `new Order()`?",
                 "The class loader loads the bytes into a `Class`, linking verifies the bytecode, prepares static fields with default values and resolves references, and then initialisation runs the static initialisers once. Only then is the object allocated and its constructor run.",
                 twists=["Which of these phases sets a `static int count = 5` to 5, and which sets it to 0 first?"]),
            card("ClassNotFoundException vs NoClassDefFoundError?",
                 "ClassNotFoundException is a checked exception from loading a class by name at run time when it isn't on the classpath. NoClassDefFoundError is an Error: the class existed at compile time but can't be defined now, because a jar is missing or its static initialiser failed earlier.",
                 twists=["A log shows `NoClassDefFoundError: Could not initialize class PaymentConfig`, but the jar is definitely there. What do you look for?"], trap=True),
            card("Explain parent-first delegation and why it exists.",
                 "A loader asks its parent to load a class before trying itself, all the way up to the bootstrap loader. Core classes therefore always come from the JDK, can't be spoofed by a jar, and are the same `Class` for everyone.",
                 twists=["Why does Tomcat load web-app classes child-first?", "Can you put your own `java.lang.String` on the classpath and have it used?"]),
            card("Give the output order of static blocks, instance blocks and constructors for `new Child()` where Child extends Parent.",
                 "Parent static, Child static (only the first time the classes are initialised), then Parent instance initialisers, Parent constructor, Child instance initialisers, Child constructor.",
                 twists=["What prints the second time you call `new Child()`?"]),
            card("Why is the lazy holder singleton thread-safe without synchronisation?",
                 "The nested Holder class is initialised only when `get()` first reads its field, and the JVM guarantees class initialisation runs once under a lock, with the result visible to every thread afterwards.",
                 twists=["What's the other singleton form that also survives serialisation and reflection?"]),
            card("Two jars contain the same class `com.shop.Plugin`, loaded by two different class loaders. Are the classes equal?",
                 "No. A class is identified by its name and its defining loader, so they are different classes; casting one's object to the other gives `ClassCastException: com.shop.Plugin cannot be cast to com.shop.Plugin`.",
                 twists=["How does a plugin system share an interface between host and plugins?"], trap=True),
        ],
        checks=[
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        new Child();
                    }
                }
                class Parent {
                    static { System.out.print("Ps "); }
                    { System.out.print("Pi "); }
                    Parent() { System.out.print("Pc "); }
                }
                class Child extends Parent {
                    static { System.out.print("Cs "); }
                    { System.out.print("Ci "); }
                    Child() { System.out.print("Cc"); }
                }
                """, ["Ps Cs Pi Pc Ci Cc", "Ps Pi Pc Cs Ci Cc", "Cs Ps Pi Pc Ci Cc", "Ps Cs Ci Cc Pi Pc"], 0,
                    "Both classes are initialised first, parent before child. Then the object is built from the top: parent's instance block and constructor, then the child's."),
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        System.out.println(Config.MAX);
                        System.out.println(Config.name);
                    }
                }
                class Config {
                    static final int MAX = 10;
                    static String name = "irctc";
                    static { System.out.println("Config init"); }
                }
                """, ["10\nConfig init\nirctc", "Config init\n10\nirctc", "10\nirctc", "Config init\n10\nConfig init\nirctc"], 0,
                    "`MAX` is a compile-time constant, so javac copies 10 into `main` and Config isn't touched. Reading `name` needs the class, so it is initialised then."),
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        Sub[] batch = new Sub[3];
                        System.out.println(batch.length);
                        System.out.println(Sub.rate);
                    }
                }
                class Base {
                    static int rate = 5;
                    static { System.out.println("Base init"); }
                }
                class Sub extends Base {
                    static { System.out.println("Sub init"); }
                }
                """, ["3\nBase init\n5", "Base init\nSub init\n3\n5", "3\nBase init\nSub init\n5", "Sub init\n3\nBase init\n5"], 0,
                    "Creating an array of Sub initialises nothing. `Sub.rate` is really `Base.rate`, so only Base is initialised; Sub's static block never runs."),
            predict("""
                public class Main {
                    static int a = init("a");
                    static { System.out.println("block"); }
                    static int b = init("b");
                    static int init(String n) { System.out.println(n); return 1; }
                    public static void main(String[] args) {
                        System.out.println("main");
                    }
                }
                """, ["a\nblock\nb\nmain", "block\na\nb\nmain", "main\na\nblock\nb", "a\nb\nblock\nmain"], 0,
                    "Static initialisers and static blocks run in source order, all before `main` because Main is initialised to run it."),
            predict("""
                public class Main {
                    static class Fees {
                        static int perTicket = 100 / Integer.parseInt("0");
                        static int get() { return perTicket; }
                    }
                    public static void main(String[] args) {
                        for (int i = 0; i < 2; i++) {
                            try {
                                Fees.get();
                            } catch (Throwable t) {
                                System.out.println(t.getClass().getSimpleName());
                            }
                        }
                    }
                }
                """, ["ExceptionInInitializerError\nNoClassDefFoundError", "ArithmeticException\nArithmeticException",
                      "ExceptionInInitializerError\nExceptionInInitializerError", "ArithmeticException\nNoClassDefFoundError"], 0,
                    "The first use runs the static initialiser, which throws, wrapped as ExceptionInInitializerError. The class is now marked failed, so the second use gets NoClassDefFoundError."),
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        System.out.println("start");
                        Registry.hello();
                        System.out.println(Registry.get().name);
                    }
                }
                class Registry {
                    final String name = "upi";
                    private Registry() { System.out.println("built"); }
                    static void hello() { System.out.println("hello"); }
                    private static class Holder { static final Registry INSTANCE = new Registry(); }
                    static Registry get() { return Holder.INSTANCE; }
                }
                """, ["start\nhello\nbuilt\nupi", "built\nstart\nhello\nupi", "start\nbuilt\nhello\nupi", "start\nhello\nupi"], 0,
                    "Calling `hello()` initialises Registry but not its nested Holder. The instance is built only when `get()` reads `Holder.INSTANCE`."),
            predict("""
                System.out.println(String.class.getClassLoader());
                System.out.println(ClassLoader.getSystemClassLoader().getName());
                System.out.println(ClassLoader.getSystemClassLoader().getParent().getName());
                """, ["null\napp\nplatform", "bootstrap\napp\nplatform", "null\nsystem\nbootstrap", "app\napp\nplatform"], 0,
                    "Core classes come from the bootstrap loader, which Java shows as null. The application loader is named `app` and its parent is the `platform` loader."),
            concept("Which of these does NOT trigger initialisation of class `Tariff`?",
                    ["Reading `Tariff.GST_PERCENT`, declared `static final int GST_PERCENT = 18`", "Calling `Tariff.compute()`, a static method",
                     "`new Tariff()`", "`Class.forName(\"Tariff\")`"], 0,
                    "A static final primitive or String initialised with a constant is inlined by javac, so the class isn't needed at run time. The others all initialise it."),
            review("An AI wrote this lazy singleton for a shared rate-limiter. What's the problem?", """
                class RateLimiter {
                    private static RateLimiter instance;
                    static RateLimiter get() {
                        if (instance == null) instance = new RateLimiter();
                        return instance;
                    }
                }
                """, ["Line 4: two threads can both see null and create two instances; use a lazy holder or enum",
                      "Line 2: the field must be final", "Line 3: static methods can't return instances", "Nothing is wrong"], 0,
                   "Check-then-act on a shared field isn't atomic, and without `volatile` other threads may not even see the write. A holder class gets laziness and safety from class initialisation."),
            scenario("A service runs fine locally, but in production every request fails with `NoClassDefFoundError: Could not initialize class com.shop.TaxRules`. The jar is in the image. What do you check first?",
                     ["Earlier in the log for the first ExceptionInInitializerError: TaxRules's static initialiser threw, perhaps reading a missing env var or file",
                      "Add the jar to the classpath again", "Increase -Xmx", "Catch NoClassDefFoundError and retry"], 0,
                     "\"Could not initialize class\" means the class was found but its <clinit> failed once. The real cause is the first error, logged when the class was first used."),
            fill("Fill in the exception type so this prints `missing: com.shop.Missing`.", """
                try {
                    Class.forName("com.shop.Missing");
                } catch (____ e) {
                    System.out.println("missing: " + e.getMessage());
                }
                """, ["ClassNotFoundException", "NoClassDefFoundError", "ClassCastException"], 0,
                 "Loading by name throws the checked ClassNotFoundException, whose message is the class name. The other types don't match, so the exception escapes.",
                 expect="missing: com.shop.Missing"),
            order("Put the phases a class goes through in order, from bytes on disk to ready to use.", [
                "Loading: a class loader reads the bytes and creates the Class object",
                "Verification: the bytecode is checked for safety",
                "Preparation: static fields are set to default values",
                "Resolution: symbolic references become direct ones",
                "Initialisation: static initialisers run once",
            ], "Loading comes first, then the three linking steps (verify, prepare, resolve), and initialisation last. Resolution is often lazy, but it is still part of linking."),
        ],
        hook=hook(
            "Class loading is like joining a new company. HR first checks your documents exist (loading), then verifies them and gives you an empty desk (linking), and only on your first real day do you set up your desk (initialisation). HR always asks head office first whether you're already on the rolls (delegation).",
            "Load, link, initialise; parent loader first, statics once, in order.",
        ),
        docs="https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-5.html",
    ),
    topic(
        "java-jvm-gc", "Garbage collection", "interview", 3, 6, 32,
        covers=[
            "Reachability and GC roots: live means reachable from a root, so cycles are collected",
            "Generational hypothesis: young generation (Eden, survivors) and old generation, minor vs full collections",
            "Collectors: G1 (default), ZGC (generational in 21+), Shenandoah, Parallel, Serial, Epsilon",
            "Stop-the-world pauses, safepoints and the three tuning goals: latency, throughput, footprint",
            "Reading unified GC logs (-Xlog:gc*)",
            "Strong, soft, weak and phantom references; why finalize is deprecated and Cleaner replaces it",
        ],
        brief=md("""
            - An object is **live** if a chain of references reaches it from a **GC root**: a local variable in an active frame, a static field, an active thread, a JNI reference. Everything else is garbage, including cycles.
            - **Generational hypothesis**: most objects die young. New objects go to **Eden**; survivors move between **survivor spaces** and are **promoted** to the **old generation** after a few collections.
            - Java 21 default: **G1** (region-based, pause target 200 ms). **ZGC**: sub-millisecond pauses on huge heaps. **Parallel**: best throughput for batch jobs. **Shenandoah**: low pause, in many OpenJDK builds.
            - Some work stops all application threads (**stop-the-world**). You tune for **latency**, **throughput** or **footprint**, never all three.
            - Read logs with `-Xlog:gc*:file=gc.log`.
            - **Weak** references don't keep objects alive; **soft** ones go when memory is short; **phantom** ones tell you after an object is gone.
            - **Trap:** `System.gc()` is only a hint, and `finalize()` is deprecated: never rely on either to free resources.
        """),
        deep=md("""
            ### What "garbage" means
            The collector starts from **GC roots** (locals and parameters in every live frame, static fields of loaded classes, live threads, JNI handles, monitors in use) and marks everything it can reach. What it can't reach is garbage. So two objects that point only at each other are collected; there is no reference counting in the JVM.

            ### Generations
            Most objects (request DTOs, iterators, temporary strings) die within milliseconds. Collectors exploit this:
            - **Young generation**: **Eden** plus two **survivor** spaces. Allocation is a pointer bump in a thread-local buffer (TLAB), so `new` is very cheap. A **minor** (young) collection copies the few live objects out of Eden and frees the rest in one go; its cost depends on what *survives*, not on how much was allocated.
            - **Old generation**: objects that survived several young collections (tracked by an age in the header) are **promoted**. Caches, sessions and long-lived maps end up here, and collecting it is more expensive.
            - A **full GC** collects and compacts the whole heap in one long pause. Seeing frequent full GCs usually means the heap is too small or something is leaking.

            ### The collectors
            | Collector | Flag | Strength | Typical pause |
            |---|---|---|---|
            | G1 (default) | `-XX:+UseG1GC` | balanced; splits heap into regions and collects the most garbage-filled ones first | tens of ms, target `-XX:MaxGCPauseMillis=200` |
            | ZGC | `-XX:+UseZGC` | concurrent compaction, heaps up to 16 TB | under 1 ms |
            | Shenandoah | `-XX:+UseShenandoahGC` | concurrent compaction (Red Hat, not in Oracle JDK) | a few ms |
            | Parallel | `-XX:+UseParallelGC` | maximum throughput, many threads, long pauses | 100s of ms |
            | Serial | `-XX:+UseSerialGC` | tiny heaps, one CPU | varies |
            | Epsilon | `-XX:+UseEpsilonGC` (experimental) | allocates, never collects; for tests | none |

            Java 21 added **generational ZGC** (`-XX:+UseZGC -XX:+ZGenerational`); from Java 23 it is the default ZGC mode and Java 24 removed the old non-generational mode. On a machine the JVM thinks is small (under 2 CPUs or under about 1.8 GB), it quietly picks Serial instead of G1.

            ### Pauses and goals
            Threads stop at **safepoints** for phases that need a consistent picture of the heap. G1 pauses to evacuate regions; ZGC and Shenandoah do marking and moving concurrently and pause only briefly. The trade-off:
            - **Latency** (trading, payments API p99): ZGC or Shenandoah.
            - **Throughput** (nightly batch, Spark job): Parallel.
            - **Footprint** (small containers): Serial or a small G1 heap.
            Concurrent collectors cost some CPU and memory headroom to get their short pauses.

            ### Reading a GC log
            ```text
            [12.481s][info][gc] GC(42) Pause Young (Normal) (G1 Evacuation Pause) 900M->300M(2048M) 11.2ms
            [95.302s][info][gc] GC(97) Pause Full (G1 Compaction Pause) 2040M->1980M(2048M) 1843.5ms
            ```

            Line 1: the 42nd collection, a young pause; heap use went from 900 MB to 300 MB in a 2048 MB heap; it took 11.2 ms. Healthy. Line 2: a full GC freed almost nothing after nearly two seconds, so the live set is close to the heap size: either the heap is too small or memory is leaking. Tools like GCeasy or JDK Mission Control chart these logs.

            ### Reference types
            ```java
            Object o = new Object();
            var weak = new java.lang.ref.WeakReference<>(o);
            var phantom = new java.lang.ref.PhantomReference<>(o, new java.lang.ref.ReferenceQueue<>());
            System.out.println(weak.get() == o);      // true while o is strongly reachable
            System.out.println(phantom.get());        // always null
            ```

            - **Strong**: a normal reference; keeps the object alive.
            - **Soft**: cleared only when the JVM is short of memory. Tempting for caches, but it gives you no control over eviction; a bounded cache (size or time limit) is usually better.
            - **Weak**: cleared at the next GC once no strong references remain. `WeakHashMap` uses weak keys for metadata attached to objects you don't own.
            - **Phantom**: `get()` always returns null; it's enqueued once the object is unreachable, so you can release native memory it owned. `java.lang.ref.Cleaner` wraps this pattern and replaced `finalize()`, which is deprecated for removal because it runs late, maybe never, and can resurrect objects.

            Use it when: picking a collector for a service, explaining a latency spike, reading a GC log during an incident, or choosing between a weak map and a bounded cache.
        """),
        interview=[
            card("How does the JVM decide an object is garbage? Does it use reference counting?",
                 "No reference counting. The collector marks everything reachable from GC roots: locals in live frames, static fields, live threads and JNI references. Anything not marked is garbage, so reference cycles are collected too.",
                 twists=["Two objects point at each other and nothing else points at them. Will they leak?", "Name four kinds of GC root."], trap=True),
            card("Explain the generational hypothesis and how the heap is split because of it.",
                 "Most objects die young. New objects go into Eden, live ones are copied between survivor spaces, and objects that survive several collections are promoted to the old generation. Young collections are cheap because they only touch survivors.",
                 twists=["Why is a minor GC's cost tied to the number of survivors, not allocations?", "What happens when the old generation fills up?"]),
            card("Which GC would you choose for a payments API with a strict p99, and which for a nightly batch job?",
                 "For the API, ZGC (or Shenandoah) for sub-millisecond pauses; G1 is fine if its pauses meet the target. For batch, Parallel GC gives the best throughput since pauses don't matter.",
                 twists=["What does ZGC give up for its short pauses?", "Why might a 1-CPU container end up on Serial GC without you asking?"]),
            card("Does `System.gc()` force a garbage collection?",
                 "No, it's a request the JVM may ignore (and ignores entirely with `-XX:+DisableExplicitGC`). With G1 it usually triggers a full collection, which is why calling it in production code tends to hurt.",
                 twists=["A library calls System.gc() after every batch and latency spikes. What can you do without changing it?"], trap=True),
            card("Difference between soft, weak and phantom references?",
                 "Soft references are cleared only under memory pressure, weak ones at the next GC once no strong reference remains, and phantom ones always return null from get() and are enqueued after the object dies, for cleanup. Cleaner is built on phantom references.",
                 twists=["Why is a SoftReference cache often a bad idea in a service?", "Why was finalize() deprecated?"]),
            card("A GC log shows `Pause Full (G1 Compaction Pause) 2040M->1980M(2048M) 1843ms`. What does it tell you?",
                 "A full, nearly two-second pause freed only 60 MB of a 2 GB heap, so almost everything is live. Either the heap is undersized for the live set or there is a leak; take a heap dump or a histogram to tell which.",
                 twists=["Which number in that line is the live set after collection?"]),
        ],
        checks=[
            predict("""
                Object o = new Object();
                var q = new java.lang.ref.ReferenceQueue<Object>();
                var phantom = new java.lang.ref.PhantomReference<>(o, q);
                var weak = new java.lang.ref.WeakReference<>(o);
                System.out.println((phantom.get() == null) + " " + (weak.get() == o));
                """, ["true true", "false true", "true false", "false false"], 0,
                    "A phantom reference's get() always returns null. The weak reference still returns the object because `o` holds a strong reference to it."),
            predict("""
                Runtime rt = Runtime.getRuntime();
                long max = rt.maxMemory(), total = rt.totalMemory(), free = rt.freeMemory();
                System.out.println((free <= total) + " " + (total <= max));
                """, ["true true", "true false", "false true", "false false"], 0,
                    "`maxMemory` is the -Xmx ceiling, `totalMemory` is what the heap has claimed so far, and `freeMemory` is the unused part of that. Used memory is total minus free."),
            concept("Which object is garbage at this point?", ["An Order that only a Cart points to, where the Cart is referenced by nothing",
                                                              "An object held in a static field", "An object referenced by a local in a running method",
                                                              "An object held by a running thread's ThreadLocal"], 0,
                    "Reachability starts at roots. A chain that no root reaches is garbage as a whole, however the objects in it point to each other."),
            concept("Which collector is the default for a Java 21 server JVM with 4 CPUs and 8 GB of RAM?",
                    ["G1", "ZGC", "Parallel", "Serial"], 0,
                    "G1 has been the default since Java 9. The JVM falls back to Serial only when it sees fewer than 2 CPUs or under about 1.8 GB of memory."),
            concept("In `GC(42) Pause Young (Normal) (G1 Evacuation Pause) 900M->300M(2048M) 11.2ms`, what is 300M?",
                    ["Heap in use after the collection", "Memory freed by the collection", "The young generation's size", "The live set of the old generation only"], 0,
                    "The format is used-before -> used-after (committed heap size), then the pause time. 600 MB was freed."),
            review("An AI wrote this to make sure a report file gets closed. What's wrong?", """
                class Report {
                    private final FileWriter out;
                    Report(String path) throws IOException { out = new FileWriter(path); }
                    @Override protected void finalize() throws Throwable {
                        out.close();
                    }
                }
                """, ["Line 4: finalize may run late or never and is deprecated; implement AutoCloseable and use try-with-resources",
                      "Line 2: the writer must not be final", "Line 5: close() needs a null check", "Nothing is wrong"], 0,
                   "The GC decides when, if ever, finalize runs, so files stay open and data may never be flushed. Close resources explicitly; use Cleaner only as a safety net."),
            review("An AI wrote this batch importer for UPI transaction files. What's the issue?", """
                for (File f : files) {
                    importFile(f);       // parses about 50k rows
                    System.gc();         // free memory between files
                }
                """, ["Line 3: System.gc() usually triggers a full, stop-the-world collection each time; let the GC decide",
                      "Line 2: importFile should be parallel", "Line 1: should use an iterator", "Nothing is wrong"], 0,
                   "Explicit GC calls fight the collector's own heuristics and with G1 typically cause full pauses. The young generation already frees short-lived parsing objects cheaply."),
            scenario("An order-matching service on G1 has p99 latency of 900 ms at market open. GC logs show young pauses of 150-250 ms on a 64 GB heap; CPU has room. What's the best first move?",
                     ["Try ZGC, which does compaction concurrently and keeps pauses under a millisecond, then compare logs under the same load",
                      "Switch to Parallel GC for more throughput", "Call System.gc() before market open", "Cut the heap to 4 GB"], 0,
                     "Long pauses on a big heap with spare CPU is exactly what concurrent collectors trade CPU for. Parallel would make pauses longer."),
            scenario("A teammate wants to cache product images with `SoftReference` so the JVM 'frees them when needed'. Under load the service starts doing back-to-back full GCs. Why, and what's better?",
                     ["Soft references are cleared only when memory is nearly gone, so the heap stays full and GC thrashes; use a cache with a size or time bound",
                      "Soft references are never cleared; use strong references", "Images must be stored off-heap only", "Increase MaxGCPauseMillis"], 0,
                     "Soft references give the GC the eviction decision, and it makes it late, under pressure. A bounded cache (for example Caffeine with maximumSize) evicts predictably."),
            fill("Fill in the flag to switch a latency-sensitive service to the collector built for sub-millisecond pauses.", """
                java -XX:+____ -Xmx16g -jar matching-engine.jar
                """, ["UseZGC", "UseParallelGC", "UseSerialGC", "UseEpsilonGC"], 0,
                 "ZGC does marking and compaction concurrently. Parallel and Serial have long pauses, and Epsilon never collects at all."),
            order("Put the steps of a young-generation collection in order.", [
                "Application threads reach a safepoint and stop",
                "Live objects are marked starting from the GC roots",
                "Live objects are copied out of Eden into a survivor space, old enough ones are promoted",
                "Eden is reset as empty in one step",
                "Application threads resume",
            ], "A young pause stops threads, finds live objects from the roots, copies them out, then reuses Eden wholesale. Dead objects are never visited individually."),
        ],
        hook=hook(
            "A garbage collector is a hostel warden doing a room check. Anyone who can be traced back to a registered student (a GC root) stays; everyone else is sent out, even if two strangers vouch for each other. Freshers' rooms (Eden) are checked often because most visitors leave quickly.",
            "Reachable from a root lives; everything else, cycles included, goes.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/gctuning/introduction-garbage-collection-tuning.html",
    ),
    topic(
        "java-jvm-jit", "JIT compilation and performance", "mastery", 2, 5, 28,
        covers=[
            "Interpreter, C1 and C2, and the code cache",
            "Warm-up, tiered compilation (levels 0-4) and on-stack replacement",
            "Inlining, speculative optimisation and deoptimisation",
            "Benchmarking with JMH: warm-up, forks, Blackhole, state",
            "GraalVM: the Graal JIT and native images (closed-world AOT)",
            "Why hand-written micro-benchmarks lie: dead code, constant folding, no warm-up, noise",
        ],
        brief=md("""
            - HotSpot starts by **interpreting** bytecode and counting how often methods and loops run.
            - Hot methods go to **C1** (fast compile, light optimisation, collects a profile), then the hottest to **C2** (slow compile, aggressive optimisation). This is **tiered compilation**, on by default. Native code lives in the **code cache**.
            - So a service is slow for its first seconds or minutes: **warm-up**.
            - C2 **inlines** small hot methods and **speculates** from the profile ("this call always hits `UpiFee`"). If a guess breaks, the code is **deoptimised** back to the interpreter, never wrong.
            - Measure with **JMH**, not `System.nanoTime()` loops: it warms up, forks fresh JVMs and stops dead-code elimination.
            - **GraalVM native image** compiles ahead of time to a binary: starts in milliseconds, but needs config for reflection and may peak lower.
            - **Trap:** a benchmark whose result is never used can be optimised away entirely, so it "runs" in 0 ns.
        """),
        deep=md("""
            ### Three ways to run a method
            | Tier | Who | Compile cost | Code quality |
            |---|---|---|---|
            | 0 | interpreter | none | slow, but collects counts |
            | 1-3 | C1 (client compiler) | milliseconds | decent; level 3 adds full profiling |
            | 4 | C2 (server compiler) | much higher | best: inlining, escape analysis, loop opts, vectorisation |

            A method usually goes 0, then 3 (C1 with profiling), then 4 (C2) once it's clearly hot. Thresholds are in the thousands of calls or loop iterations, so short programs may never reach C2. A long-running loop inside one call is switched to compiled code mid-loop by **on-stack replacement** (OSR). Compiled code is stored in the **code cache**; if that fills, the JVM logs "CodeCache is full. Compiler has been disabled" and performance drops silently. `-XX:+PrintCompilation` lists compilations as they happen.

            ### What C2 actually does
            - **Inlining**: copies a callee's body into the caller. Small methods (about 35 bytes of bytecode) are inlined freely, hot ones up to a few hundred bytes. Inlining is the gateway optimisation: once code is in one piece, the compiler can see constants, remove checks and apply escape analysis. Short getters cost nothing.
            - **Speculation**: the profile says a call site only ever sees one receiver class (monomorphic), so C2 inlines that class's method behind a cheap type check. Two classes (bimorphic) are still handled; three or more (megamorphic) fall back to a virtual call.
            - **Intrinsics**: `System.arraycopy`, `Math.max`, `String.equals`, `Arrays.fill` and many others are replaced by hand-tuned machine code.
            - **Loop work**: range-check elimination, unrolling, auto-vectorisation with SIMD.

            ### Deoptimisation
            If a speculation is broken (a new subclass is loaded, a branch that never ran starts running, a null shows up), the JVM throws away that compiled code ("made not entrant"), continues in the interpreter, and may recompile with the new knowledge. Results are always correct; only speed changes.

            ```java
            Fee f = new Flat();                        // only Flat seen for 100,000 calls
            for (int i = 0; i < 100_000; i++) s += f.of(500);
            f = new Pct();                             // new receiver: deopt, still correct
            ```

            ### Why micro-benchmarks lie
            ```java
            long t = System.nanoTime();
            for (int i = 0; i < 1_000_000; i++) Integer.parseInt("12345");
            System.out.println(System.nanoTime() - t);  // may be near zero
            ```

            - **Dead-code elimination**: the parse result is unused, so C2 can delete the work.
            - **Constant folding**: a constant input can be computed once at compile time.
            - **No warm-up**: the first iterations are interpreted; you're timing the compiler.
            - **OSR and inlining differences**: the code inside your test loop isn't compiled like real code.
            - **Noise**: GC pauses, CPU frequency scaling, other processes, one single run.

            ### JMH
            ```java
            @State(Scope.Thread)
            @Warmup(iterations = 5) @Measurement(iterations = 5) @Fork(2)
            @BenchmarkMode(Mode.AverageTime) @OutputTimeUnit(TimeUnit.NANOSECONDS)
            public class ParseBench {
                String input = "12345";                         // field, not a constant
                @Benchmark public int parse() { return Integer.parseInt(input); }   // returned: kept
            }
            ```

            JMH runs warm-up iterations, forks fresh JVMs so one benchmark's profile doesn't pollute another, consumes returned values (or a `Blackhole` you pass to `consume`) so work can't be deleted, and reports error margins. It's the tool the JDK team itself uses.

            ### GraalVM and native images
            - **Graal JIT**: a JIT compiler written in Java, available in GraalVM as an alternative to C2; strong on code with many small objects and abstractions.
            - **Native Image**: compiles the application and the parts of the JDK it reaches into one native binary, ahead of time, assuming a **closed world** (no unknown classes at run time). Start-up drops from seconds to tens of milliseconds and memory falls a lot: good for CLIs, serverless and scale-to-zero services (Spring Boot 3, Quarkus, Micronaut support it). Costs: builds take minutes, reflection, dynamic proxies and resources need metadata, and peak throughput can be lower than a warmed-up C2 unless profile-guided optimisation is used.

            Use it when: explaining warm-up after a deploy, deciding whether a "faster" change is real, writing a benchmark, or choosing JIT versus native image for a service.
        """),
        interview=[
            card("Is Java interpreted or compiled at run time? Explain tiered compilation.",
                 "Both. HotSpot interprets bytecode first while counting calls, compiles hot methods with C1 (quick, with profiling), and recompiles the hottest with C2 using that profile. Tiered compilation means moving through these levels automatically.",
                 twists=["Why might a short-lived CLI program never get C2-compiled code?", "What is on-stack replacement for?"]),
            card("What is deoptimisation and when does it happen?",
                 "C2 compiles using assumptions from the profile, such as a call site only seeing one class. When an assumption breaks, for example a new subclass is loaded, the compiled code is discarded and execution continues in the interpreter until it's recompiled. Results stay correct.",
                 twists=["Can a JIT optimisation ever change what a correct program prints?"], trap=True),
            card("Why is inlining called the most important JIT optimisation?",
                 "It removes call overhead and, more importantly, puts caller and callee in one compilation unit, so the compiler can propagate constants, remove null and range checks and do escape analysis across the old call boundary.",
                 twists=["Why doesn't wrapping a field in a getter cost anything in hot code?", "What stops a virtual call from being inlined?"]),
            card("Your loop-and-nanoTime benchmark says the new parser is 50x faster. Why don't you trust it?",
                 "Hand-rolled timing ignores warm-up, lets the JIT delete unused results or fold constants, and runs once in a noisy JVM. I'd write a JMH benchmark with warm-up, forks and the result returned or sent to a Blackhole, then compare with error bars.",
                 twists=["What does a Blackhole protect against?", "Why does JMH fork a new JVM per benchmark?"], trap=True),
            card("When would you ship a GraalVM native image instead of a normal JVM?",
                 "When start-up time and memory matter more than peak throughput: CLIs, serverless functions, scale-to-zero microservices. You accept long builds, closed-world limits on reflection and possibly lower peak speed.",
                 twists=["Why does reflection-heavy code need extra configuration in a native image?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    static int mul(int a, int b) { return a * b; }
                    public static void main(String[] args) {
                        long sum = 0;
                        for (int i = 0; i < 200_000; i++) sum += mul(65536, 65536);
                        System.out.println(sum + " " + mul(65536, 65536));
                    }
                }
                """, ["0 0", "858993459200000 4294967296", "Error: ArithmeticException", "0 4294967296"], 0,
                    "65536 * 65536 is 2^32, which wraps to 0 in an int. The method becomes JIT-compiled during the loop, but compiled code must give exactly the same result as the interpreter."),
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        Fee f = new Flat();
                        long s = 0;
                        for (int i = 0; i < 100_000; i++) s += f.of(500);
                        f = new Pct();
                        System.out.println(s + " " + f.of(500));
                    }
                }
                interface Fee { int of(int amount); }
                class Flat implements Fee { public int of(int amount) { return 10; } }
                class Pct implements Fee { public int of(int amount) { return amount / 100; } }
                """, ["1000000 5", "1000000 10", "Error: ClassCastException", "500000 5"], 0,
                    "The JIT may inline Flat.of speculatively, but when a Pct shows up the guard fails and the right method runs. Speculation affects speed only."),
            concept("Which compiler produces the most optimised machine code in HotSpot's tiered setup?",
                    ["C2, at tier 4", "C1, at tier 1", "The interpreter, at tier 0", "javac"], 0,
                    "C1 compiles quickly with lighter optimisation and gathers a profile; C2 uses that profile for aggressive optimisation. javac only produces bytecode."),
            concept("A benchmark of `Math.sqrt(49.0)` in a loop reports 0.3 ns per call. What most likely happened?",
                    ["The JIT folded the constant and removed the unused result, so almost nothing was measured", "sqrt is a single CPU cycle",
                     "The interpreter caches results", "nanoTime has no resolution"], 0,
                    "A constant input and a discarded result let the compiler compute it once or delete it. JMH fixes this with state fields and consuming results."),
            concept("What does a megamorphic call site (three or more receiver classes seen) usually mean for C2?",
                    ["It can't inline by type guess and falls back to a virtual call", "The method is deoptimised forever",
                     "It is compiled by C1 only", "It throws IncompatibleClassChangeError"], 0,
                    "C2 inlines one or two receiver types behind guards. With more, it emits a normal virtual dispatch, losing the inlining benefits."),
            review("An AI wrote this to compare two GST calculators. What's the main flaw?", """
                long t0 = System.currentTimeMillis();
                for (int i = 0; i < 1000; i++) oldGst(1999.0);
                long t1 = System.currentTimeMillis();
                for (int i = 0; i < 1000; i++) newGst(1999.0);
                long t2 = System.currentTimeMillis();
                System.out.println((t1 - t0) + " vs " + (t2 - t1));
                """, ["No warm-up, results unused and a constant input: it mostly measures interpretation and the JIT, not the code",
                      "Line 1: should use LocalDateTime", "Line 6: subtraction is the wrong way round", "Nothing is wrong"], 0,
                   "1000 calls barely warm up, the second loop benefits from the first, and unused results with constant input can be optimised away. Use JMH."),
            review("An AI wrote this JMH benchmark. What's wrong?", """
                @State(Scope.Thread)
                public class SplitBench {
                    String row = "101,Asha,Pune,4500";
                    @Benchmark
                    public void split() {
                        row.split(",");
                    }
                }
                """, ["Line 6: the result is discarded, so the JIT may remove the work; return it or pass it to Blackhole.consume",
                      "Line 3: the field must be static final", "Line 1: State must be Scope.Benchmark", "Nothing is wrong"], 0,
                   "JMH protects returned values. A void method whose result is unused invites dead-code elimination. Making the input static final would make it worse by allowing constant folding."),
            scenario("After each deploy, a ticketing API's p99 latency is 4x higher for the first two minutes, then normal. GC looks fine. What's going on and what helps?",
                     ["JIT warm-up: code runs interpreted or C1-compiled until hot paths reach C2; send warm-up traffic before joining the load balancer, or use a CDS/AOT cache",
                      "A memory leak that resets", "The heap is too small at start; set -Xms lower", "C2 is disabled in containers"], 0,
                     "Slow then fast with healthy GC is classic warm-up. Readiness probes that wait for warm-up, or start-up caches, address it."),
            scenario("A team moves a function that runs once per request on a serverless platform from the JVM to a GraalVM native image. What should they expect?",
                     ["Much faster cold starts and lower memory, longer builds, and extra metadata for reflection",
                      "Higher peak throughput in every case", "No change, since bytecode is the same", "It can load any jar plugin at run time"], 0,
                     "Native images trade a closed world and build time for start-up speed and footprint. Peak throughput may be lower than a warmed C2."),
            fill("Fill in the JMH annotation that runs untimed iterations first so the code is JIT-compiled before measurement.", """
                @____(iterations = 5, time = 1)
                @Measurement(iterations = 5, time = 1)
                @Fork(2)
                public class UpiParseBench { }
                """, ["Warmup", "Setup", "Threads", "OperationsPerInvocation"], 0,
                 "@Warmup controls untimed iterations. @Setup marks a preparation method, @Threads sets concurrency."),
            order("Put the life of a hot method in HotSpot in order.", [
                "The interpreter runs it and counts calls",
                "C1 compiles it quickly and adds profiling",
                "C2 recompiles it using the profile, inlining hot callees",
                "A broken assumption deoptimises it back to the interpreter",
                "It is recompiled with the new profile",
            ], "Tiered compilation climbs from the interpreter through C1 to C2. Deoptimisation drops back down when a speculation fails, and the climb starts again."),
        ],
        hook=hook(
            "The JIT is a new delivery rider. On day one they check the map for every street (interpreter). After a week they know the common routes (C1), after a month they take clever shortcuts (C2). If a road closes, they go back to the map until they learn the new way (deoptimisation).",
            "Interpret, profile, compile the hot part, back off when a guess fails.",
        ),
        docs="https://openjdk.org/projects/code-tools/jmh/",
    ),
    topic(
        "java-jvm-leaks", "Memory leaks and diagnosing them", "interview", 3, 5, 30,
        covers=[
            "How a garbage-collected language still leaks: unwanted references keep objects reachable",
            "Common causes: static collections, listeners, ThreadLocals in pools, unbounded caches, mutable keys, class-loader leaks",
            "Heap dumps and tools: jmap, jcmd, VisualVM, Eclipse MAT, Java Flight Recorder",
            "OutOfMemoryError types and what each one points to",
            "Off-heap memory: direct buffers, native memory, threads; Native Memory Tracking",
            "A leak-hunting checklist",
        ],
        brief=md("""
            - The GC frees only what is unreachable. A **leak** is an object you no longer need that something still references, so it can never be collected.
            - Usual suspects: a **static** `Map`/`List` that only grows, **listeners** never removed, **ThreadLocal** values left on pooled threads, caches with no size limit, keys whose `hashCode` changes, and class-loader leaks after redeploys (`Metaspace` OOM).
            - Symptom: heap use after each full GC keeps rising (a sawtooth with a climbing floor), then `OutOfMemoryError: Java heap space`.
            - Tools: `jcmd <pid> GC.class_histogram`, `jcmd <pid> GC.heap_dump file.hprof` (or `jmap`), analyse in **Eclipse MAT** or **VisualVM**; **JFR** finds old objects cheaply in production.
            - Run with `-XX:+HeapDumpOnOutOfMemoryError`.
            - Process memory can grow outside the heap too: direct buffers, threads, native libraries.
            - **Trap:** a bigger `-Xmx` hides a leak for longer; it doesn't fix it.
        """),
        deep=md("""
            ### How a GC'd program leaks
            Reachability is the only rule. If any root can still reach an object, it stays, whether or not your code will ever use it again. Leaks are references you forgot about.

            ### The usual causes
            - **Static collections**: `static Map<String, Session> SESSIONS` that gets entries on login and none removed on logout. Statics live as long as their class loader, which is usually forever.
            - **Listeners and callbacks**: registering `this` with an event bus and never unregistering keeps every registered object alive.
            - **ThreadLocals on pooled threads**: thread pools reuse threads, so a value set in one request is still there for the next one (a leak and a data-mix bug). Always `remove()` in `finally`.
            - **Unbounded caches**: a `HashMap` used as a cache with no eviction. Use a bounded cache (Caffeine, `LinkedHashMap` with `removeEldestEntry`).
            - **Broken keys**: a key class without `equals`/`hashCode` makes every lookup miss, so new entries pile up; a key mutated after insertion is stranded in the wrong bucket and can't be removed.
            - **Class-loader leaks**: after a hot redeploy, a single reference from a JDK or server thread to an old app class (a ThreadLocal, a JDBC driver registration, a running thread) keeps the whole old class loader and every class it loaded alive. Repeated redeploys end in `OutOfMemoryError: Metaspace`.
            - **Unclosed resources**: streams, connections and statements hold buffers and native handles.

            ```java
            Set<Seat> held = new HashSet<>();
            Seat s = new Seat(7);       // hashCode() returns no
            held.add(s);
            s.no = 8;                   // now in bucket for 7, hashes to 8
            held.remove(s);             // can't find it
            System.out.println(held.size());  // 1: stranded forever
            ```

            ### Which OutOfMemoryError?
            | Message | Points to |
            |---|---|
            | `Java heap space` | leak or heap too small for the live set |
            | `GC overhead limit exceeded` | (Parallel GC) over 98% of time in GC, recovering under 2% of heap: nearly full heap |
            | `Metaspace` | too many classes: class-loader leak, runaway proxy or lambda generation |
            | `unable to create native thread` | too many threads, or OS/container limits |
            | `Direct buffer memory` | direct `ByteBuffer`s over `-XX:MaxDirectMemorySize` |
            | `Requested array size exceeds VM limit` | an array near `Integer.MAX_VALUE` |

            ### Off-heap memory
            The process's resident memory (RSS) is heap plus metaspace, thread stacks, code cache, GC structures, direct buffers (Netty, NIO), memory-mapped files and native libraries. If the container kills the process (exit code 137) while the heap looks fine, look off-heap. Start with `-XX:NativeMemoryTracking=summary` and `jcmd <pid> VM.native_memory summary` to see each area.

            ### Tools
            - `jcmd <pid> GC.class_histogram`: object counts and bytes per class, live in seconds. Run it twice a few minutes apart; the class whose count only grows is your suspect.
            - `jcmd <pid> GC.heap_dump /tmp/heap.hprof` (or `jmap -dump:live,format=b,file=heap.hprof <pid>`): a full snapshot. It pauses the JVM and the file is as big as the live heap.
            - **Eclipse MAT**: the **dominator tree** and **retained size** show which object keeps the most memory alive; "path to GC roots" shows exactly who holds it.
            - **VisualVM**: live heap graph, sampling, quick dumps on a dev machine.
            - **Java Flight Recorder**: low-overhead recording safe for production; its Old Object Sample event reports long-lived objects and where they were allocated. Analyse in JDK Mission Control.

            ### A leak-hunting checklist
            1. Confirm it: GC logs show the heap floor after collections rising over hours.
            2. Find the area from the OOM message or NMT: heap, metaspace, native, threads.
            3. Compare two class histograms taken under load.
            4. Take a heap dump (or use the one from `HeapDumpOnOutOfMemoryError`).
            5. In MAT, open the dominator tree, find the biggest retainer, follow its path to GC roots.
            6. Fix the reference (remove, bound, weaken or close), then load-test and watch the floor stay flat.

            Use it when: a service needs restarting every few days, memory alerts fire at night, or an interviewer asks "how can Java leak if it has a GC?"
        """),
        interview=[
            card("How can a Java program leak memory if it has a garbage collector?",
                 "The GC only frees unreachable objects. If a long-lived reference such as a static map, a registered listener or a ThreadLocal on a pooled thread still points at data you no longer need, that data stays reachable and is never freed.",
                 twists=["Give three real examples of such references.", "Is a reference cycle a leak in Java?"], trap=True),
            card("Your service's heap keeps growing until it dies every few days. Walk me through how you'd find the cause.",
                 "Confirm with GC logs that the post-GC floor rises, compare two class histograms with jcmd to spot the growing class, take a heap dump, and in Eclipse MAT use the dominator tree and path-to-GC-roots to find who holds it. Then fix and verify under load.",
                 twists=["The dump is 30 GB and the service is in production. What lighter-weight options do you have?"]),
            card("Why are ThreadLocals dangerous with thread pools?",
                 "Pool threads never die, so a value set during one task survives into the next task on that thread. It leaks memory and can leak one user's data into another request. Call `remove()` in a finally block.",
                 twists=["A request sees another user's ID in a ThreadLocal. What happened?"]),
            card("What does `OutOfMemoryError: Metaspace` after several hot redeploys suggest?",
                 "A class-loader leak: something long-lived still references a class or object from an old deployment, so the old loader and all its classes can't be unloaded. Each redeploy adds another full set of classes.",
                 twists=["Name two things that typically pin an old web-app class loader."]),
            card("The pod is OOM-killed (exit 137) but heap usage is only 50% of -Xmx. Where do you look?",
                 "Off-heap: thread stacks, metaspace, code cache, direct buffers, mapped files and native libraries count towards the container limit. Enable Native Memory Tracking and run `jcmd <pid> VM.native_memory summary`, and leave headroom between -Xmx and the limit.",
                 twists=["Why might lowering -Xmx stop these kills?"], trap=True),
        ],
        checks=[
            predict("""
                var pool = java.util.concurrent.Executors.newSingleThreadExecutor();
                ThreadLocal<String> user = new ThreadLocal<>();
                pool.submit(() -> user.set("asha")).get();
                String seen = pool.submit(() -> user.get()).get();
                pool.shutdown();
                System.out.println(seen);
                """, ["asha", "null", "Error: IllegalStateException", ""], 0,
                    "Both tasks run on the pool's one reused thread, so the value set by the first task is still there for the second. That's how ThreadLocals leak data between requests."),
            predict("""
                import java.util.*;

                public class Main {
                    public static void main(String[] args) {
                        Set<Seat> held = new HashSet<>();
                        Seat s = new Seat(7);
                        held.add(s);
                        s.no = 8;
                        held.remove(s);
                        System.out.println(held.size() + " " + held.contains(s));
                    }
                }
                class Seat {
                    int no;
                    Seat(int no) { this.no = no; }
                    @Override public int hashCode() { return no; }
                    @Override public boolean equals(Object o) { return o instanceof Seat x && x.no == no; }
                }
                """, ["1 false", "0 false", "1 true", "0 true"], 0,
                    "The seat sits in the bucket for hash 7, but lookups now hash to 8, so remove and contains both miss. The entry is stranded: a leak caused by a mutable key."),
            predict("""
                import java.util.*;

                public class Main {
                    public static void main(String[] args) {
                        Map<CacheKey, String> cache = new HashMap<>();
                        for (int i = 0; i < 1000; i++) {
                            cache.put(new CacheKey("PNR-42"), "confirmed");
                        }
                        System.out.println(cache.size());
                    }
                }
                class CacheKey {
                    final String pnr;
                    CacheKey(String pnr) { this.pnr = pnr; }
                }
                """, ["1000", "1", "0", "Error: IllegalArgumentException"], 0,
                    "CacheKey has no equals or hashCode, so every new key is a different key. The 'cache' grows by one entry per lookup: a classic slow leak. A record would fix it."),
            concept("Which `OutOfMemoryError` message most strongly suggests a class-loader leak?",
                    ["Metaspace", "Java heap space", "Requested array size exceeds VM limit", "Direct buffer memory"], 0,
                    "Class metadata lives in metaspace. If old class loaders can't be unloaded after redeploys, their classes pile up there."),
            concept("In Eclipse MAT, what does an object's retained size mean?",
                    ["The memory that would be freed if that object were collected", "The object's own size in bytes",
                     "Memory allocated by its constructor", "Its size including objects shared with others"], 0,
                    "Retained size counts everything kept alive only through that object. The dominator tree sorts by it, so the biggest culprit is at the top."),
            review("An AI wrote this session store for a college fee portal. What will happen in production?", """
                class SessionStore {
                    private static final Map<String, Session> SESSIONS = new HashMap<>();
                    static void login(String token, Session s) { SESSIONS.put(token, s); }
                    static Session get(String token) { return SESSIONS.get(token); }
                }
                """, ["Line 2: entries are never removed or expired, so the static map grows until the heap runs out (and HashMap isn't thread-safe)",
                      "Line 3: put should be putIfAbsent", "Line 2: static final maps can't be modified", "Nothing is wrong"], 0,
                   "A static map lives forever. Without logout removal or expiry it's an unbounded cache. Use a bounded, expiring, concurrent cache."),
            review("An AI wrote this request filter. What's the bug?", """
                public void doFilter(Request req, Response res, Chain chain) {
                    CURRENT_USER.set(req.header("X-User"));
                    chain.next(req, res);
                }
                """, ["Line 2: the ThreadLocal is never removed, so pooled threads keep the value: a leak and a risk of serving the wrong user",
                      "Line 3: chain.next must be called first", "Line 2: headers can't be stored in ThreadLocals", "Nothing is wrong"], 0,
                   "Server threads are pooled. Wrap the call in try/finally and call CURRENT_USER.remove() in finally."),
            scenario("A Netty-based gateway's container is killed every night. Heap after GC stays flat at 1.2 GB of a 2 GB -Xmx, but RSS climbs to the 3 GB limit. What's the next step?",
                     ["Look off-heap: enable Native Memory Tracking and check direct buffers (Netty pools them), thread count and metaspace",
                      "Raise -Xmx to 3 GB", "Take more heap dumps", "Switch to ZGC"], 0,
                     "A flat heap with growing RSS means the growth is outside the heap. Netty's direct buffers and thread stacks are common culprits; NMT shows each area."),
            scenario("Under load, two `GC.class_histogram` runs ten minutes apart show `OrderEvent` instances going from 200,000 to 2,100,000 while traffic is steady. What do you do next?",
                     ["Take a heap dump and use MAT's path to GC roots on OrderEvent to see what holds them", "Increase -Xmx and watch",
                      "Restart nightly", "Add System.gc() after each request"], 0,
                     "A class whose count only grows under steady load is the suspect. The path to GC roots names the field or collection keeping it."),
            fill("Fill in the jcmd command that writes a heap dump of process 4321.", """
                jcmd 4321 ____ /tmp/orders.hprof
                """, ["GC.heap_dump", "GC.class_histogram", "Thread.print", "VM.flags"], 0,
                 "GC.heap_dump writes an .hprof snapshot. The histogram only counts objects per class, Thread.print dumps stacks, and VM.flags lists flags."),
            fill("Fill in the call so the next task on the same pooled thread prints `null`.", """
                var pool = java.util.concurrent.Executors.newSingleThreadExecutor();
                ThreadLocal<String> user = new ThreadLocal<>();
                pool.submit(() -> { try { user.set("asha"); } finally { user.____; } }).get();
                System.out.println(pool.submit(() -> user.get()).get());
                pool.shutdown();
                """, ["remove()", 'set("")', "get()"], 0,
                 "remove() clears the thread's slot, so the next task starts clean. Setting an empty string still leaves a value, and get() changes nothing.",
                 expect="null"),
            order("Put the leak-hunting steps in order.", [
                "Confirm the heap floor after GC rises over time in the GC logs",
                "Compare two class histograms to find the growing class",
                "Take a heap dump",
                "Follow the biggest retainer's path to GC roots in MAT",
                "Fix the reference and verify the floor stays flat under load",
            ], "Confirm, narrow down cheaply, capture, analyse who holds it, then fix and verify. Dumping before you know it's a leak wastes time."),
        ],
        hook=hook(
            "A leak in Java is a cloakroom where tokens are never returned. The attendant (the GC) only clears coats nobody holds a token for. If the guest list (a static map) keeps every token forever, the cloakroom fills even though the guests went home long ago.",
            "If something still points to it, the GC must keep it.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/troubleshoot/troubleshooting-memory-leaks.html",
    ),
    topic(
        "java-jvm-bytecode", "Bytecode and javap", "mastery", 1, 5, 26,
        covers=[
            "The stack-based bytecode model: operand stack, local variable slots, typed instructions",
            "Reading javap -c output (and -p, -v)",
            "How string concatenation compiles: invokedynamic and StringConcatFactory since Java 9, constant folding",
            "How lambdas compile: invokedynamic, LambdaMetafactory and a private synthetic method",
            "Autoboxing in bytecode: Integer.valueOf and intValue, the Integer cache, unboxing NPEs",
            "Why this helps answer tricky interview questions (i++ not atomic, == on strings, ternary unboxing)",
        ],
        brief=md("""
            - `javac` emits **bytecode** for a **stack machine**: instructions push values onto an **operand stack**, pop them to compute, and read or write numbered **local variable slots**. Slot 0 is `this` in instance methods.
            - Instructions are typed: `iload`, `iadd` (int), `aload` (reference), `invokevirtual`, `getfield`.
            - `javap -c -p Main.class` disassembles it; `-v` also shows the constant pool.
            - String `+` compiles to one **invokedynamic** call (`makeConcatWithConstants`) since Java 9; constant expressions are folded at compile time.
            - A lambda becomes a private `lambda$main$0` method plus an **invokedynamic** that builds the functional object at first use.
            - Boxing is `Integer.valueOf(int)` (cached for -128 to 127), unboxing is `intValue()`, which throws `NullPointerException` on null.
            - **Trap:** `count++` on a field is three steps (`getfield`, `iadd`, `putfield`), so it isn't atomic.
        """),
        deep=md("""
            ### A stack machine
            ```java
            static int left(int budget, int bill) { return budget - bill / 3; }
            ```
            ```text
            static int left(int, int);
              Code:
                 0: iload_0      // push budget
                 1: iload_1      // push bill
                 2: iconst_3     // push 3
                 3: idiv         // pop bill and 3, push bill / 3
                 4: isub         // pop budget and that, push the difference
                 5: ireturn
            ```

            Each frame has an operand stack and an array of local slots. `long` and `double` take two slots. The numbers on the left are byte offsets, used by jumps. Main instruction families: loads and stores (`iload`, `astore`), arithmetic (`iadd`, `lmul`), object work (`new`, `getfield`, `putfield`, `arraylength`), calls (`invokestatic`, `invokevirtual` for normal methods, `invokeinterface`, `invokespecial` for constructors, private methods and `super` calls, `invokedynamic`), and control flow (`if_icmpge`, `goto`, `tableswitch`, `lookupswitch`).

            Useful flags: `javap -c` (code), `-p` (include private members, so you see lambda bodies), `-v` (constant pool, stack sizes, line tables). IntelliJ's "Show Bytecode" does the same.

            ### String concatenation
            Before Java 9, `"Hi " + name + k` became a `new StringBuilder().append(...)` chain. Since Java 9 (JEP 280) it is a single `invokedynamic` to `StringConcatFactory.makeConcatWithConstants`, with the literal parts as a recipe; the JVM picks the best strategy at run time, so future JDKs can speed up old jars.
            - **Constant expressions** (literals, and `final` variables initialised with constants) are folded by javac, and the result is interned like a literal.
            - Anything else builds a **new** `String` at run time, so `==` against a literal is false.
            - In a loop, `s += x` still creates a new string every iteration: O(n²) copying. Use one `StringBuilder`.

            ```java
            final String a = "ja";
            String b = "ja";
            System.out.println((a + "va" == "java") + " " + (b + "va" == "java"));  // true false
            ```

            ### Lambdas
            `Runnable r = () -> System.out.println("x");` compiles to:
            - a private static method `lambda$main$0` holding the body (an instance method if it uses `this`);
            - an `invokedynamic` whose bootstrap is `LambdaMetafactory`. On first execution it spins a small hidden class implementing `Runnable` that calls `lambda$main$0`; afterwards the call site is linked and cheap.

            No `Main$1.class` file appears, unlike an anonymous inner class. A lambda that captures nothing can be reused as one instance (an implementation detail, not a guarantee); a capturing lambda passes the captured values as arguments to the factory, which is why they must be effectively final. Method references such as `String::length` compile the same way without a synthetic method.

            ### Autoboxing
            ```java
            Integer x = 5;   // iconst_5, invokestatic Integer.valueOf
            int y = x;       // invokevirtual Integer.intValue
            ```

            `Integer.valueOf` returns cached objects for -128 to 127, so `==` on two boxed 100s is true and on two boxed 1000s is false. The hidden `intValue()` call is where surprise `NullPointerException`s come from: unboxing a null from a map, or a ternary that mixes `Integer` and `int` (the whole expression becomes `int`, so the `Integer` branch is unboxed).

            ### Why interviewers care
            - `count++` is `aload_0, dup, getfield, iconst_1, iadd, putfield`: another thread can interleave, so it's a race. Use `AtomicInteger` or a lock.
            - `switch` on a `String` compiles to a switch on `hashCode()` followed by `equals()` checks.
            - A `finally` block is copied onto every exit path, which is why it runs after `return`.
            - `Long total = 0L; total += x;` in a loop boxes a new `Long` each time.

            Use it when: an interviewer asks why `==` gave a surprising answer, why `i++` isn't thread-safe, how lambdas differ from anonymous classes, or why a line with no visible object threw a NullPointerException.
        """),
        interview=[
            card("Is `count++` on a shared field thread-safe? Explain using bytecode.",
                 "No. It compiles to a read (`getfield`), an add (`iadd`) and a write (`putfield`). Two threads can both read the same value and both write value + 1, losing an update. Use AtomicInteger, LongAdder or synchronisation.",
                 twists=["Does marking the field `volatile` make `count++` safe?"], trap=True),
            card("How does Java compile string concatenation today?",
                 "Since Java 9, as one invokedynamic call to StringConcatFactory.makeConcatWithConstants, which decides the concatenation strategy at run time. Constant expressions are folded by javac into a single interned literal.",
                 twists=["Why does `final String a = \"ja\"; a + \"va\" == \"java\"` print true but drop `final` and it prints false?",
                         "Is `+=` in a loop still a problem if the compiler uses invokedynamic?"]),
            card("How is a lambda different from an anonymous inner class at the bytecode level?",
                 "An anonymous class is a real `Outer$1.class` created with `new` each time. A lambda's body becomes a private synthetic method, and an invokedynamic call site uses LambdaMetafactory to create the implementing object at run time, so no class file is generated and non-capturing lambdas can be reused.",
                 twists=["What does `this` mean inside a lambda versus inside an anonymous class?"]),
            card("Why does `Integer a = 127, b = 127; a == b` print true but with 128 it prints false?",
                 "Boxing calls Integer.valueOf, which returns cached instances for -128 to 127. 128 gets two different objects, and `==` compares references. Use equals or compare ints.",
                 twists=["Can the cache size change?", "Is `Integer.valueOf(1000) == Integer.valueOf(1000)` guaranteed false?"], trap=True),
            card("This line threw NullPointerException though nothing looks dereferenced: `int qty = inStock ? map.get(sku) : 0;` Why?",
                 "Because one branch is `int`, the conditional's type is `int`, so javac inserts `intValue()` on the `Integer` returned by `map.get`. When the key is missing that's `null.intValue()`.",
                 twists=["How would javap show you the hidden call?"], trap=True),
        ],
        checks=[
            predict("""
                System.out.println(1 + 2 + "x" + 1 + 2);
                """, ["3x12", "12x12", "3x3", "12x3"], 0,
                    "`+` is left to right. 1 + 2 is integer addition, then once a String appears every later `+` is concatenation."),
            predict("""
                final String a = "ja";
                String b = "ja";
                String s1 = a + "va";
                String s2 = b + "va";
                System.out.println((s1 == "java") + " " + (s2 == "java"));
                """, ["true false", "true true", "false false", "false true"], 0,
                    '`a` is a constant variable, so javac folds `a + "va"` into the literal `"java"`, which is interned. `b` isn\'t final, so `s2` is built at run time as a new String.'),
            predict("""
                Integer a = 127, b = 127;
                Integer c = 128, d = 128;
                System.out.println((a == b) + " " + (c == d) + " " + c.equals(d));
                """, ["true false true", "true true true", "false false true", "true false false"], 0,
                    "Boxing uses Integer.valueOf, which caches -128 to 127. 128 gives two objects, so `==` is false while equals compares values."),
            predict("""
                Map<String, Integer> stock = new HashMap<>();
                boolean known = true;
                Integer qty = known ? stock.get("atta") : 0;
                System.out.println(qty);
                """, ["Error: NullPointerException", "null", "0", "Error: CompileError"], 0,
                    "With an `Integer` and an `int` branch the conditional's type is `int`, so the null from `get` is unboxed with intValue() and throws."),
            predict("""
                Runnable r = () -> {};
                System.out.println(r.getClass().isHidden() + " " + r.getClass().getName().contains("$$Lambda"));
                """, ["true true", "false true", "false false", "true false"], 0,
                    "LambdaMetafactory spins a hidden class at run time; its name contains `$$Lambda`. No class file exists for it on disk."),
            concept("Which instruction sequence does `return a + b;` compile to in an instance method `int add(int a, int b)`?",
                    ["iload_1, iload_2, iadd, ireturn", "iload_0, iload_1, iadd, ireturn", "iadd a, b; ireturn", "aload_0, iadd, ireturn"], 0,
                    "In an instance method, slot 0 holds `this`, so the parameters are in slots 1 and 2. Both are pushed, iadd pops two and pushes the sum."),
            review("An AI wrote this to build a CSV of 200,000 UPI transactions. What's the problem?", """
                String csv = "";
                for (Txn t : txns) {
                    csv += t.id() + "," + t.amount() + "\\n";
                }
                """, ["Line 3: each += copies the whole string so far, so it's O(n²); append to one StringBuilder",
                      "Line 3: invokedynamic makes this as fast as StringBuilder", "Line 1: should start as null", "Nothing is wrong"], 0,
                   "invokedynamic optimises one expression, not a loop. Every iteration creates a new, longer String and copies the old contents."),
            review("An AI wrote this to total cricket scores. What's the hidden cost?", """
                Long total = 0L;
                for (int runs : scores) {
                    total += runs;
                }
                """, ["Line 1: total is a boxed Long, so each += unboxes, adds and boxes a new Long; use primitive long",
                      "Line 2: the loop should use an index", "Line 3: int + Long doesn't compile", "Nothing is wrong"], 0,
                   "In bytecode, `total += runs` becomes longValue(), ladd, Long.valueOf on every iteration: millions of short-lived objects for nothing."),
            scenario("A payments service compares customer IDs with `if (order.getCustomerId() == session.getCustomerId())` where both return `Integer`. All tests pass; in production some customers can't see their own orders. Why?",
                     ["`==` compares Integer references; values from -128 to 127 are cached and match, larger IDs are distinct objects. Use equals or compare as int",
                      "The database returns IDs as strings", "The JIT reorders the comparison", "Integer overflow for large IDs"], 0,
                     "Test data used small IDs, which hit the Integer cache. Real IDs are large, so each boxing creates a new object and `==` is false."),
            fill("Fill in the javap flag that shows the bytecode instructions of each method.", """
                javap ____ -p Main.class
                """, ["-c", "-s", "-l", "-public"], 0,
                 "-c disassembles the code. -s prints type signatures, -l line and local variable tables, and -public limits which members are shown."),
            order("Order the bytecode javac emits for `static int left(int budget, int bill) { return budget - bill / 3; }`.", [
                "iload_0",
                "iload_1",
                "iconst_3",
                "idiv",
                "isub",
                "ireturn",
            ], "`budget` must sit below `bill / 3` on the stack for isub. Division isn't commutative, so `bill` must be pushed before 3."),
        ],
        hook=hook(
            "Bytecode is a stack of plates at a thali counter. Instructions put plates on top (load), take the top two to combine them (add), and serve the top plate out (return). Nothing is named; only the order matters.",
            "Push, pop, compute: javap shows what your Java really became.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/specs/man/javap.html",
    ),
    topic(
        "java-jvm-tuning", "JVM tuning and containers", "mastery", 2, 6, 30,
        covers=[
            "Heap sizing (-Xms, -Xmx, MaxRAMPercentage) and choosing a GC for the goal",
            "Container awareness: cgroup limits, default heap at 25% of the limit, CPU counts, non-heap headroom",
            "JIT and GC flags that matter (and the many that don't)",
            "Java Flight Recorder in production",
            "Start-up time: CDS, AppCDS and the AOT cache (Java 24+), plus native images and TieredStopAtLevel",
            "Tuning by measurement: goal, baseline, one change at a time",
        ],
        brief=md("""
            - Defaults are good. Tune only with a goal (p99 latency, throughput, memory) and numbers.
            - In containers, the JVM reads the cgroup memory and CPU limits. With no flags the max heap is **25%** of the limit; for a service use `-XX:MaxRAMPercentage=70` to `75`.
            - Leave room for non-heap memory (metaspace, threads, code cache, direct buffers), or the pod is OOM-killed.
            - Servers often set `-Xms` equal to `-Xmx` to avoid resizing; add `-XX:+AlwaysPreTouch` to commit memory at start.
            - Pick the GC for the goal: G1 default, ZGC for low latency, Parallel for batch. Start with `-XX:MaxGCPauseMillis` before anything exotic.
            - **JFR** (`-XX:StartFlightRecording`) is cheap enough to leave on in production.
            - Start-up: **CDS/AppCDS** archives, the Java 24+ **AOT cache**, or a native image.
            - **Trap:** copying 20 flags from a 2014 blog. Many are obsolete, and some now hurt.
        """),
        deep=md("""
            ### Heap sizing
            - `-Xmx` caps the heap; `-Xms` is the starting size. Equal values avoid resize pauses and make memory use predictable, which suits servers; desktop apps and CLIs can let it grow.
            - Instead of fixed sizes, containers usually use `-XX:MaxRAMPercentage` (and `InitialRAMPercentage`), so the same image works with any limit.
            - The live set after a full GC is the real need. A heap of roughly 2-3x the live set gives the collector room; too small means constant GC, too big means longer pauses for some collectors and wasted RAM.
            - Stay under about 31 GB to keep compressed oops, unless you need far more.

            ### Containers
            Since JDK 10 (and 8u191) the JVM reads container limits, and since JDK 15 (backported to 11.0.16 and 8u372) it understands cgroup v2. It uses them for:
            - **default heap**: 25% of the memory limit. On a 4 GiB pod that's 1 GiB, usually too small for a service.
            - **CPU count**: `availableProcessors()` follows the CPU limit, which sets GC threads, JIT threads and the common ForkJoinPool size. Override with `-XX:ActiveProcessorCount` if needed.
            - **GC choice**: with under 2 CPUs or under about 1.8 GB the JVM picks Serial GC.

            Total process memory = heap + metaspace + thread stacks (about 1 MB each for platform threads) + code cache + GC data + direct buffers + native libraries. Exceed the limit and the kernel kills the process with exit code **137** and no Java error. A common starting point is `MaxRAMPercentage=75`, lowered if you use many threads or Netty.

            ```bash
            java -XX:MaxRAMPercentage=75 -XX:+UseG1GC \\
                 -Xlog:gc*:file=/logs/gc.log:time,uptime:filecount=5,filesize=20m \\
                 -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps \\
                 -jar orders.jar
            ```

            ### Flags that matter
            | Flag | Why |
            |---|---|
            | `-XX:MaxRAMPercentage` / `-Xmx` | heap size |
            | `-XX:+UseZGC` / `-XX:+UseParallelGC` | GC choice for the goal |
            | `-XX:MaxGCPauseMillis=100` | G1's pause target (default 200) |
            | `-Xlog:gc*` | GC logs, always on in production |
            | `-XX:+HeapDumpOnOutOfMemoryError` | evidence when it dies |
            | `-XX:ReservedCodeCacheSize` | big apps that fill the code cache |
            | `-XX:TieredStopAtLevel=1` | short-lived tools: C1 only, faster start, lower peak |
            | `-XX:+UseStringDeduplication` | G1/ZGC: merge duplicate String contents in memory-heavy apps |

            Most old tuning flags (`NewRatio`, `SurvivorRatio`, CMS options) either no longer exist or interfere with G1's own adaptive sizing. Setting the young generation size by hand, for example, stops G1 from meeting its pause target.

            ### Java Flight Recorder
            JFR is built into the JVM and records GC, allocation, locks, threads, I/O and CPU samples with about 1% overhead in its default profile.
            ```bash
            java -XX:StartFlightRecording=maxage=1h,filename=/rec/app.jfr -jar app.jar   # rolling buffer
            jcmd <pid> JFR.start duration=120s filename=/tmp/spike.jfr                    # on demand
            ```

            Open the file in JDK Mission Control or read it with the `jfr` tool. In an incident it shows where allocation, lock contention or GC time really came from, with no restart.

            ### Start-up time
            - **CDS**: the JDK ships an archive of pre-parsed core classes, used by default. **AppCDS** adds your classes: run once with `-XX:ArchiveClassesAtExit=app.jsa`, then start with `-XX:SharedArchiveFile=app.jsa`.
            - **AOT cache** (Project Leyden): Java 24 caches loaded and linked classes from a training run (`-XX:AOTMode=record`, then `create`, then run with `-XX:AOTCache=app.aot`); Java 25 simplifies this with `-XX:AOTCacheOutput` and also stores method profiles, so warm-up is shorter.
            - **Native image** for the fastest start, with its closed-world limits.
            - **`TieredStopAtLevel=1`** for CLIs and build tools that end before C2 would pay off.

            ### Tuning by measurement
            1. Write down the goal: "p99 under 50 ms at 2,000 requests per second within a 4 GiB pod".
            2. Record a baseline under realistic load with GC logs and JFR.
            3. Find the bottleneck. Often it's allocation rate or one slow query, not a flag.
            4. Change one thing, rerun the same load, compare.
            5. Keep the change only if the numbers improve, and write down why.

            Use it when: containerising a service, fixing OOM-kills or GC pauses, cutting cold starts, or answering "how would you tune the JVM for this?"
        """),
        interview=[
            card("A Spring Boot service runs in a 4 GiB Kubernetes pod with no JVM flags. How big can its heap get, and is that right?",
                 "About 1 GiB, because the default max heap is 25% of the container limit. For a single-service pod that's usually too small; set `-XX:MaxRAMPercentage` to around 70-75 and leave the rest for non-heap memory.",
                 twists=["Why not set MaxRAMPercentage to 100?", "What did older JVMs (before 8u191) do in a container?"], trap=True),
            card("Why do many teams set -Xms equal to -Xmx on servers?",
                 "The heap never resizes, so there are no resize-related GCs, memory use is predictable, and problems show up at start rather than under load. With AlwaysPreTouch the pages are committed up front too.",
                 twists=["When would you not do this?"]),
            card("Your pod is killed with exit code 137 and there's no OutOfMemoryError in the logs. What happened?",
                 "The kernel's OOM killer ended the process because total memory, heap plus metaspace, threads, code cache and direct buffers, went over the container limit. The JVM never got a chance to throw. Reduce the heap share, cap direct memory or thread count, and check with Native Memory Tracking.",
                 twists=["Why can adding threads cause this even though the heap is unchanged?"]),
            card("How would you reduce a Java CLI tool's start-up time from 1.5 s?",
                 "Measure first, then try AppCDS or the Java 24+ AOT cache to skip class loading and linking, `-XX:TieredStopAtLevel=1` because it exits before C2 pays off, trimming class-path scanning, and for the biggest win a GraalVM native image.",
                 twists=["What do you lose with TieredStopAtLevel=1 on a long-running service?"]),
            card("How do you approach JVM tuning for a latency problem?",
                 "Define the target, get a baseline under realistic load with GC logs and JFR, check whether GC is actually the cause, then change one setting at a time (pause target, collector, heap size) and compare under the same load.",
                 twists=["What would you say to a teammate who wants to paste a list of 25 flags from a blog?"], trap=True),
        ],
        checks=[
            predict("""
                long limit = 4L * 1024 * 1024 * 1024;
                long heap = (long) (limit * 0.75);
                System.out.println(heap / (1024 * 1024) + " MB");
                """, ["3072 MB", "4096 MB", "3000 MB", "1024 MB"], 0,
                    "4 GiB is 4096 MB; 75% of it is 3072 MB. That is what -XX:MaxRAMPercentage=75 gives on a 4 GiB pod."),
            predict("""
                int limit = 4 * 1024 * 1024 * 1024;
                System.out.println(limit);
                """, ["0", "4294967296", "-1", "Error: ArithmeticException"], 0,
                    "All the literals are int, so the product is computed in int and 2^32 wraps to 0 silently. Use a long literal like `4L` in memory maths."),
            predict("""
                double pauseMs = 1800, windowMs = 60_000;
                System.out.printf("%.1f%%%n", pauseMs / windowMs * 100);
                """, ["3.0%", "0.0%", "30.0%", "0.03%"], 0,
                    "1.8 s of pauses in a 60 s window is 3% of time in GC pauses, a number you can read straight from GC logs and compare against a goal."),
            concept("With no heap flags, what maximum heap does a Java 21 JVM choose inside a container with an 8 GiB memory limit?",
                    ["About 2 GiB, a quarter of the limit", "8 GiB", "About 4 GiB, half the limit", "It ignores the limit and uses a quarter of the host's RAM"], 0,
                    "Modern JVMs read the cgroup limit and default MaxRAMPercentage to 25. Old JVMs before 8u191 looked at the host instead."),
            concept("What does AppCDS speed up?",
                    ["Start-up: classes are loaded from a pre-built archive instead of being parsed and verified again", "Peak throughput of hot loops",
                     "GC pause times", "Network calls during start-up"], 0,
                    "Class data sharing maps an archive of already-processed class metadata, cutting class-loading time. It doesn't change compiled-code speed."),
            review("An AI wrote this deployment for a 2 GiB pod. What's the problem?", """
                # memory limit: 2Gi, cpu: 1
                java -XX:MaxRAMPercentage=100 -jar notifications.jar
                """, ["Heap may take the whole limit, leaving nothing for metaspace, threads and buffers, so the pod gets OOM-killed; also 1 CPU makes the JVM pick Serial GC",
                      "MaxRAMPercentage only works with -Xmx", "100 is above the allowed maximum", "Nothing is wrong"], 0,
                   "Non-heap memory needs room inside the same limit. And a 1-CPU, 2 GiB container is below the server-class threshold, so the GC silently becomes Serial."),
            review("An AI suggested these flags to 'speed up' a Java 21 service on G1. What's the main issue?", """
                java -Xmn3g -XX:SurvivorRatio=4 -XX:+UseConcMarkSweepGC \\
                     -XX:+AggressiveOpts -jar api.jar
                """, ["CMS and AggressiveOpts were removed, so the JVM refuses to start, and a fixed -Xmn stops G1 sizing the young generation for its pause goal",
                      "-Xmn must be larger than -Xmx", "SurvivorRatio needs ZGC", "Nothing is wrong"], 0,
                   "Copied flags age badly. CMS went in Java 14 and AggressiveOpts in 12 (both now fail at start-up). Pinning the young size also disables G1's adaptive sizing."),
            scenario("A UPI-alerts service in Kubernetes is OOM-killed (exit 137) a few times a day. Heap is set with -Xmx3g in a 3.5 GiB pod, and the app runs about 400 platform threads. What's the best fix?",
                     ["Lower the heap share (for example MaxRAMPercentage=65) or cut threads, since 400 stacks plus metaspace and buffers don't fit in the remaining 0.5 GiB",
                      "Raise -Xmx to 3.5g", "Switch to Parallel GC", "Call System.gc() more often"], 0,
                     "The kernel counts every byte of the process. Hundreds of thread stacks and other native memory need more than 0.5 GiB of headroom."),
            scenario("p99 latency spikes for a few seconds every hour, and nobody knows why. You can't restart the service. What do you do first?",
                     ["Start a JFR recording with jcmd during the window and look at GC, locks, allocation and I/O in Mission Control",
                      "Switch the GC flag and redeploy", "Double the heap", "Add more pods"], 0,
                     "JFR can be started on a running JVM with low overhead and shows the cause before you change anything. Tuning without evidence is guessing."),
            fill("Fill in the option that starts a Flight Recording when the JVM launches.", """
                java -XX:____=duration=120s,filename=/tmp/checkout.jfr -jar checkout.jar
                """, ["StartFlightRecording", "+FlightRecorder", "+HeapDumpOnOutOfMemoryError", "NativeMemoryTracking"], 0,
                 "-XX:StartFlightRecording takes options like duration, filename and maxage. The heap dump flag only acts on OOM, and NMT tracks native memory."),
            order("Put the tuning steps in order.", [
                "Write down a measurable goal, such as p99 under 50 ms at 2,000 requests per second",
                "Record a baseline under realistic load with GC logs and JFR",
                "Find the actual bottleneck in the data",
                "Change one setting",
                "Rerun the same load and compare against the baseline",
            ], "Without a goal and a baseline you can't tell whether a change helped. One change at a time keeps cause and effect clear."),
        ],
        hook=hook(
            "Tuning a JVM is like adjusting a pressure cooker's flame. First decide what you're cooking and by when (the goal), watch the whistles (GC logs, JFR), then turn the knob a little at a time. Remember the cooker also needs room above the food (non-heap memory), or the lid blows.",
            "Set a goal, measure, change one thing, leave headroom.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/gctuning/",
    ),
    # END-TOPICS
]

MEDIA = {
    "java-jvm-memory": [
        diagram(
            "Where things live in the JVM",
            "Each thread has its own stack of frames. Locals and references sit in the frames; every object they "
            "point to is on the shared heap. Class metadata is in metaspace, JIT output in the code cache.",
            [
                box("t1", "Thread 1 stack", 0, 0, "frame: checkout()", "name"),
                box("t2", "Thread 2 stack", 0, 2, "frame: refund()", "name"),
                box("cart", "Cart object", 2, 0, "heap", "object"),
                box("list", "ArrayList", 3, 0, "heap", "object"),
                box("order", "Order object", 2, 2, "heap", "object"),
                box("meta", "Metaspace", 4, 1, "class metadata", "muted"),
                box("code", "Code cache", 4, 3, "JIT native code", "muted"),
                box("heap", "Heap", 2, 1, "shared, GC-managed", "accent"),
            ],
            [
                arrow("t1", "cart", "cart ref"), arrow("cart", "list", "items"),
                arrow("t2", "order", "o ref"), arrow("cart", "meta", "class", True),
                arrow("order", "meta", "class", True),
            ],
        ),
    ],
    "java-jvm-classloading": [
        diagram(
            "Class loader delegation",
            "A request goes up to the parent first. Only if the parent can't find the class does the child "
            "load it, so core classes always come from the bootstrap loader.",
            [
                box("boot", "Bootstrap loader", 2, 0, "java.base; shown as null", "accent"),
                box("plat", "Platform loader", 2, 1, "java.sql and other modules", "plain"),
                box("app", "Application loader", 2, 2, "your classpath", "plain"),
                box("custom", "Custom loader", 2, 3, "plugins, web apps", "muted"),
                box("req", "loadClass(name)", 0, 3, "request starts here", "name"),
            ],
            [
                arrow("req", "custom"), arrow("custom", "app", "ask parent"),
                arrow("app", "plat", "ask parent"), arrow("plat", "boot", "ask parent"),
            ],
        ),
    ],
    "java-jvm-gc": [
        diagram(
            "Generational heap",
            "New objects go to Eden. A young collection copies the few live ones to a survivor space; objects "
            "that survive several collections are promoted to the old generation.",
            [
                box("new", "new Order()", 0, 1, "allocation", "name"),
                box("eden", "Eden", 1, 1, "most objects die here", "object"),
                box("s0", "Survivor S0", 2, 0, "age 1, 2, ...", "plain"),
                box("s1", "Survivor S1", 2, 2, "age 1, 2, ...", "plain"),
                box("old", "Old generation", 3, 1, "long-lived objects", "accent"),
                box("full", "Full GC", 4, 1, "whole heap, long pause", "muted"),
            ],
            [
                arrow("new", "eden"), arrow("eden", "s0", "minor GC"), arrow("s0", "s1", "swap"),
                arrow("s1", "old", "promote"), arrow("old", "full", None, True),
            ],
        ),
    ],
    "java-jvm-jit": [
        diagram(
            "Tiered compilation",
            "Methods start in the interpreter, move to C1 with profiling once warm, and to C2 once hot. "
            "If a speculation breaks, the code is deoptimised and the climb starts again.",
            [
                box("t0", "Interpreter", 0, 1, "tier 0, counts calls", "plain"),
                box("t3", "C1 + profiling", 1, 1, "tier 3, quick compile", "object"),
                box("t4", "C2", 2, 1, "tier 4, optimised", "accent"),
                box("cc", "Code cache", 3, 1, "native code", "muted"),
                box("deopt", "Deoptimise", 1, 3, "assumption broken", "name"),
            ],
            [
                arrow("t0", "t3", "warm"), arrow("t3", "t4", "hot"), arrow("t4", "cc"),
                arrow("t4", "deopt", None, True), arrow("deopt", "t0", "back"),
            ],
        ),
    ],
}
