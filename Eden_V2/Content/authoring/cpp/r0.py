from authoring import Q

Q('R0-05', 'Which operator assigns a value to an existing C++ variable?',
   right='=',
   wrong=['==', '!=', '<='],
   hint='Compare a single equals sign with a pair.',
   why='The assignment x = 7 stores 7 in x. The expression x == 7 tests equality.')

Q('R0-06', 'Which declaration creates an integer named level with the value 7?',
   right='int level = 7;',
   wrong=['int 7 = level;', 'int level == 7;', 'int level = 17;'],
   hint='Read the type and the variable name before checking the initial value.',
   why='The declaration begins with int and initialises level to 7.',
   verify={'mode': 'template', 'template': '{choice}\nstd::cout << level;', 'expected': '7'})

Q('R0-07', 'What does this C++ code print?',
   right='12',
   wrong=['score', 'score = 12', '0'],
   hint='Check whether the name is in quotation marks.',
   why='The stream receives the value stored in score, which is 12.',
   code='int score = 12;\nstd::cout << score;')

Q('R0-08', 'Which C++ keyword introduces a conditional branch?',
   right='if',
   wrong=['when', 'then', 'decide'],
   hint='A condition in parentheses follows this keyword.',
   why='An if statement runs its first branch when the condition is true.')
