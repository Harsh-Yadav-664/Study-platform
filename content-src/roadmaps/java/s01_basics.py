from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 1,
    "id": "java-basics",
    "title": "Language basics",
    "goal": "Use operators, control flow, methods, strings and arrays without surprises.",
}

TOPICS = [
    # ------------------------------------------------------------------ operators
    topic(
        "java-basics-operators", "Operators and evaluation", "core", 3, 4, 18,
        covers=[
            "Arithmetic, integer division and modulo with negatives (Math.floorMod)",
            "Compound assignment hides a cast (`b += 1` on a byte, `int += double`)",
            "++i vs i++, and why `x = x++` changes nothing",
            "== vs equals",
            "Bitwise and shift operators, >>> vs >>, shift distance masking",
            "Short-circuit && and || vs & and |",
            "Precedence traps and left-to-right evaluation of operands",
        ],
        brief=md("""
            - `/` on two ints truncates toward zero: `-7 / 2` is `-3`. `%` takes the sign of the left side: `-7 % 3` is `-1`. `Math.floorMod(-7, 3)` gives `2`.
            - `byte`, `short` and `char` become `int` in arithmetic, so `b = b + 1` on a byte doesn't compile; `b += 1` does, with a silent cast.
            - `i++` yields the old value, `++i` the new one. `x = x++;` leaves `x` unchanged.
            - `==` compares primitive values but object **references**. Use `equals` for contents.
            - `>>` keeps the sign, `>>>` fills with zeros: `-16 >> 2` is `-4`, `-16 >>> 28` is `15`. Int shift distances wrap mod 32: `1 << 33` is `2`.
            - `&&` and `||` skip the right side when the answer is known; `&` and `|` on booleans always evaluate both.
            - **Trap:** `n % 2 == 1` is false for negative odd numbers. Test `n % 2 != 0`.
        """),
        deep=md(r"""
            ### Integer division and remainder
            Dividing two integers gives an integer, truncated **toward zero**. The remainder obeys `(a / b) * b + a % b == a`, so it takes the sign of `a`:

            ```java
            System.out.println(17 / 5 + " " + 17 % 5);     // 3 2
            System.out.println(-17 / 5 + " " + -17 % 5);   // -3 -2
            System.out.println(Math.floorMod(-17, 5));     // 3
            ```

            Use `Math.floorMod` for anything circular: a clock, a ring buffer index, the day of the week after going back 10 days. Integer `/ 0` and `% 0` throw `ArithmeticException`; with a `double` you get `Infinity` or `NaN` instead.

            ### Promotion and the hidden cast
            Before arithmetic, `byte`, `short` and `char` become `int`; if either side is `long`, `float` or `double`, both become the wider type. So `byte + byte` is an `int`. A compound assignment `x op= y` means `x = (T) (x op y)` where `T` is x's type. That cast is silent:

            ```java
            int total = 10;
            total += 2.7;        // compiles: total = (int) (10 + 2.7) = 12
            byte b = 120;
            b += 10;             // -126, wrapped without a word
            ```

            ### Increment
            `i++` evaluates to the old value and then bumps `i`; `++i` bumps first. In `x = x++` the old value is saved, `x` is incremented, then the saved value is assigned back, so nothing changes. Never use `++` twice on one variable in one expression; it's legal Java (left to right, well defined) but nobody reads it correctly.

            ### == vs equals
            On primitives `==` compares values. On objects it asks "same object?". `equals` asks "same contents?", but only if the class overrides it. `StringBuilder` doesn't, so two builders with the same text are never `equals`.

            ### Bits and shifts
            `&`, `|`, `^`, `~` work bit by bit. `<<` shifts left, `>>` shifts right copying the sign bit (arithmetic), `>>>` shifts right filling with zeros (logical). For an `int` the shift distance is taken mod 32 (`& 31`), for a `long` mod 64.

            ```java
            int flags = 0b101;                 // READ=1, WRITE=2, PAY=4
            boolean canPay = (flags & 4) != 0; // true
            flags |= 2;                        // grant WRITE
            flags &= ~1;                       // revoke READ -> 0b110
            int mid = (lo + hi) >>> 1;         // safe midpoint when lo, hi >= 0
            ```

            `(lo + hi) / 2` overflows when both are near `Integer.MAX_VALUE`; `>>> 1` reads the overflowed sum as unsigned and still halves it correctly. `lo + (hi - lo) / 2` is the other standard fix. Other bit tricks interviewers like: `x & (x - 1)` clears the lowest set bit, `x & -x` isolates it, and `x > 0 && (x & (x - 1)) == 0` tests for a power of two.

            ### Short-circuit
            `a && b` evaluates `b` only if `a` is true; `a || b` only if `a` is false. That makes guards like `s != null && s.isEmpty()` safe. `&` and `|` on booleans evaluate both sides, which is rarely what you want and can throw.

            ### Precedence and evaluation order
            Two precedence rules bite: shifts bind looser than `+`, so `1 << 2 + 1` is `8`; and `==` binds tighter than `&`, so `x & 1 == 0` doesn't compile for an int `x`. Write `(x & 1) == 0`. Separately, Java always evaluates operands **left to right**: in `f() + g()`, `f` runs first, unlike C++ where the order is unspecified.

            Use it when: every expression you write. Reach for `floorMod`, `Math.addExact` and parentheses whenever a sign, an overflow or a bit is involved.
        """),
        interview=[
            card("What's the difference between `i++` and `++i`?",
                 "Both add one to i. As an expression, i++ evaluates to the old value and ++i to the new one. As a statement on its own, they do the same thing.",
                 twists=["What does `int x = 3; x = x++;` leave in x, and why?",
                         "`int i = 5; int j = i++ + ++i;` What are i and j?"], trap=True),
            card("What's the difference between `>>` and `>>>`?",
                 ">> is an arithmetic shift that copies the sign bit, so negative numbers stay negative. >>> is a logical shift that fills with zeros, so the result is non-negative for any non-zero shift.",
                 twists=["Why does `(lo + hi) >>> 1` give the right midpoint even when lo + hi overflows?",
                         "What is `1 << 32` for an int?"]),
            card("Why does `byte b = 10; b = b + 1;` fail to compile but `b += 1;` work?",
                 "b + 1 is promoted to int, and assigning an int to a byte needs an explicit cast. A compound assignment includes an implicit narrowing cast to the variable's type.",
                 twists=["What does `int total = 10; total += 2.7;` leave in total?"], trap=True),
            card("What's the difference between `&&` and `&` on booleans?",
                 "&& short-circuits: if the left side is false the right side is never evaluated. & always evaluates both sides. Use && for guards like `n != 0 && sum / n > 5`.",
                 twists=["Rewrite `if (user != null & user.isActive())` and say what can go wrong as written."]),
            card("How do you check if a number is odd, including negatives?",
                 "`n % 2 != 0`, or `(n & 1) == 1`. `n % 2 == 1` fails for negative odd numbers because the remainder is -1 in Java.",
                 twists=["Which is NOT a correct odd test for all ints: `n % 2 != 0`, `(n & 1) != 0`, `n % 2 == 1`?"], trap=True),
            card("How do you test if an int is a power of two in O(1)?",
                 "`x > 0 && (x & (x - 1)) == 0`. x & (x - 1) clears the lowest set bit, so the result is zero exactly when x had a single set bit.",
                 twists=["What would break if you dropped the `x > 0` part?"]),
        ],
        checks=[
            predict("""
                int i = 5;
                int j = i++ + ++i;
                System.out.println(i + " " + j);
                """, ["7 12", "7 11", "6 12", "7 13"], 0,
                    "i++ yields 5 (i becomes 6), then ++i makes i 7 and yields 7: j is 12."),
            predict("""
                int x = 3;
                x = x++;
                System.out.println(x);
                """, ["3", "4", "Error: CompileError", "5"], 0,
                    "The old value 3 is saved, x becomes 4, then the saved 3 is assigned back."),
            predict("""
                System.out.println(-17 / 5 + " " + -17 % 5 + " " + Math.floorMod(-17, 5));
                """, ["-3 -2 3", "-4 3 3", "-3 2 3", "-4 -2 -2"], 0,
                    "Division truncates toward zero, % takes the left side's sign, floorMod is always non-negative for a positive divisor."),
            predict("""
                System.out.println((-16 >> 2) + " " + (-16 >>> 28) + " " + (1 << 33) + " " + (1L << 33));
                """, ["-4 15 2 8589934592", "-4 -1 0 8589934592", "4 15 2 8589934592", "-4 15 8589934592 8589934592"], 0,
                    ">> keeps the sign, >>> fills with zeros, and an int shift distance is taken mod 32 (33 becomes 1)."),
            predict("""
                int n = 0;
                System.out.println(n != 0 && 10 / n > 1);
                System.out.println(n != 0 & 10 / n > 1);
                """, ["false\nError: ArithmeticException", "false\nfalse", "Error: ArithmeticException", "false\ntrue"], 0,
                    "&& skips the division; & evaluates both sides and divides by zero."),
            predict("""
                StringBuilder a = new StringBuilder("upi");
                StringBuilder b = new StringBuilder("upi");
                System.out.println((a == b) + " " + a.equals(b) + " " + a.toString().equals(b.toString()));
                """, ["false false true", "false true true", "true true true", "false false false"], 0,
                    "StringBuilder doesn't override equals, so equals falls back to identity. Compare the Strings instead."),
            concept("Why doesn't `if (x & 1 == 0)` compile when x is an int?",
                    ["`==` binds tighter than `&`, so it becomes `x & (1 == 0)`: int & boolean", "`&` only works on booleans",
                     "Bitwise operators need long operands", "It compiles and checks if x is even"], 0,
                    "Precedence puts == above &. Write `(x & 1) == 0`."),
            review("An AI wrote this odd-number filter for transaction amounts (some are refunds, so negative). What's wrong?", """
                static boolean isOdd(int n) {
                    return n % 2 == 1;
                }
                """, ["Line 2: for negative odd n, n % 2 is -1, so it returns false", "Line 2: should be n / 2 == 1",
                      "Line 1: must return Boolean", "Nothing is wrong"], 0,
                     "Java's remainder keeps the sign of the dividend. Use `n % 2 != 0` or `(n & 1) != 0`."),
            review("An AI wrote this binary search over a huge sorted array. Which line has a bug?", """
                int lo = 0, hi = arr.length - 1;
                while (lo <= hi) {
                    int mid = (lo + hi) / 2;
                    if (arr[mid] == key) return mid;
                    if (arr[mid] < key) lo = mid + 1; else hi = mid - 1;
                }
                return -1;
                """, ["Line 3: lo + hi can overflow int; use lo + (hi - lo) / 2 or (lo + hi) >>> 1",
                      "Line 2: should be lo < hi", "Line 5: should be lo = mid", "Nothing is wrong"], 0,
                     "For arrays near 2^31 elements the sum wraps negative and mid becomes a negative index."),
            scenario("A wallet app stores permissions as bits: READ = 1, WRITE = 2, PAY = 4, in `int perms`. How do you check PAY and then revoke it?",
                     ["`(perms & 4) != 0`, then `perms &= ~4`", "`perms == 4`, then `perms -= 4`",
                      "`(perms | 4) != 0`, then `perms ^= 4`", "`perms > 4`, then `perms = 0`"], 0,
                     "& tests a bit, & with the complement clears it. `perms == 4` fails if other bits are set, and `| 4` is always non-zero."),
            fill("Fill in the operator so it prints `15`.", """
                byte b = 10;
                b ____ 5;
                System.out.println(b);
                """, ["+=", "=+", "-=", "*="], 0,
                 "`b += 5` adds and casts back to byte. `b =+ 5` is `b = +5`, a common typo.", expect="15"),
            order("Put the lines in order so it prints `15`.", [
                "int x = 7;",
                "int y = x << 1;",
                "y |= 1;",
                "System.out.println(y);",
            ], "7 << 1 is 14, and setting the lowest bit gives 15.", expect="15"),
        ],
        hook=hook(
            "`>>` is a lift that keeps the building's basement sign: negative floors stay negative as you go down. `>>>` is a lift that pumps in fresh zeros from the top, so you always land on a positive floor.",
            ">> keeps the sign, >>> fills with zeros; % keeps the left side's sign.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html",
    ),
    # ------------------------------------------------------------------ control flow
    topic(
        "java-basics-control", "Control flow and switch", "core", 3, 5, 20,
        covers=[
            "if/else, for, while and do-while loops",
            "Labelled break and continue",
            "Enhanced for over arrays and Iterables, and its limits",
            "Classic switch and fall-through",
            "Switch expressions with -> and yield (Java 14)",
            "Pattern matching in switch with guards, case null and exhaustiveness (Java 21)",
            "The ternary operator and its type rules",
        ],
        brief=md("""
            - `if (cond)` needs a `boolean`: `if (n)` doesn't compile for an int.
            - `do { } while (c);` runs at least once. `for (;;)` loops forever.
            - `break outer;` leaves the loop labelled `outer:`; `continue outer;` jumps to its next round.
            - `for (T x : items)` works on arrays and any `Iterable`. It gives no index, and removing from a list inside it throws `ConcurrentModificationException`.
            - Classic `switch` with `case X:` **falls through** until a `break`.
            - Switch expressions (Java 14) use `->`, never fall through, must cover every value, and return a result; a block returns with `yield`.
            - Java 21 switches on types: `case Integer i when i > 0 ->`, plus `case null`.
            - The ternary's type follows numeric promotion: `true ? 1 : 2.0` is `1.0`.
            - **Trap:** a classic switch on a `null` String throws `NullPointerException`.
        """),
        deep=md(r"""
            ### Loops and labels
            `for`, `while` and `do-while` behave as in C, except conditions must be `boolean`. A **label** names a loop so `break` and `continue` can target it:

            ```java
            outer:
            for (int row = 0; row < grid.length; row++) {
                for (int col = 0; col < grid[row].length; col++) {
                    if (grid[row][col] == target) {
                        System.out.println(row + "," + col);
                        break outer;            // leaves both loops
                    }
                }
            }
            ```

            Without a label, `break` leaves only the innermost loop. Labelled loops are the clean alternative to a `found` flag; in longer code, pulling the search into a method and using `return` reads better still.

            ### Enhanced for
            `for (String s : names)` uses an index on arrays and an `Iterator` on anything `Iterable` (lists, sets, the keys of a map). The loop variable is a copy, so assigning to it changes nothing in the collection. Calling `list.remove(...)` inside the loop changes the list behind the iterator's back, and the next step throws `ConcurrentModificationException`. Use `list.removeIf(...)` or an explicit `Iterator` and `it.remove()`.

            ### Classic switch
            ```java
            switch (coach) {
                case 'S': fare = 300; break;
                case 'B':                       // falls through to 'A'
                case 'A': fare = 900; break;
                default:  fare = 0;
            }
            ```

            Execution jumps to the matching `case` and continues until `break`, even through other labels. That's useful for grouping, and a classic bug when a `break` is forgotten. Classic switch works on `int` and smaller, `char`, `String`, enums and their wrappers, and throws `NullPointerException` for a `null` selector.

            ### Switch expressions (Java 14)
            ```java
            int seats = switch (coach) {
                case "SL", "3A" -> 72;
                case "2A" -> 54;
                case "1A" -> {
                    int cabins = 6;
                    yield cabins * 4;
                }
                default -> throw new IllegalArgumentException(coach);
            };
            ```

            Arrow cases never fall through, several values share one case, and a block returns its value with `yield`. A switch expression must be **exhaustive**: for strings and ints that means a `default`; for an enum or a sealed type, listing every constant or subtype is enough.

            ### Pattern matching (Java 21)
            A switch can test types and bind a variable, with an optional `when` guard:

            ```java
            static String describe(Object o) {
                return switch (o) {
                    case null -> "missing";
                    case Integer i when i > 1000 -> "big amount " + i;
                    case Integer i -> "amount " + i;
                    case String s -> "note of " + s.length() + " chars";
                    default -> "unknown";
                };
            }
            ```

            Cases are tried top to bottom. A case that can never match because an earlier one covers it (`case Integer i` before `case Integer i when i > 1000`) is a **compile error** called dominance. Without `case null`, a null selector still throws. With a sealed interface and records, the compiler checks you handled every subtype, so adding a new subtype breaks the build instead of failing at run time.

            ### The ternary operator
            `cond ? a : b` is an expression whose type comes from both branches. Numeric branches are promoted: `true ? 1 : 2.0` is `1.0`. A `char` and an int **constant** that fits in a char give a `char`; a char and an int variable give an `int`. Mixing a wrapper and a primitive unboxes the wrapper, so `flag ? 0 : cachedValue` throws `NullPointerException` when the `Integer` is null and selected.

            Use it when: arrow switch expressions for any mapping from values to results; classic switch only in old code; pattern switch over sealed types instead of `if/else instanceof` chains.
        """),
        interview=[
            card("What is fall-through in a switch?",
                 "In a classic switch with `case X:` labels, execution continues into the following cases until it hits a break or the end. Switch expressions and arrow cases never fall through.",
                 twists=["Which values of `day` print 'Tue Wed' in a switch with cases 1, 2, 3 where only case 3 has a break?"]),
            card("What's the difference between a switch statement and a switch expression?",
                 "A switch expression produces a value, uses -> or yield, has no fall-through and must be exhaustive. A statement just runs code and may skip values.",
                 twists=["Why does a switch expression over an int with cases 1, 2, 3 fail to compile?",
                         "When is `yield` needed instead of `->`?"]),
            card("What does Java 21 pattern matching in switch add?",
                 "Type patterns that bind a variable (`case String s`), guards with `when`, `case null`, record deconstruction, and exhaustiveness checks over sealed hierarchies.",
                 twists=["Why is `case Integer i -> ...` followed by `case Integer i when i > 0 -> ...` a compile error?"]),
            card("How do you break out of two nested loops at once?",
                 "Label the outer loop and use `break label;`. Alternatives are a flag checked by the outer loop, or moving the loops into a method and returning.",
                 twists=["What does `continue outer;` do differently from `break outer;`?"]),
            card("Can you remove elements from a list inside an enhanced for loop?",
                 "No: the loop uses an iterator, and changing the list structurally makes the next step throw ConcurrentModificationException. Use removeIf or Iterator.remove.",
                 twists=["Removing the second-to-last element sometimes does NOT throw. Why?"], trap=True),
            card("What's the type of `true ? 1 : 2.0`?",
                 "double, so it evaluates to 1.0. The ternary promotes numeric branches to a common type, just like arithmetic.",
                 twists=["`Integer x = null; int y = flag ? 0 : x;` What happens when flag is false?"], trap=True),
        ],
        checks=[
            predict("""
                int day = 2;
                StringBuilder sb = new StringBuilder();
                switch (day) {
                    case 1: sb.append("Mon ");
                    case 2: sb.append("Tue ");
                    case 3: sb.append("Wed "); break;
                    default: sb.append("Other");
                }
                System.out.println(sb.toString().strip());
                """, ["Tue Wed", "Tue", "Tue Wed Other", "Mon Tue Wed"], 0,
                    "Execution enters at case 2 and falls through to case 3, which breaks."),
            predict("""
                String plan = "GOLD";
                int discount = switch (plan) {
                    case "SILVER" -> 5;
                    case "GOLD", "PLATINUM" -> {
                        int base = 10;
                        yield base * 2;
                    }
                    default -> 0;
                };
                System.out.println(discount);
                """, ["20", "10", "5", "Error: CompileError"], 0,
                    "GOLD matches the shared case; the block returns 20 with yield."),
            predict("""
                Object[] items = {42, "chai", 3.5, null};
                for (Object o : items) {
                    String d = switch (o) {
                        case null -> "null";
                        case Integer i when i > 40 -> "big " + i;
                        case Integer i -> "int " + i;
                        case String s -> "text " + s.length();
                        default -> "other";
                    };
                    System.out.println(d);
                }
                """, ["big 42\ntext 4\nother\nnull", "int 42\ntext 4\nother\nnull", "big 42\ntext 4\nother\nError: NullPointerException",
                      "big 42\nchai\n3.5\nnull"], 0,
                    "The guarded case is tried first; 3.5 is a Double and goes to default; case null handles null."),
            predict("""
                outer:
                for (int i = 1; i <= 3; i++) {
                    for (int j = 1; j <= 3; j++) {
                        if (i * j == 4) break outer;
                        System.out.print(i * j + " ");
                    }
                }
                """, ["1 2 3 2", "1 2 3 2 3 6", "1 2 3", "1 2 3 2 6"], 0,
                    "At i = 2, j = 2 the product is 4 and break outer leaves both loops."),
            scenario("A booking service maps a sealed `Status` (Confirmed, Waitlisted, Cancelled records) to a message. Next month someone adds a `Rac` status. Which code makes the compiler flag every place that forgot it?",
                     ["A switch expression with one case per record and no default", "An if/else chain with instanceof and a final else",
                      "A classic switch statement with a default", "A Map<Class<?>, String> lookup"], 0,
                     "An exhaustive pattern switch over a sealed type with no default stops compiling when a new subtype appears. A default or final else hides the gap."),
            predict("""
                char c = 'x';
                int i = 0;
                System.out.println(true ? c : 0);
                System.out.println(true ? c : i);
                """, ["x\n120", "x\nx", "120\n120", "x\n0"], 0,
                    "With an int constant that fits in a char the result is char; with an int variable it is promoted to int."),
            predict("""
                Integer cached = null;
                boolean hit = false;
                int v = hit ? 1 : cached;
                System.out.println(v);
                """, ["Error: NullPointerException", "null", "0", "1"], 0,
                    "One branch is int, so the Integer branch is unboxed, and unboxing null throws."),
            concept("A switch **expression** over an `int` has cases 1, 2 and 3 and no default. What happens?",
                    ["Compile error: the switch expression does not cover all possible values", "Returns 0 for other values",
                     "Throws at run time for other values", "Falls through to the last case"], 0,
                    "Switch expressions must be exhaustive. Add a default (or cover every constant of an enum or sealed type)."),
            review("An AI wrote this to drop cancelled tickets. What happens on a list with a cancelled ticket in the middle?", """
                for (Ticket t : tickets) {
                    if (t.isCancelled()) {
                        tickets.remove(t);
                    }
                }
                """, ["It throws ConcurrentModificationException on the next step; use tickets.removeIf(Ticket::isCancelled)",
                      "It works but is O(n^2)", "Line 1: enhanced for can't loop over a List", "Nothing is wrong"], 0,
                     "Removing during an enhanced for changes the list under its iterator. removeIf does it safely in one pass."),
            review("An AI wrote this fare lookup. Which line is the bug?", """
                int fare;
                switch (coach) {
                    case "SL": fare = 300;
                    case "3A": fare = 800; break;
                    case "2A": fare = 1200; break;
                    default:   fare = 0;
                }
                """, ["Line 3: no break, so sleeper falls through and gets 800", "Line 6: default must come first",
                      "Line 1: fare must be initialised", "Nothing is wrong"], 0,
                     "Classic switch falls through. An arrow switch expression removes this whole class of bug."),
            fill("Fill in the comparison so it prints `10` (0 + 1 + 2 + 3 + 4).", """
                int sum = 0;
                for (int i = 0; i ____ 5; i++) sum += i;
                System.out.println(sum);
                """, ["<", "<=", ">", "=="], 0,
                 "`< 5` stops after 4. `<= 5` adds 5 too; the others never enter the loop.", expect="10"),
            order("Put the lines in order so it prints the digits of 1234 reversed, `4321`.", [
                "int n = 1234, rev = 0;",
                "while (n > 0) {",
                "    rev = rev * 10 + n % 10;",
                "    n /= 10;",
                "}",
                "System.out.println(rev);",
            ], "Take the last digit with % 10, push it onto rev, drop it with / 10.", expect="4321"),
        ],
        hook=hook(
            "A classic switch is a water slide with gates: you enter at your case and slide through every gate below until someone shuts one with break. An arrow switch is a lift: you press your floor and step out there.",
            "Classic switch falls through until break; arrow switches never do.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-14.html#jls-14.11",
    ),
    # ------------------------------------------------------------------ methods
    topic(
        "java-basics-methods", "Methods, overloading and pass-by-value", "core", 3, 5, 20,
        covers=[
            "Java is always pass-by-value (references are values too)",
            "Overloading and how the compiler picks: widening, then boxing, then varargs",
            "Static vs instance methods",
            "Varargs: an array in disguise",
            "Recursion, the call stack and StackOverflowError",
            "Return types, void and returning on every path",
            "The List.remove(int) vs remove(Object) overload trap",
        ],
        brief=md("""
            - Java is **always pass-by-value**. For an object argument, the value copied is the reference: the method can change the object, but not which object the caller's variable points to.
            - So a `swap(a, b)` method can never swap the caller's variables.
            - **Overloading** means same name, different parameter lists; the return type alone doesn't count. The compiler tries exact match and widening first, then boxing, then varargs: `f(5)` picks `f(long)` over `f(Integer)`.
            - `static` methods belong to the class and have no `this`; instance methods need an object.
            - `int... xs` is an `int[]`; callers pass zero or more values. It must be the last parameter.
            - Each call takes a stack frame. Recursion with no base case ends in `StackOverflowError`; Java does no tail-call optimisation.
            - A non-void method must return a value on every path.
            - **Trap:** on a `List<Integer>`, `list.remove(1)` removes index 1, not the value 1.
        """),
        deep=md("""
            ### Pass-by-value, including references
            When you call a method, each argument's value is copied into the parameter. For a primitive that's the number itself. For an object it's the **reference**, a pointer-like value. Both the caller's variable and the parameter then point to the same object:

            ```java
            static void update(int[] marks, int bonus) {
                marks[0] += bonus;      // changes the shared array: the caller sees it
                bonus = 0;              // changes only the local copy
                marks = new int[] {0};  // re-points the local copy; caller unaffected
            }
            int[] m = {70, 80};
            int b = 5;
            update(m, b);
            System.out.println(m[0] + " " + b);   // 75 5
            ```

            That's why "Java passes objects by reference" is wrong. If it did, `marks = new int[] {0}` would change the caller's array variable. A `swap(String x, String y)` method only swaps its own copies. To return two values, return an object (a record) or an array.

            ### Overloading and resolution
            Overloads share a name and differ in the number or types of parameters. Changing only the return type or a parameter's name is not an overload; it's a duplicate method and won't compile. The compiler picks an overload at **compile time** in three phases:

            1. Match without boxing or varargs: exact types or primitive widening (`int` to `long`) and subclass to superclass.
            2. Allow boxing and unboxing (`int` to `Integer`).
            3. Allow varargs.

            Within a phase it chooses the **most specific** method. So with `f(long)`, `f(Integer)` and `f(int...)`, the call `f(5)` picks `f(long)`. With `g(Object)` and `g(String)`, `g(null)` picks `g(String)`; add `g(Integer)` and `g(null)` becomes ambiguous and won't compile.

            The famous trap is `List<Integer>`: it has `remove(int index)` and `remove(Object o)`. `ids.remove(1)` matches `remove(int)` in phase 1, so it removes the element at index 1. Write `ids.remove(Integer.valueOf(1))` to remove the value.

            ### Static vs instance
            A `static` method runs without an object, so it has no `this` and can't touch instance fields or call instance methods directly; `main` is static for this reason. Calling an instance method from `main` gives "non-static method cannot be referenced from a static context". Make helpers static when they depend only on their parameters (`Math.max`), and instance methods when they use an object's state.

            ### Varargs
            `static int total(int... prices)` receives an `int[]`. `total()` gets an empty array, `total(5, 10)` an array of two, and you may also pass an existing `int[]`. Because it is an array, `f(int...)` and `f(int[])` can't both be declared. Passing `null` passes a null array, so `prices.length` throws. To require at least one value, write `max(int first, int... rest)`.

            ### Recursion and the stack
            Every call pushes a frame holding its parameters and locals. Returning pops it. A recursion that never reaches its base case, or that is simply too deep, exhausts the thread's stack and throws `StackOverflowError`. How deep you can go depends on the frame size and the stack size (`-Xss`), so don't rely on a number; depth of 10⁵ or more is risky. Java does not turn tail calls into loops, so convert deep recursion (walking a 10⁶-node linked list, a skewed tree) into a loop or an explicit stack.

            ```java
            static long factorial(int n) {
                if (n <= 1) return 1;            // base case
                return n * factorial(n - 1);     // 21! already overflows long
            }
            ```

            ### Return types
            `void` methods may use a bare `return;` to exit early. A method declared to return a value must return one on every path the compiler can see, or it fails with "missing return statement". Code after an unconditional `return` is unreachable and also a compile error.

            Use it when: write small static helpers that take everything they need as parameters and return a result; return new values instead of trying to change the caller's variables.
        """),
        interview=[
            card("Is Java pass-by-value or pass-by-reference?",
                 "Always pass-by-value. For objects, the value passed is a copy of the reference, so the method can mutate the shared object but cannot make the caller's variable point to a different object.",
                 twists=["Write a swap(Integer a, Integer b) method. Why can't it work?",
                         "A method does `list = new ArrayList<>()` on its parameter. Does the caller's list become empty?"], trap=True),
            card("How does the compiler choose between overloaded methods?",
                 "At compile time, in phases: first without boxing or varargs (exact and widening), then with boxing, then with varargs, choosing the most specific applicable method in the first phase that finds any.",
                 twists=["Given f(long), f(Integer) and f(int...), which runs for f(5)?",
                         "g(String) and g(Integer) both exist. What does g(null) do?"], trap=True),
            card("Can you overload a method by return type only?",
                 "No. The signature is the name plus parameter types; two methods differing only in return type clash and don't compile.",
                 twists=["Can `void f(int... a)` and `void f(int[] a)` both exist?"], trap=True),
            card("What causes StackOverflowError and how do you fix it?",
                 "Too many nested calls, usually a missing or unreachable base case or very deep recursion on large input. Fix the base case, or convert to iteration with an explicit stack; Java has no tail-call optimisation.",
                 twists=["Is StackOverflowError a checked exception? Should you catch it?"]),
            card("Why can't a static method call an instance method directly?",
                 "A static method has no `this`; there is no object whose instance method or fields to use. Create an object first or make the helper static.",
                 twists=["Can an instance method call a static method?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    static void change(int[] a, int x) {
                        a[0] = 99;
                        x = 99;
                        a = new int[] {-1};
                    }
                    public static void main(String[] args) {
                        int[] arr = {1, 2};
                        int n = 1;
                        change(arr, n);
                        System.out.println(arr[0] + " " + n);
                    }
                }
                """, ["99 1", "-1 1", "99 99", "1 1"], 0,
                    "The array is shared, so a[0] = 99 sticks. Reassigning a and x only changes the method's copies."),
            predict("""
                public class Main {
                    static void swap(String a, String b) {
                        String t = a;
                        a = b;
                        b = t;
                    }
                    public static void main(String[] args) {
                        String x = "UPI", y = "Card";
                        swap(x, y);
                        System.out.println(x + " " + y);
                    }
                }
                """, ["UPI Card", "Card UPI", "Card Card", "Error: CompileError"], 0,
                    "The method swaps its own copies of the references; the caller's variables never change."),
            predict("""
                public class Main {
                    static String f(long x) { return "long"; }
                    static String f(Integer x) { return "Integer"; }
                    static String f(int... x) { return "varargs"; }
                    public static void main(String[] args) {
                        System.out.println(f(5) + " " + f(5, 6));
                    }
                }
                """, ["long varargs", "Integer varargs", "varargs varargs", "Error: CompileError"], 0,
                    "Widening (phase 1) beats boxing (phase 2), which beats varargs (phase 3). Two arguments fit only varargs."),
            predict("""
                public class Main {
                    static String h(Object o) { return "Object"; }
                    static String h(String s) { return "String"; }
                    public static void main(String[] args) {
                        System.out.println(h(null));
                    }
                }
                """, ["String", "Object", "Error: CompileError", "Error: NullPointerException"], 0,
                    "null fits both; String is more specific than Object, so h(String) wins."),
            predict("""
                public class Main {
                    static void show(int n) {
                        if (n == 0) return;
                        System.out.print(n);
                        show(n - 1);
                        System.out.print(n);
                    }
                    public static void main(String[] args) {
                        show(3);
                    }
                }
                """, ["321123", "321", "123321", "3210123"], 0,
                    "Each call prints on the way down, recurses, then prints again as the stack unwinds."),
            predict("""
                List<Integer> ids = new ArrayList<>(List.of(10, 1, 20, 1));
                ids.remove(1);
                System.out.println(ids);
                ids.remove(Integer.valueOf(1));
                System.out.println(ids);
                """, ["[10, 20, 1]\n[10, 20]", "[10, 20, 1]\n[10, 20, 1]", "[10, 20]\n[10, 20]", "[10, 1, 20]\n[10, 20]"], 0,
                    "remove(1) picks remove(int index). remove(Integer) picks remove(Object) and removes the first 1."),
            concept("`main` calls `printReport()`, an instance method of the same class, directly. What happens?",
                    ["Compile error: non-static method cannot be referenced from a static context", "It runs on a default object",
                     "It runs but `this` is null", "A NullPointerException at run time"], 0,
                    "Static code has no `this`. Create an object (`new Report().printReport()`) or make the method static."),
            review("An AI wrote this to total a linked list of 10⁶ UPI transactions. What fails?", """
                static long total(Node n) {
                    if (n == null) return 0;
                    return n.amount + total(n.next);
                }
                """, ["One frame per node: a million-deep recursion throws StackOverflowError; use a loop",
                      "Line 2: should return -1", "long can't hold the sum", "Nothing is wrong"], 0,
                     "The logic is right, but Java has no tail-call optimisation. Iterate with `while (n != null)`."),
            review("An AI wrote this to clear a cart. The caller's cart still has items afterwards. Why?", """
                static void clearCart(List<String> cart) {
                    cart = new ArrayList<>();
                }
                """, ["Line 2 re-points the local copy of the reference; call cart.clear() instead",
                      "ArrayList can't be assigned to List", "The method must be synchronized", "Nothing is wrong"], 0,
                     "Pass-by-value: the parameter is a copy of the reference. Mutate the shared object instead of replacing it."),
            scenario("You're writing `max` for a stats library. It must accept any number of ints but at least one. Which signature enforces that at compile time?",
                     ["`static int max(int first, int... rest)`", "`static int max(int... values)`",
                      "`static int max(int[] values)`", "`static int max(Integer... values)`"], 0,
                     "A plain varargs method accepts zero arguments. A required first parameter makes `max()` a compile error."),
            fill("Fill in the return type so it prints `2.5`.", """
                public class Main {
                    static ____ half(int x) {
                        return x / 2.0;
                    }
                    public static void main(String[] args) {
                        System.out.println(half(5));
                    }
                }
                """, ["double", "int", "void", "float"], 0,
                 "x / 2.0 is a double. Returning it as int or float needs a cast, and void can't return a value.", expect="2.5"),
            order("Put the lines in order so the program prints the GCD of 84 and 36, `12`.", [
                "public class Main {",
                "    static int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }",
                "    public static void main(String[] args) { System.out.println(gcd(84, 36)); }",
                "}",
            ], "The class wraps both methods; gcd recurses until the remainder is zero.", expect="12"),
        ],
        hook=hook(
            "Passing an object is handing someone a photocopy of your house address. They can walk in and repaint your walls, but scribbling a new address on their copy doesn't move your house.",
            "Java copies every argument; for objects it copies the reference.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.12",
    ),
    # ------------------------------------------------------------------ strings
    topic(
        "java-basics-strings", "Strings, immutability and the string pool", "core", 3, 5, 22,
        covers=[
            "String is immutable and final, and why",
            "String literals and the string pool, compile-time constants, intern()",
            "== vs equals (and equalsIgnoreCase, null-safe comparison)",
            "StringBuilder for building strings in loops; StringBuffer",
            "Common methods: substring, indexOf, split, strip, chars, join, repeat, isBlank",
            "Text blocks (Java 15)",
        ],
        brief=md(r"""
            - `String` is **immutable** and `final`: `s.toUpperCase()` returns a new string and leaves `s` alone.
            - Literals live once in the **string pool**: `"irctc" == "irctc"` is `true`. `new String("irctc")` is a separate object; `.intern()` returns the pooled one.
            - Compare text with `equals`. `==` only asks "same object?". Write `"admin".equals(role)` to be safe when `role` is null.
            - `s += x` in a loop copies the whole string every time, O(n²). Use a `StringBuilder`.
            - `substring(begin, end)` excludes `end`; `indexOf` returns `-1` when missing; `strip()` removes Unicode whitespace, `trim()` only characters up to `' '`.
            - `split` takes a **regex** and drops trailing empty strings: `"a,b,,".split(",")` has length 2.
            - Text blocks (Java 15) hold multi-line text with the common indentation removed.
            - **Trap:** `"1.2.3".split(".")` returns an empty array, because `.` means "any character". Use `split("\\.")`.
        """),
        deep=md(r'''
            ### Immutable, and why it matters
            No `String` method changes the string it's called on. `concat`, `replace`, `toUpperCase` and `strip` all return a new `String`. The class is `final`, so nobody can subclass it and add a mutable field. That buys a lot:

            - **Safety:** a file path, class name or URL checked by security code can't be changed afterwards by the caller.
            - **The pool:** sharing one object for every `"OK"` in the program is only safe if nobody can modify it.
            - **Hashing:** a String caches its `hashCode`, which makes it a fast and stable `HashMap` key.
            - **Threads:** immutable objects can be shared between threads without locks.

            Since Java 9 strings are stored compactly: text that fits in Latin-1 uses one byte per character, otherwise UTF-16.

            ### The string pool
            Every string literal and every **compile-time constant** expression is interned: the JVM keeps one copy in the pool (part of the heap since Java 7).

            ```java
            String a = "irctc";
            String b = "irc" + "tc";          // constant, folded by javac
            String part = "irc";
            String c = part + "tc";           // built at run time: a new object
            System.out.println(a == b);       // true
            System.out.println(a == c);       // false
            System.out.println(a == c.intern()); // true
            ```

            If `part` were declared `final String part = "irc";` it would be a constant too, and `a == c` would be true. Don't build logic on this; it's an interview favourite precisely because it's fragile.

            ### Comparing
            `equals` compares characters, `equalsIgnoreCase` ignores case, and `compareTo` orders by UTF-16 values (so `"Z" < "a"`). `==` happens to work for two literals, which is why buggy `role == "admin"` code passes simple tests and then fails for a value read from a request or a file. Putting the literal first, `"admin".equals(role)`, also avoids a `NullPointerException`; `Objects.equals(a, b)` handles nulls on both sides.

            ### Building strings
            `a + b` in one expression is compiled efficiently. A loop is different:

            ```java
            String csv = "";
            for (String row : rows) csv += row + "\n";   // copies csv every round: O(n^2)

            StringBuilder sb = new StringBuilder();
            for (String row : rows) sb.append(row).append('\n');
            String fast = sb.toString();                  // O(n) total
            ```

            `StringBuilder` is a growable char buffer with `append`, `insert`, `reverse`, `setCharAt` and `deleteCharAt`. `StringBuffer` is the old synchronized version; you almost never need it. `String.join(", ", list)` and `Collectors.joining` cover the common "join with a separator" case.

            ### The methods you'll use daily
            ```java
            String pnr = "PNR-4521-WL";
            pnr.substring(4, 8);       // "4521"  (end index excluded)
            pnr.indexOf('-');          // 3
            pnr.lastIndexOf("-");      // 8
            pnr.contains("WL");        // true
            "  hi ".strip();           // "hi"
            "   ".isBlank();           // true
            "ab".repeat(3);            // "ababab"
            "a,b,,c,,".split(",");     // [a, b, , c]  trailing empties dropped
            "a,b,,c,,".split(",", -1); // [a, b, , c, , ]
            "chai".chars().sum();      // 405: an IntStream of char values
            ```

            `split` compiles its argument as a regex, so `.`, `|`, `$` and `+` need escaping: `split("\\.")` or `split(Pattern.quote("."))`. `strip`, `stripLeading` and `stripTrailing` (Java 11) understand Unicode spaces; `trim` removes only characters with codes up to `\u0020`.

            ### Text blocks (Java 15)
            ```java
            String json = """
                {
                  "upi": "asha@okbank"
                }
                """;
            ```

            The common leading whitespace (measured including the closing `"""`) is removed, line endings become `\n`, and because the closing delimiter is on its own line the text ends with a newline. Quotes need no escaping. A `\` at the end of a line joins it with the next; `\s` keeps a trailing space.

            Use it when: `equals` for every comparison, `StringBuilder` whenever a loop builds text, text blocks for JSON, SQL and HTML in code and tests.
        '''),
        interview=[
            card("Why is String immutable in Java?",
                 "So strings can be shared safely: the string pool, cached hash codes for HashMap keys, security checks on paths and class names that can't be changed afterwards, and thread safety without locks.",
                 twists=["If String were mutable, what would go wrong with a HashMap<String, Integer>?",
                         "Is a `final String` variable the same thing as an immutable String?"]),
            card("What's the difference between `==` and `equals` for strings?",
                 "== checks whether both references point to the same object; equals compares the characters. Literals are pooled, so == can look right in tests and fail for strings built at run time.",
                 twists=["`String a = \"hi\"; String b = new String(\"hi\");` How many objects can this create, and is `a == b`?"], trap=True),
            card("What is the string pool and what does intern() do?",
                 "A JVM table holding one shared instance of each literal and constant string. intern() returns the pooled instance with the same contents, adding this string to the pool if none exists.",
                 twists=["Is `\"a\" + \"b\" == \"ab\"` true? What if one side is a non-final variable?"], trap=True),
            card("Why use StringBuilder instead of += in a loop?",
                 "Each += creates a new String and copies everything so far, so n appends cost O(n²). StringBuilder appends into one growable buffer in amortised O(1) each.",
                 twists=["StringBuilder vs StringBuffer: which is thread-safe, and which should you use?"]),
            card("Why are passwords often kept in a char[] rather than a String?",
                 "A String is immutable and may be pooled, so the secret stays in memory until garbage collection and can't be wiped. A char[] can be overwritten with zeros right after use.",
                 twists=["Does using char[] make a password fully safe in memory?"]),
            card("What does `\"a,b,,\".split(\",\")` return?",
                 "[\"a\", \"b\"]: split drops trailing empty strings. Pass a negative limit, split(\",\", -1), to keep them.",
                 twists=["Why does `\"1.2.3\".split(\".\")` return an empty array?"], trap=True),
        ],
        checks=[
            predict("""
                String a = "irctc";
                String b = "irctc";
                String c = new String("irctc");
                String d = c.intern();
                System.out.println((a == b) + " " + (a == c) + " " + (a == d) + " " + a.equals(c));
                """, ["true false true true", "true true true true", "false false true true", "true false false true"], 0,
                    "Literals share the pooled object; new String makes another; intern() returns the pooled one."),
            predict("""
                String s1 = "ab";
                String s2 = "a" + "b";
                String p = "a";
                String s3 = p + "b";
                final String q = "a";
                String s4 = q + "b";
                System.out.println((s1 == s2) + " " + (s1 == s3) + " " + (s1 == s4));
                """, ["true false true", "true true true", "false false false", "true false false"], 0,
                    "Constant expressions are folded and pooled at compile time; `p + \"b\"` is built at run time. A final String initialised with a literal is a constant."),
            predict("""
                String s = "chai";
                s.toUpperCase();
                s.concat("!");
                System.out.println(s);
                """, ["chai", "CHAI!", "CHAI", "chai!"], 0,
                    "Strings are immutable; both results were thrown away. Write `s = s.toUpperCase();`."),
            predict(r"""
                System.out.println("a,b,,c,,".split(",").length + " " + "a,b,,c,,".split(",", -1).length);
                System.out.println("192.168.1.1".split(".").length + " " + "192.168.1.1".split("\\.").length);
                """, ["4 6\n0 4", "6 6\n4 4", "4 6\n4 4", "3 5\n0 4"], 0,
                    "Trailing empties are dropped unless the limit is negative. A bare `.` is a regex matching every character, so every piece is empty."),
            predict("""
                String pnr = "PNR-4521-WL";
                System.out.println(pnr.substring(4, 8) + " " + pnr.indexOf('-') + " " + pnr.lastIndexOf("-") + " " + pnr.indexOf("X"));
                """, ["4521 3 8 -1", "4521- 3 8 -1", "4521 4 9 0", "-452 3 8 -1"], 0,
                    "substring excludes the end index; indexOf is zero-based and returns -1 when absent."),
            predict(r"""
                String s = "\u2003hi\u2003";
                System.out.println(s.trim().length() + " " + s.strip().length());
                """, ["4 2", "2 2", "4 4", "2 4"], 0,
                    "U+2003 (em space) is above U+0020, so trim keeps it; strip removes any Unicode whitespace."),
            concept("Which is NOT a reason String is immutable?",
                    ["So that `+` can append in place without copying", "So literals can be shared from the pool",
                     "So its hash code can be cached for HashMap keys", "So it can be shared between threads without locks"], 0,
                    "Immutability is exactly why `+` must copy; that's the cost StringBuilder avoids."),
            review("An AI wrote this to export 100,000 orders as CSV. It takes minutes. Why?", r"""
                String csv = "id,amount\n";
                for (Order o : orders) {
                    csv += o.id() + "," + o.amount() + "\n";
                }
                return csv;
                """, ["Line 3: each += copies the whole string so far, O(n^2); use a StringBuilder",
                      "Line 1: \\n doesn't work in Java", "Line 2: the enhanced for is slow", "Nothing is wrong"], 0,
                     "Appending into one StringBuilder makes the export linear."),
            review("An AI wrote this check. It passes unit tests but admins can't log in on the live site. Why?", """
                String role = request.getParameter("role");
                if (role == "admin") {
                    showAdminPanel();
                }
                """, ["Line 2: == compares references; a string read from a request is a different object. Use \"admin\".equals(role)",
                      "Line 1: getParameter returns a char[]", "Line 2: needs equalsIgnoreCase", "Nothing is wrong"], 0,
                     "Tests with literals pass because literals are pooled. Run-time strings are new objects."),
            scenario("A security reviewer asks why your login code takes the password as a `String`. What's the standard fix and reason?",
                     ["Take it as a char[] and overwrite it after checking, since a String can't be wiped from memory",
                      "Store it in a StringBuilder, which encrypts its contents", "Call password.intern() so it's stored once",
                      "Mark the String final"], 0,
                     "Strings are immutable and live until GC. A char[] can be zeroed with Arrays.fill once you're done."),
            fill("Fill in the method so it prints `pu level`.", """
                System.out.println(new StringBuilder("level up").____().toString());
                """, ["reverse", "invert", "flip", "backwards"], 0,
                 "StringBuilder.reverse() reverses in place and returns the builder.", expect="pu level"),
            order("Put the lines in order so it prints the first letter of each non-empty item, `adr`.", [
                "String csv = \"atta,dal,,rice\";",
                "String[] parts = csv.split(\",\");",
                "StringBuilder sb = new StringBuilder();",
                "for (String p : parts) if (!p.isEmpty()) sb.append(p.charAt(0));",
                "System.out.println(sb);",
            ], "Split first, then append one char per non-empty part, then print the builder.", expect="adr"),
        ],
        hook=hook(
            "The string pool is a shared steel tiffin rack at the office: every literal \"dal\" points to the same tiffin, and nobody may change what's inside. new String(\"dal\") packs your own separate tiffin with identical food.",
            "Compare strings with equals; == only asks if it's the same tiffin.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/String.html",
    ),
    # ------------------------------------------------------------------ arrays
    topic(
        "java-basics-arrays", "Arrays and the Arrays class", "core", 3, 5, 20,
        covers=[
            "Creating arrays, default values, length",
            "Multidimensional and jagged arrays",
            "Arrays.sort, binarySearch, fill, copyOf, equals and the asList trap",
            "Arrays are covariant (ArrayStoreException)",
            "Printing arrays with Arrays.toString and deepToString",
            "Array vs ArrayList",
        ],
        brief=md("""
            - `int[] a = new int[5];` or `int[] a = {3, 1, 2};`. The size is fixed once created; `a.length` is a field, not a method.
            - New arrays are filled with defaults: `0`, `0.0`, `false`, `'\\u0000'` or `null`.
            - A 2D array is an array of arrays, so rows can differ in length (**jagged**): `new int[3][]`.
            - `Arrays.sort`, `binarySearch` (array must be sorted; returns `-(insertion point) - 1` when missing), `fill`, `copyOf`, `equals`.
            - `Arrays.asList(arr)` is a fixed-size view backed by the array: `set` works and writes through, `add` throws. On an `int[]` it gives a `List<int[]>` of size 1.
            - Arrays are **covariant**: a `String[]` is an `Object[]`, and storing an `Integer` into it throws `ArrayStoreException`.
            - `println(arr)` prints something like `[I@1b6d3586`; use `Arrays.toString` (or `deepToString` for 2D).
            - **Trap:** `a.equals(b)` on arrays compares references. Use `Arrays.equals(a, b)`.
        """),
        deep=md("""
            ### Creating and defaults
            An array is an object holding a fixed number of elements of one type, stored next to each other, with an `O(1)` index lookup:

            ```java
            int[] marks = new int[4];          // [0, 0, 0, 0]
            String[] names = new String[2];    // [null, null]
            double[] prices = {49.5, 120.0};   // size taken from the initialiser
            int last = marks[marks.length - 1];
            ```

            Every element starts at its type's default, unlike local variables, which must be assigned before use. An index outside `0..length-1` throws `ArrayIndexOutOfBoundsException`; Java always checks. `new int[0]` is a valid empty array; a negative size throws `NegativeArraySizeException`.

            ### 2D and jagged arrays
            `int[][] grid = new int[3][4]` is an array of three references, each to its own `int[4]`. Because rows are separate objects, they can have different lengths:

            ```java
            int[][] tri = new int[4][];        // rows not created yet: all null
            for (int i = 0; i < tri.length; i++) {
                tri[i] = new int[i + 1];       // row i has i + 1 slots
                tri[i][0] = tri[i][i] = 1;
                for (int j = 1; j < i; j++) tri[i][j] = tri[i - 1][j - 1] + tri[i - 1][j];
            }
            System.out.println(Arrays.toString(tri[3]));   // [1, 3, 3, 1]
            ```

            `grid.length` is the number of rows; `grid[r].length` is that row's length. `clone()` on a 2D array copies only the outer array, so rows are still shared.

            ### The Arrays class
            - `Arrays.sort(a)` sorts in place. For primitives it uses a dual-pivot quicksort; for objects a stable merge sort (TimSort). `Arrays.sort(a, from, to)` sorts a range.
            - `Arrays.sort(objs, comparator)` takes a comparator only for object arrays: `Integer[]` yes, `int[]` no. To sort ints descending, sort ascending and reverse, or use an `Integer[]`.
            - `Arrays.binarySearch(a, key)` needs a sorted array. It returns the index, or `-(insertionPoint) - 1` if absent, so the result is negative exactly when the key is missing.
            - `Arrays.fill(a, v)` sets every slot; `Arrays.copyOf(a, n)` makes a new array of length n, truncating or padding with defaults; `copyOfRange(a, from, to)` copies a slice.
            - `Arrays.equals(a, b)` compares contents; `deepEquals` and `deepToString` handle nested arrays.
            - `Arrays.stream(a)` gives an `IntStream`, handy for `sum()`, `max()` and `boxed()`.

            ### The asList trap
            `Arrays.asList("a", "b")` returns a list **backed by** the array. Its size is fixed: `set` works and changes the array, while `add` and `remove` throw `UnsupportedOperationException`. Passing an `int[]` gives a `List<int[]>` with one element, because generics can't hold primitives. For a real, growable list write `new ArrayList<>(Arrays.asList(...))`; for an unmodifiable one use `List.of(...)`.

            ### Covariance
            Arrays are covariant: since `String` is a subtype of `Object`, `String[]` is a subtype of `Object[]`. The JVM remembers each array's real element type and checks every store:

            ```java
            Object[] objs = new String[2];
            objs[0] = "ok";
            objs[1] = 42;          // ArrayStoreException at run time
            ```

            Generics are invariant instead (`List<String>` is not a `List<Object>`), which catches this at compile time. That mismatch is why you can't create a `new T[n]` or a `new List<String>[n]`.

            ### Array or ArrayList?
            Use an array when the size is known and fixed, for primitives without boxing (an `int[]` of a million values is far smaller than an `ArrayList<Integer>`), for 2D grids, and in hot loops. Use `ArrayList` when the size changes or you want the collection API.

            Use it when: DP tables, grids, counting arrays (`int[26]` for letters) and anything performance-critical; switch to `ArrayList` as soon as you need to add or remove.
        """),
        interview=[
            card("What's the difference between `length`, `length()` and `size()`?",
                 "Arrays have a final field `length`, String has a method `length()`, and collections have `size()`.",
                 twists=["How do you get the number of columns in row 2 of a jagged int[][]?"], trap=True),
            card("What does `Arrays.asList` return and what are its traps?",
                 "A fixed-size List view backed by the array: set writes through to the array, add and remove throw UnsupportedOperationException. Given an int[], it returns a List<int[]> of size one.",
                 twists=["`Arrays.asList(new int[]{1, 2, 3}).size()` is what?",
                         "How do you get a growable list from an array?"], trap=True),
            card("Why are Java arrays covariant, and what problem does that cause?",
                 "A String[] can be used where an Object[] is expected, so storing a non-String through the Object[] reference compiles and then fails at run time with ArrayStoreException. Generics are invariant to avoid this.",
                 twists=["Why can't you write `new T[10]` in a generic class?"]),
            card("What does Arrays.binarySearch return when the key is missing?",
                 "-(insertionPoint) - 1, where insertionPoint is the index where the key would go. It is always negative for a missing key, even when it would go at index 0.",
                 twists=["Why not just return -insertionPoint?"]),
            card("How does Arrays.sort differ for int[] and Integer[]?",
                 "int[] uses a dual-pivot quicksort, which is not stable (stability doesn't matter for primitives). Object arrays use TimSort, a stable merge sort, and accept a Comparator.",
                 twists=["How do you sort an int[] in descending order?"]),
        ],
        checks=[
            predict("""
                int[] a = new int[3];
                String[] s = new String[2];
                boolean[] f = new boolean[1];
                double[] d = new double[1];
                System.out.println(a[0] + " " + s[0] + " " + f[0] + " " + d[0] + " " + a.length);
                """, ["0 null false 0.0 3", "0 null false 0 3", "Error: CompileError", "0  false 0.0 3"], 0,
                    "Array elements get their type's default value, unlike local variables."),
            predict("""
                int[] a = {3, 1, 2};
                int[][] g = {{1, 2}, {3}};
                System.out.println(Arrays.toString(a));
                System.out.println(Arrays.deepToString(g));
                """, ["[3, 1, 2]\n[[1, 2], [3]]", "[1, 2, 3]\n[[1, 2], [3]]", "[3, 1, 2]\n[[1, 2, 3]]", "312\n123"], 0,
                    "toString prints elements in their current order; deepToString recurses into the rows."),
            predict("""
                List<String> l = Arrays.asList("a", "b");
                l.set(0, "z");
                System.out.println(l);
                l.add("c");
                """, ["[z, b]\nError: UnsupportedOperationException", "[z, b]", "[z, b, c]", "Error: UnsupportedOperationException"], 0,
                    "The asList view allows set but not add: its size is fixed by the array behind it."),
            predict("""
                int[] nums = {1, 2, 3};
                System.out.println(Arrays.asList(nums).size());
                Integer[] boxed = {1, 2, 3};
                List<Integer> view = Arrays.asList(boxed);
                boxed[0] = 9;
                System.out.println(view);
                """, ["1\n[9, 2, 3]", "3\n[1, 2, 3]", "3\n[9, 2, 3]", "1\n[1, 2, 3]"], 0,
                    "An int[] becomes a single element of a List<int[]>. With Integer[] the list is a live view of the array."),
            predict("""
                Object[] objs = new String[2];
                objs[0] = "ok";
                System.out.println(objs[0]);
                objs[1] = 42;
                """, ["ok\nError: ArrayStoreException", "ok", "Error: CompileError", "ok\nError: ClassCastException"], 0,
                    "The array really holds Strings; the JVM checks the store and rejects an Integer."),
            predict("""
                int[] a = {10, 20, 30, 40};
                System.out.println(Arrays.binarySearch(a, 30) + " " + Arrays.binarySearch(a, 25));
                """, ["2 -3", "2 -1", "2 -2", "3 -3"], 0,
                    "25 would be inserted at index 2, so the result is -(2) - 1 = -3."),
            concept("After `int[][] grid = {{1, 2, 3}, {4}};`, what are `grid.length` and `grid[1].length`?", ["2 and 1", "4 and 1", "2 and 3", "2 and 4"], 0,
                    "grid holds two row references; the second row has one element."),
            review("An AI made a 3x3 board for a game. Setting one cell changes a whole column. Why?", """
                int[][] board = new int[3][];
                Arrays.fill(board, new int[3]);
                board[0][0] = 5;
                """, ["Line 2: every row is the same int[3] object, so board[1][0] is also 5",
                      "Line 1: must be new int[3][3] or it won't compile", "Line 3: rows are read-only", "Nothing is wrong"], 0,
                     "fill copies the one reference into every slot. Create a new row in a loop."),
            review("An AI wrote this to rank IPL team scores highest first. What happens?", """
                int[] scores = {182, 167, 201};
                Arrays.sort(scores, Collections.reverseOrder());
                """, ["Line 2 doesn't compile: comparators work only on object arrays like Integer[]",
                      "It sorts descending correctly", "It sorts ascending and ignores the comparator", "Line 1: arrays need new int[]"], 0,
                     "There's no Arrays.sort(int[], Comparator). Sort ascending and read backwards, or box into Integer[]."),
            scenario("You store every UPI transaction of the day (count unknown, can be millions) and later a fixed 8x8 chess board. Which pair of types fits?",
                     ["ArrayList for the transactions, int[8][8] for the board", "int[] for both", "ArrayList<Integer> for both",
                      "A 2D array for transactions, ArrayList for the board"], 0,
                     "Unknown, growing size calls for ArrayList; a fixed grid of primitives is what arrays are best at."),
            fill("Fill in the method so it prints `[1, 2, 3, 0, 0]`.", """
                int[] a = {1, 2, 3};
                int[] b = Arrays.____(a, 5);
                System.out.println(Arrays.toString(b));
                """, ["copyOf", "copyOfRange", "fill", "asList"], 0,
                 "copyOf makes a new array of the given length, padding with zeros. copyOfRange needs from and to, fill returns void, asList returns a List.",
                 expect="[1, 2, 3, 0, 0]"),
            order("Put the lines in order so it prints the top score, `102`.", [
                "int[] runs = {45, 102, 7, 88};",
                "int best = runs[0];",
                "for (int r : runs) best = Math.max(best, r);",
                "System.out.println(best);",
            ], "Start from the first element, keep the max while scanning, then print.", expect="102"),
        ],
        hook=hook(
            "An array is a train with a fixed number of coaches, all of one class, numbered from 0. You can change who sits in coach 3 instantly, but you can't add a coach; for that you need a new train (copyOf) or an ArrayList.",
            "Arrays are fixed-size and zero-indexed; print them with Arrays.toString.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html",
    ),
    # ------------------------------------------------------------------ wrappers
    topic(
        "java-basics-wrappers", "Wrapper classes, boxing and caching", "interview", 3, 5, 20,
        covers=[
            "Wrapper classes and autoboxing / unboxing",
            "The Integer cache from -128 to 127 and the == trap",
            "NullPointerException from unboxing null",
            "parseInt vs valueOf",
            "BigInteger and BigDecimal for exact numbers (scale, rounding, equals vs compareTo)",
            "Why money must not be a double",
        ],
        brief=md("""
            - Each primitive has a wrapper: `Integer`, `Long`, `Double`, `Character`, `Boolean`, ... Collections and generics need them: `List<Integer>`, never `List<int>`.
            - **Autoboxing** turns `int` into `Integer` for you; **unboxing** does the reverse.
            - `Integer.valueOf` (and so autoboxing) reuses cached objects for -128 to 127. So `Integer a = 127, b = 127;` gives `a == b` true, but with 128 it's false. Compare wrappers with `equals`.
            - Unboxing `null` throws `NullPointerException`: `int n = map.get("missing");`.
            - `Integer.parseInt("42")` returns an `int`; `Integer.valueOf("42")` returns an `Integer`. Both throw `NumberFormatException` on bad input.
            - `double` can't store 0.1 exactly: `0.1 + 0.2` prints `0.30000000000000004`. For money use `long` paise or `BigDecimal` built from a String.
            - `BigInteger` handles integers of any size.
            - **Trap:** `new BigDecimal("2.0").equals(new BigDecimal("2.00"))` is false. Use `compareTo`.
        """),
        deep=md("""
            ### Boxing and unboxing
            Primitives aren't objects, but generics and collections need objects, so each primitive has a wrapper class in `java.lang`. The compiler inserts the conversions:

            ```java
            List<Integer> scores = new ArrayList<>();
            scores.add(87);              // boxing: Integer.valueOf(87)
            int first = scores.get(0);   // unboxing: scores.get(0).intValue()
            ```

            Wrappers are immutable objects on the heap. A `List<Integer>` of a million values stores a million references to separate objects, several times the memory of an `int[]`, and boxing in a hot loop (`Long sum = 0L; sum += x;`) creates garbage on every step.

            ### The cache and the == trap
            `Integer.valueOf(int)` must return cached objects for -128 to 127 (the JLS requires this for boxing). `Byte`, `Short`, `Long` and `Character` (0 to 127) cache too; `Float` and `Double` don't.

            ```java
            Integer a = 127, b = 127;
            Integer c = 128, d = 128;
            System.out.println(a == b);       // true: same cached object
            System.out.println(c == d);       // false: two objects
            System.out.println(c.equals(d));  // true
            ```

            This is why code that compares user ids or prices with `==` works in tests with small numbers and fails in production. When one side is a primitive (`Integer x == int y`), the wrapper is unboxed and values are compared, which works, until `x` is null. The cache's upper bound can be raised with `-XX:AutoBoxCacheMax`, another reason never to rely on it. `equals` is also type-strict: `Long.valueOf(5).equals(5)` is false, because `5` boxes to an `Integer`.

            ### Unboxing null
            ```java
            Map<String, Integer> stock = new HashMap<>();
            int rice = stock.get("rice");     // get returns null -> NullPointerException
            int safe = stock.getOrDefault("rice", 0);
            ```

            The same happens with a ternary that mixes `int` and `Integer`, with `Integer` parameters passed to `int` ones, and with `Boolean` flags read from JSON.

            ### parseInt vs valueOf
            `Integer.parseInt(s)` returns a primitive `int`; `Integer.valueOf(s)` returns an `Integer` (from the cache when small). Both accept an optional sign (`"+42"`, `"-7"`), reject spaces (`" 42"` throws) and take a radix: `Integer.parseInt("ff", 16)` is 255. `Integer.MAX_VALUE`, `Integer.compare(a, b)`, `Integer.toBinaryString` and `Integer.bitCount` are also worth knowing. The constructors `new Integer(5)` are deprecated for removal.

            ### Why money must not be a double
            A `double` is binary floating point: it stores the nearest binary fraction, and 0.1 has no exact binary form. Errors appear on display and pile up across thousands of additions, and an audit that expects ₹1,00,000.00 to match to the paisa fails. Two safe choices:

            - Store **paise in a `long`**: ₹249.99 is `24999`. Fast and exact for adding and comparing.
            - Use **`BigDecimal`** when you need division, percentages (GST, interest) and explicit rounding rules.

            ```java
            BigDecimal price = new BigDecimal("249.99");   // from a String: exact
            BigDecimal gst = price.multiply(new BigDecimal("0.18"))
                                  .setScale(2, RoundingMode.HALF_UP);   // 45.00
            new BigDecimal(0.1);     // 0.1000000000000000055511151231257827021181583404541015625
            BigDecimal.valueOf(0.1); // 0.1  (goes through Double.toString)
            ```

            BigDecimal is an unscaled `BigInteger` plus a **scale** (digits after the point). `2.0` (scale 1) and `2.00` (scale 2) are equal by `compareTo` but not by `equals`, so they are two different keys in a `HashMap` or `HashSet`; call `stripTrailingZeros()` first or use a `TreeMap`. `divide` throws `ArithmeticException` when the result never terminates (10 / 3) unless you pass a scale and a `RoundingMode` or a `MathContext`.

            ### BigInteger
            For integers beyond `long`, such as factorials, cryptography or combinatorics mod a prime, use `BigInteger`: `BigInteger.TWO.pow(100)`, `a.multiply(b)`, `a.mod(m)`, `a.modPow(e, m)`. It's immutable, so always assign the result.

            Use it when: wrappers only where objects are required (collections, nullable fields); `long` paise or `BigDecimal` for every rupee; `BigInteger` when values can outgrow 64 bits.
        """),
        interview=[
            card("Why does `Integer a = 127, b = 127; a == b` give true but 128 gives false?",
                 "Autoboxing calls Integer.valueOf, which returns cached objects for -128 to 127. 128 creates two different objects, and == compares references. Always use equals for wrappers.",
                 twists=["`Integer x = 1000; int y = 1000;` Is `x == y` true?",
                         "Can the cache range change? What does that tell you about relying on it?"], trap=True),
            card("How can unboxing cause a NullPointerException?",
                 "When a null wrapper is converted to a primitive, for example `int n = map.get(key)` for a missing key, or a ternary mixing int and Integer. The compiler inserts intValue() on null.",
                 twists=["Which line throws: `Integer v = null; Integer w = v; int z = w;`?"]),
            card("Why shouldn't you use double for money?",
                 "double stores binary fractions, so values like 0.1 are approximations; errors show up in display and accumulate in sums. Use long in the smallest unit (paise) or BigDecimal created from Strings, with explicit rounding.",
                 twists=["Why is `new BigDecimal(0.1)` still wrong?"], trap=True),
            card("What's the difference between BigDecimal's equals and compareTo?",
                 "equals compares value and scale, so 2.0 and 2.00 differ; compareTo compares numeric value only and returns 0 for them. This matters for HashSet/HashMap keys versus TreeSet/TreeMap.",
                 twists=["A HashSet<BigDecimal> holds both 2.0 and 2.00. Is that a bug in HashSet?"], trap=True),
            card("parseInt or valueOf?",
                 "parseInt returns a primitive int; valueOf returns an Integer, using the cache for small values. Use parseInt when you need the number, valueOf when you need an object.",
                 twists=["Does `Integer.parseInt(\" 42\")` work?"]),
        ],
        checks=[
            predict("""
                Integer a = 127, b = 127;
                Integer c = 128, d = 128;
                System.out.println((a == b) + " " + (c == d) + " " + c.equals(d));
                """, ["true false true", "true true true", "false false true", "true false false"], 0,
                    "127 is cached, so a and b are one object; 128 boxes into two objects. equals compares values."),
            predict("""
                Map<String, Integer> stock = new HashMap<>();
                stock.put("atta", 5);
                System.out.println(stock.get("atta"));
                int rice = stock.get("rice");
                System.out.println(rice);
                """, ["5\nError: NullPointerException", "5\n0", "5\nnull", "Error: NullPointerException"], 0,
                    "get returns null for a missing key, and unboxing null into int throws."),
            predict("""
                System.out.println(0.1 + 0.2);
                System.out.println(new java.math.BigDecimal("0.1").add(new java.math.BigDecimal("0.2")));
                """, ["0.30000000000000004\n0.3", "0.3\n0.3", "0.30000000000000004\n0.30000000000000004", "0.3\n0.30"], 0,
                    "Binary doubles can't hold 0.1 exactly; BigDecimal built from Strings is exact decimal arithmetic."),
            predict("""
                System.out.println(new java.math.BigDecimal(0.1));
                System.out.println(java.math.BigDecimal.valueOf(0.1));
                """, ["0.1000000000000000055511151231257827021181583404541015625\n0.1", "0.1\n0.1",
                      "0.1\n0.1000000000000000055511151231257827021181583404541015625", "0.10\n0.1"], 0,
                    "The double constructor keeps the double's exact binary value; valueOf goes through Double.toString first."),
            predict("""
                var x = new java.math.BigDecimal("2.0");
                var y = new java.math.BigDecimal("2.00");
                System.out.println(x.equals(y) + " " + (x.compareTo(y) == 0));
                """, ["false true", "true true", "false false", "true false"], 0,
                    "equals also compares scale (1 vs 2); compareTo compares only the value."),
            predict("""
                System.out.println(Integer.parseInt("+42") + 1);
                System.out.println(Integer.parseInt(" 42"));
                """, ["43\nError: NumberFormatException", "43\n42", "+421\n42", "Error: NumberFormatException"], 0,
                    "A leading sign is allowed; a leading space is not. Strip input first."),
            concept("What does `Integer.parseInt(\"42\")` return, compared with `Integer.valueOf(\"42\")`?",
                    ["An int; valueOf returns an Integer (possibly cached)", "Both return Integer", "An Integer; valueOf returns an int",
                     "A long; valueOf returns an int"], 0,
                    "parseInt gives the primitive. valueOf boxes it, going through the -128..127 cache."),
            review("An AI wrote GST billing for a kirana POS. What's the real problem?", """
                double price = 249.99;
                double gst = price * 0.18;
                double total = price + gst;
                System.out.println("Total: " + total);
                """, ["double can't represent these amounts exactly; use BigDecimal (or long paise) with explicit rounding",
                      "Line 2: GST should be 0.18f", "Line 4: println can't print doubles", "Nothing is wrong"], 0,
                     "It prints a long binary approximation and totals drift over many bills. BigDecimal with setScale(2, HALF_UP) gives exact paise."),
            review("An AI wrote this to find duplicate customer ids. It misses duplicates above 127. Why?", """
                List<Integer> ids = loadIds();
                for (int i = 0; i < ids.size(); i++)
                    for (int j = i + 1; j < ids.size(); j++)
                        if (ids.get(i) == ids.get(j)) System.out.println("dup " + ids.get(i));
                """, ["Line 4: == compares Integer references; only -128..127 are cached. Use equals",
                      "Line 3: j should start at 0", "Line 1: List can't hold Integer", "Nothing is wrong"], 0,
                     "Both sides are Integer objects, so no unboxing happens. A HashSet would also make it O(n)."),
            scenario("Three friends split a ₹100 bill with `new BigDecimal(\"100\").divide(new BigDecimal(\"3\"))`. What happens, and what's the fix?",
                     ["ArithmeticException (non-terminating decimal); pass a scale and RoundingMode, e.g. divide(x, 2, RoundingMode.HALF_UP)",
                      "It returns 33.333... forever and hangs", "It returns 33 because BigDecimal is an integer type",
                      "It returns 33.33 automatically"], 0,
                     "BigDecimal refuses to guess a precision for an endless decimal. You must choose the scale and rounding."),
            fill("Fill in the rounding mode so it prints `33.34`.", """
                var share = new java.math.BigDecimal("100")
                        .divide(new java.math.BigDecimal("3"), 2, java.math.RoundingMode.____);
                System.out.println(share);
                """, ["CEILING", "HALF_UP", "DOWN", "FLOOR"], 0,
                 "33.333... rounded toward positive infinity is 33.34; the others give 33.33.", expect="33.34"),
            order("Put the lines in order so it prints 25!, `15511210043330985984000000`.", [
                "java.math.BigInteger f = java.math.BigInteger.ONE;",
                "for (int i = 2; i <= 25; i++) {",
                "    f = f.multiply(java.math.BigInteger.valueOf(i));",
                "}",
                "System.out.println(f);",
            ], "25! is far beyond long. BigInteger is immutable, so assign each product back to f.",
                  expect="15511210043330985984000000"),
        ],
        hook=hook(
            "The Integer cache is a stack of pre-printed token numbers from -128 to 127 at a hospital counter: ask for 42 twice and you get the very same token. Ask for 128 and the clerk prints a fresh one each time, so == says they're different.",
            "Compare wrappers with equals; == only works by luck inside -128..127.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html",
    ),
    # ------------------------------------------------------------------ chars
    topic(
        "java-basics-chars", "char, Unicode and code points", "interview", 2, 4, 18,
        covers=[
            "char is a 16-bit UTF-16 code unit, not a character",
            "Surrogate pairs and emoji",
            "codePointAt, codePointCount and codePoints()",
            "Character methods: isDigit, isLetter, getNumericValue, toUpperCase (and that they accept non-ASCII digits)",
            "char arithmetic: 'a' + 1 is an int",
            "String.length() vs number of code points vs what a reader sees",
        ],
        brief=md("""
            - A `char` is an unsigned 16-bit number (0 to 65535): one **UTF-16 code unit**, not always one character.
            - Characters above U+FFFF, like most emoji, take **two** chars, a **surrogate pair**: `"😀".length()` is 2.
            - `length()` counts chars. `codePointCount(0, s.length())` counts Unicode code points; `s.codePoints()` streams them.
            - `codePointAt(i)` reads a whole code point starting at index `i`; `Character.charCount(cp)` says whether it used 1 or 2 chars.
            - `char` arithmetic gives `int`: `'a' + 1` is `98`; `(char) ('a' + 1)` is `'b'`. `c - '0'` turns `'7'` into `7`.
            - `Character.isDigit`, `isLetter`, `isWhitespace` follow Unicode: `isDigit('०')` (Devanagari zero) is `true`.
            - **Trap:** `"" + 'a' + 'b'` is `"ab"`, but `'a' + 'b'` is `195`.
        """),
        deep=md(r"""
            ### What a char really is
            Java chose 16-bit `char` in 1996, when Unicode fitted in 65,536 values. Unicode later grew past that, so today a `String` is a sequence of **UTF-16 code units**. Characters in the Basic Multilingual Plane (Latin, Devanagari, Tamil, Chinese, most symbols) use one unit; the rest, U+10000 and above (most emoji, some rare scripts, maths letters), use two: a **high surrogate** (U+D800 to U+DBFF) followed by a **low surrogate** (U+DC00 to U+DFFF).

            ```java
            String s = "Hi😀";
            System.out.println(s.length());                       // 4
            System.out.println(s.codePointCount(0, s.length()));  // 3
            System.out.println(Integer.toHexString(s.codePointAt(2))); // 1f600
            System.out.println((int) s.charAt(2));                // 55357 (0xD83D), half a smiley
            ```

            `charAt(2)` returns just the high surrogate, which is meaningless alone. Indexes in `substring`, `charAt` and `length` are all in code units.

            ### Working with code points
            ```java
            String msg = "Paid ₹500 😀";
            msg.codePoints().forEach(cp ->
                System.out.print(Character.charCount(cp)));     // 11111111112
            String back = new String(Character.toChars(0x1F600)); // "😀"
            ```

            - `codePoints()` gives an `IntStream` of whole code points, the safe way to iterate.
            - `Character.toChars(cp)` and `new StringBuilder().appendCodePoint(cp)` turn one back into text.
            - `StringBuilder.reverse()` keeps surrogate pairs together; a hand-written loop that reverses chars splits them into garbage.
            - `offsetByCodePoints(index, n)` moves `n` code points along, for cutting text safely.

            Even code points aren't what a reader sees. "नमस्ते" is 6 code points (consonants, a virama, a vowel sign) but a reader sees fewer letters, and a family emoji is several code points joined by zero-width joiners. Those visible units are **grapheme clusters**; find them with `java.text.BreakIterator.getCharacterInstance()` or the regex `\X`. For a character limit shown to users (an SMS, a bio, a UPI note), count graphemes or at least code points, never `length()`.

            ### char arithmetic
            A `char` is a number, promoted to `int` in arithmetic:

            ```java
            char c = 'A';
            System.out.println(c + 2);           // 67
            System.out.println((char) (c + 2));  // C
            c += 2;                              // compound assignment casts back: 'C'
            int digit = '7' - '0';               // 7
            int[] freq = new int[26];
            for (char ch : "banana".toCharArray()) freq[ch - 'a']++;
            ```

            `ch - 'a'` as an array index is the standard trick for lowercase-letter counting in coding rounds. Remember the precedence of string concatenation: `"" + 'a' + 'b'` builds `"ab"` left to right, while `'a' + 'b'` adds 97 and 98.

            ### Character methods
            `Character.isDigit`, `isLetter`, `isLetterOrDigit`, `isWhitespace`, `isUpperCase`, `toUpperCase` and `getNumericValue` all follow Unicode, not ASCII. That cuts both ways: `isDigit('०')` is true, and `Integer.parseInt("१२३")` returns 123. If a PIN or OTP must be ASCII digits only, check `c >= '0' && c <= '9'`. `getNumericValue('a')` is 10 (it reads hex-style letters), so it's not a "letter to number" function for validation. Each of these has an `int codePoint` overload; use it for text that may contain emoji, since `isLetter` on half a surrogate pair is always false.

            ### Encoding is a separate question
            UTF-16 is how a `String` holds text in memory. Bytes on disk or the network are usually UTF-8. Convert explicitly with `s.getBytes(StandardCharsets.UTF_8)` and `new String(bytes, StandardCharsets.UTF_8)`. Since Java 18, UTF-8 is the default charset, but naming it keeps code correct on older JVMs.

            Use it when: any user-facing text (names, chat messages, Hindi or Tamil content, emoji). For ASCII-only coding problems, `char` arithmetic and `int[26]` counting are all you need.
        """),
        interview=[
            card("Is a Java char always one character?",
                 "No. A char is one UTF-16 code unit. Characters above U+FFFF, like most emoji, are stored as two chars (a surrogate pair), so length() overcounts them.",
                 twists=["What does `\"😀\".length()` return, and how do you get 1?",
                         "What does `\"😀\".charAt(0)` hold?"], trap=True),
            card("How do you count the characters a user typed, including emoji?",
                 "codePointCount(0, s.length()) or codePoints().count() counts code points. For what a reader sees (combined emoji, Indic conjuncts) use BreakIterator.getCharacterInstance() to count grapheme clusters.",
                 twists=["Why is codePointCount still not enough for a family emoji?"]),
            card("What does `'a' + 'b'` evaluate to?",
                 "The int 195: both chars are promoted to int (97 + 98). `\"\" + 'a' + 'b'` gives \"ab\" because concatenation starts from a String.",
                 twists=["What prints: `System.out.println('a' + 1 + \"b\");`?"], trap=True),
            card("How do you convert the char '7' to the int 7?",
                 "`c - '0'`, which works because digit chars are consecutive; or Character.getNumericValue(c) / Character.digit(c, 10). Assigning `int d = c;` gives 55, the char code.",
                 twists=["Does `Character.isDigit` accept only 0-9?"]),
            card("Why does reversing a string char by char break emoji?",
                 "It swaps the order of the two surrogates, producing a low surrogate before a high one, which is invalid. StringBuilder.reverse() treats surrogate pairs as units, or reverse by code points.",
                 twists=["Is StringBuilder.reverse() safe for Hindi text with vowel signs?"]),
        ],
        checks=[
            predict("""
                String s = "Hi😀";
                System.out.println(s.length() + " " + s.codePointCount(0, s.length()));
                """, ["4 3", "3 3", "4 4", "6 3"], 0,
                    "The emoji is one code point stored as two chars."),
            predict("""
                char c = 'A';
                c += 2;
                System.out.println(c);
                System.out.println('A' + 2);
                System.out.println((char) ('A' + 2));
                """, ["C\n67\nC", "C\nC\nC", "67\n67\nC", "C\n67\n67"], 0,
                    "Compound assignment casts back to char; plain + promotes to int; a cast turns 67 back into 'C'."),
            predict("""
                System.out.println('a' + 'b');
                System.out.println("" + 'a' + 'b');
                """, ["195\nab", "ab\nab", "195\n195", "ab\n195"], 0,
                    "Two chars add as ints. Starting from a String makes + concatenate left to right."),
            predict("""
                System.out.println(Character.isDigit('०') + " " + Integer.parseInt("१२३"));
                """, ["true 123", "false 123", "true\nError: NumberFormatException", "Error: NumberFormatException"], 0,
                    "Character and Integer parsing understand Unicode decimal digits, including Devanagari."),
            predict("""
                String e = "😀";
                System.out.println(Character.isHighSurrogate(e.charAt(0)) + " "
                        + Integer.toHexString(e.codePointAt(0)) + " " + Character.charCount(e.codePointAt(0)));
                """, ["true 1f600 2", "false 1f600 1", "true d83d 2", "true 1f600 1"], 0,
                    "charAt(0) is the high surrogate; codePointAt reads the whole pair as U+1F600, which needs two chars."),
            predict("""
                String s = "ab😀";
                String manual = "";
                for (int i = s.length() - 1; i >= 0; i--) manual += s.charAt(i);
                System.out.println(new StringBuilder(s).reverse().toString().equals("😀ba") + " " + manual.equals("😀ba"));
                """, ["true false", "true true", "false false", "false true"], 0,
                    "StringBuilder.reverse keeps surrogate pairs together; reversing chars puts the low surrogate first."),
            concept("What is the range of a Java `char`?", ["0 to 65535 (unsigned 16-bit)", "-128 to 127", "-32768 to 32767", "0 to 1,114,111 (every code point)"], 0,
                    "char is the only unsigned integral type; it can't hold code points above U+FFFF on its own."),
            review("An AI shortens display names to 10 characters for a leaderboard. Some names show a broken symbol at the end. Why?", """
                static String shortName(String name) {
                    if (name.length() <= 10) return name;
                    return name.substring(0, 10);
                }
                """, ["Line 3: index 10 can fall between the two halves of an emoji, leaving a lone surrogate",
                      "Line 2: should be < 10", "substring copies too much memory", "Nothing is wrong"], 0,
                     "Cut by code points, e.g. name.substring(0, name.offsetByCodePoints(0, 10)), or by graphemes for Indic text."),
            review("An AI sums the digits of an OTP string. For \"123\" it prints 150. What's wrong?", """
                int sum = 0;
                for (char c : otp.toCharArray()) {
                    int d = c;
                    sum += d;
                }
                """, ["Line 3: assigning a char to int gives its code (49 for '1'); use c - '0'",
                      "Line 2: toCharArray skips the first digit", "Line 4: sum must be long", "Nothing is wrong"], 0,
                     "'1', '2', '3' are 49, 50, 51, which add to 150. Subtract '0' to get the digit value."),
            scenario("A chat app limits messages to 200 characters and counts with `msg.length()`. Users typing emoji hit the limit early. What should it count?",
                     ["Grapheme clusters (BreakIterator), or at least code points, not UTF-16 chars", "Bytes in UTF-8",
                      "Words split on spaces", "length() is already correct"], 0,
                     "length() counts each emoji as 2 or more. Code points fix single emoji; graphemes also handle joined emoji and Indic conjuncts."),
            fill("Fill in the operator so it prints `z`.", """
                System.out.println((char) ('a' ____ 25));
                """, ["+", "-", "*", "%"], 0, "'a' is 97; 97 + 25 = 122, which is 'z'.", expect="z"),
            order("Put the lines in order so it prints how many a's and n's \"banana\" has, `3 2`.", [
                "String s = \"banana\";",
                "int[] freq = new int[26];",
                "for (char c : s.toCharArray()) freq[c - 'a']++;",
                "System.out.println(freq['a' - 'a'] + \" \" + freq['n' - 'a']);",
            ], "c - 'a' maps a..z to 0..25, so one int[26] counts every letter.", expect="3 2"),
        ],
        hook=hook(
            "A Java char is a single train ticket, and most passengers need one. An emoji is a family travelling on two tickets stapled together: tear them apart and neither ticket means anything.",
            "length() counts chars; emoji need two; count code points for people.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Character.html",
    ),
    # ------------------------------------------------------------------ keywords
    topic(
        "java-basics-keywords", "static, final and other keywords in depth", "interview", 3, 5, 22,
        covers=[
            "static fields, methods, initializer blocks and nested classes; static methods are hidden, not overridden",
            "Initialization order: static blocks once, then instance blocks and constructors per object",
            "final variables, parameters, methods and classes; a final reference is not an immutable object",
            "Effectively final, and why lambdas and inner classes need it",
            "transient, volatile and synchronized at a glance",
            "this and super, including this(...) and super(...) in constructors",
            "instanceof and the pattern form (Java 16)",
            "Reserved and contextual keywords: goto, const, var, record, sealed, yield",
        ],
        brief=md("""
            - `static` members belong to the class, shared by all objects: `Counter.total`. Static methods have no `this` and are **hidden**, not overridden.
            - A `static { }` block runs once when the class is first used; instance blocks and constructors run for every `new`.
            - `final` variable: assigned once. `final` method: can't be overridden. `final` class: can't be extended (`String`).
            - A `final` reference can't point elsewhere, but the object can still change: `final List<String> cart` still allows `cart.add`.
            - Lambdas and inner classes may only use local variables that are **effectively final** (never reassigned).
            - `transient` skips a field in Java serialization; `volatile` makes writes visible across threads (no atomicity); `synchronized` locks.
            - `this` is the current object; `super` reaches the parent's version. `this(...)`/`super(...)` call another constructor.
            - `if (o instanceof String s)` tests and binds in one step.
            - **Trap:** fields aren't polymorphic: with `Parent p = new Child()`, `p.field` reads the Parent's field.
        """),
        deep=md("""
            ### static
            A static field exists once per class, not once per object, so every instance reads and writes the same value:

            ```java
            class Ticket {
                static int issued = 0;      // shared
                final int no;               // per object
                Ticket() { no = ++issued; }
            }
            ```

            Static methods are called on the class (`Math.max`), have no `this`, and can only use static members directly. A subclass can declare a static method with the same signature; that **hides** the parent's method instead of overriding it, so the call is chosen by the variable's declared type at compile time, not the object's real type. A **static nested class** is just a class scoped inside another; unlike an inner class it doesn't hold a reference to an outer object, which is why `static class Node` is the default choice for linked-list and tree nodes.

            ### Initialization order
            When a class is first actively used (an object created, a static method called, a non-constant static field read), the JVM runs its static field initialisers and `static { }` blocks once, top to bottom. Then for each `new`: the parent's part is built first, then this class's field initialisers and instance `{ }` blocks in textual order, then the constructor body.

            ```java
            public class Main {
                static { System.out.println("static"); }
                { System.out.println("instance"); }
                Main() { System.out.println("ctor"); }
                public static void main(String[] args) {
                    System.out.println("main");
                    new Main(); new Main();
                }
            }
            // static, main, instance, ctor, instance, ctor
            ```

            ### final
            - **Variable:** assigned exactly once. A `final` field must be assigned by the end of every constructor (a "blank final"). `static final` with a constant value is a compile-time constant, inlined into other classes, so changing it requires recompiling them.
            - **Parameter:** can't be reassigned inside the method.
            - **Method:** can't be overridden. **Class:** can't be extended; `String`, `Integer` and records are final.

            `final` fixes the reference, not the object. `final int[] SEATS = new int[3]; SEATS[0] = 72;` is legal. For a constant list, use `List.of(...)`, which is unmodifiable.

            ### Effectively final
            A local variable that is never reassigned after initialisation is **effectively final**, even without the keyword. Lambdas, anonymous classes and local classes can capture only such variables, because they copy the value; if the variable could change later, the copy and the original would disagree. The usual workaround for a counter is an `AtomicInteger`, an `int[1]` holder, or better, a stream that returns the result.

            ### transient, volatile, synchronized
            - `transient` fields are skipped by `ObjectOutputStream` serialization and come back as defaults: use it for passwords, caches and derived values.
            - `volatile` guarantees that a write by one thread is visible to later reads by others and that it isn't reordered around. It does not make `count++` atomic.
            - `synchronized` on a method or block gives mutual exclusion on a lock plus visibility. All three are covered properly in the concurrency stage.

            ### this and super
            `this.name = name` separates a field from a parameter with the same name. `this(...)` calls another constructor of the same class, and `super(...)` a parent constructor; either must be the first statement (Java 25 relaxes this for statements that don't use `this`). `super.method()` calls the parent's version of an overridden method; `super.field` reads a parent field hidden by a child field of the same name. Fields are resolved by the declared type, so `Parent p = new Child(); p.type` reads `Parent.type` while `p.describe()` runs `Child.describe()`.

            ### instanceof with patterns
            ```java
            if (payment instanceof UpiPayment upi && upi.vpa().endsWith("@okbank")) {
                System.out.println(upi.vpa());
            }
            if (!(o instanceof String s)) return;
            System.out.println(s.length());        // s is in scope here
            ```

            The binding exists only where the test is known to be true. `null instanceof Anything` is always false, so no null check is needed first.

            ### Reserved words worth knowing
            `goto` and `const` are reserved but unused. `var`, `record`, `sealed`, `permits`, `yield` and `when` are contextual: special only in certain positions, so `int var = 3;` still compiles. `strictfp` has done nothing since Java 17, when all floating point became strict.

            Use it when: `static` for shared state and stateless helpers, `final` on every field you can, pattern `instanceof` instead of test-then-cast.
        """),
        interview=[
            card("Can you override a static method?",
                 "No. A subclass static method with the same signature hides the parent's one. Which runs is decided by the reference's declared type at compile time, not the object's type.",
                 twists=["`Parent p = new Child(); p.staticMethod();` Whose version runs?"], trap=True),
            card("What does final mean on a variable, a method and a class?",
                 "Variable: assigned once. Method: can't be overridden. Class: can't be subclassed. For a reference, final fixes which object it points to, not the object's contents.",
                 twists=["`final List<String> list = new ArrayList<>(); list.add(\"x\");` Does it compile?",
                         "Can a final field be assigned in a constructor?"], trap=True),
            card("Why must variables used in a lambda be effectively final?",
                 "The lambda captures a copy of the value, and it may run later or on another thread. Allowing reassignment would make the copy and the variable disagree, so Java forbids it.",
                 twists=["How would you count matches inside forEach, then? Give two ways."]),
            card("In what order do static blocks, instance blocks and constructors run?",
                 "Static initialisers and blocks run once when the class is initialised, in textual order. For each object: parent construction first, then field initialisers and instance blocks in textual order, then the constructor body.",
                 twists=["A static block prints, and main creates two objects. How many times does it print?"]),
            card("What's the difference between volatile and synchronized?",
                 "volatile gives visibility and ordering for a single variable but no atomicity. synchronized gives mutual exclusion over a block plus visibility, so compound actions like count++ are safe.",
                 twists=["Is `volatile int count; count++;` thread-safe?"], trap=True),
            card("What does `if (o instanceof String s)` do?",
                 "It tests the type and, if true, binds o cast to String as s, scoped to where the test is known to hold. null never matches.",
                 twists=["Is s in scope after `if (!(o instanceof String s)) return;`?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    static int created = 0;
                    int id;
                    Main() {
                        created++;
                        id = created;
                    }
                    public static void main(String[] args) {
                        Main x = new Main(), y = new Main(), z = new Main();
                        System.out.println(x.id + " " + z.id + " " + Main.created + " " + x.created);
                    }
                }
                """, ["1 3 3 3", "1 3 3 1", "1 1 3 1", "3 3 3 3"], 0,
                    "created is shared, so every reference to it sees 3; each id was copied at construction time."),
            predict("""
                public class Main {
                    static { System.out.println("static"); }
                    { System.out.println("instance"); }
                    Main() { System.out.println("ctor"); }
                    public static void main(String[] args) {
                        System.out.println("main");
                        new Main();
                        new Main();
                    }
                }
                """, ["static\nmain\ninstance\nctor\ninstance\nctor", "main\nstatic\ninstance\nctor\ninstance\nctor",
                      "static\nmain\ninstance\nctor\nstatic\ninstance\nctor", "static\ninstance\nctor\nmain\ninstance\nctor"], 0,
                    "The static block runs once before main; each new runs the instance block and then the constructor."),
            predict("""
                int count = 0;
                Runnable r = () -> System.out.println(count);
                count++;
                r.run();
                """, ["Error: CompileError", "0", "1", "Error: IllegalStateException"], 0,
                    "count is reassigned, so it isn't effectively final and the lambda can't capture it."),
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        System.out.println(new Salary().describe());
                        Account a = new Salary();
                        System.out.println(a.type + " " + a.describe());
                    }
                }
                class Account {
                    String type = "savings";
                    String describe() { return "Account"; }
                }
                class Salary extends Account {
                    String type = "salary";
                    @Override
                    String describe() { return "Salary/" + super.describe() + "/" + super.type + "/" + this.type; }
                }
                """, ["Salary/Account/savings/salary\nsavings Salary/Account/savings/salary",
                      "Salary/Account/savings/salary\nsalary Salary/Account/savings/salary",
                      "Salary/Account/salary/salary\nsavings Account",
                      "Salary/Account/savings/salary\nsavings Account"], 0,
                    "Methods are dispatched on the object's class; fields are looked up by the declared type, so a.type is Account's field."),
            predict("""
                public class Main {
                    public static void main(String[] args) {
                        Parent p = new Child();
                        System.out.println(p.who() + " " + p.name() + " " + Child.who());
                    }
                }
                class Parent {
                    static String who() { return "Parent"; }
                    String name() { return "P"; }
                }
                class Child extends Parent {
                    static String who() { return "Child"; }
                    @Override
                    String name() { return "C"; }
                }
                """, ["Parent C Child", "Child C Child", "Parent P Child", "Error: CompileError"], 0,
                    "The static who() is hidden, so p.who() uses p's declared type, Parent. The instance method name() is overridden."),
            predict("""
                Object o = "UPI-1234";
                if (o instanceof String s && s.startsWith("UPI")) System.out.println(s.length());
                Object n = null;
                System.out.println(n instanceof String);
                """, ["8\nfalse", "8\nError: NullPointerException", "Error: CompileError", "8\ntrue"], 0,
                    "The pattern binds s when the test succeeds; null instanceof anything is false."),
            concept("Given `final List<String> cart = new ArrayList<>();`, which line compiles?",
                    ["cart.add(\"atta\");", "cart = new ArrayList<>();", "cart = null;", "final cart.clear();"], 0,
                    "final stops reassignment of the reference; the list itself is still mutable."),
            review("An AI wrote this worker. Sometimes `stop()` is called from another thread and the worker never stops. Why?", """
                class Worker implements Runnable {
                    private boolean running = true;
                    public void stop() { running = false; }
                    public void run() {
                        while (running) { process(); }
                    }
                }
                """, ["Line 2: without volatile, the worker thread may never see the write and can loop forever",
                      "Line 3: stop() must be static", "Line 5: while loops can't read fields", "Nothing is wrong"], 0,
                     "Without volatile (or synchronization) there's no visibility guarantee, and the JIT may hoist the read out of the loop."),
            review("An AI wrote per-tenant config. Two tenants end up with the same environment. Why?", """
                class Config {
                    static String env;
                    Config(String env) { Config.env = env; }
                    String env() { return env; }
                }
                Config a = new Config("prod"), b = new Config("staging");
                """, ["Line 2: a static field is shared by all instances, so b overwrote a's value; make it an instance field",
                      "Line 3: constructors can't assign fields", "Line 4: methods can't share a field's name", "Nothing is wrong"], 0,
                     "a.env() now returns \"staging\". Per-object state needs a non-static (ideally final) field."),
            scenario("A `User` class is serialized to a session store with ObjectOutputStream. It has a `password` field and a `cachedAvatar` image. What do you mark, and what comes back after reading?",
                     ["Mark both transient; they come back as null and must be reloaded", "Mark them volatile; they're encrypted",
                      "Mark them final; final fields are skipped", "Mark them static; they're restored from the class"], 0,
                     "transient fields are skipped by Java serialization and get default values when read back."),
            fill("Fill in the pattern so it prints `42`.", """
                Object o = 21;
                if (o instanceof Integer ____ && n > 10) System.out.println(n * 2);
                """, ["n", "(n)", "as n", ": n"], 0, "The pattern form is `instanceof Type name`.", expect="42"),
            order("Put the lines in order so the program prints `75`.", [
                "public class Main {",
                "    static final int[] SEATS = new int[3];",
                "    static { SEATS[0] = 72; }",
                "    public static void main(String[] args) { System.out.println(SEATS[0] + SEATS.length); }",
                "}",
            ], "The final array reference can't change, but its contents can; the static block fills slot 0 before main runs.", expect="75"),
        ],
        hook=hook(
            "A static field is the notice board in a hostel corridor: every room reads the same board. final on a reference is gluing your room's name plate to one door: you can't move to another room, but you can still rearrange the furniture inside.",
            "static is shared per class; final fixes the reference, not the object.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-8.html",
    ),
]

MEDIA = {
    "java-basics-methods": [
        diagram(
            "Pass-by-value with a reference",
            "change(arr, n) copies both values. The copy of the reference points at the same array, so a[0] = 99 is visible to main. "
            "a = new int[]{-1} only re-points the method's copy, and x = 99 changes only the method's copy of n.",
            [
                box("arr", "arr", 0, 0, "main's variable", "name"),
                box("n", "n = 1", 0, 1, "main's int", "name"),
                box("obj", "int[] {99, 2}", 2, 0, "one shared array", "object"),
                box("a", "a", 4, 0, "change's copy", "name"),
                box("x", "x = 99", 4, 1, "change's copy of n", "name"),
                box("neww", "int[] {-1}", 4, 2, "new array, then lost", "muted"),
            ],
            [
                arrow("arr", "obj"), arrow("a", "obj", "copied reference"),
                arrow("a", "neww", "after a = new ...", True), arrow("n", "x", "value copied", True),
            ],
        ),
    ],
    "java-basics-strings": [
        diagram(
            "Literals, new String and intern()",
            "Both literals point to one pooled object. new String makes a separate heap object with the same characters. "
            "intern() hands back the pooled one, so a == d is true while a == c is false.",
            [
                box("a", "a = \"irctc\"", 0, 0, None, "name"),
                box("b", "b = \"irctc\"", 0, 1, None, "name"),
                box("d", "d = c.intern()", 0, 2, None, "name"),
                box("c", "c = new String(...)", 0, 3, None, "name"),
                box("pool", "\"irctc\"", 2, 1, "string pool", "object"),
                box("heap", "\"irctc\"", 2, 3, "separate heap object", "muted"),
            ],
            [
                arrow("a", "pool"), arrow("b", "pool"), arrow("d", "pool"), arrow("c", "heap"),
                arrow("heap", "pool", "intern()", True),
            ],
        ),
    ],
    "java-basics-arrays": [
        diagram(
            "A jagged 2D array",
            "tri is a reference to an array of row references. Each row is its own int[] with its own length, "
            "which is why rows can differ and why Arrays.fill(tri, row) would make every slot share one row.",
            [
                box("tri", "tri", 0, 1, "int[][] variable", "name"),
                box("outer", "outer array", 1, 1, "4 row references", "object"),
                box("r0", "[1]", 3, 0, "tri[0].length = 1", "plain"),
                box("r1", "[1, 1]", 3, 1, "tri[1].length = 2", "plain"),
                box("r2", "[1, 2, 1]", 3, 2, "tri[2].length = 3", "plain"),
                box("r3", "[1, 3, 3, 1]", 3, 3, "tri[3].length = 4", "accent"),
            ],
            [
                arrow("tri", "outer"), arrow("outer", "r0", "[0]"), arrow("outer", "r1", "[1]"),
                arrow("outer", "r2", "[2]"), arrow("outer", "r3", "[3]"),
            ],
        ),
    ],
    "java-basics-chars": [
        diagram(
            "\"Hi😀\" in UTF-16",
            "The string holds four chars. H and i are one code unit each; the emoji U+1F600 is a surrogate pair, "
            "so length() is 4 while codePointCount is 3.",
            [
                box("s", "\"Hi😀\"", 0, 0, "length() = 4", "name"),
                box("h", "'H'", 1, 1, "index 0", "plain"),
                box("i", "'i'", 2, 1, "index 1", "plain"),
                box("hi", "\\uD83D", 3, 1, "high surrogate, index 2", "object"),
                box("lo", "\\uDE00", 4, 1, "low surrogate, index 3", "object"),
                box("cp", "U+1F600", 4, 2, "one code point", "accent"),
            ],
            [
                arrow("s", "h"), arrow("s", "i"), arrow("s", "hi"), arrow("s", "lo"),
                arrow("hi", "cp", None, True), arrow("lo", "cp"),
            ],
        ),
    ],
    "java-basics-keywords": [
        diagram(
            "Initialization order",
            "The class is initialised once, on first use: static initialisers and static blocks run top to bottom. "
            "Every new then builds the parent part, runs field initialisers and instance blocks, and finally the constructor body.",
            [
                box("load", "first use of class", 0, 0, "new, static call, field", "muted"),
                box("st", "static init", 1, 0, "fields + static {} once", "accent"),
                box("new", "new Main()", 0, 2, "every object", "name"),
                box("sup", "super(...)", 1, 2, "parent part first", "plain"),
                box("inst", "instance init", 2, 2, "fields + {} in order", "plain"),
                box("ctor", "constructor body", 3, 2, "last", "object"),
            ],
            [
                arrow("load", "st"), arrow("st", "new", None, True), arrow("new", "sup"),
                arrow("sup", "inst"), arrow("inst", "ctor"),
            ],
        ),
    ],
}
