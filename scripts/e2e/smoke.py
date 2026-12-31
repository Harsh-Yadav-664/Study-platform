"""End-to-end check against a running local demo.

  npm run demo            (in one terminal)
  npm run e2e             (in another; or: python3 scripts/e2e/smoke.py http://localhost:3000)

Drives a guest learner through setup, placement, a lesson, grading, the coach,
an interview round and the proof page, and checks one learner can't see another's data.
Uses the server-action ids from the last `next build`.
"""
import json, os, re, subprocess, sys, time, urllib.request, http.cookiejar
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000").rstrip("/")
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
man = json.load(open(os.path.join(ROOT, ".next/server/server-reference-manifest.json")))["node"]
ACT = {v["exportedName"]: k for k, v in man.items()}
npx = "npx.cmd" if os.name == "nt" else "npx"
items = json.loads(subprocess.check_output([npx, "tsx", os.path.join(ROOT, "scripts/e2e/items.mts")], cwd=ROOT).decode().strip().splitlines()[-1])

def req(path, data=None, headers=None, method=None):
    r = urllib.request.Request(BASE + path, data=data, headers=headers or {}, method=method)
    try:
        resp = op.open(r, timeout=120)
        return resp.status, resp.read().decode("utf-8", "replace"), resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), path

def action(name, page, *args):
    st, body, _ = req(page, json.dumps(list(args)).encode(), {
        "Next-Action": ACT[name], "Content-Type": "text/plain;charset=UTF-8",
        "Accept": "text/x-component", "Origin": BASE})
    # RSC rows like  1:{"ok":true,...}. Long strings come as text rows (2:T<hex bytes>,<text>) referenced as "$2".
    raw = body.encode("utf-8")
    texts, i = {}, 0
    for m in re.finditer(rb"(?:^|\n|(?<=[}\]]))([0-9a-f]+):T([0-9a-f]+),", raw):
        if m.start() < i: continue
        start = m.end(); n = int(m.group(2), 16)
        texts["$" + m.group(1).decode()] = raw[start:start + n].decode("utf-8", "replace"); i = start + n
    def resolve(v):
        if isinstance(v, str) and v in texts: return texts[v]
        if isinstance(v, dict): return {k: resolve(x) for k, x in v.items()}
        if isinstance(v, list): return [resolve(x) for x in v]
        return v
    dec = json.JSONDecoder()
    for m in re.finditer(r'[0-9a-f]+:(?=\{"ok")', body):
        try:
            obj, _ = dec.raw_decode(body, m.end())
        except ValueError:
            continue
        if "ok" in obj: return resolve(obj)
    raise SystemExit(f"{name}: no result ({st}) {body[:300]}")

def check(label, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + label + (f"  [{extra}]" if extra else ""))
    if not cond: check.failed = True
check.failed = False

st, body, _ = req("/api/auth/sign-in/anonymous", b"{}", {"Content-Type": "application/json", "Origin": BASE}, "POST")
check("guest sign-in", st == 200, st)
st, _, url = req("/today"); check("today sends new learner to setup", url.endswith("/start?next=%2Ftoday"), url)
st, body, url = req("/roadmap?track=python&view=all")
check("a new guest opens the full roadmap without the check", st == 200 and url.endswith("view=all") and "/roadmap/basics-variables" in body, url)
st, body, url = req("/roadmap/basics-variables")
check("a new guest opens a topic without the check", st == 200 and "Application error" not in body, url)
st, body, _ = req("/"); check("home offers the roadmap without the check", st == 200 and "Open the Python roadmap" in body)

r = action("saveSetup", "/start", {"pathId": "python-foundations", "dailyMinutes": 30, "targetDate": None}); check("save setup", r["ok"], r)
st, body, url = req("/today"); check("today before placement offers the skill check", st == 200 and 'href="/check"' in body, url)

r = action("startPlacement", "/check"); check("start placement", r["ok"] and r["data"]["question"], "")
step = r["data"]; n = 0
qjson = json.dumps(step["question"])
check("placement question has no answer key", '"answer"' not in qjson and "explanation" not in qjson)
while step.get("question") and n < 12:
    step = action("answerPlacement", "/check", {"runId": step["runId"], "itemId": step["question"]["id"], "choice": 0})["data"]
    n += 1
check("placement finishes within 10", step.get("summary") is not None and n <= 10, f"{n} questions")

st, body, url = req("/today"); check("today page renders", st == 200 and "/today" in url, st)
for p in ["/map", "/review", "/proof", "/interview", "/settings", f"/learn/{items['skill']}", f"/prove/{items['skill']}"]:
    st, body, url = req(p); check(f"page {p}", st == 200 and "Application error" not in body, f"{st} {url}")
st, body, _ = req(f"/learn/{items['skill']}")
check("lesson HTML holds no reference solution", items["code"]["solution"].split("\n")[1].strip() not in body)

r = action("submitAnswer", f"/learn/{items['skill']}", {"itemId": items["mcq"]["id"], "answer": {"kind": "mcq", "choice": items["mcq"]["answer"]}, "timeMs": 5000, "context": "lesson"})
check("mcq right answer graded correct", r["ok"] and r["data"]["grade"]["correct"], "")
r = action("submitAnswer", f"/learn/{items['skill']}", {"itemId": items["code"]["id"], "answer": {"kind": "code", "code": items["code"]["starter"]}, "timeMs": 5000, "context": "lesson"})
check("code starter graded wrong by local sandbox", r["ok"] and not r["data"]["grade"]["correct"] and not r["data"]["grade"].get("judge"), r["data"]["grade"].get("judgeMessage") if r["ok"] else r)
lesson = f"/learn/{items['skill']}"
cid = {"itemId": items["code"]["id"]}
r = action("revealSolution", lesson, cid)
check("answer refused before the hints", not r["ok"], r.get("error"))
r = action("getApproaches", lesson, cid)
check("approaches refused before the hints", not r["ok"], r.get("error"))
levels = [action("getHint", lesson, cid) for _ in range(items["code"]["hints"])]
check("hints come one at a time", all(h["ok"] and h["data"]["level"] == i + 1 for i, h in enumerate(levels)), [h.get("error") for h in levels])
r = action("revealSolution", lesson, cid)
check("answer refused before the approaches", not r["ok"], r.get("error"))
r = action("getApproaches", lesson, cid)
check("approaches shown after every hint", r["ok"] and len(r["data"]) == items["code"]["approaches"] and all("idea" in a for a in r["data"]), r.get("error"))
r = action("revealSolution", lesson, cid)
check("answer shown when the learner chooses it", r["ok"] and items["code"]["solution"].strip()[:20] in r["data"]["solution"], r.get("error"))
r = action("submitAnswer", f"/learn/{items['skill']}", {"itemId": items["code"]["id"], "answer": {"kind": "code", "code": items["code"]["solution"]}, "timeMs": 9000, "context": "lesson"})
check("code solution graded correct", r["ok"] and r["data"]["grade"]["correct"], "")
r = action("coach", f"/learn/{items['skill']}", {"itemId": items["code"]["id"], "question": "just give me the full code"})
check("coach keeps to hints and points to the answer button", r["ok"] and "Show the answer" in r["data"]["text"], r["data"].get("source") if r["ok"] else r)

# v2: roadmap, plans, topic checks, interview cards, AI-code review
t = items["topic"]
for page in ["/roadmap", "/roadmap?view=all", "/plan", "/questions", "/drills/ai-code", f"/roadmap/{t['id']}"]:
    st, body, url = req(page); check(f"page {page}", st == 200 and url.startswith(BASE + page.split("?")[0]), f"{st} {url}")
st, body, _ = req(f"/roadmap/{t['id']}")
check("topic page holds no check explanations", all(c["why"] not in body for c in t["checks"]))
for days, mins in [(3, 240), (90, 60), (1, 30)]:
    r = action("saveStudyPlan", "/plan", {"track": "python", "goal": "interview", "source": "mine", "days": days, "minutesPerDay": mins})
    check(f"save plan {days} days x {mins} min", r["ok"], r.get("error"))
st, body, _ = req("/plan"); check("plan page shows days", st == 200 and "Today" in body)
st, body, _ = req("/today"); check("today shows the plan", st == 200 and f"/roadmap/" in body)
r = action("saveStudyPlan", "/plan", {"goal": "interview", "source": "mine", "days": 0, "minutesPerDay": 60})
check("plan with 0 days refused", not r["ok"])
r = action("markTopicRead", f"/roadmap/{t['id']}", {"topicId": t["id"], "depth": "brief"}); check("mark topic read", r["ok"], r.get("error"))
st, body, _ = req(f"/roadmap/{t['id']}")
m = re.search(r'checkSet\\?":\{\\?"ids\\?":\[(.*?)\],\\?"sig\\?":\\?"([\w-]+)', body)
check("topic page carries a signed random set of questions", bool(m))
drawn = re.findall(r"[\w-]+#c\d+", m.group(1)) if m else []
check("topic check asks 5 of the topic's questions", len(drawn) == min(5, len(t["checks"])), drawn)
check_set = {"ids": drawn, "sig": m.group(2) if m else ""}
by_id = {c["id"]: c for c in t["checks"]}
ids, expect_right = [], 0
for j, cid in enumerate(drawn):
    c = by_id[cid]
    choice = c["answer"] if j and c["kind"] != "order" else None  # first one: "Not sure, show me"; order needs line ids
    r = action("answerTopicCheck", f"/roadmap/{t['id']}", {"checkId": cid, "choice": choice, "timeMs": 4000})
    ok = r["ok"] and r["data"]["answer"] == c["answer"] and (r["data"]["correct"] == (choice is not None))
    check(f"topic check {j} ({c['kind']}) graded on the server", ok, r.get("error"))
    if r["ok"]:
        ids.append(r["data"]["attemptId"])
        expect_right += 1 if choice is not None else 0
r = action("finishTopicCheck", f"/roadmap/{t['id']}", {"topicId": t["id"], "attemptIds": ids[:-1], "checkSet": check_set})
check("finish refused when a check is missing", not r["ok"])
r = action("finishTopicCheck", f"/roadmap/{t['id']}", {"topicId": t["id"], "attemptIds": ids, "checkSet": {"ids": drawn, "sig": "0" * 64}})
check("finish refused with a forged question set", not r["ok"])
r = action("finishTopicCheck", f"/roadmap/{t['id']}", {"topicId": t["id"], "attemptIds": ids, "checkSet": check_set})
check("finish topic records the score", r["ok"] and r["data"]["right"] == expect_right and r["data"]["total"] == len(ids), r.get("error") or r.get("data"))
action("saveStudyPlan", "/plan", {"goal": "interview", "source": "mine", "days": 30, "minutesPerDay": 60})
r = action("rateInterviewCard", "/questions", {"cardId": t["card"], "rating": "easy"})
check("rate interview card schedules it days ahead", r["ok"] and r["data"]["dueInDays"] >= 1, r.get("error") or r.get("data"))
r = action("rateInterviewCard", "/questions", {"cardId": "nope#q0", "rating": "good"})
check("unknown card refused", not r["ok"])
st, body, _ = req("/questions"); check("question drill renders after a topic", st == 200)

r = action("startInterview", "/interview"); check("start interview", r["ok"], r.get("error"))
if r["ok"]:
    iv = r["data"]["id"] if isinstance(r["data"], dict) else r["data"]
    st, body, _ = req(f"/interview/{iv}"); check("interview room renders", st == 200, st)
    r2 = action("finishInterview", f"/interview/{iv}", {"id": iv})
    check("finish interview gives a report", r2["ok"] and r2["data"]["total"] == 3, r2.get("error"))
st, body, _ = req("/proof"); check("proof page shows practice", st == 200 and "Problems solved alone" in body)

# other learner can't read this guest's interview
time.sleep(11)  # Better Auth allows 3 sign-ins per 10 seconds per IP
cj.clear()
req("/api/auth/sign-in/anonymous", b"{}", {"Content-Type": "application/json", "Origin": BASE}, "POST")
action("saveSetup", "/start", {"pathId": "python-foundations", "dailyMinutes": 30, "targetDate": None})
action("startFromZero", "/check")
st, body, url = req(f"/interview/{iv}")
check("another learner can't open someone's interview", st == 404 or "/interview" == url.replace(BASE, ""), f"{st} {url}")
r = action("finishTopicCheck", f"/roadmap/{t['id']}", {"topicId": t["id"], "attemptIds": ids})
check("another learner can't reuse someone's check attempts", not r["ok"], r.get("error"))
st, body, _ = req("/learn/py-loops")
check("lesson offers theory and a coach button", st == 200 and "Hints &amp; coach" in body and ">Theory<" in body)
check("lesson shows theory the learner hasn't covered", "You&#x27;ll need this" in body)
st, body, _ = req("/roadmap/basics-variables")
check("topic shows its diagram and video", "<svg" in body and "Facts and myths about Python names and values" in body)
check("video loads nothing from YouTube until played", "youtube-nocookie.com/embed" not in body)
# v3: tracks, practice hub, mistakes, job description, AI/ML roadmap, deep route
for page in ["/tracks", "/practice", "/progress", "/mistakes", "/plan/job", "/roadmap?track=ai-ml", "/plan?track=ai-ml", "/roadmap/ai-nlp-attention", "/learn/ml-attention", "/learn/py-loops?route=deep"]:
    st, body, url = req(page); check(f"page {page}", st == 200 and "Application error" not in body, f"{st} {url}")
st, body, _ = req("/roadmap/ai-nlp-attention")
check("AI/ML topic shows its diagram and video", "<svg" in body and "Attention in transformers" in body)
st, quick, _ = req("/learn/py-loops"); st, deep, _ = req("/learn/py-loops?route=deep")
check("quick route is short; deep route adds modify and transfer", "Change working code" not in quick and "Change working code" in deep and "Same idea, new problem" in deep)
jd = "We need a Python developer with pandas and NumPy, scikit-learn, model evaluation, REST APIs, Docker and Kubernetes. Experience with LLMs, RAG and embeddings is a plus. SQL required."
r = action("analyzeJob", "/plan/job", {"text": jd})
ok = r["ok"]
areas = [a["id"] for a in r["data"]["areas"]] if ok else []
untaught = [u["label"].lower() for u in r["data"]["untaught"]] if ok else []
check("job description maps to areas", ok and len(areas) >= 3, areas or r.get("error"))
check("job description lists what isn't taught here", ok and any("docker" in u or "sql" in u or "kubernetes" in u for u in untaught), untaught)
r = action("buildJobPlan", "/plan/job", {"areaIds": areas[:3], "goal": "interview", "days": 14, "minutesPerDay": 60})
check("plan built from the job description", r["ok"] and r["data"]["topics"] > 0, r.get("error"))
r = action("analyzeJob", "/plan/job", {"text": "x" * 20000})
check("very long job text refused", not r["ok"], r.get("error"))
r = action("setFocusTrack", "/tracks", {"track": "ai-ml"})
check("focus moves to AI/ML", r["ok"], r.get("error"))
st, body, _ = req("/roadmap")
check("roadmap opens on the focused track", st == 200 and "ai-" in body and "/roadmap/ai-" in body)

# ---- teaching loop: guess first, real uses, explain it another way, teach it back, how sure ----
st, body, _ = req("/roadmap/ds-dicts")
check("a new topic opens with guess first", st == 200 and "Guess first" in body)
check("topic shows where it's used and a try-it task", "Try it for real" in body and "use this" in body)
page = f"/roadmap/{t['id']}"
r = action("explainAgain", page, {"topicId": t["id"], "style": "picture", "point": 0, "confusion": "", "exclude": drawn})
ok = r["ok"] and r["data"]["source"] == "built-in" and len(r["data"]["markdown"]) > 40
check("explain it another way answers without an AI key", ok, r.get("error"))
if r["ok"]:
    fu = r["data"]["followUp"]
    check("its follow-up and worked example avoid this visit's quick check", (fu is None or fu["id"] not in drawn) and not set(r["data"]["used"]) & set(drawn))
    r2 = action("rateExplanation", page, {"eventId": r["data"]["eventId"], "clicked": False})
    check("still not: the next way is a different one", r2["ok"] and r2["data"]["next"] != "picture", r2.get("error") or r2.get("data"))
    nxt = r2["data"]["next"] if r2["ok"] else "steps"
    r3 = action("explainAgain", page, {"topicId": t["id"], "style": nxt, "point": None, "confusion": "", "exclude": drawn})
    check("a second way is explained", r3["ok"] and r3["data"]["markdown"] != r["data"]["markdown"], r3.get("error"))
    if r3["ok"]:
        r4 = action("rateExplanation", page, {"eventId": r3["data"]["eventId"], "clicked": False})
        check("two misses point back to earlier topics", r4["ok"] and r4["data"]["stuck"], r4.get("data"))
    if fu:
        r5 = action("answerTopicCheck", page, {"checkId": fu["id"], "choice": 0, "timeMs": 3000, "mode": "explain"})
        check("the follow-up question is graded", r5["ok"], r5.get("error"))
r = action("getLearnerStyles", page, {"topicId": t["id"]})
check("learner's tried ways are remembered for the topic", r["ok"] and len(r["data"]["triedHere"]) >= 2, r.get("data"))
r = action("explainAgain", page, {"topicId": "nope", "style": "picture", "point": None, "confusion": "", "exclude": []})
check("explain refuses an unknown topic", not r["ok"])
r = action("explainAgain", page, {"topicId": t["id"], "style": "shout", "point": None, "confusion": "", "exclude": []})
check("explain refuses an unknown way", not r["ok"])
r = action("teachBack", page, {"topicId": t["id"], "ticked": [0]})
check("teach it back (self-check) records and marks a weak one", r["ok"] and r["data"]["source"] == "self" and not r["data"]["passed"], r.get("error") or r.get("data"))
r = action("teachBack", page, {"topicId": t["id"], "text": "a dict stores keys and values and finding by key is fast always"})
check("AI-marked teach back says it isn't set up here", not r["ok"] and r.get("code") == "unavailable", r.get("error"))
cid = t["checks"][0]["id"]
wrong = (t["checks"][0]["answer"] + 1) % 2 if t["checks"][0]["kind"] != "order" else None
if wrong is not None:
    r = action("answerTopicCheck", page, {"checkId": cid, "choice": wrong, "timeMs": 3000, "mode": "pretest"})
    check("guess-first answers are graded as pretest", r["ok"] and not r["data"]["correct"], r.get("error"))
    r = action("answerTopicCheck", page, {"checkId": cid, "choice": wrong, "timeMs": 3000, "confidence": 3})
    check("sure-but-wrong is accepted", r["ok"] and not r["data"]["correct"], r.get("error"))
r = action("answerTopicCheck", page, {"checkId": cid, "choice": 0, "timeMs": 3000, "confidence": 7})
check("confidence out of range refused", not r["ok"])

r = action("submitAnswer", "/today", {"itemId": "nope", "answer": {"kind": "mcq", "choice": 0}, "timeMs": 1, "context": "lesson"})
check("unknown item refused", not r["ok"], r.get("error"))
print("\nALL PASSED" if not check.failed else "\nSOME FAILED")
sys.exit(1 if check.failed else 0)
