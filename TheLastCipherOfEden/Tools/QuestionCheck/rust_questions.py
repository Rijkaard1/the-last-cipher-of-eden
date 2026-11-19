"""
Rust question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/rust.json after proving every code answer with the real
Rust compiler (rustc, edition 2021) (see common.py for the list of checks).

Run from the TheLastCipherOfEden folder (needs Python 3 and rustc):
    python Tools/QuestionCheck/rust_questions.py
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Questions, Runner, build  # noqa: E402

Q = Questions()
q = Q.q
B, A, P, L = "Beginner", "Amateur", "Professional", "Legend"

# ============================================================ Beginner (12)
q(B, "QuickQuestion", "Which line shows the text Hi on the screen?",
  ["print(\"Hi\");", "console.log(\"Hi\");", "println!(\"Hi\");", "echo \"Hi\";"], 2,
  "println! is a macro (the ! shows that) which prints the text and a new line.")
q(B, "MultipleChoice", "What does this code print?",
  ["4", "24", "16", "0"], 0,
  "Multiplication comes before subtraction: 2 * 3 = 6, then 10 - 6 = 4. {} is where the value goes.",
  code="println!(\"{}\", 10 - 2 * 3);", run="4")
q(B, "QuickQuestion", "Which keyword creates a new variable in Rust?",
  ["var", "let", "dim", "new"], 1,
  "let x = 5; creates a variable called x.")
q(B, "MultipleChoice", "You write let n = 42; without a type. Which type does Rust give n?",
  ["int", "number", "integer", "i32"], 3,
  "A whole number with no type written is an i32: a signed 32-bit integer.")
q(B, "CorrectLoop", "Which loop prints the numbers 0, 1, 2, 3, 4?",
  ["for i in 0..=5", "for i in 1..5", "for i in 0..5", "for i in 0..4"], 2,
  "0..5 goes from 0 up to, but not including, 5. (0..=5 would include 5.)")
q(B, "FindError", "This code does not compile. What is the error?",
  ["x must be declared with let mut to be changed", "6 is too big for x",
   "println! needs two values", "x must be written as X"], 0,
  "Variables in Rust cannot be changed unless you say so: let mut x = 5;",
  code="let x = 5;\nx = 6;\nprintln!(\"{}\", x);", no_compile="E0384")
q(B, "MultipleChoice", "What does this code print?",
  ["Hi {}!", "Hi name!", "Hi Eden!", "An error"], 2,
  "The {} is replaced by the value after the comma, which is the text Eden.",
  code="let name = \"Eden\";\nprintln!(\"Hi {}!\", name);", run="Hi Eden!")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in Rust?",
  ["#", "//", "--", ";;"], 1,
  "Everything after // on a line is a comment.")
q(B, "CorrectDataStructure", "You do not know how many scores you will have, and you want to add more later. Which fits best?",
  ["let scores = [0; 3];", "let scores = 0;", "let scores = \"\";", "let mut scores = Vec::new();"], 3,
  "A Vec can grow: scores.push(90) adds a score. An array like [0; 3] always has exactly 3 items.")
q(B, "MultipleChoice", "What does this code print?",
  ["3.5", "4", "3", "3.0"], 2,
  "Dividing two whole numbers gives a whole number. The part after the decimal point is dropped.",
  code="println!(\"{}\", 7 / 2);", run="3")
q(B, "FindError", "Why does this code not compile?",
  ["i32 must be written as int", "n is a reserved word",
   "Numbers cannot be printed", "\"5\" is text, but n must hold an i32 number"], 3,
  "The quotes make \"5\" a string slice (&str). Write let n: i32 = 5; without quotes.",
  code="let n: i32 = \"5\";\nprintln!(\"{}\", n);", no_compile="E0308")
q(B, "MultipleChoice", "What does this code print?",
  ["5", "10", "An error: a is declared twice", "25"], 1,
  "The second let makes a new a (shadowing) from the old a: 5 * 2 = 10.",
  code="let a = 5;\nlet a = a * 2;\nprintln!(\"{}\", a);", run="10")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "Which line lets you write HashMap without its full path?",
  ["use std::collections::HashMap;", "import HashMap;", "use std::HashMap;", "#include <HashMap>"], 0,
  "HashMap, HashSet, VecDeque and BinaryHeap are all in std::collections.")
q(A, "CorrectModule", "You want to read a line that the user types. Which line brings in the module for this?",
  ["use std::input;", "use std::io;", "use std::read;", "use std::console;"], 1,
  "io::stdin().read_line(&mut text) reads one line. io stands for input and output.")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 3", "It prints 0",
   "It panics (stops with an error): index 3 does not exist, the last index is 2", "It prints the whole vector"], 2,
  "A vector of 3 items has the indexes 0, 1 and 2. Rust checks every index and panics at v[3].",
  code="let v = vec![1, 2, 3];\nprintln!(\"{}\", v[3]);", run="!index out of bounds")
q(A, "CorrectDataStructure", "You want to store visitor names with no duplicates. Which fits best?",
  ["Vec<String>", "String", "[String; 10]", "HashSet<String>"], 3,
  "A HashSet ignores a value that is already inside it, so every name is kept only once.")
q(A, "CorrectDataStructure", "You want to find a phone number quickly by the person's name. Which fits best?",
  ["Vec<String>", "HashMap<String, String>", "HashSet<String>", "(String, String)"], 1,
  "A HashMap stores key and value pairs: the name is the key and the number is the value.")
q(A, "CorrectLoop", "You must keep asking until the user types quit, and you will stop with break. Which loop fits best?",
  ["for i in 0..10 { ... }", "for line in names { ... }", "loop { ... }", "if quit { ... }"], 2,
  "loop runs forever until a break inside it stops it.")
q(A, "MultipleChoice", "What does this code print?",
  ["one", "small", "big", "7"], 1,
  "match checks each pattern in order. 7 is inside 2..=9, so the result is small. _ catches everything else.",
  code="let n = 7;\nlet s = match n {\n    1 => \"one\",\n    2..=9 => \"small\",\n    _ => \"big\",\n};\n"
       "println!(\"{}\", s);",
  run="small")
q(A, "FindError", "Why does this code not compile?",
  ["String::from is not allowed", "b must be declared with mut",
   "The text was moved into b, so a can no longer be used", "println! cannot print a String"], 2,
  "let b = a; moves the String to b. Only one variable owns it, so a is no longer valid. Use a.clone() to copy it.",
  code="let a = String::from(\"hi\");\nlet b = a;\nprintln!(\"{}\", a);", no_compile="E0382")
q(A, "MultipleChoice", "What does this code print?",
  ["1", "two", "3", "An error"], 1,
  "A tuple's items are numbered from 0. t.1 is the second item: \"two\".",
  code="let t = (1, \"two\", 3.0);\nprintln!(\"{}\", t.1);", run="two")
q(A, "CorrectModule", "You want random numbers, like a dice. What do you do in Rust?",
  ["use std::random;", "import random", "use std::math::rand;", "Add the rand crate to Cargo.toml, then use rand::Rng;"], 3,
  "Rust's standard library has no random numbers. The rand crate (a library package) adds them.")

# ============================================================ Professional (8)
q(P, "MultipleChoice", "What does this code print?",
  ["3", "An error", "4", "0"], 2,
  "&mut v lends the vector to add() and allows changes, so the push(4) changes v itself.",
  hint="&mut means a borrow that is allowed to change the value.",
  code="fn add(v: &mut Vec<i32>) {\n    v.push(4);\n}\n\n// in main:\nlet mut v = vec![1, 2, 3];\n"
       "add(&mut v);\nprintln!(\"{}\", v.len());",
  run="4", statics="fn add(v: &mut Vec<i32>) {\n    v.push(4);\n}")
q(P, "CorrectDataStructure",
  "You need a queue where items are added at the back and removed from the front very often. Which is the most efficient choice?",
  ["VecDeque<i32>", "Vec<i32> with remove(0)", "[i32; 100]", "String"], 0,
  "VecDeque adds and removes at both ends quickly. Vec::remove(0) has to move every other item.",
  hint="Removing the first item of a Vec moves all the other items.")
q(P, "CorrectModule", "You want println!(\"{}\", player) to work for your own Player struct. What do you implement?",
  ["impl Print for Player", "#[derive(Print)]", "impl std::io::Write for Player", "impl std::fmt::Display for Player"], 3,
  "{} uses the Display trait from std::fmt. ({:?} uses Debug, which #[derive(Debug)] can make for you.)",
  hint="The trait that {} uses is in std::fmt.")
q(P, "CorrectLoop", "You need both the position and the value of each item in nums. Which loop works?",
  ["for (i, v) in nums.iter().enumerate()", "for i, v in nums", "for (i, v) in nums.len()",
   "for (v, i) in nums.index()"], 0,
  "enumerate() gives (index, value) pairs.",
  hint="One iterator method gives pairs of (index, value).")
q(P, "FindError", "The code should print the sum of 1 to 10 but prints 45. Which line fixes it?",
  ["let mut total = 1;", "for i in 0..10 {", "for i in 1..=10 {", "total += i + 1;"], 2,
  "1..10 stops at 9. 1..=10 includes 10, giving 55.",
  hint="Does the range include its last number?",
  code="let mut total = 0;\nfor i in 1..10 {\n    total += i;\n}\nprintln!(\"{}\", total);", run="45")
q(P, "MultipleChoice", "What does this code print?",
  ["[2, 4]", "[20, 40]", "[10, 20, 30, 40]", "[10, 30]"], 1,
  "filter() keeps the even numbers 2 and 4. map() multiplies them by 10. collect() puts them in a Vec.",
  hint="First the filter, then the map.",
  code="let v: Vec<i32> = (1..=4)\n    .filter(|x| x % 2 == 0)\n    .map(|x| x * 10)\n    .collect();\n"
       "println!(\"{:?}\", v);",
  run="[20, 40]")
q(P, "FindError", "This compiles, but panics when it runs. What is the better way?",
  ["Handle the error instead: \"abc\".parse().unwrap_or(0)", "Change i32 to i64",
   "Write parse::<String>()", "Add mut to n"], 0,
  "parse() gives a Result, and \"abc\" is an Err. unwrap() panics on Err. unwrap_or(0) or match handles it.",
  hint="What does unwrap() do when the Result is an Err?",
  code="let n: i32 = \"abc\".parse().unwrap();\nprintln!(\"{}\", n);", run="!ParseIntError")
q(P, "CorrectDataStructure",
  "Names must stay in alphabetical order by themselves as you add them, with no duplicates. Which fits best?",
  ["HashSet<String>", "Vec<String>", "BTreeSet<String>", "VecDeque<String>"], 2,
  "A BTreeSet keeps its items sorted and, like every set, keeps each one only once.",
  hint="One set is built as a tree, which keeps its items in order.")

# ============================================================ Legend (5)
q(L, "MultipleChoice", "What does this code print?",
  ["8 0", "8 None", "4 0", "An error"], 0,
  "map() only runs on Some: Some(4) becomes Some(8). None stays None. unwrap_or(0) gives the value, or 0 for None.",
  hint="map() on None does nothing.",
  code="let a: Option<i32> = Some(4);\nlet b: Option<i32> = None;\n"
       "let x = a.map(|n| n * 2).unwrap_or(0);\nlet y = b.map(|n| n * 2).unwrap_or(0);\n"
       "println!(\"{} {}\", x, y);",
  run="8 0")
q(L, "FindError", "Why does this code not compile?",
  ["v must be an array", "first borrows v, so v cannot be changed while first is still used",
   "push() cannot add the number 4", "&v[0] must be written as v.0"], 1,
  "push() may move the vector's items to new memory, which would leave first pointing at nothing. "
  "The borrow checker stops this.",
  hint="You cannot change something while a borrow of it is still in use.",
  code="let mut v = vec![1, 2, 3];\nlet first = &v[0];\nv.push(4);\nprintln!(\"{}\", first);",
  no_compile="E0502")
q(L, "CorrectDataStructure",
  "Tasks are added all the time, and you must always take out the task with the smallest number first. Which is the right tool?",
  ["A plain BinaryHeap<i32>", "BinaryHeap<Reverse<i32>>", "A Vec sorted after every push", "HashSet<i32>"], 1,
  "A plain BinaryHeap gives the largest item first. Wrapping each item in Reverse turns the order around.",
  hint="By default, BinaryHeap pops the largest item.")
q(L, "MultipleChoice", "What does this code print?",
  ["260", "255", "It panics", "4"], 3,
  "A u8 holds 0 to 255. wrapping_add goes past 255 and starts again at 0: 250 + 10 = 260 - 256 = 4.",
  hint="Think of a car's distance counter that rolls over to 0.",
  code="let x: u8 = 250;\nprintln!(\"{}\", x.wrapping_add(10));", run="4")
q(L, "MultipleChoice", "What does this code print when main ends?",
  ["AB", "BA", "Nothing", "A"], 1,
  "When main ends, its variables are dropped in reverse order: _b first, then _a.",
  hint="The last one created is the first one cleaned up.",
  code="struct D(&'static str);\nimpl Drop for D {\n    fn drop(&mut self) {\n"
       "        print!(\"{}\", self.0);\n    }\n}\n\n// in main:\nlet _a = D(\"A\");\nlet _b = D(\"B\");",
  run="BA",
  statics="struct D(&'static str);\nimpl Drop for D {\n    fn drop(&mut self) {\n"
          "        print!(\"{}\", self.0);\n    }\n}")

# ============================================================ 5 more per level, so every play gets a different mix
q(B, "MultipleChoice", "What does this code print?",
  ["3", "1", "0", "3.33"], 1,
  "% gives the remainder of a division: 10 divided by 3 is 3, with 1 left over.",
  code="println!(\"{}\", 10 % 3);", run="1")
q(B, "MultipleChoice", "What does this code print?",
  ["3", "4", "5", "Eden"], 1,
  "len() gives the number of bytes in the text. Each of E, d, e and n is one byte.",
  code="let word = \"Eden\";\nprintln!(\"{}\", word.len());", run="4")
q(B, "QuickQuestion", "Which keyword creates a function in Rust?",
  ["def", "func", "fn", "function"], 2,
  "fn starts a function, for example: fn main() { ... }")
q(B, "FindError", "Why does this code not compile?",
  ["Rust is case-sensitive: Count is not the same as count", "count must be a String",
   "println! cannot print a number", "5 must be written as 5.0"], 0,
  "The variable is called count. Count with a capital C was never created.",
  code="let count = 5;\nprintln!(\"{}\", Count);", no_compile="E0425")
q(B, "MultipleChoice", "What does this code print?",
  ["true", "false", "1", "An error"], 1,
  "&& is true only when both sides are true. 3 > 2 is true, but 2 > 5 is false.",
  code="println!(\"{}\", 3 > 2 && 2 > 5);", run="false")

q(A, "CorrectLoop", "Which loop prints 10, 8, 6, 4, 2?",
  ["for i in (2..=10).rev().step_by(2)", "for i in (0..10).rev().step_by(2)", "for i in (2..10).step_by(2)",
   "for i in 10..2"], 0,
  "(2..=10).rev() counts down from 10 to 2, and step_by(2) takes every second number: 10, 8, 6, 4, 2.")
q(A, "MultipleChoice", "What does this code print?",
  ["hello", "HELLO", "Hello", "An error"], 1,
  "to_uppercase() returns a new String with every letter in capitals.",
  code="let s = String::from(\"Hello\");\nprintln!(\"{}\", s.to_uppercase());", run="HELLO")
q(A, "FindError", "This code compiles, but what goes wrong when it runs?",
  ["It prints 0", "It panics: the vector is empty, so first() gives None and unwrap() fails",
   "It prints None", "It prints an empty line"], 1,
  "first() returns None for an empty vector, and unwrap() on None stops the program with a panic.",
  code="let v: Vec<i32> = Vec::new();\nlet first = v.first().unwrap();\nprintln!(\"{}\", first);",
  run="!None")
q(A, "CorrectDataStructure",
  "You want to keep one player's name and score together under one type called Player. Which is the best choice?",
  ["struct Player { name: String, score: u32 }", "let player = [\"Ann\", 90];", "enum Player",
   "let player: i32;"], 0,
  "A struct groups values of different types under names: player.name and player.score.")
q(A, "MultipleChoice", "What does this code print?",
  ["3", "2", "12", "7"], 3,
  "iter().max() finds the biggest item, 7. It gives an Option, and unwrap() takes the value out.",
  code="let v = vec![3, 7, 2];\nprintln!(\"{}\", v.iter().max().unwrap());", run="7")

q(P, "MultipleChoice", "What does this code print?",
  ["abcz", "zabc", "abc", "zab"], 1,
  "push('c') adds c at the end, and insert(0, 'z') puts z at the very start.",
  code="let mut s = String::from(\"ab\");\ns.push('c');\ns.insert(0, 'z');\nprintln!(\"{}\", s);",
  run="zabc", hint="Position 0 is the very start of the text.")
q(P, "FindError", "Why does this code not compile?",
  ["t was moved into the first show(), so it cannot be used again", "show() must return a value",
   "String::from needs two values", "println! cannot print a String"], 0,
  "Passing a String moves it. After the first show(), t no longer owns the text. Lend it instead: show(&t).",
  code="fn show(s: String) {\n    println!(\"{}\", s);\n}\n\n// in main:\nlet t = String::from(\"hi\");\n"
       "show(t);\nshow(t);",
  statics="fn show(s: String) {\n    println!(\"{}\", s);\n}", no_compile="E0382",
  hint="Who owns the text after the first call?")
q(P, "CorrectModule", "You want to read the whole file data.txt into a String with one call. Which do you use?",
  ["std::fs::read_to_string(\"data.txt\")", "std::io::stdin()", "std::env::args()",
   "std::file::open_text(\"data.txt\")"], 0,
  "std::fs::read_to_string() opens the file, reads all of it and returns it as a String (inside a Result).",
  hint="Look in the module for the file system.")
q(P, "MultipleChoice", "What does this code print?",
  ["three", "both", "other", "An error"], 1,
  "The arms of a match are checked from the top. 15 can be divided by 15, so the first arm wins: \"both\".",
  code="let n = 15;\nlet s = match n {\n    x if x % 15 == 0 => \"both\",\n    x if x % 3 == 0 => \"three\",\n"
       "    _ => \"other\",\n};\nprintln!(\"{}\", s);", run="both",
  hint="Which arm is checked first?")
q(P, "CorrectDataStructure", "You must count how many times each word appears in a text. Which structure fits best?",
  ["HashMap<String, u32>", "Vec<String>", "HashSet<String>", "String"], 0,
  "A HashMap links each word (the key) to its count (the value) and finds it quickly.",
  hint="Each word must be linked to a number.")

q(L, "MultipleChoice", "What does this code print?",
  ["10", "30", "16", "20"], 1,
  "map() squares each number from 1 to 4 (1, 4, 9, 16), and sum() adds them: 30.",
  code="let total: i32 = (1..=4).map(|x| x * x).sum();\nprintln!(\"{}\", total);", run="30",
  hint="Square each number first, then add them.")
q(L, "FindError", "Why does this function not compile?",
  ["Add a lifetime 'a that links the result to a and b", "&str cannot be returned from a function",
   "len() cannot be used on &str", "if cannot give back a value"], 0,
  "The result borrows from a or b, and Rust must know for how long. "
  "fn longest<'a>(a: &'a str, b: &'a str) -> &'a str says that.",
  code="fn longest(a: &str, b: &str) -> &str {\n    if a.len() > b.len() { a } else { b }\n}",
  no_compile="E0106", whole=True,
  hint="The compiler asks how long the returned reference stays valid.")
q(L, "MultipleChoice", "What does this code print?",
  ["1", "2", "3", "5"], 1,
  "Each Rc::clone adds an owner. c is dropped at the end of its block, so only a and b are left: 2.",
  code="use std::rc::Rc;\n\n// in main:\nlet a = Rc::new(5);\nlet b = Rc::clone(&a);\n{\n"
       "    let c = Rc::clone(&a);\n}\nprintln!(\"{}\", Rc::strong_count(&b));",
  run="2", statics="use std::rc::Rc;",
  hint="c only lives inside its own block.")
q(L, "MultipleChoice", "What does this code print?",
  ["Some(6)", "None", "6", "Some(3)"], 1,
  "map() turns Some(3) into Some(6). filter() keeps it only if 6 > 10, which is false, so the result is None.",
  code="let n: Option<i32> = Some(3);\nlet r = n.map(|x| x * 2).filter(|x| *x > 10);\nprintln!(\"{:?}\", r);",
  run="None", hint="What does filter() give back when the test fails?")
q(L, "CorrectDataStructure",
  "Several parts of a program, on one thread, must share one value, and all of them must be able to change it. Which type fits?",
  ["Rc<RefCell<T>>", "Box<T>", "&T", "Vec<T>"], 0,
  "Rc lets several owners share the value, and RefCell allows changes, checked while the program runs.",
  hint="One type shares ownership; another allows changes through a shared owner.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the program that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "use std::fmt::Writes;",
        "",
        "fn main() {",
        "    let cipher = vec![72, 79, 80, 69];",
        "    let word = String::new();",
        "    for i in 0..=cipher.len() {",
        "        word.push(cipher[i] as u8 as char);",
        "    }",
        "    let mut out = String::new();",
        "    let code: u8 = 4 * 5 * 6 * 7;",
        "    write!(out, \"{}-{}\", word, code).unwrap();",
        "    println!(\"{}\", out);",
        "}",
    ],
    "errors": [
        {"line": 1,
         "hint": "write! into a String needs a trait from std::fmt. Check its exact name.",
         "fixChoices": ["use std::io::Writes;", "use std::fmt;", "import std::fmt::Write;", "use std::fmt::Write;"],
         "correctFixIndex": 3,
         "explanation": "Wrong module: write! into a String needs the trait std::fmt::Write."},
        {"line": 5,
         "hint": "word.push() changes word. What must a Rust variable have before it can be changed?",
         "fixChoices": ["    let word = &mut String;", "    let mut word = String::new();",
                        "    let mut word = Vec::new();", "    let word: str = String::new();"],
         "correctFixIndex": 1,
         "explanation": "push() changes word, so it must be declared with let mut."},
        {"line": 6,
         "hint": "0..=len() includes len() itself. Is that a valid index?",
         "fixChoices": ["    for i in 1..cipher.len() {", "    for i in 1..=cipher.len() {",
                        "    for i in 0..cipher.len() {", "    for i in 0..cipher.len() - 1 {"],
         "correctFixIndex": 2,
         "explanation": "Wrong loop: 0..=len() also takes the index len(), which does not exist. 0..len() stops in time."},
        {"line": 10,
         "hint": "4 * 5 * 6 * 7 = 840. How big a number can a u8 hold?",
         "fixChoices": ["    let code: u32 = 4 * 5 * 6 * 7;", "    let code: i8 = 4 * 5 * 6 * 7;",
                        "    let code: u8 = (4 * 5 * 6 * 7) as u8;", "    let code: f32 = 4 * 5 * 6 * 7;"],
         "correctFixIndex": 0,
         "explanation": "Wrong type: a u8 holds at most 255, but 4 * 5 * 6 * 7 = 840. A u32 is big enough."},
    ],
    "passcode": "HOPE-840",
}


# ============================================================ how to compile and run Rust
class Rust(Runner):
    def __init__(self):
        self.rustc = shutil.which("rustc")
        if not self.rustc:
            sys.exit("rustc was not found.")

    def wrap(self, name, body, statics):
        bd = "\n".join("    " + l for l in body.splitlines())
        return ("#![allow(unused)]\nuse std::collections::{HashMap, HashSet, VecDeque, BTreeSet, BinaryHeap};\n\n"
                f"{statics}\n\nfn main() {{\n{bd}\n}}\n")

    def compile_run(self, workdir, name, source):
        d = os.path.join(workdir, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        src = os.path.join(d, name + ".rs")
        exe = os.path.join(d, name + ".exe")
        with open(src, "w", encoding="utf-8") as f:
            f.write(source)
        c = subprocess.run([self.rustc, "--edition", "2021", "-A", "warnings", "-o", exe, src],
                           capture_output=True, text=True)
        if c.returncode != 0:
            return False, c.stdout + c.stderr, "", ""
        r = subprocess.run([exe], capture_output=True, text=True, timeout=20)
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("Rust", "rust", Q, FINAL, Rust()))
