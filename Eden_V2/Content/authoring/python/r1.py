from authoring import Q

# ---- variables -------------------------------------------------------------------------------------------------------------
Q("R1-01", "With which kind of character can a variable name NOT begin?",
  right="A digit", wrong=["A letter", "An underscore", "A capital letter"],
  hint="Think of names such as 2fast. Python does not accept them.",
  why="A variable name may begin with a letter or an underscore, but never with a digit.")
Q("R1-02", "What does the equals sign do in the line score = 10?",
  right="It stores the value 10 in score", wrong=["It checks whether score is 10", "It subtracts 10 from score", "It prints score on the screen"],
  hint="Read the line from the right to the left: the value goes into the name.",
  why="A single equals sign is an assignment. It puts the value on its right into the name on its left.")
Q("R1-03", "Which of these is a valid variable name?",
  right="my_score", wrong=["my-score", "my score", "my.score"],
  hint="A Python name may contain letters, digits and underscores only.",
  why="Only my_score uses allowed characters. A hyphen, a space and a dot are not allowed inside a name.")
Q("R1-04", "A variable x holds 5. Then the line x = 9 runs. What does x hold afterwards?",
  right="9", wrong=["5", "14", "Both 5 and 9"],
  hint="A variable holds one value at a time.",
  why="An assignment replaces the old value. The old value 5 is lost, and x holds 9.")
Q("R1-05", "Which name is best for a variable that stores the score of a player?",
  right="player_score", wrong=["player_scor", "plyer_score", "player_scroe"],
  hint="Look for the name without a spelling mistake.",
  why="A good name is clear and spelled correctly. The other names contain a typing mistake, which causes errors later.")
Q("R1-06", "Fill in the blank to give the variable lives the value 10.", code="lives ___ 10\nprint(lives)", out="10",
  right="=", wrong=["==", "=>", "<-"],
  hint="One symbol puts a value into a name.",
  why="The single equals sign assigns the value. The other symbols compare, or are not valid in Python.")
Q("R1-07", "Fill in the blank so that the program adds 5 to points.", code="points = 20\npoints ___ 5\nprint(points)", out="25",
  right="+=", wrong=["=+", "++", "+"],
  hint="The operator must both add and store the result in the same variable.",
  why="points += 5 means points = points + 5. A plain + only calculates the sum and keeps nothing.")
Q("R1-08", "What does this code print?", code="x = 3\nx = x + 4\nx = x * 2\nprint(x)",
  right="14", wrong=["7", "24", "10"],
  hint="Follow the three lines in order and write down x after each one.",
  why="x becomes 3, then 3 + 4 = 7, then 7 * 2 = 14.")
Q("R1-09", "What does this code print?", code="a = 4\nb = a\na = 9\nprint(a, b)",
  right="9 4", wrong=["9 9", "4 9", "4 4"],
  hint="The line b = a copies the value at that moment. It does not link the two names.",
  why="b received the value 4 when it was copied. Changing a to 9 later does not change b.")
Q("R1-10", "This code crashes. What is the error?", code="total_points = 5\nprint(total_point)",
  right="The name in print is spelled differently from the name that was created",
  wrong=["print cannot show a number", "total_points must be written in capital letters", "The variable needs a type before its name"],
  hint="Compare the two names letter by letter.",
  why="The program created total_points but asks for total_point. Python raises a NameError for a name that does not exist.")

# ---- data types ------------------------------------------------------------------------------------------------------------
Q("R1-11", "What is the name of the Python data type for whole numbers?",
  right="int", wrong=["num", "whole", "integer"],
  hint="The name is a short form of the word integer.",
  why="Whole numbers have the type int. Python does not use the long word integer as a type name.")
Q("R1-12", "Which data type stores text in Python?",
  right="str", wrong=["text", "char", "string"],
  hint="The name is a short form of the word string.",
  why="Text has the type str. Python has no separate type for a single character.")
Q("R1-14", 'What is the data type of the value "42", written with quotation marks?',
  right="str", wrong=["int", "float", "bool"],
  hint="Quotation marks make a value text, whatever the characters are.",
  why='Everything between quotation marks is text, so "42" is a str, not a number.')
Q("R1-15", "What is the data type of the value True?",
  right="bool", wrong=["str", "int", "float"],
  hint="The type has only two possible values.",
  why="True and False belong to the type bool, which is short for boolean.")
Q("R1-16", "Fill in the blank with the type name of a whole number.", code="print(type(5) == ___)", out="True",
  right="int", wrong=["Int", "ints", "in"],
  hint="The type name is written in lower case and has three letters.",
  why="The type of a whole number is int. Python is case-sensitive, so Int is a different (unknown) name.")
Q("R1-17", 'Fill in the blank with the function that turns the text "5" into a number.', code='age = ___("5") + 1\nprint(age)', out="6",
  right="int", wrong=["str", "float", "chr"],
  hint="The result must be a whole number, so that 1 can be added to it.",
  why='int("5") gives the number 5, so the sum is 6. str() keeps text, and float() would give 6.0.')
Q("R1-18", "What does this code print?", code='print(5 + 5, "5" + "5")',
  right="10 55", wrong=["10 10", "55 55", "55 10"],
  hint="The operator + adds numbers but joins texts.",
  why='5 + 5 adds two numbers and gives 10. "5" + "5" joins two texts and gives 55.')
Q("R1-19", "What does this code print?", code="print(int(7.9), int(-2.5))",
  right="7 -2", wrong=["8 -3", "7 -3", "8 -2"],
  hint="int() does not round. It cuts off the decimal part.",
  why="int() removes the decimal part and moves towards zero, so 7.9 becomes 7 and -2.5 becomes -2.")

# ---- arithmetic ------------------------------------------------------------------------------------------------------------
Q("R1-21", "Which operator gives the remainder of a division?",
  right="%", wrong=["/", "//", "**"],
  hint="It is not the division symbol itself.",
  why="The percent sign is the remainder (modulo) operator: 17 % 5 gives 2.")
Q("R1-24", "Which expression gives 15 percent of the variable total?", code="",
  right="total * 0.15", wrong=["total + 0.15", "total / 15", "total % 15"],
  hint="15 percent means 0.15 of the whole.",
  why="Multiplying by 0.15 takes 15 percent of the total.",
  verify={"mode": "template", "template": "total = 200\nprint({choice})", "expected": "30.0"})
Q("R1-25", "Fill in the blank with the operator that gives the remainder of 17 divided by 5.", code="print(17 ___ 5)", out="2",
  right="%", wrong=["//", "/", "**"],
  hint="Seventeen contains three fives. What is left?",
  why="17 % 5 is 2, because 3 * 5 = 15 and 2 is left over.")
Q("R1-26", "Fill in the blank so that the addition is worked out first.", code="print(___ * 4)", out="20",
  right="(2 + 3)", wrong=["2 + 3", "2 * 3", "[2 + 3]"],
  hint="Brackets change the order in which the operators are worked out.",
  why="With round brackets the sum 2 + 3 = 5 is worked out first, and 5 * 4 = 20.")
Q("R1-27", "Fill in the blank so that lives increases by 1.", code="lives = 3\nlives ___ 1\nprint(lives)", out="4",
  right="+=", wrong=["=+", "++", "+"],
  hint="Python has a shorthand that adds a value to a variable and stores the result.",
  why="lives += 1 means lives = lives + 1. Python has no ++ operator that changes a variable.")

# ---- printing --------------------------------------------------------------------------------------------------------------
Q("R1-33", "Which characters surround a text in Python?",
  right="Quotation marks", wrong=["Square brackets", "Curly braces", "Angle brackets"],
  hint="A text starts and ends with the same kind of mark.",
  why='A text (string) is written between quotation marks, for example "Eden" or \'Eden\'.')
Q("R1-34", "Which statement prints the text Score: and then the number 40 on one line?",
  right='print("Score:", 40)', wrong=["print(Score:, 40)", 'print("Score: 40)', 'print("Score:" 40)'],
  hint="The text must be in quotation marks, and the two values are separated by a comma.",
  why="The comma between the two values makes print() show them on one line, separated by a space.",
  verify={"mode": "template", "template": "{choice}", "expected": "Score: 40"})
Q("R1-35", "Which statement prints the values 3 and 4 on the same line, separated by a space?",
  right="print(3, 4)", wrong=["print(3 4)", "print(3; 4)", "print(34)"],
  hint="Several values inside print() are separated by commas.",
  why="print(3, 4) shows 3 4. Without a comma the statement is not valid, and print(34) shows one number.",
  verify={"mode": "template", "template": "{choice}", "expected": "3 4"})
Q("R1-36", "Which statement prints an empty line?",
  right="print()", wrong=["print(0)", "print(1)", "print(,)"],
  hint="Nothing has to be put between the brackets.",
  why="print() without a value only moves to a new line. The other statements show a number or are not valid.",
  verify={"mode": "template", "template": "{choice}", "expected": ""})
Q("R1-37", "Fill in the blank to print the label Score: and the value of the variable.", code='score = 40\nprint("Score:", ___)', out="Score: 40",
  right="score", wrong=["Score", "scores", "'score'"],
  hint="Use the name of the variable exactly as it was created, without quotation marks.",
  why="score is the variable, so its value 40 is shown. Score is a different name, and 'score' would be the text score.")
Q("R1-38", "Which line is needed before the program can use math.sqrt()?", code="",
  right="import math", wrong=["import maths", "import sqrt", "import cmath"],
  hint="The module has the same name as the first part of math.sqrt.",
  why="The function sqrt belongs to the module math, so the program must import math first.",
  verify={"mode": "template", "template": "{choice}\nprint(math.sqrt(16))", "expected": "4.0"})
Q("R1-39", "Which statement stores the line of text typed by the user in a variable called name?",
  right="name = input()", wrong=["name = print()", "name = read()", "input = name()"],
  hint="One function waits for the user and gives back what was typed.",
  why="input() waits for the user to type a line and returns it as text, so it can be stored in name.")
Q("R1-40", "This code does not run. What is the error?", code='print("Welcome to Eden)',
  right="The closing quotation mark is missing", wrong=["print must be written with capital letters", "Welcome needs a colon after it", "The brackets must be square brackets"],
  hint="Look at the end of the text. Does every opening mark have a closing mark?",
  why="A text must end with the same quotation mark that started it. Python reports a syntax error.")
