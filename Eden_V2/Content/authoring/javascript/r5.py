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
   code='let a = [4, 1, 9];\na.sort((a, b) => b - a);\nconsole.log(a.join(","));',
   verify={'mode': 'stdout'})

Q('R5-03', 'Sort the array numerically in ascending order.',
   right='sort',
   wrong=['reverse', 'slice', 'map'],
   hint='Use the operation that rearranges the original values from smallest to largest.',
   why='sort uses the supplied numeric comparator. The default order compares string representations and would place 10 before 2.',
   code='let a = [5, 2, 10];\na.___((a, b) => a - b);\nconsole.log(a.join(","));',
   out='2,5,10')

Q('R5-04', 'Swap adjacent values only when the left value is larger.',
   right='>',
   wrong=['<', '===', '<='],
   hint='A pair in ascending order must stay in place.',
   why='Each larger left value moves one position right. The value 4 moves twice.',
   code='let a = [4, 1, 3];\nfor (let i = 0; i < a.length - 1; i++) {\n  if (a[i] ___ a[i + 1]) {\n    [a[i], a[i + 1]] = [a[i + 1], a[i]];\n  }\n}\nconsole.log(a.join(","));',
   out='1,3,4')

Q('R5-05', 'Which header visits every adjacent pair once from left to right?',
   right='for (let i = 0; i < a.length - 1; i++)',
   wrong=['for (let i = 1; i < a.length - 1; i++)', 'for (let i = 0; i < a.length - 2; i++)', 'for (let i = 2; i < a.length - 1; i++)'],
   hint='The last left index is two below the array length.',
   why='Start at zero and stop before the final index so that each right neighbour exists.',
   code='let a = [4, 1, 3, 2];\n/* loop header */ {\n  if (a[i] > a[i + 1]) {\n    [a[i], a[i + 1]] = [a[i + 1], a[i]];\n  }\n}',
   verify={'mode': 'template', 'template': 'let a = [4, 1, 3, 2];\n{choice} {\n  if (a[i] > a[i + 1]) {\n    [a[i], a[i + 1]] = [a[i + 1], a[i]];\n  }\n}\nconsole.log(a.join(","));', 'expected': '1,3,2,4'})

Q('R5-06', 'What does this JavaScript code print?',
   right='3,1,4',
   wrong=['1,3,4', '3,4,1', '4,3,1'],
   hint='Trace one pass only.',
   why='The first swap moves 4 past 3. The next moves 4 past 1. The pair 3 and 1 still needs another pass.',
   code='let a = [4, 3, 1];\nfor (let i = 0; i < a.length - 1; i++) {\n  if (a[i] > a[i + 1]) {\n    [a[i], a[i + 1]] = [a[i + 1], a[i]];\n  }\n}\nconsole.log(a.join(","));')

Q('R5-07', 'What does this JavaScript code print?',
   right='Zebra,apple,pear',
   wrong=['apple,pear,Zebra', 'apple,Zebra,pear', 'pear,Zebra,apple'],
   hint='Consider how the capital Z compares with lowercase letters.',
   why='Default string order uses UTF-16 code units. Capital Z precedes lowercase a and p.',
   code='let a = ["pear", "Zebra", "apple"];\na.sort();\nconsole.log(a.join(","));')

Q('R5-08', 'What does this JavaScript code print?',
   right='-1,2,4,-5',
   wrong=['-5,-1,2,4', '1,2,4,5', '-5,4,2,-1'],
   hint='Use the distance from zero as the sorting key.',
   why='The absolute values are ordered as 1, 2, 4 and 5. The original signs remain attached.',
   code='let a = [-5, 2, 4, -1];\na.sort((x, y) => Math.abs(x) - Math.abs(y));\nconsole.log(a.join(","));')

OL('R5-10', 'Arrange the lines to perform the first selection sort step and print 1,3,2.',
   lines=['let a = [2, 3, 1];', 'let small = a.indexOf(Math.min(...a));', '[a[0], a[small]] = [a[small], a[0]];', 'console.log(a.join(","));'],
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
   right='mid + 1',
   wrong=['mid', 'mid - 1', 'high'],
   hint='The middle item has already been ruled out.',
   why='The middle index is 2. The next possible index on the right is 3.',
   code='let a = [1, 3, 5, 7, 9];\nlet low = 0;\nlet high = 4;\nlet mid = Math.floor((low + high) / 2);\nif (a[mid] < 7) {\n  low = ___;\n}\nconsole.log(low);',
   out='3')

Q('R5-14', 'Which statement completes the loop so that the first matching index is retained?',
   right='break;',
   wrong=['continue;', 'found = -1;', 'found++;'],
   hint='A later match must never overwrite the first one.',
   why='break leaves the loop as soon as the first 7 is found. The stored index is 1.',
   code='let a = [2, 7, 7, 9];\nlet found = -1;\nfor (let i = 0; i < a.length; i++) {\n  if (a[i] === 7) {\n    found = i;\n    ___\n  }\n}\nconsole.log(found);',
   verify={'mode': 'template', 'template': 'let a = [2, 7, 7, 9];\nlet found = -1;\nfor (let i = 0; i < a.length; i++) {\n  if (a[i] === 7) {\n    found = i;\n    {choice}\n  }\n}\nconsole.log(found);', 'expected': '1'})

Q('R5-15', 'What does this JavaScript code print?',
   right='2 -1',
   wrong=['3 0', '8 4', '2 0'],
   hint='Follow the return inside the loop before considering the last return.',
   why='Eight is at index 2. Four is absent, so the second call reaches the fallback value -1.',
   code='function findKey(key) {\n  let a = [6, 3, 8];\n  for (let i = 0; i < a.length; i++) {\n    if (a[i] === key) return i;\n  }\n  return -1;\n}\nconsole.log(findKey(8), findKey(4));')

Q('R5-16', 'What does this JavaScript code print?',
   right='3 5',
   wrong=['7 11', '3 4 5', '4 6'],
   hint='The output records indices, not the elements stored there.',
   why='Index 3 holds 7, so the new range is 4 through 6. Its middle index 5 holds 11.',
   code='let a = [1, 3, 5, 7, 9, 11, 13];\nlet low = 0;\nlet high = 6;\nwhile (low <= high) {\n  let mid = Math.floor((low + high) / 2);\n  console.log(mid);\n  if (a[mid] === 11) break;\n  if (a[mid] < 11) low = mid + 1;\n  else high = mid - 1;\n}')

Q('R5-17', 'Replace the midpoint expression to select the centre of the inclusive interval from 2 to 6.',
   right='Math.floor((low + high) / 2)',
   wrong=['high - 1', 'low + 1', 'high + 1'],
   hint='A midpoint is the rounded-down average of the two bounds.',
   why='Adding the indices gives 8, which lies outside the interval. Dividing that sum by two gives 4.',
   code='let low = 2;\nlet high = 6;\nlet mid = low + high;\nconsole.log(mid);',
   out='4',
   find='low + high')

OL('R5-18', 'Arrange the lines to set the bounds, inspect the middle item and print the new lower bound.',
   lines=['let a = [1, 3, 5, 7, 9];', 'let low = 0, high = a.length - 1;', 'let mid = Math.floor((low + high) / 2);', 'if (a[mid] < 7) low = mid + 1;', 'console.log(low);'],
   hint='Compute the middle index from the bounds before accessing the item.',
   why='Five is below seven. The update removes indices zero through two and leaves 3 as the lower bound.',
   out='3')

Q('R5-19', 'What does ordinary JavaScript number division produce for 5 / 0?',
   right='Infinity',
   wrong=['NaN', '0', 'A RangeError'],
   hint='Distinguish ordinary division from BigInt division.',
   why='A positive finite number divided by positive zero gives Infinity. The expression 0 / 0 gives NaN.',
   code='console.log(5 / 0);',
   verify={'mode': 'stdout'})

Q('R5-20', 'What does a JavaScript try and catch statement provide?',
   right='A handler for errors thrown in the protected block',
   wrong=['Automatic correction of the source code', 'A guarantee that all operations will succeed', 'A loop that retries every statement until it works'],
   hint='Follow the control flow when an exception occurs.',
   why='A matching catch handles an exception and can report the problem or recover from it.')

Q('R5-21', 'Complete the exception handler to display Invalid.',
   right='catch',
   wrong=['except', 'handle', 'rescue'],
   hint='Choose the keyword that introduces a handler after try.',
   why='The catch block receives the thrown exception and displays its message.',
   code='try {\n  throw new Error("Invalid");\n} ___ (err) {\n  console.log("Invalid");\n}',
   out='Invalid')

Q('R5-22', 'What does this JavaScript code print?',
   right='Cannot divide',
   wrong=['Infinity', 'NaN', '0'],
   hint='Identify the numeric type used for division.',
   why='BigInt division by zero throws a RangeError. The catch block displays Cannot divide.',
   code='try {\n  console.log(10n / 0n);\n} catch (err) {\n  console.log("Cannot divide");\n}')

Q('R5-23', 'What does this JavaScript code print?',
   right='Start Done',
   wrong=['Start Caught Done', 'Done Start', 'Start'],
   hint='Check whether the try block throws.',
   why='The first output succeeds, so catch is skipped. The finally block still prints Done.',
   code='try {\n  console.log("Start");\n} catch (err) {\n  console.log("Caught");\n} finally {\n  console.log("Done");\n}')

Q('R5-24', 'Which replacement for RangeError lets the handler display Handled?',
   right='TypeError',
   wrong=['SyntaxError', 'URIError', 'ReferenceError'],
   hint='Compare the thrown type with the handler filter.',
   why='The program throws a TypeError. The original filter excludes it, so the error escapes.',
   code='try { throw new TypeError("Bad value"); }\ncatch (err) {\n  if (!(err instanceof RangeError)) throw err;\n  console.log("Handled");\n}',
   out='Handled',
   find='RangeError')

Q('R5-25', 'Why does this JavaScript code report zero after a failed read?',
   right='The empty handler hides the failure',
   wrong=['The exception resets every variable to zero', 'The handler repeats the previous operation', 'Output always rounds an invalid value down'],
   hint='Find what the handler does with the exception.',
   why='The handler discards the error. Execution continues with the initial value, which can be mistaken for a successful read.',
   code='let score = 0;\ntry {\n  throw new Error("Invalid");\n} catch (err) {\n  // No action\n}\nconsole.log(score);',
   verify={'mode': 'stdout', 'expected': '0'})

Q('R5-26', 'Why is the displayed value unreliable for this age input?',
   right='An invalid conversion yields NaN',
   wrong=['The conversion always removes the last digit', 'The value is rounded up to the next integer', 'The conversion silently changes years to months'],
   hint='Consider what the conversion returns for text with no digits.',
   why='Number returns NaN for this input. Check the input and require a finite integer within the allowed range.',
   code='console.log(Number("twenty"));',
   verify={'mode': 'stdout', 'expected': 'NaN'})

Q('R5-27', 'A JavaScript program must read a file that may be missing. Which failure does this code overlook?',
   right='A missing file can cause an uncaught exception',
   wrong=['The call creates an empty file automatically', 'The encoding forces the file to become read-only', 'The entire file name is returned as the result'],
   hint='Consider the result of trying to read a path that does not exist.',
   why='Handle a failed read and report the missing path before processing the contents.',
   code='const fs = require("node:fs");\nconst text = fs.readFileSync("missing.txt", "utf8");\nconsole.log(text);',
   verify={'mode': 'runtime_fails'})

Q('R5-28', 'Replace the vague message to report Insufficient funds.',
   right='"Insufficient funds"',
   wrong=['"Invalid name"', '"File missing"', '"Try again"'],
   hint='A helpful message identifies the specific cause.',
   why='Insufficient funds tells the player that the balance cannot cover the payment.',
   code='try {\n  throw new Error("Problem");\n} catch (err) {\n  console.log(err.message);\n}',
   out='Insufficient funds',
   find='"Problem"')

Q('R5-29', 'With fs set to node:fs, which call reads a complete UTF-8 text file by path and manages the file handle?',
   right='fs.readFileSync("notes.txt", "utf8")',
   wrong=['fs.openSync("notes.txt", "r")', 'fs.writeFileSync("notes.txt", "utf8")', 'fs.statSync("notes.txt")'],
   hint='Choose an operation that returns the contents as a string.',
   why='readFileSync with a path manages the handle and decodes the bytes using the requested encoding.')

Q('R5-30', 'Which Node.js fs operation adds a line without erasing the current log?',
   right='fs.appendFileSync("log.txt", "Go\\n")',
   wrong=['fs.writeFileSync("log.txt", "Go\\n")', 'fs.readFileSync("log.txt", "utf8")', 'fs.truncateSync("log.txt", 0)'],
   hint='Look for an operation that writes at the end.',
   why='The append option preserves existing entries and places the new line after them.')

Q('R5-31', 'With fs imported from node:fs, open the file for reading only from its first byte.',
   right='r',
   wrong=['w', 'a', 'w+'],
   hint='Choose the mode for reading an existing file without creating or truncating it.',
   why='The r flag opens an existing file for reading only. The write and append modes permit changes.',
   code='const fd = fs.openSync("notes.txt", "___");\nfs.closeSync(fd);',
   verify={'mode': 'review'})

Q('R5-32', 'Split the simple comma-separated line and print the second field.',
   right='split',
   wrong=['slice', 'trim', 'substring'],
   hint='The comma separates the two fields. Index 1 selects the second.',
   why='The split method returns two strings. The second contains 85.',
   code='let row = "Rook,85";\nconsole.log(row.___(",")[1]);',
   out='85')

Q('R5-35', 'Which structure supports direct player lookup by a unique numeric ID?',
   right='A Map keyed by ID',
   wrong=['A list ordered by player name', 'A queue of recently active players', 'A set containing only the IDs'],
   hint='The ID should lead directly to the full record.',
   why='A Map associates each ID with its player object.')

Q('R5-36', 'Which expression keeps one copy of each name in first appearance order?',
   right='[...new Set(names)]',
   wrong=['names.slice()', 'names.reverse()', 'names.sort()'],
   hint='Look for the operation that removes repeated values.',
   why='A Set retains each distinct name in insertion order. Spreading it creates a new array.',
   verify={'mode': 'template', 'template': 'let names = ["Mia", "Leo", "Mia"];\nconsole.log(({choice}).join(","));', 'expected': 'Mia,Leo'})

Q('R5-37', 'What does this JavaScript code print?',
   right='3 2',
   wrong=['2 3', '3 4', '4 2'],
   hint='Distinguish the frequency of one word from the number of distinct words.',
   why='Red occurs three times. The map has two keys because blue also occurs.',
   code='const counts = new Map();\nfor (const w of ["red", "blue", "red", "red"]) {\n  counts.set(w, (counts.get(w) ?? 0) + 1);\n}\nconsole.log(counts.get("red"), counts.size);')

Q('R5-38', 'What does this JavaScript code print?',
   right='2,4 1,3,5',
   wrong=['1,3,5 2,4', '2,4,5 1,3', '1,2,3 4,5'],
   hint='The remainder determines the destination for each value.',
   why='Two and four have zero remainder. The remaining values enter the odd array in their original order.',
   code='let even = [];\nlet odd = [];\nfor (const n of [1, 2, 3, 4, 5]) {\n  (n % 2 === 0 ? even : odd).push(n);\n}\nconsole.log(even.join(","), odd.join(","));')

Q('R5-39', 'What does this JavaScript code print?',
   right='250',
   wrong=['170', '908080', '3'],
   hint='Read the numeric field after each comma.',
   why='Converting the second column to numbers gives 90, 80 and 80. Their sum is 250.',
   code='let sum = 0;\nfor (const row of ["Mia,90", "Leo,80", "Ana,80"]) {\n  sum += Number(row.split(",")[1]);\n}\nconsole.log(sum);')

Q('R5-40', 'Why does this JavaScript loop visit a key that was absent at the start?',
   right='Map iteration can visit newly inserted keys',
   wrong=['The loop sorts the keys before every iteration', 'The original map contains an implicit third entry', 'Deleting a value always creates a replacement'],
   hint='Look for an insertion during iteration.',
   why='Map iterators can visit entries added before iteration finishes. Iterate over a copy of the keys to process only the initial set.',
   code='const m = new Map([["a", 1], ["b", 2]]);\nfor (const key of m.keys()) {\n  if (key === "a") m.set("c", 3);\n  console.log(key);\n}',
   verify={'mode': 'stdout', 'expected': 'a b c'})
