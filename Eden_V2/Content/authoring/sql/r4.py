from authoring import Q, OL, PLAYERS, PLAYERS5, PLAYERS_SQL, TEAMS_SETUP, BASES_SETUP

T = "The table teams has the rows Red with the base Mars and Blue with the base Moon. "
J = "FROM players JOIN teams ON players.team = teams.name"
ALL = "Mia Mars Leo Moon Ana Mars Tom Moon"

# ---- why tables are joined -------------------------------------------------------------------------------------------------
Q("R4-01", "Why is data split into several tables?",
  right="So that information is not repeated in many rows", wrong=["So that queries run without WHERE", "Because a table may have only two columns", "So that NULL values disappear"],
  hint="Think of the base of the team Red, which would be written again for every Red player.",
  why="If the team and its base are stored once in a table of teams, the players only need the name of the team. A change then has to be made in one place only.")
Q("R4-02", "What is a foreign key?",
  right="A column that holds the key of a row in another table", wrong=["A key that opens another database", "A column that may never be empty", "The first column of every table"],
  hint="The word foreign means that the key belongs to another table.",
  why="A foreign key refers to the primary key of another table, such as the column team of the players that refers to the name of a team.")
Q("R4-03", "What does a JOIN do to the rows of two tables?",
  right="It pairs the rows that have a matching value", wrong=["It deletes the rows that match", "It adds the two tables below each other", "It sorts the rows of both tables"],
  hint="The matching is described by the condition after ON.",
  why="A JOIN combines each row of one table with the rows of the other table for which the joining condition is true.")
Q("R4-04", "What is the difference between INNER JOIN and LEFT JOIN?",
  right="LEFT JOIN also keeps the rows of the left table that have no match", wrong=["LEFT JOIN keeps only the rows without a match", "INNER JOIN keeps all the rows of both tables", "There is no difference"],
  hint="Think of a player whose team is not in the table of teams.",
  why="INNER JOIN returns only the pairs that match. LEFT JOIN also returns each row of the left table without a match, with NULL in the columns of the right table.")
Q("R4-05", "Which condition links each player to the team of the player?", code="players(id, name, score, team)  teams(name, base)",
  right="ON players.team = teams.name", wrong=["ON players.id = teams.name", "ON players.team = teams.base", "ON players.name = teams.name"],
  hint="The column team of the players holds the name of a team.",
  why="The column team of the players must be equal to the column name of the teams. The other conditions compare columns that do not belong together.",
  verify={"mode": "template", "template": PLAYERS + "SELECT players.name, teams.base FROM players JOIN teams {choice};", "expected": ALL, "setup": TEAMS_SETUP})
Q("R4-06", T + "A fifth player, Zed, is in the team Green, which is not in the table teams. Which names does this query return?",
  code=PLAYERS5 + "SELECT players.name\nFROM players INNER JOIN teams\n  ON players.team = teams.name;",
  right="Mia Leo Ana Tom", wrong=["Mia Leo Ana Tom Zed", "Zed", "Mia Leo Ana Tom NULL"],
  verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="An INNER JOIN keeps only the players for whom a team is found.",
  why="Zed has no matching team, so the INNER JOIN leaves his row out. The other four players are returned.")
Q("R4-07", "Which table is kept in full by a LEFT JOIN?",
  right="The table that is written before the word JOIN", wrong=["The table that is written after JOIN", "Both tables", "Neither table"],
  hint="The word left refers to the position in the text of the query.",
  why="In A LEFT JOIN B every row of A is kept, even when no row of B matches. The table written first is the left table.")
Q("R4-08", "What must be written when both tables have a column with the same name, such as name?",
  right="The name of the table before the column, such as teams.name", wrong=["The word UNIQUE before the column", "Nothing, because the database takes the first column", "The column name in quotation marks"],
  hint="The database must be told which table the column belongs to.",
  why="A column name that exists in both tables is ambiguous. The table name (or its alias) in front of the column makes it clear.")

# ---- fill in the blank -----------------------------------------------------------------------------------------------------
Q("R4-09", T + "Fill in the blank with the keyword that starts a join.", code=PLAYERS + "SELECT players.name, teams.base\nFROM players ___ teams\n  ON players.team = teams.name;", out=ALL,
  right="JOIN", wrong=["JOINT", "ADD", "LINK"], verify={"mode": "substitute", "find": "___", "expected": ALL, "setup": TEAMS_SETUP},
  hint="The keyword has four letters, and it is also the name of the operation.",
  why="JOIN connects the second table to the first one. The other words are not SQL keywords.")
Q("R4-10", T + "Fill in the blank with the keyword that introduces the joining condition.", code=PLAYERS + "SELECT players.name, teams.base\nFROM players JOIN teams\n  ___ players.team = teams.name;", out=ALL,
  right="ON", wrong=["IF", "BY", "IN"], verify={"mode": "substitute", "find": "___", "expected": ALL, "setup": TEAMS_SETUP},
  hint="The keyword is only two letters long.",
  why="ON is followed by the condition that says which rows of the two tables belong together.")
Q("R4-11", T + "Fill in the blank with the table whose column name is shown next to the name of the player.", code=PLAYERS + "SELECT players.name, ___.name\nFROM players JOIN teams\n  ON players.team = teams.name;", out="Mia Red Leo Blue Ana Red Tom Blue",
  right="teams", wrong=["players", "team", "base"], verify={"mode": "substitute", "find": "___", "expected": "Mia Red Leo Blue Ana Red Tom Blue", "setup": TEAMS_SETUP},
  hint="The second column must be the name of the team, not the name of a player.",
  why="teams.name is the name of the team. players.name would show the name of the player twice, and team and base are not tables.")
Q("R4-12", "A fifth player, Zed, is in the team Green, which is not in the table teams. Fill in the blank so that Zed is shown too.", code=PLAYERS5 + "SELECT players.name, teams.base\nFROM players ___ JOIN teams\n  ON players.team = teams.name;", out=ALL + " Zed NULL",
  right="LEFT", wrong=["INNER", "RIGHT", "OUTER"], verify={"mode": "substitute", "find": "___", "expected": ALL + " Zed NULL", "setup": TEAMS_SETUP},
  hint="The player is in the table that is written first, before JOIN.",
  why="A LEFT JOIN keeps every row of the players, and the base of Zed is NULL because no team matches. INNER and RIGHT would leave Zed out.")
Q("R4-13", T + "Fill in the blank with the alias of the table teams.", code=PLAYERS + "SELECT p.name, t.base\nFROM players p JOIN teams ___\n  ON p.team = t.name;", out=ALL,
  right="t", wrong=["AS", "tm", "p"], verify={"mode": "substitute", "find": "___", "expected": ALL, "setup": TEAMS_SETUP},
  hint="The alias must be the same short name that is used in the rest of the query.",
  why="The alias t is written after the table name and is used in t.base and t.name. Another alias would not be found, and p is already used for the players.")
Q("R4-14", T + "Fill in the blank with the second table.", code=PLAYERS + "SELECT players.name, teams.base\nFROM players JOIN ___\n  ON players.team = teams.name;", out=ALL,
  right="teams", wrong=["team", "bases", "base"], verify={"mode": "substitute", "find": "___", "expected": ALL, "setup": TEAMS_SETUP},
  hint="The query uses teams.base and teams.name later on.",
  why="The joined table is called teams. The other names are not tables of this database.")
Q("R4-16", "Which column links an order to the customer who made it?",
  right="A foreign key customer_id in the table orders", wrong=["A primary key order_id in the table customers", "The name of the customer written in every column", "A column with only NULL values in both tables"],
  hint="Each order holds the key of its customer.",
  why="The table orders holds the key of the customer as a foreign key. The join then pairs each order with the row of its customer.")
Q("R4-17", T + "Zed plays in the team Green, which is not in the table teams. Which query finds the players that have no team in the table teams?",
  right="SELECT players.name FROM players LEFT JOIN teams ON players.team = teams.name WHERE teams.name IS NULL;",
  wrong=["SELECT players.name FROM players INNER JOIN teams ON players.team = teams.name WHERE teams.name IS NULL;", "SELECT players.name FROM players LEFT JOIN teams ON players.team = teams.name WHERE teams.name = NULL;", "SELECT players.name FROM players LEFT JOIN teams ON players.team = teams.name WHERE players.team IS NULL;"],
  hint="A player without a match gets NULL in the columns of the teams.",
  why="The LEFT JOIN keeps Zed with NULL in teams.name, and IS NULL finds that row. An INNER JOIN never has such rows, and a comparison with = NULL is never true.",
  verify={"mode": "template", "template": PLAYERS5 + "{choice}", "expected": "Zed", "setup": TEAMS_SETUP})

# ---- predict ---------------------------------------------------------------------------------------------------------------
Q("R4-19", T + "How many rows does this query return?", code=PLAYERS + "SELECT COUNT(*)\nFROM players JOIN teams\n  ON players.team = teams.name;",
  right="4", wrong=["2", "6", "8"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="Each player is paired with the one team that matches.",
  why="The team Red has two players and the team Blue has two players, and every player is paired once, so there are four rows.")
Q("R4-20", T + "A fifth player, Zed, is in the team Green, which is not in the table teams. What does this query return?",
  code=PLAYERS5 + "SELECT players.name, teams.base\nFROM players LEFT JOIN teams\n  ON players.team = teams.name;",
  right=ALL + " Zed NULL", wrong=[ALL, "Zed NULL", ALL + " Zed Green"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="A LEFT JOIN keeps the player without a match and shows NULL.",
  why="The LEFT JOIN returns all five players. Zed has no matching team, so his base is NULL.")
Q("R4-21", T + "What does this query return?", code=PLAYERS + "SELECT players.name\nFROM players JOIN teams\n  ON players.team = teams.name\nWHERE teams.base = 'Moon';",
  right="Leo Tom", wrong=["Mia Ana", "Mars Moon", "Leo"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="Find the team with the base Moon first.",
  why="The team Blue has the base Moon, and its players are Leo and Tom.")
Q("R4-22", T + "The table bases has the rows Mars with 225 and Moon with 384 (the distance in million kilometres). What does this query return?",
  code=PLAYERS + "SELECT players.name, bases.km\nFROM players\nJOIN teams ON players.team = teams.name\nJOIN bases ON teams.base = bases.name\nWHERE players.id = 2;",
  right="Leo 384", wrong=["Leo 225", "Leo Moon", "Moon 384"], verify={"mode": "sql", "setup": TEAMS_SETUP + " " + BASES_SETUP},
  hint="Follow the path from the player to the team, and from the team to the base.",
  why="Leo plays in the team Blue. The base of Blue is Moon, and the distance of Moon is 384.")
Q("R4-23", T + "What does this query return?", code=PLAYERS + "SELECT players.name, teams.base\nFROM players JOIN teams\n  ON players.team = teams.name\nORDER BY teams.base, players.name;",
  right="Ana Mars Mia Mars Leo Moon Tom Moon", wrong=["Mia Mars Ana Mars Leo Moon Tom Moon", "Leo Moon Tom Moon Ana Mars Mia Mars", "Ana Mars Leo Moon Mia Mars Tom Moon"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="Sort by the base first, and by the name inside each base.",
  why="Mars comes before Moon in the alphabet, and inside each base the names are in alphabetical order: Ana and Mia, then Leo and Tom.")
Q("R4-24", T + "What does this query return?", code=PLAYERS + "SELECT p.name, t.base\nFROM players p JOIN teams t\n  ON p.team = t.name\nWHERE p.score >= 90;",
  right="Mia Mars Ana Mars", wrong=["Mia Mars", "Mia Red Ana Red", "Mars Mars"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="Only the players with at least 90 points are kept.",
  why="Mia and Ana have 90 points, and both are in the team Red, whose base is Mars.")

# ---- find the error --------------------------------------------------------------------------------------------------------
Q("R4-25", T + "This query counts the players with their teams and returns 8, but there are only four players. What is the error?",
  code=PLAYERS + "SELECT COUNT(*)\nFROM players JOIN teams;",
  right="The ON condition is missing, so every row is paired with every row", wrong=["COUNT(*) counts every row twice", "The table teams must be written first", "The query needs a WHERE clause with a text value"],
  verify={"mode": "sql", "expected": "8", "setup": TEAMS_SETUP},
  hint="Four players and two teams give eight pairs.",
  why="Without ON every player is paired with every team, which gives 4 x 2 = 8 rows. The condition ON players.team = teams.name keeps only the right pairs.")
Q("R4-26", T + "This query does not run. What is the error?", code=PLAYERS + "SELECT name\nFROM players JOIN teams\n  ON players.team = teams.name;",
  right="Both tables have a column called name, so the table name must be written before it", wrong=["name must be written in quotation marks", "JOIN needs the word INNER", "The query needs a LIMIT clause"],
  verify={"mode": "compile_fails", "setup": TEAMS_SETUP},
  hint="Which of the two columns called name is meant?",
  why="The database cannot choose between players.name and teams.name, so it reports an ambiguous column name.")
Q("R4-27", T + "This query should list the players, but it returns nothing. What is the error?", code=PLAYERS + "SELECT players.name\nFROM players JOIN teams\n  ON players.id = teams.name;",
  right="The ON condition compares the id of a player with the name of a team", wrong=["The table teams has no column called name", "SELECT must list the table teams", "JOIN cannot be used with the column id"],
  verify={"mode": "sql", "expected": "", "setup": TEAMS_SETUP},
  hint="Compare the two columns in the condition. Can a number be equal to a team name?",
  why="A number is never equal to a team name, so no pair matches. The condition must compare the column team with the column name of the teams.")
Q("R4-28", T + "A fifth player, Zed, is in the team Green. This query should show all five players with their base, but Zed disappears. What is the error?",
  code=PLAYERS5 + "SELECT players.name, teams.base\nFROM players LEFT JOIN teams ON players.team = teams.name\nWHERE teams.base IS NOT NULL\nORDER BY players.id;",
  right="The WHERE condition removes the rows without a match, so the LEFT JOIN has no effect", wrong=["A LEFT JOIN cannot be used with WHERE", "IS NOT NULL must be written as <> NULL", "teams.base must be written as players.base"],
  verify={"mode": "sql", "expected": ALL, "setup": TEAMS_SETUP},
  hint="What is the value of teams.base in the row of Zed?",
  why="For Zed the base is NULL, and the condition IS NOT NULL removes that row again. The condition on the second table turns the LEFT JOIN into an INNER JOIN.")

# ---- put the clauses in order ----------------------------------------------------------------------------------------------
OL("R4-29", "Put the lines in the right order so that the query shows the players of the team with the base Moon.",
   ["SELECT players.name", "FROM players", "JOIN teams", "ON players.team = teams.name", "WHERE teams.base = 'Moon';"],
   verify={"mode": "order", "expected": "Leo Tom", "setup": PLAYERS_SQL + " " + TEAMS_SETUP},
   hint="ON must follow the JOIN line, and WHERE comes last.",
   why="The columns come first, then the first table, the join with its condition, and the filter at the end.")
OL("R4-30", "Put the lines in the right order so that the query shows every player with the base in alphabetical order of the names.",
   ["SELECT players.name, teams.base", "FROM players", "LEFT JOIN teams", "ON players.team = teams.name", "ORDER BY players.name;"],
   verify={"mode": "order", "expected": "Ana Mars Leo Moon Mia Mars Tom Moon", "setup": PLAYERS_SQL + " " + TEAMS_SETUP},
   hint="ORDER BY is the last clause of the query.",
   why="The join and its condition come before the sort order, which is the last line.")

# ---- a join with a filter, design and aliases ------------------------------------------------------------------------------
Q("R4-31", T + "Which filter shows only the players of the Red team after the join?",
  right="WHERE teams.name = 'Red'", wrong=["WHERE teams.name = Red", "WHERE teams.base = 'Red'", "WHERE players.team = 'red'"],
  hint="Red is the name of a team, written as a text value.",
  why="teams.name = 'Red' compares the name of the team with the text Red. The base is Mars or Moon, a text without quotation marks is a column name, and a small r is a different text.",
  verify={"mode": "template", "template": PLAYERS + "SELECT players.name FROM players JOIN teams ON players.team = teams.name {choice};", "expected": "Mia Ana", "setup": TEAMS_SETUP})
Q("R4-32", T + "Which query shows the name of each player and the base of the team?",
  right="SELECT players.name, teams.base FROM players JOIN teams ON players.team = teams.name;", wrong=["SELECT players.name, base FROM players, teams;", "SELECT name, base FROM players JOIN teams;", "SELECT players.name, teams.base FROM players JOIN teams ON players.id = teams.name;"],
  hint="Two columns from two tables, joined with a condition that links them.",
  why="The join condition pairs each player with the team of that player. Without it every player is paired with every team, and a wrong condition matches nothing.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": ALL, "setup": TEAMS_SETUP})
Q("R4-33", T + "Fill in the blank with the sort order of the result.", code=PLAYERS + "SELECT players.name, teams.base\nFROM players JOIN teams\n  ON players.team = teams.name\nORDER BY ___;", out="Ana Mars Mia Mars Leo Moon Tom Moon",
  right="teams.base, players.name", wrong=["players.name, teams.base", "teams.name", "name"], verify={"mode": "substitute", "find": "___", "expected": "Ana Mars Mia Mars Leo Moon Tom Moon", "setup": TEAMS_SETUP},
  hint="The base must be the first sort column, and the name breaks the ties.",
  why="Sorted by base and then by name, the order is Ana, Mia (Mars) and Leo, Tom (Moon). The column name alone is ambiguous.")
Q("R4-34", T + "Fill in the blank with the keyword that renames the base in the result.", code=PLAYERS + "SELECT players.name, teams.base ___ home\nFROM players JOIN teams\n  ON players.team = teams.name\nORDER BY home, players.name;", out="Ana Mars Mia Mars Leo Moon Tom Moon",
  right="AS", wrong=["IS", "TO", "BY"], verify={"mode": "substitute", "find": "___", "expected": "Ana Mars Mia Mars Leo Moon Tom Moon", "setup": TEAMS_SETUP},
  hint="The same keyword is used to rename any column.",
  why="AS gives the column the new name home, which ORDER BY can use afterwards.")
Q("R4-35", "Which type should a foreign key have when it points to a primary key of the type INTEGER?",
  right="INTEGER", wrong=["TEXT", "BOOLEAN", "DATE"],
  hint="The values of the two columns must be able to match.",
  why="The foreign key holds the values of the primary key, so it has the same type. Numbers and texts do not match each other.")
Q("R4-36", "Players can play in many games, and every game has many players. Which design links them?",
  right="A third table that holds the id of a player and the id of a game in every row", wrong=["A column in players that lists all the games", "A column in games that lists all the players", "Two tables with the same name"],
  hint="One column cannot hold a whole list of values.",
  why="A table between the two, with the key of a player and the key of a game in each row, represents the many-to-many link, and two joins can read it.")
Q("R4-37", "Which statement lists the names of all the tables of an SQLite database?",
  right="SELECT name FROM sqlite_master WHERE type = 'table';", wrong=["SHOW TABLES;", "LIST TABLES;", "SELECT name FROM tables;"],
  hint="SQLite keeps its own list of tables in a table that has a special name.",
  why="SQLite stores the tables in the table sqlite_master. The statement SHOW TABLES belongs to another database system.",
  verify={"mode": "template", "template": "{choice}", "expected": "players teams", "setup": PLAYERS_SQL + " " + TEAMS_SETUP})
Q("R4-38", T + "What does this query return?", code=PLAYERS + "SELECT p.name AS player, t.name AS team\nFROM players p JOIN teams t\n  ON p.team = t.name\nWHERE p.id IN (1, 2);",
  right="Mia Red Leo Blue", wrong=["Mia Mia Leo Leo", "Red Mia Blue Leo", "Mia Mars Leo Moon"], verify={"mode": "sql", "setup": TEAMS_SETUP},
  hint="The aliases p and t tell the two columns called name apart.",
  why="p.name is the name of the player and t.name is the name of the team, so the rows are Mia with Red and Leo with Blue.")
Q("R4-39", T + "This query does not run. What is the error?", code=PLAYERS + "SELECT p.name\nFROM players p JOIN teams t\n  ON p.team = t.name\nWHERE players.id = 1;",
  right="The table players has the alias p, so players.id must be written p.id", wrong=["The alias p must be written in capital letters", "WHERE cannot be used after a JOIN", "The query needs a second SELECT"],
  verify={"mode": "compile_fails", "setup": TEAMS_SETUP},
  hint="Look at how the table players is named in the FROM clause.",
  why="Once a table has an alias, the alias must be used in the whole query. The database no longer knows the name players.")
Q("R4-40", "This query does not run. What is the error?", code=PLAYERS + "SELECT name\nFROM players JOIN players\n  ON players.id = players.id;",
  right="The same table is used twice without an alias, so the database cannot tell the two uses apart", wrong=["A table cannot have an id column", "JOIN needs two different columns", "The query needs the keyword UNIQUE"],
  verify={"mode": "compile_fails"},
  hint="Both uses of the table have the same name.",
  why="A table that is used twice needs two different aliases, such as p1 and p2, so that each column can be named without doubt.")
