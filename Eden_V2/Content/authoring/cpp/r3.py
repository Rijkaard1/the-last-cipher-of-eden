from authoring import Q, OL

Q('R3-04', 'Send the doubled value back to the caller.',
   right='return',
   wrong=['returns', 'break', 'continue'],
   hint='A function with result type int must supply an integer to its caller.',
   why='return evaluates x * 2 and passes the resulting integer to the output statement.',
   code='int twice(int x) {\n  ___ x * 2;\n}\nstd::cout << twice(4);',
   out='8')

Q('R3-05', 'Declare both integer parameters so that add(3, 5) returns 8.',
   right='int a, int b',
   wrong=['int a, b', 'a, b', 'int a; int b'],
   hint='Check that each parameter has its own type.',
   why='The comma separates two parameter declarations. Each needs the type int.',
   code='int add(___) {\n  return a + b;\n}\nstd::cout << add(3, 5);',
   out='8')

Q('R3-10', 'What does this C++ code print?',
   right='100',
   wrong=['0', '100 0', '5'],
   hint='Look at the scope of the declaration inside the function.',
   why='The declaration inside reset creates a local variable named points. The global variable still holds 100.',
   code='inline int points = 100;\nvoid reset() { int points = 0; }\nreset();\nstd::cout << points;')

Q('R3-11', 'Why does the assignment to result fail to compile?',
   right='The function returns void',
   wrong=['An integer cannot store a product', 'The caller must pass two arguments', 'The function needs another output stream'],
   hint='Compare the function return type with the type of result.',
   why='Writing to std::cout does not return the product. Declare an int result type and return n * 2 from the function.',
   code='void twice(int n) {\n  std::cout << n * 2;\n}\nint result = twice(4);',
   verify={'mode': 'compile_fails'})

Q('R3-12', 'Replace the call to compute the area of a rectangle of width 4 and height 3.',
   right='area(4, 3)',
   wrong=['area(4 + 3)', 'area(4, 4)', 'area(4, 3, 1)'],
   hint='Count the parameters in the declaration.',
   why='The function expects two integers. Passing 4 and 3 supplies both dimensions and returns 12.',
   code='int area(int w, int h) { return w * h; }\nstd::cout << area(4);',
   out='12',
   find='area(4)')

Q('R3-14', 'What is the result of this C++ conversion?',
   right='EDEN',
   wrong=['Eden', 'eden', 'E D E N'],
   hint='Check the direction of the case conversion.',
   why='Each reference c changes the corresponding letter in word. The first E is already uppercase.',
   code='std::string word = "Eden";\nfor (char& c : word) {\n  c = std::toupper(static_cast<unsigned char>(c));\n}\nstd::cout << word;',
   verify={'mode': 'stdout'})

Q('R3-15', 'Select the first character of the word.',
   right='0',
   wrong=['1', '2', '3'],
   hint='The first position has no characters before it.',
   why='Index zero selects E. Index one selects d.',
   code='std::string word = "Eden";\nstd::cout << word.at(___);',
   out='E')

Q('R3-16', 'Trim the spaces at both ends of the name to display [Mia].',
   right='substr',
   wrong=['erase', 'append', 'find'],
   hint='The second argument is the number of characters to keep.',
   why='substr extracts the three characters from the first nonspace through the last one, inclusive.',
   code='std::string s = "  Mia  ";\nauto first = s.find_first_not_of(" ");\nauto last = s.find_last_not_of(" ");\nstd::cout << "[" << s.___(first, last - first + 1) << "]";',
   out='[Mia]')

Q('R3-17', 'Change the output to I like dogs.',
   right='replace',
   wrong=['remove', 'swap', 'change'],
   hint='The arguments identify the starting index, the number of characters and the new word.',
   why='replace substitutes dogs for the four characters starting at index 7.',
   code='std::string s = "I like cats";\ns.___(7, 4, "dogs");\nstd::cout << s;',
   out='I like dogs')

Q('R3-20', 'What does this C++ code print?',
   right='4',
   wrong=['3', '5', '7'],
   hint='Count the space after Red and start at zero.',
   why='G follows three letters and one space. Its position is 4.',
   code='std::string text = "Red Gate";\nstd::cout << text.find("Gate");')

Q('R3-21', 'Replace the declaration so the first letter can be changed to print Bat.',
   right='std::string word = "Cat";',
   wrong=['const auto word = std::string("Cat");', 'std::string word = "Cot";', 'const std::string word = "Cat";'],
   hint='Check whether the object can be modified.',
   why='Removing const creates a mutable string. The assignment then replaces C with B.',
   code='const std::string word = "Cat";\nword.at(0) = \'B\';\nstd::cout << word;',
   out='Bat',
   find='const std::string word = "Cat";')

Q('R3-22', 'Which index replaces 4 to print the last letter?',
   right='3',
   wrong=['0', '1', '2'],
   hint='Subtract one from the number of letters.',
   why='The valid positions are 0 through 3. The checked access at(4) would throw std::out_of_range.',
   code='std::string word = "Eden";\nstd::cout << word.at(4);',
   out='n',
   find='4')

Q('R3-26', 'Append 30 to the vector without changing the earlier values.',
   right='push_back',
   wrong=['reserve', 'push_front', 'erase'],
   hint='Choose the operation that increases the size by one at the back.',
   why='push_back adds one element. Calling reserve would change the capacity without appending 30.',
   code='std::vector<int> a{10, 20};\na.___(30);\nfor (int n : a) std::cout << n << " ";',
   out='10 20 30')

Q('R3-31', 'What does this C++ code print?',
   right='Leo, Ana',
   wrong=['Mia, Leo, Ana', 'Mia, Ana', 'Ana, Leo'],
   hint='Which element does begin() identify?',
   why='erase removes Mia at the beginning. Leo becomes the first name, and Ana is appended after Leo.',
   code='std::vector<std::string> team{"Mia"};\nteam.push_back("Leo");\nteam.erase(team.begin());\nteam.push_back("Ana");\nstd::cout << team.at(0) << ", " << team.at(1);')

Q('R3-32', 'What does this C++ code print?',
   right='0 Mia 1 Leo 2 Ana',
   wrong=['1 Mia 2 Leo 3 Ana', 'Mia 0 Leo 1 Ana 2', '0 Mia 1 Leo'],
   hint='Pair each counter value with the item at that index.',
   why='The loop visits indices 0, 1 and 2 in order and prints each index before its name.',
   code='std::vector<std::string> team{"Mia", "Leo", "Ana"};\nfor (std::size_t i = 0; i < team.size(); ++i) {\n  std::cout << i << " " << team[i] << " ";\n}')

OL('R3-33', 'Arrange the lines to set the level, test it and print Strong 7 inside the branch.',
   lines=['int level = 7;', 'if (level > 5)', '  std::cout << "Strong " << level;'],
   hint='Declare the variable before reading it.',
   why='The declaration gives level the value 7. The test succeeds, so the following statement prints the label and level.',
   out='Strong 7')

OL('R3-34', 'Arrange the lines to define the greeting function, call it and print Hello.',
   lines=['auto greet = [] {', '  return std::string("Hello");', '};', 'std::string message = greet();', 'std::cout << message;'],
   hint='Finish the lambda expression before calling it.',
   why='The lambda returns a string. Its return value initialises message before the stream reads it.',
   out='Hello')

OL('R3-35', 'Arrange the lines to create an empty vector, fill it in a loop and display 0 1.',
   lines=['std::vector<int> a;', 'for (int i = 0; i < 2; ++i) {', '  a.push_back(i);', '}', 'std::cout << a.at(0) << " " << a.at(1);'],
   hint='Append the counter inside the loop and read the vector after both iterations.',
   why='The vector must exist before the loop starts. Two calls to push_back store 0 and 1 in that order.',
   out='0 1')

OL('R3-36', 'Arrange the lines to use the supplied player name to print Hello, Eden.',
   lines=['std::string player = "Eden";', 'std::string greeting = "Hello, " + player;', 'std::cout << greeting;'],
   hint='Trace the names that each statement reads.',
   why='The second declaration uses player to form the greeting. The output then uses the completed string.',
   out='Hello, Eden')

OL('R3-37', 'Arrange the lines to initialise a total, add both values and print 7 outside the loop.',
   lines=['int total = 0;', 'for (int n : {3, 4}) {', '  total += n;', '}', 'std::cout << total;'],
   hint='Only the addition belongs inside the loop.',
   why='Initialising total once allows it to accumulate both 3 and 4 before the final output.',
   out='7')

OL('R3-38', 'Arrange the lines to define a function that doubles its argument, call it and display 10.',
   lines=['auto twice = [](int n) {', '  return n * 2;', '};', 'int result = twice(5);', 'std::cout << result;'],
   hint='The return statement belongs inside the lambda.',
   why='The function must be defined before the call. The argument 5 produces 10, which the stream then displays.',
   out='10')

OL('R3-39', 'Arrange the lines to sort the numbers in ascending order and print the smallest.',
   lines=['std::vector<int> a{5, 2, 10};', 'std::sort(a.begin(), a.end());', 'std::cout << a.front();'],
   hint='Read the front of the vector after sorting.',
   why='std::sort puts the three integers in ascending order. The first element is then 2.',
   out='2')

OL('R3-40', 'Arrange the lines to increment the counter inside the loop and print only its final value.',
   lines=['int count = 0;', 'while (count < 3) {', '  ++count;', '}', 'std::cout << count;'],
   hint='The counter must change before the loop condition is tested again.',
   why='The counter rises from 0 to 3. After the loop finishes, the stream receives 3.',
   out='3')
