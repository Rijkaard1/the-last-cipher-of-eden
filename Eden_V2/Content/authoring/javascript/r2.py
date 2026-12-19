from authoring import Q, OL

Q('R2-01', 'Which keyword introduces the alternative branch of a JavaScript if statement?',
   right='else',
   wrong=['then', 'case', 'otherwise'],
   hint='This branch runs when the condition is false.',
   why='An else clause provides a path for the false case.')

Q('R2-02', 'Which JavaScript operator tests strict equality?',
   right='===',
   wrong=['!==', '=', '<='],
   hint='A strict comparison considers both value and type.',
   why='The operator === checks for the same value and type.')

Q('R2-03', 'Which JavaScript operator tests strict inequality?',
   right='!==',
   wrong=['===', '=', '<='],
   hint='A strict comparison considers both value and type.',
   why='The operator !== checks for a difference in value or type.')

Q('R2-04', 'Which result does this JavaScript comparison display?',
   right='true',
   wrong=['false', '0', '1'],
   hint='Consider the case where both numbers are equal.',
   why='The operator >= includes equality.',
   code='console.log((5 >= 5) ? "true" : "false");',
   verify={'mode': 'stdout'})

Q('R2-05', 'Which result does this JavaScript comparison display?',
   right='false',
   wrong=['true', '0', '1'],
   hint='Both comparisons must succeed.',
   why='The second comparison is false, which makes the whole conjunction false.',
   code='console.log(((7 > 3) && (2 > 8)) ? "true" : "false");',
   verify={'mode': 'stdout'})

Q('R2-06', 'Which result does this JavaScript comparison display?',
   right='true',
   wrong=['false', '0', '1'],
   hint='How many true comparisons does logical OR need?',
   why='The second comparison is true, so the OR expression is true.',
   code='console.log(((4 > 9) || (2 < 3)) ? "true" : "false");',
   verify={'mode': 'stdout'})

Q('R2-07', 'Admit every player aged 18 or older.',
   right='>=',
   wrong=['>', '<', '!=='],
   hint='Include the boundary value.',
   why='The >= comparison includes age 18 and all greater ages.',
   code='let age = 18;\nif (age ___ 18) {\n  console.log("Enter");\n} else {\n  console.log("Wait");\n}',
   out='Enter')

Q('R2-08', 'Require both a key and a pass to enter.',
   right='&&',
   wrong=['||', '!==', '??'],
   hint='The rule must fail if either requirement is missing.',
   why='Logical AND requires two true operands. The pass is missing.',
   code='let keyFound = true;\nlet hasPass = false;\nif (keyFound ___ hasPass) {\n  console.log("Enter");\n} else {\n  console.log("Wait");\n}',
   out='Wait')

Q('R2-09', 'Test the second condition only if the first test fails.',
   right='else if',
   wrong=['elif', 'else', 'case'],
   hint='The next branch needs its own condition.',
   why='An else if branch tests the second condition only after the first condition is false.',
   code='let hp = 5;\nif (hp === 0) {\n  console.log("Lost");\n} ___ (hp < 10) {\n  console.log("Low");\n} else {\n  console.log("Safe");\n}',
   out='Low')

Q('R2-10', 'Reverse the condition so that a closed gate prints Wait.',
   right='!',
   wrong=['+', '-', '!!'],
   hint='Negate the Boolean value once.',
   why='The ! operator turns false into true, selecting Wait.',
   code='let openGate = false;\nif (___openGate) {\n  console.log("Wait");\n} else {\n  console.log("Enter");\n}',
   out='Wait')

Q('R2-13', 'What does this JavaScript code print?',
   right='Buy a ticket',
   wrong=['Enter', 'Too young', 'Enter Buy a ticket'],
   hint='Start with the outer age check.',
   why='The age check succeeds. The inner test fails because the player has no ticket.',
   code='let age = 20;\nlet ticket = false;\nif (age >= 18) {\n  if (ticket) {\n    console.log("Enter");\n  } else {\n    console.log("Buy a ticket");\n  }\n} else {\n  console.log("Too young");\n}')

Q('R2-14', 'What does this JavaScript code print?',
   right='Not both',
   wrong=['Both', 'Both Not both', '0'],
   hint='Evaluate each side of && separately.',
   why='Eight coins meet the first condition. Zero keys fail the second, so the else branch runs.',
   code='let gold = 8;\nlet keys = 0;\nif (gold >= 5 && keys > 0) {\n  console.log("Both");\n} else {\n  console.log("Not both");\n}')

Q('R2-15', 'What does this JavaScript code print?',
   right='Even',
   wrong=['Odd', '0', '13'],
   hint='Check the remainder after division by two.',
   why='Twenty-six divides evenly by two, so the test against zero succeeds.',
   code='let n = 26;\nif (n % 2 === 0) {\n  console.log("Even");\n} else {\n  console.log("Odd");\n}')

Q('R2-16', 'Replace the assignment with a strict equality test to print Empty.',
   right='keys === 1',
   wrong=['keys !== 1', 'keys = 1', 'keys < 1'],
   hint='The test must leave the number of keys unchanged.',
   why='A single equals sign stores 1. Strict equality compares zero with one, which is false.',
   code='let keys = 0;\nif (keys = 1) {\n  console.log("Ready");\n} else {\n  console.log("Empty");\n}',
   out='Empty',
   find='keys = 1')

Q('R2-17', 'Why does a score of 90 receive Silver instead of Gold?',
   right='The lower threshold is tested first',
   wrong=['The second test must use a strict less-than sign', 'A score cannot pass two comparisons', 'The assignment must come after the first test'],
   hint='Stop tracing the chain at its first true test.',
   why='A score of 90 already meets the threshold of 50. Test the higher threshold first to award Gold.',
   code='let score = 90;\nif (score >= 50) {\n  console.log("Silver");\n} else if (score >= 80) {\n  console.log("Gold");\n}',
   verify={'mode': 'stdout', 'expected': 'Silver'})

Q('R2-18', 'Why does this strict comparison select Miss?',
   right='The types differ',
   wrong=['The digits differ', 'The test assigns a number', 'The string contains two spaces'],
   hint='Check which operand has quotation marks.',
   why='Strict equality distinguishes the string "7" from the number 7.',
   code='if ("7" === 7) {\n  console.log("Match");\n} else {\n  console.log("Miss");\n}',
   verify={'mode': 'stdout', 'expected': 'Miss'})

Q('R2-19', 'What is the purpose of a loop in JavaScript?',
   right='To repeat a block of code',
   wrong=['To declare a new data type', 'To rename a function', 'To choose exactly one of two branches'],
   hint='Consider how a program processes several items using the same instructions.',
   why='A loop repeats its body according to a condition or the available items.')

Q('R2-20', 'How many times does this loop display Go?',
   right='4',
   wrong=['3', '5', '0'],
   hint='List the counter values that are less than four.',
   why='The body runs for 0, 1, 2 and 3. The test fails at 4.',
   code='for (let i = 0; i < 4; i++) {\n  console.log("Go");\n}',
   verify={'mode': 'stdout', 'expected': 'Go Go Go Go'})

Q('R2-21', 'What is the last number this loop prints?',
   right='5',
   wrong=['6', '4', '1'],
   hint='Find the largest counter value below the limit.',
   why='The counter reaches 6 only after 5 has been printed. The next test fails.',
   code='for (let i = 1; i < 6; i++) {\n  console.log(i);\n}',
   verify={'mode': 'stdout', 'expected': '1 2 3 4 5'})

Q('R2-22', 'Which loop header repeats the body exactly ten times?',
   right='for (let i = 0; i < 10; i++)',
   wrong=['for (let i = 0; i < 9; i++)', 'for (let i = 0; i < 11; i++)', 'for (let i = 0; i < 12; i++)'],
   hint='The first iteration uses zero.',
   why='The ten counter values run from zero through nine.',
   verify={'mode': 'template', 'template': '{choice} {\n  console.log("Go");\n}', 'expected': 'Go Go Go Go Go Go Go Go Go Go'})

Q('R2-23', 'What does break do in a single JavaScript loop?',
   right='Exits the loop immediately',
   wrong=['Skips only the current iteration', 'Restarts the counter from zero', 'Terminates the entire application'],
   hint='Consider where execution resumes after the statement.',
   why='Execution continues with the first statement after the loop.')

Q('R2-24', 'What does continue do in a counting loop?',
   right='Skips the rest of this iteration',
   wrong=['Leaves the loop permanently', 'Repeats the same iteration without updating the counter', 'Resets the counter to its initial value'],
   hint='The loop can still perform further iterations.',
   why='Execution proceeds to the loop update and then the next condition check.')

Q('R2-25', 'Print the numbers 1 through 5 exactly once.',
   right='6',
   wrong=['5', '4', '7'],
   hint='The upper bound is excluded.',
   why='The last counter below 6 is 5. A bound of 5 would stop one iteration early.',
   code='for (let i = 1; i < ___; i++) {\n  console.log(i);\n}',
   out='1 2 3 4 5')

Q('R2-26', 'Run this loop exactly three times.',
   right='<',
   wrong=['<=', '>', '==='],
   hint='The counter starts at zero.',
   why='The counter values below 3 are 0, 1 and 2.',
   code='let i = 0;\nwhile (i ___ 3) {\n  console.log(i);\n  i++;\n}',
   out='0 1 2')

Q('R2-27', 'Count down from 3 to 1 in steps of one.',
   right='n--;',
   wrong=['n -= 2;', 'n -= 3;', 'n = 0;'],
   hint='Each iteration must move one step closer to zero.',
   why='The decrement operator removes one after each output. The condition becomes false at zero.',
   code='let n = 3;\nwhile (n > 0) {\n  console.log(n);\n  ___\n}',
   out='3 2 1')

Q('R2-28', 'Count down from 8 to 2 in steps of two.',
   right='2',
   wrong=['1', '3', '4'],
   hint='The update already contains subtraction.',
   why='Subtracting 2 gives 8, 6, 4 and 2 before the counter reaches zero.',
   code='for (let i = 8; i > 0; i -= ___) {\n  console.log(i);\n}',
   out='8 6 4 2')

Q('R2-33', 'What does this JavaScript code print?',
   right='Round 0 Round 1 Round 2',
   wrong=['Round 1 Round 2 Round 3', '0 1 2', 'Round 0 Round 1'],
   hint='Track the starting counter and the exclusive limit.',
   why='The label precedes each of the three counter values, starting with zero.',
   code='for (let i = 0; i < 3; i++) {\n  console.log("Round " + i);\n}')

Q('R2-34', 'What does this JavaScript code print?',
   right='12',
   wrong=['6', '8', '20'],
   hint='Write down the amount added on each iteration.',
   why='The loop adds 2, 4 and 6 to the initial zero.',
   code='let total = 0;\nfor (let i = 1; i < 4; i++) {\n  total += 2 * i;\n}\nconsole.log(total);')

Q('R2-35', 'What does this JavaScript code print?',
   right='1 2 4 5',
   wrong=['1 2', '1 2 3 4 5', '3 4 5'],
   hint='Check whether continue runs before or after the output.',
   why='Only the iteration for 3 skips its output. The loop resumes at 4.',
   code='for (let i = 1; i < 6; i++) {\n  if (i === 3) continue;\n  console.log(i);\n}')

Q('R2-36', 'What does this JavaScript code print?',
   right='1 2 3',
   wrong=['1 2 3 4', '1 2 3 5', '4 5'],
   hint='Check whether break runs before or after the output.',
   why='The loop ends before 4 is printed. The last output is 3.',
   code='for (let i = 1; i < 6; i++) {\n  if (i === 4) break;\n  console.log(i);\n}')

Q('R2-37', 'What does this JavaScript code print?',
   right='1 2 3 2 4 6',
   wrong=['1 2 3 4 5 6', '1 2 2 4 3 6', '2 4 6'],
   hint='Complete the inner loop for one outer value at a time.',
   why='The first pass multiplies 1, 2 and 3 by one. The second multiplies them by two.',
   code='for (let i = 1; i < 3; i++) {\n  for (let j = 1; j < 4; j++) {\n    console.log(i * j);\n  }\n}')

Q('R2-38', 'Why does this JavaScript loop never finish?',
   right='The counter never changes',
   wrong=['The condition starts false', 'Output resets the counter to zero', 'The loop lacks an else branch'],
   hint='Look for an update between the braces.',
   why='The counter stays at 1, which is always below 4. Incrementing it after the output would let the loop finish.',
   code='let count = 1;\nwhile (count < 4) {\n  console.log(count);\n}',
   verify={'mode': 'review'})

Q('R2-39', 'Which condition includes the missing final value 5?',
   right='i <= 5',
   wrong=['i < 4', 'i <= 6', 'i === 5'],
   hint='Decide whether the limit should be included.',
   why='The inclusive comparison allows the iteration for 5 and stops at 6.',
   code='for (let i = 1; i < 5; i++) {\n  console.log(i);\n}',
   out='1 2 3 4 5',
   find='i < 5')

Q('R2-40', 'Replace the assignment in the loop to accumulate a total of 6.',
   right='total += i;',
   wrong=['total = i;', 'total += 1;', 'total *= i;'],
   hint='Use the previous total on every iteration.',
   why='Starting from zero inside the loop discards earlier terms. Compound addition retains all three terms.',
   code='let total = 0;\nfor (let i = 1; i < 4; i++) {\n  total = 0 + i;\n}\nconsole.log(total);',
   out='6',
   find='total = 0 + i;')
