from authoring import Q, OL

Q('R0-04', 'What does this PHP code print?',
   right='Hello, Eden',
   wrong=['"Hello, Eden"', 'Hello Eden', 'hello, eden'],
   hint='Look at the characters between the quotation marks.',
   why='echo outputs the string without its delimiters.',
   code='echo "Hello, Eden";')

Q('R0-08', 'Which PHP keyword introduces a conditional branch?',
   right='if',
   wrong=['when', 'then', 'decide'],
   hint='A condition in parentheses follows this keyword.',
   why='An if statement runs its first branch when the condition is true.')
