from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 10,
    "id": "java-io",
    "title": "I/O, files and networking",
    "goal": "Read and write files, talk HTTP and serialise data.",
}

BASE = "https://docs.oracle.com/en/java/javase/21/docs/api/"

TOPICS = [
    topic(
        "java-io-files", "Files with java.nio.file", "core", 3, 4, 20,
        covers=[
            "Path and Files: Path.of, resolve, normalize, relativize, getFileName, getParent",
            "Reading and writing text and lines: readString, writeString, readAllLines, open options",
            "Walking directories: Files.list, Files.walk, Files.find, and closing the stream",
            "Buffered streams vs Files helpers: when the whole file fits in memory and when it doesn't",
            "Character encodings: bytes vs chars, UTF-8 by default, MalformedInputException, Java 18's UTF-8 default",
            "The old java.io classes: File, byte streams vs character streams, decorators, toPath()",
            "Path traversal: never build a path from user input without checking it",
        ],
        brief=md("""
            - A **`Path`** is just a name (`Path.of("logs", "app.log")`); it doesn't touch the disk. **`Files`** has static methods that do: `exists`, `createDirectories`, `copy`, `move`, `delete`, `size`.
            - Small text files: `Files.readString(p)`, `Files.readAllLines(p)`, `Files.writeString(p, s)`. Writing truncates by default; pass `StandardOpenOption.APPEND` to add.
            - Big files: `Files.lines(p)` (a lazy stream) or `Files.newBufferedReader(p)`, line by line, inside try-with-resources.
            - Folders: `Files.list` (one level), `Files.walk` (whole tree, start folder included), `Files.find` (walk + filter). All return streams that must be closed.
            - `Files` methods use **UTF-8** unless you pass a charset; bad bytes throw `MalformedInputException`. Since Java 18 the old `FileReader`/`FileWriter` default to UTF-8 too.
            - `java.io.File` is the old API: `delete()` returns `false` instead of telling you why. Convert with `file.toPath()`.
            - **Trap:** `path.endsWith(".csv")` compares whole name elements, so it's `false` for `march.csv`. Use `path.toString().endsWith(".csv")`.
        """),
        deep=md("""
            ### Path is a name, Files does the work
            ```java
            Path base = Path.of("data", "orders");          // data/orders (no disk access)
            Path file = base.resolve("2026-12.csv");         // data/orders/2026-12.csv
            file.getFileName();                              // 2026-12.csv
            file.getParent();                                // data/orders
            Path.of("data/upi/../logs").normalize();         // data/logs
            Path.of("/a/b").relativize(Path.of("/a/c/d"));   // ../c/d
            ```

            `Path.of` (Java 11) replaced `Paths.get`. A `Path` can name a file that doesn't exist; only `Files` methods read or change the disk, and they throw specific `IOException` subclasses: `NoSuchFileException`, `FileAlreadyExistsException`, `DirectoryNotEmptyException`, `AccessDeniedException`. That is the main reason to prefer NIO over `java.io.File`, whose `delete()` and `mkdir()` just return `false`.

            Useful rules: `resolve` with an absolute argument returns that argument; `createDirectory` fails if the parent is missing, `createDirectories` makes every missing level; `copy` and `move` refuse to overwrite unless you pass `StandardCopyOption.REPLACE_EXISTING`, and `move` with `ATOMIC_MOVE` renames in one step (write to a temp file, then atomically move it over the real one, so readers never see half a file).

            ### Reading and writing
            ```java
            Path stock = Path.of("stock.txt");
            Files.writeString(stock, "rice 10\\n");                                  // create or truncate
            Files.writeString(stock, "dal 4\\n", StandardOpenOption.APPEND);         // add to the end
            List<String> lines = Files.readAllLines(stock);                          // [rice 10, dal 4]
            ```

            `readString` and `readAllLines` load the whole file into memory. That's perfect for a config file and wrong for a 3 GB log. For big files stream it:

            ```java
            try (Stream<String> lines = Files.lines(Path.of("upi-2026.log"))) {
                long failed = lines.filter(l -> l.contains("FAILED")).count();
            }
            ```

            `Files.lines` reads lazily and keeps the file open until the stream is closed, so the try-with-resources is not optional. `Files.newBufferedReader` and `newBufferedWriter` give the same thing as a classic loop with `readLine()`, which returns `null` at the end and strips the line terminator.

            ### Walking folders
            ```java
            try (Stream<Path> s = Files.walk(Path.of("logs"))) {
                long logs = s.filter(Files::isRegularFile)
                             .filter(p -> p.toString().endsWith(".log"))
                             .count();
            }
            ```

            `walk` is depth-first and includes the starting folder; pass a max depth as a second argument. The order of entries inside a folder is whatever the OS returns, so sort if you print them. To delete a tree, delete children before parents: `walk(...).sorted(Comparator.reverseOrder())`. For full control (skip a subtree, handle errors per file) implement `FileVisitor` and call `Files.walkFileTree`.

            ### Bytes, characters and encodings
            Files hold **bytes**. A `String` holds **chars**. An encoding maps one to the other. `"₹500"` is 4 chars but 6 bytes in UTF-8, because `₹` takes 3 bytes. Read UTF-8 bytes as ISO-8859-1 and you get mojibake like `â‚¹`.

            - Every `Files` text method defaults to UTF-8 and is **strict**: invalid bytes throw `MalformedInputException`.
            - `new String(bytes, UTF_8)` is **lenient**: invalid bytes become `\\uFFFD`.
            - Before Java 18, `FileReader`, `FileWriter` and `new String(bytes)` used the platform default (often Windows-1252 on Windows), so the same program behaved differently on a laptop and a Linux server. JEP 400 made UTF-8 the default everywhere. Still pass the charset explicitly in shared code.

            ### The old java.io world
            `java.io` splits into **byte streams** (`InputStream`/`OutputStream`: `FileInputStream`, `BufferedInputStream`, `DataInputStream`) and **character streams** (`Reader`/`Writer`: `FileReader`, `BufferedReader`, `PrintWriter`). `InputStreamReader` is the bridge that decodes bytes into chars. They are built as **decorators**: each wrapper adds one feature.

            ```java
            try (BufferedReader r = new BufferedReader(
                    new InputStreamReader(new FileInputStream("old.txt"), StandardCharsets.UTF_8))) { ... }
            ```

            An unbuffered `FileInputStream.read()` makes one system call per byte; `BufferedInputStream` reads 8 KB at a time. You'll still meet `java.io` in older code, in sockets and in `System.in`, so know both.

            ### Path traversal
            ```java
            Path base = Path.of("/srv/invoices").toAbsolutePath().normalize();
            Path asked = base.resolve(userName).normalize();
            if (!asked.startsWith(base)) throw new SecurityException("outside invoices");
            ```

            Without the check, a user who sends `../../etc/passwd` reads any file the server can.

            Use it when: any program reads config, writes reports, processes logs or uploads. Small file: `readString`. Big file: `lines` or a buffered reader. Always name the charset.
        """),
        interview=[
            card("How would you count the lines containing ERROR in a 20 GB log file in Java?",
                 "Stream it instead of loading it: `try (Stream<String> s = Files.lines(path)) { s.filter(l -> l.contains(\"ERROR\")).count(); }` or a `BufferedReader` loop. Memory stays constant; `readAllLines` would throw OutOfMemoryError.",
                 twists=["What goes wrong if you forget the try-with-resources around `Files.lines`?",
                         "The file is on a slow network drive and you need it faster. What would you try? (Bigger buffers, parallel chunked reads with FileChannel, or doing the work where the file lives.)"]),
            card("What is the difference between byte streams and character streams?",
                 "Byte streams (`InputStream`/`OutputStream`) move raw bytes and suit images, zips and network data. Character streams (`Reader`/`Writer`) move chars and apply an encoding. `InputStreamReader`/`OutputStreamWriter` bridge the two with a charset.",
                 twists=["Why did the same `FileReader` code show `?` for ₹ on a Windows laptop but work on the Linux server (before Java 18)?"]),
            card("Why prefer `java.nio.file.Files` over `java.io.File`?",
                 "Files throws precise exceptions (NoSuchFileException, AccessDeniedException) where File returns false, supports symbolic links, file attributes, atomic moves, directory streams and charsets, and works with any FileSystem (zip files, in-memory). Path is also immutable and composable.",
                 twists=["`new File(\"x\").delete()` returns false. Name three reasons it might have failed. Why can't you tell which?"]),
            card("`Path.of(\"bill.pdf\").endsWith(\".pdf\")` returns what?",
                 "`false`. Path.endsWith compares name elements, not characters, so it asks whether the last element is exactly `.pdf`. Use `getFileName().toString().endsWith(\".pdf\")`.",
                 twists=["Then what does `Path.of(\"a/bill.pdf\").endsWith(\"bill.pdf\")` return?"], trap=True),
            card("A user sends a file name to download. How do you stop path traversal?",
                 "Resolve the name against a fixed base directory, normalize it, and check `resolved.startsWith(base)` before opening. Better still, never take paths from users; look files up by an id in the database.",
                 twists=["Is checking `name.contains(\"..\")` enough? (No: encoded forms, absolute paths and symlinks still get through.)"]),
            card("How do you write a file so that a reader never sees it half-written?",
                 "Write to a temporary file in the same directory, flush and close it, then `Files.move(tmp, target, ATOMIC_MOVE, REPLACE_EXISTING)`. A rename within one file system is atomic, so readers see the old file or the new one.",
                 twists=["Why must the temp file be on the same file system as the target?"]),
        ],
        checks=[
            predict("""
                import java.nio.file.*;

                public class Main {
                    public static void main(String[] args) {
                        Path p = Path.of("data/upi/../logs/app.log");
                        System.out.println(p.getFileName());
                        System.out.println(p.normalize());
                        System.out.println(p.normalize().getParent());
                    }
                }
                """, ["app.log\ndata/logs/app.log\ndata/logs", "app.log\ndata/upi/../logs/app.log\ndata/upi/../logs",
                      "data/logs/app.log\ndata/logs/app.log\ndata", "Error: NoSuchFileException"], 0,
                    "Path methods only work on the name; normalize removes `upi/..`. Nothing touches the disk, so a missing folder doesn't matter.",
                    prompt="What does this print on Linux or macOS?"),
            concept("Which statement about `Path` and `Files` is true?",
                    ["`Path.of(\"x/y.txt\")` succeeds even if the folder doesn't exist; `Files.readString` on it throws NoSuchFileException",
                     "`Path.of` checks that the file exists and throws if not",
                     "`Files.readString` returns null for a missing file",
                     "`Path` objects are mutable, so `resolve` changes the original"], 0,
                    "A Path is an immutable name with no disk access. Files methods touch the disk and throw specific IOExceptions when something is missing."),
            predict("""
                import java.nio.file.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Path p = Path.of("stock.txt");
                        Files.writeString(p, "rice 10\\n");
                        Files.writeString(p, "dal 4\\n", StandardOpenOption.APPEND);
                        Files.writeString(p, "sugar 2\\n");
                        System.out.println(Files.readAllLines(p));
                    }
                }
                """, ["[sugar 2]", "[rice 10, dal 4, sugar 2]", "[rice 10, dal 4]", "[dal 4, sugar 2]"], 0,
                    "Without options, writeString uses CREATE, TRUNCATE_EXISTING and WRITE, so the third call wipes what was there."),
            predict("""
                import java.nio.file.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Path p = Path.of("ghost.txt");
                        System.out.println(Files.deleteIfExists(p));
                        System.out.println(new java.io.File("ghost.txt").delete());
                        Files.delete(p);
                        System.out.println("done");
                    }
                }
                """, ["false\nfalse\nError: NoSuchFileException", "false\nfalse\ndone", "true\ntrue\ndone", "Error: NoSuchFileException"], 0,
                    "deleteIfExists and File.delete both return false quietly; Files.delete throws NoSuchFileException, which says exactly what went wrong."),
            predict("""
                import java.nio.file.*;
                import java.util.stream.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Files.createDirectories(Path.of("logs/2026/12"));
                        Files.writeString(Path.of("logs/a.log"), "x");
                        Files.writeString(Path.of("logs/2026/12/b.log"), "yy");
                        Files.writeString(Path.of("logs/2026/notes.txt"), "zzz");
                        try (Stream<Path> all = Files.walk(Path.of("logs"));
                             Stream<Path> top = Files.list(Path.of("logs"))) {
                            System.out.println(all.count() + " " + top.count());
                        }
                    }
                }
                """, ["6 2", "3 2", "6 6", "5 2"], 0,
                    "walk includes the start folder: logs, logs/2026, logs/2026/12 and three files make 6. list sees only a.log and 2026."),
            predict("""
                import java.nio.charset.StandardCharsets;

                public class Main {
                    public static void main(String[] args) {
                        String s = "\\u20B9500";   // the rupee sign, then 500
                        System.out.println(s.length() + " " + s.getBytes(StandardCharsets.UTF_8).length);
                    }
                }
                """, ["4 6", "4 4", "6 6", "5 8"], 0,
                    "The rupee sign is one char in Java but three bytes in UTF-8. Lengths in chars and in bytes are different questions."),
            predict("""
                import java.nio.file.*;
                import java.nio.charset.StandardCharsets;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        byte[] bad = {72, 105, (byte) 0xC3};       // "Hi" and half a character
                        Path p = Path.of("bad.txt");
                        Files.write(p, bad);
                        System.out.println(new String(bad, StandardCharsets.UTF_8).length());
                        System.out.println(Files.readString(p).length());
                    }
                }
                """, ["3\nError: MalformedInputException", "3\n3", "2\n2", "Error: MalformedInputException"], 0,
                    "new String replaces the broken byte with U+FFFD (lenient); Files.readString refuses invalid UTF-8 and throws (strict)."),
            order("Put the lines in order so it counts the non-empty lines and prints `3`.", [
                "java.io.BufferedReader r = new java.io.BufferedReader(new java.io.StringReader(\"upi\\nneft\\n\\nimps\\n\"));",
                "int n = 0; String line;",
                "while ((line = r.readLine()) != null) {",
                "    if (!line.isBlank()) n++;",
                "}",
                "System.out.println(n);",
            ], "Open the reader, set up the counter and the line variable, loop until readLine returns null (the end), then print. The empty line is skipped by isBlank.", expect="3"),
            review("An AI wrote this download handler for invoices. What's the serious problem?", """
                Path base = Path.of("/srv/invoices");

                byte[] download(String fileName) throws IOException {
                    Path p = base.resolve(fileName);
                    return Files.readAllBytes(p);
                }
                """, ["Line 4: fileName like `../../etc/passwd` escapes the folder; normalize and check startsWith(base)",
                      "Line 5: readAllBytes can't read PDFs", "Line 1: Path.of needs a file, not a folder", "Nothing is wrong"], 0,
                   "resolve happily joins `..` segments. Normalise the result and refuse anything outside the base, or look files up by id."),
            review("An AI wrote this to count failed UPI payments in a daily log. What's wrong?", """
                long countFailed(Path log) throws IOException {
                    return Files.lines(log)
                                .filter(l -> l.contains("FAILED"))
                                .count();
                }
                """, ["Line 2: the stream is never closed, so each call leaks an open file handle",
                      "Line 2: Files.lines loads the whole file into memory", "Line 3: contains is case-insensitive",
                      "Nothing is wrong"], 0,
                   "Files.lines holds the file open until close(). Called in a loop on a server, it runs out of file descriptors. Wrap it in try-with-resources."),
            scenario("A nightly job reads `settlement.csv` (3 GB) with `Files.readAllLines` and crashes with OutOfMemoryError. What's the fix?",
                     ["Process it line by line with Files.lines or a BufferedReader in try-with-resources",
                      "Increase -Xmx until it fits", "Use Files.readString instead", "Split the job into more threads"], 0,
                     "readAllLines and readString both hold the whole file. Streaming keeps memory flat however big the file gets."),
            fill("Fill in the blank so the program prints `[chai 20, samosa 15]`.", """
                import java.nio.file.*;
                import java.util.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Path menu = Path.of("menu.txt");
                        Files.write(menu, List.of("chai 20", "samosa 15"));
                        System.out.println(Files.____(menu));
                    }
                }
                """, ["readAllLines", "readString", "size", "lines"], 0,
                 "readAllLines returns a List<String> without line terminators. readString would print the raw text with newlines; lines returns a Stream.",
                 expect="[chai 20, samosa 15]"),
        ],
        docs=BASE + "java.base/java/nio/file/Files.html",
        hook=hook(
            "A Path is the address written on an envelope; writing it doesn't build the house. Files is the postman who actually walks there, and when the house is missing he tells you exactly why instead of shrugging.",
            "Path names it, Files touches the disk. Small file: read it all. Big file: stream it.",
        ),
    ),
    topic(
        "java-io-serialization", "Serialization and JSON", "interview", 2, 5, 25,
        covers=[
            "Java serialization (ObjectOutputStream/ObjectInputStream) and why it is a security risk: gadget chains, ObjectInputFilter (JEP 290, JEP 415)",
            "Serializable, serialVersionUID, transient; static fields aren't saved; constructors don't run (except the first non-serializable parent's no-arg one)",
            "readResolve for singletons, and why enums are serialization-safe",
            "JSON with Jackson or Gson: ObjectMapper, unknown properties, @JsonIgnore, polymorphic typing risks",
            "Records and JSON: canonical constructor, validation runs on the way in",
            "Binary formats: Protobuf field numbers, size and speed vs JSON, Avro and schema registries",
            "Versioning data: add optional fields, never reuse numbers or names, tolerant readers",
        ],
        brief=md("""
            - **Java serialization** writes an object graph to bytes with `ObjectOutputStream`; the class must implement `Serializable` (every field too, unless `transient`).
            - Deserializing untrusted bytes is a **remote-code-execution risk**: `readObject` runs library code ("gadget chains") before your cast. Never accept it from outside; if forced, set an `ObjectInputFilter`.
            - `serialVersionUID` is the class's version stamp. Leave it out and the JVM computes one, so adding a method breaks old data with `InvalidClassException`.
            - `transient` and `static` fields aren't saved; `transient` ones come back as `null`/`0`.
            - Constructors don't run on deserialization; **records** are the exception: their canonical constructor runs, so validation applies.
            - Between services use **JSON** (Jackson, Gson) or **Protobuf** (smaller, faster, needs a schema). Evolve data by adding optional fields; never reuse a field number.
            - **Trap:** Jackson's `ObjectMapper` fails on unknown JSON fields by default, so a server adding one field breaks old clients. Turn off `FAIL_ON_UNKNOWN_PROPERTIES` or use `@JsonIgnoreProperties(ignoreUnknown = true)`.
        """),
        deep=md("""
            ### Built-in serialization
            ```java
            record Fare(String route, int rupees) implements Serializable {}

            var bytes = new ByteArrayOutputStream();
            try (var out = new ObjectOutputStream(bytes)) { out.writeObject(new Fare("DEL-BOM", 4500)); }
            try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
                Fare back = (Fare) in.readObject();           // Fare[route=DEL-BOM, rupees=4500]
            }
            ```

            The stream stores the class name, its `serialVersionUID`, every non-`transient`, non-`static` field and the objects they point to, with shared references and cycles kept intact. Rules interviewers probe:

            - A field whose type isn't `Serializable` throws `NotSerializableException` at write time. Mark it `transient` (a DB connection, a logger, a cache) and rebuild it after reading.
            - For an ordinary class, **no constructor of the class runs** on the way back; the JVM allocates the object and fills the fields. The no-arg constructor of the first **non-serializable** superclass does run, which is why that class must have one.
            - **Records** are different: they're rebuilt through the canonical constructor, so the checks in a compact constructor run for incoming data too.
            - A serialized singleton comes back as a second instance unless you add `readResolve()` returning the real one. Enums are serialized by name and are always safe.
            - `Externalizable` lets you write the bytes yourself, and calls the public no-arg constructor.

            ### serialVersionUID
            On read, the stream's UID must equal the local class's UID, or you get `InvalidClassException`. Without an explicit `private static final long serialVersionUID = 1L;` the JVM hashes the class's structure (name, fields, methods, interfaces), so a harmless refactor makes yesterday's cached bytes unreadable. Declare it, and bump it only when old data really can't be read.

            ### Why it's dangerous
            `ObjectInputStream.readObject()` reads a class name from the stream, loads that class and calls its `readObject`, `readResolve` and similar hooks **before** your cast runs. Attackers chain such hooks in ordinary libraries on the classpath into a "gadget chain" that ends in running a command. The 2015 Apache Commons Collections gadget hit WebLogic, JBoss and Jenkins this way, and serialization bugs filled Java's security bulletins for years.

            Defences, best first: don't deserialize data from outside your process; use a data format (JSON, Protobuf) that only builds the types you name; if you can't avoid it, set an allow-list with **`ObjectInputFilter`** (Java 9, JEP 290), for example `ObjectInputFilter.Config.createFilter("com.shop.model.*;java.base/*;!*")`, and since Java 17 a JVM-wide filter factory (JEP 415).

            ### JSON with Jackson and Gson
            ```java
            ObjectMapper mapper = new ObjectMapper()
                    .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
            record Order(String id, int amount, @JsonIgnore String internalNote) {}
            String json = mapper.writeValueAsString(new Order("A1", 499, "vip"));   // {"id":"A1","amount":499}
            Order o = mapper.readValue("{\\"id\\":\\"A1\\",\\"amount\\":499,\\"coupon\\":\\"DIWALI\\"}", Order.class);
            ```

            - **Jackson** (used by Spring Boot) is the de facto standard; **Gson** is smaller and common on Android. Both have supported records since Jackson 2.12 and Gson 2.10.
            - Jackson **fails on unknown properties by default**; Spring Boot's own `ObjectMapper` turns that off. Know which one you have.
            - Don't enable global **default typing** (`activateDefaultTyping`) on untrusted input: putting class names in JSON brings back the gadget-chain problem. For polymorphism, use `@JsonTypeInfo` with a fixed list of `@JsonSubTypes`.
            - JSON has no integer type limit, but JavaScript reads numbers as doubles, so send 64-bit ids and money in paise as strings or check the range.

            ### Protobuf and other binary formats
            ```proto
            message Payment {
              string upi_id = 1;
              int64 amount_paise = 2;
              reserved 3;            // was "note"; never reuse 3
              optional string merchant = 4;
            }
            ```

            Protobuf sends **field numbers and values**, not names, so messages are much smaller than JSON and faster to parse, with generated, typed classes. gRPC uses it by default. The cost: you need the `.proto` schema to read anything. In proto3, a plain scalar left at its default (0, "") isn't sent, so you can't tell 0 from "not set" unless the field is `optional`. Avro (with a schema registry, common with Kafka) and MessagePack are the other names you'll hear.

            ### Versioning data
            Data outlives code. Old messages sit in Kafka, caches and phones running last year's app.

            | change | JSON with tolerant readers | Protobuf |
            |---|---|---|
            | add a field | safe if readers ignore unknown fields and give a default | safe |
            | remove a field | safe if readers don't require it | safe; mark its number `reserved` |
            | rename | breaks readers | safe (only the number travels) |
            | change type | breaks | mostly breaks |

            Use it when: JSON for public and browser-facing APIs, Protobuf for high-volume service-to-service traffic, built-in serialization only for trusted, short-lived data inside one system, and preferably not at all.
        """),
        interview=[
            card("Why is Java's built-in deserialization considered a security risk?",
                 "`readObject` loads whatever class the bytes name and runs its deserialization hooks before your code sees the object. Attackers chain hooks in common libraries (gadget chains) into remote code execution. Never deserialize untrusted bytes; if forced, use an `ObjectInputFilter` allow-list.",
                 twists=["Your service only casts the result to `Order`. Why doesn't the cast protect you?",
                         "Which JEPs added deserialization filters, and what do they let you do?"]),
            card("What is `serialVersionUID` and what happens if you don't declare it?",
                 "It's the version stamp checked on read; a mismatch throws `InvalidClassException`. Without it the JVM computes one from the class structure, so adding a method or field can break reading old data. Declare it explicitly.",
                 twists=["You added a getter to a class and now cached sessions fail to load. Why?"]),
            card("Is a class's constructor called during deserialization?",
                 "Not for a normal `Serializable` class: fields are filled directly. The no-arg constructor of the first non-serializable superclass runs. Records are rebuilt through their canonical constructor, and `Externalizable` classes through their public no-arg constructor.",
                 twists=["Why must the first non-serializable parent have an accessible no-arg constructor?",
                         "You validate in a constructor. Can bad serialized data bypass it? (Yes for classes, no for records.)"], trap=True),
            card("What's the difference between `transient` and `static` for serialization?",
                 "Neither is written. `transient` is an instance field that comes back as its default (`null`, `0`, `false`). `static` belongs to the class, so after reading you see whatever the class currently holds.",
                 twists=["After deserializing, a `transient final` field is null. Why doesn't `final` save you?"]),
            card("How do you keep a serializable singleton a singleton?",
                 "Add `private Object readResolve() { return INSTANCE; }` so the deserialized copy is replaced. Simpler: make it a single-element enum, which is serialized by name and can't be duplicated.",
                 twists=["Does readResolve protect against reflection attacks too?"]),
            card("Two services exchange 200,000 messages a second. JSON or Protobuf?",
                 "Protobuf: smaller payloads, faster parsing, typed generated code and safe evolution through field numbers. JSON is easier to debug and needed for browsers, so many systems use JSON at the edge and Protobuf (often gRPC) inside.",
                 twists=["You rename a Protobuf field. Do old clients break? And if you change its number?"]),
        ],
        checks=[
            predict("""
                import java.io.*;

                public class Main {
                    static class Login implements Serializable {
                        String user = "asha";
                        transient String otp = "4821";
                    }

                    public static void main(String[] args) throws Exception {
                        var bytes = new ByteArrayOutputStream();
                        try (var out = new ObjectOutputStream(bytes)) { out.writeObject(new Login()); }
                        try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
                            Login l = (Login) in.readObject();
                            System.out.println(l.user + " " + l.otp);
                        }
                    }
                }
                """, ["asha null", "asha 4821", "null null", "Error: NotSerializableException"], 0,
                    "transient fields are skipped, and since no constructor or field initialiser runs on the way back, otp stays null."),
            predict("""
                import java.io.*;

                public class Main {
                    static class Base {
                        Base() { System.out.println("Base()"); }
                    }
                    static class Ticket extends Base implements Serializable {
                        Ticket() { System.out.println("Ticket()"); }
                    }

                    public static void main(String[] args) throws Exception {
                        var bytes = new ByteArrayOutputStream();
                        try (var out = new ObjectOutputStream(bytes)) { out.writeObject(new Ticket()); }
                        System.out.println("--");
                        try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
                            in.readObject();
                        }
                    }
                }
                """, ["Base()\nTicket()\n--\nBase()", "Base()\nTicket()\n--\nBase()\nTicket()", "Base()\nTicket()\n--", "Base()\nTicket()\n--\nTicket()"], 0,
                    "Deserialization skips the Serializable class's constructor but runs the no-arg constructor of the first non-serializable superclass."),
            predict("""
                import java.io.*;

                public class Main {
                    record Fare(String route, int rupees) implements Serializable {
                        Fare {
                            if (rupees <= 0) throw new IllegalArgumentException("bad fare");
                            System.out.println("checked " + route);
                        }
                    }

                    public static void main(String[] args) throws Exception {
                        var bytes = new ByteArrayOutputStream();
                        try (var out = new ObjectOutputStream(bytes)) { out.writeObject(new Fare("DEL-BOM", 4500)); }
                        try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
                            System.out.println(in.readObject());
                        }
                    }
                }
                """, ["checked DEL-BOM\nchecked DEL-BOM\nFare[route=DEL-BOM, rupees=4500]", "checked DEL-BOM\nFare[route=DEL-BOM, rupees=4500]",
                      "Fare[route=DEL-BOM, rupees=4500]", "Error: InvalidClassException"], 0,
                    "Records are deserialized through the canonical constructor, so the compact constructor's checks run again for incoming data."),
            predict("""
                import java.io.*;

                public class Main {
                    static class Wallet { int balance = 100; }
                    static class Account implements Serializable {
                        String upi = "asha@okbank";
                        Wallet wallet = new Wallet();
                    }

                    public static void main(String[] args) throws Exception {
                        try (var out = new ObjectOutputStream(new ByteArrayOutputStream())) {
                            System.out.println("writing");
                            out.writeObject(new Account());
                            System.out.println("written");
                        }
                    }
                }
                """, ["writing\nError: NotSerializableException", "writing\nwritten", "Error: CompileError", "writing\nError: InvalidClassException"], 0,
                    "Account is Serializable but its Wallet field isn't. The check happens at write time, for every object reachable from the one you write."),
            concept("A class implements `Serializable` but declares no `serialVersionUID`. You add one new method and redeploy. What happens to objects serialized by the old version?",
                    ["Reading them throws InvalidClassException, because the computed UID changed",
                     "They load fine; only fields affect compatibility", "The new method is skipped and they load",
                     "The JVM migrates them automatically"], 0,
                    "The default UID is a hash of the class's structure, methods included. Declare the UID yourself so compatible changes stay compatible."),
            concept("In a proto3 message, which change is safe for clients still running the old schema?",
                    ["Add a new field with a new number", "Reuse the number of a field you deleted for a new field",
                     "Change field 2 from int64 to string", "Renumber fields to keep them in order"], 0,
                    "Old readers skip unknown numbers. Reusing or renumbering makes old bytes decode into the wrong field; mark deleted numbers `reserved`."),
            review("An AI wrote this endpoint to receive a cart from the mobile app. What's the serious problem?", """
                @PostMapping("/cart")
                public String save(HttpServletRequest req) throws Exception {
                    try (var in = new ObjectInputStream(req.getInputStream())) {
                        Cart cart = (Cart) in.readObject();
                        return repo.save(cart).id();
                    }
                }
                """, ["Line 4: deserializing client bytes allows gadget-chain remote code execution; accept JSON instead",
                      "Line 3: the stream should not be closed", "Line 4: the cast should use instanceof first", "Nothing is wrong"], 0,
                   "readObject runs attacker-chosen class code before the cast is checked. Take JSON with a fixed target type, or at minimum an ObjectInputFilter allow-list."),
            review("An AI wrote this Jackson setup for a public API that accepts shapes. What's the risk?", """
                ObjectMapper mapper = new ObjectMapper();
                mapper.activateDefaultTyping(
                        mapper.getPolymorphicTypeValidator(),
                        ObjectMapper.DefaultTyping.EVERYTHING);
                Shape s = mapper.readValue(body, Shape.class);
                """, ["Lines 2-4: JSON can now name any class to build, which reopens gadget-chain attacks; use @JsonTypeInfo with fixed @JsonSubTypes",
                      "Line 5: readValue can't read interfaces", "Line 1: ObjectMapper isn't thread-safe, so it must be created per request",
                      "Nothing is wrong"], 0,
                   "Default typing trusts class names from the input. A closed list of subtypes keeps polymorphism without letting the client choose classes. (A configured ObjectMapper is thread-safe and should be shared.)"),
            scenario("The backend team adds a `cashback` field to the order JSON. Overnight, the old Android app's Jackson parsing starts throwing `UnrecognizedPropertyException`. What's the right fix?",
                     ["Make clients ignore unknown fields (`@JsonIgnoreProperties(ignoreUnknown = true)` or disable FAIL_ON_UNKNOWN_PROPERTIES) and treat added fields as optional",
                      "Never add fields to an API", "Switch the API to Java serialization", "Rename the field until it parses"], 0,
                     "A tolerant reader lets the server evolve. Jackson's plain ObjectMapper is strict by default; Spring Boot's is not."),
            scenario("Redis caches user sessions as Java-serialized objects. After a release, every request fails with `InvalidClassException: local class incompatible`. What happened and what's the quickest safe recovery?",
                     ["The class's computed serialVersionUID changed; clear or version the cache keys and declare an explicit UID",
                      "Redis corrupted the data; restore a backup", "The JVM version changed the byte order", "transient fields were added; remove them"], 0,
                     "Without an explicit UID any structural change breaks old bytes. Cached data can be rebuilt, so flush it; then declare the UID, or cache JSON instead."),
            fill("Fill in the blank so the program prints `asha null`.", """
                import java.io.*;

                public class Main {
                    static class Login implements Serializable {
                        String user;
                        ____ String otp;
                        Login(String u, String o) { user = u; otp = o; }
                    }

                    public static void main(String[] args) throws Exception {
                        var bytes = new ByteArrayOutputStream();
                        try (var out = new ObjectOutputStream(bytes)) { out.writeObject(new Login("asha", "4821")); }
                        try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
                            Login l = (Login) in.readObject();
                            System.out.println(l.user + " " + l.otp);
                        }
                    }
                }
                """, ["transient", "static", "final", "volatile"], 0,
                 "transient skips the field. static isn't serialized either, but the class still holds \"4821\", so it prints that; final and volatile fields are saved normally.",
                 expect="asha null"),
            order("Put the lines in order to copy a list through Java serialization and print `[chai, vada]`.", [
                "var bytes = new java.io.ByteArrayOutputStream();",
                "try (var out = new java.io.ObjectOutputStream(bytes)) { out.writeObject(List.of(\"chai\", \"vada\")); }",
                "var in = new java.io.ObjectInputStream(new java.io.ByteArrayInputStream(bytes.toByteArray()));",
                "Object back = in.readObject();",
                "System.out.println(back);",
            ], "Create the byte buffer, write the object into it, open an input stream over those bytes, read the object back, then print it.",
                expect="[chai, vada]"),
        ],
        docs=BASE + "java.base/java/io/ObjectInputFilter.html",
        hook=hook(
            "Java serialization is a parcel that carries its own assembly instructions: whoever opens it follows them blindly, so a stranger's parcel can make you build anything. JSON is a filled-in form: you decide what each box means.",
            "Never deserialize strangers' bytes. Send data, not objects.",
        ),
    ),
    topic(
        "java-io-http", "HTTP clients and networking", "core", 3, 5, 25,
        covers=[
            "java.net.http.HttpClient (Java 11): build once and share, HttpRequest, BodyHandlers; it doesn't throw on 4xx/5xx and doesn't follow redirects by default",
            "Sync vs async requests: send vs sendAsync and CompletableFuture; virtual threads make blocking calls cheap",
            "Sockets basics: ServerSocket, Socket, TCP as a byte stream, message framing, UDP",
            "Timeouts and retries: connect vs request timeout, idempotency keys, exponential backoff with jitter, Retry-After",
            "URL encoding: URLEncoder (form encoding, space as +) vs URI's percent-encoding, encoding each query value",
            "REST calls in interviews: status codes, pagination, rate limits, and older clients (HttpURLConnection, OkHttp, Spring RestClient)",
        ],
        brief=md("""
            - **`HttpClient`** (Java 11) does HTTP/1.1 and HTTP/2. Build it once, share it (it's thread-safe), and build an `HttpRequest` per call.
            - `client.send(req, BodyHandlers.ofString())` blocks; `sendAsync` returns a `CompletableFuture`. With virtual threads (Java 21) plain blocking `send` scales fine.
            - It **doesn't throw on 404 or 500**: check `response.statusCode()`. It **doesn't follow redirects** unless you set `followRedirects(Redirect.NORMAL)`.
            - Set a **connect timeout** on the client and a **request timeout** on each request; with none, a stuck server can hang a thread forever.
            - Retry only idempotent calls (GET, PUT, DELETE) or calls carrying an **idempotency key**; back off exponentially with jitter.
            - Encode every query value: `URLEncoder.encode(v, UTF_8)` (space becomes `+`).
            - A `Socket` is a TCP byte stream with no message boundaries; you add framing (newline or length prefix).
            - **Trap:** `URI.create("https://api.x.com/v1").resolve("orders")` gives `/orders`, not `/v1/orders`. A base URI needs a trailing slash.
        """),
        deep=md("""
            ### The modern client
            ```java
            HttpClient client = HttpClient.newBuilder()
                    .connectTimeout(Duration.ofSeconds(2))
                    .followRedirects(HttpClient.Redirect.NORMAL)
                    .build();                                      // once, shared by the whole app

            HttpRequest req = HttpRequest.newBuilder(URI.create("https://api.example.com/v1/orders/7"))
                    .header("Accept", "application/json")
                    .timeout(Duration.ofSeconds(3))
                    .GET()
                    .build();

            HttpResponse<String> res = client.send(req, HttpResponse.BodyHandlers.ofString());
            if (res.statusCode() != 200) throw new IllegalStateException("orders API said " + res.statusCode());
            String json = res.body();
            ```

            `HttpClient` arrived in Java 11 (it was incubating in 9). The client holds a connection pool and threads, so creating one per request wastes sockets; since Java 21 it is `AutoCloseable` for clean shutdown. Requests are immutable and reusable. The defaults surprise people: HTTP/2 is tried first, redirects are **not** followed, there is **no** request timeout, and a 500 is a normal response, not an exception. Network failures throw `IOException` subtypes such as `ConnectException` and `HttpTimeoutException`. Headers the client manages itself (`Content-Length`, `Host`, `Connection`) are rejected with `IllegalArgumentException` if you set them.

            Body handlers pick the result type: `ofString()`, `ofInputStream()` for big downloads, `ofFile(path)`, or `discarding()`. Request bodies come from `BodyPublishers.ofString(json)` or `ofFile(path)`.

            ### Sync or async
            ```java
            CompletableFuture<Integer> status = client
                    .sendAsync(req, HttpResponse.BodyHandlers.discarding())
                    .thenApply(HttpResponse::statusCode);
            ```

            `sendAsync` lets one thread start many calls, which mattered when each blocked platform thread cost a megabyte of stack. With virtual threads, plain `send` inside `Executors.newVirtualThreadPerTaskExecutor()` fans out to thousands of calls in readable code. Pick async in an existing future-based codebase.

            ### Timeouts and retries
            - **Connect timeout**: how long to wait for the TCP (and TLS) connection. **Request timeout**: how long to wait for the response once sent. Set both, and keep an overall deadline when you retry.
            - **What to retry**: connection failures, timeouts, `429 Too Many Requests`, `502`, `503`, `504`. Not `400`, `401`, `403`, `404` or `409`: the same request will fail the same way.
            - **Which calls**: GET, PUT and DELETE are idempotent by definition. A POST that moves money is not: if the response is lost after the bank debited the account, a blind retry pays twice. Payment APIs take an **idempotency key** header so the server can recognise the repeat.
            - **How**: exponential backoff with a cap and random jitter (so a thousand clients don't retry in the same millisecond), a maximum number of attempts, and honour `Retry-After`. Libraries like Resilience4j add circuit breakers that stop calling a service that is clearly down.

            ```java
            long delay = Math.min(capMs, baseMs << attempt);                       // 200, 400, 800 ... capped
            long sleep = ThreadLocalRandom.current().nextLong(delay / 2, delay + 1); // jitter
            ```

            ### URL encoding
            `URLEncoder.encode("chai & samosa", UTF_8)` gives `chai+%26+samosa`. It implements HTML **form** encoding, where a space is `+`; that's right for query values and form bodies but wrong for a path segment, which needs `%20`. The multi-argument `URI` constructors percent-encode a path for you. Encode each value separately (never the whole URL, or `?`, `&` and `=` get encoded too), always pass the charset, and never encode twice (`%20` becomes `%2520`). Unencoded user input in a query string is a classic bug: a search for `tea&coffee` silently adds a parameter. `URI.resolve` follows browser rules, so `.../v1` + `orders` replaces `v1`; write base URIs with a trailing slash.

            ### Sockets in one screen
            ```java
            try (ServerSocket server = new ServerSocket(9000)) {
                while (true) {
                    Socket s = server.accept();                                    // blocks until a client connects
                    Thread.ofVirtual().start(() -> handle(s));                      // one cheap thread per connection
                }
            }
            ```

            TCP delivers an ordered **byte stream**, not messages: two writes of 10 bytes can arrive as one read of 20 or reads of 3 and 17. Protocols add framing: a newline (`BufferedReader.readLine`), or a length prefix (`DataOutputStream.writeInt(len)` then the bytes, read back with `readInt` and `readNBytes`). `socket.setSoTimeout(ms)` sets a read timeout and `socket.connect(addr, ms)` a connect timeout; both default to waiting forever. `DatagramSocket` speaks UDP: separate packets, no delivery or order guarantee, used for DNS, games and video.

            ### REST calls in interviews
            Machine-coding rounds often say "call this API, page through the results, handle errors". Show the shared client, timeouts, a status check, safe retries and parsing into records. Know the codes:

            | code | meaning |
            |---|---|
            | 200 / 201 / 204 | OK / created / no body |
            | 301 / 302 / 304 | moved permanently / found elsewhere / not modified (use your cache) |
            | 400 / 401 / 403 / 404 | bad input / not signed in / signed in but not allowed / no such resource |
            | 409 / 429 | conflict (duplicate, version clash) / slow down |
            | 500 / 502 / 503 / 504 | server bug / bad upstream / overloaded or down / upstream timed out |

            Older code uses `HttpURLConnection` (clumsy, timeouts default to infinite), OkHttp (Android) or Apache HttpClient; Spring apps use `RestClient` (Spring 6.1), `WebClient` (reactive) or the older `RestTemplate`.

            Use it when: any Java service talks to another service, a payment gateway or a public API. Share the client, set timeouts, check the status, retry with care.
        """),
        interview=[
            card("How do you make an HTTP GET request in plain Java 21 and handle errors properly?",
                 "Build one shared `HttpClient` with a connect timeout, an `HttpRequest` with a request timeout, call `send` with `BodyHandlers.ofString()`, then check `statusCode()` yourself, since 4xx/5xx don't throw. Catch `IOException` for network failures and `HttpTimeoutException` for timeouts.",
                 twists=["The API returns 302 and your code gets an empty body. Why?",
                         "Why is creating a new HttpClient inside the request method a bug in a busy service?"]),
            card("When is it safe to retry a failed HTTP call?",
                 "When the operation is idempotent (GET, PUT, DELETE) or carries an idempotency key the server deduplicates, and the failure is transient: a connection error, timeout, 429, 502, 503 or 504. Use capped exponential backoff with jitter and a limited number of attempts.",
                 twists=["A UPI payment POST times out. The money may or may not have moved. What do you do?",
                         "Why add jitter? What happens to a recovering server without it?"]),
            card("What's the difference between `send` and `sendAsync` in HttpClient?",
                 "`send` blocks the calling thread and returns `HttpResponse<T>`. `sendAsync` returns a `CompletableFuture<HttpResponse<T>>` at once and completes on the client's executor. With virtual threads, blocking `send` gives the same scalability with simpler code.",
                 twists=["You call sendAsync for 10,000 URLs and then join() each one in a loop. Is that async?"]),
            card("Why does reading from a TCP socket sometimes give you half a message or two messages at once?",
                 "TCP is a byte stream with no message boundaries; the OS delivers whatever bytes have arrived. The application must frame messages, with a delimiter such as a newline or a length prefix, and keep reading until a whole frame is in.",
                 twists=["Does UDP have the same problem? What problems does it have instead?"], trap=True),
            card("What does `URLEncoder.encode(\"a b\", UTF_8)` return, and is it right for a URL path?",
                 "`a+b`. URLEncoder does form encoding, where space is `+`. That's correct in a query string or form body, but in a path `+` is a literal plus, so paths need `%20`, which the multi-argument `URI` constructor produces.",
                 twists=["What goes wrong if you encode an already-encoded value?"], trap=True),
            card("Explain connect timeout vs read (request) timeout. What's the default if you set neither?",
                 "Connect timeout bounds establishing the connection; the request or read timeout bounds waiting for data once connected. In HttpClient, HttpURLConnection and raw sockets the default is to wait forever, so one dead server can tie up every thread.",
                 twists=["A downstream service hangs and your whole app stops answering. Trace why."]),
        ],
        checks=[
            predict("""
                import java.net.URLEncoder;
                import java.nio.charset.StandardCharsets;

                public class Main {
                    public static void main(String[] args) {
                        System.out.println(URLEncoder.encode("chai & samosa=20", StandardCharsets.UTF_8));
                    }
                }
                """, ["chai+%26+samosa%3D20", "chai%20%26%20samosa%3D20", "chai & samosa=20", "chai+&+samosa=20"], 0,
                    "URLEncoder does form encoding: spaces become `+`, and `&` and `=` are percent-encoded so they can't break the query string."),
            predict("""
                import java.net.URI;

                public class Main {
                    public static void main(String[] args) {
                        System.out.println(URI.create("https://api.example.com/v1/").resolve("orders/7"));
                        System.out.println(URI.create("https://api.example.com/v1").resolve("orders/7"));
                    }
                }
                """, ["https://api.example.com/v1/orders/7\nhttps://api.example.com/orders/7",
                      "https://api.example.com/v1/orders/7\nhttps://api.example.com/v1/orders/7",
                      "https://api.example.com/v1/orders/7\nhttps://api.example.com/v1orders/7",
                      "Error: IllegalArgumentException"], 0,
                    "resolve follows browser rules: the last path segment of the base is replaced unless the base ends with a slash."),
            predict("""
                import java.net.http.HttpClient;

                public class Main {
                    public static void main(String[] args) {
                        HttpClient c = HttpClient.newHttpClient();
                        System.out.println(c.followRedirects());
                        System.out.println(c.connectTimeout().isPresent());
                    }
                }
                """, ["NEVER\nfalse", "NORMAL\ntrue", "ALWAYS\nfalse", "NORMAL\nfalse"], 0,
                    "The default client follows no redirects and has no connect timeout. Configure both through HttpClient.newBuilder()."),
            predict("""
                import java.net.URI;
                import java.net.http.HttpRequest;

                public class Main {
                    public static void main(String[] args) {
                        HttpRequest.Builder b = HttpRequest.newBuilder(URI.create("https://pay.example/charge"));
                        b.header("Idempotency-Key", "ord-7781");
                        System.out.println("key set");
                        b.header("Content-Length", "10");
                        System.out.println("length set");
                    }
                }
                """, ["key set\nError: IllegalArgumentException", "key set\nlength set", "Error: IllegalArgumentException", "key set\nError: IllegalStateException"], 0,
                    "Custom headers are fine, but Content-Length is computed by the client, so setting it is rejected straight away as a restricted header."),
            predict("""
                long base = 200, cap = 3000;
                StringBuilder sb = new StringBuilder();
                for (int attempt = 0; attempt < 6; attempt++) {
                    sb.append(Math.min(cap, base << attempt)).append(' ');
                }
                System.out.println(sb.toString().trim());
                """, ["200 400 800 1600 3000 3000", "200 400 800 1600 3200 6400", "200 400 600 800 1000 1200", "0 200 400 800 1600 3000"], 0,
                    "`base << attempt` doubles each time (200 x 2^attempt) and the cap stops it at 3000. Real clients also add random jitter to each delay."),
            concept("`client.send(...)` gets a `503 Service Unavailable` from the server. What does your code see?",
                    ["A normal HttpResponse with statusCode() 503; nothing is thrown",
                     "An IOException", "An HttpTimeoutException", "A RuntimeException wrapping the body"], 0,
                    "Any HTTP response, error codes included, is a successful exchange to the client. Exceptions mean the exchange itself failed (connection, timeout, protocol)."),
            review("An AI wrote this to fetch exchange rates in a service that handles 2,000 requests a second. What's the main problem?", """
                double rate(String currency) throws Exception {
                    HttpClient client = HttpClient.newHttpClient();
                    HttpRequest req = HttpRequest.newBuilder(URI.create(RATES + currency)).build();
                    String body = client.send(req, HttpResponse.BodyHandlers.ofString()).body();
                    return Double.parseDouble(body);
                }
                """, ["Line 2: a new client per call wastes connections and threads, and there are no timeouts; share one configured client",
                      "Line 4: send must be sendAsync", "Line 5: parseDouble can't read strings", "Nothing is wrong"], 0,
                   "HttpClient owns a connection pool. Make one with timeouts at startup and reuse it; also check the status code before parsing."),
            review("An AI wrote this retry helper for the payment gateway. What's the most dangerous part?", """
                HttpResponse<String> charge(HttpRequest postCharge) throws Exception {
                    for (int i = 0; ; i++) {
                        try {
                            return client.send(postCharge, HttpResponse.BodyHandlers.ofString());
                        } catch (IOException e) {
                            Thread.sleep(100);
                        }
                    }
                }
                """, ["Lines 2-6: it retries a non-idempotent POST forever with no idempotency key, so a lost response can charge the customer again",
                      "Line 6: sleep should be 1000 ms", "Line 4: ofString can't read JSON", "Nothing is wrong"], 0,
                   "A timeout doesn't mean the charge failed. Retry a POST only with an idempotency key the gateway honours, cap the attempts and back off with jitter."),
            scenario("Your order service calls the inventory service with no timeouts. Inventory starts hanging (it accepts connections but never answers). Within minutes your service stops responding to everything. Why, and what's the first fix?",
                     ["Every request thread is stuck waiting forever on inventory; add connect and request timeouts (and a circuit breaker)",
                      "The JVM ran out of heap; raise -Xmx", "Inventory sent malformed JSON; add try-catch around parsing", "HTTP/2 is unstable; force HTTP/1.1"], 0,
                     "Without timeouts a slow dependency drains your thread pool. Timeouts fail fast; a circuit breaker stops calling a service that keeps failing."),
            scenario("A search box sends `https://shop.example/search?q=` + userText. A user searches for `tea&coffee` and gets results for `tea` only. What's going on?",
                     ["The `&` starts a new parameter; encode the value with URLEncoder.encode(userText, UTF_8)",
                      "The server can't handle long words", "HttpClient strips everything after &", "The search needs to be a POST"], 0,
                     "Unencoded values change the URL's structure. Encode each query value, never the whole URL."),
            fill("Fill in the blank so the program prints `q=masala+dosa`.", """
                import java.net.*;
                import java.nio.charset.StandardCharsets;

                public class Main {
                    public static void main(String[] args) {
                        String url = "https://shop.example/search?q=" + ____;
                        System.out.println(URI.create(url).getRawQuery());
                    }
                }
                """, ["URLEncoder.encode(\"masala dosa\", StandardCharsets.UTF_8)", "\"masala dosa\"", "\"masala dosa\".replace(\" \", \"\")"], 0,
                 "Encoding turns the space into `+`. The raw string has a space, which URI.create rejects with IllegalArgumentException; removing spaces changes the query.",
                 expect="q=masala+dosa"),
            order("Put the lines in order to frame a message with a length prefix and read it back, printing `7 PAY 499`.", [
                "var buf = new java.io.ByteArrayOutputStream();",
                "var out = new java.io.DataOutputStream(buf);",
                "out.writeInt(7); out.write(\"PAY 499\".getBytes());",
                "var in = new java.io.DataInputStream(new java.io.ByteArrayInputStream(buf.toByteArray()));",
                "int len = in.readInt();",
                "System.out.println(len + \" \" + new String(in.readNBytes(len)));",
            ], "Write the 4-byte length, then the bytes; the reader takes the length first and then exactly that many bytes. This is how many TCP protocols mark where a message ends.",
                expect="7 PAY 499"),
        ],
        docs=BASE + "java.net.http/java/net/http/HttpClient.html",
        hook=hook(
            "Calling another service is like phoning a busy railway enquiry line: decide how long you'll let it ring (connect timeout), how long you'll stay on hold (request timeout), and only redial for a question that's safe to ask twice. Booking a ticket twice because the line dropped is the bug.",
            "Share the client, set both timeouts, check the status, retry only what's safe to repeat.",
        ),
    ),
    topic(
        "java-io-nio", "NIO: channels, buffers, selectors and memory-mapped files", "mastery", 2, 6, 35,
        covers=[
            "ByteBuffer and its position/limit/capacity: put, flip, get, clear, compact, rewind; byte order (big-endian default)",
            "Channels and non-blocking I/O: FileChannel, SocketChannel, partial reads and writes, -1 at end of stream, transferTo zero-copy",
            "Selectors for many connections: interest ops, select(), selectedKeys, the event loop, epoll/kqueue underneath",
            "Memory-mapped files: FileChannel.map, MappedByteBuffer, page cache, force(), the 2 GB limit, uses in Kafka and low-latency systems",
            "Direct buffers: off-heap memory, no extra copy for native I/O, allocation cost, MaxDirectMemorySize and leaks",
            "Why Netty exists: event loops, handler pipelines, pooled ByteBuf; and where virtual threads change the picture",
        ],
        brief=md("""
            - NIO uses **buffers** and **channels** instead of streams. A `ByteBuffer` has a fixed **capacity**, a **limit** and a **position**.
            - Write into a buffer, then **`flip()`** (limit = position, position = 0) to read it out; **`clear()`** or **`compact()`** to write again. Forgetting `flip` is the classic bug.
            - Channels (`FileChannel`, `SocketChannel`) move bytes through buffers. Writes may be **partial**: loop `while (buf.hasRemaining())`. `read` returns `-1` at the end.
            - A **`Selector`** lets one thread watch thousands of non-blocking sockets and handle only the ready ones (epoll on Linux).
            - **`FileChannel.map`** maps a file into memory, paged in on demand: fast random access to big files.
            - **Direct buffers** (`allocateDirect`) live off-heap, so I/O skips a copy; they're costly to allocate, so reuse them.
            - **Netty** wraps this in event loops and handler pipelines, because raw NIO is hard to get right.
            - **Trap:** `clear()` doesn't erase data; it only resets position and limit.
        """),
        deep=md("""
            ### ByteBuffer: three numbers
            Every buffer keeps `0 <= position <= limit <= capacity`. `put` and `get` work at `position` and move it forward; `limit` is where reading or writing must stop.

            ```java
            ByteBuffer b = ByteBuffer.allocate(8);         // pos 0, limit 8, cap 8
            b.put((byte) 1).put((byte) 2).put((byte) 3);  // pos 3: three bytes written
            b.flip();                                      // pos 0, limit 3: ready to read those three
            b.get();                                       // pos 1, 2 bytes remaining
            b.compact();                                   // unread 2 bytes moved to the front; pos 2, limit 8
            b.clear();                                     // pos 0, limit 8; bytes are still there
            ```

            - `flip()` switches from filling to draining. `rewind()` re-reads from 0 without touching the limit. `compact()` keeps unread bytes, which is what you want when a socket delivered half a message.
            - Absolute methods (`get(i)`, `put(i, b)`) don't move the position.
            - Multi-byte values are **big-endian** by default (network order): `putInt(258)` stores `0 0 1 2`. Call `order(ByteOrder.LITTLE_ENDIAN)` for formats written by x86 programs.
            - `slice()`, `duplicate()` and `asReadOnlyBuffer()` share the same bytes with their own position and limit. Buffers are not thread-safe.

            ### Channels
            A channel is a two-way connection to a file or socket that moves bytes through buffers.

            ```java
            try (FileChannel in = FileChannel.open(src); FileChannel out = FileChannel.open(dst, CREATE, WRITE)) {
                ByteBuffer buf = ByteBuffer.allocateDirect(64 * 1024);
                while (in.read(buf) != -1) {
                    buf.flip();
                    while (buf.hasRemaining()) out.write(buf);   // writes can be partial
                    buf.clear();
                }
            }
            ```

            Faster still, `in.transferTo(0, in.size(), out)` lets the OS copy file to file or file to socket without the bytes entering the JVM (sendfile on Linux). Kafka serves consumers this way. Socket channels can be switched to **non-blocking** mode with `configureBlocking(false)`: then `read` returns `0` when nothing has arrived and `write` may write nothing, instead of waiting. `FileChannel` is always blocking.

            ### Selectors: one thread, many sockets
            ```java
            Selector sel = Selector.open();
            server.configureBlocking(false);
            server.register(sel, SelectionKey.OP_ACCEPT);
            while (true) {
                sel.select();                                    // sleep until something is ready
                Iterator<SelectionKey> it = sel.selectedKeys().iterator();
                while (it.hasNext()) {
                    SelectionKey k = it.next();
                    it.remove();                                 // or it shows up again next time
                    if (k.isAcceptable()) acceptAndRegisterForRead(k);
                    else if (k.isReadable()) readWhatsThere(k);  // may be half a message: keep a buffer per connection
                }
            }
            ```

            The JDK uses epoll on Linux and kqueue on macOS, so one thread can watch tens of thousands of idle connections: the old C10K problem. The price is that you manage per-connection state, partial frames, write interest when the socket's send buffer is full, and you must never block or do slow work on the selector thread, or every connection freezes.

            ### Memory-mapped files
            ```java
            try (FileChannel ch = FileChannel.open(path, READ, WRITE)) {
                MappedByteBuffer m = ch.map(FileChannel.MapMode.READ_WRITE, 0, ch.size());
                m.put(0, (byte) 'K');                            // writes straight into the OS page cache
                m.force();                                        // flush to disk now
            }
            ```

            The file's pages appear as memory; the OS loads them on first touch and writes dirty pages back later. Random reads of a 10 GB file become memory reads, and two processes mapping one file share the pages. Kafka's index files, Lucene, databases and low-latency libraries such as Chronicle Queue rely on this. Limits: one `MappedByteBuffer` is at most 2 GB (its index is an `int`), so big files are mapped in chunks, or since Java 22 as a `MemorySegment` through the Foreign Function and Memory API. A mapping is released only when the buffer is garbage-collected, and on Windows the file can't be deleted while mapped.

            ### Direct vs heap buffers
            | | heap (`allocate`) | direct (`allocateDirect`) |
            |---|---|---|
            | lives in | Java heap, backed by a `byte[]` | native memory outside the heap |
            | native I/O | JDK copies it into a temporary direct buffer | OS reads or writes it in place |
            | allocation | cheap | expensive; pool and reuse |
            | freed | by GC like any object | when the buffer object is collected |

            Direct memory is capped by `-XX:MaxDirectMemorySize`; allocating buffers per request and letting them pile up ends in `OutOfMemoryError: Cannot reserve ... direct buffer memory` even with a mostly empty heap.

            ### Why Netty exists
            Raw NIO leaves you handling partial reads and writes, framing, buffer pooling, back-pressure, threading and old JDK selector bugs. **Netty** packages it: a few event-loop threads each own many channels, each connection runs a **pipeline** of handlers (decode frame, decode message, business logic, encode), and its pooled, reference-counted `ByteBuf` has separate reader and writer indexes, so there's no `flip`. It can use native epoll and io_uring. gRPC-Java, Cassandra, Elasticsearch, Spring WebFlux (through Reactor Netty) and Vert.x run on it.

            Virtual threads (Java 21) changed the default for application code: blocking socket code on virtual threads scales to many thousands of connections without selectors. Selectors and Netty still matter for proxies, gateways, and latency-critical systems such as trading gateways, where control over every buffer and thread counts.

            Use it when: you build a protocol server, a proxy, a file-copy or log tool that must be fast, or a low-latency system. For a normal service, `Files` helpers and blocking I/O on virtual threads are simpler and enough.
        """),
        interview=[
            card("Explain position, limit and capacity in a ByteBuffer, and what `flip()` does.",
                 "Capacity is the fixed size; position is where the next get or put happens; limit is where it must stop. After writing, `flip()` sets limit to the current position and position to 0, so you read exactly what you wrote.",
                 twists=["You put 5 bytes and call `get()` without flipping. What do you read?",
                         "What's the difference between `clear()` and `compact()`, and when does compact matter for a socket?"]),
            card("How does a single thread serve 10,000 connections with NIO?",
                 "Each socket channel is non-blocking and registered with a Selector for the events it cares about. The thread calls `select()`, which returns when some channels are ready (epoll underneath), handles just those, and goes back to select. Per-connection buffers hold partial messages.",
                 twists=["What happens to the other 9,999 connections if one handler does a 2-second database call on that thread?",
                         "Why must you remove each key from selectedKeys after handling it?"]),
            card("Direct vs heap ByteBuffer: which is faster?",
                 "For socket and file I/O direct buffers avoid an extra copy, because the JDK must copy a heap buffer into native memory before each system call. But direct buffers are slower to allocate and freed only by GC, so they win only when long-lived and reused; for short-lived work inside the JVM heap buffers are fine.",
                 twists=["Heap usage is 30% but the service dies with OutOfMemoryError. What kind of memory might be exhausted?"], trap=True),
            card("What is a memory-mapped file, and why do Kafka and low-latency trading systems use them?",
                 "`FileChannel.map` makes the file's pages addressable as memory; the OS loads pages on demand and writes changes back through the page cache. It gives fast random access without read calls or copies, and lets processes share data through the same pages.",
                 twists=["Why can't you map a 5 GB file into one MappedByteBuffer?",
                         "The process crashes right after `put` on a mapped buffer. Is the data on disk?"]),
            card("Why do teams use Netty instead of raw java.nio?",
                 "Raw NIO makes you handle partial reads and writes, framing, buffer pooling, threading and back-pressure yourself. Netty gives event loops, a pipeline of reusable codecs and handlers, pooled reference-counted buffers and native transports, which is why gRPC, Cassandra and WebFlux build on it.",
                 twists=["With virtual threads in Java 21, when would you still choose Netty?"]),
            card("What does `channel.write(buf)` guarantee?",
                 "Only that it writes some bytes, possibly zero in non-blocking mode, and returns how many. You must loop while `buf.hasRemaining()`, or register OP_WRITE and continue when the socket can take more.",
                 twists=["A file copy tool sometimes produces shorter files over a network mount. Where's the bug likely to be?"], trap=True),
        ],
        checks=[
            predict("""
                import java.nio.ByteBuffer;

                public class Main {
                    static String s(ByteBuffer b) { return b.position() + "/" + b.limit(); }

                    public static void main(String[] args) {
                        ByteBuffer b = ByteBuffer.allocate(8);
                        b.put((byte) 1).put((byte) 2).put((byte) 3);
                        System.out.println(s(b));
                        b.flip();
                        System.out.println(s(b));
                        b.get();
                        b.compact();
                        System.out.println(s(b));
                    }
                }
                """, ["3/8\n0/3\n2/8", "3/8\n3/0\n2/8", "3/8\n0/3\n0/8", "3/3\n0/3\n1/3"], 0,
                    "flip sets limit to 3 and position to 0. After one get, compact moves the 2 unread bytes to the front: position 2, limit back to capacity."),
            predict("""
                java.nio.ByteBuffer b = java.nio.ByteBuffer.allocate(4);
                b.put((byte) 9);
                System.out.println(b.get());
                """, ["0", "9", "Error: BufferUnderflowException", "Error: CompileError"], 0,
                    "Without flip, get reads at position 1, a byte never written, which is 0. Forgetting flip silently reads the wrong bytes."),
            predict("""
                import java.nio.*;
                import java.util.Arrays;

                public class Main {
                    public static void main(String[] args) {
                        ByteBuffer big = ByteBuffer.allocate(4).putInt(258);
                        ByteBuffer little = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putInt(258);
                        System.out.println(Arrays.toString(big.array()));
                        System.out.println(Arrays.toString(little.array()));
                    }
                }
                """, ["[0, 0, 1, 2]\n[2, 1, 0, 0]", "[2, 1, 0, 0]\n[0, 0, 1, 2]", "[0, 0, 1, 2]\n[0, 0, 1, 2]", "[1, 2, 0, 0]\n[0, 0, 2, 1]"], 0,
                    "258 is 0x00000102. ByteBuffer is big-endian (network order) by default; little-endian puts the lowest byte first."),
            predict("""
                java.nio.ByteBuffer b = java.nio.ByteBuffer.allocate(2);
                b.put((byte) 1).put((byte) 2);
                b.clear();
                System.out.println(b.remaining() + " " + b.get(1));
                b.put((byte) 7).put((byte) 8);
                try {
                    b.put((byte) 9);
                } catch (java.nio.BufferOverflowException e) {
                    System.out.println("full");
                }
                """, ["2 2\nfull", "0 2\nfull", "2 0\nfull", "2 2\n9"], 0,
                    "clear resets position and limit but leaves the bytes, so get(1) still sees 2. A relative put past the limit throws BufferOverflowException."),
            predict("""
                import java.nio.ByteBuffer;
                import java.nio.channels.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Pipe pipe = Pipe.open();
                        pipe.source().configureBlocking(false);
                        Selector sel = Selector.open();
                        pipe.source().register(sel, SelectionKey.OP_READ);
                        System.out.println("ready: " + sel.selectNow());
                        pipe.sink().write(ByteBuffer.wrap("ok".getBytes()));
                        System.out.println("ready: " + sel.select(1000));
                        ByteBuffer buf = ByteBuffer.allocate(16);
                        System.out.println(pipe.source().read(buf) + " " + pipe.source().read(buf));
                    }
                }
                """, ["ready: 0\nready: 1\n2 0", "ready: 1\nready: 1\n2 2", "ready: 0\nready: 1\n2 -1", "ready: 0\nready: 0\n0 0"], 0,
                    "Nothing is readable at first. After 2 bytes are written the source is ready. A non-blocking read takes the 2 bytes, then returns 0 (nothing now), not -1 (the sink is still open)."),
            predict("""
                import java.nio.*;
                import java.nio.channels.FileChannel;
                import java.nio.file.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Path f = Path.of("shop.txt");
                        Files.writeString(f, "kirana");
                        try (FileChannel ch = FileChannel.open(f, StandardOpenOption.READ, StandardOpenOption.WRITE)) {
                            MappedByteBuffer m = ch.map(FileChannel.MapMode.READ_WRITE, 0, ch.size());
                            m.put(0, (byte) 'K');
                            m.force();
                        }
                        System.out.println(Files.readString(f));
                    }
                }
                """, ["Kirana", "kirana", "K", "Error: NonWritableChannelException"], 0,
                    "A put into a READ_WRITE mapping changes the file's page itself; no write() call is needed. force() makes sure it reaches the disk."),
            concept("Which statement about direct ByteBuffers is true?",
                    ["They live outside the heap and avoid an extra copy during native I/O, but cost more to allocate",
                     "They are freed as soon as the method that created them returns",
                     "They are always faster than heap buffers for any work",
                     "Their memory counts against -Xmx"], 0,
                    "Direct memory has its own cap (MaxDirectMemorySize) and is released when the buffer object is collected. Pool long-lived ones."),
            order("Put the lines in order to drain a buffer byte by byte and print `upi 3`.", [
                "java.nio.ByteBuffer buf = java.nio.ByteBuffer.allocate(4); StringBuilder sb = new StringBuilder();",
                "buf.put((byte) 'u').put((byte) 'p').put((byte) 'i');",
                "buf.flip();",
                "while (buf.hasRemaining()) {",
                "    sb.append((char) buf.get());",
                "}",
                "System.out.println(sb + \" \" + buf.position());",
            ], "Fill the buffer, flip it so the limit marks the end of the data, read until nothing remains, then print. Position ends at 3, equal to the limit.",
                expect="upi 3"),
            review("An AI wrote this to send a response on a non-blocking SocketChannel. What's wrong?", """
                void send(SocketChannel ch, String reply) throws IOException {
                    ByteBuffer buf = ByteBuffer.wrap(reply.getBytes(StandardCharsets.UTF_8));
                    ch.write(buf);
                }
                """, ["Line 3: write may send only part of the buffer; the rest is silently dropped unless you loop or wait for OP_WRITE",
                      "Line 2: wrap needs flip() before writing", "Line 2: UTF-8 can't be used with channels", "Nothing is wrong"], 0,
                   "On a busy socket the send buffer fills up and write returns fewer bytes than asked. Keep the leftover and finish it when the selector says the channel is writable. (A wrapped buffer is already ready to read, so no flip is needed.)"),
            review("An AI wrote this request handler for a file-serving service. What will happen under load?", """
                byte[] handle(Path file) throws IOException {
                    ByteBuffer buf = ByteBuffer.allocateDirect(4 * 1024 * 1024);
                    try (FileChannel ch = FileChannel.open(file)) {
                        ch.read(buf);
                    }
                    buf.flip();
                    byte[] out = new byte[buf.remaining()];
                    buf.get(out);
                    return out;
                }
                """, ["Line 2: a fresh 4 MB direct buffer per request is slow and can exhaust direct memory; reuse a pool or use a heap buffer",
                      "Line 6: flip should come before read", "Line 4: FileChannel can't read into direct buffers", "Nothing is wrong"], 0,
                   "Direct buffers are expensive to allocate and freed only when GC gets round to them. Under load you get OutOfMemoryError for direct memory. One read call may also not fill the buffer."),
            scenario("A trading gateway written on raw NIO sometimes processes a half-received order message. The decoder assumes each `read()` brings exactly one message. What's the fix?",
                     ["Keep a per-connection buffer, decode only complete frames (length prefix), and compact() the leftover for the next read",
                      "Make the buffer bigger so whole messages always fit", "Call read() twice in a row", "Switch the socket to blocking mode"], 0,
                     "TCP has no message boundaries. Accumulate bytes, parse whole frames, keep the remainder: exactly what compact() is for."),
            fill("Fill in the blank so the program prints `abc`.", """
                java.nio.ByteBuffer buf = java.nio.ByteBuffer.allocate(8);
                buf.put("abc".getBytes());
                buf.____();
                byte[] out = new byte[buf.remaining()];
                buf.get(out);
                System.out.println(new String(out));
                """, ["flip", "clear", "compact", "mark"], 0,
                 "flip makes the three written bytes readable. clear would expose all 8 bytes (5 of them zero); compact and mark leave position at 3.",
                 expect="abc"),
        ],
        docs=BASE + "java.base/java/nio/ByteBuffer.html",
        hook=hook(
            "A ByteBuffer is a dabba being packed: position is the next empty slot, limit is the line you've drawn, capacity is the size of the tin. flip() is closing the lid and handing it over: the next person unpacks from the first slot up to where you stopped packing.",
            "Fill, flip, drain, clear. Never forget the flip.",
        ),
    ),
]

MEDIA = {
    "java-io-files": [
        diagram(
            "java.io decorators: bytes in, lines out",
            "Each wrapper adds one job. FileInputStream reads raw bytes, BufferedInputStream batches them, "
            "InputStreamReader decodes bytes to chars with a charset, BufferedReader hands you whole lines. "
            "Files.newBufferedReader(path) builds the same chain in one call.",
            [
                box("disk", "file on disk", 0, 0, "bytes", "muted"),
                box("fis", "FileInputStream", 1, 0, "raw bytes", "plain"),
                box("bis", "BufferedInputStream", 2, 0, "8 KB at a time", "plain"),
                box("isr", "InputStreamReader", 3, 0, "bytes to chars (UTF-8)", "accent"),
                box("br", "BufferedReader", 4, 0, "readLine()", "object"),
                box("nio", "Files.newBufferedReader", 3, 1, "same chain, one call", "name"),
            ],
            [
                arrow("disk", "fis"), arrow("fis", "bis"), arrow("bis", "isr"), arrow("isr", "br"),
                arrow("nio", "br", "returns", True),
            ],
        ),
    ],
    "java-io-serialization": [
        diagram(
            "Why readObject is dangerous",
            "The bytes name the classes to build. The JVM loads them and runs their deserialization hooks "
            "before your cast is checked, so a crafted stream can chain library hooks into running a command. "
            "A filter or a data format (JSON, Protobuf) stops it at the first step.",
            [
                box("bytes", "untrusted bytes", 0, 0, "from the network", "muted"),
                box("ois", "ObjectInputStream", 1, 0, "readObject()", "plain"),
                box("load", "load named class", 2, 0, "any on classpath", "plain"),
                box("hooks", "readObject hooks", 3, 0, "gadget chain", "accent"),
                box("cast", "(Order) cast", 4, 0, "too late", "object"),
                box("filter", "ObjectInputFilter", 1, 1, "allow-list", "name"),
                box("json", "JSON / Protobuf", 2, 1, "only types you name", "name"),
            ],
            [
                arrow("bytes", "ois"), arrow("ois", "load"), arrow("load", "hooks"), arrow("hooks", "cast"),
                arrow("filter", "load", "rejects", True), arrow("json", "cast", "safe path", True),
            ],
        ),
    ],
    "java-io-http": [
        diagram(
            "Where each timeout and retry fits",
            "connectTimeout bounds DNS, TCP and TLS setup; the request timeout bounds waiting for the response. "
            "A response of any status is not an exception: check it, retry only transient failures of safe calls, "
            "and back off between attempts.",
            [
                box("req", "HttpRequest", 0, 0, "built per call", "name"),
                box("conn", "connect", 1, 0, "DNS, TCP, TLS", "plain"),
                box("send", "send + wait", 2, 0, "request timeout", "plain"),
                box("resp", "HttpResponse", 3, 0, "statusCode()", "object"),
                box("ok", "2xx: use body", 4, 0, None, "accent"),
                box("ct", "connectTimeout", 1, 1, "on the client", "muted"),
                box("retry", "retry?", 3, 1, "429/5xx, idempotent", "plain"),
                box("backoff", "backoff + jitter", 2, 2, "capped attempts", "muted"),
            ],
            [
                arrow("req", "conn"), arrow("conn", "send"), arrow("send", "resp"), arrow("resp", "ok"),
                arrow("ct", "conn", None, True), arrow("resp", "retry", "error code"),
                arrow("retry", "backoff", "yes"), arrow("backoff", "conn", "try again", True),
            ],
        ),
    ],
    "java-io-nio": [
        diagram(
            "ByteBuffer: put, flip, get",
            "Writing moves position up to where the data ends. flip() sets limit to that point and position "
            "back to 0, so reading takes exactly the bytes written. clear() resets both for writing again "
            "without erasing anything.",
            [
                box("w", "after 3 puts", 0, 0, "pos 3, limit 8, cap 8", "name"),
                box("f", "after flip()", 1, 0, "pos 0, limit 3", "accent"),
                box("g", "after 3 gets", 2, 0, "pos 3, limit 3", "object"),
                box("c", "after clear()", 3, 0, "pos 0, limit 8", "plain"),
                box("k", "after compact()", 2, 1, "unread bytes to front", "muted"),
            ],
            [
                arrow("w", "f", "flip"), arrow("f", "g", "get x3"), arrow("g", "c", "clear"),
                arrow("f", "k", "partial read", True), arrow("c", "w", "fill again", True),
            ],
        ),
        diagram(
            "One selector thread, many sockets",
            "Non-blocking channels register with a Selector. select() sleeps until the OS (epoll, kqueue) "
            "reports some are ready, and the single event-loop thread handles only those.",
            [
                box("c1", "SocketChannel A", 0, 0, "idle", "muted"),
                box("c2", "SocketChannel B", 0, 1, "data arrived", "object"),
                box("c3", "SocketChannel C", 0, 2, "idle", "muted"),
                box("sel", "Selector", 2, 1, "epoll / kqueue", "accent"),
                box("loop", "event-loop thread", 4, 1, "handles B only", "name"),
            ],
            [
                arrow("c1", "sel", "OP_READ", True), arrow("c2", "sel", "ready"), arrow("c3", "sel", "OP_READ", True),
                arrow("sel", "loop", "selectedKeys"),
            ],
        ),
    ],
}
