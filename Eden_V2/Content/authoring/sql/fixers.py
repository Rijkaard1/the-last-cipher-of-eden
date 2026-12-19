from authoring import FX, E, PLAYERS_SQL, TEAMS_SETUP, ZED_SETUP

# The programs are SQL scripts for SQLite. The tables are made by the entry "setup" of the verify file and are described in the text of
# the program, as in the questions: the player sees only the lines of the script.
TABLE = ("The table players has the columns id, name, score and team, and the rows 1 Mia 90 Red, 2 Leo 75 Blue, 3 Ana 90 Red "
         "and 4 Tom (no score) Blue. ")
TEAMS = "The table teams has the columns name and base, and the rows Red with the base Mars and Blue with the base Moon. "
SETUP = PLAYERS_SQL

# ---- 1 error each (Beginner) ----------------------------------------------------------------------------------------------
FX("The Unquoted Team", TABLE + "This query should show the name and the score of the players of the Red team.", 1,
   ["SELECT name, score",
    "FROM players",
    "WHERE team = 'Red';"], out="Mia 90\nAna 90", setup=SETUP,
   errors=[E(3, "WHERE team = Red;", ["WHERE team = 'red';", "WHERE team = 'Blue';", "WHERE team IS Red;"],
             "A text value must be written in single quotation marks. Without them, the database reads Red as the name of a column, which does not exist.",
             "Is Red a column or a text value? Look at how text values are written in SQL.")])

FX("The Missing BY", TABLE + "This query should show the names of all players, from the highest score to the lowest, and in the order of the names when two scores are equal.", 1,
   ["SELECT name",
    "FROM players",
    "ORDER BY score DESC, name;"], out="Ana\nMia\nLeo\nTom", setup=SETUP,
   errors=[E(3, "ORDER score DESC, name;", ["ORDER BY score DESC name;", "ORDER BY score, name DESC;", "SORT BY score DESC, name;"],
             "The clause that sorts the rows is written ORDER BY. The word BY is part of the keyword.",
             "Compare the first words of the last line with the keyword that sorts a result.")])

FX("The Wrong Comparison", TABLE + "This query should show the names of the players with a score above 80, in the order of the names.", 1,
   ["SELECT name",
    "FROM players",
    "WHERE score > 80",
    "ORDER BY name;"], out="Ana\nMia", setup=SETUP,
   errors=[E(3, "WHERE score < 80", ["WHERE score > 90", "WHERE score <> 80", "WHERE score = 80"],
             "The operator < keeps the scores below 80, which is the opposite of what is needed. The operator > keeps the scores above 80.",
             "The query shows the wrong player. Which way must the comparison sign point to keep the high scores?")])

FX("The NULL Test", TABLE + "This query should show the name of the player who has no score.", 1,
   ["SELECT name",
    "FROM players",
    "WHERE score IS NULL;"], out="Tom", setup=SETUP,
   errors=[E(3, "WHERE score = NULL;", ["WHERE score == NULL;", "WHERE score = 'NULL';", "WHERE score IS NOT NULL;"],
             "A missing value is not equal to anything, not even to NULL. The test for a missing value is written IS NULL.",
             "The query shows no row at all. Which keyword tests whether a value is missing?")])

FX("The Wrong Function", TABLE + "This query should show how many players the Blue team has.", 1,
   ["SELECT COUNT(*)",
    "FROM players",
    "WHERE team = 'Blue';"], out="2", setup=SETUP,
   errors=[E(1, "SELECT SUM(*)", ["SELECT COUNT(score)", "SELECT SUM(score)", "SELECT COUNT(DISTINCT score)"],
             "The function SUM adds the values of a column, and it cannot be used with a star. The function COUNT(*) counts the rows, including the rows with missing values.",
             "Which function counts rows, and which function adds values?")])

# ---- 2 errors each (Amateur) ----------------------------------------------------------------------------------------------
FX("The Team Average", TABLE + "This query should show each team with the average score of its players, in the order of the team names.", 2,
   ["SELECT team, AVG(score)",
    "FROM players",
    "GROUP BY team",
    "ORDER BY team;"], out="Blue 75.0\nRed 90.0", setup=SETUP,
   errors=[E(1, "SELECT team, SUM(score)", ["SELECT team, COUNT(score)", "SELECT team, MAX(score)", "SELECT team, AVG(name)"],
             "The function SUM adds the scores of a team, and the result is not an average. The function AVG gives the average.",
             "The numbers are too large. Which function calculates the average of a group?"),
           E(3, "GROUP team", ["GROUP BY name", "GROUP BY score", "GROUP BY team, name"],
             "The clause that forms groups is written GROUP BY, and it needs the column that makes the groups, here team.",
             "Compare the keyword with ORDER BY on the last line. What is missing?")])

FX("The Filtered Groups", TABLE + "This query should show each team whose average score is above 80, with its number of players.", 2,
   ["SELECT team, COUNT(*)",
    "FROM players",
    "GROUP BY team",
    "HAVING AVG(score) > 80;"], out="Red 2", setup=SETUP,
   errors=[E(3, "GROUP BY name", ["GROUP BY id", "GROUP BY team, name", "GROUP BY name, score"],
             "The groups must be the teams. Grouping by name makes one group for each player, so every count is 1.",
             "Each team should be one group. Which column holds the team?"),
           E(4, "WHERE AVG(score) > 80;", ["HAVING AVG(score) < 80;", "HAVING COUNT(*) > 80;", "HAVING AVG(score) > 90;"],
             "The clause WHERE works on single rows before the groups are formed, so it cannot use an aggregate function. The clause HAVING filters the groups.",
             "Which keyword filters groups, not single rows?")])

FX("The Join Condition", TABLE + TEAMS + "This query should show the name of each player with a score of at least 90, together with the base of the team.", 2,
   ["SELECT players.name, teams.base",
    "FROM players",
    "JOIN teams ON players.team = teams.name",
    "WHERE players.score >= 90;"], out="Mia Mars\nAna Mars", setup=PLAYERS_SQL + " " + TEAMS_SETUP,
   errors=[E(3, "JOIN teams ON players.team = teams.base", ["JOIN teams ON players.name = teams.name", "JOIN teams ON players.team <> teams.name", "JOIN teams ON players.id = teams.base"],
             "The join must pair a player with the team that has the same name. The column base holds a place, not the name of a team, so no row matches.",
             "Which column of teams holds the same kind of value as the column team of players?"),
           E(4, "WHERE players.score > 90;", ["WHERE players.score >= 100;", "WHERE players.score <= 90;", "WHERE teams.base = 'Moon';"],
             "The score 90 is not above 90, so the condition removes Mia and Ana. The condition must include the score 90, which is written >= 90.",
             "The query shows no row. Does the comparison include the number 90 itself?")])

FX("The Update Statement", TABLE + "This script should add the player 5, Zed, with a score of 60 in the team Green, raise the scores of the Green team by 10 and show Zed.", 2,
   ["INSERT INTO players VALUES (5, 'Zed', 60, 'Green');",
    "UPDATE players SET score = score + 10 WHERE team = 'Green';",
    "SELECT name, score FROM players WHERE id = 5;"], out="Zed 70", setup=SETUP,
   errors=[E(1, "INSERT players VALUES (5, 'Zed', 60, 'Green');", ["INSERT INTO players (5, 'Zed', 60, 'Green');", "INSERT INTO players VALUES (5, 'Zed', 60);", "INSERT INTO players VALUES (5, 'Zed', 'Green', 60);"],
             "A new row is added with INSERT INTO, followed by the table and the keyword VALUES. The word INTO is missing.",
             "Which word follows INSERT and comes before the name of the table?"),
           E(2, "UPDATE players score = score + 10 WHERE team = 'Green';", ["UPDATE players SET score = 10 WHERE team = 'Green';", "UPDATE players SET score = score + 10 WHERE team = Green;", "UPDATE players SET score + 10 WHERE team = 'Green';"],
             "An UPDATE statement lists the new values after the keyword SET. Without SET, the database cannot read the statement.",
             "Which keyword introduces the new values of an UPDATE statement?")])

# ---- Professional ---------------------------------------------------------------------------------------------------------
FX("The Delete Condition", TABLE + "This script should add the player 5, Zed, with a score of 60, delete the players with a score below 80 and show the names of the remaining players in the order of the numbers.", 3,
   ["INSERT INTO players VALUES (5, 'Zed', 60, 'Green');",
    "DELETE FROM players WHERE score < 80;",
    "SELECT name FROM players ORDER BY id;"], out="Mia\nAna\nTom", setup=SETUP,
   errors=[E(2, "DELETE FROM players;", ["DELETE FROM players WHERE score > 80;", "DELETE FROM players WHERE score = NULL;", "DELETE players WHERE score < 80;"],
             "A DELETE statement without WHERE removes every row of the table. The condition WHERE score < 80 limits the deletion to the low scores.",
             "The table is empty at the end. Which clause limits the rows that a DELETE statement removes?"),
           E(3, "SELECT name FROM players ORDER BY id DESC;", ["SELECT name FROM players ORDER BY name;", "SELECT name FROM players ORDER BY score;", "SELECT name FROM players ORDER BY team, id DESC;"],
             "The keyword DESC reverses the order, so the last player is shown first. The names must be shown in the order of the numbers, which is the normal ascending order.",
             "The names appear in the wrong order. Which keyword reverses the order, and is it wanted here?")])

FX("The Subquery", TABLE + "This query should show the names of the players with a score above the average score, in the order of the names.", 3,
   ["SELECT name",
    "FROM players",
    "WHERE score > (SELECT AVG(score) FROM players)",
    "ORDER BY name;"], out="Ana\nMia", setup=SETUP,
   errors=[E(3, "WHERE score > SELECT AVG(score) FROM players", ["WHERE score > (SELECT MAX(score) FROM players)", "WHERE score > (SELECT COUNT(score) FROM players)", "WHERE score IN (SELECT AVG(score) FROM players)"],
             "A subquery must be written in round brackets. Without them, the database cannot see where the inner query begins and ends.",
             "Look at the second SELECT. What must surround a query that is used inside another query?"),
           E(4, "ORDER BY name DESC;", ["ORDER BY score;", "ORDER BY id;", "ORDER BY name DESC, id;"],
             "The keyword DESC puts the names in the reverse order, so Mia comes before Ana. The names must be in the normal ascending order.",
             "The two names are in the wrong order. Which word changes the direction of the sort?")])

FX("The Left Join", TABLE + TEAMS + "The player 5, Zed, belongs to the team Green, which is not in the table teams. This query should show the players 4 and 5 with the base of their team, and NULL when the team has no base.", 3,
   ["SELECT players.name, teams.base",
    "FROM players",
    "LEFT JOIN teams ON players.team = teams.name",
    "WHERE players.id >= 4",
    "ORDER BY players.id;"], out="Tom Moon\nZed NULL", setup=PLAYERS_SQL + " " + TEAMS_SETUP + " " + ZED_SETUP,
   errors=[E(3, "JOIN teams ON players.team = teams.name", ["LEFT JOIN teams ON players.team = teams.base", "CROSS JOIN teams ON players.team = teams.name", "LEFT JOIN teams ON players.name = teams.name"],
             "A normal JOIN keeps only the players that have a matching team, so Zed disappears. A LEFT JOIN keeps every player and shows NULL when no team matches.",
             "Zed is missing from the result. Which kind of join keeps the rows of the left table that have no match?"),
           E(4, "WHERE teams.base IS NOT NULL", ["WHERE players.id > 4", "WHERE players.id >= 5", "WHERE teams.base IS NULL"],
             "The condition removes every row in which the base is NULL, which cancels the effect of the LEFT JOIN. The players 4 and 5 are chosen by their number.",
             "Which rows does the condition remove? Is that what the LEFT JOIN was meant to keep?")])

# ---- Legend ---------------------------------------------------------------------------------------------------------------
FX("The Transaction", TABLE + "This script should move 10 points from Mia to Leo in one transaction, save the change and show the two players in the order of the numbers.", 4,
   ["BEGIN;",
    "UPDATE players SET score = score - 10 WHERE id = 1;",
    "UPDATE players SET score = score + 10 WHERE id = 2;",
    "COMMIT;",
    "SELECT name, score FROM players WHERE id <= 2 ORDER BY id;"], out="Mia 80\nLeo 85", setup=SETUP,
   errors=[E(2, "UPDATE players SET score = 10 WHERE id = 1;", ["UPDATE players SET score = score + 10 WHERE id = 1;", "UPDATE players SET score = score - 1 WHERE id = 1;", "UPDATE players SET score - 10 WHERE id = 1;"],
             "The new score of Mia must be calculated from the old one: the old score minus 10. Assigning the number 10 replaces the score instead of lowering it.",
             "Mia has the score 10 instead of 80. Which expression gives the old score minus 10?"),
           E(3, "UPDATE players SET score = score + 10 WHERE id = 3;", ["UPDATE players SET score = score + 10 WHERE id = 1;", "UPDATE players SET score = score + 10 WHERE id = 4;", "UPDATE players SET score = score + 10 WHERE id = 22;"],
             "The points must go to Leo, whose number is 2. The number 3 is Ana, so Leo keeps his old score and Ana receives the points.",
             "Which player receives the points? Check the table for his number.")
           , E(4, "ROLLBACK;", ["CLOSE;", "SAVE;", "FINISH;"],
             "The statement ROLLBACK undoes all the changes of the transaction. The statement COMMIT saves them.",
             "The scores are back to their old values. Which statement saves the changes of a transaction?")])

FX("The Constraint", "This script should create a table of items with rules for the columns, add two items and show the sum of their prices.", 4,
   ["CREATE TABLE items (",
    "  id INTEGER PRIMARY KEY,",
    "  name TEXT NOT NULL,",
    "  price INTEGER CHECK (price >= 0)",
    ");",
    "INSERT INTO items VALUES (1, 'Key', 5);",
    "INSERT INTO items VALUES (2, 'Map', 8);",
    "SELECT SUM(price) FROM items;"], out="13",
   errors=[E(4, "  price INTEGER CHECK price >= 0", ["  price INTEGER CHECK (price > 100)", "  price INTEGER CHECK (price <= 0)", "  price INTEGER CHECK (price = 0)"],
             "The condition of a CHECK rule must be written in round brackets. Without them, the database cannot read the column definition.",
             "What must surround the condition of a CHECK rule?"),
           E(6, "INSERT INTO items VALUES (1, NULL, 5);", ["INSERT INTO items VALUES (1, 'Key', -5);", "INSERT INTO items VALUES (1, 'Key');", "INSERT INTO items VALUES (1, 'Key', 50);"],
             "The column name has the rule NOT NULL, so a row without a name is refused. The row must give the name Key.",
             "Which column has a rule that forbids a missing value? Is that value given?"),
           E(7, "INSERT INTO items VALUES (1, 'Map', 8);", ["INSERT INTO items VALUES (2, 'Map', 80);", "INSERT INTO items VALUES ('Map', 8);", "INSERT INTO items VALUES (2, 'Map', -8);"],
             "The number 1 is already used by the first item, and a PRIMARY KEY must be unique. The second item needs the number 2.",
             "Each item needs its own number. Which number is already used?")])

FX("The Report Query", TABLE + "This query should show each team that has players with a score, with the number of those players and the best score, from the best score to the lowest.", 4,
   ["SELECT team, COUNT(*) AS members, MAX(score) AS best",
    "FROM players",
    "WHERE score IS NOT NULL",
    "GROUP BY team",
    "HAVING COUNT(*) >= 1",
    "ORDER BY best DESC;"], out="Red 2 90\nBlue 1 75", setup=SETUP,
   errors=[E(3, "WHERE score = NOT NULL", ["WHERE score IS NULL", "WHERE score <> NULL", "WHERE score IS NOT 90"],
             "No comparison with the equals sign is true for a missing value. The test that keeps the players with a score is written IS NOT NULL.",
             "The query shows no row. Which keyword tests whether a value is present?"),
           E(5, "HAVING COUNT(*) >= 2", ["HAVING COUNT(*) > 1", "HAVING MAX(score) > 80", "HAVING COUNT(*) >= 3"],
             "A team with one player with a score must also be shown. The condition must keep every team that has at least one player.",
             "The Blue team is missing. How many players does a team need to be kept?"),
           E(6, "ORDER BY best;", ["ORDER BY team;", "ORDER BY best ASC;", "ORDER BY 3;"],
             "Without the keyword DESC, the rows are sorted from the lowest value to the highest, so the Blue team comes first. The best score must come first.",
             "The teams are in the wrong order. Which keyword puts the largest value first?")])
