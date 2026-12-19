from authoring import SC, E


SC("The Gate Relay",
   "Read the relay digits in ascending position order. Skip odd digits and zeros. Print the remaining digits as one decimal number.",
   [
       "WITH relay(pos, digit) AS (",
       "    VALUES (3,3), (1,9), (5,0), (4,8), (2,4), (7,6), (6,2)",
       ")",
       "SELECT group_concat(digit, '' ORDER BY pos)",
       "FROM relay",
       "WHERE digit % 2 = 0",
       "  AND digit <> 0;"
   ], [
       E(4, "SELECT group_concat(digit, '' ORDER BY digit)", [
           "SELECT group_concat(digit, '' ORDER BY pos DESC)",
           "SELECT group_concat(digit, '' ORDER BY digit DESC)",
           "SELECT group_concat(digit, ',' ORDER BY pos)"],
         "Ordering the aggregate by position restores the transmission sequence. The empty separator joins the digits without punctuation.",
         "Which column records the order of transmission?"),
       E(6, "WHERE digit % 2 = 1", ["WHERE digit % 3 = 0", "WHERE digit > 4", "WHERE digit < 4"],
         "Even digits leave a remainder of zero when divided by two.",
         "What remainder do 4 and 8 share when divided by two?"),
       E(7, "  OR digit <> 0;", ["  AND digit = 0;", "  AND digit >= 0;", "  AND digit > 2;"],
         "Both tests must hold. The second test removes zero, which passes the first test because it is even.",
         "Consider whether zero would pass the first test alone.")
   ], passcode="4826")


SC("The Watchtower",
   "Discard readings below 5. Among towers with at least three remaining readings, select the one with the greatest sum. Print its number times 100 plus that sum.",
   [
       "WITH log(tower, level) AS (",
       "    VALUES (1,20), (1,20), (2,5), (2,6), (2,7),",
       "           (3,5), (3,9), (3,11), (3,1)",
       ")",
       "SELECT tower * 100 + SUM(level)",
       "FROM log",
       "WHERE level >= 5",
       "GROUP BY tower",
       "HAVING COUNT(*) >= 3",
       "ORDER BY SUM(level) DESC",
       "LIMIT 1;"
   ], [
       E(7, "WHERE level > 5", ["WHERE level >= 1", "WHERE level < 5", "WHERE level <> 5"],
         "The threshold includes 5. Filtering rows before grouping removes the low reading from the total for tower 3.",
         "Should a reading equal to the threshold remain in the group?"),
       E(9, "HAVING COUNT(*) >= 2", ["HAVING COUNT(*) > 3", "HAVING COUNT(*) = 2", "HAVING SUM(level) >= 3"],
         "COUNT(*) counts the remaining rows per tower. Requiring at least three excludes tower 1 despite its high total.",
         "Which aggregate measures how many readings survived the filter?"),
       E(10, "ORDER BY SUM(level) ASC", ["ORDER BY tower ASC", "ORDER BY MAX(level) ASC", "ORDER BY AVG(level) ASC"],
         "Descending order places the greatest sum first. LIMIT 1 then selects that tower.",
         "Which tower should appear first when only one row is returned?")
   ], passcode="325")


SC("The Twin Locks",
   "Pair every two different key positions whose values sum to 10. Count each pair once. Print 100 times the pair count plus the sum of the pair products.",
   [
       "WITH keys(pos, val) AS (",
       "    VALUES (1,8), (2,2), (3,5), (4,4), (5,6), (6,5), (7,1), (8,9)",
       ")",
       "SELECT COUNT(*) * 100 + SUM(a.val * b.val)",
       "FROM keys AS a JOIN keys AS b",
       "  ON a.pos < b.pos",
       "WHERE a.val + b.val = 10;"
   ], [
       E(4, "SELECT COUNT(*) * 100 + SUM(a.val + b.val)", [
           "SELECT COUNT(*) * 100 + MAX(a.val * b.val)",
           "SELECT COUNT(*) + SUM(a.val * b.val)",
           "SELECT COUNT(*) * 100 + SUM(a.val)"],
         "Each row represents a pair. Multiply the two values before summing, then add 100 for each row.",
         "What does a pair marked 4 and 6 contribute beyond the count?"),
       E(6, "  ON a.pos <> b.pos", ["  ON a.pos <= b.pos", "  ON a.val < b.val", "  ON a.pos = b.pos"],
         "A strict order on positions counts each pair once. An order on values would exclude the two different keys marked 5.",
         "How can the join keep only one orientation of a pair without discarding equal values?"),
       E(7, "WHERE a.val + b.val > 10;", [
           "WHERE a.val + b.val < 10;", "WHERE a.val + b.val >= 10;", "WHERE a.val * b.val = 10;"],
         "The lock tests the sum for equality with 10. The product is used only to calculate the passcode.",
         "Which test admits the keys marked 8 and 2 but excludes 8 and 4?")
   ], passcode="474")
