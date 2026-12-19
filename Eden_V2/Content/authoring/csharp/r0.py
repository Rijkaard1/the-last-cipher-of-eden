from authoring import Q

Q("R0-03", "Which method reads a whole line that the user types?",
  right="Console.ReadLine()", wrong=["Console.Scan()", "Console.Input()", "Console.GetText()"],
  hint="The method belongs to the class Console, and its name says what it does with a line.",
  why="Console.ReadLine() waits for the user to type a line and returns it as a string.")
Q("R0-05", "Which symbol stores a value in a variable?",
  right="=", wrong=["==", ":", "->"],
  hint="One symbol puts a value into a name. A double symbol compares two values instead.",
  why="The single equals sign is the assignment operator: level = 7 stores 7 in level.")
Q("R0-06", "Which line stores the number 7 in an int variable called level?",
  right="int level = 7;", wrong=["level = 7 int;", "int level == 7;", "store level 7;"],
  hint="C# writes the type first, then the name, then the value.",
  why="A declaration has the type, the name, an equals sign and the value, and it ends with a semicolon.",
  verify={"mode": "template", "template": "{choice}\nConsole.WriteLine(level);", "expected": "7"})
Q("R0-08", "Which keyword starts a decision in C#?",
  right="if", wrong=["when", "check", "decide"],
  hint="The keyword is only two letters long.",
  why="A decision starts with if, followed by a condition in round brackets.")
