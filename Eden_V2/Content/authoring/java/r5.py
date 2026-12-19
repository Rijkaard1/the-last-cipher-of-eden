from authoring import Q, OL

SWAP = "int t = nums[j]; nums[j] = nums[j + 1]; nums[j + 1] = t;"

# ---- sorting ---------------------------------------------------------------------------------------------------------------
Q("R5-01", "How many swaps does this bubble sort make?",
  code="int[] nums = {3, 2, 1};\nint swaps = 0;\nfor (int i = 0; i < nums.length; i++) {\n    for (int j = 0; j < nums.length - 1 - i; j++) {\n        if (nums[j] > nums[j + 1]) {\n            " + SWAP + "\n            swaps++;\n        }\n    }\n}\nSystem.out.println(swaps);",
  right="3", wrong=["1", "2", "6"], verify={"mode": "stdout"},
  hint="Follow the array after each swap: {3, 2, 1} becomes {2, 3, 1}, and so on.",
  why="The swaps are 3,2 then 3,1 then 2,1. Three swaps are needed for an array that is in the opposite order.")
Q("R5-02", "Which result does this code give?", code="Integer[] nums = {4, 9, 1};\nArrays.sort(nums, Collections.reverseOrder());\nSystem.out.println(Arrays.toString(nums));",
  right="[9, 4, 1]", wrong=["[1, 4, 9]", "[4, 9, 1]", "[9, 1, 4]"], verify={"mode": "stdout"},
  hint="Collections.reverseOrder() turns the usual order around.",
  why="Arrays.sort() puts the numbers in order, and the reverse comparator makes the order descending, from the largest to the smallest.")
Q("R5-03", "Fill in the blank with the method that sorts the array.", code="int[] nums = {5, 2, 8};\nArrays.___(nums);\nSystem.out.println(Arrays.toString(nums));", out="[2, 5, 8]",
  right="sort", wrong=["order", "sorted", "reverse"],
  hint="The method name is a short English verb.",
  why="Arrays.sort() sorts an array in place. The other names do not exist in the class Arrays.")
Q("R5-04", "Fill in the blank with the comparison that makes the bubble sort swap two neighbours.",
  code="int[] nums = {3, 1, 2};\nfor (int i = 0; i < nums.length - 1; i++) {\n    for (int j = 0; j < nums.length - 1 - i; j++) {\n        if (nums[j] ___ nums[j + 1]) {\n            " + SWAP + "\n        }\n    }\n}\nSystem.out.println(Arrays.toString(nums));", out="[1, 2, 3]",
  right=">", wrong=["<", "==", "!="],
  hint="Two neighbours must be swapped when the left one is bigger.",
  why="With > the bigger number moves to the right, so the array ends in ascending order. With < the array would end in descending order.")
Q("R5-05", "Which loop makes one pass of a bubble sort through the array nums?",
  code="int[] nums = {3, 1, 2};\n...\n    if (nums[j] > nums[j + 1]) {\n        " + SWAP + "\n    }\n}",
  right="for (int j = 0; j < nums.length - 1; j++)", wrong=["for (int j = 0; j <= nums.length; j++)", "for (int j = 1; j < nums.length - 1; j++)", "for (int j = 0; j < nums.length; j++)"],
  hint="Each round compares an item with the next one. The last item has no next one.",
  why="The loop must stop one place before the end because the code reads nums[j + 1]. Other loops miss a pair or read beyond the array.",
  verify={"mode": "template", "template": "int[] nums = {3, 1, 2};\n{choice} {\n    if (nums[j] > nums[j + 1]) {\n        " + SWAP + "\n    }\n}\nSystem.out.println(Arrays.toString(nums));", "expected": "[1, 2, 3]"})
Q("R5-06", "What does this code print?", code="int[] nums = {4, 1, 3};\nArrays.sort(nums);\nSystem.out.println(Arrays.toString(nums));",
  right="[1, 3, 4]", wrong=["[4, 1, 3]", "[4, 3, 1]", "[1, 4, 3]"],
  hint="Arrays.sort() puts the items in order, from the smallest to the largest.",
  why="Arrays.sort() changes the array itself, so it becomes {1, 3, 4}, and Arrays.toString() shows it as [1, 3, 4].")
Q("R5-07", "What does this code print?", code='String[] words = {"pear", "Zebra", "apple"};\nArrays.sort(words);\nSystem.out.println(Arrays.toString(words));',
  right="[Zebra, apple, pear]", wrong=["[apple, pear, Zebra]", "[pear, Zebra, apple]", "[Zebra, pear, apple]"],
  hint="Java compares the codes of the characters, and capital letters have smaller codes than small letters.",
  why="Every capital letter comes before every small letter, so Zebra is first. The small-letter words follow in alphabetical order.")
Q("R5-08", "What does this code print?", code="Integer[] nums = {-5, 2, -1, 4};\nArrays.sort(nums, Comparator.comparingInt(Math::abs));\nSystem.out.println(Arrays.toString(nums));",
  right="[-1, 2, 4, -5]", wrong=["[-5, -1, 2, 4]", "[-1, 2, -5, 4]", "[4, 2, -1, -5]"],
  hint="The comparator looks at the absolute value of each number, and the numbers are ordered by that result.",
  why="The absolute values are 1, 2, 4 and 5, so the order is -1, 2, 4, -5. The original numbers are kept.")
Q("R5-09", "This code should sort the array, but it prints [1, 1, 2]. What is the error?",
  code="int[] nums = {3, 1, 2};\nfor (int i = 0; i < nums.length - 1; i++) {\n    for (int j = 0; j < nums.length - 1 - i; j++) {\n        if (nums[j] > nums[j + 1]) {\n            nums[j] = nums[j + 1];\n            nums[j + 1] = nums[j];\n        }\n    }\n}\nSystem.out.println(Arrays.toString(nums));",
  right="The swap overwrites one item and loses its value", wrong=["The outer loop must start at 1", "The comparison must use ==", "The sort needs a second array"],
  verify={"mode": "stdout", "expected": "[1, 1, 2]"},
  hint="After the first assignment, what is left of the old value of nums[j]?",
  why="The first assignment destroys the old value, so the second assignment copies the new value back. A swap needs a helper variable.")
OL("R5-10", "Put the lines in the right order so that the first two numbers swap places.",
   ["int[] nums = {3, 1, 2};", "int t = nums[0];", "nums[0] = nums[1];", "nums[1] = t;", "System.out.println(Arrays.toString(nums));"], out="[1, 3, 2]",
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
  code="int[] nums = {2, 4, 6, 8, 10};\nint low = 0, high = nums.length - 1, target = 8;\nwhile (low <= high) {\n    int mid = (low + high) / 2;\n    if (nums[mid] == target) {\n        System.out.println(mid); break;\n    } else if (nums[mid] < target) {\n        low = ___;\n    } else {\n        high = mid - 1;\n    }\n}", out="3",
  right="mid + 1", wrong=["mid + 2", "high + 1", "nums.length"],
  hint="The middle item itself has already been checked, so the new bound starts after it.",
  why="After a middle item that is too small, the search continues from the next position, mid + 1. The other values skip the target or leave the array.")
Q("R5-14", "Which loop searches the array for the target and stops at the first match?",
  code="int[] nums = {4, 9, 7};\nint target = 7;\n...\n    if (nums[i] == target) {\n        System.out.println(i);\n        break;\n    }\n}",
  right="for (int i = 0; i < nums.length; i++)", wrong=["for (int i = 0; i < nums.length - 1; i++)", "for (int i = 1; i < nums.length - 1; i++)", "for (int i = nums.length; i > 0; i--)"],
  hint="The loop must visit every position, including the last one.",
  why="This loop visits all the positions 0, 1 and 2. The other loops miss the last item or start beyond the end of the array.",
  verify={"mode": "template", "template": "int[] nums = {4, 9, 7};\nint target = 7;\n{choice} {\n    if (nums[i] == target) {\n        System.out.println(i);\n        break;\n    }\n}", "expected": "2"})
Q("R5-15", "What does this code print?",
  code="static int find(int[] items, int target) {\n    for (int i = 0; i < items.length; i++) {\n        if (items[i] == target) return i;\n    }\n    return -1;\n}\n\n// in main:\nSystem.out.println(find(new int[] {5, 8, 3}, 3) + \" \" + find(new int[] {5, 8, 3}, 9));",
  right="2 -1", wrong=["3 -1", "2 0", "0 -1"],
  hint="The method returns the position of the target, or -1 when the target is not found.",
  why="The number 3 is at the position 2. The number 9 is not in the array, so the method returns -1.")
Q("R5-16", "Which positions does this binary search visit?",
  code="int[] nums = {1, 3, 5, 7, 9, 11, 13};\nint low = 0, high = 6;\nwhile (low <= high) {\n    int mid = (low + high) / 2;\n    System.out.print(mid + \" \");\n    if (nums[mid] == 11) break;\n    else if (nums[mid] < 11) low = mid + 1;\n    else high = mid - 1;\n}",
  right="3 5", wrong=["3 4 5", "6", "5"], verify={"mode": "stdout"},
  hint="The first middle position is (0 + 6) / 2.",
  why="The middle position 3 holds 7, which is too small, so low becomes 4. The next middle position is 5, which holds 11, and the search ends.")
Q("R5-17", "This binary search returns -1 for the number 5, although the number is in the array. Which line fixes it?",
  code="static int search(int[] nums, int target) {\n    int low = 0, high = nums.length - 1;\n    while (low < high) {\n        int mid = (low + high) / 2;\n        if (nums[mid] == target) return mid;\n        else if (nums[mid] < target) low = mid + 1;\n        else high = mid - 1;\n    }\n    return -1;\n}\n// in main:\nSystem.out.println(search(new int[] {1, 3, 5}, 5));",
  find="    while (low < high) {", out="2",
  right="    while (low <= high) {", wrong=["    while (low > high) {", "    while (low != high) {", "    while (low <= high - 1) {"],
  hint="Check what happens when low and high point to the same item.",
  why="With low < high the loop stops when only one item is left, without checking it. The condition low <= high also checks the last item.")
OL("R5-18", "Put the lines in the right order so that the program prints the new value of low.",
   ["int[] nums = {2, 4, 6, 8, 10};", "int low = 0, high = 4;", "int mid = (low + high) / 2;", "if (nums[mid] < 8) low = mid + 1;", "System.out.println(low);"], out="3",
   hint="The bounds must exist before the middle is calculated, and the middle before the comparison.",
   why="The array and the bounds are created, the middle is found, the comparison moves the lower bound, and println shows the result.")

# ---- errors ----------------------------------------------------------------------------------------------------------------
Q("R5-19", "What is the name of the exception that Java throws for an integer division by zero?",
  right="ArithmeticException", wrong=["ZeroDivisionError", "DivideException", "NumberFormatException"],
  hint="The name belongs to the family of errors in arithmetic.",
  why="Dividing an int by zero throws an ArithmeticException. A NumberFormatException is thrown for text that is not a number.",
  verify={"mode": "template", "template": 'try {\n    int x = 1 / 0;\n} catch ({choice} e) {\n    System.out.println("caught");\n}', "expected": "caught"})
Q("R5-20", "What does the try and catch construct do?",
  right="It runs code and handles an exception if one happens", wrong=["It repeats code until it succeeds", "It prevents every exception from happening", "It turns all exceptions into warnings that stop the program"],
  hint="One part tries something, and the other part reacts if it fails.",
  why="The code in try runs normally. If it throws the exception that catch names, the catch block runs and the program can go on.")
Q("R5-21", "Fill in the blank with the keyword that handles the exception.", code='try {\n    System.out.println(10 / 0);\n} ___ (ArithmeticException e) {\n    System.out.println("Cannot divide by zero");\n}', out="Cannot divide by zero",
  right="catch", wrong=["except", "handle", "else"],
  hint="Python uses another word, but Java uses the word that means to catch a ball.",
  why="Java uses catch to handle an exception. The word except belongs to Python.")
Q("R5-22", "What does this code print?", code='try {\n    int result = 10 / 0;\n    System.out.println("Done");\n} catch (ArithmeticException e) {\n    System.out.println("Cannot divide");\n}',
  right="Cannot divide", wrong=["Done", "Cannot divide Done", "An error"],
  hint="The exception happens before the line with Done.",
  why="The division throws the exception, so the rest of the try block is skipped and the catch block prints Cannot divide.")
Q("R5-23", "What does this code print?", code='static String test() {\n    try {\n        return "try";\n    } finally {\n        System.out.println("finally");\n    }\n}\n\n// in main:\nSystem.out.println(test());',
  right="finally try", wrong=["try", "try finally", "finally"],
  hint="The finally block always runs, even when return is used.",
  why="Before the method returns, the finally block runs and prints finally. Then the returned text try is printed by the last line.")
Q("R5-24", "This code still crashes. What is the error?", code='try {\n    int number = Integer.parseInt("abc");\n} catch (ArithmeticException e) {\n    System.out.println("Bad number");\n}',
  right="The handler catches ArithmeticException, but parseInt throws NumberFormatException", wrong=["parseInt cannot be used inside try", "The println line must come before try", "The text abc must be in square brackets"],
  hint="Compare the kind of exception that happens with the kind that the handler names.",
  why="Integer.parseInt(\"abc\") throws a NumberFormatException, but the handler only catches ArithmeticException, so the exception goes on and the program stops.")
Q("R5-25", "This code prints 30 without any message, although one score is not a number. What is the problem?",
  code='String[] scores = {"10", "20", "x"};\nint total = 0;\nfor (String s : scores) {\n    try {\n        total += Integer.parseInt(s);\n    } catch (NumberFormatException e) {\n    }\n}\nSystem.out.println(total);',
  right="The handler is empty, so the error is hidden and the program continues", wrong=["The loop must start at 1", "total must be a String", "The array must be sorted first"],
  verify={"mode": "stdout", "expected": "30"},
  hint="Look at what the handler does when the exception happens.",
  why="The empty catch block hides the exception. The wrong value is skipped silently, so nobody learns that the data is bad. The handler should report or log the problem.")
Q("R5-26", "This code crashes. What is the error?", code='int age = Integer.parseInt("twenty");\nSystem.out.println("Age: " + age);',
  right="parseInt cannot convert the text twenty, and the exception is not handled", wrong=["println cannot show a text and a number together", "age must be created before this line", "The text must be written in capital letters"],
  hint="Ask whether the text can be read as a number.",
  why="The text twenty contains no digits, so parseInt throws a NumberFormatException. User input should be checked or placed inside try and catch.")
Q("R5-27", "This code compiles, but it crashes when it runs. What is the error?", code='Scanner in = new Scanner(new java.io.File("missing_notes.txt"));\nSystem.out.println(in.nextLine());',
  right="The file does not exist, and the program does not handle the failure", wrong=["A file can only be opened for writing", "nextLine needs a number", "Scanner cannot be used with a File"],
  hint="Think about what the Scanner needs in order to succeed.",
  why="The constructor throws a FileNotFoundException for a file that is not there. The program should catch it or check that the file exists.")
Q("R5-28", "This code prints Error: null. Which line gives a helpful message?",
  code='static int withdraw(int balance, int amount) {\n    if (amount > balance) {\n        throw new IllegalArgumentException();\n    }\n    return balance - amount;\n}\n\n// in main:\ntry { withdraw(10, 50); }\ncatch (IllegalArgumentException e) { System.out.println("Error: " + e.getMessage()); }',
  find="        throw new IllegalArgumentException();", out="Error: Not enough money",
  right='        throw new IllegalArgumentException("Not enough money");', wrong=['        throw new IllegalArgumentException["Not enough money"];', '        throw "Not enough money";', '        throw new Exception("Not enough money");'],
  hint="The message belongs inside the brackets after the name of the exception.",
  why="IllegalArgumentException(\"Not enough money\") carries a message that the handler can print. The other forms are invalid or throw an exception that the handler does not catch.")

# ---- data handling ---------------------------------------------------------------------------------------------------------
Q("R5-29", "Which way reads a text file safely?",
  right="A try-with-resources block that opens the file and closes it by itself", wrong=["A while (true) loop that reads until an exception happens", "A static field that keeps the file open", "A println that shows the name of the file"],
  hint="One construct closes the file by itself, even when an exception happens.",
  why="The try-with-resources statement closes the file automatically when the block ends. A file that is opened and not closed can stay locked.")
Q("R5-30", "Which call opens a file for writing so that new text is added to the end and the old text is kept?",
  right='new FileWriter("log.txt", true)', wrong=['new FileWriter("log.txt")', 'new FileWriter("log.txt", false)', 'new FileReader("log.txt")'],
  hint="The second argument tells the writer whether to append.",
  why="The value true is the append mode. Without it, or with false, the old content is erased, and a FileReader can only read.",
  verify={"mode": "template", "template": 'import java.io.*;\ntry (FileWriter w0 = new FileWriter("log.txt")) { w0.write("a"); }\ntry (FileWriter w = {choice}) { w.write("b"); }\nSystem.out.println(new String(java.nio.file.Files.readAllBytes(java.nio.file.Paths.get("log.txt"))));', "expected": "ab"})
Q("R5-31", "Fill in the blank with the class that reads text from a file.",
  code='import java.io.*;\ntry (FileWriter w = new FileWriter("data.txt")) { w.write("hi"); }\ntry (BufferedReader r = new BufferedReader(new ___("data.txt"))) {\n    System.out.println(r.readLine());\n}', out="hi",
  right="FileReader", wrong=["FileWriter", "FileInput", "FileScanner"],
  hint="The class name says that it reads.",
  why="FileReader reads characters from a file. A FileWriter writes to a file, and the other names are not Java classes.")
Q("R5-32", "Fill in the blank with the method that splits a line into its parts.", code='String line = "Mia,90,Red";\nString[] parts = line.___(",");\nSystem.out.println(parts[1]);', out="90",
  right="split", wrong=["divide", "cut", "join"],
  hint="The method returns an array of the parts between the commas.",
  why='split(",") breaks the text at every comma and gives the array {"Mia", "90", "Red"}, so parts[1] is 90.')
Q("R5-35", "Which structure is best for finding a player quickly by an id number?",
  right="A HashMap that maps each id to its player", wrong=["An ArrayList that is searched from the start every time", "A HashSet of the player names", "An array of all the players"],
  hint="The id is used as a key to look up a value.",
  why="A HashMap finds a value by its key in almost constant time. A list would have to be searched item by item.")
Q("R5-36", "Which call gives the collection without the duplicate names of the list names?",
  right="new HashSet<>(names)", wrong=["new ArrayList<>(names)", "Collections.sort(names)", "names.size()"],
  hint="Think of the collection that keeps each value only once.",
  why="A HashSet keeps only one copy of each value, so new HashSet<>(names) removes the duplicates.",
  verify={"mode": "template", "template": 'ArrayList<String> names = new ArrayList<>(List.of("Ann", "Bo", "Ann"));\nSystem.out.println(({choice}).size());', "expected": "2"})
Q("R5-37", "What does this code print?",
  code='String[] words = {"a", "b", "a", "c", "a"};\nHashMap<String, Integer> counts = new HashMap<>();\nfor (String w : words) {\n    counts.put(w, counts.getOrDefault(w, 0) + 1);\n}\nSystem.out.println(counts.get("a") + " " + counts.size());',
  right="3 3", wrong=["3 5", "5 3", "2 3"],
  hint="The map has one key for each different word.",
  why="The word a appears three times, so counts.get(\"a\") is 3. There are three different words, so the map has three keys.")
Q("R5-38", "What does this code print?",
  code="ArrayList<Integer> evens = new ArrayList<>();\nArrayList<Integer> odds = new ArrayList<>();\nfor (int n = 1; n <= 5; n++) {\n    if (n % 2 == 0) { evens.add(n); } else { odds.add(n); }\n}\nSystem.out.println(evens + \" \" + odds);",
  right="[2, 4] [1, 3, 5]", wrong=["[1, 3, 5] [2, 4]", "[2, 4] [1, 3]", "[2, 4, 5] [1, 3]"],
  hint="The first list collects the numbers with no remainder when divided by 2.",
  why="The even numbers 2 and 4 go to evens. The odd numbers 1, 3 and 5 go to odds.")
Q("R5-39", "What does this code print?",
  code='String text = "Mia,90\\nLeo,75\\nAna,85";\nint total = 0;\nfor (String line : text.split("\\n")) {\n    total += Integer.parseInt(line.split(",")[1]);\n}\nSystem.out.println(total);',
  right="250", wrong=["165", "85", "90"],
  hint="The code adds the second part of every line.",
  why="The numbers 90, 75 and 85 are added. Their sum is 250.")
Q("R5-40", "This code crashes. What is the error?",
  code="ArrayList<Integer> nums = new ArrayList<>(List.of(1, 2, 3, 4));\nfor (int n : nums) {\n    if (n == 2) {\n        nums.remove(Integer.valueOf(n));\n    }\n}\nSystem.out.println(nums);",
  right="The list is changed while the loop goes through it", wrong=["remove cannot be used on numbers", "List.of cannot create a list of four items", "The loop variable n must be a String"],
  hint="Look at what the loop body does to the list that the loop is reading.",
  why="Changing a list during a for-each loop makes the iterator throw a ConcurrentModificationException. Use an iterator, removeIf, or loop over a copy.")
