"""
TypeScript question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/typescript.json after proving every code answer with the real
TypeScript compiler (tsc, strict mode) and Node.js (see common.py for the list of checks).

Run from the TheLastCipherOfEden folder (needs Python 3, Node.js and: npm install -g typescript):
    python Tools/QuestionCheck/typescript_questions.py
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Questions, Runner, build  # noqa: E402

Q = Questions()
q = Q.q
B, A, P, L = "Beginner", "Amateur", "Professional", "Legend"

# ============================================================ Beginner (12)
q(B, "QuickQuestion", "Which line makes a variable that can only hold a number?",
  ["let age = number 20;", "int age = 20;", "let number age = 20;", "let age: number = 20;"], 3,
  "In TypeScript the type comes after the name and a colon: let age: number = 20;")
q(B, "MultipleChoice", "What does this code print?",
  ["11", "12", "15", "An error"], 0,
  "Multiplication comes first: 5 * 2 = 10, then + 1 gives 11.",
  code="let n: number = 5;\nn = n * 2 + 1;\nconsole.log(n);", run="11")
q(B, "QuickQuestion", "What is TypeScript?",
  ["A new language that browsers run instead of JavaScript", "A tool that only checks spelling",
   "JavaScript with types: it is checked first, then turned into JavaScript", "A database language"], 2,
  "TypeScript adds types to JavaScript. The compiler checks them and then writes plain JavaScript.")
q(B, "MultipleChoice", "Which type holds only true or false?",
  ["bool", "boolean", "bit", "truth"], 1,
  "let done: boolean = false; can only be true or false.")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for (let i = 0; i < 5; i++)", "for (let i = 1; i < 5; i++)",
   "for (let i = 0; i <= 5; i++)", "for (let i: 5)"], 0,
  "It starts at 0 and keeps going while i is less than 5, so it stops after 4.")
q(B, "FindError", "This code does not compile. What is the error?",
  ["age must be written as Age", "\"20\" is text (string), but age may only hold a number",
   "number must be written as int", "console.log cannot print numbers"], 1,
  "The quotes make \"20\" a string. The compiler stops it: write let age: number = 20;",
  code="let age: number = \"20\";\nconsole.log(age);", no_compile="TS2322")
q(B, "MultipleChoice", "What does this code print?",
  ["Hi", "1", "3", "2"], 3,
  ".length gives the number of characters in a string. \"Hi\" has 2.",
  code="let s: string = \"Hi\";\nconsole.log(s.length);", run="2")
q(B, "QuickQuestion", "Which file name ending is used for TypeScript code?",
  [".js", ".tsx only", ".ts", ".type"], 2,
  "TypeScript files end in .ts. (.tsx is for TypeScript with React page markup.)")
q(B, "CorrectDataStructure", "You want a list of names that can only hold text. Which line is correct?",
  ["let names: string = [\"Mia\", \"Leo\"];", "let names: string[] = [\"Mia\", \"Leo\"];",
   "let names: [] = string;", "let names[]: string = [\"Mia\", \"Leo\"];"], 1,
  "string[] means an array of strings.")
q(B, "MultipleChoice", "What does this code print?",
  ["2.5", "4", "2", "0"], 2,
  "% gives the remainder: 10 divided by 4 is 2, remainder 2.",
  code="console.log(10 % 4);", run="2")
q(B, "FindError", "Why does this code not compile?",
  ["greet() is called without the name it needs", "function must be written as func",
   "name must be a number", "\"Hi \" + name is not allowed"], 0,
  "greet needs one string. TypeScript stops a call that leaves it out: greet(\"Mia\");",
  code="function greet(name: string) {\n  console.log(\"Hi \" + name);\n}\ngreet();", no_compile="TS2554")
q(B, "MultipleChoice", "What does this code print?",
  ["123", "3", "0", "6"], 3,
  "The loop adds 1, then 2, then 3 to total: 0 + 1 + 2 + 3 = 6.",
  code="let total: number = 0;\nfor (const n of [1, 2, 3]) total += n;\nconsole.log(total);", run="6")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "The file math.ts exports a function add. Which line uses it in another file?",
  ["include \"./math\";", "import add from math;", "import { add } from \"./math\";", "require add from \"./math\";"], 2,
  "import { name } from \"./file\"; takes one named export. ./ means the file is in the same folder.")
q(A, "CorrectModule", "Which line lets other files import the function add?",
  ["public function add(a: number, b: number) {", "export function add(a: number, b: number) {",
   "share function add(a: number, b: number) {", "global function add(a: number, b: number) {"], 1,
  "export makes a function, class or type available to other files.")
q(A, "FindError", "This code does not compile in strict mode. Why?",
  ["The ? after s means s may be undefined, and undefined has no length", "length must be length()",
   "return cannot be used here", "s must be called str"], 0,
  "s?: string means s can be left out, so it may be undefined. Check first, or write s?.length.",
  code="function len(s?: string) {\n  return s.length;\n}", no_compile="TS18048")
q(A, "CorrectDataStructure", "Every player has a name (text) and a score (number). Which TypeScript tool describes this shape?",
  ["interface Player { name: string; score: number; }", "let Player = [string, number];",
   "enum Player { name, score }", "Player: object;"], 0,
  "An interface lists the properties an object must have, and their types.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which fits best?",
  ["string[]", "Set<string>", "number", "Map<string, string>"], 3,
  "A Map<string, string> stores key and value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop", "The program must ask for a guess at least once, and ask again until it is right. Which loop fits best?",
  ["for (let i = 0; i < 3; i++) { ... }", "for (const g of guesses) { ... }",
   "do { ... } while (guess !== secret);", "if (guess !== secret) { ... }"], 2,
  "A do-while loop always runs its body once before it checks the condition.")
q(A, "MultipleChoice", "What does this code print?",
  ["8 HI", "4 hi", "8 hi", "An error"], 0,
  "v can be a number or a string. typeof checks which one it is: 4 is doubled, and \"hi\" becomes upper case.",
  code="function show(v: number | string) {\n  if (typeof v === \"number\") return v * 2;\n"
       "  return v.toUpperCase();\n}\nconsole.log(show(4), show(\"hi\"));",
  run="8 HI")
q(A, "FindError", "This function does not compile. Why?",
  ["a and b cannot both be numbers", "It promises to return a number, but it never returns",
   "const cannot be used in a function", "The : number must come before the name"], 1,
  "The : number after ( ) is a promise to give back a number. Add: return sum;",
  code="function add(a: number, b: number): number {\n  const sum = a + b;\n}", no_compile="TS2355")
q(A, "MultipleChoice", "What does this code print?",
  ["Mia", "undefined", "20", "{ age: 20 }"], 2,
  "const { age } = p; takes the age property out of p and puts it in a variable called age.",
  code="const p = { name: \"Mia\", age: 20 };\nconst { age } = p;\nconsole.log(age);", run="20")
q(A, "CorrectModule", "Which line imports everything from ./math as one object called m?",
  ["import m from \"./math\";", "import { m } from \"./math\";", "import all as m from \"./math\";",
   "import * as m from \"./math\";"], 3,
  "import * as m gives you every export of the file inside m, for example m.add(1, 2).")

# ============================================================ Professional (8)
q(P, "MultipleChoice", "What does this code print?",
  ["Pro", "2", "3", "undefined"], 1,
  "An enum gives each name a number, starting from 0: Beginner = 0, Amateur = 1, Pro = 2.",
  hint="Enum members are numbered from 0.",
  code="enum Level { Beginner, Amateur, Pro }\nconsole.log(Level.Pro);", run="2")
q(P, "CorrectDataStructure", "A map position (x, y) must always have exactly 2 numbers and must never change. Which type fits best?",
  ["number[]", "type Point = readonly [number, number];", "type Point = string;", "any"], 1,
  "[number, number] is a tuple of exactly two numbers, and readonly stops anyone from changing it.",
  hint="A tuple has a fixed length. One extra word stops changes.")
q(P, "CorrectModule", "You only need the Player type from ./player, not any code. Which import is the best choice?",
  ["import type { Player } from \"./player\";", "import { Player } = \"./player\";",
   "import Player.type from \"./player\";", "type Player = require(\"./player\");"], 0,
  "import type brings in only the type. It is removed completely from the JavaScript output.",
  hint="Types do not exist when the program runs.")
q(P, "CorrectLoop", "You want the sum of the array nums in one line, without writing a loop yourself. Which works?",
  ["nums.sum()", "nums.map((s, n) => s + n)", "nums.reduce((sum, n) => sum + n, 0)", "nums.filter(n => n > 0)"], 2,
  "reduce() walks through the array and builds one result. Here it starts at 0 and adds each number.",
  hint="One array method boils a whole array down to a single value.")
q(P, "FindError", "This code does not compile. Which change fixes it?",
  ["Remove the interface", "Change score: number to scor: number in the interface only",
   "Add : any after p", "Spell the property correctly: score: 10"], 3,
  "The object has scor, but Player has score. TypeScript catches the spelling mistake.",
  hint="Compare the names in the object with the names in the interface.",
  code="interface Player {\n  name: string;\n  score: number;\n}\n"
       "const p: Player = { name: \"Mia\", scor: 10 };",
  no_compile="scor")
q(P, "MultipleChoice", "What does this code print?",
  ["a", "A", "B", "An error"], 1,
  "T becomes string, because the array holds strings. first() gives \"a\", and toUpperCase() makes it \"A\".",
  hint="The generic type T is worked out from the array you pass in.",
  code="function first<T>(items: T[]): T {\n  return items[0];\n}\n"
       "console.log(first([\"a\", \"b\"]).toUpperCase());",
  run="A")
q(P, "FindError", "This should print 8 but prints 71. Why?",
  ["JSON.parse always returns 0", "+ 1 is not allowed after a number",
   "Types are only checked when compiling: the real value is the text \"7\"", "data must be declared with let"], 2,
  "JSON.parse gives back any, so the compiler trusts the : number. When the code runs, data is \"7\", and \"7\" + 1 is \"71\".",
  hint="Do TypeScript types still exist when the program runs?",
  code="const data: number = JSON.parse('\"7\"');\nconsole.log(data + 1);", run="71")
q(P, "CorrectDataStructure", "You count how many times each word appears, like { cat: 2, dog: 5 }. Which type describes it?",
  ["string[]", "Record<string, number>", "number[]", "[string, number]"], 1,
  "Record<string, number> is an object whose keys are strings and whose values are numbers.",
  hint="The type name means a table of keys and values.")

# ============================================================ Legend (5)
q(L, "MultipleChoice", "What does this code print?",
  ["12", "48", "An error", "16"], 3,
  "kind tells TypeScript which shape it has. For a square it uses s * s = 4 * 4 = 16.",
  hint="Look at kind: which branch of the ? : runs?",
  code="type Shape =\n  | { kind: \"circle\"; r: number }\n  | { kind: \"square\"; s: number };\n\n"
       "function area(x: Shape): number {\n  return x.kind === \"circle\"\n    ? 3 * x.r * x.r\n    : x.s * x.s;\n}\n"
       "console.log(area({ kind: \"square\", s: 4 }));",
  run="16")
q(L, "MultipleChoice", "What does this code print?",
  ["Nothing: it does not compile, a Cat is not a Robot", "undefined", "Tom", "Nothing: it crashes"], 2,
  "TypeScript compares shapes, not names. Cat and Robot both have just name: string, so a Cat fits as a Robot.",
  hint="TypeScript checks what an object has, not what it is called.",
  code="interface Cat { name: string }\ninterface Robot { name: string }\n\n"
       "const c: Cat = { name: \"Tom\" };\nconst r: Robot = c;\nconsole.log(r.name);",
  run="Tom")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the most efficient?",
  ["An array sorted again after every push", "A Set<number>", "A binary heap (a priority queue)",
   "A Record<string, number>"], 2,
  "A heap adds an item and removes the smallest one in logarithmic time. You write one or use a library.",
  hint="Sorting the whole array every time is slow. One tree-shaped structure always keeps the smallest item on top.")
q(L, "FindError", "This compiles, but crashes when it runs. Which change fixes it?",
  ["Change unknown to any", "Convert the value: const n = Number(input);",
   "Write input as number as number", "Remove .toFixed(1)"], 1,
  "as number only tells the compiler to trust you. It does not change the value: n is still the text \"42\". "
  "Number(input) really turns it into a number.",
  hint="Does as change the value when the program runs?",
  code="const input: unknown = \"42\";\nconst n = input as number;\nconsole.log(n.toFixed(1));",
  run="!TypeError")
q(L, "MultipleChoice", "What does this code print?",
  ["10 0", "0 0", "10 10", "0 10"], 0,
  "|| replaces every false-like value, and 0 is false-like, so it gives 10. ?? replaces only null and undefined, so it keeps 0.",
  hint="0 is false-like, but it is not null.",
  code="const score: number | null = 0;\nconsole.log(score || 10, score ?? 10);", run="10 0")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["10", "4", "12", "6"], 0,
  "Multiplication comes before subtraction: 4 * 3 = 12, then 12 - 2 = 10.",
  code="let price: number = 4;\nconsole.log(price * 3 - 2);", run="10")
q(B, "QuickQuestion", "Which keyword creates a variable that cannot be given a new value later?",
  ["var", "let", "const", "static"], 2,
  "A const variable keeps the value it was given. let and var can be changed.")
q(B, "FindError", "Why does this code not compile?",
  ["The method is spelled toUpperCase, with a capital C", "word must be a number", "A string has no methods",
   "console.log needs two values"], 0,
  "TypeScript checks the names of methods. toUppercase does not exist; the right name is toUpperCase.",
  code="let word: string = \"eden\";\nconsole.log(word.toUppercase());", no_compile="TS2551")
q(B, "MultipleChoice", "What does this code print?",
  ["true", "false", "1", "An error"], 1,
  "&& is true only when both sides are true. 3 > 2 is true, but 2 > 5 is false.",
  code="console.log(3 > 2 && 2 > 5);", run="false")
q(B, "MultipleChoice", "What does this code print?",
  ["Bang", "Bangk", "angk", "Bangkok"], 0,
  "slice(0, 4) takes the characters at positions 0, 1, 2 and 3, and stops before position 4.",
  code="let city: string = \"Bangkok\";\nconsole.log(city.slice(0, 4));", run="Bang")

q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for (let i = 10; i > 0; i -= 2)", "for (let i = 10; i >= 0; i -= 2)",
   "for (let i = 2; i <= 10; i += 2)", "for (let i = 10; i > 2; i -= 2)"], 0,
  "It starts at 10, goes down by 2, and stops before 0. The second one also prints 0.")
q(A, "MultipleChoice", "What does this code print?",
  ["Hi undefined", "Hi friend", "Hi", "An error"], 1,
  "who has a default value. greet() is called with nothing, so who is \"friend\".",
  code="function greet(who: string = \"friend\") {\n  return \"Hi \" + who;\n}\nconsole.log(greet());",
  run="Hi friend")
q(A, "FindError", "Why does this code not compile?",
  ["id can hold a number or a string, but not a boolean", "| must be written as or",
   "5 must be in quotes", "let must be written as const"], 0,
  "The type number | string allows only those two types. true is a boolean, so TypeScript stops it.",
  code="let id: number | string = 5;\nid = true;", no_compile="TS2322")
q(A, "CorrectDataStructure",
  "You want a list that holds only numbers and must never be changed after it is made. Which type fits?",
  ["readonly number[]", "number", "any[]", "string[]"], 0,
  "readonly number[] is a list of numbers with no push(), pop() or other changes allowed.")
q(A, "MultipleChoice", "What does this code print?",
  ["4 1 3", "1 3 4", "4 3 1", "1,3,4"], 1,
  "(a, b) => a - b sorts the numbers from the smallest to the largest, and join(\" \") puts spaces between them.",
  code="const nums: number[] = [4, 1, 3];\nnums.sort((a, b) => a - b);\nconsole.log(nums.join(\" \"));",
  run="1 3 4")

q(P, "MultipleChoice", "What does this code print?",
  ["2027", "20261", "Eden1", "An error"], 0,
  "get() returns the value stored under the key \"year\", which is the number 2026, and 2026 + 1 = 2027.",
  code="function get<T, K extends keyof T>(obj: T, key: K) {\n  return obj[key];\n}\n"
       "const p = { title: \"Eden\", year: 2026 };\nconsole.log(get(p, \"year\") + 1);", run="2027",
  hint="get() gives back the value under that key, with its own type.")
q(P, "FindError", "Why does this code not compile?",
  ["x is readonly, so it cannot be changed after the object is made", "pt must be let, not const",
   "Point must be a class", "1 must be written as 1.0"], 0,
  "readonly lets x be set only when the object is made. Changing it later is a compile error.",
  code="interface Point {\n  readonly x: number;\n}\nconst pt: Point = { x: 1 };\npt.x = 2;", no_compile="TS2540",
  hint="Look at the word in front of x.")
q(P, "CorrectModule", "The file shapes.ts has export default class Circle. Which line imports it?",
  ["import Circle from \"./shapes\";", "import { Circle } from \"./shapes\";", "import * from \"./shapes\";",
   "require Circle from \"./shapes\";"], 0,
  "A default export is imported without curly braces, and you may give it any name.",
  hint="A default export is imported differently from a named export.")
q(P, "MultipleChoice", "What does this code print?",
  ["5 true", "9 true", "9 undefined", "5 false"], 1,
  "Partial makes every property optional. The later spread wins, so volume becomes 9 and music stays true.",
  code="interface Settings { volume: number; music: boolean }\n"
       "const base: Settings = { volume: 5, music: true };\nconst change: Partial<Settings> = { volume: 9 };\n"
       "const s = { ...base, ...change };\nconsole.log(s.volume, s.music);", run="9 true",
  hint="When both objects have the same property, the one spread last wins.")
q(P, "CorrectDataStructure", "A function must accept only the values \"easy\", \"normal\" or \"hard\". Which type is the safest?",
  ["type Mode = \"easy\" | \"normal\" | \"hard\";", "string", "any", "number"], 0,
  "A union of exact text values lets the compiler stop any other text, such as \"esay\".",
  hint="Only three exact pieces of text are allowed.")

q(L, "MultipleChoice", "What does this code print?",
  ["3", "4", "2", "An error"], 0,
  "isText() keeps only the strings \"a\" and \"bc\". Joined, they are \"abc\", which has 3 characters.",
  code="function isText(v: unknown): v is string {\n  return typeof v === \"string\";\n}\n"
       "const items: unknown[] = [1, \"a\", true, \"bc\"];\nconst words = items.filter(isText);\n"
       "console.log(words.join(\"\").length);", run="3",
  hint="Only the items that pass isText() are kept.")
q(L, "MultipleChoice", "What does this code print?",
  ["1 2", "2 2", "1 1", "2 1"], 1,
  "count is static, so it is shared by every Ticket. The second ticket gets id 2, and count is also 2.",
  code="class Ticket {\n  static count = 0;\n  readonly id: number;\n  constructor() {\n"
       "    this.id = ++Ticket.count;\n  }\n}\nnew Ticket();\nconst t = new Ticket();\n"
       "console.log(t.id, Ticket.count);", run="2 2",
  hint="A static property belongs to the class, not to each object.")
q(L, "FindError", "Why does this function not compile?",
  ["There is no case for \"amber\", so nothing may be returned",
   "switch cannot be used with a string", "Light must be an enum", "return must use brackets"], 0,
  "The function promises a string, but for \"amber\" no case matches and nothing is returned.",
  code="type Light = \"red\" | \"green\" | \"amber\";\nfunction next(l: Light): string {\n  switch (l) {\n"
       "    case \"red\": return \"green\";\n    case \"green\": return \"amber\";\n  }\n}",
  no_compile="TS2366", hint="Which value of Light has no case?")
q(L, "MultipleChoice", "What does this code print?",
  ["number string", "string number", "string string", "number number"], 1,
  "pair() returns its values the other way round: [b, a]. So x is \"one\" and y is 1.",
  code="const pair = <A, B>(a: A, b: B): [B, A] => [b, a];\nconst [x, y] = pair(1, \"one\");\n"
       "console.log(typeof x, typeof y);", run="string number",
  hint="Look at the order of the return type: [B, A].")
q(L, "CorrectDataStructure",
  "A cache must hold at most 100 entries and forget the entry used least recently. Which built-in structure helps most?",
  ["Map, because it keeps its keys in the order they were added", "An object with number keys",
   "A Set of the keys only", "WeakMap"], 0,
  "A Map remembers the order of its keys. Deleting a key and setting it again moves it to the end; "
  "the first key is then the least recently used.",
  hint="Deleting and adding a key again moves it to the end.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "interface Code {",
        "  word: string;",
        "  number: string;",
        "}",
        "",
        "const cipher: number[] = [72, 79, 80, 69];",
        "const chars: string = [];",
        "for (let i = 0; i <= cipher.length; i++) {",
        "  chars.push(String.fromCharCode(cipher[i]));",
        "}",
        "const word = chars.join();",
        "let total: number = 1;",
        "for (let n = 1; n <= 5; n++) total *= n;",
        "const result: Code = { word, number: total };",
        "console.log(result.word + \"-\" + result.number);",
    ],
    "errors": [
        {"line": 3,
         "hint": "total is a number. Does the type of the number property match it?",
         "fixChoices": ["  number: any[];", "  number?: string;", "  number: number;", "  number: Number[];"],
         "correctFixIndex": 2,
         "explanation": "Wrong type: total is a number, so the number property must have the type number."},
        {"line": 7,
         "hint": "push() is used on chars, but its type says it is one string.",
         "fixChoices": ["const chars: string[] = [];", "const chars: string = \"\";",
                        "const chars = new Set<string>();", "const chars: number[] = [];"],
         "correctFixIndex": 0,
         "explanation": "Wrong data structure: push() and join() need an array of strings, string[]."},
        {"line": 8,
         "hint": "The last index is length - 1. Does this loop stop in time?",
         "fixChoices": ["for (let i = 1; i <= cipher.length; i++) {", "for (let i = 0; i < cipher.length; i++) {",
                        "for (let i = 1; i < cipher.length; i++) {", "for (let i = 0; i < cipher.length - 1; i++) {"],
         "correctFixIndex": 1,
         "explanation": "Wrong loop: the last index is length - 1, so the loop must stop while i < cipher.length."},
        {"line": 11,
         "hint": "What does join() put between the letters when you give it nothing?",
         "fixChoices": ["const word = chars.join(\",\");", "const word = chars.toString();",
                        "const word = chars.concat();", "const word = chars.join(\"\");"],
         "correctFixIndex": 3,
         "explanation": "join() with nothing inside puts commas between the letters. join(\"\") joins them with nothing."},
    ],
    "passcode": "HOPE-120",
}


# ============================================================ how to compile and run TypeScript
class TypeScript(Runner):
    def __init__(self):
        self.tsc = shutil.which("tsc") or shutil.which("tsc.cmd")
        if not self.tsc:
            sys.exit("tsc was not found. Install it with: npm install -g typescript")

    def wrap(self, name, body, statics):
        return (statics + "\n" if statics else "") + body + "\n"

    def compile_run(self, workdir, name, source):
        d = os.path.join(workdir, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        src = os.path.join(d, name + ".ts")
        with open(src, "w", encoding="utf-8") as f:
            f.write(source)
        c = subprocess.run([self.tsc, "--strict", "--noEmitOnError", "--target", "es2022",
                            "--module", "commonjs", "--outDir", d, src], capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stdout + c.stderr, "", ""
        r = subprocess.run(["node", os.path.join(d, name + ".js")], capture_output=True, text=True, timeout=20)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("TypeScript", "typescript", Q, FINAL, TypeScript()))
