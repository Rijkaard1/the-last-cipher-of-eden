from authoring import Q, OL

Q('R3-04', 'Send the doubled value back to the caller.',
   right='return',
   wrong=['break', 'continue', 'throw'],
   hint='Choose the keyword that supplies the result of a function call.',
   why='return ends the call and provides the product to the output statement.',
   code='function twice($x) {\n  ___ $x * 2;\n}\necho twice(4);',
   out='8')

Q('R3-05', 'Declare both parameters so that add(3, 5) returns 8.',
   right='$a, $b',
   wrong=['$a; $b', '$a + $b', '$a $b'],
   hint='Each operand needs a separate name in the parameter list.',
   why='A comma separates the two parameters. The first receives 3 and the second receives 5.',
   code='function add(___) {\n  return $a + $b;\n}\necho add(3, 5);',
   out='8')

Q('R3-10', 'What does this PHP code print?',
   right='100',
   wrong=['0', '100 0', 'No output'],
   hint='Identify which variable belongs to the function.',
   why='The local $points belongs to resetPoints. The function never imports the global variable.',
   code='$points = 100;\nfunction resetPoints() {\n  $points = 0;\n}\nresetPoints();\necho $points;')

Q('R3-13', 'How many characters are in this PHP string?',
   right='4',
   wrong=['3', '5', '6'],
   hint='Count the letters between the quotation marks.',
   why='strlen counts four bytes because each of these letters uses one byte.',
   code='$word = "Eden";\necho strlen($word);',
   verify={'mode': 'stdout'})

Q('R3-14', 'What is the result of this PHP conversion?',
   right='EDEN',
   wrong=['Eden', 'eden', 'E D E N'],
   hint='Check the direction of the case conversion.',
   why='The uppercase conversion changes d, e and n and leaves the capital E unchanged.',
   code='$word = "Eden";\necho strtoupper($word);',
   verify={'mode': 'stdout'})

Q('R3-15', 'Select the first character of the word.',
   right='0',
   wrong=['1', '2', '3'],
   hint='Indexing starts one position below one.',
   why='Index zero selects E. Index one selects d.',
   code='$word = "Eden";\necho $word[___];',
   out='E')

Q('R3-16', 'Remove spaces from both ends to print [Mia].',
   right='trim',
   wrong=['ltrim', 'rtrim', 'strval'],
   hint='A one-sided operation will leave a gap next to one bracket.',
   why='trim removes leading and trailing whitespace and preserves the letters in the middle.',
   code='$word = "  Mia  ";\necho "[" . ___($word) . "]";',
   out='[Mia]')

Q('R3-17', 'Change the output to I like dogs.',
   right='str_replace',
   wrong=['str_swap', 'str_change', 'replace'],
   hint='The search term comes before its replacement.',
   why='str_replace searches the third argument for cats and substitutes dogs.',
   code='$text = "I like cats";\necho ___("cats", "dogs", $text);',
   out='I like dogs')

Q('R3-19', 'What does this PHP code print?',
   right='Red-Gate',
   wrong=['Red Gate', 'Gate-Red', 'RedGate'],
   hint='Check which argument is the separator.',
   why='implode inserts one hyphen between the two strings in array order.',
   code='$parts = ["Red", "Gate"];\necho implode("-", $parts);')

Q('R3-20', 'What does this PHP code print?',
   right='4',
   wrong=['3', '5', '7'],
   hint='Count the space after Red and start at zero.',
   why='G follows three letters and one space. Its position is 4.',
   code='$text = "Red Gate";\necho strpos($text, "Gate");')

Q('R3-21', 'Replace the update to change the first character and print Bat.',
   right='$word[0] = "B";',
   wrong=['$word[1] = "B";', 'strtoupper($word);', '$word .= "B";'],
   hint='PHP allows a direct byte update. A returned string must otherwise be saved.',
   why='str_replace returns a new string that the original code discards. Assigning B at offset zero updates $word directly.',
   code='$word = "Cat";\nstr_replace("C", "B", $word);\necho $word;',
   out='Bat',
   find='str_replace("C", "B", $word);')

Q('R3-22', 'Which index replaces 4 to print the last letter?',
   right='3',
   wrong=['0', '1', '2'],
   hint='Subtract one from the number of letters.',
   why='The valid positions in Eden run from zero through three. Position four is past the end.',
   code='$word = "Eden";\necho $word[4];',
   out='n',
   find='4')

Q('R3-26', 'Append 30 to the end of the array.',
   right='array_push',
   wrong=['array_unshift', 'array_append', 'array_add'],
   hint='The first two elements must keep their positions.',
   why='array_push adds the new element after the existing elements.',
   code='$a = [10, 20];\n___($a, 30);\necho implode(",", $a);',
   out='10,20,30')

OL('R3-33', 'Arrange the lines to set the level, test it and print Strong 7 inside the branch.',
   lines=['$level = 7;', 'if ($level > 5)', '  echo "Strong $level";'],
   hint='The condition reads a variable that must already have a value.',
   why='The assignment sets the level to 7. The test succeeds, so PHP inserts the value of $level into the message.',
   out='Strong 7')

OL('R3-34', 'Arrange the lines to define a greeting function first, call it and print Hello.',
   lines=['$greet = function () {', '  return "Hello";', '};', '$message = $greet();', 'echo $message;'],
   hint='Finish the function expression before using its result.',
   why='The function returns Hello. The call stores that string for the final output.',
   out='Hello')

OL('R3-35', 'Arrange the lines to fill an empty array in a loop and print 0,1 after the loop.',
   lines=['$a = [];', 'for ($i = 0; $i < 2; $i++) {', '  $a[] = $i;', '}', 'echo implode(",", $a);'],
   hint='Create the array before the loop and append inside the braces.',
   why='The loop adds the two counter values in order. Joining the finished array places a comma between them.',
   out='0,1')

OL('R3-36', 'Arrange the lines to use the supplied player name to print Hello, Eden.',
   lines=['$player = "Eden";', '$message = "Hello, " . $player;', 'echo $message;'],
   hint='Follow the dependency from the name to the message.',
   why='The program needs the player name to construct the greeting and then needs the greeting to print it.',
   out='Hello, Eden')

OL('R3-37', 'Arrange the lines to initialise the sum, add each value in the loop and print 7 afterwards.',
   lines=['$sum = 0;', 'foreach ([3, 4] as $n) {', '  $sum += $n;', '}', 'echo $sum;'],
   hint='Initialise once outside the loop.',
   why='The loop adds 3 and then 4. The output belongs after the closing brace.',
   out='7')

OL('R3-38', 'Arrange the lines to define the function first, double 5 and print the stored result.',
   lines=['function twice($n) {', '  return $n * 2;', '}', '$result = twice(5);', 'echo $result;'],
   hint='The return statement belongs inside the function.',
   why='The function doubles its parameter. The call supplies 5 and stores 10 for the output.',
   out='10')

OL('R3-39', 'Arrange the lines to sort the numbers in ascending order and print the smallest.',
   lines=['$a = [5, 2, 10];', 'sort($a, SORT_NUMERIC);', 'echo $a[0];'],
   hint='Read the first element after changing the array order.',
   why='SORT_NUMERIC orders the values as numbers and sort reindexes the array from zero.',
   out='2')

OL('R3-40', 'Arrange the lines to count up to 3 and print only the final counter.',
   lines=['$count = 0;', 'while ($count < 3) {', '  $count++;', '}', 'echo $count;'],
   hint='The loop must update its own condition.',
   why='The counter rises from 0 to 3 inside the braces. The program prints once after the test fails.',
   out='3')
