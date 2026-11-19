"""
JavaScript question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/javascript.json after proving every code answer with Node.js
(see common.py for the list of checks).

Run from the TheLastCipherOfEden folder (needs Python 3 and Node.js):
    python Tools/QuestionCheck/javascript_questions.py
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Questions, Runner, build  # noqa: E402

Q = Questions()
q = Q.q
B, A, P, L = "Beginner", "Amateur", "Professional", "Legend"

# ============================================================ Beginner (12)
q(B, "QuickQuestion", "Which statement shows text in the console?",
  ["print(\"Hi\");", "console.log(\"Hi\");", "echo(\"Hi\");", "System.out.println(\"Hi\");"], 1,
  "console.log() writes the text to the console.")
q(B, "MultipleChoice", "What does this code print?",
  ["8", "An error", "53", "5 3"], 2,
  "When one side of + is text, JavaScript joins them as text: \"5\" + 3 gives \"53\".",
  code="console.log(\"5\" + 3);", run="53")
q(B, "QuickQuestion", "Which keyword creates a variable that cannot be given a new value later?",
  ["var", "let", "static", "const"], 3,
  "A const variable keeps the value it was given. let and var can be changed.")
q(B, "MultipleChoice", "What does this code print?",
  ["number", "int", "integer", "float"], 0,
  "JavaScript has one type for all numbers, whole or decimal: number.",
  code="console.log(typeof 42);", run="number")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for (let i = 1; i < 5; i++)", "for (let i = 0; i <= 5; i++)",
   "for (let i = 0; i < 5; i++)", "for (i in 5)"], 2,
  "It starts at 0 and keeps going while i is less than 5, so it stops after 4.")
q(B, "FindError", "This code crashes. What is the error?",
  ["let must be written as var", "X is not the same name as x: JavaScript is case-sensitive",
   "10 must be in quotes", "console.log needs two values"], 1,
  "x and X are two different names. X was never created, so this throws ReferenceError.",
  code="let x = 10;\nconsole.log(X);", run="!ReferenceError")
q(B, "MultipleChoice", "What does this code print?",
  ["53", "NaN", "An error", "2"], 3,
  "- only works with numbers, so JavaScript turns \"5\" into the number 5. 5 - 3 = 2.",
  code="console.log(\"5\" - 3);", run="2")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in JavaScript?",
  ["//", "#", "--", "<!--"], 0,
  "Everything after // on a line is a comment.")
q(B, "CorrectDataStructure", "You want to keep the scores 90, 75 and 60 in order. Which line is correct?",
  ["let scores = (90, 75, 60);", "let scores = <90, 75, 60>;", "let scores = [90, 75, 60];",
   "let scores = \"90 75 60\";"], 2,
  "Square brackets make an array: an ordered list of values.")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "3.5", "4", "3.0"], 1,
  "JavaScript numbers keep their decimal part, so 7 / 2 is 3.5.",
  code="console.log(7 / 2);", run="3.5")
q(B, "FindError", "Why does this code not run at all?",
  ["The closing quote of the text is missing", "name is a reserved word",
   "let cannot hold text", "console.log must be written as Console.Log"], 0,
  "\"Eden needs a closing quote: \"Eden\". Without it, the rest of the line is not valid code.",
  code="let name = \"Eden;\nconsole.log(name);", no_compile="SyntaxError")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "5", "[1, 2, 3, 4]", "4"], 3,
  "push(4) adds a fourth item to the end of the array, so its length is 4.",
  code="let a = [1, 2, 3];\na.push(4);\nconsole.log(a.length);", run="4")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "In Node.js, which line loads the module for reading and writing files?",
  ["const fs = require(\"file\");", "const fs = require(\"fs\");", "const fs = require(\"os\");",
   "const fs = require(\"io\");"], 1,
  "fs stands for file system. It has readFileSync, writeFileSync and more.")
q(A, "CorrectModule", "Which line gives a random whole number from 1 to 6, like a dice?",
  ["Math.random(1, 6)", "random.randint(1, 6)", "Math.round(Math.random() * 6)",
   "Math.floor(Math.random() * 6) + 1"], 3,
  "Math.random() gives 0 up to (not including) 1. Times 6, rounded down, gives 0 to 5. Plus 1 gives 1 to 6.")
q(A, "FindError", "What goes wrong when this code runs?",
  ["It prints null", "It prints undefined",
   "It crashes: you cannot read a property of null", "It prints an empty line"], 2,
  "user is null, so user.name throws TypeError. Check first, or use user?.name.",
  code="const user = null;\nconsole.log(user.name);", run="!TypeError")
q(A, "CorrectDataStructure", "You want to store visitor names with no duplicates. Which fits best?",
  ["new Set()", "[]", "\"\"", "new Array(10)"], 0,
  "A Set ignores a value that is already inside it, so every name is kept only once.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which fits best?",
  ["[]", "new Set()", "new Map()", "\"\""], 2,
  "A Map stores key and value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop", "You want each value of the array nums, not its position. Which loop gives the values?",
  ["for (const n in nums)", "for (const n of nums)", "for (const n = nums)", "for each (n in nums)"], 1,
  "for...of gives the values. for...in gives the positions (0, 1, 2 ...) as text.")
q(A, "MultipleChoice", "What does this code print?",
  ["true", "false", "0.3", "An error"], 1,
  "Computers store 0.1 and 0.2 with tiny rounding errors, so 0.1 + 0.2 is 0.30000000000000004.",
  code="console.log(0.1 + 0.2 === 0.3);", run="false")
q(A, "FindError", "This code prints undefined instead of 5. Why?",
  ["The function does not return sum", "a and b must be numbers in quotes",
   "const cannot be used inside a function", "add must be called with new"], 0,
  "A function without return gives back undefined. Add: return sum;",
  code="function add(a, b) {\n  const sum = a + b;\n}\nconsole.log(add(2, 3));", run="undefined")
q(A, "MultipleChoice", "What does this code print?",
  ["true true", "false false", "false true", "true false"], 3,
  "== changes the types before comparing, so 1 == \"1\" is true. === also checks the type, so it is false.",
  code="console.log(1 == \"1\", 1 === \"1\");", run="true false")
q(A, "CorrectModule", "Which Node.js module joins folder and file names safely, as in join(\"data\", \"save.json\")?",
  ["require(\"folder\")", "require(\"url\")", "require(\"fs\")", "require(\"path\")"], 3,
  "The path module builds file paths with the right separator for the computer: path.join(\"data\", \"save.json\").")

# ============================================================ Professional (8)
q(P, "MultipleChoice", "What does this code print?",
  ["5", "undefined", "An error", "null"], 1,
  "A var declaration is moved to the top of its function (hoisting), but its value is not. "
  "So x exists, but it is still undefined.",
  hint="var is created before the code runs, but gets its value only on its own line.",
  code="console.log(x);\nvar x = 5;", run="undefined")
q(P, "CorrectDataStructure",
  "You need fast lookup by key, and the keys can be numbers or objects, not only text. Which is the best choice?",
  ["A plain object {}", "An array", "new Map()", "new Set()"], 2,
  "A Map keeps every key as it is. A plain object turns every key into a string.",
  hint="A plain object turns every key into a string.")
q(P, "CorrectModule", "In a modern JavaScript module, which line imports readFile from fs/promises?",
  ["import { readFile } from \"fs/promises\";", "include readFile from \"fs/promises\";",
   "using readFile = \"fs/promises\";", "import readFile from fs/promises;"], 0,
  "import { name } from \"module\"; takes one named export from a module.",
  hint="The module name is always in quotes, and a named export is in { }.")
q(P, "CorrectLoop", "You need both the position and the value of each item in nums. Which loop works?",
  ["for (const i, v of nums)", "for (const [i, v] in nums)", "nums.forEach(v, i => {})",
   "for (const [i, v] of nums.entries())"], 3,
  "entries() gives [index, value] pairs, and [i, v] takes each pair apart.",
  hint="Arrays have a method that gives [index, value] pairs.")
q(P, "FindError", "This code should sort the numbers from small to big, but prints 1,10,9. Which change fixes it?",
  ["n.sort().reverse();", "n.sort((a, b) => a - b);", "n.sort(Number);", "n.sort(\"number\");"], 1,
  "sort() with nothing inside compares the values as text, and \"10\" comes before \"9\". (a, b) => a - b compares numbers.",
  hint="Without a compare function, sort() treats every value as text.",
  code="const n = [10, 9, 1];\nn.sort();\nconsole.log(n.join(\",\"));", run="1,10,9")
q(P, "MultipleChoice", "What does this code print?",
  ["2,4,6", "4,6", "6", "1,2,3"], 1,
  "map() doubles every number: 2, 4, 6. filter() then keeps only the ones above 2: 4 and 6.",
  hint="Do the map() first, then the filter().",
  code="const r = [1, 2, 3]\n  .map(x => x * 2)\n  .filter(x => x > 2);\nconsole.log(r.join(\",\"));",
  run="4,6")
q(P, "FindError", "This code should print 6 but prints [object Promise]1. What is missing?",
  ["return must be written as resolve", "async must be removed from getData",
   "The result must be awaited: const v = await getData();", "v + 1 must be written as v++"], 2,
  "An async function always gives back a Promise. await waits for the Promise and takes out its value.",
  hint="What does an async function give back?",
  code="async function getData() {\n  return 5;\n}\nconst v = getData();\nconsole.log(v + 1);",
  run="[object Promise]1")
q(P, "CorrectDataStructure", "An undo button must always undo the most recent action first. Which fits best?",
  ["An array used with push() and shift()", "A Set", "A string", "An array used with push() and pop()"], 3,
  "push() and pop() both work at the end of the array, so the last action in is the first out (a stack).",
  hint="Last in, first out.")

# ============================================================ Legend (5)
q(L, "MultipleChoice", "What does this code print?",
  ["012", "333", "000", "An error"], 1,
  "var makes one shared i for the whole loop. The functions run after the loop, when i is 3. With let, each loop gets its own i.",
  hint="var does not make a new i for each pass of the loop. let does.",
  code="const fs = [];\nfor (var i = 0; i < 3; i++) {\n  fs.push(() => i);\n}\n"
       "console.log(fs.map(f => f()).join(\"\"));",
  run="333")
q(L, "MultipleChoice", "In which order are the letters printed?",
  ["A B C D", "A D B C", "A C D B", "A D C B"], 3,
  "Normal code runs first (A, D). Then promise callbacks (C). Then timers, even with 0 ms (B).",
  hint="Promise callbacks run before timer callbacks.",
  code="console.log(\"A\");\nsetTimeout(() => console.log(\"B\"), 0);\n"
       "Promise.resolve().then(() => console.log(\"C\"));\nconsole.log(\"D\");",
  run="A\nD\nC\nB")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the most efficient?",
  ["An array sorted again after every push", "A binary heap (a priority queue)", "A Set", "A Map"], 1,
  "A heap adds an item and removes the smallest one in logarithmic time. JavaScript has none built in, so you write one or use a library.",
  hint="Sorting the whole array every time is slow. One tree-shaped structure always keeps the smallest item on top.")
q(L, "FindError", "This code should print 5 but prints undefined. Which change fixes it?",
  ["Write the callback as an arrow function: [1].forEach(() => { ... })", "Rename seconds to this.seconds",
   "Make timer a class", "Change const timer to let timer"], 0,
  "A normal function gets its own this. An arrow function uses the this of start(), which is timer.",
  hint="Which kind of function does not have its own this?",
  code="const timer = {\n  seconds: 5,\n  start() {\n    [1].forEach(function () {\n"
       "      console.log(this.seconds);\n    });\n  }\n};\ntimer.start();",
  run="undefined")
q(L, "MultipleChoice", "What does this code print?",
  ["number false", "NaN true", "undefined false", "number true"], 0,
  "NaN (Not a Number) still has the type number, and NaN is the only value not equal to itself. Use Number.isNaN().",
  hint="NaN is never equal to anything, not even to NaN.",
  code="console.log(typeof NaN, NaN === NaN);", run="number false")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["3", "1", "0", "3.33"], 1,
  "% gives the remainder of a division: 10 divided by 3 is 3, with 1 left over.",
  code="console.log(10 % 3);", run="1")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "5", "Eden"], 1,
  "length gives the number of characters in the text: E, d, e, n.",
  code="console.log(\"Eden\".length);", run="4")
q(B, "QuickQuestion", "Which keyword creates a function in JavaScript?",
  ["def", "func", "function", "method"], 2,
  "function starts a function, for example: function greet() { ... }")
q(B, "FindError", "Why does this code not run at all?",
  ["The closing bracket ) is missing after total > 3", "let must be written as var",
   "console.log needs a semicolon", "3 must be in quotes"], 0,
  "The condition of an if must be inside round brackets: if (total > 3) {",
  code="let total = 5;\nif (total > 3 {\n  console.log(\"big\");\n}", no_compile="SyntaxError")
q(B, "MultipleChoice", "What does this code print?",
  ["true", "false", "1", "An error"], 1,
  "&& is true only when both sides are true. 3 > 2 is true, but 2 > 5 is false.",
  code="console.log(3 > 2 && 2 > 5);", run="false")

q(A, "MultipleChoice", "What does this code print?",
  ["e", "H", "E", "L"], 2,
  "toUpperCase() gives \"HELLO\", and [1] is the second character, because counting starts at 0.",
  code="console.log(\"Hello\".toUpperCase()[1]);", run="E")
q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for (let i = 10; i > 0; i -= 2)", "for (let i = 10; i >= 0; i -= 2)",
   "for (let i = 2; i <= 10; i += 2)", "for (let i = 10; i > 2; i -= 2)"], 0,
  "It starts at 10, goes down by 2, and stops before 0. The second one also prints 0.")
q(A, "MultipleChoice", "What does this code print?",
  ["sun,moon", "sun-moon", "sunmoon", "[sun-moon]"], 1,
  "join() puts the text it is given between the items of the array.",
  code="const words = [\"sun\", \"moon\"];\nconsole.log(words.join(\"-\"));", run="sun-moon")
q(A, "FindError", "What goes wrong when this code runs?",
  ["It crashes with TypeError: a const cannot be given a new value", "It prints 6", "It prints 5",
   "It crashes because max is a reserved word"], 0,
  "A const variable keeps its first value. Giving it a new one throws TypeError. Use let if it must change.",
  code="const max = 5;\nmax = 6;\nconsole.log(max);", run="!TypeError")
q(A, "CorrectDataStructure",
  "You want to keep one player's name, score and level together and read them by name, for example player.score. Which line is correct?",
  ["const player = { name: \"Ann\", score: 90, level: 3 };", "const player = [name, score, level];",
   "const player = (\"Ann\", 90, 3);", "const player = \"Ann 90 3\";"], 0,
  "An object keeps values under names (keys), so player.score reads the score.")

q(P, "MultipleChoice", "What does this code print?",
  ["1 2", "1 3", "[1] 2", "1 [2, 3]"], 0,
  "first takes the first item, and ...rest collects all the items that are left: [2, 3], which has a length of 2.",
  code="const [first, ...rest] = [1, 2, 3];\nconsole.log(first, rest.length);", run="1 2",
  hint="...rest collects all the items that are left over.")
q(P, "MultipleChoice", "What does this code print?",
  ["undefined", "none", "An error", "null"], 1,
  "?. stops and gives undefined because there is no address, and ?? replaces undefined with \"none\".",
  code="const user = { name: \"Ann\" };\nconsole.log(user.address?.city ?? \"none\");", run="none",
  hint="?. does not crash when the value before it is missing.")
q(P, "FindError", "This function should print true, but it prints false. Why?",
  ["return only leaves the arrow function inside forEach; use nums.some() instead",
   "2 % 2 is not 0", "forEach skips the second item", "return true must be written as return (true)"], 0,
  "The return true ends only the small arrow function. forEach goes on, and hasEven() still returns false.",
  code="function hasEven(nums) {\n  nums.forEach(n => {\n    if (n % 2 === 0) return true;\n  });\n"
       "  return false;\n}\nconsole.log(hasEven([1, 2, 3]));", run="false",
  hint="Which function does that return statement leave?")
q(P, "CorrectDataStructure", "You must count how many times each word appears in a text. Which structure fits best?",
  ["A Map from each word to its count", "An array of the words", "A Set of the words", "One long string"], 0,
  "A Map links each word (the key) to its count (the value) and finds it quickly.",
  hint="Each word must be linked to a number.")
q(P, "MultipleChoice", "What does this code print?",
  ["2 2", "1 1", "1 2", "2 1"], 2,
  "{ ...a } makes a new object with a copy of the values, so changing b does not change a.",
  code="const a = { n: 1 };\nconst b = { ...a };\nb.n = 2;\nconsole.log(a.n, b.n);", run="1 2",
  hint="Is b the same object as a, or a new copy?")

q(L, "MultipleChoice", "What does this code print?",
  ["1", "0", "undefined", "3"], 3,
  "The arrow function remembers count from counter() (a closure). Each call adds 1, so the third call gives 3.",
  code="function counter() {\n  let count = 0;\n  return () => ++count;\n}\nconst c = counter();\nc();\nc();\n"
       "console.log(c());", run="3",
  hint="The same count is kept between the calls.")
q(L, "MultipleChoice", "What does this code print?",
  ["null", "undefined", "object", "number"], 2,
  "typeof null gives \"object\". It is a mistake from the first version of JavaScript that was never changed.",
  code="console.log(typeof null);", run="object",
  hint="This is a famous old mistake in the language.")
q(L, "MultipleChoice", "What does this code print?",
  ["ba", "ab", "a", "b"], 1,
  "\"b\" finishes first, but Promise.all() keeps the results in the order of the list: \"a\", then \"b\".",
  code="const wait = (v, t) =>\n  new Promise(r => setTimeout(() => r(v), t));\n"
       "Promise.all([wait(\"a\", 30), wait(\"b\", 10)])\n  .then(r => console.log(r.join(\"\")));",
  run="ab", hint="Is the order of the results the order they finished, or the order of the list?")
q(L, "FindError", "This code should print same, but it prints different. Why?",
  ["=== checks if a and b are the same object, not if their items match",
   "The arrays have different lengths", "=== cannot be used with arrays", "The items must be strings"], 0,
  "a and b are two separate arrays that happen to hold the same items. === compares the objects, not their contents.",
  code="const a = [1, 2];\nconst b = [1, 2];\nconsole.log(a === b ? \"same\" : \"different\");", run="different",
  hint="Are a and b one array or two arrays?")
q(L, "CorrectDataStructure",
  "You must keep extra data for some objects, and the data must disappear when an object is no longer used, so memory is not wasted. Which structure is built for this?",
  ["WeakMap", "Map", "Array", "Set"], 0,
  "A WeakMap does not keep its keys alive. When an object is no longer used, its entry can be removed by itself.",
  hint="One structure does not keep its keys alive by itself.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "const { format } = require(\"utils\");",
        "",
        "const cipher = [72, 79, 80, 69];",
        "const chars = {};",
        "for (let i = 0; i <= cipher.length; i++) {",
        "  chars.push(String.fromCharCode(cipher[i]));",
        "}",
        "const word = chars.join(\"\");",
        "",
        "const code = 1;",
        "for (let n = 1; n <= 6; n++) {",
        "  code *= n;",
        "}",
        "console.log(format(\"%s-%d\", word, code));",
    ],
    "errors": [
        {"line": 1,
         "hint": "Node's built-in module names are short. Check the name inside require().",
         "fixChoices": ["const { format } = require(\"format\");", "import format from \"utils\";",
                        "const { format } = require(\"util\");", "const format = require(\"util\");"],
         "correctFixIndex": 2,
         "explanation": "Wrong module: Node's built-in module is called util, and format is taken out of it with { }."},
        {"line": 4,
         "hint": "push() and join() are used on chars. Which kind of value has them?",
         "fixChoices": ["const chars = [];", "const chars = \"\";", "const chars = new Set();",
                        "const chars = 0;"],
         "correctFixIndex": 0,
         "explanation": "Wrong data structure: push() and join() belong to arrays, so chars must be []."},
        {"line": 5,
         "hint": "The last index is length - 1. Does this loop stop in time?",
         "fixChoices": ["for (let i = 1; i <= cipher.length; i++) {", "for (let i = 1; i < cipher.length; i++) {",
                        "for (let i = 0; i < cipher.length - 1; i++) {", "for (let i = 0; i < cipher.length; i++) {"],
         "correctFixIndex": 3,
         "explanation": "Wrong loop: the last index is length - 1, so the loop must stop while i < cipher.length."},
        {"line": 10,
         "hint": "code is changed later by code *= n. Can a const be changed?",
         "fixChoices": ["const code = 0;", "let code = 1;", "var code;", "let code = 0;"],
         "correctFixIndex": 1,
         "explanation": "A const cannot be changed, but code *= n changes it. It must be let, and it must start at 1."},
    ],
    "passcode": "HOPE-720",
}


# ============================================================ how to run JavaScript
class JavaScript(Runner):
    def wrap(self, name, body, statics):
        return (statics + "\n" if statics else "") + body + "\n"

    def compile_run(self, workdir, name, source):
        path = os.path.join(workdir, name + ".js")
        with open(path, "w", encoding="utf-8") as f:
            f.write(source)
        c = subprocess.run(["node", "--check", path], capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stderr, "", ""
        r = subprocess.run(["node", path], capture_output=True, text=True, timeout=20)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("JavaScript", "javascript", Q, FINAL, JavaScript()))
