"""
C# question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/csharp.json after proving every code answer with the real
C# compiler (see common.py for the list of checks).

Run from the TheLastCipherOfEden folder (needs Python 3 and the .NET SDK):
    python Tools/QuestionCheck/csharp_questions.py
"""
import glob
import json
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
q(B, "QuickQuestion", "Which statement shows a line of text on the screen?",
  ["Console.WriteLine(\"Hi\");", "System.out.println(\"Hi\");", "print(\"Hi\");", "echo \"Hi\";"], 0,
  "Console.WriteLine() prints the text and then moves to a new line.")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "0", "1", "3.33"], 2,
  "% gives the remainder of a division: 10 divided by 3 is 3, remainder 1.",
  code="Console.WriteLine(10 % 3);", run="1")
q(B, "QuickQuestion", "Which keyword lets the compiler choose the type of a variable for you?",
  ["let", "dim", "auto", "var"], 3,
  "var x = 5; makes x an int, because 5 is an int.")
q(B, "MultipleChoice", "You write the number 3.14 with no letter after it. Which type does C# give it?",
  ["int", "double", "float", "string"], 1,
  "A number with a decimal point is a double. A float needs an f at the end, like 3.14f.")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for (int i = 0; i < 5; i++)", "for (int i = 1; i < 5; i++)",
   "for (int i = 0; i <= 5; i++)", "for (int i = 0; i < 4; i++)"], 0,
  "It starts at 0 and keeps going while i is less than 5, so it stops after 4.")
q(B, "FindError", "This code does not compile. What is the error?",
  ["x must be called X", "Console must be written as console",
   "\"10\" is text (string), and text cannot be stored in an int", "int cannot hold the number 10"], 2,
  "Quotes make \"10\" a string. Write int x = 10; without quotes.",
  code="int x = \"10\";\nConsole.WriteLine(x);", no_compile="CS0029")
q(B, "MultipleChoice", "What does this code print?",
  ["Age: {age + 1}", "Age: 201", "Age: age + 1", "Age: 21"], 3,
  "The $ before the quotes lets you put code inside { }. age + 1 is worked out first, giving 21.",
  code="int age = 20;\nConsole.WriteLine($\"Age: {age + 1}\");", run="Age: 21")
q(B, "QuickQuestion", "Which word means that a method gives nothing back?",
  ["null", "void", "empty", "none"], 1,
  "A method declared as void does its job and does not return a value.")
q(B, "CorrectDataStructure",
  "You do not know how many names you will have, and you want to add more names later. Which fits best?",
  ["string[] names = new string[3];", "string names = \"\";", "List<string> names = new List<string>();",
   "char names;"], 2,
  "A List can grow: names.Add(\"Mia\") adds one more name at any time. An array has a fixed size.")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "3.5", "4", "3.0"], 0,
  "Dividing two int values gives an int. The part after the decimal point is dropped.",
  code="Console.WriteLine(7 / 2);", run="3")
q(B, "FindError", "Why does this code not compile?",
  ["string must be written as String", "Text must be in double quotes: \"Eden\"",
   "name is a reserved word", "A string cannot hold a name"], 1,
  "Single quotes are only for one character (char). Text (string) needs double quotes.",
  code="string name = 'Eden';\nConsole.WriteLine(name);", no_compile="CS1012")
q(B, "MultipleChoice", "What does this code print?",
  ["10", "5", "7", "13"], 2,
  "a *= 2 makes a 10. Then a -= 3 makes it 7.",
  code="int a = 5;\na *= 2;\na -= 3;\nConsole.WriteLine(a);", run="7")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "Which using line lets you write List<string> without its full name?",
  ["using System.List;", "using System.Collections.Generic;", "using System.Text;", "using List;"], 1,
  "List<T>, Dictionary<K, V> and HashSet<T> are all in System.Collections.Generic.")
q(A, "CorrectModule", "The Random class makes random numbers, like a dice. Which namespace is it in?",
  ["System", "System.Math", "System.Dice", "System.IO"], 0,
  "Random is in the System namespace, so using System; is enough: new Random().Next(1, 7)")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 3", "It prints 0", "It prints the whole array",
   "It crashes: index 3 does not exist, the last index is 2"], 3,
  "An array of 3 items has the indexes 0, 1 and 2. nums[3] throws IndexOutOfRangeException.",
  code="int[] nums = {1, 2, 3};\nConsole.WriteLine(nums[3]);", run="!IndexOutOfRangeException")
q(A, "CorrectDataStructure", "You want to store visitor names with no duplicates. Which data structure fits best?",
  ["List<string>", "HashSet<string>", "string[]", "Queue<string>"], 1,
  "A HashSet ignores a value that is already inside it, so every name is kept only once.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which data structure fits best?",
  ["List<string>", "int[]", "Dictionary<string, string>", "HashSet<string>"], 2,
  "A Dictionary stores key and value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop", "You want to visit every name in a List<string>, and you do not need the position. Which loop is the clearest?",
  ["foreach (string n in names)", "for (string n : names)", "foreach (names as n)", "while (names)"], 0,
  "foreach reads: for each string n in names. C# uses the word in.")
q(A, "MultipleChoice", "What does this code print?",
  ["False", "An error", "hi", "True"], 3,
  "In C#, == on two strings compares the text, so two strings with the same letters are equal.",
  code="string a = \"hi\";\nstring b = new string(new[] { 'h', 'i' });\nConsole.WriteLine(a == b);",
  run="True")
q(A, "FindError", "This method does not compile. Why?",
  ["int cannot be added", "static is not allowed here",
   "The return is missing: it must return sum", "sum must be declared outside the method"], 2,
  "A method declared to give back an int must end with return, for example: return sum;",
  code="static int Add(int a, int b)\n{\n    int sum = a + b;\n}", no_compile="CS0161", whole=True)
q(A, "MultipleChoice", "What does this code print?",
  ["15", "3345", "12345", "339"], 1,
  "C# works from left to right: 1 + 2 = 3, then 3 + \"3\" is the text \"33\", then \"334\", then \"3345\".",
  code="Console.WriteLine(1 + 2 + \"3\" + 4 + 5);", run="3345")
q(A, "CorrectModule", "Which using line gives arrays and lists methods like .Where() and .Sum()?",
  ["using System.Linq;", "using System.Query;", "using System.Math;", "using System.Array;"], 0,
  "LINQ (Language Integrated Query) is in System.Linq. It adds methods such as Where, Select and Sum.")

# ============================================================ Professional (8)
q(P, "MultipleChoice", "What does this code print?",
  ["10", "11", "12", "13"], 2,
  "x++ gives 5, then x is 6. ++x makes x 7 first and gives 7. So y = 5 + 7 = 12.",
  hint="x++ gives the value before adding 1. ++x adds 1 first and then gives the value.",
  code="int x = 5;\nint y = x++ + ++x;\nConsole.WriteLine(y);", run="12")
q(P, "CorrectDataStructure",
  "You need a queue where items are added at the back and removed from the front very often. Which is the most efficient choice?",
  ["List<int> with RemoveAt(0)", "Queue<int>", "int[]", "string"], 1,
  "Queue<T> adds with Enqueue and removes with Dequeue quickly. List.RemoveAt(0) has to move every other item.",
  hint="Removing the first item of a List moves all the other items.")
q(P, "CorrectModule",
  "You must join thousands of small pieces of text in a loop. Which using line gives you the fast tool for this?",
  ["using System.IO;", "using System.Collections;", "using System.Text;", "using System.String;"], 2,
  "StringBuilder in System.Text changes one buffer. Joining strings with + builds a new string every time.",
  hint="The tool is called StringBuilder.")
q(P, "CorrectLoop", "You must double every number inside the array nums. Which loop works?",
  ["foreach (int n in nums) n *= 2;", "foreach (var n in nums) nums[n] *= 2;",
   "while (nums) nums *= 2;", "for (int i = 0; i < nums.Length; i++) nums[i] *= 2;"], 3,
  "The variable of a foreach loop is read-only, so it cannot change the array. A for loop changes nums[i] directly.",
  hint="Can you change the loop variable of a foreach loop?")
q(P, "FindError", "The average of 3 and 4 should be 3.5, but this code prints 3. Which line fixes it?",
  ["double avg = (s[0] + s[1]) / 2.0;", "int avg = (s[0] + s[1]) / 2;",
   "double avg = (double)((s[0] + s[1]) / 2);", "float avg = (s[0] + s[1]) / 2;"], 0,
  "7 / 2 with two int values gives 3. Dividing by 2.0 makes it a double division, giving 3.5.",
  hint="The division happens before the value is stored in avg.",
  code="int[] s = {3, 4};\ndouble avg = (s[0] + s[1]) / 2;\nConsole.WriteLine(avg);", run="3")
q(P, "MultipleChoice", "What does this code print?",
  ["-1", "0", "An error", "null"], 0,
  "s?.Length gives null when s is null, instead of crashing. ?? then uses the value on its right: -1.",
  hint="?. stops when the left side is null. ?? gives a backup value for null.",
  code="string s = null;\nConsole.WriteLine(s?.Length ?? -1);", run="-1")
q(P, "FindError", "This code still crashes. What is wrong?",
  ["int.Parse cannot be used in try", "n must be declared before try",
   "catch needs a semicolon", "It catches the wrong exception: int.Parse(\"abc\") throws FormatException"], 3,
  "int.Parse(\"abc\") throws FormatException, so catch (OverflowException) never catches it.",
  hint="Which exception does int.Parse throw for text that is not a number?",
  code="try\n{\n    int n = int.Parse(\"abc\");\n}\ncatch (OverflowException)\n{\n"
       "    Console.WriteLine(\"Not a number\");\n}",
  run="!FormatException")
q(P, "CorrectDataStructure",
  "Names must stay in alphabetical order by themselves as you add them, with no duplicates. Which fits best?",
  ["HashSet<string>", "List<string>", "SortedSet<string>", "string[]"], 2,
  "A SortedSet keeps its items in order and, like every set, keeps each one only once.",
  hint="One kind of set has \"sorted\" in its name.")

# ============================================================ Legend (5)
q(L, "MultipleChoice", "What does this code print?",
  ["012", "333", "222", "An error"], 1,
  "All three lambdas share the one variable i of the for loop. They run after the loop has ended, when i is 3.",
  hint="The lambdas do not save the value of i. They read i later, when they run.",
  code="var actions = new List<Action>();\nfor (int i = 0; i < 3; i++)\n"
       "    actions.Add(() => Console.Write(i));\nforeach (var a in actions) a();",
  run="333")
q(L, "MultipleChoice", "What does this code print?",
  ["5", "0", "An error", "1"], 3,
  "A struct is a value type: b = a copies the whole value. Changing b does not change a.",
  hint="P is a struct, not a class. What does b = a copy?",
  code="struct P { public int X; }\n\n// in main:\nP a = new P { X = 1 };\nP b = a;\nb.X = 5;\n"
       "Console.WriteLine(a.X);",
  run="1", statics="struct P { public int X; }")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the most efficient?",
  ["A List sorted again after every add", "Stack<string>", "PriorityQueue<string, int>", "HashSet<string>"], 2,
  "A PriorityQueue is a heap: it adds an item and removes the smallest one in logarithmic time.",
  hint="Sorting the whole list every time is slow. One queue always keeps the smallest item at the front.")
q(L, "FindError", "This code should remove every even number, but it crashes. Which change fixes it?",
  ["Replace the loop with nums.RemoveAll(n => n % 2 == 0);", "Change int to var in the loop",
   "Make nums an array", "Use nums.Delete(n) instead of Remove"], 0,
  "Changing a list inside a foreach loop over that same list throws InvalidOperationException. RemoveAll() removes safely.",
  hint="A foreach loop does not allow the list to change while it is walking through it.",
  code="var nums = new List<int> { 1, 2, 3, 4 };\nforeach (int n in nums)\n{\n"
       "    if (n % 2 == 0) nums.Remove(n);\n}",
  run="!InvalidOperationException")
q(L, "MultipleChoice", "What does this code print?",
  ["2", "4", "An error", "3"], 3,
  "Where() does not run straight away. It runs when Count() asks for the items, and by then 4 is in the list too.",
  hint="A LINQ query is worked out when you use its result, not when you write it.",
  code="var nums = new List<int> { 1, 2, 3 };\nvar big = nums.Where(n => n > 1);\nnums.Add(4);\n"
       "Console.WriteLine(big.Count());",
  run="3")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "5", "Eden"], 1,
  "Length gives the number of characters in the text: E, d, e, n.",
  code="Console.WriteLine(\"Eden\".Length);", run="4")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in C#?",
  ["#", "--", "//", "<!--"], 2,
  "Everything after // on a line is a comment.")
q(B, "FindError", "Why does this code not compile?",
  ["C# is case-sensitive: Count is not the same as count", "count must be a string",
   "WriteLine cannot print a number", "5 must be written as 5.0"], 0,
  "The variable is called count. Count with a capital C was never created.",
  code="int count = 5;\nConsole.WriteLine(Count);", no_compile="CS0103")
q(B, "MultipleChoice", "What does this code print?",
  ["True", "False", "1", "An error"], 1,
  "&& is true only when both sides are true. 3 > 2 is true, but 2 > 5 is false.",
  code="Console.WriteLine(3 > 2 && 2 > 5);", run="False")
q(B, "CorrectDataStructure",
  "You need to keep exactly 7 daily temperatures and read them by position. Which line creates the right structure?",
  ["int[] temps = new int[7];", "int temps = new int(7);", "string temps = \"7\";", "bool[] temps = 7;"], 0,
  "int[] is an array of whole numbers, and new int[7] makes room for 7 of them.")

q(A, "MultipleChoice", "What does this code print?",
  ["e", "H", "E", "L"], 2,
  "ToUpper() gives \"HELLO\", and [1] is the second character, because counting starts at 0.",
  code="string s = \"Hello\";\nConsole.WriteLine(s.ToUpper()[1]);", run="E")
q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for (int i = 10; i > 0; i -= 2)", "for (int i = 10; i >= 0; i -= 2)",
   "for (int i = 2; i <= 10; i += 2)", "for (int i = 10; i > 2; i -= 2)"], 0,
  "It starts at 10, goes down by 2, and stops before 0. The second one also prints 0.")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 0", "It crashes with NullReferenceException: name points to no object", "It prints an empty line",
   "It crashes with IndexOutOfRangeException"], 1,
  "name is null, so there is no string to ask for its length. C# throws NullReferenceException.",
  code="string name = null;\nConsole.WriteLine(name.Length);", run="!NullReferenceException")
q(A, "CorrectModule", "Which using line gives you File.ReadAllText() to read a whole text file?",
  ["using System.IO;", "using System.Text;", "using System.Files;", "using System.Linq;"], 0,
  "The File class, with ReadAllText() and WriteAllText(), is in the System.IO namespace.")
q(A, "MultipleChoice", "What does this code print?",
  ["10", "9", "12", "7"], 1,
  "With System.Linq, Max() is 7 and Min() is 2: 7 + 2 = 9.",
  code="int[] a = { 3, 7, 2 };\nConsole.WriteLine(a.Max() + a.Min());", run="9")

q(P, "MultipleChoice", "What does this code print?",
  ["abcd", "cabd", "abdc", "cab"], 1,
  "Insert(0, \"c\") puts \"c\" at the very start, and Append(\"d\") adds \"d\" at the end.",
  code="var sb = new StringBuilder(\"ab\");\nsb.Insert(0, \"c\");\nsb.Append(\"d\");\nConsole.WriteLine(sb);",
  run="cabd", hint="Position 0 is the very start of the text.")
q(P, "FindError", "This code should print 2147483648, but it prints -2147483648. Why?",
  ["An int cannot go above 2147483647, so the value wraps around to the smallest int",
   "WriteLine cannot show large numbers", "+ 1 must be written as ++", "int.MaxValue cannot be changed"], 0,
  "int.MaxValue is 2147483647. Adding 1 overflows to -2147483648. A long can hold the bigger value.",
  code="int big = int.MaxValue;\nbig = big + 1;\nConsole.WriteLine(big);", run="-2147483648",
  hint="What is the largest value an int can hold?")
q(P, "CorrectDataStructure", "You must count how many times each word appears in a text. Which structure fits best?",
  ["Dictionary<string, int>", "List<string>", "HashSet<string>", "string[]"], 0,
  "A Dictionary links each word (the key) to its count (the value) and finds it quickly.",
  hint="Each word must be linked to a number.")
q(P, "MultipleChoice", "What does this code print?",
  ["int int", "double double", "int double", "double int"], 2,
  "C# chooses the method whose parameter type matches: 5 is an int and 5.0 is a double.",
  code="static string Kind(int x) => \"int\";\nstatic string Kind(double x) => \"double\";\n\n"
       "// in main:\nConsole.WriteLine(Kind(5) + \" \" + Kind(5.0));",
  run="int double",
  statics="static string Kind(int x) => \"int\";\nstatic string Kind(double x) => \"double\";",
  hint="Two methods have the same name. Look at the type of each value passed in.")
q(P, "MultipleChoice", "What does this code print?",
  ["10,30,50", "20,40,60", "2,4,6", "60"], 1,
  "Where() keeps the even numbers 2, 4 and 6, and Select() multiplies each of them by 10.",
  code="var nums = new[] { 1, 2, 3, 4, 5, 6 };\nvar evens = nums.Where(n => n % 2 == 0)\n"
       "                .Select(n => n * 10);\nConsole.WriteLine(string.Join(\",\", evens));",
  run="20,40,60", hint="Where() keeps some of the items; Select() changes each item that was kept.")

q(L, "MultipleChoice", "What does this code print?",
  ["CODE", "code", "Code", "An error"], 1,
  "A string can never change. ToUpper() returns a new string, but the result is not stored, so s is still \"code\".",
  code="string s = \"code\";\ns.ToUpper();\nConsole.WriteLine(s);", run="code",
  hint="Where is the result of ToUpper() kept?")
q(L, "MultipleChoice", "What does this code print?",
  ["6 6", "3 3", "6 3", "3 6"], 2,
  "ref passes the variable a itself, so Twice() changes it to 6. Copy() only gets a copy of b, so b stays 3.",
  code="static void Twice(ref int n) { n *= 2; }\nstatic void Copy(int n) { n *= 2; }\n\n// in main:\n"
       "int a = 3, b = 3;\nTwice(ref a);\nCopy(b);\nConsole.WriteLine($\"{a} {b}\");",
  run="6 3", statics="static void Twice(ref int n) { n *= 2; }\nstatic void Copy(int n) { n *= 2; }",
  hint="Which method received the variable itself, and which one received only a copy of its value?")
q(L, "MultipleChoice", "What does this code print?",
  ["small small", "medium small", "large small", "small medium"], 1,
  "The arms of a switch expression are checked from the top. 10 is not less than 10, so it is \"medium\"; 5 is \"small\".",
  code="static string Size(int n) => n switch\n{\n    < 10 => \"small\",\n    < 100 => \"medium\",\n"
       "    _ => \"large\"\n};\n\n// in main:\nConsole.WriteLine(Size(10) + \" \" + Size(5));",
  run="medium small",
  statics="static string Size(int n) => n switch\n{\n    < 10 => \"small\",\n    < 100 => \"medium\",\n"
          "    _ => \"large\"\n};",
  hint="Is 10 less than 10?")
q(L, "CorrectDataStructure",
  "You must find a value by its key quickly and also list all the keys in sorted order. Which class does both?",
  ["SortedDictionary<string, int>", "Dictionary<string, int>", "List<string>", "Stack<string>"], 0,
  "A SortedDictionary finds a value by its key and always keeps its keys in sorted order.",
  hint="One kind of dictionary keeps its keys in order by itself.")
q(L, "FindError", "Why does this code not compile?",
  ["list[0] gives back a copy of the struct, so changing that copy is not allowed", "P must have a constructor",
   "A List cannot hold a struct", "X must be static"], 0,
  "A struct is copied when it is read from the list, so C# refuses to change the copy. "
  "Read it into a variable, change it, and store it back.",
  code="struct P { public int X; }\n\n// in main:\nvar list = new List<P> { new P() };\nlist[0].X = 5;",
  statics="struct P { public int X; }", no_compile="CS1612",
  hint="Is a struct passed around as itself or as a copy?")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "using System;",
        "using System.Collection.Generic;",
        "",
        "class Cipher",
        "{",
        "    static void Main()",
        "    {",
        "        int[] cipher = {72, 79, 80, 69};",
        "        List<char> chars = new char[4];",
        "        for (int i = 1; i <= cipher.Length; i++)",
        "            chars.Add((char)cipher[i]);",
        "        string word = string.Concat(chars);",
        "        int code = Math.Pow(6, 4);",
        "        Console.WriteLine(word + \"-\" + code);",
        "    }",
        "}",
    ],
    "errors": [
        {"line": 2,
         "hint": "Check the spelling of the namespace, word by word.",
         "fixChoices": ["using System.Collections.Generics;", "using System.Collections.Generic;",
                        "using System.List;", "import System.Collections.Generic;"],
         "correctFixIndex": 1,
         "explanation": "Wrong namespace: List<T> lives in System.Collections.Generic."},
        {"line": 9,
         "hint": "chars.Add() is used below. Can a plain array grow with Add()?",
         "fixChoices": ["        char chars = new List<char>();", "        List chars = new List<char>();",
                        "        char[] chars = new List<char>();", "        List<char> chars = new List<char>();"],
         "correctFixIndex": 3,
         "explanation": "Wrong data structure: chars must be a List<char> so that Add() can grow it."},
        {"line": 10,
         "hint": "Indexes start at 0 and end at Length - 1. Check where this loop starts and stops.",
         "fixChoices": ["        for (int i = 0; i < cipher.Length; i++)",
                        "        for (int i = 0; i <= cipher.Length; i++)",
                        "        for (int i = 1; i < cipher.Length; i++)",
                        "        for (int i = 0; i < 3; i++)"],
         "correctFixIndex": 0,
         "explanation": "Wrong loop: indexes start at 0, and the last one is Length - 1."},
        {"line": 13,
         "hint": "Math.Pow() gives back a double, but code is an int.",
         "fixChoices": ["        int code = Math.Pow(6, 4.0);", "        string code = Math.Pow(6, 4);",
                        "        int code = (int)Math.Pow(6, 4);", "        int code = Math.Pow((int)6, 4);"],
         "correctFixIndex": 2,
         "explanation": "Math.Pow() gives a double. It must be turned into an int with (int) before it is stored."},
    ],
    "passcode": "HOPE-1296",
}


# ============================================================ how to compile and run C#
class CSharp(Runner):
    def __init__(self):
        dotnet = os.path.dirname(shutil.which("dotnet") or r"C:\Program Files\dotnet\dotnet.exe")
        csc = sorted(glob.glob(os.path.join(dotnet, "sdk", "*", "Roslyn", "bincore", "csc.dll")))
        refs = sorted(glob.glob(os.path.join(dotnet, "packs", "Microsoft.NETCore.App.Ref", "*")))
        if not csc or not refs:
            sys.exit("The .NET SDK (with csc.dll and the reference packs) was not found.")
        self.csc = csc[-1]
        self.version = os.path.basename(refs[-1])
        ref_dir = glob.glob(os.path.join(refs[-1], "ref", "net*"))[0]
        self.refs = ["-r:" + p for p in glob.glob(os.path.join(ref_dir, "*.dll"))]
        self.tfm = os.path.basename(ref_dir)

    def wrap(self, name, body, statics):
        st = "\n".join("    " + l for l in statics.splitlines())
        bd = "\n".join("        " + l for l in body.splitlines())
        return ("using System;\nusing System.Collections.Generic;\nusing System.Linq;\nusing System.Text;\n\n"
                f"class {name}\n{{\n{st}\n    static void Main()\n    {{\n{bd}\n    }}\n}}\n")

    def compile_run(self, workdir, name, source):
        d = os.path.join(workdir, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        src = os.path.join(d, name + ".cs")
        with open(src, "w", encoding="utf-8") as f:
            f.write(source)
        out = os.path.join(d, name + ".dll")
        c = subprocess.run(["dotnet", self.csc, "-nologo", "-langversion:latest", "-nostdlib", "-noconfig",
                            "-out:" + out, src] + self.refs, capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stdout + c.stderr, "", ""
        with open(os.path.join(d, name + ".runtimeconfig.json"), "w") as f:
            json.dump({"runtimeOptions": {"tfm": self.tfm, "framework": {
                "name": "Microsoft.NETCore.App", "version": self.version}}}, f)
        r = subprocess.run(["dotnet", out], capture_output=True, text=True, timeout=30)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("CSharp", "csharp", Q, FINAL, CSharp()))
