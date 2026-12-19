from authoring import Q, OL

# ---- methods ---------------------------------------------------------------------------------------------------------------
Q("R3-04", "Fill in the blank with the keyword that gives a value back from the method.", code="static int Twice(int n) {\n    ___ n * 2;\n}\n\n// in main:\nConsole.WriteLine(Twice(4));", out="8",
  right="return", wrong=["print", "give", "yield"],
  hint="The value must go back to the line that called the method.",
  why="return sends the value back to the caller, so Console.WriteLine(Twice(4)) shows 8.")
Q("R3-05", "Fill in the blank with the parameter list of a method that adds two numbers.", code="static int Add(___) {\n    return a + b;\n}\n\n// in main:\nConsole.WriteLine(Add(2, 3));", out="5",
  right="int a, int b", wrong=["a, b", "int a; int b", "int a int b"],
  hint="C# needs the type of every parameter, and the parameters are separated by a comma.",
  why="Each parameter has its own type: int a, int b. The parameters are separated by a comma.")
Q("R3-08", "What does this code print?", code="static int Twice(int n) {\n    return n * 2;\n}\n\n// in main:\nConsole.WriteLine(Twice(Twice(3)));",
  right="12", wrong=["6", "9", "3"],
  hint="The inner call is worked out first, and its result is the argument of the outer call.",
  why="Twice(3) is 6, and Twice(6) is 12.")
Q("R3-09", "What does this code print?", code='static string Greet(string name = "Eden") {\n    return "Hello, " + name;\n}\n\n// in main:\nConsole.WriteLine(Greet() + " / " + Greet("Mia"));',
  right="Hello, Eden / Hello, Mia", wrong=["Hello, Eden / Hello, Eden", "Hello, Mia / Hello, Mia", "An error"],
  hint="A parameter with a default value is used only when the call gives no argument.",
  why="Greet() uses the default value Eden. Greet(\"Mia\") replaces the default with the given argument.")
Q("R3-10", "What does this code print?", code="static int total = 100;\nstatic void Add(int total) {\n    total = total + 5;\n}\n\n// in main:\nAdd(20);\nConsole.WriteLine(total);",
  right="100", wrong=["105", "25", "20"],
  hint="Inside Add the name total means the parameter, not the field.",
  why="The parameter total hides the field with the same name, and the change affects only the parameter. The field total keeps the value 100.")
Q("R3-12", "This code does not compile. What is the error?", code="static int Area(int width, int height) {\n    return width * height;\n}\n\n// in main:\nConsole.WriteLine(Area(5));",
  right="The method needs two arguments, but it is called with one", wrong=["The method must be defined after the call", "return cannot be used with a multiplication", "Area must be written with a small letter"],
  hint="Compare the number of parameters with the number of values in the call.",
  why="Area has two parameters, so the call needs two arguments. The compiler reports that no overload takes one argument.")

# ---- strings ---------------------------------------------------------------------------------------------------------------
Q("R3-15", "Fill in the blank with the index of the first character of the text.", code='string word = "Eden";\nConsole.WriteLine(word[___]);', out="E",
  right="0", wrong=["1", "-1", "4"],
  hint="Counting in C# starts at zero.",
  why="The first character has the index 0. The indexes -1 and 4 do not exist in a text of four characters.")
Q("R3-16", "Fill in the blank with the method that removes the spaces at the start and the end of a text.", code='string name = "  Mia  ";\nConsole.WriteLine(name.___() + "!");', out="Mia!",
  right="Trim", wrong=["Cut", "Clean", "Remove"],
  hint="The method name starts with a capital letter, as all the methods of the class string do.",
  why="Trim() removes spaces from both ends of a string, so the program prints Mia!.")
Q("R3-17", "Fill in the blank with the method that replaces a word in the text.", code='string text = "I like cats";\nConsole.WriteLine(text.___("cats", "dogs"));', out="I like dogs",
  right="Replace", wrong=["Change", "Swap", "Substitute"],
  hint="The method takes the old word first and the new word second.",
  why='Replace("cats", "dogs") returns a new string in which cats is changed to dogs.')
Q("R3-22", "This code compiles, but it crashes when it runs. What is the error?", code='string word = "Eden";\nConsole.WriteLine(word[4]);',
  right="The text has the indexes 0 to 3, so the index 4 does not exist", wrong=["The index must be a string", "word must be an array of numbers", "The brackets work only with a negative number"],
  hint="Count the characters and remember that the first index is 0.",
  why="Eden has four characters with the indexes 0, 1, 2 and 3. The index 4 throws an IndexOutOfRangeException.")

# ---- collections -----------------------------------------------------------------------------------------------------------
Q("R3-26", "Fill in the blank with the method that adds an item at the end of the list.", code='var scores = new List<int> { 10, 20 };\nscores.___(30);\nConsole.WriteLine(string.Join(", ", scores));', out="10, 20, 30",
  right="Add", wrong=["Append", "Push", "Insert"],
  hint="The method name is a very short English verb, written with a capital letter.",
  why="Add() adds one item at the end of a List. The method Insert() needs a position as well.")

# ---- put the lines in order ------------------------------------------------------------------------------------------------
OL("R3-33", "Put the lines in the right order so that the program prints Strong.",
   ["int level = 7;", "if (level > 5) {", '    Console.WriteLine("Strong");', "}"], out="Strong",
   hint="A variable must exist before a condition can use it, and the closing brace ends the if block.",
   why="The variable level is created first, then the if statement tests it, and the print line belongs inside the braces.")
OL("R3-34", "Put the lines in the right order so that the program prints Hello.",
   ["static string Greet() {", '    return "Hello";', "}", "Console.WriteLine(Greet());"], out="Hello",
   hint="A method is written first, with its closing brace, and then it is called.",
   why="The method is defined first, with its body inside the braces. The call that prints its result comes last.")
OL("R3-35", "Put the lines in the right order so that the program prints 0, 1.",
   ["var items = new List<int>();", "for (int n = 0; n < 2; n++) {", "    items.Add(n);", "}", 'Console.WriteLine(string.Join(", ", items));'], out="0, 1",
   hint="The list must exist before the loop adds items to it, and it is printed after the loop.",
   why="The empty list is created first, the loop fills it, and print comes after the loop so that it shows the finished list.")
OL("R3-36", "Put the lines in the right order so that the program prints Hello, Eden.",
   ['string name = "Eden";', 'string greeting = "Hello, " + name;', "Console.WriteLine(greeting);"], out="Hello, Eden",
   hint="Each line uses a name that an earlier line created.",
   why="name is created first, greeting is built from it, and the greeting is printed last.")
OL("R3-37", "Put the lines in the right order so that the program prints 7.",
   ["int total = 0;", "foreach (int n in new[] {3, 4}) {", "    total += n;", "}", "Console.WriteLine(total);"], out="7",
   hint="The total starts before the loop, and it is printed after the loop.",
   why="total is set to 0 once, the loop adds each number, and print shows the final sum after the loop.")
OL("R3-38", "Put the lines in the right order so that the program prints 10.",
   ["static int Twice(int n) {", "    return n * 2;", "}", "int result = Twice(5);", "Console.WriteLine(result);"], out="10",
   hint="The method is defined, then called, and then its result is printed.",
   why="The definition comes first, the call stores 10 in result, and WriteLine shows it.")
OL("R3-39", "Put the lines in the right order so that the program prints 2.",
   ["int[] numbers = { 5, 2, 9 };", "Array.Sort(numbers);", "Console.WriteLine(numbers[0]);"], out="2",
   hint="The array must be sorted before its first item is read.",
   why="After Array.Sort() the array is { 2, 5, 9 }, so the first item numbers[0] is 2.")
OL("R3-40", "Put the lines in the right order so that the program prints 3.",
   ["int count = 0;", "while (count < 3) {", "    count++;", "}", "Console.WriteLine(count);"], out="3",
   hint="The counter starts before the loop, changes inside it, and is printed after it.",
   why="count starts at 0, the loop raises it to 3, and WriteLine shows the final value after the loop ends.")
