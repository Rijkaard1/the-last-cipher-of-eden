from authoring import Q, OL

ANIMAL = "class Animal:\n    def sound(self):\n        return '...'\n"

# ---- classes ---------------------------------------------------------------------------------------------------------------
Q("R4-01", "What is the difference between a class and an object?",
  right="A class is the plan, and an object is one thing made from the plan",
  wrong=["A class is one thing made from the plan, and an object is the plan", "A class is a function, and an object is a variable", "There is no difference, because both words mean the same"],
  hint="Think of a plan for a house and the houses that are built from it.",
  why="A class describes what its objects have and can do. Each object is one thing that is created from the class.")
Q("R4-02", "What does the constructor __init__ do?",
  right="It runs when an object is created and sets up its fields",
  wrong=["It runs when an object is deleted", "It runs every time that any method is called", "It creates the class itself"],
  hint="Ask when the first values of an object must be set.",
  why="Python calls __init__ automatically each time a new object is created, so it is the place to set the first values of the fields.")
Q("R4-03", "What does self refer to inside a method?",
  right="The object on which the method was called",
  wrong=["The class itself", "The parent class", "The last method that ran"],
  hint="A class can have many objects. Which one is the method working on?",
  why="self is the object that received the call, so self.name is the name of that object and no other.")
Q("R4-04", "Fill in the blank to create a new Dog object. Python needs no special keyword.", code="class Dog:\n    pass\n\npet = ___()\nprint(type(pet).__name__)", out="Dog",
  right="Dog", wrong=["dog", "new Dog", "Class"],
  hint="An object is created by calling the class by its name, like a function.",
  why="Dog() calls the class and returns a new object. The name is case-sensitive, and Python has no new keyword.")
Q("R4-05", "Fill in the blank so that the constructor stores the name in a field of the object.",
  code='class Player:\n    def __init__(self, name):\n        ___ = name\n\np = Player("Mia")\nprint(p.name)', out="Mia",
  right="self.name", wrong=["name", "this.name", "p.name"],
  hint="The field belongs to the object that is being created.",
  why="self.name = name stores the value in a field of the new object. A plain name would be a local variable that disappears after the constructor.")
Q("R4-06", "Fill in the blank with the symbol that calls a method on an object.", code='class Dog:\n    def bark(self):\n        return "Woof"\n\nd = Dog()\nprint(d___bark())', out="Woof",
  right=".", wrong=["->", "::", ","],
  hint="The same symbol is used to read a field of an object.",
  why="Python uses a dot after the object: d.bark(). The arrow and the double colon belong to other languages.")
Q("R4-07", "Which design models a player who has a name, a score and a level?",
  right="A class Player whose constructor sets self.name, self.score and self.level",
  wrong=["Three separate classes called Name, Score and Level", "A function Player that only prints the name, the score and the level", "One variable that stores all three values as a single number"],
  hint="The three values belong together and describe one thing.",
  why="One class with three fields keeps the data of one player together, and each Player object has its own values.")
Q("R4-08", "What does this code print?",
  code="class Hero:\n    def __init__(self, name, hp):\n        self.name = name\n        self.hp = hp\n\n    def show(self):\n        print(self.name, self.hp)\n\nHero(\"Rook\", 30).show()",
  right="Rook 30", wrong=["name hp", "Hero 30", "Rook"],
  hint="The constructor stores the two values, and show() prints both fields.",
  why='The object is created with the name Rook and 30 hit points, and show() prints the two fields: Rook 30.')
Q("R4-09", "What does this code print?",
  code="class Counter:\n    def __init__(self):\n        self.value = 0\n\n    def add(self):\n        self.value += 1\n\nc = Counter()\nc.add()\nc.add()\nprint(c.value)",
  right="2", wrong=["0", "1", "3"],
  hint="The method is called twice. What does each call do to the field?",
  why="The field starts at 0, and each call to add() raises it by 1, so it is 2 after two calls.")
Q("R4-10", "What does this code print?", code="class Box:\n    def __init__(self):\n        self.size = 1\n\na = Box()\nb = Box()\na.size = 5\nprint(a.size, b.size)",
  right="5 1", wrong=["5 5", "1 1", "1 5"],
  hint="Each object has its own fields.",
  why="a and b are two separate objects. Changing the field of a does not change the field of b.")
Q("R4-11", "This code crashes. What is the error?",
  code='class Dog:\n    def __init__(self, name):\n        self.name = name\n\n    def speak(self):\n        print(name, "says woof")\n\nDog("Rex").speak()',
  right="The method uses name instead of self.name", wrong=["speak must be a function outside the class", "The constructor must return the name", "print cannot be used inside a method"],
  hint="Where does the method find the value of name?",
  why="name is only a variable of the constructor. Inside speak the field must be read as self.name, otherwise Python raises a NameError.")
Q("R4-12", "This code crashes. What is the error?", code='class Cat:\n    def meow(self):\n        print("Meow")\n\nCat.meow()',
  right="meow is called on the class, but it needs an object", wrong=["The class Cat has no name", "meow must be called with two arguments", "print needs the keyword self"],
  hint="Which object would self be in this call?",
  why="A normal method needs an object for self. The call must be Cat().meow(), which creates an object first.")
OL("R4-13", "Put the lines in the right order so that the program prints Rook.",
   ["class Hero:", "    def __init__(self, name):", "        self.name = name", 'h = Hero("Rook")', "print(h.name)"], out="Rook",
   hint="The class must be defined before an object is created from it, and the constructor belongs inside the class.",
   why="The class and its constructor come first. Then an object is created, and its field is printed last.")
OL("R4-14", "Put the lines in the right order so that the program prints True.",
   ["class Lamp:", "    on = False", "lamp = Lamp()", "lamp.on = True", "print(lamp.on)"], out="True",
   hint="The object is created first, then changed, and its field is printed after the change.",
   why="The object lamp is created, its field is changed to True, and print shows the new value.")

# ---- inheritance -----------------------------------------------------------------------------------------------------------
Q("R4-15", "What does inheritance mean?",
  right="A class takes over the fields and methods of another class", wrong=["A class is copied into a variable", "An object is deleted when its class ends", "A method calls itself"],
  hint="Think of a child who receives something from a parent.",
  why="With inheritance a child class gets the fields and methods of its parent class and can add or change some of them.")
Q("R4-16", "The class Dog inherits from the class Animal. Which class is the parent class?",
  right="Animal", wrong=["Dog", "Both of them", "Neither of them"],
  hint="The parent is the class that is inherited from.",
  why="Dog is the child class and Animal is the parent class, also called the base class.")
Q("R4-17", "What is super() used for in a child class?",
  right="To call a method or the constructor of the parent class", wrong=["To create a second child class", "To delete the parent class", "To make a field private"],
  hint="The word means above. Which class is above the child?",
  why="super() gives access to the parent class, for example super().__init__(name) runs the constructor of the parent.")
Q("R4-18", "Which statement describes a has-a relationship?",
  right="A Car has an Engine", wrong=["A Car is a Vehicle", "A Dog is an Animal", "A Square is a Shape"],
  hint="Three of the statements say that one thing is a kind of another thing.",
  why="A car contains an engine as a part, so this is has-a (composition). The other statements are is-a relationships, which inheritance models.")
Q("R4-19", "Fill in the blank so that Dog inherits from Animal.", code='class Animal:\n    def sound(self):\n        return "..."\n\nclass Dog___:\n    pass\n\nprint(Dog().sound())', out="...",
  right="(Animal)", wrong=["[Animal]", "extends Animal", "<Animal>"],
  hint="The parent class is written in brackets after the name of the child.",
  why="Python writes the parent class in round brackets: class Dog(Animal). The word extends belongs to Java and other languages.")
Q("R4-20", "Fill in the blank with the call of the parent constructor.",
  code='class Animal:\n    def __init__(self, name):\n        self.name = name\n\nclass Dog(Animal):\n    def __init__(self, name):\n        ___\n\nprint(Dog("Rex").name)', out="Rex",
  right="super().__init__(name)", wrong=["Animal(name)", "super(name)", "parent.__init__(name)"],
  hint="The call starts with the function that gives access to the parent class.",
  why="super().__init__(name) runs the constructor of Animal for this object, so the field name is set. Animal(name) would only create another object.")
Q("R4-21", "Which line, written inside class Dog(Animal), overrides the method sound of the parent class?",
  code="class Animal:\n    def sound(self):\n        return 'generic'\n\nclass Dog(Animal):\n    ...",
  right="def sound(self): return 'Woof'", wrong=["def sounds(self): return 'Woof'", "def sound(): return 'Woof'", "sound = 'Woof'"],
  hint="To override a method, the child must use the same name and the same parameters.",
  why="The method in the child has the same name and takes self, so Dog().sound() uses it instead of the method of Animal.",
  verify={"mode": "template", "template": "class Animal:\n    def sound(self):\n        return 'generic'\n\nclass Dog(Animal):\n    {choice}\n\nprint(Dog().sound())", "expected": "Woof"})
Q("R4-22", "What does this code print?", code='class Animal:\n    def sound(self):\n        return "..."\n\nclass Dog(Animal):\n    pass\n\nprint(Dog().sound())',
  right="...", wrong=["Dog", "Woof", "Nothing"],
  hint="Dog does not define sound itself. Where does Python look next?",
  why="Dog inherits sound() from Animal, so the method of the parent runs and returns three dots.")
Q("R4-23", "What does this code print?",
  code='class Animal:\n    def sound(self):\n        return "..."\n\nclass Dog(Animal):\n    def sound(self):\n        return "Woof"\n\nprint(Dog().sound(), Animal().sound())',
  right="Woof ...", wrong=["... Woof", "Woof Woof", "... ..."],
  hint="Each object uses the version of the method that belongs to its own class.",
  why="Dog overrides sound(), so a Dog object returns Woof. An Animal object still uses the original method and returns the dots.")
Q("R4-24", "What does this code print?",
  code='class Animal:\n    def sound(self): return "..."\nclass Dog(Animal):\n    def sound(self): return "Woof"\nclass Cat(Animal):\n    def sound(self): return "Meow"\nfor pet in [Dog(), Cat(), Animal()]:\n    print(pet.sound())',
  right="Woof Meow ...", wrong=["... ... ...", "Woof Woof Woof", "Dog Cat Animal"],
  hint="Each object in the list answers with the method of its own class.",
  why="The same call pet.sound() gives a different result for each class. This is called polymorphism.")
Q("R4-25", "This code should print Woof, but it prints three dots. What is the error?",
  code='class Animal:\n    def sound(self): return "..."\nclass Dog(Animal):\n    def sounds(self): return "Woof"\n\nprint(Dog().sound())',
  right="The method in Dog has a different name, so it does not override sound", wrong=["Dog must not inherit from Animal", "return cannot be used in a child class", "print must be written inside the class"],
  verify={"mode": "stdout", "expected": "..."},
  hint="Compare the names of the two methods letter by letter.",
  why="The child defines sounds, not sound. The call Dog().sound() therefore finds the method of the parent.")
Q("R4-26", "This code crashes. What is the error?",
  code='class Animal:\n    def __init__(self, name):\n        self.name = name\n\nclass Dog(Animal):\n    def __init__(self, name):\n        pass\n\nprint(Dog("Rex").name)',
  right="The constructor of Dog does not call the constructor of Animal, so name is never set",
  wrong=["Dog must not have a constructor", "name must be a global variable", "The class Animal must be defined after Dog"],
  hint="Who stores the name in the object?",
  why="Dog replaces the constructor of Animal with its own, which does nothing. Without super().__init__(name) the field name does not exist.")

# ---- encapsulation ---------------------------------------------------------------------------------------------------------
Q("R4-27", "What does encapsulation mean?",
  right="Keeping the data of an object inside the object and controlling how it is used",
  wrong=["Copying the data of an object into every other object", "Making every field of a class public", "Deleting an object after its last method call"],
  hint="Think of a capsule that closes something in.",
  why="Encapsulation hides the details of an object and lets other code use it only through methods that the class offers.")
Q("R4-28", "What does a private field mean?",
  right="It is meant to be used only inside its own class", wrong=["It is stored in a separate file", "It cannot be created in the constructor", "It is shared by all the classes of the program"],
  hint="Private is the opposite of public.",
  why="A private field is part of the inside of a class. Other code should use a method instead of reading or changing it directly.")
Q("R4-29", "Why does a class offer a getter method instead of a public field?",
  right="The class can check or control how the value is read and changed", wrong=["A getter makes the program run faster", "A public field cannot store numbers", "A getter is the only way to create a field"],
  hint="Ask who controls the value when a field is public.",
  why="With a method the class stays in control of its data. It can add checks later without changing the code that uses it.")
Q("R4-30", "Fill in the blank with the prefix that makes the field private. Python then changes the name of the field inside the class.",
  code="class Account:\n    def __init__(self):\n        self.___balance = 100\n\nprint(Account()._Account__balance)", out="100",
  right="__", wrong=["_", "#", "$"],
  hint="Python marks a strongly private field with a double prefix.",
  why="A name that starts with two underscores is stored as _Account__balance, which stops accidental use from outside. A single underscore is only a convention.")
Q("R4-31", "Fill in the blank so that the setter refuses a negative value.",
  code="class Player:\n    def __init__(self):\n        self.score = 0\n    def set_score(self, value):\n        if value ___ 0:\n            return\n        self.score = value\np = Player()\np.set_score(-5)\np.set_score(8)\nprint(p.score)", out="8",
  right="<", wrong=[">", ">=", "!="],
  hint="The setter must leave the method at once when the value is below zero.",
  why="With < the value -5 is refused and 8 is accepted, so the score is 8. The other operators refuse the wrong values.")
Q("R4-32", "Fill in the blank with the call that reads the private score through its getter.",
  code="class Player:\n    def __init__(self):\n        self._score = 10\n\n    def get_score(self):\n        return self._score\n\np = Player()\nprint(p.___)", out="10",
  right="get_score()", wrong=["get_score", "score", "_get_score()"],
  hint="A method is called with round brackets.",
  why="p.get_score() calls the method and returns 10. Without the brackets the program would print the method itself.")
Q("R4-33", "Which line lets a class be declared with the decorator @dataclass?", code="",
  right="from dataclasses import dataclass", wrong=["from classes import dataclass", "import dataclass", "from dataclass import dataclasses"],
  hint="The module name is in the plural, and the decorator is the name that is imported from it.",
  why="The decorator dataclass is defined in the module dataclasses, so it is imported with from dataclasses import dataclass.",
  verify={"mode": "template", "template": "{choice}\n\n@dataclass\nclass P:\n    x: int\n\nprint(P(1))", "expected": "P(x=1)"})
Q("R4-34", "Which design stores the items of an inventory best?",
  right="A list field in the class, such as self.items = []", wrong=["Separate fields, such as self.item1, self.item2 and self.item3", "One text field with all the items joined by commas", "A number field that only counts the items"],
  hint="The number of items changes while the game runs.",
  why="A list can grow and shrink and can be searched. Separate fields or one long text would make the code long and fragile.")
Q("R4-35", "Every Basket object must have its own list of items. Where should the list be created?",
  right="In the constructor: self.items = []", wrong=["In the class body: items = []", "In a global variable before the class", "In each method that adds an item"],
  hint="A list that is created in the class body belongs to the class, not to one object.",
  why="The constructor runs once for each object, so every object gets its own list. A list in the class body would be shared by all objects.")
Q("R4-36", "Which is the best way to count how many objects of a class have been created?",
  right="A class attribute that the constructor increases", wrong=["An instance attribute that the constructor sets to 1", "A local variable inside the constructor", "A new object for each count"],
  hint="The counter must be shared by all the objects.",
  why="A class attribute exists once for the whole class. Each time the constructor runs, it raises the same counter.")
Q("R4-37", "What does this code print?", code="class Account:\n    def __init__(self):\n        self.__balance = 100\n\nacc = Account()\nprint(acc.__balance)",
  right="An error", wrong=["100", "0", "None"],
  hint="Python changes the name of a field that starts with two underscores.",
  why="Inside the class the field is stored as _Account__balance, so acc.__balance does not exist and Python raises an AttributeError.")
Q("R4-38", "What does this code print?",
  code="class Player:\n    def __init__(self):\n        self._score = 0\n    def set_score(self, value):\n        self._score = max(0, value)\n    def get_score(self):\n        return self._score\np = Player()\np.set_score(7)\np.set_score(-3)\nprint(p.get_score())",
  right="0", wrong=["-3", "7", "4"],
  hint="max(0, value) never gives a number below zero.",
  why="The second call tries to store -3, but max(0, -3) is 0, so the last stored value is 0.")
Q("R4-39", "This code prints -500, but a balance must never be negative. What is the error?",
  code="class Account:\n    def __init__(self):\n        self.balance = 100\n\nacc = Account()\nacc.balance = -500\nprint(acc.balance)",
  right="The field is public, so any code can set it to an invalid value", wrong=["print cannot show a negative number", "The constructor must be called twice", "balance must be a text"],
  verify={"mode": "stdout", "expected": "-500"},
  hint="Ask who is allowed to change the field.",
  why="Anyone can assign to a public field. The field should be private, with a method that refuses an invalid balance.")
Q("R4-40", "This code prints -4, but an age can never be negative. What is the error?",
  code="class Player:\n    def __init__(self):\n        self._age = 20\n\n    def set_age(self, value):\n        self._age = value\n\np = Player()\np.set_age(-4)\nprint(p._age)",
  right="The setter does not check its argument before it stores it", wrong=["The field must be public", "The setter must be called before the constructor", "The field must be a text"],
  verify={"mode": "stdout", "expected": "-4"},
  hint="Look at what the setter does with the value that it receives.",
  why="The setter stores every value without a check. It should refuse a negative age, for example with an if statement.")
