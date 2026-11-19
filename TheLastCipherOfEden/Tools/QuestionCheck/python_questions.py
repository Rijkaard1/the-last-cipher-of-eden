"""
Python question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/python.json after proving every code answer with Python itself
(see common.py for the list of checks). Python is the game's test (beta) language.

Run from the TheLastCipherOfEden folder (needs Python 3):
    python Tools/QuestionCheck/python_questions.py
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Questions, Runner, build  # noqa: E402

Q = Questions()
q = Q.q
B, A, P, L = "Beginner", "Amateur", "Professional", "Legend"

# ============================================================ Beginner
q(B,
  'QuickQuestion',
  'Which function shows text on the screen?',
  ['echo()', 'print()', 'show()', 'write()'],
  1,
  'print() displays text on the screen.')
q(B,
  'MultipleChoice',
  'What does this code print?',
  ['20', '24', '14', '9'],
  2,
  'Multiplication comes before addition: 3 * 4 = 12, then 2 + 12 = 14.',
  code='print(2 + 3 * 4)',
  run='14')
q(B,
  'QuickQuestion',
  'Which symbol starts a comment in Python?',
  ['//', '--', '/*', '#'],
  3,
  'Everything after # on a line is a comment.')
q(B,
  'MultipleChoice',
  'What is the data type of the value 3.14?',
  ['float', 'int', 'str', 'bool'],
  0,
  'A number with a decimal point is a float.')
q(B,
  'CorrectLoop',
  'Which loop prints the numbers 0, 1, 2, 3, 4?',
  ['for i in range(1, 5):', 'for i in range(5):', 'for i in range(0, 4):', 'for i in 5:'],
  1,
  'range(5) gives 0, 1, 2, 3, 4. It starts at 0 and stops before 5.')
q(B,
  'FindError',
  'This code does not run. What is the error?',
  ['x should be a string', 'print needs square brackets', 'The colon (:) is missing after the if condition', 'if must be written as IF'],
  2,
  'An if line must end with a colon: if x > 5:',
  code='x = 10\nif x > 5\n    print("big")')
q(B,
  'MultipleChoice',
  'What does this code print?',
  ['HiHi', 'Hi2', 'Hi Hi', 'An error'],
  0,
  'Multiplying a string by 2 repeats it twice.',
  code='print("Hi" * 2)',
  run='HiHi')
q(B,
  'QuickQuestion',
  'Which keyword is used to create a function?',
  ['func', 'function', 'define', 'def'],
  3,
  'Functions start with def, for example: def greet():')
q(B,
  'CorrectDataStructure',
  'You need to keep the scores of 5 rounds in order and change them later. Which data structure fits best?',
  ['A string', 'A list', 'An integer', 'A boolean'],
  1,
  'A list keeps items in order and its items can be changed.')
q(B,
  'MultipleChoice',
  'What does this code print?',
  ['3', '5', '4', 'Eden'],
  2,
  'len() counts the characters: E, d, e, n = 4.',
  code='print(len("Eden"))',
  run='4')
q(B,
  'FindError',
  'Why does this code give an error?',
  ['A string and a number cannot be joined with +', 'print cannot show numbers', 'The quotes should be single quotes', '20 is too large'],
  0,
  'Convert the number first: print("Age: " + str(20)).',
  code='print("Age: " + 20)')
q(B,
  'MultipleChoice',
  'What does this code print?',
  ['3.5', '4', '1', '3'],
  3,
  '// is whole-number division: 7 // 2 = 3.',
  code='print(7 // 2)',
  run='3')

# ============================================================ Amateur
q(A,
  'CorrectModule',
  'You want a random number from 1 to 6, like a dice. Which import do you need?',
  ['import dice', 'import math', 'import random', 'import number'],
  2,
  'random.randint(1, 6) comes from the random module.')
q(A,
  'CorrectModule',
  'Which module gives you the square root function sqrt()?',
  ['math', 'random', 'os', 'time'],
  0,
  'math.sqrt(16) returns 4.0.')
q(A,
  'FindError',
  'What goes wrong when this code runs?',
  ['Nothing, it prints 3', 'IndexError: index 3 does not exist', 'It prints None', 'SyntaxError'],
  1,
  'A list of 3 items has the indexes 0, 1 and 2. Index 3 is out of range.',
  code='nums = [1, 2, 3]\nprint(nums[3])')
q(A,
  'CorrectDataStructure',
  'You want to store visitor names with no duplicates. Which data structure fits best?',
  ['list', 'tuple', 'string', 'set'],
  3,
  'A set keeps only one copy of each value.')
q(A,
  'CorrectDataStructure',
  "You want to find a phone number quickly by the person's name. Which data structure fits best?",
  ['list', 'dict', 'set', 'tuple'],
  1,
  'A dict stores key and value pairs, such as name and phone number.')
q(A,
  'CorrectLoop',
  "You must keep asking for input until the user types 'quit'. You do not know how many times. Which loop fits best?",
  ['for i in range(10):', "for letter in 'quit':", "while answer != 'quit':", 'No loop is needed'],
  2,
  'A while loop repeats as long as its condition is true, however many times that takes.')
q(A,
  'MultipleChoice',
  'What does this code print?',
  ['4', '3', '7', 'An error'],
  0,
  'b = a does not copy the list. Both names point to the same list, so it has 4 items.',
  code='a = [1, 2, 3]\nb = a\nb.append(4)\nprint(len(a))',
  run='4')
q(A,
  'FindError',
  'This code prints None instead of 5. Why?',
  ['a and b must be strings', 'add is a reserved word', 'print cannot call a function', 'The function does not return the result'],
  3,
  'Without return, a function gives back None. Add: return result',
  code='def add(a, b):\n    result = a + b\n\nprint(add(2, 3))')
q(A,
  'MultipleChoice',
  'What does this code print?',
  ['pyt', 'yth', 'ytho', 'tho'],
  1,
  'The slice [1:4] takes the indexes 1, 2 and 3: y, t, h.',
  code='print("python"[1:4])',
  run='yth')
q(A,
  'CorrectModule',
  "Which module do you import to get today's date?",
  ['import calendar_now', 'import clock', 'import datetime', 'import today'],
  2,
  "datetime.date.today() returns today's date.")

# ============================================================ Professional
q(P,
  'MultipleChoice',
  'What does the second print show?',
  ['[2]', '[1]', 'An error', '[1, 2]'],
  3,
  'A default list is created only once, so both calls share the same list.',
  code='def add_item(item, bag=[]):\n    bag.append(item)\n    return bag\n\nprint(add_item(1))\nprint(add_item(2))',
  hint='The default value bag=[] is created one time, not on every call.')
q(P,
  'CorrectDataStructure',
  'You need a queue where items are added at the back and removed from the front very often. Which is the most efficient choice?',
  ['collections.deque', 'list with pop(0)', 'tuple', 'str'],
  0,
  'deque adds and removes at both ends in constant time. list.pop(0) has to shift every item.',
  hint='Removing the first item of a list moves all the other items.')
q(P,
  'CorrectModule',
  'You want to count how many times each word appears in a list. Which import is the best tool?',
  ['from math import count', 'from collections import Counter', 'import random', 'from os import words'],
  1,
  'Counter(words) builds a count for every word in one step.',
  hint='The collections module has special containers.')
q(P,
  'CorrectLoop',
  'You need both the position and the value of each item in a list. Which loop is the best choice?',
  ['for i in items:', 'while items:', 'for i, value in enumerate(items):', 'for i in len(items):'],
  2,
  'enumerate() gives the index and the value together.',
  hint='One built-in function gives pairs of (index, value).')
q(P,
  'FindError',
  'The code should print the sum of 1 to 10 but prints 45. Which line fixes it?',
  ['total = 1', 'for i in range(1, 11):', 'for i in range(10):', 'total += i + 1'],
  1,
  'range(1, 10) stops at 9. range(1, 11) includes 10, giving 55.',
  code='total = 0\nfor i in range(1, 10):\n    total += i\nprint(total)',
  hint='range() stops before its second number.')
q(P,
  'MultipleChoice',
  'What does this code print?',
  ['[0, 1, 4, 9]', '[0, 2]', '[1, 9]', '[0, 4]'],
  3,
  'Only the even numbers 0 and 2 pass the condition, and their squares are 0 and 4.',
  code='print([x * x for x in range(4) if x % 2 == 0])',
  hint='First filter with the if, then square.',
  run='[0, 4]')
q(P,
  'FindError',
  'This code still crashes. What is wrong?',
  ["It catches the wrong exception: int('abc') raises ValueError", 'try needs a semicolon', 'value must be created before try', 'except cannot set a variable'],
  0,
  "int('abc') raises ValueError, so except KeyError never catches it.",
  code='try:\n    value = int("abc")\nexcept KeyError:\n    value = 0',
  hint='Think about which error int() raises for text that is not a number.')
q(P,
  'CorrectDataStructure',
  'A map position (x, y) must never change and is used as a dictionary key. Which data structure fits best?',
  ['list', 'set', 'tuple', 'dict'],
  2,
  'A tuple cannot be changed and can be used as a dictionary key. A list cannot.',
  hint='Dictionary keys must be values that cannot change.')

# ============================================================ Legend
q(L,
  'MultipleChoice',
  'What does this code print?',
  ['15', '120', '24', 'It never stops'],
  1,
  'f(5) = 5 * 4 * 3 * 2 * 1 = 120. This is the factorial.',
  code='def f(n):\n    if n <= 1:\n        return 1\n    return n * f(n - 1)\n\nprint(f(5))',
  hint='Follow the calls: f(5) = 5 * f(4), and so on down to f(1).',
  run='120')
q(L,
  'MultipleChoice',
  'What does this code print?',
  ['[0, 1, 2]', '[0, 0, 0]', 'An error', '[2, 2, 2]'],
  3,
  'Each lambda looks up i when it is called. By then the loop has ended and i is 2.',
  code='funcs = [lambda: i for i in range(3)]\nprint([f() for f in funcs])',
  hint='The lambdas do not store the value of i. They read it later.',
  run='[2, 2, 2]')
q(L,
  'CorrectDataStructure',
  'Tasks are added all the time, and you must always take out the task with the smallest number first. Which tool is the most efficient?',
  ['heapq (a heap)', 'A list sorted again after every add', 'A set', 'A string'],
  0,
  'A heap adds an item and removes the smallest one in logarithmic time.',
  hint='Sorting the whole collection every time is slow. One module keeps the smallest item on top.')
q(L,
  'FindError',
  'This binary search sometimes misses a number that is in the list. Which change fixes it?',
  ['mid = (lo + hi) / 2', 'hi = len(nums)', 'while lo <= hi:', 'lo = mid'],
  2,
  'With lo < hi the loop stops before checking the last remaining position.',
  code='def search(nums, target):\n    lo, hi = 0, len(nums) - 1\n    while lo < hi:\n        mid = (lo + hi) // 2\n        if nums[mid] == target:\n            return mid\n        if nums[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1',
  hint='Think about a list with one item: is the loop body ever run?')
q(L,
  'MultipleChoice',
  'What does this code print?',
  ['[1, 2]', '[2]', '[]', '[1]'],
  1,
  'next(g) already took the 1, so only the 2 is left in the generator.',
  code='def gen():\n    yield 1\n    yield 2\n\ng = gen()\nnext(g)\nprint(list(g))',
  hint='A generator remembers where it stopped.',
  run='[2]')

# ============================================================ 5 more per level, so every play gets a different mix

q(B, "MultipleChoice", "What does this code print?",
  ["3", "1", "0", "3.33"], 1,
  "% gives the remainder of a division: 10 divided by 3 is 3, with 1 left over.",
  code="print(10 % 3)", run="1")
q(B, "QuickQuestion", "Which function reads a line of text typed by the user?",
  ["read()", "scan()", "input()", "get()"], 2,
  "input() waits for the user to type a line and returns it as a string.")
q(B, "FindError", "This code crashes. What is the error?",
  ["NameError: Python is case-sensitive, so Name is not the same as name",
   "The text must be in single quotes", "print cannot show a variable", "A variable cannot be called name"], 0,
  "name and Name are two different names. Name was never created, so Python raises NameError.",
  code="name = \"Eden\"\nprint(Name)", run="!NameError")
q(B, "MultipleChoice", "What does this code print?",
  ["5", "2", "52", "7"], 3,
  "x += 2 adds 2 to the value of x: 5 + 2 = 7.",
  code="x = 5\nx += 2\nprint(x)", run="7")
q(B, "CorrectDataStructure", "Which line creates an empty list?",
  ["items = ()", "items = []", "items = {}", "items = \"\""], 1,
  "Square brackets make a list. () is an empty tuple and {} is an empty dictionary.")

q(A, "MultipleChoice", "What does this code print?",
  ["sunmoonstar", "['sun', 'moon', 'star']", "sun, moon, star", "sun moon star"], 2,
  "join() puts the text before it (a comma and a space) between the items of the list.",
  code="words = [\"sun\", \"moon\", \"star\"]\nprint(\", \".join(words))", run="sun, moon, star")
q(A, "CorrectModule", "Which import lets the program pause for two seconds with sleep(2)?",
  ["import time", "import os", "import sleep", "import clock"], 0,
  "The time module has sleep(), which stops the program for the given number of seconds.")
q(A, "FindError", "What goes wrong when this code runs?",
  ["IndexError: the list is too short", "KeyError: the key 'Ben' is not in the dictionary",
   "NameError: scores is not defined", "TypeError: a dictionary cannot be printed"], 1,
  "The dictionary only has the key 'Ann'. Asking for a key that does not exist raises KeyError.",
  code="scores = {\"Ann\": 90}\nprint(scores[\"Ben\"])", run="!KeyError")
q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for i in range(10, 0, -2):", "for i in range(10, 2, -2):", "for i in range(2, 10, 2):",
   "for i in range(10, 0, 2):"], 0,
  "range(10, 0, -2) starts at 10, steps down by 2, and stops before it reaches 0.")
q(A, "MultipleChoice", "What does this code print?",
  ["[4, 1, 3]", "[1, 3, 4]", "[4, 3, 1]", "None"], 1,
  "sort() puts the items of the list in order, from the smallest to the largest.",
  code="nums = [4, 1, 3]\nnums.sort()\nprint(nums)", run="[1, 3, 4]")

q(P, "MultipleChoice", "What does this code print?",
  ["{1: 1, 2: 4, 3: 9}", "[1, 4, 9]", "{1, 4, 9}", "{1: 1, 2: 2, 3: 3}"], 0,
  "A dictionary comprehension makes one key: value pair for each n: the number and its square.",
  code="squares = {n: n * n for n in range(1, 4)}\nprint(squares)", run="{1: 1, 2: 4, 3: 9}",
  hint="The part before the colon is the key; the part after it is the value.")
q(P, "CorrectModule", "You want to save data to a file in JSON format and read it back later. Which import do you need?",
  ["import csv", "import pickle", "import json", "import data"], 2,
  "The json module has dump() and load(), which write and read data in JSON format.",
  hint="The module has the same name as the format.")
q(P, "FindError", "What goes wrong when this code runs?",
  ["sum() cannot add a list", "ZeroDivisionError: the empty list has a length of 0",
   "IndexError: the list has no first item", "It prints 0"], 1,
  "len([]) is 0, so the function divides by zero and Python raises ZeroDivisionError.",
  code="def average(nums):\n    return sum(nums) / len(nums)\n\nprint(average([]))", run="!ZeroDivisionError",
  hint="How many items does the list in the last line have?")
q(P, "CorrectDataStructure",
  "You must check many times whether a word is one of 100 000 banned words. Which structure makes each check the fastest?",
  ["list", "tuple", "set", "str"], 2,
  "A set finds an item at once, without looking through every item as a list or a tuple does.",
  hint="Choose the structure that does not look through every item, one by one.")
q(P, "MultipleChoice", "What does this code print?",
  ["4 4", "3 4", "3 3", "4 3"], 1,
  "a[:] makes a new copy of the list, so adding 4 to b does not change a.",
  code="a = [1, 2, 3]\nb = a[:]\nb.append(4)\nprint(len(a), len(b))", run="3 4",
  hint="Is b the same list as a, or a copy of it?")

q(L, "MultipleChoice", "What does this code print?",
  ["1", "0", "An error", "3"], 3,
  "nonlocal lets step() change the count of counter(). Each call adds 1, and the third call returns 3.",
  code="def counter():\n    count = 0\n    def step():\n        nonlocal count\n        count += 1\n"
       "        return count\n    return step\n\nc = counter()\nc()\nc()\nprint(c())", run="3",
  hint="The same count is kept between the calls.")
q(L, "MultipleChoice", "What does this code print?",
  ["[(1, 'a'), (2, 'b')]", "[(1, 'a'), (2, 'b'), (3, None)]", "An error", "[1, 'a', 2, 'b']"], 0,
  "zip() pairs the items together and stops at the end of the shorter one, so 3 has no partner.",
  code="print(list(zip([1, 2, 3], \"ab\")))", run="[(1, 'a'), (2, 'b')]",
  hint="What does zip() do when one side runs out of items?")
q(L, "FindError",
  "This code should set only one cell to 1, but it prints [[1, 0, 0], [1, 0, 0], [1, 0, 0]]. Which line fixes it?",
  ["grid = [[0] * 3 for _ in range(3)]", "grid = [[0, 0, 0]] * 3", "grid = [0] * 9", "grid = [[0] * 3] * 3 + []"], 0,
  "* 3 repeats the same inner list three times, so all three rows are one list. "
  "The comprehension makes three separate lists.",
  code="grid = [[0] * 3] * 3\ngrid[0][0] = 1\nprint(grid)", run="[[1, 0, 0], [1, 0, 0], [1, 0, 0]]",
  hint="How many different inner lists does the first line make?")
q(L, "MultipleChoice", "What does this code print?",
  ["45", "18", "9", "12"], 1,
  "Only 0, 3, 6 and 9 can be divided by 3 with no remainder: 0 + 3 + 6 + 9 = 18.",
  code="print(sum(x for x in range(10) if x % 3 == 0))", run="18",
  hint="Which numbers from 0 to 9 leave no remainder when divided by 3?")
q(L, "CorrectModule", "A recursive fib(n) is far too slow for n = 80. Which decorator makes it fast without changing its code?",
  ["@staticmethod", "@property", "@lru_cache (from functools)", "@dataclass"], 2,
  "lru_cache stores the result of each call, so fib() never works out the same value twice.",
  hint="The answer remembers results that were already worked out.")

# ============================================================ final program
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "import maths",
        "",
        "cipher = [72, 79, 80, 69]",
        "",
        "def decode(numbers):",
        "    letters = ()",
        "    for n in range(numbers):",
        "        letters.append(chr(n))",
        "    return \"\".join(letters)",
        "",
        "code = math.factorial(7)",
        "print(decode(cipher) + \"-\" + code)"
    ],
    "errors": [
        {
            "line": 1,
            "fixChoices": [
                "import Math",
                "import math",
                "from maths import *",
                "include math"
            ],
            "correctFixIndex": 1,
            "explanation": "Wrong module: the module is called math.",
            "hint": "Look closely at the module's name. Is it spelled the way Python spells it?"
        },
        {
            "line": 6,
            "fixChoices": [
                "    letters = []",
                "    letters = {}",
                "    letters = \"\"",
                "    letters = 0"
            ],
            "correctFixIndex": 0,
            "explanation": "Wrong data structure: a tuple has no append(). A list does.",
            "hint": "letters.append() is used below. Which data structure can grow with append()?"
        },
        {
            "line": 7,
            "fixChoices": [
                "    while n in numbers:",
                "    for n in len(numbers):",
                "    for n in numbers:",
                "    for numbers in n:"
            ],
            "correctFixIndex": 2,
            "explanation": "Wrong loop: loop over the list itself, not over range(list).",
            "hint": "numbers is already a list. Do you need range() to walk through it?"
        },
        {
            "line": 12,
            "fixChoices": [
                "print(decode(cipher) + \"-\" + int(code))",
                "print(decode(cipher) - code)",
                "print(decode(cipher), \"-\", code)",
                "print(decode(cipher) + \"-\" + str(code))"
            ],
            "correctFixIndex": 3,
            "explanation": "A number must be turned into text with str() before joining.",
            "hint": "code is a number, but the rest is text. What must happen before + can join them?"
        }
    ],
    "passcode": "HOPE-5040"
}


class Python(Runner):
    def wrap(self, name, body, statics):
        return (statics + "\n" if statics else "") + body + "\n"

    def compile_run(self, workdir, name, source):
        path = os.path.join(workdir, name + ".py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(source)
        c = subprocess.run([sys.executable, "-I", "-c", "import sys; compile(open(sys.argv[1], encoding='utf-8').read(), "
                            "sys.argv[1], 'exec')", path], capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stderr, "", ""
        r = subprocess.run([sys.executable, "-I", path], capture_output=True, text=True, timeout=20, cwd=workdir)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("Python", "python", Q, FINAL, Python()))
