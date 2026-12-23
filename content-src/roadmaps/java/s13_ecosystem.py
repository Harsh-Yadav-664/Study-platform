from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 13,
    "id": "java-eco",
    "title": "The Java ecosystem",
    "goal": "Build, test and ship Java the way teams do, including the Spring basics interviews expect.",
}

TOPICS = [
    topic(
        "java-eco-build", "Maven and Gradle", "core", 3, 4, 20,
        covers=[
            "Project layout: src/main/java, src/test/java, resources, pom.xml or build.gradle, target/ or build/",
            "Dependencies and coordinates (groupId:artifactId:version) and scopes: compile, provided, runtime, test, import",
            "The build lifecycle: validate, compile, test, package, verify, install, deploy (and clean)",
            "Multi-module projects: a parent with modules, dependencyManagement and BOMs",
            "Dependency conflicts: nearest-wins (Maven) vs highest-wins (Gradle), dependency:tree, exclusions, pinning",
            "Building a runnable jar: Main-Class manifest, fat/uber jars (Shade, Spring Boot repackage)",
            "Wrappers (mvnw, gradlew) and SNAPSHOT vs release versions",
        ],
        brief=md("""
            - Both tools use the same layout: `src/main/java`, `src/main/resources`, `src/test/java`. Maven reads `pom.xml` and writes to `target/`; Gradle reads `build.gradle(.kts)` and writes to `build/`.
            - A dependency is named by coordinates `groupId:artifactId:version`, downloaded from Maven Central into `~/.m2` (or Gradle's cache).
            - Maven scopes: `compile` (default), `provided` (the server supplies it), `runtime` (JDBC driver), `test` (JUnit). Gradle: `implementation`, `compileOnly`, `runtimeOnly`, `testImplementation`.
            - Maven lifecycle: `validate → compile → test → package → verify → install → deploy`. Running a phase runs every phase before it.
            - Conflicts: Maven picks the version **nearest** the root of the tree; Gradle picks the **highest**. Inspect with `mvn dependency:tree`.
            - A plain jar has no dependencies inside. Ship a fat jar (Shade plugin) or a Spring Boot jar for `java -jar`.
            - Commit the wrapper (`mvnw`, `gradlew`) so everyone builds with the same tool version.
            - **Trap:** `NoSuchMethodError` at run time with a clean compile usually means two versions of one library collided.
        """),
        deep=md("""
            ### The layout every Java build tool expects
            ```text
            upi-ledger/
              pom.xml                 (or build.gradle.kts + settings.gradle.kts)
              src/main/java/...       production code
              src/main/resources/     application.yml, SQL, templates
              src/test/java/...       tests (never shipped)
              target/                 Maven output (Gradle: build/)
            ```
            Follow it and the tools need almost no configuration. This "convention over configuration" idea came from Maven (2004) and Gradle (2012) kept it.

            ### Dependencies and scopes
            ```xml
            <dependency>
              <groupId>org.postgresql</groupId>
              <artifactId>postgresql</artifactId>
              <version>42.7.4</version>
              <scope>runtime</scope>
            </dependency>
            ```
            | Maven scope | On compile classpath | On test classpath | In the final app | Gradle equivalent |
            |---|---|---|---|---|
            | `compile` | yes | yes | yes | `implementation` (or `api` in a library) |
            | `provided` | yes | yes | no, the server has it | `compileOnly` |
            | `runtime` | no | yes | yes | `runtimeOnly` |
            | `test` | no | yes | no | `testImplementation` |

            `import` is special: it only appears inside `<dependencyManagement>` and pulls in a **BOM** (bill of materials), a list of versions that work together, such as `spring-boot-dependencies`. Gradle's `implementation` vs `api` matters for libraries: `api` leaks the dependency to your users' compile classpath, `implementation` keeps it private and speeds up rebuilds.

            Dependencies are **transitive**: add Spring Web and you also get Jackson, Tomcat and logging. That is convenient and the source of most build pain.

            ### The lifecycle
            Maven's default lifecycle is an ordered list of phases; plugins attach goals to them (the compiler plugin to `compile`, Surefire to `test`, the jar plugin to `package`). `mvn package` runs validate, compile, test and package. `mvn clean install` first deletes `target/` (the separate `clean` lifecycle), builds, and copies the jar into your local `~/.m2` so other local projects can use it. `deploy` uploads to a shared repository like Nexus or Artifactory. Unit tests (`*Test`) run in `test` via Surefire; integration tests (`*IT`) run in `integration-test`/`verify` via Failsafe.

            Gradle has **tasks** in a graph instead of fixed phases (`compileJava`, `test`, `jar`, `build`). It skips tasks whose inputs didn't change, keeps a daemon warm and can share a build cache, which is why large monorepos often prefer it.

            ### Multi-module projects
            ```xml
            <!-- parent pom.xml -->
            <packaging>pom</packaging>
            <modules>
              <module>ledger-core</module>
              <module>ledger-api</module>
            </modules>
            <dependencyManagement> ... versions declared once ... </dependencyManagement>
            ```
            Child modules inherit the parent and declare dependencies without versions. `mvn -pl ledger-api -am package` builds one module plus what it needs. In Gradle, `settings.gradle.kts` lists `include("ledger-core", "ledger-api")` and a version catalog (`libs.versions.toml`) holds versions.

            ### Dependency conflicts
            Your app needs `guava:33` but an old SDK pulls `guava:19`. Maven builds a tree and keeps the declaration **nearest** to your project (ties: the one declared first). Gradle chooses the **highest** requested version. Either way one version wins silently, and code compiled against the other may fail at run time with `NoSuchMethodError`, `NoClassDefFoundError` or `ClassNotFoundException`.

            Fixes, in order: look (`mvn dependency:tree -Dincludes=com.google.guava`, `gradle dependencyInsight --dependency guava`), pin the version in `dependencyManagement` or a Gradle constraint, exclude the unwanted transitive copy, and add the Maven Enforcer plugin's dependency-convergence rule so CI catches it next time.

            ### A jar you can run
            `mvn package` makes a jar of *your* classes only. `java -jar` needs a `Main-Class` entry in `META-INF/MANIFEST.MF` and every dependency on the classpath. Options:
            - **Shade** plugin (Gradle: Shadow): unpack all dependencies into one fat jar; can relocate packages to avoid clashes.
            - **Spring Boot** plugin: repackages into an executable jar with dependencies kept as nested jars under `BOOT-INF/lib`.
            - Thin jar plus a `lib/` folder, or a container image built by Jib or Buildpacks.

            ### Versions and wrappers
            `1.4.0-SNAPSHOT` means "work in progress": repositories may replace it, so never depend on someone else's snapshot in a release. Release versions are immutable. `./mvnw` and `./gradlew` download the exact tool version pinned in the repo, so a laptop and CI build the same way.

            Use it when: every real Java project. Know the scopes, the lifecycle order and how to read a dependency tree; those are the interview questions.
        """),
        interview=[
            card("What happens when you run `mvn install`?",
                 "Maven runs every phase of the default lifecycle up to install: validate, compile, test, package, verify, then copies the built artifact into the local repository (~/.m2) so other local builds can depend on it. It does not upload anything; that is deploy.",
                 twists=["What is the difference between `mvn install` and `mvn deploy`?",
                         "Does `mvn package` run the tests? How do you skip them, and what does `-Dmaven.test.skip=true` skip that `-DskipTests` doesn't?"]),
            card("Explain Maven dependency scopes with an example for each.",
                 "compile is the default and goes everywhere (Spring). provided is needed to compile but supplied at run time by the container (the Servlet API on Tomcat). runtime is needed only to run (a JDBC driver). test is only for tests (JUnit, Mockito). import brings in a BOM inside dependencyManagement.",
                 twists=["Why would putting the Servlet API in compile scope break a WAR deployed to Tomcat?"]),
            card("Your service compiles but throws `NoSuchMethodError` in production. What's going on and how do you fix it?",
                 "Two versions of a library are on the path: the code was compiled against one and a different version won at run time. Run `mvn dependency:tree` to find who brings each version, then pin the right version in dependencyManagement or exclude the stray transitive dependency.",
                 twists=["Maven and Gradle resolve conflicts differently. How?", "Which version wins if two paths have the same depth in Maven?"],
                 trap=True),
            card("How do you build a jar that runs with `java -jar` and includes its dependencies?",
                 "Set Main-Class in the manifest and bundle dependencies: the Shade plugin (Gradle Shadow) makes a fat jar, or the Spring Boot plugin repackages with nested jars. A plain `mvn package` jar has neither.",
                 twists=["`java -jar app.jar` says \"no main manifest attribute\". What is missing?"]),
            card("What is a BOM and why do Spring Boot projects use one?",
                 "A bill of materials is a pom that only lists versions known to work together. Importing it in dependencyManagement lets you declare Spring, Jackson and friends without versions and avoids mismatches.",
                 twists=["Does importing a BOM add any dependency to your classpath?"], trap=True),
        ],
        checks=[
            predict("""
                List<String> phases = List.of("validate", "compile", "test", "package", "verify", "install", "deploy");
                String target = "package";
                StringBuilder ran = new StringBuilder();
                for (String p : phases) {
                    ran.append(p).append(' ');
                    if (p.equals(target)) break;
                }
                System.out.println(ran.toString().trim());
                """, ["validate compile test package", "package", "compile package", "validate compile test package verify"], 0,
                    "This loop models Maven: asking for a phase runs every phase before it in the lifecycle, then stops.",
                    prompt="This loop models what `mvn package` runs. What does it print?"),
            predict("""
                try {
                    Class.forName("com.google.gson.Gson");
                    System.out.println("found");
                } catch (ClassNotFoundException e) {
                    System.out.println("missing: " + e.getMessage());
                }
                """, ["missing: com.google.gson.Gson", "found", "Error: CompileError", "missing: Gson"], 0,
                    "The program runs with only the JDK on its classpath. Loading a library class by name fails at run time, the same failure you get when a runtime dependency was left out of the jar.",
                    prompt="This runs with no libraries on the classpath. What does it print?"),
            concept("Which scope fits a PostgreSQL JDBC driver that your code only reaches through `java.sql` interfaces?",
                    ["runtime", "provided", "test", "compile is the only option"], 0,
                    "You compile against the JDK's java.sql interfaces; the driver is only needed when the app runs."),
            concept("Your app declares `lib-a:2.0`. A dependency brings `lib-a:1.0` two levels down. Which version does Maven use?",
                    ["2.0, because your declaration is nearest", "1.0, because it is older and stable", "Both are put on the classpath", "The build fails"], 0,
                    "Maven's nearest-wins rule picks the declaration closest to your project. Gradle would also pick 2.0 here, but because it is higher."),
            concept("A transitive path gives `lib-b:3.1` at depth 2, and another gives `lib-b:3.4` at depth 3. Which does each tool pick by default?",
                    ["Maven 3.1 (nearest), Gradle 3.4 (highest)", "Both pick 3.4", "Both pick 3.1", "Maven 3.4, Gradle 3.1"], 0,
                    "This is exactly where the tools differ, and why pinning versions explicitly is safer than relying on either rule."),
            review("An AI wrote this pom snippet for a Spring Boot app deployed as a fat jar. What's wrong?", """
                <dependency>
                  <groupId>org.junit.jupiter</groupId>
                  <artifactId>junit-jupiter</artifactId>
                  <version>5.11.3</version>
                </dependency>
                <dependency>
                  <groupId>org.mockito</groupId>
                  <artifactId>mockito-core</artifactId>
                  <version>5.14.2</version>
                  <scope>test</scope>
                </dependency>
                """, ["JUnit has no scope, so it defaults to compile and ships inside the production jar",
                      "Mockito must be compile scope to work", "JUnit needs provided scope", "Nothing is wrong"], 0,
                     "Missing scope means compile. Test libraries then end up on the production classpath and in the jar."),
            scenario("`java -jar target/ledger-1.0.jar` prints `no main manifest attribute`. What is the fix?",
                     ["Configure the jar (or Spring Boot) plugin so the manifest has Main-Class", "Rename the jar to Main.jar",
                      "Run `mvn install` instead of `mvn package`", "Add `public` to the main method"], 0,
                     "java -jar reads Main-Class from META-INF/MANIFEST.MF. The default jar plugin doesn't set it."),
            scenario("A teammate's laptop builds fine but CI fails with a Gradle API error. Both run `gradle build` with whatever Gradle they have installed. What prevents this?",
                     ["Commit the Gradle wrapper and run ./gradlew so everyone uses the pinned version", "Delete the build/ folder",
                      "Switch to Maven", "Add --offline"], 0,
                     "The wrapper pins the build tool version in the repository, just like dependencies are pinned."),
            fill("Fill in the Maven command that removes old output and installs the jar into your local repository.", """
                mvn ____ install
                """, ["clean", "deploy", "compile", "reset"], 0,
                 "clean is its own lifecycle that deletes target/; install then runs the default lifecycle up to install."),
            order("Put Maven's default lifecycle phases in order.", [
                "validate", "compile", "test", "package", "verify", "install", "deploy",
            ], "Each phase includes all before it, so `mvn deploy` compiles, tests, packages, verifies and installs first."),
            concept("Which tool output answers \"who pulled guava 19 into my build?\"",
                    ["mvn dependency:tree (or gradle dependencyInsight)", "mvn clean", "javap", "jar tf app.jar"], 0,
                    "The dependency tree shows each artifact and the path that brought it in."),
        ],
        hook=hook(
            "A build file is a shopping list for a kirana order. You write the items you want; the shop also sends what those items need. If two items each bring a different size of the same rice packet, the shop keeps only one, and you find out when you cook.",
            "Declare, inspect the tree, pin what collides, ship a jar that carries its dependencies.",
        ),
    ),
    topic(
        "java-eco-testing", "JUnit 5 and Mockito", "core", 3, 5, 24,
        covers=[
            "Writing tests with JUnit 5: @Test, @BeforeEach/@AfterEach, @BeforeAll, @DisplayName, @Nested, a new instance per test",
            "Assertions (assertEquals, assertAll, assertThrows, assertTimeout, AssertJ) and parameterised tests (@ValueSource, @CsvSource, @MethodSource)",
            "Mocking with Mockito: mock, when/thenReturn, verify, argument matchers, ArgumentCaptor, @Mock and @InjectMocks",
            "Test doubles: dummy, stub, fake, mock, spy, and doReturn for spies",
            "Testing exceptions and time: assertThrows, injecting a Clock, no Thread.sleep",
            "Coverage with JaCoCo and what it doesn't tell you (mutation testing, the test pyramid)",
        ],
        brief=md("""
            - A JUnit 5 test is a method marked `@Test`; JUnit makes a **new instance of the test class for every test**, so fields don't leak between tests.
            - `@BeforeEach` runs before every test; `@BeforeAll` runs once and must be `static` (by default).
            - `assertEquals(expected, actual)`: expected first. `assertThrows` returns the exception so you can check its message.
            - `@ParameterizedTest` + `@CsvSource` runs one test over many rows: edge cases become one line each.
            - Mockito: `mock(Sms.class)`, `when(x.call()).thenReturn(v)`, then `verify(sms).send(...)` to check an interaction.
            - Doubles: a **stub** returns canned answers, a **mock** checks calls, a **fake** is a working shortcut (in-memory repo), a **spy** wraps a real object.
            - Inject a `Clock` instead of calling `LocalDate.now()`; tests pass `Clock.fixed(...)`.
            - **Trap:** 100% coverage only proves lines ran. A test with no assertion also counts.
        """),
        deep=md("""
            ### A JUnit 5 test class
            ```java
            import static org.junit.jupiter.api.Assertions.*;
            import org.junit.jupiter.api.*;

            class GstCalculatorTest {
                private GstCalculator calc;

                @BeforeEach
                void setUp() { calc = new GstCalculator(); }

                @Test
                @DisplayName("18% GST on 1000 paise is 180 paise")
                void eighteenPercent() {
                    assertEquals(180, calc.gstPaise(1000, 18));
                }
            }
            ```
            JUnit 5 is three parts: the **Platform** that launches tests (Maven Surefire, Gradle and IDEs talk to it), **Jupiter** (the `@Test` API you write) and **Vintage** (runs old JUnit 4 tests). Test classes and methods can be package-private. Each test gets a fresh instance, so order between tests must never matter. `@Nested` groups related tests, `@Disabled` skips one with a reason, `@Tag("slow")` lets the build filter.

            ### Assertions and parameterised tests
            - `assertEquals(expected, actual)`; for doubles pass a delta: `assertEquals(0.3, 0.1 + 0.2, 1e-9)`.
            - `assertAll(...)` runs every check and reports all failures, not just the first.
            - `assertThrows(Type.class, () -> ...)` passes if that type **or a subclass** is thrown and returns it; `assertThrowsExactly` demands the exact type.
            - Many teams prefer **AssertJ**: `assertThat(order.items()).hasSize(2).extracting(Item::name).contains("chai")`.

            ```java
            @ParameterizedTest(name = "{0} is leap: {1}")
            @CsvSource({"2024, true", "1900, false", "2000, true", "2023, false"})
            void leapYears(int year, boolean expected) {
                assertEquals(expected, Years.isLeap(year));
            }
            ```
            A buggy `year % 4 == 0` passes three rows and fails 1900. Other sources: `@ValueSource(ints = {...})`, `@EnumSource`, `@MethodSource("cases")` for objects.

            ### Mockito
            ```java
            @ExtendWith(MockitoExtension.class)
            class OtpServiceTest {
                @Mock SmsGateway sms;
                @Mock OtpStore store;
                @InjectMocks OtpService service;   // built with the two mocks

                @Test
                void sendsOneOtp() {
                    when(store.save(eq("9876543210"), anyString())).thenReturn(true);
                    service.requestOtp("9876543210");
                    verify(sms, times(1)).send(eq("9876543210"), contains("OTP"));
                    verifyNoMoreInteractions(sms);
                }
            }
            ```
            Rules worth knowing:
            - An unstubbed method returns a default: `0`, `false`, empty collections, `Optional.empty()`, and `null` for other objects such as `String`.
            - If one argument uses a matcher, **all** must (`eq("x")`, not `"x"`), or Mockito throws `InvalidUseOfMatchersException`.
            - `ArgumentCaptor<Payment> cap = ArgumentCaptor.forClass(Payment.class); verify(gw).charge(cap.capture());` lets you inspect what was passed.
            - With `MockitoExtension`, stubs your test never uses fail the test (`UnnecessaryStubbingException`), which keeps tests honest.
            - Mockito 5 uses the inline mock maker by default, so final classes and `mockStatic(...)` work. Needing them often is a design smell.

            ### Test doubles
            | Double | What it does | Example |
            |---|---|---|
            | Dummy | Fills a parameter, never used | `null` logger |
            | Stub | Returns canned answers | rate service returns 83.2 |
            | Fake | Works, but takes a shortcut | `HashMap`-backed repository |
            | Mock | Checks which calls happened | `verify(sms).send(...)` |
            | Spy | Real object, some calls observed or replaced | `spy(new ArrayList<>())` |

            For a spy, `when(spy.get(0)).thenReturn("x")` calls the real `get(0)` first and throws on an empty list. Write `doReturn("x").when(spy).get(0)` instead.

            Mock what you don't own carefully: mocking a database or HTTP client tests your guess about it. Prefer a fake, or a real dependency in a container (Testcontainers), for those edges.

            ### Exceptions and time
            ```java
            var e = assertThrows(IllegalArgumentException.class, () -> wallet.debit(-100));
            assertEquals("amount must be positive", e.getMessage());
            ```
            Code that calls `LocalDate.now()` gives a different answer at 23:59 and 00:01. Take a `java.time.Clock` in the constructor; production passes `Clock.systemDefaultZone()`, tests pass `Clock.fixed(Instant.parse("2026-03-15T06:00:00Z"), ZoneId.of("Asia/Kolkata"))`. For async code, poll with a timeout (Awaitility) instead of `Thread.sleep`, which is either too slow or flaky.

            ### Coverage
            JaCoCo reports line and **branch** coverage. It tells you what never ran, which is useful. It cannot tell you whether anything was checked: a test that calls every method and asserts nothing reaches 100%. **Mutation testing** (PIT) changes your code (`>` to `>=`) and checks that some test fails. Keep the pyramid in mind: many fast unit tests, fewer integration tests, a handful of end-to-end tests.

            Use it when: always. Interviews ask you to write a unit test with a mock, explain the doubles, and say how you test time and exceptions.
        """),
        interview=[
            card("What is the difference between a mock, a stub and a spy?",
                 "A stub returns canned answers so the code under test can run. A mock also records calls so the test can verify interactions. A spy wraps a real object: real methods run unless you stub them.",
                 twists=["Why does `when(spy.get(0)).thenReturn(\"x\")` throw on a spy of an empty ArrayList, and how do you fix it?",
                         "Where does a fake fit, and when is it better than a mock?"]),
            card("How do you unit-test code that depends on the current date or time?",
                 "Inject a java.time.Clock and call LocalDate.now(clock). Production passes the system clock; tests pass Clock.fixed or Clock.offset, so results don't depend on when the test runs.",
                 twists=["A test passes in Bengaluru but fails on a CI server in UTC every night between 18:30 and 00:00 UTC. Why?"]),
            card("Does 100% code coverage mean the code is well tested?",
                 "No. Coverage shows which lines and branches ran, not whether their results were checked. Tests with weak or no assertions still give full coverage; mutation testing measures whether tests catch changes.",
                 twists=["Which is more useful, line or branch coverage, and why?"], trap=True),
            card("What do @Mock and @InjectMocks do?",
                 "With MockitoExtension, @Mock creates a mock for the field and @InjectMocks builds the class under test, passing those mocks through its constructor (or setters/fields if needed).",
                 twists=["In a Spring Boot test, what replaces a bean in the context with a Mockito mock?"]),
            card("How do you test a private method?",
                 "Through the public method that uses it. If a private method is complex enough to need its own tests, it usually belongs in its own class with a public method.",
                 twists=["Your colleague uses reflection to call private methods in tests. What's the cost?"], trap=True),
        ],
        checks=[
            predict("""
                int balance = -50;
                assert balance >= 0 : "negative balance";
                System.out.println("balance " + balance);
                """, ["balance -50", "Error: AssertionError", "Error: CompileError", "negative balance"], 0,
                    "The `assert` keyword is disabled unless the JVM runs with -ea, so it never fires here. Tests use JUnit assertions, which always run.",
                    prompt="This runs with plain `java Main.java`. What does it print?"),
            predict("""
                import java.time.*;
                import java.time.temporal.ChronoUnit;

                public class Main {
                    static class LateFee {
                        private final Clock clock;
                        LateFee(Clock clock) { this.clock = clock; }
                        long feeRupees(LocalDate due) {
                            long late = ChronoUnit.DAYS.between(due, LocalDate.now(clock));
                            return late > 0 ? late * 10 : 0;
                        }
                    }
                    public static void main(String[] args) {
                        Clock fixed = Clock.fixed(Instant.parse("2026-03-15T06:00:00Z"), ZoneId.of("Asia/Kolkata"));
                        LateFee lf = new LateFee(fixed);
                        System.out.println(lf.feeRupees(LocalDate.of(2026, 3, 10)));
                        System.out.println(lf.feeRupees(LocalDate.of(2026, 3, 20)));
                    }
                }
                """, ["50\n0", "0\n50", "50\n-50", "40\n0"], 0,
                    "The fixed clock says 15 March in India. Five days late is 50 rupees; a future due date gives 0. The answer never changes with the real date."),
            predict("""
                public class Main {
                    static <T extends Throwable> T assertThrows(Class<T> type, Runnable body) {
                        try {
                            body.run();
                        } catch (Throwable t) {
                            if (type.isInstance(t)) return type.cast(t);
                            throw new AssertionError("unexpected " + t.getClass().getSimpleName());
                        }
                        throw new AssertionError("nothing thrown");
                    }
                    public static void main(String[] args) {
                        var e = assertThrows(IllegalArgumentException.class, () -> Integer.parseInt("12a"));
                        System.out.println(e.getClass().getSimpleName());
                    }
                }
                """, ["NumberFormatException", "IllegalArgumentException", "Error: AssertionError", "nothing thrown"], 0,
                    "NumberFormatException is a subclass of IllegalArgumentException, so it matches, like JUnit's assertThrows. assertThrowsExactly would fail here.",
                    prompt="This mimics JUnit's assertThrows. What does it print?"),
            predict("""
                int[][] rows = {{2024, 1}, {1900, 0}, {2000, 1}, {2023, 0}};
                for (int[] r : rows) {
                    boolean expected = r[1] == 1;
                    boolean actual = r[0] % 4 == 0;
                    if (actual != expected) System.out.println("FAIL " + r[0]);
                }
                System.out.println("done");
                """, ["FAIL 1900\ndone", "done", "FAIL 1900\nFAIL 2000\ndone", "FAIL 2000\ndone"], 0,
                    "This is what a @CsvSource test does: one row per case. `% 4` alone is wrong for century years like 1900; 2000 happens to pass because it is divisible by 400.",
                    prompt="Each row is a parameterised test case (year, expected leap). What prints?"),
            predict("""
                double total = 0.1 + 0.2;
                System.out.println(total == 0.3);
                System.out.println(Math.abs(total - 0.3) < 1e-9);
                """, ["false\ntrue", "true\ntrue", "false\nfalse", "true\nfalse"], 0,
                    "Doubles are approximate. That is why assertEquals for doubles takes a delta."),
            review("An AI wrote this JUnit test. What is the problem?", """
                @Test
                void rejectsNegativeDebit() {
                    try {
                        wallet.debit(-100);
                    } catch (IllegalArgumentException e) {
                        assertEquals("amount must be positive", e.getMessage());
                    }
                }
                """, ["If debit doesn't throw at all, the test still passes; use assertThrows", "assertEquals arguments are reversed",
                      "Tests can't catch exceptions", "Nothing is wrong"], 0,
                     "With no exception, the catch block never runs and nothing fails. assertThrows fails when nothing is thrown."),
            review("An AI wrote this Mockito test. Which line fails when it runs?", """
                @Test
                void notifiesUser() {
                    when(users.find(eq(42L), true)).thenReturn(Optional.of(asha));
                    service.notify(42L);
                    verify(sms).send(eq("9876543210"), anyString());
                }
                """, ["Line 3: mixing a matcher eq(42L) with a raw value true throws InvalidUseOfMatchersException",
                      "Line 5: anyString() can't be used in verify", "Line 4: notify must be stubbed first", "Nothing is wrong"], 0,
                     "When any argument uses a matcher, every argument must. Write eq(true)."),
            concept("A Mockito mock of `UserRepo` is not stubbed. What does `repo.findByEmail(\"a@b.in\")` return if its type is `Optional<User>`?",
                    ["Optional.empty()", "null", "It throws NullPointerException", "A mock User"], 0,
                    "Mockito's default answer returns empty Optionals and collections, 0 and false for primitives, and null for other objects."),
            scenario("A test checks a coupon that expires 'today'. It passes all day in India and fails on the CI server late at night. The code calls `LocalDate.now()`. Best fix?",
                     ["Inject a Clock and use Clock.fixed in the test", "Run CI only in the daytime", "Add Thread.sleep until midnight passes", "Mark the test @Disabled"], 0,
                     "The CI server's date differs from IST near midnight. A fixed clock makes the test deterministic."),
            fill("Fill in so the stub returns 83.2 for USD.", """
                when(rates.get("USD")).____(83.2);
                """, ["thenReturn", "thenThrow", "verify", "returns"], 0,
                 "when(...).thenReturn(value) stubs a call; thenThrow stubs an exception."),
            order("Put this JUnit test in Arrange, Act, Assert order.", [
                "@Test",
                "void appliesTenPercentCoupon() {",
                "    Cart cart = new Cart(List.of(new Item(\"chai\", 200)));",
                "    long total = cart.totalWith(\"SAVE10\");",
                "    assertEquals(180, total);",
                "}",
            ], "Annotation and signature first, then set up the data, call the code, and check the result."),
            concept("Why does JUnit create a new instance of the test class for each @Test method by default?",
                    ["So state in fields from one test can't affect another", "To make tests run faster", "Because @Test methods must be static", "To run tests in alphabetical order"], 0,
                    "Fresh instances isolate tests; that is why non-static @BeforeAll needs @TestInstance(PER_CLASS)."),
        ],
        hook=hook(
            "A unit test is a cricket net session: a bowling machine (the stub) sends exactly the ball you want, and the coach (the mock) notes which shots you played. You don't need a full stadium to check your cover drive.",
            "Control the inputs, check the outputs and the calls; inject the clock.",
        ),
    ),
    topic(
        "java-eco-spring", "Spring and Spring Boot basics", "interview", 3, 5, 26,
        covers=[
            "Inversion of control and dependency injection: constructor vs setter vs field injection",
            "Beans, scopes (singleton, prototype, request, session) and the application context; bean lifecycle (@PostConstruct, @PreDestroy)",
            "@Component, @Service, @Repository, @Controller/@RestController, @Bean in @Configuration, @Autowired, @Qualifier and @Primary",
            "A REST controller with Spring Boot: starters, auto-configuration, @SpringBootApplication and component scanning",
            "Configuration and profiles: application.properties/yml, @Value, @ConfigurationProperties, property precedence, @Profile",
            "What Spring interview questions look like: singleton thread safety, Spring vs Spring Boot, BeanFactory vs ApplicationContext, circular dependencies",
        ],
        brief=md("""
            - **Inversion of control**: your classes don't build their dependencies; the Spring **container** (the `ApplicationContext`) creates objects called **beans** and passes them in. That passing-in is **dependency injection**.
            - Prefer **constructor injection**: fields can be `final`, tests just call `new`. With one constructor, `@Autowired` is optional.
            - `@Component` marks a bean; `@Service`, `@Repository` (adds exception translation) and `@Controller` are labelled versions. `@Bean` methods in a `@Configuration` class make beans from classes you can't annotate.
            - Default scope is **singleton**: one instance per container, shared by every request, so keep it stateless. `prototype` makes a new one per lookup.
            - Two beans of one type: mark one `@Primary` or pick with `@Qualifier`.
            - Spring Boot adds starters, auto-configuration and an embedded Tomcat: `@SpringBootApplication` + `@RestController` is a running API.
            - Config: `application.yml`, `@ConfigurationProperties`, profiles via `spring.profiles.active=prod`.
            - **Trap:** a bean outside the main class's package tree is never found by component scanning.
        """),
        deep=md("""
            ### Inversion of control
            Without Spring, `OrderService` might call `new JdbcOrderRepository(new HikariDataSource(...))`. It now knows how to build a database pool, and a test can't swap in a fake. With IoC the class only *declares* what it needs:

            ```java
            @Service
            class OrderService {
                private final OrderRepository repo;
                private final PaymentGateway gateway;

                OrderService(OrderRepository repo, PaymentGateway gateway) {  // constructor injection
                    this.repo = repo;
                    this.gateway = gateway;
                }
            }
            ```
            At start-up the container scans for annotated classes, works out the dependency graph, creates each bean once, and injects it. **Field injection** (`@Autowired private OrderRepository repo;`) works but hides dependencies, blocks `final`, and forces reflection or a Spring context in tests. **Setter injection** suits optional dependencies.

            ### Beans, scopes and lifecycle
            | Scope | One instance per | Typical use |
            |---|---|---|
            | singleton (default) | container | services, repositories |
            | prototype | every lookup or injection point | stateful helpers |
            | request / session | HTTP request / user session | web-only state |

            A singleton bean is shared by all threads, so instance fields must not hold per-request data. Lifecycle: constructor → dependencies injected → `@PostConstruct` → serves requests → `@PreDestroy` on shutdown. The container never calls `@PreDestroy` on prototype beans; it hands them out and forgets them.

            A prototype injected into a singleton is created **once**, when the singleton is built. To get a fresh one each time, inject `ObjectProvider<Cart>` and call `getObject()`.

            ### The stereotype annotations
            `@Service`, `@Repository` and `@Controller` are all meta-annotated with `@Component`, so scanning finds them. `@Repository` also translates database exceptions into Spring's `DataAccessException` family. `@RestController` is `@Controller` + `@ResponseBody`: return values become JSON via Jackson. For a third-party class (an `ObjectMapper`, an S3 client) write a `@Bean` method in a `@Configuration` class.

            Two `PaymentGateway` beans (`RazorpayGateway`, `PaytmGateway`) make injection fail with `NoUniqueBeanDefinitionException`. Mark the usual one `@Primary`, or ask by name with `@Qualifier("paytmGateway")`. Inject `List<PaymentGateway>` to receive all of them.

            ### A Spring Boot REST API
            ```java
            @SpringBootApplication          // @Configuration + @EnableAutoConfiguration + @ComponentScan
            public class LedgerApp {
                public static void main(String[] args) { SpringApplication.run(LedgerApp.class, args); }
            }

            @RestController
            @RequestMapping("/api/v1/orders")
            class OrderController {
                private final OrderService service;
                OrderController(OrderService service) { this.service = service; }

                @GetMapping("/{id}")
                OrderDto get(@PathVariable long id) { return service.find(id); }

                @PostMapping
                ResponseEntity<OrderDto> create(@Valid @RequestBody CreateOrder req) {
                    OrderDto saved = service.create(req);
                    return ResponseEntity.created(URI.create("/api/v1/orders/" + saved.id())).body(saved);
                }
            }
            ```
            A **starter** (`spring-boot-starter-web`) pulls a tested set of libraries. **Auto-configuration** looks at the classpath and your beans (`@ConditionalOnClass`, `@ConditionalOnMissingBean`): Tomcat on the classpath gives an embedded server on port 8080; a `DataSource` driver gives a connection pool. Define your own bean and Boot backs off. Component scanning starts at the package of the `@SpringBootApplication` class and goes **down**; a class in a sibling package is invisible.

            ### Configuration and profiles
            ```yaml
            upi:
              timeout-ms: 3000
              bank: SBI
            ```
            ```java
            @ConfigurationProperties(prefix = "upi")
            record UpiProps(int timeoutMs, String bank) {}
            ```
            `@Value("${upi.timeout-ms:3000}")` reads one value with a default. `application-prod.yml` is loaded when the `prod` profile is active, and `@Profile("dev")` limits a bean to one profile. Precedence, highest first: command-line arguments, Java system properties, environment variables (`SERVER_PORT` sets `server.port`), profile-specific files, then `application.yml`. Secrets come from the environment or a vault, never from a committed file.

            ### What interviewers ask
            Expect: IoC vs DI, why constructor injection, bean scopes and whether singletons are thread-safe (only if stateless), `@Component` vs `@Bean`, Spring vs Spring Boot (the framework vs opinionated auto-configuration, starters and an embedded server), `BeanFactory` vs `ApplicationContext` (the context adds events, i18n, eager singletons and AOP integration), and circular dependencies (Boot 2.6+ refuses them by default; redesign instead of using `@Lazy`).

            Use it when: building Java web services, which is most Java backend jobs in India and abroad.
        """),
        interview=[
            card("What are inversion of control and dependency injection?",
                 "IoC means the framework, not your code, creates and wires objects. DI is how Spring does it: a class declares its dependencies (preferably as constructor parameters) and the container passes in the matching beans.",
                 twists=["Why is constructor injection preferred over @Autowired on fields?",
                         "How would you test OrderService without starting Spring at all?"]),
            card("Is a Spring singleton bean thread-safe?",
                 "Not automatically. One instance serves every request thread, so it is safe only if it holds no mutable per-request state. Keep request data in local variables or method parameters.",
                 twists=["How is a Spring singleton different from the GoF Singleton pattern?"], trap=True),
            card("You inject a prototype-scoped bean into a singleton. How many prototype instances are created?",
                 "One: injection happens once, when the singleton is created. To get a new instance per use, inject ObjectProvider<T> (or use a lookup method) and fetch it each time.",
                 twists=["Which bean scope's @PreDestroy method is never called by the container?"], trap=True),
            card("What's the difference between @Component and @Bean?",
                 "@Component goes on your own class and is found by component scanning. @Bean goes on a method in a @Configuration class and returns an object you build yourself, useful for third-party classes you can't annotate.",
                 twists=["@Service and @Repository both work like @Component. What extra does @Repository give?"]),
            card("What does Spring Boot add on top of Spring?",
                 "Starters that bring compatible dependencies, auto-configuration that creates beans based on the classpath and your settings, an embedded server so the app runs as a jar, externalised configuration with profiles, and Actuator for health and metrics.",
                 twists=["How do you stop Boot from auto-configuring a DataSource you want to build yourself?"]),
            card("Two beans implement `PaymentGateway`. What happens when you inject `PaymentGateway`, and how do you fix it?",
                 "Start-up fails with NoUniqueBeanDefinitionException. Mark one @Primary, pick one with @Qualifier, or inject List<PaymentGateway> or Map<String, PaymentGateway> to get all.",
                 twists=["The app starts fine locally but fails in prod with the same error. What could profiles have to do with it?"]),
        ],
        checks=[
            predict("""
                import java.util.*;
                import java.util.function.*;

                public class Main {
                    static class Container {
                        private final Map<Class<?>, Supplier<?>> recipes = new HashMap<>();
                        private final Map<Class<?>, Object> singletons = new HashMap<>();
                        <T> void singleton(Class<T> type, Supplier<T> make) {
                            recipes.put(type, () -> singletons.computeIfAbsent(type, k -> make.get()));
                        }
                        <T> void prototype(Class<T> type, Supplier<T> make) { recipes.put(type, make); }
                        <T> T get(Class<T> type) { return type.cast(recipes.get(type).get()); }
                    }
                    static class PriceService {}
                    static class Cart {}

                    public static void main(String[] args) {
                        Container ctx = new Container();
                        ctx.singleton(PriceService.class, PriceService::new);
                        ctx.prototype(Cart.class, Cart::new);
                        System.out.println(ctx.get(PriceService.class) == ctx.get(PriceService.class));
                        System.out.println(ctx.get(Cart.class) == ctx.get(Cart.class));
                    }
                }
                """, ["true\nfalse", "true\ntrue", "false\nfalse", "false\ntrue"], 0,
                    "This tiny container behaves like Spring's scopes: a singleton is made once and reused, a prototype is made on every lookup.",
                    prompt="A toy IoC container. What does it print?"),
            predict("""
                import java.util.function.*;

                public class Main {
                    static int made = 0;
                    static class Cart { final int no = ++made; }
                    static class CheckoutService {
                        private final Cart cart;
                        CheckoutService(Cart cart) { this.cart = cart; }
                        int cartNo() { return cart.no; }
                    }
                    public static void main(String[] args) {
                        Supplier<Cart> prototype = Cart::new;
                        CheckoutService singleton = new CheckoutService(prototype.get());
                        System.out.println(singleton.cartNo() + " " + singleton.cartNo());
                        System.out.println(prototype.get().no);
                    }
                }
                """, ["1 1\n2", "1 2\n3", "1 1\n1", "2 2\n3"], 0,
                    "The singleton received one Cart when it was built and keeps it. That is the prototype-in-singleton trap; only fetching again gives a new Cart.",
                    prompt="This models a prototype bean injected into a singleton. What prints?"),
            predict("""
                List<Map<String, String>> sources = List.of(
                    Map.of("upi.timeout", "2000"),
                    Map.of(),
                    Map.of("upi.timeout", "5000", "upi.retries", "1"),
                    Map.of("upi.timeout", "3000", "upi.retries", "3", "upi.bank", "SBI"));
                for (String key : List.of("upi.timeout", "upi.retries", "upi.bank")) {
                    String value = sources.stream().filter(m -> m.containsKey(key))
                                          .findFirst().map(m -> m.get(key)).orElse("?");
                    System.out.println(key + "=" + value);
                }
                """, ["upi.timeout=2000\nupi.retries=1\nupi.bank=SBI", "upi.timeout=3000\nupi.retries=3\nupi.bank=SBI",
                      "upi.timeout=5000\nupi.retries=1\nupi.bank=SBI", "upi.timeout=2000\nupi.retries=3\nupi.bank=?"], 0,
                    "Sources are listed highest priority first: command line, environment, application-prod, application. Each key takes the first source that has it, which is how Spring Boot layers configuration.",
                    prompt="The list models Spring Boot property sources, highest priority first. What prints?"),
            concept("Which statement about the default Spring bean scope is true?",
                    ["One instance per application context, shared by all requests", "One instance per HTTP request",
                     "One instance per JVM, even across contexts", "A new instance per injection point"], 0,
                    "Singleton scope means one per container, not one per JVM like the GoF pattern."),
            concept("Your `@SpringBootApplication` class is in `com.shop.app`. Which package's `@Service` is NOT found by default scanning?",
                    ["com.shop.billing", "com.shop.app.orders", "com.shop.app", "com.shop.app.orders.internal"], 0,
                    "Scanning starts at the main class's package and goes down. com.shop.billing is a sibling."),
            review("An AI wrote this Spring service. What goes wrong under load?", """
                @Service
                public class FareService {
                    private Booking current;

                    public long fare(Booking b) {
                        current = b;
                        long base = current.km() * 2;
                        return base + surcharge();
                    }
                    private long surcharge() { return current.tatkal() ? 100 : 0; }
                }
                """, ["Line 3: a singleton holds per-request state, so concurrent requests overwrite `current`",
                      "Line 1: @Service should be @Component", "Line 9: private methods can't be called", "Nothing is wrong"], 0,
                     "One FareService serves every thread. Pass the booking as a parameter instead of storing it in a field."),
            review("An AI wired a service like this. Which change helps testing the most?", """
                @Service
                public class OtpService {
                    @Autowired private SmsGateway sms;
                    @Autowired private OtpStore store;
                    public void request(String phone) { /* ... */ }
                }
                """, ["Use constructor injection with final fields, so a test can call new OtpService(fakeSms, fakeStore)",
                      "Make the fields public", "Add @Lazy to both fields", "Nothing is wrong"], 0,
                     "Field injection needs Spring or reflection in tests and hides dependencies. Constructor injection makes them explicit and final."),
            scenario("Start-up fails with `NoUniqueBeanDefinitionException: expected single matching bean but found 2: razorpayGateway, paytmGateway`. Razorpay is the normal choice. Smallest fix?",
                     ["Annotate RazorpayGateway with @Primary", "Delete PaytmGateway", "Change both to prototype scope", "Add @Lazy to the injection point"], 0,
                     "@Primary picks the default; code that needs Paytm can still ask with @Qualifier(\"paytmGateway\")."),
            scenario("You need a different SMS provider in dev (prints to console) and prod (real gateway). What's the Spring way?",
                     ["Two beans with @Profile(\"dev\") and @Profile(\"prod\"), and spring.profiles.active set per environment",
                      "An if statement checking the hostname in every service", "Comment out one class before deploying", "Two separate code branches"], 0,
                     "Profiles select beans and property files per environment without touching code."),
            fill("Fill in the annotation so this class's return values are written as JSON response bodies.", """
                @____
                @RequestMapping("/api/v1/trains")
                class TrainController { /* ... */ }
                """, ["RestController", "Repository", "Configuration", "Bean"], 0,
                 "@RestController combines @Controller and @ResponseBody."),
            order("Put a singleton bean's lifecycle in order.", [
                "The container calls the constructor",
                "Dependencies are injected",
                "The @PostConstruct method runs",
                "The bean serves requests",
                "The @PreDestroy method runs at shutdown",
            ], "Construction and injection come first, then init, use, and cleanup when the context closes."),
        ],
        hook=hook(
            "Spring is a wedding caterer. You write the menu (what each dish needs), and the caterer buys, cooks and serves everything in the right order. One big pot of dal (a singleton) feeds every guest, so nobody may drop their own spoon in it.",
            "Declare dependencies in the constructor; singletons are shared, so keep them stateless.",
        ),
    ),
    topic(
        "java-eco-data", "JDBC, JPA and Hibernate basics", "interview", 3, 5, 28,
        covers=[
            "JDBC connections and prepared statements: parameters start at 1, try-with-resources, and why string-built SQL allows SQL injection",
            "Connection pools (HikariCP): why they exist, pool size, leaks and pool exhaustion",
            "JPA entities and repositories: @Entity, @Id, relationships, Spring Data derived queries and @Query; JPA vs Hibernate vs Spring Data",
            "The persistence context: entity states, dirty checking, first-level cache",
            "Lazy vs eager loading (defaults per relationship), LazyInitializationException and the N+1 problem (JOIN FETCH, @EntityGraph, batch fetching)",
            "Transactions and @Transactional: rollback rules, isolation, optimistic (@Version) vs pessimistic locking",
            "When to write plain SQL: reports, bulk updates, complex queries (JdbcClient, jOOQ)",
        ],
        brief=md("""
            - **JDBC** is Java's low-level database API: `Connection` → `PreparedStatement` → `ResultSet`, all closed with try-with-resources.
            - Always bind values with `?` placeholders (`ps.setString(1, email)`; indexes start at **1**). Gluing user input into SQL allows **SQL injection**.
            - A **connection pool** (HikariCP, Boot's default) keeps open connections to reuse; `close()` returns one to the pool. Forgetting to close leaks it.
            - **JPA** is the standard, **Hibernate** the usual implementation, **Spring Data JPA** writes repositories for you: `findByEmail(String email)`.
            - Inside a transaction, changes to a loaded entity are saved automatically (**dirty checking**).
            - `@ManyToOne`/`@OneToOne` load **eagerly** by default; `@OneToMany`/`@ManyToMany` **lazily**. Make to-one lazy too and fetch what you need.
            - **N+1**: 1 query for orders + 1 per order for its customer. Fix with `JOIN FETCH` or `@EntityGraph`.
            - `@Transactional` rolls back on unchecked exceptions only, unless you set `rollbackFor`.
            - **Trap:** a lazy field touched after the transaction ends throws `LazyInitializationException`.
        """),
        deep=md("""
            ### JDBC done right
            ```java
            String sql = "SELECT id, amount_paise FROM payments WHERE upi_id = ? AND status = ?";
            try (Connection con = dataSource.getConnection();
                 PreparedStatement ps = con.prepareStatement(sql)) {
                ps.setString(1, upiId);
                ps.setString(2, "SUCCESS");
                try (ResultSet rs = ps.executeQuery()) {
                    while (rs.next()) {
                        total += rs.getLong("amount_paise");
                    }
                }
            }
            ```
            Resources close in reverse order, even when an exception flies. With a `PreparedStatement` the SQL text and the values travel separately, so the value `' OR '1'='1` is just a strange UPI id, never SQL. Concatenation turns it into a condition that is always true. Placeholders work only for **values**; a table name or `ORDER BY` column chosen by the user must be checked against an allow-list. Group writes with `addBatch()`/`executeBatch()`; take control of transactions with `con.setAutoCommit(false)`, `commit()` and `rollback()`.

            ### Connection pools
            Opening a database connection costs a TCP handshake, TLS and authentication: often milliseconds, far more than a simple query. A pool opens a few connections at start-up and lends them out. HikariCP's default maximum is 10. More connections don't mean more speed: the database has a fixed number of cores, and hundreds of connections just queue there. When code forgets to close a connection the pool empties, and every request waits until it fails with "Connection is not available, request timed out". Hikari's `leakDetectionThreshold` logs where a connection was borrowed and not returned.

            ### JPA, Hibernate, Spring Data
            ```java
            @Entity
            @Table(name = "orders")
            class Order {
                @Id @GeneratedValue(strategy = GenerationType.IDENTITY) Long id;
                @ManyToOne(fetch = FetchType.LAZY) Customer customer;
                @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
                List<OrderLine> lines = new ArrayList<>();
                @Version long version;
                protected Order() {}          // JPA needs a no-arg constructor
            }

            interface OrderRepository extends JpaRepository<Order, Long> {
                List<Order> findByCustomerEmail(String email);            // query derived from the name
                @Query("select o from Order o join fetch o.customer where o.status = :s")
                List<Order> findWithCustomer(@Param("s") Status s);
            }
            ```
            JPA (now Jakarta Persistence) is a specification; Hibernate implements it; Spring Data generates repository code on top. Records can't be entities (they are final and have no no-arg constructor) but make good read-only projections.

            Hibernate keeps a **persistence context** per transaction: a first-level cache where each row maps to one Java object. Entities are **transient** (new), **managed** (tracked), **detached** (context closed) or **removed**. Change a managed entity's field and Hibernate writes an `UPDATE` at flush or commit, with no `save()` call.

            ### Lazy, eager and N+1
            Lazy relationships are proxies that query when first touched. Touch one after the transaction has closed and you get `LazyInitializationException`. Eager loading avoids that but loads data you rarely need.

            ```java
            List<Order> orders = repo.findAll();                 // 1 query
            for (Order o : orders) print(o.getCustomer().getName()); // +1 query per order
            ```
            For 500 orders that is 501 round trips. Fixes: `join fetch` in JPQL, `@EntityGraph(attributePaths = "customer")` on the repository method, batch fetching (`hibernate.default_batch_fetch_size=50` turns N queries into N/50), or a DTO projection that selects only the needed columns. Turn on SQL logging in development and count queries. Spring Boot leaves `spring.jpa.open-in-view` on by default, which keeps the session open during view rendering and hides N+1 there; many teams switch it off.

            ### Transactions
            `@Transactional` on a service method opens a transaction, commits on normal return and rolls back on a `RuntimeException` or `Error`. A **checked** exception commits unless you add `rollbackFor = Exception.class`. `readOnly = true` lets Hibernate skip dirty checking. The default isolation is the database's own (READ COMMITTED for PostgreSQL).

            Two users booking the last Tatkal seat at once: with **optimistic locking**, `@Version` makes the second update affect 0 rows, and Hibernate throws `OptimisticLockException`; you retry or tell the user. **Pessimistic locking** (`@Lock(LockModeType.PESSIMISTIC_WRITE)`, i.e. `SELECT ... FOR UPDATE`) blocks the second transaction until the first finishes. Optimistic suits rare conflicts; pessimistic suits hot rows. A unique constraint in the database is the final safety net either way.

            ### When to write plain SQL
            Reports with grouping and window functions, bulk updates of a million rows, and queries tuned for an index are clearer and faster in SQL. Use Spring's `JdbcClient` (6.1+) or `JdbcTemplate`, jOOQ for type-safe SQL, or a native `@Query`. ORM for rich domain writes, SQL for reads that look like reports is a common split.

            Use it when: any service that stores data. Interviews almost always ask SQL injection, N+1, lazy vs eager and @Transactional rollback.
        """),
        interview=[
            card("How does PreparedStatement prevent SQL injection?",
                 "The SQL with ? placeholders is sent separately from the values, so the database never parses a value as SQL. Concatenating input into the query string lets input change the query's structure.",
                 twists=["Can you use a ? placeholder for a table name or ORDER BY column? What do you do instead?",
                         "Is a JPQL query built with string concatenation safe because it's JPA?"], trap=True),
            card("What is the N+1 select problem and how do you fix it?",
                 "Loading N parents with one query and then touching a lazy relationship on each fires N more queries. Fix it with JOIN FETCH, an @EntityGraph, batch fetching, or a DTO projection that joins in one query.",
                 twists=["Would switching the relationship to EAGER fix N+1?"]),
            card("Which exceptions make @Transactional roll back by default?",
                 "Unchecked ones: RuntimeException and its subclasses, and Error. A checked exception commits the transaction unless you set rollbackFor.",
                 twists=["A method throws IOException after saving a row. Is the row saved?"], trap=True),
            card("Why use a connection pool, and what happens when connections leak?",
                 "Opening a database connection is expensive, so a pool reuses a few open ones. If code doesn't close (return) them, the pool runs dry and requests wait and time out even though the database is idle.",
                 twists=["Would raising the pool size from 10 to 500 make the app faster?"]),
            card("Optimistic vs pessimistic locking: when do you use each?",
                 "Optimistic locking uses a @Version column and fails the second writer at commit; it is cheap when conflicts are rare. Pessimistic locking (SELECT ... FOR UPDATE) blocks others while you hold the row; it suits hot rows with frequent conflicts.",
                 twists=["Design seat booking so two users can never get the same seat."]),
            card("What's the difference between JPA, Hibernate and Spring Data JPA?",
                 "JPA is the specification (interfaces and annotations). Hibernate is an implementation of it. Spring Data JPA builds repositories on top, generating queries from method names and reducing boilerplate.",
                 twists=["You change a managed entity's field and never call save(). Is it written to the database?"]),
        ],
        checks=[
            predict("""
                String input = "x' OR '1'='1";
                String sql = "SELECT * FROM users WHERE upi_id = '" + input + "'";
                System.out.println(sql);
                """, ["SELECT * FROM users WHERE upi_id = 'x' OR '1'='1'", "SELECT * FROM users WHERE upi_id = 'x\\' OR \\'1\\'=\\'1'",
                      "SELECT * FROM users WHERE upi_id = ?", "Error: CompileError"], 0,
                    "The quote in the input closes the string early and the rest becomes SQL: a condition that is true for every row."),
            predict("""
                public class Main {
                    record Res(String name) implements AutoCloseable {
                        public void close() { System.out.println(name + " closed"); }
                    }
                    public static void main(String[] args) {
                        try (Res con = new Res("connection"); Res ps = new Res("statement")) {
                            try (Res rs = new Res("resultset")) {
                                System.out.println("reading");
                            }
                        }
                    }
                }
                """, ["reading\nresultset closed\nstatement closed\nconnection closed",
                      "reading\nconnection closed\nstatement closed\nresultset closed",
                      "resultset closed\nstatement closed\nconnection closed\nreading",
                      "reading\nresultset closed"], 0,
                    "try-with-resources closes in reverse order of opening, inner block first: exactly what JDBC needs."),
            predict("""
                int orders = 5;
                int batch = 2;
                System.out.println("lazy: " + (1 + orders));
                System.out.println("batch: " + (1 + (orders + batch - 1) / batch));
                System.out.println("join fetch: " + 1);
                """, ["lazy: 6\nbatch: 4\njoin fetch: 1", "lazy: 5\nbatch: 3\njoin fetch: 1", "lazy: 6\nbatch: 3\njoin fetch: 1", "lazy: 6\nbatch: 6\njoin fetch: 2"], 0,
                    "N+1 is one query for orders plus one per order. Batch size 2 loads customers in ceil(5/2) = 3 extra queries. JOIN FETCH needs one.",
                    prompt="Five orders, each with a lazy customer. This counts queries for three strategies. What prints?"),
            predict("""
                List<Throwable> errors = List.of(new IllegalStateException(), new java.io.IOException(), new OutOfMemoryError());
                for (Throwable t : errors) {
                    boolean rollback = t instanceof RuntimeException || t instanceof Error;
                    System.out.println(t.getClass().getSimpleName() + " " + (rollback ? "rollback" : "commit"));
                }
                """, ["IllegalStateException rollback\nIOException commit\nOutOfMemoryError rollback",
                      "IllegalStateException rollback\nIOException rollback\nOutOfMemoryError rollback",
                      "IllegalStateException commit\nIOException commit\nOutOfMemoryError rollback",
                      "IllegalStateException rollback\nIOException commit\nOutOfMemoryError commit"], 0,
                    "This is @Transactional's default rule: roll back on unchecked exceptions and errors, commit on checked ones.",
                    prompt="This applies @Transactional's default rollback rule. What prints?"),
            concept("What is the default fetch type of `@ManyToOne` in JPA?",
                    ["EAGER", "LAZY", "It depends on the database", "There is no default"], 0,
                    "To-one relationships default to EAGER and to-many to LAZY. Many teams set to-one LAZY explicitly."),
            concept("A controller returns an `Order` entity after the service's transaction ended, and Jackson touches `order.getLines()`. What happens (open-in-view off)?",
                    ["LazyInitializationException", "Lines are loaded with a new transaction", "An empty list is returned", "A compile error"], 0,
                    "The lazy collection needs an open session. Fetch what you need inside the transaction or return a DTO."),
            review("An AI wrote this repository method. What's the problem?", """
                public List<User> search(String name) {
                    String sql = "SELECT * FROM users WHERE name LIKE '%" + name + "%'";
                    return jdbcTemplate.query(sql, userMapper);
                }
                """, ["Line 2: user input is concatenated into SQL, so it allows SQL injection",
                      "Line 3: jdbcTemplate.query can't take a mapper", "LIKE doesn't work with %", "Nothing is wrong"], 0,
                     "Use a placeholder and bind \"%\" + name + \"%\" as the value: `WHERE name LIKE ?`."),
            review("An AI wrote this DAO. The service runs fine for an hour and then every request times out. Why?", """
                public long balance(String upiId) throws SQLException {
                    Connection con = dataSource.getConnection();
                    PreparedStatement ps = con.prepareStatement("SELECT balance FROM wallets WHERE upi_id = ?");
                    ps.setString(1, upiId);
                    ResultSet rs = ps.executeQuery();
                    rs.next();
                    return rs.getLong(1);
                }
                """, ["Connections are never closed, so the pool runs out; use try-with-resources",
                      "Line 4: parameter index must be 0", "Line 6: rs.next() is not needed", "Nothing is wrong"], 0,
                     "Every call borrows a pooled connection and never returns it. After the pool is empty, callers wait until they time out."),
            scenario("Two users book the last seat on a train at the same moment and both get a confirmation. You use JPA. Which fix fits rare conflicts best?",
                     ["Add a @Version field (optimistic locking) and retry or reject on OptimisticLockException",
                      "Add Thread.sleep before saving", "Mark the method synchronized", "Use EAGER fetching"], 0,
                     "synchronized fails across multiple app servers. A version column lets the database detect the second, stale update."),
            fill("Fill in so the first placeholder gets the UPI id.", """
                PreparedStatement ps = con.prepareStatement("SELECT * FROM payments WHERE upi_id = ? AND status = ?");
                ps.setString(____, upiId);
                """, ["1", "0", "\"upi_id\"", "-1"], 0,
                 "JDBC parameter indexes start at 1, unlike Java arrays."),
            order("Put the JDBC steps in order.", [
                "Get a Connection from the DataSource",
                "Prepare the statement with ? placeholders",
                "Bind the values with setString/setLong",
                "Execute the query",
                "Loop over the ResultSet with rs.next()",
            ], "Connect, prepare, bind, execute, read. try-with-resources then closes everything in reverse."),
        ],
        hook=hook(
            "A PreparedStatement is a printed railway form with boxes. Whatever a passenger writes in the Name box stays a name, even 'cancel all bookings'. Building SQL with + is letting them write the form themselves.",
            "Bind values, close connections, count your queries, roll back on runtime exceptions.",
        ),
    ),
    topic(
        "java-eco-logging", "Logging and observability", "core", 2, 4, 20,
        covers=[
            "SLF4J (the facade) and Logback/Log4j2 (the implementations); one logger per class; Log4Shell as the historic lesson",
            "Log levels (TRACE to ERROR), {} placeholders vs string concatenation, logging exceptions, and structured (JSON) logs",
            "MDC for request ids: a thread-local map, clearing it, and copying it to other threads",
            "Metrics with Micrometer: counters, timers, gauges, tags and cardinality, Actuator and Prometheus",
            "Tracing basics: traces, spans, trace ids across services (W3C traceparent, OpenTelemetry)",
            "Never log secrets: passwords, OTPs, tokens, card and Aadhaar numbers; masking; record toString leaks",
        ],
        brief=md("""
            - Code logs through **SLF4J** (`LoggerFactory.getLogger(MyClass.class)`); **Logback** (Spring Boot's default) or **Log4j2** writes the output.
            - Levels: `TRACE < DEBUG < INFO < WARN < ERROR`. Production usually runs at INFO.
            - Write `log.info("order {} paid {}", id, amount)`, not `"order " + id`: the message isn't built when the level is off. Pass the exception last to get its stack trace.
            - **Structured logs** (JSON with fields) let tools filter by `orderId` instead of grepping.
            - **MDC** is a thread-local map; put a request id in it and every log line shows it. Clear it in `finally`; copy it into pool threads.
            - **Micrometer** records metrics (counters, timers, gauges) for Prometheus. Never tag by user id.
            - **Tracing** follows one request across services with a trace id.
            - **Trap:** logging a whole request object can print passwords or OTPs; records' `toString` includes every field.
        """),
        deep=md("""
            ### SLF4J and its backends
            ```java
            private static final Logger log = LoggerFactory.getLogger(PaymentService.class);

            log.info("UPI payment {} started for {} paise", txnId, amountPaise);
            log.error("UPI payment {} failed", txnId, e);   // exception last: full stack trace
            ```
            SLF4J is a **facade**: your code and your libraries log through one API, and you pick a backend at deploy time (Logback, Log4j2, or `java.util.logging` through a bridge). Bridges such as `jul-to-slf4j` route old APIs into the same output.

            The history lesson every Java interviewer knows: **Log4Shell** (CVE-2021-44228, December 2021). Log4j 2 versions up to 2.14.1 expanded `${jndi:ldap://...}` lookups inside logged messages, so an attacker who got a string into a log (a username, a User-Agent header) could make the server load and run remote code. Patching took weeks across the industry; the fix is Log4j 2.17.1 or later. Logging is input processing too.

            ### Levels and cost
            | Level | Use for |
            |---|---|
            | ERROR | a failed operation someone must look at |
            | WARN | something odd that recovered (a retry succeeded) |
            | INFO | business events: order placed, payout sent |
            | DEBUG / TRACE | details for developers, off in production |

            With `{}` placeholders, SLF4J formats the message only if the level is enabled. The **arguments are still evaluated**: `log.debug("cart {}", cart.toJson())` runs `toJson()` every time. Guard costly work with `if (log.isDebugEnabled())` or use SLF4J 2's fluent API with a supplier: `log.atDebug().setMessage("cart {}").addArgument(() -> cart.toJson()).log()`. Levels can be changed at run time through Spring Boot Actuator's `/actuator/loggers` endpoint.

            **Structured logging** writes each line as JSON (`{"level":"INFO","orderId":"A17","amount":500,...}`). Spring Boot 3.4+ can do it with one property (`logging.structured.format.console=ecs`); before that, logstash-logback-encoder was the usual choice. Log aggregators (ELK, Loki, Datadog) can then filter and count by field.

            ### MDC: one id for one request
            ```java
            // in a servlet filter
            try {
                MDC.put("requestId", header != null ? header : UUID.randomUUID().toString());
                chain.doFilter(req, res);
            } finally {
                MDC.clear();
            }
            ```
            With `%X{requestId}` in the log pattern, every line written while handling the request carries the id. MDC is stored in a `ThreadLocal`, which has two consequences. Work handed to another thread (an executor, `CompletableFuture.supplyAsync`) sees an empty MDC unless you copy it: `var ctx = MDC.getCopyOfContextMap();` then `MDC.setContextMap(ctx)` inside the task, or a Spring `TaskDecorator`. And pool threads are reused, so a value never cleared shows up in the next, unrelated request.

            ### Metrics with Micrometer
            Logs tell stories; metrics count. Micrometer is "SLF4J for metrics": one API, many backends.
            ```java
            Counter failed = Counter.builder("payments.failed").tag("bank", "SBI").register(registry);
            Timer timer = registry.timer("payments.latency", "method", "upi");
            timer.record(() -> gateway.charge(req));
            ```
            - **Counter** only goes up (requests, failures). **Timer** measures duration and count. **Gauge** samples a current value (queue size, pool connections in use).
            - Tags split a metric (`bank=SBI`). Each tag combination is a separate time series, so tags must have few values: `status` yes, `userId` or `orderId` never (high **cardinality** can take a monitoring system down).
            - Spring Boot Actuator exposes `/actuator/prometheus` for Prometheus to scrape, and Grafana draws the dashboards. Watch the RED signals per endpoint: Rate, Errors, Duration.

            ### Tracing basics
            One checkout touches the gateway, cart, payment and notification services. A **trace** is the whole journey; each step is a **span** with a start, an end and a parent. The trace id travels in the W3C `traceparent` HTTP header (and in Kafka message headers). Spring Boot 3 uses Micrometer Tracing with an OpenTelemetry or Brave bridge, puts `traceId`/`spanId` into the MDC automatically, and exports spans to Zipkin, Jaeger or Tempo. Sampling (say 10% of requests) keeps the cost down.

            ### Never log secrets
            Passwords, OTPs, session tokens, API keys, full card numbers (PCI DSS forbids storing them) and Aadhaar numbers must never reach a log; logs are copied to many systems and kept for months. Watch out for:
            - `log.info("login {}", request)` where `record LoginRequest(String phone, String otp)`: a record's generated `toString` prints every component. Override `toString` or log chosen fields.
            - Logging full HTTP headers (`Authorization`) or request bodies in a debug filter left on in production.
            - Exception messages that echo input. Mask what you must show: `************1111`.

            Use it when: every service you deploy. Interviews ask why SLF4J, placeholders vs concatenation, MDC across threads, and logs vs metrics vs traces.
        """),
        interview=[
            card("Why do Java projects log through SLF4J instead of using Logback or Log4j directly?",
                 "SLF4J is a facade: application code and libraries share one logging API, and the backend can be chosen or swapped at deploy time without code changes. Bridges route other logging APIs into the same backend.",
                 twists=["What was Log4Shell, and what does it teach about logging user input?"]),
            card("What's the difference between `log.debug(\"x=\" + x)` and `log.debug(\"x={}\", x)`?",
                 "Concatenation builds the string every time, even when DEBUG is off. The placeholder version only formats when DEBUG is enabled. Arguments are still evaluated in both, so expensive calls need a level check or a supplier.",
                 twists=["`log.debug(\"cart {}\", cart.toJson())` is slow in production with DEBUG off. Why?"], trap=True),
            card("How do you get a request id on every log line, and what breaks with thread pools?",
                 "Put it in the MDC in a filter and print it with %X{requestId}; clear it in finally. The MDC is thread-local, so tasks on other threads don't see it unless you copy the context map in, and reused pool threads keep stale values if you don't clear them.",
                 twists=["A log line for request B shows request A's id. What happened?"]),
            card("Logs, metrics and traces: what is each for?",
                 "Logs record individual events with detail. Metrics are cheap numeric aggregates over time (rates, latencies) for dashboards and alerts. Traces follow one request across services to show where time went or what failed.",
                 twists=["Why is tagging a Micrometer metric with userId a bad idea?"]),
            card("What must never be logged, and how do you prevent it?",
                 "Passwords, OTPs, tokens, API keys, full card numbers and national ids. Log selected fields instead of whole objects, override toString on sensitive types, mask values, and keep debug body logging off in production.",
                 twists=["A record `LoginRequest(String phone, String otp)` is logged with {}. What appears in the log?"], trap=True),
        ],
        checks=[
            predict("""
                import java.util.function.Supplier;
                import java.util.logging.*;

                public class Main {
                    public static void main(String[] args) {
                        Logger log = Logger.getLogger("payments");
                        log.setUseParentHandlers(false);
                        Handler out = new Handler() {
                            public void publish(LogRecord r) { System.out.println(r.getLevel() + " " + r.getMessage()); }
                            public void flush() {}
                            public void close() {}
                        };
                        out.setLevel(Level.ALL);
                        log.addHandler(out);
                        log.setLevel(Level.INFO);
                        log.fine("cache hit");
                        log.info("payment started");
                        log.warning("retrying bank call");
                    }
                }
                """, ["INFO payment started\nWARNING retrying bank call", "FINE cache hit\nINFO payment started\nWARNING retrying bank call",
                      "WARNING retrying bank call", "INFO payment started"], 0,
                    "The logger's level is INFO, so FINE (like DEBUG) is dropped and INFO and above are published.",
                    prompt="This uses the JDK's own java.util.logging. What prints?"),
            predict("""
                import java.util.function.Supplier;
                import java.util.logging.*;

                public class Main {
                    public static void main(String[] args) {
                        Logger log = Logger.getLogger("cart");
                        log.setUseParentHandlers(false);
                        log.setLevel(Level.INFO);
                        int[] calls = {0};
                        Supplier<String> toJson = () -> { calls[0]++; return "{...}"; };
                        log.fine("cart " + toJson.get());
                        log.fine(toJson);
                        System.out.println("toJson ran " + calls[0] + " time(s)");
                    }
                }
                """, ["toJson ran 1 time(s)", "toJson ran 0 time(s)", "toJson ran 2 time(s)", "Error: CompileError"], 0,
                    "Concatenation evaluates toJson before the logger can check the level. The Supplier version is only called if FINE is enabled, so it never runs.",
                    prompt="FINE is disabled. How many times does toJson run?"),
            predict("""
                ThreadLocal<String> requestId = new ThreadLocal<>();
                requestId.set("req-42");
                Thread worker = new Thread(() -> System.out.println("worker sees " + requestId.get()));
                worker.start();
                worker.join();
                System.out.println("main sees " + requestId.get());
                """, ["worker sees null\nmain sees req-42", "worker sees req-42\nmain sees req-42", "worker sees req-42\nmain sees null", "Error: NullPointerException"], 0,
                    "MDC is built on a ThreadLocal like this one. A new thread starts with no value, which is why async work loses the request id unless you copy it.",
                    prompt="MDC works like this ThreadLocal. What prints?"),
            predict("""
                ThreadLocal<String> requestId = new ThreadLocal<>();
                var pool = java.util.concurrent.Executors.newSingleThreadExecutor();
                pool.submit(() -> requestId.set("req-1")).get();
                pool.submit(() -> System.out.println("next task sees " + requestId.get())).get();
                pool.shutdown();
                """, ["next task sees req-1", "next task sees null", "Error: IllegalStateException", "next task sees req-2"], 0,
                    "The pool reuses its one thread, and the first task never cleared its value. That is how one request's id leaks into another's logs; always clear MDC in finally.",
                    prompt="Two tasks run one after another on a single pooled thread. What prints?"),
            predict("""
                String line = "card=4111111111111111 amount=500";
                System.out.println(line.replaceAll("\\\\d{12}(\\\\d{4})", "************$1"));
                """, ["card=************1111 amount=500", "card=4111111111111111 amount=500", "card=************ amount=500", "card=1111 amount=500"], 0,
                    "The regex matches 16 digits, keeps the last four in group 1 and replaces the rest. Mask before logging, never after."),
            concept("Which Micrometer tag is safe to add to `http.requests`?",
                    ["status (200, 400, 500...)", "userId", "orderId", "the full request URL with query string"], 0,
                    "Each distinct tag value creates a new time series. Use tags with a small, fixed set of values."),
            review("An AI added this log line to a login endpoint. What's the problem?", """
                public record LoginRequest(String phone, String otp) {}

                @PostMapping("/login")
                ResponseEntity<Token> login(@RequestBody LoginRequest req) {
                    log.info("login attempt {}", req);
                    return ResponseEntity.ok(auth.verify(req));
                }
                """, ["Line 5: the record's toString prints the OTP into the logs",
                      "Line 5: {} doesn't work with records", "Line 1: records can't be request bodies", "Nothing is wrong"], 0,
                     "A record's generated toString includes every component. Log only the masked phone, or override toString."),
            review("An AI wrote this async handler. What goes missing from the logs?", """
                MDC.put("requestId", id);
                CompletableFuture.runAsync(() -> {
                    log.info("sending invoice email");
                    mailer.send(invoice);
                });
                MDC.clear();
                """, ["The async task runs on another thread, so its log line has no requestId",
                      "MDC.clear() also cancels the email", "runAsync can't log", "Nothing is wrong"], 0,
                     "Capture MDC.getCopyOfContextMap() before submitting and set it (then clear it) inside the task."),
            scenario("Checkout is slow sometimes. It calls cart, pricing, payment and notification services. Which tool shows which service took the time for one slow request?",
                     ["Distributed tracing (one trace id, a span per service)", "A counter of total requests", "Grepping each service's logs by timestamp", "Raising all log levels to DEBUG"], 0,
                     "A trace links the spans of one request across services with their timings."),
            fill("Fill in so SLF4J only formats the message when INFO is enabled.", """
                log.info("refund ____ issued for order {}", amountPaise, orderId);
                """, ["{}", "%s", "+ amountPaise +", "$1"], 0,
                 "SLF4J uses {} placeholders filled in order by the arguments."),
            order("Put the request-id filter steps in order.", [
                "Read the X-Request-Id header (or make a new UUID)",
                "MDC.put(\"requestId\", id)",
                "chain.doFilter(request, response)",
                "MDC.clear() in a finally block",
            ], "Set the id before handling the request and always clear it afterwards, because the thread will serve another request."),
        ],
        hook=hook(
            "A log is a train's journey diary, metrics are the station display boards, and a trace is the PNR status that follows one passenger through every station. The PNR (request id) must be written on every page.",
            "Placeholders not +, a request id on every line, few-valued tags, no secrets.",
        ),
    ),
    topic(
        "java-eco-spring-depth", "Spring in depth: AOP, transactions and security", "interview", 3, 6, 32,
        covers=[
            "Proxies and AOP: JDK dynamic proxies vs CGLIB subclasses, aspects, advice (@Around) and pointcuts, what can't be proxied (final, private)",
            "@Transactional propagation (REQUIRED, REQUIRES_NEW, NESTED...), UnexpectedRollbackException, and the self-invocation trap (also @Async, @Cacheable)",
            "Spring Security filter chain basics: DelegatingFilterProxy, SecurityFilterChain, authentication vs authorization, 401 vs 403, CSRF, method security",
            "Validation with Bean Validation: @Valid, @NotBlank/@Positive/@Size, @Validated, custom constraints, where validation belongs",
            "Exception handling with @RestControllerAdvice, @ExceptionHandler and ProblemDetail",
            "Testing Spring with slices: @WebMvcTest + MockMvc, @DataJpaTest, @SpringBootTest, @MockitoBean, context caching",
        ],
        brief=md("""
            - Spring adds `@Transactional`, `@Cacheable`, `@Async` and security by wrapping your bean in a **proxy**; callers get the proxy, which runs extra code around the real method.
            - **Self-invocation trap**: `this.save()` inside the same class skips the proxy, so its `@Transactional` is ignored.
            - Proxies can't intercept `final` or `private` methods. Spring Boot uses CGLIB subclass proxies by default.
            - Propagation: `REQUIRED` (default) joins the current transaction; `REQUIRES_NEW` suspends it and starts its own.
            - Spring Security is a chain of servlet filters. **401** = not authenticated, **403** = authenticated but not allowed.
            - `@Valid @RequestBody` runs Bean Validation (`@NotBlank`, `@Positive`) and returns 400 on failure.
            - `@RestControllerAdvice` + `@ExceptionHandler` turn exceptions into clean error responses (`ProblemDetail`).
            - Test slices: `@WebMvcTest` (controllers + MockMvc), `@DataJpaTest` (repositories), `@SpringBootTest` (everything).
            - **Trap:** catching an inner `REQUIRED` method's exception doesn't save the transaction: commit fails with `UnexpectedRollbackException`.
        """),
        deep=md("""
            ### Proxies are how Spring adds behaviour
            ```java
            @Service
            class PaymentService {
                @Transactional
                public void pay(Payment p) { ... }
            }
            ```
            Spring doesn't change your class. At start-up it sees `@Transactional` and registers a **proxy** in the context instead of the bare bean. Every caller that got `PaymentService` injected holds the proxy, which begins a transaction, calls the real `pay`, and commits or rolls back. Two kinds exist:
            - **JDK dynamic proxy**: implements the bean's interfaces (`java.lang.reflect.Proxy`).
            - **CGLIB proxy**: a generated subclass that overrides methods. Spring Boot uses it by default. A subclass can't override `final` methods, and `private` methods aren't visible, so annotations on them do nothing.

            **AOP** vocabulary: an **aspect** is a class of cross-cutting code, **advice** is what runs (`@Before`, `@AfterReturning`, `@AfterThrowing`, `@After`, `@Around`), a **pointcut** chooses which methods (`execution(* com.shop..*Service.*(..))`), and a **join point** is one method call. Spring AOP intercepts only external calls to public methods of Spring beans; full AspectJ weaving can do more.

            ```java
            @Aspect @Component
            class TimingAspect {
                @Around("@annotation(Timed)")
                Object time(ProceedingJoinPoint jp) throws Throwable {
                    long t0 = System.nanoTime();
                    try { return jp.proceed(); }
                    finally { log.info("{} took {} us", jp.getSignature(), (System.nanoTime() - t0) / 1000); }
                }
            }
            ```

            ### Self-invocation
            ```java
            public void importStatement(List<Txn> rows) {
                for (Txn t : rows) saveOne(t);       // this.saveOne(): no proxy, no transaction
            }
            @Transactional(propagation = Propagation.REQUIRES_NEW)
            public void saveOne(Txn t) { ... }
            ```
            The call goes straight from the real object to itself, never through the proxy. The same applies to `@Async` (runs synchronously) and `@Cacheable` (never caches). Fixes: move `saveOne` into another bean (cleanest), use `TransactionTemplate` for programmatic control, or inject the proxy of yourself lazily.

            ### Propagation
            | Propagation | If a transaction exists | If none exists |
            |---|---|---|
            | REQUIRED (default) | join it | start one |
            | REQUIRES_NEW | suspend it, start a new one | start one |
            | NESTED | savepoint inside it (JDBC) | start one |
            | SUPPORTS | join | run without |
            | MANDATORY | join | throw |
            | NOT_SUPPORTED / NEVER | suspend / throw | run without |

            An audit record that must survive the order failing uses `REQUIRES_NEW`. The famous trap: `placeOrder` (REQUIRED) calls `reserveStock` (REQUIRED, another bean), which throws a runtime exception. `placeOrder` catches it and carries on. But both share one transaction, which the inner proxy has already marked **rollback-only**, so the final commit throws `UnexpectedRollbackException`. If the inner failure is recoverable, give it `REQUIRES_NEW` or don't let it throw.

            ### Spring Security filter chain
            The servlet container calls `DelegatingFilterProxy`, which hands the request to Spring's `FilterChainProxy`, which picks the first matching `SecurityFilterChain`. Inside, ordered filters handle CORS, CSRF, reading credentials (form login, HTTP Basic, a bearer JWT), translating security exceptions, and finally **authorization**. A successful login puts an `Authentication` in the `SecurityContextHolder` (thread-local by default).

            ```java
            @Bean
            SecurityFilterChain api(HttpSecurity http) throws Exception {
                return http
                    .csrf(csrf -> csrf.disable())          // only for stateless token APIs
                    .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                    .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/actuator/health").permitAll()
                        .requestMatchers("/admin/**").hasRole("ADMIN")
                        .anyRequest().authenticated())
                    .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
                    .build();
            }
            ```
            Spring Security 6 removed `WebSecurityConfigurerAdapter`; you declare `SecurityFilterChain` beans like this. Passwords are stored with a `PasswordEncoder` such as BCrypt, never plain or MD5. Keep CSRF protection on for browser apps that use session cookies. `@EnableMethodSecurity` plus `@PreAuthorize("hasRole('ADMIN')")` guards service methods, again through a proxy.

            ### Validation and errors
            ```java
            record CreateOrder(@NotBlank String upiId,
                               @Positive long amountPaise,
                               @Size(max = 20) List<@Valid Line> lines) {}

            @PostMapping
            OrderDto create(@Valid @RequestBody CreateOrder req) { ... }
            ```
            Spring Boot 3 uses the `jakarta.validation` package (Hibernate Validator). A failure throws `MethodArgumentNotValidException`, which becomes a 400. `@Validated` on a class enables checks on method parameters such as `@PathVariable @Min(1) long id`. Write a custom annotation with a `ConstraintValidator` for rules like "valid IFSC code". Format checks belong at the edge; business rules ("balance must cover the amount") belong in the service.

            ```java
            @RestControllerAdvice
            class ApiErrors {
                @ExceptionHandler(InsufficientBalanceException.class)
                ProblemDetail balance(InsufficientBalanceException e) {
                    ProblemDetail pd = ProblemDetail.forStatusAndDetail(HttpStatus.UNPROCESSABLE_ENTITY, e.getMessage());
                    pd.setTitle("Insufficient balance");
                    return pd;
                }
            }
            ```
            Spring picks the handler whose exception type is closest to the thrown one. `ProblemDetail` follows the RFC 9457 error format. Never send stack traces to clients.

            ### Testing with slices
            - `@WebMvcTest(OrderController.class)`: only the web layer; drive it with `MockMvc` and replace services with `@MockitoBean` (Boot 3.4+; older code uses the now-deprecated `@MockBean`).
            - `@DataJpaTest`: entities and repositories only, each test rolled back; pair with Testcontainers for a real PostgreSQL.
            - `@SpringBootTest`: the whole context, optionally on a random port. Slowest; Spring caches contexts between tests with the same configuration, and every different set of mocked beans forces a new one.

            ```java
            mvc.perform(post("/api/v1/orders").contentType(MediaType.APPLICATION_JSON)
                    .content("{\\"upiId\\":\\"asha@okaxis\\",\\"amountPaise\\":0}"))
               .andExpect(status().isBadRequest());
            ```

            Use it when: senior Java interviews and real debugging. "Why didn't my @Transactional work?" is almost always self-invocation, a private or final method, or a checked exception.
        """),
        interview=[
            card("Why does `@Transactional` sometimes do nothing?",
                 "It works through a proxy. Calling the method from inside the same class (this.method()) bypasses the proxy; private and final methods can't be intercepted; the class must be a Spring bean; and a checked exception commits by default.",
                 twists=["@Async on a method called from the same class runs on the caller's thread. Why?",
                         "How would you fix self-invocation without moving the method to another class?"], trap=True),
            card("JDK dynamic proxy vs CGLIB: what's the difference?",
                 "A JDK proxy implements the target's interfaces and delegates to it; it can only be used through those interfaces. CGLIB generates a subclass that overrides methods, so it works without interfaces but can't intercept final methods or final classes. Spring Boot defaults to CGLIB.",
                 twists=["You inject the concrete class `PaymentServiceImpl` and get a BeanNotOfRequiredTypeException. Which proxy type is in use?"]),
            card("Explain REQUIRED vs REQUIRES_NEW with an example.",
                 "REQUIRED joins the caller's transaction, so everything commits or rolls back together. REQUIRES_NEW suspends the caller's transaction and runs in its own, committing independently: useful for an audit log that must survive the order failing.",
                 twists=["An inner REQUIRED method throws, the outer method catches it and returns normally. What happens at commit?"], trap=True),
            card("Walk through what happens to a request in Spring Security.",
                 "The servlet filter DelegatingFilterProxy hands it to FilterChainProxy, which selects a SecurityFilterChain. Filters authenticate the request (session, Basic, JWT) and store an Authentication in the SecurityContextHolder; the authorization filter then checks access rules. Failures give 401 (not authenticated) or 403 (not allowed).",
                 twists=["When is it safe to disable CSRF protection?"]),
            card("Where do you validate input in a Spring service?",
                 "Shape and format at the edge with Bean Validation on request DTOs (@Valid, @NotBlank, @Positive), returning 400. Business rules that need data, like balance checks or seat availability, in the service layer, returning domain errors mapped by @RestControllerAdvice.",
                 twists=["Your validation annotations on a nested list of items are ignored. What did you forget?"]),
            card("How do you test a controller without starting the whole application?",
                 "Use @WebMvcTest for that controller, MockMvc to send requests, and @MockitoBean to replace the services it calls. It loads only the web layer, so it's fast; use @SpringBootTest for full integration tests.",
                 twists=["Why can adding a different @MockitoBean to each test class make the test suite much slower?"]),
        ],
        checks=[
            predict("""
                import java.lang.reflect.Proxy;

                public class Main {
                    interface Payments { void pay(); void audit(); }
                    static class PaymentsImpl implements Payments {
                        public void pay() { System.out.println("pay"); audit(); }
                        public void audit() { System.out.println("audit"); }
                    }
                    public static void main(String[] args) {
                        Payments target = new PaymentsImpl();
                        Payments proxy = (Payments) Proxy.newProxyInstance(
                            Payments.class.getClassLoader(), new Class<?>[]{Payments.class},
                            (p, method, a) -> {
                                System.out.println("begin " + method.getName());
                                Object result = method.invoke(target, a);
                                System.out.println("commit " + method.getName());
                                return result;
                            });
                        proxy.pay();
                    }
                }
                """, ["begin pay\npay\naudit\ncommit pay", "begin pay\npay\nbegin audit\naudit\ncommit audit\ncommit pay",
                      "pay\naudit", "begin pay\npay\ncommit pay\naudit"], 0,
                    "Only the outer call goes through the proxy. Inside pay(), audit() is a plain call on the real object, so no transaction starts for it: the self-invocation trap.",
                    prompt="This JDK proxy works like Spring's transaction proxy. What prints?"),
            predict("""
                import java.util.*;
                import java.util.function.*;

                public class Main {
                    record Req(String path, String token) {}
                    public static void main(String[] args) {
                        Map<String, String> roles = Map.of("t-asha", "USER", "t-ravi", "ADMIN");
                        List<Function<Req, Integer>> chain = List.of(
                            r -> r.token() == null ? 401 : 0,
                            r -> roles.containsKey(r.token()) ? 0 : 401,
                            r -> r.path().startsWith("/admin") && !"ADMIN".equals(roles.get(r.token())) ? 403 : 0);
                        List<Req> reqs = List.of(new Req("/orders", "t-asha"), new Req("/admin/refunds", "t-asha"),
                                                 new Req("/admin/refunds", null), new Req("/admin/refunds", "t-ravi"));
                        for (Req r : reqs) {
                            int status = 200;
                            for (var filter : chain) {
                                int s = filter.apply(r);
                                if (s != 0) { status = s; break; }
                            }
                            System.out.println(r.path() + " " + status);
                        }
                    }
                }
                """, ["/orders 200\n/admin/refunds 403\n/admin/refunds 401\n/admin/refunds 200",
                      "/orders 200\n/admin/refunds 401\n/admin/refunds 403\n/admin/refunds 200",
                      "/orders 200\n/admin/refunds 403\n/admin/refunds 403\n/admin/refunds 200",
                      "/orders 200\n/admin/refunds 403\nError: NullPointerException"], 0,
                    "Like a security filter chain, the first filter to object ends the request. No token is 401 (who are you?); a known user without the role is 403 (not allowed). The null token never reaches the map lookup.",
                    prompt="A toy security filter chain. What prints?"),
            predict("""
                import java.util.*;

                public class Main {
                    static final Map<Class<?>, Integer> handlers = Map.of(
                        IllegalArgumentException.class, 400,
                        NoSuchElementException.class, 404,
                        RuntimeException.class, 500);
                    static int status(Throwable t) {
                        for (Class<?> c = t.getClass(); c != null; c = c.getSuperclass())
                            if (handlers.containsKey(c)) return handlers.get(c);
                        return 500;
                    }
                    public static void main(String[] args) {
                        System.out.println(status(new NumberFormatException()) + " "
                            + status(new InputMismatchException()) + " "
                            + status(new IllegalStateException()));
                    }
                }
                """, ["400 404 500", "500 500 500", "400 400 500", "400 500 500"], 0,
                    "Each exception maps to the handler for its closest superclass, the way @ExceptionHandler methods are chosen. InputMismatchException extends NoSuchElementException.",
                    prompt="This picks an error status like @RestControllerAdvice does. What prints?"),
            concept("`OrderService.place()` (REQUIRED) calls `stock.reserve()` on another bean (REQUIRED), which throws IllegalStateException. `place()` catches it and returns normally. What happens?",
                    ["The commit fails with UnexpectedRollbackException, because the shared transaction was marked rollback-only",
                     "The order commits and the stock change rolls back separately", "Everything commits", "reserve() runs in its own transaction"], 0,
                    "Both methods share one transaction. The inner proxy marked it rollback-only when the exception passed through it."),
            concept("Which method's `@Transactional` is applied when called from another bean, with Spring Boot's default CGLIB proxies?",
                    ["public void transfer()", "private void transfer()", "public final void transfer()", "None of them"], 0,
                    "A subclass proxy can't override private or final methods, so advice on them never runs."),
            concept("A logged-in user with role USER calls `/admin/refunds`. Which status should the API return?",
                    ["403 Forbidden", "401 Unauthorized", "404 Not Found", "400 Bad Request"], 0,
                    "The user is authenticated but not authorised. 401 means the server doesn't know who you are."),
            review("An AI wrote this service. Why are failed rows not saved separately as intended?", """
                @Service
                public class StatementImporter {
                    public void importAll(List<Txn> rows) {
                        for (Txn t : rows) {
                            try { saveOne(t); } catch (Exception e) { log.warn("skip {}", t.id()); }
                        }
                    }
                    @Transactional(propagation = Propagation.REQUIRES_NEW)
                    public void saveOne(Txn t) { repo.save(t); }
                }
                """, ["Line 5: saveOne is called on `this`, bypassing the proxy, so REQUIRES_NEW never applies",
                      "Line 8: REQUIRES_NEW should be REQUIRED", "Line 5: catch Exception should be catch Throwable", "Nothing is wrong"], 0,
                     "Self-invocation skips the transactional proxy. Move saveOne to another bean or use TransactionTemplate."),
            review("An AI wrote this request DTO and controller. A request with an empty UPI id is accepted. Why?", """
                public record CreatePayment(@NotBlank String upiId, @Positive long amountPaise) {}

                @PostMapping("/payments")
                PaymentDto create(@RequestBody CreatePayment req) {
                    return service.create(req);
                }
                """, ["Line 4: @Valid is missing before @RequestBody, so validation never runs",
                      "Line 1: records can't have validation annotations", "@NotBlank only works on lists", "Nothing is wrong"], 0,
                     "Constraint annotations are only checked when something triggers validation; @Valid on the parameter does it."),
            scenario("An audit row must be written even if placing the order fails and rolls back. The audit method is in a separate `AuditService` bean. What do you use?",
                     ["@Transactional(propagation = Propagation.REQUIRES_NEW) on the audit method",
                      "@Transactional(propagation = Propagation.MANDATORY)", "Call it from the same class", "readOnly = true"], 0,
                     "REQUIRES_NEW suspends the order's transaction and commits the audit independently."),
            fill("Fill in the annotation that turns this class's @ExceptionHandler methods into JSON error responses for every controller.", """
                @____
                class ApiErrors {
                    @ExceptionHandler(SeatTakenException.class)
                    ProblemDetail seat(SeatTakenException e) { ... }
                }
                """, ["RestControllerAdvice", "Service", "Transactional", "Valid"], 0,
                 "@RestControllerAdvice applies its handlers globally and writes return values as the response body."),
            order("Put the path of `POST /api/v1/orders` through a Spring Boot app in order.", [
                "Spring Security's filter chain authenticates the request",
                "DispatcherServlet picks the controller method",
                "@Valid checks the request body",
                "The transactional proxy opens a transaction around the service call",
                "The repository writes to the database",
            ], "Filters run before the DispatcherServlet; validation happens while binding arguments; the service proxy then manages the transaction."),
        ],
        hook=hook(
            "A Spring proxy is a receptionist at a bank branch. Visitors go through them, so they log the visit and open the ledger. But when the manager walks from one cabin to the next inside the branch, nobody at reception sees it.",
            "Advice runs only when a call enters through the proxy.",
        ),
    ),
    topic(
        "java-eco-microservices", "Microservices, messaging and Kafka basics", "interview", 3, 6, 32,
        covers=[
            "REST API design: resources, HTTP methods and which are idempotent, status codes, pagination, versioning, OpenAPI",
            "Service discovery and config: Eureka vs Kubernetes DNS, an API gateway, Spring Cloud Config, ConfigMaps and secrets",
            "Kafka topics, partitions, offsets and consumer groups: ordering per partition, keys, retention, at-most/at-least/exactly-once",
            "Idempotency and retries: Idempotency-Key, deduplicating consumers, exponential backoff with jitter, timeouts, the outbox pattern and sagas",
            "Circuit breakers (Resilience4j): closed, open, half-open, fallbacks and bulkheads",
            "Observability across services: trace ids in HTTP and Kafka headers, health probes, and when a modular monolith is the better choice",
        ],
        brief=md("""
            - REST: nouns for resources (`/api/v1/orders/{id}`), verbs from HTTP. GET, PUT and DELETE are **idempotent**; POST is not. Return 201 + `Location` on create, 409 on conflict, 429 when rate limited.
            - Services find each other via Kubernetes DNS or a registry (Eureka); config lives in ConfigMaps, secrets or a config server.
            - **Kafka**: a topic is split into **partitions**, each an ordered log with **offsets**. Same key → same partition → order kept per key.
            - A **consumer group** shares partitions: each partition goes to one consumer in the group. More consumers than partitions leaves some idle.
            - Delivery is usually **at-least-once**, so consumers must be **idempotent** (dedupe by event id). Clients send an `Idempotency-Key` for payments.
            - Retry only transient failures, with backoff, jitter and a timeout.
            - A **circuit breaker** stops calling a failing service for a while and fails fast.
            - **Trap:** retrying a POST /payments without an idempotency key can charge the customer twice.
        """),
        deep=md("""
            ### REST API design
            | Method | Meaning | Idempotent? | Typical success |
            |---|---|---|---|
            | GET /orders/17 | read | yes (and safe) | 200 |
            | POST /orders | create | **no** | 201 + Location |
            | PUT /orders/17 | replace | yes | 200 / 204 |
            | PATCH /orders/17 | partial update | not guaranteed | 200 |
            | DELETE /orders/17 | remove | yes | 204 |

            Idempotent means doing it twice leaves the same state as doing it once. Errors: 400 bad input, 401/403 auth, 404 missing, 409 conflict (seat already booked), 422 a valid request that breaks a business rule, 429 too many requests, 503 dependency down. Paginate large lists (cursor pagination stays stable while rows are added; offset pagination is simpler), version the API (`/v1/`), and publish an OpenAPI spec (springdoc generates it from controllers).

            ### Finding services and their config
            In a Kubernetes cluster you call `http://payment-service`; the cluster's DNS and Service objects route to healthy pods. Outside Kubernetes, Netflix's Eureka registry plus Spring Cloud LoadBalancer did the same on the client side. An **API gateway** (Spring Cloud Gateway, Kong, a cloud gateway) is the single entry point that routes, authenticates and rate-limits. Configuration lives outside the jar: Spring Cloud Config, Kubernetes ConfigMaps, and Secrets or a vault for credentials.

            ### Kafka in one page
            Kafka (built at LinkedIn, open-sourced in 2011) is a distributed, append-only log. A **topic** such as `payments` has several **partitions**; each partition is an ordered sequence, and every record gets an increasing **offset**. Records stay for the retention period whether or not anyone read them, so a new service can replay history.

            - The producer picks a partition by hashing the **key**. Use the order id or account id as the key and all events for that order stay in order. There is no ordering across partitions.
            - A **consumer group** (say `ledger`) divides the partitions among its members: each partition is read by exactly one member. Six partitions and eight consumers means two consumers sit idle, so partitions cap parallelism. Another group (`notifications`) independently reads everything: that is publish-subscribe.
            - Consumers **commit offsets** to remember progress. Commit before processing and a crash loses messages (**at-most-once**); commit after and a crash replays them (**at-least-once**, the usual choice). **Exactly-once** within Kafka needs the idempotent producer (on by default since Kafka 3.0) plus transactions; side effects outside Kafka still need idempotent handling.
            - Durability comes from replication: `acks=all` waits for the in-sync replicas. Kafka 4.0 (2025) runs without ZooKeeper, using its built-in KRaft mode.

            ```java
            kafka.send("payments", payment.orderId(), event);           // key = orderId

            @KafkaListener(topics = "payments", groupId = "ledger")
            void onPayment(PaymentEvent e) {
                if (processed.existsById(e.eventId())) return;          // duplicate delivery
                ledger.post(e);
                processed.save(new ProcessedEvent(e.eventId()));        // same DB transaction
            }
            ```

            ### Idempotency and retries
            Networks fail after the server did the work but before the client heard back. The client retries, and without care the customer pays twice. UPI avoids this with a unique transaction reference; your API does it with an `Idempotency-Key` header: store the key with the result under a unique constraint and return the stored result on a repeat.

            Retry only what can succeed next time (timeouts, 503), never a 400. Wait longer each time, `min(cap, base × 2^attempt)`, and add random **jitter** so a thousand clients don't retry in the same millisecond. Always set connect and read timeouts; a call with no timeout can hold a thread forever. Retries at every layer multiply (3 × 3 × 3 = 27 calls), so retry in one place.

            **Dual writes** are a classic bug: saving the order and then publishing to Kafka can do one without the other. The **outbox pattern** writes the event into an `outbox` table in the same database transaction, and a relay (or Debezium change-data-capture) publishes it. A business transaction spanning services is a **saga**: a series of local transactions with compensating actions (refund if shipping fails) instead of a distributed lock.

            ### Circuit breakers
            When the bank's API is down, waiting 30 seconds per call ties up every thread and the failure spreads. A circuit breaker (Resilience4j; Netflix Hystrix is retired) counts failures:
            - **Closed**: calls pass; failures are counted.
            - **Open**: after the failure rate crosses a threshold, calls fail immediately (or use a fallback such as "payment pending") for a cool-down period.
            - **Half-open**: a few trial calls go through; success closes the breaker, failure opens it again.

            Resilience4j also gives **bulkheads** (limit concurrent calls to one dependency) and rate limiters.

            ### Seeing across services
            Pass a trace id with every hop: the W3C `traceparent` header for HTTP and record headers for Kafka, so one search shows the whole checkout. Each service exposes health probes (`/actuator/health/liveness` and `/readiness`) for Kubernetes, metrics per endpoint, and logs that carry the trace id.

            Microservices buy independent deploys and scaling at the cost of network failures, eventual consistency and operational load. A small team usually ships faster with a **modular monolith** and splits a service out when a real need appears.

            Use it when: backend system-design and Java senior rounds; fintech and e-commerce interviews lean heavily on idempotency and Kafka ordering.
        """),
        interview=[
            card("Which HTTP methods are idempotent, and why does it matter?",
                 "GET, PUT, DELETE (and HEAD, OPTIONS) are idempotent: repeating them leaves the same state. POST is not, and PATCH isn't guaranteed. It matters because clients and proxies retry; non-idempotent operations need an idempotency key to be retried safely.",
                 twists=["DELETE /orders/17 returns 204 the first time and 404 the second. Is it still idempotent?",
                         "How would you make POST /payments safe to retry?"], trap=True),
            card("How does Kafka guarantee ordering?",
                 "Only within a partition. Records with the same key go to the same partition, so keying by order id keeps each order's events in sequence. Across partitions there is no order.",
                 twists=["You add partitions to a topic. What can happen to ordering for existing keys?"]),
            card("What is a consumer group, and what happens with more consumers than partitions?",
                 "Consumers in one group split the topic's partitions so each partition is processed by one member. Extra consumers beyond the partition count get nothing and stay idle; partitions set the maximum parallelism. Separate groups each receive every record.",
                 twists=["Two services both need every payment event. One group or two?"]),
            card("At-most-once, at-least-once, exactly-once: how do you get each with Kafka?",
                 "Commit offsets before processing for at-most-once (may lose); after processing for at-least-once (may duplicate). Exactly-once inside Kafka uses idempotent producers and transactions; for external side effects you still make consumers idempotent.",
                 twists=["Your consumer charged a card twice after a rebalance. Which guarantee were you running with, and what's the fix?"], trap=True),
            card("Explain the circuit breaker states.",
                 "Closed lets calls through and counts failures. When failures cross a threshold it opens and fails calls immediately for a cool-down, protecting threads and the struggling service. Then it goes half-open and lets a few trial calls decide whether to close or open again.",
                 twists=["How is a circuit breaker different from a retry, and why use both carefully together?"]),
            card("How do you keep a database write and a Kafka publish consistent?",
                 "Use the outbox pattern: write the business row and an outbox event in one local transaction, then a relay or CDC tool publishes outbox rows to Kafka. Consumers dedupe because the relay can publish an event more than once.",
                 twists=["Why not just call kafka.send() right after repository.save() inside @Transactional?"]),
        ],
        checks=[
            predict("""
                Map<String, String> done = new HashMap<>();
                int[] charges = {0};
                Function<String, String> pay = key -> done.computeIfAbsent(key, k -> "pay-" + (++charges[0]));
                System.out.println(pay.apply("k1") + " " + pay.apply("k1") + " " + pay.apply("k2"));
                System.out.println("charged " + charges[0]);
                """, ["pay-1 pay-1 pay-2\ncharged 2", "pay-1 pay-2 pay-3\ncharged 3", "pay-1 pay-1 pay-1\ncharged 1", "pay-1 pay-2 pay-2\ncharged 2"], 0,
                    "The retry with key k1 returns the stored result instead of charging again. That is how an Idempotency-Key works.",
                    prompt="Each call is a payment request with an idempotency key. What prints?"),
            predict("""
                long base = 100, cap = 1000;
                StringBuilder sb = new StringBuilder();
                for (int attempt = 0; attempt < 5; attempt++) {
                    sb.append(Math.min(cap, base << attempt)).append(' ');
                }
                System.out.println(sb.toString().trim());
                """, ["100 200 400 800 1000", "100 200 300 400 500", "100 200 400 800 1600", "100 100 100 100 100"], 0,
                    "Exponential backoff doubles the wait each attempt and stops at the cap. Real clients add random jitter on top."),
            predict("""
                List<List<String>> parts = List.of(new ArrayList<>(), new ArrayList<>(), new ArrayList<>());
                String[][] events = {{"order-1", "created"}, {"order-2", "created"}, {"order-1", "paid"},
                                     {"order-3", "created"}, {"order-1", "shipped"}, {"order-2", "paid"}};
                for (String[] e : events) {
                    parts.get(Math.floorMod(e[0].hashCode(), 3)).add(e[0] + ":" + e[1]);
                }
                for (int i = 0; i < 3; i++) System.out.println("p" + i + " " + parts.get(i));
                """, ["p0 [order-3:created]\np1 [order-1:created, order-1:paid, order-1:shipped]\np2 [order-2:created, order-2:paid]",
                      "p0 [order-1:created, order-2:created]\np1 [order-1:paid, order-3:created]\np2 [order-1:shipped, order-2:paid]",
                      "p0 [order-3:created]\np1 [order-1:shipped, order-1:paid, order-1:created]\np2 [order-2:paid, order-2:created]",
                      "p0 []\np1 [order-1:created, order-2:created, order-1:paid]\np2 [order-3:created, order-1:shipped, order-2:paid]"], 0,
                    "Partitioning by key keeps every event of one order in one partition, in the order sent. Events of different orders interleave only across partitions.",
                    prompt="A simplified partitioner sends order-1 to p1, order-2 to p2 and order-3 to p0. What prints?"),
            predict("""
                import java.util.StringJoiner;

                public class Main {
                    enum State { CLOSED, OPEN, HALF_OPEN }
                    static State state = State.CLOSED;
                    static int failures = 0, openedAt = 0;
                    static final int THRESHOLD = 3, COOLDOWN = 2;

                    static String call(int tick, boolean bankUp) {
                        if (state == State.OPEN) {
                            if (tick - openedAt < COOLDOWN) return "rejected";
                            state = State.HALF_OPEN;
                        }
                        if (bankUp) { state = State.CLOSED; failures = 0; return "ok"; }
                        failures++;
                        if (state == State.HALF_OPEN || failures >= THRESHOLD) { state = State.OPEN; openedAt = tick; }
                        return "failed";
                    }
                    public static void main(String[] args) {
                        boolean[] bank = {false, false, false, false, true, true};
                        StringJoiner out = new StringJoiner(" ");
                        for (int t = 0; t < bank.length; t++) out.add(call(t, bank[t]));
                        System.out.println(out);
                        System.out.println(state);
                    }
                }
                """, ["failed failed failed rejected ok ok\nCLOSED", "failed failed failed failed ok ok\nCLOSED",
                      "failed failed failed rejected rejected ok\nCLOSED", "failed failed failed rejected ok ok\nHALF_OPEN"], 0,
                    "Three failures open the breaker; the next call is rejected without touching the bank. After the cool-down a half-open trial succeeds and closes it.",
                    prompt="A minimal circuit breaker (threshold 3, cool-down 2 ticks). What prints?"),
            predict("""
                int partitions = 6;
                for (int consumers : new int[]{4, 8}) {
                    int[] load = new int[consumers];
                    for (int p = 0; p < partitions; p++) load[p % consumers]++;
                    long idle = Arrays.stream(load).filter(x -> x == 0).count();
                    System.out.println(consumers + " consumers: " + Arrays.toString(load) + " idle=" + idle);
                }
                """, ["4 consumers: [2, 2, 1, 1] idle=0\n8 consumers: [1, 1, 1, 1, 1, 1, 0, 0] idle=2",
                      "4 consumers: [2, 2, 1, 1] idle=0\n8 consumers: [1, 1, 1, 1, 1, 1, 1, 1] idle=0",
                      "4 consumers: [1, 1, 2, 2] idle=0\n8 consumers: [1, 1, 1, 1, 1, 1, 0, 0] idle=2",
                      "4 consumers: [2, 2, 2, 0] idle=1\n8 consumers: [1, 1, 1, 1, 1, 1, 0, 0] idle=2"], 0,
                    "Each partition goes to one consumer in the group. With more consumers than partitions, the extras get nothing.",
                    prompt="Six partitions are spread round-robin over a consumer group. What prints?"),
            concept("Which request can a client safely retry without an idempotency key?",
                    ["PUT /users/42/address with the full new address", "POST /payments", "POST /orders", "PATCH /wallet/balance with {\"add\": 100}"], 0,
                    "PUT replaces the resource, so repeating it gives the same state. The others create or add something each time."),
            review("An AI wrote this Kafka consumer loop. What can happen if the process crashes?", """
                while (true) {
                    var records = consumer.poll(Duration.ofMillis(500));
                    consumer.commitSync();
                    for (var r : records) {
                        ledger.post(r.value());
                    }
                }
                """, ["Line 3: offsets are committed before processing, so a crash mid-loop loses those records",
                      "Line 2: poll must use Duration.ZERO", "Line 5: records must be processed in reverse", "Nothing is wrong"], 0,
                     "Committing first is at-most-once. Process, then commit, and make ledger.post idempotent for the replays."),
            review("An AI added retries to a payment client. What is the most serious problem?", """
                for (int attempt = 1; attempt <= 3; attempt++) {
                    try {
                        return http.post("/v1/charges", chargeRequest);   // no idempotency key
                    } catch (TimeoutException e) {
                        log.warn("timeout, retrying");
                    }
                }
                """, ["A timeout may mean the charge succeeded; retrying a POST without an idempotency key can charge twice",
                      "Three attempts is too few", "The log level should be ERROR", "Nothing is wrong"], 0,
                     "Send the same Idempotency-Key on every attempt, and add backoff with jitter between attempts."),
            scenario("Saving an order and publishing `OrderPlaced` to Kafka sometimes does only one of the two. What's the standard fix?",
                     ["The outbox pattern: write the event to an outbox table in the same transaction and publish it from there",
                      "Publish first, then save", "Wrap both in synchronized", "Retry kafka.send() forever"], 0,
                     "A database transaction can't include Kafka. The outbox makes the event part of the same local commit."),
            fill("Fill in so all events of one order land in the same partition.", """
                kafka.send("orders", ____, event);
                """, ["event.orderId()", "UUID.randomUUID().toString()", "null", "System.nanoTime()"], 0,
                 "The record key decides the partition. A stable key per order keeps that order's events in sequence."),
            order("Put the circuit breaker's journey in order after the bank API goes down.", [
                "CLOSED: calls pass and failures are counted",
                "The failure rate crosses the threshold",
                "OPEN: calls fail fast with a fallback",
                "The cool-down period ends",
                "HALF_OPEN: a few trial calls go through",
                "Trials succeed, so it returns to CLOSED",
            ], "Closed until too many failures, open for a cool-down, then half-open trials decide."),
        ],
        hook=hook(
            "Kafka is a set of railway platforms. Every train for one route (key) always uses the same platform, so its coaches arrive in order. Each station team (consumer group) gets every train, but one platform has only one porter from each team.",
            "Key decides partition, partition decides order, consumers must handle repeats.",
        ),
    ),
]

MEDIA = {
    "java-eco-build": [
        diagram(
            "Two versions of one library: who wins?",
            "Your app declares guava 33.0 directly; an old SDK drags in guava 19.0 three levels down. Maven keeps the nearest declaration, "
            "so 33.0 goes on the classpath and 19.0 is evicted. Code inside old-auth that needs a 19.0-only method then fails at run time.",
            [
                box("app", "your app", 0, 1, "ledger-api", "name"),
                box("sdk", "payments-sdk 2.1", 1, 0, None, "plain"),
                box("guava33", "guava 33.0", 1, 2, "declared directly, depth 1", "object"),
                box("auth", "old-auth 1.4", 2, 0, None, "plain"),
                box("guava19", "guava 19.0", 3, 0, "depth 3: evicted", "muted"),
                box("cp", "classpath: guava 33.0", 3, 2, "nearest wins (Maven)", "accent"),
            ],
            [
                arrow("app", "sdk"), arrow("app", "guava33"), arrow("sdk", "auth"), arrow("auth", "guava19"),
                arrow("guava33", "cp", "chosen"), arrow("guava19", "cp", "loses", True),
            ],
        ),
    ],
    "java-eco-spring": [
        diagram(
            "The container builds and wires the beans",
            "The ApplicationContext creates each singleton bean once, starting from those with no dependencies, "
            "and passes each one into the constructor of the bean that needs it. Your classes never call new on their collaborators.",
            [
                box("ctx", "ApplicationContext", 0, 2, "creates every bean once", "accent"),
                box("ds", "HikariDataSource", 1, 4, "auto-configured", "object"),
                box("repo", "OrderRepository", 2, 3, "@Repository", "object"),
                box("svc", "OrderService", 3, 2, "@Service", "object"),
                box("ctrl", "OrderController", 4, 1, "@RestController", "object"),
            ],
            [
                arrow("ctx", "ds", None, True), arrow("ctx", "repo", None, True),
                arrow("ctx", "svc", None, True), arrow("ctx", "ctrl", None, True),
                arrow("ds", "repo", "injected"), arrow("repo", "svc", "injected"), arrow("svc", "ctrl", "injected"),
            ],
        ),
    ],
    "java-eco-spring-depth": [
        diagram(
            "Why this.audit() skips the transaction",
            "The controller holds the proxy, so pay() is wrapped in a transaction. Inside the real object, pay() calls audit() on `this`, "
            "which never passes through the proxy: audit()'s own @Transactional settings are ignored.",
            [
                box("caller", "OrderController", 0, 1, "holds the proxy", "name"),
                box("proxy", "PaymentService proxy", 2, 1, "begins and commits tx", "accent"),
                box("real", "PaymentService (real)", 4, 1, "pay() calls this.audit()", "object"),
                box("audit", "audit() @Transactional", 4, 3, "no proxy: no new tx", "muted"),
            ],
            [
                arrow("caller", "proxy", "pay()"), arrow("proxy", "real", "delegates"),
                arrow("real", "audit", "this.audit()", True),
            ],
        ),
    ],
    "java-eco-microservices": [
        diagram(
            "Keys, partitions and a consumer group",
            "The producer hashes each record's key to pick a partition, so one order's events stay in one partition, in order. "
            "In the ledger group each partition has exactly one reader; another group (say notifications) would read all three again.",
            [
                box("prod", "OrderService producer", 0, 2, "key = orderId", "name"),
                box("p0", "partition 0", 2, 1, "offsets 0, 1, 2 ...", "object"),
                box("p1", "partition 1", 2, 2, "offsets 0, 1, 2 ...", "object"),
                box("p2", "partition 2", 2, 3, "offsets 0, 1, 2 ...", "object"),
                box("ca", "ledger consumer A", 4, 1, "reads p0 and p1", "accent"),
                box("cb", "ledger consumer B", 4, 3, "reads p2", "accent"),
            ],
            [
                arrow("prod", "p0"), arrow("prod", "p1"), arrow("prod", "p2"),
                arrow("p0", "ca"), arrow("p1", "ca"), arrow("p2", "cb"),
            ],
        ),
    ],
}
