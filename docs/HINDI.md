# Teaching in Hindi

When a learner picks हिंदी, every lesson, hint, question, answer option, explanation, memory hook,
diagram label and coach reply is in Hindi. Code stays code.

## Where it lives
- `src/content/i18n/fields.ts` lists every translatable string and its stable key
  (topic `py-loops.deep`, check `py-loops.c3.why`, lesson item `item.lists-hook.prompt` …).
- `src/content/i18n/hi/*.json` stores the Hindi, each entry with the hash of the English it came from.
  When the English changes, that entry turns stale and the site shows English for that string
  until it is translated again. Nothing is machine-translated while a learner waits.
- `src/content/i18n/index.ts` overlays the Hindi on topics, skills and items on the server.
- The on-demand AI translation of a topic stays only as a fallback for strings not yet in the store.

## Workflow for new or edited content
```bash
npx tsx scripts/i18n/hi.ts status                 # how much is in Hindi, how much is stale
npx tsx scripts/i18n/hi.ts extract i18n-work      # units of strings to translate
npx tsx scripts/i18n/hi.ts verify i18n-work/U.json answer.json   # check without saving
npx tsx scripts/i18n/hi.ts apply  i18n-work/U.json answer.json   # check and save
npm run content:validate                          # also runs `hi.ts check`
```
A unit has `items: [{k, en, max?}]`; an answer is `{"<k>": "<Hindi>"}`. Several answer files can be
given comma-separated. Fenced code appears as `[[CODE1]]`, `[[CODE2]]` … and must be kept exactly.

## Style
Write for an Indian student who thinks in Hindi and finds English hard. Sound like a friendly
teacher explaining at the board, not a textbook or a government notice.

1. **Script:** Hindi sentences in Devanagari.
2. **Tech words stay in English letters**, the way Indian programmers say them: variable, function, loop,
   list, string, dictionary, tuple, set, class, object, method, index, key, value, error, exception,
   output, input, return, argument, parameter, module, package, file, memory, data, code, program, bug,
   test, debug, compile, run, print, model, dataset, feature, label, training, accuracy, API, server…
   Do not write them in Devanagari (not "वेरिएबल") and do not invent Sanskrit words (not "चर", "फलन").
   For an idea a beginner may not know, add the meaning once in brackets: "immutable (जिसे बदला नहीं जा सकता)".
3. **Everyday Hindi, not shuddh:** "बदलना" not "परिवर्तित करना", "इस्तेमाल करें" not "उपयोग में लाएँ",
   "मतलब", "यानी", "जैसे", "ध्यान रखें". Short sentences. Address the learner as "आप" everywhere (never "तुम"/"तू").
4. **Code is untouchable:** keep every `` `inline code` `` byte for byte (never translate inside backticks,
   never add or drop backticks), keep `[[CODEn]]` on its own line where it was, keep outputs, numbers,
   error names (`TypeError`), file names and links as they are.
5. **Keep the markdown shape:** the same bullets, `**bold**`, `###` headings, blank lines and order.
   `**Trap:**` becomes `**Trap (आम गलती):**`. "Use it when" becomes "कब इस्तेमाल करें:".
6. **Meaning first, not word for word.** Add nothing, drop nothing. Keep every point, number and condition.
7. **Questions read like an Indian interviewer asks them:** "`and` और `or` असल में क्या return करते हैं?"
   "What does this print?" is "यह क्या print करेगा?"
8. **Length limits** (`max`) are hard limits for diagram labels and similar short fields.
9. **Rubric entries** (`item.<id>.r<n>`) are not sentences: the English is a comma list of words a correct
   written answer uses. Return a comma list of 3-8 Hindi words or short phrases a student might write for
   the same idea, in Devanagari and in Roman Hindi (for example `एक ही, same, dono same, ek hi`).

## Example
English:
> `b = a` does **not** copy the list. Both names now point at the same list, so changing `b` changes `a`.

Hindi:
> `b = a` list की copy **नहीं** बनाता। अब दोनों नाम उसी एक list की तरफ़ इशारा करते हैं, इसलिए `b` को बदलेंगे तो `a` भी बदल जाएगा।

English:
> **Trap:** `count = count or 10` replaces a valid `0` with `10`.

Hindi:
> **Trap (आम गलती):** `count = count or 10` लिखने से सही वाला `0` भी `10` बन जाता है।
