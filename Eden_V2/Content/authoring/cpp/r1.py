from authoring import Q

Q('R1-01', 'Which character cannot start a C++ variable name?',
   right='A digit',
   wrong=['An underscore', 'A lowercase letter', 'An uppercase letter'],
   hint='A name may contain numbers after its first character.',
   why='A digit can follow a letter or an underscore in a variable name. It cannot come first.')

Q('R1-02', 'What does the assignment score = 10 do?',
   right='Stores 10 in score',
   wrong=['Tests whether score equals 10', 'Adds 10 to the current score', 'Displays the value of score'],
   hint='Read the expression on the right before looking at the variable on the left.',
   why='The single equals sign assigns the value on the right to score.')

Q('R1-03', 'Which name is valid for a C++ variable?',
   right='myScore',
   wrong=['1yScore', 'my Score', 'my-Score'],
   hint='Look at the first character and check for punctuation.',
   why='myScore starts with a letter. The other options start with a digit or contain a space or hyphen.',
   verify={'mode': 'template', 'template': 'int {choice} = 8;\nstd::cout << {choice};', 'expected': '8'})

Q('R1-04', 'Which value remains after these assignments?',
   right='9',
   wrong=['2', '11', '29'],
   hint='Follow the assignments from top to bottom.',
   why='The second assignment replaces 2 with 9.',
   code='int level = 2;\nlevel = 9;\nstd::cout << level;',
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
   code='int lives = 3;\nlives ___ 10;\nstd::cout << lives;',
   out='10')

Q('R1-07', 'Which operator increases the balance by 5?',
   right='+=',
   wrong=['=', '-=', '*='],
   hint='Keep the original eight coins and add five more.',
   why='coins += 5 adds 5 to the current value and stores 13.',
   code='int coins = 8;\ncoins ___ 5;\nstd::cout << coins;',
   out='13')

Q('R1-08', 'What does this C++ code print?',
   right='14',
   wrong=['20', '7', '41'],
   hint='Trace the assignments in order.',
   why='Both assignments replace the previous value. The last one stores 14.',
   code='int hp = 20;\nhp = 7;\nhp = 14;\nstd::cout << hp;')

Q('R1-09', 'What does this C++ code print?',
   right='9 4',
   wrong=['9 9', '4 4', '4 9'],
   hint='Consider when the second variable receives its value.',
   why='b receives the number 4. Updating a leaves that copy unchanged.',
   code='int a = 4;\nint b = a;\na = 9;\nstd::cout << a << " " << b;')

Q('R1-10', 'Which identifier should replace Points to display 12?',
   right='points',
   wrong=['POINTS', 'point', 'Points'],
   hint='Compare the upper and lower case letters in the two lines.',
   why='C++ identifiers are case-sensitive. Only points matches the declaration.',
   code='int points = 12;\nstd::cout << Points;',
   out='12',
   find='Points')

Q('R1-11', 'Which built-in C++ type does the literal 42 have?',
   right='int',
   wrong=['double', 'bool', 'char'],
   hint='The literal has no decimal point, quotation marks or suffix.',
   why='An unsuffixed decimal integer literal has type int when its value fits in that type.')

Q('R1-12', 'Which standard C++ type stores a sequence of characters that can grow?',
   right='std::string',
   wrong=['char', 'double', 'std::size_t'],
   hint='A player name can contain more than one character.',
   why='A std::string owns a sequence of characters and can grow as text is appended.')

Q('R1-13', 'Which type does C++ infer for the literal 3.5?',
   right='double',
   wrong=['Double', 'duble', 'dobule'],
   hint='The literal has a decimal point and no suffix.',
   why='An unsuffixed floating-point literal has type double. The type name uses lowercase letters.',
   verify={'mode': 'template', 'template': 'std::cout << std::is_same_v<decltype(3.5), {choice}>;', 'expected': '1'})

Q('R1-16', 'Declare lives as a signed integer using the standard keyword.',
   right='int',
   wrong=['Int', 'itn', 'in'],
   hint='The keyword has three lowercase letters.',
   why='The int type holds whole numbers, including negative values.',
   code='___ lives = 8;\nstd::cout << lives;',
   out='8')

Q('R1-17', 'Convert the text "5" to an integer so that the result is 7.',
   right='std::stoi',
   wrong=['std::to_string', 'std::size', 'std::abs'],
   hint='Look for the function that reads an integer from a string.',
   why='std::stoi converts the string to the integer 5 before addition.',
   code='std::string digits = "5";\nstd::cout << ___(digits) + 2;',
   out='7')

Q('R1-20', 'Which replacement for the final part of the output line, starting at +, prints Score 8?',
   right='+ std::to_string(n);',
   wrong=['+ "n";', '+ std::to_string(n + 1);', '+ n;'],
   hint='The label is a string and n is an integer.',
   why='std::to_string converts the integer to its decimal digits, which can be appended to label.',
   code='std::string label = "Score ";\nint n = 8;\nstd::cout << label + n;',
   out='Score 8',
   find='+ n;')

Q('R1-22', 'What value does this C++ expression print?',
   right='14',
   wrong=['30', '24', '18'],
   hint='Evaluate the multiplication first.',
   why='The product is 6. Adding 8 gives 14.',
   code='std::cout << 8 + 2 * 3;',
   verify={'mode': 'stdout'})

Q('R1-23', 'What value does this C++ expression print?',
   right='4',
   wrong=['4.5', '5', '3'],
   hint='Check the type of each operand.',
   why='Both operands are integers, so the quotient is truncated towards zero.',
   code='std::cout << 9 / 2;',
   verify={'mode': 'stdout'})

Q('R1-24', 'Which expression calculates 15 percent of total?',
   right='total * 0.15',
   wrong=['total * 1.5', 'total / 0.15', 'total * 0.05'],
   hint='Convert 15 percent to a fraction of one hundred.',
   why='The decimal factor 0.15 represents fifteen hundredths. Multiplying 200 by that factor gives 30.',
   verify={'mode': 'template', 'template': 'double total = 200;\nstd::cout << {choice};', 'expected': '30'})

Q('R1-25', 'Complete the expression to print the remainder of 17 divided by 5.',
   right='%',
   wrong=['/', '-', '*'],
   hint='Three groups of five account for fifteen.',
   why='The % operator returns the two units left over.',
   code='std::cout << 17 ___ 5;',
   out='2')

Q('R1-26', 'Add 2 and 3 before multiplying the sum by 4.',
   right='(2 + 3)',
   wrong=['2 + 3', '(2 - 3)', '(2 * 3)'],
   hint='Group the operation that must happen first.',
   why='Parentheses make the addition run first. The product is 5 times 4.',
   code='std::cout << ___ * 4;',
   out='20')

Q('R1-27', 'Increase the counter by one using a compound assignment.',
   right='+=',
   wrong=['-=', '*=', '/='],
   hint='Choose the operator that combines addition and assignment.',
   why='n += 1 stores the previous value plus one.',
   code='int n = 4;\nn ___ 1;\nstd::cout << n;',
   out='5')

Q('R1-30', 'What does this C++ code print?',
   right='4.5',
   wrong=['4', '5', '4.0'],
   hint='Compare the types of the two operands.',
   why='The literal 9.0 has type double. The division uses floating-point arithmetic and preserves the fraction.',
   code='std::cout << 9.0 / 2;')

Q('R1-31', 'What does this C++ code print?',
   right='10',
   wrong=['8', '7', '12'],
   hint='Each compound assignment updates x.',
   why='Adding three gives five. Multiplying the new value by two gives ten.',
   code='int x = 2;\nx += 3;\nx *= 2;\nstd::cout << x;')

Q('R1-32', 'Which replacement computes the mean of a and b?',
   right='(a + b) / 2',
   wrong=['a / 2 + b', '(a - b) / 2', 'a + (b / 2)'],
   hint='Divide the entire sum by the number of values.',
   why='The parentheses put addition first. Without them only b is halved.',
   code='double a = 6, b = 10;\nstd::cout << a + b / 2;',
   out='8',
   find='a + b / 2')

Q('R1-33', 'Which delimiters enclose an ordinary C++ string literal?',
   right='Double quotation marks',
   wrong=['Single quotation marks', 'Square brackets', 'Angle brackets'],
   hint='Think of the difference between a single character and a word.',
   why='Double quotation marks delimit a string literal such as "Eden". Single quotation marks delimit a character literal such as \'E\'.')

Q('R1-34', 'Which statement displays Score: 40 exactly?',
   right='std::cout << "Score: " << 40;',
   wrong=['std::cout << "score: " << 40;', 'std::cout << "Score " << 40;', 'std::cout << "Score:" << 40;'],
   hint='Check the capital letter, colon and space.',
   why='The first insertion supplies the label and a space. The second inserts the number 40.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': 'Score: 40'})

Q('R1-35', 'Which statement displays 3 and 4 separated by one space?',
   right='std::cout << 3 << " " << 4;',
   wrong=['std::cout << 3 << "" << 4;', 'std::cout << 3 << "," << 4;', 'std::cout << 3 << "-" << 4;'],
   hint='Examine the string inserted between the values.',
   why='The stream inserts the quoted space between the two numbers.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': '3 4'})

Q('R1-36', 'Which statement prints a single empty line?',
   right='std::cout << "\\n";',
   wrong=['std::cout << "n";', 'std::cout << "0";', 'std::cout << "/n";'],
   hint='The newline escape begins with a backslash.',
   why='The escape sequence \\n writes one newline character.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': ''})

Q('R1-37', 'Display the variable after the label to print Score: 12.',
   right='score',
   wrong=['Score', 'socre', 'scores'],
   hint='Match the variable name exactly.',
   why='score has the same spelling and case as the name in the assignment.',
   code='int score = 12;\nstd::cout << "Score: " << ___;',
   out='Score: 12')

Q('R1-38', 'Which standard header declares std::cout?',
   right='<iostream>',
   wrong=['<fstream>', '<iomanip>', '<sstream>'],
   hint='The standard output stream belongs to the input and output library.',
   why='Including <iostream> provides the declaration of std::cout for console output.')

Q('R1-39', 'Which call reads a complete line, including spaces, into a std::string named player?',
   right='std::getline(std::cin, player);',
   wrong=['std::cin >> player;', 'std::cout << player;', 'std::cin.ignore();'],
   hint='Formatted extraction normally stops at whitespace.',
   why='std::getline reads up to the newline and preserves spaces within the name.')

Q('R1-40', 'Which replacement line closes the string and prints Eden?',
   right='std::cout << "Eden";',
   wrong=['std::cout << "Eden;', 'std::cout << Eden";', 'std::cout << "End";'],
   hint='Find the matching quotation mark after the last letter.',
   why='A closing double quotation mark ends the literal before the semicolon.',
   code='std::cout << "Eden;',
   out='Eden',
   find='std::cout << "Eden;')
