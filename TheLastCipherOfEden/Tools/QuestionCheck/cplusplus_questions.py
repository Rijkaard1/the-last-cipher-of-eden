"""
C++ question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/cplusplus.json after proving every code answer with the real
C++ compiler (g++, C++20) (see common.py for the list of checks).

Run from the TheLastCipherOfEden folder (needs Python 3 and g++):
    python Tools/QuestionCheck/cplusplus_questions.py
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
q(B, "QuickQuestion", "Which line shows the text Hi on the screen?",
  ["print(\"Hi\");", "std::cout << \"Hi\";", "std::cin >> \"Hi\";", "Console.WriteLine(\"Hi\");"], 1,
  "std::cout is the output stream. << sends the text into it.")
q(B, "MultipleChoice", "What does this code print?",
  ["24", "16", "4", "0"], 2,
  "Multiplication comes before subtraction: 2 * 3 = 6, then 10 - 6 = 4.",
  code="std::cout << 10 - 2 * 3;", run="4")
q(B, "QuickQuestion", "Where does every C++ program start running?",
  ["int main()", "void start()", "public static void main()", "def main():"], 0,
  "The program starts at the first line inside int main().")
q(B, "MultipleChoice", "Which type stores one single character, like 'A'?",
  ["string", "int", "bool", "char"], 3,
  "A char holds one character, written in single quotes: char c = 'A';")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for (int i = 1; i < 5; i++)", "for (int i = 0; i <= 5; i++)",
   "for (int i = 0; i < 4; i++)", "for (int i = 0; i < 5; i++)"], 3,
  "It starts at 0 and keeps going while i is less than 5, so it stops after 4.")
q(B, "FindError", "This code does not compile. What is the error?",
  ["The semicolon (;) is missing after int x = 10", "x must be a string",
   "std::cout must be written as cout()", "int must be written as Int"], 0,
  "Every statement in C++ ends with a semicolon: int x = 10;",
  code="int x = 10\nstd::cout << x;", no_compile="before 'std'")
q(B, "MultipleChoice", "What does this code print?",
  ["3.5", "3", "4", "3.0"], 1,
  "Dividing two int values gives an int. The part after the decimal point is dropped.",
  code="std::cout << 7 / 2;", run="3")
q(B, "QuickQuestion", "What does the line #include <iostream> do?",
  ["It starts the program", "It makes the program run faster",
   "It brings in the tools for input and output, like std::cout", "It creates a new file"], 2,
  "Without #include <iostream>, std::cout and std::cin are not known.")
q(B, "CorrectDataStructure", "You do not know how many scores you will have, and you want to add more later. Which fits best?",
  ["int scores[3];", "std::vector<int> scores;", "int scores;", "char scores;"], 1,
  "A vector grows: scores.push_back(90) adds one more score at any time. A plain array has a fixed size.")
q(B, "MultipleChoice", "What does this code print?",
  ["2", "3", "3.4", "12"], 0,
  "% gives the remainder of a division: 17 divided by 5 is 3, remainder 2.",
  code="int a = 17;\nstd::cout << a % 5;", run="2")
q(B, "FindError", "Why does this code not compile?",
  ["\"Hi\" needs single quotes", "std::cout needs brackets",
   "Output uses <<, not >>: std::cout << \"Hi\";", "The program needs two lines"], 2,
  ">> is for reading input with std::cin. Output with std::cout uses <<.",
  code="std::cout >> \"Hi\";", no_compile="operator>>")
q(B, "MultipleChoice", "What does this code print?",
  ["true", "1", "0", "5 > 3"], 1,
  "5 > 3 is true. std::cout prints true as 1 and false as 0.",
  code="bool b = 5 > 3;\nstd::cout << b;", run="1")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "Which line do you need to use std::string?",
  ["#include <text>", "#include <iostream.h>", "#include <string>", "import string;"], 2,
  "std::string is in the <string> header.")
q(A, "CorrectModule", "You want std::sqrt() to get a square root. Which header do you include?",
  ["#include <math>", "#include <cmath>", "#include <sqrt>", "#include <numbers>"], 1,
  "<cmath> has the maths functions: sqrt, pow, abs, round and more.")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 3", "It prints 0",
   "It crashes: index 3 does not exist, the last index is 2", "It prints the whole vector"], 2,
  "A vector of 3 items has the indexes 0, 1 and 2. at(3) checks the index and throws std::out_of_range.",
  code="std::vector<int> v = {1, 2, 3};\nstd::cout << v.at(3);", run="!out_of_range")
q(A, "CorrectDataStructure", "You want to store visitor names with no duplicates. Which fits best?",
  ["std::vector<std::string>", "std::string", "std::set<std::string>", "char names[10];"], 2,
  "A set ignores a value that is already inside it, so every name is kept only once.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which fits best?",
  ["std::map<std::string, std::string>", "std::vector<std::string>", "std::set<std::string>", "int phones[100];"], 0,
  "A map stores key and value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop", "You want each number in the vector nums, and you do not need its position. Which loop is the clearest?",
  ["for (int n in nums)", "for (int n : nums)", "foreach (int n in nums)", "for (nums as int n)"], 1,
  "The range-based for loop reads: for each int n in nums. C++ uses a colon.")
q(A, "MultipleChoice", "What does this code print?",
  ["6", "5", "An error", "1"], 3,
  "add() gets a copy of n. Changing the copy x does not change n.",
  code="void add(int x) {\n    x += 5;\n}\n\n// in main:\nint n = 1;\nadd(n);\nstd::cout << n;",
  run="1", statics="void add(int x) {\n    x += 5;\n}")
q(A, "FindError", "Why does this code not compile?",
  ["total is used before it is declared", "5 is not an int",
   "std::cout cannot print numbers", "int must be written before std::cout"], 0,
  "C++ reads from top to bottom. A variable must be declared before the line that uses it.",
  code="std::cout << total;\nint total = 5;", no_compile="was not declared")
q(A, "MultipleChoice", "What does this code print?",
  ["5 5", "6 6", "6 5", "5 6"], 2,
  "x++ gives the old value (5) to y, and then adds 1 to x. So x is 6 and y is 5.",
  code="int x = 5;\nint y = x++;\nstd::cout << x << \" \" << y;", run="6 5")
q(A, "CorrectModule", "You want std::sort() to sort a vector. Which header do you include?",
  ["#include <sort>", "#include <vector>", "#include <order>", "#include <algorithm>"], 3,
  "<algorithm> has sort, find, count, reverse, min and max, and many more.")

# ============================================================ Professional (8)
q(P, "MultipleChoice", "What does this code print?",
  ["1", "6", "5", "An error"], 1,
  "int& x is a reference: x is another name for n, so x += 5 changes n.",
  hint="Look at the & after int.",
  code="void add(int& x) {\n    x += 5;\n}\n\n// in main:\nint n = 1;\nadd(n);\nstd::cout << n;",
  run="6", statics="void add(int& x) {\n    x += 5;\n}")
q(P, "CorrectDataStructure",
  "You need a queue where items are added at the back and removed from the front very often. Which is the most efficient choice?",
  ["std::vector with erase(begin())", "std::string", "std::queue<int>", "int items[100];"], 2,
  "std::queue adds at the back with push() and removes from the front with pop() quickly. "
  "Erasing the first item of a vector moves every other item.",
  hint="Removing the first item of a vector moves all the other items.")
q(P, "CorrectModule", "You want std::unique_ptr, so memory is freed by itself. Which header do you include?",
  ["#include <memory>", "#include <pointer>", "#include <new>", "#include <cstdlib>"], 0,
  "Smart pointers such as std::unique_ptr and std::shared_ptr are in <memory>.",
  hint="Smart pointers manage memory.")
q(P, "CorrectLoop", "You must double every number inside the vector nums. Which loop works?",
  ["for (int n : nums) n *= 2;", "for (auto n : nums) n = n * 2;",
   "for (int i : nums) nums *= 2;", "for (int& n : nums) n *= 2;"], 3,
  "int& n is a reference to each item, so the change goes into the vector. int n would only change a copy.",
  hint="Does the loop variable hold a copy or the item itself?")
q(P, "FindError", "The average of 3 and 4 should be 3.5, but this code prints 3. Which line fixes it?",
  ["int avg = (a + b) / 2;", "double avg = (a + b) / 2.0;",
   "double avg = (double)((a + b) / 2);", "float avg = (a + b) / 2;"], 1,
  "(a + b) / 2 with int values gives 3. Dividing by 2.0 makes it a double division, giving 3.5.",
  hint="The division happens before the value is stored in avg.",
  code="int a = 3, b = 4;\ndouble avg = (a + b) / 2;\nstd::cout << avg;", run="3")
q(P, "MultipleChoice", "What does this code print?",
  ["10", "An address like 0x7ff...", "20", "An error"], 2,
  "p holds the address of x. *p means the value at that address, so *p = 20 changes x.",
  hint="* in front of a pointer means the value it points to.",
  code="int x = 10;\nint* p = &x;\n*p = 20;\nstd::cout << x;", run="20")
q(P, "FindError", "This code still crashes. What is wrong?",
  ["stoi cannot be used in try", "n must be declared before try",
   "catch needs a semicolon", "It catches the wrong exception: stoi(\"abc\") throws invalid_argument"], 3,
  "std::stoi(\"abc\") throws std::invalid_argument, so catch (std::out_of_range&) never catches it.",
  hint="Which exception does std::stoi throw for text that is not a number?",
  code="try {\n    int n = std::stoi(\"abc\");\n} catch (std::out_of_range& e) {\n"
       "    std::cout << \"Not a number\";\n}",
  run="!invalid_argument")
q(P, "CorrectDataStructure", "You count words, need very fast lookup, and do not care about the order. Which fits best?",
  ["std::map<std::string, int>", "std::unordered_map<std::string, int>", "std::vector<std::string>",
   "std::set<std::string>"], 1,
  "unordered_map is a hash table: lookup is constant time on average. std::map keeps keys sorted, which costs more.",
  hint="One map keeps its keys sorted. The other one does not need to.")

# ============================================================ Legend (5)
q(L, "MultipleChoice", "What does this code print?",
  ["Hello1", "An error", "ello", "H"], 2,
  "\"Hello\" is a pointer to its first character. + 1 moves the pointer one character on, so printing starts at e.",
  hint="A string literal is a pointer to char, not a std::string.",
  code="std::cout << \"Hello\" + 1;", run="ello")
q(L, "MultipleChoice", "What does this code print?",
  ["Woof", "...", "An error", "Nothing"], 1,
  "s() is not virtual, so the type of the reference (Animal&) decides which s() runs, not the real object.",
  hint="Look for the word virtual.",
  code="struct Animal {\n    std::string s() { return \"...\"; }\n};\n"
       "struct Dog : Animal {\n    std::string s() { return \"Woof\"; }\n};\n\n"
       "// in main:\nDog d;\nAnimal& a = d;\nstd::cout << a.s();",
  run="...",
  statics="struct Animal {\n    std::string s() { return \"...\"; }\n};\n"
          "struct Dog : Animal {\n    std::string s() { return \"Woof\"; }\n};")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the right tool?",
  ["A plain std::priority_queue<int>", "A std::vector sorted after every push_back",
   "A std::stack<int>", "A std::priority_queue with std::greater<int>"], 3,
  "A plain priority_queue gives the largest item first. With std::greater<int> it gives the smallest first.",
  hint="By default, a priority_queue puts the largest item on top.")
q(L, "FindError", "This should print smaller but prints bigger. Which change fixes it?",
  ["if (i < (int)v.size())", "int i = 1;", "if (i <= v.size())", "std::vector<unsigned> v = {1, 2, 3};"], 0,
  "v.size() is unsigned. To compare, C++ turns -1 into a huge unsigned number. Turning size() into an int compares normally.",
  hint="What type does size() give back, and can it be negative?",
  code="std::vector<int> v = {1, 2, 3};\nint i = -1;\nif (i < v.size())\n"
       "    std::cout << \"smaller\";\nelse\n    std::cout << \"bigger\";",
  run="bigger")
q(L, "MultipleChoice", "What does this code print?",
  ["1", "0", "3", "2"], 2,
  "A static local variable is created only once and keeps its value between calls: 1, 2, then 3.",
  hint="static inside a function means the variable is not reset on each call.",
  code="int counter() {\n    static int c = 0;\n    return ++c;\n}\n\n// in main:\ncounter();\ncounter();\n"
       "std::cout << counter();",
  run="3", statics="int counter() {\n    static int c = 0;\n    return ++c;\n}")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "5", "Eden"], 1,
  "size() gives the number of characters in the string: E, d, e, n.",
  code="std::string s = \"Eden\";\nstd::cout << s.size();", run="4")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in C++?",
  ["#", "--", "//", "<!--"], 2,
  "Everything after // on a line is a comment.")
q(B, "FindError", "Why does this code not compile?",
  ["C++ is case-sensitive: Count is not the same as count", "count must be a string",
   "std::cout cannot print a number", "5 must be written as 5.0"], 0,
  "The variable is called count. Count with a capital C was never declared.",
  code="int count = 5;\nstd::cout << Count;", no_compile="was not declared")
q(B, "MultipleChoice", "What does this code print?",
  ["1", "0", "true", "false"], 1,
  "&& is true only when both sides are true; 2 > 5 is false. std::cout prints false as 0.",
  code="std::cout << (3 > 2 && 2 > 5);", run="0")
q(B, "MultipleChoice", "What does this code print?",
  ["7", "10", "2", "13"], 0,
  "a *= 2 makes a 10, then a -= 3 makes it 7.",
  code="int a = 5;\na *= 2;\na -= 3;\nstd::cout << a;", run="7")

q(A, "MultipleChoice", "What does this code print?",
  ["Ho", "eo", "el", "Hl"], 1,
  "s[1] is the second character, 'e', because counting starts at 0. back() is the last character, 'o'.",
  code="std::string s = \"Hello\";\nstd::cout << s[1] << s.back();", run="eo")
q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for (int i = 10; i > 0; i -= 2)", "for (int i = 10; i >= 0; i -= 2)",
   "for (int i = 2; i <= 10; i += 2)", "for (int i = 10; i > 2; i -= 2)"], 0,
  "It starts at 10, goes down by 2, and stops before 0. The second one also prints 0.")
q(A, "FindError", "Why does this code not compile?",
  ["max is const, so it cannot be given a new value", "max is a reserved word", "5 must be written as 5.0",
   "const must come after int"], 0,
  "A const variable keeps the value it was given. Changing it later is a compile error.",
  code="const int max = 5;\nmax = 6;", no_compile="read-only")
q(A, "CorrectDataStructure",
  "You must keep the moves of a game so that the last move made is the first one undone. Which container fits best?",
  ["std::stack<std::string>", "std::queue<std::string>", "std::set<std::string>", "std::map<int, int>"], 0,
  "A stack gives back the last item put in first (last in, first out), just like an undo button.")
q(A, "MultipleChoice", "What does this code print?",
  ["37", "27", "32", "72"], 1,
  "std::sort() puts the vector in order: 2, 3, 7. v[0] is 2 and v[2] is 7.",
  code="std::vector<int> v = {3, 7, 2};\nstd::sort(v.begin(), v.end());\nstd::cout << v[0] << v[2];", run="27")

q(P, "MultipleChoice", "What does this code print?",
  ["pa", "ap", "53", "35"], 1,
  "A std::map keeps its keys sorted, so \"apple\" comes before \"pear\". k[0] is the first letter of each key.",
  code="std::map<std::string, int> m;\nm[\"pear\"] = 3;\nm[\"apple\"] = 5;\n"
       "for (auto& [k, v] : m) std::cout << k[0];", run="ap",
  hint="In which order does a std::map keep its keys?")
q(P, "FindError", "Why does this code not compile?",
  ["b is a const reference, so it cannot call grow(), which changes the box", "A struct member cannot be changed",
   "n++ must be written as n += 1", "use() must return a value"], 0,
  "A const Box& promises not to change the box. grow() is not marked const, so calling it is not allowed.",
  code="struct Box {\n    int n = 1;\n    void grow() { n++; }\n};\n\nvoid use(const Box& b) {\n    b.grow();\n}",
  no_compile="discards qualifiers", whole=True,
  hint="What does const in front of Box& promise?")
q(P, "CorrectModule", "You want std::accumulate() to add up all the numbers in a vector. Which header do you need?",
  ["#include <numeric>", "#include <algorithm>", "#include <cmath>", "#include <vector>"], 0,
  "std::accumulate() is in <numeric>, the header for working with sums and other number sequences.",
  hint="It is not <algorithm>, although many similar tools live there.")
q(P, "MultipleChoice", "What does this code print?",
  ["7 7", "2 7", "1 7", "2 2"], 1,
  "r is another name for a. r = b copies the value 2 into a; it does not make r refer to b. Then only b becomes 7.",
  code="int a = 1, b = 2;\nint& r = a;\nr = b;\nb = 7;\nstd::cout << a << \" \" << b;", run="2 7",
  hint="A reference cannot be moved to another variable after it is made.")
q(P, "CorrectDataStructure",
  "You must check many times whether a word is one of 100 000 banned words, and the order does not matter. Which container is the fastest?",
  ["std::unordered_set<std::string>", "std::vector<std::string>", "std::list<std::string>", "std::string"], 0,
  "An unordered_set finds an item at once by its hash, without looking through every word.",
  hint="Choose the container that does not look through every item, one by one.")

q(L, "MultipleChoice", "What does this code print?",
  ["BB", "AA", "BA", "AB"], 2,
  "ref refers to the real B, so the virtual call gives \"B\". copy is a new A made from the A part of b "
  "(object slicing), so it gives \"A\".",
  code="struct A {\n    virtual std::string f() { return \"A\"; }\n};\n"
       "struct B : A {\n    std::string f() override { return \"B\"; }\n};\n\n"
       "// in main:\nB b;\nA& ref = b;\nA copy = b;\nstd::cout << ref.f() << copy.f();",
  run="BA",
  statics="struct A {\n    virtual std::string f() { return \"A\"; }\n};\n"
          "struct B : A {\n    std::string f() override { return \"B\"; }\n};",
  hint="What is left when a B is copied into a plain A?")
q(L, "MultipleChoice", "What does this code print?",
  ["0", "1", "-1", "An error"], 1,
  "An unsigned int cannot be negative. 0 - 1 wraps around to the largest unsigned value, which is greater than 100.",
  code="unsigned int u = 0;\nu = u - 1;\nstd::cout << (u > 100);", run="1",
  hint="Can an unsigned value ever be below zero?")
q(L, "FindError", "Why does this code not compile?",
  ["A unique_ptr cannot be copied, only moved: auto b = std::move(a);", "make_unique needs a size",
   "auto cannot hold a pointer", "5 must be written as new int(5)"], 0,
  "A unique_ptr is the only owner of its memory, so copying it is forbidden. std::move hands the ownership over.",
  code="auto a = std::make_unique<int>(5);\nauto b = a;", no_compile="deleted function",
  hint="How many owners can a unique_ptr have?")
q(L, "MultipleChoice", "What does this code print?",
  ["11", "55", "15", "51"], 2,
  "[x] copies x when the lambda is made, so it keeps 1. [&x] refers to x itself, so it sees the new value 5.",
  code="int x = 1;\nauto byVal = [x] { return x; };\nauto byRef = [&x] { return x; };\nx = 5;\n"
       "std::cout << byVal() << byRef();", run="15",
  hint="Which lambda keeps a copy, and which one refers to x itself?")
q(L, "CorrectDataStructure",
  "You must keep numbers in sorted order, allow the same number more than once, and find every copy of a number quickly. Which container fits?",
  ["std::multiset<int>", "std::set<int>", "std::unordered_set<int>", "std::stack<int>"], 0,
  "A multiset keeps its items sorted and allows duplicates; equal_range() finds every copy of a value.",
  hint="A plain std::set keeps only one copy of each value.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "#include <iostream>",
        "#include <vectors>",
        "#include <string>",
        "",
        "int main() {",
        "    std::vector<int> cipher = {72, 79, 80, 69};",
        "    char chars[];",
        "    for (size_t i = 0; i <= cipher.size(); i++)",
        "        chars.push_back(cipher.at(i));",
        "    std::string word(chars.begin(), chars.end());",
        "    int code = 1;",
        "    for (int n = 2; n <= 8; n *= 2) code *= n;",
        "    std::cout << word + \"-\" + code << \"\\n\";",
        "    return 0;",
        "}",
    ],
    "errors": [
        {"line": 2,
         "hint": "Check the name of the header that std::vector comes from.",
         "fixChoices": ["#include <vector.h>", "#include <list>", "#include <vector>", "import <vectors>;"],
         "correctFixIndex": 2,
         "explanation": "Wrong header: std::vector is in <vector>."},
        {"line": 7,
         "hint": "push_back() is used on chars. Does a plain array have push_back()?",
         "fixChoices": ["    std::vector<char> chars;", "    std::string chars[];", "    char chars[4];",
                        "    std::vector<char> chars();"],
         "correctFixIndex": 0,
         "explanation": "Wrong data structure: push_back() needs a vector. A plain array has no push_back()."},
        {"line": 8,
         "hint": "at() checks every index. The last valid index is size() - 1.",
         "fixChoices": ["    for (size_t i = 1; i < cipher.size(); i++)",
                        "    for (size_t i = 1; i <= cipher.size(); i++)",
                        "    for (size_t i = 0; i < cipher.size() - 1; i++)",
                        "    for (size_t i = 0; i < cipher.size(); i++)"],
         "correctFixIndex": 3,
         "explanation": "Wrong loop: the last index is size() - 1, so the loop must stop while i < cipher.size()."},
        {"line": 13,
         "hint": "A std::string and an int cannot be joined with +. How else can std::cout print several parts?",
         "fixChoices": ["    std::cout >> word >> \"-\" >> code;", "    std::cout << word << \"-\" << code << \"\\n\";",
                        "    std::cout << word + \"-\" + (char)code << \"\\n\";", "    std::cout << word - \"-\" - code << \"\\n\";"],
         "correctFixIndex": 1,
         "explanation": "A std::string and an int cannot be joined with +. Send each part to std::cout with <<."},
    ],
    "passcode": "HOPE-64",
}


# ============================================================ how to compile and run C++
HEADERS = ["iostream", "string", "vector", "map", "unordered_map", "set", "queue", "stack",
           "algorithm", "cmath", "memory", "stdexcept"]


class CPlusPlus(Runner):
    def __init__(self):
        self.gxx = shutil.which("g++")
        if not self.gxx:
            sys.exit("g++ was not found.")

    def wrap(self, name, body, statics):
        inc = "".join(f"#include <{h}>\n" for h in HEADERS)
        bd = "\n".join("    " + l for l in body.splitlines())
        return f"{inc}\n{statics}\n\nint main() {{\n{bd}\n    return 0;\n}}\n"

    def compile_run(self, workdir, name, source):
        src = os.path.join(workdir, name + ".cpp")
        exe = os.path.join(workdir, name + ".exe")
        if os.path.exists(exe):
            os.remove(exe)
        with open(src, "w", encoding="utf-8") as f:
            f.write(source)
        c = subprocess.run([self.gxx, "-std=c++20", "-o", exe, src], capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stdout + c.stderr, "", ""
        r = subprocess.run([exe], capture_output=True, text=True, timeout=20)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("CPlusPlus", "cplusplus", Q, FINAL, CPlusPlus()))
