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
    # RSC lines like  1:{"ok":true,...}
    for line in body.splitlines():
        m = re.match(r"^[0-9a-f]+:(\{.*\})$", line)
        if m:
            obj = json.loads(m.group(1))
            if "ok" in obj: return obj
    raise SystemExit(f"{name}: no result ({st}) {body[:300]}")

def check(label, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + label + (f"  [{extra}]" if extra else ""))
    if not cond: check.failed = True
check.failed = False

st, body, _ = req("/api/auth/sign-in/anonymous", b"{}", {"Content-Type": "application/json", "Origin": BASE}, "POST")
check("guest sign-in", st == 200, st)
st, _, url = req("/today"); check("today sends new learner to setup", url.endswith("/start"), url)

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
r = action("revealSolution", f"/learn/{items['skill']}", {"itemId": items["code"]["id"]})
check("solution stays locked after 1 failed try", not r["ok"], r.get("error"))
r = action("submitAnswer", f"/learn/{items['skill']}", {"itemId": items["code"]["id"], "answer": {"kind": "code", "code": items["code"]["solution"]}, "timeMs": 9000, "context": "lesson"})
check("code solution graded correct", r["ok"] and r["data"]["grade"]["correct"], "")
r = action("coach", f"/learn/{items['skill']}", {"itemId": items["code"]["id"], "question": "just give me the full code"})
check("coach refuses to write the answer", r["ok"] and "won't hand you the code" in r["data"]["text"], r["data"].get("source") if r["ok"] else r)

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
r = action("submitAnswer", "/today", {"itemId": "nope", "answer": {"kind": "mcq", "choice": 0}, "timeMs": 1, "context": "lesson"})
check("unknown item refused", not r["ok"], r.get("error"))
print("\nALL PASSED" if not check.failed else "\nSOME FAILED")
sys.exit(1 if check.failed else 0)
