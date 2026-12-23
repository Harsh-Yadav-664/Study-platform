from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 8,
    "id": "cp-geo",
    "title": "Computational geometry",
    "goal": "Solve the geometry that contests ask without precision bugs.",
}

TOPICS = [
    # ------------------------------------------------------------------ basics
    topic(
        "cp-geo-basics", "Points, vectors and the cross product", "interview", 2, 4, 22,
        covers=[
            "Points as integer pairs (and vectors as differences of points)",
            "Dot and cross products, and what their signs and sizes mean",
            "Orientation test: left turn, right turn or collinear",
            "Segment intersection, including touching and collinear overlap",
            "Point in polygon: inside, outside or on the boundary",
            "Integer arithmetic over floating point, and overflow limits",
        ],
        brief=md("""
            - Store a point as two integers, `long long x, y`. A **vector** is a difference of points: `b - a`.
            - **Dot** `a.x*b.x + a.y*b.y`: positive for an angle under 90°, zero if perpendicular, negative over 90°.
            - **Cross** `a.x*b.y - a.y*b.x`: positive means `b` is counterclockwise from `a`; zero means parallel. Its absolute value is twice the triangle's area.
            - **Orientation** of `a, b, c` is the sign of `cross(b - a, c - a)`: left turn (+), right turn (-), collinear (0).
            - Segments cross properly when each one's endpoints lie on opposite sides of the other; touching needs an on-segment check.
            - **Point in polygon:** cast a ray to the right and count edge crossings; odd means inside. Check the boundary first.
            - Signs of integer cross products are exact. Floats are not.
            - **Trap:** multiplying two cross products to test "opposite signs". Each can be ~10¹⁸, so the product overflows. Compare signs instead.
        """),
        deep=md("""
            ### Points and vectors
            Contest geometry is almost always given in integer coordinates, and almost every question ("does this turn left?", "do these cross?", "is this inside?") can be answered with signs of products. Keep everything in `long long` and you get exact answers.

            ```cpp
            struct P {
                long long x, y;
                P operator-(const P& o) const { return {x - o.x, y - o.y}; }
            };
            long long dot(P a, P b)   { return a.x * b.x + a.y * b.y; }
            long long cross(P a, P b) { return a.x * b.y - a.y * b.x; }
            long long orient(P a, P b, P c) { return cross(b - a, c - a); }
            ```

            ### What the two products tell you
            | value | sign > 0 | sign = 0 | sign < 0 |
            |---|---|---|---|
            | `dot(a, b)` | angle < 90° | perpendicular | angle > 90° |
            | `cross(a, b)` | `b` is counterclockwise of `a` | parallel (same or opposite) | `b` is clockwise of `a` |

            `|cross(a, b)|` is the area of the parallelogram on `a` and `b`, so a triangle's area is `|orient(a, b, c)| / 2`. Keep the doubled value as an integer as long as you can.

            ### Orientation
            Stand at `a`, face `b`. `orient(a, b, c) > 0` means `c` is on your left (a counterclockwise turn), `< 0` on your right, `0` straight ahead or behind. Almost everything else in this stage is built from this one test.

            ### Segment intersection
            Segments `ab` and `cd` cross at a single interior point exactly when `c` and `d` are on strictly opposite sides of line `ab`, and `a` and `b` are on strictly opposite sides of line `cd`. If some orientation is 0, an endpoint lies on the other segment's line; it touches only if it also lies inside that segment's bounding box.

            ```cpp
            int sgn(long long v) { return (v > 0) - (v < 0); }
            bool onSeg(P a, P b, P p) {        // p is already collinear with a, b
                return min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x)
                    && min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
            }
            bool intersect(P a, P b, P c, P d) {
                int o1 = sgn(orient(a, b, c)), o2 = sgn(orient(a, b, d));
                int o3 = sgn(orient(c, d, a)), o4 = sgn(orient(c, d, b));
                if (o1 * o2 < 0 && o3 * o4 < 0) return true;      // proper crossing
                return (o1 == 0 && onSeg(a, b, c)) || (o2 == 0 && onSeg(a, b, d))
                    || (o3 == 0 && onSeg(c, d, a)) || (o4 == 0 && onSeg(c, d, b));
            }
            ```

            Two collinear segments that don't overlap, like (0,0)-(2,2) and (3,3)-(5,5), get all four orientations 0 but fail every bounding-box test, so the answer is correctly "no". Notice `sgn` before multiplying: the product of the raw values could be 10³⁶.

            ### Point in polygon
            Cast a ray from `p` to the right. Each edge that straddles the ray's height and lies to the right of `p` flips "inside". With integers you never compute where the edge meets the ray; the sign of an orientation decides it.

            ```cpp
            // returns 'B' on the boundary, 'I' inside, 'O' outside
            char locate(const vector<P>& poly, P p) {
                bool in = false;
                for (int i = 0, n = poly.size(); i < n; i++) {
                    P a = poly[i], b = poly[(i + 1) % n];
                    if (orient(a, b, p) == 0 && onSeg(a, b, p)) return 'B';
                    if ((a.y > p.y) != (b.y > p.y)) {            // edge straddles the ray
                        long long c = orient(a, b, p);
                        if (a.y < b.y ? c > 0 : c < 0) in = !in; // edge is right of p
                    }
                }
                return in ? 'I' : 'O';
            }
            ```

            The half-open test `(a.y > p.y) != (b.y > p.y)` counts a vertex exactly once even when the ray passes through it, which is where naive versions double-count. For a **convex** polygon you can answer each query in O(log n) by binary searching the fan of triangles from vertex 0.

            ### Integers, floats and overflow
            With coordinates up to 10⁹, a difference is up to 2·10⁹ and each product in `cross` up to 4·10¹⁸; the difference of two such products still fits under `long long`'s 9.2·10¹⁸. Anything larger (a cross times a cross, or coordinates of 10¹⁸) needs `__int128` or a sign comparison. Floating point turns "exactly collinear" into "about 10⁻¹⁷ off", and the judge's tests are full of exactly collinear points.

            Use it when: any problem mentions turns, sides of a line, crossing paths, fences or regions. Reach for `orient` before you reach for slopes or angles.
        """),
        interview=[
            card("How do you tell whether point `c` is left of the directed line from `a` to `b`?",
                 "Compute `cross(b - a, c - a)`. Positive means left (counterclockwise turn), negative means right, zero means collinear. With integer coordinates the sign is exact.",
                 twists=["Why not compare the slopes of `ab` and `ac` instead?", "What does the same number tell you about triangle `abc`?"]),
            card("How do you check whether two segments intersect?",
                 "Four orientation tests: the segments cross properly when each pair of endpoints is strictly on opposite sides of the other segment. If an orientation is zero, check whether that endpoint lies within the other segment's bounding box to catch touching and collinear overlap.",
                 twists=["Two segments lie on the same line but don't overlap. Which part of your test says no?", "What breaks if you test `o1 * o2 < 0` on the raw cross values with 10⁹ coordinates?"]),
            card("Describe a point-in-polygon test that works for non-convex polygons.",
                 "Ray casting: count how many edges a ray from the point crosses; odd means inside. Use a half-open rule on the y-range so a vertex on the ray counts once, and check the boundary separately before counting.",
                 twists=["The ray passes exactly through a vertex. How do you avoid counting it twice?", "How would you answer 10⁵ queries on a convex polygon faster?"]),
            card("What do the dot and cross products measure?",
                 "Dot is `|a||b|cos θ`: its sign says whether the angle is acute, right or obtuse. Cross is `|a||b|sin θ`: its sign says which way you turn and its size is the parallelogram's area.",
                 twists=["Which one is zero for perpendicular vectors, and which for parallel ones?"]),
            card("Why do contest geometry solutions avoid floating point when coordinates are integers?",
                 "Signs of integer products are exact, while doubles round. Tests deliberately include collinear and touching cases, where a rounding error of 10⁻¹⁷ flips the answer.",
                 twists=["Is `long long` always enough for a cross product of 10⁹ coordinates? What about 10¹⁸?"], trap=True),
        ],
        checks=[
            predict("""
                auto cross = [](long long ax, long long ay, long long bx, long long by) { return ax * by - ay * bx; };
                cout << cross(2, 1, 1, 3) << " " << cross(1, 3, 2, 1) << " " << cross(2, 4, 1, 2) << "\\n";
                """, ["5 -5 0", "5 5 0", "-5 5 0", "7 7 10"], 0,
                    "Cross is antisymmetric: swapping the vectors flips the sign. (2,4) and (1,2) are parallel, so it is 0."),
            predict("""
                using P = pair<long long, long long>;
                auto orient = [](P a, P b, P c) {
                    long long v = (b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first);
                    return v > 0 ? 'L' : v < 0 ? 'R' : 'C';
                };
                cout << orient({0, 0}, {4, 0}, {2, 3}) << orient({0, 0}, {4, 0}, {2, -1}) << orient({0, 0}, {4, 4}, {9, 9}) << "\\n";
                """, ["LRC", "RLC", "LRL", "CRL"], 0,
                    "Facing east along the x-axis, (2,3) is on the left and (2,-1) on the right. (9,9) lies on the line y = x."),
            predict("""
                long long ax = -3, ay = 0, bx = 0, by = 4;   // vectors from the corner (3,0)
                long long d = ax * bx + ay * by;
                cout << (d == 0 ? "right" : d > 0 ? "acute" : "obtuse") << "\\n";
                """, ["right", "acute", "obtuse", "Error: CompileError"], 0,
                    "The dot product of (-3,0) and (0,4) is 0, so the angle at that corner is 90°."),
            predict("""
                using P = pair<long long, long long>;
                auto sgn = [](long long v) { return (v > 0) - (v < 0); };
                auto orient = [&](P a, P b, P c) { return sgn((b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first)); };
                auto onSeg = [](P a, P b, P p) {
                    return min(a.first, b.first) <= p.first && p.first <= max(a.first, b.first)
                        && min(a.second, b.second) <= p.second && p.second <= max(a.second, b.second);
                };
                auto inter = [&](P a, P b, P c, P d) {
                    int o1 = orient(a, b, c), o2 = orient(a, b, d), o3 = orient(c, d, a), o4 = orient(c, d, b);
                    if (o1 * o2 < 0 && o3 * o4 < 0) return true;
                    return (o1 == 0 && onSeg(a, b, c)) || (o2 == 0 && onSeg(a, b, d))
                        || (o3 == 0 && onSeg(c, d, a)) || (o4 == 0 && onSeg(c, d, b));
                };
                cout << inter({0, 0}, {4, 4}, {0, 4}, {4, 0}) << inter({0, 0}, {2, 2}, {3, 3}, {5, 5}) << inter({0, 0}, {2, 0}, {2, 0}, {2, 5}) << "\\n";
                """, ["101", "100", "111", "001"], 0,
                    "The diagonals of a square cross; two collinear pieces with a gap don't; segments sharing the endpoint (2,0) touch."),
            predict("""
                using P = pair<long long, long long>;
                vector<P> poly{{0, 0}, {4, 0}, {4, 4}, {0, 4}};
                auto cr = [](P o, P a, P b) { return (a.first - o.first) * (b.second - o.second) - (a.second - o.second) * (b.first - o.first); };
                auto where = [&](P p) {
                    bool in = false;
                    int n = poly.size();
                    for (int i = 0; i < n; i++) {
                        P a = poly[i], b = poly[(i + 1) % n];
                        if (cr(a, b, p) == 0 && min(a.first, b.first) <= p.first && p.first <= max(a.first, b.first)
                            && min(a.second, b.second) <= p.second && p.second <= max(a.second, b.second)) return 'B';
                        if ((a.second > p.second) != (b.second > p.second)) {
                            long long c = cr(a, b, p);
                            if (a.second < b.second ? c > 0 : c < 0) in = !in;
                        }
                    }
                    return in ? 'I' : 'O';
                };
                cout << where({2, 2}) << where({4, 1}) << where({5, 2}) << where({2, 4}) << "\\n";
                """, ["IBOB", "IIOI", "IOOO", "IBOO"], 0,
                    "(2,2) is inside, (4,1) and (2,4) sit on edges, and the ray from (5,2) meets no edge to its right."),
            concept("`orient(a, b, c)` returns 0. What do you know for sure?",
                    ["a, b and c lie on one line", "c lies between a and b", "c equals a or b", "the triangle is right-angled"], 0,
                    "Zero cross means collinear. Whether c is between a and b needs a separate bounding-box or dot-product check."),
            concept("What does `|cross(b - a, c - a)|` equal?",
                    ["Twice the area of triangle abc", "The area of triangle abc", "The length of side bc", "The angle at a in radians"], 0,
                    "It is the parallelogram's area, which is twice the triangle's. Halve it only at the very end."),
            review("An AI wrote this to test proper segment crossing. Coordinates go up to 10⁹. What's wrong?", """
                long long orient(P a, P b, P c) {
                    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
                }
                bool crosses(P a, P b, P c, P d) {
                    return orient(a, b, c) * orient(a, b, d) < 0
                        && orient(c, d, a) * orient(c, d, b) < 0;
                }
                """, ["Lines 5-6: each orient can be ~10¹⁸, so their product overflows; compare signs instead",
                      "Line 2: orient itself overflows for 10⁹ coordinates",
                      "Line 5: should use <= 0 to detect proper crossings",
                      "Nothing is wrong"], 0,
                   "One orientation fits in long long, but the product of two is up to ~10³⁷: signed overflow, undefined behaviour. Reduce each to -1/0/1 first."),
            review("An AI wrote this to decide whether two road segments on a map share any point. It fails when two pieces of the same straight road overlap. Why?", """
                bool share(P a, P b, P c, P d) {
                    int o1 = sgn(orient(a, b, c)), o2 = sgn(orient(a, b, d));
                    int o3 = sgn(orient(c, d, a)), o4 = sgn(orient(c, d, b));
                    return o1 != o2 && o3 != o4;
                }
                """, ["Line 4: when all four orientations are 0 it says no; collinear segments need bounding-box overlap checks",
                      "Line 2: sgn throws away magnitude the test needs",
                      "Line 4: should be o1 == o2 && o3 == o4",
                      "Nothing is wrong"], 0,
                   "The `!=` form handles crossings and T-junctions, but collinear segments give 0, 0, 0, 0 and fail `o1 != o2`. Add on-segment checks for the zero cases."),
            fill("Fill in the comparison so this prints `CCW` for the turn from (0,0) to (3,0) to (1,2).", """
                long long ax = 0, ay = 0, bx = 3, by = 0, cx = 1, cy = 2;
                long long v = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
                cout << (v ____ 0 ? "CCW" : "not CCW") << "\\n";
                """, [">", "<", "==", "<="], 0, "A positive cross product is a counterclockwise (left) turn; here v = 6.", expect="CCW"),
            order("Put the lines in order: print the area of the triangle (1,1), (5,2), (2,6) (prints 9.5).", [
                "long long ax = 1, ay = 1, bx = 5, by = 2, cx = 2, cy = 6;",
                "long long ux = bx - ax, uy = by - ay, vx = cx - ax, vy = cy - ay;",
                "long long twice = ux * vy - uy * vx;",
                "long long area2 = llabs(twice);",
                "cout << fixed << setprecision(1) << area2 / 2.0 << \"\\n\";",
            ], "Build the two edge vectors, take their cross product (twice the area), drop the sign, halve only at the end.", expect="9.5"),
            scenario("Your segment-intersection solution uses doubles and slopes. It passes 39 tests and fails test 40, where many points are exactly collinear. What's the fix?",
                     ["Rewrite the tests with integer cross-product signs", "Use an epsilon of 1e-3", "Switch to float to save memory",
                      "Rotate the points by a random angle first"], 0,
                     "Integer orientation tests are exact, so collinear cases come out as exactly 0. Slopes also break on vertical lines."),
        ],
        hook=hook(
            "You're riding a scooter from point a toward point b. The cross product is the question 'is that chai stall on my left or my right?' Positive: left. Negative: right. Zero: it's on the road itself.",
            "Orientation is the sign of a cross product; signs of integers never lie.",
        ),
    ),
    # ------------------------------------------------------------------ hull
    topic(
        "cp-geo-hull", "Convex hull and polygon area", "interview", 2, 5, 25,
        covers=[
            "Andrew's monotone chain in O(n log n)",
            "Shoelace formula for polygon area and orientation",
            "Pick's theorem for lattice polygons",
            "Rotating calipers for the diameter (farthest pair)",
            "Convex hull of points arriving in a stream",
            "Degenerate cases: duplicates, collinear points, n < 3",
        ],
        brief=md("""
            - The **convex hull** is the smallest convex polygon containing every point: a rubber band snapped around nails.
            - **Monotone chain:** sort by (x, y), build the lower hull left to right and the upper hull right to left, popping while the last turn isn't strictly left. O(n log n), integers only.
            - **Shoelace:** twice the signed area is `Σ cross(p[i], p[i+1])`. Positive means the vertices go counterclockwise.
            - **Pick's theorem:** for a polygon with integer vertices, `A = I + B/2 - 1`, where `B = Σ gcd(|dx|, |dy|)` over edges and `I` is the number of interior lattice points.
            - **Rotating calipers:** walk two pointers round the hull to get the farthest pair in O(h).
            - Points arriving one by one: keep the upper and lower hulls in ordered sets; each point is removed at most once.
            - **Trap:** collinear points. Popping on `<= 0` drops them, `< 0` keeps them. Know which the problem wants.
        """),
        deep=md("""
            ### Andrew's monotone chain
            Sort points by x, then y. Walk left to right; whenever the last two hull points and the new point fail to make a strict left turn, pop. That gives the lower hull. Walk right to left the same way for the upper hull. Joined, they are the hull in counterclockwise order starting from the lowest-leftmost point.

            ```cpp
            vector<P> hull(vector<P> p) {
                sort(p.begin(), p.end());
                p.erase(unique(p.begin(), p.end()), p.end());
                int n = p.size(), k = 0;
                if (n < 3) return p;
                vector<P> h(2 * n);
                for (int i = 0; i < n; i++) {                       // lower hull
                    while (k >= 2 && orient(h[k - 2], h[k - 1], p[i]) <= 0) k--;
                    h[k++] = p[i];
                }
                for (int i = n - 2, t = k + 1; i >= 0; i--) {       // upper hull
                    while (k >= t && orient(h[k - 2], h[k - 1], p[i]) <= 0) k--;
                    h[k++] = p[i];
                }
                h.resize(k - 1);                                     // last point repeats the first
                return h;
            }
            ```

            Each point is pushed and popped at most twice, so after sorting it's O(n). Unlike Graham scan, there's no angle sort and no special pivot, so it stays in integers.

            ### Degenerate input
            - **Duplicates:** remove them first, or an all-equal input comes back as two copies of one point.
            - **All collinear:** with `<= 0` the result is the two endpoints, which is right. With `< 0` (to keep boundary points) every middle point appears twice, once per chain; dedupe or special-case it.
            - **n ≤ 2:** return the points as they are; the "area" is 0.
            Test these three on every hull you write.

            ### Shoelace formula
            For vertices `p[0..n-1]` in order, `2A = Σ (x[i]·y[i+1] − x[i+1]·y[i])` with indices mod n. The sign gives orientation: positive is counterclockwise. Keep the doubled area as a `long long` and print `.5` yourself if it's odd, rather than converting to `double` early.

            ```cpp
            long long twiceArea(const vector<P>& p) {
                long long s = 0;
                for (size_t i = 0; i < p.size(); i++) s += cross(p[i], p[(i + 1) % p.size()]);
                return s;            // rectangle (0,0) (4,0) (4,3) (0,3) gives 24
            }
            ```

            ### Pick's theorem
            For a simple polygon whose vertices are lattice points: `A = I + B/2 − 1`. The boundary count `B` is the sum over edges of `gcd(|dx|, |dy|)` (each edge contributes its lattice points minus one endpoint). Rearranged, `I = (2A − B + 2) / 2`, all in integers. The triangle (0,0), (4,0), (0,4) has `2A = 16`, `B = 12`, so `I = 3`.

            ### Rotating calipers
            The farthest pair of points is always a pair of hull vertices that are **antipodal**: they can be squeezed between two parallel lines. For each hull edge `(i, i+1)`, advance a pointer `j` while the triangle `(i, i+1, j+1)` is larger than `(i, i+1, j)`. Because `j` only moves forward, the whole walk is O(h).

            ```cpp
            long long diameter2(const vector<P>& h) {        // h is counterclockwise, size >= 3
                int n = h.size(); long long best = 0;
                for (int i = 0, j = 1; i < n; i++) {
                    int ni = (i + 1) % n;
                    while (orient(h[i], h[ni], h[(j + 1) % n]) > orient(h[i], h[ni], h[j])) j = (j + 1) % n;
                    best = max({best, dist2(h[i], h[j]), dist2(h[ni], h[j])});
                }
                return best;
            }
            ```

            The same walk gives the minimum width of a polygon, the smallest enclosing rectangle and the farthest point from each edge. Compare squared distances so it stays exact.

            ### Points arriving in a stream
            When points come one at a time with queries in between ("is this delivery address inside the service area so far?"), keep the upper hull in a `map<x, y>` and the lower hull in another (or the same code with y negated). To insert a point: if it's under the upper hull, ignore it; otherwise insert it and erase neighbours on each side while they stop being convex. Every point is erased at most once, so n inserts cost O(n log n) in total. Deletions are much harder; if they appear, process the operations offline. The DP **convex hull trick** uses the same idea on lines instead of points.

            Use it when: "smallest fence", "farthest pair", "area of a field with integer corners", or any time only the outermost points matter.
        """),
        interview=[
            card("Explain Andrew's monotone chain algorithm and its complexity.",
                 "Sort points by (x, y). Build the lower hull left to right and the upper hull right to left, popping the last point while it doesn't make a strict left turn with the new one. Sorting dominates: O(n log n); the two passes are O(n).",
                 twists=["Why is it called 'monotone'?", "Which single comparison changes if the problem wants collinear boundary points kept?"]),
            card("How do you compute the area of a polygon given its vertices in order?",
                 "Shoelace formula: sum `x[i]·y[i+1] − x[i+1]·y[i]` around the polygon and halve the absolute value. The sign of the sum tells you whether the vertices were given counterclockwise.",
                 twists=["The polygon is self-intersecting. Is the shoelace result still its area?", "Why keep the doubled area as an integer?"]),
            card("How many lattice points lie strictly inside a polygon with integer vertices?",
                 "Pick's theorem: `A = I + B/2 − 1`, so `I = (2A − B + 2) / 2`, with `2A` from the shoelace sum and `B` the sum of `gcd(|dx|, |dy|)` over edges.",
                 twists=["Does Pick's theorem work for a polygon with a hole?"], trap=True),
            card("How do you find the farthest pair among 10⁵ points?",
                 "Build the convex hull, then run rotating calipers: for each edge, advance the antipodal pointer while the triangle area grows, checking squared distances. O(n log n) for the hull plus O(h) for the walk.",
                 twists=["Why can the answer never involve an interior point?", "All points are collinear. What does your code do?"]),
            card("Points arrive one by one and you must report the hull area after each. What's the approach?",
                 "Maintain the upper and lower hulls in ordered maps keyed by x. Insert a point only if it's outside, then erase neighbours that become non-convex. Each point is erased once, so the total is O(n log n). Update the area incrementally from the removed and added triangles.",
                 twists=["What changes if points can also be deleted?"]),
        ],
        checks=[
            predict("""
                using P = pair<long long, long long>;
                auto cr = [](P o, P a, P b) { return (a.first - o.first) * (b.second - o.second) - (a.second - o.second) * (b.first - o.first); };
                auto hull = [&](vector<P> p, bool keep) {
                    sort(p.begin(), p.end());
                    p.erase(unique(p.begin(), p.end()), p.end());
                    int n = p.size(), k = 0;
                    if (n < 3) return p;
                    vector<P> h(2 * n);
                    auto bad = [&](long long c) { return keep ? c < 0 : c <= 0; };
                    for (int i = 0; i < n; i++) {
                        while (k >= 2 && bad(cr(h[k - 2], h[k - 1], p[i]))) k--;
                        h[k++] = p[i];
                    }
                    for (int i = n - 2, t = k + 1; i >= 0; i--) {
                        while (k >= t && bad(cr(h[k - 2], h[k - 1], p[i]))) k--;
                        h[k++] = p[i];
                    }
                    h.resize(k - 1);
                    return h;
                };
                vector<P> pts{{0, 0}, {2, 0}, {4, 0}, {4, 4}, {0, 4}, {2, 2}, {1, 3}, {2, 4}};
                cout << hull(pts, false).size() << " " << hull(pts, true).size() << " " << hull({{0, 0}, {1, 1}, {2, 2}}, false).size() << "\\n";
                """, ["4 6 2", "4 4 3", "6 6 2", "4 8 3"], 0,
                    "Strict popping keeps only the four corners; keeping collinear points adds (2,0) and (2,4). All-collinear input reduces to its two endpoints."),
            predict("""
                vector<pair<long long, long long>> p{{0, 0}, {4, 0}, {4, 3}, {0, 3}};
                auto twice = [](const vector<pair<long long, long long>>& q) {
                    long long s = 0;
                    for (size_t i = 0; i < q.size(); i++) {
                        auto [x1, y1] = q[i];
                        auto [x2, y2] = q[(i + 1) % q.size()];
                        s += x1 * y2 - x2 * y1;
                    }
                    return s;
                };
                long long a = twice(p);
                reverse(p.begin(), p.end());
                cout << a << " " << twice(p) << "\\n";
                """, ["24 -24", "12 -12", "24 24", "12 12"], 0,
                    "The shoelace sum is twice the signed area: +24 counterclockwise, -24 after reversing to clockwise."),
            predict("""
                vector<pair<long long, long long>> p{{0, 0}, {4, 0}, {0, 4}};
                long long a2 = 0, b = 0;
                for (int i = 0; i < 3; i++) {
                    auto [x1, y1] = p[i];
                    auto [x2, y2] = p[(i + 1) % 3];
                    a2 += x1 * y2 - x2 * y1;
                    b += gcd(llabs(x2 - x1), llabs(y2 - y1));
                }
                cout << (a2 - b + 2) / 2 << " " << b << "\\n";
                """, ["3 12", "6 12", "3 3", "8 12"], 0,
                    "2A = 16 and B = 4 + 4 + 4 = 12, so I = (16 - 12 + 2) / 2 = 3: the points (1,1), (1,2), (2,1)."),
            predict("""
                using P = pair<long long, long long>;
                vector<P> h{{0, 0}, {5, 0}, {6, 2}, {5, 3}, {0, 3}, {-1, 1}};   // counterclockwise hull
                auto cr = [](P o, P a, P b) { return (a.first - o.first) * (b.second - o.second) - (a.second - o.second) * (b.first - o.first); };
                auto d2 = [](P a, P b) { long long dx = a.first - b.first, dy = a.second - b.second; return dx * dx + dy * dy; };
                int n = h.size();
                long long best = 0;
                for (int i = 0, j = 1; i < n; i++) {
                    int ni = (i + 1) % n;
                    while (cr(h[i], h[ni], h[(j + 1) % n]) > cr(h[i], h[ni], h[j])) j = (j + 1) % n;
                    best = max({best, d2(h[i], h[j]), d2(h[ni], h[j])});
                }
                cout << best << "\\n";
                """, ["50", "40", "37", "34"], 0,
                    "The farthest pair is (-1,1) and (6,2): 7² + 1² = 50. Calipers find it without checking all 15 pairs."),
            concept("A lattice polygon has doubled area 2A = 20 and B = 6 boundary lattice points. How many lattice points are strictly inside?",
                    ["8", "7", "10", "13"], 0, "Pick: I = (2A − B + 2) / 2 = (20 − 6 + 2) / 2 = 8."),
            concept("Why does rotating calipers run in O(h) rather than O(h²)?",
                    ["The antipodal pointer only moves forward, at most once round the hull", "It only checks adjacent vertices",
                     "It uses binary search for each edge", "It samples a constant number of pairs"], 0,
                    "As the edge rotates counterclockwise, the farthest vertex from it also moves counterclockwise, so both pointers make one lap."),
            review("An AI wrote this to count the corners of the smallest fence around some poles. On a test with poles along the fence sides it reports too many corners. What's wrong?", """
                for (int i = 0; i < n; i++) {
                    while (k >= 2 && orient(h[k - 2], h[k - 1], p[i]) < 0) k--;
                    h[k++] = p[i];
                }
                """, ["Line 2: `< 0` keeps collinear points; corners need `<= 0`",
                      "Line 2: should be `> 0` for a lower hull",
                      "Line 1: the points must be sorted by angle, not by x",
                      "Nothing is wrong"], 0,
                   "With `< 0` a point exactly on a side survives. Corners are only the strict turns, so pop when the turn is not strictly left."),
            review("An AI wrote this to print a plot's area from its integer corners. Some answers are 0.5 too small. Why?", """
                long long s = 0;
                for (int i = 0; i < n; i++) s += x[i] * y[(i + 1) % n] - x[(i + 1) % n] * y[i];
                long long area = llabs(s) / 2;
                cout << area << "\\n";
                """, ["Line 3: integer division drops the .5 when the doubled area is odd",
                      "Line 2: the indices should not wrap around",
                      "Line 3: llabs is wrong for negative sums",
                      "Nothing is wrong"], 0,
                   "A lattice polygon's area can be a half-integer. Print `s / 2` and then `.5` if `s` is odd, or keep the doubled value."),
            fill("Fill in the pop condition so the hull drops collinear points and prints 4.", """
                using P = pair<long long, long long>;
                vector<P> p{{0, 0}, {2, 0}, {4, 0}, {4, 4}, {0, 4}, {2, 4}};
                sort(p.begin(), p.end());
                auto cr = [](P o, P a, P b) { return (a.first - o.first) * (b.second - o.second) - (a.second - o.second) * (b.first - o.first); };
                auto pop = [](long long c) { return c ____; };
                int n = p.size(), k = 0;
                vector<P> h(2 * n);
                for (int i = 0; i < n; i++) { while (k >= 2 && pop(cr(h[k - 2], h[k - 1], p[i]))) k--; h[k++] = p[i]; }
                for (int i = n - 2, t = k + 1; i >= 0; i--) { while (k >= t && pop(cr(h[k - 2], h[k - 1], p[i]))) k--; h[k++] = p[i]; }
                cout << k - 1 << "\\n";
                """, ["<= 0", "< 0", "== 0", "!= 0"], 0,
                 "Pop unless the turn is strictly left. `< 0` would keep (2,0) and (2,4) and give 6.", expect="4"),
            order("Put the lines in order: print twice the area of the rectangle (prints 24).", [
                "vector<pair<long long, long long>> p{{0, 0}, {4, 0}, {4, 3}, {0, 3}};",
                "size_t n = p.size(); long long s = 0;",
                "for (size_t i = 0; i < n; i++) {",
                "    s += p[i].first * p[(i + 1) % n].second - p[(i + 1) % n].first * p[i].second;",
                "}",
                "cout << s << \"\\n\";",
            ], "Points, then the count and accumulator, then the shoelace loop, then print.", expect="24"),
            scenario("A delivery app adds new drop points through the day and keeps asking 'is this address inside the area we already cover?'. There are 10⁵ points and 10⁵ questions. What do you build?",
                     ["An incremental hull: upper and lower hulls in ordered maps, O(log n) per insert and query", "Rebuild the hull from scratch after every point",
                      "Check the address against every earlier triangle", "A hash set of covered addresses"], 0,
                     "Each point is inserted once and erased at most once, so the hull stays cheap to maintain; a query looks up its x-neighbours on both chains."),
            scenario("Your hull passes random tests but crashes on a test where every point is the same. What did you most likely forget?",
                     ["Remove duplicates and return early when fewer than 3 distinct points remain", "Sort by angle instead of by x",
                      "Use double instead of long long", "Reverse the upper hull"], 0,
                     "Degenerate input (duplicates, all collinear, n < 3) is where hull code breaks. Dedupe and special-case it."),
        ],
        hook=hook(
            "Hammer nails into a board and snap a rubber band around them. The band touches only the outermost nails: that's the hull. Monotone chain is running your finger along the bottom of the band left to right, then along the top right to left.",
            "Sort, build lower and upper, pop on non-left turns.",
        ),
    ),
    # ------------------------------------------------------------------ sweep
    topic(
        "cp-geo-sweep", "Sweep line and closest pair", "mastery", 1, 6, 35,
        covers=[
            "Events sorted by x, and how ties between events are broken",
            "Rectangle union area with a segment tree over compressed y",
            "Closest pair of points in O(n log n)",
            "Segment intersection detection (Shamos-Hoey idea)",
            "Angular sweep around a point",
            "Precision and epsilon choice in sweeps",
        ],
        brief=md("""
            - **Sweep line:** move a vertical line left to right, stopping only at **events** (starts, ends, points). Store what the line currently crosses.
            - Sort events by x, and decide ties on purpose: starts before ends means touching counts as overlap.
            - **Rectangle union area:** events at each rectangle's left and right edge add or remove a y-range; a segment tree over compressed y gives the covered length. O(n log n).
            - **Closest pair:** sweep by x, keep points within distance d of the line in a set ordered by y, and check only those within d in y. O(n log n).
            - **Any two segments intersect?** Keep active segments ordered by y; check only neighbours when one is added or removed.
            - **Angular sweep:** sort directions around a centre and slide a window over the doubled array.
            - **Trap:** an epsilon like `1e-9` on coordinates near 10⁹ is smaller than a double's spacing there, so it does nothing.
        """),
        deep=md("""
            ### The idea
            Many 2D problems become 1D problems if you process the plane in order. A **sweep line** moves across the plane and only stops at **events**. Between events nothing changes, so you do the work at the stops. The state of the sweep (the active intervals, segments or points) lives in a `set`, a heap or a segment tree.

            ### Events and ties
            For intervals, push `(l, +1)` and `(r, -1)` and sort. When a start and an end share an x, the order decides whether touching intervals overlap. Sorting `pair<int,int>` puts `-1` before `+1`, so a meeting at 3 counts as no overlap (half-open intervals). Want closed intervals? Put starts first. Write the comparator explicitly so the choice is visible.

            ### Rectangle union area
            Each rectangle `[x1, x2] × [y1, y2]` becomes two events: at `x1` add `[y1, y2]`, at `x2` remove it. Between consecutive event x's, the covered area is (covered y-length) × (gap in x). Compress the y's and keep a segment tree where each node stores a **cover count** and the **covered length** of its range:

            ```cpp
            vector<long long> ys;          // sorted distinct y values
            vector<int> cnt; vector<long long> len;
            void upd(int v, int l, int r, int ql, int qr, int d) {   // cells [l, r)
                if (qr <= l || r <= ql) return;
                if (ql <= l && r <= qr) cnt[v] += d;
                else { int m = (l + r) / 2; upd(2 * v, l, m, ql, qr, d); upd(2 * v + 1, m, r, ql, qr, d); }
                if (cnt[v] > 0) len[v] = ys[r] - ys[l];
                else len[v] = (r - l == 1) ? 0 : len[2 * v] + len[2 * v + 1];
            }
            // sweep: area += len[1] * (x - prevX); then apply the events at x
            ```

            No lazy propagation is needed: every removal exactly matches an earlier addition, so counts never go negative and a node's length depends only on its own count and its children. For n ≤ 2000 the simpler version is fine: for each x-strip, merge the y-intervals of the rectangles covering it, O(n² log n).

            ### Closest pair of points
            Sort by x. Keep the best squared distance `best` and its root `d`. When the sweep reaches point `p`, drop points whose x is more than `d` behind, then look in the active set (ordered by y) only at points with y in `[p.y − d, p.y + d]`. Points in that box are pairwise at least `d` apart, so only a constant number (at most about 6-8) can be there: O(n log n) total.

            ```cpp
            sort(p.begin(), p.end());
            set<pair<long long, long long>> act;          // (y, x)
            long long best = LLONG_MAX; size_t left = 0;
            for (auto [x, y] : p) {
                long long d = (long long)sqrtl((long double)best) + 1;   // safe integer window
                while (x - p[left].first > d) { act.erase({p[left].second, p[left].first}); left++; }
                for (auto it = act.lower_bound({y - d, LLONG_MIN}); it != act.end() && it->first <= y + d; ++it) {
                    long long dx = x - it->second, dy = y - it->first;
                    best = min(best, dx * dx + dy * dy);
                }
                act.insert({y, x});
            }
            ```

            The `+ 1` makes the window a little too wide, which is harmless; too narrow would be wrong. Alternatives: divide and conquer (same bound, more code), or a randomised grid of cell size `d` in expected O(n). Duplicate points give 0 before insertion, so the `set` collapsing them is fine.

            ### Do any two segments intersect?
            The **Shamos-Hoey** sweep answers yes/no in O(n log n). Events are segment endpoints sorted by x. Active segments are kept in a balanced tree ordered by their y at the current x. Insert a segment: test it against its neighbours above and below. Remove one: test the two segments that just became neighbours. The first intersection found ends the sweep, and until then the order in the tree stays valid. Reporting **all** k intersections is Bentley-Ottmann, O((n + k) log n), which is rarely worth the code in a contest; with n ≤ 3000, the O(n²) pairwise test from the basics topic is safer.

            ### Angular sweep
            Sort directions around a centre by angle, append each again shifted by 2π, then slide a two-pointer window. Typical asks: the most points a camera with a 90° view can see, or how many triangles of the points contain the origin (start from C(n, 3) and, for each point with k others in the next open 180°, subtract C(k, 2)). For exact work, sort with the cross-product comparator from the circles topic; with `atan2`, add an epsilon to the window edge.

            ### Precision
            Keep sweeps in integers whenever the events are integers. If you must use doubles, choose epsilon relative to the magnitude: a double has about 15-16 significant digits, so near 10⁹ the spacing is about 10⁻⁷, and `1e-9` is effectively exact comparison. For coordinates up to 10⁴ and products up to 10⁸, `1e-9` is a reasonable choice; for 10⁹, think in relative error or switch to integers or `long double`.

            Use it when: the input is many intervals, rectangles, segments or points and the brute force is O(n²). Ask "what if I processed things from left to right?"
        """),
        interview=[
            card("Find the maximum number of meetings happening at once, given start and end times.",
                 "Make +1 events at starts and -1 at ends, sort, and keep a running sum; its maximum is the answer. O(n log n). Decide whether a meeting ending at 10:00 overlaps one starting at 10:00 and break ties accordingly.",
                 twists=["Back-to-back meetings at 10:00 should not count as overlapping. Which event goes first at a tie?", "How do you also report when the peak happens?"]),
            card("How do you compute the area covered by n axis-aligned rectangles that may overlap?",
                 "Sweep over x with events at each rectangle's left and right edges. A segment tree over compressed y stores a cover count and covered length per node; between events add covered length times the x-gap. O(n log n).",
                 twists=["Why doesn't this segment tree need lazy propagation?", "What changes if you need the perimeter of the union instead?"]),
            card("How do you find the closest pair among 10⁵ points faster than O(n²)?",
                 "Sweep by x and keep a y-ordered set of points within the current best distance d of the line. For each new point only check set points within d in y; geometry guarantees a constant number. O(n log n). Divide and conquer gives the same bound.",
                 twists=["Why can only a constant number of points sit in the d × 2d box?", "Sorting by x and checking only consecutive points: give a counterexample."], trap=True),
            card("How do you detect whether any two of n segments intersect in O(n log n)?",
                 "Shamos-Hoey: sweep endpoints by x, keep active segments ordered by y, and test only new neighbour pairs on insertion and deletion. Stop at the first hit.",
                 twists=["Why is it enough to test only neighbours?", "What does it cost to report all intersections instead?"]),
        ],
        checks=[
            predict("""
                vector<pair<int, int>> ev;
                for (auto [l, r] : vector<pair<int, int>>{{1, 3}, {3, 5}, {5, 7}}) { ev.push_back({l, +1}); ev.push_back({r, -1}); }
                auto best = [](vector<pair<int, int>> e, bool startsFirst) {
                    sort(e.begin(), e.end(), [&](auto a, auto b) {
                        if (a.first != b.first) return a.first < b.first;
                        return startsFirst ? a.second > b.second : a.second < b.second;
                    });
                    int cur = 0, mx = 0;
                    for (auto [x, d] : e) { cur += d; mx = max(mx, cur); }
                    return mx;
                };
                cout << best(ev, true) << " " << best(ev, false) << "\\n";
                """, ["2 1", "1 2", "2 2", "3 1"], 0,
                    "Starts first: intervals meeting at 3 and 5 both count, peak 2. Ends first: they never overlap, peak 1."),
            predict("""
                vector<array<long long, 4>> r{{0, 0, 2, 2}, {1, 1, 3, 3}, {10, 10, 11, 11}};   // x1 y1 x2 y2
                vector<long long> xs;
                for (auto& q : r) { xs.push_back(q[0]); xs.push_back(q[2]); }
                sort(xs.begin(), xs.end());
                xs.erase(unique(xs.begin(), xs.end()), xs.end());
                long long area = 0;
                for (size_t i = 0; i + 1 < xs.size(); i++) {
                    vector<pair<long long, long long>> ys;
                    for (auto& q : r) if (q[0] <= xs[i] && xs[i + 1] <= q[2]) ys.push_back({q[1], q[3]});
                    sort(ys.begin(), ys.end());
                    long long len = 0, hi = LLONG_MIN;
                    for (auto [a, b] : ys) { a = max(a, hi); if (b > a) len += b - a; hi = max(hi, b); }
                    area += len * (xs[i + 1] - xs[i]);
                }
                cout << area << "\\n";
                """, ["8", "9", "7", "5"], 0,
                    "The two overlapping squares cover 4 + 4 - 1 = 7, plus the separate unit square: 8."),
            predict("""
                using P = pair<long long, long long>;
                vector<P> p{{0, 0}, {5, 5}, {1, 7}, {6, 6}, {9, 1}, {2, 2}};
                sort(p.begin(), p.end());
                set<P> act;
                long long best = LLONG_MAX;
                size_t left = 0;
                for (auto [x, y] : p) {
                    long long d = (long long)sqrtl((long double)best) + 1;
                    while (x - p[left].first > d) { act.erase({p[left].second, p[left].first}); left++; }
                    for (auto it = act.lower_bound({y - d, LLONG_MIN}); it != act.end() && it->first <= y + d; ++it) {
                        long long dx = x - it->second, dy = y - it->first;
                        best = min(best, dx * dx + dy * dy);
                    }
                    act.insert({y, x});
                }
                cout << best << "\\n";
                """, ["2", "8", "1", "5"], 0,
                    "(5,5) and (6,6) are closest: 1² + 1² = 2. The answer is squared, so it stays an integer."),
            predict("""
                vector<pair<double, double>> p{{1, 0}, {1, 1}, {0, 1}, {-1, 1}, {-1, -1}, {0, -2}};
                vector<double> a;
                for (auto [x, y] : p) a.push_back(atan2(y, x));
                sort(a.begin(), a.end());
                int n = a.size();
                const double PI = acos(-1.0), W = PI / 2, eps = 1e-9;
                for (int i = 0; i < n; i++) a.push_back(a[i] + 2 * PI);
                int best = 0;
                for (int i = 0, j = 0; i < n; i++) {
                    while (j < i + n && a[j] - a[i] <= W + eps) j++;
                    best = max(best, j - i);
                }
                cout << best << "\\n";
                """, ["3", "2", "4", "6"], 0,
                    "A 90° camera can cover 0°, 45° and 90° (or 45°, 90°, 135°). Doubling the array handles windows that wrap past 180°."),
            concept("In the closest-pair sweep, why is checking the y-window of the active set enough?",
                    ["Any closer point must lie within d in both x and y, and only a constant number of points fit there", "The set holds only the last 6 points",
                     "Points are sorted by distance", "The window always holds exactly one point"], 0,
                    "Points in the window are at least d apart from each other, which caps how many fit in a d × 2d box."),
            concept("In the rectangle-union segment tree, what does a node with a positive cover count report as its covered length?",
                    ["Its whole y-range", "The sum of its children's lengths", "Zero", "Its cover count times its range"], 0,
                    "A positive count means some rectangle covers the whole range, so the children don't matter. Only with count 0 do you use the children."),
            review("An AI wrote this closest-pair code for 10⁵ GPS points. It's fast but sometimes wrong. Why?", """
                sort(p.begin(), p.end());                 // by x
                long long best = LLONG_MAX;
                for (int i = 0; i + 1 < n; i++) {
                    long long dx = p[i + 1].x - p[i].x, dy = p[i + 1].y - p[i].y;
                    best = min(best, dx * dx + dy * dy);
                }
                """, ["Line 3: the closest pair need not be adjacent in x order; e.g. (0,0), (1,100), (2,0)",
                      "Line 4: dx * dx overflows for GPS coordinates",
                      "Line 1: points must be sorted by y instead",
                      "Nothing is wrong"], 0,
                   "Neighbours in x can be far apart in y. You need the y-window over all points within d in x."),
            review("An AI wrote this sweep over intervals with coordinates up to 10⁹ stored as doubles. Two intervals that touch are treated inconsistently. What's the real issue?", """
                const double EPS = 1e-9;
                bool same(double a, double b) { return fabs(a - b) < EPS; }
                // events are compared with same(...) to merge equal x values
                """, ["Line 1: near 10⁹ doubles are spaced about 10⁻⁷ apart, so EPS = 1e-9 is the same as exact equality",
                      "Line 2: fabs should be abs",
                      "Line 1: EPS must be exactly 0",
                      "Nothing is wrong"], 0,
                   "Pick epsilon relative to the magnitude, or keep integer coordinates so ties are exact."),
            fill("Fill in the tie-break so meetings that touch at a time count as overlapping (prints 2).", """
                vector<pair<int, int>> ev{{1, +1}, {3, -1}, {3, +1}, {5, -1}};
                sort(ev.begin(), ev.end(), [](auto a, auto b) {
                    if (a.first != b.first) return a.first < b.first;
                    return a.second ____ b.second;
                });
                int cur = 0, mx = 0;
                for (auto [x, d] : ev) { cur += d; mx = max(mx, cur); }
                cout << mx << "\\n";
                """, [">", "<", "==", "<="], 0,
                 "`>` puts +1 (start) before -1 (end) at the same x, so the meeting ending at 3 and the one starting at 3 overlap.", expect="2"),
            order("Put the lines in order: the peak number of overlapping intervals (prints 2).", [
                "vector<pair<int, int>> iv{{1, 4}, {2, 6}, {5, 8}}, ev;",
                "for (auto [l, r] : iv) { ev.push_back({l, 1}); ev.push_back({r, -1}); }",
                "sort(ev.begin(), ev.end());",
                "int mx = 0; for (int cur = 0; auto [x, d] : ev) mx = max(mx, cur += d);",
                "cout << mx << \"\\n\";",
            ], "Build events, sort them, take the running sum's maximum, print.", expect="2"),
            scenario("A city map has 2·10⁵ building footprints (axis-aligned rectangles, integer corners up to 10⁹). You need the total ground area covered. What do you write?",
                     ["Sweep over x with a segment tree on compressed y, keeping area in long long", "Mark every unit cell in a 2D array",
                      "Inclusion-exclusion over all subsets of rectangles", "Sum the areas and subtract pairwise overlaps"], 0,
                     "A 10⁹ × 10⁹ grid is impossible and pairwise subtraction is wrong for triple overlaps. The sweep is O(n log n) and exact."),
            scenario("You have 2500 road segments and must say whether any two cross. Shamos-Hoey would take you an hour to code. What's sensible in a contest?",
                     ["Test all ~3·10⁶ pairs with exact integer orientation tests", "Use doubles and slopes to speed it up",
                      "Sample random pairs", "Sort by length and test neighbours"], 0,
                     "n² / 2 ≈ 3·10⁶ exact tests run in milliseconds. Use the clever sweep only when n is large."),
        ],
        hook=hook(
            "Think of a CT scanner sliding over the plane: it only records a slice at the moments something starts or stops. Everything between two moments is the same slice repeated.",
            "Sort the events, fix the tie rule, keep the slice in a data structure.",
        ),
    ),
    # ------------------------------------------------------------------ grid
    topic(
        "cp-geo-grid", "Lattice points and distance tricks", "interview", 2, 4, 22,
        covers=[
            "Manhattan distance and the 45-degree rotation trick (u = x + y, v = x - y)",
            "Chebyshev distance (king moves) and its link to Manhattan",
            "Lattice points on a segment: gcd(|dx|, |dy|) + 1",
            "Counting points in rectangles: 2D prefix sums, or an offline sweep with a Fenwick tree",
            "Grid geometry without floating point (doubling, cross-multiplying)",
            "Squared distances to stay in integers",
        ],
        brief=md("""
            - **Manhattan** distance `|dx| + |dy|` is how a cab drives on a grid of streets.
            - **Rotation trick:** with `u = x + y`, `v = x − y`, Manhattan distance becomes `max(|du|, |dv|)`. The farthest pair is `max(maxU − minU, maxV − minV)`, O(n).
            - **Chebyshev** distance `max(|dx|, |dy|)` is the number of king moves. Rotating turns Chebyshev into Manhattan (halved) and back.
            - The segment from (x1, y1) to (x2, y2) passes through `gcd(|dx|, |dy|) + 1` lattice points, endpoints included.
            - Points in a rectangle: 2D prefix sums for a small grid; for coordinates up to 10⁹, sort queries offline and sweep with a Fenwick tree.
            - Compare `dx² + dy²` with `r²` instead of taking square roots.
            - **Trap:** `dx * dx` in `int` overflows once dx passes about 46,000. Use `long long`.
        """),
        deep=md("""
            ### Manhattan distance and the rotation
            On a grid of streets, the distance from `(x1, y1)` to `(x2, y2)` is `|dx| + |dy|`. The key identity is

            `|a| + |b| = max(|a + b|, |a − b|)`

            so with `u = x + y` and `v = x − y`, Manhattan distance equals `max(|Δu|, |Δv|)`, which is Chebyshev distance in the rotated coordinates. That turns hard Manhattan questions into separable ones:

            ```cpp
            // farthest pair under Manhattan distance, O(n)
            long long minU = LLONG_MAX, maxU = LLONG_MIN, minV = LLONG_MAX, maxV = LLONG_MIN;
            for (auto [x, y] : pts) {
                minU = min(minU, x + y); maxU = max(maxU, x + y);
                minV = min(minV, x - y); maxV = max(maxV, x - y);
            }
            long long far = max(maxU - minU, maxV - minV);
            ```

            Geometrically, the "Manhattan circle" (all points within distance r) is a diamond; the rotation turns it into an axis-aligned square. Queries like "which points are within Manhattan distance r of p?" become rectangle queries in (u, v).

            A different Manhattan fact: the point minimising the **sum** of Manhattan distances to many points is the median x and the median y, chosen separately (the axes don't interact). That's the best meeting spot for friends on a street grid.

            ### Chebyshev distance
            `max(|dx|, |dy|)` is how many moves a king needs, or a robot that moves in 8 directions. Going the other way, a Chebyshev problem in (x, y) becomes a Manhattan problem in `((x + y) / 2, (x − y) / 2)`. To avoid halves, keep `x + y` and `x − y` and divide the final answer by 2. A sum of Chebyshev distances is hard directly but easy after this conversion, because Manhattan sums split by axis.

            | metric | formula | unit circle | moves like |
            |---|---|---|---|
            | Euclidean | `sqrt(dx² + dy²)` | circle | a bird |
            | Manhattan | `abs(dx) + abs(dy)` | diamond | a cab on streets |
            | Chebyshev | `max(abs(dx), abs(dy))` | square | a chess king |

            ### Lattice points on a segment
            From `(0, 0)` to `(dx, dy)`, the lattice points are multiples of `(dx/g, dy/g)` with `g = gcd(|dx|, |dy|)`. So there are `g + 1` of them including both endpoints and `g − 1` strictly inside. This is the `B` in Pick's theorem, and it answers "how many trees stand on the straight path between two trees in an orchard grid".

            ### Counting points in rectangles
            If the grid is small (say 2000 × 2000), build 2D prefix sums once and answer each query in O(1) with inclusion-exclusion: `S[x2][y2] − S[x1−1][y2] − S[x2][y1−1] + S[x1−1][y1−1]`.

            With coordinates up to 10⁹ and 2·10⁵ queries, go **offline**. Split each rectangle query into two prefix queries: points with `x ≤ x2` minus points with `x ≤ x1 − 1`, each restricted to `y1 ≤ y ≤ y2`. Sort points and prefix queries by x, sweep, add each point's compressed y to a Fenwick tree as the sweep passes it, and answer each prefix query with two Fenwick sums. O((n + q) log n).

            ### Staying in integers
            - **Distances:** compare `dx * dx + dy * dy` with `r * r`. Only take `sqrt` when printing.
            - **Halves:** if midpoints or centres appear, multiply every coordinate by 2 at the start; everything stays integral.
            - **Slopes:** `dy1 / dx1 == dy2 / dx2` becomes `dy1 * dx2 == dy2 * dx1` (a cross product), which also handles vertical lines.
            - **Overflow:** coordinates up to 10⁹ give squared distances up to 8·10¹⁸. That fits in `long long` (9.2·10¹⁸) but leaves no room: adding two such values needs `__int128` or unsigned arithmetic.

            Use it when: the problem says grid, taxicab, king, 8 directions, lattice, or gives integer coordinates and asks about distances.
        """),
        interview=[
            card("Given n points, find the maximum Manhattan distance between any two, in O(n).",
                 "Rotate: `u = x + y`, `v = x − y`. Manhattan distance is `max(|Δu|, |Δv|)`, so the answer is `max(maxU − minU, maxV − minV)`.",
                 twists=["Why is `|a| + |b|` equal to `max(|a + b|, |a − b|)`?", "What if you need the farthest point from each query point instead?"]),
            card("How many lattice points lie on the segment from (x1, y1) to (x2, y2)?",
                 "`gcd(|x2 − x1|, |y2 − y1|) + 1`, counting both endpoints. The points are equally spaced by `(dx/g, dy/g)`.",
                 twists=["How many lie strictly between the endpoints?", "The segment is horizontal. Does the formula still work?"]),
            card("A robot moves one step in any of 8 directions. What's the fewest moves from A to B?",
                 "Chebyshev distance: `max(|dx|, |dy|)`. Diagonal steps cover both axes until one difference runs out.",
                 twists=["Now it can move only in 4 directions. What changes?", "Sum of Chebyshev distances from one point to all others: how do you make it fast?"]),
            card("Where should n friends meet on a street grid to minimise the total walking distance?",
                 "At the median x and the median y, chosen separately, because Manhattan distance splits into independent x and y parts.",
                 twists=["Is the mean a correct answer? Give a counterexample.", "Now minimise the maximum distance instead. What do you use?"], trap=True),
            card("Count points inside each of 2·10⁵ query rectangles, coordinates up to 10⁹.",
                 "Offline: split each query into two prefix-in-x queries with signs, sort everything by x, sweep while inserting point y's (compressed) into a Fenwick tree, and answer each prefix with a y-range sum. O((n + q) log n).",
                 twists=["What would you do if the grid were only 1000 × 1000?"]),
        ],
        checks=[
            predict("""
                vector<pair<long long, long long>> pts{{1, 2}, {4, 6}, {-3, 0}, {2, -5}};
                long long minU = LLONG_MAX, maxU = LLONG_MIN, minV = LLONG_MAX, maxV = LLONG_MIN;
                for (auto [x, y] : pts) {
                    minU = min(minU, x + y); maxU = max(maxU, x + y);
                    minV = min(minV, x - y); maxV = max(maxV, x - y);
                }
                cout << maxU - minU << " " << maxV - minV << " " << max(maxU - minU, maxV - minV) << "\\n";
                """, ["13 10 13", "10 13 13", "13 10 10", "13 13 13"], 0,
                    "u ranges from -3 to 10 and v from -3 to 7. The farthest pair, (4,6) and (-3,0), is 7 + 6 = 13 apart."),
            predict("""
                long long x1 = 1, y1 = 1, x2 = 4, y2 = 7;
                long long dx = llabs(x2 - x1), dy = llabs(y2 - y1);
                cout << max(dx, dy) << " " << dx + dy << "\\n";
                """, ["6 9", "9 6", "3 9", "6 6"], 0, "A king needs max(3, 6) = 6 moves; a rook-walker on streets needs 3 + 6 = 9."),
            predict("""
                long long dx = 6, dy = 9;
                long long g = gcd(dx, dy);
                cout << g + 1 << " " << g - 1 << "\\n";
                """, ["4 2", "3 1", "10 8", "4 4"], 0, "gcd(6, 9) = 3: the points (0,0), (2,3), (4,6), (6,9), two of them strictly inside."),
            predict("""
                vector<vector<int>> g{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
                vector<vector<int>> s(4, vector<int>(4, 0));
                for (int i = 0; i < 3; i++)
                    for (int j = 0; j < 3; j++)
                        s[i + 1][j + 1] = g[i][j] + s[i][j + 1] + s[i + 1][j] - s[i][j];
                auto q = [&](int r1, int c1, int r2, int c2) { return s[r2 + 1][c2 + 1] - s[r1][c2 + 1] - s[r2 + 1][c1] + s[r1][c1]; };
                cout << q(1, 1, 2, 2) << " " << q(0, 0, 2, 2) << "\\n";
                """, ["28 45", "12 45", "28 36", "45 28"], 0, "The bottom-right 2×2 block is 5 + 6 + 8 + 9 = 28; the whole grid sums to 45."),
            predict("""
                vector<pair<long long, long long>> p{{3, 4}, {4, 4}, {0, 5}, {1, 1}};
                long long r = 5;
                int inside = 0;
                for (auto [x, y] : p) if (x * x + y * y <= r * r) inside++;
                cout << inside << "\\n";
                """, ["3", "2", "4", "1"], 0, "(3,4) and (0,5) are exactly on the circle (25 = 25), (1,1) is inside, (4,4) gives 32 > 25."),
            concept("Under u = x + y, v = x − y, what does the Manhattan 'circle' |dx| + |dy| ≤ r become?",
                    ["An axis-aligned square |du| ≤ r, |dv| ≤ r", "A circle of radius r√2", "A diamond of radius 2r", "A line segment"], 0,
                    "The diamond rotates 45° into a square, so Manhattan-ball queries become rectangle queries."),
            concept("Why is the median, not the mean, the best meeting point for total Manhattan distance on one axis?",
                    ["Moving past the median increases the distance to more points than it decreases", "The mean is not an integer",
                     "The median minimises the maximum distance", "They are always equal"], 0,
                    "Each step toward the side with more points saves more than it costs, until the counts balance at the median."),
            review("An AI wrote this to find the farthest pair of shops by Manhattan distance. It's wrong on some inputs. What did it miss?", """
                long long lo = LLONG_MAX, hi = LLONG_MIN;
                for (auto [x, y] : shops) {
                    lo = min(lo, x + y);
                    hi = max(hi, x + y);
                }
                cout << hi - lo << "\\n";
                """, ["It only uses u = x + y; it also needs the range of v = x − y and the max of both",
                      "Line 3: should use x * y",
                      "Line 6: must divide by 2",
                      "Nothing is wrong"], 0,
                   "Points like (0,5) and (5,0) have equal x + y but are 10 apart; only x − y sees that."),
            review("An AI wrote this to count customers within r metres of a store. Coordinates and r go up to 10⁵. What's wrong?", """
                int cnt = 0;
                for (auto [x, y] : cust) {
                    int dx = x - sx, dy = y - sy;
                    if (sqrt(dx * dx + dy * dy) <= r) cnt++;
                }
                """, ["Line 4: dx * dx overflows int (up to 4·10¹⁰); use long long and compare with r * r",
                      "Line 3: subtraction order is wrong",
                      "Line 4: should use < instead of <=",
                      "Nothing is wrong"], 0,
                   "Differences reach 2·10⁵, whose square is far past int's limit. Squared integer comparison also avoids sqrt rounding."),
            fill("Fill in the blank so this counts lattice points on the segment from (2, 3) to (10, 15), endpoints included (prints 5).", """
                long long dx = llabs(10 - 2), dy = llabs(15 - 3);
                cout << gcd(dx, dy) ____ << "\\n";
                """, ["+ 1", "- 1", "+ 0", "* 2"], 0, "gcd(8, 12) = 4 steps, so 4 + 1 = 5 points including both ends.", expect="5"),
            order("Put the lines in order: build 2D prefix sums and print the sum of columns 1-2 (prints 16).", [
                "int g[2][3] = {{1, 2, 3}, {4, 5, 6}}, s[3][4] = {};",
                "for (int i = 0; i < 2; i++) for (int j = 0; j < 3; j++)",
                "    s[i + 1][j + 1] = g[i][j] + s[i][j + 1] + s[i + 1][j] - s[i][j];",
                "cout << s[2][3] - s[0][3] - s[2][1] + s[0][1] << \"\\n\";",
            ], "Declare, fill the table row by row, then inclusion-exclusion: 2 + 3 + 5 + 6 = 16.", expect="16"),
            scenario("A food-delivery app has 2·10⁵ restaurants (coordinates up to 10⁹) and 2·10⁵ questions 'how many restaurants are in this rectangular zone?'. All questions are known in advance. What do you build?",
                     ["An offline sweep over x with a Fenwick tree over compressed y", "A 10⁹ × 10⁹ prefix-sum grid",
                      "Loop over all restaurants for each question", "A hash map from (x, y) to count"], 0,
                     "Brute force is 4·10¹⁰ checks and the grid can't fit. The offline sweep answers everything in O((n + q) log n)."),
        ],
        hook=hook(
            "In Chandigarh's sector grid, an auto-rickshaw drives along roads, so distance is blocks east plus blocks north. Tilt your map 45° and every 'within 2 km by road' diamond becomes an ordinary square.",
            "Manhattan: rotate to u = x + y, v = x − y. Distances: compare squares.",
        ),
    ),
    # ------------------------------------------------------------------ circles
    topic(
        "cp-geo-circles", "Circles, angles and precision", "mastery", 1, 5, 30,
        covers=[
            "Circle-circle and line-circle intersections: counting exactly, computing points safely",
            "Angles with atan2, its range and the -0.0 surprise",
            "Sorting points by angle exactly (half-plane, then cross product)",
            "Epsilon choice and comparisons (absolute vs relative)",
            "long double vs double",
            "Avoiding geometry when algebra or integers answer the question",
        ],
        brief=md("""
            - Two circles: with `d²` the squared distance of centres, compare against `(r1 + r2)²` and `(r1 − r2)²` in integers to get 0, 1, 2 or infinitely many common points.
            - A line meets a circle 0, 1 or 2 times: compare `cross²` with `r² · |u|²` (use `__int128` for big inputs).
            - `atan2(y, x)` returns an angle in (−π, π]. The angle between vectors is `atan2(cross, dot)`.
            - Sort by angle exactly: split into upper and lower half-planes, then compare by cross product. No floats.
            - With doubles, compare `a < b − eps`, never `a == b`. Pick eps relative to the size of the numbers.
            - `long double` on GCC x86 gives about 19 significant digits instead of 15-16, at some speed cost; on MSVC it is just `double`.
            - **Trap:** `sqrt(r*r − a*a)` for tangent circles can get a tiny negative number and return NaN. Clamp with `max(0.0, …)`.
        """),
        deep=md("""
            ### Circle-circle
            Let `d² = |c1 − c2|²`. Everything about how two circles meet follows from comparing `d²` with `(r1 + r2)²` and `(r1 − r2)²`, all integers if the input is:

            | condition | common points |
            |---|---|
            | `d² = 0` and `r1 = r2` | infinitely many (same circle) |
            | `d² > (r1 + r2)²` | 0, apart |
            | `d² = (r1 + r2)²` | 1, touching outside |
            | `(r1 − r2)² < d² < (r1 + r2)²` | 2 |
            | `d² = (r1 − r2)²`, `d² > 0` | 1, touching inside |
            | `d² < (r1 − r2)²` | 0, one inside the other |

            To compute the points (floats from here on), put `a = (r1² − r2² + d²) / (2d)`, the distance from `c1` to the chord's midpoint, and `h = sqrt(max(0, r1² − a²))`, half the chord. The midpoint is `c1 + a·(c2 − c1)/d`, and the two points are that midpoint plus or minus `h` times the unit perpendicular `(−(y2 − y1), x2 − x1)/d`. The `max(0, …)` matters: for tangent circles `r1² − a²` should be 0 but can come out as `−1e−16`, and `sqrt` of that is NaN.

            ### Line-circle
            The distance from centre `c` to the line through `a` with direction `u = b − a` is `|cross(u, c − a)| / |u|`. To count intersections exactly, square both sides: compare `cross²` with `r² · (u.x² + u.y²)`. With coordinates up to 10⁹, `cross` is up to ~10¹⁸ and its square needs `__int128`. For the points, project `c` onto the line to get the foot `f = a + u · dot(c − a, u)/|u|²`, then step `±sqrt(r² − dist²)` along the unit direction.

            ### atan2
            `atan2(y, x)` (y first) returns the angle of the vector `(x, y)` in (−π, π]: `atan2(1, 1)` is π/4, `atan2(0, −1)` is π, `atan2(−1, 0)` is −π/2. Two things bite:
            - **Signed zero.** `atan2(−0.0, −1.0)` is −π, not π. A `y` computed as `−5 * 0.0` is −0.0, so a point on the negative x-axis can land at either end of the range. Normalise angles to [0, 2π) if it matters.
            - **Angle between vectors.** `acos(dot / (|a||b|))` loses precision near 0 and π and can get an argument just above 1 (NaN). `atan2(cross(a, b), dot(a, b))` is stable and also gives the sign.

            ### Sorting by angle exactly
            Split points into the upper half-plane (y > 0, or y = 0 and x > 0) and the rest. Points in different halves compare by half; in the same half, `a` comes before `b` when `cross(a, b) > 0`.

            ```cpp
            bool upper(P a) { return a.y > 0 || (a.y == 0 && a.x > 0); }
            bool byAngle(P a, P b) {                    // angles in [0, 2π), origin excluded
                if (upper(a) != upper(b)) return upper(a);
                return cross(a, b) > 0;
            }
            ```

            Within one half the angles span less than π, so the cross-product sign is a valid comparison. Points in the same direction compare as equal, which keeps it a strict weak ordering; the origin has no angle and must be removed first. For coordinates up to 10⁹, cross fits in `long long`.

            ### Epsilon
            Floating answers need tolerant comparisons: `a < b − eps` for "less", `fabs(a − b) < eps` for "equal". How big?
            - A double has 53 bits, about 15-16 significant digits. An error of a few units in the last place is normal after a handful of operations.
            - For values around 10³-10⁴ and short formulas, eps = 1e-9 is typical. For values around 10⁹, the spacing between doubles is ~10⁻⁷, so 1e-9 is exact comparison in disguise; use a relative test like `fabs(a − b) <= eps * max(1.0, fabs(a), fabs(b))`.
            - Subtracting nearly equal numbers (`r1² − a²` above) destroys digits; rearrange formulas to avoid it where you can.

            ### long double vs double
            With GCC on x86-64, `long double` is the 80-bit x87 format: a 64-bit mantissa, about 19 significant digits. It is slower and uses more memory, and on MSVC or many ARM targets it is identical to `double`. Use literals with `L` (`0.1L`), `sqrtl` or the `std::sqrt` overload, and print with `setprecision(15)` or more. It's a cheap fix when a precise formula is still a bit short, not a replacement for exact integer work.

            ### Avoiding geometry
            Many "geometry" questions are integer algebra in disguise:
            - Collinear or parallel: a cross product equals 0. Lines `a1x + b1y = c1` and `a2x + b2y = c2` are parallel when `a1·b2 = a2·b1`.
            - Same direction: divide `(dx, dy)` by `gcd(|dx|, |dy|)` and fix the sign. Use the pair as a map key instead of a slope.
            - Inside, on, or outside a circle: compare `dx² + dy²` with `r²`.
            - Tangency, right angles, equal lengths: equalities of integer expressions.

            ```cpp
            // the most points on one line through the origin; no division, no doubles
            map<pair<long long, long long>, int> dirs;
            for (auto [x, y] : pts) {
                long long g = gcd(llabs(x), llabs(y));
                x /= g; y /= g;
                if (x < 0 || (x == 0 && y < 0)) { x = -x; y = -y; }
                dirs[{x, y}]++;
            }
            ```

            Use it when: circles appear, the output is a real number with an error bound, or you're tempted to compute an angle. First ask whether the decision can be made with integers; compute floats only for the final printed value.
        """),
        interview=[
            card("How do you count the intersection points of two circles without floating point?",
                 "Compare the squared distance of the centres with `(r1 + r2)²` and `(r1 − r2)²`: more than the first or less than the second gives 0, equal to either gives 1 (tangent), strictly between gives 2. Same centre and radius means infinitely many.",
                 twists=["The centres coincide but the radii differ. Which branch catches it?", "Why compare squares instead of `sqrt(d²)` with `r1 + r2`?"]),
            card("Sort 10⁵ integer points by polar angle around the origin.",
                 "Use an exact comparator: first by half-plane (upper: y > 0 or y = 0 and x > 0), then by the sign of the cross product. It avoids atan2 rounding, so collinear points tie exactly.",
                 twists=["Why can't you use the cross product alone across the whole circle?", "What happens if the origin itself is in the list?"], trap=True),
            card("What does `atan2(y, x)` return, and when is it better than `atan(y / x)`?",
                 "The angle of `(x, y)` in (−π, π], using both signs to pick the quadrant. `atan(y / x)` only covers (−π/2, π/2) and divides by zero on vertical vectors.",
                 twists=["What is `atan2(-0.0, -1.0)`?", "How do you get a signed angle between two vectors?"]),
            card("How do you choose an epsilon?",
                 "Relative to the magnitude of the values and the length of the computation. Doubles carry about 15-16 significant digits, so for values near 10⁴ an eps of 1e-9 is reasonable, while near 10⁹ you need a relative test or integers.",
                 twists=["Your answer is accepted with eps = 1e-6 and rejected with eps = 1e-12. What does that tell you?"]),
            card("When does `long double` help, and when doesn't it?",
                 "On GCC x86 it gives about 19 digits instead of 15-16, which can rescue a formula that's a little short of precision. It doesn't help on platforms where it equals double, and it doesn't fix an unstable formula or replace exact integer tests.",
                 twists=["Your solution passes locally with long double and fails on a judge using MSVC. Why?"]),
        ],
        checks=[
            predict("""
                auto meet = [](long long x1, long long y1, long long r1, long long x2, long long y2, long long r2) {
                    long long dx = x1 - x2, dy = y1 - y2, d2 = dx * dx + dy * dy;
                    if (d2 == 0 && r1 == r2) return -1;
                    long long s = (r1 + r2) * (r1 + r2), t = (r1 - r2) * (r1 - r2);
                    if (d2 > s || d2 < t) return 0;
                    if (d2 == s || d2 == t) return 1;
                    return 2;
                };
                cout << meet(0, 0, 5, 8, 0, 3) << " " << meet(0, 0, 5, 6, 0, 3) << " " << meet(0, 0, 5, 1, 0, 1) << " " << meet(0, 0, 5, 0, 0, 5) << "\\n";
                """, ["1 2 0 -1", "2 2 1 -1", "1 2 2 0", "0 2 0 -1"], 0,
                    "d = 8 = 5 + 3 touches outside; d = 6 is between 2 and 8; a radius-1 circle 1 away from the centre sits inside; identical circles share everything."),
            predict("""
                auto hits = [](long long ax, long long ay, long long bx, long long by, long long cx, long long cy, long long r) {
                    long long ux = bx - ax, uy = by - ay;
                    __int128 cr = (__int128)ux * (cy - ay) - (__int128)uy * (cx - ax);
                    __int128 lhs = cr * cr, rhs = (__int128)r * r * (ux * ux + uy * uy);
                    return lhs > rhs ? 0 : lhs == rhs ? 1 : 2;
                };
                cout << hits(0, 0, 1, 0, 0, 3, 3) << " " << hits(0, 0, 1, 0, 0, 2, 3) << " " << hits(0, 0, 1, 0, 0, 4, 3) << "\\n";
                """, ["1 2 0", "2 2 0", "1 1 0", "0 2 1"], 0,
                    "The x-axis is 3 from (0,3) (tangent), 2 from (0,2) (cuts) and 4 from (0,4) (misses a radius-3 circle)."),
            predict("""
                double z = -5 * 0.0;
                cout << fixed << setprecision(4) << atan2(1.0, 1.0) << " " << atan2(0.0, -1.0) << " " << atan2(z, -1.0) << "\\n";
                """, ["0.7854 3.1416 -3.1416", "0.7854 3.1416 3.1416", "0.7854 -3.1416 -3.1416", "45.0000 180.0000 180.0000"], 0,
                    "atan2 returns radians. -5 * 0.0 is -0.0, and atan2 keeps the sign of a zero y, so the same direction comes out as -π."),
            predict("""
                vector<pair<long long, long long>> p{{-1, 0}, {0, 1}, {1, 1}, {0, -1}, {1, 0}, {-1, -1}};
                auto upper = [](pair<long long, long long> a) { return a.second > 0 || (a.second == 0 && a.first > 0); };
                sort(p.begin(), p.end(), [&](auto a, auto b) {
                    if (upper(a) != upper(b)) return upper(a);
                    return a.first * b.second - a.second * b.first > 0;
                });
                for (auto [x, y] : p) cout << x << "," << y << " ";
                cout << "\\n";
                """, ["1,0 1,1 0,1 -1,0 -1,-1 0,-1", "-1,-1 0,-1 1,0 1,1 0,1 -1,0", "1,0 0,1 1,1 -1,0 0,-1 -1,-1", "-1,0 -1,-1 0,-1 1,0 1,1 0,1"], 0,
                    "Angles 0°, 45°, 90°, 180°, 225°, 270°: the upper half first, each half ordered by cross product."),
            predict("""
                vector<pair<long long, long long>> p{{2, 4}, {1, 2}, {-3, -6}, {3, 1}, {6, 2}, {0, 5}, {0, -1}};
                map<pair<long long, long long>, int> dirs;
                for (auto [x, y] : p) {
                    long long g = gcd(llabs(x), llabs(y));
                    x /= g; y /= g;
                    if (x < 0 || (x == 0 && y < 0)) { x = -x; y = -y; }
                    dirs[{x, y}]++;
                }
                int best = 0;
                for (auto& [d, c] : dirs) best = max(best, c);
                cout << dirs.size() << " " << best << "\\n";
                """, ["3 3", "4 2", "5 2", "3 2"], 0,
                    "(2,4), (1,2), (-3,-6) share the line y = 2x; (3,1), (6,2) share another; (0,5), (0,-1) the y-axis. Three lines, the largest has 3 points."),
            concept("On GCC for x86-64, what does `long double` give you over `double`?",
                    ["A 64-bit mantissa (about 19 significant digits) instead of 53 bits (about 15-16)", "Exact decimal arithmetic",
                     "128-bit integers", "Nothing; it is always the same as double"], 0,
                    "It's the x87 80-bit extended format there. On MSVC and some other targets it is the same as double."),
            concept("Values are around 10⁹ and stored as doubles. Why is `fabs(a - b) < 1e-9` a poor equality test?",
                    ["Neighbouring doubles near 10⁹ are about 10⁻⁷ apart, so the test is exact equality", "fabs is slow",
                     "1e-9 is not representable", "Doubles can't store 10⁹"], 0,
                    "The tolerance must be larger than the rounding error, which grows with magnitude. Use a relative eps or integers."),
            review("An AI wrote this for 'most bus stops on one straight road through stop A'. Stops are integer points. What's the bug?", """
                map<double, int> cnt;
                for (auto& q : stops) {
                    if (q == A) continue;
                    double slope = double(q.y - A.y) / (q.x - A.x);
                    cnt[slope]++;
                }
                """, ["Line 4: stops straight above and below A give +inf and -inf, splitting one vertical road in two; use gcd-normalised (dx, dy)",
                      "Line 1: map is too slow",
                      "Line 3: A must be counted in the map",
                      "Nothing is wrong"], 0,
                   "Division by zero gives infinities with different signs, and doubles also merge or split nearly equal slopes. A reduced integer direction is exact."),
            review("An AI wrote this to find where two pipes (circles) cross. It prints `nan` when they just touch. Why?", """
                double d = sqrt(d2);
                double a = (r1 * r1 - r2 * r2 + d2) / (2 * d);
                double h = sqrt(r1 * r1 - a * a);
                // points: midpoint ± h * perpendicular
                """, ["Line 3: for tangent circles r1² − a² can round to a tiny negative; clamp with max(0.0, …)",
                      "Line 2: should divide by d², not 2d",
                      "Line 1: sqrt of d2 is always NaN",
                      "Nothing is wrong"], 0,
                   "Mathematically it's 0, but rounding can make it −1e−16, and sqrt of a negative is NaN."),
            fill("Fill in the comparison so 0.1 + 0.2 and 0.3 are treated as equal (prints `equal`).", """
                double a = 0.1 + 0.2, b = 0.3;
                const double eps = 1e-9;
                cout << (fabs(a - b) ____ eps ? "equal" : "not equal") << "\\n";
                """, ["<", ">", "==", ">="], 0, "`a == b` is false here; the difference is about 5.6·10⁻¹⁷, well under eps.", expect="equal"),
            order("Put the lines in order: decide whether two circles meet, using only integers (prints yes).", [
                "long long x1 = 0, y1 = 0, r1 = 5, x2 = 6, y2 = 0, r2 = 3;",
                "long long dx = x1 - x2, dy = y1 - y2;",
                "long long d2 = dx * dx + dy * dy;",
                "bool apart = d2 > (r1 + r2) * (r1 + r2), inside = d2 < (r1 - r2) * (r1 - r2);",
                "cout << (apart || inside ? \"no\" : \"yes\") << \"\\n\";",
            ], "Differences, squared distance, the two comparisons, then the answer: 4 ≤ 36 ≤ 64, so they meet.", expect="yes"),
            scenario("A problem asks for the intersection points of two circles to 10⁻⁶. Your double code fails one test where the circles are nearly tangent. What do you try first?",
                     ["Count with integer comparisons, clamp the square-root argument at 0, and use long double for the points",
                      "Lower eps to 1e-15", "Switch everything to float", "Print more digits"], 0,
                     "Decide the case exactly with integers, protect sqrt from tiny negatives, and give the remaining float work extra digits."),
        ],
        hook=hook(
            "A carpenter measures twice and cuts once. In geometry code, decide with integers (measure exactly), and use floats only for the final cut you print.",
            "Decide with integers; compute with floats only at the end, and clamp before sqrt.",
        ),
    ),
]

MEDIA = {
    "cp-geo-basics": [
        diagram(
            "Orientation of a, b, c",
            "Stand at a and face b. The sign of cross(b - a, c - a) says which side c is on.",
            [
                box("a", "a", 0, 1, "you stand here", "name"),
                box("b", "b", 1, 1, "you face here", "name"),
                box("l", "c on the left", 3, 0, "cross > 0: CCW turn", "accent"),
                box("c", "c on the line", 3, 1, "cross = 0: collinear", "plain"),
                box("r", "c on the right", 3, 2, "cross < 0: clockwise", "object"),
            ],
            [arrow("a", "b", "u = b - a"), arrow("b", "l"), arrow("b", "c"), arrow("b", "r")],
        ),
        diagram(
            "Do segments ab and cd meet?",
            "Four orientation signs decide it. Zeros need a bounding-box check for touching and overlap.",
            [
                box("o", "four signs", 0, 1, "o1..o4 from orient()", "name"),
                box("p", "o1·o2 < 0, o3·o4 < 0", 1, 0, "multiply signs, not values", "plain"),
                box("yes", "proper crossing", 2, 0, None, "accent"),
                box("z", "some sign is 0", 1, 2, "endpoint on the other line", "plain"),
                box("bb", "bounding-box check", 2, 2, "inside: touch or overlap", "object"),
            ],
            [arrow("o", "p"), arrow("p", "yes", "yes"), arrow("o", "z"), arrow("z", "bb")],
        ),
    ],
    "cp-geo-hull": [
        diagram(
            "Andrew's monotone chain",
            "Sort once, then two linear passes. Each point is pushed and popped at most twice.",
            [
                box("s", "sort by (x, y)", 0, 0, "remove duplicates", "name"),
                box("lo", "lower hull", 1, 0, "left to right", "plain"),
                box("up", "upper hull", 2, 0, "right to left", "plain"),
                box("j", "join both chains", 3, 0, "drop the repeated start", "accent"),
                box("pop", "pop while turn <= 0", 1, 1, "keep strict left turns", "muted"),
            ],
            [arrow("s", "lo"), arrow("lo", "up"), arrow("up", "j"), arrow("lo", "pop", dashed=True), arrow("up", "pop", dashed=True)],
        ),
    ],
    "cp-geo-sweep": [
        diagram(
            "Rectangle union by sweep",
            "Between two event x's the covered y-length doesn't change, so area grows by length times gap.",
            [
                box("e", "events at x1 and x2", 0, 0, "add / remove [y1, y2]", "name"),
                box("srt", "sort by x", 1, 0, None, "plain"),
                box("gap", "area += len × gap", 2, 0, "before applying events", "accent"),
                box("ap", "apply events at x", 2, 1, "cnt += ±1 on a y-range", "plain"),
                box("st", "segment tree on y", 1, 1, "count + covered length", "object"),
            ],
            [arrow("e", "srt"), arrow("srt", "gap"), arrow("gap", "ap"), arrow("ap", "st"), arrow("st", "gap", "len at root", dashed=True)],
        ),
    ],
    "cp-geo-grid": [
        diagram(
            "The 45° rotation trick",
            "Manhattan distance in (x, y) is Chebyshev distance in (u, v), and the axes separate.",
            [
                box("xy", "point (x, y)", 0, 0, "Manhattan: |dx| + |dy|", "name"),
                box("uv", "u = x + y, v = x - y", 1, 0, "rotate by 45°", "plain"),
                box("ch", "max(|du|, |dv|)", 2, 0, "the same distance", "plain"),
                box("far", "farthest pair", 3, 0, "max(range u, range v)", "accent"),
                box("sq", "diamond becomes square", 1, 1, "radius-r ball is a box", "muted"),
            ],
            [arrow("xy", "uv"), arrow("uv", "ch"), arrow("ch", "far"), arrow("uv", "sq", dashed=True)],
        ),
    ],
}
