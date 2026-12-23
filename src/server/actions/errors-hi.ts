/**
 * Hindi for the messages server actions send back. Looked up by the exact English text,
 * so an action never has to know the learner's language to fail politely.
 */
const EXACT: Record<string, string> = {
  "Answer every question first.": "पहले हर सवाल का जवाब दें।",
  "Code checking isn't available from here.": "यहाँ से code check नहीं हो सकता।",
  "Code checking isn't set up on this server yet.": "इस server पर अभी code check करना सेट नहीं है।",
  "Interview not found.": "Interview नहीं मिला।",
  "No approaches for this one.": "इसके लिए कोई तरीके नहीं दिए गए।",
  "No help in the interview room.": "Interview room में कोई मदद नहीं मिलती।",
  "No hints for this one.": "इसके लिए कोई hint नहीं है।",
  "No interview questions available yet.": "अभी interview के सवाल उपलब्ध नहीं हैं।",
  "None of those areas has topics at this goal yet. Try a deeper goal or more areas.":
    "इस goal पर इन areas में अभी कोई topic नहीं है। गहरा goal या ज़्यादा areas चुनकर देखें।",
  "Pick what you're learning first.": "पहले चुनें कि आप क्या सीख रहे हैं।",
  "Please start a session first.": "पहले एक session शुरू करें।",
  "Put the lines in order first.": "पहले lines को क्रम में लगाएँ।",
  "Solo checks are no-help on purpose. That's what makes them count.": "Solo checks में जानबूझकर कोई मदद नहीं होती। इसी से वे गिने जाते हैं।",
  "That question isn't the current one.": "यह अभी वाला सवाल नहीं है।",
  "That subject has no roadmap yet.": "इस subject का अभी कोई roadmap नहीं है।",
  "That subject isn't ready yet.": "यह subject अभी तैयार नहीं है।",
  "This check is already finished.": "यह check पहले ही पूरा हो चुका है।",
  "This interview has ended.": "यह interview खत्म हो चुका है।",
  "This question set has expired. Reload the page.": "सवालों का यह set पुराना हो गया। Page reload करें।",
  "Those aren't this question's lines.": "ये इस सवाल की lines नहीं हैं।",
  "Try the hints first. The approaches come after the last one.": "पहले hints try करें। तरीके आख़िरी hint के बाद आते हैं।",
  "Try the hints first. The answer comes after them.": "पहले hints try करें। Answer उनके बाद आता है।",
  "Have a look at the approaches first. One of them may be enough to write it yourself.":
    "पहले तरीके देख लें। उनमें से कोई एक शायद खुद लिखने के लिए काफ़ी हो।",
  "Unknown answer.": "यह answer पहचाना नहीं गया।",
  "Unknown card.": "यह card पहचाना नहीं गया।",
  "Unknown exercise.": "यह exercise पहचाना नहीं गया।",
  "Unknown option.": "यह option पहचाना नहीं गया।",
  "Unknown question.": "यह सवाल पहचाना नहीं गया।",
  "Unknown topic.": "यह topic पहचाना नहीं गया।",
  "That request didn't look right.": "यह request ठीक नहीं लगी।",
  "Something went wrong on our side. Try again.": "हमारी तरफ़ कुछ गड़बड़ हो गई। फिर से try करें।",
  "Paste a bit more of the job description.": "Job description का थोड़ा और हिस्सा paste करें।",
  "Running C++ and Java needs the code judge, which isn't set up on this site yet.":
    "C++ और Java चलाने के लिए code judge चाहिए, जो इस site पर अभी सेट नहीं है।",
  "Pick a subject that has practice paths, or open its roadmap.": "ऐसा subject चुनें जिसमें practice paths हों, या उसका roadmap खोलें।",
};

const PATTERNS: [RegExp, (m: RegExpExecArray) => string][] = [
  [/^Slow down a little\. Try again in (\d+)s\.$/, (m) => `थोड़ा धीरे। ${m[1]} seconds बाद फिर try करें।`],
  [/^The code checker had a problem: (.*)$/s, (m) => `Code checker में दिक्कत आई: ${m[1]}`],
  [/^The code judge failed: (.*)$/s, (m) => `Code judge में दिक्कत आई: ${m[1]}`],
];

/** The Hindi for an action's message, or the message itself when there is none. */
export function actionMessageHi(message: string): string {
  if (EXACT[message]) return EXACT[message];
  for (const [re, make] of PATTERNS) {
    const m = re.exec(message);
    if (m) return make(m);
  }
  return message;
}
