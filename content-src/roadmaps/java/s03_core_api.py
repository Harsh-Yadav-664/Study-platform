from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 3,
    "id": "java-api",
    "title": "The core API",
    "goal": "Know the java.lang and java.util classes every program and interview uses.",
}

TOPICS = [
    topic(
        "java-api-object", "The Object class and identity", "interview", 3, 4, 18,
        covers=[
            "Methods every object inherits: equals, hashCode, toString, getClass, clone, finalize, wait/notify",
            "Reference equality (==) vs logical equality (equals)",
            "Default toString and identity hash codes",
            "clone, Cloneable, shallow copies and why clone is avoided",
            "finalize is deprecated for removal; use Cleaner and try-with-resources",
            "getClass() vs instanceof, and what each means for equals",
            "Pattern matching for instanceof (Java 16) and record patterns (Java 21)",
        ],
        brief=md("""
            - Every class extends `java.lang.Object` and inherits `equals`, `hashCode`, `toString`, `getClass`, `clone`, `finalize` and `wait`/`notify`/`notifyAll`.
            - `==` on references asks "same object?". `equals` asks "same value?", but only if the class overrides it; `Object.equals` is just `==`.
            - Default `toString()` is `ClassName@` + hex identity hash, like `Order@1b6d3586`. Override it or use a record.
            - `clone()` makes a **shallow** copy and needs `Cloneable`. Prefer a copy constructor or `List.copyOf`.
            - `finalize()` is deprecated for removal (Java 18). Close resources with try-with-resources; use `Cleaner` only as a safety net.
            - `o instanceof Animal` is true for subclasses and false for `null`; `o.getClass() == Animal.class` is exact.
            - Java 16: `if (o instanceof String s)` tests and binds in one step.
            - **Trap:** `new String("upi") == "upi"` is `false`. Compare values with `equals`.
        """),
        deep=md("""
            ### What every object gets
            `Object` sits at the top of every class hierarchy. Its public and protected methods:

            - `equals(Object)`, `hashCode()`, `toString()`: meant to be overridden (the equals/hashCode contract is in the OOP stage).
            - `getClass()`: `final`, returns the runtime `Class` object.
            - `clone()`: `protected`, copies the object field by field.
            - `finalize()`: `protected`, deprecated.
            - `wait()`, `notify()`, `notifyAll()`: `final`, used with `synchronized` (the concurrency stage).

            ### Identity vs value
            A variable of a class type holds a **reference**. `==` compares the references:

            ```java
            String a = "upi";
            String b = a;
            String c = new String("upi");
            System.out.println(a == b);       // true: same object
            System.out.println(a == c);       // false: two objects
            System.out.println(a.equals(c));  // true: same characters
            ```

            `Object.equals` is implemented as `this == obj`, so a class that doesn't override it compares identity. The default `hashCode()` is an **identity hash**: a number the JVM picks for the object (not its memory address on modern JVMs) and keeps for its lifetime. `System.identityHashCode(o)` gives it even when `hashCode` is overridden. Default `toString()` is `getClass().getName() + "@" + Integer.toHexString(hashCode())`, which is why logs show `Order@6d06d69c`.

            ### Why clone is avoided
            `Object.clone()` throws `CloneNotSupportedException` unless the class implements the **marker interface** `Cloneable`, then copies every field. References are copied, not the objects they point to:

            ```java
            int[][] grid = {{1, 2}, {3, 4}};
            int[][] copy = grid.clone();
            copy[0][0] = 9;                 // inner array is shared
            System.out.println(grid[0][0]); // 9
            ```

            Problems: the copy is shallow, `final` fields can't be given fresh values, the checked exception leaks into callers, and constructors are skipped. A **copy constructor** (`new Cart(other)`) or a static factory is clearer. Arrays are the one place `clone()` is fine: it is public, returns the right type and needs no `try`.

            ### finalize and its replacements
            `finalize()` ran "some time" before GC reclaimed an object, or never. It slowed collection, could resurrect objects and ran on an unknown thread. It has been deprecated since Java 9 and **deprecated for removal** since Java 18 (JEP 421). For files, sockets and locks use **try-with-resources** so `close()` runs at a known point. For native memory that must be freed even if a caller forgets, register a cleanup action with `java.lang.ref.Cleaner`; it is still only a backup.

            ### getClass vs instanceof
            ```java
            class Animal {}
            class Dog extends Animal {}
            Object o = new Dog();
            boolean isAnimal = o instanceof Animal;          // true: a Dog is an Animal
            boolean exactlyAnimal = o.getClass() == Animal.class; // false: runtime class is Dog
            ```

            In `equals`, `getClass()` means a `Dog` never equals an `Animal`, which keeps symmetry but surprises code that uses subclasses (including proxy classes made by frameworks). `instanceof` lets subclasses compare equal but breaks symmetry if a subclass adds fields. Final classes and records avoid the debate.

            ### Pattern matching
            Java 16 merged the test and the cast:

            ```java
            if (o instanceof String s && !s.isBlank()) {
                System.out.println(s.length());
            }
            ```

            `s` is in scope only where the test is known to be true, so `o instanceof String s || s.isBlank()` doesn't compile. Java 21 adds **record patterns**: `if (o instanceof Point(int x, int y))` deconstructs a record in one step, and the same patterns work in `switch`.

            Use it when: comparing objects (always `equals` for values), writing `equals`, copying objects (copy constructors), and replacing chains of cast-after-`instanceof`.
        """),
        interview=[
            card("Which methods does every Java object inherit from Object?",
                 "equals, hashCode, toString, getClass, clone, finalize, and wait/notify/notifyAll. getClass, wait and the notify methods are final; clone and finalize are protected.",
                 twists=["Which of Object's methods can you not override, and why?",
                         "Why is clone protected rather than public?"]),
            card("What's the difference between `==` and `equals()` for objects?",
                 "`==` compares references: are these the same object? `equals` compares logical value, but only if the class overrides it; Object's version is `this == obj`.",
                 twists=["Two `Order` objects with the same id print false for equals. Why?",
                         "When is `==` the right choice for objects? (Enums, and identity checks such as caches.)"], trap=True),
            card("Why do many style guides say not to use clone()?",
                 "It makes a shallow copy, skips constructors, can't reassign final fields, needs the Cloneable marker and throws a checked exception. A copy constructor or static factory gives you control over deep vs shallow copying.",
                 twists=["Is `int[][].clone()` a deep copy?", "Where is clone() perfectly fine to use?"]),
            card("What replaced finalize()?",
                 "try-with-resources with AutoCloseable for deterministic cleanup, and java.lang.ref.Cleaner as a safety net for native resources. finalize is deprecated for removal since Java 18.",
                 twists=["Is finalize guaranteed to run before the program exits?"], trap=True),
            card("getClass() or instanceof in equals?",
                 "getClass keeps equals symmetric across a hierarchy but no subclass instance can equal a parent instance. instanceof allows that but breaks symmetry when subclasses add state. Make the class final or a record and either works.",
                 twists=["Hibernate gives you a proxy subclass of `User`. Which equals style breaks?"]),
            card("What does pattern matching for instanceof give you?",
                 "It tests the type and binds a typed variable in one expression: `if (o instanceof String s)`. The variable is only in scope where the match is definitely true. Java 21 extends it with record patterns that deconstruct records.",
                 twists=["Why doesn't `if (!(o instanceof String s)) return; s.length();` fail to compile?"]),
        ],
        checks=[
            predict("""
                String a = "upi";
                String b = a;
                String c = new String("upi");
                System.out.println((a == b) + " " + (a == c) + " " + a.equals(c));
                """, ["true false true", "true true true", "false false true", "true false false"], 0,
                    "a and b share one object; new String always makes a fresh object with the same characters."),
            predict("""
                class Animal {}
                class Dog extends Animal {}
                Object o = new Dog();
                System.out.println((o instanceof Animal) + " " + (o.getClass() == Animal.class));
                """, ["true false", "true true", "false false", "false true"], 0,
                    "instanceof accepts subclasses; getClass returns the exact runtime class, Dog."),
            predict("""
                Object o = null;
                System.out.println(o instanceof Object);
                """, ["false", "true", "Error: NullPointerException", "Error: CompileError"], 0,
                    "instanceof is false for null and never throws."),
            predict("""
                int[][] grid = {{1, 2}, {3, 4}};
                int[][] copy = grid.clone();
                copy[0][0] = 9;
                copy[1] = new int[]{7, 7};
                System.out.println(grid[0][0] + " " + grid[1][0]);
                """, ["9 3", "1 3", "9 7", "1 7"], 0,
                    "clone copies the outer array only. Writing into a shared inner row shows up in grid; replacing copy[1] does not."),
            predict("""
                Object o = "kirana";
                if (o instanceof String s && s.length() > 3) {
                    System.out.println(s.toUpperCase());
                } else {
                    System.out.println("no");
                }
                """, ["KIRANA", "no", "kirana", "Error: CompileError"], 0,
                    "The pattern binds s as a String, and && only evaluates the right side when the match succeeded."),
            predict("""
                Object o = "chai";
                if (o instanceof String s || s.isEmpty()) {
                    System.out.println("ok");
                }
                """, ["Error: CompileError", "ok", "Error: NullPointerException", "Nothing is printed"], 0,
                    "With ||, the right side runs when the match failed, so s is not in scope there."),
            concept("Which of these Object methods is final?",
                    ["getClass()", "toString()", "equals(Object)", "clone()"], 0,
                    "getClass, wait, notify and notifyAll are final. equals, hashCode, toString and clone are meant to be overridden."),
            scenario("Your logs show `Order@6d06d69c` instead of order details. What's the cleanest fix?",
                     ["Override toString() in Order, or make Order a record", "Call hashCode() before logging",
                      "Use == instead of equals when logging", "Cast the object to String"], 0,
                     "The default toString prints the class name and identity hash. A record generates a readable toString for you."),
            review("An AI added copying to a shopping cart. What's the real problem?", """
                class Cart implements Cloneable {
                    List<String> items = new ArrayList<>();

                    @Override
                    public Cart clone() {
                        try {
                            return (Cart) super.clone();
                        } catch (CloneNotSupportedException e) {
                            throw new AssertionError(e);
                        }
                    }
                }
                """, ["Line 7: the copy shares the same items list, so adding to one cart changes both",
                      "Line 1: Cloneable has a method that must be implemented",
                      "Line 7: super.clone() returns null for subclasses", "Nothing is wrong"], 0,
                     "super.clone() copies the reference to the list, not the list. Copy it (new ArrayList<>(items)) or use a copy constructor."),
            review("An AI wrote this to make sure a report file is closed. What's wrong?", """
                class ReportWriter {
                    private final FileWriter out;
                    ReportWriter(String path) throws IOException { out = new FileWriter(path); }

                    @Override
                    protected void finalize() throws Throwable {
                        out.close();
                    }
                }
                """, ["Line 6: finalize may run late or never, so the file can stay open; implement AutoCloseable and use try-with-resources",
                      "Line 3: FileWriter must be created in a static block", "Line 6: finalize must be public",
                      "Nothing is wrong"], 0,
                     "Cleanup must happen at a known point. finalize is deprecated for removal and gives no timing guarantee."),
            fill("Fill in so it prints `7`.", """
                record Point(int x, int y) {}
                Object o = new Point(3, 4);
                if (o ____ Point p) {
                    System.out.println(p.x() + p.y());
                }
                """, ["instanceof", "==", "equals", "is"], 0,
                 "Pattern matching for instanceof tests the type and binds p.", expect="7"),
            order("Put the lines in order so it prints `7` using a record pattern (Java 21).", [
                "record Point(int x, int y) {}",
                "Object o = new Point(3, 4);",
                "if (o instanceof Point(int x, int y)) {",
                "    System.out.println(x + y);",
                "}",
            ], "The record must be declared before use; the pattern deconstructs it into x and y.", expect="7"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Object.html",
        hook=hook(
            "Your phone contact \"Maa\" and your sister's contact \"Mummy\" ring the same phone: one person, two names (==). Two printed copies of the same exam result are two sheets of paper that say the same thing (equals).",
            "== asks same object; equals asks same value, if the class says so.",
        ),
    ),
    topic(
        "java-api-time", "Dates and times with java.time", "core", 3, 4, 18,
        covers=[
            "LocalDate, LocalTime, LocalDateTime, ZonedDateTime, Instant",
            "All java.time types are immutable and thread-safe",
            "Duration (machine time) vs Period (calendar time), and ChronoUnit.between",
            "Formatting and parsing with DateTimeFormatter (uuuu/yyyy vs YYYY)",
            "Time zones and daylight saving: gaps and overlaps",
            "Why Date, Calendar and SimpleDateFormat are legacy",
            "Clocks for testable code",
        ],
        brief=md("""
            - `LocalDate` (2026-12-22), `LocalTime` (09:30), `LocalDateTime` (both, **no zone**) describe a wall clock.
            - `Instant` is one moment on the UTC timeline; `ZonedDateTime` is a moment plus a zone like `Asia/Kolkata`.
            - Every java.time object is **immutable**: `date.plusDays(1)` returns a new date.
            - `Duration` counts exact seconds (`PT2H30M`); `Period` counts calendar years, months, days (`P1Y2M`).
            - Format and parse with `DateTimeFormatter.ofPattern("dd-MM-uuuu")`; formatters are thread-safe.
            - Zones with daylight saving have gaps (02:30 may not exist) and overlaps (01:30 may happen twice).
            - `Date`, `Calendar` and `SimpleDateFormat` are mutable legacy classes; convert with `date.toInstant()`.
            - Pass a `Clock` and call `LocalDate.now(clock)` so tests can fix "now".
            - **Trap:** `date.plusDays(5);` on its own line does nothing. Write `date = date.plusDays(5);`.
        """),
        deep=md("""
            ### Pick the type by what you mean
            - **`Instant`**: a moment, stored as seconds and nanoseconds since 1970-01-01T00:00Z. Use for timestamps: when a UPI payment was made, log lines, database audit columns.
            - **`LocalDate` / `LocalTime` / `LocalDateTime`**: what a calendar or wall clock shows, with no zone. A birthday, "shop opens at 09:00", an exam date.
            - **`ZonedDateTime`**: a local date-time plus a `ZoneId` and its rules. Use when you must show or schedule something in a particular place.
            - `OffsetDateTime` holds a fixed offset (`+05:30`) without zone rules; common in APIs and databases.

            ```java
            Instant paid = Instant.parse("2026-12-22T18:30:00Z");
            LocalDateTime ist = paid.atZone(ZoneId.of("Asia/Kolkata")).toLocalDateTime();
            System.out.println(ist);   // 2026-12-23T00:00
            ```

            All of these are **immutable** and thread-safe. Methods like `plusDays`, `withMonth` and `minusHours` return new objects.

            ### Month arithmetic clamps
            `LocalDate.of(2024, 1, 31).plusMonths(1)` is `2024-02-29`: the day is clamped to the last valid day, never rolled into March. `LocalDate.of(2026, 2, 29)` throws `DateTimeException` because the date doesn't exist.

            ### Duration vs Period
            ```java
            Duration shift = Duration.between(LocalTime.of(9, 15), LocalTime.of(17, 45));
            System.out.println(shift);              // PT8H30M
            System.out.println(shift.toMinutes());  // 510
            Period p = Period.between(LocalDate.of(2026, 1, 1), LocalDate.of(2026, 12, 25));
            System.out.println(p);                  // P11M24D
            System.out.println(p.getDays());        // 24, not 358
            System.out.println(ChronoUnit.DAYS.between(LocalDate.of(2026, 1, 1), LocalDate.of(2026, 12, 25))); // 358
            ```

            `Duration` is exact elapsed time. `Period` is a calendar amount whose length depends on where you apply it (a month is 28 to 31 days). `Period.getDays()` is only the days part; for a total count use `ChronoUnit.DAYS.between`.

            ### Formatting and parsing
            ```java
            DateTimeFormatter f = DateTimeFormatter.ofPattern("dd-MM-uuuu");
            LocalDate d = LocalDate.parse("05-08-2026", f);
            System.out.println(d.getMonth());      // AUGUST
            System.out.println(d.format(DateTimeFormatter.ISO_DATE)); // 2026-08-05
            ```

            Pattern letters are case-sensitive: `MM` month vs `mm` minute, `HH` 24-hour vs `hh` 12-hour, and **`YYYY` is the week-based year**, which prints 2027 for 28 December 2026 in locales whose weeks start on Sunday, such as India and the US. Use `yyyy` or `uuuu`. Month and day names depend on the formatter's locale, so pass one (`.withLocale(Locale.ENGLISH)`) when output must be stable.

            ### Zones and daylight saving
            India has one offset all year, but your users and servers may not. In `America/New_York` on 8 March 2026 clocks jump from 02:00 to 03:00:

            ```java
            ZoneId ny = ZoneId.of("America/New_York");
            ZonedDateTime noon = ZonedDateTime.of(LocalDateTime.of(2026, 3, 7, 12, 0), ny);
            noon.plusDays(1).getHour();                // 12: same wall-clock time next day
            noon.plus(Duration.ofDays(1)).getHour();   // 13: exactly 24 hours later
            ZonedDateTime.of(LocalDateTime.of(2026, 3, 8, 2, 30), ny); // 03:30-04:00, the gap is skipped
            ```

            In the autumn overlap, 01:30 happens twice; `ZonedDateTime` picks the earlier offset and `withLaterOffsetAtOverlap()` picks the other. Store `Instant` (or UTC) and convert to a zone only for display. Use region ids like `Europe/London`, not fixed offsets, when rules matter.

            ### Legacy classes
            `java.util.Date` is a mutable wrapper around milliseconds with a misleading name and a `toString` in the JVM's default zone. `Calendar` has 0-based months. `SimpleDateFormat` is **not thread-safe**, so a shared static instance corrupts results under load. Convert at the edges: `date.toInstant()`, `Date.from(instant)`.

            ### Clocks
            `LocalDate.now()` reads the system clock, which makes "offer ends at midnight" logic untestable. Inject a `Clock`:

            ```java
            Clock fixed = Clock.fixed(Instant.parse("2026-12-22T10:00:00Z"), ZoneId.of("Asia/Kolkata"));
            LocalTime.now(fixed);   // 15:30, every time
            ```

            Use it when: any timestamp (Instant), any user-facing date (Local types plus a zone at display time), and every piece of code that asks "what time is it now?" (take a Clock).
        """),
        interview=[
            card("When do you use Instant, LocalDateTime and ZonedDateTime?",
                 "Instant for a point in time such as a log or payment timestamp. LocalDateTime for a wall-clock value with no zone, such as a reminder set for 9 AM wherever the user is. ZonedDateTime when the zone's rules matter, such as scheduling a meeting in New York.",
                 twists=["Your service stores LocalDateTime.now() from servers in Mumbai and Frankfurt in one table. What breaks?"]),
            card("What's the difference between Duration and Period?",
                 "Duration is an exact amount of time in seconds and nanoseconds. Period is calendar-based years, months and days, so its length depends on the start date and on daylight saving.",
                 twists=["Adding Period.ofDays(1) and Duration.ofDays(1) to a ZonedDateTime the night clocks change: which gives 24 hours later?",
                         "Why does Period.between(1 Jan, 25 Dec).getDays() return 24?"], trap=True),
            card("Why were Date, Calendar and SimpleDateFormat replaced?",
                 "They are mutable, so a shared Date can be changed by any caller, months are 0-based in Calendar, Date has no real zone handling, and SimpleDateFormat isn't thread-safe. java.time (Java 8, JSR 310) is immutable, thread-safe and has separate types for separate ideas.",
                 twists=["A static SimpleDateFormat works in tests but produces garbage dates in production. Why?"], trap=True),
            card("What does `YYYY` mean in a date pattern?",
                 "Week-based year, which differs from the calendar year in the last or first days of a year. Use `yyyy` or `uuuu` for the normal year.",
                 twists=["Your app shows 2027-12-28 for a booking on 28 December 2026. What's in the pattern?"], trap=True),
            card("How do you unit test code that depends on the current time?",
                 "Take a java.time.Clock as a dependency and call now(clock). Production passes Clock.systemDefaultZone() or systemUTC(); tests pass Clock.fixed(...) or Clock.offset(...).",
                 twists=["How would you test that an OTP expires after 5 minutes without sleeping?"]),
        ],
        checks=[
            predict("""
                import java.time.*;
                public class Main {
                    public static void main(String[] args) {
                        System.out.println(LocalDate.of(2024, 1, 31).plusMonths(1));
                    }
                }
                """, ["2024-02-29", "2024-03-02", "2024-02-28", "Error: DateTimeException"], 0,
                    "Month arithmetic clamps to the last valid day; 2024 is a leap year."),
            predict("""
                import java.time.*;
                import java.time.temporal.ChronoUnit;
                public class Main {
                    public static void main(String[] args) {
                        LocalDate a = LocalDate.of(2026, 1, 1), b = LocalDate.of(2026, 12, 25);
                        System.out.println(Period.between(a, b).getDays() + " " + ChronoUnit.DAYS.between(a, b));
                    }
                }
                """, ["24 358", "358 358", "358 24", "24 24"], 0,
                    "The Period is P11M24D, so getDays() is only 24. ChronoUnit.DAYS.between counts every day."),
            predict("""
                import java.time.*;
                public class Main {
                    public static void main(String[] args) {
                        LocalDate d = LocalDate.of(2026, 1, 1);
                        d.plusDays(5);
                        System.out.println(d);
                    }
                }
                """, ["2026-01-01", "2026-01-06", "2026-01-05", "Error: CompileError"], 0,
                    "LocalDate is immutable. plusDays returns a new date, which this code throws away."),
            predict("""
                import java.time.*;
                public class Main {
                    public static void main(String[] args) {
                        ZoneId ny = ZoneId.of("America/New_York");
                        ZonedDateTime noon = ZonedDateTime.of(LocalDateTime.of(2026, 3, 7, 12, 0), ny);
                        System.out.println(noon.plusDays(1).getHour() + " " + noon.plus(Duration.ofDays(1)).getHour());
                    }
                }
                """, ["12 13", "12 12", "13 13", "13 12"], 0,
                    "Clocks jump forward on 8 March 2026 in New York. plusDays keeps the wall-clock time; a Duration adds exactly 24 hours."),
            predict("""
                import java.time.*;
                public class Main {
                    public static void main(String[] args) {
                        ZonedDateTime z = ZonedDateTime.of(LocalDateTime.of(2026, 3, 8, 2, 30), ZoneId.of("America/New_York"));
                        System.out.println(z.toLocalTime());
                    }
                }
                """, ["03:30", "02:30", "01:30", "Error: DateTimeException"], 0,
                    "02:30 falls in the spring-forward gap, so it is moved forward by the length of the gap."),
            predict("""
                import java.time.*;
                public class Main {
                    public static void main(String[] args) {
                        Instant paid = Instant.parse("2026-12-22T18:30:00Z");
                        System.out.println(paid.atZone(ZoneId.of("Asia/Kolkata")).toLocalDateTime());
                    }
                }
                """, ["2026-12-23T00:00", "2026-12-22T18:30", "2026-12-22T13:00", "2026-12-23T00:00+05:30"], 0,
                    "IST is UTC+05:30, so 18:30 UTC is midnight the next day in India. LocalDateTime prints no offset."),
            concept("A recurring SIP payment should run on the same calendar day each month. Which amount do you add?",
                    ["Period.ofMonths(1)", "Duration.ofDays(30)", "Duration.ofHours(720)", "ChronoUnit.SECONDS"], 0,
                    "Months have different lengths; Period works in calendar units and clamps to month ends."),
            review("An AI formats ticket dates for an IRCTC-style app. Which line has the bug?", """
                LocalDate journey = LocalDate.of(2026, 12, 28);
                DateTimeFormatter f = DateTimeFormatter.ofPattern("YYYY-MM-dd");
                String shown = journey.format(f);
                System.out.println("Journey on " + shown);
                """, ["Line 2: YYYY is the week-based year, which can be next year for late-December dates; use uuuu or yyyy",
                      "Line 1: months are 0-based, so 12 is January", "Line 3: format mutates journey",
                      "Nothing is wrong"], 0,
                     "Week-based years change in the last days of December. The bug only shows up for a few days a year, which is why it slips through tests."),
            review("An AI wrote a date helper used by many request threads. What's wrong?", """
                class Dates {
                    private static final SimpleDateFormat FMT = new SimpleDateFormat("dd/MM/yyyy");

                    static String show(Date d) {
                        return FMT.format(d);
                    }
                }
                """, ["Line 2: SimpleDateFormat is not thread-safe, so concurrent calls can corrupt output; use a DateTimeFormatter",
                      "Line 2: the pattern should be DD/mm/YYYY", "Line 5: format returns null for old dates",
                      "Nothing is wrong"], 0,
                     "SimpleDateFormat keeps mutable state while formatting. DateTimeFormatter is immutable and safe to share."),
            scenario("A test for 'flash sale ends at midnight IST' passes in the morning and fails at night. What's the fix?",
                     ["Pass a Clock into the code and use Clock.fixed in the test", "Run the test only in the morning",
                      "Use Thread.sleep until midnight", "Switch from LocalDateTime to Date"], 0,
                     "The code reads the real system clock. Injecting a Clock makes 'now' a value the test controls."),
            fill("Fill in so it prints the shift length in minutes, `510`.", """
                import java.time.*;
                public class Main {
                    public static void main(String[] args) {
                        Duration shift = Duration.between(LocalTime.of(9, 15), LocalTime.of(17, 45));
                        System.out.println(shift.____());
                    }
                }
                """, ["toMinutes", "toHours", "getSeconds", "toDays"], 0,
                 "8 h 30 min is 510 minutes; toHours gives 8 and getSeconds 30600.", expect="510"),
            order("Put the lines in order so it prints `12:00`: a fixed clock at 10:00 UTC, moved two hours ahead.", [
                "var start = java.time.Instant.parse(\"2026-12-22T10:00:00Z\");",
                "var clock = java.time.Clock.fixed(start, java.time.ZoneOffset.UTC);",
                "var later = java.time.Clock.offset(clock, java.time.Duration.ofHours(2));",
                "System.out.println(java.time.LocalTime.now(later));",
            ], "Each line uses the value made by the line before: instant, fixed clock, offset clock, then the time it reports.", expect="12:00"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/package-summary.html",
        hook=hook(
            "An Instant is the moment a cricket ball is bowled. Fans in Mumbai, London and Sydney write different clock times on their scorecards (ZonedDateTime), but there was only one ball.",
            "Store the Instant; convert to a zone only to show it.",
        ),
    ),
    topic(
        "java-api-math", "Math, random numbers and big numbers", "core", 3, 4, 18,
        covers=[
            "Math methods: abs, pow, sqrt, max/min, round vs rint vs floor/ceil",
            "% vs Math.floorMod and Math.floorDiv for negative numbers",
            "Overflow-checked math: Math.addExact, multiplyExact, toIntExact",
            "Random vs ThreadLocalRandom vs SecureRandom, and seeds",
            "BigInteger operations including modPow",
            "BigDecimal: string constructor, scale, rounding modes, equals vs compareTo",
            "Floating-point comparison, NaN and -0.0",
        ],
        brief=md("""
            - `Math` is static helpers: `Math.max`, `Math.sqrt`, `Math.pow` (returns `double`), `Math.floor`/`ceil`.
            - `Math.round(2.5)` is `3` and `Math.round(-2.5)` is `-2`: it rounds half up. `Math.rint(2.5)` is `2.0` (half even).
            - `-7 % 3` is `-1`; `Math.floorMod(-7, 3)` is `2`. Use `floorMod` for circular indices.
            - `Math.addExact`, `multiplyExact`, `toIntExact` throw `ArithmeticException` instead of wrapping.
            - `Math.abs(Integer.MIN_VALUE)` is still negative.
            - Randomness: `Random` (seedable, repeatable), `ThreadLocalRandom.current()` (fast across threads), `SecureRandom` (OTPs, tokens).
            - `BigInteger` has no size limit; `modPow` does fast modular exponentiation.
            - Money: `new BigDecimal("0.10")`, never `new BigDecimal(0.1)`; set scale with a `RoundingMode`.
            - **Trap:** `new BigDecimal("1.10").equals(new BigDecimal("1.1"))` is `false`. Use `compareTo`.
        """),
        deep=md("""
            ### Math and its rounding rules
            `Math.floor` and `Math.ceil` return `double`; `Math.round(double)` returns a `long`, rounding to the nearest integer with ties going toward positive infinity: `round(2.5)` is 3, `round(-2.5)` is -2. `Math.rint` rounds halves to even and returns a `double`. A cast like `(int) -2.7` truncates toward zero to -2. `Math.pow(2, 10)` is `1024.0`, a `double`; for integer powers use a loop, `BigInteger.pow`, or shifts (`1L << 40`).

            ### Remainders and negative numbers
            `%` takes the sign of the left operand, so `-7 % 3` is `-1` and `-7 / 3` is `-2` (both truncate toward zero). `Math.floorMod(-7, 3)` is `2` and `Math.floorDiv(-7, 3)` is `-3`, matching mathematical floor. Use `floorMod` for wrap-around: the day before Monday (index 0) in a 7-day week is `Math.floorMod(0 - 1, 7)`, which is 6.

            ### Overflow you can catch
            `int` and `long` wrap silently. The `*Exact` methods throw instead:

            ```java
            Math.addExact(Integer.MAX_VALUE, 1);    // ArithmeticException: integer overflow
            Math.multiplyExact(100_000L, 100_000L); // 10000000000, fine as long
            Math.toIntExact(3_000_000_000L);        // ArithmeticException
            Math.abs(Integer.MIN_VALUE);            // -2147483648: no positive int exists
            ```

            Use them for money in paise, quantities and ids, where a wrapped value is a bug you want to see. In hot numeric loops plain arithmetic is fine when ranges are proven.

            ### Three kinds of random
            - `new Random(seed)` uses a documented linear congruential generator: the same seed gives the same sequence on every JVM. Good for simulations and tests; it is thread-safe but slow under contention.
            - `ThreadLocalRandom.current().nextInt(1, 7)` gives each thread its own generator: the default for concurrent code. It can't be seeded.
            - `SecureRandom` draws from a cryptographically strong source. Use it for OTPs, session tokens, password-reset links and salts. `Random` output can be predicted after seeing a few values.

            Java 17 added `RandomGenerator` as a common interface and newer algorithms (`RandomGenerator.of("L64X128MixRandom")`). `Math.random()` is a shared `Random` returning a `double` in [0, 1).

            ### BigInteger
            Immutable, arbitrary-precision integers. Each operation returns a new object:

            ```java
            BigInteger p = BigInteger.valueOf(1_000_000_007);
            System.out.println(BigInteger.TWO.pow(100));                         // 1267650600228229401496703205376
            System.out.println(BigInteger.TWO.modPow(BigInteger.valueOf(100), p)); // 976371285
            ```

            It also has `gcd`, `modInverse`, `isProbablePrime` and `bitLength`. It is far slower than `long`, so in contest code keep `long` with `% MOD` and reach for `BigInteger` only when values truly exceed 64 bits (factorials, RSA-style maths, exact combinatorics).

            ### BigDecimal for money
            A `BigDecimal` is an unscaled integer plus a **scale** (digits after the point): `2.50` is 250 with scale 2.

            ```java
            new BigDecimal(0.1);       // 0.1000000000000000055511151231257827021181583404541015625
            new BigDecimal("0.1");     // 0.1, exactly
            BigDecimal.valueOf(0.1);   // 0.1: goes through Double.toString
            new BigDecimal("2.345").setScale(2, RoundingMode.HALF_UP);   // 2.35
            new BigDecimal("2.345").setScale(2, RoundingMode.HALF_EVEN); // 2.34, banker's rounding
            new BigDecimal("100").divide(new BigDecimal("3"));           // ArithmeticException
            new BigDecimal("100").divide(new BigDecimal("3"), 2, RoundingMode.HALF_EVEN); // 33.33
            ```

            `divide` without a scale throws when the result doesn't terminate. `equals` compares value **and** scale, so `1.10` and `1.1` are not equal and both can sit in one `HashSet`; `compareTo` ignores scale. Keep amounts in paise as `long` or in `BigDecimal` with a fixed scale, and round once, at a clearly chosen point.

            ### Comparing doubles
            `0.1 + 0.2` prints `0.30000000000000004`, and adding `0.1` ten times gives `0.9999999999999999`. Compare with a tolerance: `Math.abs(a - b) < 1e-9`, or a relative one, `Math.abs(a - b) <= 1e-9 * Math.max(Math.abs(a), Math.abs(b))` for large values. `NaN != NaN`, and `0.0 == -0.0` is true, but `Double.compare` and `Double.equals` treat NaN as equal to itself and `-0.0` as less than `0.0`, which matters for sorting and hash keys.

            Use it when: `floorMod` for wrap-around, `*Exact` for counters and money, `SecureRandom` for anything a user could guess, `BigDecimal` with an explicit `RoundingMode` for currency.
        """),
        interview=[
            card("Why shouldn't you use double for money?",
                 "Binary floating point can't represent most decimal fractions exactly, so sums drift (0.1 added ten times is 0.9999999999999999). Use long paise or BigDecimal created from strings with an explicit scale and rounding mode.",
                 twists=["What does `new BigDecimal(0.1)` print, and how do you avoid it?",
                         "Is BigDecimal always the right answer for a high-frequency trading engine?"]),
            card("What's the difference between `%` and `Math.floorMod`?",
                 "`%` keeps the sign of the dividend, so -7 % 3 is -1. floorMod keeps the sign of the divisor, giving 2, which is what you want for circular buffers and wrap-around indices.",
                 twists=["Your ring buffer index goes negative when you step backwards. Which one-word change fixes it?"]),
            card("Random, ThreadLocalRandom or SecureRandom?",
                 "Random for repeatable sequences from a seed, ThreadLocalRandom for fast randomness in multithreaded code, SecureRandom for anything security-related such as OTPs and tokens.",
                 twists=["An attacker sees three OTPs generated with `new Random()`. Why is that dangerous?"], trap=True),
            card("Why is `new BigDecimal(\"2.50\").equals(new BigDecimal(\"2.5\"))` false?",
                 "BigDecimal.equals compares both the value and the scale (2 vs 1). compareTo compares only the numeric value and returns 0 here.",
                 twists=["You put 2.50 and 2.5 into a HashSet<BigDecimal> and a TreeSet<BigDecimal>. What are the sizes?"], trap=True),
            card("What is `Math.abs(Integer.MIN_VALUE)`?",
                 "Integer.MIN_VALUE itself, which is negative, because +2147483648 doesn't fit in an int. Math.absExact (Java 15) throws instead.",
                 twists=["Why can `Math.abs(hash) % n` produce a negative bucket index?"], trap=True),
        ],
        checks=[
            predict("""
                System.out.println(-7 % 3 + " " + Math.floorMod(-7, 3));
                """, ["-1 2", "2 2", "-1 -1", "1 2"], 0,
                    "% takes the sign of the left side; floorMod takes the sign of the divisor."),
            predict("""
                System.out.println(Math.addExact(Integer.MAX_VALUE, 1));
                """, ["Error: ArithmeticException", "-2147483648", "2147483648", "Error: CompileError"], 0,
                    "addExact checks for overflow and throws instead of wrapping."),
            predict("""
                System.out.println(Math.round(2.5) + " " + Math.round(-2.5) + " " + Math.rint(2.5));
                """, ["3 -2 2.0", "3 -3 3.0", "2 -2 2.0", "3 -3 2.0"], 0,
                    "Math.round sends ties toward positive infinity, so -2.5 becomes -2. rint rounds ties to the even number."),
            predict("""
                double total = 0;
                for (int i = 0; i < 10; i++) total += 0.1;
                System.out.println(total == 1.0);
                """, ["false", "true", "Error: ArithmeticException", "Error: CompileError"], 0,
                    "0.1 isn't exact in binary; ten of them sum to 0.9999999999999999."),
            predict("""
                var a = new java.math.BigDecimal("1.10");
                var b = new java.math.BigDecimal("1.1");
                System.out.println(a.equals(b) + " " + (a.compareTo(b) == 0));
                """, ["false true", "true true", "false false", "true false"], 0,
                    "equals also compares scale (2 vs 1); compareTo compares only the value."),
            predict("""
                var r = java.math.RoundingMode.HALF_EVEN;
                var u = java.math.RoundingMode.HALF_UP;
                var v = new java.math.BigDecimal("2.345");
                System.out.println(v.setScale(2, u) + " " + v.setScale(2, r));
                """, ["2.35 2.34", "2.35 2.35", "2.34 2.34", "2.34 2.35"], 0,
                    "HALF_UP rounds the tie away from zero; HALF_EVEN rounds it to the even digit, 4."),
            concept("Which is the right way to check two computed doubles are 'equal' in a physics simulation?",
                    ["Math.abs(a - b) < 1e-9 (or a relative tolerance for large values)", "a == b",
                     "Double.compare(a, b) == 0", "(int) a == (int) b"], 0,
                    "Rounding errors make exact equality unreliable; compare within a tolerance that fits the scale of the values."),
            review("An AI generates login OTPs. What's the security problem?", """
                private static final Random RNG = new Random();

                static String otp() {
                    int code = 100_000 + RNG.nextInt(900_000);
                    return String.valueOf(code);
                }
                """, ["Line 1: Random is predictable from a few outputs; use SecureRandom for OTPs",
                      "Line 4: the range can produce 7-digit codes", "Line 5: String.valueOf drops leading zeros",
                      "Nothing is wrong"], 0,
                     "java.util.Random is a 48-bit LCG; observed outputs reveal its state. SecureRandom is designed to resist that."),
            review("An AI splits a ₹1000 restaurant bill between 3 friends. Which line is the bug?", """
                BigDecimal total = new BigDecimal("1000.00");
                BigDecimal people = BigDecimal.valueOf(3);
                BigDecimal share = total.divide(people);
                System.out.println("Each pays " + share);
                """, ["Line 3: divide without a scale throws for 1000/3; pass a scale and RoundingMode",
                      "Line 1: BigDecimal must be built from a double", "Line 2: valueOf(3) has scale 2",
                      "Nothing is wrong"], 0,
                     "333.333... doesn't terminate. Use divide(people, 2, RoundingMode.HALF_EVEN) and decide who pays the leftover paisa."),
            scenario("A load-test tool runs 200 threads that each need random delays, and profiling shows them blocked on one shared Random. What do you change?",
                     ["Use ThreadLocalRandom.current() in each thread", "Switch to SecureRandom", "Create a new Random(42) in every call",
                      "Wrap the Random in synchronized"], 0,
                     "Random's state is updated atomically, so many threads contend on it. ThreadLocalRandom keeps one generator per thread."),
            fill("Fill in so stepping back from day 0 wraps to day 6 and prints `6`.", """
                int today = 0;
                int yesterday = Math.____(today - 1, 7);
                System.out.println(yesterday);
                """, ["floorMod", "floorDiv", "max", "min"], 0,
                 "floorMod(-1, 7) is 6. floorDiv gives -1, max 7, min -1.", expect="6"),
            order("Put the lines in order so it prints `333.33 0.01`: one share of a ₹1000 bill split three ways, and the paisa left over.", [
                "var total = new java.math.BigDecimal(\"1000.00\");",
                "var share = total.divide(java.math.BigDecimal.valueOf(3), 2, java.math.RoundingMode.HALF_EVEN);",
                "var left = total.subtract(share.multiply(java.math.BigDecimal.valueOf(3)));",
                "System.out.println(share + \" \" + left);",
            ], "Each line needs the one before: the total, the rounded share, what three shares leave over, then the print.", expect="333.33 0.01"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html",
        hook=hook(
            "A double is a ruler marked only in halves, quarters and eighths: you can't hit 0.1 exactly, only close. BigDecimal is counting coins, so ₹0.10 is exactly ten paise.",
            "double measures, BigDecimal counts; never let double count money.",
        ),
    ),
    topic(
        "java-api-optional", "Optional and null handling", "interview", 3, 4, 16,
        covers=[
            "Why null is a problem (the billion-dollar mistake)",
            "Optional.of, ofNullable, empty",
            "map, flatMap, filter, or, ifPresentOrElse, stream",
            "orElse vs orElseGet vs orElseThrow; get() is a smell",
            "Optional is for return types, not fields, parameters or collections",
            "Objects.requireNonNull and requireNonNullElse",
            "Helpful NullPointerException messages (Java 14+)",
            "OptionalInt, OptionalLong, OptionalDouble",
        ],
        brief=md("""
            - Any reference can be `null`, and the type system doesn't tell you which. One missed check is a `NullPointerException`.
            - `Optional<T>` is a box that holds a value or nothing; it makes "may be missing" part of a method's return type.
            - Create: `Optional.of(x)` (throws if `x` is null), `Optional.ofNullable(x)`, `Optional.empty()`.
            - Transform: `map` (wraps the result; a `null` result becomes empty), `flatMap` (for functions that already return `Optional`), `filter`.
            - Get out: `orElse(v)`, `orElseGet(() -> v)`, `orElseThrow()`. Avoid bare `get()`.
            - Use it for **return types**. Not for fields, parameters or `Optional<List<…>>` (return an empty list).
            - Guard inputs with `Objects.requireNonNull(arg, "arg")`.
            - Java 14+ NPE messages say which reference was null.
            - **Trap:** `orElse(loadFromDb())` always calls `loadFromDb()`, even when a value is present. Use `orElseGet`.
        """),
        deep=md("""
            ### The problem with null
            Tony Hoare called null references his "billion-dollar mistake". In Java every reference type quietly allows `null`, so the signature `User find(String id)` doesn't say whether "not found" is `null` or an exception. Callers forget the check and the program fails far from the cause.

            `Optional<T>` (Java 8) makes absence explicit in the return type: `Optional<User> find(String id)`. The caller has to decide what "missing" means.

            ### Creating and transforming
            ```java
            Optional<String> a = Optional.of("ravi@okaxis");   // NPE if the argument is null
            Optional<String> b = Optional.ofNullable(header);  // empty if header is null
            Optional<String> c = Optional.empty();

            String bank = a.map(s -> s.substring(s.indexOf('@') + 1))  // Optional[okaxis]
                           .filter(s -> !s.isBlank())
                           .orElse("unknown");
            ```

            - `map(f)` applies `f` if a value is present and wraps the result. If `f` returns `null`, the result is `Optional.empty()`.
            - `flatMap(f)` is for an `f` that returns an `Optional` itself; `map` would give `Optional<Optional<T>>`.
            - `filter(p)` keeps the value only if it passes.
            - `or(() -> other)` (Java 9) supplies a fallback **Optional**; `ifPresentOrElse(action, emptyAction)` (Java 9) branches; `stream()` (Java 9) gives a 0- or 1-element stream, handy with `flatMap` over a list of Optionals.

            ### Getting the value out
            ```java
            Supplier<String> slow = () -> { System.out.println("computed"); return "x"; };
            Optional.of("a").orElse(slow.get());   // prints "computed", returns "a"
            Optional.of("a").orElseGet(slow);      // returns "a", slow never runs
            user.orElseThrow(() -> new NotFoundException(id));
            ```

            `orElse` takes a value, so its argument is evaluated before the call. `orElseGet` takes a `Supplier` and only calls it when empty, which matters when the fallback hits a database or builds a big object. `orElseThrow()` with no arguments (Java 10) throws `NoSuchElementException`; it is the honest name for what `get()` does. Code like `if (opt.isPresent()) return opt.get();` is just a null check with extra steps.

            ### Where Optional does not belong
            The JDK designers intended it for return types. Avoid it:

            - as a **field**: it isn't `Serializable`, adds an object per field, and a field can itself be `null`;
            - as a **parameter**: callers can still pass `null`, and overloads or a nullable parameter read better;
            - around **collections**: return an empty `List`, not `Optional<List<T>>`;
            - in hot loops where the allocation matters (use `OptionalInt`, `OptionalLong`, `OptionalDouble` for primitives, which `IntStream.max()` already returns).

            Never return `null` from a method declared to return `Optional`.

            ### Failing fast with Objects
            ```java
            this.upiId = Objects.requireNonNull(upiId, "upiId must not be null");
            String name = Objects.requireNonNullElse(input, "guest");
            ```

            Checking at the boundary turns a mysterious NPE three layers later into an immediate, named one. `requireNonNullElse` and `requireNonNullElseGet` (Java 9) supply defaults.

            ### Helpful NullPointerException messages
            Since Java 14 (on by default since 15, JEP 358) the JVM explains which part was null:

            ```text
            Cannot invoke "String.length()" because the return value of "Order.customerName()" is null
            ```

            For local variables the message shows names like `"<local3>"` unless the class was compiled with `-g`, which most build tools do. These messages make chained calls like `order.customer().address().city()` debuggable without splitting them up.

            Use it when: a lookup can legitimately find nothing (return `Optional`), a public method receives arguments (`requireNonNull`), and reading production NPE logs (read the message, not just the line).
        """),
        interview=[
            card("What problem does Optional solve, and what doesn't it solve?",
                 "It makes 'this may be absent' visible in a method's return type so callers must handle it. It doesn't remove null from Java: an Optional variable can still be null, and it shouldn't be used for fields or parameters.",
                 twists=["Should a repository method return `Optional<List<Order>>`?",
                         "Is it OK for a method returning Optional to return null?"], trap=True),
            card("What's the difference between orElse and orElseGet?",
                 "orElse takes a value that is computed before the call, even when the Optional is full. orElseGet takes a Supplier and runs it only if the Optional is empty.",
                 twists=["`cache.find(id).orElse(db.load(id))` is slow even on cache hits. Why?"], trap=True),
            card("When do you use flatMap instead of map on an Optional?",
                 "When the mapping function itself returns an Optional. map would wrap it again into Optional<Optional<T>>; flatMap flattens it.",
                 twists=["`findUser(id).map(User::getManager)` where getManager returns Optional<User>. What's the type?"]),
            card("Why is Optional not recommended as a field type?",
                 "It isn't Serializable, adds an extra object per field, and the field could still be null. Keep the field nullable and expose an Optional from the getter if needed.",
                 twists=["A JPA entity has `private Optional<String> nickname;`. What problems can that cause?"]),
            card("What changed about NullPointerException in Java 14?",
                 "Helpful NPE messages (JEP 358) describe exactly which reference was null, for example the return value of a specific method or an array element. They are on by default from Java 15.",
                 twists=["Why might the message say `<local4>` instead of the variable name?"]),
        ],
        checks=[
            predict("""
                String header = null;
                String name = Optional.ofNullable(header).map(String::toUpperCase).orElse("guest");
                System.out.println(name);
                """, ["guest", "null", "Error: NullPointerException", "GUEST"], 0,
                    "ofNullable(null) is empty, map is skipped, and orElse supplies the fallback."),
            predict("""
                Supplier<String> slow = () -> { System.out.println("computed"); return "x"; };
                System.out.println(Optional.of("a").orElse(slow.get()));
                System.out.println(Optional.of("a").orElseGet(slow));
                """, ["computed\na\na", "a\na", "computed\na\ncomputed\na", "a\ncomputed\na"], 0,
                    "orElse's argument is evaluated before the call. orElseGet only calls the supplier when the Optional is empty."),
            predict("""
                String upi = null;
                Optional<String> o = Optional.of(upi);
                System.out.println(o.isPresent());
                """, ["Error: NullPointerException", "false", "true", "Optional.empty"], 0,
                    "Optional.of rejects null immediately. Use ofNullable when the value may be missing."),
            predict("""
                Optional<String> upi = Optional.of("ravi@okaxis");
                System.out.println(upi.map(s -> Optional.of(s)) + " " + upi.flatMap(s -> Optional.of(s.length())));
                """, ["Optional[Optional[ravi@okaxis]] Optional[11]", "Optional[ravi@okaxis] Optional[11]",
                      "Optional[Optional[ravi@okaxis]] Optional[Optional[11]]", "ravi@okaxis 11"], 0,
                    "map wraps whatever the function returns, even an Optional. flatMap expects an Optional and doesn't wrap it again."),
            predict("""
                Optional<String> r = Optional.of("x").map(s -> null);
                System.out.println(r.isPresent());
                """, ["false", "true", "Error: NullPointerException", "Error: CompileError"], 0,
                    "If the mapping function returns null, map returns Optional.empty() rather than throwing."),
            predict("""
                try {
                    Objects.requireNonNull(null, "upiId must not be null");
                } catch (NullPointerException e) {
                    System.out.println(e.getMessage());
                }
                """, ["upiId must not be null", "null", "Error: NullPointerException", "java.lang.NullPointerException"], 0,
                    "requireNonNull throws an NPE carrying your message, which is caught and printed."),
            concept("Where is Optional a good fit?",
                    ["The return type of `findByPnr(String pnr)`, which may find nothing", "A field in a JPA entity",
                     "A method parameter for an optional filter", "Wrapping a List that may be empty"], 0,
                    "Optional was designed for return values that may be absent. Use empty collections instead of Optional<List>."),
            review("An AI wrote this lookup. What's the main problem?", """
                String findCity(String pin) {
                    Optional<String> city = repo.cityFor(pin);
                    if (city.isPresent()) {
                        return city.get();
                    }
                    return null;
                }
                """, ["Lines 3-6: it turns the Optional back into a null, so callers are exposed to NPEs again; return the Optional or a default",
                      "Line 4: get() always throws", "Line 2: Optional can't hold a String", "Nothing is wrong"], 0,
                     "The point of Optional is lost. Return `repo.cityFor(pin)` or `repo.cityFor(pin).orElse(\"Unknown\")`."),
            review("An AI wrote a cache with a database fallback. Users say it's slow even when the cache is warm. Why?", """
                Product load(String sku) {
                    return cache.get(sku)
                                .orElse(database.fetch(sku));
                }
                """, ["Line 3: orElse evaluates database.fetch on every call; use orElseGet(() -> database.fetch(sku))",
                      "Line 2: cache.get should return null", "Line 3: orElse only works with constants", "Nothing is wrong"], 0,
                     "Arguments are evaluated before the method runs, so the database is hit even on a cache hit."),
            scenario("A production log shows `Cannot invoke \"Address.city()\" because the return value of \"Customer.address()\" is null` from `order.customer().address().city()`. What does it tell you?",
                     ["customer() returned a customer whose address() returned null", "order is null", "city() returned null",
                      "The JVM couldn't find the Address class"], 0,
                     "Helpful NPE messages name the exact call whose result was null, so you know address() is the culprit."),
            fill("Fill in so it prints `guest`.", """
                Optional<String> user = Optional.empty();
                System.out.println(user.____(() -> "guest"));
                """, ["orElseGet", "orElse", "orElseThrow", "map"], 0,
                 "orElseGet takes a Supplier. orElse needs a String, orElseThrow's supplier must make an exception, and map's function needs an argument.",
                 expect="guest"),
            order("Put the lines in order so it prints `okaxis`.", [
                "Optional<String> upi = Optional.of(\" ravi@okaxis \");",
                "Optional<String> trimmed = upi.map(String::trim);",
                "Optional<String> bank = trimmed.map(s -> s.substring(s.indexOf('@') + 1));",
                "System.out.println(bank.orElse(\"unknown\"));",
            ], "Each step maps the previous Optional; orElse unwraps at the end.", expect="okaxis"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Optional.html",
        hook=hook(
            "Optional is a parcel from a courier. You can't use what's inside without opening it, and the label warns that it might be empty, so you plan for both before you sign.",
            "Return Optional when something may be missing; never return null from it.",
        ),
    ),
    topic(
        "java-api-regex", "Regular expressions with Pattern and Matcher", "core", 2, 4, 18,
        covers=[
            "Compiling a Pattern once; Pattern is thread-safe, Matcher is not",
            "matches vs find vs lookingAt",
            "Groups, named groups, start/end and greedy vs lazy quantifiers",
            "replaceAll with $1 and ${name} references, and quoteReplacement",
            "split with regex and its traps (dots, pipes, trailing empties, limit -1)",
            "Escaping: double backslashes in Java strings, Pattern.quote",
            "Catastrophic backtracking (ReDoS) and how to avoid it",
        ],
        brief=md(r"""
            - `Pattern p = Pattern.compile("\\d{6}");` compiles once; `p.matcher(text)` makes a matcher per input. Keep the `Pattern` in a `static final` field.
            - `matches()` needs the **whole** input to match; `find()` searches for the next match anywhere; `lookingAt()` anchors only at the start.
            - Groups: in the regex `(\d+)(?<bank>\w+)`, `(\d+)` is `group(1)` and the named one is `group("bank")`; `group()` is the whole match.
            - `replaceAll("(\\d+)-(\\d+)", "$2-$1")` swaps; a literal `$` or `\` in the replacement needs `Matcher.quoteReplacement`.
            - In Java source, the regex `\d` is written `"\\d"`.
            - `split` takes a regex: `"1.2.3".split(".")` is empty. Use `"\\."` or `Pattern.quote(".")`.
            - `split` drops trailing empty strings unless you pass `-1` as the limit.
            - **Trap:** nested quantifiers like `(a+)+` can take exponential time on a bad input and freeze a server.
        """),
        deep=md(r"""
            ### Pattern and Matcher
            ```java
            private static final Pattern PIN = Pattern.compile("\\d{6}");

            Matcher m = PIN.matcher("Ship to 122017, Gurugram");
            if (m.find()) {
                System.out.println(m.group() + " at " + m.start());  // 122017 at 8
            }
            ```

            `Pattern.compile` parses the regex into a matching program, which costs time. `String.matches`, `String.replaceAll` and `String.split` compile a new `Pattern` on every call (split has a fast path for single literal characters). In a loop over a big log file, compile once. A `Pattern` is immutable and safe to share between threads; a `Matcher` holds position state and must not be shared.

            ### Three ways to match
            - `matches()`: the entire input must match, as if wrapped in `^…$`. `"PNR 4521367890".matches("\\d{10}")` is false.
            - `find()`: finds the next match anywhere; call it in a `while` loop to walk through all matches.
            - `lookingAt()`: the match must start at the beginning but needn't reach the end.

            ```java
            Matcher m = Pattern.compile("\\d+").matcher("IND 287/3 in 48.2 overs");
            List<String> nums = new ArrayList<>();
            while (m.find()) nums.add(m.group());
            System.out.println(nums);   // [287, 3, 48, 2]
            ```

            ### Groups
            Parentheses capture. Groups are numbered by their opening parenthesis from the left, starting at 1; group 0 is the whole match. Named groups are easier to read and survive edits:

            ```java
            Matcher m = Pattern.compile("(?<user>[\\w.]+)@(?<bank>\\w+)").matcher("pay ravi.k@okaxis now");
            if (m.find()) System.out.println(m.group("bank") + " " + m.group(1));  // okaxis ravi.k
            ```

            `(?:…)` groups without capturing. Quantifiers are **greedy** by default: on `"<b>hi</b>"`, `<.+>` matches the whole string, while the **lazy** `<.+?>` matches just `<b>`.

            ### Replacing
            ```java
            "2026-12-22".replaceAll("(\\d+)-(\\d+)-(\\d+)", "$3/$2/$1");             // 22/12/2026
            "2026-12-22".replaceAll("(?<y>\\d+)-(?<m>\\d+)-(?<d>\\d+)", "${d}.${m}.${y}"); // 22.12.2026
            ```

            In the replacement, `$n` and `${name}` refer to groups and `\` escapes the next character. So `"Total: X".replaceAll("X", "$5")` throws `IndexOutOfBoundsException: No group 5`. Wrap user-supplied text in `Matcher.quoteReplacement`, or use `String.replace`, which is literal and still replaces every occurrence. `Matcher.replaceAll(Function<MatchResult,String>)` (Java 9) computes each replacement in code.

            ### split and its traps
            ```java
            "1.2.3".split(".");                 // []: "." matches every char, all pieces empty
            "a|b|c".split("|");                 // [a, |, b, |, c]: "|" is an empty alternation
            "a|b|c".split(Pattern.quote("|"));  // [a, b, c]
            "a,b,,c,,".split(",");              // [a, b, , c]: trailing empties removed
            "a,b,,c,,".split(",", -1);          // [a, b, , c, , ]: limit -1 keeps them
            " a  b ".split("\\s+");             // [, a, b]: a leading separator gives an empty first piece
            ```

            For CSV-like data from banks or exam portals, trailing empty columns are real data, so use `-1`. Real CSV with quoted commas needs a parser, not `split`.

            ### Catastrophic backtracking
            Java's engine is a **backtracking** matcher. A pattern with nested or overlapping quantifiers, such as `^(\w+\s?)*$` or `(a+)+b`, can try an exponential number of ways to split the input before it reports "no match". A 40-character string can then pin a CPU for minutes. This is **ReDoS**, and has taken down real sites when user input reached such a regex.

            Defences:
            - Remove ambiguity: `^\w+(\s\w+)*$` gives each character only one way to match.
            - Use **possessive** quantifiers (`\w++`) or **atomic groups** (`(?>…)`), which never give back what they matched.
            - Limit input length before matching, and keep untrusted regexes (user-written patterns) away from your engine.

            Use it when: validating formats (PIN codes, PNRs, UPI ids), extracting fields from logs, and bulk find-and-replace. For structured formats (JSON, HTML, CSV) use a real parser.
        """),
        interview=[
            card("What's the difference between matches() and find()?",
                 "matches() succeeds only if the whole input matches the pattern. find() looks for the next substring that matches and can be called repeatedly to get every match. lookingAt() requires a match at the start only.",
                 twists=["`\"order 42\".matches(\"\\\\d+\")` is false but find() is true. Explain."], trap=True),
            card("Why compile a Pattern once instead of calling String.matches in a loop?",
                 "String.matches compiles a new Pattern on every call. A static final Pattern is compiled once, and because Pattern is immutable it can be shared by every thread; each thread creates its own Matcher.",
                 twists=["Can two threads share one Matcher?"]),
            card("What does `\"1.2.3\".split(\".\")` return?",
                 "An empty array. split takes a regex and `.` matches any character, so every piece is empty and trailing empty strings are removed. Escape it as `\"\\\\.\"` or use Pattern.quote(\".\").",
                 twists=["Why does `\"a,b,,\".split(\",\")` have length 2, and how do you keep the empty columns?"], trap=True),
            card("What is catastrophic backtracking?",
                 "With nested or overlapping quantifiers, a backtracking engine can try exponentially many ways to match before failing, so a short crafted input takes seconds or minutes. Fix it by making the pattern unambiguous, using possessive quantifiers or atomic groups, and limiting input length.",
                 twists=["Your login endpoint validates emails with a regex and CPU hits 100% after one request. What happened?"]),
            card("How do you refer to captured groups in a replacement?",
                 "`$1`, `$2` for numbered groups and `${name}` for named ones. A literal `$` or backslash must be escaped, which Matcher.quoteReplacement does for you.",
                 twists=["Why does `price.replaceAll(\"X\", userInput)` crash when the user types `$5`?"], trap=True),
        ],
        checks=[
            predict(r"""
                String text = "PNR 4521367890";
                boolean whole = text.matches("\\d{10}");
                boolean part = java.util.regex.Pattern.compile("\\d{10}").matcher(text).find();
                System.out.println(whole + " " + part);
                """, ["false true", "true true", "false false", "true false"], 0,
                    "matches needs the entire string to be ten digits; find only needs ten digits somewhere."),
            predict("""
                System.out.println("a,b,,c,,".split(",").length + " " + "a,b,,c,,".split(",", -1).length);
                """, ["4 6", "6 6", "4 4", "3 6"], 0,
                    "Without a limit, trailing empty strings are removed. A limit of -1 keeps every piece."),
            predict("""
                System.out.println("1.2.3".split(".").length);
                """, ["0", "3", "5", "1"], 0,
                    "`.` is a regex matching any character, so every piece is empty and the trailing empties are all removed."),
            predict(r"""
                var m = java.util.regex.Pattern.compile("(?<user>[\\w.]+)@(?<bank>\\w+)").matcher("pay ravi.k@okaxis now");
                if (m.find()) {
                    System.out.println(m.group("bank") + " " + m.group(1));
                }
                """, ["okaxis ravi.k", "ravi.k okaxis", "okaxis ravi", "ravi.k@okaxis ravi.k"], 0,
                    "The named group bank is the part after @; group 1 is the first group, user, which also matches the dot."),
            predict("""
                var g = java.util.regex.Pattern.compile("<.+>").matcher("<b>hi</b>");
                var l = java.util.regex.Pattern.compile("<.+?>").matcher("<b>hi</b>");
                g.find();
                l.find();
                System.out.println(g.group() + " " + l.group());
                """, ["<b>hi</b> <b>", "<b> <b>", "<b>hi</b> <b>hi</b>", "<b> </b>"], 0,
                    "Greedy .+ runs to the last >; lazy .+? stops at the first one."),
            predict("""
                System.out.println("Total: X".replaceAll("X", "$5"));
                """, ["Error: IndexOutOfBoundsException", "Total: $5", "Total: 5", "Total: X"], 0,
                    "$5 in a replacement means group 5, which doesn't exist. Use Matcher.quoteReplacement or String.replace for literal text."),
            concept("You must check that a whole form field is a valid 6-digit PIN code. Which call fits?",
                    ["Pattern.compile(\"\\\\d{6}\").matcher(pin).matches()", "matcher(pin).find()", "matcher(pin).lookingAt()", "pin.split(\"\\\\d\")"], 0,
                    "find and lookingAt accept extra characters around the digits; matches requires the whole field to be six digits."),
            review("An AI wrote this to count error lines in a 5 GB server log. What's the performance problem?", r"""
                long errors = 0;
                try (var lines = Files.lines(Path.of("app.log"))) {
                    for (String line : (Iterable<String>) lines::iterator) {
                        if (line.matches(".*ERROR \\d{3}.*")) errors++;
                    }
                }
                System.out.println(errors);
                """, ["Line 4: String.matches compiles the regex for every line; compile one Pattern and use find()",
                      "Line 2: Files.lines loads the whole file into memory", "Line 3: the cast to Iterable can't compile",
                      "Nothing is wrong"], 0,
                     "Recompiling on every one of millions of lines dominates the run time. A static Pattern with find() also drops the .* padding."),
            review("An AI validates usernames on a signup API. Which line is a denial-of-service risk?", r"""
                static final Pattern NAME = Pattern.compile("^(\\w+\\s?)*$");

                boolean valid(String input) {
                    return NAME.matcher(input).matches();
                }
                """, ["Line 1: the nested quantifier (\\w+\\s?)* backtracks exponentially on long inputs that fail at the end",
                      "Line 4: matches() is slower than find()", "Line 1: Pattern must not be static", "Nothing is wrong"], 0,
                     "A long run of letters followed by a symbol makes the engine try every way to split the letters. Write ^\\w+(\\s\\w+)*$ and cap the input length."),
            scenario("After a user pasted a 50-character string into a search box, one API server sits at 100% CPU and requests time out. Logs show a regex check. What's the likely cause?",
                     ["Catastrophic backtracking in the regex", "The garbage collector is out of memory", "The regex was not compiled with CASE_INSENSITIVE",
                      "Strings longer than 32 characters can't be matched"], 0,
                     "A backtracking engine can need exponential time on crafted input. Rewrite the pattern and limit the input size."),
            fill("Fill in the replacement so it prints `22/12/2026`.", r"""
                String iso = "2026-12-22";
                System.out.println(iso.replaceAll("(\\d+)-(\\d+)-(\\d+)", "____"));
                """, ["$3/$2/$1", "$1/$2/$3", "$3-$2-$1", "3/2/1"], 0,
                 "Group 3 is the day, 2 the month, 1 the year.", expect="22/12/2026"),
            order("Put the lines in order so it prints each number with its position: `287 at 4` then `3 at 8`.", [
                "var m = java.util.regex.Pattern.compile(\"\\\\d+\").matcher(\"IND 287/3\");",
                "while (m.find()) {",
                "    System.out.println(m.group() + \" at \" + m.start());",
                "}",
            ], "Make the matcher, then call find() in a loop; group() and start() describe the current match.", expect="287 at 4\n3 at 8"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/regex/Pattern.html",
        hook=hook(
            "A regex is a sniffer dog. matches() asks whether the whole suitcase is the thing; find() asks whether the thing is anywhere inside. A badly trained dog (nested quantifiers) sniffs every combination of pockets and never finishes.",
            "Compile once, choose matches or find on purpose, and never nest quantifiers.",
        ),
    ),
    topic(
        "java-api-reflection", "Reflection and annotations", "mastery", 2, 5, 25,
        covers=[
            "Class objects: .class, getClass(), Class.forName (which also initialises the class)",
            "Reading fields and calling methods reflectively; getMethods vs getDeclaredMethods",
            "setAccessible, IllegalAccessException and InvocationTargetException",
            "Annotations, @Target and retention policies (SOURCE, CLASS, RUNTIME)",
            "How frameworks (Spring, JUnit, Jackson, Hibernate) use reflection and annotations",
            "Reflection cost, caching and method handles",
            "Module restrictions: strong encapsulation and InaccessibleObjectException",
            "Writing a tiny annotation-driven runner at runtime (vs compile-time annotation processors)",
        ],
        brief=md("""
            - Every loaded class has one `Class` object: `String.class`, `obj.getClass()`, or `Class.forName("java.lang.String")` (loads and initialises it).
            - From a `Class` you get `Field`, `Method` and `Constructor` objects and can read, write and call them at run time.
            - `getMethods()` is public methods including inherited ones; `getDeclaredMethods()` is every method declared in that class, private too, none inherited.
            - Private members need `setAccessible(true)`; exceptions thrown by an invoked method arrive wrapped in `InvocationTargetException`.
            - Annotations are metadata. Only `@Retention(RetentionPolicy.RUNTIME)` annotations are visible to reflection; the default (`CLASS`) is not.
            - Spring finds `@Component` classes and injects dependencies, JUnit finds `@Test` methods, Jackson maps fields to JSON: all by reflection.
            - Reflection is slower than direct calls and skips compile-time checks. Cache `Method` objects.
            - Since Java 16/17, JDK internals are strongly encapsulated: `setAccessible` on them throws `InaccessibleObjectException`.
            - **Trap:** a custom annotation without `@Retention(RUNTIME)` compiles fine but your framework never sees it.
        """),
        deep=md(r"""
            ### Class objects
            The JVM creates one `Class` object per loaded class (per class loader). Three ways to get it:

            ```java
            Class<String> a = String.class;                     // compile-time literal
            Class<?> b = "upi".getClass();                      // runtime class of an object
            Class<?> c = Class.forName("java.lang.String");     // by name, may throw ClassNotFoundException
            System.out.println(a == b && b == c);               // true
            ```

            `Class.forName` loads **and initialises** the class (runs its static initialisers), which is how old JDBC drivers registered themselves. Loading by name lets plugin systems and frameworks use classes that weren't known when the code was compiled.

            ### Fields, methods, constructors
            ```java
            import java.lang.reflect.*;

            public class Main {
                public static void main(String[] args) throws Exception {
                    Wallet w = new Wallet();
                    Method owner = Wallet.class.getDeclaredMethod("owner");
                    owner.setAccessible(true);                 // private: needs this
                    System.out.println(owner.invoke(w));       // Asha
                    Field bal = Wallet.class.getDeclaredField("balance");
                    bal.setAccessible(true);
                    bal.setInt(w, 250);
                    System.out.println(bal.getInt(w));         // 250
                }
            }
            class Wallet {
                private int balance = 100;
                private String owner() { return "Asha"; }
            }
            ```

            - `getMethods()` / `getFields()`: public members, inherited ones included. `getDeclaredMethods()` / `getDeclaredFields()`: everything declared in this class, any access level, nothing inherited.
            - Calling a private member without `setAccessible(true)` throws `IllegalAccessException` (nested classes are an exception since Java 11: nestmates may access each other's privates).
            - If the invoked method throws, `invoke` throws `InvocationTargetException`; the real exception is `getCause()`.
            - `getDeclaredMethods()` returns methods in **no particular order**. Sort them if order matters.
            - `Constructor.newInstance` creates objects; `clazz.getDeclaredConstructor().newInstance()` replaces the deprecated `clazz.newInstance()`.

            ### Annotations and retention
            An annotation is metadata attached to code. Its **retention** decides how long it lives:

            - `SOURCE`: discarded by the compiler (`@Override`, `@SuppressWarnings`). Seen only by the compiler and compile-time annotation processors such as Lombok.
            - `CLASS` (the **default**): kept in the `.class` file, invisible to reflection. Used by bytecode tools.
            - `RUNTIME`: available through `isAnnotationPresent` and `getAnnotation`. Everything Spring and JUnit read.

            `@Target` limits where it can go (`METHOD`, `FIELD`, `TYPE`, …). Annotation elements look like methods: `@interface Route { String value(); String method() default "GET"; }`.

            ### How frameworks use it
            - **Spring** scans packages for `@Component`/`@Service`, calls constructors reflectively, and injects dependencies into constructor parameters or `@Autowired` fields. `@Transactional` works by generating a proxy class around your bean.
            - **JUnit 5** finds methods annotated `@Test`, creates a fresh test instance for each, and invokes them, catching exceptions to report failures.
            - **Jackson** and **Hibernate** read fields or getters to map objects to JSON or table rows.

            ### A tiny test runner
            ```java
            import java.lang.annotation.*;
            import java.lang.reflect.*;
            import java.util.*;

            public class Main {
                @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.METHOD) @interface Check {}

                static class Tests {
                    @Check public void upiIdHasAt() { if (!"ravi@okaxis".contains("@")) throw new AssertionError(); }
                    @Check public void amountPositive() { int paise = -500; if (paise <= 0) throw new AssertionError("negative"); }
                }

                public static void main(String[] args) throws Exception {
                    List<Method> checks = new ArrayList<>();
                    for (Method m : Tests.class.getDeclaredMethods())
                        if (m.isAnnotationPresent(Check.class)) checks.add(m);
                    checks.sort(Comparator.comparing(Method::getName));
                    for (Method m : checks) {
                        try {
                            m.invoke(new Tests());
                            System.out.println("PASS " + m.getName());
                        } catch (InvocationTargetException e) {
                            System.out.println("FAIL " + m.getName() + ": " + e.getCause().getMessage());
                        }
                    }
                }
            }
            // FAIL amountPositive: negative
            // PASS upiIdHasAt
            ```

            This is the heart of JUnit in 20 lines. A **compile-time annotation processor** (`javax.annotation.processing`, used by Lombok, MapStruct and Dagger) is a different thing: it runs inside `javac` and generates source, so there is no reflection cost at run time.

            ### Cost and limits
            A reflective call does access checks, boxes arguments into an `Object[]` and is harder for the JIT to inline, so it is slower than a direct call. Looking up a `Method` by name is the expensive part: look up once and cache it. Java 18 (JEP 416) rebuilt core reflection on **method handles** (`java.lang.invoke`), which you can also use directly for faster dynamic calls. Reflection also loses compile-time safety: a renamed method becomes a `NoSuchMethodException` at run time.

            Since Java 9 the JDK is split into modules, and from Java 16 (JEP 396) and 17 (JEP 403) its internals are **strongly encapsulated**: `String.class.getDeclaredField("value").setAccessible(true)` throws `InaccessibleObjectException`. Older libraries that poked at JDK internals broke on upgrade. The fix is a newer library; `--add-opens java.base/java.lang=ALL-UNNAMED` is a temporary workaround. Your own modules expose packages to frameworks with `opens` in `module-info.java`.

            Use it when: writing frameworks, plugin loaders, serializers and test tools. In application code, prefer interfaces, lambdas and generated code; reach for reflection only when the type is truly unknown until run time.
        """),
        interview=[
            card("How does a framework like Spring or JUnit use reflection?",
                 "It scans classes for RUNTIME annotations such as @Component or @Test, creates instances through constructors reflectively, injects dependencies into constructor parameters or fields, and invokes methods with Method.invoke. Spring also generates proxy classes for features like @Transactional.",
                 twists=["Your custom @Route annotation is never picked up by your mini framework, though the code compiles. What's missing?"]),
            card("What's the difference between getMethods() and getDeclaredMethods()?",
                 "getMethods returns public methods, including inherited ones from superclasses and interfaces. getDeclaredMethods returns all methods declared in that class, including private ones, but none that are inherited.",
                 twists=["How do you find a private method declared in a superclass?"], trap=True),
            card("What are the annotation retention policies?",
                 "SOURCE (dropped by the compiler), CLASS (kept in the .class file but not visible at run time; the default), and RUNTIME (readable through reflection).",
                 twists=["Which retention does @Override have, and why doesn't it need more?"], trap=True),
            card("Can reflection break a singleton? How do you stop it?",
                 "Yes: getDeclaredConstructor().setAccessible(true).newInstance() calls a private constructor and makes a second instance. A constructor that throws if the instance exists helps; an enum singleton is safest because the JVM refuses to create enum instances reflectively.",
                 twists=["Why is the enum singleton also safe against serialization?"]),
            card("Why is reflection slow, and how do you limit the cost?",
                 "Lookups by name are expensive, calls add access checks and argument boxing, and the JIT can't optimise them as well as direct calls. Cache Method and Field objects, call setAccessible once, or use MethodHandles; frameworks also generate bytecode or use compile-time processors.",
                 twists=["A JSON library calls getDeclaredField on every request. What would you change?"]),
            card("Why did a library start throwing InaccessibleObjectException after a Java 17 upgrade?",
                 "Java 16 and 17 strongly encapsulate JDK internals, so setAccessible on private members of java.base classes is denied unless the package is opened. Upgrade the library; --add-opens is a stopgap.",
                 twists=["What does `opens` in module-info.java do that `exports` doesn't?"]),
        ],
        checks=[
            predict("""
                Class<?> byName = Class.forName("java.lang.String");
                System.out.println((byName == "upi".getClass()) + " " + (byName == String.class));
                """, ["true true", "true false", "false true", "false false"], 0,
                    "A class loader keeps one Class object per class, so every route returns the same object."),
            predict("""
                Class<?> c = Class.forName("com.shop.Missing");
                System.out.println(c.getName());
                """, ["Error: ClassNotFoundException", "null", "com.shop.Missing", "Error: CompileError"], 0,
                    "Loading by name happens at run time, so a missing class is a checked ClassNotFoundException, not a compile error."),
            predict("""
                import java.lang.annotation.*;
                import java.lang.reflect.*;

                public class Main {
                    @Retention(RetentionPolicy.RUNTIME) @interface Check {}
                    @interface Note {}

                    static class Wallet {
                        @Check public void credit() {}
                        @Note public void debit() {}
                    }

                    public static void main(String[] args) throws Exception {
                        Method credit = Wallet.class.getMethod("credit");
                        Method debit = Wallet.class.getMethod("debit");
                        System.out.println(credit.isAnnotationPresent(Check.class) + " " + debit.isAnnotationPresent(Note.class));
                    }
                }
                """, ["true false", "true true", "false false", "false true"], 0,
                    "Note has the default CLASS retention: it's in the class file but invisible to reflection."),
            predict("""
                import java.lang.reflect.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Wallet w = new Wallet();
                        Method owner = Wallet.class.getDeclaredMethod("owner");
                        try {
                            owner.invoke(w);
                        } catch (IllegalAccessException e) {
                            System.out.println("denied");
                        }
                        owner.setAccessible(true);
                        System.out.println(owner.invoke(w));
                    }
                }

                class Wallet {
                    private String owner() { return "Asha"; }
                }
                """, ["denied\nAsha", "Asha\nAsha", "denied\ndenied", "Error: NoSuchMethodException"], 0,
                    "getDeclaredMethod finds the private method, but calling it from another class is denied until setAccessible(true)."),
            predict("""
                var value = String.class.getDeclaredField("value");
                value.setAccessible(true);
                System.out.println("opened");
                """, ["Error: InaccessibleObjectException", "opened", "Error: NoSuchFieldException", "Error: IllegalAccessException"], 0,
                    "java.base doesn't open java.lang to your code, so since Java 16/17 setAccessible on String's internals is refused."),
            predict("""
                import java.lang.annotation.*;
                import java.lang.reflect.*;
                import java.util.*;

                public class Main {
                    @Retention(RetentionPolicy.RUNTIME) @interface Check {}

                    static class Tests {
                        @Check public void credit() {}
                        public void helper() {}
                        @Check public void audit() {}
                    }

                    public static void main(String[] args) {
                        List<String> found = new ArrayList<>();
                        for (Method m : Tests.class.getDeclaredMethods())
                            if (m.isAnnotationPresent(Check.class)) found.add(m.getName());
                        Collections.sort(found);
                        System.out.println(found);
                    }
                }
                """, ["[audit, credit]", "[credit, audit]", "[audit, credit, helper]", "[]"], 0,
                    "Only the annotated methods are kept, and sorting makes the order stable; getDeclaredMethods itself promises no order."),
            concept("Which annotation can a framework read with `method.getAnnotation(...)` at run time?",
                    ["One declared with @Retention(RetentionPolicy.RUNTIME)", "Any annotation, retention doesn't matter",
                     "One with the default retention", "One with @Retention(RetentionPolicy.SOURCE)"], 0,
                    "Only RUNTIME annotations are stored in a form reflection can see; the default is CLASS."),
            review("An AI wrote a mini HTTP router. Handlers are never found, though everything compiles. Why?", """
                @Target(ElementType.METHOD)
                @interface Route { String value(); }

                class Router {
                    void register(Object controller) {
                        for (Method m : controller.getClass().getDeclaredMethods()) {
                            Route r = m.getAnnotation(Route.class);
                            if (r != null) handlers.put(r.value(), m);
                        }
                    }
                }
                """, ["Line 1-2: Route has no @Retention(RUNTIME), so getAnnotation always returns null",
                      "Line 6: getDeclaredMethods only returns private methods", "Line 7: getAnnotation needs a String name",
                      "Nothing is wrong"], 0,
                     "Without RUNTIME retention the annotation is not visible to reflection. Add @Retention(RetentionPolicy.RUNTIME)."),
            review("An AI wrote a test runner that must run `setUp` before the other checks. What's the bug?", """
                for (Method m : Tests.class.getDeclaredMethods()) {
                    if (m.isAnnotationPresent(Check.class)) {
                        m.invoke(instance);   // assumes setUp comes first
                    }
                }
                """, ["Line 1: getDeclaredMethods returns methods in no guaranteed order, so setUp may run later",
                      "Line 3: invoke can't call public methods", "Line 2: isAnnotationPresent only works on fields",
                      "Nothing is wrong"], 0,
                     "The order is unspecified and differs between JVMs. Real frameworks use explicit lifecycle annotations like @BeforeEach."),
            scenario("After moving a service from Java 11 to Java 17, an old serialization library fails at startup with `InaccessibleObjectException: module java.base does not \"opens java.util\"`. What's the right fix?",
                     ["Upgrade the library; use --add-opens only as a short-term workaround", "Downgrade every server to Java 8",
                      "Catch the exception and ignore it", "Make every class in the app public"], 0,
                     "Java 17 strongly encapsulates JDK internals. Maintained libraries no longer reach into them; --add-opens reopens a package if you must."),
            fill("Fill in so the method is called reflectively and it prints `paid`.", """
                import java.lang.reflect.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Method pay = Main.class.getMethod("pay");
                        System.out.println(pay.____(new Main()));
                    }

                    public String pay() { return "paid"; }
                }
                """, ["invoke", "call", "apply", "run"], 0,
                 "Method.invoke(target, args...) calls the method on the target object.", expect="paid"),
            order("Put the lines in order so it builds a StringBuilder by name and prints `iahc`.", [
                "Class<?> c = Class.forName(\"java.lang.StringBuilder\");",
                "Object sb = c.getConstructor(String.class).newInstance(\"chai\");",
                "var reverse = sb.getClass().getMethod(\"reverse\");",
                "System.out.println(reverse.invoke(sb));",
            ], "Load the class, create an instance through its constructor, look up the method on it, then invoke it.", expect="iahc"),
        ],
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/reflect/package-summary.html",
        hook=hook(
            "Reflection is a hotel master key card. Housekeeping (frameworks) can open any room and read every label on the door, but only labels printed in permanent ink (RUNTIME retention) are still there when they arrive, and some floors (JDK modules) refuse even the master key.",
            "Reflection reads RUNTIME annotations and opens what modules allow; cache what you look up.",
        ),
    ),
]

MEDIA = {
    "java-api-object": [diagram(
        "Two references, one object",
        "a and b point at the same String, so a == b. c points at a different object with the same characters: a == c is false, a.equals(c) is true.",
        [box("a", "a", 0, 0, tone="name"), box("b", "b", 0, 1, tone="name"), box("c", "c", 0, 3, tone="name"),
         box("o1", "\"upi\"", 2, 0, sub="String object #1", tone="object"),
         box("o2", "\"upi\"", 2, 3, sub="String object #2", tone="object"),
         box("eq", "a.equals(c) is true", 4, 2, sub="same characters", tone="accent")],
        [arrow("a", "o1"), arrow("b", "o1"), arrow("c", "o2"),
         arrow("o1", "eq", "compare value", dashed=True), arrow("o2", "eq", dashed=True)],
    )],
    "java-api-time": [diagram(
        "Moving between java.time types",
        "An Instant becomes a ZonedDateTime once you add a zone; drop the zone to get the wall-clock LocalDateTime, then its date or time.",
        [box("inst", "Instant", 0, 1, sub="one moment, UTC line", tone="object"),
         box("zone", "ZoneId", 1, 0, sub="Asia/Kolkata", tone="name"),
         box("zdt", "ZonedDateTime", 2, 1, sub="moment + zone rules", tone="accent"),
         box("ldt", "LocalDateTime", 3, 1, sub="wall clock, no zone"),
         box("ld", "LocalDate", 4, 0, sub="2026-12-23"),
         box("lt", "LocalTime", 4, 2, sub="00:00"),
         box("back", "toInstant()", 1, 2, sub="back to the moment", tone="muted")],
        [arrow("inst", "zdt", "atZone"), arrow("zone", "zdt"), arrow("zdt", "ldt", "toLocalDateTime"),
         arrow("ldt", "ld"), arrow("ldt", "lt"), arrow("zdt", "back", dashed=True), arrow("back", "inst", dashed=True)],
    )],
    "java-api-regex": [diagram(
        "Groups in (?<user>[\\w.]+)@(?<bank>\\w+)",
        "Matching \"pay ravi.k@okaxis now\": find() locates the match, group 0 is all of it, and each parenthesis captures its part.",
        [box("in", "pay ravi.k@okaxis now", 0, 0, sub="input", tone="muted"),
         box("g0", "group() / group(0)", 1, 1, sub="ravi.k@okaxis", tone="accent"),
         box("g1", "group(1) / \"user\"", 0, 3, sub="ravi.k", tone="object"),
         box("g2", "group(2) / \"bank\"", 2, 3, sub="okaxis", tone="object")],
        [arrow("in", "g0", "find()"), arrow("g0", "g1"), arrow("g0", "g2")],
    )],
    "java-api-reflection": [diagram(
        "Everything starts from the Class object",
        "One Class object per loaded class. From it you reach fields, methods, constructors and RUNTIME annotations.",
        [box("src", "Class.forName(name)", 0, 0, sub="or X.class, obj.getClass()", tone="name"),
         box("cls", "Class<?>", 2, 0, sub="one per class per loader", tone="accent"),
         box("f", "Field", 0, 2, sub="get / set values"),
         box("m", "Method", 1, 2, sub="invoke(target, args)"),
         box("k", "Constructor", 3, 2, sub="newInstance(args)"),
         box("a", "Annotation", 4, 2, sub="RUNTIME retention only"),
         box("acc", "setAccessible(true)", 1, 4, sub="private, if module allows", tone="muted")],
        [arrow("src", "cls"), arrow("cls", "f"), arrow("cls", "m"), arrow("cls", "k"), arrow("cls", "a"),
         arrow("f", "acc", dashed=True), arrow("m", "acc", dashed=True)],
    )],
}
