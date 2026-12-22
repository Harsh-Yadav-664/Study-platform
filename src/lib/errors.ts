/** Plain-words meaning of common Python errors (built-in coach). */
export const ERROR_MEANINGS: Record<string, string> = {
  SyntaxError: "Python couldn't read the line, so nothing ran. Look for a missing colon, bracket or quote on or just before that line.",
  IndentationError: "The spaces at the start of a line don't line up. Everything inside an if, for or def must be indented the same amount.",
  NameError: "You used a name Python hasn't seen yet. Check the spelling, and check it was created before this line runs.",
  TypeError: "Two things that don't mix were combined, like text + a number, or a function got the wrong number of inputs.",
  IndexError: "You asked for a position that isn't there. A list of 3 items has positions 0, 1 and 2.",
  KeyError: "You looked up a key the dictionary doesn't have. .get(key, default) returns a default instead of crashing.",
  AttributeError: "That kind of value doesn't have that method or field. Check what type the variable really holds here.",
  ValueError: "The type was right but the value wasn't, like int('abc').",
  ZeroDivisionError: "Something was divided by zero. Guard that case before dividing.",
  RecursionError: "The function kept calling itself and never stopped. Every recursive function needs a base case that returns without calling itself.",
  AssertionError: "Your code ran, but a test got a different result than expected. Try the test's input by hand and compare.",
  UnboundLocalError: "A variable was used inside the function before it was given a value there. Assigning to a name inside a function makes it local.",
};


/** The same meanings in simple Hindi. */
export const ERROR_MEANINGS_HI: Record<string, string> = {
  SyntaxError: "Python उस line को पढ़ ही नहीं पाया, इसलिए कुछ नहीं चला। उस line पर या उससे ठीक पहले कोई छूटा हुआ colon, bracket या quote देखें।",
  IndentationError: "Line की शुरुआत की spaces मेल नहीं खा रहीं। if, for या def के अंदर की हर line एक जितनी indent होनी चाहिए।",
  NameError: "आपने ऐसा नाम इस्तेमाल किया जो Python ने अभी तक देखा ही नहीं। Spelling check करें, और देखें कि यह line चलने से पहले वह बना था या नहीं।",
  TypeError: "दो ऐसी चीज़ें जोड़ दी गईं जो साथ नहीं चलतीं, जैसे text + number, या किसी function को गलत गिनती में inputs मिले।",
  IndexError: "आपने ऐसी position माँगी जो है ही नहीं। 3 items वाली list की positions 0, 1 और 2 होती हैं।",
  KeyError: "आपने dictionary में ऐसी key ढूँढी जो उसमें नहीं है। .get(key, default) crash होने की जगह default value देता है।",
  AttributeError: "इस तरह की value में वह method या field नहीं है। देखें कि यहाँ variable में असल में किस type की value है।",
  ValueError: "Type सही था पर value नहीं, जैसे int('abc')।",
  ZeroDivisionError: "किसी चीज़ को zero से divide किया गया। Divide करने से पहले उस case को संभालें।",
  RecursionError: "Function खुद को बार-बार call करता रहा और कभी रुका नहीं। हर recursive function में एक base case चाहिए जो खुद को call किए बिना return करे।",
  AssertionError: "आपका code चला, पर किसी test को उम्मीद से अलग result मिला। उस test का input हाथ से चलाकर मिलाएँ।",
  UnboundLocalError: "Function के अंदर किसी variable को value मिलने से पहले ही इस्तेमाल कर लिया गया। Function के अंदर किसी नाम को assign करने से वह local बन जाता है।",
};

/** Error meanings in the learner's language. */
export function errorMeanings(lang: string): Record<string, string> {
  return lang === "hi" ? ERROR_MEANINGS_HI : ERROR_MEANINGS;
}
