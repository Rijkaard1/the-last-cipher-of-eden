from authoring import Q, OL, PLAYERS, PLAYERS_SQL, TEAMS_SETUP

T = "The table teams has the rows Red with the base Mars and Blue with the base Moon. "

# ---- changing data ---------------------------------------------------------------------------------------------------------
Q("R6-03", "What is the difference between DELETE and DROP TABLE?",
  right="DELETE removes rows and keeps the table; DROP TABLE removes the whole table", wrong=["DELETE removes the whole table; DROP TABLE removes rows", "Both do the same, but DROP is slower", "DELETE changes the values of a column; DROP changes its name"],
  hint="One statement works on the rows, and the other one works on the table itself.",
  why="DELETE FROM players removes rows, and the empty table stays. DROP TABLE players removes the table with its columns, and it cannot be used afterwards.")
Q("R6-04", "What is a transaction, and what does ROLLBACK do?",
  right="A group of statements that succeed together or not at all; ROLLBACK undoes the changes of the group", wrong=["A single SELECT statement; ROLLBACK sorts its result", "A copy of a table; ROLLBACK deletes the copy", "A payment between two players; ROLLBACK stops the payment"],
  hint="Think of two changes that must both happen or both be undone.",
  why="A transaction groups several statements. COMMIT saves all the changes, and ROLLBACK undoes all of them, so the data is never left half changed.")
Q("R6-05", "Fill in the blank with the keyword that lists the new values in an UPDATE.", code=PLAYERS + "UPDATE players ___ score = 100 WHERE id = 2;\nSELECT score FROM players WHERE id = 2;", out="100",
  right="SET", wrong=["TO", "VALUE", "WITH"],
  hint="The keyword is followed by the column and its new value.",
  why="UPDATE table SET column = value changes the values of the rows that the WHERE clause selects.")
Q("R6-06", "Fill in the blank with the condition that changes only the player with the id 2.", code=PLAYERS + "UPDATE players SET score = 100\nWHERE ___;\nSELECT id, score FROM players;", out="1 90 2 100 3 90 4 NULL",
  right="id = 2", wrong=["id = 22", "id <> 2", "name = 'Mia'"],
  hint="The id identifies exactly one row.",
  why="id = 2 matches only Leo. The condition id <> 2 would change the other three players, and the other conditions match another row or none.")
Q("R6-07", "Fill in the blank with the keyword that adds a row.", code=PLAYERS + "___ INTO players VALUES (5, 'Zed', 60, 'Green');\nSELECT COUNT(*) FROM players;", out="5",
  right="INSERT", wrong=["ADD", "PUT", "APPEND"],
  hint="The statement continues with INTO and the name of the table.",
  why="INSERT INTO adds a new row. After it the table has five rows.")
Q("R6-09", "Which column definition stops a player from being saved without a name?",
  right="name TEXT NOT NULL", wrong=["name TEXT UNIQUE", "name TEXT DEFAULT NULL", "name TEXT PRIMARY"],
  hint="The rule says that the value may not be missing.",
  why="NOT NULL makes the database refuse a row in which the name is missing. UNIQUE only forbids repeated names, and DEFAULT NULL allows a missing name.")
Q("R6-10", "What does this code return?", code=PLAYERS + "UPDATE players SET score = score + 5\nWHERE team = 'Red';\nSELECT name, score FROM players\nWHERE team = 'Red';",
  right="Mia 95 Ana 95", wrong=["Mia 90 Ana 90", "Mia 95 Ana 90", "Mia 95 Ana 95 Leo 80"], verify={"mode": "sql"},
  hint="The UPDATE changes every row for which the condition is true.",
  why="Both Red players match the condition, so both scores increase by 5 and become 95.")
Q("R6-11", "What does this code return?", code=PLAYERS + "DELETE FROM players WHERE score < 80;\nSELECT name FROM players;",
  right="Mia Ana Tom", wrong=["Mia Ana", "Mia Leo Ana Tom", "Leo"], verify={"mode": "sql"},
  hint="A missing score is not smaller than 80.",
  why="Only Leo has a score below 80, so only his row is deleted. Tom has no score, so the comparison is not true and his row stays.")
Q("R6-12", "How many rows does the table have after these statements?", code=PLAYERS + "INSERT INTO players VALUES (5, 'Zed', 60, 'Green');\nDELETE FROM players WHERE team = 'Blue';\nSELECT COUNT(*) FROM players;",
  right="3", wrong=["2", "4", "5"], verify={"mode": "sql"},
  hint="Start with four rows, add one row, and remove the rows of the Blue team.",
  why="After the INSERT there are five rows. The DELETE removes the two Blue players, so three rows are left.")
Q("R6-13", "What happens when the second INSERT of this code runs?", code="CREATE TABLE users (email TEXT UNIQUE);\nINSERT INTO users VALUES ('a@x.com');\nINSERT INTO users VALUES ('a@x.com');",
  right="The second INSERT fails with an error and only one row is stored", wrong=["Both rows are stored", "The first row is replaced by the second one", "The table is deleted"],
  verify={"mode": "runtime_fails"},
  hint="Look at the rule UNIQUE in the first line.",
  why="UNIQUE does not allow the same email twice. The database refuses the second row with an error, and the first row stays.")
Q("R6-16", "This statement does not run. What is the error?", code=PLAYERS + "INSERT INTO players\nVALUES (5, Zed, 60, 'Green');",
  right="The text Zed is not in quotation marks, so it is read as a column name", wrong=["The id 5 must be written in quotation marks", "VALUES must be written before INTO", "The table needs a primary key first"],
  verify={"mode": "compile_fails"},
  hint="Compare how Zed and Green are written.",
  why="A text value needs single quotation marks. Without them the database looks for a column called Zed and reports an error.")
Q("R6-17", "This code should delete only Tom, but it deletes every player. What is the error?", code=PLAYERS + "DELETE FROM players;\nWHERE name = 'Tom';",
  right="The semicolon after players ends the DELETE statement, so the WHERE clause is no longer part of it", wrong=["WHERE cannot be used with DELETE", "The name must be written in capital letters", "DELETE needs the keyword ALL"],
  verify={"mode": "compile_fails"},
  hint="Look at the end of the first line.",
  why="The semicolon ends the statement, so DELETE FROM players removes all the rows. The next line is a statement of its own and cannot be read.")
OL("R6-18", "Put the statements in the right order: start a transaction, change a row, check the result and save the change.",
   ["BEGIN;", "UPDATE players SET score = 100 WHERE id = 2;", "SELECT score FROM players WHERE id = 2;", "COMMIT;"],
   verify={"mode": "order", "expected": "100", "setup": PLAYERS_SQL},
   hint="A transaction starts with BEGIN and ends with COMMIT or ROLLBACK.",
   why="BEGIN opens the transaction, the UPDATE changes the row, the SELECT checks it, and COMMIT saves the change.")

# ---- security --------------------------------------------------------------------------------------------------------------
Q("R6-23", "Fill in the blank with the placeholder of a parameterised query.", code="SELECT name FROM players WHERE name = ___;\n-- the value is passed to the database separately",
  right="?", wrong=["'?'", "%s", "{name}"], out=None, verify={"mode": "review", "by": "claude"},
  hint="The placeholder is a single symbol without quotation marks.",
  why="A question mark marks the place of a value that is sent separately, so it can never be read as part of the command. In quotation marks it would be only the text ?.")
Q("R6-24", "Fill in the blank with the keyword that keeps the values of a column in a range.", code="CREATE TABLE t (score INTEGER ___ (score >= 0 AND score <= 100));\nINSERT INTO t VALUES (95);\nSELECT score FROM t;", out="95",
  right="CHECK", wrong=["RANGE", "LIMIT", "BETWEEN"],
  hint="The keyword is followed by a condition in round brackets.",
  why="CHECK makes the database refuse every row for which the condition is false. A score of 95 passes, and a score of 120 would be refused.")
Q("R6-26", "A program joins the text that the user types into a query. Which query does the database receive?",
  code="-- the program builds the query like this:\n-- query = \"SELECT * FROM users WHERE name = '\" + input + \"'\"\n-- the user types: x' OR '1'='1",
  right="SELECT * FROM users WHERE name = 'x' OR '1'='1'", wrong=["SELECT * FROM users WHERE name = 'x OR 1=1'", "SELECT * FROM users WHERE name = x' OR '1'='1", "SELECT * FROM users WHERE name = ''"],
  verify={"mode": "review", "by": "claude"},
  hint="The quotation mark in the input closes the text early.",
  why="The input closes the quoted name and adds OR '1'='1', a condition that is always true. The query now matches every row.")
Q("R6-27", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE name = 'x' OR '1'='1';",
  right="Mia Leo Ana Tom", wrong=["Nothing", "Mia", "An error"], verify={"mode": "sql"},
  hint="Is the part '1'='1' true for a row?",
  why="The condition '1'='1' is true for every row, so OR makes the whole condition true for all of them. All four names are returned.")
Q("R6-30", "What is the security problem of an application that connects with the administrator account for every request?",
  right="One attack can change or delete any data, because the account may do everything", wrong=["The queries run more slowly", "The passwords of the players are shown", "The database refuses every second request"],
  verify={"mode": "review", "by": "claude"},
  hint="Think of the least privilege that a request really needs.",
  why="An account that may do everything makes every mistake and every attack as large as possible. An application should use an account with only the rights that it needs.")
Q("R6-31", "This code should store each name only once, but the table holds two rows with the name Mia. What is the error?", code="CREATE TABLE t (name TEXT);\nINSERT INTO t VALUES ('Mia');\nINSERT INTO t VALUES ('Mia');\nSELECT COUNT(*) FROM t;",
  right="The table has no primary key or UNIQUE rule, so a duplicate row can be inserted", wrong=["COUNT(*) counts every row twice", "INSERT cannot be used twice", "The name must be written in capital letters"],
  verify={"mode": "sql", "expected": "2"},
  hint="Which rule would stop a repeated value?",
  why="Without a primary key or a UNIQUE rule the database accepts the same value again. The column should be declared name TEXT PRIMARY KEY or name TEXT UNIQUE.")
OL("R6-32", "Put the steps in the right order so that the input of a user is handled safely.",
   ["Receive the input", "Check the input", "Put the input into a parameter", "Run the query"],
   verify={"mode": "review", "by": "claude"},
   hint="The input must be checked before it is used, and it is used as a parameter, not as text of the query.",
   why="The program first receives the input and checks it. The input then goes into a parameter of the query, and only then is the query run.")

# ---- fixing code -----------------------------------------------------------------------------------------------------------
Q("R6-33", "Fill in the blank with the keyword that repairs the broken statement.", code=PLAYERS + "DELETE ___ players WHERE id = 4;\nSELECT COUNT(*) FROM players;", out="3",
  right="FROM", wrong=["IN", "OF", "ON"],
  hint="The same keyword is used in a SELECT before the name of the table.",
  why="DELETE FROM is followed by the name of the table. After the DELETE the table has three rows.")
Q("R6-34", "A program stores the teams of a player in one text column, such as Red,Blue. Which table design fixes this?",
  right="A separate table with one row for each player and team", wrong=["A longer text column", "A column of the type BOOLEAN", "A table without any key"],
  verify={"mode": "review", "by": "claude"},
  hint="One column should hold one value.",
  why="A table with one row for each pair of a player and a team can be searched and joined. A list in a single text cannot.")
Q("R6-35", "A programmer repaired this query. What does it return now?", code=PLAYERS + "SELECT name FROM players\nWHERE score IS NULL;",
  right="Tom", wrong=["Mia Leo Ana", "Nothing", "Tom Leo"], verify={"mode": "sql"},
  hint="The first version used = NULL, which finds nobody.",
  why="IS NULL finds the rows in which the score is missing. Only Tom has no score.")
Q("R6-36", T + "A programmer added the missing ON condition. What does this query return?", code=PLAYERS + "SELECT players.name, teams.base\nFROM players JOIN teams\n  ON players.team = teams.name\nWHERE players.id = 1;",
  right="Mia Mars", wrong=["Mia Moon", "Mars", "Mia Mars Mia Moon"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="Mia plays in the team Red.",
  why="With the condition every player is paired with the team of that player only. The base of Red is Mars.")
Q("R6-37", "This script does not run. What is the error?", code="CREAT TABLE pets (name TEXT);\nINSERT INTO pets VALUES ('Rex');\nSELECT name FROM pets;",
  right="The first line misspells the keyword CREATE", wrong=["TEXT must be written in small letters", "INSERT must come before CREATE", "pets must be written in quotation marks"],
  verify={"mode": "compile_fails"},
  hint="Look at the first word of the first line.",
  why="CREAT is not a keyword, so the database cannot read the first statement. The rest of the script depends on the table.")
Q("R6-38", "This script does not run. What is the error?", code="CREATE TABLE pets (name TEXT, age INTEGER);\nINSERT INTO pets VALUES ('Rex');\nSELECT name FROM pets;",
  right="The second line gives one value, but the table has two columns", wrong=["TEXT must be written as VARCHAR", "age must be written in quotation marks", "SELECT must come before INSERT"],
  verify={"mode": "compile_fails"},
  hint="Count the columns of the table and the values of the INSERT.",
  why="INSERT INTO pets VALUES (...) needs one value for each column. The age is missing, so the database refuses the row.")
Q("R6-39", "This script does not run. What is the error?", code="CREATE TABLE pets (name TEXT);\nINSERT INTO pets VALUES ('Rex');\nSELECT age FROM pets;",
  right="The third line selects a column called age, which the table does not have", wrong=["The second line must come last", "pets must be written in capital letters", "SELECT needs a WHERE clause"],
  verify={"mode": "compile_fails"},
  hint="Compare the column in the SELECT with the columns of the table.",
  why="The table has only the column name, so the database reports that there is no such column as age.")
Q("R6-40", "This script does not run. What is the error?", code="CREATE TABLE pets (name TEXT);\nINSERT INTO pets VALUES ('Rex');\nSELECT name FROM pets WHERE COUNT(*) > 0;",
  right="An aggregate function such as COUNT cannot be used in WHERE", wrong=["COUNT needs a second argument", "The name of the table must be written twice", "WHERE must come before FROM"],
  verify={"mode": "compile_fails"},
  hint="WHERE works on single rows, before any group is formed.",
  why="An aggregate function needs the whole group of rows, so it cannot be used in WHERE. HAVING filters groups with an aggregate.")
