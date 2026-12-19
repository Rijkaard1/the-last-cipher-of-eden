from authoring import Q, OL

Q('R6-01', 'A TypeScript score calculation gives an unexpected total. What should you do first?',
   right='Reproduce the result with known inputs',
   wrong=['Change several operations at the same time', 'Delete the test that exposed the discrepancy', 'Replace the entire scoring module immediately'],
   hint='A repeatable example lets you compare expected and actual results.',
   why='Reproduce the issue and record the output or error message. That example can later confirm the correction.')

Q('R6-02', 'What does a TypeScript stack trace help you locate?',
   right='The failure and the calls leading to it',
   wrong=['Every variable written during the entire run', 'The time spent on each individual expression', 'The last successful version of the source file'],
   hint='Look for function names and source locations.',
   why='A trace shows where an error surfaced and the chain of active calls. Following that chain can reveal the cause.')

Q('R6-03', 'Display the running totals 4 and 9 while debugging.',
   right='console.log',
   wrong=['console.read', 'console.clear', 'Math.abs'],
   hint='Choose a statement that shows the current value without ending the loop.',
   why='The output follows each addition, so it shows the intermediate total and then the final sum.',
   code='let total: number = 0;\nfor (const n of [4, 5]) {\n  total += n;\n  ___(total);\n}',
   out='4 9')

Q('R6-04', 'Raise an exception when the count is negative so that the handler prints Invalid.',
   right='throw',
   wrong=['break', 'catch', 'continue'],
   hint='Choose the keyword that transfers control to the handler.',
   why='throw raises the exception immediately. The surrounding catch handles it and reports Invalid.',
   code='let count: number = -1;\ntry {\n  if (count < 0) {\n    ___ new Error("Negative count");\n  }\n} catch (err) {\n  console.log("Invalid");\n}',
   out='Invalid')

Q('R6-05', 'What does this TypeScript code print?',
   right='10',
   wrong=['15', '5', '6'],
   hint='Check whether the upper endpoint is included.',
   why='The strict comparison excludes 5. Only 1, 2, 3 and 4 contribute to the sum.',
   code='let sum: number = 0;\nfor (let i: number = 1; i < 5; i++) {\n  sum += i;\n}\nconsole.log(sum);')

Q('R6-06', 'What does this TypeScript code print?',
   right='70,80,100',
   wrong=['70,80', '100', '170,180'],
   hint='Check whether the function creates a new array.',
   why='The parameter refers to the same array as scores. The push operation modifies that array.',
   code='function award(marks: number[]) {\n  marks.push(100);\n}\nlet scores: number[] = [70, 80];\naward(scores);\nconsole.log(scores.join(","));')

Q('R6-07', 'What does this TypeScript code print?',
   right='10 5',
   wrong=['5 10', '10 10', '5 5'],
   hint='Compare the scope inside the function with the surrounding scope.',
   why='The local variable holds 10 during the call. The outer variable still holds 5 when the call returns.',
   code='let x: number = 5;\nfunction inspect() {\n  let x: number = 10;\n  console.log(x);\n}\ninspect();\nconsole.log(x);')

Q('R6-08', 'Replace the condition with a strict equality check so that a score of 7 prints Retry.',
   right='score === 10',
   wrong=['score !== 10', 'score <= 10', 'score = 10'],
   hint='A comparison should preserve the original score.',
   why='Assignment stores 10 and makes the branch succeed. The strict comparison fails because 7 differs from 10.',
   code='let score: number = 7;\nif (score = 10) {\n  console.log("Win");\n} else {\n  console.log("Retry");\n}',
   out='Retry',
   find='score = 10')

Q('R6-09', 'Replace the return statement so that twice(4) produces 8.',
   right='return result;',
   wrong=['return n + 2;', 'return result * 2;', 'return n;'],
   hint='Find the local variable holding the product.',
   why='The original return discards the calculation. Returning the stored product gives 8.',
   code='function twice(n: number) {\n  let result: number = n * 2;\n  return n;\n}\nconsole.log(twice(4));',
   out='8',
   find='return n;')

Q('R6-10', 'Why can this TypeScript loop never reach its exit condition?',
   right='The update is stored in a different variable',
   wrong=['Subtraction automatically increases the counter', 'The condition initially evaluates to false', 'The loop must print the counter before subtraction'],
   hint='Compare the name in the condition with the assignment target.',
   why='The loop writes to m while n remains 3. Store the result in n to make progress.',
   code='let n: number = 3;\nwhile (n > 0) {\n  let m: number = n - 1;\n}',
   verify={'mode': 'review'})

Q('R6-11', 'Replace the calculation to preserve the fractional part of the average.',
   right='total / count',
   wrong=['total % count', 'count / total', 'total - count'],
   hint='Remove the operation that discards the fraction.',
   why='Math.trunc drops the fraction. Ordinary division gives 3.5.',
   code='let total: number = 7;\nlet count: number = 2;\nconsole.log(Math.trunc(total / count));',
   out='3.5',
   find='Math.trunc(total / count)')

Q('R6-12', 'Why does 4 remain after this TypeScript loop tries to remove every even number?',
   right='Removal shifts an untested item to the previous index',
   wrong=['The remainder operator treats four as an odd number', 'The loop processes only the last item in the array', 'The operation sorts all remaining items before continuing'],
   hint='Trace the index immediately after removing 2.',
   why='After 2 is removed, 4 occupies index zero. The next iteration starts at index one, skipping 4.',
   code='let a: number[] = [2, 4, 6, 7];\nfor (let i: number = 0; i < a.length; i++) {\n  if (a[i] % 2 === 0) {\n    a.splice(i, 1);\n  }\n}\nconsole.log(a.join(","));',
   verify={'mode': 'stdout', 'expected': '4,7'})

OL('R6-13', 'Arrange the debugging steps for an incorrect TypeScript total.',
   lines=['Reproduce the wrong total and record the input', 'Trace that input to the first incorrect calculation', 'Correct the calculation found in the trace', 'Run the recorded example again to verify the correction'],
   hint='Keep the example constant while investigating the cause.',
   why='A repeatable example identifies the failure. Tracing locates the cause, and rerunning the example checks the repair.',
   verify={'mode': 'review'})

OL('R6-14', 'Arrange the steps for a test-driven repair of a TypeScript scoring function.',
   lines=['Write a test for the required score', 'Run the new test and observe the failure', 'Change the scoring function to meet the test', 'Run the same test and confirm that it passes'],
   hint='Confirm that the test exposes the defect before editing the function.',
   why='A failing test demonstrates the problem. Running it after the change checks the expected behaviour.',
   verify={'mode': 'review'})

Q('R6-15', 'Why should a TypeScript account service avoid storing passwords as plain text?',
   right='A leaked record exposes the password immediately',
   wrong=['Text fields cannot hold punctuation or digits', 'Plain text requires more space than any password hash', 'A password stored as text cannot be compared'],
   hint='Consider what someone with a copy of the records could read.',
   why='A password hash designed for verification lets the service check a password without storing the original text.')

Q('R6-16', 'How should a TypeScript application supply a player name as a value in an SQL query?',
   right='Bind it to a parameter',
   wrong=['Join it directly to the command text', 'Remove the spaces before joining the text', 'Convert the entire name to uppercase first'],
   hint='Keep the statement structure separate from the supplied value.',
   why='A parameterised query supplies the player name as data. Punctuation in the name cannot alter the statement structure.')

Q('R6-17', 'What causes an injection vulnerability when handling input?',
   right='Treating part of the input as a command',
   wrong=['Storing an ordinary name as a parameter', 'Rejecting a value outside the permitted range', 'Displaying a fixed message after a failed request'],
   hint='Consider where data might acquire a second meaning.',
   why='Injection occurs when input intended as data is interpreted as part of a command.')

Q('R6-18', 'Which placeholder represents the first bound value in this node-postgres query?',
   right='$1',
   wrong=['%s', '{name}', ':first'],
   hint='Check the placeholder syntax used by this database library.',
   why='node-postgres uses $1 for the first entry in the values array. The player name is supplied separately.',
   code='const sql: string = "SELECT id FROM players WHERE name = ___";\nawait client.query(sql, ["Mia"]);',
   verify={'mode': 'review'})

Q('R6-19', 'Which Node.js function is designed for password-based key derivation?',
   right='crypto.scrypt',
   wrong=['crypto.randomUUID', 'Buffer.from', 'JSON.stringify'],
   hint='Encoding alone does not protect a password.',
   why='scrypt derives a key from a password and salt with configurable resource costs.')

Q('R6-20', 'What does this TypeScript code print?',
   right="SELECT id FROM players WHERE nick = 'O'Neil'",
   wrong=["SELECT id FROM players WHERE nick = 'O''Neil'", "SELECT id FROM players WHERE nick = 'ONeil'", 'SELECT id FROM players WHERE nick = ?'],
   hint='Trace the apostrophe in the name separately from the surrounding quotes.',
   why='Concatenation copies the apostrophe unchanged into the SQL text. A bound parameter would keep the name separate from the statement.',
   code='let player: string = "O\'Neil";\nconsole.log("SELECT id FROM players WHERE nick = \'" + player + "\'");')

Q('R6-21', 'What information should this TypeScript diagnostic omit?',
   right='The API key value',
   wrong=['The word Starting', 'The entire name of the calling function', 'The current line number'],
   hint='Consider who may have access to diagnostic output.',
   why='Anyone with access to the log could read a real key. Record the event without the secret value.',
   code='let apiKey: string = "example-only";\nconsole.log("Starting " + apiKey);',
   verify={'mode': 'stdout', 'expected': 'Starting example-only'})

Q('R6-22', 'Replace the condition to reject an out-of-range index and print Invalid. Assume the input is an integer.',
   right='i >= 0 && i < a.length',
   wrong=['i >= 0', 'i > 0', 'i !== 0'],
   hint='The lower and upper bounds must both hold.',
   why='The last valid position is one less than the array length. The complete range check rejects 7.',
   code='let a: string[] = ["key", "map"];\nlet i: number = 7;\nif (i >= 0) {\n  console.log(a[i]);\n} else {\n  console.log("Invalid");\n}',
   out='Invalid',
   find='i >= 0')

Q('R6-23', 'What does the expression (n: number) => n * 2 define?',
   right='An anonymous function',
   wrong=['A variable containing the number two', 'A loop that executes twice', 'A class with a single numeric field'],
   hint='Look for the parameter and the expression after the arrow.',
   why='An arrow function can be passed as a value. This one doubles its argument when called.')

Q('R6-24', 'What allows a recursive TypeScript countdown to terminate?',
   right='A reachable base case that returns directly',
   wrong=['A call that always repeats the same argument', 'A new variable declared before each recursive call', 'A message printed before each recursive call'],
   hint='One path must complete without making another call.',
   why='The recursive step must approach a base case that returns without further recursion.')

Q('R6-25', 'Stop the recursion exactly at zero for a nonnegative starting value.',
   right='===',
   wrong=['>', '>=', '!=='],
   hint='The input decreases by one at each call.',
   why='At zero the function returns directly. The three earlier calls each add one.',
   code='function down(n: number): number {\n  if (n ___ 0) return 0;\n  return 1 + down(n - 1);\n}\nconsole.log(down(3));',
   out='3')

Q('R6-26', 'Double every item in a new array.',
   right='n * 2',
   wrong=['n + 2', 'n ** 2', 'n / 2'],
   hint='The callback supplies one result for each input.',
   why='Multiplication by two maps 1, 2 and 3 to 2, 4 and 6 in the same order.',
   code='let a: number[] = [1, 2, 3];\nlet b: number[] = a.map(n => ___);\nconsole.log(b.join(","));',
   out='2,4,6')

Q('R6-28', 'Which TypeScript operations process jobs in arrival order?',
   right='push followed by shift',
   wrong=['push followed by pop', 'unshift followed by shift', 'sort followed by pop'],
   hint='The earliest arrival must leave first.',
   why='push adds at the end and shift removes from the front, giving first-in, first-out order.')

Q('R6-30', 'What does this TypeScript code print?',
   right='Hi Eden!',
   wrong=['Eden!', 'Hi !', 'Hi Eden'],
   hint='Apply the callback before appending the final punctuation.',
   why='The callback receives Eden and returns Hi Eden. The outer function appends the exclamation mark.',
   code='function greet(f: (s: string) => string) {\n  return f("Eden") + "!";\n}\nconsole.log(greet(s => "Hi " + s));')

Q('R6-31', 'What does this TypeScript code print?',
   right='4',
   wrong=['2', '6', 'undefined'],
   hint='Each next call advances the generator once.',
   why='The first call consumes 2. The second resumes at the next yield and supplies 4.',
   code='function* steps() {\n  yield 2;\n  yield 4;\n  yield 6;\n}\nconst it = steps();\nit.next();\nconsole.log(it.next().value);')

Q('R6-32', 'Why does this TypeScript countdown fail to return normally?',
   right='There is no base case',
   wrong=['The argument never changes', 'The function is called only once', 'The first call returns zero immediately'],
   hint='Trace what happens when the argument reaches zero.',
   why='The function keeps calling itself with smaller numbers. Add a stopping condition before the recursive call.',
   code='function down(n: number): number {\n  return 1 + down(n - 1);\n}\nconsole.log(down(3));',
   verify={'mode': 'review'})

Q('R6-33', 'Which call repairs the misspelling on the final line?',
   right='greet();',
   wrong=['great();', 'grete();', 'greeting();'],
   hint='Compare every letter with the function declaration.',
   why='The declared function is greet. Calling it prints the greeting.',
   code='function greet(): void {\n  console.log("Hello, World");\n}\ngret();',
   verify={'mode': 'template', 'template': 'function greet(): void {\n  console.log("Hello, World");\n}\n{choice}', 'expected': 'Hello, World'})

Q('R6-34', 'Return the sum after every value has been processed.',
   right='return result;',
   wrong=['return 0;', 'return result + 1;', 'return -1;'],
   hint='Identify the accumulator after the loop.',
   why='The accumulator holds 9. Returning it lets the caller print the total.',
   code='function total(values: number[]) {\n  let result: number = 0;\n  for (const n of values) {\n    result += n;\n  }\n  ___\n}\nconsole.log(total([2, 3, 4]));',
   out='9')

Q('R6-35', 'Which structure replaces a scan through name and score pairs when each name is unique?',
   right='A Map from names to scores',
   wrong=['An array of scores without names', 'A Set containing the player names alone', 'A queue of scores in submission order'],
   hint='Use the known name as the lookup key.',
   why='With a Map, scores.get("Mia") retrieves the score associated with Mia.')

Q('R6-36', 'What does this TypeScript code print?',
   right='90',
   wrong=['270', '135', '100'],
   hint='The repaired line divides by the number of scores.',
   why='The three scores add to 270. Dividing by three gives 90.',
   code='let a: number[] = [80, 90, 100];\nlet total: number = 0;\nfor (const n of a) {\n  total += n;\n}\nconsole.log(total / a.length /* corrected divisor */);')

Q('R6-37', 'Repair the import in this self-contained TypeScript namespace example to print 8.',
   right='Tools.double',
   wrong=['Tools.twice', 'Tools.Double', 'Tool.double'],
   hint='Match both the namespace and the exported member.',
   why='The namespace is Tools. The alias must refer to its exported double function.',
   code='namespace Tools {\n  export const double = (n: number) => n * 2;\n}\nimport twice = Tool.double;\nconsole.log(twice(4));',
   out='8',
   find='Tool.double')

Q('R6-38', 'Replace the second expression to add a numeric bonus and print 15.',
   right='Number(score) + 5',
   wrong=['score + 5', 'score - 5', 'score * 5'],
   hint='Convert the text before performing addition.',
   why='The expression produces a string, which cannot be assigned to a number. Number converts the text before addition.',
   code='let score: string = "10";\nlet total: number = score + 5;\nconsole.log(total);',
   out='15',
   find='score + 5')

Q('R6-39', 'Replace the loop source to visit both scores in order.',
   right='scores',
   wrong=['[2]', '[8, 4]', '[4]'],
   hint='A count is a number. The loop requires an iterable.',
   why='The array contains both scores in order. Its length alone cannot supply either item.',
   code='let scores: number[] = [4, 8];\nfor (const n of 2) {\n  console.log(n);\n}',
   out='4 8',
   find='2')

Q('R6-40', 'Replace the final line to display the returned sum.',
   right='console.log(add(2, 3));',
   wrong=['console.log(add(2, 2));', 'console.log("add(2, 3)");', 'add(2, 3);'],
   hint='Returning a value and displaying it are separate actions.',
   why='The call returns 5. Passing it to console.log makes the result visible.',
   code='function add(a: number, b: number) {\n  return a + b;\n}\nadd(2, 3);',
   out='5',
   find='add(2, 3);')
