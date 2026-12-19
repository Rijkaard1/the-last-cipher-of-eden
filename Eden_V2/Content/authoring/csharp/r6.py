from authoring import Q, OL

# ---- debugging -------------------------------------------------------------------------------------------------------------
Q("R6-01", "A program gives a wrong result. What is the best first step of debugging?",
  right="Reproduce the problem and read the error message or the wrong output carefully", wrong=["Rewrite the whole program", "Add random changes until the result looks right", "Delete the part of the code that is hard to read"],
  hint="A problem that cannot be repeated cannot be understood.",
  why="Debugging starts by making the problem happen again and looking at what the program really does. Only then can the cause be found.")
Q("R6-02", "What does a stack trace show?",
  right="Where the error happened and the calls that led to it", wrong=["The memory that the program uses", "The list of all the variables of the program", "The time that every line needed"],
  hint="It is printed when the program stops with an exception.",
  why="A stack trace lists the file, the line and the chain of method calls at the moment of the exception. The first line names the exception itself.")
Q("R6-03", "Fill in the blank with the statement that prints the values to check them while debugging.",
  code='int total = 0;\nforeach (int n in new[] {4, 5}) {\n    total += n;\n    ___("n = " + n + ", total = " + total);\n}', out="n = 4, total = 4 n = 5, total = 9",
  right="Console.WriteLine", wrong=["Console.Input", "console.log", "print"],
  hint="The simplest debugging tool is the statement that shows values on the screen.",
  why="Console.WriteLine() shows the values at each round, so the programmer can see where they stop being what is expected.")
Q("R6-04", "Fill in the blank with the keyword that stops the method with an exception when the value is wrong.",
  code='static int Check(int age) {\n    if (age < 0) {\n        ___ new ArgumentException("negative age");\n    }\n    return age;\n}\n\n// in main:\nConsole.WriteLine(Check(5));', out="5",
  right="throw", wrong=["throws", "raise", "return"],
  hint="The keyword is the English verb for sending an exception on its way.",
  why="throw sends an exception object up the call chain. C# has no throws or raise keyword.")
Q("R6-05", "What does this code print?", code="int total = 0;\nfor (int i = 1; i < 5; i++) {\n    total += i;\n}\nConsole.WriteLine(total);",
  right="10", wrong=["15", "14", "5"],
  hint="Write down the values that i takes. The loop stops when i is 5.",
  why="i takes the values 1, 2, 3 and 4, so the total is 10. A programmer who wanted the sum 1 to 5 made an off-by-one mistake.")
Q("R6-06", "What does this code print?", code='static void AddBonus(int[] scores) {\n    scores[0] = 100;\n}\n\n// in main:\nint[] marks = {70, 80};\nAddBonus(marks);\nConsole.WriteLine(string.Join(", ", marks));',
  right="100, 80", wrong=["70, 80", "100, 100", "170, 80"],
  hint="An array is passed to the method as the same object, not as a copy.",
  why="The method changes the array that it received, and marks is the same array, so the caller sees the new value.")
Q("R6-07", "What does this code print?", code="static int x = 5;\nstatic int Show() {\n    int x = 10;\n    return x;\n}\n\n// in main:\nConsole.WriteLine(Show() + \" \" + x);",
  right="10 5", wrong=["5 5", "10 10", "5 10"],
  hint="The x inside the method is a new local variable.",
  why="The local variable x inside Show() hides the field x of the class. Main uses the field, which keeps the value 5.")
Q("R6-09", "This method should return 8 for the input 4, but the code prints 4. What is the error?",
  code="static int Twice(int n) {\n    int result = n * 2;\n    return n;\n}\n\n// in main:\nConsole.WriteLine(Twice(4));",
  right="The method returns n instead of result", wrong=["n * 2 must be written as n * n", "WriteLine cannot be used after return", "The method needs a second parameter"],
  verify={"mode": "stdout", "expected": "4"},
  hint="Look at which variable the return statement gives back.",
  why="result holds the doubled number, but the method returns the original n. The line should be return result;.")
Q("R6-10", "This program never stops. What is the error?", code="int n = 10;\nwhile (n > 0) {\n    Console.WriteLine(n);\n    int m = n - 1;\n}",
  right="The new value is stored in m, but n never changes", wrong=["The condition must use ==", "n must be a string", "WriteLine must come after the loop"],
  verify={"mode": "review", "by": "claude"},
  hint="Does the last line of the loop change the variable n?",
  why="The new value goes into m, a new variable, and n keeps its value. The loop needs an assignment such as n = n - 1 so that the condition finally becomes false.")
Q("R6-11", "This code should print the average 3.5, but it prints 3. What is the error?", code="int total = 7;\nint count = 2;\nConsole.WriteLine(total / count);",
  right="Both numbers are int, so C# divides them as whole numbers", wrong=["total must be a string", "WriteLine rounds every result", "count must be written as a string"],
  verify={"mode": "stdout", "expected": "3"},
  hint="Look at the types of the two numbers.",
  why="The division of two int values gives an int and drops the decimal part. One of the numbers must be a double, for example (double) total / count.")
Q("R6-12", "This code should remove all the even numbers, but it prints 4, 7. What is the error?",
  code="var nums = new List<int> { 2, 4, 6, 7 };\nfor (int i = 0; i < nums.Count; i++) {\n    if (nums[i] % 2 == 0) {\n        nums.RemoveAt(i);\n    }\n}\nConsole.WriteLine(string.Join(\", \", nums));",
  right="After a removal the items move to the left, so the next item is skipped", wrong=["RemoveAt cannot be used on numbers", "The condition selects the odd numbers", "The list must be sorted first"],
  verify={"mode": "stdout", "expected": "4, 7"},
  hint="After an item is removed, the items behind it move one place to the left.",
  why="Removing the item at the index i shifts the rest of the list, so the loop jumps over the next item. Loop backwards, or use RemoveAll.")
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
  right="Anyone who can read the data can read every password", wrong=["Plain text takes too much memory", "C# cannot store text safely", "Passwords in plain text cannot be compared"],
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
  code='var cmd = new SqlCommand("SELECT name FROM users WHERE name = ___", connection);\ncmd.Parameters.AddWithValue("@name", name);',
  right="@name", wrong=["' + name + '", "%s", "{name}"], verify={"mode": "review", "by": "claude"},
  hint="The name of the placeholder is also used in the call of AddWithValue.",
  why="A placeholder such as @name is replaced by the value that AddWithValue gives, and the value is never read as part of the command.")
Q("R6-19", "Which class of the standard library is made to derive a secure hash from a password?",
  right="Rfc2898DeriveBytes (the PBKDF2 algorithm)", wrong=["System.Random", "Convert.ToBase64String", "StringBuilder"],
  hint="A good password hash is slow on purpose and uses a salt.",
  why="PBKDF2 is a key derivation function: it is slow and uses a salt, which makes guessing difficult. Base64 is only an encoding, and Random is not secure.")
Q("R6-20", "What does this code print?", code='string name = "x\' OR \'1\'=\'1";\nstring query = "SELECT * FROM users WHERE name = \'" + name + "\'";\nConsole.WriteLine(query);',
  right="SELECT * FROM users WHERE name = 'x' OR '1'='1'", wrong=["SELECT * FROM users WHERE name = 'x OR 1=1'", "SELECT * FROM users WHERE name = x' OR '1'='1", "An error"],
  hint="The quotation mark in the input closes the text early.",
  why="The input closes the quoted name and adds OR '1'='1', a condition that is always true. The query now matches every row.")
Q("R6-21", "What is the security problem in this code?", code='string apiKey = "sk-12345";\nConsole.WriteLine("Starting with key " + apiKey);',
  right="The secret key is printed, so it can end up in a log file", wrong=["The key is stored in a variable", "WriteLine is not allowed in programs", "The key is too short to be a string"],
  verify={"mode": "stdout", "expected": "Starting with key sk-12345"},
  hint="Ask who can read the output of the program.",
  why="Secrets must not be shown or logged. Anyone who can read the log would be able to use the key.")
Q("R6-22", "This code compiles, but it crashes when it runs. What is the error?", code='string[] items = {"sword", "shield", "bow"};\nint choice = int.Parse("7");\nConsole.WriteLine(items[choice]);',
  right="The number typed by the user is used as an index without checking that it is in range", wrong=["int.Parse cannot read the text 7", "items must be a List", "The array must be sorted first"],
  hint="Compare the number with the length of the array.",
  why="The array has the indexes 0 to 2. Input from a user must be checked before it is used as an index, or the program stops with an IndexOutOfRangeException.")

# ---- advanced --------------------------------------------------------------------------------------------------------------
Q("R6-23", "What does the keyword readonly do when it is written in front of a field?",
  right="The field can be assigned only in its declaration or in a constructor", wrong=["The field is stored in a file", "The field becomes a string", "The field is shared by all the objects of the class"],
  hint="The word says that the value can only be read after the object is created.",
  why="A readonly field gets its value once, when it is declared or in a constructor. Any later assignment is a compile error.")
Q("R6-24", "What does a recursive method need so that it stops?",
  right="A base case that returns without calling itself", wrong=["A static counter variable", "A loop around the call", "A second method that stops it"],
  hint="Each call must come closer to a case that needs no more calls.",
  why="A recursive method that always calls itself never ends. The base case is the simple situation in which it returns directly.")
Q("R6-25", "Fill in the blank with the condition of the base case.",
  code="static void CountDown(int n) {\n    if (n ___ 0) {\n        return;\n    }\n    Console.WriteLine(n);\n    CountDown(n - 1);\n}\n\n// in main:\nCountDown(3);", out="3 2 1",
  right="==", wrong=["<", ">", "!="],
  hint="The method must stop as soon as n reaches zero, without printing zero.",
  why="With n == 0 the method returns before it prints 0, so the output is 3, 2 and 1.")
Q("R6-26", "Fill in the blank with the expression that doubles each item.", code='int[] numbers = {1, 2, 3};\nvar doubled = numbers.Select(n => ___);\nConsole.WriteLine(string.Join(", ", doubled));', out="2, 4, 6",
  right="n * 2", wrong=["n * n", "n + 2", "2n"],
  hint="The expression after the arrow says what happens to each item.",
  why="n * 2 doubles each number. n * n squares it, n + 2 adds two, and 2n is not valid C#.")
Q("R6-27", "Which line makes the class Regex available?",
  right="using System.Text.RegularExpressions;", wrong=["using System.Regex;", "using System.Text.Regex;", "using System.RegularExpressions;"],
  hint="The namespace is inside System.Text, and its name is the long form of regular expressions.",
  why="Regex belongs to the namespace System.Text.RegularExpressions. The other namespaces do not exist.",
  verify={"mode": "template", "template": '{choice}\nConsole.WriteLine(Regex.IsMatch("aaa", "a+"));', "expected": "True"})
Q("R6-28", "Which structure fits a queue of jobs in which the oldest job is handled first?",
  right="Queue<T>, using Enqueue() and Dequeue()", wrong=["HashSet<T>", "A SortedDictionary whose keys are the job names", "A List that is always sorted from the largest item"],
  hint="Jobs enter at one end and leave at the other end.",
  why="A Queue removes from the front with Dequeue(), so the first job that came in is the first job that goes out.")
Q("R6-29", "What does this code print?", code='int[] counts = new int[3];\nfor (int i = 0; i < 6; i++) {\n    counts[i % 3]++;\n}\nConsole.WriteLine(string.Join(", ", counts));',
  right="2, 2, 2", wrong=["6, 0, 0", "0, 0, 6", "1, 2, 3"],
  hint="i % 3 gives the values 0, 1, 2, 0, 1, 2.",
  why="Each of the three positions is chosen twice by i % 3, so every counter ends with the value 2.")
Q("R6-30", "What does this code print?", code='var sb = new StringBuilder("Eden");\nsb.Insert(0, "Hi ");\nsb.Append("!");\nConsole.WriteLine(sb);',
  right="Hi Eden!", wrong=["Eden!", "Hi Eden", "!Hi Eden"],
  hint="Insert at the index 0 puts the text at the start, and Append puts it at the end.",
  why="Insert(0, \"Hi \") adds the text before Eden, and Append adds the exclamation mark at the end.")
Q("R6-31", "What does this code print?", code="int count = 0;\nAction step = () => count++;\nstep();\nstep();\nConsole.WriteLine(count);",
  right="2", wrong=["0", "1", "3"],
  hint="The lambda remembers the variable count. How often is it run?",
  why="The lambda changes the same variable count each time that it runs. It runs twice, so the value is 2.")
Q("R6-32", "This code compiles, but it crashes when it runs. What is the error?", code="static void CountDown(int n) {\n    Console.WriteLine(n);\n    CountDown(n - 1);\n}\n\n// in main:\nCountDown(3);",
  right="The method has no base case, so it calls itself until the stack overflows", wrong=["WriteLine cannot be used in a recursive method", "n must be a string", "The method must be called with two arguments"],
  hint="Ask where the calls would ever end.",
  why="Nothing stops the recursion, so the calls pile up until the program ends with a stack overflow.")

# ---- fixing code -----------------------------------------------------------------------------------------------------------
Q("R6-33", "The program should print Hello, World, but it does not compile. Which line fixes the last line?",
  code='static void Greet() {\n    Console.WriteLine("Hello, World");\n}\n\n// in main:\nGreat();', find="Great();", out="Hello, World",
  right="Greet();", wrong=["Great(0);", "greet();", "Greet;"],
  hint="Compare the name in the call with the name in the definition, including capital letters.",
  why="The method is defined as Greet, so it must be called as Greet(). C# is case-sensitive, and without the brackets nothing would run.")
Q("R6-34", "Fill in the missing line so that the method gives back the sum of its array.",
  code="static int Total(int[] values) {\n    int result = 0;\n    foreach (int v in values) {\n        result += v;\n    }\n    ___\n}\n\n// in main:\nConsole.WriteLine(Total(new[] {1, 2, 3}));", out="6",
  right="return result;", wrong=["Console.WriteLine(result);", "return v;", "return values;"],
  hint="The method must give a value back to the caller, not only show it.",
  why="return result; sends the sum 6 back to the call. A WriteLine would show the value, but the method would give nothing back, which the compiler refuses.")
Q("R6-35", "A program stores scores as pairs in a list, such as (\"Mia\", 90) and (\"Leo\", 75), and searches the whole list for a name each time. What should it use instead?",
  right="A Dictionary<string, int> that maps each name to its score", wrong=["A HashSet of the names", "A longer list", "One long string"],
  hint="The name is used to find the score.",
  why="A Dictionary finds a score directly by the name, without searching through the pairs.")
Q("R6-36", "This program was repaired. What does it print?",
  code="static double Average(int[] values) {\n    return (double) values.Sum() / values.Length;\n}\n\n// in main:\nConsole.WriteLine(Average(new[] {80, 90, 100}));",
  right="90", wrong=["270", "3", "90.0"],
  hint="The method returns a double. C# shows a double that has no decimal part without a decimal point.",
  why="The sum is 270 and the count is 3. The division gives the double 90, which C# prints as 90.")
Q("R6-37", "This code does not compile. What is the error?", code="using System.Utils;\n\nConsole.WriteLine(10);",
  right="There is no namespace called System.Utils", wrong=["WriteLine cannot take a number", "The using line must come after Console", "The number 10 must be written as a string"],
  hint="Look at the name of the namespace in the first line.",
  why="The compiler cannot find a namespace called System.Utils, so it reports an error in the using line.")
Q("R6-38", "This code does not compile. What is the error?", code='string count = "3";\nint total = count + 2;\nConsole.WriteLine(total);',
  right="The result of string + int is a string, which cannot be stored in an int", wrong=["WriteLine needs two arguments", "count must be a list", "The text must end with a semicolon"],
  hint="Check the type of the value on the right of the equals sign.",
  why='"3" + 2 joins the two values into the string "32". A string cannot be stored in an int variable, so the compiler reports that it cannot convert the type.')
Q("R6-39", "This code does not compile. What is the error?", code="int total = 0;\nforeach (int n in 5) {\n    total += n;\n}\nConsole.WriteLine(total);",
  right="The foreach loop walks over the number 5, which is not an array or a collection", wrong=["total must be a string", "foreach cannot be used with int", "+= is not allowed in a loop"],
  hint="A foreach loop needs something that can be walked through, such as an array or a list.",
  why="An int cannot be enumerated. The loop should use a counting for loop up to 5 or an array of numbers.")
Q("R6-40", "This program should print 5, but it prints nothing. What is the error?", code="static int Total(int a, int b) {\n    return a + b;\n}\n\n// in main:\nTotal(2, 3);",
  right="The result of Total(2, 3) is never printed", wrong=["return cannot give a number back", "The method needs a loop", "a and b must be strings"],
  verify={"mode": "stdout", "expected": ""},
  hint="Look at what the last line does with the value that the method returns.",
  why="The method returns 5, but the value is thrown away. The last line should be Console.WriteLine(Total(2, 3));.")
