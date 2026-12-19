from authoring import Q, OL

# ---- methods ---------------------------------------------------------------------------------------------------------------
Q("R3-04", "Fill in the blank with the keyword that gives a value back from the method.", code="static int doubleIt(int n) {\n    ___ n * 2;\n}\n\n// in main:\nSystem.out.println(doubleIt(4));", out="8",
  right="return", wrong=["print", "give", "yield"],
  hint="The value must go back to the line that called the method.",
  why="return sends the value back to the caller, so println(doubleIt(4)) shows 8.")
Q("R3-05", "Fill in the blank with the parameter list of a method that adds two numbers.", code="static int add(___) {\n    return a + b;\n}\n\n// in main:\nSystem.out.println(add(2, 3));", out="5",
  right="int a, int b", wrong=["a, b", "int a; int b", "int a int b"],
  hint="Java needs the type of every parameter, and the parameters are separated by a comma.",
  why="Each parameter has its own type: int a, int b. The parameters are separated by a comma.")
Q("R3-12", "This code does not compile. What is the error?", code="static int area(int width, int height) {\n    return width * height;\n}\n\n// in main:\nSystem.out.println(area(5));",
  right="The method needs two arguments, but it is called with one", wrong=["The method must be defined after the call", "return cannot be used with a multiplication", "area must be written with a capital letter"],
  hint="Compare the number of parameters with the number of values in the call.",
  why="area has two parameters, so the call needs two arguments. The compiler reports that the method cannot be applied to the given types.")

# ---- strings ---------------------------------------------------------------------------------------------------------------
Q("R3-14", "What does this code print?", code='System.out.println("eden".toUpperCase());',
  right="EDEN", wrong=["Eden", "eden", "EDEn"], verify={"mode": "stdout"},
  hint="The method name says what happens to the letters.",
  why="toUpperCase() returns the text with every letter in capitals: EDEN.")
Q("R3-15", "Fill in the blank with the index of the first character of the text.", code='String word = "Eden";\nSystem.out.println(word.charAt(___));', out="E",
  right="0", wrong=["1", "-1", "4"],
  hint="Counting in Java starts at zero.",
  why="The first character has the index 0. The indexes -1 and 4 do not exist in a text of four characters.")
Q("R3-16", "Fill in the blank with the classic method that removes the spaces at the start and the end of a text.", code='String name = "  Mia  ";\nSystem.out.println(name.___() + "!");', out="Mia!",
  right="trim", wrong=["cut", "clean", "remove"],
  hint="The method name is the English word for tidying the edges of something.",
  why="trim() removes spaces from both ends of a String, so the program prints Mia!.")
Q("R3-17", "Fill in the blank with the method that replaces a word in the text.", code='String text = "I like cats";\nSystem.out.println(text.___("cats", "dogs"));', out="I like dogs",
  right="replace", wrong=["change", "swap", "substitute"],
  hint="The method takes the old word first and the new word second.",
  why='replace("cats", "dogs") returns a new String in which cats is changed to dogs.')
Q("R3-22", "This code compiles, but it crashes when it runs. What is the error?", code='String word = "Eden";\nSystem.out.println(word.charAt(4));',
  right="The text has the indexes 0 to 3, so the index 4 does not exist", wrong=["charAt must be written with a capital A", "The index must be a String", "charAt works only with a negative index"],
  hint="Count the characters and remember that the first index is 0.",
  why="Eden has four characters with the indexes 0, 1, 2 and 3. The index 4 throws a StringIndexOutOfBoundsException.")

# ---- collections -----------------------------------------------------------------------------------------------------------
Q("R3-26", "Fill in the blank with the method that adds an item at the end of the list.",
  code="ArrayList<Integer> scores = new ArrayList<>();\nscores.add(10);\nscores.add(20);\nscores.___(30);\nSystem.out.println(scores);", out="[10, 20, 30]",
  right="add", wrong=["append", "push", "insert"],
  hint="The method name is a very short English verb.",
  why="add() adds one item at the end of an ArrayList. The other names do not exist in the class.")
Q("R3-31", "What does this code print?",
  code='ArrayList<String> names = new ArrayList<>();\nnames.add("Mia");\nnames.add("Leo");\nnames.remove(0);\nnames.add("Ana");\nSystem.out.println(names);',
  right="[Leo, Ana]", wrong=["[Mia, Leo, Ana]", "[Mia, Ana]", "[Leo, Mia, Ana]"],
  hint="remove(0) removes the item at index 0.",
  why="Mia is removed, because it is at index 0. Then Ana is added at the end, so the list is [Leo, Ana].")
Q("R3-32", "What does this code print?", code='String[] names = {"Mia", "Leo", "Ana"};\nfor (int i = 0; i < names.length; i++) {\n    System.out.println(i + " " + names[i]);\n}',
  right="0 Mia 1 Leo 2 Ana", wrong=["1 Mia 2 Leo 3 Ana", "Mia 0 Leo 1 Ana 2", "0 Mia 0 Leo 0 Ana"],
  hint="The loop variable i is the position of the item. Counting starts at 0.",
  why="The loop prints each position with its item, starting at 0, so the lines are 0 Mia, 1 Leo and 2 Ana.")

# ---- put the lines in order ------------------------------------------------------------------------------------------------
OL("R3-33", "Put the lines in the right order so that the program prints Strong.",
   ["int level = 7;", "if (level > 5) {", '    System.out.println("Strong");', "}"], out="Strong",
   hint="A variable must exist before a condition can use it, and the closing brace ends the if block.",
   why="The variable level is created first, then the if statement tests it, and the print line belongs inside the braces.")
OL("R3-34", "Put the lines in the right order so that the program prints Hello.",
   ["static String greet() {", '    return "Hello";', "}", "System.out.println(greet());"], out="Hello",
   hint="A method is written first, with its closing brace, and then it is called.",
   why="The method is defined first, with its body inside the braces. The call that prints its result comes last.")
OL("R3-35", "Put the lines in the right order so that the program prints [0, 1].",
   ["ArrayList<Integer> items = new ArrayList<>();", "for (int n = 0; n < 2; n++) {", "    items.add(n);", "}", "System.out.println(items);"], out="[0, 1]",
   hint="The list must exist before the loop adds items to it, and it is printed after the loop.",
   why="The empty list is created first, the loop fills it, and print comes after the loop so that it shows the finished list.")
OL("R3-36", "Put the lines in the right order so that the program prints Hello, Eden.",
   ['String name = "Eden";', 'String greeting = "Hello, " + name;', "System.out.println(greeting);"], out="Hello, Eden",
   hint="Each line uses a name that an earlier line created.",
   why="name is created first, greeting is built from it, and the greeting is printed last.")
OL("R3-37", "Put the lines in the right order so that the program prints 7.",
   ["int total = 0;", "for (int n : new int[] {3, 4}) {", "    total += n;", "}", "System.out.println(total);"], out="7",
   hint="The total starts before the loop, and it is printed after the loop.",
   why="total is set to 0 once, the loop adds each number, and print shows the final sum after the loop.")
OL("R3-38", "Put the lines in the right order so that the program prints 10.",
   ["static int doubleIt(int n) {", "    return n * 2;", "}", "int result = doubleIt(5);", "System.out.println(result);"], out="10",
   hint="The method is defined, then called, and then its result is printed.",
   why="The definition comes first, the call stores 10 in result, and println shows it.")
OL("R3-39", "Put the lines in the right order so that the program prints 2.",
   ["int[] numbers = {5, 2, 9};", "Arrays.sort(numbers);", "System.out.println(numbers[0]);"], out="2",
   hint="The array must be sorted before its first item is read.",
   why="After Arrays.sort() the array is {2, 5, 9}, so the first item numbers[0] is 2.")
OL("R3-40", "Put the lines in the right order so that the program prints 3.",
   ["int count = 0;", "while (count < 3) {", "    count++;", "}", "System.out.println(count);"], out="3",
   hint="The counter starts before the loop, changes inside it, and is printed after it.",
   why="count starts at 0, the loop raises it to 3, and println shows the final value after the loop ends.")
