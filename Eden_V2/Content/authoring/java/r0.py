from authoring import Q

Q("R0-03", "Which class is commonly used to read a line that the user types?",
  right="Scanner", wrong=["Printer", "Keyboard", "Typer"],
  hint="The class belongs to the package java.util, and its name says what it does to the input.",
  why="A Scanner reads input, for example new Scanner(System.in).nextLine() reads a line typed by the user.")
Q("R0-05", "Which symbol stores a value in a variable?",
  right="=", wrong=["==", ":", "->"],
  hint="One symbol puts a value into a name. A double symbol compares two values instead.",
  why="The single equals sign is the assignment operator: level = 7 stores 7 in level.")
Q("R0-06", "Which line stores the number 7 in an int variable called level?",
  right="int level = 7;", wrong=["level = 7 int;", "int level == 7;", "store level 7;"],
  hint="Java writes the type first, then the name, then the value.",
  why="A declaration has the type, the name, an equals sign and the value, and it ends with a semicolon.",
  verify={"mode": "template", "template": "{choice}\nSystem.out.println(level);", "expected": "7"})
Q("R0-07", "What does this code print?", code="int score = 12;\nSystem.out.println(score);",
  right="12", wrong=["score", "int score", "None"],
  hint="println shows the value that the variable holds, not its name.",
  why="The variable score holds 12, so System.out.println(score) shows 12.")
Q("R0-08", "Which keyword starts a decision in Java?",
  right="if", wrong=["when", "check", "decide"],
  hint="The keyword is only two letters long.",
  why="A decision starts with if, followed by a condition in round brackets.")
