"""
Builds The_Last_Cipher_of_Eden_How_It_Was_Built.pdf: how the game was made (tools and languages, the code,
the questions, the pictures, the sound) and everything the game does. Printed to PDF by Microsoft Edge.

Run from the DTI413 Project folder:
    python build_game_guide.py
"""
import base64
import os
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, "The_Last_Cipher_of_Eden_How_It_Was_Built.pdf")
CHAR = os.path.join(HERE, "Characters")
LOGO = os.path.join(HERE, "Logo", "eden_logo_256.png")
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
GAME = '<span class="game">The Last Cipher of Eden</span>'


def data_uri(path):
    kind = "image/svg+xml" if path.endswith(".svg") else "image/png"
    return f"data:{kind};base64," + base64.b64encode(open(path, "rb").read()).decode()


def pic(name, caption, height="38mm"):
    return (f'<figure><img src="{data_uri(os.path.join(CHAR, name))}" style="height:{height}">'
            f"<figcaption>{caption}</figcaption></figure>")


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def body():
    s = []
    a = s.append

    # ---------------------------------------------------------------- cover
    a(f"""<section class="cover">
<img class="cover-logo" src="{data_uri(LOGO)}">
<h1 class="title">{GAME}</h1>
<p class="subtitle">How the Game Was Built and How It Works</p>
<p class="meta">DTI413 Innovation Project<br>Digital Technology Innovation, Faculty of Science and Technology<br>
Kasem Bundit University</p>
<p class="meta">Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant</p>
<p class="meta">19 November 2026</p>
</section>""")

    # ---------------------------------------------------------------- 1
    a(f"""<h2>1. About the Game</h2>
<p>{GAME} is a single-player, offline 2D adventure quiz game for Windows. In a world built entirely from code,
a young programmer called the Coder must rescue the Girl of Eden, who is locked in a cell on the Firewall by the
Bugs. The player helps him by answering programming questions in one of nine programming languages. Every wrong
answer puts another Bug into her cell; five Bugs mean she can no longer be saved. After four levels, the Overlord
(the Boss Bug) gives the player a broken program. Fixing it reveals the passcode that opens her cell.</p>
<p>This document explains how the team built the game: the tools and languages, the structure of the code, how the
questions were written and checked, how the pictures were drawn, how the sound and music were made, and how the
Windows version is produced. It then describes every function of the finished game.</p>""")

    # ---------------------------------------------------------------- 2
    a("<h2>2. Tools and Languages Used</h2>")
    a(table(["Tool or language", "What it was used for"], [
        ["Unity 6 (version 6000.6.9f1)", "The game engine: screens, pictures, sound, input and the Windows build"],
        ["C#", "All the game code: the rules, the screens, the story scenes, the sound player, the scene builder "
               "and the Windows build menu (26 scripts, about 5,400 lines)"],
        [".NET (dotnet)", "The rules test, a small C# program that checks the game rules and all nine question "
                          "files without opening Unity"],
        ["Python 3", "The question checkers (one script for each language), the sound and music maker, the "
                     "drawing and export scripts for the pictures, the logo and the report PDFs"],
        ["SVG (Scalable Vector Graphics)", "Every character, background, map and the logo were drawn as SVG code"],
        ["JSON", "The question files: one file for each language with 55 questions and the final program"],
        ["Microsoft Edge (headless)", "Turns the SVG drawings into transparent PNG pictures for Unity, and HTML pages "
                                      "into PDF documents"],
        ["Real compilers and runtimes", "Python, Java (JDK 25), C# (.NET 11), Node.js, TypeScript (tsc), C++ (g++ "
                                        "C++20), Rust (rustc), SQLite and PHP 8.5: every code answer was run on them"],
        ["Mermaid", "The design diagrams: use case, sequence, activity and class diagrams"],
        ["ReportLab (Python)", "The Abstract and Chapter 1 PDFs"],
        ["Fonts (SIL Open Font License)", "Orbitron for titles, Chakra Petch for text and buttons, JetBrains Mono "
                                          "for code"],
    ]))
    a("<p>Nothing in the game was downloaded from an asset store: the pictures, sounds, music and questions were all "
      "made for this project, so there are no licences to worry about. The fonts are free to use under their "
      "licences, which are kept beside them in the project.</p>")

    # ---------------------------------------------------------------- 3
    a(f"""<h2>3. How the Game Code Is Built</h2>
<h3>3.1 Three layers</h3>
<p>The code is divided into three layers so that each part has one job and can be tested on its own.</p>""")
    a(table(["Layer", "Folder", "Main classes", "Job"], [
        ["Game rules", "Assets/Scripts/Core", "GameRules, GameSession, BugCell, CountdownTimer, QuestionBank, "
         "FinalChallenge, Question", "Plain C# with no Unity code. It knows the levels, the timer, the Bug cell, the "
         "hints and the final challenge."],
        ["Game manager", "Assets/Scripts/Game", "GameManager, QuestionLoader, AudioManager",
         "Connects the rules to Unity: loads a language, runs the timer every frame, sends events to the screens, "
         "plays the sound and music."],
        ["Screens", "Assets/Scripts/UI", "UIManager, QuestionUI, FinalUI, StoryUI, BriefingScene, ReactionUI, "
         "MapWalker, PauseUI, GameText and others", "Shows everything to the player and passes the player's clicks "
         "back to the game manager."],
    ]))
    a("""<p>The screens never change the rules directly. The GameManager raises events (a level has started, a
question is ready, the timer has changed, an answer has been checked, a level is complete, the final challenge has
started, the game has ended) and each screen listens to the events it needs. This keeps the rules simple and lets
the rules test check them without Unity.</p>
<h3>3.2 One place for the numbers and one place for the words</h3>
<p>Every number of the rules (5 Bugs, 3 correct answers in a row, the question counts, the time limits, 3 allowed
mistakes, 1 final hint) is in GameRules.cs. Changing a value there changes the whole game. Every line the player
reads, including what the characters say, is written in formal English in GameText.cs.</p>
<h3>3.3 The scene is built by code</h3>
<p>The main scene (Main.unity) is not arranged by hand. The editor script EdenSceneBuilder.cs creates the camera,
the canvas and every screen (buttons, text boxes, code boxes, pictures, colours and fonts) from code. In Unity the
menu Eden &gt; Build Main Scene rebuilds the scene after a change in the layout, so the screens always stay
consistent.</p>
<h3>3.4 The questions are data</h3>
<p>The questions are not written inside the code. Each language has a JSON file in Assets/Resources/Questions.
When the player chooses a language, QuestionLoader reads its file into a QuestionBank. At the start of each level the
QuestionBank shuffles that level's pool and draws the number of questions the level needs, so every play gets a
different mix.</p>
<h3>3.5 Story scenes as beats</h3>
<p>Each story scene (before the Professional level, the Overlord after the Legend level, the victory battle, the
rescue and the defeat) is a list of beats. One beat says who speaks, which face the Coder shows, whether the
Overlord is present, whether the screen is dark, which picture is shown and which sounds play. StoryUI plays the
beats one after another, so a scene can be changed by editing its list.</p>""")

    # ---------------------------------------------------------------- 4
    a(table(["Language", "Questions", "Final program passcode", "Checked with"], [
        ["Python", "55", "HOPE-5040", "Python"], ["Java", "55", "HOPE-1024", "javac (JDK 25)"],
        ["C#", "55", "HOPE-1296", "C# compiler (.NET 11)"], ["JavaScript", "55", "HOPE-720", "Node.js"],
        ["TypeScript", "55", "HOPE-120", "tsc (strict) and Node.js"], ["C++", "55", "HOPE-64", "g++ (C++20)"],
        ["Rust", "55", "HOPE-840", "rustc (edition 2021)"], ["SQL", "55", "HOPE-512", "SQLite"],
        ["PHP", "55", "HOPE-729", "PHP 8.5"],
    ]).join(["<h2>4. How the Questions Were Made and Checked</h2>"
             "<p>The game has 495 questions (55 for each of the nine languages) and nine final programs.</p>", ""]))
    a("""<p>The questions were not typed straight into the JSON files. For each language there is a Python script
in Tools/QuestionCheck (for example java_questions.py). The script lists the questions and the final program, and
before it writes the JSON file it checks everything with the real language:</p>
<ul>
<li>every "What does this print?" code is run, and its real output must match the marked answer;</li>
<li>every "This does not compile" code must really fail with the expected error;</li>
<li>every "This crashes" code must really throw the expected error;</li>
<li>the broken final program must fail, the fixed one must print the passcode, and no single wrong fix may also
print the passcode;</li>
<li>each question has four different answers, an explanation, and a hint in the Professional and Legend levels;</li>
<li>every piece of code fits inside the code box on the screen.</li>
</ul>
<p>Only when every check passes is the JSON file written. The question types are multiple choice, find the error,
the correct module or import, the correct loop, the correct data structure, and quick questions. Each level has five
more questions than one play asks (17, 15, 13 and 10), which is why each play feels different.</p>""")

    # ---------------------------------------------------------------- 5
    a("""<h2>5. How the Pictures Were Drawn</h2>
<h3>5.1 Drawn as code</h3>
<p>Every picture in the game was drawn as SVG, a picture format written as text. A character is built from simple
shapes (rectangles with round corners, circles, ellipses and curved paths) with flat colours and soft shadows. For
example, the Coder is made of about 40 shapes: his legs, shoes, gold hoodie with the cipher-wheel emblem, the
headphones round his neck, the laptop under his arm, his hair and his face. Because SVG is a vector format, the
pictures stay sharp at any size.</p>
<h3>5.2 One style and one palette</h3>
<p>All characters share the colours of the logo: night blue (#14182B), gold (#C9A24B), paper (#E8E2CF) and a red
(#D1495B) for danger. They share the same friendly, rounded style, so the hero, the girl, the Bugs and the Overlord
look as if they belong to the same world.</p>
<h3>5.3 Options first, then the chosen design</h3>
<p>For each important picture, four different designs were drawn first and shown side by side on an options page
(the folders whose names end in _options). The team chose one design, and only the chosen one was used in the game:
the Coder (from four hero designs), the Girl of Eden, the Byte Spider, the Overlord, her cell (the Cipher Cage on
the Firewall), the Treasure Map and the castle (the Firewall Dungeon).</p>
<h3>5.4 Faces and versions</h3>
<p>The faces were made by keeping the same body and changing only the face part of the drawing. In this way the
Coder has eight faces (normal, sad, worried, happy, serious, panicking, confident and crying), the girl has three
and the Overlord has two (an evil grin and injured). Her cell has one picture for each number of Bugs, from 0 to 5,
and an open one. Python scripts (for example make_ending_art.py and make_cells.py) produce these versions so they
always match.</p>""")
    a('<div class="gallery">' + "".join([
        pic("boy.svg", "The Coder (the hero)"), pic("girl.svg", "The Girl of Eden"),
        pic("bug_evil.svg", "The Byte Spider (a Bug)", "30mm"), pic("boss_evil.svg", "The Overlord (the Boss Bug)", "30mm"),
    ]) + "</div>")
    a('<div class="gallery">' + "".join([
        pic("boy_sad.svg", "Sad", "27mm"), pic("boy_worried.svg", "Worried", "27mm"),
        pic("boy_happy.svg", "Happy", "27mm"), pic("boy_serious.svg", "Serious", "27mm"),
        pic("boy_panic.svg", "Panicking", "27mm"), pic("boy_confident.svg", "Confident", "27mm"),
        pic("boy_cry.svg", "Crying", "27mm"),
    ]) + "</div>")
    a('<div class="gallery">' + "".join([
        pic("cell/cell_0.svg", "Her cell, no Bugs", "32mm"), pic("cell/cell_3.svg", "Three Bugs", "32mm"),
        pic("cell/cell_5.svg", "Five Bugs", "32mm"), pic("hug.svg", "The rescue", "32mm"),
    ]) + "</div>")
    a('<div class="gallery">' + "".join([
        pic("map/map_route_legend.svg", "The Treasure Map", "34mm"),
        pic("castle/castle_dungeon.svg", "The Firewall Dungeon", "34mm"),
    ]) + "</div>")
    a("""<h3>5.5 From drawing to game</h3>
<p>Unity cannot use SVG directly, so the script Characters/export_png.py opens each drawing in Microsoft Edge
without a window and saves it as a transparent PNG at twice its size, so it stays sharp on large screens. The PNG
files go to Assets/Art/Characters, where Unity uses them as sprites. The movement is done in code: the characters
breathe gently (IdleMotion), parts of the screen pop in (PopIn), the Coder walks along the map (MapWalker), and the
Byte Spider drops down on its thread and climbs back up (ReactionUI).</p>
<h3>5.6 The logo</h3>
<p>Four logo ideas were drawn by build_logos.py: a keyhole apple, a cipher wheel, a Bug in a cell and a tree of
knowledge. The team chose the Cipher Wheel. It was exported as PNG in eight sizes, as an ICO file and as SVG. It is
the icon of the Windows game, appears in the corner of every screen, and is the faded background of the report
pages.</p>""")

    # ---------------------------------------------------------------- 6
    a("""<h2>6. How the Sound and Music Were Made</h2>
<p>All sound effects and music were made by one Python script, Tools/SoundMaker/make_sounds.py, without any
downloaded files. The script calculates every sound wave itself: musical notes from their pitch (for example A4 is
440 Hz), soft starts and endings, mixing several notes into chords, noise for whooshes and impacts, and simple
effects such as echo. It writes WAV files (22,050 Hz, mono, 16-bit) to Assets/Resources/Sounds. The same random seed
is used every time, so the script always produces the same sounds. Even the voices (the Overlord's laugh and growl,
the girl's crying, and the happy laughter during the hug) are made this way.</p>""")
    a(table(["Group", "Sounds"], [
        ["Buttons and answers", "click, correct, wrong, a Bug driven out"],
        ["Timer", "a soft tick-tock every second, a louder tick in the last 5 seconds, an alarm when time runs out"],
        ["Levels", "level complete, the Boss Bug appears, victory, defeat"],
        ["Story scenes", "the Overlord's laugh and growl, the power ball charging, flying and hitting, the Coder's "
                         "footsteps and hop on the map, a tense sting and a hint chime in the Professional scene, "
                         "a keypad beep for each passcode letter, access granted, the cell opening, the Eden saved "
                         "fanfare, the battle-won horn, the hug laughter, the defeat bell, the girl crying"],
        ["Music (looping)", "calm music for menus, Beginner and Amateur; steadier music for Professional; faster and "
                            "darker music for Legend; drums for the final Boss Bug"],
    ]))
    a("""<p>The game has 29 sound effects and 4 music pieces. The music grows with the difficulty and fades from one
piece to the next when a new level begins. AudioManager.cs plays them. The music becomes quieter while the game is
paused. Sound can be turned on or off on the main menu, on the pause screen or with the M key, and the choice is
saved.</p>""")

    # ---------------------------------------------------------------- 7
    a(f"""<h2>7. How the Game Works</h2>
<h3>7.1 From the main menu to the adventure</h3>
<ol>
<li>Main menu: Start Adventure, How to Play, Sound On/Off and Exit.</li>
<li>Briefing told by the characters: the sad Coder tells the story, then explains how the adventure works, and
the worried Coder and the Byte Spider (dropping on its thread) give the warning.</li>
<li>Language choice: the player chooses one of nine languages (Python, Java, C#, JavaScript, TypeScript, C++,
Rust, SQL, PHP), while three Byte Spiders grin from the corners. The whole adventure uses that language.</li>
<li>Level introduction: the name of the level, its rules, and her cell with the current number of Bugs.</li>
</ol>
<h3>7.2 The four levels</h3>""")
    a(table(["Level", "Questions in one play", "Questions in the pool", "Time per question", "Hint"], [
        ["Beginner", "12", "17", "40 seconds", "No"], ["Amateur", "10", "15", "30 seconds", "No"],
        ["Professional", "8", "13", "25 seconds", "One per question"], ["Legend", "5", "10", "20 seconds",
                                                                        "One per question"],
    ]))
    a("""<h3>7.3 One question</h3>
<ol>
<li>A warning card shows the question type, the time limit and her cell. The player presses Ready.</li>
<li>The question appears with its code (if any) and four answers, and the timer starts. The timer ticks every
second and pulses with a louder tick in the last 5 seconds.</li>
<li>In the Professional and Legend levels the player can press Show Hint once.</li>
<li>The player chooses an answer. If the time runs out, it counts as a wrong answer.</li>
<li>The result shows whether the answer was right, the correct answer and an explanation.</li>
</ol>
<h3>7.4 The Bug cell</h3>
<ul>
<li>A wrong answer (or running out of time) adds one Bug to her cell. The Byte Spider drops down on its web and
says "Boy... be careful."</li>
<li>Three correct answers in a row drive one Bug out of the cell, but only when there is a Bug in it. The happy
Coder rises from the corner and praises the player.</li>
<li>The bug counter shows five small Byte Spiders: full colour for a Bug in the cell, faint for an empty place.</li>
<li>Bugs stay in the cell from level to level. Five Bugs mean game over, and all progress is lost.</li>
</ul>
<h3>7.5 The map and the story between levels</h3>
<p>After each level the Treasure Map appears and the Coder walks to the next stop, saying "You have done it!".
Before the Professional level, the serious Coder explains that the last two levels are harder, then smiles: a hint
is available for every question. After the Legend level, the happy Coder believes Eden is saved, but the screen goes
dark and the Overlord speaks. They talk, the shivering Coder asks the player for help, and the Overlord explains the
rules of the final program in the dark. The player presses READY TO GO.</p>
<h3>7.6 The final challenge</h3>
<ul>
<li>The Overlord gives a program in the chosen language with several errors (wrong data structures, wrong loops,
wrong modules and similar mistakes). He peeks in from the corner and warns the player after each mistake.</li>
<li>The player clicks a line. If the line has an error, four possible fixes appear. A right fix turns the line
green. A wrong fix is a mistake: three are allowed, and the fourth leads to the bad ending.</li>
<li>Clicking a line that has no error puts one more Bug into her cell, and five Bugs still mean game over.</li>
<li>One free hint turns a line that still has an error gold and shows a clue.</li>
<li>When every error is fixed, the program reveals the passcode.</li>
</ul>
<h3>7.7 The endings</h3>""")
    a(table(["Ending", "When", "What happens"], [
        ["Victory", "Every error in the final program is fixed",
         "The Coder throws a white power ball; the injured Overlord gives the passcode; the Coder walks to her cell "
         "on the map; in the Firewall Dungeon the passcode is typed, the cell opens, they hug under a red heart; the "
         "victory screen appears"],
        ["Bad ending", "The fourth wrong fix in the final program",
         "The Coder panics and cries, the Overlord laughs and says she can never be saved, a bell tolls; the bad "
         "ending screen shows the girl crying, with spider webs and Byte Spiders"],
        ["Game over", "Five Bugs in her cell (in any level or in the final challenge)",
         "The same defeat scene, then the game over screen"],
    ]))
    a("""<p>Every ending screen offers Main Menu and Try Again. Try Again starts a new adventure in the same
language.</p>
<h3>7.8 Pause and leaving</h3>
<p>The Pause button (bottom-left) or the Esc key pauses the game on any screen of an adventure. The timer stops and
the screen behind is covered, so a question cannot be read while paused. Resume continues exactly where the game
stopped. Leave the Adventure first asks "Leave the Adventure? All progress will be lost." before returning to the
main menu.</p>
<h3>7.9 The look</h3>
<p>Every screen uses the night blue, gold and paper colours, boxes with round corners, the logo in the top-left
corner, and three fonts: Orbitron for titles, Chakra Petch for text and buttons, and JetBrains Mono for code.
Screens fade in softly when they change.</p>""")

    # ---------------------------------------------------------------- 8
    a("""<h2>8. Testing</h2>
<ul>
<li>Rules test: dotnet run --project Tools/RulesTest checks every rule (levels, timer, hints, the Bug cell, the final
challenge, pause) and all nine question files, including that 20 plays do not all get the same questions. All checks
pass.</li>
<li>Question checks: every code answer was run with the real language (Section 4).</li>
<li>Test checklists played in Unity: the final challenge and endings, pause, sound, briefing, spiders, reactions,
map and cell, story, story sounds and polish. Everything passed on 19 November 2026.</li>
<li>The Windows version was built and played on the team's computer, and it works well.</li>
</ul>""")
    a(table(["Test key", "What it does (for testing only)"], [
        ["F7", "Skips to the next question; a question on screen counts as correct"],
        ["F8", "Gives a wrong answer to the question on screen (adds one Bug)"],
        ["F9", "Finishes the current level with every remaining answer correct"],
        ["F10", "Jumps straight to the Overlord and the final challenge"],
        ["F11", "Solves the final program (to watch the victory)"],
        ["F12", "Loses the final program (to watch the bad ending)"],
    ]))
    a("<p>The test keys help the team reach every part of the game quickly. They will be removed when the team "
      "decides, before the game is shared with players.</p>")

    # ---------------------------------------------------------------- 9
    a(f"""<h2>9. Building the Windows Version</h2>
<ol>
<li>Open the TheLastCipherOfEden folder in Unity Hub with Unity 6000.6.9f1.</li>
<li>If the layout has changed, choose Eden &gt; Build Main Scene.</li>
<li>Choose Eden &gt; Build Windows Game. The script EdenWindowsBuilder.cs sets the game name, the logo as the
icon, and full screen mode, then builds the 64-bit Windows version.</li>
<li>When the build is finished, the folder Build/Windows opens. It contains The Last Cipher of Eden.exe with its
data folder and Unity's player files (about 191 MB).</li>
<li>To play on another computer, copy the whole Windows folder and run the .exe. The game starts in full screen;
Alt+Enter switches to a window that can be resized. No installation and no internet connection are needed.</li>
</ol>""")

    # ---------------------------------------------------------------- 10
    a("<h2>10. Where Everything Is</h2>")
    a(table(["What", "Where (inside the DTI413 Project folder)"], [
        ["Unity game project", "TheLastCipherOfEden"],
        ["Game rules, manager and screens", "TheLastCipherOfEden/Assets/Scripts (Core, Game, UI)"],
        ["Scene builder and Windows build menu", "TheLastCipherOfEden/Assets/Editor"],
        ["All game text", "TheLastCipherOfEden/Assets/Scripts/UI/GameText.cs"],
        ["Question files", "TheLastCipherOfEden/Assets/Resources/Questions"],
        ["Question checkers", "TheLastCipherOfEden/Tools/QuestionCheck"],
        ["Rules test", "TheLastCipherOfEden/Tools/RulesTest"],
        ["Sounds and the sound maker", "TheLastCipherOfEden/Assets/Resources/Sounds, TheLastCipherOfEden/Tools/SoundMaker"],
        ["Character drawings and scripts", "Characters (SVG drawings, options pages, export_png.py)"],
        ["Character pictures used by the game", "TheLastCipherOfEden/Assets/Art/Characters"],
        ["Logo", "Logo"],
        ["Windows game", "TheLastCipherOfEden/Build/Windows"],
        ["Design diagrams", "Eden_Design_Diagrams.md, Eden_Design_Diagrams.html"],
        ["Project track", "Project_Track.md, Project_Track.pdf"],
    ]))
    return "\n".join(s)


def main():
    logo = data_uri(LOGO)
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>The Last Cipher of Eden - How It Was Built</title>
<style>
  @page {{ size: A4; margin: 18mm 17mm 18mm 17mm; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #1b1f33; line-height: 1.5;
          font-style: normal; }}
  .bg {{ position: fixed; top: 50%; left: 50%; width: 120mm; height: 120mm; margin: -60mm 0 0 -60mm;
         opacity: 0.06; background: url('{logo}') center / contain no-repeat; z-index: -1; }}
  b, strong, th, h1, h2, h3 {{ font-weight: normal; }}
  .game {{ font-weight: bold; }}
  .cover {{ text-align: center; padding-top: 38mm; page-break-after: always; }}
  .cover-logo {{ width: 52mm; }}
  .title {{ font-size: 28pt; color: #14182b; margin: 12mm 0 3mm; border: none; }}
  .subtitle {{ font-size: 15pt; color: #2e3763; margin: 0 0 18mm; }}
  .meta {{ font-size: 11pt; margin: 0 0 6mm; }}
  .cover p {{ text-align: center; }}
  h2 {{ color: #14182b; font-size: 15pt; margin: 16pt 0 6pt; border-bottom: 1.5px solid #c9a24b; padding-bottom: 3pt;
        page-break-after: avoid; }}
  h3 {{ color: #2e3763; font-size: 11.5pt; margin: 11pt 0 3pt; page-break-after: avoid; }}
  p {{ margin: 3pt 0 5pt; text-align: justify; }}
  table {{ border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 9.5pt; page-break-inside: avoid; }}
  th {{ background: #14182b; color: #e8e2cf; text-align: left; padding: 4pt 6pt; }}
  td {{ border-bottom: 1px solid #ddd6c2; padding: 4pt 6pt; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #faf7ee; }}
  ul, ol {{ margin: 3pt 0 6pt; padding-left: 20pt; }}
  li {{ margin: 2pt 0; }}
  .gallery {{ display: flex; justify-content: space-around; align-items: flex-end; flex-wrap: nowrap;
              background: #14182b; border-radius: 6pt; padding: 8pt 6pt 4pt; margin: 6pt 0; page-break-inside: avoid; }}
  figure {{ margin: 0 4pt; text-align: center; }}
  figure img {{ display: block; margin: 0 auto; max-width: 100%; }}
  figcaption {{ color: #e8e2cf; font-size: 8.5pt; margin-top: 3pt; }}
</style></head><body><div class="bg"></div>
{body()}
</body></html>"""
    edge = next((p for p in EDGE if os.path.exists(p)), None)
    if not edge:
        raise SystemExit("Microsoft Edge was not found.")
    work = tempfile.mkdtemp(prefix="eden_guide_")
    try:
        page_path = os.path.join(work, "guide.html")
        open(page_path, "w", encoding="utf-8").write(page)
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={os.path.join(work, 'profile')}", f"--print-to-pdf={PDF}",
                        "file:///" + page_path.replace("\\", "/")], capture_output=True, timeout=180)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"written {os.path.basename(PDF)} ({os.path.getsize(PDF) // 1024} KB)")


if __name__ == "__main__":
    main()
