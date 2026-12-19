from authoring import Q, OL

SHOW = 'println!("{:?}", nums);'

# ---- sorting ---------------------------------------------------------------------------------------------------------------
Q("R5-01", "How many swaps does this bubble sort make?",
  code="let mut nums = [3, 2, 1];\nlet mut swaps = 0;\nfor i in 0..nums.len() {\n    for j in 0..nums.len() - 1 - i {\n        if nums[j] > nums[j + 1] {\n            nums.swap(j, j + 1);\n            swaps += 1;\n        }\n    }\n}\nprintln!(\"{}\", swaps);",
  right="3", wrong=["1", "2", "6"], verify={"mode": "stdout"},
  hint="Follow the array after each swap: [3, 2, 1] becomes [2, 3, 1], and so on.",
  why="The swaps are 3,2 then 3,1 then 2,1. Three swaps are needed for an array that is in the opposite order.")
Q("R5-02", "Which result does this code give?", code='let mut nums = [4, 9, 1];\nnums.sort_by(|a, b| b.cmp(a));\n' + SHOW,
  right="[9, 4, 1]", wrong=["[1, 4, 9]", "[4, 9, 1]", "[9, 1, 4]"], verify={"mode": "stdout"},
  hint="The closure compares b with a, which turns the usual order around.",
  why="sort_by with b.cmp(a) sorts from the largest to the smallest, so the array becomes [9, 4, 1].")
Q("R5-03", "Fill in the blank with the method that sorts the array.", code="let mut nums = [5, 2, 8];\nnums.___();\n" + SHOW, out="[2, 5, 8]",
  right="sort", wrong=["order", "sorted", "reverse"],
  hint="The method name is a short English verb.",
  why="sort() sorts the array in place. reverse() only turns the order around, and the other names do not exist.")
Q("R5-04", "Fill in the blank with the comparison that makes the bubble sort swap two neighbours.",
  code="let mut nums = [3, 1, 2];\nfor i in 0..nums.len() - 1 {\n    for j in 0..nums.len() - 1 - i {\n        if nums[j] ___ nums[j + 1] {\n            nums.swap(j, j + 1);\n        }\n    }\n}\n" + SHOW, out="[1, 2, 3]",
  right=">", wrong=["<", "==", "!="],
  hint="Two neighbours must be swapped when the left one is bigger.",
  why="With > the bigger number moves to the right, so the array ends in ascending order. With < the array would end in descending order.")
Q("R5-05", "Which loop makes one pass of a bubble sort through the array nums?",
  code="let mut nums = [3, 1, 2];\n...\n    if nums[j] > nums[j + 1] {\n        nums.swap(j, j + 1);\n    }\n}",
  right="for j in 0..nums.len() - 1", wrong=["for j in 0..=nums.len()", "for j in 1..nums.len() - 1", "for j in 0..nums.len()"],
  hint="Each round compares an item with the next one. The last item has no next one.",
  why="The loop must stop one place before the end because the code reads nums[j + 1]. Other loops miss a pair or read beyond the array.",
  verify={"mode": "template", "template": "let mut nums = [3, 1, 2];\n{choice} {\n    if nums[j] > nums[j + 1] {\n        nums.swap(j, j + 1);\n    }\n}\n" + SHOW, "expected": "[1, 2, 3]"})
Q("R5-06", "What does this code print?", code="let mut nums = [4, 1, 3];\nfor j in 0..nums.len() - 1 {\n    if nums[j] > nums[j + 1] {\n        nums.swap(j, j + 1);\n    }\n}\n" + SHOW,
  right="[1, 3, 4]", wrong=["[4, 1, 3]", "[1, 4, 3]", "[4, 3, 1]"],
  hint="This is one pass of a bubble sort: the biggest number moves to the right while the loop goes on.",
  why="The pass swaps 4 and 1, then 4 and 3, so the array becomes [1, 3, 4].")
Q("R5-07", "What does this code print?", code='let mut words = ["pear", "Zebra", "apple"];\nwords.sort();\nprintln!("{:?}", words);',
  right='["Zebra", "apple", "pear"]', wrong=['["apple", "pear", "Zebra"]', '["pear", "Zebra", "apple"]', '["Zebra", "pear", "apple"]'],
  hint="Rust compares the bytes of the texts, and capital letters have smaller codes than small letters.",
  why="Every capital letter comes before every small letter, so Zebra is first. The small-letter words follow in alphabetical order.")
Q("R5-08", "What does this code print?", code="let mut nums: [i32; 4] = [-5, 2, -1, 4];\nnums.sort_by_key(|n| n.abs());\n" + SHOW,
  right="[-1, 2, 4, -5]", wrong=["[-5, -1, 2, 4]", "[-1, 2, -5, 4]", "[4, 2, -1, -5]"],
  hint="The key function is applied to each number, and the numbers are ordered by that result.",
  why="The absolute values are 1, 2, 4 and 5, so the order is -1, 2, 4, -5. The original numbers are kept.")
Q("R5-09", "This code should sort the array, but it prints [1, 1, 2]. What is the error?",
  code="let mut nums = [3, 1, 2];\nfor i in 0..nums.len() - 1 {\n    for j in 0..nums.len() - 1 - i {\n        if nums[j] > nums[j + 1] {\n            nums[j] = nums[j + 1];\n            nums[j + 1] = nums[j];\n        }\n    }\n}\n" + SHOW,
  right="The swap overwrites one item and loses its value", wrong=["The outer loop must start at 1", "The comparison must use ==", "The sort needs a second array"],
  verify={"mode": "stdout", "expected": "[1, 1, 2]"},
  hint="After the first assignment, what is left of the old value of nums[j]?",
  why="The first assignment destroys the old value, so the second assignment copies the new value back. A swap needs a helper variable or the method swap().")
OL("R5-10", "Put the lines in the right order so that the first two numbers swap places.",
   ["let mut nums = [3, 1, 2];", "let t = nums[0];", "nums[0] = nums[1];", "nums[1] = t;", SHOW], out="[1, 3, 2]",
   hint="The old value of the first item must be saved before it is overwritten.",
   why="The first number is saved in t, the second number is copied to the first place, and the saved number is put in the second place.")

# ---- searching -------------------------------------------------------------------------------------------------------------
Q("R5-11", "Why does a binary search need a sorted array?",
  right="It decides which half to keep by comparing the target with the middle item", wrong=["It reads every item twice", "It can search numbers only", "It deletes the items that it has checked"],
  hint="Think about what the comparison with the middle item tells you.",
  why="In a sorted array, a target that is greater than the middle item can only be in the upper half. In an unsorted array this conclusion would be false.")
Q("R5-12", "An array has 100 items. How many steps does each search need in the worst case?",
  right="Linear search: 100 steps. Binary search: about 7 steps", wrong=["Linear search: 100 steps. Binary search: about 50 steps", "Linear search: 7 steps. Binary search: about 100 steps", "Linear search: 50 steps. Binary search: about 25 steps"],
  hint="A binary search halves the array at every step.",
  why="A linear search may look at every item. A binary search halves the array each time, and 100 can be halved about 7 times before one item is left.")
Q("R5-13", "Fill in the blank with the value that moves the lower bound after the middle item was too small.",
  code="let nums = [2, 4, 6, 8, 10];\nlet (mut low, mut high, target) = (0, nums.len() - 1, 8);\nwhile low <= high {\n    let mid = (low + high) / 2;\n    if nums[mid] == target {\n        println!(\"{}\", mid); break;\n    } else if nums[mid] < target {\n        low = ___;\n    } else {\n        high = mid - 1;\n    }\n}", out="3",
  right="mid + 1", wrong=["mid + 2", "high + 1", "nums.len()"],
  hint="The middle item itself has already been checked, so the new bound starts after it.",
  why="After a middle item that is too small, the search continues from the next position, mid + 1. The other values skip the target or leave the array.")
Q("R5-14", "Which loop searches the array for the target and stops at the first match?",
  code='let nums = [4, 9, 7];\nlet target = 7;\n...\n    if nums[i] == target {\n        println!("{}", i);\n        break;\n    }\n}',
  right="for i in 0..nums.len()", wrong=["for i in 0..nums.len() - 1", "for i in 1..nums.len() - 1", "for i in (1..=nums.len()).rev()"],
  hint="The loop must visit every position, including the last one.",
  why="This loop visits all the positions 0, 1 and 2. The other loops miss the last item or start beyond the end of the array.",
  verify={"mode": "template", "template": 'let nums = [4, 9, 7];\nlet target = 7;\n{choice} {\n    if nums[i] == target {\n        println!("{}", i);\n        break;\n    }\n}', "expected": "2"})
Q("R5-15", "What does this code print?",
  code='fn find(items: &[i32], target: i32) -> i32 {\n    for i in 0..items.len() {\n        if items[i] == target {\n            return i as i32;\n        }\n    }\n    -1\n}\n\n// in main:\nprintln!("{} {}", find(&[5, 8, 3], 3), find(&[5, 8, 3], 9));',
  right="2 -1", wrong=["3 -1", "2 0", "0 -1"],
  hint="The function returns the position of the target, or -1 when the target is not found.",
  why="The number 3 is at the position 2. The number 9 is not in the array, so the function returns -1.")
Q("R5-16", "Which positions does this binary search visit?",
  code='let nums = [1, 3, 5, 7, 9, 11, 13];\nlet (mut low, mut high) = (0, 6);\nwhile low <= high {\n    let mid = (low + high) / 2;\n    print!("{} ", mid);\n    if nums[mid] == 11 { break; }\n    else if nums[mid] < 11 { low = mid + 1; }\n    else { high = mid - 1; }\n}',
  right="3 5", wrong=["3 4 5", "6", "5"], verify={"mode": "stdout"},
  hint="The first middle position is (0 + 6) / 2.",
  why="The middle position 3 holds 7, which is too small, so low becomes 4. The next middle position is 5, which holds 11, and the search ends.")
Q("R5-17", "This binary search returns -1 for the number 5, although the number is in the array. Which line fixes it?",
  code="fn search(nums: &[i32], target: i32) -> i32 {\n    let (mut low, mut high) = (0, nums.len() as i32 - 1);\n    while low < high {\n        let mid = (low + high) / 2;\n        if nums[mid as usize] == target { return mid; }\n        else if nums[mid as usize] < target { low = mid + 1; }\n        else { high = mid - 1; }\n    }\n    -1\n}\n// in main:\nprintln!(\"{}\", search(&[1, 3, 5], 5));",
  find="    while low < high {", out="2",
  right="    while low <= high {", wrong=["    while low > high {", "    while low != high {", "    while low <= high - 1 {"],
  hint="Check what happens when low and high point to the same item.",
  why="With low < high the loop stops when only one item is left, without checking it. The condition low <= high also checks the last item.")
OL("R5-18", "Put the lines in the right order so that the program prints the new value of low.",
   ["let nums = [2, 4, 6, 8, 10];", "let (mut low, high) = (0, 4);", "let mid = (low + high) / 2;", "if nums[mid] < 8 { low = mid + 1; }", 'println!("{}", low);'], out="3",
   hint="The bounds must exist before the middle is calculated, and the middle before the comparison.",
   why="The array and the bounds are created, the middle is found, the comparison moves the lower bound, and println! shows the result.")

# ---- errors ----------------------------------------------------------------------------------------------------------------
Q("R5-19", "What happens when this program runs?", code='let zero = std::env::args().count() as i32 - 1;\nprintln!("{}", 10 / zero);',
  right="The program panics with the message attempt to divide by zero", wrong=["It prints inf", "It prints 0", "It prints NaN"],
  verify={"mode": "runtime_fails"},
  hint="Integers have no value for infinity or for not a number.",
  why="Dividing an integer by zero makes the program panic and stop. Only floating-point numbers can give inf or NaN.")
Q("R5-20", "What does a match on a Result do?",
  right="It runs one branch for the Ok value and another branch for the Err value", wrong=["It repeats the code until it gets an Ok", "It stops every Err from ever happening", "It turns every Err into a warning and stops the program"],
  hint="A Result is either Ok or Err, and match must cover both cases.",
  why="match checks which variant the Result has. The program can use the value of Ok and handle the Err in its own branch.")
Q("R5-21", "Fill in the blank with the pattern that handles the error.",
  code='let result: Result<i32, String> = Err(String::from("bad"));\nmatch result {\n    Ok(n) => println!("{}", n),\n    ___(e) => println!("Error: {}", e),\n}', out="Error: bad",
  right="Err", wrong=["Error", "Fail", "Catch"],
  hint="The pattern is the name of the second variant of Result.",
  why="A Result has the variants Ok and Err. The other names are not variants of Result, so the compiler does not know them.")
Q("R5-22", "What does this code print?", code='let text = "abc";\nmatch text.parse::<i32>() {\n    Ok(n) => println!("Number {}", n),\n    Err(_) => println!("Not a number"),\n}',
  right="Not a number", wrong=["Number 0", "Number abc", "An error"],
  hint="Can the text abc be read as a whole number?",
  why="parse::<i32>() fails for abc and returns an Err, so the second branch of the match runs.")
Q("R5-23", "What does this code print?",
  code='struct Guard;\nimpl Drop for Guard {\n    fn drop(&mut self) { println!("cleanup"); }\n}\nfn work() -> i32 {\n    let _g = Guard;\n    1\n}\n\n// in main:\nprintln!("{}", work());',
  right="cleanup 1", wrong=["1", "1 cleanup", "cleanup"],
  hint="A value is dropped at the end of the function, before the caller prints the returned number.",
  why="When work() ends, the Guard is dropped and prints cleanup. Only then does println! in main print the returned 1. Drop works like a finally block.")
Q("R5-24", "This code does not compile. What is the error?", code='let value = "abc".parse::<i32>();\nmatch value {\n    Ok(n) => println!("{}", n),\n}',
  right="The match does not handle the Err case", wrong=["parse cannot be used with a text", "The variable value must be mutable", "println! cannot be used inside a match"],
  hint="Count the variants of Result and the branches of the match.",
  why="A match must cover every case. The Err case is missing, so the compiler reports a non-exhaustive pattern.")
Q("R5-25", "This code prints 30 without any message, although one score is not a number. What is the problem?",
  code='let scores = ["10", "20", "x"];\nlet mut total = 0;\nfor s in scores {\n    if let Ok(n) = s.parse::<i32>() {\n        total += n;\n    }\n}\nprintln!("{}", total);',
  right="The Err case is ignored, so the error is hidden and the program continues", wrong=["The loop must start at 1", "total must be a String", "The array must be sorted first"],
  verify={"mode": "stdout", "expected": "30"},
  hint="Look at what happens to the value x.",
  why="if let handles only the Ok case. The wrong value is skipped silently, so nobody learns that the data is bad. The program should report or log the Err.")
Q("R5-26", "This code crashes. What is the error?", code='let age: i32 = "twenty".parse().unwrap();\nprintln!("Age: {}", age);',
  right="parse cannot convert the text twenty, and unwrap() stops the program with a panic", wrong=["println! cannot show a text and a number together", "age must be created before this line", "The text must be written in capital letters"],
  hint="Ask whether the text can be read as a number, and what unwrap() does with an Err.",
  why="The text twenty contains no digits, so parse() returns an Err, and unwrap() on an Err panics. User input should be handled with match or the question mark operator.")
Q("R5-27", "This code compiles, but it crashes when it runs. What is the error?", code='let text = std::fs::read_to_string("missing_notes.txt").unwrap();\nprintln!("{}", text);',
  right="The file does not exist, and unwrap() on the Err stops the program", wrong=["A file can only be read with a number", "read_to_string needs two arguments", "println! cannot show a String"],
  hint="Think about what read_to_string returns when the file is missing.",
  why="read_to_string returns an Err for a file that is not there, and unwrap() turns that Err into a panic. The program should handle the Result instead.")
Q("R5-28", "This code prints Error: and nothing else. Which line gives a helpful message?",
  code='fn withdraw(balance: i32, amount: i32) -> Result<i32, String> {\n    if amount > balance {\n        return Err(String::new());\n    }\n    Ok(balance - amount)\n}\n\n// in main:\nif let Err(e) = withdraw(10, 50) {\n    println!("Error: {}", e);\n}',
  find="        return Err(String::new());", out="Error: Not enough money",
  right='        return Err(String::from("Not enough money"));', wrong=['        return Err("Not enough money");', '        return Ok("Not enough money");', "        return Err(Not enough money);"],
  hint="The error type of the function is String, so the message must be a String.",
  why='Err(String::from("Not enough money")) carries a message of the right type. The other lines have the wrong type or are not valid Rust.')

# ---- data handling ---------------------------------------------------------------------------------------------------------
Q("R5-29", "Which way reads a whole text file safely?",
  right="std::fs::read_to_string, with the Result handled by match or by the question mark", wrong=["std::fs::read_to_string followed by unwrap() on a file that may not exist", "A while loop that reads until the program panics", "A static variable that keeps the file open"],
  hint="Reading can fail, and the function says so in its return type.",
  why="read_to_string opens, reads and closes the file, and returns a Result. Handling the Result keeps the program alive when the file is missing.")
Q("R5-30", "Which call opens a file for writing so that new text is added to the end and the old text is kept?",
  right='OpenOptions::new().append(true).open("log.txt")', wrong=['File::create("log.txt")', 'File::open("log.txt")', 'OpenOptions::new().read(true).open("log.txt")'],
  hint="The options of the file say whether to append.",
  why="append(true) opens the file in the append mode. File::create erases the old content, and File::open and read(true) open the file for reading only.",
  verify={"mode": "template", "template": 'use std::fs::{self, File, OpenOptions};\nuse std::io::Write;\nfs::write("log.txt", "a").unwrap();\nlet mut f = {choice}.unwrap();\nf.write_all(b"b").unwrap();\nprintln!("{}", fs::read_to_string("log.txt").unwrap());', "expected": "ab"})
Q("R5-31", "Fill in the blank with the function that opens an existing file for reading.",
  code='use std::fs::{self, File};\nuse std::io::Read;\nfs::write("data.txt", "hi").unwrap();\nlet mut text = String::new();\nFile::___("data.txt").unwrap().read_to_string(&mut text).unwrap();\nprintln!("{}", text);', out="hi",
  right="open", wrong=["create", "read", "load"],
  hint="The function name is a very short English verb for starting to use something that exists.",
  why="File::open opens an existing file for reading. File::create would erase the file and open it for writing only.")
Q("R5-32", "Fill in the blank with the method that splits a line into its parts.", code='let line = "Mia,90,Red";\nlet parts: Vec<&str> = line.___(\',\').collect();\nprintln!("{}", parts[1]);', out="90",
  right="split", wrong=["divide", "cut", "separate"],
  hint="The method returns an iterator over the parts between the commas.",
  why="split(',') breaks the text at every comma, and collect() gathers the parts into a vector, so parts[1] is 90.")
Q("R5-35", "Which structure is best for finding a player quickly by an id number?",
  right="A HashMap that maps each id to its player", wrong=["A Vec that is searched from the start every time", "A HashSet of the player names", "An array of all the players"],
  hint="The id is used as a key to look up a value.",
  why="A HashMap finds a value by its key in almost constant time. A vector would have to be searched item by item.")
Q("R5-36", "Which call gives the collection without the duplicate names of the vector names?",
  right="names.iter().collect::<HashSet<_>>()", wrong=["names.iter().collect::<Vec<_>>()", "names.sort()", "names.len()"],
  hint="Think of the collection that keeps each value only once.",
  why="A HashSet keeps only one copy of each value, so collecting the names into a HashSet removes the duplicates.",
  verify={"mode": "template", "template": 'use std::collections::HashSet;\nlet names = vec!["Ann", "Bo", "Ann"];\nprintln!("{}", ({choice}).len());', "expected": "2"})
Q("R5-39", "What does this code print?",
  code='let text = "Mia,90\\nLeo,75\\nAna,85";\nlet mut total = 0;\nfor line in text.lines() {\n    total += line.split(\',\').nth(1).unwrap().parse::<i32>().unwrap();\n}\nprintln!("{}", total);',
  right="250", wrong=["165", "85", "90"],
  hint="The code adds the second part of every line.",
  why="The numbers 90, 75 and 85 are added. Their sum is 250.")
