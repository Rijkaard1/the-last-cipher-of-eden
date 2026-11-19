"""Builds the Abstract + Chapter 1 PDF for "The Last Cipher of Eden".
Run:  python build_chapter1.py                  (Abstract + Chapter 1)
      python build_chapter1.py --abstract-only  (cover + Abstract only)
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, PageBreak, Table, TableStyle, KeepTogether,
                                NextPageTemplate)

FONT_DIR = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("TNR", FONT_DIR + "times.ttf"))
pdfmetrics.registerFont(TTFont("TNR-B", FONT_DIR + "timesbd.ttf"))
pdfmetrics.registerFont(TTFont("TNR-I", FONT_DIR + "timesi.ttf"))
pdfmetrics.registerFont(TTFont("TNR-BI", FONT_DIR + "timesbi.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

# ---------------------------------------------------------------- project info
TITLE = "The Last Cipher of Eden"
AUTHORS = [("Paing Htoo Kyaw", "24-07024-04711"),
           ("Kaung Htoo Tint", "24-07024-04707"),
           ("Htin Lin Aung", "24-07024-04612"),
           ("Linn Thant", "24-07024-03222")]
ADVISOR = "Ajarn Somchai Thangsathityangkul"
ACADEMIC_YEAR = "2026"
import sys
import re
ABSTRACT_ONLY = "--abstract-only" in sys.argv
PLAIN = True   # all text normal weight, only the game title bold, no italics, no cover block
OUT = ("The_Last_Cipher_of_Eden_Abstract.pdf" if ABSTRACT_ONLY
       else "The_Last_Cipher_of_Eden_Abstract_Chapter1.pdf")

# ---------------------------------------------------------------- styles
BODY = 12
LEAD = 19  # ~1.5 line spacing
s_body = ParagraphStyle("body", fontName="TNR", fontSize=BODY, leading=LEAD,
                        alignment=TA_JUSTIFY, firstLineIndent=0.5 * inch, spaceAfter=6)
s_plain = ParagraphStyle("plain", parent=s_body, firstLineIndent=0)
s_item = ParagraphStyle("item", parent=s_body, firstLineIndent=0, leftIndent=0.5 * inch,
                        spaceAfter=3)
s_item2 = ParagraphStyle("item2", parent=s_item, leftIndent=0.9 * inch)
s_item3 = ParagraphStyle("item3", parent=s_item, leftIndent=1.3 * inch)
s_h_chapter = ParagraphStyle("hc", fontName="TNR" if PLAIN else "TNR-B", fontSize=18, leading=26, alignment=TA_CENTER)
s_h1 = ParagraphStyle("h1", fontName="TNR" if PLAIN else "TNR-B", fontSize=14, leading=22, spaceBefore=10, spaceAfter=4)
s_h2 = ParagraphStyle("h2", fontName="TNR" if PLAIN else "TNR-B", fontSize=12, leading=LEAD, spaceBefore=6,
                      spaceAfter=3, leftIndent=0.25 * inch)
s_center = ParagraphStyle("c", fontName="TNR", fontSize=BODY, leading=LEAD, alignment=TA_CENTER)
s_caption = ParagraphStyle("cap", fontName="TNR", fontSize=11, leading=16, alignment=TA_CENTER,
                           spaceBefore=4, spaceAfter=10)
s_cell = ParagraphStyle("cell", fontName="TNR", fontSize=10.5, leading=14, alignment=TA_LEFT)
s_cell_c = ParagraphStyle("cellc", parent=s_cell, alignment=TA_CENTER)
s_cell_h = ParagraphStyle("cellh", parent=s_cell, fontName="TNR" if PLAIN else "TNR-B", alignment=TA_CENTER)


_RLParagraph = Paragraph


def _plain(t):
    """Strip bold/italic markup, then bold only the game title."""
    t = re.sub(r"</?[bi]>", "", t)
    return t.replace(TITLE, f"<b>{TITLE}</b>")


def Paragraph(t, s):  # noqa: F811 - wraps reportlab's Paragraph
    return _RLParagraph(_plain(t) if PLAIN else t, s)


def P(t, s=s_body):
    return Paragraph(t, s)


def items(lst, style=s_item):
    return [P(x, style) for x in lst]


# ---------------------------------------------------------------- page templates
LM, RM, TM, BM = 1.5 * inch, 1.0 * inch, 1.5 * inch, 1.0 * inch
W, H = A4


def watermark(c):
    c.saveState()
    c.setFillAlpha(0.10)
    size = 4.2 * inch
    c.drawImage("logo_final/eden_logo_1024.png", (W - size) / 2, (H - size) / 2,
                size, size, mask="auto", preserveAspectRatio=True)
    c.restoreState()


def no_number(c, d):
    watermark(c)


def with_number(c, d):
    c.saveState()
    c.setFont("TNR", 12)
    c.drawRightString(W - RM, H - 0.75 * inch, str(d.page - d._front_pages))
    c.restoreState()


def roman(c, d):
    watermark(c)
    c.saveState()
    c.setFont("TNR", 12)
    r = ["I", "II", "III", "IV", "V"][d.page - 1]
    c.drawCentredString(W / 2, 0.6 * inch, r)
    c.restoreState()


class Doc(BaseDocTemplate):
    _front_pages = 0

    def afterFlowable(self, f):
        if getattr(f, "_mark_front_end", False) and not self._front_pages:
            self._front_pages = self.page - 1  # pages before Chapter 1


frame = Frame(LM, BM, W - LM - RM, H - TM - BM, id="f", leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)
doc = Doc(OUT, pagesize=A4, title=TITLE + " - Abstract and Chapter 1",
          author="Project Team", subject="DTI413 Innovation Project")
doc.addPageTemplates([
    PageTemplate(id="cover", frames=[frame], onPage=no_number),
    PageTemplate(id="front", frames=[frame], onPage=roman),
    PageTemplate(id="main", frames=[frame], onPage=lambda c, d: watermark(c), onPageEnd=with_number),
])

story = []

# ================================================================= COVER
story += [Spacer(1, 1.2 * inch),
          P(f'<font size="24"><b>{TITLE}</b></font>', ParagraphStyle("t", parent=s_center, leading=32)),
          Spacer(1, 6),
          P('<i>A Programming-Language Adventure Quiz Game</i>', s_center),
          Spacer(1, 1.1 * inch),
          P("<b>Prepared by</b>", s_center)]
if PLAIN:
    # plain first page: only the game title (bold), then the abstract follows directly
    story = [P(f'<font size="24"><b>{TITLE}</b></font>', ParagraphStyle("t", parent=s_center, leading=32)),
             Spacer(1, 6),
             P('A Programming-Language Adventure Quiz Game', s_center),
             Spacer(1, 0.4 * inch), NextPageTemplate("front")]
for n, i in ([] if PLAIN else AUTHORS):
    story.append(P(f"{n} &nbsp;&nbsp; ID {i}", s_center))
story += [] if PLAIN else [Spacer(1, 0.4 * inch), P("<b>Project Advisor</b>", s_center), P(ADVISOR, s_center),
          Spacer(1, 1.3 * inch),
          P("This senior project is part of the requirements for the Bachelor of Science degree", s_center),
          P("Digital Technology Innovation Program", s_center),
          P("Faculty of Science and Technology", s_center),
          P("Kasem Bundit University", s_center),
          P(f"Academic Year {ACADEMIC_YEAR}", s_center),
          NextPageTemplate("front"), PageBreak()]

# ================================================================= ABSTRACT
B = (lambda x: x) if PLAIN else (lambda x: f"<b>{x}</b>")   # bold labels only in full report
s_abs_h = ParagraphStyle("absh", parent=s_h_chapter, fontName="TNR") if PLAIN else s_h_chapter
GAME = f"<b>{TITLE}</b>" if PLAIN else f"<b><i>{TITLE}</i></b>"
# info block: label | value, with the authors split into name | ID columns so the IDs line up
s_tight = ParagraphStyle("tight", parent=s_plain, spaceAfter=0)
NAME_W = 1.75 * inch
VAL_W = W - LM - RM - 1.4 * inch
rows = [[P(B("Project Title:"), s_plain), P(f"<b>{TITLE}</b>" if PLAIN else TITLE, s_plain), ""]]
for k, (n, i) in enumerate(AUTHORS):
    st = s_plain if k == len(AUTHORS) - 1 else s_tight
    rows.append([P(B("Authors:") if k == 0 else "", st), P(n, st), P(f"ID {i}", st)])
first_other = len(rows)
for a_, b_ in [["Project Advisor:", ADVISOR],
               ["Faculty:", "Science and Technology"],
               ["Program:", "Digital Technology Innovation, Kasem Bundit University"],
               ["Academic Year:", ACADEMIC_YEAR]]:
    rows.append([P(B(a_), s_plain), P(b_, s_plain), ""])
t = Table(rows, colWidths=[1.4 * inch, NAME_W, VAL_W - NAME_W])
ts = [("VALIGN", (0, 0), (-1, -1), "TOP"),
      ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
      ("TOPPADDING", (0, 0), (-1, -1), 0), ("SPAN", (1, 0), (2, 0))]
ts += [("SPAN", (1, r), (2, r)) for r in range(first_other, len(rows))]
t.setStyle(TableStyle(ts))
story += [t, Spacer(1, 14), P("Abstract", s_abs_h), Spacer(1, 10)]
story += [
    P("Learning to program is one of the most important skills in the digital age, but for many "
      "beginners it is also one of the most difficult. Today there are many popular programming "
      "languages, each with its own syntax, libraries, loops and data structures, and learners often "
      "find reading documentation or solving exercises dull and discouraging. Game-based learning "
      "offers a way to make this process more engaging: when knowledge is wrapped in a story, a goal "
      "and a challenge, players are motivated to keep thinking, practicing and improving."),
    P(f"The project team therefore designed and developed {GAME}, a single-player, "
      "offline 2D adventure quiz game for Windows. Unity was used as the main development tool and C# "
      "was used to program the game's systems. In a world where everything is built from code, the "
      "hero must rescue his girlfriend, who is locked in the prison of the Bugs. The player helps him "
      "by solving programming problems. Before the adventure, the player chooses one of nine "
      "popular programming languages (Python, Java, C#, JavaScript, TypeScript, C++, Rust, SQL and "
      "PHP), and the whole adventure is played in that language. Question types include "
      "finding errors in code, choosing the correct module or import, choosing the correct loop and "
      "data structure, short quick questions and multiple-choice questions. The adventure has four "
      "levels played in order: Beginner (12 questions), Amateur (10), Professional (8) and Legend "
      "(5). Questions become fewer but harder, the answer time changes with the difficulty, and "
      "hints are given from the Professional level upward. Each wrong answer adds a bug to the "
      "girlfriend's cell, while three consecutive correct answers after a mistake remove one bug. If "
      "the cell reaches five bugs, she can no longer be saved and all progress is lost. Clearing a "
      "level rewards the player with a map to the next one. After the Legend level, the Boss Bug "
      "gives the player a final program that contains several errors, such as wrong data structures, "
      "wrong loops and wrong modules. The player must fix the program to reveal the passcode to the "
      "cell. Up to three mistakes are allowed in this final challenge; one more mistake ends the "
      "game. If the player succeeds, the girlfriend is saved and the game is complete."),
    P("The game's systems are the main menu, the story and instruction screens, language "
      "selection, level progression and map rewards, the question bank, the question warning and "
      "timer, the answer checking system, the hint system, the bug-cell system, the final "
      "program-fixing challenge, the ending and restart screens, and the user interface."),
    Spacer(1, 6),
    P(B("Keywords:") + " game-based learning, programming languages, quiz game, Unity, C#", s_plain),
]
if ABSTRACT_ONLY:
    doc.build(story)
    print("written", OUT)
    sys.exit()
story += [NextPageTemplate("main"), PageBreak()]

# ================================================================= CHAPTER 1
mark = Spacer(1, 0)
mark._mark_front_end = True
story += [mark, P("Chapter 1", s_h_chapter), P("Introduction", s_h_chapter), Spacer(1, 14)]

# 1.1
story += [P("1.1 &nbsp;Background and Significance of the Project", s_h1),
    P("Programming has become a basic skill for students in every field of digital technology. "
      "Software, websites, mobile applications, games and data systems are all built with programming "
      "languages, and the industry today uses many of them side by side: Python for data and "
      "artificial intelligence, Java for enterprise and Android software, C# and C++ for "
      "games, JavaScript and TypeScript for the web, Rust for modern systems software, and "
      "SQL and PHP for databases and web back-ends. Students are expected to understand the core ideas "
      "that these languages share, such as syntax, loops, modules and data structures, and also to "
      "recognize the differences between them."),
    P("However, learning programming is often difficult and stressful for beginners. Exercises and "
      "textbooks can feel repetitive, error messages can be discouraging, and it is hard to stay "
      "motivated when there is no clear goal or reward. Most programming learning games and platforms "
      "are also developed overseas, and there are few such games developed by Thai students that "
      "other students can play, study and build on."),
    P("To address this, the project team set out to develop an adventure quiz game called "
      f"<i>{TITLE}</i> using Unity, a popular game development tool. Instead of answering questions "
      "on a plain test screen, the player takes part in a story: a young man must rescue his "
      "girlfriend from the prison of the Bugs, and the only way to reach her is to solve programming "
      "problems correctly. Every mistake adds a bug to her cell, which turns each question into a "
      "meaningful decision and encourages the player to think carefully rather than guess. The "
      "player chooses one language to play in, and the difficulty grows from Beginner to Legend, so players of different skill levels can learn, "
      "review and challenge themselves."),
    P("This project is not only about making a game that is fun to play. It also develops essential "
      "software engineering skills, including game design, programming, question-bank data "
      "management, user interface (UI) development and teamwork, which will give the project team a "
      "solid foundation for their future careers."),
]

# 1.2
story += [P("1.2 &nbsp;Objectives of the Digital Technology Innovation Project", s_h1)]
story += items([
    "1.2.1 To strengthen knowledge in the field of science and technology.",
    "1.2.2 To create a work that can be extended or further developed in the future, for both "
    "learning and professional purposes.",
    "1.2.3 To promote teamwork, problem solving and project management in information technology.",
    f"1.2.4 To design and develop <i>{TITLE}</i>, a single-player adventure quiz game about "
    "programming languages, using Unity and C#.",
    "1.2.5 To encourage players to learn and review programming concepts of popular languages, such "
    "as syntax, error finding, modules, loops and data structures, through gameplay.",
])

# 1.3
story += [P("1.3 &nbsp;Scope of the Digital Technology Innovation Project", s_h1),
    P(f"The scope of this project is the development of <i>{TITLE}</i>, a single-player 2D adventure "
      "quiz game in which the player answers programming problems to rescue the hero's girlfriend "
      "from the prison of the Bugs. The project focuses on the following areas:")]

scope = [
    "1.3.1 The game runs on computers with the Windows operating system and works fully offline; it "
    "has no online, network or multiplayer features.",
    "1.3.2 The game is single-player; the player helps one main character (the hero) through the "
    "adventure. The game interface is in English.",
    "1.3.3 Before the adventure begins, the system shows a briefing that includes the story, the "
    "instructions on how to play and a warning that explains the bug rules and the risk of losing "
    "all progress.",
    "1.3.4 After the briefing, the player must choose one programming language from 9 languages: "
    "Python, Java, C#, JavaScript, TypeScript, C++, Rust, SQL and PHP. The whole "
    "adventure, including the final challenge, is played in that language. The chosen language "
    "cannot be changed during the adventure, and it is chosen again whenever the game restarts.",
    "1.3.5 The game has 4 difficulty levels, which must be played in order: Beginner, Amateur, "
    "Professional and Legend. There is no level-select system.",
    "1.3.6 The number of questions decreases as the difficulty increases, while the questions become "
    "harder, as shown in Table 1.1. One adventure has 35 questions in total, followed by the final "
    "challenge.",
]
story += items(scope)

lvl = [["Level", "Questions", "Time per question*", "Hint", "Question focus"],
       ["Beginner", "12", "40 seconds", "No",
        "Simple syntax, output prediction, basic loops, short quick questions"],
       ["Amateur", "10", "30 seconds", "No",
        "Finding errors, correct modules/imports, basic data structures"],
       ["Professional", "8", "25 seconds", "Yes",
        "Debugging longer code, choosing efficient loops and data structures"],
       ["Legend", "5", "20 seconds", "Yes",
        "Critical-thinking problems, tracing tricky code, algorithm reasoning"]]
cw = [1.0, 0.85, 1.0, 0.55, 2.6]
tbl = Table([[Paragraph(c, s_cell_h if r == 0 else (s_cell_c if j < 4 else s_cell))
              for j, c in enumerate(row)] for r, row in enumerate(lvl)],
            colWidths=[x * inch for x in cw], repeatRows=1)
tbl.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                         ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6")),
                         ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
story += [Spacer(1, 4), tbl,
          P("Table 1.1 Difficulty levels of the game "
            "(*time values are initial design values and may be tuned during testing)", s_caption)]

scope2 = [
    "1.3.7 Each of the 9 languages has its own complete set of questions for all 4 levels "
    "(12, 10, 8 and 5 questions) and its own final challenge program.",
    "1.3.8 The game has 6 question types: (1) multiple-choice questions, (2) finding the error in a "
    "code snippet, (3) choosing the correct module or import, (4) choosing the correct loop, "
    "(5) choosing the correct data structure, and (6) short quick questions.",
    "1.3.9 Questions are stored in a local question bank inside the game, and the system selects "
    "questions for each level according to its difficulty and the player's chosen language.",
    "1.3.10 Before each question is shown, the system displays a warning card that tells the player "
    "the question type, the time limit and that a wrong answer will add a bug to the cell.",
    "1.3.11 Each question has a time limit that depends on the difficulty level. If the time runs "
    "out before the player answers, it counts as a wrong answer.",
    "1.3.12 In the Professional and Legend levels, the player can open one hint for each question.",
    "1.3.13 The bug-cell system works as follows:",
]
story += items(scope2)
story += items([
    "1.3.13.1 Every wrong answer adds 1 bug to the girlfriend's cell.",
    "1.3.13.2 After a mistake, if the player answers the next 3 questions correctly in a row, 1 bug is "
    "removed from the cell and the streak count starts again.",
    "1.3.13.3 The number of bugs is shown on screen at all times (from 0 to 5), and it carries over "
    "from one level to the next.",
    "1.3.13.4 If the cell reaches 5 bugs, the girlfriend can no longer be saved. The system shows the "
    "Game Over screen, all progress is lost and the game restarts from the beginning.",
], s_item2)
story += items([
    "1.3.14 When the player completes a level, the system rewards the player with a map that unlocks "
    "the path to the next, higher level.",
    "1.3.15 After the Legend level is completed, the Boss Bug appears and gives the player the final "
    "challenge: a program, written in the chosen language, that contains several errors, such as "
    "wrong data structures, wrong loops and wrong modules. A final warning is shown before the "
    "challenge starts. The player must find and fix every error; when the program is fully fixed, "
    "it reveals the passcode to the girlfriend's cell.",
    "1.3.16 In the final challenge the player is allowed up to 3 mistakes. If the player makes one "
    "more mistake after that, the challenge is failed.",
    "1.3.17 If the player fixes the program, the girlfriend is saved, the system shows the victory "
    "ending and the game is finished. If the challenge is failed, the system shows the bad ending in "
    "which the girlfriend is never saved, and the game must be started again from the beginning.",
    "1.3.18 The player can pause the game and resume playing. While paused, the question timer stops "
    "and the question is hidden.",
    "1.3.19 The player can exit the game from the main menu or from screens designated by the system.",
    "1.3.20 The game does not save progress between play sessions; each adventure is played from the "
    "Beginner level to the end in one session.",
])

# 1.4
story += [P("1.4 &nbsp;Details of the Innovation Project Development", s_h1),
    P("1.4.1 &nbsp;<b>Techniques and technologies used in development:</b> this project uses Unity, a "
      "game development tool that is popular worldwide. A current Unity 6 LTS version is used, with "
      "the Unity Editor, the 2D feature set, the Input System and URP (Universal Render Pipeline), "
      "which give good graphics quality and smooth performance on ordinary computers. The programming "
      "language is C#, the main language for game development in Unity, written using an "
      "Object-Oriented Programming (OOP) approach. Visual Studio is used as the code editor.", s_plain),
    P("Other related technologies: the Sprite and Animation system for the hero, the girlfriend and "
      "the bugs; the Tilemap system for building the adventure maps; Unity UI (uGUI) and TextMeshPro "
      "for menus, question panels and code snippets; ScriptableObjects and JSON files for storing the "
      "question bank and level settings; the Prefab system for managing repeated objects such as "
      "answer buttons and bug sprites; and the Audio system for music and sound effects."),
    P("1.4.2 &nbsp;<b>Details of the system to be developed:</b> the game is an adventure quiz in which "
      "the player helps the hero solve programming problems to free his girlfriend. The game system "
      "consists of:", s_plain)]
story += items([
    "1.4.2.1 <b>Main menu and briefing system:</b> shows the main menu (Start Adventure, How to Play, "
    "Exit) and, before the adventure, the story, instructions and warnings.",
    "1.4.2.2 <b>Language selection system:</b> lets the player choose one of the 9 "
    "languages before the adventure and passes the chosen language to the question bank.",
    "1.4.2.3 <b>Level and map progression system:</b> controls the order of the 4 levels and gives the "
    "map reward that unlocks the next level.",
    "1.4.2.4 <b>Question bank system:</b> stores questions with their language, type, difficulty, "
    "choices, correct answer and hint, and selects questions for each level in the chosen language.",
    "1.4.2.5 <b>Question warning and timer system:</b> shows the warning card before each question and "
    "counts down the time limit for the current difficulty.",
    "1.4.2.6 <b>Answer checking system:</b> checks the player's answer, shows whether it is correct "
    "and gives a short explanation.",
    "1.4.2.7 <b>Hint system:</b> provides one hint per question in the Professional and Legend levels.",
    "1.4.2.8 <b>Bug-cell system:</b> adds bugs for wrong answers, tracks the correct-answer streak, "
    "removes bugs after 3 consecutive correct answers and triggers Game Over at 5 bugs.",
    "1.4.2.9 <b>Final boss and program-fixing system:</b> presents the Boss Bug and the program with "
    "errors, checks each fix, counts the mistakes (up to 3 allowed) and reveals the passcode.",
    "1.4.2.10 <b>Ending, Game Over and restart system:</b> shows the victory ending, the bad ending or "
    "the Game Over screen, and restarts the game from the Beginner level.",
    "1.4.2.11 <b>User interface and pause system:</b> shows the bug counter, timer, level, progress "
    "and pause menu.",
], s_item2)

# 1.5
story += [P("1.5 &nbsp;Expected Benefits", s_h1), P("1.5.1 For the developers", s_item)]
story += items([
    "1.5.1.1 Practice applying knowledge from related courses, such as programming, system analysis "
    "and design, data management and game development, to building a real game.",
    "1.5.1.2 Develop skills in Unity, C# and related tools, which are industry-standard tools in the "
    "game industry.",
    "1.5.1.3 Deepen their own knowledge of many programming languages while researching and writing "
    "the question bank.",
    "1.5.1.4 Practice planning, dividing work, managing time and solving problems systematically, "
    "which are essential for real projects.",
], s_item2)
story += [P("1.5.2 For the users", s_item)]
story += items([
    "1.5.2.1 Learn and review a programming language of their choice, from 9 popular languages, "
    "in a fun and challenging way.",
    "1.5.2.2 Practice debugging, logical thinking and careful decision-making under time pressure.",
    "1.5.2.3 Stay motivated to learn through a story with a clear goal and rewards.",
    "1.5.2.4 Gain the experience of playing an educational game developed by students.",
], s_item2)

# 1.6
h16 = [P("1.6 &nbsp;Project Budget", s_h1),
       P("The estimated budget for developing the project is shown in Table 1.2.")]
bud = [["No.", "Item", "Amount (THB)"],
       ["1", "Personal computers for development (owned by the project team)", "0"],
       ["2", "Unity Personal license (free)", "0"],
       ["3", "Visual Studio Community (free)", "0"],
       ["4", "2D art assets (characters, bugs, tiles, UI)", "1,000"],
       ["5", "Music and sound effects", "500"],
       ["6", "Printing and binding of the project report", "1,500"],
       ["7", "Miscellaneous expenses", "500"],
       ["", "<b>Total</b>", "<b>3,500</b>"]]
bt = Table([[Paragraph(c, s_cell_h if r == 0 else (s_cell if j == 1 else s_cell_c))
             for j, c in enumerate(row)] for r, row in enumerate(bud)],
           colWidths=[0.5 * inch, 4.2 * inch, 1.3 * inch])
bt.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6")),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
story += [KeepTogether(h16 + [bt, P("Table 1.2 Project budget", s_caption)])]

# 1.7
story += [P("1.7 &nbsp;Project Methodology", s_h1),
    P("The project team follows the System Development Life Cycle (SDLC) based on the Adapted "
      "Waterfall model, which consists of the following steps:")]
story += items([
    "1.7.1 <b>Problem statement:</b> study the problems of learning programming and the needs of "
    "the target players, and define the idea and goals of the game.",
    "1.7.2 <b>System analysis:</b> analyze the requirements of the game, such as the level rules, "
    "question types, bug-cell rules and the final program-fixing challenge, and describe them with UML "
    "diagrams (Use Case, Class, Sequence and Activity Diagrams).",
    "1.7.3 <b>System design:</b> design the game structure, the question-bank data, the user "
    "screens, the story scenes and the conditions of each level.",
    "1.7.4 <b>System development:</b> build the game in Unity with C# and prepare the question bank "
    "for all 9 languages and 4 difficulty levels.",
    "1.7.5 <b>System testing:</b> test each function with test cases, check the correctness of all "
    "questions and answers, and let testers try the game and give feedback.",
    "1.7.6 <b>Deployment:</b> build the game as a Windows application and prepare the user guide.",
    "1.7.7 <b>System maintenance:</b> fix problems found after testing and improve the questions and "
    "balance (such as time limits) based on player feedback.",
])

# 1.8
h18 = [P("1.8 &nbsp;Project Timeline", s_h1),
       P("The project timeline is planned over 6 months, as shown in Table 1.3.")]
months = ["Nov", "Dec", "Jan", "Feb", "Mar", "Apr"]
tasks = [("1. Problem statement", [0]), ("2. System analysis", [0, 1]),
         ("3. System design", [1, 2]), ("4. System development", [2, 3, 4]),
         ("5. System testing", [4, 5]), ("6. Deployment", [5]),
         ("7. Maintenance and report writing", [1, 2, 3, 4, 5])]
gdata = [[Paragraph("Task", s_cell_h)] + [Paragraph(m, s_cell_h) for m in months]]
for name, on in tasks:
    gdata.append([Paragraph(name, s_cell)] + [""] * 6)
gt = Table(gdata, colWidths=[2.6 * inch] + [0.56 * inch] * 6, rowHeights=[22] + [22] * len(tasks))
gs = [("GRID", (0, 0), (-1, -1), 0.6, colors.black),
      ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6")),
      ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
for r, (_, on) in enumerate(tasks, start=1):
    for m in on:
        gs.append(("BACKGROUND", (m + 1, r), (m + 1, r), colors.HexColor("#4a6fa5")))
gt.setStyle(TableStyle(gs))
story += [KeepTogether(h18 + [gt, P("Table 1.3 Project timeline (November 2026 \u2013 April 2027)", s_caption)])]

doc.build(story)
print("written", OUT)
