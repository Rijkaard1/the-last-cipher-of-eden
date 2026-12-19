from authoring import Q, OL, PLAYERS, PLAYERS_SQL, TEAMS_SETUP

T = "The table teams has the rows Red with the base Mars and Blue with the base Moon. "

# ---- aggregates and groups -------------------------------------------------------------------------------------------------
Q("R5-06", "Fill in the blank with the aggregate function that gives the average score.", code=PLAYERS + "SELECT ___(score) FROM players;", out="85.0",
  right="AVG", wrong=["SUM", "MEAN", "MID"],
  hint="The function name is the short form of the word average.",
  why="AVG(score) adds the three scores 90, 75 and 90 and divides by three. The missing score of Tom is skipped. SUM would give 255.")
Q("R5-07", "Fill in the blank with the column that counts the players of each team.", code=PLAYERS + "SELECT team, COUNT(*) FROM players\nGROUP BY ___;", out="Blue 2 Red 2",
  right="team", wrong=["id", "name", "score"],
  hint="One group is needed for each team.",
  why="GROUP BY team forms one group for each team and counts its players: two in Blue and two in Red. Another column would form other groups.")
Q("R5-08", "Fill in the blank with the keyword that keeps only the groups with an average score above 80.", code=PLAYERS + "SELECT team FROM players\nGROUP BY team\n___ AVG(score) > 80;", out="Red",
  right="HAVING", wrong=["WHERE", "WHEN", "IF"],
  hint="The keyword filters groups, and WHERE filters single rows.",
  why="HAVING is applied after the groups are formed, so it can use AVG. WHERE cannot use an aggregate function.")
Q("R5-09", "Fill in the blank with the keyword that gives the average a name.", code=PLAYERS + "SELECT team, AVG(score) ___ average\nFROM players\nGROUP BY team\nORDER BY average;", out="Blue 75.0 Red 90.0",
  right="AS", wrong=["IS", "TO", "BY"],
  hint="The same keyword gives a name to any column in the result.",
  why="AS gives the computed column the name average, which ORDER BY can use. The groups are then in the order Blue (75.0) and Red (90.0).")
Q("R5-10", "Which design fits a column that stores a count that is never negative?",
  right="INTEGER with the rule CHECK (count >= 0)", wrong=["TEXT", "INTEGER without any rule", "DATE"],
  hint="The type must hold whole numbers, and a rule can refuse negative values.",
  why="An INTEGER holds whole numbers, and the CHECK rule makes the database refuse a negative value.")
Q("R5-11", "Where should the running total of the scores be calculated?",
  right="In the query, with SUM or another aggregate function, when it is needed", wrong=["In a column that is changed by hand after every insert", "In a separate table of texts", "In the name of the table"],
  hint="A stored total can become wrong when one row is changed and the total is not.",
  why="A computed value is always correct, because it is worked out from the current rows. A stored total must be kept up to date by hand.")
Q("R5-12", "Which query finds the teams with more than one player?",
  right="SELECT team FROM players GROUP BY team HAVING COUNT(*) > 1;", wrong=["SELECT team FROM players WHERE COUNT(*) > 1 GROUP BY team;", "SELECT team FROM players GROUP BY team HAVING COUNT(*) > 2;", "SELECT team FROM players HAVING COUNT(*) > 1 GROUP BY team;"],
  hint="The groups are formed first, and then they are filtered.",
  why="GROUP BY forms the groups and HAVING keeps the groups with more than one row. WHERE cannot use COUNT, and HAVING must come after GROUP BY.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Blue Red"})
Q("R5-21", "This query does not run. What is the error?", code=PLAYERS + "SELECT team FROM players\nHAVING COUNT(*) > 1\nGROUP BY team;",
  right="HAVING must be written after GROUP BY", wrong=["COUNT(*) must be written as COUNT(team)", "team must be written in quotation marks", "The query needs a WHERE clause"],
  verify={"mode": "compile_fails"},
  hint="HAVING filters the groups, so the groups must exist first.",
  why="The clauses follow a fixed order: GROUP BY comes before HAVING.")
Q("R5-22", "This query should count all four players, but it returns 3. What is the error?", code=PLAYERS + "SELECT COUNT(score) FROM players;",
  right="COUNT(score) does not count the rows in which score is NULL", wrong=["COUNT cannot be used on a number column", "The query needs GROUP BY", "COUNT(score) counts only the best score"],
  verify={"mode": "sql", "expected": "3"},
  hint="Tom has no score.",
  why="COUNT(column) counts only the rows in which that column has a value. COUNT(*) counts all rows.")
Q("R5-23", "This query should show the average score, but it shows 0.0. What is the error?", code=PLAYERS + "SELECT AVG(name) FROM players;",
  right="AVG is used on the column name, which holds texts, instead of the column score", wrong=["AVG cannot be used without GROUP BY", "name must be written in quotation marks", "The query needs the keyword DISTINCT"],
  verify={"mode": "sql", "expected": "0.0"},
  hint="Which column holds numbers?",
  why="A text has no numeric value, so AVG treats each name as 0 and gives 0.0. The function must be applied to the column score.")
OL("R5-24", "Put the lines in the right order so that the query shows the number of scored players of each team in the order of the teams.",
   ["SELECT team, COUNT(*)", "FROM players", "WHERE score IS NOT NULL", "GROUP BY team", "HAVING COUNT(*) >= 1", "ORDER BY team;"],
   verify={"mode": "order", "expected": "Blue 1 Red 2", "setup": PLAYERS_SQL},
   hint="The rows are filtered first, then grouped, then the groups are filtered, and the result is sorted last.",
   why="WHERE works on single rows before the groups are formed, HAVING works on the groups, and ORDER BY is the last clause.")

# ---- subqueries ------------------------------------------------------------------------------------------------------------
Q("R5-26", "Where can a subquery appear?",
  right="In WHERE, in FROM and in SELECT", wrong=["Only after the word LIMIT", "Only in the first line of a query", "Only in a CREATE TABLE statement"],
  hint="A subquery is a query that gives a value, a list or a table to the outer query.",
  why="A subquery can give a value to a comparison in WHERE, a table to FROM, or a column to SELECT.")
Q("R5-27", "What does a subquery that returns one value allow?",
  right="A comparison of a column with that value, such as score > (SELECT AVG(score) FROM players)", wrong=["A sort of the rows by that value only", "A new table with the name of the value", "A second WHERE clause without a condition"],
  hint="One value can be used like a number in a comparison.",
  why="A subquery with one value works like a number, so it can stand on the right of =, >, < and the other comparison operators.")
Q("R5-28", T + "Fill in the blank with the keyword that tests whether a value is in the list that the subquery returns.",
  code=PLAYERS + "SELECT name FROM players\nWHERE team ___ (SELECT name FROM teams\n                WHERE base = 'Mars');", out="Mia Ana",
  right="IN", wrong=["ON", "AT", "TO"], verify={"mode": "substitute", "find": "___", "expected": "Mia Ana", "setup": TEAMS_SETUP},
  hint="The subquery returns a list of team names.",
  why="IN is true when the value is one of the values of the list. The other words are not operators.")
Q("R5-29", "Fill in the blank with the subquery that gives the highest score.", code=PLAYERS + "SELECT name FROM players\nWHERE score = ___;", out="Mia Ana",
  right="(SELECT MAX(score) FROM players)", wrong=["SELECT MAX(score) FROM players", "[SELECT MAX(score) FROM players]", "{SELECT MAX(score) FROM players}"],
  hint="A subquery is written inside round brackets.",
  why="Round brackets surround the subquery, so that the database knows where it begins and ends. Other brackets are not accepted.")
Q("R5-30", "Which design finds the players with the highest score and stays correct when the scores change?",
  right="A subquery with MAX(score), which always uses the current data", wrong=["The number 90 written in the query by hand", "A copy of the table with only one row", "A column that stores the highest score in every row"],
  hint="Ask what happens to the query when a score changes.",
  why="A subquery is worked out again each time the query runs. A number written by hand or a stored copy becomes wrong as soon as the data changes.")
Q("R5-31", "Which query finds the players with a score above the average?",
  right="SELECT name FROM players WHERE score > (SELECT AVG(score) FROM players);", wrong=["SELECT name FROM players WHERE score > AVG(score);", "SELECT name FROM players WHERE score > (SELECT MAX(score) FROM players);", "SELECT name FROM players WHERE score > (SELECT AVG(score) FROM players;"],
  hint="The average is calculated by a subquery in round brackets.",
  why="The subquery gives the average, 85, and the comparison keeps the scores above it. An aggregate cannot be used directly in WHERE, and no score is above the maximum.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Mia Ana"})
Q("R5-32", T + "Which query finds the teams that have at least one player with a score above 85?",
  right="SELECT name FROM teams WHERE name IN (SELECT team FROM players WHERE score > 85);", wrong=["SELECT name FROM teams WHERE name IN (SELECT team FROM players WHERE score > 95);", "SELECT name FROM teams WHERE name IN (SELECT score FROM players WHERE score > 85);", "SELECT name FROM teams WHERE name IN SELECT team FROM players WHERE score > 85;"],
  hint="The subquery must give the names of teams, and the limit must be 85.",
  why="The subquery returns the teams of the players with a score above 85, which is Red. The outer query then keeps the teams in that list.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Red", "setup": TEAMS_SETUP})
Q("R5-37", "This query should return the players with the highest score, but it returns nobody. Which subquery fixes it?",
  code=PLAYERS + "SELECT name FROM players\nWHERE score = (SELECT score FROM players\n               ORDER BY id DESC);",
  find="(SELECT score FROM players\n               ORDER BY id DESC)", out="Mia Ana",
  right="(SELECT MAX(score) FROM players)", wrong=["(SELECT MIN(score) FROM players)", "(SELECT COUNT(score) FROM players)", "(SELECT score FROM players WHERE id = 4)"],
  hint="The subquery returns a row for every player, but only one value is wanted.",
  why="The subquery gives a whole column, and the database uses only its first value, which is the missing score of Tom. MAX(score) gives one value: the highest score.")
Q("R5-38", "This query does not run. What is the error?", code=PLAYERS + "SELECT name FROM players\nWHERE score > SELECT AVG(score) FROM players;",
  right="The subquery is not written in round brackets", wrong=["AVG cannot be used in a subquery", "score must be written in quotation marks", "The query needs GROUP BY"],
  verify={"mode": "compile_fails"},
  hint="Look at the part after the greater-than sign.",
  why="A subquery must be surrounded by round brackets. Without them the database cannot read the second SELECT.")
Q("R5-39", "This query does not run. What is the error?", code=PLAYERS + "SELECT name FROM players\nWHERE id IN (SELECT id, team FROM players\n             WHERE score > 80);",
  right="The subquery selects two columns, but IN needs one", wrong=["IN cannot be used with a subquery", "score must be written in quotation marks", "The subquery needs ORDER BY"],
  verify={"mode": "compile_fails"},
  hint="Count the columns after the inner SELECT.",
  why="IN compares one value with a list of values, so the subquery may return only one column.")
OL("R5-40", "Put the lines in the right order so that the query shows the players with a score above the average.",
   ["SELECT name", "FROM players", "WHERE score > (", "    SELECT AVG(score)", "    FROM players", ");"],
   verify={"mode": "order", "expected": "Mia Ana", "setup": PLAYERS_SQL},
   hint="The outer query comes first, and the subquery is inside the brackets that are closed last.",
   why="The outer SELECT and FROM come first, then WHERE with the opening bracket. The inner SELECT and FROM follow, and the closing bracket ends the query.")
