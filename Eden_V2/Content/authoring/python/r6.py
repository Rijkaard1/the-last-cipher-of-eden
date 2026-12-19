from authoring import Q, OL

# ---- debugging -------------------------------------------------------------------------------------------------------------
Q("R6-01", "A program gives a wrong result. What is the best first step of debugging?",
  right="Reproduce the problem and read the error message or the wrong output carefully", wrong=["Rewrite the whole program", "Add random changes until the result looks right", "Delete the part of the code that is hard to read"],
  hint="A problem that cannot be repeated cannot be understood.",
  why="Debugging starts by making the problem happen again and looking at what the program really does. Only then can the cause be found.")
Q("R6-02", "What does a stack trace show?",
  right="Where the error happened and the calls that led to it", wrong=["The memory that the program uses", "The list of all the variables of the program", "The time that every line needed"],
  hint="It is printed when the program stops with an error.",
  why="A stack trace lists the file, the line and the chain of function calls at the moment of the error. The last line names the error itself.")
Q("R6-03", "Fill in the blank with the statement that prints the values to check them while debugging.",
  code='total = 0\nfor n in [4, 5]:\n    total += n\n    ___("n =", n, "total =", total)', out="n = 4 total = 4 n = 5 total = 9",
  right="print", wrong=["input", "log", "show"],
  hint="The simplest debugging tool is the function that shows values on the screen.",
  why="print() shows the values at each round, so the programmer can see where they stop being what is expected.")
Q("R6-04", "Fill in the blank with the keyword that stops the program when a value is not what it should be.",
  code='def average(values):\n    ___ len(values) > 0, "the list is empty"\n    return sum(values) / len(values)\n\nprint(average([2, 4]))', out="3.0",
  right="assert", wrong=["check", "require", "if"],
  hint="The keyword states something that must be true. If it is false, an AssertionError is raised.",
  why="assert condition, message raises an AssertionError with the message when the condition is false. It finds a wrong value early.")
Q("R6-05", "What does this code print?", code="total = 0\nfor i in range(1, 5):\n    total += i\nprint(total)",
  right="10", wrong=["15", "14", "5"],
  hint="Write down the values that i takes. The end of the range is not included.",
  why="i takes the values 1, 2, 3 and 4, so the total is 10. A programmer who wanted the sum 1 to 5 made an off-by-one mistake.")
Q("R6-06", "What does this code print?", code="def add_bonus(scores):\n    scores.append(100)\n\nmarks = [70, 80]\nadd_bonus(marks)\nprint(marks)",
  right="[70, 80, 100]", wrong=["[70, 80]", "[100]", "[170, 180]"],
  hint="A list is passed to the function as the same object, not as a copy.",
  why="The function changes the list that it received, and marks is the same list, so the caller sees the new item.")
Q("R6-07", "What does this code print?", code="x = 5\n\ndef show():\n    x = 10\n    print(x)\n\nshow()\nprint(x)",
  right="10 5", wrong=["5 5", "10 10", "5 10"],
  hint="The x inside the function is a new local variable.",
  why="The assignment inside show() creates a local x that hides the global one. The global x keeps the value 5.")
Q("R6-09", "This function should return 8 for the input 4, but the code prints 4. What is the error?",
  code="def double(n):\n    result = n * 2\n    return n\n\nprint(double(4))",
  right="The function returns n instead of result", wrong=["n * 2 must be written as n ** 2", "print cannot be used after return", "The function needs a second parameter"],
  verify={"mode": "stdout", "expected": "4"},
  hint="Look at which variable the return statement gives back.",
  why="result holds the doubled number, but the function returns the original n. The line should be return result.")
Q("R6-10", "This program never stops. What is the error?", code="n = 10\nwhile n > 0:\n    print(n)\n    n + 1",
  right="The line n + 1 calculates a value but never stores it, so n never changes", wrong=["The condition must use ==", "n must be a list", "print must come after the loop"],
  verify={"mode": "review", "by": "claude"},
  hint="Does the last line of the loop change the variable n?",
  why="n + 1 only calculates a value and throws it away. The loop needs an assignment such as n -= 1 so that the condition finally becomes false.")
Q("R6-11", "This code should print the average 3.5, but it prints 3. What is the error?", code="total = 7\ncount = 2\nprint(total // count)",
  right="The operator // is used where / is needed", wrong=["total must be a decimal number", "print rounds every result", "count must be written as a text"],
  verify={"mode": "stdout", "expected": "3"},
  hint="Look at the operator between total and count.",
  why="// is whole-number division and drops the decimal part. The operator / gives 3.5.")
Q("R6-12", "This code should remove all the even numbers, but it prints [4, 7]. What is the error?", code="nums = [2, 4, 6, 7]\nfor n in nums:\n    if n % 2 == 0:\n        nums.remove(n)\nprint(nums)",
  right="The list is changed while the loop goes through it, so an item is skipped", wrong=["remove cannot be used on numbers", "The condition n % 2 == 0 selects the odd numbers", "The list must be sorted first"],
  verify={"mode": "stdout", "expected": "[4, 7]"},
  hint="After an item is removed, the items behind it move one place to the left.",
  why="Removing an item shifts the rest of the list, so the loop jumps over the next item. Loop over a copy of the list, or build a new list.")
OL("R6-13", "Put the steps of debugging in the right order.",
   ["Reproduce the problem", "Read the error message", "Find the line that causes the problem", "Fix that line", "Run the program again to check the fix"],
   verify={"mode": "review", "by": "claude"},
   hint="A problem must be seen before it can be understood, and the fix must be tested at the end.",
   why="The problem is repeated first, then the message is read and the cause is located. After the fix, the program is run again to make sure that the problem is gone.")
OL("R6-14", "Put the steps of test-driven development in the right order.",
   ["Write a test that fails", "Write the code that makes the test pass", "Run the test", "Clean up the code"],
   verify={"mode": "review", "by": "claude"},
   hint="The test is written before the code that it checks.",
   why="A failing test states what the code must do. The code is then written, the test is run to confirm it, and the code is cleaned up while the test protects it.")

# ---- security --------------------------------------------------------------------------------------------------------------
Q("R6-15", "Why must a password never be stored as plain text?",
  right="Anyone who can read the data can read every password", wrong=["Plain text takes too much memory", "Python cannot store text safely", "Passwords in plain text cannot be compared"],
  hint="Think about what happens when a database is stolen.",
  why="If a database leaks, plain-text passwords are exposed at once. A hash lets the program check a password without keeping it.")
Q("R6-16", "What is the safest way to put user input into a database query?",
  right="Pass it as a parameter with a placeholder", wrong=["Join it into the query text with +", "Remove the spaces from it", "Change it to capital letters"],
  hint="The database must never mistake the input for part of the command.",
  why="With a placeholder the database receives the input as a value, never as part of the command, so it cannot change the meaning of the query.")
Q("R6-17", "What is an injection attack?",
  right="Input that is treated as part of a command or a query", wrong=["A virus that is copied to the disk", "Too many requests sent at the same time", "A password that is guessed by trying many words"],
  hint="The word injection means that something is put inside something else.",
  why="An attacker writes input that contains code, such as part of an SQL query. If the program joins it into a command, the database runs it.")
Q("R6-18", "Fill in the blank with the placeholder that keeps the user input out of the query text.",
  code='import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE users (name TEXT)")\ndb.execute("INSERT INTO users VALUES (\'Mia\')")\nname = "Mia"\nrow = db.execute("SELECT name FROM users WHERE name = ___", (name,)).fetchone()\nprint(row[0])', out="Mia",
  right="?", wrong=["%s", "{name}", "$"],
  hint="The sqlite3 module marks the place of a value with one short symbol.",
  why="In sqlite3 a question mark is the placeholder, and the value is passed separately in a tuple. %s belongs to other database modules.")
Q("R6-19", "Which function of the standard library is made to derive a secure hash from a password?",
  right="hashlib.pbkdf2_hmac", wrong=["hashlib.md5", "random.shuffle", "base64.b64encode"],
  hint="A good password hash is slow on purpose and uses a salt.",
  why="pbkdf2_hmac is a key derivation function: it is slow and uses a salt, which makes guessing difficult. md5 is fast and broken for passwords, and base64 is only an encoding.")
Q("R6-20", "What does this code print?", code='name = "x\' OR \'1\'=\'1"\nquery = "SELECT * FROM users WHERE name = \'" + name + "\'"\nprint(query)',
  right="SELECT * FROM users WHERE name = 'x' OR '1'='1'", wrong=["SELECT * FROM users WHERE name = 'x OR 1=1'", "SELECT * FROM users WHERE name = x' OR '1'='1", "An error"],
  hint="The quotation mark in the input closes the text early.",
  why="The input closes the quoted name and adds OR '1'='1', a condition that is always true. The query now matches every row.")
Q("R6-21", "What is the security problem in this code?", code='api_key = "sk-12345"\nprint("Starting with key", api_key)',
  right="The secret key is printed, so it can end up in a log file", wrong=["The key is stored in a variable", "print is not allowed in programs", "The key is too short to be a text"],
  verify={"mode": "stdout", "expected": "Starting with key sk-12345"},
  hint="Ask who can read the output of the program.",
  why="Secrets must not be shown or logged. Anyone who can read the log would be able to use the key.")
Q("R6-22", "This code crashes. What is the error?", code='items = ["sword", "shield", "bow"]\nchoice = int("7")\nprint(items[choice])',
  right="The number typed by the user is used as an index without checking that it is in range", wrong=["int cannot read the text 7", "items must be a tuple", "The list must be sorted first"],
  hint="Compare the number with the length of the list.",
  why="The list has the indexes 0 to 2. Input from a user must be checked before it is used as an index, or the program stops with an IndexError.")

# ---- advanced --------------------------------------------------------------------------------------------------------------
Q("R6-24", "What does a recursive function need so that it stops?",
  right="A base case that returns without calling itself", wrong=["A global counter variable", "A loop around the call", "A second function that stops it"],
  hint="Each call must come closer to a case that needs no more calls.",
  why="A recursive function that always calls itself never ends. The base case is the simple situation in which it returns a value directly.")
Q("R6-25", "Fill in the blank with the condition of the base case.",
  code="def count_down(n):\n    if n ___ 0:\n        return\n    print(n)\n    count_down(n - 1)\n\ncount_down(3)", out="3 2 1",
  right="==", wrong=["<", ">", "!="],
  hint="The function must stop as soon as n reaches zero, without printing zero.",
  why="With n == 0 the function returns before it prints 0, so the output is 3, 2 and 1.")
Q("R6-26", "Fill in the blank with the expression that doubles each item.", code="numbers = [1, 2, 3]\ndoubled = [___ for n in numbers]\nprint(doubled)", out="[2, 4, 6]",
  right="n * 2", wrong=["n ** 2", "n + 2", "2n"],
  hint="The expression before for says what happens to each item.",
  why="n * 2 doubles each number. n ** 2 squares it, n + 2 adds two, and 2n is not valid Python.")
Q("R6-28", "Which structure fits a queue of jobs in which the oldest job is handled first?",
  right="collections.deque, using append() and popleft()", wrong=["A set", "A dictionary whose keys are the job names", "A list that is always sorted from the largest item"],
  hint="Jobs enter at one end and leave at the other end.",
  why="A deque removes from the front quickly with popleft(), so the first job that came in is the first job that goes out.")
Q("R6-32", "This code crashes. What is the error?", code="def count_down(n):\n    print(n)\n    count_down(n - 1)\n\ncount_down(3)",
  right="The function has no base case, so it calls itself forever", wrong=["print cannot be used in a recursive function", "n must be a text", "The function must be called with two arguments"],
  hint="Ask where the calls would ever end.",
  why="Nothing stops the recursion, so the calls pile up until Python raises a RecursionError (a stack overflow).")

# ---- fixing code -----------------------------------------------------------------------------------------------------------
Q("R6-33", "The program should print Hello, World, but it crashes. Which line fixes the last line?",
  code='def greet():\n    print("Hello, World")\n\ngreat()', find="great()", out="Hello, World",
  right="greet()", wrong=["great(0)", "Greet()", "greet"],
  hint="Compare the name in the call with the name in the definition.",
  why="The function is defined as greet, so it must be called as greet(). Without the brackets nothing would run.")
Q("R6-34", "Fill in the missing line so that the function gives back the sum of its list.",
  code="def total(values):\n    result = 0\n    for v in values:\n        result += v\n    ___\n\nprint(total([1, 2, 3]))", out="6",
  right="return result", wrong=["print(result)", "return v", "return values"],
  hint="The function must give a value back to the caller, not only show it.",
  why="return result sends the sum 6 back to the call. print(result) would show it but return None.")
Q("R6-35", "A program stores scores as a list of pairs, such as [('Mia', 90), ('Leo', 75)], and searches the whole list for a name each time. What should it use instead?",
  right="A dictionary: {'Mia': 90, 'Leo': 75}", wrong=["A set of the names", "A longer list", "One long text"],
  hint="The name is used to find the score.",
  why="A dictionary finds a score directly by the name, without searching through the pairs.")
Q("R6-36", "This program was repaired. What does it print?", code="def average(values):\n    return sum(values) / len(values)\n\nscores = [80, 90, 100]\nprint(average(scores))",
  right="90.0", wrong=["270", "90", "3.0"],
  hint="The operator / always gives a decimal number in Python.",
  why="The sum is 270 and the count is 3. The division 270 / 3 gives the decimal number 90.0.")
Q("R6-37", "This code does not run. What is the error?", code="import maths\nprint(maths.sqrt(16))",
  right="There is no module called maths; the module is called math", wrong=["sqrt cannot take a number", "print must be imported first", "The number 16 must be written as a text"],
  hint="Look at the name of the module in the first line.",
  why="Python cannot find a module called maths, so it stops with a ModuleNotFoundError. The correct name is math.")
Q("R6-38", "This code crashes. What is the error?", code='count = 3\nprint("Items: " + count)',
  right="A text and a number are joined with + without converting the number", wrong=["print needs two arguments", "count must be a list", "The text must end with a colon"],
  hint="Check the types of the two values on both sides of the plus.",
  why='"Items: " is text and count is a number. They cannot be joined without str(count), so Python raises a TypeError.')
Q("R6-39", "This code crashes. What is the error?", code="total = 0\nfor n in 5:\n    total += n\nprint(total)",
  right="The loop walks over the number 5, which is not a sequence", wrong=["total must be a text", "range cannot be used here", "+= is not allowed in a loop"],
  hint="A for loop needs something that can be walked through, such as a list or range(5).",
  why="An integer cannot be iterated. The loop should use range(5) or a list of numbers.")
Q("R6-40", "This program should print 5, but it prints nothing. What is the error?", code="def total(a, b):\n    return a + b\n\ntotal(2, 3)",
  right="The result of total(2, 3) is never printed", wrong=["return cannot give a number back", "The function needs a loop", "a and b must be texts"],
  verify={"mode": "stdout", "expected": ""},
  hint="Look at what the last line does with the value that the function returns.",
  why="The function returns 5, but the value is thrown away. The last line should be print(total(2, 3)).")
