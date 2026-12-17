from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    # ------------------------------------------------------------------ API
    "ai-llm-api": {
        "hook": hook(
            picture="Calling an LLM API is phoning a call centre whose agents remember nothing. On every call you read out the whole conversation so far. The account password stays at your desk, never with the customers. If the line is busy, you wait a little longer before each redial, plus a few random seconds, so everyone doesn't redial at the same moment.",
            remember="Stateless: resend the history. Keys stay on the server. Retry only busy lines (429, 5xx), with backoff and jitter.",
        ),
        "checks": [
            scenario(
                "A script labels 20,000 support tickets overnight with an LLM. In the morning it shows no error, but it has been stuck on ticket 4,113 since 1:12 AM. What's the most likely cause and fix?",
                ["The model hit its context window; shorten the prompt",
                 "The provider banned the key; rotate it",
                 "The HTTP call has no timeout, so one stalled connection waits forever; set a timeout, retry with backoff, and save progress so a rerun resumes",
                 "Python's recursion limit was reached after 4,000 calls"], 2,
                "A hung connection without a timeout never raises, so the loop just waits. Context or auth problems return an error at once instead of hanging. Saving which tickets are done means a crash costs minutes, not the whole night.",
            ),
            fill(
                "Decide which HTTP statuses are worth retrying. Fill the blank so this prints `[429, 500, 503]`.",
                r"""
                def should_retry(status):
                    return status == 429 or ____
                print([s for s in [200, 400, 401, 429, 500, 503] if should_retry(s)])
                """,
                ["status >= 400", "status != 200", "status >= 500", "status in (400, 401)"], 2,
                "Rate limits (429) and server errors (5xx) can succeed on a later try. A 400 is your bad request and 401 a bad key; retrying them just repeats the failure, so `>= 400` and `!= 200` retry too much.",
                expect="[429, 500, 503]",
            ),
            review(
                "An AI wrote this to stop a support chat from growing forever. Long chats start ignoring the reply format and rules. What's wrong?",
                r"""
                def trim(messages, max_messages=20):
                    # keep the conversation from growing forever
                    return messages[-max_messages:]

                messages = [{"role": "system", "content": RULES}] + history
                reply = client.chat(model=MODEL, messages=trim(messages), timeout=30)
                """,
                ["Line 3: should be `messages[:max_messages]` to keep the start of the chat",
                 "Line 3: once the chat passes 20 messages the system prompt is sliced off, so the rules vanish; keep `messages[0]` plus the latest turns",
                 "Line 6: a 30-second timeout is too long for chat",
                 "Nothing is wrong"], 1,
                "The API only knows what you send. Slicing the last 20 drops the system message first, so the model loses its instructions. Keeping the oldest messages instead would drop the recent context the user is talking about.",
            ),
        ],
    },

    # ------------------------------------------------------------------ RAG
    "ai-llm-rag": {
        "hook": hook(
            picture="RAG is an open-book exam. Before answering, the student flips to the few pages that look relevant, then writes the answer from those pages and notes the page numbers. If the wrong pages were opened, even a brilliant student writes a wrong answer.",
            remember="Retrieve, then answer only from what was retrieved. When answers are wrong, check retrieval first.",
        ),
        "checks": [
            scenario(
                "An HR policy bot answers \"How many casual leaves do interns get?\" with the full-time employee rule. The intern rule is in the documents: a short table under its own heading. Chunks are cut every 1,500 characters regardless of headings. What's the best first fix?",
                ["Fine-tune the model on the HR policy",
                 "Raise the temperature so it considers more options",
                 "Retrieve 50 chunks instead of 5",
                 "Split on headings, keep each section's title in its chunk text and metadata, then check retrieval on questions like this one"], 3,
                "The intern table is buried in a chunk dominated by employee rules, so its vector looks like 'employee leave'. Splitting on structure and keeping the heading makes the chunk say 'interns'. Fifty chunks bury the answer and cost more.",
            ),
            order(
                "Arrange the function that builds a RAG prompt with numbered sources. It should print the instruction line, one numbered source, then the question.",
                ["def build_prompt(question, hits):",
                 "    lines = []",
                 "    for i, (source, text) in enumerate(hits, start=1):",
                 "        lines.append(f\"[{i}] ({source}) {text}\")",
                 "    context = \"\\n\".join(lines)",
                 "    return f\"Answer only from the sources and cite [n]. If they don't say, reply 'I don't know'.\\n{context}\\nQ: {question}\"",
                 "print(build_prompt(\"Intern leave?\", [(\"hr.pdf p4\", \"Interns get 1 casual leave a month.\")]))"],
                "Each retrieved chunk gets a number and its source so the answer can cite it and you can check the citation. The rule to say 'I don't know' gives the model a way out when retrieval missed.",
                expect="Answer only from the sources and cite [n]. If they don't say, reply 'I don't know'.\n[1] (hr.pdf p4) Interns get 1 casual leave a month.\nQ: Intern leave?",
            ),
            review(
                "An AI wrote this chunker for a FAQ knowledge base. Users say short FAQ pages never show up in answers. What's wrong?",
                r"""
                def chunk_words(text, size=200, overlap=50):
                    words = text.split()
                    chunks = []
                    for start in range(0, len(words) - size, size - overlap):
                        chunks.append(" ".join(words[start:start + size]))
                    return chunks
                """,
                ["Line 4: the step should be `size + overlap`",
                 "Line 5: joining with spaces loses line breaks, which breaks embeddings",
                 "Line 2: `split()` should be `split(\" \")`",
                 "Line 4: the range stops before `len(words) - size`, so the end of every document is dropped and pages under 200 words produce no chunks"], 3,
                "`range(0, 150 - 200, 150)` is empty, so a 150-word FAQ is never indexed, and longer documents lose their tail. Use `range(0, len(words), size - overlap)`. The step `size - overlap` is what creates the overlap.",
            ),
        ],
    },

    # ------------------------------------------------------------------ vector search
    "ai-llm-vector-search": {
        "hook": hook(
            picture="Exact search is a courier checking every house in the city to find the one closest to you. Approximate search is a courier who knows the neighbourhoods and shortcuts: far faster, almost always the right house, now and then the house next door. Recall tells you how often it was the right one.",
            remember="Exact search checks everything. ANN checks a smart subset; measure recall against exact search to know what it misses.",
        ),
        "checks": [
            scenario(
                "You moved 5 million vectors from exact NumPy search to an HNSW index. p95 latency fell from 900 ms to 15 ms, but users now sometimes miss the FAQ that used to appear first. What should you do?",
                ["Measure recall@10 against exact search on a sample of real queries, then raise the index's search breadth (such as `ef_search`) until recall is acceptable",
                 "Retrain the embedding model on the FAQs",
                 "Switch the metric to Euclidean distance",
                 "Go back to exact search; ANN is unreliable"], 0,
                "ANN trades a little recall for speed, and the trade is tunable. Exact search on a sample is the ground truth for measuring it. The embeddings didn't change, so retraining them doesn't address the misses.",
            ),
            fill(
                "Rank documents by cosine similarity. Fill the blank so each row is scaled to length 1 and this prints `1`.",
                r"""
                import numpy as np
                X = np.array([[4.0, 3.0], [0.6, 0.8], [1.0, 0.0]])
                q = np.array([0.6, 0.8])
                Xn = X / np.linalg.norm(X, axis=____, keepdims=True)
                print(int(np.argmax(Xn @ q)))
                """,
                ["0", "1", "None", "2"], 1,
                "`axis=1` takes each row's length, making every document a unit vector, so document 1 (pointing exactly along the query) wins. `axis=0` scales columns and `None` divides by one global number, both leaving the long first row ahead.",
                expect="1",
            ),
            predict(
                r"""
                import numpy as np
                centroids = np.array([0.0, 10.0])
                points = np.array([3.5, -1.0, 5.1, 12.0])
                cluster = np.abs(points[:, None] - centroids).argmin(axis=1)
                q = 4.8
                probe = np.abs(centroids - q).argmin()
                cand = np.where(cluster == probe)[0]
                ivf = cand[np.abs(points[cand] - q).argmin()]
                exact = np.abs(points - q).argmin()
                print(int(ivf), int(exact))
                """,
                ["2 2", "0 0", "0 2", "1 2"], 2,
                "The query is nearer centroid 0, so IVF searches only that cluster and returns point 0 (3.5). The true nearest point, 5.1, sits just over the border in cluster 1. Probing more clusters fixes such misses at some cost.",
            ),
        ],
    },

    # ------------------------------------------------------------------ agents
    "ai-llm-agents": {
        "hook": hook(
            picture="An agent is a new intern with a phone and a list of approved numbers (tools). The intern decides whom to call next; you do the dialling and read back what was said; the intern decides again, until the job is done or the day ends. Nobody hands the intern the company cheque book without a manager's sign-off.",
            remember="The model only asks for a tool; your code runs it. Limit steps, limit tools, confirm anything with side effects.",
        ),
        "checks": [
            scenario(
                "Your travel agent bot sometimes books the same hotel twice. Logs show the `book_hotel` tool timed out after the hotel's system had already confirmed the booking, and the agent called the tool again. What's the right fix?",
                ["Tell the model in the system prompt never to call a tool twice",
                 "Raise the tool timeout to 5 minutes",
                 "Remove retries from the whole agent",
                 "Make the booking tool idempotent: send a unique request key and check for an existing booking before creating one"], 3,
                "A timeout doesn't mean the action failed. With an idempotency key, a repeated call returns the first booking instead of making a second. Prompt rules and longer timeouts make duplicates rarer but don't prevent them.",
            ),
            order(
                "Arrange a minimal agent loop: ask the model for an action, stop on a final answer, otherwise run the tool and feed back the result, with a step limit.",
                ["def run(model, tools, max_steps=5):",
                 "    messages = []",
                 "    for _ in range(max_steps):",
                 "        action = model(messages)",
                 "        if action[\"type\"] == \"final\":",
                 "            return action[\"text\"]",
                 "        result = tools[action[\"name\"]](**action[\"args\"])",
                 "        messages.append({\"role\": \"tool\", \"content\": str(result)})",
                 "    return \"Stopped: step limit reached\""],
                "Check for a final answer before running a tool, because a final answer names no tool. The tool's result goes back into the messages so the next model call can see it, and the bounded `for` loop is the step limit.",
            ),
            review(
                "An AI wrote this refund tool for a shopping support agent. The model fills in the arguments. What's wrong?",
                r"""
                def refund_tool(order_id: str, amount: float) -> str:
                    order = db.get_order(order_id)
                    payments.refund(order.payment_id, amount)
                    return f"Refunded {amount} for order {order_id}"
                """,
                ["Nothing is wrong: the type hints validate the arguments",
                 "Line 4: the tool should return JSON, not a string",
                 "Lines 2-3: it refunds any order and any amount the model passes; check the order belongs to this user, cap the amount at what was paid, and confirm with a human",
                 "Line 2: the database call should be async"], 2,
                "Tool arguments come from the model, which can be wrong or steered by injected text. The tool itself must enforce ownership and limits, and money movements need confirmation. Python type hints are not checked at runtime.",
            ),
        ],
    },

    # ------------------------------------------------------------------ evaluation
    "ai-llm-eval": {
        "hook": hook(
            picture="A golden set is last year's question paper kept locked in a drawer. Every time you change how you study (the prompt, the model, the retriever), you sit the same paper and compare marks. Peek at it while studying and the marks stop meaning anything.",
            remember="Fixed test set, run on every change, never put it in the prompt. Cheap exact checks first, judges second.",
        ),
        "checks": [
            scenario(
                "You switch to a cheaper model. Your LLM judge, from the same model family, says average quality rose from 7.9 to 8.4 out of 10. Yet support tickets about wrong answers went up, and the new answers are noticeably longer. What's the best next step?",
                ["Trust the judge; tickets are noisy",
                 "Suspect verbosity and self-preference bias: check the judge against human-labelled examples, compare pairwise in both orders, and add exact checks for facts",
                 "Raise the judge's temperature for more varied scores",
                 "Drop evaluation and A/B test on live users only"], 1,
                "Judges tend to favour longer answers and outputs that resemble their own style. Real-world signals disagreeing with the judge is the cue to validate it against humans. Higher temperature only makes scores noisier.",
            ),
            fill(
                "A format check counts replies that are valid JSON with an allowed label. Fill the blank so bad replies count as failures instead of crashing, and this prints `0.4`.",
                r"""
                import json
                outputs = ['{"label": "bug"}', '```json\n{"label": "bug"}\n```',
                           '{"label": "Billing"}', '{"label": "other"}', '{"tag": "bug"}']
                ALLOWED = {"bug", "billing", "other"}
                def passes(raw):
                    try:
                        return json.loads(raw)["label"] in ALLOWED
                    except ____:
                        return False
                print(sum(passes(o) for o in outputs) / len(outputs))
                """,
                ["KeyError", "json.JSONDecodeError", "(json.JSONDecodeError, KeyError)", "TypeError"], 2,
                "The fenced reply fails to parse (`JSONDecodeError`) and the reply with `tag` has no `label` (`KeyError`); both must count as failures. Catching only one lets the other crash the run. `Billing` parses but fails the case-sensitive label check.",
                expect="0.4",
            ),
            predict(
                r"""
                # the judge compared model X and model Y on 4 questions, twice each with the order swapped
                x_first = ["A", "A", "B", "A"]   # verdict when X was shown as answer A
                x_second = ["B", "A", "A", "A"]  # verdict when X was shown as answer B
                x_wins = sum(f == "A" and s == "B" for f, s in zip(x_first, x_second))
                ties = sum((f == "A") == (s == "A") for f, s in zip(x_first, x_second))
                print(x_wins, ties)
                """,
                ["3 0", "1 2", "2 1", "1 1"], 1,
                "X truly wins only when the judge picks it in both orders: question 1. Questions 2 and 4 went to whichever answer was shown first, which is position bias, so they count as ties. Question 3 is a clean win for Y.",
            ),
        ],
    },

    # ------------------------------------------------------------------ risks
    "ai-llm-risks": {
        "hook": hook(
            picture="Prompt injection is a forged note slipped into the papers a clerk reads. The clerk can't reliably tell your instructions from words written inside a customer's letter, so 'also transfer the balance' in the letter may get obeyed. The defence isn't a sterner memo; it's not letting the clerk move money without a manager's sign-off.",
            remember="Anything the model reads can carry instructions. Limit what it can do, not just what it's told.",
        ),
        "checks": [
            scenario(
                "Your legal-research assistant cites \"Sharma v. State (2019)\" in an answer. A lawyer can't find that case anywhere, and it isn't in your case-law database. What's the most reliable fix?",
                ["Add 'never invent cases' to the system prompt",
                 "Lower the temperature to 0",
                 "Switch to a larger model",
                 "Let the model cite only ids of retrieved documents, check every citation in code against the database before showing it, and allow 'no matching case found'"], 3,
                "The model produces plausible text, not looked-up facts, and instructions or lower temperature don't change that. Checking citations in code turns an invented case into a blocked answer. A bigger model hallucinates less often, not never.",
            ),
            order(
                "Arrange a history trimmer that keeps the system message and the newest turns that fit a token budget. It should print `['sys', 'a1', 'u2']`.",
                ["def fit(system, history, budget):",
                 "    kept, used = [], system[\"tokens\"]",
                 "    for m in reversed(history):",
                 "        used += m[\"tokens\"]",
                 "        if used > budget:",
                 "            break",
                 "        kept.insert(0, m)",
                 "    return [system] + kept",
                 "print([m[\"id\"] for m in fit({\"id\": \"sys\", \"tokens\": 50}, [{\"id\": \"u1\", \"tokens\": 400}, {\"id\": \"a1\", \"tokens\": 300}, {\"id\": \"u2\", \"tokens\": 100}], 500)])"],
                "Walk from the newest message back, adding its tokens and stopping before the budget is exceeded; insert at the front so the kept turns stay in order. The system message is always kept, since dropping it loses the rules.",
                expect="['sys', 'a1', 'u2']",
            ),
            review(
                "An AI wrote this 'summarise and email' feature. The user pastes any public web page URL. What's wrong?",
                r"""
                def summarise_and_send(user, url):
                    page = fetch(url)
                    msgs = [{"role": "system", "content": RULES},
                            {"role": "user", "content": f"Summarise this and email it to my manager:\n\n{page}"}]
                    for call in llm(msgs, tools=[send_email, read_contacts]).tool_calls:
                        TOOLS[call.name](**call.args)
                """,
                ["Nothing is wrong: `RULES` tells the model to ignore instructions inside web pages",
                 "Line 2: `fetch` should use HTTPS only",
                 "Line 4: the page should go in the system message so the model treats it as trusted",
                 "Lines 5-6: page text can carry instructions, and every tool call runs unchecked, so a page could make it email your contacts to anyone; fix the recipient in code and confirm sends"], 3,
                "Text in the page is untrusted input that the model may follow. The damage comes from tools that run without limits: hard-code the allowed recipient, drop `read_contacts`, and require confirmation. A prompt rule lowers the odds but is not a control.",
            ),
        ],
    },
}
