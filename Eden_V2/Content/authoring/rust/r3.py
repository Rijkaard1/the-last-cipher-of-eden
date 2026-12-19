from authoring import Q, OL

# ---- functions -------------------------------------------------------------------------------------------------------------
Q("R3-04", "Fill in the blank with the keyword that gives a value back from the function.", code='fn twice(n: i32) -> i32 {\n    ___ n * 2;\n}\n\n// in main:\nprintln!("{}", twice(4));', out="8",
  right="return", wrong=["print", "export", "yield"],
  hint="The value must go back to the line that called the function.",
  why="return sends the value back to the caller, so println!(\"{}\", twice(4)) shows 8.")
Q("R3-05", "Fill in the blank with the parameter list of a function that adds two numbers.", code='fn add(___) -> i32 {\n    a + b\n}\n\n// in main:\nprintln!("{}", add(2, 3));', out="5",
  right="a: i32, b: i32", wrong=["a, b", "i32 a, i32 b", "a: i32; b: i32"],
  hint="Rust writes the name first, then a colon and the type of every parameter.",
  why="Each parameter has a name, a colon and a type: a: i32, b: i32. The parameters are separated by a comma.")
Q("R3-09", "What does this code print?", code='fn greet(name: Option<&str>) -> String {\n    format!("Hello, {}", name.unwrap_or("Eden"))\n}\n\n// in main:\nprintln!("{} / {}", greet(None), greet(Some("Mia")));',
  right="Hello, Eden / Hello, Mia", wrong=["Hello, Eden / Hello, Eden", "Hello, Mia / Hello, Mia", "An error"],
  hint="Rust has no default parameter. Here None means that no name was given, and unwrap_or supplies the default.",
  why="greet(None) uses the default Eden. greet(Some(\"Mia\")) uses the given name.")
Q("R3-10", "What does this code print?", code='fn add(total: i32) -> i32 {\n    let total = total + 5;\n    total\n}\n\n// in main:\nlet total = 100;\nprintln!("{} {}", add(20), total);',
  right="25 100", wrong=["25 105", "105 105", "20 100"],
  hint="A new let with the same name hides the old variable inside the function only.",
  why="Inside add the parameter 20 is hidden by a new total of 25. The variable total of the caller is not changed and stays 100.")
Q("R3-12", "This code does not compile. What is the error?", code='fn area(width: i32, height: i32) -> i32 {\n    width * height\n}\n\n// in main:\nprintln!("{}", area(5));',
  right="The function needs two arguments, but it is called with one", wrong=["The function must be defined after the call", "A function cannot return a product", "area must be written with a capital letter"],
  hint="Compare the number of parameters with the number of values in the call.",
  why="area has two parameters, so the call needs two arguments. The compiler reports that the function takes 2 arguments but 1 was supplied.")

# ---- strings ---------------------------------------------------------------------------------------------------------------
Q("R3-13", "What does this code print?", code='println!("{}", "Eden".len());',
  right="4", wrong=["3", "5", "Eden"], verify={"mode": "stdout"},
  hint="len() counts something in the text. Count the letters of the word.",
  why="len() gives the length of the text in bytes. Eden has four letters, and each is one byte.")
Q("R3-14", "What does this code print?", code='println!("{}", "eden".to_uppercase());',
  right="EDEN", wrong=["Eden", "eden", "EDEn"], verify={"mode": "stdout"},
  hint="The method name says what happens to the letters.",
  why="to_uppercase() returns a new String with every letter in capitals: EDEN.")
Q("R3-15", "Fill in the blank with the position of the first character of the text.", code='let word = "Eden";\nprintln!("{}", word.chars().nth(___).unwrap());', out="E",
  right="0", wrong=["1", "3", "4"],
  hint="Counting in Rust starts at zero.",
  why="The first character has the position 0. The position 4 does not exist, and unwrap() would stop the program.")
Q("R3-16", "Fill in the blank with the method that removes the spaces at the start and the end of a text.", code='let name = "  Mia  ";\nprintln!("{}!", name.___());', out="Mia!",
  right="trim", wrong=["strip", "cut", "clean"],
  hint="Python uses another name, but Rust uses the word that means to tidy the edges.",
  why="trim() removes spaces from both ends of a text, so the program prints Mia!.")
Q("R3-17", "Fill in the blank with the method that replaces a word in the text.", code='let text = "I like cats";\nprintln!("{}", text.___("cats", "dogs"));', out="I like dogs",
  right="replace", wrong=["change", "swap", "substitute"],
  hint="The method takes the old word first and the new word second.",
  why='replace("cats", "dogs") returns a new String in which cats is changed to dogs.')
Q("R3-21", "This code does not compile. What is the error?", code="let mut word = String::from(\"cat\");\nword[0] = 'b';\nprintln!(\"{}\", word);",
  right="A String cannot be changed by assigning to one of its characters", wrong=["The index 0 does not exist in a text", "The new value must be a number", "The variable word must be created with a Vec"],
  hint="Rust does not let a program use a number as an index into a String.",
  why="A String is stored as UTF-8 bytes, so it cannot be indexed by a number. To get bat, build a new text, for example with replace_range or format!.")
Q("R3-22", "This code compiles, but it crashes when it runs. What is the error?", code='let word = "Eden";\nlet c = word.chars().nth(4).unwrap();\nprintln!("{}", c);',
  right="The text has the positions 0 to 3, so nth(4) gives nothing and unwrap fails", wrong=["nth must be written with a capital N", "The position must be a String", "unwrap works only with a negative number"],
  hint="Count the characters and remember that the first position is 0.",
  why="Eden has four characters at the positions 0, 1, 2 and 3. nth(4) returns None, and unwrap() on None stops the program with a panic.")

# ---- collections -----------------------------------------------------------------------------------------------------------
Q("R3-26", "Fill in the blank with the method that adds an item at the end of the vector.", code='let mut scores = vec![10, 20];\nscores.___(30);\nprintln!("{:?}", scores);', out="[10, 20, 30]",
  right="push", wrong=["add", "append", "insert"],
  hint="The method name is a short English verb that means to put something onto the end.",
  why="push() adds one item at the end of a Vec. append() takes another vector, and insert() needs a position as well.")

# ---- put the lines in order ------------------------------------------------------------------------------------------------
OL("R3-33", "Put the lines in the right order so that the program prints Strong.",
   ["let level = 7;", "if level > 5 {", '    println!("Strong");', "}"], out="Strong",
   hint="A variable must exist before a condition can use it, and the closing brace ends the if block.",
   why="The variable level is created first, then the if statement tests it, and the print line belongs inside the braces.")
OL("R3-34", "Put the lines in the right order so that the program prints Hello.",
   ["fn greet() -> String {", '    String::from("Hello")', "}", 'println!("{}", greet());'], out="Hello",
   hint="A function is written first, with its closing brace, and then it is called.",
   why="The function is defined first, with its body inside the braces. The call that prints its result comes last.")
OL("R3-35", "Put the lines in the right order so that the program prints [0, 1].",
   ["let mut items = Vec::new();", "for n in 0..2 {", "    items.push(n);", "}", 'println!("{:?}", items);'], out="[0, 1]",
   hint="The vector must exist before the loop adds items to it, and it is printed after the loop.",
   why="The empty vector is created first, the loop fills it, and print comes after the loop so that it shows the finished vector.")
OL("R3-36", "Put the lines in the right order so that the program prints Hello, Eden.",
   ['let name = "Eden";', 'let greeting = format!("Hello, {}", name);', 'println!("{}", greeting);'], out="Hello, Eden",
   hint="Each line uses a name that an earlier line created.",
   why="name is created first, greeting is built from it, and the greeting is printed last.")
OL("R3-37", "Put the lines in the right order so that the program prints 7.",
   ["let mut total = 0;", "for n in [3, 4] {", "    total += n;", "}", 'println!("{}", total);'], out="7",
   hint="The total starts before the loop, and it is printed after the loop.",
   why="total is set to 0 once, the loop adds each number, and print shows the final sum after the loop.")
OL("R3-38", "Put the lines in the right order so that the program prints 10.",
   ["fn twice(n: i32) -> i32 {", "    n * 2", "}", "let result = twice(5);", 'println!("{}", result);'], out="10",
   hint="The function is defined, then called, and then its result is printed.",
   why="The definition comes first, the call stores 10 in result, and println! shows it.")
OL("R3-39", "Put the lines in the right order so that the program prints 2.",
   ["let mut numbers = vec![5, 2, 9];", "numbers.sort();", 'println!("{}", numbers[0]);'], out="2",
   hint="The vector must be sorted before its first item is read.",
   why="After sort() the vector is [2, 5, 9], so the first item numbers[0] is 2.")
OL("R3-40", "Put the lines in the right order so that the program prints 3.",
   ["let mut count = 0;", "while count < 3 {", "    count += 1;", "}", 'println!("{}", count);'], out="3",
   hint="The counter starts before the loop, changes inside it, and is printed after it.",
   why="count starts at 0, the loop raises it to 3, and println! shows the final value after the loop ends.")
