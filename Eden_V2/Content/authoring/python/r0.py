from authoring import Q

Q("R0-04", "What does this code print?", code='print("Hello, Eden")',
  right="Hello, Eden", wrong=['"Hello, Eden"', "hello, eden", "print Hello, Eden"],
  hint="The quotation marks only show where the text starts and ends.",
  why="print() shows the text without the quotation marks: Hello, Eden.")
Q("R0-05", "Which symbol stores a value in a variable?",
  right="=", wrong=["==", ":", "->"],
  hint="One symbol puts a value into a name. A double symbol compares two values instead.",
  why="The single equals sign is the assignment operator: level = 7 stores 7 in level.")
Q("R0-06", "Which line stores the number 7 in a variable called level?",
  right="level = 7", wrong=["7 = level", "level == 7", "store level 7"],
  hint="The name of the variable is written first, on the left.",
  why="An assignment has the name on the left and the value on the right: level = 7.")
Q("R0-07", "What does this code print?", code="score = 12\nprint(score)",
  right="12", wrong=["score", "score = 12", "None"],
  hint="print() shows the value that the variable holds, not its name.",
  why="The variable score holds 12, so print(score) shows 12.")
Q("R0-08", "Which keyword starts a decision in Python?",
  right="if", wrong=["when", "check", "decide"],
  hint="The keyword is only two letters long.",
  why="A decision starts with if, followed by a condition and a colon.")
