from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 14,
    "id": "algo-sd",
    "title": "System design basics for SDE interviews",
    "goal": "Talk through scalable designs clearly in a 45-minute round.",
}

TOPICS = [
    topic(
        "algo-sd-basics", "How a system design round works", "interview", 3, 5, 22,
        covers=[
            "Requirements: functional and non-functional",
            "Back-of-the-envelope estimates: QPS, storage, bandwidth",
            "High-level design first, then deep dives",
            "Trade-offs said out loud",
            "What's expected at new grad vs senior level",
            "A repeatable 45-minute template",
        ],
        brief=md("""
            - The round is a conversation about an open problem ("design IRCTC's booking"), not a quiz with one answer.
            - **Functional requirements:** what users can do (book a ticket, cancel, see status). **Non-functional:** scale, latency, availability, consistency, durability, cost.
            - **Estimate** before drawing: daily users × actions ÷ 86,400 ≈ average QPS; multiply by 2-5 for peak. Rows × size × retention gives storage.
            - Draw the **high-level design** end to end first (client, API, services, data stores), then **deep dive** into the hardest one or two parts.
            - Every choice is a **trade-off**: say what you gain, what you lose, and why it's right here.
            - New grads are judged on clear basics and reasoning; seniors on depth, failure handling and trade-offs they drive themselves.
            - **Trap:** jumping to "Kafka, Redis, microservices" before asking what the system must do and at what scale.
        """),
        deep=md("""
            ### What the interviewer is really checking
            A design round asks: can this person take a vague product idea and turn it into a system that works, scales and fails gracefully, while explaining their thinking? There is no single right answer. Two candidates can draw different diagrams and both pass; the one who skips requirements and can't justify choices fails.

            ### 1. Requirements (about 5 minutes)
            Split them in two:

            - **Functional:** the features. For a UPI-style payments app: send money to a VPA, see history, get notified. Pick 3-4 core ones and say what you're leaving out ("refunds and disputes are out of scope unless you want them").
            - **Non-functional:** the qualities. How many users? Read-heavy or write-heavy? Latency target (p99 under 200 ms)? Can we lose a message? Is a stale balance acceptable? These decide the architecture far more than the features do.

            Write both lists where the interviewer can see them. You'll point back to them when you justify choices.

            ### 2. Back-of-the-envelope estimates (about 5 minutes)
            Round hard; the goal is the order of magnitude, not the digits. One day ≈ 86,400 s ≈ 10⁵ s.

            ```python
            dau = 100_000_000            # daily active users
            actions = 10                 # requests per user per day
            avg_qps = dau * actions / 86_400
            print(round(avg_qps))        # 11574  -> "about 12k QPS, peak ~3x = 35k"

            new_rows_per_day = 20_000_000
            row_bytes = 1_000
            per_year = new_rows_per_day * row_bytes * 365
            print(per_year / 10**12)     # 7.3  -> "about 7 TB a year before replication"
            ```

            Numbers worth knowing: 1 million × 1 KB = 1 GB; memory read ≈ 100 ns; SSD random read ≈ 100 µs; same-datacentre round trip ≈ 0.5 ms; India to US round trip ≈ 200 ms. A single well-tuned database node handles thousands to tens of thousands of simple queries per second, so 35k QPS of reads means caching, replicas or both.

            Estimates should change the design. "7 TB a year" says one machine can't keep everything forever on fast disk; "35k reads/s vs 300 writes/s" says it's read-heavy, so cache and replicate.

            ### 3. High-level design (about 10 minutes)
            Draw the request path end to end: client → load balancer → stateless app servers → cache → database, plus anything async (queue → workers). Define the main APIs (`POST /payments`, `GET /payments?cursor=`) and the core tables. Keep boxes simple. A complete simple design beats half of a fancy one.

            ### 4. Deep dives (about 15-20 minutes)
            Pick the parts where the system is hard, or ask which one the interviewer cares about: how short codes are generated, how the feed is built for a user who follows 5,000 accounts, how you avoid double-charging when a retry arrives. Go one level deeper: data model, algorithm, failure cases, numbers.

            ### 5. Trade-offs and wrap-up (about 5 minutes)
            Name bottlenecks and single points of failure, what you'd monitor, and what changes at 10x scale. Throughout, say trade-offs as sentences: "I'll use a cache-aside Redis layer. It cuts read latency and DB load; the cost is up to 60 seconds of stale profile data, which the requirements allow."

            ### New grad vs senior
            | level | typical round | what passes |
            |---|---|---|
            | new grad / SDE-1 | often LLD or a light HLD; sometimes none | clear requirements, a sensible design, correct basics (cache, DB, LB), honest "I'd look this up" |
            | SDE-2 | full HLD | estimates that shape choices, a solid deep dive, failure handling |
            | senior / staff | HLD with open-ended scope | drives the round, spots the hard part unprompted, weighs cost, operations and evolution |

            Many Indian product companies also run a **machine coding** round (build a working LLD in 60-90 minutes), covered in the LLD topic.

            ### A template you can reuse
            Requirements → estimates → API and data model → high-level diagram → deep dives → bottlenecks, failures, monitoring → summary. Practise it on a timer until it's automatic, so your attention goes to the problem.

            Use it when: every system design round, and in real design docs at work, which follow the same shape.
        """),
        interview=[
            card("What's the first thing you do when asked to design Twitter?",
                 "Clarify scope and requirements: which features (post, follow, timeline), how many users, read/write ratio, latency and consistency expectations. Then estimate scale before drawing anything.",
                 twists=["The interviewer says 'you decide the requirements'. What do you still write down, and why?"]),
            card("Functional vs non-functional requirements?",
                 "Functional requirements are the features users see (post a photo, follow someone). Non-functional ones are the qualities: scale, latency, availability, consistency, durability, cost. The non-functional ones usually drive the architecture.",
                 twists=["Two systems have identical features but one needs 99.99% availability. What changes in the design?"]),
            card("How do you estimate QPS for 50 million daily users making 20 requests each?",
                 "50M × 20 = 10⁹ requests a day; ÷ 86,400 ≈ 11.6k QPS on average. Peak is often 2-5x, so plan for about 35-60k QPS and say the assumption.",
                 twists=["Why divide by 86,400 and not 24 × 60?", "Why does the peak matter more than the average for capacity?"], trap=True),
            card("How is a senior candidate judged differently from a new grad in a design round?",
                 "A new grad is judged on structured thinking and correct basics. A senior is expected to drive the round, find the hardest part unprompted, quantify trade-offs, and cover failure modes, operations and cost.",
                 twists=["As a new grad, what do you say when asked about a technology you've never used?"]),
            card("Why state trade-offs out loud?",
                 "Because the interviewer grades reasoning, not the final boxes. Saying what each choice costs and why it fits the requirements shows judgement, and lets the interviewer redirect you early.",
                 twists=["Is there any choice in a design that has no trade-off?"]),
        ],
        checks=[
            concept("Which of these is a **non-functional** requirement for a train-booking site?",
                    ["99.95% of searches return within 300 ms", "A user can cancel a booking", "A user can see the seat map", "A user can download a ticket PDF"], 0,
                    "Latency, scale, availability and consistency targets are non-functional; the others are features."),
            predict("""
                dau = 50_000_000
                per_user = 20
                avg = dau * per_user // 86_400
                print(avg, avg * 3)
                """, ["11574 34722", "694444 2083332", "1157 3471", "115740 347220"], 0,
                    "10⁹ requests a day over 86,400 seconds is about 11.6k QPS; a 3x peak factor gives about 35k."),
            predict("""
                posts_per_day = 2_000_000
                bytes_per_post = 500
                total = posts_per_day * bytes_per_post * 365 * 5
                print(f"{total / 10**12:.1f} TB")
                """, ["1.8 TB", "18.3 TB", "0.2 TB", "3.7 TB"], 0,
                    "2M × 500 B = 1 GB a day; × 1,825 days ≈ 1.8 TB, before replication and indexes."),
            review("An AI wrote this capacity helper for a design doc. What's wrong?", """
                def peak_qps(requests_per_day, peak_factor=3):
                    seconds_per_day = 24 * 60
                    return requests_per_day / seconds_per_day * peak_factor
                """, ["Line 2: 24 × 60 is minutes per day, so the QPS is 60x too high", "Line 3: the peak factor should divide, not multiply",
                      "Line 1: the default peak factor must be 10", "Nothing is wrong"], 0,
                     "A day has 86,400 seconds. Using minutes inflates the estimate 60x and leads to a wildly over-built design."),
            fill("Fill in the divisor so this prints the average QPS (prints `1000`).", """
                requests_per_day = 86_400_000
                print(requests_per_day // ____)
                """, ["86_400", "3_600", "1_440", "24"], 0,
                 "Seconds in a day: 24 × 60 × 60 = 86,400.", expect="1000"),
            scenario("The interviewer says 'Design WhatsApp' and goes quiet. What's your first move?",
                     ["List the core features (1:1 chat, groups, delivery ticks) and ask about users, message volume and delivery guarantees",
                      "Draw Kafka, Cassandra and Redis boxes", "Start with the database schema", "Explain how WebSockets work"], 0,
                     "Scope and scale first. The tools follow from the requirements."),
            scenario("You're 25 minutes into a 45-minute round and still refining requirements. What should you do?",
                     ["Summarise the requirements, draw a complete simple high-level design now, and save depth for what's left",
                      "Keep refining until they're perfect", "Skip to a deep dive on the database", "Ask for more time"], 0,
                     "A complete simple design is worth more than a perfect requirements list. Time-box each phase."),
            concept("Your estimate says 40k reads/s and 400 writes/s. What does that suggest most directly?",
                    ["The system is read-heavy: add caching and read replicas", "Shard writes immediately", "Use a message queue for reads", "Nothing; estimates don't affect design"], 0,
                    "A 100:1 read/write ratio points at caching and replicas before anything else."),
            concept("Which sentence best states a trade-off?",
                    ["'Caching profiles cuts DB reads ~90%, at the cost of up to a minute of stale names, which we accepted'",
                     "'We'll use Redis because it's fast'", "'Microservices are best practice'", "'NoSQL scales better'"], 0,
                    "A trade-off names the gain, the cost, and why the cost is acceptable for these requirements."),
            predict("""
                long long users = 10000000LL;      // 10M users
                long long bytes = 200LL * 1024;    // 200 KB profile photo each
                cout << users * bytes / (1LL << 30) << " GB\\n";
                """, ["1907 GB", "2000 GB", "190 GB", "19073 GB"], 0,
                    "10⁷ × 204,800 B ≈ 2.05·10¹² B; divided by 2³⁰ that's 1907 GiB, about 2 TB: object storage plus a CDN, not a database column.",
                    lang="cpp"),
            order("Put a 45-minute design round in order.", [
                "Clarify functional and non-functional requirements",
                "Estimate QPS, storage and bandwidth",
                "Define the main APIs and data model",
                "Draw the high-level design end to end",
                "Deep dive into the one or two hardest parts",
                "Discuss bottlenecks, failures, monitoring and 10x scale",
            ], "Scope, numbers, interfaces, the whole picture, then depth, then risks."),
            concept("A new-grad candidate is asked about a database they've never used. Best answer?",
                    ["Say so, describe the property they'd need (e.g. fast key lookups, horizontal scale) and pick something they know that has it",
                     "Bluff confidently", "Refuse to answer", "Change the topic to algorithms"], 0,
                    "Reasoning from requirements to properties is what's graded; honesty plus reasoning beats bluffing."),
        ],
        hook=hook(
            "An architect asked for a house doesn't start pouring concrete. They ask how many people will live there and the budget, sketch the floor plan, then detail the plumbing and wiring, telling you why each wall is where it is.",
            "Requirements, numbers, big picture, deep dive, trade-offs: in that order, out loud.",
        ),
    ),
    topic(
        "algo-sd-building-blocks", "Building blocks: load balancers, caches, databases, queues", "interview", 3, 6, 25,
        covers=[
            "Load balancing (round robin, least connections, L4 vs L7) and horizontal scaling with stateless servers",
            "Caching layers, eviction (LRU, LFU, TTL) and cache invalidation",
            "SQL vs NoSQL, and indexing",
            "Replication and sharding",
            "Message queues and async processing",
            "CDNs and object storage",
        ],
        brief=md("""
            - **Load balancer:** spreads requests over many identical servers (round robin, least connections, hashing). Keep app servers **stateless** (sessions in Redis or a token) so you can add more: **horizontal scaling**.
            - **Cache** (Redis, Memcached, in-process): keeps hot data in memory. Evicts by **LRU**, LFU or TTL. The hard part is **invalidation**: on a write, update the DB, then delete the cached key.
            - **SQL** gives tables, joins and transactions; **NoSQL** (key-value, document, wide-column) gives flexible shapes and easy horizontal scale. An **index** makes reads fast and writes slower.
            - **Replication** copies data for reads and failover; **sharding** splits data across machines when one can't hold it.
            - **Queue** (Kafka, RabbitMQ, SQS): accept now, process later; absorbs spikes and decouples services.
            - **CDN** serves static files near users; **object storage** (S3-style) holds images and videos; the DB stores only their URLs.
            - **Trap:** writing the cache first and the DB second; a failed DB write leaves the cache lying.
        """),
        deep=md("""
            ### Load balancers and horizontal scaling
            One server has a ceiling. **Vertical scaling** (a bigger machine) is simple but limited and leaves a single point of failure. **Horizontal scaling** adds more identical servers behind a load balancer. It only works if the servers are **stateless**: any server can handle any request because session data lives in a shared store (Redis) or in a signed token, not in one server's memory.

            Common strategies:

            - **Round robin:** next server in turn. Simple; ignores load.
            - **Least connections:** the server with the fewest active requests. Better when requests vary in length.
            - **Hashing** (by user id or IP): the same user lands on the same server, useful for local caches.

            An **L4** balancer routes by IP and port and is very fast; an **L7** balancer reads HTTP, so it can route `/api` and `/images` differently and terminate TLS. Balancers run **health checks** and stop sending traffic to dead servers. They themselves run in pairs (or as a managed service) so they aren't the single point of failure.

            ### Caches
            Memory is roughly 1000x faster than an SSD random read, and a cache hit skips the database entirely. Layers: browser → CDN → app's in-process cache → shared cache (Redis) → database.

            **Cache-aside** (lazy loading) is the default pattern:

            ```python
            def get_user(uid):
                user = cache.get(f"user:{uid}")
                if user is None:                         # miss
                    user = db.query_user(uid)
                    cache.set(f"user:{uid}", user, ttl=300)
                return user

            def update_user(uid, fields):
                db.update_user(uid, fields)              # 1. source of truth first
                cache.delete(f"user:{uid}")              # 2. drop the stale copy
            ```

            Deleting is safer than setting the new value: two concurrent writers can set the cache in the wrong order, but a delete just forces the next read to fetch fresh data. A TTL bounds how long any leftover stale value survives.

            Other patterns: **write-through** (write cache and DB together; reads always hit), **write-back** (write cache now, DB later; fast but can lose data on a crash), **write-around** (write only the DB).

            **Eviction** when memory is full: **LRU** drops the least recently used key (a hash map plus a doubly linked list, O(1) per operation), **LFU** the least frequently used, **TTL** expires by age. Watch for a **stampede**: a hot key expires and thousands of requests hit the DB at once. Fixes: a lock so one request refills it, or random jitter on TTLs.

            ### SQL vs NoSQL
            | | SQL (PostgreSQL, MySQL) | NoSQL (DynamoDB, Cassandra, MongoDB) |
            |---|---|---|
            | shape | fixed schema, tables, joins | key-value, documents, wide rows |
            | guarantees | ACID transactions across rows | often single-key or single-document atomicity |
            | scaling | vertical first; sharding is manual work | built to spread across many nodes |
            | good for | payments, orders, inventory, anything relational | huge write volume, simple access by key, flexible attributes |

            "NoSQL scales, SQL doesn't" is a myth worth correcting: a sharded MySQL or PostgreSQL setup can serve very large products. Choose by access pattern and consistency needs.

            An **index** (usually a B-tree) turns a full scan into a logarithmic lookup. Each index costs disk space and slows every insert and update, so index the columns you filter and sort by, not everything.

            ### Replication and sharding
            **Replication** keeps copies on several machines. With a leader and followers, writes go to the leader and reads can go to followers, which may lag behind. It gives read scale and failover, not write scale.

            **Sharding** (partitioning) splits rows across machines by a key, e.g. `user_id`. It gives write and storage scale, at the cost of cross-shard queries and transactions becoming hard. The storage topic covers choosing the key.

            ### Queues and async work
            When a user places an order on a shopping app, the confirmation email, invoice PDF and loyalty points don't need to happen before the response. Put a message on a queue and let workers process it:

            - The API stays fast and survives spikes (the queue buffers them).
            - A slow or crashed email service doesn't fail checkout.
            - Workers can retry, so handlers must be **idempotent** (most queues deliver at least once).

            Kafka keeps an ordered, replayable log per partition; RabbitMQ and SQS are classic work queues.

            ### CDNs and object storage
            Images, videos, JS and CSS go to **object storage** (cheap, durable, effectively unlimited) and are served through a **CDN** whose edge servers sit close to users, so a student in Patna isn't fetching a thumbnail from Virginia. The database row stores only the object's key or URL.

            Use it when: every high-level design. Most designs are these six blocks arranged around one or two interesting problems.
        """),
        interview=[
            card("Why must app servers be stateless to scale horizontally?",
                 "So any server can handle any request. If session data lived in one server's memory, the load balancer would have to pin users to it, and losing that server would log them out. Put sessions in a shared store or a signed token instead.",
                 twists=["You add a fifth server and some users get logged out. What was probably wrong?"]),
            card("How do you keep a cache consistent with the database on writes?",
                 "Write the database first, then delete the cached key, and set a TTL as a safety net. Deleting avoids races where two writers set the cache in the wrong order.",
                 twists=["Why not update the cache with the new value instead of deleting it?", "What goes wrong if you update the cache first and the DB write fails?"], trap=True),
            card("When would you pick SQL over NoSQL?",
                 "When data is relational and needs multi-row transactions and constraints: payments, orders, bookings, inventory. NoSQL fits huge volumes accessed by a simple key or flexible documents where cross-entity transactions aren't needed.",
                 twists=["'NoSQL is always more scalable.' True or false, and why?"], trap=True),
            card("Replication vs sharding?",
                 "Replication copies the same data to several nodes for read scale and failover. Sharding splits different data across nodes for write and storage scale. Large systems use both: each shard is replicated.",
                 twists=["Your database is write-bound. Will adding read replicas help?"]),
            card("Why put a message queue between checkout and the email service?",
                 "It makes checkout fast and independent of the email service's speed or outages, smooths spikes, and lets workers retry. The handler must be idempotent because messages can be delivered more than once.",
                 twists=["The email worker crashes after sending but before acknowledging. What happens next?"]),
            card("How do you implement an LRU cache in O(1)?",
                 "A hash map from key to a node in a doubly linked list ordered by recency. Get moves the node to the front; put inserts at the front and, when full, removes the tail node and its map entry.",
                 twists=["Why a doubly linked list and not a singly linked one?"]),
        ],
        checks=[
            predict("""
                from collections import OrderedDict
                cache, CAP = OrderedDict(), 2

                def get(k):
                    if k not in cache:
                        return None
                    cache.move_to_end(k)
                    return cache[k]

                def put(k, v):
                    cache[k] = v
                    cache.move_to_end(k)
                    if len(cache) > CAP:
                        cache.popitem(last=False)

                put("a", 1); put("b", 2); get("a"); put("c", 3)
                print(list(cache), get("b"))
                """, ["['a', 'c'] None", "['b', 'c'] None", "['a', 'b'] 2", "['b', 'c'] 2"], 0,
                    "Reading `a` made it recent, so `b` was the least recently used key when `c` arrived."),
            predict("""
                String[] servers = {"s1", "s2", "s3"};
                int next = 0;
                StringBuilder sb = new StringBuilder();
                for (int req = 0; req < 7; req++) {
                    sb.append(servers[next]).append(' ');
                    next = (next + 1) % servers.length;
                }
                System.out.println(sb.toString().trim());
                """, ["s1 s2 s3 s1 s2 s3 s1", "s1 s2 s3 s1 s2 s3 s3", "s2 s3 s1 s2 s3 s1 s2", "s1 s1 s2 s2 s3 s3 s1"], 0,
                    "Round robin cycles through servers in turn, ignoring how busy each one is.", lang="java"),
            predict("""
                active = {"s1": 3, "s2": 1, "s3": 2}
                picked = []
                for _ in range(3):
                    s = min(active, key=lambda k: (active[k], k))
                    active[s] += 1
                    picked.append(s)
                print(picked)
                """, ["['s2', 's2', 's3']", "['s2', 's3', 's1']", "['s1', 's2', 's3']", "['s2', 's3', 's3']"], 0,
                    "Least connections: s2 (1), then s2 and s3 tie at 2 and the name breaks the tie, then s3 at 2 beats s2 at 3."),
            review("An AI wrote this to change a product's price on a shopping site. What's the real problem?", """
                def update_price(item_id, price):
                    cache.set(f"item:{item_id}", price)
                    db.execute("UPDATE items SET price = %s WHERE id = %s", (price, item_id))
                """, ["Line 2: cache is written before the DB; if the DB write fails or races another writer, the cache serves a wrong price",
                      "Line 3: the SQL is open to injection", "Line 1: prices must be strings", "Nothing is wrong"], 0,
                     "Write the source of truth first, then delete the cached key. The parameterised query on line 3 is fine."),
            fill("Fill in `get` so reads count as use for LRU eviction (prints `['a', 'c']`).", """
                from collections import OrderedDict
                cache = OrderedDict(a=1, b=2)

                def get(k):
                    ____
                    return cache[k]

                get("a")
                cache["c"] = 3
                cache.popitem(last=False)
                print(list(cache))
                """, ["cache.move_to_end(k)", "pass", "cache.move_to_end(k, last=False)"], 0,
                 "Moving `a` to the recent end leaves `b` at the old end, so `b` is evicted.", expect="['a', 'c']"),
            scenario("Checkout takes 4 seconds because it sends the invoice email and generates a PDF before responding. Best fix?",
                     ["Publish an 'order placed' message to a queue and let workers send the email and PDF", "Buy a faster email provider",
                      "Cache the emails", "Add a read replica"], 0,
                     "Work the user doesn't need to wait for belongs on a queue. Checkout responds in milliseconds and workers retry failures."),
            scenario("You're storing UPI-style payments: debit one account, credit another, never lose or double either. Which store fits best?",
                     ["A relational database with ACID transactions", "A cache with write-back", "An eventually consistent key-value store with no transactions",
                      "Object storage"], 0,
                     "Money movement needs atomic multi-row updates and constraints, which relational databases give directly."),
            concept("Users upload profile photos. Where should the image bytes live?",
                    ["Object storage behind a CDN, with the URL in the database", "A BLOB column in the users table", "Redis", "The app server's local disk"], 0,
                    "Object storage is cheap and durable, the CDN serves it close to users, and local disks vanish when servers are replaced."),
            concept("What does adding an index on `orders.customer_id` cost?",
                    ["Extra disk space and slower inserts and updates", "Nothing; indexes are free", "Slower reads by customer", "It locks the table forever"], 0,
                    "Every write must also update the index. That's the price of fast lookups by that column."),
            concept("Which load balancer can send `/api/*` and `/static/*` to different server pools?",
                    ["An L7 (HTTP-aware) load balancer", "An L4 load balancer", "DNS round robin", "Any balancer using least connections"], 0,
                    "Path-based routing needs to read the HTTP request, which only a layer-7 balancer does."),
            order("Order the hops of a typical uncached dynamic request.", [
                "DNS resolves the domain",
                "The load balancer picks a healthy app server",
                "The app server checks the cache and misses",
                "The app server queries the database",
                "The app server stores the result in the cache",
                "The response goes back to the client",
            ], "Resolve, balance, try the cache, fall back to the DB, fill the cache, respond."),
            concept("A popular key's TTL expires and 10,000 requests hit the database at once. What is this, and one fix?",
                    ["A cache stampede; let one request refill the key while others wait or get the old value", "A memory leak; restart Redis",
                     "Replication lag; add replicas", "A deadlock; add indexes"], 0,
                    "Locking the refill, refreshing early, or adding TTL jitter stops the herd."),
        ],
        hook=hook(
            "A busy railway station: ticket windows share the queue (load balancer), the enquiry board answers the common questions without asking the office (cache), the records room is the truth (database), and parcels go to a sorting shed to be handled later (queue).",
            "Stateless servers behind a balancer, cache the hot reads, queue the slow work.",
        ),
    ),
    topic(
        "algo-sd-concepts", "Consistency, availability and reliability", "interview", 3, 6, 28,
        covers=[
            "CAP and PACELC in plain words",
            "Strong vs eventual consistency (and read-your-writes)",
            "Idempotency, retries, exponential backoff with jitter",
            "Rate limiting algorithms: fixed window, sliding window, token bucket, leaky bucket",
            "Consistent hashing and virtual nodes",
            "Monitoring, SLIs/SLOs/SLAs, error budgets and failure modes",
        ],
        brief=md("""
            - **CAP:** when the network splits, a replicated store must choose between answering (**availability**) and answering correctly (**consistency**). **PACELC** adds: even without a split, you trade **latency** for consistency.
            - **Strong consistency:** every read sees the latest write. **Eventual:** replicas agree after a delay. **Read-your-writes** is the middle ground users notice most.
            - **Idempotent** operations can run twice safely. Retry only those, or make writes idempotent with a key, and back off **exponentially with jitter**.
            - **Rate limiting:** fixed window, sliding window log or counter, **token bucket** (allows bursts), leaky bucket (smooth output).
            - **Consistent hashing** places nodes and keys on a ring so adding a node moves only about 1/N of the keys; **virtual nodes** even out the load.
            - **SLI** = what you measure, **SLO** = your target, **SLA** = the contract. 99.9% allows about 43 minutes of downtime a month.
            - **Trap:** retrying a payment on timeout without an idempotency key. The first try may have succeeded.
        """),
        deep=md("""
            ### CAP and PACELC without the jargon
            Copies of data live on machines connected by a network, and networks fail. During a **partition** (two groups of nodes can't talk), a node that gets a request has two honest options: answer with what it has (stay **available**, maybe serve stale data) or refuse until it can confirm the latest value (stay **consistent**). You can't have both during the partition. "Pick two of three" is misleading: partitions aren't optional, so the real choice is C or A *when one happens*.

            **PACELC** completes the picture: if **P**artition, choose **A** or **C**; **E**lse (normal operation), choose **L**atency or **C**onsistency, because waiting for replicas to confirm a write takes time. A bank ledger chooses consistency both times. A like counter chooses availability and latency.

            ### Consistency levels
            - **Strong (linearizable):** reads always see the latest committed write, as if there were one copy. Needed for the last seat on a train, an account balance, a username being taken.
            - **Eventual:** replicas converge if writes stop. Fine for view counts, feeds, search indexes.
            - **Read-your-writes:** a user always sees their own updates (route their reads to the leader for a few seconds after they write). **Monotonic reads:** they never see time go backwards (pin them to one replica).

            Many real designs mix levels: strong for the booking, eventual for the "1,204 people viewed this" line.

            ### Idempotency and retries
            An operation is **idempotent** if doing it twice has the same effect as once: `SET balance = 500` is, `ADD 100 to balance` isn't. Networks force retries, and a timeout doesn't tell you whether the server acted. So:

            - Make writes idempotent with an **idempotency key** the client generates once per logical action; the server stores key → result and replays the result on a repeat.
            - Retry with **exponential backoff and jitter** (wait about base·2^attempt, randomised) so thousands of clients don't retry in lockstep and flatten a recovering service.
            - Cap the attempts, and only retry errors that can succeed later (timeouts, 503, 429), not 400s.
            - Queues usually deliver **at least once**, so consumers dedupe by message id. "Exactly once" in practice means at-least-once delivery plus idempotent processing.

            ### Rate limiting algorithms
            | algorithm | idea | trade-off |
            |---|---|---|
            | fixed window | count per minute bucket | simple; allows 2x bursts at the window edge |
            | sliding window log | store each request's timestamp | exact; memory grows with traffic |
            | sliding window counter | weight last window's count by overlap | close to exact, O(1) memory |
            | token bucket | tokens refill at rate r up to capacity b; each request spends one | allows short bursts, enforces the average |
            | leaky bucket | queue drained at a fixed rate | smooth output; bursts wait or drop |

            ```python
            class TokenBucket:
                def __init__(self, capacity, rate):
                    self.capacity, self.rate = capacity, rate
                    self.tokens, self.last = capacity, 0.0

                def allow(self, now):
                    self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
                    self.last = now
                    if self.tokens >= 1:
                        self.tokens -= 1
                        return True
                    return False
            ```

            ```cpp
            struct TokenBucket {
                double capacity, rate, tokens, last = 0;
                TokenBucket(double c, double r) : capacity(c), rate(r), tokens(c) {}
                bool allow(double now) {
                    tokens = std::min(capacity, tokens + (now - last) * rate);
                    last = now;
                    if (tokens >= 1) { tokens -= 1; return true; }
                    return false;
                }
            };
            ```

            ```java
            class TokenBucket {
                private final double capacity, rate;
                private double tokens, last = 0;
                TokenBucket(double capacity, double rate) { this.capacity = capacity; this.rate = rate; this.tokens = capacity; }
                boolean allow(double now) {
                    tokens = Math.min(capacity, tokens + (now - last) * rate);
                    last = now;
                    if (tokens >= 1) { tokens -= 1; return true; }
                    return false;
                }
            }
            ```

            In a fleet of servers the counters live in a shared store (Redis with an atomic script) so every server sees the same count.

            ### Consistent hashing
            With `server = hash(key) % N`, changing N from 3 to 4 remaps about three quarters of all keys: a cache cluster loses most of its hits at once. **Consistent hashing** puts servers and keys on a ring of hash values; a key belongs to the first server clockwise from it. Adding a server takes keys only from its clockwise neighbour, about K/N keys in total. Each physical server gets many **virtual nodes** (say 100 ring positions) so load spreads evenly and a failed server's keys scatter across all the others. Used by Cassandra, DynamoDB-style stores, CDNs and cache clients.

            ### Reliability: measuring and failing well
            - **SLI:** a measured indicator (fraction of requests under 300 ms, success rate). **SLO:** the internal target (99.9% of requests succeed per 30 days). **SLA:** the external contract with penalties, set looser than the SLO.
            - **Error budget:** 99.9% over 30 days allows 43.2 minutes of failure; 99.99% allows about 4.3. Spend it on releases; freeze risky changes when it's gone.
            - Watch the **golden signals:** latency, traffic, errors, saturation.
            - Failure modes to name: a slow dependency exhausting threads (fix with **timeouts** and a **circuit breaker**), retry storms (backoff, budgets), cascading overload (load shedding, **bulkheads** that isolate pools), a single point of failure (redundancy), and **graceful degradation** (show cached recommendations when the recommender is down).

            Use it when: any design with replicas, retries, many servers or an availability target, which is every design.
        """),
        interview=[
            card("Explain the CAP theorem in one minute.",
                 "In a distributed store, when a network partition happens, each node must either keep answering with possibly stale data (availability) or refuse until it can be consistent. Partitions will happen, so the real choice is C or A during one.",
                 twists=["Why is 'pick any two of C, A and P' a misleading summary?", "What does PACELC add that CAP leaves out?"], trap=True),
            card("Which parts of a train-booking system need strong consistency?",
                 "Seat allocation and payment state: two people must never get the same seat or be charged twice. Search results, seat-availability counts on the listing page and recommendations can be eventually consistent.",
                 twists=["The availability count says 1 seat left but booking fails. Is that a bug?"]),
            card("What's an idempotency key and why do payment APIs use one?",
                 "A unique id the client sends with a write and reuses on every retry of that action. The server stores the key with its result and returns the same result for a repeat, so a retry after a timeout can't charge twice.",
                 twists=["Who should generate the key, client or server, and when?"]),
            card("Token bucket vs leaky bucket?",
                 "A token bucket refills tokens at a fixed rate up to a capacity and lets requests spend them, so short bursts up to the capacity pass while the long-run rate is capped. A leaky bucket queues requests and releases them at a fixed rate, smoothing bursts out instead.",
                 twists=["Which one lets 50 requests through instantly after a quiet minute?"]),
            card("Why consistent hashing instead of hash mod N?",
                 "With mod N, changing N remaps most keys, so a cache cluster loses nearly all hits when you add a node. Consistent hashing moves only about 1/N of keys, and virtual nodes keep the load balanced.",
                 twists=["Without virtual nodes, what goes wrong when one of three servers dies?"]),
            card("Your service depends on a slow recommendation service. How do you keep it from taking you down?",
                 "Set tight timeouts, wrap calls in a circuit breaker that fails fast after repeated errors, isolate its thread pool, and degrade gracefully with cached or default recommendations.",
                 twists=["What happens if every client retries immediately when it times out?"]),
        ],
        checks=[
            predict("""
                capacity, rate = 3, 1          # 3 tokens max, refills 1 per second
                tokens, last = 3.0, 0

                def allow(t):
                    global tokens, last
                    tokens = min(capacity, tokens + (t - last) * rate)
                    last = t
                    if tokens >= 1:
                        tokens -= 1
                        return True
                    return False

                print([allow(t) for t in [0, 0, 0, 0, 1, 1, 5]])
                """, ["[True, True, True, False, True, False, True]", "[True, True, True, True, True, True, True]",
                      "[True, False, False, False, True, False, True]", "[True, True, True, False, True, True, True]"], 0,
                    "The burst of 3 passes, the 4th waits; one token refills by t=1; by t=5 the bucket is full again."),
            predict("""
                keys = range(12)
                moved = sum(1 for k in keys if k % 3 != k % 4)
                print(moved, "of", len(keys))
                """, ["9 of 12", "3 of 12", "4 of 12", "0 of 12"], 0,
                    "Going from 3 to 4 servers with mod hashing moves about 3/4 of keys. Consistent hashing would move about 1/4."),
            predict("""
                import bisect
                ring = [(10, "A"), (40, "B"), (70, "C")]
                points = [p for p, _ in ring]

                def owner(h):
                    i = bisect.bisect_left(points, h % 100)
                    return ring[i % len(ring)][1]

                print([owner(h) for h in [5, 10, 41, 75, 99]])
                """, ["['A', 'A', 'C', 'A', 'A']", "['A', 'B', 'C', 'C', 'C']", "['C', 'A', 'B', 'C', 'C']", "['A', 'A', 'B', 'A', 'A']"], 0,
                    "Each key walks clockwise to the first node at or after it; past 70 it wraps around to A."),
            predict("""
                prev_count, curr_count = 80, 30   # requests in last and current minute
                window, elapsed = 60, 15          # 15 s into the current minute
                estimate = prev_count * (window - elapsed) / window + curr_count
                print(estimate, estimate < 100)
                """, ["90.0 True", "110.0 False", "30.0 True", "50.0 True"], 0,
                    "The sliding window counter weights the last minute by its 45/60 overlap: 60 + 30 = 90, under a limit of 100."),
            predict("""
                long minutes = 30L * 24 * 60;
                long[] slo = {9900, 9990, 9999};   // 99%, 99.9%, 99.99% in basis points
                StringBuilder sb = new StringBuilder();
                for (long bp : slo) sb.append(minutes * (10000 - bp) / 10000.0).append(' ');
                System.out.println(sb.toString().trim());
                """, ["432.0 43.2 4.32", "43.2 4.32 0.432", "432 43 4", "7.2 0.72 0.072"], 0,
                    "Monthly error budgets: 99% ≈ 7.2 hours, 99.9% ≈ 43 minutes, 99.99% ≈ 4.3 minutes.", lang="java"),
            review("An AI wrote this to charge a customer. What's the serious problem?", """
                def charge(order_id, amount):
                    for attempt in range(3):
                        try:
                            return gateway.post("/charges", {"order": order_id, "amount": amount}, timeout=2)
                        except TimeoutError:
                            continue
                    raise RuntimeError("payment failed")
                """, ["Lines 2-6: a timeout may hide a successful charge, so retrying a POST without an idempotency key can charge twice",
                      "Line 4: timeout=2 is too short for any API", "Line 7: it should return None instead of raising",
                      "Nothing; three retries is standard"], 0,
                     "Send one idempotency key per order with every attempt, and back off with jitter between tries."),
            fill("Fill in the base so each retry waits twice as long (prints `[100, 200, 400, 800]`).", """
                base_ms = 100
                print([base_ms * ____ ** attempt for attempt in range(4)])
                """, ["2", "1", "3"], 0,
                 "Exponential backoff doubles the wait each attempt; real clients also add random jitter.", expect="[100, 200, 400, 800]"),
            concept("During a network partition, a replica can't reach the leader. Answering reads with its last known data means choosing...",
                    ["Availability over consistency", "Consistency over availability", "Partition tolerance over both", "Latency over partition tolerance"], 0,
                    "It keeps answering (available) but may be stale (not consistent)."),
            concept("PACELC says that **with no partition**, a replicated database still trades off...",
                    ["Latency against consistency", "Availability against durability", "Cost against security", "Throughput against partition tolerance"], 0,
                    "Waiting for replicas to confirm makes writes consistent but slower; not waiting is fast but risks stale reads."),
            scenario("You design a movie-ticket app. Which data needs strong consistency?",
                     ["Seat holds and bookings for a show", "The 'trending this week' list", "Review star averages", "Poster images"], 0,
                     "Two users must never hold the same seat. The rest tolerates staleness."),
            order("Order what happens when a client safely retries a payment.", [
                "The client creates one idempotency key for the payment",
                "It sends the request with the key and times out",
                "It waits with exponential backoff and jitter",
                "It resends the same request with the same key",
                "The server finds the key and returns the stored result",
            ], "One key per action, reused on every attempt; the server replays instead of charging again."),
            concept("Which statement about SLIs, SLOs and SLAs is right?",
                    ["An SLO is an internal target on an SLI; an SLA is a contract, usually looser than the SLO",
                     "An SLA is stricter than the SLO", "An SLI is a legal agreement", "They are three names for the same number"], 0,
                    "Measure the SLI, aim for the SLO, promise the looser SLA so you have room before penalties."),
        ],
        hook=hook(
            "Two branches of a bank lose their phone line. Each can keep serving customers from its own ledger and risk overdrafts (available), or close the counter until the line is back (consistent). That's CAP: the choice only bites when the line is cut.",
            "During a partition choose C or A; otherwise choose latency or consistency.",
        ),
    ),
    topic(
        "algo-sd-classics", "Classic designs: URL shortener, feed, chat, rate limiter", "interview", 3, 8, 40,
        covers=[
            "URL shortener: base62 codes, ID generation, 301 vs 302, caching",
            "News feed: fan-out on write vs on read, the celebrity problem",
            "Chat system: WebSockets, per-conversation ordering, delivery ticks, presence",
            "Rate limiter as a service: placement, keys, shared counters, 429",
            "Notification system: channels, priorities, retries, dedupe",
            "Ride matching at a high level: location updates, geo index, dispatch",
        ],
        brief=md("""
            - **URL shortener:** id counter → **base62** code (7 chars ≈ 3.5 trillion); key-value store; cache hot codes; **302** if you want click analytics, 301 if you want browsers to cache.
            - **News feed:** **fan-out on write** pushes post ids into followers' feed caches (fast reads); **fan-out on read** merges at read time. Use a hybrid: pull for celebrities.
            - **Chat:** clients hold **WebSocket** connections to gateways; the server assigns a **per-conversation sequence number**, stores, then delivers; offline users get a push. Ticks are acks.
            - **Rate limiter:** at the gateway, keyed by user or API key, token bucket counters in Redis, reply **429** with `Retry-After`.
            - **Notifications:** check preferences, dedupe, then per-channel queues with retrying workers; OTPs jump the queue.
            - **Ride matching:** drivers send GPS every few seconds into an in-memory **geo index** (geohash or hex cells); search nearby cells, rank by ETA, lock the driver while offering.
            - **Trap:** ordering chat messages by the sender's phone clock.
        """),
        deep=md("""
            Each design below follows the same template: requirements, numbers, core design, then the deep-dive question interviewers push on.

            ### URL shortener
            Functional: create a short link, redirect, optional expiry and analytics. Scale: say 100M new links a month and 100 reads per write, so about 40 writes/s and 4,000 redirects/s on average. Over 5 years that's 6 billion links: 6 chars of base62 give 62⁶ ≈ 57 billion, 7 chars ≈ 3.5 trillion.

            **Code generation** is the deep dive:

            - **Counter + base62:** a unique integer id, encoded. No collisions. To avoid one counter bottleneck, each server leases a block of ids (e.g. 1,000,000 at a time) from a coordinator. Sequential codes are guessable; shuffle the bits if that matters.
            - **Random 7 chars:** check for collision on insert (rare, but needs a unique constraint).
            - **Hash of the URL, truncated:** the same URL gets the same code, but truncation collides and needs handling.

            ```python
            ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

            def encode(n: int) -> str:
                if n == 0:
                    return ALPHABET[0]
                out = []
                while n:
                    n, r = divmod(n, 62)
                    out.append(ALPHABET[r])
                return "".join(reversed(out))   # encode(3844) == "100"
            ```

            ```cpp
            std::string encode(unsigned long long n) {
                const std::string A = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
                if (n == 0) return "0";
                std::string out;
                while (n) { out += A[n % 62]; n /= 62; }
                std::reverse(out.begin(), out.end());
                return out;
            }
            ```

            ```java
            static String encode(long n) {
                String A = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
                if (n == 0) return "0";
                StringBuilder out = new StringBuilder();
                while (n > 0) { out.append(A.charAt((int) (n % 62))); n /= 62; }
                return out.reverse().toString();
            }
            ```

            Redirects are read-heavy, so cache code → URL. A **301** (permanent) lets browsers cache the redirect and skip you next time; a **302** (temporary) brings every click back, which analytics needs. Log clicks to a queue, not inline.

            ### News feed
            Users follow others and see recent posts. The question is when to build the feed.

            - **Fan-out on write (push):** on a post, append its id to each follower's feed list in Redis. Reads are one fast lookup. A creator with 50 million followers makes one post cost 50 million writes.
            - **Fan-out on read (pull):** at read time, fetch recent posts from everyone the user follows and merge them (a k-way heap merge). Cheap writes, slow reads for users who follow thousands.
            - **Hybrid:** push for normal accounts, pull for celebrities, merged at read time. Then rank, and paginate with a cursor (the last post id seen), not an offset.

            ### Chat system
            Requirements: 1:1 and group messages, delivery and read ticks, online status, history, offline delivery.

            - Clients keep a **WebSocket** to a gateway server; a session registry maps user → gateway.
            - The message service gives each message a **sequence number per conversation**, persists it (a wide-column store partitioned by conversation id suits append-heavy history), then routes it to the recipient's gateway. Phone clocks are wrong and skewed, so never order by them.
            - **Ticks:** stored = one tick, delivered to device = two, read = blue; each is an ack flowing back.
            - Offline recipient: keep it in their inbox and send a push notification; on reconnect the client asks for everything after its last sequence number.
            - **Presence:** clients heartbeat every few seconds; a key with a short TTL expires when they stop.
            - Large groups fan out per member; very large ones fan out on read.

            ### Rate limiter
            Place it at the API gateway (or as middleware) so abusive traffic never reaches services. Key by API key or user id, falling back to IP for anonymous traffic. Keep token-bucket or sliding-window counters in Redis and update them with one atomic script so concurrent servers can't both spend the last token. Return **429 Too Many Requests** with `Retry-After`. Decide what happens if Redis is down: **fail open** (allow, protecting availability) or **fail closed** (block, protecting the backend). A local in-memory limiter per server can absorb the worst spikes cheaply.

            ### Notification system
            Many services (payments, orders, marketing) call one notification service. It looks up user preferences and quiet hours, renders a template, **dedupes** by event id, rate-limits per user, and puts jobs on per-channel queues: push (APNs/FCM), SMS, email. Workers call providers with retries and backoff; repeated failures go to a dead-letter queue. **Priorities** matter: an OTP must not wait behind a million promotional emails, so it gets its own queue.

            ### Ride matching, high level
            Drivers send location every few seconds: 1 million online drivers at one update per 4 s is 250k writes/s, so locations live in memory, not as SQL rows. Index them by geographic cell (geohash prefixes, a quadtree, or hexagonal cells like Uber's H3). A ride request searches the rider's cell and its neighbours for available drivers, ranks by ETA, and offers the trip to one driver at a time with a short timeout. The driver's state flips to "offered" with a compare-and-set so two riders can't grab the same driver. Surge pricing compares demand and supply per cell.

            Use it when: practising. Run each design on a 45-minute timer, out loud, and the next unfamiliar prompt ("design BookMyShow") will reuse these parts.
        """),
        interview=[
            card("How would you generate short codes for a URL shortener at scale?",
                 "Give each server a leased block of unique integer ids from a coordinator and base62-encode them: no collisions and no per-request coordination. Random codes with a uniqueness check also work; truncated hashes need collision handling.",
                 twists=["What breaks if every server uses its own local counter starting from 1?", "How would you stop people guessing the next code?"]),
            card("301 or 302 for the redirect?",
                 "301 is permanent, so browsers cache it and later clicks never reach your servers: less load, but no click analytics and no way to change the target. 302 sends every click through you. Most shorteners that sell analytics use 302 (or 307).",
                 twists=["Your marketing team says click counts dropped after a 'performance fix'. What changed?"], trap=True),
            card("Fan-out on write vs fan-out on read for a feed?",
                 "Push writes post ids into each follower's feed at post time, making reads cheap but posts by huge accounts expensive. Pull merges followees' posts at read time, cheap to write but slow to read. Real systems mix them: push for most accounts, pull for celebrities.",
                 twists=["A cricketer with 40 million followers posts during a final. Walk through what each approach does."]),
            card("How do you keep chat messages in order?",
                 "The server assigns each message a monotonically increasing sequence number per conversation when it accepts it, and clients display by that number and fetch gaps on reconnect. Never trust device clocks.",
                 twists=["Two people in a group send at the same millisecond. Who goes first, and does it matter?"], trap=True),
            card("Where does a rate limiter live and what happens when its store fails?",
                 "At the API gateway or as middleware, with counters in a shared store like Redis updated atomically. If the store is down you choose fail-open (keep serving, risk overload) or fail-closed (reject, protect the backend), based on which harm is worse.",
                 twists=["Should the login endpoint fail open or closed?"]),
            card("How do you find nearby drivers fast?",
                 "Keep live driver locations in an in-memory geospatial index keyed by cells (geohash, quadtree or hexagons). Search the rider's cell plus neighbours, filter to available drivers, rank by ETA, and lock the chosen driver atomically before offering.",
                 twists=["Why search neighbouring cells too, not just the rider's own cell?"]),
        ],
        checks=[
            predict("""
                ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

                def encode(n):
                    if n == 0:
                        return ALPHABET[0]
                    out = []
                    while n:
                        n, r = divmod(n, 62)
                        out.append(ALPHABET[r])
                    return "".join(reversed(out))

                print(encode(61), encode(62), encode(3844))
                """, ["Z 10 100", "Z 01 001", "z 10 100", "Z 11 111"], 0,
                    "61 is the last symbol, `Z`. 62 and 62² roll over like 10 and 100 in decimal."),
            predict("""
                print(62 ** 6 > 10 ** 10, 62 ** 7 // 10 ** 12)
                """, ["True 3", "False 3", "True 35", "False 0"], 0,
                    "6 chars give about 57 billion codes and 7 chars about 3.5 trillion: plenty for years of links."),
            predict("""
                String a = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
                long n = 0;
                for (char c : "1C".toCharArray()) n = n * 62 + a.indexOf(c);
                System.out.println(n);
                """, ["100", "74", "112", "38"], 0,
                    "`C` sits at index 38 (10 digits + 26 lowercase + 2). 1·62 + 38 = 100.", lang="java"),
            fill("Fill in the step so `encode(62)` prints `10` in base62.", """
                ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

                def encode(n):
                    out = []
                    while n:
                        n, r = ____
                        out.append(ALPHABET[r])
                    return "".join(reversed(out))

                print(encode(62))
                """, ["divmod(n, 62)", "divmod(n, 10)", "divmod(n, 36)"], 0,
                 "Each step peels off the lowest base-62 digit.", expect="10"),
            predict("""
                import heapq
                alice = [(50, "a3"), (30, "a2"), (10, "a1")]   # (timestamp, post), newest first
                bob = [(40, "b2"), (20, "b1")]
                feed = heapq.merge(alice, bob, key=lambda p: -p[0])
                print([pid for _, pid in list(feed)[:3]])
                """, ["['a3', 'b2', 'a2']", "['a3', 'a2', 'a1']", "['a1', 'b1', 'a2']", "['b2', 'a3', 'a2']"], 0,
                    "Fan-out on read is a k-way merge of followees' newest-first lists."),
            predict("""
                int limit = 5, allowed = 0;            // 5 requests per 60 s window
                map<long long, int> count;
                for (long long t : {55, 56, 57, 58, 59, 60, 61, 62, 63, 64}) {
                    long long w = t / 60;
                    if (count[w] < limit) { count[w]++; allowed++; }
                }
                cout << allowed << "\\n";
                """, ["10", "5", "6", "0"], 0,
                    "A fixed window resets at t = 60, so 10 requests pass within 10 seconds: the edge burst that sliding windows fix.", lang="cpp"),
            scenario("A celebrity with 50 million followers posts. With pure fan-out on write, what happens?",
                     ["One post triggers 50 million feed writes and delays everyone's feeds; use pull for such accounts", "Nothing unusual",
                      "The post is lost", "Followers see it before it's posted"], 0,
                    "That write amplification is why real feeds use a hybrid."),
            concept("Why must a chat server, not the sender's phone, assign message order?",
                    ["Device clocks are skewed and can be wrong, so server-assigned sequence numbers per conversation give one agreed order",
                     "Phones can't count", "It saves battery", "WebSockets require it"], 0,
                    "A single sequencer per conversation gives every participant the same order and lets clients detect gaps."),
            review("An AI wrote this push-notification worker. Messages are delivered at least once. What's the bug?", """
                def handle(msg):
                    user = users.get(msg["user_id"])
                    push.send(user.device_token, msg["text"])
                    db.mark_sent(msg["id"])
                    queue.ack(msg)
                """, ["No check whether msg['id'] was already sent, so a redelivered message notifies the user twice",
                      "Line 2 should cache users forever", "Line 5 should run before line 3 for speed", "Nothing is wrong"], 0,
                     "Check `db.is_sent(msg['id'])` first and skip duplicates. Acking before sending would lose notifications on a crash instead."),
            concept("A URL shortener sells click analytics. Which redirect status fits?",
                    ["302, so every click passes through the service", "301, so browsers cache it", "200 with the page content", "404 then retry"], 0,
                    "A cached 301 skips your servers and your click counter."),
            scenario("A million drivers send GPS every 4 seconds. Where should live locations go?",
                     ["An in-memory geospatial index keyed by cells, not a row-per-update SQL table", "One SQL row per update, queried with a full scan",
                      "Object storage", "The driver app only"], 0,
                     "250k updates per second of short-lived data belongs in memory, indexed by area for nearby searches."),
            order("Order the redirect path of a URL shortener.", [
                "The browser requests the short link",
                "The load balancer routes it to a redirect server",
                "The server looks the code up in the cache",
                "On a miss it reads the database and fills the cache",
                "It returns a 302 with the long URL in Location",
                "The browser follows Location to the long URL",
            ], "Cache first, database on a miss, then the redirect response."),
        ],
        hook=hook(
            "Classic designs are like standard cricket shots: the cover drive, the pull, the sweep. Batters drill them until they're automatic, then any new ball is a variation of one they know.",
            "Learn six designs cold; every new prompt reuses their parts.",
        ),
    ),
    topic(
        "algo-sd-lld", "Low-level design and object-oriented design rounds", "interview", 3, 6, 30,
        covers=[
            "Classes, interfaces and responsibilities (SOLID, composition over inheritance)",
            "Parking lot and elevator designs",
            "Design patterns that show up: strategy, state, observer, factory, singleton, builder",
            "Concurrency in LLD answers: check-then-act races, locks, thread-safe singletons",
            "Writing clean, extensible code under time (machine coding rounds)",
            "Language choice: Python, C++ or Java",
        ],
        brief=md("""
            - LLD turns a small system (parking lot, elevator, BookMyShow seat booking, Splitwise) into **classes, interfaces and methods**, often as running code.
            - Find **entities** (nouns) and **behaviours** (verbs); give each class one job; depend on **interfaces**; prefer **composition** ("a floor has spots") to deep inheritance.
            - Patterns that come up: **strategy** (pricing, spot choice), **state** (elevator, order status), **observer** (display boards), **factory** (vehicle types), **singleton** (sparingly), **builder**.
            - Mention **concurrency**: two cars must not get the same spot. Make check-and-assign atomic with a lock or compare-and-set.
            - In a **machine coding** round, get a working core flow with a demo first, then extend. Keep storage in memory behind an interface.
            - Use the language you're fastest and cleanest in; Java is the most common for LLD.
            - **Trap:** one giant `ParkingLot` class that does everything, plus inheritance for every variation.
        """),
        deep=md("""
            ### What the round looks like
            You get a small, familiar system and 45-90 minutes. Some companies want a class diagram and method signatures; many Indian product companies run a **machine coding** round where the code must compile, run a demo and handle edge cases. Either way you're judged on modelling, clean code, extensibility and whether it works.

            ### A method that works
            1. **Clarify use cases.** Parking lot: multiple floors? Vehicle types (bike, car, truck)? Spot sizes? Payment by hour? Entry and exit gates? Write 4-6 use cases and confirm them.
            2. **Find entities and responsibilities.** Nouns become classes (`ParkingLot`, `Floor`, `Spot`, `Vehicle`, `Ticket`, `Gate`); verbs become methods (`park`, `unpark`, `calculateFee`). Each class should have one reason to change.
            3. **Draw relationships.** Composition for "has a" (a floor has spots), inheritance only for real "is a" with shared behaviour (a car is a vehicle). Put variation behind interfaces.
            4. **Code the core flow** end to end, then add features.

            ### SOLID in one breath
            **S**ingle responsibility; **O**pen for extension, closed for modification (a new vehicle type shouldn't mean editing `park`); **L**iskov (a subclass must work wherever its parent does); **I**nterface segregation (small focused interfaces); **D**ependency inversion (depend on `FeeStrategy`, not on `HourlyFee`).

            ### Strategy: the pattern you'll use most
            Pricing changes by city, weekday and vehicle; keep it out of the core:

            ```python
            from abc import ABC, abstractmethod

            class FeeStrategy(ABC):
                @abstractmethod
                def fee(self, hours: int) -> int: ...

            class Hourly(FeeStrategy):
                def fee(self, hours): return 20 * max(1, hours)
            ```

            ```cpp
            struct FeeStrategy {
                virtual ~FeeStrategy() = default;
                virtual int fee(int hours) const = 0;
            };
            struct Hourly : FeeStrategy {
                int fee(int hours) const override { return 20 * std::max(1, hours); }
            };
            ```

            ```java
            interface FeeStrategy { int fee(int hours); }

            class Hourly implements FeeStrategy {
                public int fee(int hours) { return 20 * Math.max(1, hours); }
            }
            ```

            The lot takes a `FeeStrategy` in its constructor; adding weekend pricing is a new class, not an `if` in old code.

            ### Elevator
            Entities: `ElevatorSystem` (dispatcher), `Elevator` (current floor, direction, stops), `Request` (floor, direction), buttons, display. Each elevator is a **state machine**: idle, moving up, moving down, doors open. A **dispatch strategy** picks the car for a hall call (nearest car moving the right way), and each car serves stops with the **LOOK** idea: keep going in one direction while there are stops ahead, then reverse, like a disk arm. Both the dispatcher and the per-car stop order are strategies you can swap.

            ### Patterns and where they show up
            | pattern | typical use in LLD rounds |
            |---|---|
            | strategy | pricing, spot allocation, elevator dispatch, split rules in Splitwise |
            | state | elevator, order lifecycle, vending machine |
            | observer | display boards, notifying users when a booking changes |
            | factory | creating vehicles, payment methods or notifications by type |
            | singleton | one config or ID generator; avoid for anything you need to test |
            | builder | objects with many optional fields (a search query, a pizza order) |
            | decorator | add-ons such as toppings or insurance on a booking |

            ### Concurrency: say it before they ask
            Two gates call `park` at the same moment and both see spot A1 free: a **check-then-act** race. Fixes: hold a lock around find-and-assign (per floor, to keep contention low), or mark the spot with an atomic compare-and-set and retry if it fails. In a real system with a database, a unique constraint or a conditional update (`UPDATE spots SET car = ? WHERE id = ? AND car IS NULL`) does the same job. Seat booking adds **holds with expiry** so an abandoned checkout frees the seat. For singletons, Java's enum or holder-class idiom and C++'s function-local static (thread-safe since C++11) avoid lazy-init races.

            ### Clean code under time
            - A working, demoable core in the first 40-50 minutes beats beautiful half-code.
            - Store data in memory behind a repository interface, so a database could replace it.
            - Validate inputs and throw clear exceptions (`LotFullException`), not silent `null`s.
            - Good names, small methods, no god class, enums instead of magic strings.
            - Finish with a `main` that runs the use cases, and mention what you'd test.

            ### Language choice
            Use what you write fastest and most cleanly. **Java** is the most common in Indian LLD rounds: interfaces, enums and `synchronized`/`ReentrantLock` map straight to the concepts. **C++** works well (virtual functions, `unique_ptr` ownership, `std::mutex`); watch object slicing and ownership. **Python** is quickest to write (`abc`, `dataclass`, `Enum`, type hints) but say how you'd make it thread-safe, since interviewers sometimes question Python for concurrency questions.

            Use it when: any LLD or machine coding round, and every time you design classes at work.
        """),
        interview=[
            card("How do you start a parking lot LLD?",
                 "Clarify use cases (vehicle types, spot sizes, floors, gates, pricing), list entities and their responsibilities, sketch relationships with composition and interfaces, then code the core park/unpark flow before adding features.",
                 twists=["The interviewer adds electric-vehicle charging spots halfway through. Which classes change, ideally?"]),
            card("Composition or inheritance for spot types?",
                 "Usually composition or a simple size enum: a spot has a size and maybe features (charger). Deep inheritance (`CompactSpot`, `LargeSpot`, `LargeEVSpot`...) explodes as features combine.",
                 twists=["When is inheritance the right call in an LLD answer?"]),
            card("Which design pattern fits an elevator's behaviour and why?",
                 "The state pattern: an elevator responds to the same events (a call, arrival, door timeout) differently when idle, moving or with doors open. Each state is a class, so transitions are explicit and new states don't touch old ones. Dispatch is a strategy.",
                 twists=["How does the elevator decide which stop to serve next?"]),
            card("Two gates try to park cars in the last spot at the same time. How do you prevent a double assignment?",
                 "Make find-and-assign atomic: a lock around it (per floor to cut contention), an atomic compare-and-set on the spot, or a conditional database update. Return 'lot full' to the loser.",
                 twists=["Why isn't checking `if spot.isFree()` and then assigning enough?"], trap=True),
            card("Is the singleton pattern a good idea?",
                 "Occasionally, for genuinely single resources like configuration or an ID generator. It's global state, hides dependencies and makes testing hard, so prefer passing dependencies in. If used, make creation thread-safe.",
                 twists=["Show a thread-safe lazy singleton in Java or C++."], trap=True),
        ],
        checks=[
            predict("""
                from enum import Enum

                class Size(Enum):
                    SMALL = 1
                    MEDIUM = 2
                    LARGE = 3

                class Lot:
                    def __init__(self, spots):
                        self.free = {s: list(ids) for s, ids in spots.items()}

                    def park(self, size):
                        for s in Size:
                            if s.value >= size.value and self.free[s]:
                                return self.free[s].pop(0)
                        return None

                lot = Lot({Size.SMALL: ["S1"], Size.MEDIUM: ["M1"], Size.LARGE: ["L1"]})
                print(lot.park(Size.MEDIUM), lot.park(Size.SMALL), lot.park(Size.MEDIUM), lot.park(Size.SMALL))
                """, ["M1 S1 L1 None", "M1 S1 None None", "M1 S1 L1 L1", "L1 S1 M1 None"], 0,
                    "Each vehicle takes the smallest free spot that fits; the second car falls back to L1 and the last bike finds nothing."),
            predict("""
                import java.util.*;

                public class Main {
                    interface FeeStrategy { int fee(int hours); }
                    static class Flat implements FeeStrategy { public int fee(int h) { return 50; } }
                    static class Hourly implements FeeStrategy { public int fee(int h) { return 20 * Math.max(1, h); } }

                    public static void main(String[] args) {
                        List<FeeStrategy> strategies = List.of(new Flat(), new Hourly());
                        StringBuilder sb = new StringBuilder();
                        for (FeeStrategy f : strategies) sb.append(f.fee(0)).append(' ').append(f.fee(3)).append(' ');
                        System.out.println(sb.toString().trim());
                    }
                }
                """, ["50 50 20 60", "50 150 0 60", "50 50 0 60", "20 60 50 50"], 0,
                    "The lot calls `fee` without knowing which strategy it holds; Hourly charges at least one hour.", lang="java"),
            predict("""
                #include <iostream>
                #include <memory>
                #include <string>
                #include <vector>

                struct State {
                    virtual ~State() = default;
                    virtual std::string name() const { return "state"; }
                };
                struct Idle : State { std::string name() const override { return "idle"; } };
                struct Moving : State { std::string name() const override { return "moving"; } };

                int main() {
                    std::vector<std::unique_ptr<State>> v;
                    v.push_back(std::make_unique<Idle>());
                    v.push_back(std::make_unique<Moving>());
                    for (auto& s : v) std::cout << s->name() << " ";
                    State copy = *v[1];
                    std::cout << copy.name() << "\\n";
                }
                """, ["idle moving state", "idle moving moving", "state state state", "Error: CompileError"], 0,
                    "Calls through pointers dispatch virtually. Copying into a plain `State` slices off the `Moving` part.", lang="cpp"),
            review("An AI wrote this parking method for a lot with several entry gates running on threads. What's wrong?", """
                class ParkingLot:
                    def __init__(self, spots):
                        self.free_spots = set(spots)
                        self.lock = threading.Lock()

                    def park(self, car):
                        if not self.free_spots:
                            raise LotFull()
                        spot = min(self.free_spots)
                        self.issue_ticket(car, spot)
                        self.free_spots.discard(spot)
                        return spot
                """, ["The check, pick and removal aren't under self.lock, so two gates can get the same spot",
                      "Line 9: min() on a set is not allowed", "Line 8: it should return None instead of raising", "Nothing is wrong"], 0,
                     "The lock exists but is never taken. Wrap lines 7-11 in `with self.lock:` so find-and-assign is atomic."),
            review("An AI wrote this ticket-number generator used by many threads. What's the problem?", """
                class TicketCounter {
                    private static TicketCounter instance;
                    private int next = 1;

                    static TicketCounter get() {
                        if (instance == null) instance = new TicketCounter();
                        return instance;
                    }

                    int nextTicket() { return next++; }
                }
                """, ["Neither the lazy creation nor next++ is thread-safe: two instances or duplicate ticket numbers are possible",
                      "Static fields can't be private", "next should start at 0", "Nothing is wrong"], 0,
                     "Use an enum or holder-class singleton, and an AtomicInteger (or synchronized) for the counter.", lang="java"),
            fill("Fill in the decorator so `Car` must implement `size` (prints `must implement size`).", """
                from abc import ABC, abstractmethod

                class Vehicle(ABC):
                    @____
                    def size(self): ...

                class Car(Vehicle):
                    pass

                try:
                    Car()
                    print("created")
                except TypeError:
                    print("must implement size")
                """, ["abstractmethod", "staticmethod", "property"], 0,
                 "An ABC with an unimplemented abstract method can't be instantiated, so missing behaviour fails loudly.", expect="must implement size"),
            concept("Display boards on every floor must update when a spot is taken or freed. Which pattern fits?",
                    ["Observer", "Singleton", "Builder", "Adapter"], 0,
                    "Boards subscribe to spot events; the lot notifies them without knowing what they are."),
            concept("Adding a 'truck' vehicle type forces edits inside `park`, `unpark` and `fee`. Which principle is being broken?",
                    ["Open/closed", "Liskov substitution", "Interface segregation", "DRY only"], 0,
                    "New behaviour should arrive as new classes (a type, a strategy), not as edits scattered through old code."),
            concept("An elevator reacts to the same button press differently when idle, moving or with doors open. Which pattern models this best?",
                    ["State", "Factory", "Decorator", "Facade"], 0,
                    "Behaviour that depends on the current mode is what the state pattern captures."),
            scenario("A 90-minute machine coding round asks for a Splitwise-style expense sharer. You've clarified requirements. What next?",
                     ["Model the core classes and get add-expense and show-balances running with a demo, then add features",
                      "Design a microservice architecture with Kafka", "Write a full test suite before any code", "Build a polished CLI menu first"], 0,
                     "A working core flow is what gets scored first; extras come after it runs."),
            scenario("You're asked for a thread-safe lazy singleton in C++. What's the simplest correct answer?",
                     ["Return a function-local static from a static method; its initialisation is thread-safe since C++11",
                      "A global pointer checked with if (ptr == nullptr)", "A static pointer guarded by a volatile flag", "It can't be done in C++"], 0,
                     "Magic statics are initialised exactly once even with concurrent callers."),
            order("Order the steps of an LLD round.", [
                "Clarify use cases and constraints",
                "List entities and their responsibilities",
                "Sketch relationships and interfaces",
                "Code the core flow end to end",
                "Add features, validation and concurrency handling",
                "Run a demo and explain extension points",
            ], "Scope, model, interfaces, a working core, then breadth, then show it running."),
        ],
        hook=hook(
            "A good kitchen has stations: one cook on tandoor, one on curries, one on desserts. A new dish means a new station or recipe card, not rewiring the whole kitchen. That's single responsibility and open/closed.",
            "Nouns become classes, variation hides behind interfaces, and the core flow runs first.",
        ),
    ),
    topic(
        "algo-sd-storage", "Storage internals interviewers ask about", "interview", 2, 6, 30,
        covers=[
            "Indexes and B-trees (B+ trees, clustered vs secondary, composite indexes)",
            "LSM trees and write-heavy stores (memtable, WAL, SSTables, compaction, bloom filters)",
            "ACID transactions and isolation levels, with the anomalies each allows",
            "Read replicas and replication lag (sync vs async, read-your-writes)",
            "Choosing keys for sharding (hash vs range, hot keys, resharding)",
            "Caching database reads safely",
        ],
        brief=md("""
            - **B+ tree index:** sorted keys in wide pages, 3-4 levels deep even for billions of rows; leaves are linked for range scans. A composite index on `(a, b)` serves `a = ?` and `a = ? AND b = ?`, generally not `b = ?` alone.
            - **LSM tree** (RocksDB, Cassandra): writes go to a log and an in-memory memtable, flushed as sorted SSTables and merged by compaction. Fast writes; reads may check several files, helped by bloom filters.
            - **ACID:** atomic, consistent, isolated, durable. Isolation levels trade safety for speed: read committed allows non-repeatable reads; serializable allows no anomalies.
            - **Replicas** usually lag (async). Route a user's reads to the leader right after they write.
            - **Shard key:** high cardinality, even spread, matches the main query. Hash keys spread load; range keys keep scans local but create hot spots.
            - **Trap:** sharding by a timestamp or auto-increment range, which sends every new write to one shard.
        """),
        deep=md("""
            ### B-tree indexes
            Most relational indexes are **B+ trees**: balanced trees whose nodes are disk pages (8 KB in PostgreSQL, 16 KB in InnoDB) holding hundreds of keys each. With a fan-out of 500, three levels reach 125 million keys and four reach 62.5 billion, so a lookup touches 3-4 pages, and the top levels are usually in memory. Values (or row pointers) sit in the leaves, which are linked, so `WHERE price BETWEEN 100 AND 500 ORDER BY price` walks the leaves in order.

            - A **clustered** index stores rows in key order (InnoDB's primary key). A **secondary** index stores the key plus a pointer (in InnoDB, the primary key), so a lookup may need a second trip unless the index **covers** every column the query needs.
            - A **composite index** on `(city, created_at)` is sorted by city, then time. It serves `city = 'Pune'`, and `city = 'Pune' ORDER BY created_at`, but generally not `created_at > ...` alone: the **leftmost-prefix** rule (some engines have limited skip scans).
            - Random UUID primary keys scatter inserts across the tree and split pages; time-ordered ids (UUIDv7, snowflake-style) append near the end.

            ### LSM trees for write-heavy work
            A **log-structured merge tree** turns random writes into sequential ones:

            1. Append the write to a **write-ahead log** (for crash recovery).
            2. Insert it into the **memtable**, a sorted in-memory structure.
            3. When the memtable fills, flush it to disk as an immutable sorted **SSTable**.
            4. **Compaction** merges SSTables in the background, keeping the newest value per key and dropping deletes (tombstones).

            A read checks the memtable, then SSTables from newest to oldest. **Bloom filters** say "definitely not here" for most files, and sparse indexes find the block inside a file. The trade-off: B-trees favour reads and in-place updates; LSM trees favour write throughput and compression, paying with **read amplification** and compaction work. RocksDB, LevelDB, Cassandra, ScyllaDB and HBase are LSM-based; PostgreSQL and InnoDB are B-tree based.

            ### ACID and isolation levels
            **Atomicity:** all of a transaction or none. **Consistency:** constraints hold before and after. **Isolation:** concurrent transactions don't see each other's half-done work. **Durability:** committed data survives a crash (the WAL again).

            Full isolation is expensive, so databases offer levels:

            | level | prevents | still allows |
            |---|---|---|
            | read uncommitted | little | dirty reads |
            | read committed | dirty reads | non-repeatable reads, phantoms, lost updates |
            | repeatable read / snapshot | non-repeatable reads | write skew (and phantoms in the SQL standard's definition) |
            | serializable | all of the above | nothing; may abort transactions to keep it |

            PostgreSQL defaults to read committed and MySQL InnoDB to repeatable read. The classic bug is the **lost update**: two buyers read stock = 10, both write 9. Fix it with an atomic statement (`UPDATE items SET stock = stock - 1 WHERE id = ? AND stock > 0`), a row lock (`SELECT ... FOR UPDATE`), or optimistic locking with a version column. **Write skew**: two on-call doctors each check "someone else is on call" and both go off; only serializable (or an explicit lock) prevents it.

            ### Replicas and lag
            The leader streams its log to followers. **Synchronous** replication waits for a follower before confirming (durable, slower); **asynchronous** doesn't (fast, but the follower lags and a failover can lose the last writes). With async replicas, a user who edits their profile and refreshes may read an old copy. Fixes: **read-your-writes** (read from the leader for a short time after a user writes, or until the replica has caught up to the write's position), and **monotonic reads** (pin a user to one replica). Failover needs care: promote the most up-to-date follower and fence the old leader so two leaders never accept writes.

            ### Choosing a shard key
            Good keys have many distinct values, spread load evenly and match the main access pattern so most queries hit one shard.

            - **Hash of the key** (user id): even spread; range scans across users hit every shard.
            - **Range** (by name or time): efficient scans, but sequential keys pile new writes onto the last shard.
            - **Hot keys:** one celebrity or one flash-sale product can overload a shard anyway; split it with a suffix (`product#7#3`) or cache it.
            - Queries that don't include the shard key fan out to all shards; design around the main ones, and keep secondary lookups in a separate index table.
            - Plan resharding up front: consistent hashing or many small logical shards mapped onto fewer machines.

            ### Caching database reads safely
            Cache-aside with **write the DB, then delete the key** and a **TTL** on every entry. A rare race remains: a reader misses, reads the old row, a writer updates and deletes the key, then the reader puts the old row back. The TTL bounds how long that lasts; versioned values or a short delayed second delete shrink it further. Cache "not found" results briefly (**negative caching**) so missing ids don't hammer the DB, and never cache data whose staleness costs money (a seat's availability at checkout) without re-checking the database.

            Use it when: deep dives on the data layer, and choosing a database or index at work.
        """),
        interview=[
            card("Why do databases use B+ trees rather than binary search trees for indexes?",
                 "Disk and SSD read whole pages, so a node should fill a page with hundreds of keys. That high fan-out keeps the tree 3-4 levels deep for billions of rows, and linked leaves make range scans sequential.",
                 twists=["Roughly how many page reads does a lookup in a billion-row table take?"]),
            card("When would you choose an LSM-based store over a B-tree one?",
                 "For write-heavy workloads such as logs, metrics, messages or time series: LSM trees turn writes into sequential appends and compress well. The cost is slower point reads (several files to check, helped by bloom filters) and compaction work.",
                 twists=["Why does an LSM store need a write-ahead log if it flushes memtables anyway?"]),
            card("What does read committed allow that repeatable read doesn't?",
                 "Non-repeatable reads: the same row read twice in one transaction can return different values because another transaction committed in between. Both still allow some anomalies; only serializable prevents write skew.",
                 twists=["Two buyers both read stock = 1 and both buy. Which isolation level or SQL fixes it?"], trap=True),
            card("A user updates their name, refreshes, and sees the old one. What happened and how do you fix it?",
                 "Their read went to an asynchronous replica that hadn't caught up. Provide read-your-writes: route that user's reads to the leader for a short window after a write, or to a replica known to have applied it.",
                 twists=["Why not make every replica synchronous?"]),
            card("How do you choose a shard key for an orders table?",
                 "Pick a high-cardinality key that spreads writes evenly and matches the main query, such as customer id (hashed) if most queries are 'my orders'. Avoid created_at or auto-increment ranges, which send all new writes to one shard.",
                 twists=["Support wants to look orders up by order id too. How, without hitting every shard?"]),
        ],
        checks=[
            predict("""
                fanout = 500
                rows = 1_000_000_000
                levels, reach = 1, fanout
                while reach < rows:
                    reach *= fanout
                    levels += 1
                print(levels)
                """, ["4", "3", "30", "9"], 0,
                    "500³ = 125 million is too few; 500⁴ = 62.5 billion covers a billion rows. A binary tree would need about 30 levels."),
            predict("""
                memtable, sstables, LIMIT = {}, [], 2

                def put(k, v):
                    memtable[k] = v
                    if len(memtable) >= LIMIT:
                        sstables.append(dict(sorted(memtable.items())))
                        memtable.clear()

                def get(k):
                    if k in memtable:
                        return memtable[k]
                    for table in reversed(sstables):
                        if k in table:
                            return table[k]
                    return None

                put("a", 1); put("b", 2); put("a", 3); put("c", 4); put("d", 5)
                print(get("a"), len(sstables), memtable)
                """, ["3 2 {'d': 5}", "1 2 {'d': 5}", "3 3 {}", "1 1 {'c': 4, 'd': 5}"], 0,
                    "Reads search newest first, so the second SSTable's `a = 3` wins over the first's `a = 1`."),
            predict("""
                stock = 10
                seen_by_a = stock      # transaction A reads
                seen_by_b = stock      # transaction B reads before A writes
                stock = seen_by_a - 1  # A writes
                stock = seen_by_b - 1  # B overwrites
                print(stock)
                """, ["9", "8", "10", "Error: ValueError"], 0,
                    "A lost update: two sales, one decrement. Use `SET stock = stock - 1`, a row lock or a version check."),
            predict("""
                long[] users = {101, 202, 303, 404, 505};
                int[] counts = new int[4];
                for (long u : users) counts[(int) (u % 4)]++;
                System.out.println(Arrays.toString(counts));
                """, ["[1, 2, 1, 1]", "[2, 1, 1, 1]", "[1, 1, 1, 2]", "[0, 2, 2, 1]"], 0,
                    "Hash (here mod) sharding by user id: 404 → 0, 101 and 505 → 1, 202 → 2, 303 → 3.", lang="java"),
            fill("Fill in the condition so only the first booking of seat 7 succeeds (prints `True False`).", """
                import sqlite3
                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE seats (id INTEGER PRIMARY KEY, holder TEXT)")
                db.execute("INSERT INTO seats VALUES (7, NULL)")

                def book(user):
                    cur = db.execute("UPDATE seats SET holder = ? WHERE id = 7 ____", (user,))
                    return cur.rowcount == 1

                print(book("asha"), book("ravi"))
                """, ["AND holder IS NULL", "OR holder IS NULL", "AND holder = NULL"], 0,
                 "A conditional update is atomic: the second one matches no row. `= NULL` never matches anything in SQL.", expect="True False"),
            concept("Under **read committed**, which anomaly can still happen?",
                    ["Non-repeatable read: the same row changes between two reads in one transaction", "Dirty read of uncommitted data",
                     "A committed write vanishing after a crash", "Reading another table's rows by mistake"], 0,
                    "Read committed only promises you never see uncommitted data."),
            concept("An index exists on `(city, created_at)`. Which query can use it best?",
                    ["WHERE city = 'Pune' ORDER BY created_at DESC", "WHERE created_at > '2026-01-01'", "WHERE name = 'Asha'", "WHERE city LIKE '%une'"], 0,
                    "The index is sorted by city first, then time within each city: the leftmost-prefix rule."),
            concept("Why do LSM-based stores use bloom filters?",
                    ["To skip SSTables that definitely don't contain a key, cutting read cost", "To compress values", "To make writes durable",
                     "To order keys inside the memtable"], 0,
                    "A bloom filter can say 'not here' with certainty, so most files are never opened for a point read."),
            review("An AI proposed this shard function for a busy orders table. What's the main risk?", """
                def shard_for(order):
                    # one shard per month keeps old data easy to archive
                    return f"orders_{order.created_at:%Y_%m}"
                """, ["Every new order goes to the current month's shard, so one machine takes all the write load",
                      "f-strings can't format dates", "Archiving becomes impossible", "Nothing is wrong"], 0,
                     "Time-range sharding is great for archiving but makes the newest shard a hot spot. Hash by customer or order id for writes."),
            review("An AI wrote this cache for product pages. Prices change a few times a day. What's the problem?", """
                def get_product(pid):
                    p = cache.get(f"product:{pid}")
                    if p is None:
                        p = db.load_product(pid)
                        cache.set(f"product:{pid}", p)
                    return p
                """, ["Line 5: no TTL, so a stale value left by a race with an update, or a missed delete, is never corrected",
                      "Line 4: the DB should be read before the cache", "Line 2: keys can't contain colons", "Nothing is wrong"], 0,
                     "Always set a TTL as a safety net, and delete the key after each DB update."),
            scenario("A user changes their delivery address, reloads the page, and sees the old one. Writes go to the leader, reads to async replicas. Best fix?",
                     ["Read this user's data from the leader for a short window after they write", "Make all replicas synchronous worldwide",
                      "Cache the old address longer", "Tell the user to wait a minute"], 0,
                     "Read-your-writes fixes what users notice without making every write wait for every replica."),
            order("Order an LSM store's write path.", [
                "Append the write to the write-ahead log",
                "Insert it into the in-memory memtable",
                "Flush the full memtable to disk as a sorted SSTable",
                "Compaction merges SSTables and drops overwritten values",
            ], "Log for durability, memtable for speed, flush when full, compact in the background."),
        ],
        hook=hook(
            "A B-tree is a library catalogue: a few drawers lead you to the exact shelf. An LSM tree is a busy clerk who jots every new record in a notebook and files batches into the cabinets at the end of the day, tidying older folders when there's time.",
            "B-trees read fast and update in place; LSM trees write fast and tidy up later.",
        ),
    ),
    topic(
        "algo-sd-api", "API design and data modelling", "interview", 2, 6, 28,
        covers=[
            "REST resources, verbs and status codes",
            "Pagination (offset vs cursor), filtering, sorting and versioning",
            "Idempotency keys for safe retries",
            "Schema design for a feature",
            "Choosing between SQL tables and documents",
            "Rate limits and auth at the API edge (authentication vs authorization)",
        ],
        brief=md("""
            - **REST:** URLs name **resources** (`/users/42/orders`), HTTP verbs say what to do. GET reads; POST creates; PUT replaces; PATCH changes part; DELETE removes. GET, PUT and DELETE are idempotent; POST isn't.
            - Status codes: 201 created, 204 no content, 400 bad input, **401** not logged in, **403** logged in but not allowed, 404, 409 conflict, **429** too many requests.
            - **Pagination:** offset is simple but slow on deep pages and skips or repeats rows when data changes; a **cursor** (`?after=<last id>`) is stable and fast.
            - Version with `/v1/`; additive changes need no new version.
            - **Idempotency key:** the client sends one per action; the server replays the stored response on a retry.
            - **Data model:** start from the queries. Relational tables for linked, transactional data; documents for self-contained, varied records.
            - The **gateway** authenticates and rate-limits; each service still checks the caller may touch *that* object.
            - **Trap:** checking login but not ownership, so `/orders/1002` shows someone else's order.
        """),
        deep=md("""
            ### Resources and verbs
            Name things, not actions: `POST /bookings`, not `POST /createBooking`. Nest only for real ownership (`/users/42/addresses`), keep URLs plural and lowercase.

            | verb | meaning | safe | idempotent |
            |---|---|---|---|
            | GET | read | yes | yes |
            | POST | create / trigger | no | no |
            | PUT | replace whole resource | no | yes |
            | PATCH | partial update | no | not guaranteed |
            | DELETE | remove | no | yes |

            Return honest status codes: **201** with a `Location` header after create, **204** after a delete, **400** for invalid input, **401** when credentials are missing or invalid, **403** when the user is known but not allowed, **404**, **409** for a conflict (seat already booked), **422** when the body parses but fails validation (common convention), **429** when rate-limited, **5xx** only for server faults. A 200 with `{"error": ...}` in the body breaks every client's retry logic.

            REST isn't the only style: **gRPC** (binary, typed contracts, streaming) is common between internal services, and **GraphQL** lets clients ask for exactly the fields a screen needs. Mention them when they fit.

            ### Pagination, filtering, sorting
            **Offset** (`?page=200&size=50`) makes the database read and throw away 9,950 rows, and when a new item arrives between requests, everything shifts: page 2 repeats the last item of page 1. **Cursor** (keyset) pagination remembers where you stopped:

            ```sql
            SELECT id, total FROM orders
            WHERE customer_id = $1 AND id < $2      -- $2 = last id the client saw
            ORDER BY id DESC
            LIMIT 20;
            ```

            The response carries `next_cursor` (often the last id, base64-encoded so clients treat it as opaque). It needs a unique, indexed sort key; for "sort by created_at", use `(created_at, id)` as the cursor. Cap `limit` on the server. Filters and sorts are query parameters with an allowlist (`?status=paid&sort=-created_at`), never raw SQL fragments.

            ### Versioning
            Adding an optional field or a new endpoint is backward compatible; removing or renaming fields, or changing their meaning, isn't. Put the major version in the path (`/v1/`) or a header, run old and new side by side, and give clients a deprecation date. Mobile apps stay installed for years, so old versions live long.

            ### Idempotency keys
            A client sends `Idempotency-Key: <uuid>` with a payment. The server, in one transaction, records the key with a hash of the request and, once done, the response. A retry with the same key gets the stored response; the same key with a different body is rejected. Keys expire after a day or so.

            ```python
            def create_payment(key, body):
                saved = store.get(key)
                if saved:
                    if saved.body_hash != hash_of(body):
                        return 422, {"error": "key reused with a different request"}
                    return saved.status, saved.response
                status, response = charge(body)               # the real work, once
                store.put(key, hash_of(body), status, response, ttl_hours=24)
                return status, response
            ```

            In production the check-and-insert must be atomic (a unique constraint on the key), so two simultaneous retries can't both charge.

            ### Designing the schema for a feature
            Start from the screens and the queries, not the nouns. For movie seat booking: "show the seat map for a show", "book seats atomically", "list my bookings".

            - `shows(id, movie_id, screen_id, starts_at)`
            - `show_seats(show_id, seat_id, status, held_until, booking_id)` with primary key `(show_id, seat_id)`
            - `bookings(id, user_id, show_id, amount, status, created_at)` indexed by `(user_id, created_at)`

            Booking is a conditional update (`WHERE status = 'free' OR held_until < now()`) inside a transaction, so a seat can't be sold twice. Store money as integer paise, not floats. Denormalise only where a hot query needs it.

            ### SQL tables or documents?
            | choose relational tables when | choose documents when |
            |---|---|
            | entities link to each other and you join them | a record is read and written as one unit |
            | you need multi-row transactions and constraints | attributes vary a lot between records |
            | queries are ad hoc or change over time | access is mostly by one key |

            An e-commerce site can keep orders and payments in tables and product attributes (phones have RAM, sarees have fabric) as a JSON document column (PostgreSQL `jsonb`) or in a document store.

            ### The edge: auth and rate limits
            **Authentication** asks who you are; **authorization** asks what you may do. Users log in through an auth server (OAuth 2.0 / OpenID Connect) and get a short-lived access token (often a signed JWT) plus a refresh token; server-to-server callers use API keys or mutual TLS. The **API gateway** terminates TLS, verifies the token, applies per-key rate limits (429 with `Retry-After`), and enforces request size limits. Each service still checks **object-level** permission: `order.user_id == caller.id`. Missing that check is an **IDOR**, one of the most common API vulnerabilities.

            Use it when: the API and data-model step of every design round, and any endpoint you write at work.
        """),
        interview=[
            card("401 vs 403?",
                 "401 Unauthorized means the request has no valid credentials: log in or send a valid token. 403 Forbidden means the server knows who you are and you're not allowed to do this.",
                 twists=["A logged-in user requests another user's invoice. 403 or 404, and why might you choose 404?"], trap=True),
            card("Why prefer cursor pagination for a feed?",
                 "It stays fast on deep pages because the query seeks with an indexed `WHERE id < cursor` instead of skipping rows, and it doesn't repeat or skip items when new ones arrive between requests.",
                 twists=["When is offset pagination still fine?", "How do you build a cursor when sorting by a non-unique column like price?"]),
            card("Which HTTP methods are idempotent, and why does it matter?",
                 "GET, PUT and DELETE (also HEAD and OPTIONS) are idempotent; POST isn't, and PATCH isn't guaranteed to be. Clients, proxies and gateways may retry idempotent requests automatically; non-idempotent ones need an idempotency key to retry safely.",
                 twists=["Is `DELETE /cart/items/5` still idempotent if the second call returns 404?"], trap=True),
            card("How do you version a public API?",
                 "Keep changes additive when you can. For breaking changes, introduce `/v2/` (or a version header), run both, announce a deprecation date and monitor who still calls v1 before turning it off.",
                 twists=["Renaming a JSON field from `userName` to `username`: breaking or not?"]),
            card("Design the tables for seat booking.",
                 "Shows, a show_seats table keyed by (show_id, seat_id) with a status, hold expiry and booking id, and bookings keyed by id and indexed by user. Book with a conditional update in a transaction so a seat moves from free to held to booked only once.",
                 twists=["How do you release seats when someone abandons the payment page?"]),
            card("The gateway checks the JWT. Is the service now safe?",
                 "No. The gateway proves who the caller is; the service must still check that this caller may access this specific object, otherwise changing an id in the URL leaks other users' data (IDOR).",
                 twists=["Where would you put the ownership check so no endpoint forgets it?"]),
        ],
        checks=[
            predict("""
                orders = list(range(1, 8))          # ids sorted ascending

                def page(after_id, limit):
                    rows = [o for o in orders if o > after_id][:limit]
                    next_cursor = rows[-1] if len(rows) == limit else None
                    return rows, next_cursor

                cursor, pages = 0, []
                while cursor is not None:
                    rows, cursor = page(cursor, 3)
                    pages.append(rows)
                print(pages)
                """, ["[[1, 2, 3], [4, 5, 6], [7]]", "[[1, 2, 3], [4, 5, 6]]", "[[1, 2, 3], [3, 4, 5], [5, 6, 7]]", "[[0, 1, 2], [3, 4, 5], [6, 7]]"], 0,
                    "Each page starts after the last id seen; a short page means there's nothing more."),
            predict("""
                feed = ["p5", "p4", "p3", "p2", "p1"]   # newest first
                page1 = feed[0:2]
                feed.insert(0, "p6")                    # a new post arrives
                page2 = feed[2:4]
                print(page1, page2)
                """, ["['p5', 'p4'] ['p4', 'p3']", "['p5', 'p4'] ['p3', 'p2']", "['p6', 'p5'] ['p4', 'p3']", "['p5', 'p4'] ['p6', 'p3']"], 0,
                    "Offsets shift when items are added, so p4 appears twice. A cursor ('older than p4') wouldn't repeat it."),
            predict("""
                processed = {}
                balance = 1000

                def pay(key, amount):
                    global balance
                    if key in processed:
                        return processed[key]
                    balance -= amount
                    processed[key] = f"ok, balance {balance}"
                    return processed[key]

                print(pay("k1", 200))
                print(pay("k1", 200))
                print(pay("k2", 50))
                """, ["ok, balance 800\nok, balance 800\nok, balance 750", "ok, balance 800\nok, balance 600\nok, balance 550",
                      "ok, balance 800\nError: KeyError", "ok, balance 800\nok, balance 800\nok, balance 800"], 0,
                    "The retry with k1 replays the saved response instead of charging again; k2 is a new payment."),
            predict("""
                TreeMap<Integer, String> orders = new TreeMap<>();
                for (int id = 10; id <= 70; id += 10) orders.put(id, "order-" + id);
                List<Integer> page = new ArrayList<>();
                for (int id : orders.tailMap(30, false).keySet()) {
                    if (page.size() == 2) break;
                    page.add(id);
                }
                System.out.println(page);
                """, ["[40, 50]", "[30, 40]", "[10, 20]", "[40, 50, 60, 70]"], 0,
                    "Keyset pagination in miniature: everything strictly after cursor 30, first 2. Like `WHERE id > 30 ORDER BY id LIMIT 2`.", lang="java"),
            fill("Fill in a method that is NOT safe to retry blindly (prints `True False`).", """
                IDEMPOTENT = {"GET", "HEAD", "PUT", "DELETE"}

                def safe_to_retry(method):
                    return method in IDEMPOTENT

                print(safe_to_retry("PUT"), safe_to_retry(____))
                """, ['"POST"', '"GET"', '"DELETE"'], 0,
                 "POST creates or triggers something each time; retry it only with an idempotency key.", expect="True False"),
            concept("A logged-in student calls `DELETE /courses/7`, but only teachers may delete courses. Best status?",
                    ["403 Forbidden", "401 Unauthorized", "400 Bad Request", "500 Internal Server Error"], 0,
                    "The caller is authenticated (so not 401) but lacks permission."),
            concept("Which change to a public JSON API is backward compatible?",
                    ["Adding a new optional field to responses", "Renaming `phone` to `mobile`", "Changing `amount` from rupees to paise",
                     "Making an optional request field required"], 0,
                    "Clients ignore fields they don't know; renames, unit changes and new requirements break them."),
            review("An AI wrote this endpoint. Users are authenticated by `current_user`. What's the security bug?", """
                @app.get("/api/v1/orders/{order_id}")
                def get_order(order_id: int, user=Depends(current_user)):
                    order = db.get_order(order_id)
                    if order is None:
                        raise HTTPException(status_code=404)
                    return order
                """, ["It never checks order.user_id == user.id, so any user can read any order by changing the id",
                      "Line 1: version numbers don't belong in URLs", "Line 5: it should return 400, not 404", "Nothing is wrong"], 0,
                     "Authentication isn't authorization. This is an IDOR; check ownership and return 404 or 403."),
            review("An AI wrote this listing endpoint for a table with 50 million events. What's the biggest problem?", """
                @app.get("/v1/events")
                def list_events(page: int = 1, size: int = 50):
                    sql = "SELECT * FROM events ORDER BY id LIMIT %s OFFSET %s"
                    return db.query(sql, (size, (page - 1) * size))
                """, ["Deep pages make the DB scan and discard (page−1)·size rows, and size has no upper limit",
                      "Line 3: the query is open to SQL injection", "OFFSET must come before LIMIT", "Nothing is wrong"], 0,
                     "Switch to `WHERE id > :cursor ORDER BY id LIMIT :size` and cap size. The parameters are passed safely, so it's not injection."),
            scenario("A shopping site sells phones (RAM, storage), sarees (fabric, length) and books (author, ISBN). Where do product attributes go?",
                     ["A document store or a JSON column, with orders and payments kept in relational tables",
                      "One table with a column for every attribute of every category", "A new table per category, joined on every page view",
                      "Object storage"], 0,
                     "Varied, self-contained attributes fit documents; money and order state need relational transactions."),
            scenario("You're modelling a cricket scoring app. The main screens show ball-by-ball commentary for a match and the scorecard. What's the core table?",
                     ["deliveries(match_id, innings, over, ball, batter, bowler, runs, extras, wicket) keyed by (match_id, innings, over, ball)",
                      "One row per match with a giant text column", "A table per player", "One table per over"], 0,
                     "Model the event that happens (a delivery) and derive the scorecard from it, keyed by how screens read it."),
            order("Order what happens to an API request at the edge (as described above).", [
                "The gateway terminates TLS",
                "It verifies the access token or API key",
                "It applies the rate limit for that key",
                "It routes the request to the service",
                "The service checks the caller may access this object",
            ], "Know who is calling before limiting per key, and check object-level permission in the service."),
        ],
        hook=hook(
            "A good API is a restaurant menu: dishes are nouns, the waiter's verbs are few and predictable, a second 'yes, that order' doesn't bring two plates, and the doorman checks your booking but the waiter still checks it's your table.",
            "Nouns in URLs, honest status codes, cursors for pages, keys for retries, ownership checks everywhere.",
        ),
    ),
]


MEDIA = {
    "algo-sd-basics": [
        diagram(
            "A 45-minute design round",
            "Rough timings. Requirements and numbers come before any boxes; deep dives get the most time.",
            [
                box("req", "requirements", 0, 0, "5 min: features + scale", "accent"),
                box("est", "estimates", 1, 0, "5 min: QPS, storage", "plain"),
                box("api", "APIs + data model", 2, 0, "a few endpoints, tables", "plain"),
                box("hld", "high-level design", 3, 0, "10 min: end to end", "object"),
                box("deep", "deep dives", 3, 1, "15-20 min: hard parts", "accent"),
                box("wrap", "trade-offs + wrap-up", 3, 2, "5 min: failures, 10x", "muted"),
            ],
            [arrow("req", "est"), arrow("est", "api"), arrow("api", "hld"), arrow("hld", "deep"), arrow("deep", "wrap")],
        ),
    ],
    "algo-sd-building-blocks": [
        diagram(
            "The usual building blocks",
            "Static files come from the CDN; dynamic requests go through the load balancer to stateless servers, which try the cache before the database and push slow work onto a queue.",
            [
                box("client", "client", 0, 2, "browser / app", "name"),
                box("cdn", "CDN", 0, 0, "images, JS, CSS", "plain"),
                box("obj", "object storage", 1, 0, "photos, videos", "muted"),
                box("lb", "load balancer", 1, 2, "health checks", "plain"),
                box("app", "app servers", 2, 2, "stateless, N copies", "object"),
                box("cache", "cache", 3, 1, "Redis, cache-aside", "accent"),
                box("db", "primary DB", 3, 3, "source of truth", "object"),
                box("rep", "read replica", 4, 3, "async copy", "muted"),
                box("q", "message queue", 2, 4, "order placed", "plain"),
                box("work", "workers", 3, 4, "email, invoice PDF", "plain"),
            ],
            [
                arrow("client", "cdn", "static", dashed=True), arrow("cdn", "obj", "miss"), arrow("client", "lb"),
                arrow("lb", "app"), arrow("app", "cache"), arrow("app", "db"), arrow("db", "rep", "replicate"),
                arrow("app", "q"), arrow("q", "work"),
            ],
        ),
    ],
    "algo-sd-concepts": [
        diagram(
            "Consistent hashing ring (positions 0-99)",
            "Each key goes clockwise to the next node. Adding D at 90 takes only the keys between 70 and 90 from A; nothing else moves.",
            [
                box("a", "node A", 2, 0, "position 10", "object"),
                box("b", "node B", 4, 2, "position 40", "object"),
                box("c", "node C", 2, 4, "position 70", "object"),
                box("d", "new node D", 0, 2, "position 90", "accent"),
                box("k1", "key h=25", 3, 1, "owned by B", "name"),
                box("k2", "key h=55", 3, 3, "owned by C", "name"),
                box("k3", "key h=85", 1, 3, "was A, now D", "name"),
                box("k4", "key h=5", 1, 1, "owned by A", "name"),
            ],
            [
                arrow("a", "b"), arrow("b", "c"), arrow("c", "d"), arrow("d", "a"),
                arrow("k1", "b"), arrow("k2", "c"), arrow("k3", "d", "moved", dashed=True), arrow("k4", "a"),
            ],
        ),
    ],
    "algo-sd-classics": [
        diagram(
            "URL shortener",
            "Writes lease id blocks and store code to URL; redirects hit the cache first and log clicks asynchronously.",
            [
                box("client", "browser", 0, 1, None, "name"),
                box("lb", "load balancer", 1, 1, None, "plain"),
                box("write", "shorten service", 2, 0, "POST /urls", "object"),
                box("read", "redirect service", 2, 2, "GET /{code} -> 302", "object"),
                box("ids", "id blocks", 3, 0, "leased counter ranges", "muted"),
                box("cache", "cache", 3, 2, "code -> long URL", "accent"),
                box("db", "key-value DB", 4, 1, "code, url, owner", "plain"),
                box("q", "click queue", 3, 3, "async", "plain"),
                box("an", "analytics", 4, 3, "counts per link", "muted"),
            ],
            [
                arrow("client", "lb"), arrow("lb", "write"), arrow("lb", "read"), arrow("write", "ids", "next id"),
                arrow("write", "db", "save"), arrow("read", "cache"), arrow("read", "db", "miss", dashed=True),
                arrow("read", "q", "click"), arrow("q", "an"),
            ],
        ),
    ],
    "algo-sd-lld": [
        diagram(
            "Parking lot classes",
            "Composition for 'has a', inheritance only for real 'is a', and pricing behind an interface so new rules are new classes.",
            [
                box("lot", "ParkingLot", 0, 1, "floors, gates", "object"),
                box("floor", "ParkingFloor", 1, 1, "spots by size", "object"),
                box("spot", "ParkingSpot", 2, 1, "id, size, free?", "object"),
                box("ticket", "Ticket", 3, 1, "spot, entry time", "plain"),
                box("fee", "FeeStrategy", 4, 1, "interface: fee(hours)", "accent"),
                box("gate", "EntryGate", 0, 3, "park(vehicle)", "plain"),
                box("veh", "Vehicle", 2, 3, "abstract: size()", "accent"),
                box("car", "Car", 1, 4, None, "name"),
                box("bike", "Bike", 3, 4, None, "name"),
            ],
            [
                arrow("lot", "floor", "has many"), arrow("floor", "spot", "has many"), arrow("ticket", "spot", "for"),
                arrow("ticket", "fee", "priced by"), arrow("gate", "lot", "asks"), arrow("ticket", "veh", "for"),
                arrow("car", "veh", "is a", dashed=True), arrow("bike", "veh", "is a", dashed=True),
            ],
        ),
    ],
    "algo-sd-storage": [
        diagram(
            "A small B+ tree",
            "Internal nodes only guide the search; all keys live in the leaves, which are linked so range scans read left to right.",
            [
                box("root", "40 | 80", 2, 0, "root", "accent"),
                box("l1", "10 20 30", 0, 2, "leaf", "object"),
                box("l2", "40 50 70", 2, 2, "leaf", "object"),
                box("l3", "80 90", 4, 2, "leaf", "object"),
            ],
            [
                arrow("root", "l1", "< 40"), arrow("root", "l2", "40-79"), arrow("root", "l3", ">= 80"),
                arrow("l1", "l2", "next", dashed=True), arrow("l2", "l3", "next", dashed=True),
            ],
        ),
        diagram(
            "LSM tree write and read paths",
            "Writes are appends plus an in-memory insert. Reads check the memtable, then SSTables newest first, skipping files their bloom filter rules out.",
            [
                box("w", "write", 0, 0, None, "name"),
                box("wal", "write-ahead log", 1, 0, "append-only, on disk", "muted"),
                box("mem", "memtable", 1, 1, "sorted, in memory", "accent"),
                box("l0", "SSTable (new)", 2, 1, "immutable, sorted", "object"),
                box("l1", "SSTable (old)", 3, 1, "merged by compaction", "object"),
                box("bloom", "bloom filters", 2, 2, "skip files without key", "plain"),
                box("r", "read", 0, 2, None, "name"),
            ],
            [
                arrow("w", "wal", "1 append"), arrow("w", "mem", "2 insert"), arrow("mem", "l0", "flush when full"),
                arrow("l0", "l1", "compaction"), arrow("r", "mem", "check first"), arrow("r", "bloom"),
                arrow("bloom", "l0", dashed=True), arrow("bloom", "l1", dashed=True),
            ],
        ),
    ],
    "algo-sd-api": [
        diagram(
            "The API edge",
            "The gateway knows who is calling and limits them; the service decides whether this caller may touch this object, and replays retries by idempotency key.",
            [
                box("client", "client app", 0, 1, None, "name"),
                box("auth", "auth server", 1, 0, "OAuth: issues tokens", "muted"),
                box("gw", "API gateway", 1, 1, "TLS, token, rate limit", "accent"),
                box("rl", "rate-limit counters", 1, 2, "per key, in Redis", "plain"),
                box("svc", "orders service", 2, 1, "checks ownership", "object"),
                box("idem", "idempotency store", 3, 0, "key -> response", "plain"),
                box("db", "orders DB", 3, 1, None, "object"),
            ],
            [
                arrow("client", "auth", "log in", dashed=True), arrow("client", "gw", "request + token"), arrow("gw", "rl"),
                arrow("gw", "svc"), arrow("svc", "idem"), arrow("svc", "db"),
            ],
        ),
    ],
}
