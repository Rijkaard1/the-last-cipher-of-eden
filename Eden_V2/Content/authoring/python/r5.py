from authoring import Q, OL

# ---- sorting ---------------------------------------------------------------------------------------------------------------
Q("R5-01", "How many swaps does this bubble sort make?",
  code="nums = [3, 2, 1]\nswaps = 0\nfor i in range(len(nums)):\n    for j in range(len(nums) - 1 - i):\n        if nums[j] > nums[j + 1]:\n            nums[j], nums[j + 1] = nums[j + 1], nums[j]\n            swaps += 1\nprint(swaps)",
  right="3", wrong=["1", "2", "6"], verify={"mode": "stdout"},
  hint="Follow the list after each swap: [3, 2, 1] becomes [2, 3, 1], and so on.",
  why="The swaps are 3,2 then 3,1 then 2,1. Three swaps are needed for a list that is in the opposite order.")
Q("R5-02", "Which result does this code give?", code="print(sorted([4, 9, 1], reverse=True))",
  right="[9, 4, 1]", wrong=["[1, 4, 9]", "[4, 9, 1]", "[9, 1, 4]"], verify={"mode": "stdout"},
  hint="reverse=True turns the usual order around.",
  why="sorted() puts the numbers in order, and reverse=True makes the order descending, from the largest to the smallest.")
Q("R5-03", "Fill in the blank with the method that sorts the list itself.", code="nums = [5, 2, 8]\nnums.___()\nprint(nums)", out="[2, 5, 8]",
  right="sort", wrong=["sorted", "order", "reverse"],
  hint="One function returns a new list. The method that changes the list has a shorter name.",
  why="nums.sort() sorts the list in place. sorted(nums) is a function, not a method, and reverse() only turns the order around.")
Q("R5-04", "Fill in the blank with the comparison that makes the bubble sort swap two neighbours.",
  code="nums = [3, 1, 2]\nfor i in range(len(nums) - 1):\n    for j in range(len(nums) - 1 - i):\n        if nums[j] ___ nums[j + 1]:\n            nums[j], nums[j + 1] = nums[j + 1], nums[j]\nprint(nums)", out="[1, 2, 3]",
  right=">", wrong=["<", "==", "!="],
  hint="Two neighbours must be swapped when the left one is bigger.",
  why="With > the bigger number moves to the right, so the list ends in ascending order. With < the list would end in descending order.")
Q("R5-05", "Which loop makes one pass of a bubble sort through the list nums?",
  code="nums = [3, 1, 2]\n...\n    if nums[j] > nums[j + 1]:\n        nums[j], nums[j + 1] = nums[j + 1], nums[j]",
  right="for j in range(len(nums) - 1):", wrong=["for j in range(len(nums) + 1):", "for j in range(1, len(nums) - 1):", "for j in nums:"],
  hint="Each round compares an item with the next one. The last item has no next one.",
  why="The loop must stop one place before the end because the code reads nums[j + 1]. Other ranges miss a pair or read beyond the list.",
  verify={"mode": "template", "template": "nums = [3, 1, 2]\n{choice}\n    if nums[j] > nums[j + 1]:\n        nums[j], nums[j + 1] = nums[j + 1], nums[j]\nprint(nums)", "expected": "[1, 2, 3]"})
Q("R5-07", "What does this code print?", code='print(sorted(["pear", "Zebra", "apple"]))',
  right="['Zebra', 'apple', 'pear']", wrong=["['apple', 'pear', 'Zebra']", "['pear', 'Zebra', 'apple']", "['Zebra', 'pear', 'apple']"],
  hint="Python compares the codes of the characters, and capital letters have smaller codes than small letters.",
  why="Every capital letter comes before every small letter, so Zebra is first. The small-letter words follow in alphabetical order.")
Q("R5-08", "What does this code print?", code="print(sorted([-5, 2, -1, 4], key=abs))",
  right="[-1, 2, 4, -5]", wrong=["[-5, -1, 2, 4]", "[-1, 2, -5, 4]", "[4, 2, -1, -5]"],
  hint="The key function is applied to each number, and the numbers are ordered by that result.",
  why="The absolute values are 1, 2, 4 and 5, so the order is -1, 2, 4, -5. The original numbers are kept.")
Q("R5-09", "This code should sort the list, but it prints [1, 1, 2]. What is the error?",
  code="nums = [3, 1, 2]\nfor i in range(len(nums) - 1):\n    for j in range(len(nums) - 1 - i):\n        if nums[j] > nums[j + 1]:\n            nums[j] = nums[j + 1]\n            nums[j + 1] = nums[j]\nprint(nums)",
  right="The swap overwrites one item and loses its value", wrong=["The outer loop must start at 1", "The comparison must use ==", "The sort needs a second list"],
  verify={"mode": "stdout", "expected": "[1, 1, 2]"},
  hint="After the first assignment, what is left of the old value of nums[j]?",
  why="The first assignment destroys the old value, so the second assignment copies the new value back. A swap needs a tuple assignment or a helper variable.")
OL("R5-10", "Put the lines in the right order so that the smallest number moves to the first place.",
   ["nums = [3, 1, 2]", "smallest = nums.index(min(nums))", "nums[0], nums[smallest] = nums[smallest], nums[0]", "print(nums)"], out="[1, 3, 2]",
   hint="The position of the smallest number must be found before the swap, and the list is printed last.",
   why="The list is created, the index of its smallest item is found, the two items are swapped, and the result is printed.")

# ---- searching -------------------------------------------------------------------------------------------------------------
Q("R5-11", "Why does a binary search need a sorted list?",
  right="It decides which half to keep by comparing the target with the middle item", wrong=["It reads every item twice", "It can search numbers only", "It deletes the items that it has checked"],
  hint="Think about what the comparison with the middle item tells you.",
  why="In a sorted list, a target that is greater than the middle item can only be in the upper half. In an unsorted list this conclusion would be false.")
Q("R5-12", "A list has 100 items. How many steps does each search need in the worst case?",
  right="Linear search: 100 steps. Binary search: about 7 steps", wrong=["Linear search: 100 steps. Binary search: about 50 steps", "Linear search: 7 steps. Binary search: about 100 steps", "Linear search: 50 steps. Binary search: about 25 steps"],
  hint="A binary search halves the list at every step.",
  why="A linear search may look at every item. A binary search halves the list each time, and 100 can be halved about 7 times before one item is left.")
Q("R5-13", "Fill in the blank with the value that moves the lower bound after the middle item was too small.",
  code="nums = [2, 4, 6, 8, 10]\nlow, high = 0, len(nums) - 1\ntarget = 8\nwhile low <= high:\n    mid = (low + high) // 2\n    if nums[mid] == target:\n        print(mid)\n        break\n    elif nums[mid] < target:\n        low = ___\n    else:\n        high = mid - 1", out="3",
  right="mid + 1", wrong=["mid + 2", "high + 1", "len(nums)"],
  hint="The middle item itself has already been checked, so the new bound starts after it.",
  why="After a middle item that is too small, the search continues from the next position, mid + 1. The other values skip the target or leave the list.")
Q("R5-14", "Which loop searches the list for the target and stops at the first match?",
  code="nums = [4, 9, 7]\ntarget = 7\n...\n    if nums[i] == target:\n        print(i)\n        break",
  right="for i in range(len(nums)):", wrong=["for i in range(len(nums) - 1):", "for i in range(1, len(nums) - 1):", "for i in nums:"],
  hint="The loop must visit every position, including the last one.",
  why="range(len(nums)) gives all the positions 0, 1 and 2. The other loops miss the last item or use an item as a position.",
  verify={"mode": "template", "template": "nums = [4, 9, 7]\ntarget = 7\n{choice}\n    if nums[i] == target:\n        print(i)\n        break", "expected": "2"})
Q("R5-15", "What does this code print?",
  code="def find(items, target):\n    for i in range(len(items)):\n        if items[i] == target:\n            return i\n    return -1\n\nprint(find([5, 8, 3], 3), find([5, 8, 3], 9))",
  right="2 -1", wrong=["3 -1", "2 0", "0 -1"],
  hint="The function returns the position of the target, or -1 when the target is not found.",
  why="The number 3 is at the position 2. The number 9 is not in the list, so the function returns -1.")
Q("R5-16", "Which positions does this binary search visit?",
  code="nums = [1, 3, 5, 7, 9, 11, 13]\nlow, high = 0, 6\nwhile low <= high:\n    mid = (low + high) // 2\n    print(mid, end=\" \")\n    if nums[mid] == 11:\n        break\n    elif nums[mid] < 11:\n        low = mid + 1\n    else:\n        high = mid - 1",
  right="3 5", wrong=["3 4 5", "6", "5"], verify={"mode": "stdout"},
  hint="The first middle position is (0 + 6) // 2.",
  why="The middle position 3 holds 7, which is too small, so low becomes 4. The next middle position is 5, which holds 11, and the search ends.")
OL("R5-18", "Put the lines in the right order so that the program prints the new value of low.",
   ["nums = [2, 4, 6, 8, 10]", "low, high = 0, 4", "mid = (low + high) // 2", "if nums[mid] < 8:", "    low = mid + 1", "print(low)"], out="3",
   hint="The bounds must exist before the middle is calculated, and the middle before the comparison.",
   why="The list and the bounds are created, the middle is found, the comparison moves the lower bound, and print shows the result.")

# ---- errors ----------------------------------------------------------------------------------------------------------------
Q("R5-19", "What is the name of the error that Python raises for a division by zero?",
  right="ZeroDivisionError", wrong=["ZeroError", "DivideError", "ValueError"],
  hint="The name says what was divided and what was wrong.",
  why="Dividing a number by zero raises a ZeroDivisionError. A ValueError is raised for a value of the wrong kind, such as int('abc').",
  verify={"mode": "template", "template": "try:\n    1 / 0\nexcept {choice}:\n    print('caught')", "expected": "caught"})
Q("R5-20", "What does the try and except construct do?",
  right="It runs code and handles an error if one happens", wrong=["It repeats code until it succeeds", "It prevents every error from happening", "It turns all errors into warnings that stop the program"],
  hint="One part tries something, and the other part reacts if it fails.",
  why="The code in try runs normally. If it raises the error that except names, the except block runs and the program can go on.")
Q("R5-21", "Fill in the blank with the keyword that handles the error.", code='try:\n    print(10 / 0)\n___ ZeroDivisionError:\n    print("Cannot divide by zero")', out="Cannot divide by zero",
  right="except", wrong=["catch", "handle", "else"],
  hint="Other languages use catch, but Python uses another word.",
  why="Python uses except to handle an error. The word catch belongs to Java, C#, JavaScript and other languages.")
Q("R5-22", "What does this code print?", code='try:\n    result = 10 / 0\n    print("Done")\nexcept ZeroDivisionError:\n    print("Cannot divide")',
  right="Cannot divide", wrong=["Done", "Cannot divide Done", "An error"],
  hint="The error happens before the line with Done.",
  why="The division raises the error, so the rest of the try block is skipped and the except block prints Cannot divide.")
Q("R5-23", "What does this code print?", code='def test():\n    try:\n        return "try"\n    finally:\n        print("finally")\n\nprint(test())',
  right="finally try", wrong=["try", "try finally", "finally"],
  hint="The finally block always runs, even when return is used.",
  why="Before the function returns, the finally block runs and prints finally. Then the returned text try is printed by the last line.")
Q("R5-24", "This code still crashes. What is the error?", code='try:\n    number = int("abc")\nexcept ZeroDivisionError:\n    print("Bad number")',
  right="The handler catches ZeroDivisionError, but int('abc') raises ValueError", wrong=["int cannot be used inside try", "The print line must come before try", "The text abc must be in square brackets"],
  hint="Compare the kind of error that happens with the kind that the handler names.",
  why="int('abc') raises a ValueError, but the handler only catches ZeroDivisionError, so the error goes on and the program stops.")
Q("R5-25", "This code prints 30 without any message, although one score is not a number. What is the problem?",
  code='scores = [10, 20, "x"]\ntotal = 0\nfor s in scores:\n    try:\n        total += s\n    except TypeError:\n        pass\nprint(total)',
  right="The handler is empty, so the error is hidden and the program continues", wrong=["The loop must start at 1", "total must be a text", "The list must be sorted first"],
  verify={"mode": "stdout", "expected": "30"},
  hint="Look at what the handler does when the error happens.",
  why="pass hides the error. The wrong value is skipped silently, so nobody learns that the data is bad. The handler should report or log the problem.")
Q("R5-26", "This code crashes. What is the error?", code='age = int("twenty")\nprint("Age:", age)',
  right="int() cannot convert the text twenty, and the error is not handled", wrong=["print cannot show a text and a number together", "age must be created before this line", "The text must be written in capital letters"],
  hint="Ask whether the text can be read as a number.",
  why="The text twenty contains no digits, so int() raises a ValueError. User input should be checked or placed inside try and except.")
Q("R5-27", "This code crashes. What is the error?", code='with open("missing_notes.txt") as f:\n    print(f.read())',
  right="The file does not exist, and the program does not handle the failure", wrong=["A file can only be opened for writing", "read() needs a number", "with cannot be used together with open"],
  hint="Think about what open() needs in order to succeed.",
  why="open() raises a FileNotFoundError for a file that is not there. The program should catch it or check that the file exists.")
Q("R5-28", "This code prints Error: and nothing else. Which line gives a helpful message?",
  code='def withdraw(balance, amount):\n    if amount > balance:\n        raise ValueError\n    return balance - amount\n\ntry:\n    withdraw(10, 50)\nexcept ValueError as e:\n    print("Error:", e)',
  find="        raise ValueError", out="Error: Not enough money",
  right='        raise ValueError("Not enough money")', wrong=['        raise ValueError, "Not enough money"', '        raise "Not enough money"', '        raise Error("Not enough money")'],
  hint="The message belongs inside the brackets after the name of the error.",
  why="ValueError('Not enough money') carries a message that the handler can print. The other forms are invalid or name an error that does not exist.")

# ---- data handling ---------------------------------------------------------------------------------------------------------
Q("R5-29", "Which way reads a whole text file safely?",
  right='with open("notes.txt") as f: text = f.read()', wrong=['f = open("notes.txt"); text = f.read()', 'text = read("notes.txt")', 'text = open("notes.txt").close()'],
  hint="One construct closes the file by itself, even when an error happens.",
  why="The with statement closes the file automatically when the block ends. A file that is opened and not closed can stay locked.")
Q("R5-30", "Which call opens a file so that new text is added to the end and the old text is kept?",
  right='open("log.txt", "a")', wrong=['open("log.txt", "w")', 'open("log.txt", "r")', 'open("log.txt", "x")'],
  hint="The letter stands for the first letter of a word that means to add.",
  why='The mode "a" is the append mode. "w" erases the old content, "r" only reads, and "x" fails when the file already exists.',
  verify={"mode": "template", "template": "open('log.txt', 'w').write('a')\nwith {choice} as f:\n    f.write('b')\nprint(open('log.txt').read())", "expected": "ab"})
Q("R5-31", "Fill in the blank with the mode that opens the file for reading.", code='open("data.txt", "w").write("hi")\nwith open("data.txt", "___") as f:\n    print(f.read())', out="hi",
  right="r", wrong=["w", "a", "x"],
  hint="The letter is the first letter of the word read.",
  why='The mode "r" opens a file for reading. The modes "w", "a" and "x" are for writing.')
Q("R5-32", "Fill in the blank with the method that splits a line into its parts.", code='line = "Mia,90,Red"\nparts = line.___(",")\nprint(parts[1])', out="90",
  right="split", wrong=["join", "cut", "divide"],
  hint="The method returns a list of the parts between the commas.",
  why='split(",") breaks the text at every comma and gives the list [\'Mia\', \'90\', \'Red\'], so parts[1] is 90.')
Q("R5-34", "Which structure is best for records that each have a name and a score?",
  right="A list of dictionaries, such as [{'name': 'Mia', 'score': 90}]", wrong=["Two separate lists that must always be kept in the same order", "One long text with all the names and scores", "A set of numbers"],
  hint="Each record keeps two values together, and there are many records.",
  why="A list holds many records, and each dictionary keeps the name and the score of one record together.")
Q("R5-35", "Which structure is best for finding a player quickly by an id number?",
  right="A dictionary that maps each id to its player", wrong=["A list that is searched from the start every time", "A set of player names", "A tuple of all the players"],
  hint="The id is used as a key to look up a value.",
  why="A dictionary finds a value by its key in almost constant time. A list would have to be searched item by item.")
Q("R5-36", "Which call removes the duplicate names from the list names?",
  right="set(names)", wrong=["sorted(names)", "list(names)", "len(names)"],
  hint="Think of the collection that keeps each value only once.",
  why="A set keeps only one copy of each value, so set(names) removes the duplicates.",
  verify={"mode": "template", "template": "names = ['Ann', 'Bo', 'Ann']\nprint(len({choice}))", "expected": "2"})
Q("R5-37", "What does this code print?", code='words = ["a", "b", "a", "c", "a"]\ncounts = {}\nfor w in words:\n    counts[w] = counts.get(w, 0) + 1\nprint(counts["a"], len(counts))',
  right="3 3", wrong=["3 5", "5 3", "2 3"],
  hint="The dictionary has one key for each different word.",
  why="The word a appears three times, so counts['a'] is 3. There are three different words, so the dictionary has three keys.")
Q("R5-38", "What does this code print?", code="evens, odds = [], []\nfor n in [1, 2, 3, 4, 5]:\n    if n % 2 == 0:\n        evens.append(n)\n    else:\n        odds.append(n)\nprint(evens, odds)",
  right="[2, 4] [1, 3, 5]", wrong=["[1, 3, 5] [2, 4]", "[2, 4] [1, 3]", "[2, 4, 5] [1, 3]"],
  hint="The first list collects the numbers with no remainder when divided by 2.",
  why="The even numbers 2 and 4 go to evens. The odd numbers 1, 3 and 5 go to odds.")
Q("R5-39", "What does this code print?", code='text = "Mia,90\\nLeo,75\\nAna,85"\ntotal = 0\nfor line in text.split("\\n"):\n    total += int(line.split(",")[1])\nprint(total)',
  right="250", wrong=["165", "85", "90"],
  hint="The code adds the second part of every line.",
  why="The numbers 90, 75 and 85 are added. Their sum is 250.")
