from authoring import Q, PLAYERS

# ---- sorting and limiting --------------------------------------------------------------------------------------------------
Q("R2-01", "Which two words sort the rows of a result?",
  right="ORDER BY", wrong=["SORT BY", "GROUP BY", "ARRANGE BY"],
  hint="The first word is the English word for putting things in order.",
  why="ORDER BY sorts the rows of a result by one or more columns. GROUP BY forms groups, and the other two words are not SQL.")
Q("R2-03", "In which order does this query list the names?", code=PLAYERS + "SELECT name FROM players\nORDER BY score DESC, name;",
  right="Ana Mia Leo Tom", wrong=["Mia Ana Leo Tom", "Leo Ana Mia Tom", "Tom Ana Mia Leo"], verify={"mode": "sql"},
  hint="The highest score comes first, and the name breaks the tie between the two players with 90.",
  why="Mia and Ana both have 90, so the name decides, and Ana comes before Mia in the alphabet. Leo follows with 75, and Tom, who has no score, comes last in a descending order.")
Q("R2-04", "What does LIMIT 3 do to a result?",
  right="It keeps only the first three rows", wrong=["It keeps only the rows with the number 3", "It skips the first three rows", "It sorts the rows by the third column"],
  hint="Think of a limit on the number of rows that are shown.",
  why="LIMIT 3 cuts the result after three rows. It is usually written together with ORDER BY, so that the first rows are the right ones.")
Q("R2-05", "In which direction does ORDER BY sort when no direction is written?", code=PLAYERS + "SELECT score FROM players\nWHERE score IS NOT NULL\nORDER BY score;",
  right="Ascending: from the smallest to the largest", wrong=["Descending: from the largest to the smallest", "In a random order", "In the order of the ids"],
  verify={"mode": "sql", "expected": "75 90 90"},
  hint="Look at the result of the query above.",
  why="Without a direction ORDER BY sorts ascending (ASC). The word DESC must be written to reverse the order.")
Q("R2-06", "Which query shows the names of the three best players?",
  right="SELECT name FROM players ORDER BY score DESC LIMIT 3;", wrong=["SELECT name FROM players ORDER BY score LIMIT 3;", "SELECT name FROM players LIMIT 3 ORDER BY score DESC;", "SELECT name FROM players ORDER BY score DESC LIMIT 2;"],
  hint="The best score must come first, and LIMIT is written after ORDER BY.",
  why="ORDER BY score DESC puts the highest scores first, and LIMIT 3 keeps three rows. Without DESC the lowest scores come first, and LIMIT must be the last clause.",
  verify={"mode": "template", "template": PLAYERS + "{choice}", "expected": "Mia Ana Leo"})
Q("R2-07", "Fill in the blank with the keyword that reverses the order.", code=PLAYERS + "SELECT name FROM players\nWHERE score IS NOT NULL\nORDER BY score ___, id;", out="Mia Ana Leo",
  right="DESC", wrong=["ASC", "DOWN", "REVERSE"],
  hint="The word is the short form of descending.",
  why="DESC sorts from the largest to the smallest. ASC is the normal direction, and the other words are not SQL keywords.")
Q("R2-08", "Fill in the blank with the column that breaks the tie between the two players with 90.", code=PLAYERS + "SELECT name FROM players\nWHERE score = 90\nORDER BY score, ___;", out="Ana Mia",
  right="name", wrong=["id", "team", "score"],
  hint="The names must be in alphabetical order.",
  why="Both players have the score 90, so the second column decides. Sorted by name, Ana comes before Mia.")
Q("R2-09", "Fill in the blank with the number of rows to skip so that the result starts at the second player.", code=PLAYERS + "SELECT name FROM players\nORDER BY id LIMIT 2 OFFSET ___;", out="Leo Ana",
  right="1", wrong=["0", "2", "3"],
  hint="OFFSET counts the rows that are skipped, not the row where the result starts.",
  why="OFFSET 1 skips the first row, so the result starts with Leo, and LIMIT 2 keeps two rows: Leo and Ana.")
Q("R2-10", "Fill in the blank with the clause that keeps only the first row of the sorted result.", code=PLAYERS + "SELECT name FROM players\nORDER BY score DESC, id ___ 1;", out="Mia",
  right="LIMIT", wrong=["TOP", "FIRST", "ONLY"],
  hint="The clause is also used to keep the first three rows, or the first ten.",
  why="LIMIT 1 keeps only the first row of the result. TOP belongs to another database system, and FIRST and ONLY are not clauses.")
Q("R2-11", "Which condition finds the players of the Blue team with a score of 70 or more?",
  right="WHERE team = 'Blue' AND score >= 70", wrong=["WHERE team = 'Blue' OR score >= 70", "WHERE team = 'Blue' AND score >= 80", "WHERE team = 'Blue', score >= 70"],
  hint="Both parts must be true for the same player.",
  why="AND keeps only the rows for which both parts are true: Leo is in the Blue team and has 75. OR would also keep every other player with a high score.",
  verify={"mode": "template", "template": PLAYERS + "SELECT name FROM players {choice};", "expected": "Leo"})
Q("R2-12", "Which condition finds the players of the Red team or the Blue team?",
  right="WHERE team = 'Red' OR team = 'Blue'", wrong=["WHERE team = 'Red' AND team = 'Blue'", "WHERE team = 'Red' OR 'Blue'", "WHERE team IN 'Red', 'Blue'"],
  hint="One player cannot be in two teams, so one of the two parts is enough.",
  why="OR keeps a row when at least one part is true. AND would need both teams at once, and 'Blue' alone is not a comparison.",
  verify={"mode": "template", "template": PLAYERS + "SELECT name FROM players {choice};", "expected": "Mia Leo Ana Tom"})
Q("R2-13", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE score IS NOT NULL\nORDER BY score DESC, id;",
  right="Mia Ana Leo", wrong=["Leo Mia Ana", "Ana Mia Leo", "Mia Leo Ana"], verify={"mode": "sql"},
  hint="The highest score comes first, and the id breaks the tie.",
  why="Mia and Ana have 90, and the smaller id decides, so Mia comes first. Leo has 75 and comes last. Tom is left out because he has no score.")
Q("R2-14", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nORDER BY name;",
  right="Ana Leo Mia Tom", wrong=["Mia Leo Ana Tom", "Tom Mia Leo Ana", "Ana Mia Leo Tom"], verify={"mode": "sql"},
  hint="Sort the names alphabetically.",
  why="Without a direction the names are sorted from A to Z: Ana, Leo, Mia and Tom.")
Q("R2-15", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nORDER BY score DESC, id\nLIMIT 2;",
  right="Mia Ana", wrong=["Mia Leo", "Ana Leo", "Leo Tom"], verify={"mode": "sql"},
  hint="Sort first, then keep the first two rows.",
  why="After the sort the order is Mia, Ana, Leo, Tom. LIMIT 2 keeps the first two names.")
Q("R2-16", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE score IS NOT NULL\nORDER BY score, name DESC;",
  right="Leo Mia Ana", wrong=["Leo Ana Mia", "Mia Ana Leo", "Ana Mia Leo"], verify={"mode": "sql"},
  hint="The first column sorts upwards, and the second column sorts downwards.",
  why="The lowest score comes first, so Leo is first. The two players with 90 are sorted by name in a descending order, so Mia comes before Ana.")
Q("R2-17", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nORDER BY score DESC, id;",
  right="Mia Ana Leo Tom", wrong=["Tom Mia Ana Leo", "Mia Ana Tom Leo", "Leo Mia Ana Tom"], verify={"mode": "sql"},
  hint="A missing value counts as smaller than every number.",
  why="NULL is smaller than any number, so in a descending order Tom, who has no score, comes last.")
Q("R2-18", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nORDER BY id\nLIMIT 1 OFFSET 1;",
  right="Leo", wrong=["Mia", "Ana", "Tom"], verify={"mode": "sql"},
  hint="OFFSET 1 skips the first row, and LIMIT 1 keeps one row.",
  why="The rows are in the order of the ids. The first row (Mia) is skipped, and one row is kept: Leo.")
Q("R2-19", "This query does not run. What is the error?", code=PLAYERS + "SELECT name FROM players\nORDER score;",
  right="The word BY is missing after ORDER", wrong=["score must be written in capital letters", "ORDER needs a second table", "The query needs a LIMIT clause"],
  verify={"mode": "compile_fails"},
  hint="The clause that sorts has two words.",
  why="The clause is ORDER BY. The word ORDER alone is not a clause, so the database cannot read the query.")
Q("R2-20", "This query does not run. What is the error?", code=PLAYERS + "SELECT name FROM players\nLIMIT 2 ORDER BY score;",
  right="LIMIT must be written after ORDER BY", wrong=["LIMIT needs a column name", "ORDER BY must be written in small letters", "score must be written in quotation marks"],
  verify={"mode": "compile_fails"},
  hint="Compare the order of the clauses with the order of a normal query.",
  why="The clauses must follow the fixed order: SELECT, FROM, WHERE, ORDER BY, LIMIT. LIMIT comes last.")

# ---- AND, OR, NOT ----------------------------------------------------------------------------------------------------------
Q("R2-21", "Which keyword joins two conditions so that both must be true?",
  right="AND", wrong=["OR", "ALSO", "PLUS"],
  hint="The word is the same as in everyday English.",
  why="AND keeps a row only when both conditions are true. OR keeps it when at least one is true.")
Q("R2-22", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' AND score = 75;",
  right="No rows", wrong=["Mia Ana", "Leo", "Mia Leo Ana"], verify={"mode": "sql", "expected": ""},
  hint="Is there a player of the Red team with the score 75?",
  why="Both parts must be true. The Red players have 90, and the only player with 75 is in the Blue team, so no row is returned.")
Q("R2-23", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' OR score = 75;",
  right="Mia Leo Ana", wrong=["Mia Ana", "Leo", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="A row is kept when at least one of the two parts is true.",
  why="Mia and Ana are in the Red team, and Leo has 75, so three rows are kept. Tom matches neither part.")
Q("R2-24", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE NOT team = 'Red';",
  right="Leo Tom", wrong=["Mia Ana", "Leo", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="NOT reverses the condition that follows it.",
  why="NOT keeps the rows for which the condition is false, which are the players who are not in the Red team.")
Q("R2-25", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' OR team = 'Blue'\n  AND score = 75;",
  right="Mia Leo Ana", wrong=["Leo", "Mia Ana", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="AND is worked out before OR when there are no brackets.",
  why="The part team = 'Blue' AND score = 75 is worked out first and finds Leo. OR then adds every player of the Red team, so Mia, Leo and Ana are returned.")
Q("R2-26", "Which condition is the shortest way to write score >= 70 AND score <= 90?",
  right="score BETWEEN 70 AND 90", wrong=["score IN (70, 90)", "score = 70 TO 90", "score LIKE '70-90'"],
  hint="One keyword takes both limits and includes them.",
  why="BETWEEN 70 AND 90 includes both limits. IN (70, 90) would accept only the two numbers themselves.",
  verify={"mode": "template", "template": PLAYERS + "SELECT name FROM players WHERE {choice};", "expected": "Mia Leo Ana"})
Q("R2-27", "Fill in the blank with the keyword that makes both conditions necessary.", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Blue' ___ score > 70;", out="Leo",
  right="AND", wrong=["OR", "NOT", "BOTH"],
  hint="Only a player who is in the Blue team and has a score above 70 is wanted.",
  why="With AND both parts must be true, so only Leo is returned. OR would also return every other player with a score above 70.")
Q("R2-28", "Fill in the blank with the keyword that makes one of the two conditions enough.", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' ___ score = 75;", out="Mia Leo Ana",
  right="OR", wrong=["AND", "NOT", "ELSE"],
  hint="A player may match the first part or the second part.",
  why="OR keeps a row when at least one part is true: the Red players and Leo. AND would return no row at all.")
Q("R2-29", "Fill in the blank with the brackets that make the OR condition work first.", code=PLAYERS + "SELECT name FROM players\nWHERE ___ AND score = 75;", out="Leo",
  right="(team = 'Red' OR team = 'Blue')", wrong=["team = 'Red' OR team = 'Blue'", "[team = 'Red' OR team = 'Blue']", "{team = 'Red' OR team = 'Blue'}"],
  hint="Only round brackets group conditions in SQL.",
  why="With round brackets the OR is worked out first, and only then AND checks the score. Without them AND is worked out first and Mia and Ana are returned too.")
Q("R2-30", "Fill in the blank with the keyword that reverses a condition.", code=PLAYERS + "SELECT name FROM players\nWHERE ___ team = 'Red';", out="Leo Tom",
  right="NOT", wrong=["NO", "NEVER", "!"],
  hint="The keyword is written before the condition that it reverses.",
  why="NOT turns true into false and false into true, so only the players who are not in the Red team remain.")
Q("R2-31", "Which condition finds the players of the Red team and of the Blue team with IN?",
  right="WHERE team IN ('Red', 'Blue')", wrong=["WHERE team IN 'Red', 'Blue'", "WHERE team IN ('Red' 'Blue')", "WHERE team IN (Red, Blue)"],
  hint="The values are written in round brackets and separated by commas.",
  why="IN takes a list of values in brackets, and each text value has its own quotation marks. It replaces several OR conditions.",
  verify={"mode": "template", "template": PLAYERS + "SELECT name FROM players {choice};", "expected": "Mia Leo Ana Tom"})
Q("R2-32", "Which condition finds the players whose name is not Mia and whose score is above 70?",
  right="WHERE name <> 'Mia' AND score > 70", wrong=["WHERE name <> 'Mia' OR score > 70", "WHERE name <> 'Mia' AND score < 70", "WHERE name <> Mia AND score > 70"],
  hint="Both parts must be true, and the text value needs quotation marks.",
  why="AND needs both parts: the name must differ from Mia, and the score must be above 70. That finds Leo and Ana.",
  verify={"mode": "template", "template": PLAYERS + "SELECT name FROM players {choice};", "expected": "Leo Ana"})
Q("R2-33", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' AND score > 80;",
  right="Mia Ana", wrong=["Leo Tom", "Mia Leo Ana", "Ana"], verify={"mode": "sql"},
  hint="Both conditions must be true for the same player.",
  why="Mia and Ana are in the Red team and have 90. The Blue players do not match the first part.")
Q("R2-34", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Blue' OR score = 90;",
  right="Mia Leo Ana Tom", wrong=["Leo Tom", "Mia Ana", "Leo"], verify={"mode": "sql"},
  hint="Check each player against the first part and then against the second part.",
  why="Leo and Tom are in the Blue team, and Mia and Ana have 90, so every player is returned.")
Q("R2-35", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE name = 'Leo' OR team = 'Red'\n  AND score > 80;",
  right="Mia Leo Ana", wrong=["Mia Ana", "Leo", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="Work out the AND first, then the OR.",
  why="team = 'Red' AND score > 80 finds Mia and Ana. OR adds Leo, because his name matches the first part.")
Q("R2-36", "What does this query return?", code=PLAYERS + "SELECT name FROM players\nWHERE id NOT IN (1, 2);",
  right="Ana Tom", wrong=["Mia Leo", "Ana", "Mia Leo Ana Tom"], verify={"mode": "sql"},
  hint="NOT IN keeps the rows whose value is not in the list.",
  why="The ids 1 and 2 belong to Mia and Leo, so they are left out. Ana and Tom remain.")
Q("R2-37", "This query should return only Leo, but it also returns Mia and Ana. Which condition fixes it?",
  code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' OR team = 'Blue' AND score = 75;",
  find="WHERE team = 'Red' OR team = 'Blue' AND score = 75;", out="Leo",
  right="WHERE (team = 'Red' OR team = 'Blue') AND score = 75;", wrong=["WHERE team = 'Red' AND team = 'Blue' AND score = 75;", "WHERE team = 'Red' OR (team = 'Blue' AND score = 75);", "WHERE team = 'Red' OR team = 'Blue' OR score = 75;"],
  hint="AND is worked out before OR unless brackets change it.",
  why="Without brackets the query means: Red, or Blue with 75. Brackets around the two teams make the score apply to both of them.")
Q("R2-38", "This query does not run. What is the error?", code=PLAYERS + "SELECT name FROM players\nWHERE team = 'Red' score > 80;",
  right="A keyword such as AND is missing between the two conditions", wrong=["score must be written in quotation marks", "The word WHERE must be written twice", "The text Red needs double quotation marks"],
  verify={"mode": "compile_fails"},
  hint="Two conditions need a word between them.",
  why="Two conditions are joined with AND or OR. Without a joining word the database cannot read the query.")
Q("R2-39", "This query should return the players who are in neither the Red nor the Blue team, but it returns everybody. Which condition fixes it?",
  code=PLAYERS + "SELECT name FROM players\nWHERE team <> 'Red' OR team <> 'Blue';",
  find="WHERE team <> 'Red' OR team <> 'Blue';", out="",
  right="WHERE team <> 'Red' AND team <> 'Blue';", wrong=["WHERE team <> 'Red' OR team = 'Blue';", "WHERE team = 'Red' OR team = 'Blue';", "WHERE team <> 'Red' OR team <> 'Red';"],
  hint="Every team is different from at least one of the two names.",
  why="A player is always not Red or not Blue, so the OR is always true. A player who is in neither team must be not Red AND not Blue.")
Q("R2-40", "This query should return the players with the score 75 or 90, but it returns everybody. Which condition fixes it?",
  code=PLAYERS + "SELECT name FROM players\nWHERE score = 75 OR 90;",
  find="WHERE score = 75 OR 90;", out="Mia Leo Ana",
  right="WHERE score = 75 OR score = 90;", wrong=["WHERE score = 75 AND 90;", "WHERE score = 75 OR = 90;", "WHERE score = (75, 90);"],
  hint="Each side of OR must be a complete condition.",
  why="The number 90 alone counts as true, so the OR is always true. Each part needs its own comparison: score = 75 OR score = 90.")
