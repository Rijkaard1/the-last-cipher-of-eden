from authoring import Q, OL

# ---- structs and impl blocks -----------------------------------------------------------------------------------------------
Q("R4-01", "What is the difference between a struct and a value of that struct?",
  right="The struct is the plan, and a value is one thing made from the plan",
  wrong=["The struct is one thing made from the plan, and a value is the plan", "A struct is a function, and a value is a variable", "There is no difference, because both words mean the same"],
  hint="Think of a plan for a house and the houses that are built from it.",
  why="A struct definition describes the fields of its values. Each value is one thing that is created from the definition.")
Q("R4-02", "What does an associated function such as new() usually do in an impl block?",
  right="It creates and returns a new value of the struct with its fields set",
  wrong=["It deletes the struct", "It runs automatically every time that any method is called", "It declares a new trait"],
  hint="Rust has no constructors. By convention one function is used to make the first values.",
  why="new() is only a convention: an ordinary function in the impl block that builds a struct value and returns it.")
Q("R4-03", "What does self refer to inside a method of an impl block?",
  right="The value on which the method was called", wrong=["The struct definition itself", "The module of the program", "The last function that ran"],
  hint="A struct can have many values. Which one is the method working on?",
  why="self is the value that received the call, so self.name is the name of that value and no other.")
Q("R4-04", "Fill in the blank with the name that creates a new Dog value.", code='struct Dog {\n    name: String,\n}\n\n// in main:\nlet pet = ___ { name: String::from("Rex") };\nprintln!("{}", pet.name);', out="Rex",
  right="Dog", wrong=["new Dog", "Dog.new", "dog"],
  hint="A value is created by writing the name of the struct, followed by the fields in braces.",
  why="Dog { name: ... } builds a new value. Rust has no new keyword, and the name is case-sensitive.")
Q("R4-05", "Fill in the blank with the field that receives the name in the associated function.",
  code='struct Player {\n    name: String,\n}\nimpl Player {\n    fn new(name: &str) -> Player {\n        Player { ___: name.to_string() }\n    }\n}\n\n// in main:\nlet p = Player::new("Mia");\nprintln!("{}", p.name);', out="Mia",
  right="name", wrong=["Name", "title", "self.name"],
  hint="The text before the colon must be the name of a field of the struct.",
  why="The struct literal gives each field a value: the field name receives the converted parameter. A field that does not exist is an error.")
Q("R4-06", "Fill in the blank with the symbol that calls a method on a value.",
  code='struct Dog;\nimpl Dog {\n    fn bark(&self) -> &str {\n        "Woof"\n    }\n}\n\n// in main:\nlet d = Dog;\nprintln!("{}", d___bark());', out="Woof",
  right=".", wrong=["->", "::", ","],
  hint="The same symbol is used to read a field of a value.",
  why="Rust uses a dot after the value: d.bark(). The double colon is used for associated functions such as Dog::new().")
Q("R4-07", "Which design models a player who has a name, a score and a level?",
  right="A struct Player with the fields name, score and level", wrong=["Three separate structs called Name, Score and Level", "A function Player that only prints the name, the score and the level", "One variable that stores all three values as a single number"],
  hint="The three values belong together and describe one thing.",
  why="One struct with three fields keeps the data of one player together, and each Player value has its own fields.")
Q("R4-09", "What does this code print?",
  code="struct Counter { value: i32 }\nimpl Counter {\n    fn add(&mut self) { self.value += 1; }\n}\n\n// in main:\nlet mut c = Counter { value: 0 };\nc.add();\nc.add();\nprintln!(\"{}\", c.value);",
  right="2", wrong=["0", "1", "3"],
  hint="The method is called twice. What does each call do to the field?",
  why="The field starts at 0, and each call to add() raises it by 1, so it is 2 after two calls.")
Q("R4-10", "What does this code print?",
  code='struct Crate {\n    size: i32,\n}\n\n// in main:\nlet mut a = Crate { size: 1 };\nlet b = Crate { size: 1 };\na.size = 5;\nprintln!("{} {}", a.size, b.size);',
  right="5 1", wrong=["5 5", "1 1", "1 5"],
  hint="Each value has its own fields.",
  why="a and b are two separate values. Changing the field of a does not change the field of b.")
Q("R4-11", "This code does not compile. What is the error?",
  code='struct Dog {\n    name: String,\n}\nimpl Dog {\n    fn speak(&self) {\n        println!("{} says woof", name);\n    }\n}',
  right="The method uses name instead of self.name", wrong=["speak must be a function outside the impl block", "The struct must return the name", "println! cannot be used inside a method"],
  hint="Where does the method find the field?",
  why="A field is not a variable of the method. Inside speak() the field must be written self.name, otherwise the compiler cannot find the name.")
Q("R4-12", "This code does not compile. What is the error?",
  code='struct Cat;\nimpl Cat {\n    fn meow(&self) {\n        println!("Meow");\n    }\n}\n\n// in main:\nCat::meow();',
  right="meow needs a value for self, but it is called on the type", wrong=["The struct Cat has no name", "meow must be called with two arguments", "println! needs the keyword self"],
  hint="Which value would self be in this call?",
  why="meow(&self) is a method, so it needs a value. The call must be Cat.meow().")
OL("R4-13", "Put the lines in the right order so that the program prints Rook.",
   ["struct Hero {", "    name: String,", "}", 'let h = Hero { name: String::from("Rook") };', 'println!("{}", h.name);'], out="Rook",
   hint="The struct must be written before a value is created from it, and its closing brace comes before the statements that use it.",
   why="The struct with its field comes first. Then a value is created, and its field is printed last.")
OL("R4-14", "Put the lines in the right order so that the program prints true.",
   ["struct Lamp {", "    on: bool,", "}", "let mut lamp = Lamp { on: false };", "lamp.on = true;", 'println!("{}", lamp.on);'], out="true",
   hint="The value is created first, then changed, and its field is printed after the change.",
   why="The value lamp is created, its field is changed to true, and println! shows the new value.")

# ---- traits ----------------------------------------------------------------------------------------------------------------
Q("R4-15", "Rust has no class inheritance. Which feature lets different types share behaviour?",
  right="A trait that the types implement", wrong=["A struct that extends another struct", "A macro that copies the fields", "A module that is made public"],
  hint="One feature describes a set of methods that a type promises to provide.",
  why="A trait lists methods, and each type that implements the trait provides them. This is how Rust shares behaviour between types.")
Q("R4-16", "The struct Dog implements the trait Animal. Which one is the trait?",
  right="Animal", wrong=["Dog", "Both of them", "Neither of them"],
  hint="The trait is the one that is implemented, not the one that implements.",
  why="Animal is the trait, the description of the behaviour. Dog is the struct that provides it.")
Q("R4-17", "What does the declaration trait Pet: Animal mean?",
  right="A type that implements Pet must also implement Animal", wrong=["Pet is a struct that contains an Animal", "Animal is deleted when Pet is used", "Pet makes every field of Animal private"],
  hint="The part after the colon names a trait that is required first.",
  why="Animal is a supertrait of Pet. Every type that implements Pet has to implement Animal as well, which is the nearest thing to a parent class.")
Q("R4-18", "Which statement describes a has-a relationship (composition)?",
  right="A struct Car with a field of the type Engine", wrong=["A struct Car that extends Vehicle", "A trait Vehicle that Car implements", "A module Car inside the module Vehicle"],
  hint="Composition means that one struct contains another one as a part.",
  why="A field of the type Engine means that a Car has an Engine as a part. The other statements describe sharing behaviour or grouping code.")
Q("R4-19", "Fill in the blank with the keyword that makes Dog provide the behaviour of the trait Animal.",
  code='trait Animal {\n    fn sound(&self) -> String;\n}\nstruct Dog;\n\n___ Animal for Dog {\n    fn sound(&self) -> String { String::from("Woof") }\n}\n\n// in main:\nprintln!("{}", Dog.sound());', out="Woof",
  right="impl", wrong=["extends", "implements", "inherits"],
  hint="The same keyword begins every block of methods in Rust.",
  why="impl Trait for Type provides the methods of the trait for the type. The words extends, implements and inherits are not Rust keywords.")
Q("R4-20", "Fill in the blank with the call that creates the Animal that is part of the Dog.",
  code='struct Animal { name: String }\nimpl Animal {\n    fn new(name: &str) -> Animal { Animal { name: name.to_string() } }\n}\nstruct Dog { base: Animal }\n\n// in main:\nlet d = Dog { base: ___("Rex") };\nprintln!("{}", d.base.name);', out="Rex",
  right="Animal::new", wrong=["Animal.new", "new Animal", "super"],
  hint="An associated function is called with the name of the type and a double colon.",
  why="Animal::new(\"Rex\") calls the associated function and gives the Animal that the Dog contains. Rust has no super keyword for values.")
Q("R4-21", "Which method, written inside impl Animal for Dog, provides what the trait requires?",
  code='trait Animal {\n    fn sound(&self) -> String;\n}\nstruct Dog;\n\nimpl Animal for Dog {\n    ...\n}\n\n// in main:\nprintln!("{}", Dog.sound());',
  right='fn sound(&self) -> String { String::from("Woof") }', wrong=['fn sounds(&self) -> String { String::from("Woof") }', 'fn sound() -> String { String::from("Woof") }', 'fn sound(&self) -> &str { "Woof" }'],
  hint="The method must have the same name, the same parameters and the same return type as in the trait.",
  why="The compiler checks that the method matches the trait exactly. A different name, a missing &self or another return type is refused.",
  verify={"mode": "template", "template": 'trait Animal {\n    fn sound(&self) -> String;\n}\nstruct Dog;\n\nimpl Animal for Dog {\n    {choice}\n}\n\n// in main:\nprintln!("{}", Dog.sound());', "expected": "Woof"})
Q("R4-22", "What does this code print?", code='trait Animal {\n    fn sound(&self) -> String {\n        String::from("...")\n    }\n}\nstruct Dog;\nimpl Animal for Dog {}\n\n// in main:\nprintln!("{}", Dog.sound());',
  right="...", wrong=["Dog", "Woof", "Nothing"],
  hint="Dog does not provide sound itself. Where does Rust look next?",
  why="The trait has a default method. Dog does not replace it, so the default runs and returns three dots.")
Q("R4-23", "What does this code print?",
  code='trait Animal {\n    fn sound(&self) -> String { String::from("...") }\n}\nstruct Dog;\nstruct Fish;\nimpl Animal for Dog {\n    fn sound(&self) -> String { String::from("Woof") }\n}\nimpl Animal for Fish {}\n\n// in main:\nprintln!("{} {}", Dog.sound(), Fish.sound());',
  right="Woof ...", wrong=["... Woof", "Woof Woof", "... ..."],
  hint="Each type uses the version of the method that it provides itself, or else the default.",
  why="Dog replaces the default method, so it returns Woof. Fish keeps the default and returns the dots.")
Q("R4-24", "What does this code print?",
  code='trait Animal {\n    fn sound(&self) -> String;\n}\nstruct Dog;\nstruct Cat;\nimpl Animal for Dog { fn sound(&self) -> String { String::from("Woof") } }\nimpl Animal for Cat { fn sound(&self) -> String { String::from("Meow") } }\n// in main:\nlet pets: Vec<Box<dyn Animal>> = vec![Box::new(Dog), Box::new(Cat)];\nfor pet in &pets {\n    println!("{}", pet.sound());\n}',
  right="Woof Meow", wrong=["Meow Woof", "Woof Woof", "Dog Cat"],
  hint="Each value in the vector answers with the method of its own type.",
  why="The same call pet.sound() gives a different result for each type. This is called polymorphism, here with trait objects.")
Q("R4-25", "This code should print Woof, but it prints three dots. What is the error?",
  code='trait Animal {\n    fn sound(&self) -> String { String::from("...") }\n}\nstruct Dog;\nimpl Dog {\n    fn sounds(&self) -> String { String::from("Woof") }\n}\nimpl Animal for Dog {}\n\n// in main:\nprintln!("{}", Dog.sound());',
  right="The method in the impl block of Dog has a different name, so the trait method keeps its default", wrong=["Dog must not be a struct", "A trait cannot have a default method", "println! must be written inside the impl block"],
  verify={"mode": "stdout", "expected": "..."},
  hint="Compare the names of the two methods letter by letter.",
  why="The struct defines sounds, not sound. The call Dog.sound() therefore finds the default method of the trait.")
Q("R4-26", "This code does not compile. What is the error?",
  code="struct Animal {\n    name: String,\n}\nstruct Dog {\n    base: Animal,\n}\n\n// in main:\nlet d = Dog {};",
  right="The field base is not given a value, so the Dog cannot be created", wrong=["Dog must not have a field", "name must be a static field", "Animal must be written after Dog"],
  hint="Who stores the Animal inside the Dog?",
  why="Every field of a struct must get a value when the value is created. Without base: Animal { ... } the compiler reports a missing field.")

# ---- privacy ---------------------------------------------------------------------------------------------------------------
Q("R4-27", "What does encapsulation mean?",
  right="Keeping the data of a value inside it and controlling how it is used",
  wrong=["Copying the data of a value into every other value", "Making every field of a struct public", "Deleting a value after its last method call"],
  hint="Think of a capsule that closes something in.",
  why="Encapsulation hides the details of a type and lets other code use it only through the functions that the module makes public.")
Q("R4-28", "What is the default visibility of an item or a field in Rust?",
  right="Private to the module where it is defined", wrong=["Public to the whole program", "Private to the struct only", "Protected for the types that implement the trait"],
  hint="A word has to be added to make something public.",
  why="Everything is private to its module unless it is marked pub. Code outside the module cannot use a private field.")
Q("R4-29", "Why does a type offer a getter method instead of a public field?",
  right="The type can check or control how the value is read and changed", wrong=["A getter makes the program run faster", "A public field cannot store numbers", "A getter is the only way to create a field"],
  hint="Ask who controls the value when a field is public.",
  why="With a method the type stays in control of its data. It can add checks later without changing the code that uses it.")
Q("R4-30", "Fill in the blank with the keyword that makes the field visible outside the module.",
  code='mod bank {\n    pub struct Account {\n        ___ balance: i32,\n    }\n}\n\n// in main:\nlet a = bank::Account { balance: 100 };\nprintln!("{}", a.balance);', out="100",
  right="pub", wrong=["public", "open", "export"],
  hint="The keyword is the short form of the word public.",
  why="pub makes a field visible outside its module. Rust has no public, open or export keyword for this.")
Q("R4-31", "Fill in the blank so that the setter refuses a negative value.",
  code="struct Player { score: i32 }\nimpl Player {\n    fn set_score(&mut self, value: i32) { if value ___ 0 { return; } self.score = value; }\n}\n\n// in main:\nlet mut p = Player { score: 0 };\np.set_score(-5);\np.set_score(8);\nprintln!(\"{}\", p.score);", out="8",
  right="<", wrong=[">", ">=", "!="],
  hint="The setter must leave the method at once when the value is below zero.",
  why="With < the value -5 is refused and 8 is accepted, so the score is 8. The other operators refuse the wrong values.")
Q("R4-32", "Fill in the blank with the call that reads the private score through its getter.",
  code="mod game {\n    pub struct Player { score: i32 }\n    impl Player {\n        pub fn new() -> Player { Player { score: 10 } }\n        pub fn get_score(&self) -> i32 { self.score }\n    }\n}\n\n// in main:\nlet p = game::Player::new();\nprintln!(\"{}\", p.___);", out="10",
  right="get_score()", wrong=["get_score", "score", "getScore()"],
  hint="A method is called with round brackets, and Rust is case-sensitive.",
  why="p.get_score() calls the method and returns 10. The field score is private to the module, and get_score without brackets is not a value.")
Q("R4-33", "Which attribute lets a struct be printed with {:?}?",
  right="#[derive(Debug)]", wrong=["#[derive(Print)]", "#[debug]", "#[print(Debug)]"],
  hint="The attribute asks the compiler to write the code for a standard trait.",
  why="#[derive(Debug)] makes the compiler implement the trait Debug, which {:?} needs.",
  verify={"mode": "template", "template": '{choice}\nstruct P { x: i32 }\n\n// in main:\nprintln!("{:?}", P { x: 1 });', "expected": "P { x: 1 }"})
Q("R4-34", "Which design stores the items of an inventory best?",
  right="A struct with a field of the type Vec<String>", wrong=["Separate fields, such as item1, item2 and item3", "One String field with all the items joined by commas", "A field that only counts the items"],
  hint="The number of items changes while the game runs.",
  why="A Vec can grow and shrink and can be searched. Separate fields or one long text would make the code long and fragile.")
Q("R4-35", "Every Basket value must have its own list of items. Where should the list be created?",
  right="In the function new(), as a field of the struct", wrong=["In a static variable", "In the function main only", "In each method that adds an item"],
  hint="A static variable exists once for the whole program.",
  why="new() runs once for each Basket and gives it a new Vec, so every basket has its own list. A static list would be shared by all baskets.")
Q("R4-36", "Which is the best way to count how many values of a struct have been created?",
  right="A static AtomicUsize that new() increases", wrong=["A field of the struct that new() sets to 1", "A local variable inside new()", "A new struct for each count"],
  hint="The counter must be shared by all the values, and it must be safe to change.",
  why="A static exists once for the whole program, and an atomic number can be changed safely. Each call of new() raises the same counter.")
Q("R4-37", "What does this code print?",
  code="mod bank {\n    pub struct Account {\n        balance: i32,\n    }\n    pub fn open() -> Account {\n        Account { balance: 100 }\n    }\n}\n\n// in main:\nlet acc = bank::open();\nprintln!(\"{}\", acc.balance);",
  right="A compile error", wrong=["100", "0", "None"],
  hint="The field is private to the module bank, and main is outside it.",
  why="Code outside the module may not use a private field, so the compiler reports an error and the program does not run.")
Q("R4-38", "What does this code print?",
  code="struct Player { score: i32 }\nimpl Player {\n    fn set_score(&mut self, value: i32) { self.score = value.max(0); }\n}\n\n// in main:\nlet mut p = Player { score: 0 };\np.set_score(7);\np.set_score(-3);\nprintln!(\"{}\", p.score);",
  right="0", wrong=["-3", "7", "4"],
  hint="value.max(0) never gives a number below zero.",
  why="The second call tries to store -3, but (-3).max(0) is 0, so the last stored value is 0.")
Q("R4-39", "This code prints -500, but a balance must never be negative. What is the error?",
  code="mod bank {\n    pub struct Account {\n        pub balance: i32,\n    }\n}\n\n// in main:\nlet mut acc = bank::Account { balance: 100 };\nacc.balance = -500;\nprintln!(\"{}\", acc.balance);",
  right="The field is public, so any code can set it to an invalid value", wrong=["println! cannot show a negative number", "The struct must be created twice", "balance must be a String"],
  verify={"mode": "stdout", "expected": "-500"},
  hint="Ask who is allowed to change the field.",
  why="Anyone can assign to a public field. The field should be private, with a method that refuses an invalid balance.")
Q("R4-40", "This code prints -4, but an age can never be negative. What is the error?",
  code="struct Player { age: i32 }\nimpl Player {\n    fn set_age(&mut self, value: i32) { self.age = value; }\n}\n\n// in main:\nlet mut p = Player { age: 20 };\np.set_age(-4);\nprintln!(\"{}\", p.age);",
  right="The setter does not check its argument before it stores it", wrong=["The field must be public", "The setter must be called before the struct is created", "The field must be a String"],
  verify={"mode": "stdout", "expected": "-4"},
  hint="Look at what the setter does with the value that it receives.",
  why="The setter stores every value without a check. It should refuse a negative age, for example with an if statement.")
