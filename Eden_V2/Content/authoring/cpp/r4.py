from authoring import Q, OL

Q('R4-01', 'How are a C++ class and an instance related?',
   right='A class defines the structure of its instances',
   wrong=['A class is a single value stored inside each instance', 'An instance defines every class in the current program', 'A class can produce only one instance during a run'],
   hint='Imagine two players with different scores and the same actions.',
   why='A class defines shared behaviour. Each new instance can keep its own state.')

Q('R4-02', 'A declaration creates an object named hero of class Player. When does its constructor run?',
   right='During initialisation of hero',
   wrong=['Whenever a member function is called', 'When hero goes out of scope', 'Only when the program terminates'],
   hint='Consider how the object receives its starting state.',
   why='The constructor establishes the initial state of hero as part of creating the object.')

Q('R4-03', 'What does the keyword this denote inside an ordinary non-static C++ member function?',
   right='A pointer to the current object',
   wrong=['A copy of the current object', 'A reference to the first argument', 'The address of the class definition'],
   hint='Consider the operator used in this->score.',
   why='The expression this points to the object for which the member function was called.')

Q('R4-04', 'Complete the expression that allocates a Gate and gives ownership to a smart pointer.',
   right='new',
   wrong=['create', 'make', 'alloc'],
   hint='The missing keyword creates an object and returns a pointer.',
   why='new Gate{} constructs a Gate. The unique_ptr owns it and releases it when the pointer leaves scope.',
   code='struct Gate { int level = 3; };\nstd::unique_ptr<Gate> gate(___ Gate{});\nstd::cout << gate->level;',
   out='3')

Q('R4-05', 'Assign the parameter to the member with the same name.',
   right='this->label',
   wrong=['this.label', 'label', 'Player.label'],
   hint='The parameter hides the member unless you qualify the member name.',
   why='this points to the current object. The arrow selects its label member while the right side reads the parameter.',
   code='struct Player {\n  std::string label;\n  Player(std::string label) { ___ = label; }\n};\nPlayer p("Mia");\nstd::cout << p.label;',
   out='Mia')

Q('R4-06', 'Call ring on the bell object.',
   right='.',
   wrong=['->', '::', ':'],
   hint='bell is an object declared directly, so check the operator for object access.',
   why='The dot selects a member of an object. An arrow would require a pointer or an overloaded operator.',
   code='struct Bell { int ring() { return 7; } };\nBell bell;\nstd::cout << bell___ring();',
   out='7')

Q('R4-07', 'Which design keeps the name, score and level of each C++ player together?',
   right='A Player class with three instance fields',
   wrong=['One global score shared by every player', 'Three arrays that must always be reordered together', 'One class per property with no link between the classes'],
   hint='Each player needs independent values that travel together.',
   why='One Player instance groups the three related values. Each additional player gets a separate instance.')

Q('R4-09', 'What does this C++ code print?',
   right='2',
   wrong=['1', '0', '3'],
   hint='Each call acts on the same instance.',
   why='The counter starts at zero and each of the two calls adds one.',
   code='struct Counter {\n  int value = 0;\n  void add() { ++value; }\n};\nCounter c;\nc.add();\nc.add();\nstd::cout << c.value;')

Q('R4-10', 'What does this C++ code print?',
   right='5 1',
   wrong=['5 5', '1 5', '1 1'],
   hint='Count the separate uses of new.',
   why='Each new Token starts at 1. Only the first object receives the assignment.',
   code='struct Token { int value = 1; };\nToken a, b;\na.value = 5;\nstd::cout << a.value << " " << b.value;')

Q('R4-11', 'Which expression replaces points in the return statement to read the member instead of the parameter?',
   right='return this->points;',
   wrong=['return this.points;', 'return points;', 'return points + 1;'],
   hint='The parameter hides the member of the same name.',
   why='The unqualified name refers to the argument 3. Using this->points reads the member holding 8.',
   code='struct Player {\n  int points = 8;\n  int read(int points) { return points; }\n};\nPlayer p;\nstd::cout << p.read(3);',
   out='8',
   find='return points;')

Q('R4-12', 'Replace the last line to call meow on a newly constructed cat.',
   right='std::cout << Cat{}.meow();',
   wrong=['std::cout << Cat.meow();', 'std::cout << Cat::meow();', 'std::cout << Cat{}.speak();'],
   hint='A non-static member function needs a receiving object.',
   why='Cat{} constructs a temporary object. The dot selects its meow function.',
   code='struct Cat { std::string meow() { return "Mew"; } };\nstd::cout << Cat::meow();',
   out='Mew',
   find='std::cout << Cat::meow();')

OL('R4-13', 'Arrange the lines to declare the field before the constructor, then create the player and print Rook.',
   lines=['struct Player {', '  std::string label;', '  Player(std::string s) : label(s) {}', '};', 'Player p("Rook");', 'std::cout << p.label;'],
   hint='Close the structure definition before declaring p.',
   why='The constructor initialises label from its argument. The stream reads the member of the completed object.',
   out='Rook')

OL('R4-14', 'Arrange the lines to define the gate with its field first, open it and print true.',
   lines=['struct Gate {', '  bool opened = false;', '  void unlock() { opened = true; }', '};', 'Gate gate;', 'gate.unlock();', 'std::cout << std::boolalpha << gate.opened;'],
   hint='Call the member function after creating the object and before reading the field.',
   why='The gate starts closed. The call changes opened to true, and std::boolalpha displays the Boolean as a word.',
   out='true')

Q('R4-15', 'What does inheritance allow a C++ class to do?',
   right='Reuse behaviour from a parent class',
   wrong=['Copy the current values of an unrelated instance', 'Share every instance field with every other object', 'Remove all methods from its parent'],
   hint='Think of several kinds of animal that can all eat.',
   why='A subclass can reuse accessible methods from its parent and add specialised behaviour.')

Q('R4-16', 'Which type is the base class in this declaration?',
   code='class Dog : public Animal {};',
   right='Animal',
   wrong=['Dog', 'Both types', 'Neither type'],
   hint='Read the name following the access specifier.',
   why='Dog is derived from Animal. Public inheritance permits a Dog to be used as an Animal.')

Q('R4-17', 'Inside Dog::speak, how can you explicitly call the inherited implementation of speak from Animal?',
   right='Animal::speak();',
   wrong=['super.speak();', 'base->speak();', 'this->speak();'],
   hint='Qualify the member name with the base class name.',
   why='Animal::speak() selects the base implementation. Calling this->speak() here could call the overriding function again.')

Q('R4-18', 'Which relationship is best represented by a field holding another object?',
   right='A car has an engine',
   wrong=['A dog is an animal', 'A square is a rectangle', 'A student is a person'],
   hint='Decide whether the second object is a component of the first.',
   why='An engine is a component of a car. A field can hold the engine instance.')

Q('R4-19', 'Use public inheritance so that the call to sound is accessible.',
   right=': public',
   wrong=[': private', ': protected', 'extends'],
   hint='The inheritance list begins with a colon. The caller is outside the class.',
   why='Public inheritance keeps the public sound function accessible through Dog.',
   code='struct Animal {\n  virtual std::string sound() const { return "Quiet"; }\n};\nclass Dog ___ Animal {};\nDog d;\nstd::cout << d.sound();',
   out='Quiet')

Q('R4-20', 'Forward the supplied name to the Animal constructor.',
   right='Animal(s)',
   wrong=['label(s)', 'Animal("")', 'Animal("Dog")'],
   hint='Initialise the base part by naming its type in the initialiser list.',
   why='Animal(s) passes Rex to the base constructor, which stores it in label.',
   code='struct Animal {\n  std::string label;\n  Animal(std::string s) : label(s) {}\n};\nstruct Dog : Animal {\n  Dog(std::string s) : ___ {}\n};\nDog d("Rex");\nstd::cout << d.label;',
   out='Rex')

Q('R4-21', 'Which definition correctly overrides sound and returns Woof through an Animal reference?',
   right='std::string sound() const override { return "Woof"; }',
   wrong=['std::string bark() const override { return "Woof"; }', 'std::string sound() override { return "Woof"; }', 'std::string sound() const override { return "Quiet"; }'],
   hint='Match the name, parameters and const qualification of the virtual function.',
   why='The matching const member overrides the base function. The override specifier lets the compiler verify the match.',
   code='struct Animal {\n  virtual std::string sound() const { return "Quiet"; }\n};\nstruct Dog : Animal { /* definition here */ };',
   verify={'mode': 'template', 'template': 'struct Animal {\n  virtual std::string sound() const { return "Quiet"; }\n};\nstruct Dog : public Animal {\n  {choice}\n};\nDog d;\nAnimal& a = d;\nstd::cout << a.sound();', 'expected': 'Woof'})

Q('R4-23', 'What does this C++ code print?',
   right='Woof Quiet',
   wrong=['Quiet Woof', 'Woof Woof', 'Quiet Quiet'],
   hint='Check the receiver of each call.',
   why='Dog supplies its own sound. A separate Animal still uses the parent method.',
   code='struct Animal {\n  virtual std::string sound() const { return "Quiet"; }\n};\nstruct Dog : public Animal {\n  std::string sound() const override { return "Woof"; }\n};\nDog d;\nAnimal a;\nstd::cout << d.sound() << " " << a.sound();')

Q('R4-24', 'What does this C++ code print?',
   right='Woof Meow Quiet',
   wrong=['Quiet Quiet Quiet', 'Meow Woof Quiet', 'Woof Meow'],
   hint='The pointers refer to three different objects. Follow them in vector order.',
   why='Method dispatch selects the Dog version, the Cat version and finally the Animal version.',
   code='struct Animal {\n  virtual std::string sound() const { return "Quiet"; }\n};\nstruct Dog : public Animal {\n  std::string sound() const override { return "Woof"; }\n};\nstruct Cat : Animal {\n  std::string sound() const override { return "Meow"; }\n};\nDog d; Cat c; Animal a;\nstd::vector<Animal*> pets{&d, &c, &a};\nfor (auto p : pets) std::cout << p->sound() << " ";')

Q('R4-25', 'Which method name replaces sounds so that the call prints Woof?',
   right='sound',
   wrong=['bark', 'speak', 'voice'],
   hint='Compare the declaration with the method that is called.',
   why='The extra s creates a separate method. Using sound overrides the parent method.',
   code='struct Animal {\n  virtual std::string sound() const { return "Quiet"; }\n};\nstruct Dog : public Animal {\n  std::string sounds() const { return "Woof"; }\n};\nDog d;\nstd::cout << d.sound();',
   out='Woof',
   find='sounds')

Q('R4-26', 'Replace the constructor line to initialise the base class with Rex.',
   right='Dog(std::string s) : Animal(s) {}',
   wrong=['Dog(std::string s) : Animal("") {}', 'Dog(std::string s) : label(s) {}', 'Dog(std::string s) { label = s; }'],
   hint='The base class has no default constructor. It must be initialised before the body runs.',
   why='Naming Animal(s) in the initialiser list constructs the base part with the supplied label.',
   code='struct Animal {\n  std::string label;\n  Animal(std::string s) : label(s) {}\n};\nstruct Dog : Animal {\n  Dog(std::string s) {}\n};\nDog d("Rex");\nstd::cout << d.label;',
   out='Rex',
   find='Dog(std::string s) {}')

Q('R4-27', 'Which design demonstrates encapsulation in C++?',
   right='A private balance with a checked deposit method',
   wrong=['A global balance that every file can overwrite', 'A separate public copy of the balance in each screen', 'An array of balances with unrestricted writes'],
   hint='Look for a single place that enforces valid changes.',
   why='A private balance and a public method keep validation with the state it protects.')

Q('R4-28', 'Who may directly access a private member of a C++ class?',
   right='Members and friends of that class',
   wrong=['Every function in the same source file', 'All derived classes automatically', 'Any function with a pointer to the object'],
   hint='Consider which functions the class explicitly trusts.',
   why='Private access is granted to members and declared friends. Deriving from the class alone does not grant access.')

Q('R4-29', 'Why offer a getter for a private score?',
   right='Allow reading without granting direct writes',
   wrong=['Make a separate public copy for every method', 'Remove the need to initialise a score', 'Give every caller permission to replace the score'],
   hint='Separate permission to read from permission to change.',
   why='A getter exposes a result while the class retains control over changes to its stored value.')

Q('R4-30', 'Complete the access label to make points private.',
   right='private',
   wrong=['hidden', 'internal', 'secret'],
   hint='Choose the standard C++ access specifier for class-only access and friends.',
   why='The private section contains points. The public getter can read that member.',
   code='class Player {\n___:\n  int points = 5;\npublic:\n  int getScore() const { return points; }\n};\nPlayer p;\nstd::cout << p.getScore();',
   out='5')

Q('R4-31', 'Reject negative scores while allowing zero and positive scores.',
   right='<',
   wrong=['>', '==', '>='],
   hint='Return before assignment only when the new score is below zero.',
   why='The guard exits for a negative argument. The original score of 5 remains intact.',
   code='class Player {\nprivate:\n  int points = 5;\npublic:\n  int getScore() const { return points; }\n  void setScore(int n) { if (n ___ 0) return; points = n; }\n};\nPlayer p;\np.setScore(-2);\nstd::cout << p.getScore();',
   out='5')

Q('R4-32', 'Call the getter to print the stored score.',
   right='getScore()',
   wrong=['readScore()', 'points', 'getScore(1)'],
   hint='Use the exact method name and an empty argument list.',
   why='Calling getScore() returns the private field through a public method.',
   code='class Player {\nprivate:\n  int points = 5;\npublic:\n  int getScore() const { return points; }\n};\nPlayer p;\nstd::cout << p.___;',
   out='5')

Q('R4-33', 'Which standard header should an inventory class include to use std::vector directly?',
   right='<vector>',
   wrong=['<array>', '<list>', '<utility>'],
   hint='Choose the header that declares the resizable sequence container.',
   why='The <vector> header declares std::vector. Including it directly avoids dependence on other headers.')

Q('R4-34', 'Which member can store a growing sequence of item names in pickup order, including duplicates?',
   right='std::vector<std::string> items;',
   wrong=['std::set<std::string> items;', 'std::array<std::string, 3> items;', 'std::size_t itemCount;'],
   hint='A player may collect more than three items and may collect the same item twice.',
   why='A vector can grow as names are appended. It preserves insertion order and permits repeated names.')

Q('R4-35', 'Which declaration inside Bag gives each instance its own initially empty vector?',
   right='std::vector<int> items;',
   wrong=['inline static std::vector<int> items;', 'static int items;', 'std::vector<int>& items;'],
   hint='Look for an object held by value with no static modifier.',
   why='A non-static vector member is constructed separately for each Bag. A static member would be shared.')

Q('R4-36', 'Where should a class keep a single count of all instances created?',
   right='A static field incremented by the constructor',
   wrong=['A local counter initialised to zero on every call', 'An instance field reset whenever a new object is made', 'A parameter discarded at the end of each constructor'],
   hint='The count must be shared across instances.',
   why='A static field belongs to the class. Each construction can add one to that shared count.')

Q('R4-37', 'What does this C++ code print?',
   right='A compile error',
   wrong=['5', '0', 'No output'],
   hint='Recall the default access level of members declared with class.',
   why='Members of a class are private by default. Direct access from outside the class fails at compile time.',
   code='class Player {\n  int points = 5;\n};\nPlayer p;\nstd::cout << p.points;')

Q('R4-38', 'What does this C++ code print?',
   right='0',
   wrong=['-8', '5', '8'],
   hint='Evaluate the conditional expression in the setter.',
   why='The setter stores zero for a negative argument. The getter returns that updated value.',
   code='class Player {\nprivate:\n  int points = 5;\npublic:\n  int getScore() const { return points; }\n  void setScore(int n) { points = n < 0 ? 0 : n; }\n};\nPlayer p;\np.setScore(-2);\nstd::cout << p.getScore();')

Q('R4-39', 'How can this C++ class prevent callers from assigning negative points directly?',
   right='Make the field private and validate updates',
   wrong=['Rename the public field and keep direct writes', 'Set the initial value to a larger positive number', 'Print a warning only when the value is read'],
   hint='Look for the line that bypasses the rules of the class.',
   why='A struct has public members by default. Making points private and validating each update prevents this direct assignment.',
   code='struct Player { int points = 0; };\nPlayer p;\np.points = -9;\nstd::cout << p.points;',
   verify={'mode': 'stdout', 'expected': '-9'})

Q('R4-40', 'Which setter body preserves the previous score for negative inputs?',
   right='if (n >= 0) points = n;',
   wrong=['points = n;', 'if (n < 0) points = n;', 'points = 0;'],
   hint='The assignment must run only for valid inputs.',
   why='The guard skips the assignment for -2. The getter therefore returns the original score of 5.',
   code='class Player {\nprivate:\n  int points = 5;\npublic:\n  int getScore() const { return points; }\n  void setScore(int n) { points = n; }\n};\nPlayer p;\np.setScore(-2);\nstd::cout << p.getScore();',
   out='5',
   find='points = n;')
