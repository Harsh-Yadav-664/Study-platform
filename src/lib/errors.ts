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

