from authoring import Q, OL

# ---- functions -------------------------------------------------------------------------------------------------------------
Q("R3-04", "Fill in the blank with the keyword that gives a value back from the function.", code="def double(n):\n    ___ n * 2\n\nprint(double(4))", out="8",
  right="return", wrong=["print", "give", "yield"],
  hint="The value must go back to the line that called the function.",
  why="return sends the value back to the caller, so print(double(4)) shows 8. print inside the function would show the value but give back None.")
Q("R3-05", "Fill in the blank with the parameter list of a function that adds two numbers.", code="def add(___):\n    return a + b\n\nprint(add(2, 3))", out="5",
  right="a, b", wrong=["a b", "a; b", "(a, b)"],
  hint="Two parameters are separated by one small symbol.",
  why="Parameters are separated by commas: def add(a, b). The other forms are not valid in a function definition.")
Q("R3-12", "This code crashes. What is the error?", code="def area(width, height):\n    return width * height\n\nprint(area(5))",
  right="The function needs two arguments, but it is called with one", wrong=["The function must be defined after the call", "return cannot be used with a multiplication", "area must be written with a capital letter"],
  hint="Compare the number of parameters with the number of values in the call.",
  why="area has two parameters, so the call needs two arguments. Python raises a TypeError for the missing one.")

# ---- strings ---------------------------------------------------------------------------------------------------------------
Q("R3-14", "What does this code print?", code='print("eden".upper())',
  right="EDEN", wrong=["Eden", "eden", "EDEn"], verify={"mode": "stdout"},
  hint="The method name says what happens to the letters.",
  why="upper() returns the text with every letter in capitals: EDEN.")
Q("R3-15", "Fill in the blank with the index of the first character of the text.", code='word = "Eden"\nprint(word[___])', out="E",
  right="0", wrong=["1", "-1", "4"],
  hint="Counting in Python starts at zero.",
  why="The first character has the index 0. The index -1 is the last character, and the index 4 does not exist in a text of four characters.")
Q("R3-16", "Fill in the blank with the method that removes the spaces at the start and the end of a text.", code='name = "  Mia  "\nprint(name.___() + "!")', out="Mia!",
  right="strip", wrong=["trim", "cut", "clean"],
  hint="Other languages call it trim, but Python uses a different word.",
  why="strip() removes spaces from both ends of a text, so the program prints Mia!.")
Q("R3-17", "Fill in the blank with the method that replaces a word in the text.", code='text = "I like cats"\nprint(text.___("cats", "dogs"))', out="I like dogs",
  right="replace", wrong=["swap", "change", "substitute"],
  hint="The method takes the old word first and the new word second.",
  why='replace("cats", "dogs") returns a new text in which cats is changed to dogs.')
Q("R3-21", "This code crashes. What is the error?", code='word = "cat"\nword[0] = "b"\nprint(word)',
  right="A text cannot be changed by assigning to one of its characters", wrong=["The index 0 does not exist in a text", "The new value must be a number", "The variable word must be created with a list"],
  hint="Texts in Python cannot be changed after they are created.",
  why="A str is immutable. To get bat, build a new text, for example with replace() or slicing.")
Q("R3-22", "This code crashes. What is the error?", code='word = "Eden"\nprint(word[4])',
  right="The text has the indexes 0 to 3, so the index 4 does not exist", wrong=["The index must be written in round brackets", "The index 4 is allowed only in a list", "The text must be turned into a number first"],
  hint="Count the characters and remember that the first index is 0.",
  why="Eden has four characters with the indexes 0, 1, 2 and 3. The index 4 raises an IndexError.")

# ---- collections -----------------------------------------------------------------------------------------------------------
Q("R3-26", "Fill in the blank with the method that adds an item at the end of the list.", code="scores = [10, 20]\nscores.___(30)\nprint(scores)", out="[10, 20, 30]",
  right="append", wrong=["add", "push", "insert"],
  hint="The method name means to attach something at the end.",
  why="append() adds one item at the end of a list. The method insert() needs a position as well.")
Q("R3-32", "What does this code print?", code='names = ["Mia", "Leo", "Ana"]\nfor i, name in enumerate(names):\n    print(i, name)',
  right="0 Mia 1 Leo 2 Ana", wrong=["1 Mia 2 Leo 3 Ana", "Mia 0 Leo 1 Ana 2", "0 Mia 0 Leo 0 Ana"],
  hint="enumerate() gives the position first and the item second. Counting starts at 0.",
  why="enumerate() pairs each item with its index, starting at 0, so the lines are 0 Mia, 1 Leo and 2 Ana.")

# ---- put the lines in order ------------------------------------------------------------------------------------------------
OL("R3-33", "Put the lines in the right order so that the program prints Strong.",
   ["level = 7", "if level > 5:", '    print("Strong")'], out="Strong",
   hint="A variable must exist before a condition can use it.",
   why="The variable level is created first, then the if statement tests it, and the print line belongs inside the if.")
OL("R3-34", "Put the lines in the right order so that the program prints Hello.",
   ["def greet():", '    return "Hello"', "message = greet()", "print(message)"], out="Hello",
   hint="A function must be defined before it is called.",
   why="The function is defined first, then it is called and its result is stored, and the result is printed last.")
OL("R3-35", "Put the lines in the right order so that the program prints [0, 1].",
   ["items = []", "for n in range(2):", "    items.append(n)", "print(items)"], out="[0, 1]",
   hint="The list must exist before the loop adds items to it, and it is printed after the loop.",
   why="The empty list is created first, the loop fills it, and print comes after the loop so that it shows the finished list.")
OL("R3-36", "Put the lines in the right order so that the program prints Hello, Eden.",
   ['name = "Eden"', 'greeting = "Hello, " + name', "print(greeting)"], out="Hello, Eden",
   hint="Each line uses a name that an earlier line created.",
   why="name is created first, greeting is built from it, and the greeting is printed last.")
OL("R3-37", "Put the lines in the right order so that the program prints 7.",
   ["total = 0", "for n in [3, 4]:", "    total += n", "print(total)"], out="7",
   hint="The total starts before the loop, and it is printed after the loop.",
   why="total is set to 0 once, the loop adds each number, and print shows the final sum after the loop.")
OL("R3-38", "Put the lines in the right order so that the program prints 10.",
   ["def double(n):", "    return n * 2", "result = double(5)", "print(result)"], out="10",
   hint="The function is defined, then called, and then its result is printed.",
   why="The definition comes first, the call stores 10 in result, and print shows it.")
OL("R3-39", "Put the lines in the right order so that the program prints 2.",
   ["numbers = [5, 2, 9]", "numbers.sort()", "print(numbers[0])"], out="2",
   hint="The list must be sorted before its first item is read.",
   why="After sort() the list is [2, 5, 9], so the first item numbers[0] is 2.")
OL("R3-40", "Put the lines in the right order so that the program prints 3.",
   ["count = 0", "while count < 3:", "    count += 1", "print(count)"], out="3",
   hint="The counter starts before the loop, changes inside it, and is printed after it.",
   why="count starts at 0, the loop raises it to 3, and print shows the final value after the loop ends.")
