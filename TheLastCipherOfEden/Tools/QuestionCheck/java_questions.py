"""
Java question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/java.json and proves every code answer with the real Java
compiler: "What does this print?" snippets are run and their output compared with the answer,
"this does not compile" snippets must really fail to compile, and the fixed final program must
print the passcode.

Run from the TheLastCipherOfEden folder (needs Python 3 and a JDK on the PATH):
    python Tools/QuestionCheck/java_questions.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

# Size of the code areas on screen (see EdenSceneBuilder): question code box and final program rows.
MAX_CODE_COLS, MAX_CODE_LINES = 55, 12
MAX_FINAL_COLS = 55

Q = []


def q(difficulty, qtype, text, choices, correct, explanation, code="", hint="", run=None, statics="",
      no_compile=None):
    """run: expected output when the snippet is run (checked with java).
    statics: methods placed next to main() when the snippet is run.
    no_compile: text that must appear in the compiler error (the snippet must fail to compile)."""
    Q.append(dict(difficulty=difficulty, type=qtype, text=text, code=code, choices=choices,
                  correctIndex=correct, hint=hint, explanation=explanation,
                  _run=run, _statics=statics, _no_compile=no_compile))


# ============================================================ Beginner (12)
B = "Beginner"
q(B, "QuickQuestion", "Which statement shows a line of text on the screen?",
  ["echo(\"Hi\");", "System.out.println(\"Hi\");", "print(\"Hi\");", "Console.WriteLine(\"Hi\");"], 1,
  "System.out.println() prints the text and then moves to a new line.")
q(B, "MultipleChoice", "What does this code print?",
  ["24", "4", "0", "16"], 1,
  "Multiplication comes before subtraction: 2 * 3 = 6, then 10 - 6 = 4.",
  code="System.out.println(10 - 2 * 3);", run="4")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in Java?",
  ["#", "--", "//", "<!--"], 2,
  "Everything after // on a line is a comment.")
q(B, "MultipleChoice", "Which data type stores only true or false?",
  ["int", "String", "char", "boolean"], 3,
  "A boolean can only be true or false.")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for (int i = 1; i < 5; i++)", "for (int i = 0; i <= 5; i++)",
   "for (int i = 0; i < 5; i++)", "for (int i = 0; i < 4; i++)"], 2,
  "It starts at 0 and keeps going while i is less than 5, so it stops after 4.")
q(B, "FindError", "This code does not compile. What is the error?",
  ["x must be a String", "The semicolon (;) is missing after int x = 10",
   "println must be written as Println", "int must be written as Int"], 1,
  "Every statement in Java ends with a semicolon: int x = 10;",
  code="int x = 10\nSystem.out.println(x);", no_compile="';' expected")
q(B, "MultipleChoice", "What does this code print?",
  ["Hi23", "Hi5", "Hi 2 3", "An error"], 0,
  "Java reads from left to right: \"Hi\" + 2 is the text \"Hi2\", then + 3 gives \"Hi23\".",
  code="System.out.println(\"Hi\" + 2 + 3);", run="Hi23")
q(B, "QuickQuestion", "Which keyword creates a new object from a class?",
  ["make", "create", "object", "new"], 3,
  "new builds an object, for example: new Scanner(System.in)")
q(B, "CorrectDataStructure",
  "You need to keep exactly 5 test scores and read them by position. Which line creates the right structure?",
  ["int scores = new int(5);", "int[] scores = new int[5];", "String scores = \"5\";", "boolean[] scores = 5;"], 1,
  "int[] is an array of whole numbers, and new int[5] makes room for 5 of them.")
q(B, "MultipleChoice", "What does this code print?",
  ["3.5", "4", "3", "3.0"], 2,
  "Dividing two int values gives an int. The part after the decimal point is dropped.",
  code="System.out.println(7 / 2);", run="3")
q(B, "FindError", "Why does this code not compile?",
  ["String must be written as string", "name is a reserved word", "A variable cannot hold a name",
   "Text must be in double quotes: \"Eden\""], 3,
  "Single quotes are only for one character (char). Text (String) needs double quotes.",
  code="String name = 'Eden';\nSystem.out.println(name);", no_compile="unclosed character literal")
q(B, "MultipleChoice", "What does this code print?",
  ["5", "53", "3", "8"], 3,
  "a += 3 means a = a + 3, so a becomes 8.",
  code="int a = 5;\na += 3;\nSystem.out.println(a);", run="8")

# ============================================================ Amateur (10)
A = "Amateur"
q(A, "CorrectModule", "You want a random number from 1 to 6, like a dice. Which import do you need?",
  ["import java.math.Random;", "import java.util.Random;", "import java.io.Random;", "import java.lang.Dice;"], 1,
  "The Random class is in the java.util package.")
q(A, "CorrectModule", "You want to use Math.sqrt() to get a square root. What do you need to import?",
  ["import java.util.Math;", "import java.math.*;", "Nothing: Math is in java.lang, which is always available",
   "import java.sqrt;"], 2,
  "Classes in java.lang, such as Math and String, can be used without any import.")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 3", "It prints 0",
   "It crashes: index 3 does not exist, the last index is 2", "It prints the whole array"], 2,
  "An array of 3 items has the indexes 0, 1 and 2. nums[3] throws ArrayIndexOutOfBoundsException.",
  code="int[] nums = {1, 2, 3};\nSystem.out.println(nums[3]);", run="!ArrayIndexOutOfBoundsException")
q(A, "CorrectDataStructure", "You want to store visitor names with no duplicates. Which data structure fits best?",
  ["ArrayList<String>", "String[]", "LinkedList<String>", "HashSet<String>"], 3,
  "A set ignores a value that is already inside it, so every name is kept only once.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which data structure fits best?",
  ["HashMap<String, String>", "ArrayList<String>", "int[]", "HashSet<String>"], 0,
  "A HashMap stores key and value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop",
  "The program must ask for a password at least once, and ask again until it is right. Which loop fits best?",
  ["for (int i = 0; i < 3; i++) { ... }", "do { ... } while (!pass.equals(secret));",
   "for (String p : passwords) { ... }", "if (!pass.equals(secret)) { ... }"], 1,
  "A do-while loop always runs its body once before it checks the condition.")
q(A, "MultipleChoice", "What does this code print?",
  ["true true", "true false", "false true", "false false"], 2,
  "== checks if both are the same object. equals() compares the text. Always compare String with equals().",
  code="String a = \"hi\";\nString b = new String(\"hi\");\nSystem.out.println((a == b) + \" \" + a.equals(b));",
  run="false true")
q(A, "FindError", "This method does not compile. Why?",
  ["The return statement is missing: it must return sum", "int cannot be added", "static is not allowed here",
   "sum must be declared outside the method"], 0,
  "A method declared to give back an int must end with return, for example: return sum;",
  code="static int add(int a, int b) {\n    int sum = a + b;\n}", no_compile="missing return statement",
  statics="__CODE__")
q(A, "MultipleChoice", "What does this code print?",
  ["5 6", "6 7", "5 7", "6 6"], 3,
  "x++ gives the old value (5) and then adds 1. So y = 5 + 1 = 6, and x is now 6.",
  code="int x = 5;\nint y = x++ + 1;\nSystem.out.println(x + \" \" + y);", run="6 6")
q(A, "CorrectModule", "Which import gives you today's date?",
  ["import java.util.Today;", "import java.date.Now;", "import java.time.Clock.today;",
   "import java.time.LocalDate;"], 3,
  "LocalDate.now() from java.time gives today's date.")

# ============================================================ Professional (8)
P = "Professional"
q(P, "MultipleChoice", "What does this code print?",
  ["B", "BCD", "BD", "ABCD"], 1,
  "Without break, a switch keeps running every case after the one that matched.",
  hint="Look for the word break. Is it there?",
  code="int day = 2;\nswitch (day) {\n    case 1: System.out.print(\"A\");\n    case 2: System.out.print(\"B\");\n"
       "    case 3: System.out.print(\"C\");\n    default: System.out.print(\"D\");\n}",
  run="BCD")
q(P, "CorrectDataStructure",
  "You need a queue where items are added at the back and removed from the front very often. Which is the most efficient choice?",
  ["ArrayList with remove(0)", "int[]", "ArrayDeque", "String"], 2,
  "ArrayDeque adds and removes at both ends quickly. ArrayList.remove(0) has to move every other item.",
  hint="Removing the first item of an ArrayList moves all the other items.")
q(P, "CorrectModule", "You want to sort an ArrayList of names. Which import gives you a ready-made sort?",
  ["import java.util.Sort;", "import java.lang.Sorter;", "import java.io.Order;", "import java.util.Collections;"], 3,
  "Collections.sort(list) sorts a list. The Collections class is in java.util.",
  hint="The class name is the plural of a word that means a group of things.")
q(P, "CorrectLoop", "You only need each value of an array, not its position. Which loop is the clearest?",
  ["for (int n : nums)", "for (n in nums)", "foreach (int n in nums)", "for (int n = nums)"], 0,
  "The enhanced for loop reads: for each int n in nums.",
  hint="Java uses a colon (:) for this kind of loop.")
q(P, "FindError", "The code should print the sum of 1 to 10 but prints 45. Which line fixes it?",
  ["int total = 1;", "total += i + 1;", "for (int i = 0; i < 10; i++)", "for (int i = 1; i <= 10; i++)"], 3,
  "i < 10 stops at 9. With i <= 10 the loop also adds 10, giving 55.",
  hint="Does the loop ever add the number 10?",
  code="int total = 0;\nfor (int i = 1; i < 10; i++) {\n    total += i;\n}\nSystem.out.println(total);", run="45")
q(P, "MultipleChoice", "What does this code print?",
  ["2.5", "2.0", "2", "An error"], 1,
  "5 / 2 is worked out with int values first and gives 2. Only then is it stored as the double 2.0.",
  hint="The division happens before the value is stored in d.",
  code="double d = 5 / 2;\nSystem.out.println(d);", run="2.0")
q(P, "FindError", "This code still crashes. What is wrong?",
  ["parseInt cannot be used in try", "It catches the wrong exception: parseInt(\"abc\") throws NumberFormatException",
   "n must be declared before try", "catch needs a semicolon"], 1,
  "Integer.parseInt(\"abc\") throws NumberFormatException, so catch (ArithmeticException e) never catches it.",
  hint="Which exception does parseInt throw for text that is not a number?",
  code="try {\n    int n = Integer.parseInt(\"abc\");\n} catch (ArithmeticException e) {\n"
       "    System.out.println(\"Not a number\");\n}",
  run="!NumberFormatException")
q(P, "CorrectDataStructure",
  "Names must stay in alphabetical order by themselves as you add them, with no duplicates. Which fits best?",
  ["HashSet<String>", "TreeSet<String>", "ArrayList<String>", "String[]"], 1,
  "A TreeSet keeps its items sorted and, like every set, keeps each one only once.",
  hint="One kind of set is built like a tree to keep its items in order.")

# ============================================================ Legend (5)
L = "Legend"
q(L, "MultipleChoice", "What does this code print?",
  ["21", "8", "13", "It never stops"], 2,
  "This is the Fibonacci sequence: 0, 1, 1, 2, 3, 5, 8, 13. f(7) is 13.",
  hint="Work it out from the bottom: f(0) = 0, f(1) = 1, f(2) = 1, f(3) = 2 ...",
  code="static int f(int n) {\n    if (n <= 1) return n;\n    return f(n - 1) + f(n - 2);\n}\n\n"
       "// in main:\nSystem.out.println(f(7));",
  run="13", statics="static int f(int n) {\n    if (n <= 1) return n;\n    return f(n - 1) + f(n - 2);\n}")
q(L, "MultipleChoice", "What does this code print?",
  ["true true", "false false", "false true", "true false"], 3,
  "Java keeps one shared Integer object for each value from -128 to 127. 128 is outside, so c and d are two objects.",
  hint="== compares objects, not numbers. Small Integer values are cached.",
  code="Integer a = 127, b = 127;\nInteger c = 128, d = 128;\nSystem.out.println((a == b) + \" \" + (c == d));",
  run="true false")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the most efficient?",
  ["PriorityQueue<Integer>", "An ArrayList sorted again after every add", "HashSet<Integer>", "Stack<Integer>"], 0,
  "A PriorityQueue is a heap: it adds an item and removes the smallest one in logarithmic time.",
  hint="Sorting the whole list every time is slow. One queue always keeps the smallest item at the front.")
q(L, "FindError", "This code should remove every even number, but it crashes. Which change fixes it?",
  ["Change Integer to int in the loop", "Make nums a LinkedList", "Use nums.delete(n) instead of remove",
   "Replace the loop with nums.removeIf(n -> n % 2 == 0);"], 3,
  "Changing a list inside a for-each loop over that same list throws ConcurrentModificationException. removeIf() removes safely.",
  hint="A for-each loop does not allow the list to change while it is walking through it.",
  code="var nums = new ArrayList<>(List.of(1, 2, 3, 4));\nfor (Integer n : nums) {\n"
       "    if (n % 2 == 0) nums.remove(n);\n}",
  run="!ConcurrentModificationException")
q(L, "MultipleChoice", "What does this code print?",
  ["1 1", "9 9", "9 1", "1 9"], 2,
  "Java passes a copy of each value. The copy of the array reference still points to the same array, "
  "but changing the copy of b does not change x.",
  hint="Which one did the method change: the array itself, or only its own copy of a number?",
  code="static void change(int[] a, int b) {\n    a[0] = 9;\n    b = 9;\n}\n\n// in main:\n"
       "int[] arr = {1};\nint x = 1;\nchange(arr, x);\nSystem.out.println(arr[0] + \" \" + x);",
  run="9 1", statics="static void change(int[] a, int b) {\n    a[0] = 9;\n    b = 9;\n}")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["3", "1", "0", "3.33"], 1,
  "% gives the remainder of a division: 10 divided by 3 is 3, with 1 left over.",
  code="System.out.println(10 % 3);", run="1")
q(B, "QuickQuestion", "Which data type stores a whole number such as 42?",
  ["String", "double", "int", "boolean"], 2,
  "int stores whole numbers. double is for numbers with a decimal part.")
q(B, "FindError", "Why does this code not compile?",
  ["Java is case-sensitive: Count is not the same as count", "count must be a String",
   "println cannot print a number", "5 must be written as 5.0"], 0,
  "The variable is called count. Count with a capital C was never created.",
  code="int count = 5;\nSystem.out.println(Count);", no_compile="cannot find symbol")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "5", "Eden"], 1,
  "length() gives the number of characters in the text: E, d, e, n.",
  code="String s = \"Eden\";\nSystem.out.println(s.length());", run="4")
q(B, "MultipleChoice", "What does this code print?",
  ["true", "false", "1", "An error"], 1,
  "&& is true only when both sides are true. 3 > 2 is true, but 2 > 5 is false.",
  code="System.out.println(3 > 2 && 2 > 5);", run="false")

q(A, "MultipleChoice", "What does this code print?",
  ["e", "H", "E", "L"], 2,
  "toUpperCase() gives \"HELLO\", and charAt(1) is the second character, because counting starts at 0.",
  code="String s = \"Hello\";\nSystem.out.println(s.toUpperCase().charAt(1));", run="E")
q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for (int i = 10; i > 0; i -= 2)", "for (int i = 10; i >= 0; i -= 2)",
   "for (int i = 2; i <= 10; i += 2)", "for (int i = 10; i > 2; i -= 2)"], 0,
  "It starts at 10, goes down by 2, and stops before 0. The second one also prints 0.")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 0", "It crashes with NullPointerException: name points to no object", "It prints null",
   "It crashes with ArrayIndexOutOfBoundsException"], 1,
  "name is null, so there is no String to ask for its length. Java throws NullPointerException.",
  code="String name = null;\nSystem.out.println(name.length());", run="!NullPointerException")
q(A, "CorrectDataStructure", "You need a list of names that grows as new players join. Which is the best choice?",
  ["String[] names = new String[3];", "ArrayList<String> names = new ArrayList<>();", "String names = \"\";",
   "char[] names = new char[3];"], 1,
  "An ArrayList grows by itself when you add an item. An array keeps the size it was created with.")
q(A, "MultipleChoice", "What does this code print?",
  ["3", "2", "12", "7"], 3,
  "The loop looks at every number and keeps the biggest one it has seen so far: 7.",
  code="int[] a = {3, 7, 2};\nint max = a[0];\nfor (int n : a) if (n > max) max = n;\nSystem.out.println(max);",
  run="7")

q(P, "MultipleChoice", "What does this code print?",
  ["abc!", "cba!", "!cba", "cba"], 1,
  "reverse() turns the builder itself around to \"cba\", and append() adds \"!\" at the end.",
  code="StringBuilder sb = new StringBuilder(\"abc\");\nsb.reverse();\nsb.append(\"!\");\nSystem.out.println(sb);",
  run="cba!", hint="Unlike a String, a StringBuilder changes itself.")
q(P, "CorrectModule", "You want to read what the user types on the keyboard. Which import do you need?",
  ["import java.util.Scanner;", "import java.io.Keyboard;", "import java.lang.Input;", "import java.util.Reader;"], 0,
  "A Scanner reads the user's input from System.in, one word, number or line at a time.",
  hint="The class reads the input piece by piece, like a scanner.")
q(P, "FindError", "This code should print 2147483648, but it prints -2147483648. Why?",
  ["An int cannot go above 2147483647, so the value wraps around to the smallest int",
   "println cannot show large numbers", "+ 1 must be written as ++", "The number must be in quotes"], 0,
  "2147483647 is the largest int. Adding 1 overflows to -2147483648. A long can hold the bigger value.",
  code="int big = 2147483647;\nbig = big + 1;\nSystem.out.println(big);", run="-2147483648",
  hint="What is the largest value an int can hold?")
q(P, "CorrectDataStructure", "You must count how many times each word appears in a text. Which structure fits best?",
  ["HashMap<String, Integer>", "ArrayList<String>", "HashSet<String>", "String[]"], 0,
  "A HashMap links each word (the key) to its count (the value) and finds it quickly.",
  hint="Each word must be linked to a number.")
q(P, "MultipleChoice", "What does this code print?",
  ["int int", "double double", "int double", "double int"], 2,
  "Java chooses the method whose parameter type matches: 5 is an int and 5.0 is a double.",
  code="static String kind(int x) { return \"int\"; }\nstatic String kind(double x) { return \"double\"; }\n\n"
       "// in main:\nSystem.out.println(kind(5) + \" \" + kind(5.0));",
  run="int double",
  statics="static String kind(int x) { return \"int\"; }\nstatic String kind(double x) { return \"double\"; }",
  hint="Two methods have the same name. Look at the type of each value passed in.")

q(L, "MultipleChoice", "What does this code print?",
  ["CODE", "code", "Code", "An error"], 1,
  "A String can never change. toUpperCase() returns a new String, but the result is not stored, so s is still \"code\".",
  code="String s = \"code\";\ns.toUpperCase();\nSystem.out.println(s);", run="code",
  hint="Where is the result of toUpperCase() kept?")
q(L, "MultipleChoice", "What does this code print?",
  ["67", "A2", "C", "B"], 2,
  "A char is stored as a number. 'A' is 65, adding 2 gives 67, and += keeps it a char: 'C'.",
  code="char c = 'A';\nc += 2;\nSystem.out.println(c);", run="C",
  hint="A char is a number underneath, but it is still printed as a character.")
q(L, "FindError", "Why does this code not compile?",
  ["Generics need a class type: write List<Integer>", "ArrayList must be written as Arraylist",
   "The list needs a size", "List cannot be used with new ArrayList"], 0,
  "Generic types such as List only work with classes. int is a primitive type; its class is Integer.",
  code="List<int> nums = new ArrayList<>();\nnums.add(5);", no_compile="unexpected type",
  hint="Can a generic type use a primitive type such as int?")
q(L, "CorrectDataStructure",
  "You must keep the 3 files used most recently: a file used again becomes the newest, and the oldest is dropped. Which class is built for this?",
  ["LinkedHashMap with access order", "TreeMap", "HashSet", "PriorityQueue"], 0,
  "A LinkedHashMap made with accessOrder = true moves an entry to the end when it is used, "
  "and removeEldestEntry() can drop the oldest one.",
  hint="One kind of map can keep its keys in the order they were last used.")
q(L, "MultipleChoice", "What does this code print?",
  ["3", "5", "12", "4"], 1,
  "++count adds 1 before the value is returned, so a is 1, b is 2, and count is 2: 1 + 2 + 2 = 5.",
  code="static int count = 0;\nstatic int next() { return ++count; }\n\n"
       "// in main:\nint a = next();\nint b = next();\nSystem.out.println(a + b + count);",
  run="5", statics="static int count = 0;\nstatic int next() { return ++count; }",
  hint="++count changes count first, then gives its new value.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "import java.util.ArrayLists;",
        "",
        "public class Cipher {",
        "    public static void main(String[] args) {",
        "        int[] cipher = {72, 79, 80, 69};",
        "        ArrayList<char> chars = new ArrayList<>();",
        "        for (int i = 0; i <= cipher.length; i++) {",
        "            chars.add((char) cipher[i]);",
        "        }",
        "        String word = \"\";",
        "        for (char c : chars) word += c;",
        "        int code = Math.pow(2, 10);",
        "        System.out.println(word + \"-\" + code);",
        "    }",
        "}",
    ],
    "errors": [
        {"line": 1,
         "hint": "Look closely at the class name in the import.",
         "fixChoices": ["import java.util.ArrayList;", "import java.lang.ArrayList;",
                        "import java.list.ArrayList;", "include java.util.ArrayList;"],
         "correctFixIndex": 0,
         "explanation": "Wrong module: the class is ArrayList and it lives in java.util."},
        {"line": 6,
         "hint": "A list cannot hold a basic type like char. Which class wraps a char?",
         "fixChoices": ["        char[] chars = new ArrayList<>();",
                        "        ArrayList<String> chars = new ArrayList<>();",
                        "        ArrayList<Character> chars = new ArrayList<>();",
                        "        ArrayList chars<char> = new ArrayList<>();"],
         "correctFixIndex": 2,
         "explanation": "Wrong data structure: a list cannot hold the basic type char. It needs the class Character."},
        {"line": 7,
         "hint": "An array of 4 items has the indexes 0 to 3. Does this loop stop in time?",
         "fixChoices": ["        for (int i = 1; i <= cipher.length; i++) {",
                        "        for (int i = 0; i < cipher.length - 1; i++) {",
                        "        for (int i = 0; i <= cipher.length - 2; i++) {",
                        "        for (int i = 0; i < cipher.length; i++) {"],
         "correctFixIndex": 3,
         "explanation": "Wrong loop: the last index is length - 1, so the loop must stop while i < cipher.length."},
        {"line": 12,
         "hint": "Math.pow() gives back a double, but code is an int.",
         "fixChoices": ["        int code = (int) Math.pow(2, 10);", "        int code = Math.pow(2, 10.0);",
                        "        int code = Math.pow((int) 2, 10);", "        String code = Math.pow(2, 10);"],
         "correctFixIndex": 0,
         "explanation": "Math.pow() gives a double. It must be turned into an int with (int) before it is stored."},
    ],
    "passcode": "HOPE-1024",
}

# ============================================================ checks
problems = []


def problem(msg):
    problems.append(msg)
    print("  FAIL  " + msg)


def java_class(name, body, statics):
    imports = "import java.util.*;\n"
    indented = "\n".join("        " + l for l in body.splitlines())
    st = "\n".join("    " + l for l in statics.splitlines())
    return f"{imports}public class {name} {{\n{st}\n    public static void main(String[] args) {{\n{indented}\n    }}\n}}\n"


def run_java(workdir, name, source):
    path = os.path.join(workdir, name + ".java")
    with open(path, "w", encoding="utf-8") as f:
        f.write(source)
    c = subprocess.run(["javac", "-d", workdir, path], capture_output=True, text=True)
    if c.returncode != 0:
        return False, c.stderr
    r = subprocess.run(["java", "-cp", workdir, name], capture_output=True, text=True, timeout=20)
    return True, (r.stdout.strip(), r.stderr)


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    counts = {B: 12, A: 10, P: 8, L: 5}   # asked in one play; each level has 5 more, so every play gets a different mix
    for d, n in counts.items():
        got = sum(1 for x in Q if x["difficulty"] == d)
        if got != n + 5:
            problem(f"{d} has {got} questions, needs {n + 5} ({n} per play + 5 for the mix)")

    work = tempfile.mkdtemp(prefix="eden_java_")
    try:
        for i, x in enumerate(Q, 1):
            x["id"] = i
            tag = f"Q{i}"
            if len(set(x["choices"])) != 4:
                problem(f"{tag}: needs 4 different choices")
            if any(len(c) > 80 for c in x["choices"]):
                problem(f"{tag}: an answer is longer than 80 characters (too long for its button)")
            if x["difficulty"] in (P, L) and not x["hint"]:
                problem(f"{tag}: needs a hint")
            lines = x["code"].splitlines()
            if len(lines) > MAX_CODE_LINES or any(len(l) > MAX_CODE_COLS for l in lines):
                problem(f"{tag}: code is too big for the code box")

            if x["_no_compile"]:
                statics = x["code"] if x["_statics"] == "__CODE__" else x["_statics"]
                body = "" if x["_statics"] == "__CODE__" else x["code"]
                ok, out = run_java(work, tag, java_class(tag, body, statics))
                if ok or x["_no_compile"] not in out:
                    problem(f"{tag}: expected the compile error '{x['_no_compile']}'")
                else:
                    print(f"  ok    {tag}: does not compile ({x['_no_compile']})")
            elif x["_run"] is not None:
                body = x["code"].split("// in main:\n")[-1] if x["_statics"] else x["code"]
                ok, out = run_java(work, tag, java_class(tag, body, x["_statics"]))
                if not ok:
                    problem(f"{tag}: does not compile:\n{out}")
                    continue
                stdout, stderr = out
                want = x["_run"]
                if want.startswith("!"):
                    if want[1:] in stderr:
                        print(f"  ok    {tag}: throws {want[1:]}")
                    else:
                        problem(f"{tag}: expected {want[1:]}, got stdout={stdout!r} stderr={stderr[:200]!r}")
                elif stdout != want:
                    problem(f"{tag}: prints {stdout!r}, expected {want!r}")
                elif stdout not in x["choices"][x["correctIndex"]] and x["type"] == "MultipleChoice":
                    problem(f"{tag}: output {stdout!r} is not the marked answer {x['choices'][x['correctIndex']]!r}")
                else:
                    print(f"  ok    {tag}: prints {stdout!r}")

        # ---- final program
        f = FINAL
        if len(f["lines"]) > 16 or any(len(l) > MAX_FINAL_COLS for l in f["lines"]):
            problem("final program is too big for the screen")
        for e in f["errors"]:
            if any(len(c) > MAX_FINAL_COLS for c in e["fixChoices"]):
                problem(f"final line {e['line']}: a fix is too long for the screen")
        src = "\n".join(f["lines"])
        ok, out = run_java(work, "Cipher", src)
        if ok:
            problem("the broken final program compiles, it should not")
        fixed = list(f["lines"])
        for e in f["errors"]:
            fixed[e["line"] - 1] = e["fixChoices"][e["correctFixIndex"]]
        ok, out = run_java(work, "Cipher", "\n".join(fixed))
        if not ok or out[0] != f["passcode"]:
            problem(f"the fixed final program should print {f['passcode']}, got {out}")
        else:
            print(f"  ok    fixed final program prints {out[0]}")
        # every single wrong fix must leave the program broken or wrong
        for e in f["errors"]:
            for k, choice in enumerate(e["fixChoices"]):
                if k == e["correctFixIndex"]:
                    continue
                attempt = list(fixed)
                attempt[e["line"] - 1] = choice
                ok, out = run_java(work, "Cipher", "\n".join(attempt))
                if ok and out[0] == f["passcode"]:
                    problem(f"final line {e['line']}: wrong fix {choice.strip()!r} also prints the passcode")
        if not problems:
            print("  ok    every wrong fix in the final program fails")
    finally:
        shutil.rmtree(work, ignore_errors=True)

    out = {"language": "Java",
           "questions": [{k: x[k] for k in ("id", "difficulty", "type", "text", "code", "choices",
                                             "correctIndex", "hint", "explanation")} for x in Q],
           "finalChallenge": FINAL}
    if problems:
        print(f"{len(problems)} PROBLEM(S): java.json was not written")
        return 1
    dest = os.path.join(root, "Assets", "Resources", "Questions", "java.json")
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("ALL JAVA CHECKS PASSED, wrote " + os.path.relpath(dest, root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
