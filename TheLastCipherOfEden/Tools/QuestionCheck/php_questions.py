"""
PHP question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/php.json after proving every code answer with the real
PHP interpreter (see common.py for the list of checks).

Run from the TheLastCipherOfEden folder (needs Python 3 and PHP 8):
    python Tools/QuestionCheck/php_questions.py
"""
import glob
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
q(B, "QuickQuestion", "Which statement shows the text Hi on the page?",
  ["print(\"Hi\")", "console.log(\"Hi\");", "System.out.println(\"Hi\");", "echo \"Hi\";"], 3,
  "echo sends text to the page or the console.")
q(B, "MultipleChoice", "What does this code print?",
  ["53", "8", "An error", "5 3"], 1,
  "+ always adds numbers in PHP. The text \"5\" is turned into the number 5, so 5 + 3 = 8.",
  code="echo \"5\" + 3;", run="8")
q(B, "QuickQuestion", "Which symbol does every PHP variable name start with?",
  ["@", "#", "$", "&"], 2,
  "Variables always start with $, for example $score = 10;")
q(B, "MultipleChoice", "What does this code print?",
  ["Hi Eden", "Hi + Eden", "HiEden", "An error"], 0,
  "The dot (.) joins text in PHP. \"Hi\" . \" \" . \"Eden\" gives Hi Eden.",
  code="echo \"Hi\" . \" \" . \"Eden\";", run="Hi Eden")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for ($i = 1; $i < 5; $i++)", "for ($i = 0; $i < 5; $i++)",
   "for ($i = 0; $i <= 5; $i++)", "for (i = 0; i < 5; i++)"], 1,
  "It starts at 0 and keeps going while $i is less than 5, so it stops after 4. Do not forget the $.")
q(B, "FindError", "This code crashes. What is the error?",
  ["The $ is missing: it must be echo $x;", "10 must be in quotes", "echo needs brackets",
   "x is a reserved word"], 0,
  "Without $, PHP thinks x is a constant, and no constant called x exists.",
  code="$x = 10;\necho x;", run="!Undefined constant")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "3.5", "3.0"], 2,
  "/ in PHP keeps the decimal part, so 7 / 2 is 3.5. (intdiv(7, 2) would give 3.)",
  code="echo 7 / 2;", run="3.5")
q(B, "QuickQuestion", "How does PHP code start in a .php file?",
  ["<php>", "<?php", "#!php", "<script php>"], 1,
  "The PHP code goes after the opening tag <?php.")
q(B, "CorrectDataStructure", "You want to keep the names Mia and Leo together in order. Which line is correct?",
  ["$names = \"Mia\" \"Leo\";", "$names = (Mia, Leo);", "$names = [\"Mia\", \"Leo\"];", "names[] = Mia, Leo;"], 2,
  "Square brackets make an array, an ordered list of values.")
q(B, "MultipleChoice", "What does this code print?",
  ["Eden", "3", "5", "4"], 3,
  "strlen() gives the number of characters in a string. \"Eden\" has 4.",
  code="echo strlen(\"Eden\");", run="4")
q(B, "FindError", "Why does this code not run at all?",
  ["$a must be written as a", "The semicolon (;) is missing after $a = 5",
   "5 must be in quotes", "echo cannot print numbers"], 1,
  "Every statement in PHP ends with a semicolon: $a = 5;",
  code="$a = 5\necho $a;", no_compile="syntax error")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "5", "An error"], 1,
  "$a[] = 4; adds 4 to the end of the array, so it now has 4 items.",
  code="$a = [1, 2, 3];\n$a[] = 4;\necho count($a);", run="4")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "Which line loads the code of the file config.php into your file?",
  ["import \"config.php\";", "using \"config.php\";", "require \"config.php\";", "#include \"config.php\""], 2,
  "require loads the file, and stops the program if the file is missing.")
q(A, "CorrectModule", "Which function gives a random whole number from 1 to 6, like a dice?",
  ["random_int(1, 6)", "Math.random(1, 6)", "random(1, 6)", "rand.int(1, 6)"], 0,
  "random_int(1, 6) gives a whole number from 1 to 6, both included.")
q(A, "FindError", "What goes wrong when this code runs?",
  ["It prints 3", "It prints 0",
   "PHP warns that index 3 does not exist, and prints nothing", "It prints the whole array"], 2,
  "The indexes are 0, 1 and 2. PHP gives the warning Undefined array key 3, and the value is null.",
  code="$a = [1, 2, 3];\necho $a[3];", run="!Undefined array key")
q(A, "CorrectDataStructure", "You want to store visitor names with no duplicates, and check them quickly. Which fits best?",
  ["A string with all the names", "Use the names as array keys: $seen[$name] = true;",
   "A normal list: $names[] = $name;", "One variable for each name"], 1,
  "An array key can only exist once, and isset($seen[$name]) checks it quickly.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which fits best?",
  ["$phones = [\"0812\", \"0899\"];", "$phones = \"Mia 0812\";", "$phones = 0812;",
   "$phones = [\"Mia\" => \"0812\", \"Leo\" => \"0899\"];"], 3,
  "An associative array stores key => value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop", "You want every name and number in $phones = [\"Mia\" => \"0812\"]. Which loop gives both?",
  ["foreach ($phones as $name => $number)", "for ($name in $phones)", "foreach ($phones as $name, $number)",
   "while ($phones)"], 0,
  "foreach ($array as $key => $value) gives each key with its value.")
q(A, "MultipleChoice", "What does this code print in PHP 8?",
  ["bool(true)", "true", "bool(false)", "An error"], 2,
  "Since PHP 8, comparing a number with text that is not a number compares them as text, so \"abc\" == 0 is false.",
  code="var_dump(\"abc\" == 0);", run="bool(false)")
q(A, "FindError", "This should print 5, but prints nothing. Why?",
  ["The function does not return $sum", "$a and $b must be numbers in quotes",
   "function must be written as func", "echo cannot print a function"], 0,
  "A function without return gives back null, and echo null prints nothing. Add: return $sum;",
  code="function add($a, $b) {\n    $sum = $a + $b;\n}\necho add(2, 3);", run="")
q(A, "MultipleChoice", "What does this code print?",
  ["5 5", "6 6", "5 6", "6 5"], 3,
  "$x++ gives the old value (5) to $y, then adds 1 to $x. Inside double quotes, variables are replaced by their values.",
  code="$x = 5;\n$y = $x++;\necho \"$x $y\";", run="6 5")
q(A, "CorrectModule", "Which function turns a PHP array into JSON text, to send to a game or a web page?",
  ["json_encode($data)", "json_decode($data)", "to_json($data)", "serialize_json($data)"], 0,
  "json_encode() turns PHP values into JSON text. json_decode() does the opposite.")

# ============================================================ Professional (8)
q(P, "MultipleChoice", "What does this code print?",
  ["Hi Mia", "Hi $name", "Hi", "An error"], 1,
  "Single quotes print the text exactly as written. Only double quotes replace $name with its value.",
  hint="Look at the kind of quotes around the text.",
  code="$name = \"Mia\";\necho 'Hi $name';", run="Hi $name")
q(P, "CorrectDataStructure",
  "You need a queue where items are added at the back and removed from the front very often. Which is the most efficient choice?",
  ["An array with array_shift()", "A string", "SplQueue", "An array with unset($a[0])"], 2,
  "SplQueue adds with enqueue() and removes with dequeue() quickly. array_shift() renumbers every other item.",
  hint="array_shift() has to renumber all the items that are left.")
q(P, "CorrectModule", "Your project installs libraries with Composer. Which line loads all of them?",
  ["require \"vendor/autoload.php\";", "import composer;", "require \"composer.json\";", "use Composer\\All;"], 0,
  "Composer writes vendor/autoload.php. Requiring it once loads each library class when you first use it.",
  hint="Composer puts the libraries in the vendor folder.")
q(P, "CorrectLoop", "You must double every number inside the array $nums. Which loop works?",
  ["foreach ($nums as $n) { $n *= 2; }", "foreach ($nums as &$n) { $n *= 2; }",
   "foreach ($n as $nums) { $n *= 2; }", "for ($nums as $n) { $n *= 2; }"], 1,
  "&$n makes $n a reference to the item itself, so the change goes into the array. Without &, $n is only a copy.",
  hint="Does $n hold a copy or the item itself?")
q(P, "FindError", "\"Hello\" contains H, but this prints missing. Which change fixes it?",
  ["Use strpos($text, \"h\")", "Write if (strpos($text, \"H\") !== false)",
   "Write if (strpos($text, \"H\") > 0)", "Remove the else part"], 1,
  "strpos gives the position 0 because H is the first letter, and 0 counts as false. Compare with !== false.",
  hint="What position does the first letter have?",
  code="$text = \"Hello\";\nif (strpos($text, \"H\")) {\n    echo \"found\";\n} else {\n    echo \"missing\";\n}",
  run="missing")
q(P, "MultipleChoice", "What does this code print?",
  ["3.5 1", "3 1", "3 2", "4 1"], 1,
  "intdiv(7, 2) is whole-number division: 3. 7 % 3 is the remainder: 1.",
  hint="intdiv drops the part after the decimal point.",
  code="echo intdiv(7, 2) . \" \" . 7 % 3;", run="3 1")
q(P, "FindError", "This code crashes. Why?",
  ["int is not a PHP type", "return must be written before the function",
   "With strict_types, the text \"5\" is not accepted where an int is needed", "twice() needs two values"], 2,
  "Normally PHP turns \"5\" into 5 for you. declare(strict_types=1) turns that off, so it throws TypeError.",
  hint="What does the first line change?",
  code="declare(strict_types=1);\n\nfunction twice(int $n): int {\n    return $n * 2;\n}\necho twice(\"5\");",
  run="!TypeError")
q(P, "CorrectDataStructure", "A player's name, score and team must always travel together, with fixed types. Which fits best?",
  ["Three separate global variables", "One string like \"Mia,90,Red\"",
   "A class Player with typed properties", "A number for each player"], 2,
  "class Player { public string $name; public int $score; public string $team; } keeps them together and checks the types.",
  hint="PHP can check the types of class properties.")

# ============================================================ Legend (5)
q(L, "MultipleChoice", "What does this code print?",
  ["bool(true)", "bool(false)", "An error", "1e1"], 0,
  "Both strings look like numbers, so == compares them as numbers: \"1e1\" means 1 x 10 = 10. Use === to compare the text.",
  hint="\"1e1\" is a number written in scientific notation.",
  code="var_dump(\"10\" == \"1e1\");", run="bool(true)")
q(L, "MultipleChoice", "What does this code print?",
  ["1,2,3", "1,2,2", "1,1,1", "3,3,3"], 1,
  "After the first loop, $v is still a reference to the last item. The second loop writes each value into it, "
  "so the last item ends as 2. Call unset($v) after a loop with &.",
  hint="After the first loop, $v still points to $a[2].",
  code="$a = [1, 2, 3];\nforeach ($a as &$v) {}\nforeach ($a as $v) {}\necho implode(\",\", $a);",
  run="1,2,2")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the right tool?",
  ["SplMaxHeap", "An array sorted after every add", "SplStack", "SplMinHeap"], 3,
  "SplMinHeap always keeps the smallest item on top, and adds or removes in logarithmic time.",
  hint="A heap keeps one end on top. Which end do you need?")
q(L, "FindError", "This code builds a query from what the user typed. What is the danger?",
  ["The query is too slow", "SQL injection: use a prepared statement with ? instead",
   "$name cannot be inside quotes", "SELECT * is not allowed in PHP"], 1,
  "The user's text becomes part of the SQL. $pdo->prepare(\"... WHERE name = ?\") keeps it as data.",
  hint="What if the user types a quote character?",
  code="$name = $_GET[\"name\"];\n$sql = \"SELECT * FROM users\n        WHERE name = '$name'\";")
q(L, "MultipleChoice", "What does this code print?",
  ["2 2", "2 0", "1 0", "1 1"], 2,
  "use ($count) copies the value 0 into the function each time. The function changes only its copy. "
  "use (&$count) would share it.",
  hint="use without & copies the variable.",
  code="$count = 0;\n$inc = function () use ($count) {\n    $count++;\n    return $count;\n};\n"
       "$inc();\necho $inc() . \" \" . $count;",
  run="1 0")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["2", "2.5", "4", "0"], 0,
  "% gives the remainder of a division: 10 divided by 4 is 2, with 2 left over.",
  code="echo 10 % 4;", run="2")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in PHP?",
  ["//", "--", "<!--", "**"], 0,
  "Everything after // on a line is a comment.")
q(B, "MultipleChoice", "What does this code print?",
  ["eden", "Eden", "EDEN", "eDEN"], 2,
  "strtoupper() turns every letter into a capital letter.",
  code="echo strtoupper(\"eden\");", run="EDEN")
q(B, "FindError", "This code does not print 5. What is the error?",
  ["PHP variable names are case-sensitive: $Count is not $count", "echo cannot print a number",
   "5 must be in quotes", "$count must be created with var"], 0,
  "The variable is called $count. $Count with a capital C was never given a value.",
  code="$count = 5;\necho $Count;", run="!Undefined variable")
q(B, "MultipleChoice", "What does this code print?",
  ["7", "10", "2", "13"], 0,
  "$a *= 2 makes $a 10, then $a -= 3 makes it 7.",
  code="$a = 5;\n$a *= 2;\n$a -= 3;\necho $a;", run="7")

q(A, "MultipleChoice", "What does this code print?",
  ["MiaLeoAna", "Mia, Leo, Ana", "Array", "Mia Leo Ana"], 1,
  "implode() joins the items of an array and puts the given text (a comma and a space) between them.",
  code="$names = [\"Mia\", \"Leo\", \"Ana\"];\necho implode(\", \", $names);", run="Mia, Leo, Ana")
q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for ($i = 10; $i > 0; $i -= 2)", "for ($i = 10; $i >= 0; $i -= 2)",
   "for ($i = 2; $i <= 10; $i += 2)", "for ($i = 10; $i > 2; $i -= 2)"], 0,
  "It starts at 10, goes down by 2, and stops before 0. The second one also prints 0.")
q(A, "FindError", "What goes wrong when this code runs?",
  ["It prints 0", "It prints INF", "It stops with DivisionByZeroError", "It prints 10"], 2,
  "In PHP 8, dividing by zero throws a DivisionByZeroError and stops the script.",
  code="$d = 0;\necho 10 / $d;", run="!DivisionByZeroError")
q(A, "CorrectModule", "Which function reads a whole text file into one string?",
  ["file_get_contents(\"data.txt\")", "fopen(\"data.txt\")", "read_file(\"data.txt\")", "include \"data.txt\";"], 0,
  "file_get_contents() opens the file, reads all of it and returns it as a string.")
q(A, "MultipleChoice", "What does this code print?",
  ["4 1 3", "1 3 4", "4 3 1", "Array"], 1,
  "sort() puts the numbers in order, from the smallest to the largest, and implode() joins them with spaces.",
  code="$nums = [4, 1, 3];\nsort($nums);\necho implode(\" \", $nums);", run="1 3 4")

q(P, "MultipleChoice", "What does this code print?",
  ["Mia", "Leo", "75", "90"], 1,
  "asort() sorts by the values and keeps each key with its value. 75 is smallest, so Leo comes first.",
  code="$scores = [\"Mia\" => 90, \"Leo\" => 75];\nasort($scores);\necho array_key_first($scores);",
  run="Leo", hint="asort() sorts by the values, and the keys move with them.")
q(P, "MultipleChoice", "What does this code print?",
  ["An empty line", "unknown", "An error", "Mia"], 1,
  "There is no \"city\" key. ?? gives the value on its right when the left side is missing or null.",
  code="$user = [\"name\" => \"Mia\"];\necho $user[\"city\"] ?? \"unknown\";", run="unknown",
  hint="?? does not warn about a missing key.")
q(P, "FindError", "This should print the items, but it prints Items: Array. Why?",
  ["An array cannot be joined to text: use implode(\", \", $a)", "The dot must be a plus",
   "echo cannot print numbers", "Items must be in single quotes"], 0,
  "When an array is joined to text, PHP only writes the word Array (and warns). implode() turns it into text first.",
  code="$a = [1, 2];\necho \"Items: \" . $a;", run="Items: Array",
  hint="What does PHP write when a whole array must become text?")
q(P, "CorrectDataStructure", "You must count how many times each word appears in a text. Which line starts the right structure?",
  ["$counts = []; // word => count", "$counts = 0;", "$counts = \"\";", "$counts = new SplQueue();"], 0,
  "An array with the words as keys and the counts as values: $counts[$word]++ adds one for each word.",
  hint="Each word must be linked to a number.")
q(P, "MultipleChoice", "What does this code print?",
  ["server", "client", "ok", "An error"], 1,
  "match (true) checks each arm from the top. 404 is not >= 500, but it is >= 400, so it gives \"client\".",
  code="$code = 404;\necho match (true) {\n    $code >= 500 => \"server\",\n    $code >= 400 => \"client\",\n"
       "    default => \"ok\",\n};", run="client",
  hint="The arms are checked from the top.")

q(L, "MultipleChoice", "What does this code print?",
  ["1", "0", "3", "2"], 2,
  "A static variable inside a function is created only once and keeps its value between calls: 1, 2, then 3.",
  code="function counter() {\n    static $c = 0;\n    return ++$c;\n}\ncounter();\ncounter();\necho counter();",
  run="3", hint="static means the variable is not reset on each call.")
q(L, "MultipleChoice", "What does this code print?",
  ["5", "1", "An error", "0"], 1,
  "An arrow function (fn) copies the outer variables when it is created, so $f keeps $x = 1.",
  code="$x = 1;\n$f = fn() => $x;\n$x = 5;\necho $f();", run="1",
  hint="When does the arrow function take its copy of $x?")
q(L, "MultipleChoice", "What does this code print?",
  ["2,3,10", "10,3,2", "3,10,2", "10,2,3"], 1,
  "<=> gives -1, 0 or 1. Comparing $y with $x, instead of $x with $y, sorts from the largest to the smallest.",
  code="$a = [3, 10, 2];\nusort($a, fn($x, $y) => $y <=> $x);\necho implode(\",\", $a);", run="10,3,2",
  hint="Swapping $x and $y reverses the order.")
q(L, "FindError", "What goes wrong when this code runs?",
  ["x is readonly, so it cannot be changed after the object is made", "The constructor must return a value",
   "An int property cannot be public", "new must be written as New"], 0,
  "A readonly property can be set only once, in the constructor. Changing it later throws an Error.",
  code="class Point {\n    public function __construct(\n        public readonly int $x\n    ) {}\n}\n"
       "$p = new Point(1);\n$p->x = 2;", run="!Cannot modify readonly property",
  hint="Look at the word in front of int $x.")
q(L, "CorrectDataStructure",
  "You need a list of one million integers that never changes size and uses as little memory as possible. Which class fits?",
  ["SplFixedArray", "A normal array []", "SplObjectStorage", "ArrayObject"], 0,
  "SplFixedArray has a size fixed when it is made and uses much less memory than a normal PHP array.",
  hint="Its size is fixed when it is made.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "<?php",
        "$cipher = [72, 79, 80, 69];",
        "$chars = \"\";",
        "for ($i = 0; $i <= count($cipher); $i++) {",
        "    $chars[] = chr($cipher[$i]);",
        "}",
        "$word = implode(\",\", $chars);",
        "",
        "$code = 1;",
        "for ($n = 1; $n <= 6; $n++) {",
        "    $code *= 3;",
        "}",
        "echo $word + \"-\" + $code;",
    ],
    "errors": [
        {"line": 3,
         "hint": "$chars[] = ... adds to a list. What should $chars start as?",
         "fixChoices": ["$chars = 0;", "$chars = \"[]\";", "$chars = [];", "$chars = 1.5;"],
         "correctFixIndex": 2,
         "explanation": "Wrong data structure: $chars[] = ... adds to an array, so $chars must start as []."},
        {"line": 4,
         "hint": "The last index is count - 1. Does this loop stop in time?",
         "fixChoices": ["for ($i = 0; $i < count($cipher); $i++) {", "for ($i = 1; $i < count($cipher); $i++) {",
                        "for ($i = 1; $i <= count($cipher); $i++) {", "for ($i = 0; $i < count($cipher) - 1; $i++) {"],
         "correctFixIndex": 0,
         "explanation": "Wrong loop: the last index is count - 1, so the loop must stop while $i < count($cipher)."},
        {"line": 7,
         "hint": "What does implode(\",\", ...) put between the letters?",
         "fixChoices": ["$word = implode(\" \", $chars);", "$word = implode(\"\", $chars);",
                        "$word = explode(\"\", $chars);", "$word = count($chars);"],
         "correctFixIndex": 1,
         "explanation": "implode(\",\", ...) puts a comma between the letters. implode(\"\", ...) joins them with nothing."},
        {"line": 13,
         "hint": "In PHP, + adds numbers. Which operator joins text?",
         "fixChoices": ["echo $word + \"-\" . $code;", "echo $word . $code;", "echo $word - \"-\" - $code;",
                        "echo $word . \"-\" . $code;"],
         "correctFixIndex": 3,
         "explanation": "+ adds numbers in PHP. Text is joined with the dot (.)."},
    ],
    "passcode": "HOPE-729",
}


# ============================================================ how to run PHP
def find_php():
    php = shutil.which("php")
    if php:
        return php
    # winget installs PHP here; a terminal opened before the install may not have it on PATH yet
    found = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages",
                                   "PHP.PHP.*", "php.exe"))
    if found:
        return sorted(found)[-1]
    sys.exit("PHP was not found. Install it with: winget install --id PHP.PHP.8.5 -e")


class PHP(Runner):
    def __init__(self):
        self.php = find_php()

    def wrap(self, name, body, statics):
        return "<?php\n" + (statics + "\n" if statics else "") + body + "\n"

    def compile_run(self, workdir, name, source):
        path = os.path.join(workdir, name + ".php")
        with open(path, "w", encoding="utf-8") as f:
            f.write(source)
        c = subprocess.run([self.php, "-l", path], capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stdout + c.stderr, "", ""
        r = subprocess.run([self.php, "-d", "display_errors=stderr", "-d", "log_errors=0", path],
                           capture_output=True, text=True, timeout=20)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("PHP", "php", Q, FINAL, PHP()))
