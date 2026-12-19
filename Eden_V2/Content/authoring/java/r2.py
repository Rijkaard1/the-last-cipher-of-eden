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
  why="Java writes not equal to as !=. The operators <> and !== belong to other languages.")
Q("R2-04", "What is the result of the comparison in this code?", code="System.out.println(5 >= 5);",
  right="true", wrong=["false", "5", "An error"], verify={"mode": "stdout"},
  hint="The operator >= means greater than or equal to.",
  why="Five is equal to five, so the comparison 5 >= 5 is true.")
Q("R2-05", "What is the result of the expression in this code?", code="System.out.println(3 > 2 && 2 > 5);",
  right="false", wrong=["true", "3", "An error"], verify={"mode": "stdout"},
  hint="With &&, both parts must be true.",
  why="3 > 2 is true, but 2 > 5 is false. With &&, one false part makes the whole expression false.")
Q("R2-06", "What is the result of the expression in this code?", code="System.out.println(3 > 5 || 5 > 3);",
  right="true", wrong=["false", "3", "An error"], verify={"mode": "stdout"},
  hint="With ||, one true part is enough.",
  why="3 > 5 is false, but 5 > 3 is true. With ||, one true part makes the whole expression true.")
Q("R2-07", "Fill in the blank so that an age of 18 or more prints Adult.", code='int age = 18;\nif (age ___ 18) {\n    System.out.println("Adult");\n}', out="Adult",
  right=">=", wrong=[">", "<", "!="],
  hint="The age 18 itself must be accepted.",
  why="The operator >= accepts 18 and every greater number. The operator > would refuse 18 itself.")
Q("R2-08", "Fill in the blank so that both conditions must be true.",
  code='boolean hasTicket = true;\nboolean isAdult = false;\nif (hasTicket ___ isAdult) {\n    System.out.println("Enter");\n} else {\n    System.out.println("Wait");\n}', out="Wait",
  right="&&", wrong=["||", "and", "+"],
  hint="Both parts must be true before the player may enter.",
  why="With &&, the condition is true only when both parts are true. Java writes && for and, not the word and.")
Q("R2-09", "Fill in the blank with the keywords for a second condition that is checked only after the first one failed.",
  code='int n = 5;\nif (n > 0) {\n    System.out.println("positive");\n} ___ (n < 0) {\n    System.out.println("negative");\n} else {\n    System.out.println("zero");\n}', out="positive",
  right="else if", wrong=["elif", "elseif", "if"],
  hint="Java writes the two words separately.",
  why="Java uses else if. With a second plain if, the next condition would be checked even after the first one succeeded.")
Q("R2-10", "Fill in the blank with the symbol that reverses a condition.", code='boolean raining = false;\nif (___ raining) {\n    System.out.println("Go outside");\n}', out="Go outside",
  right="!", wrong=["not", "no", "-"],
  hint="Java uses a symbol, not a word, to reverse a condition.",
  why="! reverses a boolean value: !false is true. Java has no not keyword.")
Q("R2-13", "What does this code print?",
  code='int age = 20;\nboolean hasTicket = false;\nif (age >= 18) {\n    if (hasTicket) {\n        System.out.println("Welcome");\n    } else {\n        System.out.println("Buy a ticket");\n    }\n} else {\n    System.out.println("Too young");\n}',
  right="Buy a ticket", wrong=["Welcome", "Too young", "Nothing"],
  hint="Check the outer condition first, then the inner one.",
  why="The age is 18 or more, so the outer if is true. The inner condition hasTicket is false, so its else branch runs.")
Q("R2-14", "What does this code print?", code='int a = 7;\nint b = 3;\nif (a > 5 && b > 5) {\n    System.out.println("Both");\n} else {\n    System.out.println("Not both");\n}',
  right="Not both", wrong=["Both", "Nothing", "Both Not both"],
  hint="Check each part of the condition on its own.",
  why="a > 5 is true, but b > 5 is false. With &&, both must be true, so the else branch runs.")
Q("R2-15", "What does this code print?", code='int n = 14;\nif (n % 2 == 0) {\n    System.out.println("Even");\n} else {\n    System.out.println("Odd");\n}',
  right="Even", wrong=["Odd", "14", "Nothing"],
  hint="The remainder of 14 divided by 2 decides.",
  why="14 % 2 is 0, so the condition is true and the program prints Even.")
Q("R2-18", "This code does not compile. What is the error?", code='String answer = "7";\nif (answer == 7) {\n    System.out.println("Correct");\n}',
  right="A String cannot be compared with a number using ==", wrong=["The operator == cannot be used in an if statement", "answer must be written in capital letters", "The braces must be round brackets"],
  hint="Look at the types of the two values on both sides of ==.",
  why='"7" is a String and 7 is an int. Java does not allow a comparison between these two types.')

# ---- loops -----------------------------------------------------------------------------------------------------------------
Q("R2-19", "What does a loop do?",
  right="It repeats a block of code", wrong=["It stops the program", "It stores a value", "It chooses between two blocks of code"],
  hint="Think of the word that means doing something again and again.",
  why="A loop runs the same block of code several times, until its condition ends it.")
Q("R2-20", "How many times does this code print Go?", code='for (int i = 0; i < 4; i++) {\n    System.out.println("Go");\n}',
  right="4", wrong=["3", "5", "0"], verify={"mode": "stdout", "expected": "Go Go Go Go"},
  hint="i takes the values 0, 1, 2 and 3.",
  why="The loop runs while i is less than 4, so the body runs for 0, 1, 2 and 3: four times.")
Q("R2-21", "What is the last number that this code prints?", code="for (int i = 1; i < 6; i++) {\n    System.out.println(i);\n}",
  right="5", wrong=["6", "1", "4"], verify={"mode": "stdout", "expected": "1 2 3 4 5"},
  hint="The condition says less than 6, not less than or equal to 6.",
  why="The loop stops as soon as i is 6, so the last number that is printed is 5.")
Q("R2-22", "The program must repeat an action exactly 10 times. Which loop fits best?",
  right="for (int i = 0; i < 10; i++)", wrong=["while (true)", "while (i > 10)", "if (i < 10)"],
  hint="The number of repetitions is known before the loop starts.",
  why="A for loop that counts from 0 to 9 repeats exactly ten times. while (true) would never stop by itself, and if is not a loop.")
Q("R2-23", "What does the keyword break do inside a loop?",
  right="It stops the loop at once", wrong=["It skips to the next round", "It restarts the loop from the first round", "It stops the whole program"],
  hint="The word means to interrupt something.",
  why="break leaves the loop immediately. The program continues with the first line after the loop.")
Q("R2-24", "What does the keyword continue do inside a loop?",
  right="It skips the rest of the round and starts the next one", wrong=["It stops the loop", "It ends the program", "It repeats the same round again"],
  hint="The loop itself goes on, but something is left out.",
  why="continue jumps to the next round of the loop. The lines after it are skipped for this round only.")
Q("R2-25", "Fill in the blank so that the loop prints the numbers 1 to 5.", code="for (int i = 1; i < ___; i++) {\n    System.out.println(i);\n}", out="1 2 3 4 5",
  right="6", wrong=["5", "4", "7"],
  hint="The loop stops when the condition is false, so the limit is one more than the last number.",
  why="With i < 6 the last number printed is 5.")
Q("R2-26", "Fill in the blank so that the loop stops after three rounds.", code="int count = 0;\nwhile (count ___ 3) {\n    System.out.println(count);\n    count++;\n}", out="0 1 2",
  right="<", wrong=["<=", ">", "=="],
  hint="The loop must run while count is still below 3.",
  why="With count < 3 the loop runs for 0, 1 and 2 and stops when count reaches 3.")
Q("R2-27", "Fill in the line that makes the loop count down and finally stop.", code="int n = 3;\nwhile (n > 0) {\n    System.out.println(n);\n    ___\n}", out="3 2 1",
  right="n--;", wrong=["n -= 2;", "n = 0;", "n -= 3;"],
  hint="The value of n must become smaller by one in each round.",
  why="n-- lowers n by one each round, so the loop prints 3, 2 and 1 and then stops when n is 0.")
Q("R2-28", "Fill in the blank with the step that makes the loop count down by 2.", code="for (int i = 10; i > 0; i -= ___) {\n    System.out.println(i);\n}", out="10 8 6 4 2",
  right="2", wrong=["1", "3", "5"],
  hint="The number is subtracted from i in every round.",
  why="i -= 2 lowers i by two in each round, so the loop prints 10, 8, 6, 4 and 2.")
Q("R2-34", "What does this code print?", code="int total = 0;\nfor (int n : new int[] {2, 4, 6}) {\n    total += n;\n}\nSystem.out.println(total);",
  right="12", wrong=["6", "2", "246"],
  hint="Add the three numbers together, one round at a time.",
  why="total grows to 2, then 6, then 12. The print is after the loop, so only 12 is shown.")
Q("R2-35", "What does this code print?", code="for (int i = 1; i <= 5; i++) {\n    if (i == 3) {\n        continue;\n    }\n    System.out.println(i);\n}",
  right="1 2 4 5", wrong=["1 2", "1 2 3 4 5", "3"],
  hint="continue skips the rest of the round in which it runs.",
  why="When i is 3, continue skips the print. All the other numbers from 1 to 5 are printed.")
Q("R2-36", "What does this code print?", code="int sum = 0;\nfor (int i = 1; i <= 10; i += 3) {\n    sum += i;\n}\nSystem.out.println(sum);",
  right="22", wrong=["55", "25", "12"],
  hint="Write down the values of i. The step is 3.",
  why="i takes the values 1, 4, 7 and 10, and their sum is 22.")
Q("R2-37", "What does this code print?", code='for (int i = 1; i <= 2; i++) {\n    for (int j = 1; j <= 3; j++) {\n        System.out.print(i * j + " ");\n    }\n}',
  right="1 2 3 2 4 6", wrong=["1 2 3 4 5 6", "1 2 2 4 3 6", "1 3 2 6 3 9"],
  hint="The inner loop runs completely for each round of the outer loop.",
  why="For i = 1 the products are 1, 2 and 3. For i = 2 they are 2, 4 and 6.")
Q("R2-38", "This program never stops. What is the error?", code="int count = 1;\nwhile (count < 4) {\n    System.out.println(count);\n}",
  right="The variable count is never changed inside the loop", wrong=["The condition must use ==", "println cannot be used inside a loop", "The loop needs an else part"],
  verify={"mode": "review", "by": "claude"},
  hint="Ask what must happen to count in each round so that count < 4 becomes false.",
  why="count stays 1, so the condition is always true. The loop needs a line such as count++;.")
Q("R2-39", "This loop should print the numbers 1 to 5, but it stops at 4. Which line fixes it?", code="for (int i = 1; i < 5; i++) {\n    System.out.println(i);\n}",
  find="for (int i = 1; i < 5; i++) {", out="1 2 3 4 5",
  right="for (int i = 1; i < 6; i++) {", wrong=["for (int i = 0; i < 5; i++) {", "for (int i = 1; i < 5; i += 2) {", "for (int i = 2; i < 6; i++) {"],
  hint="The loop stops when the condition is false.",
  why="With i < 6 the loop runs for 1, 2, 3, 4 and 5. The limit must be one more than the last number that is wanted.")
Q("R2-40", "This code should print 20, but it prints 10. Which line should replace the two lines inside the loop?",
  code="int total = 0;\nfor (int n : new int[] {4, 6, 10}) {\n    total = 0;\n    total += n;\n}\nSystem.out.println(total);",
  find="    total = 0;\n    total += n;", out="20",
  right="    total += n;", wrong=["    total = n;", "    total = 0 + n;", "    total -= n;"],
  hint="The total is set back to zero in every round. What does that do to the earlier rounds?",
  why="Setting total to 0 inside the loop throws away the sum of the earlier rounds. The start value belongs before the loop.")
