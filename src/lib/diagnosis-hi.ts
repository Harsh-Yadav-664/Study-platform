/**
 * Hindi for the mistake names and questions in ./diagnosis.ts (same tags, same {name} slot).
 * Pure: the browser Run panel uses it too.
 */
export const MISTAKES_HI: Record<string, { label: string; why: string; ask: string }> = {
  syntax: {
    label: "ऐसा code जो Python पढ़ नहीं पाता (colon, bracket, quote)",
    why: "जब कोई colon, bracket, quote या indent गलत हो, तो Python कुछ भी चलाने से पहले ही रुक जाता है।",
    ask: "Error जिस line का नाम लेता है, उसे और उसके ठीक ऊपर वाली line को देखें। क्या हर bracket और quote बंद है, और हर if/for/def के आख़िर में colon है?",
  },
  "undefined-name": {
    label: "किसी नाम को बनने से पहले इस्तेमाल करना",
    why: "कोई नाम तभी मौजूद होता है जब उसे assign, define या import किया जाए, और spelling भी मायने रखती है।",
    ask: "Error वाले नाम को value कहाँ से मिलती है? क्या वहाँ spelling वही है, और क्या वह line पहले चलती है?",
  },
  "type-mixup": {
    label: "Types मिलाना, जैसे text + number",
    why: "Python खुद अंदाज़ा नहीं लगाता कि अलग-अलग types को कैसे जोड़ें, इसलिए वह आपसे एक को convert करवाता है।",
    ask: "उस line पर हर value का type क्या है? हर एक का type() print करके देखें।",
  },
  "off-by-one": {
    label: "एक से चूकना: positions और ranges",
    why: "Positions 0 से शुरू होती हैं और range() अपने end से पहले रुक जाता है, इसलिए loop आसानी से एक step ज़्यादा या कम चल जाता है।",
    ask: "आपका loop आख़िरी कौन-सा index छूता है? List का आख़िरी सही index कौन-सा है?",
  },
  "missing-key": {
    label: "ऐसी key ढूँढना जो है ही नहीं",
    why: "Key न हो तो d[key] KeyError देता है; .get() या पहले check करने से यह नहीं होता।",
    ask: "क्या पहली बार में key गायब हो सकती है? तब क्या होना चाहिए?",
  },
  "no-base-case": {
    label: "रुकने वाले case के बिना recursion",
    why: "Recursive function में एक ऐसा case चाहिए जो खुद को call किए बिना return करे, और हर call उसकी तरफ़ बढ़े।",
    ask: "कौन-सा input recursion को रोकता है? क्या हर call उसके और पास पहुँचती है?",
  },
  "infinite-loop": {
    label: "ऐसे loops जो कभी खत्म नहीं होते",
    why: "While loop तभी रुकता है जब उसकी condition false हो जाए, इसलिए loop के अंदर कुछ तो उसे बदलना चाहिए।",
    ask: "Loop की condition कौन-सी value check करती है, और loop के अंदर वह value कहाँ बदलती है?",
  },
  "init-zero-extreme": {
    label: "Max या min को 0 से शुरू करना",
    why: "अगर सारे numbers negative हों (max के लिए) या 0 से बड़े हों (min के लिए), तो 0 ही जीत जाता है और answer गलत आता है।",
    ask: "आप {name} को 0 से शुरू कर रहे हैं। अगर सारे numbers negative हों तो आपका function क्या return करेगा?",
  },
  "print-not-return": {
    label: "Return करने की जगह print करना",
    why: "print value को screen पर दिखाता है; return उसे call करने वाले को वापस देता है। Tests वही check करते हैं जो वापस आता है।",
    ask: "{name}() call करने वाले को क्या वापस देता है? x = {name}(...) लिखकर फिर print(x) करके देखें।",
  },
  "missing-return": {
    label: "Answer return करना भूल जाना",
    why: "जिस function में return नहीं है, वह None देता है, अंदर चाहे कुछ भी निकाला हो।",
    ask: "{name}() की कौन-सी line result वापस देती है? अगर कोई नहीं है तो Python क्या return करता है?",
  },
  "mutable-default": {
    label: "Default argument में list या dict",
    why: "Default values सिर्फ़ एक बार बनती हैं, जब def चलता है, इसलिए हर call वही एक list या dict share करती है।",
    ask: "{name}() में, दूसरी call पर default list का क्या होता है? क्या वह नई होती है?",
  },
  "mutate-while-iterating": {
    label: "Loop चलाते हुए उसी list को बदलना",
    why: "For loop चलते समय items हटाने या जोड़ने से positions खिसक जाती हैं, इसलिए कुछ items छूट जाते हैं।",
    ask: "For loop {name} पर चल रहा है और आप उसी को बदल रहे हैं। एक item हटाने पर कौन-सा item छूट जाता है?",
  },
  "is-vs-equals": {
    label: "जहाँ == चाहिए वहाँ is लिखना",
    why: "is देखता है कि दोनों बिल्कुल एक ही object हैं या नहीं; == देखता है कि values बराबर हैं या नहीं। Numbers और text के लिए == चाहिए।",
    ask: "आप जानना चाहते हैं कि दो values बराबर हैं, या कि वे memory में बिल्कुल एक ही object हैं?",
  },
  "early-return": {
    label: "Loop के अंदर बहुत जल्दी return करना",
    why: "return पूरे function को खत्म कर देता है, इसलिए पहली बार में ही return हो गया तो loop बाकी items देख ही नहीं पाता।",
    ask: "क्या पहले ही item पर आपका loop return कर देता है? कौन-से items वह कभी नहीं देखता?",
  },
  "shadowed-builtin": {
    label: "Variable का नाम किसी built-in जैसा रखना",
    why: "किसी variable का नाम list, sum या max रखने से बाकी code में Python का उसी नाम वाला function छिप जाता है।",
    ask: "आपने किसी चीज़ का नाम {name} रखा है। बाद में अगर Python का अपना {name}() चाहिए तो क्या होगा?",
  },
  "hardcoded-answer": {
    label: "एक fixed value return करना",
    why: "जो code हमेशा एक ही answer देता है, वह एक example पास कर लेता है और बाकी हर input पर fail होता है।",
    ask: "{name}() हमेशा एक ही value return करता है। Input बदलने पर क्या बदलना चाहिए?",
  },
  "wrong-name": {
    label: "Function का नाम मेल नहीं खाता",
    why: "Tests function को task में दिए बिल्कुल उसी नाम से call करते हैं। Spelling अलग हुई तो वे उसे ढूँढ नहीं पाते।",
    ask: "Task {name}() माँगता है। क्या आपके function का नाम बिल्कुल यही है?",
  },
  "edge-empty": {
    label: "खाली input वाला case भूल जाना",
    why: "खाली lists, strings और dicts वही पहली चीज़ हैं जो interviewers और tests try करते हैं।",
    ask: "खाली input पर आपका function क्या return करे? अपने code को [] या \"\" के साथ चलाकर सोचें।",
  },
  "edge-negative": {
    label: "Negative numbers भूल जाना",
    why: "जो code सिर्फ़ positive numbers पर test हुआ है, वह अक्सर negatives पर टूटता है, खासकर comparisons और 0 से शुरुआत में।",
    ask: "सिर्फ़ negative numbers लेकर अपना code हाथ से चलाएँ। क्या answer अब भी सही आता है?",
  },
  "edge-zero": {
    label: "Zero भूल जाना",
    why: "Zero falsy है और उससे divide नहीं कर सकते, इसलिए वह `if x:` जैसे checks से फिसल जाता है।",
    ask: "Value 0 होने पर आपके code में क्या होता है? क्या `if x:` उसे वैसे ही लेता है जैसा आप चाहते हैं?",
  },
  "edge-duplicates": {
    label: "दोहराई गई values भूल जाना",
    why: "Repeated values वह code तोड़ देती हैं जो मानता है कि हर item अलग है, जैसे sets या index lookups।",
    ask: "अगर एक ही value दो बार आए तो? कौन-सी line मानकर चलती है कि हर value अलग है?",
  },
  "edge-single": {
    label: "एक item वाला case भूल जाना",
    why: "जो loops पड़ोसी items की तुलना करते हैं या बीच से आधा करते हैं, वे अक्सर सिर्फ़ एक item होने पर टूट जाते हैं।",
    ask: "सिर्फ़ एक item के साथ अपना code चलाकर सोचें। क्या हर line का अब भी मतलब बनता है?",
  },
};
