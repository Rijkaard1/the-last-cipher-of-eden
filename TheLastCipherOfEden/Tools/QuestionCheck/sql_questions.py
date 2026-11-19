"""
SQL question file for The Last Cipher of Eden.

Writes Assets/Resources/Questions/sql.json after proving every query answer with a real
SQLite database (see common.py for the list of checks).

Most questions use the small players table that is shown at the top of their code box.
The same table is really created in the database before each query runs.

Run from the TheLastCipherOfEden folder (needs Python 3 and the sqlite3 program):
    python Tools/QuestionCheck/sql_questions.py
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

# The players table: shown in the code box, and really created before the query runs.
SHOWN = ("-- players\n"
         "-- id | name | score | team\n"
         "-- 1  | Mia  | 90    | Red\n"
         "-- 2  | Leo  | 75    | Blue\n"
         "-- 3  | Ana  | 90    | Red\n"
         "-- 4  | Tom  | NULL  | Blue\n\n")
PLAYERS = ("CREATE TABLE players (id INTEGER PRIMARY KEY, name TEXT, score INTEGER, team TEXT);\n"
           "INSERT INTO players VALUES (1, 'Mia', 90, 'Red'), (2, 'Leo', 75, 'Blue'),\n"
           "  (3, 'Ana', 90, 'Red'), (4, 'Tom', NULL, 'Blue');\n"
           "CREATE TABLE teams (name TEXT, base TEXT);\n"
           "INSERT INTO teams VALUES ('Red', 'Mars'), ('Blue', 'Moon');\n")


def pq(difficulty, qtype, text, choices, correct, explanation, query, **kw):
    """A question about the players table: the table is shown above the query."""
    q(difficulty, qtype, text, choices, correct, explanation, code=SHOWN + query, statics=PLAYERS, **kw)


# ============================================================ Beginner (12)
q(B, "QuickQuestion", "Which SQL keyword reads rows from a table?",
  ["GET", "READ", "SELECT", "FETCH"], 2,
  "SELECT chooses which columns to show, and FROM says which table they come from.")
pq(B, "MultipleChoice", "Which names does this query return?",
   ["Mia Ana", "Mia", "Mia Leo Ana", "Leo Tom"], 0,
   "Only Mia (90) and Ana (90) have a score above 80.",
   "SELECT name FROM players\nWHERE score > 80\nORDER BY id;", run="Mia\nAna")
q(B, "QuickQuestion", "Which symbol starts a one-line comment in SQL?",
  ["#", "//", "--", "**"], 2,
  "Everything after -- on a line is a comment.")
pq(B, "MultipleChoice", "What does this query return?",
   ["3", "4", "1", "255"], 1,
   "COUNT(*) counts every row of the table, and players has 4 rows.",
   "SELECT COUNT(*) FROM players;", run="4")
q(B, "QuickQuestion", "Which words sort the rows of a result?",
  ["SORT BY", "GROUP BY", "ARRANGE", "ORDER BY"], 3,
  "ORDER BY score sorts from small to big. ORDER BY score DESC sorts from big to small.")
pq(B, "FindError", "This query does not run. What is the error?",
   ["* cannot be used here", "FROM is spelled wrong: it says FORM", "players must be in quotes",
    "A query must end with a dot"], 1,
   "The keyword is FROM. SQL does not know FORM, so it reports a syntax error.",
   "SELECT * FORM players;", no_compile="syntax error")
pq(B, "MultipleChoice", "Which name does this query return?",
   ["Mia", "Leo", "Tom", "Ana"], 3,
   "Mia and Ana both have 90. The second sort, by name, puts Ana first. LIMIT 1 keeps only the first row.",
   "SELECT name FROM players\nORDER BY score DESC, name\nLIMIT 1;", run="Ana")
q(B, "QuickQuestion", "What does the * mean in SELECT * FROM players?",
  ["All columns", "Multiply", "Only the first column", "All tables"], 0,
  "SELECT * returns every column of the table.")
q(B, "CorrectDataStructure", "Which column type fits a price like 19.99 best?",
  ["INTEGER", "VARCHAR(5)", "BOOLEAN", "DECIMAL(5, 2)"], 3,
  "DECIMAL(5, 2) stores numbers with up to 5 digits, 2 of them after the decimal point, exactly.")
pq(B, "MultipleChoice", "What does this query return?",
   ["255", "NULL", "4", "An error"], 0,
   "SUM adds the scores and skips NULL: 90 + 75 + 90 = 255.",
   "SELECT SUM(score) FROM players;", run="255")
pq(B, "FindError", "This query gives an error. What is wrong?",
   ["= must be written as ==", "WHERE must come before SELECT",
    "Text must be in single quotes: 'Mia'", "name must be in capital letters"], 2,
   "Without quotes, SQL thinks Mia is the name of a column, and there is no such column.",
   "SELECT * FROM players\nWHERE name = Mia;", run="!no such column")
pq(B, "MultipleChoice", "Which names does this query return?",
   ["Mia Ana", "Leo Tom", "Leo", "Tom"], 1,
   "Leo and Tom are the players in the Blue team.",
   "SELECT name FROM players\nWHERE team = 'Blue'\nORDER BY id;", run="Leo\nTom")

# ============================================================ Amateur (10)
q(A, "CorrectModule", "Which function gives the average of a column?",
  ["MEAN(score)", "AVG(score)", "AVERAGE(score)", "MID(score)"], 1,
  "AVG() gives the average. Other aggregate functions are SUM, COUNT, MIN and MAX.")
q(A, "CorrectModule", "Which function gives the number of characters in a name?",
  ["COUNT(name)", "SIZE(name)", "LENGTH(name)", "CHARS(name)"], 2,
  "LENGTH('Mia') is 3. COUNT counts rows, not characters.")
pq(A, "FindError", "This should find Tom, whose score is missing, but it finds nobody. Which change fixes it?",
   ["WHERE score = 0", "WHERE score IS NULL", "WHERE score = 'NULL'", "WHERE NULL"], 1,
   "NULL means unknown, so score = NULL is never true. Use IS NULL to test for it.",
   "SELECT name FROM players\nWHERE score = NULL;", run="")
q(A, "CorrectDataStructure", "Every player needs a number that is never repeated and identifies them. Which column fits?",
  ["id INTEGER PRIMARY KEY", "id TEXT", "id INTEGER NULL", "id REAL"], 0,
  "A PRIMARY KEY must be unique and not empty, so it identifies exactly one row.")
q(A, "CorrectDataStructure", "Teams have their own table. Which column in players links each player to a team?",
  ["team_name TEXT UNIQUE", "teams TABLE", "team_id INTEGER REFERENCES teams(id)", "team_id INTEGER PRIMARY KEY"], 2,
  "A foreign key (REFERENCES) points to the primary key of another table.")
pq(A, "MultipleChoice", "What does this query return?",
   ["4", "1", "3", "2"], 3,
   "DISTINCT counts each different team only once: Red and Blue.",
   "SELECT COUNT(DISTINCT team) FROM players;", run="2")
pq(A, "MultipleChoice", "What does this query return?",
   ["4", "3", "0", "NULL"], 1,
   "COUNT(score) counts only rows where score is not NULL. Tom's score is NULL.",
   "SELECT COUNT(score) FROM players;", run="3")
pq(A, "FindError", "This query gives an error. Which change fixes it?",
   ["Use HAVING after GROUP BY: HAVING COUNT(*) > 1", "Write COUNT(team) instead of COUNT(*)",
    "Remove GROUP BY team", "Write WHERE COUNT(*) >= 1"], 0,
   "WHERE filters rows before they are grouped, so it cannot use COUNT. HAVING filters the groups.",
   "SELECT team FROM players\nWHERE COUNT(*) > 1\nGROUP BY team;", run="!misuse of aggregate")
pq(A, "MultipleChoice", "Which names does this query return?",
   ["Mia", "Mia Tom", "Tom", "Mia Ana Tom"], 1,
   "'M%' means starts with M (Mia). '%m' means ends with m (Tom).",
   "SELECT name FROM players\nWHERE name LIKE 'M%'\n   OR name LIKE '%m'\nORDER BY id;", run="Mia\nTom")
q(A, "CorrectModule", "Leo's score must change to 80. Which statement does this?",
  ["UPDATE players SET score = 80 WHERE name = 'Leo';", "CHANGE players score = 80 WHERE name = 'Leo';",
   "INSERT INTO players (score) VALUES (80);", "SET players.score = 80;"], 0,
  "UPDATE changes rows that already exist. Without the WHERE it would change every player.")

# ============================================================ Professional (8)
pq(P, "MultipleChoice", "What does this query return?",
   ["63.75", "85.0", "NULL", "An error"], 1,
   "AVG skips NULL, so it divides by 3 players, not 4: 255 / 3 = 85.0.",
   "SELECT AVG(score) FROM players;", run="85.0",
   hint="Does AVG count the row where score is NULL?")
q(P, "CorrectDataStructure",
  "The players table has a million rows, and you search by name all the time. What makes these searches fast?",
  ["CREATE INDEX idx_name ON players(name);", "ORDER BY name in every query", "A second copy of the table",
   "SELECT DISTINCT name"], 0,
  "An index works like the index of a book: the database finds a name without reading every row.",
  hint="Think of the pages at the back of a book.")
q(P, "CorrectModule", "Tom's score is NULL. Which function shows 0 instead of NULL?",
  ["IFNOT(score, 0)", "NVL0(score)", "ZERO(score)", "COALESCE(score, 0)"], 3,
  "COALESCE gives the first value that is not NULL: the score, or 0 when the score is NULL.",
  hint="The function name means \"come together\".")
pq(P, "MultipleChoice", "The teams table has Red with base Mars and Blue with base Moon. What does this query return?",
   ["Mars", "Moon", "Leo", "No rows"], 1,
   "JOIN matches each player with the team row of the same name. Leo (id 2) is in Blue, and Blue's base is Moon.",
   "SELECT t.base\nFROM players p\nJOIN teams t ON p.team = t.name\nWHERE p.id = 2;", run="Moon",
   hint="Find player 2's team first, then look it up in teams.")
q(P, "FindError", "This should delete only Tom, but it deleted every player. What is missing?",
  ["A semicolon", "The word TABLE", "A WHERE clause: WHERE name = 'Tom'", "An ORDER BY clause"], 2,
  "Without WHERE, DELETE removes every row of the table.",
  hint="How does the database know which rows you mean?",
  code="DELETE FROM players;")
pq(P, "MultipleChoice", "Which team does this query return?",
   ["Blue", "Red", "Red Blue", "No rows"], 1,
   "Red's average is 90. Blue's is 75, because Tom's NULL is skipped. Only Red is above 80.",
   "SELECT team FROM players\nGROUP BY team\nHAVING AVG(score) > 80;", run="Red",
   hint="Work out each team's average. Remember that AVG skips NULL.")
q(P, "FindError", "The second INSERT fails. Why?",
  ["A table needs at least two columns", "UNIQUE stops the same email from being stored twice",
   "Text cannot contain the @ sign", "INSERT must list the column names"], 1,
  "email TEXT UNIQUE means no two rows may have the same email.",
  hint="Read the column definition again.",
  code="CREATE TABLE users (\n  email TEXT UNIQUE\n);\nINSERT INTO users VALUES ('a@x.com');\n"
       "INSERT INTO users VALUES ('a@x.com');",
  run="!UNIQUE constraint failed")
q(P, "CorrectDataStructure", "Each student takes many courses, and each course has many students. How do you store this?",
  ["A third table enrollments(student_id, course_id)", "A course column in students",
   "A student column in courses", "One big table with every column"], 0,
  "A many-to-many relationship needs a link table with one row for each student and course pair.",
  hint="Neither table alone can hold \"many\" on both sides.")

# ============================================================ Legend (5)
pq(L, "MultipleChoice", "What does this query return?",
   ["3", "4", "0", "1"], 2,
   "id NOT IN (1, NULL) means id <> 1 AND id <> NULL. id <> NULL is never true, so no row passes.",
   "SELECT COUNT(*) FROM players\nWHERE id NOT IN (1, NULL);", run="0",
   hint="Any comparison with NULL is unknown, never true.")
pq(L, "MultipleChoice", "Which name does this query return?",
   ["Ana", "Mia", "Leo", "No rows"], 2,
   "Mia and Ana tie for rank 1. RANK then skips to 3 for the next player, Leo.",
   "SELECT name FROM (\n  SELECT name, RANK() OVER (ORDER BY score DESC) AS r\n  FROM players\n) WHERE r = 3;",
   run="Leo",
   hint="With RANK, a tie uses up the next rank number too.")
q(L, "CorrectModule", "Move 50 coins from Mia to Leo: both changes must happen, or neither. What do you use?",
  ["Two UPDATE statements one after the other", "A transaction: BEGIN, both UPDATEs, then COMMIT",
   "An index on coins", "A VIEW"], 1,
  "A transaction is all or nothing. If anything fails before COMMIT, ROLLBACK undoes every change.",
  hint="What if the program crashes between the two UPDATEs?")
q(L, "FindError", "This code builds a query from what the user typed. What is the danger?",
  ["The query is too slow", "Names cannot be longer than 10 characters",
   "SQL injection: typing ' OR '1'='1 changes the query. Use a parameter (?) instead", "SELECT * is not allowed"], 2,
  "The user's text becomes part of the SQL itself. A parameter keeps it as data: WHERE name = ?",
  hint="What if the user types a quote character?",
  code="sql = \"SELECT * FROM users WHERE name = '\"\n      + input + \"'\";")
q(L, "MultipleChoice", "What does this query return?",
  ["5", "10", "15", "It never stops"], 2,
  "A recursive query is SQL's loop: it starts with 1 and adds n + 1 while n < 5, giving 1 to 5. Their sum is 15.",
  hint="List the rows: 1, then 2, ... until the WHERE stops it.",
  code="WITH RECURSIVE c(n) AS (\n  SELECT 1\n  UNION ALL\n  SELECT n + 1 FROM c WHERE n < 5\n)\n"
       "SELECT SUM(n) FROM c;",
  run="15")

# ============================================================ 5 more per level, so every play gets a different mix
pq(B, "MultipleChoice", "Which names does this query return?",
   ["Leo", "Leo Tom", "Mia Ana", "Tom"], 0,
   "Only Leo (75) has a score below 80. Tom's score is NULL (unknown), and NULL is never less than 80.",
   "SELECT name FROM players\nWHERE score < 80\nORDER BY id;", run="Leo")
q(B, "QuickQuestion", "Which keyword removes repeated rows from a result?",
  ["UNIQUE", "DISTINCT", "SINGLE", "ONLY"], 1,
  "SELECT DISTINCT returns each different row only once.")
pq(B, "MultipleChoice", "What does this query return?",
   ["75", "90", "NULL", "255"], 1,
   "MAX() gives the biggest score in the column. NULL values are skipped.",
   "SELECT MAX(score) FROM players;", run="90")
pq(B, "FindError", "This query does not run. What is the error?",
   ["ORDER must be followed by BY: ORDER BY name", "WHERE must come after ORDER", "80 must be in quotes",
    "name must be in capital letters"], 0,
   "Sorting is written ORDER BY. ORDER alone is a syntax error.",
   "SELECT name FROM players\nWHERE score > 80\nORDER name;", no_compile="syntax error")
q(B, "QuickQuestion", "Which statement adds a new row to a table?",
  ["ADD", "INSERT INTO", "UPDATE", "CREATE ROW"], 1,
  "INSERT INTO players VALUES (...) adds a row. UPDATE changes rows that are already there.")

pq(A, "MultipleChoice", "Which teams does this query return?",
   ["Red Blue Red Blue", "Blue Red", "Red", "Blue"], 1,
   "DISTINCT keeps each team only once, and ORDER BY puts them in alphabetical order.",
   "SELECT DISTINCT team FROM players\nORDER BY team;", run="Blue\nRed")
pq(A, "MultipleChoice", "Which names does this query return?",
   ["Ana", "Mia Ana", "Mia Ana Leo", "Ana Tom"], 1,
   "'%a' means any text that ends with a. Mia and Ana end with a; Leo and Tom do not.",
   "SELECT name FROM players\nWHERE name LIKE '%a'\nORDER BY id;", run="Mia\nAna")
q(A, "CorrectDataStructure", "A player must never be saved without a name. Which column definition makes sure of this?",
  ["name TEXT NOT NULL", "name TEXT NULL", "name TEXT DEFAULT NULL", "name NULLABLE TEXT"], 0,
  "NOT NULL makes the database refuse any row in which the name is missing.")
pq(A, "FindError", "This query gives an error. What is wrong?",
   ["There is no column called nme: the column is name", "SELECT needs a * as well",
    "The table must be called player", "A query cannot end with a semicolon"], 0,
   "SQL only knows the columns that the table has. nme is a spelling mistake for name.",
   "SELECT nme FROM players;", run="!no such column")
pq(A, "MultipleChoice", "What does this query return?",
   ["255", "180", "90", "2"], 1,
   "Only the Red players count: Mia (90) and Ana (90). 90 + 90 = 180.",
   "SELECT SUM(score) FROM players\nWHERE team = 'Red';", run="180")

pq(P, "MultipleChoice", "Which name does this query return?",
   ["Leo", "Tom", "Mia", "Leo Tom"], 0,
   "The inner query finds the smallest score, 75. MIN() skips Tom's NULL, so only Leo matches.",
   "SELECT name FROM players\nWHERE score = (SELECT MIN(score)\n               FROM players);", run="Leo",
   hint="Does MIN() count a NULL score?")
pq(P, "MultipleChoice", "What does this query return?",
   ["1", "2", "3", "0"], 1,
   "Leo (75) fails. Tom's score is NULL, so the WHEN test is not true and ELSE gives 'fail' too: 2 rows.",
   "SELECT COUNT(*) FROM players\nWHERE CASE WHEN score >= 80\n      THEN 'pass' ELSE 'fail' END = 'fail';", run="2",
   hint="When score is NULL, is score >= 80 true?")
pq(P, "FindError", "This should give every player 5 more points, but Tom still has no score. Why?",
   ["NULL + 5 is still NULL: a missing score stays missing", "UPDATE changes only the first row",
    "score must be in quotes", "SET must come before UPDATE"], 0,
   "Any calculation with NULL gives NULL. Use COALESCE(score, 0) + 5 to start missing scores at 0.",
   "UPDATE players\nSET score = score + 5;\nSELECT score FROM players\nWHERE name = 'Tom';", run="",
   hint="What is NULL plus a number?")
q(P, "CorrectDataStructure",
  "Every order belongs to one customer, and deleting a customer must also delete that customer's orders. Which column fits in orders?",
  ["customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE", "customer_id INTEGER",
   "customer TEXT UNIQUE", "customer_id INTEGER PRIMARY KEY"], 0,
  "REFERENCES links each order to a customer, and ON DELETE CASCADE removes the orders when the customer is deleted.",
  hint="Something must happen to the orders when their customer is deleted.")
q(P, "QuickQuestion", "Which statement removes the whole players table, both its rows and its structure?",
  ["DROP TABLE players;", "DELETE FROM players;", "TRUNCATE players;", "REMOVE players;"], 0,
  "DROP TABLE removes the table completely. DELETE FROM only removes the rows and keeps the empty table.",
  hint="One statement empties the table but keeps it; another removes it completely.")

pq(L, "MultipleChoice", "Which name does this query return?",
   ["Leo", "Ana", "Tom", "No row"], 0,
   "RANK() gives Mia and Ana rank 1 (both 90), skips rank 2, and gives Leo rank 3. NULL sorts last here.",
   "SELECT name FROM (\n  SELECT name, RANK() OVER\n    (ORDER BY score DESC) AS r\n  FROM players)\nWHERE r = 3;",
   run="Leo", hint="RANK() gives equal scores the same rank, then skips a number.")
pq(L, "MultipleChoice", "What does this query return?",
   ["4", "3", "2", "1"], 2,
   "DISTINCT removes the repeated 90, and COUNT() skips NULL, so only 90 and 75 are counted.",
   "SELECT COUNT(DISTINCT score) FROM players;", run="2",
   hint="DISTINCT removes repeats, and COUNT() of a column skips NULL.")
pq(L, "FindError", "This should count the players whose score is not 75, but it returns 0. Why?",
   ["The NULL in the list makes every NOT IN test unknown, so no row passes", "NOT IN cannot be used with numbers",
    "COUNT(*) skips every row", "75 must be in quotes"], 0,
   "score NOT IN (75, NULL) also asks whether score <> NULL, which is always unknown. Unknown is never true.",
   "SELECT COUNT(*) FROM players\nWHERE score NOT IN (75, NULL);", run="0",
   hint="Is 90 different from NULL? SQL cannot say.")
q(L, "CorrectDataStructure",
  "Each player may have many tags, such as 'fast' or 'new', and you must find every player with one tag quickly. Which design is best?",
  ["A table player_tags(player_id, tag) with an index on tag", "One TEXT column with the tags joined by commas",
   "A new column for each possible tag", "A separate table for each tag"], 0,
  "One row per player and tag keeps the data simple, and an index on tag finds the players at once.",
  hint="Keep one value in each cell, and help the search with an index.")
pq(L, "MultipleChoice", "Which names does this query return?",
   ["Mia Ana", "Mia Leo Ana", "Leo", "Mia Leo Ana Tom"], 1,
   "The average is worked out for each player's own team. Red's is 90 and Blue's is 75 (NULL is skipped). "
   "Tom's NULL score fails the test.",
   "SELECT name FROM players p\nWHERE score >= (SELECT AVG(score)\n  FROM players q WHERE q.team = p.team)\n"
   "ORDER BY id;", run="Mia\nLeo\nAna",
   hint="The average is worked out again for each player's own team.")

# ============================================================ final challenge
FINAL = {
    "title": "The Last Cipher",
    "description": "The Boss Bug has broken the script that prints the passcode of the cell. "
                   "Find every wrong line and choose the right fix. You may make 3 mistakes.",
    "lines": [
        "CREATE TABLE cipher (pos INTEGER, code INTEGER);",
        "INSERT INTO cipher VALUE",
        "  (1, 72), (2, 79), (3, 80), (4, 69);",
        "",
        "WITH RECURSIVE f(n, v) AS (",
        "  SELECT 1, 2",
        "  UNION ALL",
        "  SELECT n + 1, v * 2 FROM f WHERE n <= 9",
        "),",
        "w(word) AS (",
        "  SELECT GROUP_CONCAT(CHAR(code), ''",
        "    ORDER BY pos DESC)",
        "  FROM cipher",
        ")",
        "SELECT word + '-' + MAX(v) FROM w, f;",
    ],
    "errors": [
        {"line": 2,
         "hint": "Check the spelling of the keyword that comes before the rows.",
         "fixChoices": ["INSERT cipher INTO VALUES", "INSERT INTO cipher VALUES", "INSERT INTO cipher ROWS",
                        "ADD INTO cipher VALUES"],
         "correctFixIndex": 1,
         "explanation": "The keyword is VALUES, with an S."},
        {"line": 8,
         "hint": "Count the rows this makes. Does it stop at 2 to the power 9?",
         "fixChoices": ["  SELECT n + 1, v * 2 FROM f WHERE n <= 10", "  SELECT n + 1, v * 2 FROM f WHERE n < 8",
                        "  SELECT n + 1, v + 2 FROM f WHERE n < 9", "  SELECT n + 1, v * 2 FROM f WHERE n < 9"],
         "correctFixIndex": 3,
         "explanation": "Wrong loop: n <= 9 makes one row too many and doubles to 1024. n < 9 stops at 2 to the power 9 = 512."},
        {"line": 12,
         "hint": "Read the letters in the order this line joins them.",
         "fixChoices": ["    ORDER BY pos)", "    ORDER BY code)", "    ORDER BY code DESC)", "    ORDER BY pos DESC, code)"],
         "correctFixIndex": 0,
         "explanation": "Wrong order: DESC joins the letters backwards (EPOH). The letters must go in pos order."},
        {"line": 15,
         "hint": "In SQL, + adds numbers. Which operator joins text?",
         "fixChoices": ["SELECT word, '-', MAX(v) FROM w, f;", "SELECT CONCAT(word + '-' + MAX(v)) FROM w, f;",
                        "SELECT word || '-' || MAX(v) FROM w, f;", "SELECT word & '-' & MAX(v) FROM w, f;"],
         "correctFixIndex": 2,
         "explanation": "+ adds numbers in SQL. Text is joined with ||."},
    ],
    "passcode": "HOPE-512",
}


# ============================================================ how to run SQL (SQLite)
class SQL(Runner):
    def __init__(self):
        self.sqlite = shutil.which("sqlite3")
        if not self.sqlite:
            sys.exit("The sqlite3 program was not found.")

    def wrap(self, name, body, statics):
        return (statics or "") + "\n" + body + "\n"

    def compile_run(self, workdir, name, source):
        r = subprocess.run([self.sqlite, "-bail", ":memory:"], input=source, capture_output=True,
                           text=True, timeout=20)
        if "syntax error" in r.stderr or "incomplete input" in r.stderr:
            return False, r.stderr, "", ""
        return True, "", r.stdout.strip(), r.stderr


if __name__ == "__main__":
    sys.exit(build("SQL", "sql", Q, FINAL, SQL()))
