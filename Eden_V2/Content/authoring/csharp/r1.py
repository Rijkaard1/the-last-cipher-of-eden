from authoring import Q

# ---- variables -------------------------------------------------------------------------------------------------------------
Q("R1-01", "With which kind of character can a variable name NOT begin?",
  right="A digit", wrong=["A letter", "An underscore", "A capital letter"],
  hint="Think of names such as 2fast. C# does not accept them.",
  why="A variable name may begin with a letter or an underscore, but never with a digit.")
Q("R1-02", "What does the equals sign do in the line score = 10;?",
  right="It stores the value 10 in score", wrong=["It checks whether score is 10", "It subtracts 10 from score", "It prints score on the screen"],
  hint="Read the line from the right to the left: the value goes into the name.",
  why="A single equals sign is an assignment. It puts the value on its right into the name on its left.")
Q("R1-03", "Which of these is a valid variable name?",
  right="my_score", wrong=["my-score", "my score", "my.score"],
  hint="A C# name may contain letters, digits and underscores only.",
  why="Only my_score uses allowed characters. A hyphen, a space and a dot are not allowed inside a name.",
  verify={"mode": "template", "template": "int {choice} = 5;\nConsole.WriteLine({choice});", "expected": "5"})
Q("R1-04", "A variable x holds 5. Then the line x = 9; runs. What does x hold afterwards?",
  right="9", wrong=["5", "14", "Both 5 and 9"],
  hint="A variable holds one value at a time.",
  why="An assignment replaces the old value. The old value 5 is lost, and x holds 9.")
Q("R1-05", "Which name is best for a variable that stores the score of a player?",
  right="playerScore", wrong=["playerScor", "plyerScore", "playerScroe"],
  hint="Look for the name without a spelling mistake.",
  why="A good name is clear and spelled correctly. The other names contain a typing mistake, which causes errors later.")
Q("R1-06", "Fill in the blank to give the variable lives the value 10.", code="int lives ___ 10;\nConsole.WriteLine(lives);", out="10",
  right="=", wrong=["==", "=>", "<-"],
  hint="One symbol puts a value into a name.",
  why="The single equals sign assigns the value. The other symbols compare, or are not valid in this place.")
Q("R1-07", "Fill in the blank so that the program adds 5 to points.", code="int points = 20;\npoints ___ 5;\nConsole.WriteLine(points);", out="25",
  right="+=", wrong=["=+", "++", "+"],
  hint="The operator must both add and store the result in the same variable.",
  why="points += 5 means points = points + 5. A plain + only calculates the sum, and C# refuses it as a statement.")
Q("R1-08", "What does this code print?", code="int x = 3;\nx = x + 4;\nx = x * 2;\nConsole.WriteLine(x);",
  right="14", wrong=["7", "24", "10"],
  hint="Follow the three lines in order and write down x after each one.",
  why="x becomes 3, then 3 + 4 = 7, then 7 * 2 = 14.")
Q("R1-09", "What does this code print?", code='int a = 4;\nint b = a;\na = 9;\nConsole.WriteLine(a + " " + b);',
  right="9 4", wrong=["9 9", "4 9", "4 4"],
  hint="The line int b = a; copies the value at that moment. It does not link the two names.",
  why="b received the value 4 when it was copied. Changing a to 9 later does not change b.")
Q("R1-10", "This code does not compile. What is the error?", code="int totalPoints = 5;\nConsole.WriteLine(totalPoint);",
  right="The name in WriteLine is spelled differently from the name that was created",
  wrong=["WriteLine cannot show a number", "totalPoints must be written in capital letters", "The variable needs a semicolon before its name"],
  hint="Compare the two names letter by letter.",
  why="The program created totalPoints but asks for totalPoint. The compiler reports a name that does not exist.")

# ---- data types ------------------------------------------------------------------------------------------------------------
Q("R1-11", "Which data type stores a whole number such as 42?",
  right="int", wrong=["string", "double", "bool"],
  hint="The name is a short form of the word integer.",
  why="int stores whole numbers. double is for numbers with a decimal part.")
Q("R1-12", "Which data type stores text in C#?",
  right="string", wrong=["text", "char", "str"],
  hint="The name is written in lower case, and it is the word that means a series of characters.",
  why="Text has the type string. The type char stores only one character.")
Q("R1-16", "Fill in the blank with the type name of a whole number.", code="___ count = 5;\nConsole.WriteLine(count);", out="5",
  right="int", wrong=["Int", "ints", "in"],
  hint="The type name is written in lower case and has three letters.",
  why="The type of a whole number is int. C# is case-sensitive, so Int is a different (unknown) name.")
Q("R1-17", 'Fill in the blank with the method that turns the text "5" into a number.', code='string text = "5";\nint age = ___(text) + 1;\nConsole.WriteLine(age);', out="6",
  right="int.Parse", wrong=["int.ToString", "string.Parse", "Integer.Parse"],
  hint="The method belongs to the type int and has the word parse in its name.",
  why='int.Parse("5") gives the number 5, so the sum is 6. The other names do not exist or do the opposite.')
Q("R1-21", "Which operator gives the remainder of a division?",
  right="%", wrong=["/", "*", "&"],
  hint="It is not the division symbol itself.",
  why="The percent sign is the remainder (modulo) operator: 17 % 5 gives 2.")
Q("R1-22", "What does this code print?", code="Console.WriteLine(8 + 2 * 3);",
  right="14", wrong=["30", "16", "24"], verify={"mode": "stdout"},
  hint="Multiplication is worked out before addition.",
  why="2 * 3 = 6 is calculated first, and then 8 + 6 = 14.")
Q("R1-23", "What does this code print?", code="Console.WriteLine(9 / 2);",
  right="4", wrong=["4.5", "5", "4.0"], verify={"mode": "stdout"},
  hint="Both numbers are whole numbers. What type does the result have?",
  why="The division of two int values gives an int, and the decimal part .5 is dropped.")
Q("R1-24", "Which expression gives 15 percent of the double variable total?",
  right="total * 0.15", wrong=["total + 0.15", "total / 15", "total % 15"],
  hint="15 percent means 0.15 of the whole.",
  why="Multiplying by 0.15 takes 15 percent of the total.",
  verify={"mode": "template", "template": "double total = 200;\nConsole.WriteLine({choice});", "expected": "30"})
Q("R1-25", "Fill in the blank with the operator that gives the remainder of 17 divided by 5.", code="Console.WriteLine(17 ___ 5);", out="2",
  right="%", wrong=["/", "*", "-"],
  hint="Seventeen contains three fives. What is left?",
  why="17 % 5 is 2, because 3 * 5 = 15 and 2 is left over.")
Q("R1-26", "Fill in the blank so that the addition is worked out first.", code="Console.WriteLine(___ * 4);", out="20",
  right="(2 + 3)", wrong=["2 + 3", "2 * 3", "[2 + 3]"],
  hint="Brackets change the order in which the operators are worked out.",
  why="With round brackets the sum 2 + 3 = 5 is worked out first, and 5 * 4 = 20.")
Q("R1-27", "Fill in the blank so that lives increases by 1.", code="int lives = 3;\nlives ___ 1;\nConsole.WriteLine(lives);", out="4",
  right="+=", wrong=["=+", "++", "+"],
  hint="C# has a shorthand that adds a value to a variable and stores the result.",
  why="lives += 1 means lives = lives + 1. The form lives ++ 1 is not valid, because ++ takes only one operand.")
Q("R1-31", "What does this code print?", code="int x = 2;\nx += 3;\nx *= 2;\nConsole.WriteLine(x);",
  right="10", wrong=["5", "7", "16"],
  hint="Follow the lines in order and write down x after each one.",
  why="x becomes 2, then 2 + 3 = 5, then 5 * 2 = 10.")

# ---- printing --------------------------------------------------------------------------------------------------------------
Q("R1-33", "Which characters surround a text (a string) in C#?",
  right="Double quotation marks", wrong=["Single quotation marks", "Square brackets", "Curly braces"],
  hint="Single quotation marks are used for something smaller.",
  why='A string is written between double quotation marks, for example "Eden". Single quotation marks are for one char, such as \'E\'.')
Q("R1-34", "Which statement prints the text Score: and then the number 40 on one line?",
  right='Console.WriteLine("Score: " + 40);', wrong=['Console.WriteLine("Score: " 40);', "Console.WriteLine(Score: + 40);", 'Console.WriteLine("Score: + 40);'],
  hint="The text must be in quotation marks, and + joins the text and the number.",
  why="The operator + joins a text and a number into one text, so the line shows Score: 40.",
  verify={"mode": "template", "template": "{choice}", "expected": "Score: 40"})
Q("R1-35", "Which statement prints the values 3 and 4 on the same line, separated by a space?",
  right='Console.WriteLine(3 + " " + 4);', wrong=["Console.WriteLine(3 + ' ' + 4);", 'Console.WriteLine(3 + "" + 4);', 'Console.WriteLine(3 + " " - 4);'],
  hint="A space is a text of its own, written between double quotation marks.",
  why="3 + \" \" + 4 builds the text 3 4. With single quotation marks the space is a char with a number value, and the sum is printed instead.",
  verify={"mode": "template", "template": "{choice}", "expected": "3 4"})
Q("R1-36", "Which statement prints an empty line?",
  right="Console.WriteLine();", wrong=["Console.WriteLine(0);", "Console.WriteLine(1);", "Console.WriteLine(,);"],
  hint="Nothing has to be put between the brackets.",
  why="WriteLine() without a value only moves to a new line. The other statements show a number or are not valid.",
  verify={"mode": "template", "template": "{choice}", "expected": ""})
Q("R1-37", "Fill in the blank to print the label Score: and the value of the variable.", code='int score = 40;\nConsole.WriteLine("Score: " + ___);', out="Score: 40",
  right="score", wrong=["Score", "scores", '"score"'],
  hint="Use the name of the variable exactly as it was created, without quotation marks.",
  why='score is the variable, so its value 40 is shown. Score is a different name, and "score" would be the text score.')
Q("R1-38", "Which line is needed before the program can use the class StringBuilder?",
  right="using System.Text;", wrong=["using System.Texts;", "using Text.System;", "import System.Text;"],
  hint="The class StringBuilder belongs to the namespace System.Text.",
  why="A class outside the default namespaces must be made available with a using line and its full namespace. StringBuilder is in System.Text.",
  verify={"mode": "template", "template": '{choice}\nvar sb = new StringBuilder("hi");\nConsole.WriteLine(sb);', "expected": "hi"})
Q("R1-39", "Which statement reads the whole line that the user types into a variable called name?",
  right="string name = Console.ReadLine();", wrong=["string name = Console.Read();", "string name = Console.Input();", "string name = Console.ReadLn();"],
  hint="The method name says that it reads a line.",
  why="Console.ReadLine() returns the whole line as a string. Console.Read() reads only one character and returns a number.")
Q("R1-40", "This code does not compile. What is the error?", code='Console.WriteLine("Welcome to Eden);',
  right="The closing quotation mark is missing", wrong=["WriteLine must be written with capital letters", "Welcome needs a semicolon after it", "The brackets must be square brackets"],
  hint="Look at the end of the text. Does every opening mark have a closing mark?",
  why="A string must end with the same kind of quotation mark that started it. The compiler reports a newline in the constant.")
