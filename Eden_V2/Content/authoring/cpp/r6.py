from authoring import Q, OL

Q('R6-01', 'A C++ score calculation gives an unexpected total. What should you do first?',
   right='Reproduce the result with known inputs',
   wrong=['Change several operations at the same time', 'Delete the test that exposed the discrepancy', 'Replace the entire scoring module immediately'],
   hint='A repeatable example lets you compare expected and actual results.',
   why='Reproduce the issue and record the output or error message. That example can later confirm the correction.')

Q('R6-02', 'What does a C++ stack trace help you locate?',
   right='The failure and the calls leading to it',
   wrong=['Every variable written during the entire run', 'The time spent on each individual expression', 'The last successful version of the source file'],
   hint='Look for function names and source locations.',
   why='A trace shows where an error surfaced and the chain of active calls. Following that chain can reveal the cause.')

Q('R6-03', 'Display the running totals 4 and 9 while debugging.',
   right='std::cout',
   wrong=['std::cin', 'std::endl', 'std::string'],
   hint='Choose the standard output stream.',
   why='The stream receives the updated total on each iteration, first 4 and then 9.',
   code='int total = 0;\nfor (int n : {4, 5}) {\n  total += n;\n  ___ << total << " ";\n}',
   out='4 9')

Q('R6-04', 'Raise an exception so that the handler reports a negative count.',
   right='throw',
   wrong=['break', 'continue', 'catch'],
   hint='Choose the keyword that transfers control to a matching handler.',
   why='throw raises the exception. The handler displays the message Negative.',
   code='int count = -1;\ntry {\n  if (count < 0) ___ std::invalid_argument("Negative");\n} catch (const std::exception& e) {\n  std::cout << e.what();\n}',
   out='Negative')

Q('R6-05', 'What does this C++ code print?',
   right='10',
   wrong=['15', '5', '6'],
   hint='Check whether the upper endpoint is included.',
   why='The strict comparison excludes 5. Only 1, 2, 3 and 4 contribute to the sum.',
   code='int sum = 0;\nfor (int i = 1; i < 5; ++i) {\n  sum += i;\n}\nstd::cout << sum;')

Q('R6-06', 'What does this C++ code print?',
   right='70,80,100',
   wrong=['70,80', '100', '170,180'],
   hint='The ampersand changes how the vector is passed.',
   why='The reference parameter refers to the original vector. The caller sees the 100 appended by push_back.',
   code='void award(std::vector<int>& marks) {\n  marks.push_back(100);\n}\nstd::vector<int> a{70, 80};\naward(a);\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);')

Q('R6-07', 'What does this C++ code print?',
   right='10 5',
   wrong=['5 10', '10 10', '5 5'],
   hint='Find the block where each declaration is visible.',
   why='The inner x hides the outer variable until the block ends. The outer x still holds 5.',
   code='int x = 5;\n{\n  int x = 10;\n  std::cout << x << " ";\n}\nstd::cout << x;')

Q('R6-09', 'Replace the return statement so that twice(4) produces 8.',
   right='return result;',
   wrong=['return n + 2;', 'return result * 2;', 'return n;'],
   hint='Find the local variable holding the product.',
   why='The original return discards the calculation. Returning the stored product gives 8.',
   code='int twice(int n) {\n  int result = n * 2;\n  return n;\n}\nstd::cout << twice(4);',
   out='8',
   find='return n;')

Q('R6-10', 'Why can this C++ loop never reach its exit condition?',
   right='The update is stored in a different variable',
   wrong=['Subtraction automatically increases the counter', 'The condition initially evaluates to false', 'The loop must print the counter before subtraction'],
   hint='Compare the name in the condition with the assignment target.',
   why='The loop writes to m while n remains 3. Store the result in n to make progress.',
   code='int n = 3;\nwhile (n > 0) {\n  int m = n - 1;\n  std::cout << m;\n}',
   verify={'mode': 'review'})

Q('R6-11', 'Replace the division expression to display the exact average 3.5.',
   right='double(total) / count',
   wrong=['double(total / count)', 'total % count', 'count / total'],
   hint='Check when the first conversion to double happens.',
   why='The integer quotient has already lost its fraction by the time it is assigned to mean. Convert an operand before dividing.',
   code='int total = 7, count = 2;\ndouble mean = total / count;\nstd::cout << mean;',
   out='3.5',
   find='total / count')

Q('R6-12', 'Why does 4 remain after this C++ loop tries to remove every even number?',
   right='Removal shifts an untested item to the previous index',
   wrong=['The remainder operator treats four as an odd number', 'The loop processes only the last item in the array', 'The operation sorts all remaining items before continuing'],
   hint='Trace the index immediately after removing 2.',
   why='After 2 is removed, 4 occupies index zero. The next iteration starts at index one, skipping 4.',
   code='std::vector<int> a{2, 4, 6, 7};\nfor (std::size_t i = 0; i < a.size(); ++i) {\n  if (a[i] % 2 == 0) a.erase(a.begin() + i);\n}\nstd::cout << a.at(0) << "," << a.at(1);',
   verify={'mode': 'stdout', 'expected': '4,7'})

OL('R6-13', 'Arrange the debugging steps for an incorrect C++ total.',
   lines=['Reproduce the wrong total and record the input', 'Trace that input to the first incorrect calculation', 'Correct the calculation found in the trace', 'Run the recorded example again to verify the correction'],
   hint='Keep the example constant while investigating the cause.',
   why='A repeatable example identifies the failure. Tracing locates the cause, and rerunning the example checks the repair.',
   verify={'mode': 'review'})

OL('R6-14', 'Arrange the steps for a test-driven repair of a C++ scoring function.',
   lines=['Write a test for the required score', 'Run the new test and observe the failure', 'Change the scoring function to meet the test', 'Run the same test and confirm that it passes'],
   hint='Confirm that the test exposes the defect before editing the function.',
   why='A failing test demonstrates the problem. Running it after the change checks the expected behaviour.',
   verify={'mode': 'review'})

Q('R6-15', 'Why should a C++ account service avoid storing passwords as plain text?',
   right='A leaked record exposes the password immediately',
   wrong=['Text fields cannot hold punctuation or digits', 'Plain text requires more space than any password hash', 'A password stored as text cannot be compared'],
   hint='Consider what someone with a copy of the records could read.',
   why='A password hash designed for verification lets the service check a password without storing the original text.')

Q('R6-16', 'How should a C++ application supply a player name as a value in an SQL query?',
   right='Bind it to a parameter',
   wrong=['Join it directly to the command text', 'Remove the spaces before joining the text', 'Convert the entire name to uppercase first'],
   hint='Keep the statement structure separate from the supplied value.',
   why='A parameterised query supplies the player name as data. Punctuation in the name cannot alter the statement structure.')

Q('R6-17', 'What causes an injection vulnerability when handling input?',
   right='Treating part of the input as a command',
   wrong=['Storing an ordinary name as a parameter', 'Rejecting a value outside the permitted range', 'Displaying a fixed message after a failed request'],
   hint='Consider where data might acquire a second meaning.',
   why='Injection occurs when input intended as data is interpreted as part of a command.')

Q('R6-18', 'Which SQLite placeholder explicitly refers to parameter number 1 in this C++ snippet?',
   right='?1',
   wrong=['%s', '{name}', '#1'],
   hint='SQLite accepts a question mark followed by a parameter index.',
   why='The marker ?1 identifies the first parameter. Binding the name separately keeps it out of the SQL statement text.',
   code='const char* sql = "SELECT id FROM players WHERE name = ___";\nsqlite3_prepare_v2(db, sql, -1, &stmt, nullptr);\nsqlite3_bind_text(stmt, 1, name.c_str(), -1, SQLITE_TRANSIENT);',
   verify={'mode': 'review'})

Q('R6-19', 'Which library function is designed to create a password hash for later verification in a C++ application?',
   right='libsodium crypto_pwhash_str',
   wrong=['std::hash<std::string>', 'std::to_string', 'std::shuffle'],
   hint='Look for a dedicated password hashing API with a salt and configurable cost.',
   why='The libsodium function crypto_pwhash_str encodes a password hash with its salt and parameters. std::hash serves containers and is unsuitable for passwords.')

Q('R6-20', 'What does this C++ code print?',
   right="SELECT id FROM players WHERE nick = 'O'Neil'",
   wrong=["SELECT id FROM players WHERE nick = 'O''Neil'", "SELECT id FROM players WHERE nick = 'ONeil'", 'SELECT id FROM players WHERE nick = ?'],
   hint='Trace the apostrophe in the name separately from the surrounding quotes.',
   why='The stream copies the apostrophe into the SQL text unchanged. Bind the player name as a parameter to keep it separate from the statement.',
   code='std::string player = "O\'Neil";\nstd::cout << "SELECT id FROM players WHERE nick = \'" << player << "\'";')

Q('R6-21', 'What information should this C++ diagnostic omit?',
   right='The API key value',
   wrong=['The word Starting', 'The entire name of the calling function', 'The current line number'],
   hint='Consider who may have access to diagnostic output.',
   why='Anyone with access to the log could read a real key. Record the event without the secret value.',
   code='std::string apiKey = "example-only";\nstd::cout << "Starting " << apiKey;',
   verify={'mode': 'stdout', 'expected': 'Starting example-only'})

Q('R6-22', 'Which condition rejects an out-of-range index and prints Invalid?',
   right='i >= 0 && i < int(slots.size())',
   wrong=['i >= 0', 'i > 0', 'i != 0'],
   hint='The lower and upper bounds must both hold.',
   why='The valid indices are 0 and 1. Checking both limits prevents an invalid call to at.',
   code='std::vector<std::string> slots{"key", "map"};\nint i = 7;\nif (i >= 0) std::cout << slots.at(i);\nelse std::cout << "Invalid";',
   out='Invalid',
   find='i >= 0')

Q('R6-23', 'What does the C++ expression [](int n) { return n * 2; } define?',
   right='A lambda that doubles its argument',
   wrong=['An array of two integers', 'A loop with two iterations', 'A pointer to a global variable'],
   hint='Look at the brackets before the parameter list.',
   why='The empty capture list starts a lambda expression. Calling the resulting function object returns twice the argument.')

Q('R6-24', 'What allows a recursive C++ countdown to terminate?',
   right='A reachable base case that returns directly',
   wrong=['A call that always repeats the same argument', 'A new variable declared before each recursive call', 'A message printed before each recursive call'],
   hint='One path must complete without making another call.',
   why='The recursive step must approach a base case that returns without further recursion.')

Q('R6-25', 'Stop the recursion exactly at zero for a nonnegative starting value.',
   right='==',
   wrong=['>', '>=', '!='],
   hint='The input decreases by one at each call.',
   why='At zero the function returns directly. The three earlier calls each add one.',
   code='int down(int n) {\n  if (n ___ 0) return 0;\n  return 1 + down(n - 1);\n}\nstd::cout << down(3);',
   out='3')

Q('R6-26', 'Transform the vector into a new vector of doubled values.',
   right='n * 2',
   wrong=['n + 2', 'n * n', 'n / 2'],
   hint='The lambda supplies one result for each element.',
   why='The product n * 2 maps the three values to 2, 4 and 6. std::transform writes them into the output vector.',
   code='std::vector<int> input{1, 2, 3};\nstd::vector<int> a(input.size());\nstd::transform(input.begin(), input.end(), a.begin(),\n  [](int n) { return ___; });\nstd::cout << a.at(0) << "," << a.at(1) << "," << a.at(2);',
   out='2,4,6')

Q('R6-27', 'Which C++ clock is guaranteed to be monotonic for measuring elapsed time?',
   right='std::chrono::steady_clock',
   wrong=['std::chrono::system_clock', 'std::chrono::high_resolution_clock', 'std::time'],
   hint='Look for a clock that cannot move backwards when wall time changes.',
   why='std::chrono::steady_clock provides monotonic readings. A high-resolution clock may be an alias for a clock that can be adjusted.')

Q('R6-28', 'Which standard container adaptor processes jobs in order of arrival?',
   right='std::queue<Job>',
   wrong=['std::stack<Job>', 'std::priority_queue<Job>', 'std::set<Job>'],
   hint='The oldest pending job must be removed first.',
   why='std::queue adds at the back and removes from the front. Its front member gives access to the oldest pending job.')

Q('R6-29', 'What does this C++ code print?',
   right='24',
   wrong=['10', '16', '6'],
   hint='Expand the recursive calls until the base case returns 1.',
   why='The calls multiply 4 by 3, then by 2 and finally by 1. The product is 24.',
   code='int factorial(int n) {\n  if (n <= 1) return 1;\n  return n * factorial(n - 1);\n}\nstd::cout << factorial(4);')

Q('R6-30', 'What does this C++ code print?',
   right='17',
   wrong=['25', '16', '9'],
   hint='Identify the function supplied through the pointer f.',
   why='The call to f computes the square of 4. The outer function adds one to 16.',
   code='int apply(int x, int (*f)(int)) {\n  return f(x) + 1;\n}\nint square(int x) { return x * x; }\nstd::cout << apply(4, square);')

Q('R6-31', 'What does this C++ code print?',
   right='2',
   wrong=['1', '0', '3'],
   hint='The captured value belongs to the same callable on both calls.',
   why='The mutable lambda retains its counter between calls. The first increments it to 1 and the second to 2.',
   code='auto next = [n = 0]() mutable {\n  return ++n;\n};\nnext();\nstd::cout << next();')

Q('R6-32', 'Why does this C++ countdown fail to return normally?',
   right='There is no base case',
   wrong=['The argument never changes', 'The function is called only once', 'The first call returns zero immediately'],
   hint='Trace what happens when the argument reaches zero.',
   why='The function keeps calling itself with smaller numbers. Add a stopping condition before the recursive call.',
   code='int down(int n) {\n  return 1 + down(n - 1);\n}\nstd::cout << down(3);',
   verify={'mode': 'review'})

Q('R6-33', 'Which replacement for the final call prints Hello, World?',
   right='greet();',
   wrong=['great();', 'Greet();', 'greeting();'],
   hint='Compare each letter and its case with the function declaration.',
   why='The matching identifier is greet. C++ distinguishes uppercase and lowercase letters.',
   code='void greet() { std::cout << "Hello, World"; }\ngret();',
   verify={'mode': 'template', 'template': 'void greet() { std::cout << "Hello, World"; }\n{choice}', 'expected': 'Hello, World'})

Q('R6-34', 'Return the sum after the loop finishes.',
   right='return result;',
   wrong=['return 0;', 'return result + 1;', 'return -1;'],
   hint='Identify the variable that accumulates the values.',
   why='The loop stores the sum 9 in result. Returning that value makes it available to the caller.',
   code='int total(const std::vector<int>& values) {\n  int result = 0;\n  for (int n : values) result += n;\n  ___\n}\nstd::cout << total({2, 3, 4});',
   out='9')

Q('R6-35', 'Which structure lets a program look up each unique player name directly and retrieve its score?',
   right='std::map<std::string, int>',
   wrong=['std::vector<std::pair<int, int>>', 'std::set<std::string>', 'std::queue<int>'],
   hint='Choose a container that associates string keys with numeric values.',
   why='A map stores each score under its player name. The at member retrieves a score for a known key.')

Q('R6-36', 'What does this C++ code print?',
   right='90',
   wrong=['270', '135', '100'],
   hint='The repaired line divides by the number of scores.',
   why='The three scores add to 270. Dividing by three gives 90.',
   code='std::vector<int> a{80, 90, 100};\nint total = 0;\nfor (int n : a) total += n;\nstd::cout << total / a.size();  // corrected divisor')

Q('R6-37', 'Which header replaces the misspelling so this complete program prints Eden?',
   right='<iostream>',
   wrong=['<iostram>', '<iostreams>', '<iostrem>'],
   hint='Check the spelling of the header for standard input and output.',
   why='The declaration of std::cout is supplied by <iostream>. A misspelled header stops preprocessing.',
   code='#include <iostrem>\nint main() {\n  std::cout << "Eden";\n}',
   out='Eden',
   find='<iostrem>')

Q('R6-38', 'Replace the expression on the second line to print 15.',
   right='std::stoi(score) + 5',
   wrong=['score.size() + 5', 'std::stoi(score + "5")', 'score + 5'],
   hint='Parse the digits before performing arithmetic.',
   why='std::stoi converts the text to the integer 10. Adding 5 then produces the required score.',
   code='std::string score = "10";\nint total = score + 5;\nstd::cout << total;',
   out='15',
   find='score + 5')

Q('R6-39', 'Replace the range expression to print both scores in order.',
   right='scores',
   wrong=['scores.front()', 'scores.back()', 'scores.size()'],
   hint='A range-based loop needs an iterable object.',
   why='The vector supplies the values 4 and 8. Its size is a single number and cannot serve as the range.',
   code='std::vector<int> scores{4, 8};\nfor (int n : scores.size()) std::cout << n << " ";',
   out='4 8',
   find='scores.size()')

Q('R6-40', 'Which final line displays the returned sum?',
   right='std::cout << add(2, 3);',
   wrong=['std::cout << add(2, 2);', 'std::cout << "add(2, 3)";', 'add(2, 3);'],
   hint='A return statement supplies the caller with a value. The caller decides how to use it.',
   why='The original call discards 5. Inserting the return value into std::cout displays it.',
   code='int add(int a, int b) { return a + b; }\nadd(2, 3);',
   out='5',
   find='add(2, 3);')
