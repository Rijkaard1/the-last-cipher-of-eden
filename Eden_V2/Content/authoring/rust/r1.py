from authoring import Q

# ---- variables -------------------------------------------------------------------------------------------------------------
Q("R1-01", "With which kind of character can a variable name NOT begin?",
  right="A digit", wrong=["A letter", "An underscore", "A capital letter"],
  hint="Think of names such as 2fast. Rust does not accept them.",
  why="A variable name may begin with a letter or an underscore, but never with a digit.")
Q("R1-02", "What does the equals sign do in the line let score = 10;?",
  right="It stores the value 10 in score", wrong=["It checks whether score is 10", "It subtracts 10 from score", "It prints score on the screen"],
  hint="Read the line from the right to the left: the value goes into the name.",
  why="A single equals sign is an assignment. It puts the value on its right into the name on its left.")
Q("R1-03", "Which of these is a valid variable name?",
  right="my_score", wrong=["my-score", "my score", "my.score"],
  hint="A Rust name may contain letters, digits and underscores only.",
  why="Only my_score uses allowed characters. A hyphen, a space and a dot are not allowed inside a name.",
  verify={"mode": "template", "template": 'let {choice} = 5;\nprintln!("{}", {choice});', "expected": "5"})
Q("R1-05", "Which name is best for a variable that stores the score of a player?",
  right="player_score", wrong=["player_scor", "plyer_score", "player_scroe"],
  hint="Look for the name without a spelling mistake.",
  why="A good name is clear and spelled correctly. The other names contain a typing mistake, which causes errors later.")
Q("R1-06", "Fill in the blank to give the variable lives the value 10.", code='let lives ___ 10;\nprintln!("{}", lives);', out="10",
  right="=", wrong=["==", "=>", "<-"],
  hint="One symbol puts a value into a name.",
  why="The single equals sign assigns the value. The other symbols compare, or are not valid in Rust.")
Q("R1-07", "Fill in the blank so that the program adds 5 to points.", code='let mut points = 20;\npoints ___ 5;\nprintln!("{}", points);', out="25",
  right="+=", wrong=["=+", "++", "+"],
  hint="The operator must both add and store the result in the same variable.",
  why="points += 5 means points = points + 5. A plain + only calculates the sum and keeps nothing, and Rust has no ++ operator.")

# ---- data types ------------------------------------------------------------------------------------------------------------
Q("R1-11", "Which type does Rust give to a whole number such as 42 when no type is written?",
  right="i32", wrong=["int", "integer", "number"],
  hint="The name has a letter and the size in bits.",
  why="A whole number literal has the type i32, a signed integer of 32 bits. Rust has no type called int.")
Q("R1-12", "Which type stores a text that is owned by the variable and can grow?",
  right="String", wrong=["string", "Text", "char"],
  hint="The name starts with a capital letter, because it is a type of the standard library.",
  why="String is the owned, growable text. The type char stores one character, and Rust has no type called string or Text.")
Q("R1-13", "Which type does the compiler give to the variable x?", code='let x = 3.5;\nprintln!("{}", std::any::type_name_of_val(&x));',
  right="f64", wrong=["f32", "i64", "u64"], verify={"mode": "stdout"},
  hint="A decimal number has a floating-point type. Look for the default size.",
  why="A literal such as 3.5 has the type f64, a floating-point number of 64 bits, unless another type is written.")
Q("R1-15", "What is the data type of the value true?",
  right="bool", wrong=["u8", "char", "String"],
  hint="The type has only two possible values.",
  why="true and false belong to the type bool, which is short for boolean.")
Q("R1-16", "Fill in the blank with the type name of a signed whole number of 32 bits.", code='let count: ___ = 5;\nprintln!("{}", count);', out="5",
  right="i32", wrong=["I32", "i23", "int"],
  hint="The type name is written in lower case: the letter i and the number of bits.",
  why="The type is i32. Rust is case-sensitive, so I32 is unknown, and there is no type called int.")
Q("R1-17", 'Fill in the blank with the method that turns the text "5" into a number.', code='let text = "5";\nlet n: i32 = text.___().unwrap();\nprintln!("{}", n + 1);', out="6",
  right="parse", wrong=["to_int", "as_int", "convert"],
  hint="The method has a short English verb that means to read a value from a text.",
  why="parse() reads the text as the number type that is asked for. It returns a Result, and unwrap() takes the number out of it.")
Q("R1-18", "What does this code print?", code='let a = 5;\nlet b = "5";\nprintln!("{} {}", a + a, b.to_string() + b);',
  right="10 55", wrong=["10 10", "55 55", "55 10"],
  hint="The operator + adds numbers but joins texts.",
  why='a + a adds two numbers and gives 10. b.to_string() + b joins two texts and gives 55.')
Q("R1-19", "What does this code print?", code='println!("{} {}", 7.9_f64 as i32, -2.5_f64 as i32);',
  right="7 -2", wrong=["7 -3", "8 -3", "8 -2"],
  hint="Converting a decimal number to a whole number with as does not round. It cuts off the decimal part.",
  why="The cast removes the decimal part and moves towards zero, so 7.9 becomes 7 and -2.5 becomes -2.")
Q("R1-20", "This code does not compile. What is the error?", code='let label = String::from("Score ");\nlet n = 8;\nprintln!("{}", label + n);',
  right="A String cannot be joined with a number using +; the number must be converted first", wrong=["println! cannot show a String", "n must be written in capital letters", "label must be declared with mut"],
  hint="Check the type of the value on the right of the plus.",
  why="The operator + for a String needs a text on its right. The number 8 must be converted, for example with n.to_string().")

# ---- arithmetic ------------------------------------------------------------------------------------------------------------
Q("R1-21", "Which operator gives the remainder of a division?",
  right="%", wrong=["/", "*", "&"],
  hint="It is not the division symbol itself.",
  why="The percent sign is the remainder operator: 17 % 5 gives 2.")
Q("R1-22", "What does this code print?", code='println!("{}", 8 + 2 * 3);',
  right="14", wrong=["30", "16", "24"], verify={"mode": "stdout"},
  hint="Multiplication is worked out before addition.",
  why="2 * 3 = 6 is calculated first, and then 8 + 6 = 14.")
Q("R1-23", "What does this code print?", code='println!("{}", 9 / 2);',
  right="4", wrong=["4.5", "5", "4.0"], verify={"mode": "stdout"},
  hint="Both numbers are whole numbers. What type does the result have?",
  why="The division of two integers gives an integer, and the decimal part .5 is dropped.")
Q("R1-24", "Which expression gives 15 percent of the variable total?",
  right="total * 0.15", wrong=["total * 1.5", "total / 0.15", "total * 0.05"],
  hint="15 percent means 0.15 of the whole.",
  why="Multiplying by 0.15 takes 15 percent of the total.",
  verify={"mode": "template", "template": 'let total = 200.0;\nprintln!("{}", {choice});', "expected": "30"})
Q("R1-25", "Fill in the blank with the operator that gives the remainder of 17 divided by 5.", code='println!("{}", 17 ___ 5);', out="2",
  right="%", wrong=["/", "*", "-"],
  hint="Seventeen contains three fives. What is left?",
  why="17 % 5 is 2, because 3 * 5 = 15 and 2 is left over.")
Q("R1-26", "Fill in the blank so that the addition is worked out first.", code='println!("{}", ___ * 4);', out="20",
  right="(2 + 3)", wrong=["2 + 3", "2 * 3", "[2 + 3]"],
  hint="Brackets change the order in which the operators are worked out.",
  why="With round brackets the sum 2 + 3 = 5 is worked out first, and 5 * 4 = 20.")
Q("R1-27", "Fill in the blank so that lives increases by 1.", code='let mut lives = 3;\nlives ___ 1;\nprintln!("{}", lives);', out="4",
  right="+=", wrong=["=+", "++", "+"],
  hint="Rust has a shorthand that adds a value to a variable and stores the result.",
  why="lives += 1 means lives = lives + 1. Rust has no ++ operator.")

# ---- printing --------------------------------------------------------------------------------------------------------------
Q("R1-33", "Which characters surround a string literal in Rust?",
  right="Double quotation marks", wrong=["Single quotation marks", "Square brackets", "Curly braces"],
  hint="Single quotation marks are used for something smaller.",
  why="A string literal is written between double quotation marks, for example \"Eden\". Single quotation marks are for one char, such as 'E'.")
Q("R1-34", "Which statement prints the text Score: and then the number 40 on one line?",
  right='println!("Score: {}", 40);', wrong=['println!("Score: {}" 40);', 'println!(Score: "{}", 40);', 'println!("Score: {", 40);'],
  hint="The braces in the text mark the place of the value, and the value follows after a comma.",
  why="The braces {} are replaced by the value that follows the text, so the line shows Score: 40.",
  verify={"mode": "template", "template": "{choice}", "expected": "Score: 40"})
Q("R1-35", "Which statement prints the values 3 and 4 on the same line, separated by a space?",
  right='println!("{} {}", 3, 4);', wrong=['println!("{}, {}", 3, 4);', 'println!("{} {}", 3,);', 'println!("{} {}", 3 4);'],
  hint="Each pair of braces needs one value, and the space is part of the text.",
  why='The text "{} {}" has two places and a space between them, so the line shows 3 4. A comma in the text would be printed too, and a missing value is an error.',
  verify={"mode": "template", "template": "{choice}", "expected": "3 4"})
Q("R1-36", "Which statement prints an empty line?",
  right="println!();", wrong=["println!(0);", "println!(1);", "println!(,);"],
  hint="Nothing has to be put between the brackets.",
  why="println!() without a text only moves to a new line. The other statements are not valid, because the first argument must be a text.",
  verify={"mode": "template", "template": "{choice}", "expected": ""})
Q("R1-37", "Fill in the blank to print the label Score: and the value of the variable.", code='let score = 40;\nprintln!("Score: {}", ___);', out="Score: 40",
  right="score", wrong=["Score", "scores", '"score"'],
  hint="Use the name of the variable exactly as it was created, without quotation marks.",
  why='score is the variable, so its value 40 is shown. Score is a different name, and "score" would be the text score.')
Q("R1-38", "Which line is needed before the program can use HashMap?",
  right="use std::collections::HashMap;", wrong=["use std::collection::HashMap;", "use std::HashMap;", "import std::collections::HashMap;"],
  hint="HashMap lives in a module of the standard library whose name says collections.",
  why="A type outside the prelude must be brought into scope with use and its full path. HashMap is in std::collections.",
  verify={"mode": "template", "template": '{choice}\nlet mut m: HashMap<i32, i32> = HashMap::new();\nm.insert(1, 2);\nprintln!("{}", m.len());', "expected": "1"})
Q("R1-39", "Which statement reads a line that the user types into the String name?",
  right="std::io::stdin().read_line(&mut name).unwrap();", wrong=["name = std::io::stdin().read_line();", "std::io::stdin().read_line(name).unwrap();", "std::io::read(&mut name).unwrap();"],
  hint="The method needs a mutable reference to the String, written with &mut.",
  why="read_line() appends the typed line to the String that it receives as &mut name, and it returns a Result that unwrap() opens.")
Q("R1-40", "This code does not compile. What is the error?", code='println!("Welcome to Eden);',
  right="The closing quotation mark is missing", wrong=["println! must be written with capital letters", "Welcome needs a semicolon after it", "The brackets must be square brackets"],
  hint="Look at the end of the text. Does every opening mark have a closing mark?",
  why="A string literal must end with the same quotation mark that started it. The compiler reports an unterminated double quote string.")
