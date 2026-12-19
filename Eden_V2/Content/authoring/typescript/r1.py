from authoring import Q, OL

Q('R1-01', 'Which character cannot start a TypeScript variable name?',
   right='A digit',
   wrong=['An underscore', 'A lowercase letter', 'An uppercase letter'],
   hint='A name may contain numbers after its first character.',
   why='A digit can follow a letter or an underscore in a variable name. It cannot come first.')

Q('R1-02', 'What does the assignment score = 10 do?',
   right='Stores 10 in score',
   wrong=['Tests whether score equals 10', 'Adds 10 to the current score', 'Displays the value of score'],
   hint='Read the expression on the right before looking at the variable on the left.',
   why='The single equals sign assigns the value on the right to score.')

Q('R1-03', 'Which is a valid TypeScript variable name?',
   right='myScore',
   wrong=['1yScore', 'my Score', 'my-Score'],
   hint='A name cannot begin with a digit or contain spaces or subtraction signs.',
   why='myScore begins with a letter and contains only letters thereafter.')

Q('R1-04', 'Which value remains after these assignments?',
   right='9',
   wrong=['2', '11', '29'],
   hint='Follow the assignments from top to bottom.',
   why='The second assignment replaces 2 with 9.',
   code='let level: number = 2;\nlevel = 9;\nconsole.log(level);',
   verify={'mode': 'stdout'})

Q('R1-05', 'Which variable name correctly spells both words in player score using camel case?',
   right='playerScore',
   wrong=['playerScroe', 'plaerScore', 'playerscore'],
   hint='The second word begins with an uppercase letter.',
   why='playerScore preserves both words and capitalises the S in Score.')

Q('R1-06', 'Assign 10 to lives.',
   right='=',
   wrong=['==', '-=', '+='],
   hint='The old value must be replaced.',
   why='The assignment operator = stores 10 regardless of the previous value.',
   code='let lives: number = 3;\nlives ___ 10;\nconsole.log(lives);',
   out='10')

Q('R1-07', 'Which operator increases the balance by 5?',
   right='+=',
   wrong=['=', '-=', '*='],
   hint='Keep the original eight coins and add five more.',
   why='coins += 5 adds 5 to the current value and stores 13.',
   code='let coins: number = 8;\ncoins ___ 5;\nconsole.log(coins);',
   out='13')

Q('R1-09', 'What does this TypeScript code print?',
   right='9 4',
   wrong=['9 9', '4 4', '4 9'],
   hint='Consider when the second variable receives its value.',
   why='b receives the number 4. Updating a leaves that copy unchanged.',
   code='let a: number = 4;\nlet b: number = a;\na = 9;\nconsole.log(a, b);')

Q('R1-10', 'Which replacement for the last line displays 12?',
   right='console.log(points);',
   wrong=['console.log(point);', 'console.log(POINTS);', 'console.log("points");'],
   hint='Compare every letter with the variable in the assignment.',
   why='TypeScript variable names are case-sensitive. Only points matches the original spelling.',
   code='let points: number = 12;\nconsole.log(Points);',
   out='12',
   find='console.log(Points);')

Q('R1-11', 'Which primitive type holds the literal 42 in TypeScript?',
   right='number',
   wrong=['bigint', 'string', 'boolean'],
   hint='There are no quotes or decimal points in this literal.',
   why='An ordinary numeric literal such as 42 is a number. A bigint literal would be written as 42n.')

Q('R1-12', 'Which TypeScript type represents text such as "Gate"?',
   right='string',
   wrong=['number', 'boolean', 'object'],
   hint='A sequence of characters forms one value.',
   why='The quoted word is a string, even when it contains only one character.')

Q('R1-13', 'Which type name describes the literal 3.5 in TypeScript?',
   right='number',
   wrong=['numbr', 'numbre', 'Number'],
   hint='Use the lowercase name reported for a fractional value.',
   why='typeof returns number for both 3.5 and 3.',
   verify={'mode': 'template', 'template': 'console.log((typeof 3.5 === "{choice}") ? "true" : "false");', 'expected': 'true'})

Q('R1-14', 'What is the TypeScript type of the value "42"?',
   right='string',
   wrong=['number', 'object', 'boolean'],
   hint='Look for the two quotation marks.',
   why='Quotation marks make the digits a string.',
   verify={'mode': 'template', 'template': 'console.log((typeof "42" === "{choice}") ? "true" : "false");', 'expected': 'true'})

Q('R1-15', 'What is the TypeScript type of the value true?',
   right='boolean',
   wrong=['number', 'object', 'string'],
   hint='This value can express the result of a comparison.',
   why='The literal true belongs to the same type as false.',
   verify={'mode': 'template', 'template': 'console.log((typeof true === "{choice}") ? "true" : "false");', 'expected': 'true'})

Q('R1-16', 'Complete the type annotation for a numeric score.',
   right='number',
   wrong=['numbr', 'numbre', 'numbers'],
   hint='Use the standard lowercase name for this whole number.',
   why='An ordinary numeric literal has type number.',
   code='let score: ___ = 12;\nconsole.log(score);',
   out='12')

Q('R1-17', 'Convert the text "5" to a number so that adding 2 gives 7.',
   right='Number',
   wrong=['String', 'Boolean', 'Math'],
   hint='Choose the function that reads a numeric value from a string.',
   why='Number("5") returns 5, so + performs addition.',
   code='const input: string = "5";\nconsole.log(___(input) + 2);',
   out='7')

Q('R1-18', 'What does this TypeScript code print?',
   right='10 55',
   wrong=['55 10', '55 55', '10 10'],
   hint='Distinguish arithmetic from joining strings.',
   why='The first + adds numbers. The second joins two strings to form 55.',
   code='console.log(5 + 5);\nconsole.log("5" + "5");')

Q('R1-19', 'What does this TypeScript code print?',
   right='7 -2',
   wrong=['8 -3', '7 -3', '8 -2'],
   hint='Removing a fraction moves either sign towards zero.',
   why='Math.trunc removes the fractional part without rounding.',
   code='console.log(Math.trunc(7.9), Math.trunc(-2.8));')

Q('R1-20', 'Which expression should replace the argument to console.log to display Score 8?',
   right='"Score " + String(n)',
   wrong=['Number("Score ") + n', '"Score" + n', '"Score " + (n + 1)'],
   hint='Preserve the space after the label and join the number as text.',
   why='String converts the number to text before the label and digits are joined.',
   code='let n: number = 8;\nconsole.log(Number("Score ") + n);',
   out='Score 8',
   find='Number("Score ") + n')

Q('R1-21', 'Which TypeScript operator returns the remainder after division?',
   right='%',
   wrong=['/', '**', '*'],
   hint='Think of what remains after making equal groups.',
   why='The % operator gives the remainder. For example, 11 % 4 is 3.')

Q('R1-22', 'What is the value of 8 + 2 * 3?',
   right='14',
   wrong=['30', '24', '18'],
   hint='Apply multiplication before addition.',
   why='Two times three is six. Adding eight gives fourteen.',
   verify={'mode': 'template', 'template': 'console.log((8 + 2 * 3 === {choice}) ? "true" : "false");', 'expected': 'true'})

Q('R1-23', 'What is the value of Math.trunc(9 / 2)?',
   right='4',
   wrong=['4.5', '5', '3'],
   hint='Find the quotient before discarding its fraction.',
   why='Division gives 4.5 and Math.trunc removes the fraction.',
   verify={'mode': 'template', 'template': 'console.log((Math.trunc(9 / 2) === {choice}) ? "true" : "false");', 'expected': 'true'})

Q('R1-24', 'Which expression gives 15 percent of total?',
   right='total * 0.15',
   wrong=['total * 1.5', 'total / 0.15', 'total * 0.05'],
   hint='Express the percentage as a fraction of one hundred.',
   why='Dividing 15 by 100 gives 0.15. Multiplying by that factor gives the required part.',
   verify={'mode': 'template', 'template': 'let total: number = 200;\nconsole.log({choice});', 'expected': '30'})

Q('R1-25', 'Complete the expression to print the remainder of 17 divided by 5.',
   right='%',
   wrong=['/', '-', '*'],
   hint='Three groups of five account for fifteen.',
   why='The % operator returns the two units left over.',
   code='const total: number = 17;\nconsole.log(total ___ 5);',
   out='2')

Q('R1-26', 'Add 2 and 3 before multiplying the sum by 4.',
   right='(2 + 3)',
   wrong=['2 + 3', '(2 - 3)', '(2 * 3)'],
   hint='Group the operation that must happen first.',
   why='Parentheses make the addition run first. The product is 5 times 4.',
   code='const value: number = ___ * 4;\nconsole.log(value);',
   out='20')

Q('R1-27', 'Increase the counter by one using a compound assignment.',
   right='+=',
   wrong=['-=', '*=', '/='],
   hint='Choose the operator that combines addition and assignment.',
   why='n += 1 stores the previous value plus one.',
   code='let n: number = 4;\nn ___ 1;\nconsole.log(n);',
   out='5')

Q('R1-31', 'What does this TypeScript code print?',
   right='10',
   wrong=['8', '7', '12'],
   hint='Each compound assignment updates x.',
   why='Adding three gives five. Multiplying the new value by two gives ten.',
   code='let x: number = 2;\nx += 3;\nx *= 2;\nconsole.log(x);')

Q('R1-32', 'Which replacement computes the mean of a and b?',
   right='(a + b) / 2',
   wrong=['a / 2 + b', '(a - b) / 2', 'a + (b / 2)'],
   hint='Divide the entire sum by the number of values.',
   why='The parentheses put addition first. Without them only b is halved.',
   code='let a: number = 6;\nlet b: number = 10;\nconsole.log(a + b / 2);',
   out='8',
   find='a + b / 2')

Q('R1-33', 'Which characters surround the string literal in this statement? console.log("Eden");',
   right='Double quotation marks',
   wrong=['Round brackets', 'Square brackets', 'Two apostrophes'],
   hint='Look immediately before E and after n.',
   why='The two double quotation marks delimit a string literal.')

Q('R1-34', 'Which statement prints Score: 40 on one line?',
   right='console.log("Score: " + 40);',
   wrong=['console.log("score: " + 40);', 'console.log("Score " + 40);', 'console.log("Score:" + 40);'],
   hint='Check the colon, capital letter and space.',
   why='The + operator appends 40 to the label, which includes a trailing space.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': 'Score: 40'})

Q('R1-35', 'Which statement prints 3 4 on one line?',
   right='console.log(3 + " " + 4);',
   wrong=['console.log(3 + "" + 4);', 'console.log(3 + "-" + 4);', 'console.log(3 + ":" + 4);'],
   hint='Examine the text between the two numbers.',
   why='The quoted space separates the two digits without adding punctuation.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': '3 4'})

Q('R1-36', 'Which statement prints exactly one empty line?',
   right='console.log();',
   wrong=['console.log(0);', 'console.log(1);', 'console.log(2);'],
   hint='An empty line ends with a newline and has no visible characters.',
   why='With no arguments, console.log writes only a newline.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': ''})

Q('R1-37', 'Display the variable after the label to print Score: 12.',
   right='score',
   wrong=['Score', 'socre', 'scores'],
   hint='Match the variable name exactly.',
   why='score has the same spelling and case as the name in the assignment.',
   code='let score: number = 12;\nconsole.log("Score: " + ___);',
   out='Score: 12')

Q('R1-38', 'Which built-in Node.js module provides format for constructing a message before printing it?',
   right='node:util',
   wrong=['node:path', 'node:events', 'node:stream'],
   hint='Look for a general utility module.',
   why='The format function in node:util substitutes values into a format string.')

Q('R1-39', 'Which browser call asks the player to enter a line of text?',
   right='window.prompt("Name")',
   wrong=['console.log("Name")', 'window.alert("Name")', 'window.confirm("Name")'],
   hint='Choose the call that can return an entire line of text.',
   why='window.prompt returns the text entered by the player or null if the player cancels.')

Q('R1-40', 'Which line corrects the unterminated TypeScript string to print Eden?',
   right='console.log("Eden");',
   wrong=['console.log("Eden));', 'console.log(Eden");', 'console.log("End");'],
   hint='Find the end of the string literal.',
   why='A matching double quotation mark must follow the final letter of Eden.',
   code='console.log("Eden);',
   out='Eden',
   find='console.log("Eden);')
