from authoring import Q

# ---- conditions ------------------------------------------------------------------------------------------------------------
Q("R2-01", "Which keyword is used for the other branch of an if statement?",
  right="else", wrong=["other", "otherwise", "then"],
  hint="The word is the same as in everyday English: if this, ..., else that.",
  why="The else branch runs when the condition of the if statement is false.")
Q("R2-02", "Which operator checks whether two values are equal?",
  right="==", wrong=["=", "=>", "!="],
  hint="A single equals sign is already used for storing a value.",
  why="The double equals sign compares two values. The single equals sign stores a value in a variable.")
Q("R2-03", "Which operator means not equal to?",
  right="!=", wrong=["<>", "=!", "!=="],
  hint="The operator begins with an exclamation mark.",
  why="Python writes not equal to as !=. The operator <> existed in very old versions only.")
Q("R2-04", "What is the result of the comparison in this code?", code="print(5 >= 5)",
  right="True", wrong=["False", "5", "An error"], verify={"mode": "stdout"},
  hint="The operator >= means greater than or equal to.",
  why="Five is equal to five, so the comparison 5 >= 5 is True.")
Q("R2-05", "What is the result of the expression in this code?", code="print(3 > 2 and 2 > 5)",
  right="False", wrong=["True", "3", "An error"], verify={"mode": "stdout"},
  hint="With and, both parts must be true.",
  why="3 > 2 is True, but 2 > 5 is False. With and, one false part makes the whole expression False.")
Q("R2-06", "What is the result of the expression in this code?", code="print(3 > 5 or 5 > 3)",
  right="True", wrong=["False", "3", "An error"], verify={"mode": "stdout"},
  hint="With or, one true part is enough.",
  why="3 > 5 is False, but 5 > 3 is True. With or, one true part makes the whole expression True.")
Q("R2-07", "Fill in the blank so that an age of 18 or more prints Adult.", code='age = 18\nif age ___ 18:\n    print("Adult")', out="Adult",
  right=">=", wrong=[">", "<", "!="],
  hint="The age 18 itself must be accepted.",
  why="The operator >= accepts 18 and every greater number. The operator > would refuse 18 itself.")
Q("R2-08", "Fill in the blank so that both conditions must be true.", code='has_ticket = True\nis_adult = False\nif has_ticket ___ is_adult:\n    print("Enter")\nelse:\n    print("Wait")', out="Wait",
  right="and", wrong=["or", "&&", "plus"],
  hint="Both parts must be true before the player may enter.",
  why="With and, the condition is true only when both parts are true. Python writes and, not &&.")
Q("R2-09", "Fill in the blank with the keyword for a second condition that is checked only after the first one failed.",
  code='n = 5\nif n > 0:\n    print("positive")\n___ n < 0:\n    print("negative")\nelse:\n    print("zero")', out="positive",
  right="elif", wrong=["else if", "elseif", "if"],
  hint="Python joins the two words into one short word.",
  why="Python writes else if as elif. With a second if, the next condition would be checked even after the first one succeeded.")
Q("R2-10", "Fill in the blank with the word that reverses a condition.", code='raining = False\nif ___ raining:\n    print("Go outside")', out="Go outside",
  right="not", wrong=["!", "no", "-"],
  hint="Python uses a word, not a symbol, to reverse a condition.",
  why="not reverses a condition: not False is True. Python has no ! operator for this.")
Q("R2-11", "What does this code print?", code='limit = 18\nage = 18\nif age < limit:\n    print("Child")\nelse:\n    print("Adult")',
  right="Adult", wrong=["Child", "Child Adult", "Nothing"],
  hint="Check whether 18 is less than 18.",
  why="18 is not less than 18, so the condition is false and the else branch prints Adult.")
Q("R2-12", "What does this code print?", code='temp = 25\nif temp > 30:\n    print("Hot")\nelif temp > 20:\n    print("Warm")\nelse:\n    print("Cold")',
  right="Warm", wrong=["Hot", "Cold", "Hot Warm"],
  hint="The branches are checked from the top. Stop at the first condition that is true.",
  why="25 is not greater than 30, but it is greater than 20, so only the elif branch runs and prints Warm.")
Q("R2-13", "What does this code print?", code='age = 20\nhas_ticket = False\nif age >= 18:\n    if has_ticket:\n        print("Welcome")\n    else:\n        print("Buy a ticket")\nelse:\n    print("Too young")',
  right="Buy a ticket", wrong=["Welcome", "Too young", "Nothing"],
  hint="Check the outer condition first, then the inner one.",
  why="The age is 18 or more, so the outer if is true. The inner condition has_ticket is False, so its else branch runs.")
Q("R2-14", "What does this code print?", code='a = 7\nb = 3\nif a > 5 and b > 5:\n    print("Both")\nelse:\n    print("Not both")',
  right="Not both", wrong=["Both", "Nothing", "Both Not both"],
  hint="Check each part of the condition on its own.",
  why="a > 5 is True, but b > 5 is False. With and, both must be true, so the else branch runs.")
Q("R2-15", "What does this code print?", code='n = 14\nif n % 2 == 0:\n    print("Even")\nelse:\n    print("Odd")',
  right="Even", wrong=["Odd", "14", "Nothing"],
  hint="The remainder of 14 divided by 2 decides.",
  why="14 % 2 is 0, so the condition is true and the program prints Even.")
Q("R2-16", "This code does not run. What is the error?", code='x = 5\nif x = 5:\n    print("five")',
  right="The condition uses = where == is needed", wrong=["The word if must be capital", "print needs square brackets", "The variable x must be a text"],
  hint="Look at the symbol between x and 5 in the if line.",
  why="A condition compares values, so it needs ==. A single = is an assignment, which is not allowed in an if condition.")
Q("R2-17", "This code should print Distinction for the mark 90, but it prints Pass. What is the error?",
  code='mark = 90\nif mark >= 50:\n    print("Pass")\nelif mark >= 80:\n    print("Distinction")',
  right="The test for 50 comes first and is already true, so the second test is never reached",
  wrong=["The elif branch must come before the if branch only when the mark is below 50", "The mark must be written as a text", "print cannot be used inside elif"],
  verify={"mode": "stdout", "expected": "Pass"},
  hint="The branches are checked from the top. Which one is true first for the mark 90?",
  why="90 is at least 50, so the first branch runs and the elif branch is skipped. The highest limit must be tested first.")
Q("R2-18", "This code should print Correct, but it prints Wrong. Why?",
  code='answer = "7"\nif answer == 7:\n    print("Correct")\nelse:\n    print("Wrong")',
  right="A text is never equal to a number", wrong=["The operator == cannot compare numbers", "The else branch always runs", "The variable answer must be written in capital letters"],
  verify={"mode": "stdout", "expected": "Wrong"},
  hint="Look at the quotation marks around the 7.",
  why='"7" is text and 7 is a number. They are different types, so the comparison is False.')

# ---- loops -----------------------------------------------------------------------------------------------------------------
Q("R2-19", "What does a loop do?",
  right="It repeats a block of code", wrong=["It stops the program", "It stores a value", "It chooses between two blocks of code"],
  hint="Think of the word that means doing something again and again.",
  why="A loop runs the same block of code several times, until its condition ends it.")
Q("R2-20", "How many times does this code print Go?", code='for i in range(4):\n    print("Go")',
  right="4", wrong=["3", "5", "0"], verify={"mode": "stdout", "expected": "Go Go Go Go"},
  hint="range(4) gives the numbers 0, 1, 2 and 3.",
  why="range(4) produces four numbers, so the loop body runs four times.")
Q("R2-21", "What is the last number that this code prints?", code="for i in range(1, 6):\n    print(i)",
  right="5", wrong=["6", "1", "4"], verify={"mode": "stdout", "expected": "1 2 3 4 5"},
  hint="The end of a range is not included.",
  why="range(1, 6) starts at 1 and stops before 6, so the numbers are 1, 2, 3, 4 and 5.")
Q("R2-22", "The program must repeat an action exactly 10 times. Which loop fits best?",
  right="for i in range(10):", wrong=["while True:", "while i > 10:", "if i < 10:"],
  hint="The number of repetitions is known before the loop starts.",
  why="A for loop with range(10) repeats exactly ten times. while True would never stop by itself, and if is not a loop.")
Q("R2-23", "What does the keyword break do inside a loop?",
  right="It stops the loop at once", wrong=["It skips to the next round", "It restarts the loop from the first round", "It stops the whole program"],
  hint="The word means to interrupt something.",
  why="break leaves the loop immediately. The program continues with the first line after the loop.")
Q("R2-24", "What does the keyword continue do inside a loop?",
  right="It skips the rest of the round and starts the next one", wrong=["It stops the loop", "It ends the program", "It repeats the same round again"],
  hint="The loop itself goes on, but something is left out.",
  why="continue jumps to the next round of the loop. The lines after it are skipped for this round only.")
Q("R2-25", "Fill in the blank so that the loop prints the numbers 1 to 5.", code="for i in range(1, ___):\n    print(i)", out="1 2 3 4 5",
  right="6", wrong=["5", "4", "7"],
  hint="The end of a range is not included.",
  why="range(1, 6) stops before 6, so the last number printed is 5.")
Q("R2-26", "Fill in the blank so that the loop stops after three rounds.", code="count = 0\nwhile count ___ 3:\n    print(count)\n    count += 1", out="0 1 2",
  right="<", wrong=["<=", ">", "=="],
  hint="The loop must run while count is still below 3.",
  why="With count < 3 the loop runs for 0, 1 and 2 and stops when count reaches 3.")
Q("R2-27", "Fill in the line that makes the loop count down and finally stop.", code="n = 3\nwhile n > 0:\n    print(n)\n    ___", out="3 2 1",
  right="n -= 1", wrong=["n = 0", "n -= 2", "n -= 3"],
  hint="The value of n must become smaller by one in each round.",
  why="n -= 1 lowers n by one each round, so the loop prints 3, 2 and 1 and then stops when n is 0.")
Q("R2-28", "Fill in the blank with the step that makes the loop count down by 2.", code="for i in range(10, 0, ___):\n    print(i)", out="10 8 6 4 2",
  right="-2", wrong=["2", "-1", "0"],
  hint="The third value of range() is the step. It may be negative.",
  why="range(10, 0, -2) starts at 10, steps down by 2 and stops before 0.")
Q("R2-34", "What does this code print?", code="total = 0\nfor n in [2, 4, 6]:\n    total += n\nprint(total)",
  right="12", wrong=["6", "2", "246"],
  hint="Add the three numbers together, one round at a time.",
  why="total grows to 2, then 6, then 12. The print is after the loop, so only 12 is shown.")
Q("R2-35", "What does this code print?", code="for i in range(1, 6):\n    if i == 3:\n        continue\n    print(i)",
  right="1 2 4 5", wrong=["1 2", "1 2 3 4 5", "3"],
  hint="continue skips the rest of the round in which it runs.",
  why="When i is 3, continue skips the print. All the other numbers from 1 to 5 are printed.")
Q("R2-38", "This program never stops. What is the error?", code="count = 1\nwhile count < 4:\n    print(count)",
  right="The variable count is never changed inside the loop", wrong=["The condition must use ==", "print cannot be used inside a loop", "The loop needs an else part"],
  verify={"mode": "review", "by": "claude"},
  hint="Ask what must happen to count in each round so that count < 4 becomes false.",
  why="count stays 1, so the condition is always true. The loop needs a line such as count += 1.")
Q("R2-39", "This loop should print the numbers 1 to 5, but it stops at 4. Which line fixes it?", code="for i in range(1, 5):\n    print(i)",
  find="for i in range(1, 5):", out="1 2 3 4 5",
  right="for i in range(1, 6):", wrong=["for i in range(0, 5):", "for i in range(5):", "for i in range(2, 6):"],
  hint="The end of a range is not included.",
  why="range(1, 6) gives 1, 2, 3, 4 and 5. The end value must be one more than the last number that is wanted.")
Q("R2-40", "This code should print 20, but it prints 10. Which line should replace the two lines inside the loop?",
  code="total = 0\nfor n in [4, 6, 10]:\n    total = 0\n    total += n\nprint(total)",
  find="    total = 0\n    total += n", out="20",
  right="    total += n", wrong=["    total = n", "    total = 0 + n", "    total -= n"],
  hint="The total is set back to zero in every round. What does that do to the earlier rounds?",
  why="Setting total to 0 inside the loop throws away the sum of the earlier rounds. The start value belongs before the loop.")
