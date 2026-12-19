from authoring import Q, OL

Q('R3-04', 'Send the doubled value back to the caller.',
   right='return',
   wrong=['break', 'continue', 'throw'],
   hint='Choose the keyword that supplies the result of a function call.',
   why='return ends the call and provides the product to the output statement.',
   code='function twice(x: number) {\n  ___ x * 2;\n}\nconsole.log(twice(4));',
   out='8')

Q('R3-05', 'Declare both parameters so that add(3, 5) returns 8.',
   right='a: number, b: number',
   wrong=['a: number; b: number', 'a: number + b: number', 'a: number b: number'],
   hint='Each operand needs a separate name in the parameter list.',
   why='A comma separates the two parameters. The first receives 3 and the second receives 5.',
   code='function add(___): number {\n  return a + b;\n}\nconsole.log(add(3, 5));',
   out='8')

Q('R3-13', 'How many characters are in this TypeScript string?',
   right='4',
   wrong=['3', '5', '6'],
   hint='Count the letters between the quotation marks.',
   why='The length property counts four code units for these four letters.',
   code='let word: string = "Eden";\nconsole.log(word.length);',
   verify={'mode': 'stdout'})

Q('R3-14', 'What is the result of this TypeScript conversion?',
   right='EDEN',
   wrong=['Eden', 'eden', 'E D E N'],
   hint='Check the direction of the case conversion.',
   why='The uppercase conversion changes d, e and n and leaves the capital E unchanged.',
   code='let word: string = "Eden";\nconsole.log(word.toUpperCase());',
   verify={'mode': 'stdout'})

Q('R3-15', 'Select the first character of the word.',
   right='0',
   wrong=['1', '2', '3'],
   hint='Indexing starts one position below one.',
   why='Index zero selects E. Index one selects d.',
   code='let word: string = "Eden";\nconsole.log(word[___]);',
   out='E')

Q('R3-16', 'Remove spaces from both ends to print [Mia].',
   right='trim',
   wrong=['trimStart', 'trimEnd', 'slice'],
   hint='A one-sided operation will leave a gap next to one bracket.',
   why='trim removes leading and trailing whitespace and preserves the letters in the middle.',
   code='let word: string = "  Mia  ";\nconsole.log("[" + word.___() + "]");',
   out='[Mia]')

Q('R3-17', 'Change the output to I like dogs.',
   right='replace',
   wrong=['slice', 'concat', 'split'],
   hint='The search term comes before its replacement.',
   why='replace returns a new string with dogs in place of cats.',
   code='let text: string = "I like cats";\nconsole.log(text.___("cats", "dogs"));',
   out='I like dogs')

Q('R3-20', 'What does this TypeScript code print?',
   right='4',
   wrong=['3', '5', '7'],
   hint='Count the space after Red and start at zero.',
   why='G follows three letters and one space. Its position is 4.',
   code='let text: string = "Red Gate";\nconsole.log(text.indexOf("Gate"));')

Q('R3-21', 'Which replacement produces Bat without assigning to a string index?',
   right='word = "B" + word.slice(1);',
   wrong=['word.replace("C", "B");', 'word = word + "B";', 'word = "B" + word.slice(2);'],
   hint='Strings are immutable. Build a new value from B and the remaining letters.',
   why='The indexed assignment is invalid. The new string starts with B and keeps the suffix "at".',
   code='"use strict";\nlet word: string = "Cat";\nword[0] = "B";\nconsole.log(word);',
   out='Bat',
   find='word[0] = "B";')

Q('R3-22', 'Which index replaces 4 to print the last letter?',
   right='3',
   wrong=['0', '1', '2'],
   hint='Subtract one from the number of letters.',
   why='The valid positions in Eden run from zero through three. Position four is past the end.',
   code='let word: string = "Eden";\nconsole.log(word[4]);',
   out='n',
   find='4')

Q('R3-26', 'Append 30 to the end of the array.',
   right='push',
   wrong=['unshift', 'pop', 'shift'],
   hint='The first two elements must keep their positions.',
   why='push appends an element. unshift would place it at the front.',
   code='let a: number[] = [10, 20];\na.___(30);\nconsole.log(a.join(","));',
   out='10,20,30')

Q('R3-32', 'What does this TypeScript code print?',
   right='0 Mia 1 Leo 2 Ana',
   wrong=['1 Mia 2 Leo 3 Ana', 'Mia 0 Leo 1 Ana 2', '0 Mia 1 Leo'],
   hint='Pair each counter value with the item at that index.',
   why='The loop visits indices 0, 1 and 2 in order and prints each index before its name.',
   code='let team: string[] = ["Mia", "Leo", "Ana"];\nfor (let i: number = 0; i < team.length; i++) {\n  console.log(i, team[i]);\n}')

OL('R3-33', 'Arrange the lines to set the level, test it and print Strong inside the branch.',
   lines=['let level: number = 7;', 'if (level > 5)', '  console.log("Strong");'],
   hint='The condition reads a variable that must already have a value.',
   why='The assignment precedes the test. The next statement prints Strong only when the level exceeds five.',
   out='Strong')

OL('R3-34', 'Arrange the lines to define a greeting function first, call it and print Hello.',
   lines=['const greet = () => {', '  return "Hello";', '};', 'let message: string = greet();', 'console.log(message);'],
   hint='Finish the function expression before using its result.',
   why='The function returns Hello. The call stores that string for the final output.',
   out='Hello')

OL('R3-35', 'Arrange the lines to fill an empty array in a loop and print 0,1 after the loop.',
   lines=['let a: number[] = [];', 'for (let i: number = 0; i < 2; i++) {', '  a.push(i);', '}', 'console.log(a.join(","));'],
   hint='Create the array before the loop and append inside the braces.',
   why='The loop adds the two counter values in order. Joining the finished array places a comma between them.',
   out='0,1')

OL('R3-36', 'Arrange the lines to use the supplied player name to print Hello, Eden.',
   lines=['let player: string = "Eden";', 'let message: string = "Hello, " + player;', 'console.log(message);'],
   hint='Follow the dependency from the name to the message.',
   why='The program needs the player name to construct the greeting and then needs the greeting to print it.',
   out='Hello, Eden')

OL('R3-37', 'Arrange the lines to initialise the sum, add each value in the loop and print 7 afterwards.',
   lines=['let sum: number = 0;', 'for (const n of [3, 4]) {', '  sum += n;', '}', 'console.log(sum);'],
   hint='Initialise once outside the loop.',
   why='The loop adds 3 and then 4. The output belongs after the closing brace.',
   out='7')

OL('R3-38', 'Arrange the lines to define the function first, double 5 and print the stored result.',
   lines=['function twice(n: number) {', '  return n * 2;', '}', 'let result: number = twice(5);', 'console.log(result);'],
   hint='The return statement belongs inside the function.',
   why='The function doubles its parameter. The call supplies 5 and stores 10 for the output.',
   out='10')

OL('R3-39', 'Arrange the lines to sort the numbers in ascending order and print the smallest.',
   lines=['let a: number[] = [5, 2, 10];', 'a.sort((a, b) => a - b);', 'console.log(a[0]);'],
   hint='Read the first element after changing the array order.',
   why='The comparison function orders numbers by value, giving 2, 5 and 10.',
   out='2')

OL('R3-40', 'Arrange the lines to count up to 3 and print only the final counter.',
   lines=['let count: number = 0;', 'while (count < 3) {', '  count++;', '}', 'console.log(count);'],
   hint='The loop must update its own condition.',
   why='The counter rises from 0 to 3 inside the braces. The program prints once after the test fails.',
   out='3')
