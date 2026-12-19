"""
Builds Eden_V2_Game_Design.pdf: the Game Design Document of version 2 of The Last Cipher of Eden.
It uses the same page style and helpers as build_story_pdf.py (HTML printed to PDF by Microsoft Edge).

Run from anywhere:
    python build_gdd_pdf.py
"""
import os
import shutil
import subprocess
import tempfile

import build_story_pdf as st

HERE = st.HERE
PDF = os.path.join(HERE, "Eden_V2_Game_Design.pdf")
GAME = st.GAME
table = st.table
gallery = st.gallery
box = st.box
P = st.uri_portrait


def ul(items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def body():
    s = []
    a = s.append

    # ------------------------------------------------------------------ cover
    a(f"""<section class="cover">
<img class="cover-logo" src="{st.uri_file(st.LOGO)}">
<h1 class="title">{GAME}</h1>
<p class="subtitle">Version 2: Game Design Document</p>
<p class="meta">First draft for review</p>
<p class="meta">DTI413 Innovation Project<br>Digital Technology Innovation, Faculty of Science and Technology<br>
Kasem Bundit University</p>
<p class="meta">Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant</p>
<p class="meta">18 December 2026</p>
</section>""")

    a("""<h2>Contents</h2>
<ol class="toc">
<li>Overview</li>
<li>Core Gameplay</li>
<li>Progression and Scoring</li>
<li>The 3D World</li>
<li>The Question System</li>
<li>The Generals (Mini-Bosses)</li>
<li>Game Modes</li>
<li>Economy: Coins, Shop and Power-ups</li>
<li>Online Features</li>
<li>Profile, Statistics and Achievements</li>
<li>User Interface</li>
<li>Audio</li>
<li>Technical Design</li>
<li>Quality and Testing</li>
<li>Production Plan and Risks</li>
<li>Open Decisions</li>
<li>Appendix A: Question File Format</li>
<li>Appendix B: Server Calls (first list)</li>
</ol>
<p class="note">This document says <b>what the game is and how it behaves</b>. The story is in
<i>Eden_V2_Story.pdf</i>. The detailed database design (ERD) and the server design follow in their own documents; section 9
gives only the first list. Numbers in this document (times, prices, points) are first values to be tuned in testing.
Items marked <span class="tag">Proposal</span> need a decision.</p>""")

    # ------------------------------------------------------------------ 1 overview
    a(f"""<h2 class="first">1. Overview</h2>
<h3>1.1 Vision</h3>
<p>{GAME} Version 2 turns a small 2D quiz into a complete 3D adventure. The player walks through a low-poly world,
opens gates by answering programming questions in one of nine languages, defeats six generals with six different
rules, and finally repairs the Overlord's broken program to free the Girl of Eden. Around the story sit eight more
modes, an online profile with leaderboards, a shop and a teacher mode. The game must teach: every question has an
explanation, and the statistics show each player where to improve.</p>
<h3>1.2 Design pillars</h3>
<ol>
<li><b>Learn by playing.</b> Every answer is explained, and the game remembers which topics each player finds hard.</li>
<li><b>A real story.</b> Every gate, general and reward belongs to the story of Eden.</li>
<li><b>Fair and clear.</b> The rules of each region are told before the player meets them. Mistakes cost Bugs, never surprise.</li>
<li><b>Play your own way.</b> A long campaign, short quick modes, and modes for friends and classes.</li>
<li><b>Safe and private.</b> No account is needed: the game starts at once, with no sign-up and no e-mail (an account is optional). Nothing personal is stored, and the game works offline.</li>
</ol>
<h3>1.3 Key facts</h3>
{table(["Item", "Decision"],
       [["Genre", "Educational adventure quiz game in a 3D world"],
        ["Platform", "Windows 10 and 11 (Android is paused)"],
        ["Engine", "Unity 6 with the Universal Render Pipeline; C#"],
        ["Look", "Low-poly 3D, the logo palette: navy, gold, cream, red; Bugs in violet with gold circuit lines and red eyes"],
        ["Players", "One player; online profile, Duel and Class Mode add other people"],
        ["Languages to learn", "Python, Java, C#, JavaScript, TypeScript, C++, Rust, SQL, PHP (one per adventure)"],
        ["Game text", "Formal English"],
        ["Length of the Story mode", "About 2.5 to 3.5 hours for a first play; about 150 questions in one run"],
        ["Online", "A player profile that needs no account (the game makes a secret key by itself), an optional account to recover it on another computer, cloud save, leaderboards, Daily Challenge, Duel, Class Mode; playable offline except the online parts"],
        ["Time", "Online days and weeks follow Bangkok time (UTC+7): the Daily Challenge changes at 00:00 in Bangkok"]])}
<h3>1.4 What changes from version 1</h3>
{table(["Topic", "Version 1", "Version 2"],
       [["View", "2D screens", "3D world with the quiz as a screen over it"],
        ["Length", "4 levels and a final program (35 questions and the program)", "Prologue, 6 regions, finale: about 150 questions and the program"],
        ["Steps", "5", "About 26 (3 stages and a general in each of 6 regions)"],
        ["Ranks", "4 level names", "8 ranks; the four old names are kept"],
        ["Modes", "1", "9"],
        ["Characters", "Coder, Girl, Byte Spider, Boss Bug", "17 characters, 6 generals, one with a rule of his own in each region"],
        ["Saving", "None (progress lost on leaving)", "Save at each camp, cloud save"],
        ["Data", "Only the sound choice", "Profile, every run, every answer, statistics, leaderboards"],
        ["Questions", "495 (55 for each language)", "About 2,250 (about 250 for each language) and new question types"],
        ["Help", "Hints in the last two levels", "Nibble's hints, power-ups, shop"],
        ["Kept from version 1", "-", "The Bug cage (5 Bugs end the game), the streak, the timer, the final challenge, the formal English, the test keys F7 to F12"]])}""")

    # ------------------------------------------------------------------ 2 core gameplay
    a(f"""<h2>2. Core Gameplay</h2>
<h3>2.1 The loop</h3>
<p>Walk to a gate, answer its three questions, watch the gate open, meet the next danger. After three stages the
player meets the region's general, then rests at a camp. In short: <b>explore, answer, open, fight, rest</b>.</p>
<h3>2.2 The gate and its three dials</h3>
<ol>
<li>The player walks up to a gate. A Byte Spider hangs above it. The prompt says <i>Press E to open the gate</i>.</li>
<li>The camera moves in front of the gate, and the question screen opens over the 3D scene.</li>
<li>The gate has three dials. Each dial is one question. After every answer the dial turns and the explanation is shown.</li>
<li>A correct answer builds the streak. A wrong answer (or time running out) lets the Byte Spider drop down and enter the cage: +1 Bug.</li>
<li>After the third question the gate opens whatever the result, as in version 1: the Bugs are the price of mistakes.</li>
</ol>
<h3>2.3 The question screen</h3>
<p>The screen keeps the layout of version 1: the question, a code box under it, four answers, the timer, the Bug counter
(the cage with Byte Spiders), the streak, the hint button and the result. The answers can be chosen with the mouse or with
the keys 1 to 4. After an answer the screen shows right or wrong and the explanation; <i>Space</i> continues.</p>
<h3>2.4 The Bug cage</h3>
{table(["Rule", "Value"],
       [["Maximum Bugs in the cage", "5; the fifth ends the adventure (game over)"],
        ["A wrong answer or time running out", "+1 Bug"],
        ["Streak", "3 correct answers in a row remove 1 Bug (only while a Bug is in the cage). The streak then starts again."],
        ["Bugs between gates and stages", "They stay in the cage, as in version 1"],
        ["Defeating a general", "Removes up to 2 Bugs"],
        ["Shield (power-up)", "Blocks the next Bug"],
        ["Cage Key (shop, once at each camp)", "Removes 1 Bug"],
        ["Pause", "The timer stops; resuming never starts a timer that was not running"]])}
<h3>2.5 The timer</h3>
<p>Every question has a time limit that shortens from region to region (section 3.2). Running out of time counts as a wrong
answer. The timer never runs in the final challenge. A sound ticks every second and becomes louder during the last five seconds.</p>
<h3>2.6 Hints</h3>
<p>Nibble shows a hint when the player presses <b>Q</b> or the hint button: it removes one wrong answer or shows a short clue.
The rules by region are in section 3.2. An <i>Extra Hint</i> can also be bought in the shop. In the final challenge there is one
free hint, which Rook sends.</p>
<h3>2.7 Saving, game over and trying again</h3>
<ul>
<li><b>Camps.</b> The game saves automatically at the end of the Prologue, at the camp after each region, and before the finale. The save keeps the Bugs, coins, power-ups and costumes at that moment.</li>
<li><b>Leaving.</b> If the player leaves in the middle of a region, the game goes back to the last camp when it is opened again (a cloud save when the computer is online, and always a local save).</li>
<li><b>Game over.</b> Five Bugs end the region. The Overlord speaks, the Keeper's voice answers, and the player may begin again from the last camp. XP and coins already earned are kept.</li>
<li><b>Final challenge.</b> As in version 1: the fourth wrong fix seals the cipher (bad ending); an accused line that has no error adds a Bug.</li>
</ul>""")

    # ------------------------------------------------------------------ 3 progression
    a(f"""<h2>3. Progression and Scoring</h2>
<h3>3.1 Ranks</h3>
<p>The player earns a rank when a region is completed: <b>Beginner</b> (start), <b>Apprentice</b> (Garden Gate),
<b>Amateur</b> (River of Loops), <b>Skilled</b> (Library of Functions), <b>Professional</b> (Tower of Objects),
<b>Expert</b> (Data Tunnels), <b>Master</b> (Bug Fortress) and <b>Legend</b> (the Overlord defeated). The rank is shown on the
profile and in leaderboards.</p>
<h3>3.2 The regions</h3>
{table(["Part", "Questions", "Time for a question", "Hints", "Difficulty multiplier"],
       [["Prologue", "5 (1 gate and a half)", "45 s", "Free, 1 for each question", "1.0"],
        ["1. Garden Gate", "18 + 6 in the fight = 24", "40 s", "Shop only", "1.0"],
        ["2. River of Loops", "24", "36 s", "Shop only", "1.2"],
        ["3. Library of Functions", "24", "32 s", "Free, 1 for each question", "1.4"],
        ["4. Tower of Objects", "24", "28 s", "None (the Crown Wasp's decree)", "1.6"],
        ["5. Data Tunnels", "24", "25 s (shrinks in the fight)", "Free, 1 for each question", "1.8"],
        ["6. Bug Fortress", "24", "22 s", "Free, 1 for each question", "2.0"],
        ["Finale", "Final program", "No timer", "1 free hint (Rook)", "-"]])}
<p>Each region has <b>3 stages</b>; each stage has <b>2 gates</b> of <b>3 questions</b> (18 questions), then the general's
fight (6 questions with his special rule). A whole Story run asks about <b>150 questions</b> and then the final program.</p>
<h3>3.3 Points for the leaderboards</h3>
<p>The score of a run is calculated by the server from the answer log, so it cannot be changed on the player's computer.</p>
{table(["Part", "Formula"],
       [["Points for a correct answer", "(100 + time bonus) x difficulty multiplier"],
        ["Time bonus", "50 x (time left / time limit), rounded"],
        ["Streak bonus", "+10 for each correct answer in the streak, up to +50"],
        ["Wrong answer", "0 points"],
        ["Bugs", "-100 for each Bug in the cage at the end of a stage"],
        ["General defeated", "+500"],
        ["Final program", "+1,000, and +200 for each unused mistake"]])}
<h3>3.4 Experience and player level</h3>
<ul>
<li>XP for a correct answer: <b>10 x difficulty multiplier</b>, plus up to 5 for speed.</li>
<li>Stage cleared: +25. Region cleared: +100. General defeated: +150. Game finished: +1,000.</li>
<li>The XP needed to reach level L+1 is <b>100 + 50 x (L - 1)</b>. The maximum level is 50.</li>
<li>The player level is for the whole profile and is shown in leaderboards and Duel. It is separate from the rank of the Story.</li>
</ul>
<h3>3.5 What unlocks when</h3>
{table(["Content", "Unlocked when"],
       [["Story, Practice, Daily Challenge, Class Mode", "At the start (after the Prologue for the Story)"],
        ["Time Attack", "Chapter 2 finished (Rook's race)"],
        ["Code Fixer", "Chapter 3 finished (after the Scroll Beetle)"],
        ["Duel", "Chapter 4 finished (after the first Duel with Rook)"],
        ["Survival", "Chapter 5 finished (the Data Tunnels)"],
        ["Boss Rush", "The Overlord defeated"],
        ["Costumes", "Bought in the shop; Golden Cipher only from the best epilogue"],
        ["Demonstration unlock", "A setting (with the test keys F7 to F12) unlocks everything for the demonstration"]])}""")

    # ------------------------------------------------------------------ 4 3D world
    a(f"""<h2>4. The 3D World</h2>
{gallery([(P("coder"), "The Coder"), (P("nibble"), "Nibble"), (P("byte_spider"), "Byte Spider"), (P("glitch_beetle"), "Glitch Beetle"), (P("popup_fly"), "Pop-up Fly")], "36mm")}
<h3>4.1 Structure</h3>
<p>The world is made of separate scenes that load one at a time: <b>Eden Village</b> (the hub), the <b>six regions</b> and the
<b>Overlord's Tower</b>. Each region has an arrival, three stages along a path, the general's arena and a camp. A region takes
about 25 to 30 minutes.</p>
<h3>4.2 A stage</h3>
<ul>
<li>A path of about 60 metres between landmarks, with <b>two gates</b> (three questions each).</li>
<li>One or two <b>Glitch Beetles</b> patrolling, five to eight <b>coins</b> and one hidden chest (a power-up or coins) that rewards looking around.</li>
<li>Signposts with the Cipher Wheel point the way; there is no map to open, to keep the player moving. The map screen is shown only between regions, as in version 1.</li>
<li>Landmarks that teach the topic of the stage, for example the hedge doors shaped like numbers, words and true-or-false in the Hedge of Shapes.</li>
</ul>
<h3>4.3 Camera and controls</h3>
{table(["Action", "Keys"],
       [["Move", "W A S D or the arrow keys; walk 4 m/s; hold Shift to run 6 m/s"],
        ["Turn the camera", "Mouse (third-person camera behind the Coder, with a fixed distance)"],
        ["Interact (gate, chest, stall, door)", "E"],
        ["Hint from Nibble", "Q (also a button on the question screen)"],
        ["Answer", "Mouse, or the keys 1 to 4"],
        ["Continue after an answer", "Space"],
        ["Pause", "Esc"],
        ["Sound on or off", "M"],
        ["Test keys of version 1", "F7 to F12 stay until the demonstration day"]])}
<p>The player cannot jump or fall: the paths are safe. The game never punishes exploring.</p>
<h3>4.4 Creatures in the world</h3>
{table(["Creature", "Behaviour", "Effect"],
       [["Byte Spider", "Hangs above each gate on a gold thread and sways", "A wrong answer: it drops down and crawls into the cage. A correct streak: it climbs away"],
        ["Glitch Beetle", "Patrols a short path at 2.5 m/s. It sees in a cone of 60 degrees, up to 8 metres; the cone is drawn on the ground (the red beam of the design)", "If it sees the Coder or touches him, one bonus question starts. Correct: 5 coins and the beetle vanishes for 60 seconds. Wrong: +1 Bug. The player may also avoid it."],
        ["Pop-up Fly", "Appears for 4 seconds at a random spot; a shiny bubble that pops when the time is over", "Touch it before it pops: one quick question worth double points. In Story it appears near camps, rarely"],
        ["General", "Waits in his arena; begins to speak when the Coder enters", "A fight with the rules of section 6"],
        ["Overlord", "Only at the Tower, and as a shadow before it", "The final challenge"]])}
<h3>4.5 Camps</h3>
<p>Each region ends with a camp: a lantern, a fire, and <b>Mira's stall</b>. There the game saves, the shop opens, the Girl's
message arrives, and Nibble rests. A camp is always safe; no creature enters it.</p>
<h3>4.6 Technical budget of the world</h3>
{table(["Item", "Target"],
       [["Frame rate", "60 frames a second at 1920 x 1080 on a computer with integrated graphics"],
        ["Triangles on screen", "Below 300,000"],
        ["Characters", "Coder and Girl 5,000 to 8,000; generals 8,000 to 12,000; Overlord up to 20,000"],
        ["Textures", "One shared colour palette and a few small atlases (the low-poly look needs almost no textures)"],
        ["Loading", "Each scene loads in under 8 seconds"],
        ["Size of the build", "Under 800 MB"]])}""")

    # ------------------------------------------------------------------ 5 question system
    a(f"""<h2>5. The Question System</h2>
<h3>5.1 Types of question</h3>
{table(["Type", "What the player does", "Source"],
       [["Multiple choice", "Chooses one of four answers", "Version 1"],
        ["Find the error", "Chooses the line or part that is wrong", "Version 1"],
        ["Correct module, loop, data structure", "Chooses the correct code or the right piece", "Version 1"],
        ["Quick question", "Short fact, four answers", "Version 1"],
        ["Fill in the blank", "Chooses the word or symbol that completes the code", "New"],
        ["Put the lines in order", "Drags the lines of a short program into the right order (Scroll Beetle and chapter 3)", "New"],
        ["Predict the output", "Chooses what a short program prints", "New"],
        ["Fix the line (Code Fixer, final)", "Clicks the wrong line, then chooses its fix", "Version 1 final, extended"]])}
<h3>5.2 What each region asks</h3>
{table(["Region", "Topics (most languages)", "SQL"],
       [["Prologue", "Print, a first variable, a first condition", "SELECT, a first filter"],
        ["1. Garden Gate", "Variables, data types, printing, simple arithmetic", "Tables and columns, SELECT, WHERE"],
        ["2. River of Loops", "If and else, comparison, loops, loop exits", "AND, OR, ORDER BY, LIMIT, repeated conditions"],
        ["3. Library of Functions", "Functions, parameters, return values, strings, lists and arrays", "Functions of SQL, strings, DISTINCT"],
        ["4. Tower of Objects", "Classes, objects, inheritance, encapsulation", "JOINs between tables"],
        ["5. Data Tunnels", "Sorting, searching, errors, data handling, simple complexity", "GROUP BY, aggregates, subqueries"],
        ["6. Bug Fortress", "Reading errors, debugging, advanced topics, security basics", "Updates and deletes, constraints, injection"]])}
<h3>5.3 How many</h3>
<ul>
<li><b>About 40 questions in each region</b> and 10 in the Prologue, for each language: about <b>250 for each language</b> and
about <b>2,250</b> in total (version 1 had 495, which are reused and re-sorted into the regions).</li>
<li>A run draws 24 of the 40 questions of a region, so two plays are never the same.</li>
<li>The Code Fixer has 30 broken programs for each language (270 in all), and each language has one final program.</li>
<li>Every question has an explanation; questions for the free-hint regions have a hint.</li>
</ul>
<h3>5.4 Choosing the questions</h3>
<ul>
<li>Never the same question twice in one run.</li>
<li>The draw favours the topics with the lowest accuracy of the player (about a third of the questions), so the game helps the player to improve.</li>
<li>The Daily Challenge and Duel use a fixed seed, so every player receives the same set.</li>
</ul>
<h3>5.5 Making and checking the content</h3>
<p>The method of version 1 stays: questions are written in a source file for each language, and every answer is checked with the
real compiler or interpreter (Python, javac, the C# compiler, Node.js, tsc, g++, rustc, SQLite and PHP). The checker also tests
that no question has two correct answers and that every code box compiles or runs as the explanation says. Because the volume grows
four times, the work is divided by language and region, and a language is released only when all its checks pass (see section 16).</p>""")

    # ------------------------------------------------------------------ 6 generals
    a(f"""<h2>6. The Generals (Mini-Bosses)</h2>
{gallery([(P("typo_moth"), "Typo Moth"), (P("loop_worm"), "Loop Worm"), (P("scroll_beetle"), "Scroll Beetle"), (P("crown_wasp"), "Crown Wasp"), (P("leak_slug"), "Leak Slug"), (P("zero_day_scorpion"), "Zero-Day Scorpion")], "34mm")}
<h3>6.1 The fight format</h3>
<p>Each general has <b>6 hit points</b>. A correct answer takes 1 hit point away; a wrong answer adds a Bug and the question is replaced by a
new one. The fight ends when his hit points reach zero, or when the cage holds five Bugs. His special rule changes how the questions are asked.
The general is introduced by a short scene before the fight, and his rule is explained on a card, as the warning card of version 1.</p>
{table(["General", "Rule", "How the fight works", "Reward"],
       [["Typo Moth (ch 1)", "The answers differ by only one letter", "Four answers that look nearly the same (for example <i>total</i>, <i>totals</i>, <i>toatl</i>, <i>total_</i>); the time limit is 40 s", "Map piece 1, rank Apprentice, 2 Bugs removed"],
        ["Loop Worm (ch 2)", "The timer restarts once", "When the time runs out for the first time in the fight, the timer starts again once; the second time it counts as a wrong answer", "Map piece 2, rank Amateur, 2 Bugs removed"],
        ["Scroll Beetle (ch 3)", "Lines must be put in order", "Two of the six hit points come from ordering a short program (4 to 6 lines); the other questions are normal", "Map piece 3, rank Skilled, 2 Bugs removed"],
        ["Crown Wasp (ch 4)", "No hints", "Nibble's lantern goes dark: the hint button and the Extra Hint power-up are locked for the whole region", "Map piece 4, rank Professional, 2 Bugs removed"],
        ["Leak Slug (ch 5)", "The timer shrinks", "The time limit starts at 30 s and loses 1 s with every answer (not below 8 s)", "Map piece 5, rank Expert, 2 Bugs removed"],
        ["Zero-Day Scorpion (ch 6)", "A whole program must be repaired", "Three short programs, each with one error, 45 s each; the screen on his tail shows how many are left (3, 2, 1, 0). Each repaired program takes 2 hit points", "Map piece 6, rank Master, 2 Bugs removed"]])}
<h3>6.2 The Overlord's final challenge</h3>
<p>As in version 1: the final program of the chosen language is shown with several wrong lines. The player clicks a line that seems wrong and
chooses its fix. An accused line without an error adds a Bug. Three wrong fixes are allowed and the fourth seals the cipher. One free hint
(Rook's message) shows a wrong line and a clue. There is no timer. When all errors are repaired the program prints the passcode (HOPE and a
number), the Coder's power ball strikes the Overlord, and the ending begins.</p>""")

    # ------------------------------------------------------------------ 7 modes
    a(f"""<h2>7. Game Modes</h2>
{gallery([(P("keeper"), "Story"), (P("professor_syntax"), "Practice, Class"), (P("rook"), "Duel, Time Attack"), (P("nibble"), "Survival"), (P("mira"), "Code Fixer")], "36mm")}
{table(["Mode", "Rules", "Ends when", "Score and reward", "Online"],
       [["Story", "The campaign of sections 2 to 6", "The finale, or game over", "Ranks, XP, coins, map pieces, epilogues", "Cloud save"],
        ["Practice", "Choose a language, a region and a number of questions (10, 20 or all). No Bugs. The explanation always shows. Timer optional. Professor Syntax suggests the weakest topic.", "The set is finished", "XP at half value, no coins, no leaderboard", "Statistics only"],
        ["Time Attack", "3 minutes. Choose a language and a difficulty band (chapters 1 to 2, 3 to 4, 5 to 6). A wrong answer costs 5 seconds. A caught Pop-up Fly adds 5 seconds.", "The time ends", "Points of section 3.3; coins for each correct answer", "Leaderboard for each language and band"],
        ["Survival", "Endless questions that get harder every 5 answers. Five Bugs end the run; streaks remove Bugs.", "Five Bugs", "Number of questions answered, then points", "Leaderboard for each language"],
        ["Boss Rush", "The six generals in a row, each with his rule. Only 3 Bugs are allowed. Between fights one power-up may be used.", "The sixth general falls, or 3 Bugs", "Time and Bugs left; XP and 300 coins on a clean win", "Leaderboard (time)"],
        ["Code Fixer", "A broken program is shown. The player clicks the wrong line and picks its fix. 10 programs; 3 mistakes allowed.", "10 programs, or 3 mistakes", "Points, 25 coins for each program", "Leaderboard for each language"],
        ["Daily Challenge", "The same 10 questions for everyone for one day (Bangkok time, from 00:00), in the chosen language. One attempt a day for each language.", "10 questions", "50 coins, bonus for a streak of days; a daily leaderboard", "Yes (needs a connection)"],
        ["Duel", "A challenge of 10 questions with a fixed seed. Player A plays and sends the challenge to a friend by friend code; player B has 48 hours. If nobody is online, Rook's recorded run is the opponent.", "Both have played", "Winner by points, then by time. Duel rating from 1,000 (change of 24 points at most). 100 coins for a win", "Yes"],
        ["Class Mode", "A teacher creates a class code, chooses a language, topic set and deadline. Students join with the code and play the set.", "The deadline", "The teacher sees the results; students see their own", "Yes"]])}
<h3>7.1 Class Mode in detail</h3>
<ul>
<li>A player becomes a teacher with a teacher code that the supervisors of the course give out, so students cannot become one by mistake.</li>
<li>The teacher sees, for each student's name: score, accuracy and time; and for the class: the questions that most students missed and the weakest topic. The results can be exported as a CSV file.</li>
<li>Students see only their own results, never other students' results.</li>
</ul>
<h3>7.2 Duel in detail</h3>
<ul>
<li>Both players answer the same 10 questions, drawn by the seed from the same band of regions.</li>
<li>No Bugs in a Duel: it is a pure race of points and time.</li>
<li>The recorded run of Rook is a bot that answers with a fixed accuracy for each rating, so a Duel is always possible, even offline against the saved ghosts.</li>
</ul>""")

    # ------------------------------------------------------------------ 8 economy
    a(f"""<h2>8. Economy: Coins, Shop and Power-ups</h2>
<h3>8.1 Earning coins</h3>
{table(["Source", "Coins"],
       [["Correct answer", "2 (3 if answered in less than half the time)"],
        ["Coin on the path", "1 each; a chest holds 10 to 30 or a power-up"],
        ["Glitch Beetle bonus question", "5"],
        ["Stage cleared", "+10"],
        ["Region cleared", "+50"],
        ["General defeated", "+100"],
        ["Daily Challenge", "50, and +10 for each day of a streak (up to +70)"],
        ["Duel won", "100"],
        ["Boss Rush clean win", "300"],
        ["Achievement", "20 to 200 (section 10)"]])}
<h3>8.2 Mira's shop</h3>
{table(["Item", "What it does", "Price"],
       [["50/50", "Removes two wrong answers from a question", "30"],
        ["Freeze", "Stops the timer for 10 seconds", "40"],
        ["Shield", "Blocks the next Bug", "60"],
        ["Extra Hint", "Nibble shows a hint (not in Chapter 4)", "25"],
        ["Streak Saver", "Keeps the streak after one wrong answer", "50"],
        ["Cage Key", "Removes 1 Bug; once at each camp", "80"],
        ["Costume: Explorer", "A look for the Coder", "300"],
        ["Costume: Hoodie Hacker", "A look for the Coder", "400"],
        ["Costume: Knight", "A look for the Coder", "600"],
        ["Costume: Wizard", "A look for the Coder", "600"],
        ["Costume: Astronaut", "A look for the Coder", "800"],
        ["Costume: Golden Cipher", "Not for sale; given with the epilogue Eden Reborn", "-"]])}
<h3>8.3 Rules of the shop</h3>
<ul>
<li>A player may carry at most 3 of each power-up, and use only one power-up for each question.</li>
<li>Power-ups cannot be used in the final challenge, Duel, or the Daily Challenge, so these stay fair.</li>
<li>Costumes only change how the Coder looks. They give no advantage.</li>
<li>Coins are earned only by playing. There is no payment of any kind in the game.</li>
</ul>""")

    # ------------------------------------------------------------------ 9 online
    a(f"""<h2>9. Online Features</h2>
<h3>9.1 Players and the optional account</h3>
<ul>
<li><b>Nobody has to open an account.</b> There is no sign-up screen, no password to choose and no e-mail to give (decided on 18 December 2026). The player starts and plays.</li>
<li>At its first start the game makes a long secret key for itself and keeps it in its own save file. It also asks for one optional thing: a name for the boards (otherwise a name such as <i>Player4821</i> is used). The name can be changed at any time.</li>
<li>The first time the computer is online, the game introduces itself to the server with the key, in the background. The server stores only a hash of the key and gives the player a <b>friend code</b> of 8 characters. Friends are added by this code, because names are not unique.</li>
<li><b>Optional account.</b> In Settings, <i>Protect my progress</i> lets the player add a username and a password to the same profile; nothing is lost. If the computer is lost or changed, the player chooses <i>I already have an account</i> on the new computer, logs in, and the profile, saves and items come back. The username is private: boards show only the name.</li>
<li>A player with no account who loses the save file starts again as a new player. The game says so and suggests <i>Protect my progress</i>, once, never forcing it. A lost password is reset by an administrator after checking who the player is, because the game has no e-mail.</li>
<li>Roles: <b>player</b>, <b>teacher</b> (a player who has used a teacher code) and <b>administrator</b> (the team, to remove bad names and results).</li>
</ul>
<h3>9.2 Offline first</h3>
<p>The questions are inside the game, so Story, Practice, Time Attack, Survival, Boss Rush and Code Fixer all work without a
connection. Results are written first to a local database (SQLite) and sent to the server when the computer is online. The
Daily Challenge, Duel, Class Mode and the leaderboards need a connection.</p>
<h3>9.3 Leaderboards</h3>
<ul>
<li>One board for each mode, language and scope: all players, today, this week, friends.</li>
<li>The server calculates every score from the answer log of the run. A result that does not match the questions is rejected.</li>
<li>Boards show the names that players chose; names are not unique. Bad names can be removed by the administrator.</li>
</ul>
<h3>9.4 What the server stores</h3>
{table(["Data", "Purpose"],
       [["Player", "Hash of the secret key, name, friend code, level, XP, coins, rank, costumes"],
        ["Run, AnswerLog", "Every run and every answer: used for score, statistics and the checks against cheating"],
        ["Question, Topic", "The question bank, so the server can check answers (the game has a copy for offline use)"],
        ["Save", "The cloud save of the Story"],
        ["Achievement, PlayerAchievement", "The list and what each player has earned"],
        ["Inventory", "Power-ups and costumes"],
        ["LeaderboardEntry, DailyChallenge", "Boards and the daily seeds"],
        ["Duel, FriendLink", "Challenges and friends"],
        ["Class, ClassMember", "Teacher classes"]])}
<p>The detailed table design (ERD) follows in a separate document.</p>
<h3>9.5 Safety</h3>
<ul>
<li>Every call goes over HTTPS and carries the player's secret key; the server keeps only its hash.</li>
<li>The server limits the number of calls from one computer, and checks every input.</li>
<li>No secret key is stored inside the game.</li>
<li>The privacy rule is simple: only a name that the player chose and the game data are stored (no e-mail; a username and a password only if the player adds an account). The game tells this in its first screen.</li>
</ul>""")

    # ------------------------------------------------------------------ 10 profile and achievements
    a(f"""<h2>10. Profile, Statistics and Achievements</h2>
<h3>10.1 The profile</h3>
<p>The profile page shows the name, the friend code, the player level and XP, the Story rank, the coins, the costume worn, the achievements, and the best result
in each mode.</p>
<h3>10.2 Statistics</h3>
{table(["Page", "What it shows"],
       [["Overview", "Questions answered, accuracy, longest streak, time played, runs finished"],
        ["By language", "Accuracy and speed for each of the nine languages"],
        ["By topic", "A bar for each topic (variables, loops, functions, classes, and so on); the weakest topic is marked"],
        ["History", "The last 50 runs, with mode, language, score and date"],
        ["Advice", "Professor Syntax names the weakest topic and offers a Practice set for it with one click"]])}
<h3>10.3 Achievements (first list of 30)</h3>
{table(["Group", "Achievements and reward"],
       [["Story", "First Steps (finish the Prologue, 20 coins); Garden Keeper, River Runner, Library Scholar, Tower Master, Tunnel Explorer, Fortress Breaker (one for each region, 50 coins); Legend of Eden (finish the game, 200 coins); Eden Reborn (best epilogue, 200 coins)"],
        ["Skill", "Perfect Stage (a stage without a mistake); Flawless Region; Streak 10; Streak 25; Lightning (10 answers in under 3 seconds); No Hints (finish the Library without a hint)"],
        ["Collection", "Polyglot (finish the Story in 3 languages); All Nine (all nine languages); Collector (all costumes); Coin Hoard (earn 5,000 coins)"],
        ["Modes", "Time Master (30 correct in Time Attack); Survivor (100 questions in Survival); Boss Rusher (Boss Rush without a Bug); Code Fixer 50; Daily Seven (7 days in a row); Duelist (win 5 Duels); Rival Friend (beat Rook's ghost 3 times); Teacher's Pet (join a class)"],
        ["Fun", "Bug Hunter (drive out 50 Bugs); Pop-up Hunter (catch 20 flies); Big Spender (spend 2,000 coins)"]])}""")

    # ------------------------------------------------------------------ 11 UI
    a(f"""<h2>11. User Interface</h2>
<h3>11.1 Screens</h3>
{table(["Group", "Screens"],
       [["Start", "Title, Choose a name (only the first time, can be skipped), Main Menu"],
        ["Choose", "Mode choice, Language choice, Story: continue or new, Region choice for Practice"],
        ["In the world", "The 3D world with the HUD, Question screen, Gate result, Map screen (between regions), Camp and shop, Pause"],
        ["Story", "Cutscene with subtitles (Style A), the Girl's message, Region introduction, Epilogue and credits"],
        ["Results", "Run result, Game over, Bad ending, Victory"],
        ["Online", "Leaderboards, Daily gate, Duel (new, inbox, result), Class (join, teacher view)"],
        ["Player", "Profile, Statistics, Achievements, Costumes"],
        ["System", "Settings, How to play, Credits"]])}
<h3>11.2 The HUD in the world</h3>
<ul>
<li>Top left: the cage with the Bugs (the picture changes with the count), as in version 1.</li>
<li>Top right: coins, the rank and the level bar.</li>
<li>Bottom: the name of the place; when a gate is near, the prompt <i>Press E</i>.</li>
<li>Nibble floats beside the Coder and shows the hint button when a question is open.</li>
<li>No map, no minimap, nothing else: the screen stays clean.</li>
</ul>
<h3>11.3 Subtitles</h3>
<p>Style A, the cinematic bar, as chosen: the speaker's name tag on the speaker's side, the speaker's portrait bright and the other dimmed,
text letter by letter, a click or Space to finish a line, auto-play, a history, and a text size in Settings.</p>
<h3>11.4 Settings and accessibility</h3>
{table(["Setting", "Options"],
       [["Sound", "Music, effects and voices: each from 0 to 100; the M key"],
        ["Graphics", "Low, medium, high; full screen or window; resolution; frame limit"],
        ["Controls", "Keys can be changed; mouse speed; invert the camera"],
        ["Text", "Subtitle size (3 sizes); auto-play of subtitles; time for reading"],
        ["Accessibility", "Meaning never only by colour (the Bugs have a shape, the gates show text); less camera movement; a high-contrast question screen; extra time (+50% in all timed questions)"],
        ["Player", "Name (can be changed), friend code, Protect my progress (add an account), I already have an account (log in), log out, delete my data"],
        ["Demonstration", "Unlock everything (with the test keys)"]])}""")

    # ------------------------------------------------------------------ 12 audio
    a(f"""<h2>12. Audio</h2>
<p>All sounds of version 1 are made by our own script, and version 2 continues this: no downloaded files, so there are no licence problems.</p>
{table(["Part", "Content"],
       [["Music (12 pieces)", "Menu and village (calm); one piece for each of the 6 regions; the generals; the Overlord and the final challenge; victory; defeat. The music grows tenser with the difficulty, as in version 1."],
        ["Effects kept from version 1", "Click, correct, wrong, a Bug driven out, region complete, tick-tock and alarm, victory and defeat sounds, keypad beeps, cell clanks"],
        ["New effects", "Footsteps, gate dials turning and opening, coins, chest, shop, achievement, bubble pop, bell, siren, countdown beeps, Nibble's chime, camp fire, page turn"],
        ["Voices", "Short sounds that suit each character (the Overlord's laugh, the spider's click, the Girl's sigh), not speech. All words are in the subtitles."]])}""")

    # ------------------------------------------------------------------ 13 technical
    a(f"""<h2>13. Technical Design</h2>
<h3>13.1 Layers</h3>
{table(["Layer", "Content", "Notes"],
       [["Core", "Rules: Bug cage, timer, streak, scoring, final challenge, question selection", "Plain C#, no Unity code, with its own tests; version 1 rules are reused and extended"],
        ["Content", "Question files, story text, shop and achievement lists", "Files that can be edited without a new build; formal English checked"],
        ["Data", "Local database (SQLite) and the online repository (HTTPS)", "One interface (IRepository), so the game does not know which one it uses"],
        ["Services", "Player key, save, sync, leaderboards, audio, settings, subtitles", "Small classes that other code calls"],
        ["World", "3D scenes, the player, creatures, gates, camps, cameras", "Scripts for movement, interaction and enemy behaviour"],
        ["UI", "Menus, question screen, HUD, shop, profile", "Unity UI, with the fonts and look of version 1"]])}
<h3>13.2 Server</h3>
<p>An ASP.NET Core Web API (C#, so that the scoring code of the Core layer can be shared) with a PostgreSQL database, hosted on <b>Render</b> (decided on 18 December 2026; the points to watch are in section 16). The server recomputes scores, checks results and keeps the boards.</p>
<h3>13.3 Folders</h3>
{table(["Folder", "Content"],
       [["Eden_V2/Game", "The 3D Unity project"],
        ["Eden_V2/Server", "The API"],
        ["Eden_V2/Database", "Table scripts, seed data, the design"],
        ["Eden_V2/Design", "This document, the story, diagrams"],
        ["Eden_V2/Characters3D", "Character sheets and the builder; the models are made from them"]])}
<h3>13.4 Versions and builds</h3>
<ul>
<li>Version 1 is tagged in git (<i>v1.0-2d-presented</i>) before version 2 work starts, and stays as the fallback.</li>
<li>One branch for version 2; merge only when the rules tests pass.</li>
<li>One Windows build, tested on other computers, as in version 1.</li>
</ul>""")

    # ------------------------------------------------------------------ 14 quality
    a(f"""<h2>14. Quality and Testing</h2>
{table(["Test", "What it checks", "When"],
       [["Rules test", "Bug cage, streak, timer, scoring, XP, unlocks (extends version 1's test)", "Every change in Core"],
        ["Content check", "Every question: one correct answer, code that compiles or runs, explanation, formal English", "Every change of a question file"],
        ["Database test", "Tables, links, saving and loading a run, offline queue", "Every change in Data"],
        ["Server test", "The player key, saving a run, score check, leaderboards, class results", "Every change in the server"],
        ["Performance test", "60 frames a second on three different computers", "Each region"],
        ["Playtest", "At least 10 students, two sessions each, with a short form (clear, fun, too hard, too easy)", "After the first region, after the story is complete, before the demonstration"],
        ["Accessibility check", "Text sizes, colour meaning, keyboard-only play", "Before the release"],
        ["Security check", "Key hashes, limits, no secrets in the game", "Before the release"]])}
<p>The test keys F7 to F12 of version 1 stay until the demonstration day and are removed only when the team says so.</p>""")

    # ------------------------------------------------------------------ 15 production
    a(f"""<h2>15. Production Plan and Risks</h2>
<h3>15.1 Order of work</h3>
{table(["Step", "Result", "Depends on"],
       [["M1 Design complete", "This document, the story, the database design, the server calls, the diagrams", "-"],
        ["M2 Server and database", "The player key, save a run, leaderboard; deployed", "M1"],
        ["M3 Online layer in the 2D game", "Name box, optional account, profile, leaderboards, offline queue, tested early", "M2"],
        ["M4 3D vertical slice", "One room, one gate, the quiz screen, a Byte Spider that drops", "M1"],
        ["M5 Region 1 complete", "Garden Gate in 3D with art, questions, the Typo Moth, a camp", "M4"],
        ["M6 All regions and modes", "Six regions, finale, the nine modes", "M5, M3"],
        ["M7 Features and polish", "Shop, achievements, statistics, music, settings", "M6"],
        ["M8 Testing and the demonstration", "Tests, playtests, the Windows build, the documents", "M7"]])}
<p>M2 and M3 do not need any 3D work, and M4 does not need the server, so two parts of the team can work side by side.</p>
<h3>15.2 Risks</h3>
{table(["Risk", "What to do"],
       [["The amount of 3D art is large", "Low-poly designs and shared parts; build region 1 first, then repeat the method"],
        ["Too many questions to write and check", "Release languages in waves (section 16); reuse version 1's 495 questions"],
        ["Too many modes for the time", "Cut Duel and Class Mode first, then Code Fixer; the other six are the core"],
        ["The game is slow on weak computers", "Test on integrated graphics from the first slice; keep the triangle budget"],
        ["The server costs or sleeps", "Check the free-plan limits; the game works offline; warm the server before the demonstration"],
        ["Cheating on leaderboards", "The server recomputes scores from answer logs"],
        ["Growing the scope", "Every new idea goes to this list first, and is added only by decision"]])}""")

    # ------------------------------------------------------------------ 16 open
    a(f"""<h2>16. Open Decisions</h2>
<ol>
<li><b>Languages in waves <span class="tag">Proposal</span>.</b> About 250 verified questions for each of nine languages is the largest piece of work. Suggested waves: wave 1 Python, Java and C# (complete and tested); wave 2 JavaScript, TypeScript and PHP; wave 3 C++, Rust and SQL. Languages that are not yet ready keep the question files of version 1 (4 levels) so that they can still be played. Do you accept the waves?</li>
<li><b>Hosting: decided, Render.</b> The server is built as a Docker image (ASP.NET Core) and runs as a Render web service with a Render PostgreSQL database. Points to watch: a free web service sleeps after 15 minutes without traffic and needs about a minute to wake; a free database expires after 30 days (14 days of grace) and holds 1 GB. So the free plans are fine for building and testing, but the database must be on a paid plan (or backed up and rebuilt from the scripts) before real players and the demonstration, and the server should be woken before the demonstration.</li>
<li><b>Duel in real time.</b> Duel is planned as a challenge with 48 hours to answer. A live Duel needs more server work and can be a later extra.</li>
<li><b>Teacher codes.</b> Who gives out the teacher code, and is it enough for the course?</li>
<li><b>The story proposals</b> of <i>Eden_V2_Story.pdf</i> (First Bug twist, three epilogues, Language Guardians, costumes, the Girl's larger part).</li>
<li><b>Thai text.</b> Whether the interface is also given in Thai (the rule says formal English).</li>
<li><b>Number values.</b> Times, prices and points in this document are first values; the team may change them after the first playtest.</li>
<li><b>The diagram feedback</b> of the presentation: paste the comments, and each will be placed in the diagrams document.</li>
</ol>""")

    # ------------------------------------------------------------------ appendix A
    a(f"""<h2>Appendix A: Question File Format</h2>
<p>The format of version 1 is kept and extended with the region, topic, and the new types. One file for each language.</p>
<pre>{st.esc('''{
  "language": "Python",
  "questions": [
    {
      "id": 214,
      "region": 2,
      "topic": "loops",
      "type": "MultipleChoice",
      "text": "How many times does this loop run?",
      "code": "for i in range(3):\\n    print(i)",
      "choices": ["2", "3", "4", "It never stops"],
      "correctIndex": 1,
      "hint": "range(3) gives 0, 1 and 2.",
      "explanation": "range(3) produces three numbers, so the loop runs three times."
    },
    {
      "id": 301,
      "region": 3,
      "topic": "order",
      "type": "OrderLines",
      "text": "Put the lines in the right order.",
      "lines": ["print(total)", "total = a + 3", "a = 2", "return total"],
      "correctOrder": [2, 1, 0, 3],
      "explanation": "A value must exist before it is used."
    }
  ]
}''')}</pre>
<p>New fields: <b>region</b> (0 to 6), <b>topic</b> (the statistics use it), and the types <b>FillBlank</b>, <b>OrderLines</b>,
<b>PredictOutput</b> and <b>FixLine</b>.</p>""")

    # ------------------------------------------------------------------ appendix B
    a(f"""<h2>Appendix B: Server Calls (first list)</h2>
<p>A first sketch to start the design of the server. The detailed API is in <i>Eden_V2_Server_Design.pdf</i> and <i>Server/openapi.yaml</i>; it has no register call, because nobody has to open an account; an account is optional and is added with <i>POST /me/account</i>.</p>
{table(["Group", "Call", "Purpose"],
       [["Player", "POST /me, GET /me, PUT /me/profile, POST /me/account, POST /auth/login, DELETE /me", "First contact of the game (no sign-up), read and change the profile, add an optional account, log in on another computer, delete my data"],
        ["Save", "GET /me/save, PUT /me/save", "Cloud save of the Story"],
        ["Runs", "POST /runs", "Send a finished run with its answer log; the server returns the checked score, XP and coins"],
        ["Statistics", "GET /me/stats, GET /me/history", "The statistics pages"],
        ["Boards", "GET /leaderboards/{mode}/{language}?scope=all|today|week|friends", "Leaderboards"],
        ["Daily", "GET /daily/{language}, POST /daily/{language}/result", "The seed of the day and the result"],
        ["Duel", "POST /duels, GET /duels/inbox, GET /duels/{id}, POST /duels/{id}/result", "Challenge a friend, play, see the winner"],
        ["Friends", "POST /friends, GET /friends", "Add a friend by friend code"],
        ["Class", "POST /classes, POST /classes/join, GET /classes/{id}/results, GET /classes/{id}/export", "Teacher and student calls"],
        ["Content", "GET /questions/version", "Whether the question files have a new version"]])}""")

    return "\n".join(s)


def main():
    css = st.CSS.replace("LOGO", st.uri_file(st.LOGO)) + """
  h2 { page-break-before: auto; margin-top: 20pt; }
  h2.first { page-break-before: always; margin-top: 0; }
  pre { background: #14182b; color: #e8e2cf; font-family: Consolas, monospace; font-size: 8.4pt; padding: 7pt 9pt; border-radius: 5pt; white-space: pre-wrap; page-break-inside: avoid; }
"""
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The Last Cipher of Eden - Version 2: Game Design Document</title>'
            f'<style>{css}</style></head><body><div class="bg"></div>{body()}</body></html>')
    edge = next((p for p in st.EDGE if os.path.exists(p)), None)
    if not edge:
        raise SystemExit("Microsoft Edge was not found.")
    work = tempfile.mkdtemp(prefix="eden_gdd_")
    try:
        page_path = os.path.join(work, "gdd.html")
        open(page_path, "w", encoding="utf-8").write(page)
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={os.path.join(work, 'profile')}", f"--print-to-pdf={PDF}",
                        "file:///" + page_path.replace("\\", "/")], capture_output=True, timeout=240)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"written {os.path.basename(PDF)} ({os.path.getsize(PDF) // 1024} KB)")


if __name__ == "__main__":
    main()
