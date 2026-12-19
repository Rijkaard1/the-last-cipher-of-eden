from authoring import Q, OL

Q('R0-03', 'Which statement prints Hello, Eden exactly?',
   right='console.log("Hello, Eden");',
   wrong=['console.log("Hello Eden");', 'console.log("Hello, eden");', 'console.write("Hello, Eden");'],
   hint='Check the method name, the punctuation and both capital letters.',
   why='console.log writes the quoted characters, including the comma and space.',
   verify={'mode': 'template', 'template': '{choice}', 'expected': 'Hello, Eden'})

Q('R0-08', 'Which JavaScript keyword introduces a conditional branch?',
   right='if',
   wrong=['when', 'then', 'decide'],
   hint='A condition in parentheses follows this keyword.',
   why='An if statement runs its first branch when the condition is true.')
