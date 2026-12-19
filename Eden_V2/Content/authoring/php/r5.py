from authoring import Q, OL

Q('R5-01', 'A bubble sort compares three items in two passes. The second pass omits the last item. How many adjacent comparisons occur in total?',
   right='3',
   wrong=['2', '4', '6'],
   hint='Count adjacent pairs in each unsorted section.',
   why='The first pass compares two pairs. The second compares one more pair.')

Q('R5-02', 'Which sequence results from sorting these numbers in descending order?',
   right='9,4,1',
   wrong=['1,4,9', '4,9,1', '9,1,4'],
   hint='Read the largest number first.',
   why='The descending comparison places 9 before 4 and 4 before 1.',
   code='$a = [4, 1, 9];\nrsort($a, SORT_NUMERIC);\necho implode(",", $a);',
   verify={'mode': 'stdout'})

Q('R5-03', 'Sort the array numerically in ascending order.',
   right='sort',
   wrong=['rsort', 'ksort', 'krsort'],
   hint='Use the operation that rearranges the original values from smallest to largest.',
   why='sort orders values and replaces the numeric keys. SORT_NUMERIC requests numeric comparison.',
   code='$a = [5, 2, 10];\n___($a, SORT_NUMERIC);\necho implode(",", $a);',
   out='2,5,10')

Q('R5-04', 'Swap adjacent values only when the left value is larger.',
   right='>',
   wrong=['<', '===', '<='],
   hint='A pair in ascending order must stay in place.',
   why='Each larger left value moves one position right. The value 4 moves twice.',
   code='$a = [4, 1, 3];\nfor ($i = 0; $i < count($a) - 1; $i++) {\n  if ($a[$i] ___ $a[$i + 1]) {\n    [$a[$i], $a[$i + 1]] = [$a[$i + 1], $a[$i]];\n  }\n}\necho implode(",", $a);',
   out='1,3,4')

Q('R5-05', 'Which header visits every adjacent pair once from left to right?',
   right='for ($i = 0; $i < count($a) - 1; $i++)',
   wrong=['for ($i = 1; $i < count($a) - 1; $i++)', 'for ($i = 0; $i < count($a) - 2; $i++)', 'for ($i = 2; $i < count($a) - 1; $i++)'],
   hint='The last left index is two below the array length.',
   why='Start at zero and stop before the final index so that each right neighbour exists.',
   code='$a = [4, 1, 3, 2];\n/* loop header */ {\n  if ($a[$i] > $a[$i + 1]) {\n    [$a[$i], $a[$i + 1]] = [$a[$i + 1], $a[$i]];\n  }\n}',
   verify={'mode': 'template', 'template': '$a = [4, 1, 3, 2];\n{choice} {\n  if ($a[$i] > $a[$i + 1]) {\n    [$a[$i], $a[$i + 1]] = [$a[$i + 1], $a[$i]];\n  }\n}\necho implode(",", $a);', 'expected': '1,3,2,4'})

Q('R5-07', 'What does this PHP code print?',
   right='Zebra,apple,pear',
   wrong=['apple,pear,Zebra', 'apple,Zebra,pear', 'pear,Zebra,apple'],
   hint='Consider how the capital Z compares with lowercase letters.',
   why='SORT_STRING compares these strings by their bytes. Uppercase Z precedes lowercase a and p.',
   code='$a = ["pear", "Zebra", "apple"];\nsort($a, SORT_STRING);\necho implode(",", $a);')

Q('R5-08', 'What does this PHP code print?',
   right='-1,2,4,-5',
   wrong=['-5,-1,2,4', '1,2,4,5', '-5,4,2,-1'],
   hint='Use the distance from zero as the sorting key.',
   why='The absolute values are ordered as 1, 2, 4 and 5. The original signs remain attached.',
   code='$a = [-5, 2, 4, -1];\nusort($a, fn($x, $y) => abs($x) <=> abs($y));\necho implode(",", $a);')

Q('R5-09', 'Replace the last assignment to complete the swap without losing a value.',
   right='$a[1] = $temp;',
   wrong=['$a[0] = $temp;', '$a[1] = $a[1];', '$a[1] = 0;'],
   hint='Locate the saved copy of the original first value.',
   why='The first position already contains 3. The temporary variable still holds 8 for the second position.',
   code='$a = [8, 3];\n$temp = $a[0];\n$a[0] = $a[1];\n$a[1] = $a[0];\necho implode(",", $a);',
   out='3,8',
   find='$a[1] = $a[0];')

OL('R5-10', 'Arrange the lines to perform the first selection sort step and print 1,3,2.',
   lines=['$a = [2, 3, 1];', '$small = array_search(min($a), $a, true);', '[$a[0], $a[$small]] = [$a[$small], $a[0]];', 'echo implode(",", $a);'],
   hint='Find the index of the minimum before swapping.',
   why='The minimum is 1 at index 2. Swapping it with the first item fixes the first position. Later passes would sort the suffix.',
   out='1,3,2')

Q('R5-11', 'Why does binary search require data ordered by the search key?',
   right='The middle value identifies which half can be discarded',
   wrong=['It makes every key unique before the first comparison', 'It allows the first element to stand for the entire array', 'An unsorted array has no middle index'],
   hint='Consider what a smaller middle key tells you about all keys to its left.',
   why='In ascending order, if the middle key is too small, every earlier key is also too small.')

Q('R5-12', 'For 100 sorted items, what are the worst-case probe counts for linear search and standard binary search, respectively?',
   right='100 and 7',
   wrong=['100 and 50', '50 and 7', '7 and 100'],
   hint='Compare removing one candidate per step with halving the range.',
   why='Linear search may inspect every item. Seven halvings suffice because 64 is below 100 and 128 is above it.')

Q('R5-13', 'Move the lower bound past a middle value that is too small.',
   right='$mid + 1',
   wrong=['$mid', '$mid - 1', '$high'],
   hint='The middle item has already been ruled out.',
   why='The middle index is 2. The next possible index on the right is 3.',
   code='$a = [1, 3, 5, 7, 9];\n$low = 0;\n$high = 4;\n$mid = intdiv($low + $high, 2);\nif ($a[$mid] < 7) {\n  $low = ___;\n}\necho $low;',
   out='3')

Q('R5-14', 'Which statement completes the loop so that the first matching index is retained?',
   right='break;',
   wrong=['continue;', '$found = -1;', '$found++;'],
   hint='A later match must never overwrite the first one.',
   why='break leaves the loop as soon as the first 7 is found. The stored index is 1.',
   code='$a = [2, 7, 7, 9];\n$found = -1;\nfor ($i = 0; $i < count($a); $i++) {\n  if ($a[$i] === 7) {\n    $found = $i;\n    ___\n  }\n}\necho $found;',
   verify={'mode': 'template', 'template': '$a = [2, 7, 7, 9];\n$found = -1;\nfor ($i = 0; $i < count($a); $i++) {\n  if ($a[$i] === 7) {\n    $found = $i;\n    {choice}\n  }\n}\necho $found;', 'expected': '1'})

Q('R5-15', 'What does this PHP code print?',
   right='2 -1',
   wrong=['3 0', '8 4', '2 0'],
   hint='Follow the return inside the loop before considering the last return.',
   why='Eight is at index 2. Four is absent, so the second call reaches the fallback value -1.',
   code='function findKey($key) {\n  $a = [6, 3, 8];\n  for ($i = 0; $i < count($a); $i++) {\n    if ($a[$i] === $key) return $i;\n  }\n  return -1;\n}\necho findKey(8) . " " . findKey(4);')

Q('R5-16', 'What does this PHP code print?',
   right='3 5',
   wrong=['7 11', '3 4 5', '4 6'],
   hint='The output records indices, not the elements stored there.',
   why='Index 3 holds 7, so the new range is 4 through 6. Its middle index 5 holds 11.',
   code='$a = [1, 3, 5, 7, 9, 11, 13];\n$low = 0;\n$high = 6;\nwhile ($low <= $high) {\n  $mid = intdiv($low + $high, 2);\n  echo $mid . " ";\n  if ($a[$mid] === 11) break;\n  if ($a[$mid] < 11) $low = $mid + 1;\n  else $high = $mid - 1;\n}')

Q('R5-17', 'Replace the midpoint expression to select the centre of the inclusive interval from 2 to 6.',
   right='intdiv($low + $high, 2)',
   wrong=['$high - 1', '$low + 1', '$high + 1'],
   hint='A midpoint is the rounded-down average of the two bounds.',
   why='Adding the indices gives 8, which lies outside the interval. Dividing that sum by two gives 4.',
   code='$low = 2;\n$high = 6;\n$mid = $low + $high;\necho $mid;',
   out='4',
   find='$low + $high')

OL('R5-18', 'Arrange the lines to set the bounds, inspect the middle item and print the new lower bound.',
   lines=['$a = [1, 3, 5, 7, 9];', '[$low, $high] = [0, count($a) - 1];', '$mid = intdiv($low + $high, 2);', 'if ($a[$mid] < 7) $low = $mid + 1;', 'echo $low;'],
   hint='Compute the middle index from the bounds before accessing the item.',
   why='Five is below seven. The update removes indices zero through two and leaves 3 as the lower bound.',
   out='3')

Q('R5-19', 'Which error does PHP raise for 5 / 0?',
   right='DivisionByZeroError',
   wrong=['TypeError', 'ValueError', 'ParseError'],
   hint='Distinguish ordinary division from a syntax error.',
   why='PHP raises DivisionByZeroError for division by zero. The handler can report its class.',
   code='try { echo 5 / 0; }\ncatch (Throwable $e) { echo get_class($e); }',
   verify={'mode': 'stdout'})

Q('R5-20', 'What does a PHP try and catch statement provide?',
   right='A handler for errors thrown in the protected block',
   wrong=['Automatic correction of the source code', 'A guarantee that all operations will succeed', 'A loop that retries every statement until it works'],
   hint='Follow the control flow when an exception occurs.',
   why='A matching catch handles an exception and can report the problem or recover from it.')

Q('R5-21', 'Complete the exception handler to display Invalid.',
   right='catch',
   wrong=['except', 'handle', 'rescue'],
   hint='Choose the keyword that introduces a handler after try.',
   why='The catch block receives the thrown exception and displays its message.',
   code='try {\n  throw new Exception("Invalid");\n} ___ (Throwable $err) {\n  echo "Invalid";\n}',
   out='Invalid')

Q('R5-22', 'What does this PHP code print?',
   right='Cannot divide',
   wrong=['Infinity', 'NaN', '0'],
   hint='Identify the numeric type used for division.',
   why='Division by zero raises DivisionByZeroError. The Throwable handler displays Cannot divide.',
   code='try {\n  echo 10 / 0;\n} catch (Throwable $err) {\n  echo "Cannot divide";\n}')

Q('R5-23', 'What does this PHP code print?',
   right='Start Done',
   wrong=['Start Caught Done', 'Done Start', 'Start'],
   hint='Check whether the try block throws.',
   why='The first output succeeds, so catch is skipped. The finally block still prints Done.',
   code='try {\n  echo "Start" . " ";\n} catch (Throwable $err) {\n  echo "Caught" . " ";\n} finally {\n  echo "Done" . " ";\n}')

Q('R5-24', 'Which replacement for ValueError lets the handler display Handled?',
   right='TypeError',
   wrong=['Exception', 'ParseError', 'ValueError'],
   hint='Compare the thrown type with the handler filter.',
   why='The program throws a TypeError. The original filter excludes it, so the error escapes.',
   code='try { throw new TypeError("Bad value"); }\ncatch (ValueError $err) { echo "Handled"; }',
   out='Handled',
   find='ValueError')

Q('R5-25', 'Why does this PHP code report zero after a failed read?',
   right='The empty handler hides the failure',
   wrong=['The exception resets every variable to zero', 'The handler repeats the previous operation', 'Output always rounds an invalid value down'],
   hint='Find what the handler does with the exception.',
   why='The handler discards the error. Execution continues with the initial value, which can be mistaken for a successful read.',
   code='$score = 0;\ntry {\n  throw new Exception("Invalid");\n} catch (Throwable $err) {\n  // No action\n}\necho $score;',
   verify={'mode': 'stdout', 'expected': '0'})

Q('R5-26', 'Why is the displayed value unreliable for this age input?',
   right='Invalid text is converted to zero',
   wrong=['The conversion always raises an exception', 'The function removes the first two digits', 'The function counts the letters in the age'],
   hint='Consider what the conversion returns for text with no digits.',
   why='intval returns 0 for this text. Validate the input before conversion so an invalid age cannot appear valid.',
   code='echo intval("twenty");',
   verify={'mode': 'stdout', 'expected': '0'})

Q('R5-27', 'A PHP program must read a file that may be missing. Which failure does this code overlook?',
   right='The read can return false and processing continues',
   wrong=['The read always creates a new empty file', 'The read changes the extension of the file', 'The function returns the name instead of the contents'],
   hint='Consider the result of trying to read a path that does not exist.',
   why='file_get_contents warns and returns false on failure. Test for that value before processing the text.',
   code='$text = file_get_contents("missing.txt");\necho $text;',
   verify={'mode': 'review'})

Q('R5-28', 'Replace the vague message to report Insufficient funds.',
   right='"Insufficient funds"',
   wrong=['"Invalid name"', '"File missing"', '"Try again"'],
   hint='A helpful message identifies the specific cause.',
   why='Insufficient funds tells the player that the balance cannot cover the payment.',
   code='try {\n  throw new Exception("Problem");\n} catch (Throwable $err) {\n  echo $err->getMessage();\n}',
   out='Insufficient funds',
   find='"Problem"')

Q('R5-30', 'Which PHP operation adds a line without erasing the current log?',
   right='file_put_contents("log.txt", "Go\\n", FILE_APPEND)',
   wrong=['file_put_contents("log.txt", "Go\\n")', 'file_get_contents("log.txt")', 'fopen("log.txt", "w")'],
   hint='Look for an operation that writes at the end.',
   why='The append option preserves existing entries and places the new line after them.')

Q('R5-31', 'Open the file for reading only, beginning at the first byte.',
   right='r',
   wrong=['w', 'a', 'w+'],
   hint='Choose the mode for reading an existing file without creating or truncating it.',
   why='The r flag opens an existing file for reading only. The write and append modes permit changes.',
   code='$file = fopen("notes.txt", "___");\necho fread($file, 4);\nfclose($file);',
   verify={'mode': 'template', 'template': 'file_put_contents("notes.txt", "Eden");\n$file = fopen("notes.txt", "{choice}");\necho fread($file, 4);\nfclose($file);', 'expected': 'Eden'})

Q('R5-32', 'Split the simple comma-separated line and print the second field.',
   right='explode',
   wrong=['implode', 'join', 'trim'],
   hint='The comma separates the two fields. Index 1 selects the second.',
   why='The explode function returns two strings. The second contains 85.',
   code='$row = "Rook,85";\necho ___(",", $row)[1];',
   out='85')

Q('R5-35', 'Which structure supports direct player lookup by a unique numeric ID?',
   right='An associative array keyed by ID',
   wrong=['An indexed list sorted by name', 'A queue of recent players', 'A string of comma-separated IDs'],
   hint='The ID should lead directly to the full record.',
   why='A PHP array can associate each integer ID with its player record.')

Q('R5-36', 'Which expression keeps one copy of each name in first appearance order?',
   right='array_unique($names)',
   wrong=['array_reverse($names)', 'array_values($names)', 'array_keys($names)'],
   hint='Look for the operation that removes repeated values.',
   why='array_unique retains the first occurrence of each string and preserves its key.',
   verify={'mode': 'template', 'template': '$names = ["Mia", "Leo", "Mia"];\necho implode(",", {choice});', 'expected': 'Mia,Leo'})

Q('R5-39', 'What does this PHP code print?',
   right='250',
   wrong=['170', '908080', '3'],
   hint='Read the numeric field after each comma.',
   why='Converting the second column to numbers gives 90, 80 and 80. Their sum is 250.',
   code='$sum = 0;\nforeach (["Mia,90", "Leo,80", "Ana,80"] as $row) {\n  $sum += (int)explode(",", $row)[1];\n}\necho $sum;')
