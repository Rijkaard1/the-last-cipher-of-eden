from authoring import Q

Q("R0-03", "Which statement displays the greeting Hello, Eden on the screen?",
  right='println!("Hello, Eden");', wrong=['print("Hello, Eden")', 'println("Hello, Eden");', 'System.out.println("Hello, Eden");'],
  hint="In Rust the printing statement ends with an exclamation mark, because it is a macro.",
  why="println! is the macro that prints a line. The other forms belong to other languages or miss the exclamation mark.",
  verify={"mode": "template", "template": "{choice}", "expected": "Hello, Eden"})
Q("R0-08", "Which keyword starts a decision in Rust?",
  right="if", wrong=["when", "check", "decide"],
  hint="The keyword is only two letters long.",
  why="A decision starts with if, followed by a condition. Rust needs no round brackets around the condition.")
