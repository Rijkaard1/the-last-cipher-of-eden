from authoring import Q, OL

# ---- debugging -------------------------------------------------------------------------------------------------------------
Q("R6-01", "A program gives a wrong result. What is the best first step of debugging?",
  right="Reproduce the problem and read the error message or the wrong output carefully", wrong=["Rewrite the whole program", "Add random changes until the result looks right", "Delete the part of the code that is hard to read"],
  hint="A problem that cannot be repeated cannot be understood.",
  why="Debugging starts by making the problem happen again and looking at what the program really does. Only then can the cause be found.")
Q("R6-02", "What does a backtrace show?",
  right="Where the panic happened and the calls that led to it", wrong=["The memory that the program uses", "The list of all the variables of the program", "The time that every line needed"],
  hint="It is printed when the program panics and the variable RUST_BACKTRACE is set.",
  why="A backtrace lists the functions that were called at the moment of the panic, so the programmer can see how the program reached the failing line.")
Q("R6-03", "Fill in the blank with the macro that prints the values to check them while debugging.",
  code='let mut total = 0;\nfor n in [4, 5] {\n    total += n;\n    ___!("n = {}, total = {}", n, total);\n}', out="n = 4, total = 4 n = 5, total = 9",
  right="println", wrong=["echo", "log", "dbg"],
  hint="The simplest debugging tool is the macro that shows values on the screen.",
  why="println! shows the values at each round, so the programmer can see where they stop being what is expected. dbg! writes to the error stream in another format.")
Q("R6-04", "Fill in the blank with the macro that stops the program when a value is not what it should be.",
  code='fn average(values: &[i32]) -> i32 {\n    ___!(values.len() > 0, "the list is empty");\n    values.iter().sum::<i32>() / values.len() as i32\n}\n\n// in main:\nprintln!("{}", average(&[2, 4]));', out="3",
  right="assert", wrong=["check", "require", "ensure"],
  hint="The macro states something that must be true. If it is false, the program panics.",
  why="assert!(condition, message) panics with the message when the condition is false. It finds a wrong value early.")
Q("R6-05", "What does this code print?", code='let mut total = 0;\nfor i in 1..5 {\n    total += i;\n}\nprintln!("{}", total);',
  right="10", wrong=["15", "14", "5"],
  hint="Write down the values that i takes. The range 1..5 stops before 5.",
  why="i takes the values 1, 2, 3 and 4, so the total is 10. A programmer who wanted the sum 1 to 5 made an off-by-one mistake.")
Q("R6-06", "What does this code print?", code='fn add_bonus(scores: &mut [i32]) {\n    scores[0] = 100;\n}\n\n// in main:\nlet mut marks = [70, 80];\nadd_bonus(&mut marks);\nprintln!("{:?}", marks);',
  right="[100, 80]", wrong=["[70, 80]", "[100, 100]", "[170, 80]"],
  hint="The function receives a mutable reference to the same array, not a copy.",
  why="The function changes the array that it borrowed, so the caller sees the new value in marks.")
Q("R6-07", "What does this code print?", code='let x = 5;\n{\n    let x = 10;\n    println!("{}", x);\n}\nprintln!("{}", x);',
  right="10 5", wrong=["5 5", "10 10", "5 10"],
  hint="The x inside the braces is a new variable with the same name.",
  why="The inner let creates a new x that hides the outer one inside the braces. After the closing brace the outer x with the value 5 is visible again.")
Q("R6-08", "This code does not compile. What is the error?", code='let x = 5;\nif x = 5 {\n    println!("five");\n}',
  right="The condition uses = where == is needed", wrong=["The word if must be written with a capital letter", "println! needs square brackets", "The variable x must be a String"],
  hint="Look at the symbol between x and 5 in the if line.",
  why="A condition compares values, so it needs ==. A single = is an assignment, and its value is not a bool, so the compiler reports mismatched types.")
Q("R6-09", "This function should return 8 for the input 4, but the code prints 4. What is the error?",
  code="fn twice(n: i32) -> i32 {\n    let result = n * 2;\n    n\n}\n\n// in main:\nprintln!(\"{}\", twice(4));",
  right="The function returns n instead of result", wrong=["n * 2 must be written as n * n", "println! cannot be used after the function", "The function needs a second parameter"],
  verify={"mode": "stdout", "expected": "4"},
  hint="Look at which value the last line of the function gives back.",
  why="result holds the doubled number, but the last expression is the original n. The last line should be result.")
Q("R6-10", "This program never stops. What is the error?", code='let mut n = 10;\nwhile n > 0 {\n    println!("{}", n);\n    let m = n - 1;\n}',
  right="The new value is stored in m, but n never changes", wrong=["The condition must use ==", "n must be a String", "println! must come after the loop"],
  verify={"mode": "review", "by": "claude"},
  hint="Does the last line of the loop change the variable n?",
  why="The new value goes into m, a new variable, and n keeps its value. The loop needs an assignment such as n = n - 1 so that the condition finally becomes false.")
Q("R6-11", "This code should print the average 3.5, but it prints 3. What is the error?", code='let total = 7;\nlet count = 2;\nprintln!("{}", total / count);',
  right="Both numbers are integers, so Rust divides them as whole numbers", wrong=["total must be a String", "println! rounds every result", "count must be written as a String"],
  verify={"mode": "stdout", "expected": "3"},
  hint="Look at the types of the two numbers.",
  why="The division of two integers gives an integer and drops the decimal part. Both numbers must be f64 values, for example 7.0 / 2.0.")
Q("R6-12", "This code should remove all the even numbers, but it prints [4, 7]. What is the error?",
  code='let mut nums = vec![2, 4, 6, 7];\nlet mut i = 0;\nwhile i < nums.len() {\n    if nums[i] % 2 == 0 {\n        nums.remove(i);\n    }\n    i += 1;\n}\nprintln!("{:?}", nums);',
  right="After a removal the items move to the left, so the next item is skipped", wrong=["remove cannot be used on numbers", "The condition selects the odd numbers", "The vector must be sorted first"],
  verify={"mode": "stdout", "expected": "[4, 7]"},
  hint="After an item is removed, the items behind it move one place to the left.",
  why="Removing the item at the index i shifts the rest of the vector, but i still goes on, so the next item is skipped. Use retain(), or do not increase i after a removal.")
OL("R6-13", "Put the steps of debugging in the right order.",
   ["Reproduce the problem", "Read the error message", "Find the line that causes the problem", "Fix that line", "Run the program again to check the fix"],
   verify={"mode": "review", "by": "claude"},
   hint="A problem must be seen before it can be understood, and the fix must be tested at the end.",
   why="The problem is repeated first, then the message is read and the cause is located. After the fix, the program is run again to make sure that the problem is gone.")
OL("R6-14", "Put the steps of test-driven development in the right order.",
   ["Write a test that fails", "Write the code that makes the test pass", "Run the test", "Clean up the code"],
   verify={"mode": "review", "by": "claude"},
   hint="The test is written before the code that it checks.",
   why="A failing test states what the code must do. The code is then written, the test is run to confirm it, and the code is cleaned up while the test protects it.")

# ---- security --------------------------------------------------------------------------------------------------------------
Q("R6-15", "Why must a password never be stored as plain text?",
  right="Anyone who can read the data can read every password", wrong=["Plain text takes too much memory", "Rust cannot store text safely", "Passwords in plain text cannot be compared"],
  hint="Think about what happens when a database is stolen.",
  why="If a database leaks, plain-text passwords are exposed at once. A hash lets the program check a password without keeping it.")
Q("R6-16", "What is the safest way to put user input into a database query?",
  right="Pass it as a parameter with a placeholder", wrong=["Join it into the query text with format!", "Remove the spaces from it", "Change it to capital letters"],
  hint="The database must never mistake the input for part of the command.",
  why="With a placeholder the database receives the input as a value, never as part of the command, so it cannot change the meaning of the query.")
Q("R6-17", "What is an injection attack?",
  right="Input that is treated as part of a command or a query", wrong=["A virus that is copied to the disk", "Too many requests sent at the same time", "A password that is guessed by trying many words"],
  hint="The word injection means that something is put inside something else.",
  why="An attacker writes input that contains code, such as part of an SQL query. If the program joins it into a command, the database runs it.")
Q("R6-18", "Fill in the blank with the placeholder that keeps the user input out of the query text.",
  code='let sql = "SELECT name FROM users WHERE name = ___";\nlet mut stmt = conn.prepare(sql)?;\nlet rows = stmt.query([name])?;',
  right="?1", wrong=["{name}", "%s", "$name"], verify={"mode": "review", "by": "claude"},
  hint="The rusqlite crate marks the place of a value with a question mark and a number.",
  why="In rusqlite a placeholder such as ?1 is replaced by the first parameter, and the value is never read as part of the command. The other forms are not placeholders there.")
Q("R6-19", "Which kind of function should be used to store a password?",
  right="A slow password hash with a salt, such as argon2", wrong=["A fast checksum such as crc32", "The base64 encoding", "A random number generator alone"],
  hint="A good password hash is slow on purpose and uses a salt.",
  why="A slow, salted hash makes guessing difficult. A checksum is fast, base64 is only an encoding that can be reversed, and a random number is not a hash.")
Q("R6-20", "What does this code print?", code='let name = "x\' OR \'1\'=\'1";\nlet query = format!("SELECT * FROM users WHERE name = \'{}\'", name);\nprintln!("{}", query);',
  right="SELECT * FROM users WHERE name = 'x' OR '1'='1'", wrong=["SELECT * FROM users WHERE name = 'x OR 1=1'", "SELECT * FROM users WHERE name = x' OR '1'='1", "An error"],
  hint="The quotation mark in the input closes the text early.",
  why="The input closes the quoted name and adds OR '1'='1', a condition that is always true. The query now matches every row.")
Q("R6-21", "What is the security problem in this code?", code='let api_key = "sk-12345";\nprintln!("Starting with key {}", api_key);',
  right="The secret key is printed, so it can end up in a log file", wrong=["The key is stored in a variable", "println! is not allowed in programs", "The key is too short to be a String"],
  verify={"mode": "stdout", "expected": "Starting with key sk-12345"},
  hint="Ask who can read the output of the program.",
  why="Secrets must not be shown or logged. Anyone who can read the log would be able to use the key.")
Q("R6-22", "This code compiles, but it crashes when it runs. What is the error?", code='let items = ["sword", "shield", "bow"];\nlet choice: usize = "7".parse().unwrap();\nprintln!("{}", items[choice]);',
  right="The number typed by the user is used as an index without checking that it is in range", wrong=["parse cannot read the text 7", "items must be a Vec", "The array must be sorted first"],
  hint="Compare the number with the length of the array.",
  why="The array has the indexes 0 to 2. Input from a user must be checked before it is used as an index, or the program panics. The method get() returns an Option instead.")

# ---- advanced --------------------------------------------------------------------------------------------------------------
Q("R6-23", "What is a closure in Rust?",
  right="A function without a name that can use the variables around it", wrong=["A function that cannot take any argument", "A loop that never ends", "A struct without fields"],
  hint="A closure is written with two vertical bars, for example |x| x + 1.",
  why="A closure is an anonymous function. Unlike a normal function it can use the variables of the place where it is written.")
Q("R6-24", "What does a recursive function need so that it stops?",
  right="A base case that returns without calling itself", wrong=["A static counter variable", "A loop around the call", "A second function that stops it"],
  hint="Each call must come closer to a case that needs no more calls.",
  why="A recursive function that always calls itself never ends. The base case is the simple situation in which it returns directly.")
Q("R6-25", "Fill in the blank with the condition of the base case.",
  code='fn count_down(n: i32) {\n    if n ___ 0 {\n        return;\n    }\n    println!("{}", n);\n    count_down(n - 1);\n}\n\n// in main:\ncount_down(3);', out="3 2 1",
  right="==", wrong=["<", ">", "!="],
  hint="The function must stop as soon as n reaches zero, without printing zero.",
  why="With n == 0 the function returns before it prints 0, so the output is 3, 2 and 1.")
Q("R6-26", "Fill in the blank with the expression that doubles each item.", code='let numbers = [1, 2, 3];\nlet doubled: Vec<i32> = numbers.iter().map(|n| ___).collect();\nprintln!("{:?}", doubled);', out="[2, 4, 6]",
  right="n * 2", wrong=["n * n", "n + 2", "2n"],
  hint="The expression after the closing bar says what happens to each item.",
  why="n * 2 doubles each number. n * n squares it, n + 2 adds two, and 2n is not valid Rust.")
Q("R6-28", "Which structure fits a queue of jobs in which the oldest job is handled first?",
  right="VecDeque, using push_back() and pop_front()", wrong=["HashSet", "A BTreeMap whose keys are the job names", "A Vec that is always sorted from the largest item"],
  hint="Jobs enter at one end and leave at the other end.",
  why="A VecDeque removes from the front quickly with pop_front(), so the first job that came in is the first job that goes out.")
Q("R6-29", "What does this code print?", code='let mut counts = [0; 3];\nfor i in 0..6 {\n    counts[i % 3] += 1;\n}\nprintln!("{:?}", counts);',
  right="[2, 2, 2]", wrong=["[6, 0, 0]", "[0, 0, 6]", "[1, 2, 3]"],
  hint="i % 3 gives the values 0, 1, 2, 0, 1, 2.",
  why="Each of the three positions is chosen twice by i % 3, so every counter ends with the value 2.")
Q("R6-30", "What does this code print?", code='let mut s = String::from("Eden");\ns.insert_str(0, "Hi ");\ns.push(\'!\');\nprintln!("{}", s);',
  right="Hi Eden!", wrong=["Eden!", "Hi Eden", "!Hi Eden"],
  hint="insert_str at the position 0 puts the text at the start, and push puts a character at the end.",
  why='insert_str(0, "Hi ") adds the text before Eden, and push(\'!\') adds the exclamation mark at the end.')
Q("R6-31", "What does this code print?", code='let mut count = 0;\nlet mut step = || count += 1;\nstep();\nstep();\nprintln!("{}", count);',
  right="2", wrong=["0", "1", "3"],
  hint="The closure changes the variable count. How often is it run?",
  why="The closure borrows count and increases it each time that it runs. It runs twice, so the value is 2.")
Q("R6-32", "This code compiles, but it crashes when it runs. What is the error?", code='fn count_down(n: i32) {\n    println!("{}", n);\n    count_down(n - 1);\n}\n\n// in main:\ncount_down(3);',
  right="The function has no base case, so it calls itself until the stack overflows", wrong=["println! cannot be used in a recursive function", "n must be a String", "The function must be called with two arguments"],
  hint="Ask where the calls would ever end.",
  why="Nothing stops the recursion, so the calls pile up until the program ends with a stack overflow.")

# ---- fixing code -----------------------------------------------------------------------------------------------------------
Q("R6-33", "The program should print Hello, World, but it does not compile. Which line fixes the last line?",
  code='fn greet() {\n    println!("Hello, World");\n}\n\n// in main:\ngreat();', find="great();", out="Hello, World",
  right="greet();", wrong=["great(0);", "Greet();", "greet;"],
  hint="Compare the name in the call with the name in the definition, including capital letters.",
  why="The function is defined as greet, so it must be called as greet(). Rust is case-sensitive, and without the brackets nothing would run.")
Q("R6-34", "Fill in the missing last line so that the function gives back the sum of its slice.",
  code="fn total(values: &[i32]) -> i32 {\n    let mut result = 0;\n    for v in values {\n        result += v;\n    }\n    ___\n}\n\n// in main:\nprintln!(\"{}\", total(&[1, 2, 3]));", out="6",
  right="result", wrong=["result;", "return;", "values"],
  hint="The last expression of a function is its value, but only when it has no semicolon.",
  why="The last line result, without a semicolon, is the value of the function. With a semicolon the function would give back nothing, which the compiler refuses.")
Q("R6-35", "A program stores scores as pairs in a Vec, such as (\"Mia\", 90) and (\"Leo\", 75), and searches the whole Vec for a name each time. What should it use instead?",
  right="A HashMap<String, i32> that maps each name to its score", wrong=["A HashSet of the names", "A longer Vec", "One long String"],
  hint="The name is used to find the score.",
  why="A HashMap finds a score directly by the name, without searching through the pairs.")
Q("R6-36", "This program was repaired. What does it print?",
  code="fn average(values: &[i32]) -> f64 {\n    values.iter().sum::<i32>() as f64 / values.len() as f64\n}\n\n// in main:\nprintln!(\"{}\", average(&[80, 90, 100]));",
  right="90", wrong=["270", "3", "90.0"],
  hint="The function returns an f64. Rust shows a float that has no decimal part without a decimal point.",
  why="The sum is 270 and the count is 3. The division gives the f64 value 90, which Rust prints as 90.")
Q("R6-37", "This code does not compile. What is the error?", code='use std::collection::HashMap;\n\nprintln!("{}", 10);',
  right="There is no module called std::collection; the module is called std::collections", wrong=["println! cannot take a number", "HashMap must be imported with a star", "The number 10 must be written as a String"],
  hint="Look at the name of the module in the first line.",
  why="The compiler cannot find a module called std::collection. The correct name is std::collections.")
Q("R6-38", "This code does not compile. What is the error?", code='let count = "3";\nlet total: i32 = count + 2;\nprintln!("{}", total);',
  right="A text cannot be added to a number, and the result is not an i32", wrong=["println! needs two arguments", "count must be a vec", "The text must end with a semicolon"],
  hint="Check the types of the two values on both sides of the plus.",
  why='"3" is a &str and 2 is a number. Rust does not add them, so the compiler reports a mismatched type.')
Q("R6-39", "This code does not compile. What is the error?", code='let mut total = 0;\nfor n in 5 {\n    total += n;\n}\nprintln!("{}", total);',
  right="The loop walks over the number 5, which is not an iterator", wrong=["total must be a String", "for cannot be used with let", "+= is not allowed in a loop"],
  hint="A for loop needs something that can be walked through, such as the range 0..5 or an array.",
  why="An integer is not an iterator. The loop should use the range 0..5 or an array of numbers.")
Q("R6-40", "This program should print 5, but it prints nothing. What is the error?", code="fn total(a: i32, b: i32) -> i32 {\n    a + b\n}\n\n// in main:\ntotal(2, 3);",
  right="The result of total(2, 3) is never printed", wrong=["The function cannot give a number back", "The function needs a loop", "a and b must be Strings"],
  verify={"mode": "stdout", "expected": ""},
  hint="Look at what the last line does with the value that the function returns.",
  why='The function returns 5, but the value is thrown away. The last line should be println!("{}", total(2, 3));.')
