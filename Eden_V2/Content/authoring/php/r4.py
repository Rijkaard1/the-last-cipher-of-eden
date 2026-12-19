from authoring import Q, OL

Q('R4-01', 'How are a PHP class and an instance related?',
   right='A class defines the structure of its instances',
   wrong=['A class is a single value stored inside each instance', 'An instance defines every class in the current program', 'A class can produce only one instance during a run'],
   hint='Imagine two players with different scores and the same actions.',
   why='A class defines shared behaviour. Each new instance can keep its own state.')

Q('R4-02', 'When does the __construct method run?',
   right='When new creates an instance',
   wrong=['Whenever a field is read', 'Only after the last method call', 'Once when the source file is saved'],
   hint='Consider when the starting state of a new player is needed.',
   why='The __construct method initialises an instance as part of its creation with new.')

Q('R4-03', 'In an ordinary instance method call, what does the expression $this refer to?',
   right='The object receiving the call',
   wrong=['The first argument passed to the method', 'The class of the last object created', 'The value returned by the method'],
   hint='Look at the object through which the method is called.',
   why='$this lets a method read and update the fields of the receiving object.')

Q('R4-04', 'Create a new Gate instance.',
   right='new',
   wrong=['make', 'class', 'create'],
   hint='The keyword goes before the class name.',
   why='new constructs an instance of Gate, so the instanceof check succeeds.',
   code='class Gate {}\n$gate = ___ Gate();\necho ($gate instanceof Gate) ? "true" : "false";',
   out='true')

Q('R4-05', 'Store the constructor argument in the instance field.',
   right='$this->label',
   wrong=['$label', '$this->title', '$title'],
   hint='Distinguish the field from the parameter with the same name.',
   why='$this->label belongs to the object. The parameter supplies its initial value.',
   code='class Player {\n  public $label = "";\n  public function __construct($label) { ___ = $label; }\n}\n$p = new Player("Mia");\necho $p->label;',
   out='Mia')

Q('R4-06', 'Call the ring method on the bell.',
   right='->',
   wrong=['.', ':', '=>'],
   hint='Use the instance member access operator.',
   why='PHP uses -> to access a method on an object.',
   code='class Bell {\n  public function ring() { return "Ding"; }\n}\n$bell = new Bell();\necho $bell___ring();',
   out='Ding')

Q('R4-07', 'Which design keeps the name, score and level of each PHP player together?',
   right='A Player class with three instance fields',
   wrong=['One global score shared by every player', 'Three arrays that must always be reordered together', 'One class per property with no link between the classes'],
   hint='Each player needs independent values that travel together.',
   why='One Player instance groups the three related values. Each additional player gets a separate instance.')

Q('R4-08', 'What does this PHP code print?',
   right='Rook',
   wrong=['30', 'Rook 30', 'Hero'],
   hint='Check which of the two fields the method returns.',
   why='The constructor stores both values. The title method returns only the label Rook.',
   code='class Hero {\n  public $label = "";\n  public $hp = 0;\n  public function __construct($label, $hp) { $this->label = $label; $this->hp = $hp; }\n  public function title() { return $this->label; }\n}\n$p = new Hero("Rook", 30);\necho $p->title();')

Q('R4-09', 'What does this PHP code print?',
   right='2',
   wrong=['1', '0', '3'],
   hint='Each call acts on the same instance.',
   why='The counter starts at zero and each of the two calls adds one.',
   code='class Counter {\n  public $value = 0;\n  public function add() { $this->value++; }\n}\n$p = new Counter();\n$p->add();\n$p->add();\necho $p->value;')

Q('R4-10', 'What does this PHP code print?',
   right='5 1',
   wrong=['5 5', '1 5', '1 1'],
   hint='Count the separate uses of new.',
   why='Each new Token starts at 1. Only the first object receives the assignment.',
   code='class Token {\n  public $value = 1;\n}\n$a = new Token();\n$b = new Token();\n$a->value = 5;\necho $a->value . " " . $b->value;')

Q('R4-12', 'Replace the final line to call the method on a new cat.',
   right='echo (new Cat())->meow();',
   wrong=['echo Cat::meow();', 'echo (new Cat())->speak();', 'echo "Cat";'],
   hint='The method needs an instance as its receiver.',
   why='new Cat() creates an object before meow is called on it.',
   code='class Cat {\n  public function meow() { return "Mew"; }\n}\necho Cat::meow();',
   out='Mew',
   find='echo Cat::meow();')

OL('R4-13', 'Arrange the lines to define the class first, create a player and display Rook.',
   lines=['class Player {', '  public $label = "";', '  public function __construct($label) { $this->label = $label; }', '}', '$p = new Player("Rook");', 'echo $p->label;'],
   hint='The field declaration belongs before the constructor in this exercise.',
   why='The constructor stores the supplied name. The output then reads that field from the new player.',
   out='Rook')

OL('R4-14', 'Arrange the lines to define the gate first, open it and display true.',
   lines=['class Gate {', '  public $opened = false;', '  public function unlock() { $this->opened = true; }', '}', '$p = new Gate();', '$p->unlock();', 'echo ($p->opened) ? "true" : "false";'],
   hint='Place the field before the method, then create the object.',
   why='The new gate starts closed. Calling unlock changes its state before the final test.',
   out='true')

Q('R4-15', 'What does inheritance allow a PHP class to do?',
   right='Reuse behaviour from a parent class',
   wrong=['Copy the current values of an unrelated instance', 'Share every instance field with every other object', 'Remove all methods from its parent'],
   hint='Think of several kinds of animal that can all eat.',
   why='A subclass can reuse accessible methods from its parent and add specialised behaviour.')

Q('R4-16', 'Which class is the parent in class Dog extends Animal {}?',
   right='Animal',
   wrong=['Dog', 'Both classes', 'Neither class'],
   hint='Look at the class named after extends.',
   why='Dog is the subclass. Animal supplies the inherited behaviour.')

Q('R4-17', 'What can parent:: do inside a subclass?',
   right='Invoke a parent implementation',
   wrong=['Create an unrelated class definition', 'Make all fields private automatically', 'Remove the inherited methods from an object'],
   hint='A subclass can extend an existing method while retaining its original work.',
   why='parent:: provides access to a parent constructor or method from the subclass.')

Q('R4-18', 'Which relationship is best represented by a field holding another object?',
   right='A car has an engine',
   wrong=['A dog is an animal', 'A square is a rectangle', 'A student is a person'],
   hint='Decide whether the second object is a component of the first.',
   why='An engine is a component of a car. A field can hold the engine instance.')

Q('R4-19', 'Make Dog inherit the sound method of Animal.',
   right='extends',
   wrong=['inherits', 'implements', 'from'],
   hint='Use the keyword for a subclass of an existing class.',
   why='extends establishes the parent relationship. Dog can then use the inherited sound method.',
   code='class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog ___ Animal {}\necho (new Dog())->sound();',
   out='Quiet')

Q('R4-20', 'Pass the name to the parent constructor.',
   right='parent::__construct($label)',
   wrong=['parent::__construct("Dog")', 'parent::__construct("")', 'Animal($label)'],
   hint='Use the argument that the Dog constructor received.',
   why='parent::__construct($label) forwards the supplied name to Animal, which stores it in the label field.',
   code='class Animal {\n  public $label = "";\n  public function __construct($label) { $this->label = $label; }\n}\nclass Dog extends Animal {\n  public function __construct($label) { ___; }\n}\n$p = new Dog("Rex");\necho $p->label;',
   out='Rex')

Q('R4-21', 'Which method overrides sound so that a Dog returns Woof?',
   right='public function sound() { return "Woof"; }',
   wrong=['public function bark() { return "Woof"; }', 'public function sounds() { return "Woof"; }', 'public function sound() { return "Quiet"; }'],
   hint='Match the parent method name and examine the returned string.',
   why='The method named sound replaces the inherited implementation on Dog. A method named bark would be a separate method.',
   code='class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog extends Animal { /* method here */ }',
   verify={'mode': 'template', 'template': 'class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog extends Animal {\n  {choice}\n}\necho (new Dog())->sound();', 'expected': 'Woof'})

Q('R4-22', 'What does this PHP code print?',
   right='Quiet',
   wrong=['Woof', 'Dog', 'No output'],
   hint='Look for a sound method declared directly in Dog.',
   why='Dog inherits sound unchanged, so the parent implementation returns Quiet.',
   code='class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog extends Animal {}\necho (new Dog())->sound();')

Q('R4-23', 'What does this PHP code print?',
   right='Woof Quiet',
   wrong=['Quiet Woof', 'Woof Woof', 'Quiet Quiet'],
   hint='Check the receiver of each call.',
   why='Dog supplies its own sound. A separate Animal still uses the parent method.',
   code='class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog extends Animal {\n  public function sound() { return "Woof"; }\n}\necho (new Dog())->sound() . " " . (new Animal())->sound();')

Q('R4-24', 'What does this PHP code print?',
   right='Woof Meow Quiet',
   wrong=['Quiet Quiet Quiet', 'Meow Woof Quiet', 'Woof Meow'],
   hint='Follow the array in order and use each actual object.',
   why='Method dispatch selects the Dog version, the Cat version and finally the Animal version.',
   code='class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog extends Animal {\n  public function sound() { return "Woof"; }\n}\nclass Cat extends Animal {\n  public function sound() { return "Meow"; }\n}\nforeach ([new Dog(), new Cat(), new Animal()] as $pet) {\n  echo $pet->sound() . " ";\n}')

Q('R4-25', 'Which method name replaces sounds so that the call prints Woof?',
   right='sound',
   wrong=['bark', 'speak', 'voice'],
   hint='Compare the declaration with the method that is called.',
   why='The extra s creates a separate method. Using sound overrides the parent method.',
   code='class Animal {\n  public function sound() { return "Quiet"; }\n}\nclass Dog extends Animal {\n  public function sounds() { return "Woof"; }\n}\necho (new Dog())->sound();',
   out='Woof',
   find='sounds')

Q('R4-26', 'Replace the placeholder statement so that the parent initialises the label to Rex.',
   right='parent::__construct($label)',
   wrong=['parent::__construct("Animal")', 'parent::__construct("")', '$this->label = "Dog"'],
   hint='The child constructor must pass its argument to the parent.',
   why='A child with its own constructor must explicitly call parent::__construct to run the parent initialisation.',
   code='class Animal {\n  public $label = "";\n  public function __construct($label) { $this->label = $label; }\n}\nclass Dog extends Animal {\n  public function __construct($label) { /* missing call */; }\n}\n$p = new Dog("Rex");\necho $p->label;',
   out='Rex',
   find='/* missing call */')

Q('R4-27', 'Which design demonstrates encapsulation in PHP?',
   right='A private balance with a checked deposit method',
   wrong=['A global balance that every file can overwrite', 'A separate public copy of the balance in each screen', 'An array of balances with unrestricted writes'],
   hint='Look for a single place that enforces valid changes.',
   why='A private balance and a public method keep validation with the state it protects.')

Q('R4-28', 'What does the declaration private $points = 0; restrict?',
   right='Direct access from outside the class',
   wrong=['How many instances the class can create', 'The number of times a method can read the field', 'The initial value of every other field'],
   hint='Think about which code can name the field directly.',
   why='Only the declaring class can access this private property directly.')

Q('R4-29', 'Why offer a getter for a private score?',
   right='Allow reading without granting direct writes',
   wrong=['Make a separate public copy for every method', 'Remove the need to initialise a score', 'Give every caller permission to replace the score'],
   hint='Separate permission to read from permission to change.',
   why='A getter exposes a result while the class retains control over changes to its stored value.')

Q('R4-30', 'Complete the private field declaration so that getScore can read it.',
   right='private',
   wrong=['hidden', 'secret', 'internal'],
   hint='Match the access syntax used by the getter.',
   why='The private modifier limits direct property access to Player.',
   code='class Player {\n  ___ $points = 5;\n  public function getScore() { return $this->points; }\n}\n$p = new Player();\necho $p->getScore();',
   out='5')

Q('R4-31', 'Reject negative scores while allowing zero and positive scores.',
   right='<',
   wrong=['>', '===', '>='],
   hint='Return before assignment only when the new score is below zero.',
   why='The guard exits for a negative argument. The original score of 5 remains intact.',
   code='class Player {\n  private $points = 5;\n  public function getScore() { return $this->points; }\n  public function setScore($n) { if ($n ___ 0) return; $this->points = $n; }\n}\n$p = new Player();\n$p->setScore(-2);\necho $p->getScore();',
   out='5')

Q('R4-32', 'Call the getter to print the stored score.',
   right='getScore()',
   wrong=['readScore()', 'points()', 'getScore(, )'],
   hint='Use the exact method name and an empty argument list.',
   why='Calling getScore() returns the private field through a public method.',
   code='class Player {\n  private $points = 5;\n  public function getScore() { return $this->points; }\n}\n$p = new Player();\necho $p->___;',
   out='5')

Q('R4-33', 'Which PHP import allows a class in a namespace to use the global DateTimeImmutable class by its short name?',
   right='use DateTimeImmutable;',
   wrong=['use DateTime;', 'use DateTimeInterface;', 'use DateInterval;'],
   hint='Match the requested feature to the exact imported name or type.',
   why='The use declaration imports the global class name into the current namespace.')

Q('R4-34', 'Which PHP field suits an ordered inventory that can grow?',
   right='public $items = [];',
   wrong=['A fixed field for each of three possible items', 'A single integer equal to the number of items', 'One Boolean field indicating whether the bag is full'],
   hint='The player must be able to retain the names in their original order.',
   why='An array preserves the order of item names and can accept additional entries.')

Q('R4-35', 'How should each bag receive an independent inventory?',
   right='Initialise an instance field with a fresh array',
   wrong=['Use one static array for every instance of Bag', 'Return the same global array from every constructor', 'Store every item in one shared class property'],
   hint='Two bags must be able to contain different items.',
   why='Initialising the field for each new instance gives each bag its own inventory.')

Q('R4-36', 'Where should a class keep a single count of all instances created?',
   right='A static field incremented by the constructor',
   wrong=['A local counter initialised to zero on every call', 'An instance field reset whenever a new object is made', 'A parameter discarded at the end of each constructor'],
   hint='The count must be shared across instances.',
   why='A static field belongs to the class. Each construction can add one to that shared count.')

Q('R4-37', 'What happens when this PHP program is checked or run?',
   right='An access error',
   wrong=['5', '0', 'null'],
   hint='Check where the field is accessed.',
   why='PHP raises an error because the property is private and the read occurs outside Player.',
   code='class Player {\n  private $points = 5;\n}\n$p = new Player();\necho $p->points;')

Q('R4-38', 'What does this PHP code print?',
   right='0',
   wrong=['-8', '5', '8'],
   hint='Evaluate the conditional expression in the setter.',
   why='The setter stores zero for a negative argument. The getter returns that updated value.',
   code='class Player {\n  private $points = 5;\n  public function getScore() { return $this->points; }\n  public function setScore($n) { $this->points = $n < 0 ? 0 : $n; }\n}\n$p = new Player();\n$p->setScore(-8);\necho $p->getScore();')

Q('R4-39', 'How can this PHP class prevent callers from assigning negative points directly?',
   right='Make the field private and validate updates',
   wrong=['Rename the public field and keep direct writes', 'Set the initial value to a larger positive number', 'Print a warning only when the value is read'],
   hint='Look for the line that bypasses the rules of the class.',
   why='An accessible field permits the assignment of -9. A private field with a checked method can reject it.',
   code='class Player {\n  public $points = 0;\n}\n$p = new Player();\n$p->points = -9;\necho $p->points;',
   verify={'mode': 'stdout', 'expected': '-9'})

Q('R4-40', 'Replace the setter body to ignore negative inputs and keep the previous score.',
   right='if ($n >= 0) $this->points = $n;',
   wrong=['if ($n < 0) $this->points = $n;', 'if ($n !== 0) $this->points = $n;', '$this->points = $n;'],
   hint='Guard the assignment so that only nonnegative values reach it.',
   why='The original method accepts every argument. Testing for zero or more keeps the stored score at 5 when the input is negative.',
   code='class Player {\n  private $points = 5;\n  public function getScore() { return $this->points; }\n  public function setScore($n) { $this->points = $n; }\n}\n$p = new Player();\n$p->setScore(-3);\necho $p->getScore();',
   out='5',
   find='$this->points = $n;')
