from authoring import Q, OL

Q('R0-01', 'Which TypeScript call writes a message to the browser console?',
   right='console.log()',
   wrong=['console.read()', 'window.input()', 'screen.write()'],
   hint='Look for a method that records a message.',
   why='console.log sends its arguments to the console.')

Q('R0-02', 'Which pair begins a single-line comment in TypeScript?',
   right='//',
   wrong=['**', '##', '--'],
   hint='The same character appears twice at the start of the comment.',
   why='TypeScript ignores the text after // up to the end of the line.')

Q('R0-04', 'What does this TypeScript code print?',
   right='Hello, Eden',
   wrong=['"Hello, Eden"', 'Hello Eden', 'hello, eden'],
   hint='Look at the characters between the quotation marks.',
   why='console.log prints the string without its delimiters.',
   code='console.log("Hello, Eden");')

Q('R0-08', 'Which TypeScript keyword introduces a conditional branch?',
   right='if',
   wrong=['when', 'then', 'decide'],
   hint='A condition in parentheses follows this keyword.',
   why='An if statement runs its first branch when the condition is true.')
