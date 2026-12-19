-- The Last Cipher of Eden, version 2: fixed data (run after schema_postgres.sql).
-- Values come from the Game Design Document (Eden_V2_Game_Design.pdf). Change them here, not in the game.

INSERT INTO ranks (id, name, earned_after) VALUES
 (1, 'Beginner',     'The start of the adventure'),
 (2, 'Apprentice',   'The Garden Gate'),
 (3, 'Amateur',      'The River of Loops'),
 (4, 'Skilled',      'The Library of Functions'),
 (5, 'Professional', 'The Tower of Objects'),
 (6, 'Expert',       'The Data Tunnels'),
 (7, 'Master',       'The Bug Fortress'),
 (8, 'Legend',       'The Overlord defeated');

INSERT INTO languages (id, code, name, wave) VALUES
 (1, 'python',     'Python',     1),
 (2, 'java',       'Java',       1),
 (3, 'csharp',     'C#',         1),
 (4, 'javascript', 'JavaScript', 2),
 (5, 'typescript', 'TypeScript', 2),
 (6, 'php',        'PHP',        2),
 (7, 'cpp',        'C++',        3),
 (8, 'rust',       'Rust',       3),
 (9, 'sql',        'SQL',        3);

INSERT INTO regions (id, code, name, difficulty_multiplier, time_limit_s, hint_rule, question_count) VALUES
 (0, 'prologue',  'Eden Village',             1.0, 45,   'free', 5),
 (1, 'garden',    'The Garden Gate',          1.0, 40,   'shop', 24),
 (2, 'river',     'The River of Loops',       1.2, 36,   'shop', 24),
 (3, 'library',   'The Library of Functions', 1.4, 32,   'free', 24),
 (4, 'tower',     'The Tower of Objects',     1.6, 28,   'none', 24),
 (5, 'tunnels',   'The Data Tunnels',         1.8, 25,   'free', 24),
 (6, 'fortress',  'The Bug Fortress',         2.0, 22,   'free', 24),
 (7, 'finale',    'The Overlord''s Tower',    2.0, NULL, 'free', 0);

INSERT INTO modes (id, code, name, unlock_rule, has_leaderboard, needs_online) VALUES
 (1, 'story',        'Story',           'Open from the start',           false, false),
 (2, 'practice',     'Practice',        'Open from the start',           false, false),
 (3, 'time_attack',  'Time Attack',     'Chapter 2 finished',            true,  false),
 (4, 'survival',     'Survival',        'Chapter 5 finished',            true,  false),
 (5, 'boss_rush',    'Boss Rush',       'The Overlord defeated',         true,  false),
 (6, 'code_fixer',   'Code Fixer',      'Chapter 3 finished',            true,  false),
 (7, 'daily',        'Daily Challenge', 'Open from the start',           true,  true),
 (8, 'duel',         'Duel',            'Chapter 4 finished',            false, true),
 (9, 'class',        'Class Mode',      'Open with a class code',        false, true);

INSERT INTO topics (id, code, name, region_id) VALUES
 (1,  'printing',        'Printing and first programs',     0),
 (2,  'variables',       'Variables',                       1),
 (3,  'data_types',      'Data types',                      1),
 (4,  'arithmetic',      'Arithmetic and operators',        1),
 (5,  'conditions',      'Conditions',                      2),
 (6,  'loops',           'Loops',                           2),
 (7,  'functions',       'Functions',                       3),
 (8,  'strings',         'Strings',                         3),
 (9,  'collections',     'Lists, arrays and maps',          3),
 (10, 'classes',         'Classes and objects',             4),
 (11, 'inheritance',     'Inheritance',                     4),
 (12, 'encapsulation',   'Encapsulation',                   4),
 (13, 'sorting',         'Sorting',                         5),
 (14, 'searching',       'Searching',                       5),
 (15, 'errors',          'Reading errors',                  5),
 (16, 'data_handling',   'Data handling',                   5),
 (17, 'debugging',       'Debugging',                       6),
 (18, 'security',        'Security basics',                 6),
 (19, 'advanced',        'Advanced topics',                 6),
 (20, 'sql_select',      'SQL: SELECT and WHERE',           1),
 (21, 'sql_order',       'SQL: ORDER BY, LIMIT, AND, OR',   2),
 (22, 'sql_functions',   'SQL: functions and DISTINCT',     3),
 (23, 'sql_joins',       'SQL: JOIN',                       4),
 (24, 'sql_aggregates',  'SQL: GROUP BY and aggregates',    5),
 (25, 'sql_subqueries',  'SQL: subqueries',                 5),
 (26, 'sql_modify',      'SQL: INSERT, UPDATE, DELETE',     6),
 (27, 'sql_security',    'SQL: constraints and injection',  6),
 (28, 'order_lines',     'Putting lines in order',          3),
 (29, 'fixing_code',     'Finding and fixing wrong lines',  6);

INSERT INTO content_versions (version, note) VALUES (1, 'The 495 questions of version 1, sorted into regions');

INSERT INTO items (id, code, kind, name, price, for_sale, max_carry) VALUES
 (1,  'fifty_fifty',   'power_up', '50/50',          30,   true,  3),
 (2,  'freeze',        'power_up', 'Freeze',         40,   true,  3),
 (3,  'shield',        'power_up', 'Shield',         60,   true,  3),
 (4,  'extra_hint',    'power_up', 'Extra Hint',     25,   true,  3),
 (5,  'streak_saver',  'power_up', 'Streak Saver',   50,   true,  3),
 (6,  'cage_key',      'power_up', 'Cage Key',       80,   true,  1),
 (10, 'explorer',      'costume',  'Explorer',       300,  true,  NULL),
 (11, 'hoodie_hacker', 'costume',  'Hoodie Hacker',  400,  true,  NULL),
 (12, 'knight',        'costume',  'Knight',         600,  true,  NULL),
 (13, 'wizard',        'costume',  'Wizard',         600,  true,  NULL),
 (14, 'astronaut',     'costume',  'Astronaut',      800,  true,  NULL),
 (15, 'golden_cipher', 'costume',  'Golden Cipher',  NULL, false, NULL);

INSERT INTO achievements (id, code, name, description, grp, coin_reward) VALUES
 (1,  'first_steps',     'First Steps',      'Finish the Prologue',                                   'story', 20),
 (2,  'garden_keeper',   'Garden Keeper',    'Finish the Garden Gate',                                'story', 50),
 (3,  'river_runner',    'River Runner',     'Finish the River of Loops',                             'story', 50),
 (4,  'library_scholar', 'Library Scholar',  'Finish the Library of Functions',                       'story', 50),
 (5,  'tower_master',    'Tower Master',     'Finish the Tower of Objects',                           'story', 50),
 (6,  'tunnel_explorer', 'Tunnel Explorer',  'Finish the Data Tunnels',                               'story', 50),
 (7,  'fortress_breaker','Fortress Breaker', 'Finish the Bug Fortress',                               'story', 50),
 (8,  'legend_of_eden',  'Legend of Eden',   'Finish the game',                                       'story', 200),
 (9,  'eden_reborn',     'Eden Reborn',      'See the best epilogue',                                 'story', 200),
 (10, 'perfect_stage',   'Perfect Stage',    'Finish a stage without a mistake',                      'skill', 30),
 (11, 'flawless_region', 'Flawless Region',  'Finish a region without a mistake',                     'skill', 100),
 (12, 'streak_10',       'Streak 10',        'Answer 10 questions correctly in a row',                'skill', 30),
 (13, 'streak_25',       'Streak 25',        'Answer 25 questions correctly in a row',                'skill', 80),
 (14, 'lightning',       'Lightning',        'Give 10 correct answers in under 3 seconds each',       'skill', 60),
 (15, 'no_hints',        'No Hints',         'Finish the Library without using a hint',               'skill', 80),
 (16, 'polyglot',        'Polyglot',         'Finish the Story in 3 languages',                       'collection', 150),
 (17, 'all_nine',        'All Nine',         'Finish the Story in all nine languages',                'collection', 300),
 (18, 'collector',       'Collector',        'Own every costume',                                     'collection', 100),
 (19, 'coin_hoard',      'Coin Hoard',       'Earn 5,000 coins',                                      'collection', 100),
 (20, 'time_master',     'Time Master',      'Give 30 correct answers in one Time Attack',            'modes', 80),
 (21, 'survivor',        'Survivor',         'Answer 100 questions in one Survival run',              'modes', 100),
 (22, 'boss_rusher',     'Boss Rusher',      'Win Boss Rush without a Bug',                           'modes', 150),
 (23, 'code_fixer_50',   'Code Fixer 50',    'Repair 50 programs in Code Fixer',                      'modes', 80),
 (24, 'daily_seven',     'Daily Seven',      'Play the Daily Challenge on 7 days in a row',           'modes', 100),
 (25, 'duelist',         'Duelist',          'Win 5 Duels',                                           'modes', 100),
 (26, 'rival_friend',    'Rival Friend',     'Beat the recorded run of Rook 3 times',                 'modes', 100),
 (27, 'teachers_pet',    'Teacher''s Pet',   'Join a class',                                          'modes', 20),
 (28, 'bug_hunter',      'Bug Hunter',       'Drive out 50 Bugs',                                     'fun', 60),
 (29, 'popup_hunter',    'Pop-up Hunter',    'Catch 20 Pop-up Flies',                                 'fun', 60),
 (30, 'big_spender',     'Big Spender',      'Spend 2,000 coins in the shop',                         'fun', 40);
