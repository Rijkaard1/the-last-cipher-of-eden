from authoring import Q, OL

SWAP = "int t = nums[j]; nums[j] = nums[j + 1]; nums[j + 1] = t;"
SHOW = 'Console.WriteLine(string.Join(", ", nums));'

# ---- sorting ---------------------------------------------------------------------------------------------------------------
Q("R5-01", "How many swaps does this bubble sort make?",
  code="int[] nums = {3, 2, 1};\nint swaps = 0;\nfor (int i = 0; i < nums.Length; i++) {\n    for (int j = 0; j < nums.Length - 1 - i; j++) {\n        if (nums[j] > nums[j + 1]) {\n            " + SWAP + "\n            swaps++;\n        }\n    }\n}\nConsole.WriteLine(swaps);",
  right="3", wrong=["1", "2", "6"], verify={"mode": "stdout"},
  hint="Follow the array after each swap: {3, 2, 1} becomes {2, 3, 1}, and so on.",
  why="The swaps are 3,2 then 3,1 then 2,1. Three swaps are needed for an array that is in the opposite order.")
Q("R5-02", "Which result does this code give?", code='int[] nums = {4, 9, 1};\nConsole.WriteLine(string.Join(", ", nums.OrderByDescending(n => n)));',
  right="9, 4, 1", wrong=["1, 4, 9", "4, 9, 1", "9, 1, 4"], verify={"mode": "stdout"},
  hint="OrderByDescending puts the largest number first.",
  why="OrderByDescending sorts from the largest to the smallest, and string.Join writes the numbers with commas.")
Q("R5-03", "Fill in the blank with the method that sorts the array.", code="int[] nums = {5, 2, 8};\nArray.___(nums);\n" + SHOW, out="2, 5, 8",
  right="Sort", wrong=["Order", "Sorted", "Reverse"],
  hint="The method name is a short English verb, written with a capital letter.",
  why="Array.Sort() sorts an array in place. Array.Reverse() only turns the order around, and the other names do not exist.")
Q("R5-04", "Fill in the blank with the comparison that makes the bubble sort swap two neighbours.",
  code="int[] nums = {3, 1, 2};\nfor (int i = 0; i < nums.Length - 1; i++) {\n    for (int j = 0; j < nums.Length - 1 - i; j++) {\n        if (nums[j] ___ nums[j + 1]) {\n            " + SWAP + "\n        }\n    }\n}\n" + SHOW, out="1, 2, 3",
  right=">", wrong=["<", "==", "!="],
  hint="Two neighbours must be swapped when the left one is bigger.",
  why="With > the bigger number moves to the right, so the array ends in ascending order. With < the array would end in descending order.")
Q("R5-05", "Which loop makes one pass of a bubble sort through the array nums?",
  code="int[] nums = {3, 1, 2};\n...\n    if (nums[j] > nums[j + 1]) {\n        " + "(nums[j], nums[j + 1]) = (nums[j + 1], nums[j]);" + "\n    }\n}",
  right="for (int j = 0; j < nums.Length - 1; j++)", wrong=["for (int j = 0; j <= nums.Length; j++)", "for (int j = 1; j < nums.Length - 1; j++)", "for (int j = 0; j < nums.Length; j++)"],
  hint="Each round compares an item with the next one. The last item has no next one.",
  why="The loop must stop one place before the end because the code reads nums[j + 1]. Other loops miss a pair or read beyond the array.",
  verify={"mode": "template", "template": "int[] nums = {3, 1, 2};\n{choice} {\n    if (nums[j] > nums[j + 1]) {\n        " + "(nums[j], nums[j + 1]) = (nums[j + 1], nums[j]);" + "\n    }\n}\n" + SHOW, "expected": "1, 2, 3"})
Q("R5-06", "What does this code print?", code="int[] nums = {4, 1, 3};\nArray.Sort(nums);\n" + SHOW,
  right="1, 3, 4", wrong=["4, 1, 3", "4, 3, 1", "1, 4, 3"],
  hint="Array.Sort() puts the items in order, from the smallest to the largest.",
  why="Array.Sort() changes the array itself, so it becomes {1, 3, 4}, and string.Join() shows it with commas.")
Q("R5-07", "What does this code print?", code='string[] words = {"pear", "Zebra", "apple"};\nArray.Sort(words, StringComparer.Ordinal);\nConsole.WriteLine(string.Join(", ", words));',
  right="Zebra, apple, pear", wrong=["apple, pear, Zebra", "pear, Zebra, apple", "Zebra, pear, apple"],
  hint="The ordinal comparison compares the codes of the characters, and capital letters have smaller codes than small letters.",
  why="With the ordinal comparison every capital letter comes before every small letter, so Zebra is first. The default comparison of C# depends on the culture of the computer.")
Q("R5-08", "What does this code print?", code="int[] nums = {-5, 2, -1, 4};\nvar sorted = nums.OrderBy(n => Math.Abs(n));\nConsole.WriteLine(string.Join(\", \", sorted));",
  right="-1, 2, 4, -5", wrong=["-5, -1, 2, 4", "-1, 2, -5, 4", "4, 2, -1, -5"],
  hint="OrderBy looks at the key of each number, which is its absolute value here.",
  why="The absolute values are 1, 2, 4 and 5, so the order is -1, 2, 4, -5. The original numbers are kept.")
Q("R5-09", "This code should sort the array, but it prints 1, 1, 2. What is the error?",
  code="int[] nums = {3, 1, 2};\nfor (int i = 0; i < nums.Length - 1; i++) {\n    for (int j = 0; j < nums.Length - 1 - i; j++) {\n        if (nums[j] > nums[j + 1]) {\n            nums[j] = nums[j + 1];\n            nums[j + 1] = nums[j];\n        }\n    }\n}\n" + SHOW,
  right="The swap overwrites one item and loses its value", wrong=["The outer loop must start at 1", "The comparison must use ==", "The sort needs a second array"],
  verify={"mode": "stdout", "expected": "1, 1, 2"},
  hint="After the first assignment, what is left of the old value of nums[j]?",
  why="The first assignment destroys the old value, so the second assignment copies the new value back. A swap needs a helper variable.")
OL("R5-10", "Put the lines in the right order so that the first two numbers swap places.",
   ["int[] nums = {3, 1, 2};", "int t = nums[0];", "nums[0] = nums[1];", "nums[1] = t;", SHOW], out="1, 3, 2",
   hint="The old value of the first item must be saved before it is overwritten.",
   why="The first number is saved in t, the second number is copied to the first place, and the saved number is put in the second place.")

# ---- searching -------------------------------------------------------------------------------------------------------------
Q("R5-11", "Why does a binary search need a sorted array?",
  right="It decides which half to keep by comparing the target with the middle item", wrong=["It reads every item twice", "It can search numbers only", "It deletes the items that it has checked"],
  hint="Think about what the comparison with the middle item tells you.",
  why="In a sorted array, a target that is greater than the middle item can only be in the upper half. In an unsorted array this conclusion would be false.")
Q("R5-12", "An array has 100 items. How many steps does each search need in the worst case?",
  right="Linear search: 100 steps. Binary search: about 7 steps", wrong=["Linear search: 100 steps. Binary search: about 50 steps", "Linear search: 7 steps. Binary search: about 100 steps", "Linear search: 50 steps. Binary search: about 25 steps"],
  hint="A binary search halves the array at every step.",
  why="A linear search may look at every item. A binary search halves the array each time, and 100 can be halved about 7 times before one item is left.")
Q("R5-13", "Fill in the blank with the value that moves the lower bound after the middle item was too small.",
  code="int[] nums = {2, 4, 6, 8, 10};\nint low = 0, high = nums.Length - 1, target = 8;\nwhile (low <= high) {\n    int mid = (low + high) / 2;\n    if (nums[mid] == target) {\n        Console.WriteLine(mid); break;\n    } else if (nums[mid] < target) {\n        low = ___;\n    } else {\n        high = mid - 1;\n    }\n}", out="3",
  right="mid + 1", wrong=["mid + 2", "high + 1", "nums.Length"],
  hint="The middle item itself has already been checked, so the new bound starts after it.",
  why="After a middle item that is too small, the search continues from the next position, mid + 1. The other values skip the target or leave the array.")
Q("R5-14", "Which loop searches the array for the target and stops at the first match?",
  code="int[] nums = {4, 9, 7};\nint target = 7;\n...\n    if (nums[i] == target) {\n        Console.WriteLine(i);\n        break;\n    }\n}",
  right="for (int i = 0; i < nums.Length; i++)", wrong=["for (int i = 0; i < nums.Length - 1; i++)", "for (int i = 1; i < nums.Length - 1; i++)", "for (int i = nums.Length; i > 0; i--)"],
  hint="The loop must visit every position, including the last one.",
  why="This loop visits all the positions 0, 1 and 2. The other loops miss the last item or start beyond the end of the array.",
  verify={"mode": "template", "template": "int[] nums = {4, 9, 7};\nint target = 7;\n{choice} {\n    if (nums[i] == target) {\n        Console.WriteLine(i);\n        break;\n    }\n}", "expected": "2"})
Q("R5-15", "What does this code print?",
  code='static int Find(int[] items, int target) {\n    for (int i = 0; i < items.Length; i++) {\n        if (items[i] == target) return i;\n    }\n    return -1;\n}\n\n// in main:\nConsole.WriteLine(Find(new[] {5, 8, 3}, 3) + " " + Find(new[] {5, 8, 3}, 9));',
  right="2 -1", wrong=["3 -1", "2 0", "0 -1"],
  hint="The method returns the position of the target, or -1 when the target is not found.",
  why="The number 3 is at the position 2. The number 9 is not in the array, so the method returns -1.")
Q("R5-16", "Which positions does this binary search visit?",
  code='int[] nums = {1, 3, 5, 7, 9, 11, 13};\nint low = 0, high = 6;\nwhile (low <= high) {\n    int mid = (low + high) / 2;\n    Console.Write(mid + " ");\n    if (nums[mid] == 11) break;\n    else if (nums[mid] < 11) low = mid + 1;\n    else high = mid - 1;\n}',
  right="3 5", wrong=["3 4 5", "6", "5"], verify={"mode": "stdout"},
  hint="The first middle position is (0 + 6) / 2.",
  why="The middle position 3 holds 7, which is too small, so low becomes 4. The next middle position is 5, which holds 11, and the search ends.")
Q("R5-17", "This binary search returns -1 for the number 5, although the number is in the array. Which line fixes it?",
  code="static int Search(int[] nums, int target) {\n    int low = 0, high = nums.Length - 1;\n    while (low < high) {\n        int mid = (low + high) / 2;\n        if (nums[mid] == target) return mid;\n        else if (nums[mid] < target) low = mid + 1;\n        else high = mid - 1;\n    }\n    return -1;\n}\n// in main:\nConsole.WriteLine(Search(new[] {1, 3, 5}, 5));",
  find="    while (low < high) {", out="2",
  right="    while (low <= high) {", wrong=["    while (low > high) {", "    while (low != high) {", "    while (low <= high - 1) {"],
  hint="Check what happens when low and high point to the same item.",
  why="With low < high the loop stops when only one item is left, without checking it. The condition low <= high also checks the last item.")
OL("R5-18", "Put the lines in the right order so that the program prints the new value of low.",
   ["int[] nums = {2, 4, 6, 8, 10};", "int low = 0, high = 4;", "int mid = (low + high) / 2;", "if (nums[mid] < 8) low = mid + 1;", "Console.WriteLine(low);"], out="3",
   hint="The bounds must exist before the middle is calculated, and the middle before the comparison.",
   why="The array and the bounds are created, the middle is found, the comparison moves the lower bound, and WriteLine shows the result.")

# ---- errors ----------------------------------------------------------------------------------------------------------------
Q("R5-19", "What is the name of the exception that C# throws for an integer division by zero?",
  right="DivideByZeroException", wrong=["ZeroDivisionError", "ArithmeticFault", "FormatException"],
  hint="The name says what was divided and what was wrong.",
  why="Dividing an int by zero throws a DivideByZeroException. A FormatException is thrown for text that is not a number.",
  verify={"mode": "template", "template": 'int zero = 0;\ntry {\n    int x = 1 / zero;\n} catch ({choice} e) {\n    Console.WriteLine("caught");\n}', "expected": "caught"})
Q("R5-20", "What does the try and catch construct do?",
  right="It runs code and handles an exception if one happens", wrong=["It repeats code until it succeeds", "It prevents every exception from happening", "It turns all exceptions into warnings that stop the program"],
  hint="One part tries something, and the other part reacts if it fails.",
  why="The code in try runs normally. If it throws the exception that catch names, the catch block runs and the program can go on.")
Q("R5-21", "Fill in the blank with the keyword that handles the exception.", code='int zero = 0;\ntry {\n    Console.WriteLine(10 / zero);\n} ___ (DivideByZeroException e) {\n    Console.WriteLine("Cannot divide by zero");\n}', out="Cannot divide by zero",
  right="catch", wrong=["except", "handle", "else"],
  hint="Python uses another word, but C# uses the word that means to catch a ball.",
  why="C# uses catch to handle an exception. The word except belongs to Python.")
Q("R5-22", "What does this code print?", code='int zero = 0;\ntry {\n    int result = 10 / zero;\n    Console.WriteLine("Done");\n} catch (DivideByZeroException e) {\n    Console.WriteLine("Cannot divide");\n}',
  right="Cannot divide", wrong=["Done", "Cannot divide Done", "An error"],
  hint="The exception happens before the line with Done.",
  why="The division throws the exception, so the rest of the try block is skipped and the catch block prints Cannot divide.")
Q("R5-23", "What does this code print?", code='static string Test() {\n    try {\n        return "try";\n    } finally {\n        Console.WriteLine("finally");\n    }\n}\n\n// in main:\nConsole.WriteLine(Test());',
  right="finally try", wrong=["try", "try finally", "finally"],
  hint="The finally block always runs, even when return is used.",
  why="Before the method returns, the finally block runs and prints finally. Then the returned text try is printed by the last line.")
Q("R5-24", "This code still crashes. What is the error?", code='try {\n    int number = int.Parse("abc");\n} catch (DivideByZeroException e) {\n    Console.WriteLine("Bad number");\n}',
  right="The handler catches DivideByZeroException, but int.Parse throws FormatException", wrong=["int.Parse cannot be used inside try", "The WriteLine line must come before try", "The text abc must be in square brackets"],
  hint="Compare the kind of exception that happens with the kind that the handler names.",
  why='int.Parse("abc") throws a FormatException, but the handler only catches DivideByZeroException, so the exception goes on and the program stops.')
Q("R5-25", "This code prints 30 without any message, although one score is not a number. What is the problem?",
  code='string[] scores = {"10", "20", "x"};\nint total = 0;\nforeach (string s in scores) {\n    try {\n        total += int.Parse(s);\n    } catch (FormatException e) {\n    }\n}\nConsole.WriteLine(total);',
  right="The handler is empty, so the error is hidden and the program continues", wrong=["The loop must start at 1", "total must be a string", "The array must be sorted first"],
  verify={"mode": "stdout", "expected": "30"},
  hint="Look at what the handler does when the exception happens.",
  why="The empty catch block hides the exception. The wrong value is skipped silently, so nobody learns that the data is bad. The handler should report or log the problem.")
Q("R5-26", "This code crashes. What is the error?", code='int age = int.Parse("twenty");\nConsole.WriteLine("Age: " + age);',
  right="int.Parse cannot convert the text twenty, and the exception is not handled", wrong=["WriteLine cannot show a text and a number together", "age must be created before this line", "The text must be written in capital letters"],
  hint="Ask whether the text can be read as a number.",
  why="The text twenty contains no digits, so int.Parse throws a FormatException. User input should be checked with int.TryParse or placed inside try and catch.")
Q("R5-27", "This code compiles, but it crashes when it runs. What is the error?", code='string text = System.IO.File.ReadAllText("missing_notes.txt");\nConsole.WriteLine(text);',
  right="The file does not exist, and the program does not handle the failure", wrong=["A file can only be opened for writing", "ReadAllText needs a number", "File cannot be used with a text"],
  hint="Think about what ReadAllText needs in order to succeed.",
  why="ReadAllText throws a FileNotFoundException for a file that is not there. The program should catch it or check that the file exists.")
Q("R5-28", "This code prints a general message that does not explain the problem. Which line gives a helpful message?",
  code='static int Withdraw(int balance, int amount) {\n    if (amount > balance) {\n        throw new ArgumentException();\n    }\n    return balance - amount;\n}\n\n// in main:\ntry { Withdraw(10, 50); }\ncatch (ArgumentException e) { Console.WriteLine("Error: " + e.Message); }',
  find="        throw new ArgumentException();", out="Error: Not enough money",
  right='        throw new ArgumentException("Not enough money");', wrong=['        throw new ArgumentException["Not enough money"];', '        throw "Not enough money";', '        throw new Exception("Not enough money");'],
  hint="The message belongs inside the brackets after the name of the exception.",
  why='ArgumentException("Not enough money") carries a message that the handler can print. The other forms are invalid or throw an exception that the handler does not catch.')

# ---- data handling ---------------------------------------------------------------------------------------------------------
Q("R5-29", "Which way reads a text file safely?",
  right="A using statement that opens the file and closes it by itself", wrong=["A while (true) loop that reads until an exception happens", "A static field that keeps the file open", "A WriteLine that shows the name of the file"],
  hint="One construct closes the file by itself, even when an exception happens.",
  why="The using statement closes the file automatically when the block ends. A file that is opened and not closed can stay locked.")
Q("R5-30", "Which call opens a file for writing so that new text is added to the end and the old text is kept?",
  right='new StreamWriter("log.txt", true)', wrong=['new StreamWriter("log.txt")', 'new StreamWriter("log.txt", false)', 'new StreamReader("log.txt")'],
  hint="The second argument tells the writer whether to append.",
  why="The value true is the append mode. Without it, or with false, the old content is erased, and a StreamReader can only read.",
  verify={"mode": "template", "template": 'using System.IO;\nFile.WriteAllText("log.txt", "a");\nusing (var w = {choice}) { w.Write("b"); }\nConsole.WriteLine(File.ReadAllText("log.txt"));', "expected": "ab"})
Q("R5-31", "Fill in the blank with the class that reads text from a file.",
  code='using System.IO;\nFile.WriteAllText("data.txt", "hi");\nusing (var r = new ___("data.txt")) {\n    Console.WriteLine(r.ReadLine());\n}', out="hi",
  right="StreamReader", wrong=["StreamWriter", "FileReader", "TextScanner"],
  hint="The class name says that it reads a stream.",
  why="StreamReader reads text from a file. A StreamWriter writes to a file, and the other names are not C# classes.")
Q("R5-32", "Fill in the blank with the method that splits a line into its parts.", code='string line = "Mia,90,Red";\nstring[] parts = line.___(",");\nConsole.WriteLine(parts[1]);', out="90",
  right="Split", wrong=["Divide", "Cut", "Join"],
  hint="The method returns an array of the parts between the commas.",
  why='Split(",") breaks the text at every comma and gives the array {"Mia", "90", "Red"}, so parts[1] is 90.')
Q("R5-35", "Which structure is best for finding a player quickly by an id number?",
  right="A Dictionary that maps each id to its player", wrong=["A List that is searched from the start every time", "A HashSet of the player names", "An array of all the players"],
  hint="The id is used as a key to look up a value.",
  why="A Dictionary finds a value by its key in almost constant time. A list would have to be searched item by item.")
Q("R5-36", "Which call gives the collection without the duplicate names of the list names?",
  right="new HashSet<string>(names)", wrong=["new List<string>(names)", "names.Sort()", "names.Count"],
  hint="Think of the collection that keeps each value only once.",
  why="A HashSet keeps only one copy of each value, so new HashSet<string>(names) removes the duplicates.",
  verify={"mode": "template", "template": 'var names = new List<string> { "Ann", "Bo", "Ann" };\nConsole.WriteLine(({choice}).Count());', "expected": "2"})
Q("R5-39", "What does this code print?",
  code='string text = "Mia,90\\nLeo,75\\nAna,85";\nint total = 0;\nforeach (string line in text.Split(\'\\n\')) {\n    total += int.Parse(line.Split(\',\')[1]);\n}\nConsole.WriteLine(total);',
  right="250", wrong=["165", "85", "90"],
  hint="The code adds the second part of every line.",
  why="The numbers 90, 75 and 85 are added. Their sum is 250.")
Q("R5-40", "This code crashes. What is the error?",
  code="var nums = new List<int> { 1, 2, 3, 4 };\nforeach (int n in nums) {\n    if (n == 2) {\n        nums.Remove(n);\n    }\n}\nConsole.WriteLine(string.Join(\", \", nums));",
  right="The list is changed while the loop goes through it", wrong=["Remove cannot be used on numbers", "A List cannot hold four items", "The loop variable n must be a string"],
  hint="Look at what the loop body does to the list that the loop is reading.",
  why="Changing a list during a foreach loop makes the enumerator throw an InvalidOperationException. Loop over a copy, or use RemoveAll.")
