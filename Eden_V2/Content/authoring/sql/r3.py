from authoring import Q, OL, PLAYERS, PLAYERS_SQL

ONE = "SELECT {choice} FROM players WHERE id = 1;"

# ---- functions -------------------------------------------------------------------------------------------------------------
Q("R3-01", "Which function gives the number of characters of a text?",
  right="LENGTH(name)", wrong=["CHARCOUNT(name)", "SIZE(name)", "LEN(name)"],
  hint="The function name is the English word for how long something is.",
  why="LENGTH() counts the characters of a text. COUNT() counts rows, and SQLite has no function called SIZE or LEN.",
  verify={"mode": "template", "template": PLAYERS + ONE, "expected": "3"})
Q("R3-02", "Which function changes a text to capital letters?",
  right="UPPER(name)", wrong=["CAPITAL(name)", "UP(name)", "LARGE(name)"],
  hint="The function name is the English word for the upper case.",
  why="UPPER() returns the text with every letter in capitals. The other names are not SQL functions.",
  verify={"mode": "template", "template": PLAYERS + ONE, "expected": "MIA"})
Q("R3-03", "Which expression joins the name and the team into one text?",
  right="name || team", wrong=["name + team", "name & team", "name .. team"],
  hint="Standard SQL uses two vertical bars to join texts.",
  why="The operator || joins two texts. The plus sign adds numbers, and the other symbols are not joining operators.",
  verify={"mode": "template", "template": PLAYERS + ONE, "expected": "MiaRed"})
Q("R3-04", "Which function takes the first two characters of the name?",
  right="SUBSTR(name, 1, 2)", wrong=["SUBSTR(name, 2, 1)", "LEFT(name, 2)", "MID(name, 1, 2)"],
  hint="The function needs the text, the position where to start (the first character is 1) and the length.",
  why="SUBSTR(name, 1, 2) starts at the first character and takes two characters. SQLite has no function called LEFT or MID.",
  verify={"mode": "template", "template": PLAYERS + ONE, "expected": "Mi"})
Q("R3-05", "Which function rounds 3.14159 to two decimal places?",
  right="ROUND(3.14159, 2)", wrong=["ROUND(3.14159)", "CEIL(3.14159, 2)", "TRUNC(3.14159, 2)"],
  hint="The second argument is the number of decimal places that are kept.",
  why="ROUND(x, 2) keeps two decimal places and gives 3.14. Without the second argument the number is rounded to a whole number.",
  verify={"mode": "template", "template": "SELECT {choice};", "expected": "3.14"})
Q("R3-06", "Which keyword gives the current date?",
  right="CURRENT_DATE", wrong=["TODAY()", "NOW_DATE", "GETDATE()"],
  hint="The keyword is written with an underscore and has no brackets.",
  why="CURRENT_DATE is part of standard SQL and gives the date of today. The other names belong to other database systems or do not exist.",
  verify={"mode": "template", "template": "SELECT {choice} = date('now');", "expected": "1"})
Q("R3-07", "Fill in the blank with the function that gives the number of characters of the name.", code=PLAYERS + "SELECT ___(name) FROM players\nWHERE id = 1;", out="3",
  right="LENGTH", wrong=["NUMBER", "SIZE", "LEN"],
  hint="The function counts characters, not rows.",
  why="LENGTH(name) is 3 for Mia. SQLite has no function called NUMBER, SIZE or LEN.")
Q("R3-08", "Fill in the blank with the operator that joins the name and the team with a dash.", code=PLAYERS + "SELECT name ___ '-' || team FROM players\nWHERE id = 1;", out="Mia-Red",
  right="||", wrong=["+", "&&", "."],
  hint="The same operator is used after the dash.",
  why="|| joins texts, so the result is Mia-Red. The plus sign would add the texts as numbers and give 0.")
Q("R3-09", "Fill in the blank with the number of decimal places.", code="SELECT ROUND(3.14159, ___);", out="3.14",
  right="2", wrong=["1", "0", "3"],
  hint="Two decimal places are wanted.",
  why="ROUND(3.14159, 2) gives 3.14. The numbers 1, 0 and 3 give 3.1, 3.0 and 3.142.")
Q("R3-10", "Fill in the blank with the function that replaces a letter in a text.", code=PLAYERS + "SELECT ___(name, 'a', 'o') FROM players\nWHERE id = 3;", out="Ano",
  right="REPLACE", wrong=["SWAP", "CHANGE", "SUBSTITUTE"],
  hint="The function takes the text, the part to find and the new part.",
  why="REPLACE(name, 'a', 'o') changes every small a to o. The capital A at the start stays, so Ana becomes Ano.")
Q("R3-12", "Which function shows the missing score of Tom as the number 0?",
  right="COALESCE(score, 0)", wrong=["NULLIF(score, 0)", "ISNULL(score, 0)", "NVL(score, 0)"],
  hint="The function returns the first value that is not missing.",
  why="COALESCE(score, 0) gives the score, or 0 when the score is missing. NULLIF does the opposite, and SQLite has no NVL.",
  verify={"mode": "template", "template": PLAYERS + "SELECT {choice} FROM players WHERE id = 4;", "expected": "0"})
Q("R3-13", "Which type fits a column that stores a price with two decimals, such as 19.99?",
  right="DECIMAL(5, 2)", wrong=["INTEGER", "TEXT", "BOOLEAN"],
  hint="The price has a part after the decimal point, and it must be exact.",
  why="DECIMAL(5, 2) stores numbers with five digits, two of them after the point, without rounding errors. INTEGER would lose the cents.")
Q("R3-14", "Which type fits a column that stores a date, such as 2026-12-19?",
  right="DATE", wrong=["NUMBER", "CHAR(1)", "BOOLEAN"],
  hint="The name of the type is the same as the thing that it stores.",
  why="DATE is the type for a calendar date. The other types are meant for numbers, single characters and true or false.")
Q("R3-15", "Which type stores true or false?",
  right="BOOLEAN", wrong=["TEXT(1)", "DATE", "DECIMAL"],
  hint="The type is named after the person who invented the logic of true and false.",
  why="BOOLEAN stores true or false. A date or a decimal number is not a truth value.")
Q("R3-17", "What does this query return?", code="SELECT LENGTH('Eden Prime');",
  right="10", wrong=["9", "11", "2"], verify={"mode": "sql"},
  hint="The space counts as a character.",
  why="Eden has 4 characters, the space has 1 and Prime has 5, so LENGTH gives 10.")
Q("R3-18", "What does this query return?", code="SELECT ROUND(3.14159, 2);",
  right="3.14", wrong=["3.1", "3.15", "3.142"], verify={"mode": "sql"},
  hint="Look at the third decimal place to decide whether to round up.",
  why="The third decimal place is 1, so the number is rounded down to 3.14.")
Q("R3-19", "What does this query return?", code=PLAYERS + "SELECT SUBSTR(name, 1, 2) FROM players\nWHERE id = 2;",
  right="Le", wrong=["Leo", "eo", "L"], verify={"mode": "sql"},
  hint="The first character has the position 1, and the length is 2.",
  why="SUBSTR(name, 1, 2) takes two characters from the first position, so Leo gives Le.")
Q("R3-20", "What does this query return?", code=PLAYERS + "SELECT name, COALESCE(score, 0) FROM players\nWHERE id IN (3, 4);",
  right="Ana 90 Tom 0", wrong=["Ana 90 Tom NULL", "Ana 90 Tom", "Ana 0 Tom 0"], verify={"mode": "sql"},
  hint="COALESCE replaces a missing value with the second argument.",
  why="Ana has the score 90. Tom has no score, so COALESCE gives 0 instead.")
Q("R3-21", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE LENGTH(name) = 3 AND UPPER(team) = 'RED';",
  right="Mia Ana", wrong=["Mia Leo Ana Tom", "Leo Tom", "Mia"], verify={"mode": "sql"},
  hint="Both parts must be true, and UPPER makes the team a text in capitals.",
  why="All four names have 3 characters, but only Mia and Ana are in the Red team, which UPPER turns into RED.")
Q("R3-22", "This query does not run. What is the error?", code=PLAYERS + "SELECT UPER(name) FROM players;",
  right="UPER is not a function; the function is called UPPER", wrong=["name must be written in quotation marks", "FROM must come before SELECT", "A function needs a second table"],
  verify={"mode": "compile_fails"},
  hint="Compare the name of the function with the name that you know.",
  why="The database does not know a function called UPER, so it reports an error. The correct name is UPPER.")
Q("R3-23", "This query does not run. What is the error?", code=PLAYERS + "SELECT ROUND(score, 1, 2) FROM players;",
  right="ROUND takes one or two arguments, but three are given", wrong=["ROUND works only with texts", "score must be written in quotation marks", "The function needs the keyword AS"],
  verify={"mode": "compile_fails"},
  hint="Count the arguments in the brackets.",
  why="ROUND needs the number and, if wanted, the number of decimal places. A third argument is an error.")
Q("R3-24", "This query should show the score of Mia plus 10, but it shows 9010. Which change fixes it?",
  code=PLAYERS + "SELECT score || 10 FROM players\nWHERE id = 1;", find="score || 10", out="100",
  right="score + 10", wrong=["score || '10'", "score - 10", "score * 10"],
  hint="The operator || joins texts. A number must be added with another operator.",
  why="|| turns both values into text and joins them, so 90 and 10 become 9010. The plus sign adds the numbers and gives 100.")

# ---- DISTINCT and AS -------------------------------------------------------------------------------------------------------
Q("R3-25", "Which keyword removes the repeated rows from a result?",
  right="DISTINCT", wrong=["UNIQUE", "DIFFERENT", "SINGLE"],
  hint="The keyword is written directly after SELECT.",
  why="DISTINCT keeps only one copy of each row. UNIQUE is a constraint of a table, not a keyword of a query.",
  verify={"mode": "template", "template": PLAYERS + "SELECT {choice} team FROM players;", "expected": "Red Blue"})
Q("R3-26", "How many rows does this query return?", code=PLAYERS + "SELECT COUNT(*) FROM (SELECT DISTINCT team FROM players);",
  right="2", wrong=["1", "3", "4"], verify={"mode": "sql"},
  hint="Count the different teams, not the players.",
  why="There are two different teams, Red and Blue, so DISTINCT leaves two rows.")
Q("R3-27", "Fill in the blank with the keyword that removes the duplicate teams.", code=PLAYERS + "SELECT ___ team FROM players;", out="Red Blue",
  right="DISTINCT", wrong=["UNIQUE", "SINGLE", "ONLY"],
  hint="The keyword comes right after SELECT.",
  why="DISTINCT removes the repeated rows, so each team is shown only once.")
Q("R3-28", "Fill in the blank with the keyword that gives a column a new name.", code=PLAYERS + "SELECT name ___ player_name FROM players\nWHERE id = 1;", out="Mia",
  right="AS", wrong=["IS", "TO", "BY"],
  hint="The keyword is only two letters long and means as.",
  why="AS gives the column a new name, called an alias. The other words are not used for this.")
Q("R3-29", "Which query shows each team only once and gives the column a short name?",
  right="SELECT DISTINCT team AS t FROM players;", wrong=["SELECT team AS DISTINCT t FROM players;", "SELECT DISTINCT AS t team FROM players;", "SELECT DISTINCT team t AS FROM players;"],
  hint="DISTINCT comes first, and AS stands between the column and its new name.",
  why="DISTINCT must follow SELECT directly. After the column comes AS and then the alias.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Red Blue"})
Q("R3-30", "What does this query return?", code=PLAYERS + "SELECT DISTINCT score FROM players;",
  right="90 75 NULL", wrong=["90 75 90 NULL", "90 75", "75 90 NULL"], verify={"mode": "sql"},
  hint="A missing value counts as one more value.",
  why="The score 90 appears twice and is shown once. DISTINCT keeps 75 and the missing value as well.")
Q("R3-31", "What are the names of the two columns of this result?", code=PLAYERS + "SELECT name AS player, score AS points\nFROM players;",
  right="player and points", wrong=["name and score", "AS and FROM", "name AS and score AS"],
  verify={"mode": "review", "by": "claude"},
  hint="The words after AS are the new names.",
  why="AS gives each column a new name, so the result has the columns player and points. The old names are not shown.")
Q("R3-32", "This query does not run. What is the error?", code=PLAYERS + "SELECT team DISTINCT FROM players;",
  right="DISTINCT must come directly after SELECT, before the column", wrong=["team must be written in quotation marks", "DISTINCT needs a second column", "FROM must come before DISTINCT"],
  verify={"mode": "compile_fails"},
  hint="Compare the position of DISTINCT with the other queries.",
  why="DISTINCT is written right after SELECT and applies to all the columns that follow it.")

# ---- put the statements in order -------------------------------------------------------------------------------------------
OL("R3-33", "Put the lines in the right order so that the query shows the names of the players with more than 80 points in alphabetical order.",
   ["SELECT name", "FROM players", "WHERE score > 80", "ORDER BY name;"], verify={"mode": "order", "expected": "Ana Mia", "setup": PLAYERS_SQL},
   hint="The clauses of a query have a fixed order, and the semicolon ends the last line.",
   why="The columns come first, then the table, then the condition, and the sort order is last.")
OL("R3-34", "Put the lines in the right order so that the query shows the first team in alphabetical order among the players with more than 70 points.",
   ["SELECT DISTINCT team", "FROM players", "WHERE score > 70", "ORDER BY team", "LIMIT 1;"], verify={"mode": "order", "expected": "Blue", "setup": PLAYERS_SQL},
   hint="LIMIT is the last clause, and DISTINCT is part of the first line.",
   why="DISTINCT belongs after SELECT, then come FROM, WHERE and ORDER BY, and LIMIT ends the query.")
OL("R3-35", "Put the lines in the right order so that the query shows the names in capital letters for the players that have a score.",
   ["SELECT UPPER(name)", "FROM players", "WHERE score IS NOT NULL", "ORDER BY name;"], verify={"mode": "order", "expected": "ANA LEO MIA", "setup": PLAYERS_SQL},
   hint="A function is written inside the SELECT line.",
   why="The function is part of the column list. The condition and the sort order follow the table.")
OL("R3-36", "Put the statements in the right order so that the program shows the name of the new row.",
   ["CREATE TABLE pets (name TEXT);", "INSERT INTO pets VALUES ('Rex');", "SELECT name FROM pets;"], verify={"mode": "order", "expected": "Rex"},
   hint="A table must exist before a row is inserted, and a row must exist before it is selected.",
   why="The table is created first, then a row is inserted, and the query reads the row last.")
OL("R3-37", "Put the lines in the right order so that the query shows the players of the Red team under the name player.",
   ["SELECT name AS player", "FROM players", "WHERE team = 'Red'", "ORDER BY player;"], verify={"mode": "order", "expected": "Ana Mia", "setup": PLAYERS_SQL},
   hint="The alias is defined in the SELECT line and can be used in ORDER BY.",
   why="The alias is given in the first line, so the last line can sort by it.")
OL("R3-38", "Put the statements in the right order so that the names are shown in alphabetical order.",
   ["CREATE TABLE pets (name TEXT);", "INSERT INTO pets VALUES ('Zed');", "INSERT INTO pets VALUES ('Abe');", "SELECT name FROM pets", "ORDER BY name;"], verify={"mode": "order", "expected": "Abe Zed"},
   hint="The table is made first, the rows are inserted, and the query comes last.",
   why="The table must exist before the two rows are inserted. The query with ORDER BY reads them afterwards.")
OL("R3-39", "Put the lines in the right order so that the query shows the three best scores.",
   ["SELECT score", "FROM players", "ORDER BY score DESC", "LIMIT 3;"], verify={"mode": "order", "expected": "90 90 75", "setup": PLAYERS_SQL},
   hint="LIMIT must come after ORDER BY, because the sort decides which rows are first.",
   why="The query sorts the scores from the highest, and LIMIT keeps the first three.")
OL("R3-40", "Put the lines in the right order so that the query shows the first two names in capital letters among the players with more than 70 points.",
   ["SELECT UPPER(name)", "FROM players", "WHERE score > 70", "ORDER BY name", "LIMIT 2;"], verify={"mode": "order", "expected": "ANA LEO", "setup": PLAYERS_SQL},
   hint="The clauses follow the fixed order SELECT, FROM, WHERE, ORDER BY and LIMIT.",
   why="The condition keeps three players, the sort puts Ana, Leo and Mia in order, and LIMIT 2 keeps the first two.")
