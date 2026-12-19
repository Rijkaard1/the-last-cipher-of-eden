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
   code='std::vector<int> a{4, 1, 9};\nstd::sort(a.begin(), a.end(), std::greater<int>{});\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);',
   verify={'mode': 'stdout'})

Q('R5-03', 'Sort the entire vector in ascending order.',
   right='sort',
   wrong=['reverse', 'is_sorted', 'count'],
   hint='Select the algorithm that rearranges all elements from the smallest to the largest.',
   why='std::sort orders the half-open range from begin() up to end(). The default comparison orders integers numerically.',
   code='std::vector<int> a{5, 2, 10};\nstd::___(a.begin(), a.end());\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);',
   out='2,5,10')

Q('R5-04', 'Swap adjacent values only when the left value is larger.',
   right='>',
   wrong=['<', '==', '<='],
   hint='A pair in ascending order must stay in place.',
   why='Each larger left value moves one position right. The value 4 moves twice.',
   code='std::vector<int> a{4, 1, 3};\nfor (int i = 0; i < 2; ++i) {\n  if (a[i] ___ a[i + 1]) std::swap(a[i], a[i + 1]);\n}\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);',
   out='1,3,4')

Q('R5-05', 'Which loop header compares each adjacent pair once from left to right?',
   right='for (int i = 0; i < 3; ++i)',
   wrong=['for (int i = 1; i < 3; ++i)', 'for (int i = 0; i < 2; ++i)', 'for (int i = 2; i < 3; ++i)'],
   hint='The last legal right index is 3.',
   why='The left indices 0, 1 and 2 pair with 1, 2 and 3. One pass moves the maximum to the final position.',
   code='std::vector<int> a{4, 1, 3, 2};\n/* header */ {\n  if (a[i] > a[i + 1]) std::swap(a[i], a[i + 1]);\n}',
   verify={'mode': 'template', 'template': 'std::vector<int> a{4, 1, 3, 2};\n{choice} {\n  if (a[i] > a[i + 1]) std::swap(a[i], a[i + 1]);\n}\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2) << "," << a.at(3);', 'expected': '1,3,2,4'})

Q('R5-07', 'What does this C++ code print with ASCII character ordering?',
   right='Zebra,apple,pear',
   wrong=['apple,pear,Zebra', 'apple,Zebra,pear', 'pear,Zebra,apple'],
   hint='Consider how the capital Z compares with lowercase letters.',
   why='std::string compares these names lexicographically. In ASCII the uppercase Z precedes the lowercase a and p.',
   code='std::vector<std::string> a{"pear", "Zebra", "apple"};\nstd::sort(a.begin(), a.end());\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);')

Q('R5-08', 'What does this C++ code print?',
   right='-1,2,4,-5',
   wrong=['-5,-1,2,4', '1,2,4,5', '-5,4,2,-1'],
   hint='Use the distance from zero as the sorting key.',
   why='The absolute values are ordered as 1, 2, 4 and 5. The original signs remain attached.',
   code='std::vector<int> a{-5, 2, 4, -1};\nstd::sort(a.begin(), a.end(), [](int x, int y) {\n  return std::abs(x) < std::abs(y);\n});\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2) << "," << a.at(3);')

Q('R5-09', 'Replace the last assignment to complete the swap without losing a value.',
   right='a[1] = temp;',
   wrong=['a[0] = temp;', 'a[1] = a[1];', 'a[1] = 0;'],
   hint='Locate the saved copy of the original first value.',
   why='The first position already contains 3. The temporary variable still holds 8 for the second position.',
   code='std::vector<int> a{8, 3};\nint temp = a[0];\na[0] = a[1];\na[1] = a[0];\nstd::cout << a.at(0) << "," << a.at(1);',
   out='3,8',
   find='a[1] = a[0];')

OL('R5-10', 'Arrange the lines to perform the first step of selection sort and display 1,3,2.',
   lines=['std::vector<int> a{2, 3, 1};', 'auto smallest = std::min_element(a.begin(), a.end());', 'std::iter_swap(a.begin(), smallest);', 'std::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);'],
   hint='Find the iterator to the smallest value before swapping.',
   why='std::min_element identifies 1 in the final position. The swap places 1 first. Later passes would sort the remaining two values.',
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
   code='std::vector<int> a{1, 3, 5, 7, 9};\nint low = 0, high = 4;\nint mid = std::midpoint(low, high);\nif (a[mid] < 7) low = ___;\nstd::cout << low;',
   out='3')

Q('R5-14', 'Which statement stops the search at the first 7?',
   right='break;',
   wrong=['continue;', 'found = -1;', '++found;'],
   hint='A second match must never replace the first index.',
   why='break exits the loop at index 1. Continuing would allow the second 7 to overwrite found.',
   code='std::vector<int> a{2, 7, 7, 9};\nint found = -1;\nfor (int i = 0; i < 4; ++i) {\n  if (a[i] == 7) {\n    found = i;\n    ___\n  }\n}\nstd::cout << found;',
   verify={'mode': 'template', 'template': 'std::vector<int> a{2, 7, 7, 9};\nint found = -1;\nfor (int i = 0; i < 4; ++i) {\n  if (a[i] == 7) {\n    found = i;\n    {choice}\n  }\n}\nstd::cout << found;', 'expected': '1'})

Q('R5-15', 'What does this C++ code print?',
   right='2 -1',
   wrong=['3 0', '8 4', '2 0'],
   hint='Follow the return inside the loop before considering the last return.',
   why='Eight is at index 2. Four is absent, so the second call reaches the fallback value -1.',
   code='int findKey(int key) {\n  int a[] = {6, 3, 8};\n  for (int i = 0; i < 3; ++i)\n    if (a[i] == key) return i;\n  return -1;\n}\nstd::cout << findKey(8) << " " << findKey(4);')

Q('R5-16', 'What does this C++ code print?',
   right='3 5',
   wrong=['7 11', '3 4 5', '4 6'],
   hint='Each output shows a position in the vector. Track the bounds after the first comparison.',
   why='Index 3 holds 7, so the new range is 4 through 6. Its middle index 5 holds 11.',
   code='std::vector<int> a{1, 3, 5, 7, 9, 11, 13};\nint low = 0, high = 6;\nwhile (low <= high) {\n  int mid = std::midpoint(low, high);\n  std::cout << mid << " ";\n  if (a[mid] == 11) break;\n  if (a[mid] < 11) low = mid + 1;\n  else high = mid - 1;\n}')

Q('R5-17', 'Which replacement finds the middle index of the inclusive interval from 2 through 6?',
   right='std::midpoint(low, high)',
   wrong=['high - 1', 'low + 1', 'high + 1'],
   hint='The midpoint must be the same distance from both ends here.',
   why='std::midpoint computes the middle index without overflowing the sum. Adding the endpoints directly gives 8, outside the interval.',
   code='int low = 2, high = 6;\nint mid = low + high;\nstd::cout << mid;',
   out='4',
   find='low + high')

OL('R5-18', 'Arrange the lines to initialise the search, discard the lower half and print the new lower bound.',
   lines=['std::vector<int> a{1, 3, 5, 7, 9};', 'int low = 0, high = int(a.size()) - 1;', 'int mid = std::midpoint(low, high);', 'if (a[mid] < 7) low = mid + 1;', 'std::cout << low;'],
   hint='Compute the bounds from the vector before using them to locate the midpoint.',
   why='The middle value 5 is too small. Index 3 is the next candidate after index 2.',
   out='3')

Q('R5-19', 'What does C++ specify for integer division by zero when the expression is evaluated?',
   right='Undefined behaviour',
   wrong=['A guaranteed std::domain_error', 'The integer value zero', 'A positive infinity value'],
   hint='Consider whether integer division guarantees an exception.',
   why='Integer division by zero has undefined behaviour. Check the divisor before dividing and handle zero explicitly.')

Q('R5-20', 'What does a C++ try and catch statement provide?',
   right='A handler for errors thrown in the protected block',
   wrong=['Automatic correction of the source code', 'A guarantee that all operations will succeed', 'A loop that retries every statement until it works'],
   hint='Follow the control flow when an exception occurs.',
   why='A matching catch handles an exception and can report the problem or recover from it.')

Q('R5-21', 'Complete the handler to print Invalid.',
   right='catch',
   wrong=['except', 'handle', 'rescue'],
   hint='Use the keyword that introduces a C++ exception handler.',
   why='catch receives the exception by reference. The call to what() provides the message.',
   code='try {\n  throw std::invalid_argument("Invalid");\n} ___ (const std::exception& e) {\n  std::cout << e.what();\n}',
   out='Invalid')

Q('R5-22', 'What does this C++ code print?',
   right='Cannot divide',
   wrong=['Zero', '0', 'Infinity'],
   hint='Check whether execution reaches the division.',
   why='The explicit guard throws before division. The matching handler prints Cannot divide.',
   code='int divisor = 0;\ntry {\n  if (divisor == 0) throw std::domain_error("Zero");\n  std::cout << 10 / divisor;\n} catch (const std::domain_error&) {\n  std::cout << "Cannot divide";\n}')

Q('R5-23', 'What does this C++ code print?',
   right='Start Clean Caught',
   wrong=['Start Caught Clean', 'Start Caught', 'Clean Start Caught'],
   hint='When is the local guard destroyed as control leaves the try block?',
   why='Stack unwinding destroys g before the handler begins. Its destructor prints Clean between Start and Caught.',
   code='struct Guard {\n  ~Guard() { std::cout << "Clean "; }\n};\ntry {\n  Guard g;\n  std::cout << "Start ";\n  throw 1;\n} catch (int) {\n  std::cout << "Caught";\n}')

Q('R5-24', 'Which type replaces std::out_of_range so that the handler prints Handled?',
   right='std::invalid_argument',
   wrong=['std::overflow_error', 'std::range_error', 'std::bad_alloc'],
   hint='Match the exception type to the object being thrown.',
   why='std::invalid_argument and std::out_of_range are distinct types. A handler for the thrown type catches this error.',
   code='try {\n  throw std::invalid_argument("Bad age");\n} catch (const std::out_of_range&) {\n  std::cout << "Handled";\n}',
   out='Handled',
   find='std::out_of_range')

Q('R5-25', 'Why does this C++ code report zero after a failed read?',
   right='The empty handler hides the failure',
   wrong=['The exception resets every variable to zero', 'The handler repeats the previous operation', 'Output always rounds an invalid value down'],
   hint='Find what the handler does with the exception.',
   why='The handler discards the error. Execution continues with the initial value, which can be mistaken for a successful read.',
   code='int score = 0;\ntry {\n  score = std::stoi("invalid");\n} catch (const std::exception&) {\n  // No action\n}\nstd::cout << score;',
   verify={'mode': 'stdout', 'expected': '0'})

Q('R5-26', 'Why does this conversion terminate the program?',
   right='std::stoi throws an uncaught std::invalid_argument',
   wrong=['The function automatically converts the word to 20', 'std::stoi accepts only floating-point strings', 'The stream cannot display an integer'],
   hint='Look for digits at the start of the input and a handler around the conversion.',
   why='No integer can be parsed from twenty. std::stoi throws std::invalid_argument and there is no matching handler.',
   code='std::string age = "twenty";\nstd::cout << std::stoi(age);',
   verify={'mode': 'runtime_fails'})

Q('R5-27', 'Assume missing.txt does not exist. Why does this program still print Ready?',
   right='It never checks the input stream state',
   wrong=['The input stream creates missing files automatically', 'The stream always throws when opening fails', 'The program reads a default file from memory'],
   hint='Inspect the stream before trusting the read.',
   why='By default a failed open sets the stream failure state. The program continues because it never tests the stream.',
   code='std::ifstream in("missing.txt");\nstd::string line;\nstd::getline(in, line);\nstd::cout << "Ready";',
   verify={'mode': 'stdout', 'expected': 'Ready'})

Q('R5-28', 'Replace the vague message to report Insufficient funds.',
   right='"Insufficient funds"',
   wrong=['"Invalid name"', '"File missing"', '"Try again"'],
   hint='A helpful message identifies the specific cause.',
   why='Insufficient funds tells the player that the balance cannot cover the payment.',
   code='try {\n  throw std::runtime_error("Problem");\n} catch (const std::exception& e) {\n  std::cout << e.what();\n}',
   out='Insufficient funds',
   find='"Problem"')

Q('R5-30', 'Which declaration opens a log for writing at the end without discarding earlier entries?',
   right='std::ofstream log("game.txt", std::ios::app);',
   wrong=['std::ofstream log("game.txt", std::ios::trunc);', 'std::ifstream log("game.txt", std::ios::in);', 'std::ofstream log("game.txt");'],
   hint='Look for the mode that moves each write to the end of the file.',
   why='std::ios::app preserves the existing contents and directs each write to the end.')

Q('R5-31', 'Open the existing file for input only and read its first word.',
   right='in',
   wrong=['out', 'app', 'trunc'],
   hint='The operation uses the extraction operator.',
   why='std::ios::in enables reading. The other modes alone do not supply input access for this stream.',
   code='std::fstream in("notes.txt", std::ios::___);\nstd::string word;\nin >> word;\nstd::cout << word;',
   verify={'mode': 'template', 'template': 'std::ofstream("notes.txt") << "Eden";\nstd::fstream in("notes.txt", std::ios::{choice});\nstd::string word;\nin >> word;\nstd::cout << word;', 'expected': 'Eden'})

Q('R5-32', 'Use a comma delimiter to extract the name and then print the score.',
   right='getline',
   wrong=['get', 'split', 'read'],
   hint='Choose a function that reads text from a stream until a specified delimiter.',
   why='std::getline consumes the comma after Rook. The second call reads the remaining field, 85.',
   code='std::istringstream row("Rook,85");\nstd::string name, score;\nstd::___(row, name, \',\');\nstd::getline(row, score);\nstd::cout << score;',
   out='85')

Q('R5-35', 'Which container associates a numeric ID with its player and supports average constant-time lookup?',
   right='std::unordered_map<int, Player>',
   wrong=['std::vector<std::pair<int, Player>>', 'std::queue<Player>', 'std::set<int>'],
   hint='Both the key and the corresponding player must be stored.',
   why='An unordered map uses a hash table to find a player by key. A set of IDs alone would omit the player records.')

Q('R5-36', 'Which container automatically keeps one copy of each distinct name in sorted order?',
   right='std::set<std::string>',
   wrong=['std::multiset<std::string>', 'std::vector<std::string>', 'std::queue<std::string>'],
   hint='Look for ordered keys with uniqueness enforced.',
   why='A set keeps unique keys in sorted order. A multiset allows repeated names.')

Q('R5-37', 'What does this C++ code print?',
   right='3 2',
   wrong=['2 3', '3 4', '4 2'],
   hint='Distinguish the frequency of one word from the number of distinct words.',
   why='Red occurs three times. The map has two keys because blue also occurs.',
   code='std::map<std::string, int> counts;\nfor (std::string word : {"red", "blue", "red", "red"}) {\n  ++counts[word];\n}\nstd::cout << counts.at("red") << " " << counts.size();')

Q('R5-38', 'What does this C++ code print?',
   right='2,4 1,3,5',
   wrong=['1,3,5 2,4', '2,4,5 1,3', '1,2,3 4,5'],
   hint='The remainder determines the destination for each value.',
   why='Two and four have zero remainder. The remaining values enter the odd array in their original order.',
   code='std::vector<int> even, odd;\nfor (int n : {1, 2, 3, 4, 5}) {\n  if (n % 2 == 0) even.push_back(n);\n  else odd.push_back(n);\n}\nstd::cout << even[0] << "," << even[1] << " ";\nstd::cout << odd[0] << "," << odd[1] << "," << odd[2];')

Q('R5-39', 'What does this C++ code print?',
   right='250',
   wrong=['170', '908080', '3'],
   hint='Read the numeric field after each comma.',
   why='Converting the second column to numbers gives 90, 80 and 80. Their sum is 250.',
   code='int sum = 0;\nfor (std::string row : {"Mia,90", "Leo,80", "Ana,80"}) {\n  auto comma = row.find(\',\');\n  sum += std::stoi(row.substr(comma + 1));\n}\nstd::cout << sum;')
