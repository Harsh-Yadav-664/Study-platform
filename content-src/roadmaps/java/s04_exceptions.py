from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 4,
    "id": "java-exceptions",
    "title": "Exceptions and resource handling",
    "goal": "Handle errors the Java way and close resources reliably.",
}

TOPICS = [
    topic(
        "java-exc-basics", "Checked and unchecked exceptions", "core", 3, 4, 18,
        covers=[
            "Throwable, Exception, RuntimeException and Error",
            "Checked vs unchecked, and the debate about checked exceptions",
            "try, catch and finally, and when finally does not run",
            "Multi-catch and catch order",
            "throw vs throws, rethrowing and precise rethrow",
            "Custom exceptions: checked or unchecked, constructors, extra fields",
        ],
        brief=md("""
            - Everything you can throw extends `Throwable`. Two branches: **`Error`** (the JVM is in trouble: `OutOfMemoryError`, `StackOverflowError`; don't catch) and **`Exception`**.
            - **Checked** exceptions (`IOException`, `SQLException`, `InterruptedException`) extend `Exception` but not `RuntimeException`. The compiler forces you to catch them or declare them with `throws`.
            - **Unchecked** exceptions extend `RuntimeException` (`NullPointerException`, `IllegalArgumentException`) or `Error`. No catch-or-declare rule.
            - `finally` runs whether the `try` finishes normally, returns or throws. It is skipped only if the JVM stops (`System.exit`, a crash).
            - Catch specific types first; a parent before its child is a compile error. Multi-catch: `catch (IOException | SQLException e)`.
            - `throw` throws one object; `throws` in a signature declares what a method may throw.
            - Custom exception: extend `RuntimeException` for caller bugs, `Exception` when the caller can recover; pass `message` and `cause` to `super`.
            - **Trap:** `catch (Exception e)` does not catch `StackOverflowError`; it's an `Error`, not an `Exception`.
        """),
        deep=md("""
            ### The hierarchy
            ```text
            Throwable
            ├── Error                 OutOfMemoryError, StackOverflowError   (unchecked)
            └── Exception             IOException, SQLException              (checked)
                └── RuntimeException  NullPointerException, IllegalArgumentException,
                                      ArithmeticException, IndexOutOfBoundsException (unchecked)
            ```

            The rule the compiler applies: a **checked** exception is any `Throwable` that is not a `RuntimeException` or an `Error` (or their subclasses). For checked exceptions a method must either catch them or list them in `throws`. Calling `Files.readString(path)` without either is a compile error: "unreported exception IOException; must be caught or declared to be thrown".

            The compiler also refuses a `catch` for a checked exception the `try` can't throw: `try { x++; } catch (IOException e)` doesn't compile. `catch (Exception e)` is always allowed because it also covers unchecked ones.

            ### try, catch, finally
            ```java
            try {
                System.out.println("A");
                int q = 10 / 0;                     // throws ArithmeticException
                System.out.println("B");            // skipped
            } catch (ArithmeticException e) {
                System.out.println("C " + e.getMessage());
            } finally {
                System.out.println("D");
            }
            // A
            // C / by zero
            // D
            ```

            The JVM checks the `catch` blocks top to bottom and runs the first whose type matches. Then `finally` runs. If nothing matches, `finally` still runs and the exception keeps travelling up the call stack. A `try` needs at least one `catch`, a `finally`, or resources (next topic).

            `finally` does not run if `System.exit()` or `Runtime.halt()` is called inside the `try`, if the JVM crashes or is killed, or if the `try` never ends (an infinite loop).

            ### Catch order and multi-catch
            Put the specific type first. `catch (Exception e)` followed by `catch (ArithmeticException e)` is a compile error: the second can never run.

            Multi-catch shares one handler: `catch (IOException | SQLException e)`. The types can't be parent and child (`FileNotFoundException | IOException` is an error, just catch `IOException`), and `e` is implicitly `final`.

            ### throw, throws and rethrowing
            ```java
            void load(Path p) throws IOException {         // declares
                if (p == null) throw new IllegalArgumentException("path is null");  // throws
                try {
                    Files.readString(p);
                } catch (Exception e) {
                    audit(e);
                    throw e;   // precise rethrow: the compiler knows only IOException or unchecked can reach here
                }
            }
            ```

            Since Java 7, rethrowing an effectively final catch parameter lets the compiler use the exact types the `try` can throw, so the method declares `throws IOException`, not `throws Exception`.

            An overriding method may throw fewer or narrower checked exceptions than the method it overrides, never broader or new ones. Unchecked exceptions are free.

            ### Custom exceptions
            ```java
            class InsufficientBalanceException extends Exception {
                private final long shortBy;
                InsufficientBalanceException(long shortBy) {
                    super("short by Rs " + shortBy);
                    this.shortBy = shortBy;
                }
                long shortBy() { return shortBy; }
            }
            ```

            Give it a name ending in `Exception`, call `super(message)` or `super(message, cause)` so `getMessage()` and the stack trace say something, and add fields the handler needs. Make it **checked** when a well-written caller can do something about it (retry, show "insufficient balance" to the user). Make it **unchecked** for broken contracts the caller should have prevented (a negative amount).

            ### The debate
            Checked exceptions are unique to Java among mainstream languages; C#, Kotlin and Scala dropped them. Critics point out that they leak implementation details through signatures, push people to write empty catches just to compile, and don't fit lambdas: `Function.apply` declares no checked exceptions, so `paths.stream().map(Files::readString)` doesn't compile. Defenders say they document failure that callers must think about. In practice modern frameworks (Spring, Hibernate) wrap checked exceptions in unchecked ones, and the JDK added `UncheckedIOException` for streams.

            Use it when: a method can fail for a reason outside its control (I/O, network, bad user input) or a caller breaks its contract. Pick checked vs unchecked by asking "can the caller sensibly recover?"
        """),
        interview=[
            card("What's the difference between checked and unchecked exceptions?",
                 "Checked exceptions (subclasses of Exception that aren't RuntimeException) must be caught or declared with throws; the compiler enforces it. Unchecked ones (RuntimeException and Error subclasses) have no such rule. Checked usually means a recoverable outside failure, unchecked a programming bug.",
                 twists=["Is `Error` checked or unchecked?", "Which is NOT checked: IOException, InterruptedException, NumberFormatException, SQLException?"], trap=True),
            card("Does `finally` always run?",
                 "It runs after normal completion, a return, a break or an exception. It doesn't run if System.exit or Runtime.halt is called in the try, the JVM crashes or is killed, or the try never finishes.",
                 twists=["`try { System.exit(0); } finally { print(\"bye\"); }` prints what?"], trap=True),
            card("What's the difference between `throw` and `throws`?",
                 "`throw` is a statement that throws one exception object right now. `throws` is part of a method signature that lists the checked (and optionally unchecked) exceptions the method may let escape.",
                 twists=["Can an overriding method add a new checked exception to `throws`?"]),
            card("Should you catch `Throwable` or `Error`?",
                 "Almost never. Errors like OutOfMemoryError mean the JVM may be in a broken state; catching them hides the real problem. The usual exception is a top-level handler in a framework or thread that logs and then lets the process die or restart.",
                 twists=["Your recursive DFS throws StackOverflowError on a 10⁵-node path graph. Do you catch it?"]),
            card("When would you make a custom exception checked rather than unchecked?",
                 "Checked when a correct caller can recover and should be forced to think about it, like insufficient balance or a seat already booked. Unchecked when it signals a bug or broken precondition, like a negative quantity.",
                 twists=["Why do Spring's DataAccessException and Java's UncheckedIOException exist?"]),
            card("What is precise rethrow?",
                 "Since Java 7, if you catch Exception and rethrow the effectively final parameter, the compiler knows the exact checked types the try can throw, so the method only needs to declare those, not Exception.",
                 twists=["What breaks precise rethrow? (Assigning a new value to e inside the catch.)"]),
        ],
        checks=[
            predict("""
                try {
                    System.out.println("A");
                    int q = 10 / 0;
                    System.out.println("B");
                } catch (ArithmeticException e) {
                    System.out.println("C " + e.getMessage());
                } finally {
                    System.out.println("D");
                }
                System.out.println("E");
                """, ["A\nC / by zero\nD\nE", "A\nB\nC / by zero\nD\nE", "A\nC / by zero\nE", "A\nD\nE"], 0,
                    "B is skipped once the division throws; the catch handles it, finally runs, then the code after the try continues."),
            predict("""
                try {
                    throw new StackOverflowError();
                } catch (Exception e) {
                    System.out.println("caught");
                }
                """, ["Error: StackOverflowError", "caught", "Error: CompileError", "Error: RuntimeException"], 0,
                    "StackOverflowError extends Error, not Exception, so the catch doesn't match and it escapes main."),
            predict("""
                try {
                    System.out.println("hi");
                } catch (java.io.IOException e) {
                    System.out.println("io");
                }
                """, ["Error: CompileError", "hi", "hi\nio", "io"], 0,
                    "IOException is checked and nothing in the try can throw it, so javac rejects the catch as unreachable."),
            predict("""
                try {
                    int[] seats = new int[3];
                    seats[3] = 1;
                } catch (Exception e) {
                    System.out.println("general");
                } catch (ArrayIndexOutOfBoundsException e) {
                    System.out.println("index");
                }
                """, ["Error: CompileError", "general", "index", "general\nindex"], 0,
                    "The second catch can never be reached because Exception already covers it; javac reports an error."),
            predict("""
                public class Main {
                    static class InsufficientBalanceException extends Exception {
                        InsufficientBalanceException(long shortBy) {
                            super("short by Rs " + shortBy);
                        }
                    }
                    static long balance = 500;
                    static void pay(long amount) throws InsufficientBalanceException {
                        if (amount > balance) throw new InsufficientBalanceException(amount - balance);
                        balance -= amount;
                    }
                    public static void main(String[] args) {
                        try {
                            pay(200);
                            pay(450);
                            System.out.println("paid");
                        } catch (InsufficientBalanceException e) {
                            System.out.println(e.getMessage() + ", balance " + balance);
                        }
                    }
                }
                """, ["short by Rs 150, balance 300", "short by Rs 450, balance 500", "paid", "short by Rs -150, balance 300"], 0,
                    "The first payment leaves 300; the second needs 450, so it throws before changing the balance."),
            predict("""
                try {
                    try {
                        Object o = "UPI";
                        Integer n = (Integer) o;
                    } catch (ClassCastException e) {
                        System.out.println("inner");
                        throw e;
                    } finally {
                        System.out.println("finally");
                    }
                } catch (RuntimeException e) {
                    System.out.println("outer " + e.getClass().getSimpleName());
                }
                """, ["inner\nfinally\nouter ClassCastException", "inner\nouter ClassCastException\nfinally",
                      "finally\ninner\nouter ClassCastException", "inner\nfinally"], 0,
                    "The inner catch rethrows; the inner finally runs before the exception leaves that try, then the outer catch gets it."),
            concept("Which of these is a checked exception?",
                    ["InterruptedException", "NumberFormatException", "NullPointerException", "ArithmeticException"], 0,
                    "InterruptedException extends Exception directly. The other three are RuntimeExceptions."),
            concept("Which multi-catch does NOT compile?",
                    ["catch (FileNotFoundException | IOException e)", "catch (IOException | SQLException e)",
                     "catch (NumberFormatException | NullPointerException e)", "catch (IllegalStateException | ArithmeticException e)"], 0,
                    "FileNotFoundException is a subclass of IOException; alternatives in a multi-catch can't be related by subclassing."),
            review("An AI wrote this custom exception for a payments service. What's wrong?", """
                public class PaymentFailedException extends Exception {
                    public PaymentFailedException(String message, Throwable cause) {
                    }
                }
                // used as: throw new PaymentFailedException("UPI timeout for order 9182", e);
                """, ["Line 2-3: the constructor never calls super(message, cause), so getMessage() is null and the cause is lost",
                      "Line 1: custom exceptions must extend RuntimeException", "Line 2: constructors can't take a Throwable",
                      "Nothing is wrong"], 0,
                     "Without super(message, cause), the implicit super() runs: no message, no cause, and logs show nothing useful."),
            scenario("A `transfer(from, to, amount)` method gets a negative amount from a caller. Which exception fits best?",
                     ["IllegalArgumentException (unchecked): the caller broke the contract", "A new checked NegativeAmountException that every caller must catch",
                      "IOException", "Return -1 and let the caller check it"], 0,
                     "A bad argument is a programming error the caller should prevent, which is what unchecked exceptions are for."),
            fill("Fill in the blank so the program prints `bad qty`.", """
                try {
                    ____ new IllegalArgumentException("bad qty");
                } catch (IllegalArgumentException e) {
                    System.out.println(e.getMessage());
                }
                """, ["throw", "throws", "return", "catch"], 0,
                 "`throw` is the statement; `throws` only appears in a method signature.", expect="bad qty"),
            order("Put the lines in order so it prints `parsed? no` and then `done`.", [
                "try {",
                "    Integer.parseInt(\"12a\");",
                "    System.out.println(\"parsed? yes\");",
                "} catch (NumberFormatException e) {",
                "    System.out.println(\"parsed? no\");",
                "} finally {",
                "    System.out.println(\"done\");",
                "}",
            ], "The parse fails, so the catch prints, then finally prints.", expect="parsed? no\ndone"),
        ],
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-11.html",
        hook=hook(
            "Checked exceptions are a railway reservation chart pinned on the coach: the compiler makes you look at the list of things that can go wrong before you board. Unchecked ones are the passenger who pulls the chain: nobody warned you, it's a mistake that shouldn't happen.",
            "Checked: catch or declare. Unchecked: fix the bug. Errors: don't catch.",
        ),
    ),
    topic(
        "java-exc-resources", "try-with-resources and AutoCloseable", "core", 3, 4, 20,
        covers=[
            "AutoCloseable and Closeable",
            "Closing order (reverse of opening) and suppressed exceptions",
            "finally vs try-with-resources, and when finally is still the tool",
            "return inside finally (don't)",
            "Exceptions thrown from constructors and resources that leak",
            "Wrapping exceptions with causes and reading Caused by",
        ],
        brief=md("""
            - `try (var r = open()) { ... }` closes `r` automatically, even if the body throws. It works with anything that implements **`AutoCloseable`**.
            - `AutoCloseable.close()` throws `Exception`; **`Closeable`** (java.io) narrows it to `IOException` and must be safe to call twice.
            - Several resources close in **reverse order**, right after the body and **before** `catch` and `finally` run.
            - If the body throws and `close()` throws too, the body's exception wins and the close one is attached: `e.getSuppressed()`.
            - Old style `finally { r.close(); }` can replace the real exception with the close exception. Use `finally` for non-resource cleanup like `lock.unlock()`.
            - A `return` in `finally` overrides the try's return value and silently discards any exception. Never do it.
            - If a constructor throws, no object exists, so nothing can close what it opened. Declare each stream as its own resource.
            - **Trap:** `new AppException(e.getMessage())` loses the original stack trace. Wrap with the cause: `new AppException("row 42", e)`.
        """),
        deep=md("""
            ### The two interfaces
            ```java
            public interface AutoCloseable { void close() throws Exception; }          // java.lang, Java 7
            public interface Closeable extends AutoCloseable { void close() throws IOException; }  // java.io
            ```

            Streams, readers, writers, `Scanner`, `Socket`, JDBC `Connection`/`Statement`/`ResultSet` and (since Java 19) `ExecutorService` are all `AutoCloseable`. `Closeable.close()` must be **idempotent**: a second call does nothing. Your own class can narrow the signature, for example `public void close()` with no `throws`, so callers don't have to catch anything.

            ### What try-with-resources actually does
            ```java
            try (AutoCloseable a = () -> System.out.println("close A");
                 AutoCloseable b = () -> System.out.println("close B")) {
                System.out.println("body");
                throw new IllegalStateException("boom");
            } catch (Exception e) {
                System.out.println("catch " + e.getMessage());
            } finally {
                System.out.println("finally");
            }
            // body, close B, close A, catch boom, finally
            ```

            1. Resources are initialised left to right.
            2. The body runs.
            3. Resources that were successfully opened close in reverse order, whether the body finished or threw.
            4. Only then do `catch` and `finally` run. So in a `catch` block the resources are already closed.

            A resource whose initialiser threw is never closed (it doesn't exist), but resources before it are. A resource that is `null` is skipped without a `NullPointerException`. Since Java 9 you can list an existing effectively final variable: `try (conn) { ... }`.

            ### Suppressed exceptions
            If the body throws X and a `close()` then throws Y, Java keeps X as the exception that propagates and calls `X.addSuppressed(Y)`. You read them with `X.getSuppressed()`, and stack traces print them under `Suppressed:`. If the body succeeds and `close()` throws, that close exception propagates.

            ### Why the finally version was worse
            ```java
            BufferedReader br = Files.newBufferedReader(path);
            try {
                return br.readLine();        // suppose this throws "disk error"
            } finally {
                br.close();                  // and this throws "stream closed"
            }
            ```

            The exception from `finally` replaces the one from `try`, so the log says "stream closed" and the disk error is gone. With two resources you need nested try/finally blocks to close both safely. Try-with-resources does all of that correctly in one line. Keep `finally` for cleanup that isn't a resource: `lock.unlock()`, restoring a flag, stopping a timer.

            ### return inside finally
            A `return`, `throw`, `break` or `continue` in `finally` overrides how the try or catch ended:

            ```java
            static int f() {
                try { throw new RuntimeException("lost"); }
                finally { return 3; }            // the exception disappears; f() returns 3
            }
            ```

            Code like this hides failures in production. `javac -Xlint:finally` warns about it; treat the warning as an error.

            ### Exceptions in constructors
            If a constructor throws, `new` never hands you a reference, so you can't close anything it opened. Two rules follow:
            - Inside your own constructor, open resources last, or catch, close what you opened, and rethrow.
            - With wrapped streams, declare each layer as its own resource. `new ObjectInputStream(new FileInputStream(f))` is a classic leak: `ObjectInputStream`'s constructor reads a header and can throw, and then nothing closes the `FileInputStream`.

            ```java
            try (var fin = new FileInputStream(f);
                 var oin = new ObjectInputStream(fin)) {   // if this throws, fin still closes
                return oin.readObject();
            }
            ```

            Closing `oin` also closes `fin`, and closing `fin` again afterwards is harmless because `Closeable.close()` is idempotent.

            ### Wrapping with a cause
            Layers translate exceptions: a repository turns `SQLException` into `OrderStoreException`. Always pass the original as the **cause**:

            ```java
            try {
                qty = Integer.parseInt(cell);
            } catch (NumberFormatException e) {
                throw new IllegalArgumentException("row " + row + ": bad qty '" + cell + "'", e);
            }
            ```

            The stack trace then shows your message on top and the original under `Caused by:`, and code can inspect `e.getCause()`. For an exception class with no cause constructor, call `initCause(e)` before throwing.

            Use it when: anything you open must be closed: files, sockets, database connections, statements, result sets, executors. If it implements `AutoCloseable`, it goes in the parentheses.
        """),
        interview=[
            card("In what order are resources closed, and when relative to catch and finally?",
                 "In reverse order of declaration, immediately after the try body ends, before any catch or finally block runs.",
                 twists=["Inside the catch block, can you still read from the resource?", "Resource B's initialiser throws. Is A closed? Is B?"]),
            card("What are suppressed exceptions?",
                 "When the try body throws and close() also throws, the body's exception propagates and the close exception is attached to it with addSuppressed. getSuppressed() returns them, and stack traces show them under 'Suppressed:'.",
                 twists=["The body succeeds but close() throws. What does the caller see?"]),
            card("Why is try-with-resources better than closing in finally?",
                 "With finally, an exception from close() replaces the original exception, and closing several resources needs nested blocks. Try-with-resources closes everything in the right order and keeps the original exception, with close failures as suppressed.",
                 twists=["When is finally still the right tool?"]),
            card("What does a return statement in finally do?",
                 "It overrides the try's or catch's result: a return value from try is replaced, and an exception in flight is silently discarded. That's why it's considered a bug.",
                 twists=["`try { return 1; } finally { return 2; }` returns what?", "`try { throw new X(); } finally { return 0; }`: what does the caller see?"], trap=True),
            card("What's the difference between AutoCloseable and Closeable?",
                 "AutoCloseable (java.lang) is the general interface used by try-with-resources; its close throws Exception. Closeable (java.io) extends it, narrows close to throw IOException, and requires close to be idempotent.",
                 twists=["Does try-with-resources work with a class that implements only Closeable?"]),
            card("Why should you pass the cause when wrapping an exception?",
                 "So the original exception and its stack trace survive: the trace shows 'Caused by:' and handlers can call getCause(). `new X(e.getMessage())` keeps only the text and loses where the failure happened.",
                 twists=["The logs show your ServiceException but not why it failed. What did the code do?"]),
        ],
        checks=[
            predict("""
                try (AutoCloseable a = () -> System.out.println("close A");
                     AutoCloseable b = () -> System.out.println("close B")) {
                    System.out.println("body");
                }
                """, ["body\nclose B\nclose A", "body\nclose A\nclose B", "close A\nclose B\nbody", "body"], 0,
                    "Resources close in reverse order of declaration, after the body."),
            predict("""
                try (AutoCloseable r = () -> System.out.println("close")) {
                    System.out.println("body");
                    throw new IllegalStateException("boom");
                } catch (IllegalStateException e) {
                    System.out.println("catch " + e.getMessage());
                } finally {
                    System.out.println("finally");
                }
                """, ["body\nclose\ncatch boom\nfinally", "body\ncatch boom\nclose\nfinally", "body\ncatch boom\nfinally\nclose", "body\nclose\nfinally"], 0,
                    "The resource is closed before the catch block runs; finally comes last."),
            predict("""
                try (AutoCloseable r = () -> { throw new IllegalStateException("close failed"); }) {
                    throw new RuntimeException("body failed");
                } catch (Exception e) {
                    System.out.println(e.getMessage());
                    System.out.println(e.getSuppressed()[0].getMessage());
                }
                """, ["body failed\nclose failed", "close failed\nbody failed", "close failed", "Error: ArrayIndexOutOfBoundsException"], 0,
                    "The body's exception propagates; the close() exception is attached to it as suppressed."),
            predict("""
                try {
                    try {
                        throw new RuntimeException("original");
                    } finally {
                        throw new IllegalStateException("from finally");
                    }
                } catch (RuntimeException e) {
                    System.out.println(e.getMessage());
                }
                """, ["from finally", "original", "original\nfrom finally", "Error: IllegalStateException"], 0,
                    "An exception thrown in finally replaces the one in flight. The original is lost, which is why closing in finally is risky."),
            scenario("A service that reads uploaded files dies after a day with 'Too many open files', yet no request ever failed. What's the most likely cause?",
                     ["Streams opened without try-with-resources and not closed on some path", "The garbage collector is too slow to free memory",
                      "The JVM heap is too small", "Too many threads"], 0,
                     "The GC doesn't close OS file handles promptly. Unclosed streams pile up until the OS limit is hit."),
            predict("""
                try (AutoCloseable r = null) {
                    System.out.println("body");
                }
                System.out.println("after");
                """, ["body\nafter", "Error: NullPointerException", "body\nError: NullPointerException", "Error: CompileError"], 0,
                    "A null resource is allowed and simply isn't closed."),
            predict("""
                public class Main {
                    static AutoCloseable open(String name, boolean fail) {
                        if (fail) throw new IllegalStateException(name + " failed");
                        System.out.println("open " + name);
                        return () -> System.out.println("close " + name);
                    }
                    public static void main(String[] args) throws Exception {
                        try (var a = open("A", false); var b = open("B", true)) {
                            System.out.println("body");
                        } catch (IllegalStateException e) {
                            System.out.println(e.getMessage());
                        }
                    }
                }
                """, ["open A\nclose A\nB failed", "open A\nB failed", "open A\nB failed\nclose A", "open A\nbody\nclose A\nB failed"], 0,
                    "B never existed, so it isn't closed and the body never runs; A was opened, so it is closed before the catch."),
            review("An AI wrote this to read the first line of a settlement file. What's the real problem?", """
                static String firstLine(Path p) throws IOException {
                    BufferedReader br = Files.newBufferedReader(p);
                    String line = br.readLine();
                    br.close();
                    return line;
                }
                """, ["Line 3-4: if readLine throws, close never runs and the file handle leaks; use try-with-resources",
                      "Line 2: Files.newBufferedReader can't throw", "Line 5: returning a String after close is invalid",
                      "Nothing is wrong"], 0,
                     "Called thousands of times by a batch job, the leaked handles eventually hit the OS limit ('Too many open files')."),
            review("An AI wrote this repository code. What will the on-call engineer miss?", """
                try {
                    return jdbc.queryForOrder(orderId);
                } catch (SQLException e) {
                    throw new OrderStoreException("could not load order " + orderId + ": " + e.getMessage());
                }
                """, ["Line 4: the SQLException isn't passed as the cause, so its stack trace and SQL state are lost",
                      "Line 3: SQLException is unchecked and can't be caught", "Line 2: return inside try is not allowed",
                      "Nothing is wrong"], 0,
                     "Pass e as the cause: new OrderStoreException(\"could not load order \" + orderId, e)."),
            fill("Fill in so it prints `close failed`.", """
                try (AutoCloseable r = () -> { throw new IllegalStateException("close failed"); }) {
                    throw new RuntimeException("body failed");
                } catch (Exception e) {
                    System.out.println(e.____()[0].getMessage());
                }
                """, ["getSuppressed", "getCause", "getStackTrace", "getLocalizedMessage"], 0,
                 "The close exception is suppressed, not the cause; getSuppressed returns an array of them.", expect="close failed"),
            concept("Which line can leak a file handle if the second constructor throws?",
                    ["try (var in = new ObjectInputStream(new FileInputStream(f))) { ... }",
                     "try (var fin = new FileInputStream(f); var in = new ObjectInputStream(fin)) { ... }",
                     "try (var fin = new FileInputStream(f)) { ... }",
                     "None of them; the garbage collector closes it"], 0,
                    "Only the outer object is a declared resource. ObjectInputStream's constructor reads a header and can throw, leaving the inner FileInputStream open."),
            order("Put the lines in order: copy one line with both streams closed automatically, printing `copied`.", [
                "try (var in = new java.io.BufferedReader(new java.io.StringReader(\"UPI 250\"));",
                "     var out = new java.io.StringWriter()) {",
                "    out.write(in.readLine());",
                "    System.out.println(out.toString().isEmpty() ? \"empty\" : \"copied\");",
                "}",
            ], "Declare both resources in the parentheses, use them in the body, and they close in reverse order.", expect="copied"),
        ],
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-14.html#jls-14.20.3",
        hook=hook(
            "Try-with-resources is a hotel checkout desk: whatever happens on your trip, the desk takes back every room key in reverse order before you leave, and if a key breaks it notes it on your bill instead of forgetting why you checked out early.",
            "If it's AutoCloseable, open it in try (...). Never return from finally.",
        ),
    ),
    topic(
        "java-exc-practice", "Exception best practices and traps", "interview", 3, 5, 25,
        covers=[
            "Don't swallow exceptions: empty catch, return null, printStackTrace",
            "Exception cost: stack trace capture, and stack-trace-free exceptions",
            "Exceptions for control flow and why it's an anti-pattern",
            "Which exceptions to catch: specific types, boundaries, InterruptedException, helpful NPE messages",
            "Logging and rethrowing once",
            "Interview output questions with finally: return values, mutation, overrides, System.exit",
        ],
        brief=md("""
            - Never leave a `catch` empty or just `return null`. Handle it, or add context and rethrow. `printStackTrace()` bypasses your logs.
            - Catch the **specific** type at the layer that can do something about it (retry, fallback, a clear message). Catch broad `Exception` only at boundaries: a request handler, a job runner, `main`.
            - Don't catch `NullPointerException` or index errors; fix the bug. Java 14+ messages say what was null.
            - `InterruptedException`: rethrow it or call `Thread.currentThread().interrupt()`.
            - **Log or rethrow, not both.** Log once, where it's handled.
            - Creating an exception captures the stack trace, which costs time proportional to stack depth. Fine for rare failures, bad in hot loops.
            - Don't use exceptions as loop exits or normal outcomes.
            - `return x;` in `try` with `x = 5;` in `finally` still returns the old primitive value.
            - **Trap:** an NPE in production logs with no stack trace is the JIT's fast throw, not a missing log line.
        """),
        deep=md("""
            ### Don't swallow
            ```java
            try {
                ledger.post(entry);
            } catch (Exception e) {
                // ignore
            }
            ```

            The entry is now missing and nothing says so. The same goes for `catch (...) { return null; }` (the next caller gets an NPE far from the cause) and `e.printStackTrace()` (stderr, no timestamp, no request id). At minimum: log with context and rethrow, or handle it for real. If ignoring is truly correct, catch the narrowest type and write a comment saying why.

            ### Catch what you can handle
            - Catch **specific** exceptions where you can act: retry a `SocketTimeoutException`, fall back to a cache, show "seat already booked".
            - Don't catch `NullPointerException`, `ArrayIndexOutOfBoundsException` or `ClassCastException` to keep going: they are bugs. Since Java 14 (on by default since 15) the NPE message says what was null: `Cannot invoke "String.trim()" because "pan" is null` (a field; local variable names show only when compiled with `-g`, otherwise `<local1>`).
            - Catch `Exception` (not `Throwable`) only at **boundaries**: the HTTP handler that turns it into a 500, the loop in a worker thread, a scheduled job, `main`. Log it there once.
            - **`InterruptedException`** means someone asked this thread to stop. Catching it clears the thread's interrupt flag, so either let it propagate or restore it:

            ```java
            try {
                queue.take();
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();   // keep the signal for the code above
                return;
            }
            ```

            ### Log or rethrow, once
            ```java
            catch (SQLException e) {
                log.error("load failed", e);
                throw new OrderStoreException("load failed", e);   // and the service logs it again, and the controller again
            }
            ```

            Log-and-rethrow at every layer prints the same stack trace three times and makes incidents harder to read. Rule: a layer that can't handle it adds context and rethrows (with the cause); the layer that handles it logs it. One failure, one log entry.

            ### What exceptions cost
            `new Exception()` calls `fillInStackTrace()`, which walks the current thread's stack and records every frame. In a framework with a 150-frame stack that dominates the cost. The throw and catch themselves are cheap once the JIT has compiled the code. So:

            - An exception per failed request is fine.
            - An exception per item in a loop of ten million items is not.
            - Low-latency systems (trading, market data) keep exceptions off the hot path completely and return status codes or result objects.

            You can skip the capture with the protected four-argument constructor:

            ```java
            static final class QuoteRejected extends RuntimeException {
                QuoteRejected() { super("rejected", null, false, false); }   // no suppression, no stack trace
            }
            ```

            HotSpot does something similar by itself: with `-XX:+OmitStackTraceInFastThrow` (the default), after an implicit exception such as an NPE or `ArithmeticException` is thrown many times from the same compiled code, the JVM may throw a preallocated instance with no message and no stack trace. That's why production logs sometimes show a bare `java.lang.NullPointerException`. Look for the first occurrences earlier in the logs, or run with `-XX:-OmitStackTraceInFastThrow` while debugging.

            ### Exceptions as control flow
            ```java
            int i = 0;
            try {
                while (true) total += prices[i++];
            } catch (ArrayIndexOutOfBoundsException e) { }
            ```

            This hides real index bugs, is slower than a normal loop, and confuses readers. Use exceptions for exceptional situations; expected outcomes ("user not found", "end of data") belong in return values, `Optional` or a normal condition. Parsing user input with `Integer.parseInt` inside a `try` is fine because the JDK has no `tryParse`; if a big import has many bad rows, validate them first with a cheap check.

            ### Output questions with finally
            Interviewers love these. Four rules answer almost all of them:

            1. `finally` runs after `try`/`catch` and before the method actually returns or the exception leaves.
            2. `return x;` evaluates `x` **before** `finally` runs. Changing a primitive or reassigning a reference in `finally` doesn't change what's returned; mutating the object it points to does.
            3. A `return` or `throw` in `finally` overrides everything before it.
            4. `System.exit()` in `try` stops the JVM; `finally` doesn't run.

            ```java
            static int f() {
                int x = 1;
                try { return x; }          // the value 1 is saved here
                finally { x = 5; }         // too late to change the result
            }                              // f() returns 1

            static StringBuilder g() {
                StringBuilder sb = new StringBuilder("a");
                try { return sb; }         // the reference is saved
                finally { sb.append("b"); }// the same object is changed
            }                              // g() returns "ab"
            ```

            Use it when: reviewing any `catch` block, in code reviews and interviews alike. Ask: who handles this, who logs it, and does the caller learn what went wrong?
        """),
        interview=[
            card("What's wrong with an empty catch block?",
                 "It hides the failure: the program carries on in a bad state and nobody knows why. Handle it, or add context and rethrow; if ignoring really is correct, catch the narrowest type and comment why.",
                 twists=["Is `catch (Exception e) { return null; }` any better?"]),
            card("Why are exceptions considered expensive, and how do you make them cheaper?",
                 "Constructing one captures the whole stack trace with fillInStackTrace, which costs time proportional to stack depth. The throw itself is cheap once JIT-compiled. Use them only for rare failures, or create exceptions with writableStackTrace=false (or reuse a preallocated one) where they must be fast.",
                 twists=["How would a low-latency trading engine report a rejected order without exceptions on the hot path?"]),
            card("Production logs show `java.lang.NullPointerException` with no message and no stack trace. Why?",
                 "HotSpot's OmitStackTraceInFastThrow optimisation: after the same implicit exception is thrown many times from compiled code, the JVM throws a preallocated instance without a trace. Find the earlier full traces or run with -XX:-OmitStackTraceInFastThrow.",
                 twists=["Why did the first few hundred occurrences have full stack traces?"], trap=True),
            card("How should you handle InterruptedException?",
                 "Either declare it and let it propagate, or catch it and call Thread.currentThread().interrupt() to restore the flag, then stop the work. Catching it clears the flag, so swallowing it makes the thread ignore shutdown requests.",
                 twists=["Your executor's shutdownNow() never stops a worker. What does its catch block probably look like?"]),
            card("Should you log an exception and then rethrow it?",
                 "No: pick one. Log-and-rethrow at each layer produces the same stack trace several times. Layers that can't handle it add context and rethrow with the cause; the boundary that handles it logs it once.",
                 twists=["Where in a Spring Boot service should the single log line usually come from?"]),
            card("`int x = 1; try { return x; } finally { x = 2; }` returns what?",
                 "1. The return value is evaluated and saved before finally runs; reassigning x afterwards doesn't change it. If x were a StringBuilder and finally appended to it, the caller would see the change, because the same object is returned.",
                 twists=["What if finally has `return 2;`?", "What if the try calls System.exit(0) instead?"], trap=True),
        ],
        checks=[
            predict("""
                public class Main {
                    static int f() {
                        int x = 1;
                        try {
                            return x;
                        } finally {
                            x = 5;
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(f());
                    }
                }
                """, ["1", "5", "Error: CompileError", "6"], 0,
                    "The value of x is saved when `return x` runs; changing the local variable in finally doesn't affect it."),
            predict("""
                public class Main {
                    static StringBuilder g() {
                        StringBuilder sb = new StringBuilder("a");
                        try {
                            return sb;
                        } finally {
                            sb.append("b");
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(g());
                    }
                }
                """, ["ab", "a", "b", "Error: CompileError"], 0,
                    "The saved return value is a reference; finally changes the object it points to, so the caller sees \"ab\"."),
            predict("""
                public class Main {
                    static int f() {
                        try {
                            System.out.println("try");
                            return 1;
                        } finally {
                            System.out.println("finally");
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(f());
                    }
                }
                """, ["try\nfinally\n1", "try\n1\nfinally", "try\n1", "finally\ntry\n1"], 0,
                    "finally runs before the method actually returns, so its line prints before main prints the result."),
            predict("""
                try {
                    try {
                        System.out.print("1");
                        throw new RuntimeException();
                    } finally {
                        System.out.print("2");
                    }
                } catch (RuntimeException e) {
                    System.out.print("3");
                } finally {
                    System.out.print("4");
                }
                System.out.println();
                """, ["1234", "1324", "134", "1243"], 0,
                    "The inner finally runs as the exception leaves the inner try, then the outer catch, then the outer finally."),
            concept("Where is a broad `catch (Exception e)` usually the right choice?",
                    ["At a boundary, such as the request handler that turns any failure into an error response and logs it once",
                     "Around each Integer.parseInt call", "Inside every private helper method", "Around code that can only throw IOException"], 0,
                    "Boundaries must not let one failure kill the server or the job loop. Deeper code should catch only what it can handle."),
            predict("""
                public class Main {
                    static final class QuoteRejected extends RuntimeException {
                        QuoteRejected() { super("rejected", null, false, false); }
                    }
                    public static void main(String[] args) {
                        System.out.println(new QuoteRejected().getStackTrace().length);
                        System.out.println(new RuntimeException().getStackTrace().length > 0);
                    }
                }
                """, ["0\ntrue", "1\ntrue", "0\nfalse", "Error: CompileError"], 0,
                    "With writableStackTrace=false the stack trace is never captured, so it's empty; a normal exception records at least the main frame."),
            review("An AI wrote this refund handler. What's the serious problem?", """
                public void refund(String orderId, long paise) {
                    try {
                        gateway.refund(orderId, paise);
                        orders.markRefunded(orderId);
                    } catch (Exception e) {
                        // gateway is flaky, ignore
                    }
                }
                """, ["Line 5-6: the exception is swallowed, so a failed refund looks successful to the caller and leaves no trace",
                      "Line 3: paise should be a double", "Line 4: markRefunded must come before the refund call",
                      "Nothing is wrong"], 0,
                     "The customer never gets the money and nobody can find out why. Catch the specific failure, retry or record it, and tell the caller."),
            review("An AI wrote these two layers. What happens when the database is down?", """
                // OrderRepository
                catch (SQLException e) {
                    log.error("DB error loading order " + id, e);
                    throw new OrderStoreException("load failed: " + id, e);
                }
                // OrderService
                catch (OrderStoreException e) {
                    log.error("Service error", e);
                    throw e;
                }
                """, ["The same failure is logged twice with full traces (and again by the web layer); log once where it's handled",
                      "Line 4: wrapping with a cause is not allowed", "Line 9: rethrowing a caught exception doesn't compile",
                      "Nothing is wrong"], 0,
                     "Log-and-rethrow at every layer floods the logs with duplicates. The repository should only wrap and rethrow."),
            review("An AI wrote this to sum prices quickly. What's wrong?", """
                long total = 0;
                int i = 0;
                try {
                    while (true) total += prices[i++];
                } catch (ArrayIndexOutOfBoundsException e) {
                    // reached the end
                }
                """, ["Line 4-5: an exception is used as the loop exit; it's slower, unclear and hides real index bugs",
                      "Line 1: total should be an int", "Line 4: i++ should be ++i", "Nothing is wrong"], 0,
                     "Write `for (int p : prices) total += p;`. Exceptions are for unexpected situations, not the normal end of data."),
            scenario("A worker thread runs `while (!Thread.currentThread().isInterrupted()) { job = queue.take(); ... }` and catches `InterruptedException` with an empty block. `shutdownNow()` never stops it. Why?",
                     ["Catching InterruptedException cleared the interrupt flag, so the loop condition stays true; restore it with interrupt() or exit",
                      "shutdownNow only works on virtual threads", "queue.take() never throws", "The JVM ignores interrupts in loops"], 0,
                     "Throwing InterruptedException clears the flag. Swallowing it erases the shutdown request."),
            fill("Fill in so `parseOr` falls back to the default and the program prints `42 0`.", """
                public class Main {
                    static int parseOr(String s, int def) {
                        try {
                            return Integer.parseInt(s);
                        } catch (____ e) {
                            return def;
                        }
                    }
                    public static void main(String[] args) {
                        System.out.println(parseOr("42", 0) + " " + parseOr("4x2", 0));
                    }
                }
                """, ["NumberFormatException", "ArithmeticException", "NullPointerException", "IllegalStateException"], 0,
                 "parseInt throws NumberFormatException for bad text; catch that specific type, not a broad one.", expect="42 0"),
            order("Put the lines in order so a bad quantity falls back to 1 and it prints `bad qty, using 1` then `total 250`.", [
                "int qty = 1;",
                "try {",
                "    qty = Integer.parseInt(\"4x2\");",
                "} catch (NumberFormatException e) {",
                "    System.out.println(\"bad qty, using \" + qty);",
                "}",
                "System.out.println(\"total \" + qty * 250);",
            ], "Set the default first, try the parse, report in the catch, then use the value.", expect="bad qty, using 1\ntotal 250"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Throwable.html",
        hook=hook(
            "An exception is a fire alarm. An empty catch is taping over the alarm; log-and-rethrow at every floor is every floor's guard phoning the fire brigade about the same fire. One alarm, one call, from whoever can actually act.",
            "Catch it where you can act, log it once, never tape over it.",
        ),
    ),
]

MEDIA = {
    "java-exc-basics": [
        diagram(
            "The Throwable family",
            "Everything thrown extends Throwable. Errors and RuntimeExceptions are unchecked; every other Exception "
            "is checked, so the compiler makes you catch or declare it.",
            [
                box("thr", "Throwable", 2, 0, "root of all throwables", "name"),
                box("err", "Error", 0, 1, "unchecked, don't catch", "muted"),
                box("exc", "Exception", 3, 1, "checked", "accent"),
                box("oom", "OutOfMemoryError", 0, 2, None, "muted"),
                box("soe", "StackOverflowError", 0, 3, None, "muted"),
                box("rte", "RuntimeException", 2, 2, "unchecked", "object"),
                box("ioe", "IOException", 4, 2, "checked", "accent"),
                box("npe", "NullPointerException", 1, 3, None, "object"),
                box("iae", "IllegalArgumentException", 2, 3, None, "object"),
                box("nfe", "NumberFormatException", 2, 4, None, "object"),
                box("fnf", "FileNotFoundException", 4, 3, "checked", "accent"),
            ],
            [
                arrow("thr", "err"), arrow("thr", "exc"), arrow("err", "oom"), arrow("err", "soe"),
                arrow("exc", "rte"), arrow("exc", "ioe"), arrow("rte", "npe"), arrow("rte", "iae"),
                arrow("iae", "nfe"), arrow("ioe", "fnf"),
            ],
        ),
    ],
    "java-exc-resources": [
        diagram(
            "How try-with-resources runs",
            "Resources open left to right, the body runs, then opened resources close in reverse order. "
            "Only after that do catch and finally run. A close() failure during an exception is attached as suppressed.",
            [
                box("a", "open A", 0, 0, "first resource", "object"),
                box("b", "open B", 1, 0, "second resource", "object"),
                box("body", "try body", 2, 0, "may throw X", "accent"),
                box("cb", "close B", 3, 0, "reverse order", "plain"),
                box("ca", "close A", 4, 0, None, "plain"),
                box("sup", "X.getSuppressed()", 3, 1, "close errors land here", "muted"),
                box("catch", "catch", 4, 1, "resources already closed", "plain"),
                box("fin", "finally", 4, 2, "runs last", "name"),
            ],
            [
                arrow("a", "b"), arrow("b", "body"), arrow("body", "cb"), arrow("cb", "ca"),
                arrow("cb", "sup", "if close throws", True), arrow("ca", "catch"), arrow("catch", "fin"),
            ],
        ),
    ],
}
