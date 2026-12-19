from authoring import Q, OL

# ---- classes ---------------------------------------------------------------------------------------------------------------
Q("R4-01", "What is the difference between a class and an object?",
  right="A class is the plan, and an object is one thing made from the plan",
  wrong=["A class is one thing made from the plan, and an object is the plan", "A class is a method, and an object is a variable", "There is no difference, because both words mean the same"],
  hint="Think of a plan for a house and the houses that are built from it.",
  why="A class describes what its objects have and can do. Each object is one thing that is created from the class.")
Q("R4-02", "What does the constructor of a class do?",
  right="It runs when an object is created and sets up its fields",
  wrong=["It runs when an object is deleted", "It runs every time that any method is called", "It creates the class itself"],
  hint="Ask when the first values of an object must be set.",
  why="C# calls the constructor automatically each time a new object is created with new, so it is the place to set the first values of the fields.")
Q("R4-03", "What does the keyword this refer to inside a method?",
  right="The object on which the method was called", wrong=["The class itself", "The parent class", "The last method that ran"],
  hint="A class can have many objects. Which one is the method working on?",
  why="this is the object that received the call, so this.name is the name of that object and no other.")
Q("R4-04", "Fill in the blank with the keyword that creates a new Dog object.", code="class Dog {\n}\n\n// in main:\nDog pet = ___ Dog();\nConsole.WriteLine(pet.GetType().Name);", out="Dog",
  right="new", wrong=["create", "make", "build"],
  hint="The keyword is only three letters long.",
  why="new Dog() creates a new object and calls the constructor. The other words are not C# keywords.")
Q("R4-05", "Fill in the blank so that the constructor stores the name in a field of the object.",
  code='class Player {\n    public string name;\n    public Player(string name) {\n        ___ = name;\n    }\n}\n\n// in main:\nvar p = new Player("Mia");\nConsole.WriteLine(p.name);', out="Mia",
  right="this.name", wrong=["name", "self.name", "Player.name"],
  hint="The parameter and the field have the same name. Which one is meant on the left?",
  why="this.name is the field of the new object. A plain name would only assign the parameter to itself, and the field would stay empty.")
Q("R4-06", "Fill in the blank with the symbol that calls a method on an object.",
  code='class Dog {\n    public string Bark() { return "Woof"; }\n}\n\n// in main:\nvar d = new Dog();\nConsole.WriteLine(d___Bark());', out="Woof",
  right=".", wrong=["->", "::", ","],
  hint="The same symbol is used to read a field of an object.",
  why="C# uses a dot after the object: d.Bark(). The arrow and the double colon belong to other languages.")
Q("R4-07", "Which design models a player who has a name, a score and a level?",
  right="A class Player with the fields name, score and level", wrong=["Three separate classes called Name, Score and Level", "A method Player that only prints the name, the score and the level", "One variable that stores all three values as a single number"],
  hint="The three values belong together and describe one thing.",
  why="One class with three fields keeps the data of one player together, and each Player object has its own values.")
Q("R4-09", "What does this code print?",
  code="class Counter {\n    public int value = 0;\n    public void Add() { value++; }\n}\n\n// in main:\nvar c = new Counter();\nc.Add();\nc.Add();\nConsole.WriteLine(c.value);",
  right="2", wrong=["0", "1", "3"],
  hint="The method is called twice. What does each call do to the field?",
  why="The field starts at 0, and each call to Add() raises it by 1, so it is 2 after two calls.")
Q("R4-10", "What does this code print?",
  code='class Box {\n    public int size = 1;\n}\n\n// in main:\nvar a = new Box();\nvar b = new Box();\na.size = 5;\nConsole.WriteLine(a.size + " " + b.size);',
  right="5 1", wrong=["5 5", "1 1", "1 5"],
  hint="Each object has its own fields.",
  why="a and b are two separate objects. Changing the field of a does not change the field of b.")
Q("R4-11", "This code does not compile. What is the error?",
  code='class Dog {\n    public string name;\n    public Dog(string n) { name = n; }\n    public void Speak() { Console.WriteLine(n + " says woof"); }\n}',
  right="The method uses n, which exists only in the constructor, instead of the field name", wrong=["Speak must be a static method", "The constructor must return the name", "WriteLine cannot be used inside a method"],
  hint="Where does the method find the value of n?",
  why="n is only a parameter of the constructor. Inside Speak() the field must be used as name or this.name, otherwise the compiler cannot find the name.")
Q("R4-12", "This code does not compile. What is the error?",
  code='class Cat {\n    public void Meow() { Console.WriteLine("Meow"); }\n}\n\n// in main:\nCat.Meow();',
  right="Meow needs an object, but it is called on the class", wrong=["The class Cat has no name", "Meow must be called with two arguments", "WriteLine needs the keyword this"],
  hint="Which object would the method work on in this call?",
  why="Meow() is an instance method, so it needs an object. The call must be new Cat().Meow().")
OL("R4-13", "Put the lines in the right order so that the program prints Rook.",
   ["class Hero {", "    public string name;", "    public Hero(string name) { this.name = name; }", "}", 'var h = new Hero("Rook");', "Console.WriteLine(h.name);"], out="Rook",
   hint="The class must be written before an object is created from it, and its closing brace comes before the statements that use it.",
   why="The class with its field and constructor comes first. Then an object is created, and its field is printed last.")
OL("R4-14", "Put the lines in the right order so that the program prints True.",
   ["class Lamp {", "    public bool on = false;", "}", "var lamp = new Lamp();", "lamp.on = true;", "Console.WriteLine(lamp.on);"], out="True",
   hint="The object is created first, then changed, and its field is printed after the change.",
   why="The object lamp is created, its field is changed to true, and WriteLine shows the new value.")

# ---- inheritance -----------------------------------------------------------------------------------------------------------
Q("R4-15", "What does inheritance mean?",
  right="A class takes over the fields and methods of another class", wrong=["A class is copied into a variable", "An object is deleted when its class ends", "A method calls itself"],
  hint="Think of a child who receives something from a parent.",
  why="With inheritance a child class gets the fields and methods of its parent class and can add or change some of them.")
Q("R4-16", "The class Dog inherits from the class Animal. Which class is the parent class?",
  right="Animal", wrong=["Dog", "Both of them", "Neither of them"],
  hint="The parent is the class that is inherited from.",
  why="Dog is the child class (derived class) and Animal is the parent class (base class).")
Q("R4-17", "What is the keyword base used for in a child class?",
  right="To call the constructor or a method of the parent class", wrong=["To create a second child class", "To delete the parent class", "To make a field private"],
  hint="The word means the class below which the child is built.",
  why="base gives access to the parent class, for example : base(name) runs the constructor of the parent.")
Q("R4-18", "Which statement describes a has-a relationship?",
  right="A Car has an Engine", wrong=["A Car is a Vehicle", "A Dog is an Animal", "A Square is a Shape"],
  hint="Three of the statements say that one thing is a kind of another thing.",
  why="A car contains an engine as a part, so this is has-a (composition). The other statements are is-a relationships, which inheritance models.")
Q("R4-19", "Fill in the blank with the symbol that makes Dog inherit from Animal.",
  code='class Animal {\n    public string Sound() { return "..."; }\n}\n\nclass Dog ___ Animal {\n}\n\n// in main:\nConsole.WriteLine(new Dog().Sound());', out="...",
  right=":", wrong=["extends", "inherits", "<-"],
  hint="C# does not use a keyword here. One small symbol is enough.",
  why="C# writes the parent class after a colon: class Dog : Animal. The word extends belongs to Java.")
Q("R4-20", "Fill in the blank with the call of the parent constructor.",
  code='class Animal {\n    public string name;\n    public Animal(string name) { this.name = name; }\n}\nclass Dog : Animal {\n    public Dog(string name) : ___ { }\n}\n\n// in main:\nConsole.WriteLine(new Dog("Rex").name);', out="Rex",
  right="base(name)", wrong=["super(name)", "Animal(name)", "this(name)"],
  hint="The call starts with the keyword that means the parent class.",
  why="base(name) runs the constructor of Animal for this object, so the field name is set. super belongs to Java, and this(name) would call the same constructor again.")
Q("R4-21", "Which method, written inside class Dog : Animal, overrides the method Sound of the parent class? Dog is used through an Animal variable.",
  code='class Animal {\n    public virtual string Sound() { return "generic"; }\n}\n\nclass Dog : Animal {\n    ...\n}\n\n// in main:\nAnimal a = new Dog();\nConsole.WriteLine(a.Sound());',
  right='public override string Sound() { return "Woof"; }', wrong=['public string Sound() { return "Woof"; }', 'public override string Sounds() { return "Woof"; }', 'public override string Sound(int times) { return "Woof"; }'],
  hint="To override a virtual method, the child must use the keyword override and the same name and parameters.",
  why="override replaces the virtual method, so the call through an Animal variable runs the version of Dog. Without override the method only hides the parent method.",
  verify={"mode": "template", "template": 'class Animal {\n    public virtual string Sound() { return "generic"; }\n}\n\nclass Dog : Animal {\n    {choice}\n}\n\n// in main:\nAnimal a = new Dog();\nConsole.WriteLine(a.Sound());', "expected": "Woof"})
Q("R4-22", "What does this code print?", code='class Animal {\n    public virtual string Sound() { return "..."; }\n}\nclass Dog : Animal {\n}\n\n// in main:\nConsole.WriteLine(new Dog().Sound());',
  right="...", wrong=["Dog", "Woof", "Nothing"],
  hint="Dog does not define Sound itself. Where does C# look next?",
  why="Dog inherits Sound() from Animal, so the method of the parent runs and returns three dots.")
Q("R4-23", "What does this code print?",
  code='class Animal {\n    public virtual string Sound() { return "..."; }\n}\nclass Dog : Animal {\n    public override string Sound() { return "Woof"; }\n}\n\n// in main:\nConsole.WriteLine(new Dog().Sound() + " " + new Animal().Sound());',
  right="Woof ...", wrong=["... Woof", "Woof Woof", "... ..."],
  hint="Each object uses the version of the method that belongs to its own class.",
  why="Dog overrides Sound(), so a Dog object returns Woof. An Animal object still uses the original method and returns the dots.")
Q("R4-24", "What does this code print?",
  code='class Animal { public virtual string Sound() { return "..."; } }\nclass Dog : Animal { public override string Sound() { return "Woof"; } }\nclass Cat : Animal { public override string Sound() { return "Meow"; } }\n\n// in main:\nAnimal[] pets = { new Dog(), new Cat(), new Animal() };\nforeach (Animal pet in pets) {\n    Console.WriteLine(pet.Sound());\n}',
  right="Woof Meow ...", wrong=["... ... ...", "Woof Woof Woof", "Dog Cat Animal"],
  hint="Each object in the array answers with the method of its own class.",
  why="The same call pet.Sound() gives a different result for each class. This is called polymorphism.")
Q("R4-25", "This code should print Woof, but it prints three dots. What is the error?",
  code='class Animal {\n    public virtual string Sound() { return "..."; }\n}\nclass Dog : Animal {\n    public string Sounds() { return "Woof"; }\n}\n\n// in main:\nConsole.WriteLine(new Dog().Sound());',
  right="The method in Dog has a different name, so it does not override Sound", wrong=["Dog must not inherit from Animal", "return cannot be used in a child class", "WriteLine must be written inside the class"],
  verify={"mode": "stdout", "expected": "..."},
  hint="Compare the names of the two methods letter by letter.",
  why="The child defines Sounds, not Sound. The call new Dog().Sound() therefore finds the method of the parent.")
Q("R4-26", "This code does not compile. What is the error?",
  code="class Animal {\n    public string name;\n    public Animal(string name) { this.name = name; }\n}\nclass Dog : Animal {\n    public Dog(string name) { }\n}",
  right="The constructor of Dog does not call base(name), and Animal has no constructor without a parameter", wrong=["Dog must not have a constructor", "name must be a static field", "The class Animal must be written after Dog"],
  hint="Who stores the name in the object?",
  why="Every constructor of a child class must call a constructor of the parent. Without : base(name) C# looks for a parent constructor without parameters, and there is none.")

# ---- encapsulation ---------------------------------------------------------------------------------------------------------
Q("R4-27", "What does encapsulation mean?",
  right="Keeping the data of an object inside the object and controlling how it is used",
  wrong=["Copying the data of an object into every other object", "Making every field of a class public", "Deleting an object after its last method call"],
  hint="Think of a capsule that closes something in.",
  why="Encapsulation hides the details of an object and lets other code use it only through methods or properties that the class offers.")
Q("R4-28", "What does a private field mean?",
  right="It can be used only inside its own class", wrong=["It is stored in a separate file", "It cannot be created in the constructor", "It is shared by all the classes of the program"],
  hint="Private is the opposite of public.",
  why="The compiler refuses access to a private field from outside its class. Other code must use a method or a property instead.")
Q("R4-29", "Why does a class offer a property or a getter method instead of a public field?",
  right="The class can check or control how the value is read and changed", wrong=["A property makes the program run faster", "A public field cannot store numbers", "A property is the only way to create a field"],
  hint="Ask who controls the value when a field is public.",
  why="With a property or a method the class stays in control of its data. It can add checks later without changing the code that uses it.")
Q("R4-30", "Fill in the blank with the keyword that makes the field private.",
  code='class Account {\n    ___ int balance = 100;\n}\n\n// in main:\nConsole.WriteLine("ok");', out="ok",
  right="private", wrong=["Private", "hidden", "secret"],
  hint="The keyword is written in lower case and is the opposite of public.",
  why="private is the access modifier that limits a field to its own class. C# is case-sensitive, so Private is not a keyword.")
Q("R4-31", "Fill in the blank so that the setter refuses a negative value.",
  code="class Player {\n    private int score = 0;\n    public void SetScore(int value) { if (value ___ 0) return; score = value; }\n    public int GetScore() { return score; }\n}\n\n// in main:\nvar p = new Player();\np.SetScore(-5);\np.SetScore(8);\nConsole.WriteLine(p.GetScore());", out="8",
  right="<", wrong=[">", ">=", "!="],
  hint="The setter must leave the method at once when the value is below zero.",
  why="With < the value -5 is refused and 8 is accepted, so the score is 8. The other operators refuse the wrong values.")
Q("R4-32", "Fill in the blank with the call that reads the private score through its getter.",
  code="class Player {\n    private int score = 10;\n    public int GetScore() { return score; }\n}\n\n// in main:\nvar p = new Player();\nConsole.WriteLine(p.___);", out="10",
  right="GetScore()", wrong=["GetScore", "score", "getScore()"],
  hint="A method is called with round brackets, and C# is case-sensitive.",
  why="p.GetScore() calls the method and returns 10. The field score is private, and GetScore without brackets is not a value.")
Q("R4-33", "Which line makes the class List available to the program?",
  right="using System.Collections.Generic;", wrong=["using System.Collection.Generic;", "using System.Generic.Collections;", "import System.Collections.Generic;"],
  hint="The namespace has a plural name, and C# uses the keyword using.",
  why="List<T> is in the namespace System.Collections.Generic, and a namespace is made available with a using line.",
  verify={"mode": "template", "template": "{choice}\n\nvar x = new List<int>();\nConsole.WriteLine(x.Count);", "expected": "0"})
Q("R4-34", "Which design stores the items of an inventory best?",
  right="A list field in the class, such as private List<string> items", wrong=["Separate fields, such as item1, item2 and item3", "One string field with all the items joined by commas", "An int field that only counts the items"],
  hint="The number of items changes while the game runs.",
  why="A list can grow and shrink and can be searched. Separate fields or one long text would make the code long and fragile.")
Q("R4-35", "Every Basket object must have its own list of items. Where should the list be created?",
  right="In a field that is not static, or in the constructor", wrong=["In a static field of the class", "In a local variable of Main", "In each method that adds an item"],
  hint="A static field belongs to the class, not to one object.",
  why="A field that is not static exists once for every object, so each Basket gets its own list. A static list would be shared by all baskets.")
Q("R4-36", "Which is the best way to count how many objects of a class have been created?",
  right="A static field that the constructor increases", wrong=["An instance field that the constructor sets to 1", "A local variable inside the constructor", "A new object for each count"],
  hint="The counter must be shared by all the objects.",
  why="A static field exists once for the whole class. Each time the constructor runs, it raises the same counter.")
Q("R4-37", "What does this code print?", code="class Account {\n    private int balance = 100;\n}\n\n// in main:\nvar acc = new Account();\nConsole.WriteLine(acc.balance);",
  right="A compile error", wrong=["100", "0", "null"],
  hint="The field is private, and Main is outside the class.",
  why="Code outside the class may not use a private field, so the compiler reports an error and the program does not run.")
Q("R4-38", "What does this code print?",
  code="class Player {\n    private int score = 0;\n    public void SetScore(int value) { score = Math.Max(0, value); }\n    public int GetScore() { return score; }\n}\n\n// in main:\nvar p = new Player();\np.SetScore(7);\np.SetScore(-3);\nConsole.WriteLine(p.GetScore());",
  right="0", wrong=["-3", "7", "4"],
  hint="Math.Max(0, value) never gives a number below zero.",
  why="The second call tries to store -3, but Math.Max(0, -3) is 0, so the last stored value is 0.")
Q("R4-39", "This code prints -500, but a balance must never be negative. What is the error?",
  code="class Account {\n    public int balance = 100;\n}\n\n// in main:\nvar acc = new Account();\nacc.balance = -500;\nConsole.WriteLine(acc.balance);",
  right="The field is public, so any code can set it to an invalid value", wrong=["WriteLine cannot show a negative number", "The constructor must be called twice", "balance must be a string"],
  verify={"mode": "stdout", "expected": "-500"},
  hint="Ask who is allowed to change the field.",
  why="Anyone can assign to a public field. The field should be private, with a method or a property that refuses an invalid balance.")
Q("R4-40", "This code prints -4, but an age can never be negative. What is the error?",
  code="class Player {\n    private int age = 20;\n    public void SetAge(int value) { age = value; }\n    public int GetAge() { return age; }\n}\n\n// in main:\nvar p = new Player();\np.SetAge(-4);\nConsole.WriteLine(p.GetAge());",
  right="The setter does not check its argument before it stores it", wrong=["The field must be public", "The setter must be called before the constructor", "The field must be a string"],
  verify={"mode": "stdout", "expected": "-4"},
  hint="Look at what the setter does with the value that it receives.",
  why="The setter stores every value without a check. It should refuse a negative age, for example with an if statement.")
