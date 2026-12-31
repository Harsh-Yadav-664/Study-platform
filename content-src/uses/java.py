from lib import use

USES = {
    "java-start-why": use(
        where=[
            "Joining a Spring Boot backend team at an Indian service company: knowing that `javac` makes bytecode and the JVM runs it explains why the same jar runs on your laptop and the Linux server.",
            "Banks and payment firms still run Java 8, 11 or 17 because LTS releases get years of security fixes, so you must know which features your team's version allows.",
            "Interviewers often open with JDK vs JRE vs JVM and why Java over Python for a high-traffic service; a clear two-line answer sets the tone for the round.",
        ],
        try_it="Run `java -version` and `javac -version` on your laptop and note your JDK. Then list three apps you use daily (a bank app, a food app, a payment app) and search their job postings to see which ones hire Java backend developers.",
    ),
    "java-start-first-program": use(
        where=[
            "College lab exams ask you to read marks or numbers from the keyboard; knowing the `nextInt` then `nextLine` trap with `Scanner` saves you from a skipped input in front of the examiner.",
            "Writing a quick one-off script at work, like converting a list of IDs, is faster with single-file launch `java Tool.java` than setting up a full project.",
            "Testing how a method behaves before putting it in production code: `jshell` gives you an answer in seconds without creating a class.",
        ],
        try_it="Write `Main.java` that asks for your name and monthly pocket money or salary with `Scanner`, then prints a formatted line with `printf` showing what 20 percent savings would be. Run it with `java Main.java`, then try the same calculation in `jshell`.",
    ),
    "java-start-types": use(
        where=[
            "Computing milliseconds in 30 days as `30 * 24 * 60 * 60 * 1000` overflows an `int` and silently gives a wrong cache expiry; writing `1000L` fixes it.",
            "Payment amounts stored in paise as `long` instead of `int`, because a few crore rupees in paise exceeds the `int` limit of about 2.1 billion.",
            "Interview output questions test casts like `(byte) 200` and `int` overflow, expecting you to explain the wrapped result rather than guess.",
        ],
        try_it="In `jshell`, compute the number of seconds you have been alive using `int`, then using `long`, and compare. Try `Integer.MAX_VALUE + 1`, `(byte) 200` and `1_000_000 * 3_000` to see the wrap for yourself.",
    ),
    "java-start-project": use(
        where=[
            "Your first week on a Spring Boot project: classes live in `com.company.orders.service` and folders must match, or the build fails with confusing errors.",
            "A production bug report arrives as a stack trace; reading it from the top `Caused by` down to your own package line tells you which file and line broke.",
            "Running a class from the terminal in a lab needs its full name, like `java com.lab.Main`, with the classpath pointing at the right folder.",
        ],
        try_it="Create folders `src/com/me/tools`, put a `Greeter` class and a `Main` class in package `com.me.tools`, then compile with `javac -d out` and run with `java -cp out com.me.tools.Main`. Add a deliberate division by zero and read the stack trace line by line.",
    ),
    "java-basics-operators": use(
        where=[
            "Picking a shard or bucket from a hash code: `hash % n` can be negative and crash with an index error, while `Math.floorMod(hash, n)` always gives a valid slot.",
            "Feature flags and permissions packed into an `int` use `&`, `|` and shifts, common in Android code and in compact network protocols.",
            "Interview output rounds love `x = x++`, `byte b += 1` and `>>` vs `>>>` on negative numbers; knowing the rules turns a trap into easy marks.",
        ],
        try_it="In `jshell`, compute which day of the week it was 100 days ago using `%` with a negative offset, then with `Math.floorMod`, and see which is correct. Then store three permissions (read, write, delete) as bits in one `int` and test each with `&`.",
    ),
    "java-basics-control": use(
        where=[
            "Mapping order status codes to messages in a delivery app backend: an arrow `switch` expression returns a value and cannot fall through by accident.",
            "Java 21 pattern matching in `switch` handles different event types from a payment gateway, like refund, capture or failure, in one readable block with compile-time exhaustiveness.",
            "Breaking out of nested loops when searching a 2D grid in a coding round is cleaner with a labelled `break` than extra flags.",
        ],
        try_it="Write a tiny electricity bill calculator in `Main.java`: read units used, then use a `switch` expression on slab ranges to compute the bill. Rewrite one slab with an old-style `switch` without `break` to watch fall-through give a wrong answer.",
    ),
    "java-basics-methods": use(
        where=[
            "A helper that reassigns its `List` parameter to a new list does nothing for the caller, a bug that pass-by-value explains instantly during code review.",
            "Calling `list.remove(1)` on a `List<Integer>` removes the item at index 1, not the value 1, a real bug in deduplication code.",
            "Interviewers ask whether Java is pass-by-reference and which overload gets called with `null` or a `short`; they want widening, then boxing, then varargs.",
        ],
        try_it="In `jshell`, write a method that tries to swap two `int` values and another that changes a field of an object passed in; print before and after to see which change survives. Then make a `List<Integer>` of 5, 1, 3 and call `remove(1)` versus `remove(Integer.valueOf(1))`.",
    ),
    "java-basics-strings": use(
        where=[
            "Comparing a user's entered OTP or coupon code with `==` passes in tests but fails in production; `equals` compares the text itself.",
            "Building a large CSV export or SQL batch in a loop with `+` creates thousands of throwaway strings; `StringBuilder` keeps it fast.",
            "Text blocks make JSON request bodies and SQL queries in tests readable without dozens of escaped quotes and `\\n`.",
        ],
        try_it="Write a script that reads your own text file (notes or a chat export), counts words with `split(\"\\\\s+\")`, and builds a report with `StringBuilder`. Time building a 100,000-line string with `+` versus `StringBuilder` using `System.nanoTime()`.",
    ),
    "java-basics-arrays": use(
        where=[
            "Coding rounds on platforms with tight limits use `int[]` with `Arrays.sort` and `binarySearch` because they are faster and lighter than boxed lists.",
            "Debugging a matrix or seat-map bug is much easier when you print it with `Arrays.deepToString` instead of seeing `[[I@1b6d3586`.",
            "`Arrays.asList` returns a fixed-size list, so calling `add` on it throws `UnsupportedOperationException`, a classic bug in config-loading code.",
        ],
        try_it="Put your last 10 phone bill or expense amounts into an `int[]`, sort it, print it with `Arrays.toString`, and use `binarySearch` to check if a specific amount exists. Then wrap it with `Arrays.asList` on an `Integer[]` and try `add` to see the exception.",
    ),
    "java-basics-wrappers": use(
        where=[
            "Comparing two `Integer` user IDs with `==` works for small test IDs and fails for real ones above 127, a bug that reaches production regularly.",
            "Loan EMI and GST calculations in fintech use `BigDecimal` with an explicit `RoundingMode`, because `0.1 + 0.2` with `double` is not exactly 0.3.",
            "Spring and JPA return `Integer` or `Long` that can be `null`; unboxing it into an `int` throws a `NullPointerException` far from the real cause.",
        ],
        try_it="In `jshell`, add 0.10 rupees ten times with `double`, then with `BigDecimal(\"0.10\")`, and compare. Then test `Integer a = 127, b = 127` and `Integer c = 128, d = 128` with `==` and `equals`.",
    ),
    "java-basics-chars": use(
        where=[
            "Limiting a username or post to 30 characters with `length()` cuts emoji and some Hindi text in half, showing broken symbols to users.",
            "Validating PIN codes or phone numbers with `Character.isDigit` also accepts Devanagari and Arabic digits, which may break later parsing.",
            "Interview questions ask what `'a' + 1` prints and how to count real characters in a string with emoji using `codePointCount`.",
        ],
        try_it="In `jshell`, take a message you actually sent with an emoji and some Hindi or other language text. Print `length()`, `codePointCount(0, s.length())` and `codePoints().count()`, then check `Character.isDigit` on a Devanagari digit.",
    ),
    "java-basics-keywords": use(
        where=[
            "A `final List` field in a Spring service can still be modified, so shared configuration needs an immutable list, not just the `final` keyword.",
            "Static initializer blocks load lookup tables like state codes or tax slabs once per class, and initialization order explains why one is `null` during startup.",
            "Interviewers ask whether static methods can be overridden and why lambdas need effectively final variables; both have short exact answers.",
        ],
        try_it="Write a class with a static block, an instance block and a constructor that each print a line, plus a subclass doing the same. Create two objects and predict the print order before running `java Main.java`.",
    ),
    "java-oop-classes": use(
        where=[
            "Modelling a `BankAccount` with private fields and validation in the constructor stops code elsewhere from setting a negative balance directly.",
            "Adding a constructor with parameters removes the default one, which breaks JPA or Jackson that need a no-argument constructor.",
            "Low-level design rounds start with turning nouns like Vehicle, Slot and Ticket into classes with the right access modifiers.",
        ],
        try_it="Model your own phone contacts as a `Contact` class with private fields, two constructors chained with `this(...)`, and validation that rejects an empty name. Create five of your real contacts in `main` and print them.",
    ),
    "java-oop-inheritance": use(
        where=[
            "A notification service sends SMS, email and push through a common `Notifier` reference; dynamic dispatch picks the right `send` at run time.",
            "Calling an overridable method from a parent constructor reads child fields before they are set, causing `null` bugs in Android base activities.",
            "Interviewers ask the difference between overriding, overloading and hiding, and why composition is often better than deep inheritance.",
        ],
        try_it="Write a `Payment` base class with `UpiPayment` and `CardPayment` subclasses that override `fee()`. Put them in one `List<Payment>`, total the fees for your last week's real payments, and add `@Override` to see the compiler catch a typo.",
    ),
    "java-oop-abstraction": use(
        where=[
            "Spring services depend on a `PaymentGateway` interface, so switching between Razorpay-style and bank gateways means adding a class, not editing callers.",
            "Default methods let a library add a method to an interface without breaking every company's existing implementation.",
            "Interview staple: abstract class vs interface since Java 8, and how to resolve two conflicting default methods with `X.super.m()`.",
        ],
        try_it="Define a `Shape` interface with `area()` and a default `describe()`, then implement it for the rooms in your home using their real measurements. Add a second interface with the same default method and resolve the clash with `X.super.describe()`.",
    ),
    "java-oop-object-methods": use(
        where=[
            "Putting `Customer` objects in a `HashSet` to remove duplicates fails silently if `equals` is overridden without `hashCode`.",
            "Sorting a leaderboard by score descending, then name, is one chained `Comparator.comparing(...).reversed().thenComparing(...)` call.",
            "A `BigDecimal` of 2.0 and 2.00 counts as two items in a `HashSet` but one in a `TreeSet`, a real surprise in billing code.",
        ],
        try_it="Create a `Student` class with your friends' names and marks, add duplicates to a `HashSet` before and after writing `equals` and `hashCode`, and see the count change. Then sort them with a `Comparator` by marks, then name.",
    ),
    "java-oop-records-sealed": use(
        where=[
            "Spring Boot request and response DTOs as records cut boilerplate and make the data carriers immutable by default.",
            "A sealed `PaymentResult` with `Success`, `Failed` and `Pending` lets the compiler warn when a new outcome is not handled in a `switch`.",
            "Compact constructors validate input once, for example rejecting a negative amount or a blank account number, at creation time.",
        ],
        try_it="Write a `record Transaction(String merchant, BigDecimal amount, String date)` with a compact constructor that rejects negative amounts. Load five of your real transactions, then model a sealed `Category` type and switch over it to label each one.",
    ),
    "java-oop-nested": use(
        where=[
            "In Android, an anonymous or inner class listener holding the `Activity` keeps it alive after rotation, a common memory leak.",
            "A `Builder` is usually a static nested class, so `new Order.Builder()` needs no outer object and holds no hidden reference.",
            "Interviewers ask how `this` differs inside a lambda versus an anonymous class, and how to create an inner class instance.",
        ],
        try_it="Write an `Outer` class with a static nested class, an inner class, and an anonymous `Runnable`; print `this` in each and in a lambda. Compile with `javac` and list the generated `.class` files to see which ones exist.",
    ),
    "java-oop-immutability": use(
        where=[
            "A cached config object shared by many request threads in a backend is safe without locks only if it is immutable.",
            "Returning an internal list from a getter lets callers change your object's state; returning `List.copyOf` prevents that.",
            "Builders keep objects with many optional fields, like an HTTP request or a loan application, readable and immutable.",
        ],
        try_it="Write an immutable `Itinerary` for a trip you are planning with a list of stops. Show that a mutable version can be changed through its getter, then fix it with defensive copies and `List.copyOf`, and add a `withStop` method that returns a new object.",
    ),
    "java-oop-casting": use(
        where=[
            "Handling different event objects from a message queue: Java 16 `instanceof` patterns replace unchecked casts that throw `ClassCastException` in production.",
            "Reading a field through a parent reference gives the parent's field even when the child hides it, a classic interview trap.",
            "Legacy code that stores everything as `Object` in maps needs careful downcasts, and pattern matching makes those safe and short.",
        ],
        try_it="In `jshell`, create `Object[]` holding a `String`, an `Integer` and a `LocalDate`. Loop and print a description of each with `instanceof` patterns, then try a wrong downcast to see the exception and its message.",
    ),
    "java-oop-enums": use(
        where=[
            "Saving an enum's ordinal in the database breaks every row when someone inserts a new constant in the middle; storing `name()` avoids it.",
            "An `OrderStatus` enum with a method per constant controls allowed transitions, such as Placed to Shipped but never Delivered to Placed.",
            "`EnumMap` counts orders per status faster and with less memory than a `HashMap` keyed by enum.",
        ],
        try_it="Write an enum of the meals you eat (breakfast, lunch, snack, dinner) with a typical cost field. Log a week of your real meals into an `EnumMap` totalling spend per meal, then print `values()` with `name()` and `ordinal()`.",
    ),
    "java-api-object": use(
        where=[
            "Logs showing `User@6d06d69c` instead of useful data mean `toString` was never overridden, slowing down every debugging session.",
            "`clone` on an object with a list field copies only the reference, so editing the copy changes the original, a real bug in cart code.",
            "Interviewers ask why `finalize` is deprecated and what to use instead: try-with-resources and `Cleaner`.",
        ],
        try_it="Create a `Cart` class with a list of items, clone it with `Cloneable`, add an item to the clone and print both carts. Then replace clone with a copy constructor and compare the results and default `toString` output.",
    ),
    "java-api-time": use(
        where=[
            "Storing booking times as `Instant` and showing them in IST or the user's zone avoids double-shifted times when servers run in UTC.",
            "Using `YYYY` instead of `yyyy` in a date pattern prints the wrong year in the last week of December, a real bug in invoices.",
            "Computing loan EMI dates or subscription renewals needs `Period` for calendar months, not a `Duration` of 30 days.",
        ],
        try_it="Write a script that reads your birth date and prints your exact age with `Period`, days until your next birthday with `ChronoUnit.DAYS.between`, and the current time in IST, London and New York with `ZonedDateTime`.",
    ),
    "java-api-math": use(
        where=[
            "GST and interest calculations in billing systems use `BigDecimal` with the String constructor and an explicit rounding mode to match the paise.",
            "OTP and token generation must use `SecureRandom`; plain `Random` is predictable and has caused real security issues.",
            "Competitive programming answers modulo 10^9+7 use `BigInteger.modPow` or careful `long` math with `Math.multiplyExact` to catch overflow.",
        ],
        try_it="Write a loan EMI calculator for a real loan amount you know (education, phone EMI or bike) with `double` and with `BigDecimal`, and compare the totals over all months. Then generate a six-digit OTP with `SecureRandom`.",
    ),
    "java-api-optional": use(
        where=[
            "Spring Data's `findById` returns `Optional`, so a missing user becomes `orElseThrow` with a 404 instead of a `NullPointerException`.",
            "Using `orElse(createDefault())` runs the expensive call every time; `orElseGet` runs it only when the value is missing.",
            "Interviewers ask where Optional should not be used: fields, parameters and collections.",
        ],
        try_it="Load a small map of your contacts' phone numbers, write `findPhone(name)` returning `Optional<String>`, and chain `map` and `orElse` to print a formatted number or 'not saved'. Compare `orElse` and `orElseGet` with a method that prints when it runs.",
    ),
    "java-api-regex": use(
        where=[
            "Validating PAN, IFSC or Indian mobile numbers in a KYC form with a precompiled `Pattern` instead of compiling the regex on every request.",
            "Pulling error codes and timestamps out of server logs with named groups turns a messy log file into a report.",
            "A badly nested regex in an input validator can freeze a service on one crafted input, a real denial-of-service risk.",
        ],
        try_it="Export one of your chat histories or copy a page of your bank SMS messages into a text file. Use `Pattern` and `Matcher` with named groups to extract every amount and date, and print the total spent.",
    ),
    "java-api-reflection": use(
        where=[
            "Spring scans for `@Component` and Jackson reads fields through reflection; knowing this explains why private fields still get injected or serialized.",
            "JUnit finds `@Test` methods at run time by reading RUNTIME-retention annotations, which is why the retention policy matters.",
            "Upgrading to Java 17 breaks old libraries with `InaccessibleObjectException` because modules now block deep reflection into JDK internals.",
        ],
        try_it="Write your own `@Check` annotation with RUNTIME retention, put it on three methods in a class, and write a tiny runner that finds and calls them with reflection, printing pass or fail. This is a mini JUnit in under 50 lines.",
    ),
    "java-exc-basics": use(
        where=[
            "A payment service throws a custom `InsufficientBalanceException` with the account and shortfall, so the API layer can return a clear error.",
            "File and network code must handle checked `IOException`, while `NullPointerException` signals a bug to fix rather than catch.",
            "Interviewers ask checked vs unchecked, when `finally` does not run, and why catching `Error` is a bad idea.",
        ],
        try_it="Write a script that reads numbers from a file you create, throws a custom checked exception for a negative value, and catches `NumberFormatException` for junk text with a friendly message. Delete the file and see the `IOException` path.",
    ),
    "java-exc-resources": use(
        where=[
            "JDBC code without try-with-resources leaks connections, and the pool runs out after a few hours of traffic.",
            "Reading a file and writing a report: try-with-resources closes both in reverse order even when parsing throws.",
            "A `return` inside `finally` hides the real exception, so a failed bank transfer appears to succeed in the logs.",
        ],
        try_it="Write a `Timer` class that implements `AutoCloseable` and prints how long its block took. Use it in try-with-resources around reading a large file of yours, then throw inside the block and from `close` to see suppressed exceptions printed.",
    ),
    "java-exc-practice": use(
        where=[
            "An empty `catch` in an order service hides a failed database write, and customers are charged without an order record.",
            "Logging the same exception at every layer floods logs with five copies of one stack trace, making real incidents harder to read.",
            "Interview output questions with `finally` changing a return value or `System.exit` inside `try` test whether you know the exact rules.",
        ],
        try_it="Find an old project of yours or an AI-generated snippet and search it for `catch` blocks. Rewrite each empty or `printStackTrace` catch to either rethrow with a cause or handle it properly, and note how many you found.",
    ),
    "java-gen-basics": use(
        where=[
            "A generic `ApiResponse<T>` wrapper in a Spring Boot service returns users, orders or payments with one class and no casts.",
            "A generic `Repository<T, ID>` interface, like Spring Data's, gives every entity the same find and save methods with type checks.",
            "Raw types in old code compile but put a `String` into a list of numbers, failing later with a `ClassCastException`.",
        ],
        try_it="Write a generic `Pair<A, B>` and a generic method `<T extends Comparable<T>> T maxOf(List<T> items)`. Use it on your real exam marks as integers and your friends' names as strings, then try a raw `List` to see the warning.",
    ),
    "java-gen-erasure": use(
        where=[
            "Jackson cannot know that a JSON array should become `List<Order>` from the class alone, because erasure removes the type at run time.",
            "Two overloads `process(List<String>)` and `process(List<Integer>)` do not compile together, a surprise when designing service methods.",
            "Interviewers ask why `new T()` and `new T[10]` are not allowed and what bridge methods are.",
        ],
        try_it="In `jshell`, create an `ArrayList<String>` and an `ArrayList<Integer>` and compare their `getClass()`. Then write a class with `<T>` and run `javap -c` on it to see where the compiler inserted casts.",
    ),
    "java-gen-wildcards": use(
        where=[
            "A utility that sums any list of numbers takes `List<? extends Number>` so it accepts both `List<Integer>` and `List<Double>`.",
            "A method that fills results into a caller's list takes `List<? super Order>`, so callers can pass a list of a parent type.",
            "Reading signatures like `Collections.max` and `Comparator` methods in documentation needs PECS, and interviewers test it with small examples.",
        ],
        try_it="Write `sumAll(List<? extends Number>)` and `addDefaults(List<? super Integer>)`. Call them with your monthly expenses as `Integer`, `Double` and `Number` lists, and note which calls the compiler rejects and why.",
    ),
    "java-gen-advanced": use(
        where=[
            "Calling a REST API that returns a list of objects with Jackson or Spring's client needs a `TypeReference<List<Order>>` to keep the full type.",
            "A self-typed builder lets a subclass builder chain parent methods without casts, used in many SDKs.",
            "A type-safe settings container keyed by `Class<T>` stores different config objects without unchecked casts.",
        ],
        try_it="Build a small `Settings` container with `<T> void put(Class<T> type, T value)` and `<T> T get(Class<T> type)`. Store your real preferences such as theme, language and a daily study goal, and read them back with no casts.",
    ),
    "java-col-overview": use(
        where=[
            "Declaring fields as `List` and `Map` instead of `ArrayList` and `HashMap` lets you swap the implementation without touching callers.",
            "`List.of` rejects nulls and changes, so a config list built with it fails fast if someone tries to modify it.",
            "Java 21 `getFirst` and `getLast` replace awkward `list.get(list.size() - 1)` code in order history screens.",
        ],
        try_it="Put your week's to-do items into `List.of`, try to add one, then copy into an `ArrayList`. Use `Collections.frequency` to count repeated items and `reversed()` to print them in reverse order.",
    ),
    "java-col-lists": use(
        where=[
            "Preallocating `new ArrayList<>(expectedSize)` when loading 100,000 records avoids repeated array copying during a batch job.",
            "Removing from the front of an `ArrayList` in a loop is O(n) each time; a queue or index pointer fixes slow processing.",
            "Interviewers ask why `LinkedList.get(i)` is slow and when, if ever, a linked list beats `ArrayList`.",
        ],
        try_it="Time inserting 100,000 numbers at the front and at the end of an `ArrayList` and a `LinkedList` with `System.nanoTime()`, then time `get` at the middle index. Write down the four numbers and explain them.",
    ),
    "java-col-hashmap": use(
        where=[
            "Counting orders per city or errors per code in one pass with `merge(key, 1, Integer::sum)` instead of check-then-put.",
            "A mutable key changed after insertion makes `get` return `null`, a confusing bug in caching code.",
            "The most common Java interview question: how `put` and `get` work, collisions, treeification and resizing.",
        ],
        try_it="Export your phone's call log or a chat history as text, count messages or calls per contact with `HashMap.merge`, and print the top five. Then use `computeIfAbsent` to group messages by date.",
    ),
    "java-col-ordered": use(
        where=[
            "A small in-memory LRU cache for recently viewed products uses `LinkedHashMap` with access order and `removeEldestEntry`.",
            "Finding the tax slab or delivery fee band for an amount with `TreeMap.floorKey` replaces a long chain of if-else.",
            "LRU cache design is a favourite interview problem, asked both with `LinkedHashMap` and from scratch.",
        ],
        try_it="Write an LRU cache of size 3 with `LinkedHashMap` and use it to remember the last three files you opened. Then put the income tax slabs into a `TreeMap` and look up your expected salary with `floorEntry`.",
    ),
    "java-col-sets": use(
        where=[
            "Removing duplicate email addresses from a signup export with a `HashSet`, using `add` returning `false` to report duplicates.",
            "Finding customers who bought in both months with `retainAll`, a typical analytics query in backend code.",
            "`EnumSet` stores weekly working days or user permissions as a compact bit vector.",
        ],
        try_it="Write down the apps on your phone and a friend's phone in two lists. Use `HashSet` with `retainAll`, `addAll` and `removeAll` on copies to find apps you share, all apps, and apps only you have. Print them sorted with a `TreeSet`.",
    ),
    "java-col-queues": use(
        where=[
            "A task scheduler picks the earliest-due job with a `PriorityQueue` ordered by deadline.",
            "Top-k trending products from a large click log uses a size-k min-heap instead of sorting everything.",
            "BFS on a grid in coding rounds uses `ArrayDeque`; interviewers notice if you reach for `Stack` or `LinkedList`.",
        ],
        try_it="List your pending assignments or work tasks with real deadlines, put them in a `PriorityQueue` ordered by date, and `poll` them in order. Then print the queue with `toString` to see it is not sorted.",
    ),
    "java-col-iteration": use(
        where=[
            "Removing expired sessions while looping over a list throws `ConcurrentModificationException`; `removeIf` fixes it in one line.",
            "Sorting search results by rating, then price, then name with `Comparator` chains, and placing `reversed()` correctly.",
            "Interviewers ask why removing the second-to-last element in a for-each loop does not throw.",
        ],
        try_it="Make a list of your subscriptions with price and renewal date, remove the ones you would cancel inside a for-each loop to see the exception, then fix it with `removeIf`. Sort the rest by price descending, then name.",
    ),
    "java-col-choosing": use(
        where=[
            "A service storing millions of `Integer` values in a `HashMap` uses far more memory than an `int[]`, which matters on small containers.",
            "Choosing `TreeMap` only when you need sorted keys or range queries, and `HashMap` otherwise, keeps code fast and simple.",
            "Interviewers ask you to justify your collection choice and its complexity for each operation in a coding problem.",
        ],
        try_it="Store one million numbers in an `ArrayList<Integer>` and in an `int[]`, then compare memory with `Runtime.getRuntime().totalMemory() - freeMemory()` before and after. Write a one-line rule for when you would pick each.",
    ),
    "java-col-special": use(
        where=[
            "Returning `Collections.unmodifiableList` gives a view that still changes when the original does; `List.copyOf` gives a true snapshot.",
            "`IdentityHashMap` tracks visited objects in a graph copier or serializer, where two equal objects must stay separate.",
            "Wrapping a map with `Collections.synchronizedMap` still needs a lock around iteration, a common review comment.",
        ],
        try_it="Make a list of your favourite songs, create an `unmodifiableList` view and a `List.copyOf` copy, then add a song to the original and print all three. Then try `EnumMap` for counting songs per mood.",
    ),
    "java-fn-lambdas": use(
        where=[
            "Passing a `Predicate<Order>` to a filter method lets one function handle high-value, pending or late orders without new code each time.",
            "Spring, Kafka and Android listener APIs take functional interfaces, so callbacks become short lambdas.",
            "Interviewers ask why a lambda cannot change a local variable and what `this` means inside it.",
        ],
        try_it="Load your monthly expenses as a list of records and write reusable `Predicate` filters such as food, over 500 rupees and weekends. Combine them with `and`, `or` and `negate`, and print the matching totals.",
    ),
    "java-fn-streams": use(
        where=[
            "Turning a list of orders into the total revenue of delivered orders is one `filter`, `mapToLong` and `sum` chain, easy to read in review.",
            "Reading a large log with `Files.lines` and stopping at the first error with `findFirst` avoids loading the whole file.",
            "Interviewers ask why nothing prints from a stream with only `peek` and `map`, and why a stream cannot be reused.",
        ],
        try_it="Export your bank statement or a spending sheet as CSV, read it with `Files.lines`, skip the header, parse the amount column, and use streams to print total spend, the largest transaction and the number of transactions above 1000 rupees.",
    ),
    "java-fn-collectors": use(
        where=[
            "Building a sales-by-city report with `groupingBy` and `summingLong` replaces a dozen lines of manual map code.",
            "`Collectors.toMap` throws on duplicate keys, a real crash when two users share an email in imported data; a merge function fixes it.",
            "Splitting students into pass and fail with `partitioningBy` always gives both keys, even when one group is empty.",
        ],
        try_it="Using the same CSV of your expenses or a marks sheet, group rows by category or subject with `groupingBy`, count with `counting`, sum with `summingDouble`, and print the result sorted with a `TreeMap` supplier.",
    ),
    "java-fn-parallel": use(
        where=[
            "Adding `.parallel()` to a stream that calls a REST API or database slows everything, because it blocks the shared common pool.",
            "A CPU-heavy job like hashing millions of records can speed up with parallel streams on a multi-core server.",
            "Adding to an `ArrayList` from a parallel `forEach` loses items, a race that appears only under load.",
        ],
        try_it="Count primes below five million with a sequential `IntStream` and a parallel one, timing both. Then sum a 1,000-element list both ways and note when parallel loses, and add items to an `ArrayList` from parallel `forEach` to see missing elements.",
    ),
    "java-fn-advanced": use(
        where=[
            "A custom `Collector` that computes min, max and average of response times in one pass for a monitoring dashboard.",
            "`takeWhile` on sorted log timestamps stops reading once past the time window, unlike `filter`, which scans everything.",
            "`Stream.iterate` without a limit hangs a test forever, a bug that is easy to spot once you know how infinite streams work.",
        ],
        try_it="Write a `Collector.of` that collects your daily step counts or study minutes for a month into a summary with total, best day and average. Then use `takeWhile` to read only the days before your first zero day.",
    ),
    "java-jvm-memory": use(
        where=[
            "A Spring Boot pod killed with `OutOfMemoryError: Java heap space` needs a bigger `-Xmx` or a fix; `Metaspace` errors point to a class leak instead.",
            "Deep recursion on a large tree in a coding round throws `StackOverflowError`; knowing it is the thread stack suggests an iterative version.",
            "Interviewers ask what lives on the heap versus the stack and where class metadata goes since Java 8.",
        ],
        try_it="Write a recursive method that counts its depth and catch `StackOverflowError` to print it. Run it with `java -Xss256k Main.java` and `-Xss4m` and compare. Then fill a list until `OutOfMemoryError` with `-Xmx64m`.",
    ),
    "java-jvm-classloading": use(
        where=[
            "`NoClassDefFoundError` in production usually means a jar was present at compile time but missing at run time, or a static block failed earlier.",
            "The lazy holder idiom gives a thread-safe singleton for an expensive client without locks, relying on class initialization rules.",
            "Interviewers ask the difference between `ClassNotFoundException` and `NoClassDefFoundError` and the order of static initialisers.",
        ],
        try_it="Write a class whose static block prints a message, then trigger it with `Class.forName`, with a static method call, and with only `Main.class` reference, to see which ones initialise it. Run with `java -verbose:class` and find your class in the output.",
    ),
    "java-jvm-gc": use(
        where=[
            "A payments API with spiky latency may be suffering long GC pauses; reading GC logs shows whether G1 or ZGC is the better choice.",
            "Objects that die young, like request DTOs, are cheap to collect, which is why allocating short-lived objects is usually fine.",
            "Interviewers ask how GC handles cycles, what GC roots are, and the difference between minor and full collections.",
        ],
        try_it="Write a program that allocates many short-lived strings in a loop for 20 seconds and run it with `java -Xlog:gc -Xmx128m Main.java`. Run again with `-XX:+UseZGC` and compare pause times in the logs.",
    ),
    "java-jvm-jit": use(
        where=[
            "A freshly deployed service is slow for its first few minutes because the JIT has not compiled hot paths yet; warm-up requests fix it.",
            "Comparing two implementations with a plain `nanoTime` loop gives misleading numbers; JMH handles warm-up and dead code properly.",
            "Low-latency trading teams ask about inlining, deoptimisation and why the first million calls are slower.",
        ],
        try_it="Time the same method 20 times in a row, each call summing ten million numbers, and print each run's time to watch it drop as the JIT kicks in. Run again with `-Xint` to see interpreter-only speed.",
    ),
    "java-jvm-leaks": use(
        where=[
            "A static `HashMap` used as a cache with no eviction grows until the service crashes after days, a classic production leak.",
            "`ThreadLocal` values in Tomcat thread pools leak between requests and memory when not removed, including user data.",
            "On-call engineers take a heap dump with `jcmd` and open it in Eclipse MAT or VisualVM to find which object holds the memory.",
        ],
        try_it="Write a program that adds objects to a static list on every loop iteration with a short sleep. Run it, find its process id with `jps`, then run `jcmd <pid> GC.class_histogram` twice and see which class keeps growing.",
    ),
    "java-jvm-bytecode": use(
        where=[
            "Settling a code review argument about whether string concatenation in a loop is slow by reading the `javap -c` output.",
            "Seeing `Integer.valueOf` calls in bytecode explains hidden boxing costs in a hot loop.",
            "Interviewers at product companies ask how lambdas compile and what `invokedynamic` does.",
        ],
        try_it="Write a class with a string concatenation, a lambda and an `Integer` addition. Compile it with `javac`, run `javap -c -p` on the class file, and find the `invokedynamic`, synthetic lambda method and `Integer.valueOf` lines.",
    ),
    "java-jvm-tuning": use(
        where=[
            "A Spring Boot app in a 1 GB Kubernetes container gets only about 256 MB of heap by default; `MaxRAMPercentage` fixes that.",
            "Slow start-up for serverless or autoscaling services improves with class data sharing or a native image.",
            "Java Flight Recorder in production finds the slow method or allocation hotspot without restarting the service.",
        ],
        try_it="Run `java -XX:+PrintFlagsFinal -version` and find `MaxHeapSize` for your laptop. Then run a small program with `-XX:StartFlightRecording=duration=30s,filename=rec.jfr` and open the file with `jfr print --events jdk.GCPhasePause rec.jfr`.",
    ),
    "java-conc-threads": use(
        where=[
            "Calling `run()` instead of `start()` on a thread runs work on the same thread, so a background upload freezes an Android screen.",
            "Swallowing `InterruptedException` stops a worker from shutting down cleanly during a deployment.",
            "Interviewers ask about thread states and the difference between `Runnable` and `Callable`.",
        ],
        try_it="Write a program that downloads or reads three of your own files in three threads, printing thread names and states. Call `run` instead of `start` once to see the difference, then interrupt a sleeping thread and handle it properly.",
    ),
    "java-conc-sync": use(
        where=[
            "Two threads updating a wallet balance with `balance += amount` lose updates; `synchronized` makes the read-modify-write atomic.",
            "A `volatile boolean running` flag lets a background consumer stop when asked; without it the loop may never see the change.",
            "Interviewers ask why `volatile` does not make `count++` safe and why double-checked locking needs it.",
        ],
        try_it="Start four threads that each add 100,000 to a shared counter and print the final value, which will be wrong. Fix it with `synchronized`, then try `volatile` alone to see that it does not help.",
    ),
    "java-conc-locks": use(
        where=[
            "A hot request counter in a high-traffic API uses `LongAdder` to avoid contention that slows `AtomicLong`.",
            "`ConcurrentHashMap.merge` updates per-merchant totals from many threads without a global lock or lost updates.",
            "`tryLock` with a timeout stops a seat booking service from hanging forever when another request holds the lock.",
        ],
        try_it="Have eight threads increment a counter ten million times in total using `synchronized`, `AtomicLong` and `LongAdder`, and time each. Then count words from a file of yours in parallel with `ConcurrentHashMap.merge`.",
    ),
    "java-conc-executors": use(
        where=[
            "A backend calling three microservices for one page fetches them in parallel with `CompletableFuture` and combines the results.",
            "An unbounded cached thread pool under a traffic spike creates thousands of threads and crashes; a bounded pool with a rejection policy stays up.",
            "Forgetting to shut down an executor keeps a batch job's JVM running after the work is done.",
        ],
        try_it="Use a fixed thread pool to fetch the size of every file in a folder of yours in parallel with `submit`. Then rewrite it with `CompletableFuture.supplyAsync` and `allOf`, and compare the run time to a plain loop.",
    ),
    "java-conc-virtual": use(
        where=[
            "A Spring Boot 3.2 service with virtual threads enabled handles thousands of slow database or HTTP calls with simple blocking code.",
            "Pooling virtual threads or wrapping heavy work in `synchronized` blocks can pin carriers in Java 21 and hurt throughput.",
            "Interviewers at product companies now ask when virtual threads replace reactive code and when they do not.",
        ],
        try_it="Start 10,000 tasks that each sleep one second, first with a fixed pool of 100 platform threads, then with `Executors.newVirtualThreadPerTaskExecutor()`. Time both and compare.",
    ),
    "java-conc-problems": use(
        where=[
            "Two transfers locking accounts in opposite order deadlock a banking service; always locking the lower account ID first prevents it.",
            "Odd-even printing with two threads is a common screening question at service companies.",
            "Taking a thread dump with `jstack` during an incident shows a deadlock clearly at the bottom of the output.",
        ],
        try_it="Write two threads that lock two objects in opposite order with a short sleep in between, run it until it hangs, and take a thread dump with `jstack <pid>`. Then fix it with a consistent lock order.",
    ),
    "java-conc-jmm": use(
        where=[
            "A config object swapped at run time must be published through a `volatile` or atomic reference, or some threads keep reading half-built data.",
            "False sharing between two hot counters on one cache line slows a market data handler; padding or `@Contended` fixes it.",
            "Letting `this` escape a constructor by registering a listener exposes an object before its fields are set.",
        ],
        try_it="Write a reader thread that loops while a plain `boolean` flag is false and a writer that sets it after one second; run a few times and see if the reader ever stops. Make the flag `volatile` and compare.",
    ),
    "java-conc-patterns": use(
        where=[
            "A login API limits each user to five attempts a minute with a token bucket that refills lazily and uses an injectable clock for tests.",
            "A scheduled job that syncs data every minute stops forever after one uncaught exception unless the task catches it.",
            "Bounded buffer with `ReentrantLock` and two `Condition`s is asked in Java machine coding rounds.",
        ],
        try_it="Write a token bucket rate limiter allowing three calls per ten seconds, test it with a fake clock you control, then use a `ScheduledExecutorService` to call it every two seconds and print allowed or blocked.",
    ),
    "java-conc-reactive": use(
        where=[
            "Spring WebFlux gateways handle many slow streaming connections on a few event-loop threads, but one blocking call stalls everyone.",
            "Back-pressure with `request(n)` stops a fast Kafka or database producer from flooding a slow consumer.",
            "Interviewers ask `map` vs `flatMap` in Reactor, why nothing runs until `subscribe`, and when virtual threads are simpler.",
        ],
        try_it="Using only `java.util.concurrent.Flow` and `SubmissionPublisher`, publish the lines of a text file of yours to a subscriber that requests two at a time and sleeps briefly. Print when each item arrives to see back-pressure work.",
    ),
    "java-io-files": use(
        where=[
            "A nightly job reads bank settlement files from a folder with `Files.list` and must close the stream, or file handles leak.",
            "Reading a vendor's CSV in the wrong encoding turns rupee symbols and names into garbage; specifying UTF-8 explicitly fixes it.",
            "Reading a 5 GB log with `readAllLines` crashes the process; `Files.lines` or a buffered reader streams it.",
        ],
        try_it="Write a tool that walks your Downloads folder with `Files.walk`, groups files by extension, and prints the count and total size of each type, largest first. Close the stream with try-with-resources.",
    ),
    "java-io-serialization": use(
        where=[
            "Spring Boot uses Jackson to turn request JSON into records; unknown fields or date formats break it unless configured.",
            "Deserializing untrusted Java serialized data has led to remote code execution in real systems, which is why teams use JSON and filters.",
            "Marking a password field `transient` keeps it out of serialized output.",
        ],
        try_it="Serialize an object with a `transient` field using `ObjectOutputStream`, read it back and print the field. Then write a small JSON file of your own data by hand and parse it into a record using a few lines of string handling or a JSON library you already have.",
    ),
    "java-io-http": use(
        where=[
            "A backend calling a payment or SMS provider with `HttpClient` must check status codes itself, because a 500 response does not throw.",
            "Setting connect and request timeouts stops one slow third-party API from tying up every thread in a service.",
            "Retrying only idempotent requests avoids charging a customer twice when a timeout hides a successful payment.",
        ],
        try_it="Write a `java Main.java` tool that uses `HttpClient` to fetch a free public JSON API you like (weather, currency or a public dataset), sets a five-second timeout, prints the status code and response time, and handles a non-200 status.",
    ),
    "java-io-nio": use(
        where=[
            "Netty, which powers many Java servers and Kafka clients, is built on selectors and `ByteBuffer`, so its errors make sense once you know NIO.",
            "Copying large files with `FileChannel.transferTo` avoids pulling bytes through Java memory.",
            "Forgetting `flip()` before reading a `ByteBuffer` gives empty or wrong data, a classic bug in socket code.",
        ],
        try_it="Copy a large video or zip file of yours three ways: `Files.copy`, a manual `FileInputStream` loop with an 8 KB buffer, and `FileChannel.transferTo`. Time each and print the results.",
    ),
    "java-mod-8-11": use(
        where=[
            "Moving a bank's Java 8 service to 11 or 17 breaks code that used removed Java EE modules like JAXB, which must be added as dependencies.",
            "Many service company codebases are still on Java 8, so knowing what arrived later stops you writing code that will not compile there.",
            "Interviewers still ask what changed in Java 8 and expect lambdas, streams, Optional, default methods and java.time.",
        ],
        try_it="Take an old Java program of yours or a lab assignment and rewrite three parts using Java 8 to 11 features: a loop as a stream, a date as `LocalDate`, and file reading with `Files.readString`. Note the line count before and after.",
    ),
    "java-mod-17-21": use(
        where=[
            "Spring Boot 3 requires Java 17, so new projects use records for DTOs and text blocks for SQL and JSON tests.",
            "Sealed interfaces with record patterns in `switch` model payment or order states so the compiler finds unhandled cases.",
            "Interviewers at product companies ask what is new since Java 11 and want records, sealed classes and pattern matching.",
        ],
        try_it="Model a few expressions such as add, multiply and number as a sealed interface of records, then write an evaluator with a Java 21 `switch` using record patterns. Test it on a calculation from your own budget.",
    ),
    "java-mod-next": use(
        where=[
            "Compact source files and instance `main` in Java 25 make quick scripts and first programs much shorter.",
            "The Foreign Function and Memory API lets Java call native C libraries without JNI, useful in trading and ML inference code.",
            "Stream gatherers like `windowSliding` compute moving averages of prices or metrics in one stream pipeline.",
        ],
        try_it="Use `_` for an unused catch parameter and a lambda parameter in a small program on JDK 21 or newer. If you have JDK 24 or later, compute a three-day moving average of your weekly expenses with `Gatherers.windowSliding(3)`.",
    ),
    "java-des-solid": use(
        where=[
            "Adding a new payment method by writing a new class instead of editing a growing `switch` keeps tested code untouched.",
            "An `OrderService` that also sends emails and writes PDFs changes for three teams; splitting it stops merge conflicts.",
            "Design rounds probe SOLID with examples like Square extends Rectangle and ask how you would fix the violation.",
        ],
        try_it="Take an old project of yours and find one class doing several jobs, such as reading input, calculating and printing. Split it into classes with one responsibility each behind small interfaces, and write down what changed.",
    ),
    "java-des-creational": use(
        where=[
            "A shared HTTP or database client should be created once; an enum or lazy holder singleton does that safely across threads.",
            "A loan application with ten optional fields is far clearer with a builder than with telescoping constructors.",
            "A factory picks the right notification sender, SMS, email or push, from user preferences without callers knowing the classes.",
        ],
        try_it="Write a `Resume` class for yourself with a builder for name, skills, projects and optional fields. Then add a `ExporterFactory` that returns a plain-text or Markdown exporter and print your resume both ways.",
    ),
    "java-des-behavioural": use(
        where=[
            "Different discount rules for festival sales are swapped as strategy lambdas without changing checkout code.",
            "Java's `BufferedReader` wrapping `InputStreamReader` is the decorator and adapter patterns at work.",
            "Listeners that are never removed leak memory in Android and desktop apps, which interviewers ask about with the observer pattern.",
        ],
        try_it="Write a price calculator for your last online order that takes a `UnaryOperator<BigDecimal>` strategy, and try three discount rules as lambdas. Add a decorator that logs each calculation without changing the calculator.",
    ),
    "java-des-lld": use(
        where=[
            "Machine coding rounds at Indian product companies ask for a parking lot, Splitwise or seat booking design in about 90 minutes.",
            "Booking the same seat from two requests needs a lock or a database constraint, and interviewers ask for both.",
            "Clarifying scope first, then listing classes and methods, is what interviewers score before any code.",
        ],
        try_it="Design a Splitwise for your last trip or group outing: classes for User, Expense and Balance, then code the split and settle-up logic in `Main.java` using the real amounts you spent.",
    ),
    "java-des-architecture": use(
        where=[
            "Returning JPA entities from controllers leaks internal fields and causes lazy loading errors; mapping to DTOs fixes both.",
            "Ports and adapters let a team replace a payment provider or database without touching business rules.",
            "Package by feature keeps all order code together, so new joiners in a large Spring codebase find things faster.",
        ],
        try_it="Take a small project of yours and sketch its layers on paper: controller, service, repository. Then move one business rule out of the controller into a service with an interface for its storage, and write a fake in-memory version.",
    ),
    "java-eco-build": use(
        where=[
            "Two libraries pulling different Jackson versions cause `NoSuchMethodError` at run time; `mvn dependency:tree` finds the conflict.",
            "A Spring Boot BOM keeps dozens of library versions in step so the team does not manage each one.",
            "CI pipelines run `mvn verify` or `gradle build` on every pull request, so knowing the lifecycle helps fix failing builds.",
        ],
        try_it="If you have Maven installed, create a project with `mvn archetype:generate`, add one dependency, and run `mvn dependency:tree` and `mvn package`. Otherwise, read the `pom.xml` of an open-source project on your laptop and list its dependencies and scopes.",
    ),
    "java-eco-testing": use(
        where=[
            "Mocking a payment gateway with Mockito lets you test refund logic without calling the real provider.",
            "Parameterised tests with `@CsvSource` check tax or fee rules against many inputs in one test.",
            "Companies expect tests in machine coding submissions, and reviewers notice tests that check behaviour rather than implementation.",
        ],
        try_it="Download the JUnit console standalone jar once, write tests for a small function of yours such as a GST or EMI calculator, and run them from the terminal. Add a parameterised test with five real cases.",
    ),
    "java-eco-spring": use(
        where=[
            "Most Java backend jobs at Indian companies use Spring Boot REST controllers, services and repositories wired by constructor injection.",
            "Two beans of the same type fail start-up until you mark one with `@Primary` or use `@Qualifier`.",
            "Interviewers ask why constructor injection is preferred and what bean scopes mean.",
        ],
        try_it="Without Spring, write a tiny dependency container in `Main.java`: register an interface and implementation in a map and build a service through its constructor. This shows what Spring's context does for you.",
    ),
    "java-eco-data": use(
        where=[
            "Building SQL with string concatenation from a login form allows SQL injection; a `PreparedStatement` with parameters prevents it.",
            "The N+1 query problem makes an orders page fire hundreds of queries; a fetch join or entity graph fixes it.",
            "Connection pool exhaustion from unclosed connections takes a service down, and HikariCP's settings and leak detection help find it.",
        ],
        try_it="If you have any SQL database locally, or the free H2 jar, write a JDBC program that stores your monthly expenses with a `PreparedStatement` in try-with-resources and queries totals by category.",
    ),
    "java-eco-logging": use(
        where=[
            "A request id in MDC lets you trace one customer's failed payment across all log lines of a busy service.",
            "Log4Shell showed that logging libraries can be an attack path, so teams patch and avoid logging untrusted input carelessly.",
            "Micrometer counters and timers feed dashboards and alerts, such as rising failed UPI calls.",
        ],
        try_it="Use `java.util.logging` or SLF4J with a simple logger in a small program of yours, log at INFO and DEBUG with a request id prefix, and log one exception with its stack trace. Compare string concatenation with placeholders.",
    ),
    "java-eco-spring-depth": use(
        where=[
            "Calling a `@Transactional` method from another method in the same class skips the proxy, so no transaction starts.",
            "`REQUIRES_NEW` writes an audit record even when the main payment transaction rolls back.",
            "A Spring Security filter chain decides which endpoints need login and which roles can access admin pages.",
        ],
        try_it="Build your own proxy with `java.lang.reflect.Proxy` around an interface that logs method timing, then call one method from inside another to see the self-invocation trap that also affects `@Transactional`.",
    ),
    "java-eco-microservices": use(
        where=[
            "A Kafka consumer processing payment events must be idempotent, because at-least-once delivery can deliver the same event twice.",
            "Using an `Idempotency-Key` header stops a retried order request from creating two orders.",
            "Choosing a Kafka key such as order id keeps all events of one order in sequence on one partition.",
        ],
        try_it="Simulate a message consumer in `Main.java`: read a list of order events that includes duplicates and handle each once using a processed-id set. Add retries with back-off for a fake failing call.",
    ),
    "java-iv-rapid-fire": use(
        where=[
            "Service company screening rounds ask a dozen theory questions in ten minutes, such as `final` vs `finally` vs `finalize`.",
            "Campus placement interviews start with JDK vs JRE vs JVM and `String` vs `StringBuilder`.",
            "A one-line answer followed by one detail sounds confident and leaves time for harder questions.",
        ],
        try_it="Record yourself answering ten rapid-fire Java questions from this topic in under 30 seconds each on your phone. Listen back, mark any answer longer than two sentences, and rewrite those as one line plus one detail.",
    ),
    "java-iv-output": use(
        where=[
            "Written tests at campus drives include many 'what does this print' questions on static initialisation, string pool and `finally`.",
            "Integer caching and overloading with `null` appear often in online assessments for service companies.",
            "The same traps cause real bugs, so spotting them helps in code review too.",
        ],
        try_it="Write five tiny programs on traps from this topic, predict each output on paper, then run them with `java Main.java`. Keep a list of the ones you got wrong and why.",
    ),
    "java-iv-coding": use(
        where=[
            "Online assessments with large input time out with `Scanner`; `BufferedReader` with `StringTokenizer` reads fast enough.",
            "Sorting intervals with `(a, b) -> a[0] - b[0]` can overflow; `Integer.compare` is safe.",
            "Using `long` for sums and avoiding boxed collections in hot loops keeps solutions within time limits.",
        ],
        try_it="Generate a file with one million random numbers, then read and sum them with `Scanner` and with `BufferedReader` plus `StringTokenizer`, timing both. Keep the faster version as your coding round template.",
    ),
    "java-iv-fintech": use(
        where=[
            "Bank interviews ask how to store money: `BigDecimal` with `HALF_EVEN` rounding or `long` paise, never `double`.",
            "Trading firms ask how to avoid allocation and GC pauses on the hot path of an order handler.",
            "Payment companies ask about idempotency, exactly-once processing and reconciliation of ledgers.",
        ],
        try_it="Write a mini ledger in `Main.java` that records your last ten real transactions as `long` paise, prints balances, and compares the total to a `double` version. Add a check that rejects a duplicate transaction id.",
    ),
    "java-iv-review": use(
        where=[
            "Review rounds hand you 50 lines of code and ask for every bug, such as `equals` without `hashCode` or a resource leak.",
            "Reviewing AI-generated Java before merging catches race conditions and money stored as `double` that look correct at first.",
            "Senior interviews ask you to explain why a non-volatile stop flag can make a loop run forever.",
        ],
        try_it="Ask an AI assistant to write a small Java bank account class with threads and a cache, then review it yourself against the checklist in this topic. List every bug you find and fix two of them.",
    ),
    "java-iv-design-round": use(
        where=[
            "Product company rounds ask you to implement a thread pool, LRU cache or rate limiter in about an hour.",
            "Interviewers judge whether you clarify requirements and write a simple working version before adding concurrency.",
            "Poison pill shutdown and rejection policies come up when asked how a thread pool stops cleanly.",
        ],
        try_it="Set a 45-minute timer and implement a simple thread pool with a `BlockingQueue` and worker threads, plus a poison pill shutdown. Test it by processing the files in one of your folders.",
    ),
    "java-iv-dsa": use(
        where=[
            "Dijkstra in coding rounds uses a `PriorityQueue<int[]>` with lazy deletion, which is shorter than a decrease-key heap.",
            "Counting frequencies with `Map.merge` and grouping with `computeIfAbsent` saves time in many hashing problems.",
            "Binary search with `mid = lo + (hi - lo) / 2` avoids int overflow, a detail interviewers check.",
        ],
        try_it="Model the routes between places you visit often as a weighted graph with real travel minutes, build it with `List<List<int[]>>`, and run Dijkstra with a `PriorityQueue` to find the quickest route from home.",
    ),
}
