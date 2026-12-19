from authoring import Q, OL

Q('R1-01', 'Which character cannot start the name immediately after the $ in a PHP variable?',
   right='A digit',
   wrong=['An underscore', 'A lowercase letter', 'An uppercase letter'],
   hint='A name may contain numbers after its first character.',
   why='A digit can follow a letter or an underscore in a variable name. It cannot come first.')

Q('R1-02', 'What does the assignment $score = 10 do?',
   right='Stores 10 in $score',
   wrong=['Tests whether $score equals 10', 'Adds 10 to the current score', 'Displays the value of $score'],
   hint='Read the expression on the right before looking at the variable on the left.',
   why='The single equals sign assigns the value on the right to $score.')

Q('R1-03', 'Which is a valid PHP variable name?',
   right='$myScore',
   wrong=['$1yScore', '$my Score', '$my-Score'],
   hint='A name cannot begin with a digit or contain spaces or subtraction signs.',
   why='$myScore begins with a letter after the dollar sign and contains only letters thereafter.')

Q('R1-04', 'Which value remains after these assignments?',
   right='9',
   wrong=['2', '11', '29'],
   hint='Follow the assignments from top to bottom.',
   why='The second assignment replaces 2 with 9.',
   code='$level = 2;\n$level = 9;\necho $level;',
   verify={'mode': 'stdout'})

Q('R1-05', 'Which variable name correctly spells both words in player score using camel case?',
   right='$playerScore',
   wrong=['$playerScroe', '$plaerScore', '$playerscore'],
   hint='The second word begins with an uppercase letter.',
   why='$playerScore preserves both words and capitalises the S in Score.')

Q('R1-06', 'Assign 10 to $lives.',
   right='=',
   wrong=['==', '-=', '+='],
   hint='The old value must be replaced.',
   why='The assignment operator = stores 10 regardless of the previous value.',
   code='$lives = 3;\n$lives ___ 10;\necho $lives;',
   out='10')

Q('R1-07', 'Which operator increases the balance by 5?',
   right='+=',
   wrong=['=', '-=', '*='],
   hint='Keep the original eight coins and add five more.',
   why='$coins += 5 adds 5 to the current value and stores 13.',
   code='$coins = 8;\n$coins ___ 5;\necho $coins;',
   out='13')

Q('R1-08', 'What does this PHP code print?',
   right='14',
   wrong=['20', '7', '41'],
   hint='Find the last write before echo.',
   why='The final assignment replaces 7 with 14. None of the assignments adds the old value.',
   code='$hp = 20;\n$hp = 7;\n$hp = 14;\necho $hp;')

Q('R1-09', 'What does this PHP code print?',
   right='9 4',
   wrong=['9 9', '4 4', '4 9'],
   hint='Consider when the second variable receives its value.',
   why='$b receives the number 4. Updating $a leaves that copy unchanged.',
   code='$a = 4;\n$b = $a;\n$a = 9;\necho $a . " " . $b;')

Q('R1-10', 'Which replacement for the last line displays 12?',
   right='echo $points;',
   wrong=['echo $point;', 'echo $POINTS;', 'echo "points";'],
   hint='Compare every letter with the variable in the assignment.',
   why='PHP variable names are case-sensitive. Only $points matches the original spelling.',
   code='$points = 12;\necho $Points;',
   out='12',
   find='echo $Points;')

Q('R1-11', 'Which PHP type holds the literal 42?',
   right='int',
   wrong=['float', 'string', 'bool'],
   hint='There are no quotes or decimal points in this literal.',
   why='PHP represents a whole number in this range as an int.')

Q('R1-12', 'Which PHP type represents text such as "Gate"?',
   right='string',
   wrong=['float', 'array', 'bool'],
   hint='A sequence of characters forms one value.',
   why='The quoted word is a string, even when it contains only one character.')

Q('R1-13', 'Which type name describes the literal 3.5 in PHP?',
   right='float',
   wrong=['flaot', 'flot', 'Float'],
   hint='Use the lowercase name reported for a fractional value.',
   why='get_debug_type returns float for a floating-point literal.',
   verify={'mode': 'template', 'template': 'echo (get_debug_type(3.5) === "{choice}") ? "true" : "false";', 'expected': 'true'})

Q('R1-14', 'What is the PHP type of the value "42"?',
   right='string',
   wrong=['int', 'float', 'bool'],
   hint='Look for the two quotation marks.',
   why='Quotation marks make the digits a string.',
   verify={'mode': 'template', 'template': 'echo (get_debug_type("42") === "{choice}") ? "true" : "false";', 'expected': 'true'})

Q('R1-15', 'What is the PHP type of the value true?',
   right='bool',
   wrong=['int', 'float', 'string'],
   hint='This value can express the result of a comparison.',
   why='The literal true belongs to the same type as false.',
   verify={'mode': 'template', 'template': 'echo (get_debug_type(true) === "{choice}") ? "true" : "false";', 'expected': 'true'})

Q('R1-16', 'Complete the type name so that the test prints Yes.',
   right='int',
   wrong=['Int', 'ini', 'num'],
   hint='Use the standard lowercase name for this whole number.',
   why='get_debug_type reports int for this whole number.',
   code='$score = 12;\necho get_debug_type($score) === "___" ? "Yes" : "No";',
   out='Yes')

Q('R1-17', 'Convert the text "5" to a number so that adding 2 gives 7.',
   right='intval',
   wrong=['strlen', 'is_int', 'ord'],
   hint='Choose the function that reads a numeric value from a string.',
   why='intval reads the digits as the integer 5. Adding 2 gives 7.',
   code='echo ___("5") + 2;',
   out='7')

Q('R1-18', 'What does this PHP code print?',
   right='10 55',
   wrong=['55 10', '55 55', '10 10'],
   hint='Distinguish arithmetic from joining strings.',
   why='The + operator adds two integers. Each dot joins text, producing a space followed by 55.',
   code='echo 5 + 5;\necho " " . "5" . "5";')

Q('R1-19', 'What does this PHP code print?',
   right='7 -2',
   wrong=['8 -3', '7 -3', '8 -2'],
   hint='Removing a fraction moves either sign towards zero.',
   why='Casting to int discards the fractional part of each value.',
   code='echo (int)7.9 . " " . (int)(-2.8);')

Q('R1-20', 'Which expression should replace the argument to echo to display Score 8?',
   right='"Score " . $n',
   wrong=['"Score" . $n', '"Score " + $n', '"Score " . "$n!"'],
   hint='Preserve the space after the label and join the number as text.',
   why='PHP uses a dot for concatenation. The plus sign requests arithmetic on a nonnumeric label.',
   code='$n = 8;\necho "Score " + $n;',
   out='Score 8',
   find='"Score " + $n')

Q('R1-21', 'Which PHP operator returns the remainder after division?',
   right='%',
   wrong=['/', '**', '*'],
   hint='Think of what remains after making equal groups.',
   why='The % operator gives the remainder. For example, 11 % 4 is 3.')

Q('R1-22', 'What is the value of 8 + 2 * 3?',
   right='14',
   wrong=['30', '24', '18'],
   hint='Apply multiplication before addition.',
   why='Two times three is six. Adding eight gives fourteen.',
   verify={'mode': 'template', 'template': 'echo (8 + 2 * 3 === {choice}) ? "true" : "false";', 'expected': 'true'})

Q('R1-23', 'What is the value of intdiv(9, 2)?',
   right='4',
   wrong=['4.5', '5', '3'],
   hint='Find the quotient and discard its fractional part.',
   why='intdiv returns the integer quotient. Nine divided by two gives four with one left over.',
   verify={'mode': 'template', 'template': 'echo (intdiv(9, 2) === {choice}) ? "true" : "false";', 'expected': 'true'})

Q('R1-24', 'Which expression gives 15 percent of $total?',
   right='$total * 0.15',
   wrong=['$total * 1.5', '$total / 0.15', '$total * 0.05'],
   hint='Express the percentage as a fraction of one hundred.',
   why='Dividing 15 by 100 gives 0.15. Multiplying by that factor gives the required part.',
   verify={'mode': 'template', 'template': '$total = 200;\necho {choice};', 'expected': '30'})

Q('R1-25', 'Complete the expression to print the remainder of 17 divided by 5.',
   right='%',
   wrong=['/', '-', '*'],
   hint='Three groups of five account for fifteen.',
   why='The % operator returns the two units left over.',
   code='echo 17 ___ 5;',
   out='2')

Q('R1-26', 'Add 2 and 3 before multiplying the sum by 4.',
   right='(2 + 3)',
   wrong=['2 + 3', '(2 - 3)', '(2 * 3)'],
   hint='Group the operation that must happen first.',
   why='Parentheses make the addition run first. The product is 5 times 4.',
   code='echo ___ * 4;',
   out='20')

Q('R1-27', 'Increase the counter by one using a compound assignment.',
   right='+=',
   wrong=['-=', '*=', '/='],
   hint='Choose the operator that combines addition and assignment.',
   why='$n += 1 stores the previous value plus one.',
   code='$n = 4;\n$n ___ 1;\necho $n;',
   out='5')

Q('R1-33', 'Which characters surround the string literal in this statement? echo "Eden";',
   right='Double quotation marks',
   wrong=['Round brackets', 'Square brackets', 'Two apostrophes'],
   hint='Look immediately before E and after n.',
   why='The two double quotation marks delimit a string literal.')

Q('R1-34', 'Which statement prints Score: 40 on one line?',
   right='echo "Score: " . 40;',
   wrong=['echo "score: " . 40;', 'echo "Score " . 40;', 'echo "Score:" . 40;'],
   hint='Check the colon, capital letter and space.',
   why='The dot appends 40 to the label, which includes a trailing space.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': 'Score: 40'})

Q('R1-35', 'Which statement prints 3 4 on one line?',
   right='echo 3 . " " . 4;',
   wrong=['echo 3 . "" . 4;', 'echo 3 . "-" . 4;', 'echo 3 . ":" . 4;'],
   hint='Examine the text between the two numbers.',
   why='The quoted space separates the two digits without adding punctuation.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': '3 4'})

Q('R1-36', 'Which statement prints exactly one empty line?',
   right='echo "\\n";',
   wrong=['echo "n";', 'echo "0";', 'echo "t";'],
   hint='An empty line ends with a newline and has no visible characters.',
   why='Inside double quotes, the escape sequence \\n represents a newline.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': ''})

Q('R1-37', 'Display the variable after the label to print Score: 12.',
   right='$score',
   wrong=['$Score', '$socre', '$scores'],
   hint='Match the variable name exactly.',
   why='$score has the same spelling and case as the name in the assignment.',
   code='$score = 12;\necho "Score: " . ___;',
   out='Score: 12')

Q('R1-38', 'Which import is required before calling the built-in PHP function sqrt?',
   right='None',
   wrong=['use Math;', 'require "sqrt.php";', 'include "math.php";'],
   hint='Consider whether the function belongs to a separate library.',
   why='PHP provides sqrt directly. It accepts a number and returns its square root.')

Q('R1-39', 'Which PHP call reads one line from standard input in a command-line program?',
   right='fgets(STDIN)',
   wrong=['fwrite(STDOUT, "Name")', 'strlen("Name")', 'fgetc(STDIN)'],
   hint='Choose the call that can return an entire line of text.',
   why='fgets reads a line from the stream. fgetc reads only one character.')

Q('R1-40', 'Which line repairs the missing quotation mark and prints Eden?',
   right='echo "Eden";',
   wrong=['echo "Eden);', 'echo Eden";', 'echo "End";'],
   hint='Find the end of the string literal.',
   why='A matching double quotation mark must follow the final letter of Eden.',
   code='echo "Eden;',
   out='Eden',
   find='echo "Eden;')
