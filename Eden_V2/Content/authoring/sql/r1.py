from authoring import Q, PLAYERS

# ---- recall ----------------------------------------------------------------------------------------------------------------
Q("R1-01", "In which order are the keywords of a simple query written?",
  right="SELECT, FROM, WHERE", wrong=["FROM, SELECT, WHERE", "WHERE, SELECT, FROM", "SELECT, WHERE, FROM"],
  hint="First say what to choose, then from where, and only then which rows.",
  why="A query begins with SELECT (the columns), continues with FROM (the table) and ends with WHERE (the condition).")
Q("R1-02", "What is a primary key?",
  right="A column whose values identify each row and never repeat", wrong=["The first column of every table", "A password for the table", "A column that must contain text"],
  hint="Think of a number on a ticket that belongs to one person only.",
  why="A primary key identifies one row in the table. Two rows may never have the same value in it.")
Q("R1-03", "Which symbol ends an SQL statement?",
  right=";", wrong=[".", ":", "!"],
  hint="The same symbol separates the statements of a script.",
  why="A semicolon ends a statement, so that several statements can be written one after the other.")
Q("R1-04", "Which operator means not equal to in standard SQL?",
  right="<>", wrong=["=!", "!==", "=/="],
  hint="Standard SQL writes it with a less-than sign and a greater-than sign.",
  why="<> is the standard operator for not equal to. Many systems also accept !=, but the other forms are not valid.")
Q("R1-05", "Which marks surround a text value in standard SQL?",
  right="Single quotation marks", wrong=["Square brackets", "Round brackets", "Hash signs"],
  hint="A text value such as Red is written between a pair of the same small marks.",
  why="A text value is written between single quotation marks, for example 'Red'. Double quotation marks are meant for the names of columns and tables.")
Q("R1-06", "Which value stands for a missing entry in a column?",
  right="NULL", wrong=["0", "EMPTY", "VOID"],
  hint="It is not the number zero, and it is not an empty text.",
  why="NULL means that no value is stored. It is different from 0 and from an empty text.")

# ---- choosing the right query ----------------------------------------------------------------------------------------------
Q("R1-07", "Which query lists the names and the scores of all players?",
  right="SELECT name, score FROM players;", wrong=["SELECT name score FROM players;", "SELECT name, score FROM player;", "SELECT name, score FORM players;"],
  hint="Two columns are separated by a comma, and the table follows after FROM.",
  why="The comma separates the two columns, and FROM names the table. Without the comma the second word becomes a new name for the first column.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Mia 90 Leo 75 Ana 90 Tom NULL"})
Q("R1-08", "Which query shows only the players of the Red team?",
  right="SELECT * FROM players WHERE team = 'Red';", wrong=["SELECT * FROM players WHERE team = 'red';", "SELECT * FROM players WHERE team = Red;", "SELECT * FROM players WHERE tean = 'Red';"],
  hint="A text value is written in single quotation marks, and its capital letter counts.",
  why="The condition compares the column team with the text 'Red'. Without quotation marks Red would be read as a column, and a text with another capital letter matches nothing.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "1 Mia 90 Red 3 Ana 90 Red"})
Q("R1-09", "Which query shows the names of the players whose score is more than 80?",
  right="SELECT name FROM players WHERE score > 80;", wrong=["SELECT name FROM players WHERE score < 80;", "SELECT name FROM players WHERE score > 8;", "SELECT name FROM players WHERE score > '80';"],
  hint="The sign must point to the bigger number, and the number is not a text.",
  why="score > 80 keeps the scores above 80, which are 90 and 90. A text '80' is not compared as a number, and 8 is a much lower limit.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Mia Ana"})
Q("R1-10", "Which query shows the names of the players whose score is 80 or less?",
  right="SELECT name FROM players WHERE score <= 80;", wrong=["SELECT name FROM players WHERE score <= 70;", "SELECT name FROM players WHERE score >= 80;", "SELECT name FROM players WHERE score <= 8;"],
  hint="The limit 80 itself is included, and the sign points to the smaller numbers.",
  why="score <= 80 keeps the scores up to 80, which is only 75 here. A missing score is never compared, so Tom is not in the result.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Leo"})
Q("R1-11", "Which query shows the name of the player with the id 3?",
  right="SELECT name FROM players WHERE id = 3;", wrong=["SELECT name FROM players WHERE id = 4;", "SELECT name FROM players WHERE id = 33;", "SELECT name FROM players WHERE ids = 3;"],
  hint="The condition compares the column id with the number 3.",
  why="id = 3 finds the row with the id 3, which belongs to Ana. A different number finds another row, and ids is not a column.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Ana"})
Q("R1-12", "Which query shows the names that start with the letter M?",
  right="SELECT name FROM players WHERE name LIKE 'M%';", wrong=["SELECT name FROM players WHERE name LIKE '%M';", "SELECT name FROM players WHERE name LIKE 'M_';", "SELECT name FROM players WHERE name LIKE 'M';"],
  hint="The percent sign stands for any number of characters, and it is written after the letter.",
  why="'M%' means an M followed by anything. '%M' would mean names that end with M, and 'M' alone would match only the name M.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Mia"})
Q("R1-13", "Which condition compares the column team with the text Red?",
  right="WHERE team = 'Red'", wrong=["WHERE team = Red", "WHERE team = 'Rd'", "WHERE team = 'Red"],
  hint="A column is written without quotation marks, and a text value is written with them.",
  why="team is the name of a column, and 'Red' is a text value. If both were written in the wrong way, the database would compare two texts or look for a column called Red.",
  verify={"mode": "template", "template": PLAYERS + "SELECT name FROM players {choice};", "expected": "Mia Ana"})
Q("R1-14", "What happens when the name of a column in a query is spelled wrongly?", code=PLAYERS + "SELECT nme FROM players;",
  right="The query stops with an error", wrong=["It returns all the rows", "It returns an empty result", "It returns NULL for every row"],
  verify={"mode": "compile_fails"},
  hint="The database cannot find a column with that name.",
  why="A name that does not exist is an error: the database reports that there is no such column, and no rows are returned.")
Q("R1-15", "Which query lists the name first and then the score of every player?",
  right="SELECT name, score FROM players;", wrong=["SELECT score, name FROM players;", "SELECT name FROM players, score;", "SELECT * FROM players;"],
  hint="The columns appear in the order in which they are written after SELECT.",
  why="The order after SELECT is the order of the columns in the result. The star would give all four columns, and score is not a table.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Mia 90 Leo 75 Ana 90 Tom NULL"})
Q("R1-16", "Why is a list of column names clearer than the star in SELECT * FROM players?",
  right="It shows exactly which columns the query returns", wrong=["It makes the query run on every table", "It sorts the rows automatically", "It removes the NULL values"],
  hint="Think of a reader who sees only the query and not the table.",
  why="A list of names tells the reader what the result contains, and the result does not change when a column is added to the table later.")
Q("R1-17", "Which column types fit a name and a score?",
  right="TEXT for the name and INTEGER for the score", wrong=["INTEGER for the name and TEXT for the score", "BOOLEAN for both", "DATE for the name and TEXT for the score"],
  hint="A name consists of letters, and a score is a whole number.",
  why="A name is a text, so it needs TEXT. A score is a whole number, so it needs INTEGER and can be compared and added.")
Q("R1-18", "What does this code return?", code="CREATE TABLE logs (id, message);\nSELECT * FROM logs;",
  right="An empty result with no rows", wrong=["One row of NULL values", "An error", "The names of the columns as a row"],
  verify={"mode": "sql", "expected": ""},
  hint="The table exists, but nothing was inserted.",
  why="A query on a table without rows gives a result without rows. It is not an error and it does not invent a row.")

# ---- fill in the blank -----------------------------------------------------------------------------------------------------
Q("R1-19", "Fill in the blank with the keyword that names the table.", code=PLAYERS + "SELECT name ___ players;", out="Mia Leo Ana Tom",
  right="FROM", wrong=["FORM", "FOR", "FRAM"],
  hint="The keyword comes after the columns and before the name of the table.",
  why="FROM names the table that the rows are read from. The other words are not SQL keywords.")
Q("R1-20", "Fill in the blank with the column name that shows only the team.", code=PLAYERS + "SELECT ___ FROM players;", out="Red Blue Red Blue",
  right="team", wrong=["teams", "tean", "name"],
  hint="Use the name of the column exactly as it is written in the table.",
  why="team is the column with the team of each player. Another name is either not a column or shows a different column.")
Q("R1-21", "Fill in the blank with the operator that finds the players with exactly 90.", code=PLAYERS + "SELECT name FROM players WHERE score ___ 90;", out="Mia Ana",
  right="=", wrong=["<>", "<", "=>"],
  hint="One symbol compares two values for equality.",
  why="= compares for equality, so only the scores that are 90 are kept. <> and < keep other rows, and => is not an operator.")
Q("R1-22", "Fill in the blank with the text value of the team Blue.", code=PLAYERS + "SELECT name FROM players WHERE team = ___;", out="Leo Tom",
  right="'Blue'", wrong=["'blue'", "'Blue", "Blue'"],
  hint="A text value starts and ends with a single quotation mark, and capital letters count.",
  why="'Blue' is a complete text value. A text with a small b is a different text, and a missing quotation mark is a syntax error.")
Q("R1-23", "Fill in the blank with the keyword that keeps only some rows.", code=PLAYERS + "SELECT name FROM players ___ score = 75;", out="Leo",
  right="WHERE", wrong=["WHEN", "WERE", "WHILE"],
  hint="The keyword introduces the condition of the query.",
  why="WHERE is followed by a condition, and only the rows for which it is true are returned.")
Q("R1-24", "Fill in the blank with the pattern that finds the names that end with the letter a.", code=PLAYERS + "SELECT name FROM players WHERE name LIKE ___;", out="Mia Ana",
  right="'%a'", wrong=["'a%'", "'_a'", "'a'"],
  hint="The percent sign stands for any characters, and it must come before the letter.",
  why="'%a' means any characters followed by an a. 'a%' means names that start with a, and the other patterns match only very short names.")
Q("R1-25", "Fill in the blank with the condition that finds the player whose score is missing.", code=PLAYERS + "SELECT name FROM players WHERE score ___;", out="Tom",
  right="IS NULL", wrong=["= NULL", "== NULL", "IS 0"],
  hint="A missing value is not compared with an equals sign.",
  why="IS NULL is the only test for a missing value. A comparison with = gives unknown, so it never keeps a row.")
Q("R1-26", "Fill in the blank with the keyword that finds the scores from 70 to 90.", code=PLAYERS + "SELECT name FROM players WHERE score ___ 70 AND 90;", out="Mia Leo Ana",
  right="BETWEEN", wrong=["IN", "LIKE", "OR"],
  hint="The keyword is followed by the two limits, joined with AND.",
  why="BETWEEN 70 AND 90 includes both limits, so the scores 75 and 90 are kept.")
Q("R1-27", "Which function counts the rows of a table?",
  right="COUNT(*)", wrong=["SUM(*)", "TOTAL(*)", "ROWS(*)"],
  hint="The function name is the English word for counting.",
  why="COUNT(*) counts the rows. SUM adds the values of a column, and the other names do not exist.",
  verify={"mode": "template", "template": PLAYERS + "SELECT {choice} FROM players;", "expected": "4"})
Q("R1-28", "Which statement creates a table with an id and a name?",
  right="CREATE TABLE users (id INTEGER, name TEXT);", wrong=["CREATE users (id INTEGER, name TEXT);", "MAKE TABLE users (id INTEGER, name TEXT);", "CREATE TABLE users id INTEGER, name TEXT;"],
  hint="The statement starts with two words, and the columns are written in round brackets.",
  why="CREATE TABLE is followed by the name of the table and the list of its columns in brackets. Each column has a name and a type.",
  verify={"mode": "template", "template": "{choice}\nINSERT INTO users VALUES (1, 'Ann');\nSELECT name FROM users;", "expected": "Ann"})

# ---- predict the result ----------------------------------------------------------------------------------------------------
Q("R1-31", "How many rows does this query return?", code=PLAYERS + "SELECT COUNT(*) FROM players WHERE name LIKE '%a';",
  right="2", wrong=["1", "3", "4"], verify={"mode": "sql"},
  hint="Look for the names that end with the letter a.",
  why="The names Mia and Ana end with a, so the count is 2. COUNT(*) counts the rows that match the condition.")
Q("R1-32", "What does this query return?", code=PLAYERS + "SELECT name FROM players WHERE score <> 90;",
  right="Leo", wrong=["Leo Tom", "Tom", "Mia Ana"], verify={"mode": "sql"},
  hint="A missing score is neither equal to 90 nor different from 90.",
  why="Leo has 75, which is not 90. Tom has no score, and a comparison with a missing value gives unknown, so Tom is not returned.")
Q("R1-33", "What does this query return?", code=PLAYERS + "SELECT COUNT(*) FROM players WHERE team = 'Blue';",
  right="2", wrong=["1", "3", "4"], verify={"mode": "sql"},
  hint="Count the players of the Blue team.",
  why="Leo and Tom play in the Blue team, so the result is 2.")
Q("R1-34", "What does this query return?", code=PLAYERS + "SELECT name FROM players WHERE team <> 'Red';",
  right="Leo Tom", wrong=["Mia Ana", "Leo", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="Keep the rows in which the team is not Red.",
  why="The condition keeps the players of every team except Red, which are Leo and Tom.")
Q("R1-35", "What does this query return?", code=PLAYERS + "SELECT name FROM players WHERE id IN (1, 3, 4);",
  right="Mia Ana Tom", wrong=["Mia Leo Ana", "Leo", "Mia Ana"], verify={"mode": "sql"},
  hint="IN keeps a row when the value is one of the values in the list.",
  why="The ids 1, 3 and 4 belong to Mia, Ana and Tom. The id 2 is not in the list.")
Q("R1-36", "What does this query return?", code=PLAYERS + "SELECT name FROM players WHERE score BETWEEN 75 AND 90;",
  right="Mia Leo Ana", wrong=["Mia Ana", "Leo", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="BETWEEN includes both limits.",
  why="The scores 90, 75 and 90 are inside the limits, because both limits are included. Tom has no score and is not returned.")

# ---- find the error --------------------------------------------------------------------------------------------------------
Q("R1-39", "This query should list the players that have a score, but it lists nobody. Which condition fixes it?",
  code=PLAYERS + "SELECT name FROM players\nWHERE score <> NULL;", find="WHERE score <> NULL;", out="Mia Leo Ana",
  right="WHERE score IS NOT NULL;", wrong=["WHERE score IS NULL;", "WHERE score != NULL;", "WHERE score = 'NULL';"],
  hint="A missing value is not compared with an operator such as <>.",
  why="The test for a value that is present is IS NOT NULL. A comparison with NULL never gives true, so no row is returned.")
Q("R1-40", "This query does not run. What is the error?", code=PLAYERS + "SELECT name WHERE score > 80 FROM players;",
  right="WHERE is written before FROM", wrong=["score must be written in capital letters", "name needs quotation marks", "The query needs a second SELECT"],
  verify={"mode": "compile_fails"},
  hint="Compare the order of the keywords with the order that every query has.",
  why="The keywords must be in the order SELECT, FROM, WHERE. Here WHERE comes before FROM, so the database cannot read the query.")
