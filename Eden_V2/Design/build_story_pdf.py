"""
Builds Eden_V2_Story.pdf: the story of version 2 of The Last Cipher of Eden
(world, characters, prologue, six chapters, finale, endings, dialogue samples, scene list).
The page is written as HTML and printed to PDF by Microsoft Edge, like Game_Procedure.pdf.

Run from anywhere:
    python build_story_pdf.py
Needs the portraits in Story_Art (made from the character sheets, see Characters3D/README.md).
"""
import base64
import html
import io
import os
import shutil
import subprocess
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART = os.path.join(HERE, "Story_Art")
CHAR = os.path.join(ROOT, "Characters")
LOGO = os.path.join(ROOT, "Logo", "eden_logo_256.png")
PDF = os.path.join(HERE, "Eden_V2_Story.pdf")
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
GAME = '<span class="game">The Last Cipher of Eden</span>'


def esc(t):
    return html.escape(t, quote=False)


def uri_file(path):
    kind = "image/svg+xml" if path.endswith(".svg") else "image/png"
    return f"data:{kind};base64," + base64.b64encode(open(path, "rb").read()).decode()


def uri_portrait(name):
    """The 3D portrait, shrunk so the PDF stays small."""
    im = Image.open(os.path.join(ART, name + ".png")).convert("RGB")
    im.thumbnail((380, 450))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def uri_2d(name):
    return uri_file(os.path.join(CHAR, name))


def table(head, rows, cls=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def gallery(items, height="44mm"):
    figs = "".join(f'<figure><img src="{src}" style="height:{height}"><figcaption>{cap}</figcaption></figure>'
                   for src, cap in items)
    return f'<div class="gallery">{figs}</div>'


def dlg(title, lines, note=""):
    """A scene as it would appear with Style A subtitles: speaker and line."""
    rows = "".join(f'<p class="line"><span class="who">{esc(w)}</span> {esc(t)}</p>' if not w.startswith("(")
                   else f'<p class="stage">{esc(w)} {esc(t)}</p>' for w, t in lines)
    n = f'<p class="note">{note}</p>' if note else ""
    return f'<div class="scene"><div class="scene-title">{esc(title)}</div>{rows}{n}</div>'


def msg(n, place, text):
    return (f'<div class="msg"><div class="msg-head">Message {n} from the Girl of Eden ({place})</div>'
            f'<p>{esc(text)}</p></div>')


def box(title, text):
    return f'<div class="box"><b>{title}</b><p>{text}</p></div>'


def body():
    s = []
    a = s.append
    P = uri_portrait

    # ------------------------------------------------------------------ cover
    a(f"""<section class="cover">
<img class="cover-logo" src="{uri_file(LOGO)}">
<h1 class="title">{GAME}</h1>
<p class="subtitle">Version 2: The Story</p>
<p class="meta">Story bible, first draft for review</p>
<p class="meta">DTI413 Innovation Project<br>Digital Technology Innovation, Faculty of Science and Technology<br>
Kasem Bundit University</p>
<p class="meta">Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant</p>
<p class="meta">18 December 2026</p>
</section>""")

    # ------------------------------------------------------------------ contents
    a("""<h2>Contents</h2>
<ol class="toc">
<li>The Story in Brief</li>
<li>The World of Eden</li>
<li>The Characters</li>
<li>The Shape of the Adventure</li>
<li>Prologue: Eden Village</li>
<li>Chapter 1: The Garden Gate</li>
<li>Chapter 2: The River of Loops</li>
<li>Chapter 3: The Library of Functions</li>
<li>Chapter 4: The Tower of Objects</li>
<li>Chapter 5: The Data Tunnels</li>
<li>Chapter 6: The Bug Fortress</li>
<li>Finale: The Overlord's Tower</li>
<li>The Endings</li>
<li>The Story Through the Game Modes</li>
<li>Telling the Story: Rules and Style</li>
<li>Choices Still Open</li>
<li>Appendix A: The Girl's Messages</li>
<li>Appendix B: Dialogue Samples</li>
<li>Appendix C: Scene List</li>
</ol>
<p class="note">All lines of dialogue in this document are written in formal English, as every line in the game must
be. They are samples that show the voice of each character; the final script will be written in the next stage.
Items marked <span class="tag">Proposal</span> are suggestions that still need a decision.</p>""")

    # ------------------------------------------------------------------ 1
    a(f"""<h2>1. The Story in Brief</h2>
<p>Eden is a garden-city built from code, and every door in it is sealed by a cipher. When the Bugs, creatures
born from broken code, rose out of the roots of the city, their master, the Overlord, took the Girl of Eden and
locked her in the Cipher Cage on the Firewall. Force cannot open the cage. Only someone who truly understands a
language of the machines can break the last cipher.</p>
<p>A young student programmer, the Coder, sets out to bring her home. In Eden Village the Keeper of the Cipher, the
last guardian of the city, gives him a small lantern-robot called Nibble and a map with six empty places. The road
to the Overlord's Tower crosses six regions. In each region the player answers questions to open the gates, and at
the end of each region one of the Overlord's six generals blocks the way with a rule of his own. Every defeated
general leaves a piece of the map. When the six pieces are joined, they show the Overlord's Tower, where the Coder
must repair the Overlord's broken program to learn the passcode of the cage.</p>
<p>Along the road the Coder meets Rook, a proud rival who wants to reach the Overlord first. Rook learns, region by
region, that Eden is saved by understanding and not by speed, and he becomes the Coder's friend.</p>
{table(["Item", "Version 2"],
       [["Journey", "Prologue, 6 regions (chapters) with 3 stages and a mini-boss each, and a finale: about 26 steps"],
        ["Heart of the story", "A mistake is not shameful; an unexamined mistake is dangerous. A Bug is only an error that nobody has understood yet."],
        ["Signature word", "HOPE. The passcode of the cage always begins with it, and it is the word the Keeper writes at the end of every cipher."],
        ["Tone", "Warm and adventurous, with real danger. Villains are menacing but never cruel to the player. The language is always formal."],
        ["How it is told", "Short scenes with subtitles (Style A, the cinematic bar), the Girl's messages from the cage, speech bubbles on the map, and 3D cutscenes at each mini-boss"]])}
<h3>The main themes</h3>
<ul>
<li><b>Precision.</b> A small error, such as one wrong letter, can break a whole gate. The player learns to read carefully.</li>
<li><b>Persistence.</b> Every region is harder than the last, and the Coder is allowed to fail and try again.</li>
<li><b>Understanding mistakes.</b> Each general represents a famous kind of error, and each is defeated by understanding it, not by force.</li>
<li><b>Friendship over rivalry.</b> The Coder and Rook begin as opponents and end as allies.</li>
<li><b>Hope.</b> The Girl of Eden writes to the Coder from the cage, and her messages keep him going.</li>
</ul>""")

    # ------------------------------------------------------------------ 2
    a(f"""<h2>2. The World of Eden</h2>
<h3>2.1 Eden and the Cipher Wheel</h3>
<p>Eden was built long ago by the First Coders as a garden-city where all knowledge would be safe. They wrote its
gates, bridges and towers in code, and they sealed every door with a cipher. The master of all ciphers is kept in
the Cipher Wheel, a golden wheel with nine teeth. Each tooth is one language of the machines: Python, Java, C#,
JavaScript, TypeScript, C++, Rust, SQL and PHP. A traveller who wishes to cross Eden chooses one tooth of the wheel
and learns to open the gates with it. This is why the player chooses one language at the start of an adventure.</p>
<h3>2.2 The Bugs</h3>
<p>The First Coders left one small error in the foundation of the city. In the centuries that followed, it spread
like a root, and from it came the Bugs. The common Bug is the <b>Byte Spider</b>, a violet creature with gold
circuit lines and one red eye. It hangs on gates, and it enters the Girl's cage whenever the Coder makes a mistake.
Other Bugs patrol the roads (the Glitch Beetle) or appear for a moment and vanish (the Pop-up Fly). The strongest
Bugs are the six <b>generals</b>, each with two red eyes, and above them stands the <b>Overlord</b>, with three.</p>
<h3>2.3 The Firewall and the Cipher Cage</h3>
<p>At the far edge of Eden stands the Firewall, a wall of glowing zeros and ones. On it hangs the Cipher Cage, a
golden birdcage with a lock of dials, in which the Girl of Eden is held. Each time the Coder answers wrongly, one
more Byte Spider crawls into the cage. When five Bugs are inside, she cannot be saved. The cage also carries a
faint magic: its lock can still hear the Coder, and through it the Girl can send him a short message after each
region (Appendix A).</p>
<h3>2.4 The places of the journey</h3>
{table(["Place", "What it is like", "What the player learns"],
       [["Eden Village", "The hub: a quiet village of white houses around a fountain, the Keeper's house, the Academy and Mira's market", "How the gates and questions work"],
        ["1. The Garden Gate", "Hedge mazes, fountains and flower gates at dawn", "Variables and data types"],
        ["2. The River of Loops", "A wide river with bridges and a great waterwheel that turn without end", "Conditions and loops"],
        ["3. The Library of Functions", "Endless shelves and floating books under a glass dome", "Functions, strings and collections"],
        ["4. The Tower of Objects", "A tower built from hexagonal honeycomb cells, each cell an object", "Classes and inheritance (SQL: joins)"],
        ["5. The Data Tunnels", "Dark tunnels full of pipes, cables and humming servers", "Algorithms, errors and data handling (SQL: aggregates)"],
        ["6. The Bug Fortress", "A black fortress lit by red alarm lights", "Debugging, advanced topics and security basics"],
        ["The Overlord's Tower", "A dark tower above the Firewall, where the cage hangs", "The final program"]])}
<h3>2.5 The map</h3>
<p>The Keeper gives the Coder a treasure map with six empty places. Each defeated general leaves one piece: the
Garden, the River, the Library, the Tower, the Tunnels and the Fortress. The pieces join to show the complete road
to the Overlord's Tower. The map keeps the look of version 1 (parchment, ink landmarks and a red route).</p>
<h3>2.6 A short history</h3>
{table(["When", "What happened"],
       [["Long ago", "The First Coders build Eden, seal its doors with ciphers and place the master Cipher in the Wheel"],
        ["Later", "One small error in the foundation grows roots; the first Bugs are born"],
        ["Many years ago", "The First Coders disappear. The Keeper alone remains to guard the Wheel"],
        ["Recently", "The Overlord gathers the Bugs, names six generals and seals the six regions with rules of their own"],
        ["This season", "The Overlord takes the Girl of Eden and locks her in the Cipher Cage. The Coder begins his journey"]])}""")

    # ------------------------------------------------------------------ 3 characters
    a(f"""<h2>3. The Characters</h2>
<p>There are seventeen characters. Heroes and guides are warm, in navy, gold and cream. The Bugs are violet with gold
circuit lines and red eyes. The number of red eyes shows strength: the Byte Spider and the common Bugs have one,
the generals have two and the Overlord has three. The pictures below are the low-poly designs chosen for
version 2. The Coder and the Girl of Eden keep exactly the designs of version 1; the Byte Spider and the Overlord
have new designs.</p>
<h3>3.1 The heroes</h3>
{gallery([(P("coder"), "The Coder"), (P("girl"), "The Girl of Eden")], "50mm")}
{table(["Character", "In the story"],
       [["The Coder", "A young student programmer in a gold hoodie with the Cipher Wheel on it. Kind, careful and a little shy; he becomes brave because he must. Arc: from a student who is afraid to fail, to a person who understands that every mistake is a lesson. Voice: warm and polite, for example: \"Please be careful. Every mistake brings her closer to danger.\""],
        ["The Girl of Eden", "The Coder's girlfriend, a gardener and archivist of Eden, with long wavy hair, a gold headband with an apple and a red apple in her hand. She was taken while repairing the cipher of the Garden Gate. In the cage she is calm and brave, and she writes to the Coder after each region. Voice: gentle and clear, for example: \"You came for me! Thank you, thank you so much.\""]])}
<h3>3.2 The guides</h3>
{gallery([(P("keeper"), "The Keeper of Eden"), (P("nibble"), "Nibble"), (P("mira"), "Mira the Merchant"), (P("professor_syntax"), "Professor Syntax")], "50mm")}
{table(["Character", "In the story"],
       [["The Keeper of Eden", "The old guardian of the Cipher Wheel, in a cream robe with a gold hem, carrying a staff topped with the Wheel. He helped to write the first gates and remembers the First Coders. He gives the Coder the quest, the lantern and the map. Voice: calm and wise. \"Welcome to Eden Village, young Coder. I am the Keeper of the Cipher.\""],
        ["Nibble", "A small floating lantern-robot with one blue eye, lit by a flame from the Keeper's own lantern. It follows the Coder and shows a hint when the player asks. Curious and gentle; it cannot speak much and names only what it sees. Voice: short and exact. \"Please look at line three. The loop may never end.\""],
        ["Mira the Merchant", "A traveller who sells costumes and tools from a stall that appears at every camp. She was once a trader on the busy roads of Eden and refuses to abandon them. Practical and friendly. Voice: \"Every tool in my stall has saved someone from a mistake. Please choose what you need.\""],
        ["Professor Syntax", "The headmaster of the Academy of Eden, in a starry hat and cape, with a wand that glows with a gold semicolon. He teaches that syntax, the grammar of the machines, must be exact. He hosts Practice mode and Class Mode. Voice: patient and precise. \"One misplaced mark, and the whole sentence loses its meaning.\""]])}
<h3>3.3 The rival</h3>
{gallery([(P("rook"), "Rook")], "50mm")}
{table(["Character", "In the story"],
       [["Rook", "The best student of the Academy, in a dark hood with a red visor and a chess-rook emblem, always followed by a floating screen of code. He has never lost a duel and wants to reach the Overlord first to prove himself. Arc: proud at first (Chapter 2); defeated by the Coder in a duel (Chapter 4); trapped in the tunnels and rescued by the Coder (Chapter 5); holds a door open so that the Coder can enter the Fortress (Chapter 6); sends the hint for the final program and shakes the Coder's hand at the end. Voice: confident and formal. \"I do not need your help, Coder. I will reach the tower first.\""]])}
<h3>3.4 The Bugs</h3>
{gallery([(P("byte_spider"), "Byte Spider"), (P("glitch_beetle"), "Glitch Beetle"), (P("popup_fly"), "Pop-up Fly")], "44mm")}
{table(["Character", "In the story"],
       [["Byte Spider", "The common Bug: a slim violet spider with very long legs, a gold hourglass mark on its back and one big red eye. It hangs from a gold thread above the gates, sways, and drops down when the player answers wrongly. Its voice is low and menacing, always formal: \"Boy... be careful. One more of us has entered her cell.\" Every wrong answer lets one of them into the cage."],
        ["Glitch Beetle", "A beetle built from small cubes that patrols the roads of the 3D world. A few cubes flicker and jump out of place. If it sees the Coder, a question begins. It does not speak; it only clicks."],
        ["Pop-up Fly", "A small fly inside a shiny bubble. It appears for a few seconds, and the Coder must catch it before the bubble pops and the fly vanishes. It carries one quick extra question."]])}
<h3>3.5 The six generals</h3>
<p>The Overlord chose six generals, one for each region. Each one stands for a classic kind of programming error,
and each changes the rules of the questions in his region. Every general has two red eyes.</p>
{gallery([(P("typo_moth"), "Typo Moth"), (P("loop_worm"), "Loop Worm"), (P("scroll_beetle"), "Scroll Beetle")], "46mm")}
{gallery([(P("crown_wasp"), "Crown Wasp"), (P("leak_slug"), "Leak Slug"), (P("zero_day_scorpion"), "Zero-Day Scorpion")], "46mm")}
{table(["General", "Region", "The error he stands for", "The rule he adds", "How he is defeated"],
       [["Typo Moth (the Glitch Moth)", "1. Garden Gate", "A typing mistake", "The answers differ by only one letter", "The Coder reads each answer letter by letter; the pixels of his wings rebuild the gate"],
        ["Loop Worm (the Coil Serpent)", "2. River of Loops", "A loop that never ends", "The timer restarts once", "The Coder shows him the exit condition of a loop; he uncoils and leaves"],
        ["Scroll Beetle (the Stack Beetle)", "3. Library of Functions", "Lines in the wrong order", "The lines of a program must be put in order", "The numbered blocks on his back fall into the right order and the Book of Order is restored"],
        ["Crown Wasp (the Knight Wasp)", "4. Tower of Objects", "Rules that nobody questions", "No hints are allowed", "The Coder answers without Nibble's help; the crown cracks and the decree ends"],
        ["Leak Slug (the RAM Slug)", "5. Data Tunnels", "A memory leak", "The timer gets shorter with every answer", "The Coder closes the crack in the memory module; the leak stops"],
        ["Zero-Day Scorpion (the Countdown Scorpion)", "6. Bug Fortress", "A flaw nobody has found yet", "A whole program must be repaired before the countdown ends", "The Coder repairs the program; the countdown stops at 1"]])}
<h3>3.6 The Overlord</h3>
{gallery([(P("overlord"), "The Overlord")], "54mm")}
<p>A giant spider king: a dark dome-shaped back with gold and red stripes, a violet armoured head, a tall gold crown
set with red jewels, three red eyes, great fangs and spiked legs. A huge ring of gold circuits turns slowly behind
him like a halo. He calls himself the master of every Bug in Eden. He wrote the program that guards the cage and broke it with his own hands, so that nobody can
repair it. He is proud, cold and calm, never shouting. Voice: \"Allow me to introduce myself. I am the Overlord, master
of every Bug in Eden.\" He appears only twice before the finale: as a voice in the dark at the end of Chapter 3, and as
a shadow at the window of the Fortress in Chapter 6.</p>""")

    # ------------------------------------------------------------------ 4
    a(f"""<h2>4. The Shape of the Adventure</h2>
<p>Version 1 had four levels and a final program. Version 2 turns each level into a region of its own, with a
setting, a story and a mini-boss. The four old names remain as ranks that the player earns.</p>
{table(["Part", "Stages", "Mini-boss", "Map piece", "Rank earned", "Rook", "The Girl's message"],
       [["Prologue", "1 tutorial gate", "-", "-", "Beginner", "-", "-"],
        ["1. Garden Gate", "3 + boss", "Typo Moth", "The Garden", "Apprentice", "-", "1"],
        ["2. River of Loops", "3 + boss", "Loop Worm", "The River", "Amateur", "First meeting and a race", "2"],
        ["3. Library of Functions", "3 + boss", "Scroll Beetle", "The Library", "Skilled", "Seen from afar", "3"],
        ["4. Tower of Objects", "3 + boss", "Crown Wasp", "The Tower", "Professional", "First Duel", "4"],
        ["5. Data Tunnels", "3 + boss", "Leak Slug", "The Tunnels", "Expert", "Trapped and rescued", "5"],
        ["6. Bug Fortress", "3 + boss", "Zero-Day Scorpion", "The Fortress", "Master", "Holds the door", "6"],
        ["Finale", "The final program", "The Overlord", "The whole map", "Legend", "Sends the hint", "The reunion"]])}
<h3>4.1 How the story and the rules meet</h3>
<ul>
<li><b>The Bugs in the cage.</b> A wrong answer lets a Byte Spider into the cage, and five Bugs end the game. In the story this is the Girl's danger. Three correct answers in a row drive one Bug out. The cage picture changes with the number of Bugs, as in version 1.</li>
<li><b>Hints.</b> Nibble shows the hint. When the Crown Wasp forbids hints, Nibble's lantern goes dark; it relights when the general is defeated.</li>
<li><b>The timer.</b> Each general bends the timer in the way described in section 3.5.</li>
<li><b>Coins and the shop.</b> Correct answers give coins. At every camp Mira sells costumes for the Coder and power-ups: 50/50, freeze the timer, a shield against one Bug and an extra hint.</li>
<li><b>Ranks.</b> After each region the Coder receives the next rank in the ladder: Beginner, Apprentice, Amateur, Skilled, Professional, Expert, Master and Legend.</li>
<li><b>The map.</b> After each region the new map piece joins the others on the map screen, and the Coder walks to the next place, as in version 1.</li>
</ul>
<h3>4.2 The rhythm of a region</h3>
<p>Each region follows the same rhythm: <b>arrival</b> (a short scene shows the place and the danger); <b>stages 1, 2 and 3</b>
(walking through the place and opening question gates, with a beat of story between them); <b>the camp</b> (Mira's stall,
a rest with Nibble and the Girl's message); <b>the general</b> (the meeting, the twist, the fight and the defeat); and
<b>the reward</b> (the map piece, the new rank and a short scene that leads to the next region).</p>""")

    # ------------------------------------------------------------------ 5 prologue
    a(f"""<h2>5. Prologue: Eden Village</h2>
{gallery([(P("keeper"), "The Keeper"), (P("nibble"), "Nibble"), (P("professor_syntax"), "Professor Syntax"), (P("mira"), "Mira")], "30mm")}
<p><b>Place:</b> Eden Village, at dusk. White houses around a fountain, lamps being lit, the great Eden Gate behind.
<b>Purpose:</b> to introduce the story, the guides and the way a gate works. <b>Length:</b> about 40 subtitle lines
and one tutorial gate.</p>
<h3>The scenes</h3>
<ol>
<li><b>Night at the Eden Gate.</b> The screen is dark. The Coder speaks to the player in his speech bubble, using the
briefing of version 1: Eden was sealed by ciphers; the Bugs came and took the girl he loves. He asks the player to help.</li>
<li><b>The Keeper's welcome.</b> The Coder enters the village. The Keeper waits by the fountain and explains the Cipher Wheel,
the nine languages and the Overlord. The player now chooses a language: the Keeper turns a tooth of the Wheel.</li>
<li><b>The lantern.</b> The Keeper lights a small lantern-robot from his own flame and calls it Nibble. Nibble will
show a hint whenever the player asks.</li>
<li><b>The Academy door.</b> Professor Syntax greets the Coder at the door of the Academy, explains that syntax must
be exact and promises a classroom for practice (Practice mode opens here).</li>
<li><b>Mira's stall.</b> Mira shows her stall and gives the Coder his first coins. The shop screen opens for the first
time.</li>
<li><b>The first gate.</b> A small gate at the village edge is sealed by a question. A Byte Spider hangs above it.
Five easy questions teach the rules: the timer, the hint, the Bugs in the cage and the streak. At the end the Keeper
gives the Coder the map with six empty places.</li>
</ol>
<p><b>Mood:</b> warm lamplight and quiet music, with the first note of danger when the Byte Spider appears. The player should feel safe and curious before the adventure becomes difficult.</p>
<h3>A short sample</h3>
{dlg("The Keeper's welcome", [
    ("The Keeper", "Welcome to Eden Village, young Coder. I am the Keeper of the Cipher."),
    ("The Coder", "Keeper, the Overlord has locked the girl I love in a cell on the Firewall. I must reach her."),
    ("The Keeper", "Then listen carefully. Each gate between you and the Firewall is sealed by a question."),
    ("The Coder", "I understand. A correct answer will open each gate."),
    ("The Keeper", "That is so. A wrong answer lets a Byte Spider enter her cell. Five of them will end the quest."),
    ("The Coder", "Then I will answer with care. Please show me the first gate."),
    ("The Keeper", "Follow the path to the garden. My light, Nibble, will go with you."),
], "These are the subtitle lines already shown on the Keeper's design sheet.")}""")

    # ------------------------------------------------------------------ chapters
    def chapter_block(num, title, place, mood, topics, stages, general_name, general_img, general_intro, twist, fight,
                      reward, extra, girl_place):
        out = [f"<h2>{num}. {title}</h2>"]
        out.append(table(["Place", "Teaches", "Mini-boss", "Twist"],
                         [[place, topics, general_name, twist]]))
        out.append(f"<p><b>Mood:</b> {mood}</p>")
        out.append("<h3>The stages</h3>" + table(["Stage", "In the story"], stages))
        out.append(f"<h3>The general: {general_name}</h3>")
        out.append(gallery([(general_img, general_name)], "46mm"))
        out.append(f"<p>{general_intro}</p><p><b>The fight.</b> {fight}</p><p><b>The reward.</b> {reward}</p>")
        out.append("<h3>Other story beats</h3><ul>" + "".join(f"<li>{x}</li>" for x in extra) + "</ul>")
        return "".join(out)

    a(chapter_block(
        "6", "Chapter 1: The Garden Gate", "The Garden Gate of Eden", "Dawn, hedge mazes, dew and the sound of water. The beauty of the place makes the Bugs look out of place.",
        "Variables and data types",
        [["1.1 The Gate of Names", "Every flower gate has a name plate. A lock opens only for the right name, which teaches what a variable is."],
         ["1.2 The Hedge of Shapes", "A hedge maze with doors shaped like numbers, words and true-or-false: the data types."],
         ["1.3 The Fountain of Values", "The fountain pours values into jars. The Coder must say which jar holds which value."]],
        "Typo Moth", P("typo_moth"),
        "The Typo Moth is the keeper of the Garden Gate's own keyhole. He is polite, precise and unkind. He believes that a single letter is enough to ruin a gate, and he proves it every day.",
        "The answers differ by only one letter",
        "Four answers appear that look almost the same, for example <i>total</i>, <i>totals</i>, <i>toatl</i> and <i>total_</i>. The player must read every letter. Each correct answer makes one of the pixels of his wings fall away.",
        "His wings fall apart into pixels, which rebuild themselves into the missing gate. The Coder receives the first map piece, the Garden, and the rank Apprentice.",
        ["The Girl's first message arrives at the camp (Appendix A, message 1).",
         "Mira opens her stall at the camp and shows the power-ups for the first time.",
         "At the end, the Keeper's voice reaches the Coder through Nibble: \"The first of six pieces. Eden is listening.\""],
        "the garden camp"))

    a(chapter_block(
        "7", "Chapter 2: The River of Loops", "The River of Loops", "Midday, a wide river, bridges and a huge waterwheel whose wheel never stops. The music moves in a steady loop.",
        "Conditions and loops",
        [["2.1 The Bridge of Choices", "Each bridge has two paths, and a guardian asks \"if this, then which way?\" (conditions). Rook is met here."],
         ["2.2 The Waterwheel", "The wheel turns once for each question. The Coder learns how many times a loop runs."],
         ["2.3 The Whirlpool", "A whirlpool that spins without end, a loop that has lost its exit condition."]],
        "Loop Worm", P("loop_worm"),
        "The Loop Worm lives in the whirlpool and has been going round for a thousand years. He is tired, dizzy and a little sad, and he says the same words again and again.",
        "The timer restarts once",
        "Questions are about loops that repeat. The first time the timer runs out, it starts again from the beginning, once only, as if the moment had repeated. Players must notice this and use the second chance.",
        "The Coder explains the exit condition of a loop, and the worm uncoils at last. The second map piece, the River, appears, and the Coder becomes an Amateur.",
        ["<b>Rook appears.</b> On the Bridge of Choices the Coder meets Rook, who challenges him to a race across the river: the first sample of Time Attack. Rook wins by a few seconds and leaves proudly.",
         "The Girl's second message arrives (Appendix A, message 2).",
         "Nibble's lantern shows a small ring of light round the whirlpool, hinting that a loop must have an exit."],
        "the river camp"))

    a(chapter_block(
        "8", "Chapter 3: The Library of Functions", "The Library of Functions", "Evening gold under a glass dome. Floating books, ladders without end and the smell of old paper. Quiet, with a sense of being watched.",
        "Functions, strings and collections",
        [["3.1 The Shelf of Functions", "Each shelf is a function that takes a book and returns another. The Coder learns what goes in and what comes out."],
         ["3.2 The Hall of Strings", "Long ribbons of letters hang from the ceiling. The Coder cuts, joins and counts them."],
         ["3.3 The Archive of Collections", "Boxes, lists and drawers hold many items. The Coder must take the right one."]],
        "Scroll Beetle", P("scroll_beetle"),
        "The Scroll Beetle is the Overlord's librarian. He has mixed up the pages of the Great Program of Eden and stacked them in the wrong order on his back, so that nobody can run it.",
        "The lines of a program must be put in order",
        "The questions give the lines of a program in the wrong order. The player puts them in the correct order. In the fight, four numbered code blocks on his back slide around until the order is right.",
        "The blocks fall into place, the Book of Order is restored and the third map piece, the Library, appears. The Coder becomes Skilled.",
        ["<b>Professor Syntax</b> is found among the scattered pages, held in a corner by the Beetle. When the Beetle falls, he opens a classroom for the Coder and promises that Practice mode will remain open.",
         "At the end of the chapter a voice speaks from the dark: the Overlord, for the first time, says only: \"You are learning quickly, little coder. How very inconvenient.\"",
         "The Girl's third message arrives (Appendix A, message 3).",
         "Rook is seen from a distance on a high balcony, reading a book, and he does not speak."],
        "the reading-room camp"))

    a(chapter_block(
        "9", "Chapter 4: The Tower of Objects", "The Tower of Objects", "Late afternoon light on a tall tower built from honeycomb cells. Heavy, orderly and proud. The music is a march.",
        "Classes and inheritance (SQL: joins)",
        [["4.1 The Gate of Classes", "A class is a plan, an object is a house built from the plan. The Coder learns to tell them apart."],
         ["4.2 The Hall of Inheritance", "Portraits of a royal family show that a child receives what its parent has. Rook challenges the Coder here."],
         ["4.3 The Throne of Objects", "Objects talk to each other and share their data. (For SQL, the bridges between towers are joins.)"]],
        "Crown Wasp", P("crown_wasp"),
        "The Crown Wasp is a knight in gold armour who rules the tower and loves rules. He has decreed that no one may ask for help inside his kingdom. His shield shows a light bulb crossed out in red.",
        "No hints are allowed",
        "As soon as the Coder enters the tower, Nibble's lantern goes dark and the hint button is locked. The Crown Wasp speaks only of the decree. The player must answer from knowledge alone.",
        "The Coder answers every question without help, and the crown on the Wasp's helmet cracks. Nibble's light returns, the fourth map piece, the Tower, appears and the Coder becomes Professional.",
        ["<b>The first Duel.</b> In the Hall of Inheritance Rook challenges the Coder to a duel with the same questions. The Coder wins by a narrow margin. Rook says it was luck and leaves in silence. (This is the story seed of Duel mode.)",
         "The story scene of version 1 before the Professional level is used here: the Coder explains that the next levels are harder and that hints will be used wisely.",
         "The Girl's fourth message arrives (Appendix A, message 4)."],
        "the tower camp"))

    a(chapter_block(
        "10", "Chapter 5: The Data Tunnels", "The Data Tunnels", "Night under the city. Dripping pipes, humming servers and green and blue lights in the dark. The music is low and anxious.",
        "Algorithms, errors and data handling (SQL: aggregates)",
        [["5.1 The Sorting Pipes", "Coloured pipes carry items that must be sorted before they reach the end."],
         ["5.2 The Search Cavern", "A huge cave full of drawers. The Coder must find one item quickly: the idea of searching."],
         ["5.3 The Error Chamber", "A room of flashing signs that tell what went wrong: the first lesson in reading errors."]],
        "Leak Slug", P("leak_slug"),
        "The Leak Slug is the keeper of Eden's memory. A crack in the memory module on his back lets pieces of data drip away, so that the whole city is slowly forgetting itself. He does not know how to stop it.",
        "The timer gets shorter with every answer",
        "Each answer takes a little more time from the timer, as if time itself were leaking out. The player must answer faster and faster.",
        "The Coder closes the crack in the memory module, the leak stops and the fifth map piece, the Tunnels, appears. The Coder becomes an Expert.",
        ["<b>Rook is trapped.</b> In the Error Chamber the Coder finds Rook stuck against a wall, his floating screen losing its memory. The Coder helps him by answering questions to patch his program. Rook is shaken: \"Why would you help me? I laughed at you.\"",
         "The Girl's fifth message arrives, with some of its words lost in the leak. When the Slug falls, the full message returns (Appendix A, message 5).",
         "The map now shows the Overlord's Tower for the first time, a dark shape beyond the Fortress."],
        "the tunnel camp"))

    a(chapter_block(
        "11", "Chapter 6: The Bug Fortress", "The Bug Fortress", "A black fortress under a night sky, red alarm lights pulsing on the walls. This is the darkest place in Eden. The music is tense and loud.",
        "Debugging, advanced topics and security basics",
        [["6.1 The Gate of Alarms", "Every alarm is an error message. The Coder learns to read what each one says."],
         ["6.2 The Hall of Traces", "Footprints on the floor show where a program has been; the Coder follows them to find a bug."],
         ["6.3 The Vault of Keys", "Locked boxes hold keys. The Coder learns why secrets must be protected."]],
        "Zero-Day Scorpion", P("zero_day_scorpion"),
        "The Zero-Day Scorpion is the Overlord's most dangerous general. A zero-day is a weakness that nobody knows about, so he strikes where nobody is looking. The screen at the tip of his tail counts down to zero.",
        "A whole program must be repaired before the countdown ends",
        "Instead of single questions, the Coder must repair a whole program. The screen on the tail counts 3, 2, 1 and 0, and the countdown is the time limit of the fight.",
        "The program is repaired with a moment to spare, and the countdown stops at 1. The sixth map piece, the Fortress, appears, the map joins into one picture and the Coder becomes a Master.",
        ["<b>Rook holds the door.</b> The great door of the Fortress closes after a few minutes. Rook stays behind, keeping it open with his own program: \"Go. I will keep it open as long as my program runs.\" He has chosen to help.",
         "The shadow of the Overlord is seen at a high window, watching.",
         "The Girl's sixth message arrives (Appendix A, message 6), and it contains the first letter of the passcode."],
        "the fortress camp"))

    # ------------------------------------------------------------------ 12 finale
    a(f"""<h2>12. Finale: The Overlord's Tower</h2>
{gallery([(P("overlord"), "The Overlord"), (P("coder"), "The Coder"), (P("girl"), "The Girl in the cage")], "50mm")}
<p>The finale keeps the story of version 1 and enlarges it. After the six regions the Coder reaches the Overlord's Tower,
above the Firewall.</p>
<ol>
<li><b>The last stairs.</b> A short climb, with the six map pieces joined in the Coder's hand. Nibble's lantern is the only light.</li>
<li><b>\"We have done it.\"</b> The Coder is happy and sure that the Girl will soon be free. (Version 1 scene, kept.)</li>
<li><b>The voice in the dark.</b> The screen goes black, and the Overlord speaks: \"Do you truly believe this is the end, little coder?\" He appears and introduces himself.</li>
<li><b>The broken program.</b> The Overlord explains that her cell is guarded by a program that he has broken with his own hands. He grants the free hint and says that the clock is not running, because it will not help.</li>
<li><b>The Coder asks the player for help.</b> He is afraid. This is the call to the player to repair the final program.</li>
<li><b>The final challenge.</b> The player clicks a wrong line and chooses its fix. Three wrong fixes are allowed, and the fourth seals the cipher. Rook's message arrives as the free hint: \"Look at the third line first. I have seen this error before.\"</li>
<li><b>The Overlord is defeated.</b> The program prints the passcode, beginning with HOPE. The Coder's power ball strikes the Overlord, who hands over the passcode: \"Very well. The passcode of her cell is HOPE, followed by its number. Take it and leave me in peace.\" (Version 1 scene, kept.)</li>
<li><b>Her cell.</b> The Coder enters the passcode and the cage opens. The Bugs scatter into the dark, and the Coder and the Girl embrace.</li>
</ol>
{box("The last cipher", "In version 1 the passcode was a short word followed by a number, such as HOPE-5040, produced by the repaired program. Version 2 keeps this. The word HOPE is the Keeper's signature, and the number is the result of the final program in the language the player chose.")}""")

    # ------------------------------------------------------------------ 13 endings
    a(f"""<h2>13. The Endings</h2>
<h3>13.1 Victory</h3>
<p>The Coder and the Girl leave the Tower and walk down to the village. The Keeper meets them at the fountain: the
Cipher Wheel turns once more, the gates of Eden open one after another and the gardens begin to bloom. Mira, Professor
Syntax and Nibble gather round, and Rook arrives last and offers the Coder his hand: \"I was wrong about many things.
Thank you for not leaving me behind.\" The credits roll over the restored map. The rank Legend is awarded.</p>
<h3>13.2 Three epilogues <span class="tag">Proposal</span></h3>
<p>The victory has three versions of the closing picture, depending on how well the player kept the Girl safe. They give
the player a reason to play again.</p>
{table(["Epilogue", "Condition", "What changes"],
       [["Eden Saved", "The final program was repaired", "The standard victory above"],
        ["Eden Restored", "At the end, no more than two Bugs were in the cage", "The gardens bloom, and the village holds a festival for the Coder"],
        ["Eden Reborn", "No Bug was in the cage when the program was repaired, and no wrong fix was made", "The Keeper gives the Coder the golden tooth of the Cipher Wheel; a hidden costume is unlocked"]])}
<h3>13.3 Defeat</h3>
<p>The two defeat endings of version 1 are kept: <b>The cipher is sealed</b> after the fourth wrong fix, and <b>Her cell is
full</b> when five Bugs are inside. The Coder cries, and the Overlord says that she can never be saved now. Version 2 adds
one quiet scene afterwards: Nibble's lantern flickers and the voice of the Keeper says, \"Do not lose hope. The Wheel turns
again. Let us begin once more.\" The player may try again.</p>""")

    # ------------------------------------------------------------------ 14 modes
    a(f"""<h2>14. The Story Through the Game Modes</h2>
<p>Every mode has a place and a reason in the world of Eden, so the game feels like one story and not a list of menus.</p>
{table(["Mode", "Where it happens in the story", "Who hosts it"],
       [["Story", "The whole adventure, from the Prologue to the Finale", "The Keeper"],
        ["Practice", "The Academy classroom in Eden Village: no Bugs, and an explanation after every answer", "Professor Syntax"],
        ["Time Attack", "The training races on the bridges of the River of Loops", "Rook, as the pacemaker"],
        ["Survival", "The endless tunnels beneath Eden: the Bugs never stop, and the game ends at five Bugs", "Nibble, with the lantern"],
        ["Boss Rush", "The Hall of Generals, opened when the Overlord has been defeated: all six generals in a row", "The Keeper"],
        ["Code Fixer", "The Repair Workshop: broken programs on a bench, and the player finds and fixes the wrong line", "Mira, with her tools"],
        ["Daily Challenge", "The Daily Gate, a gate in the village that opens a new question set every morning", "The Keeper"],
        ["Duel", "Rook's arena: two players answer the same questions and compare score and time", "Rook"],
        ["Class Mode", "The Academy's great hall: a teacher creates a class code and the students join", "Professor Syntax"]])}""")

    # ------------------------------------------------------------------ 15 rules
    a(f"""<h2>15. Telling the Story: Rules and Style</h2>
<ul>
<li><b>Formal English.</b> Every line that the player reads is formal English: full sentences, no slang, no drawn-out spellings. Characters still have personalities: the Byte Spiders are menacing, the Coder is warm, Rook is proud.</li>
<li><b>Subtitles.</b> Conversation between two characters uses Style A, the cinematic bar: the name tag stands on the speaker's side, the portrait of the speaker is bright and the other is dimmed, the text appears letter by letter, a click or the Space key finishes the line, and the player may turn on auto-play. The player can change the text size in Settings.</li>
<li><b>Short scenes.</b> A scene lasts at most about one minute and can always be skipped after the first time.</li>
<li><b>No story without play.</b> A scene never blocks the game for long; most of the story is told between gates.</li>
<li><b>Fair danger.</b> The Bugs and the Overlord frighten the Coder, not the player. Nothing in the story is gruesome.</li>
<li><b>The eye rule.</b> One red eye for the Byte Spider and common Bugs, two for the generals, three for the Overlord. It must be kept in every picture, model and cutscene.</li>
<li><b>Palette.</b> Heroes and guides use navy, gold, cream and a little red. The Bugs use violet with gold circuit lines and red eyes.</li>
</ul>
<h3>The size of the script (estimates)</h3>
{table(["Part", "Scenes", "Subtitle lines (about)"],
       [["Prologue", "6", "58"],
        ["Six regions, each with an arrival, a meeting with the general, his defeat, a story beat and a camp", "30 (5 each)", "296 (about 50 each)"],
        ["Finale and the epilogue", "8", "81"],
        ["The Girl's messages and the map lines", "-", "about 40"],
        ["Total", "44", "about 475"]])}""")

    # ------------------------------------------------------------------ 16 open
    a(f"""<h2>16. Choices Still Open</h2>
<p>These parts of the story are proposals. Each needs a decision before the script is written.</p>
<ol>
<li><b>The First Bug <span class="tag">Proposal</span>.</b> A twist for the finale: after the Overlord is beaten, the Keeper admits that the first error in Eden's foundation was his own. The Overlord is the first Bug, born from that small mistake, and all he has ever wanted is to be repaired. The Coder repairs the last line of the Overlord's own program instead of destroying him, and the Overlord becomes a quiet guard of the gates. This fits the theme that a Bug is only a mistake that nobody has understood. If it is rejected, the victory above stands.</li>
<li><b>The First Coder <span class="tag">Proposal</span>.</b> A faded figure that appears in the last two regions and gives a hint that is not a hint, supporting the twist above.</li>
<li><b>The Girl's larger part <span class="tag">Proposal</span>.</b> The six messages (Appendix A) are the minimum. She could also appear as a voice during each general's fight, for one line.</li>
<li><b>Nine Language Guardians <span class="tag">Proposal</span>.</b> One small mascot for each programming language on the language screen of the Prologue, each greeting the player when its language is chosen. This is the largest optional piece of art.</li>
<li><b>Costumes <span class="tag">Proposal</span>.</b> Six costumes for the Coder in Mira's shop: Explorer, Hoodie Hacker, Knight, Wizard, Astronaut and Golden Cipher.</li>
<li><b>Thai text.</b> Whether the interface should also be available in Thai. The current rule says that every line is formal English.</li>
<li><b>Name overlap.</b> The Glitch Beetle and the chosen Glitch Moth share the word "Glitch". The name may be kept (one pixel family) or changed to "Patrol Beetle".</li>
<li><b>Final map names.</b> The region and stage names in this document are working titles.</li>
</ol>""")

    # ------------------------------------------------------------------ appendix A
    a(f"""<h2>Appendix A: The Girl's Messages</h2>
<p>After each region, the lock of the Cipher Cage lights up on the camp screen and the Girl sends a short message. The
messages are read with the subtitles and are shown over the picture of her cage.</p>
{gallery([(P("girl"), "The Girl of Eden")], "44mm")}
{msg(1, "after the Garden Gate", "Coder, if you read this, the lock of my cage still hears you. The garden outside my window has begun to move again. Please be careful with every word.")}
{msg(2, "after the River of Loops", "I can hear water now, and the sound is steady. Whatever happens, do not let the same mistake carry you round twice. I believe in you.")}
{msg(3, "after the Library of Functions", "The Bugs speak of a library that keeps all the memories of Eden. If you find a book that mentions my name, please read it for me.")}
{msg(4, "after the Tower of Objects", "It is very quiet today. A guard told me that no help may reach you in the tower. I think he was frightened. Perhaps even a guard can be kind.")}
{msg(5, "after the Data Tunnels", "My cage is growing dim, and some of the words are lost. I am still here. Please do not stop. (When the Leak Slug falls, the missing words return: I am still here, and I am not afraid.)")}
{msg(6, "after the Bug Fortress", "I can see the lights of the fortress from my window. They are red, but I do not fear them. The passcode begins with a word I have always loved. You will know it when you see it.")}
{msg("Last", "the reunion", "You came for me! Thank you, thank you so much.")}""")

    # ------------------------------------------------------------------ appendix B
    a(f"""<h2>Appendix B: Dialogue Samples</h2>
<p>Four scenes written in the voice of each character. They show how the subtitles will look and read. The scenes of
the Keeper's welcome and of the finale follow the lines of version 1.</p>
{dlg("The Typo Moth's welcome (Chapter 1)", [
    ("The Typo Moth", "Welcome to the Garden Gate, little coder. Here, a single letter decides everything."),
    ("The Coder", "I have read every word of the questions twice. I am ready."),
    ("The Typo Moth", "Then read this: the answers before you are almost the same. Almost."),
    ("The Coder", "I understand. Then I shall read each answer letter by letter."),
    ("The Typo Moth", "How very careful. We shall see whether it is enough."),
    ("(He opens his wings; the pixels begin to fall.)", ""),
    ("The Typo Moth", "My wings... Every letter was correct. I could not hide the mistake."),
    ("The Coder", "The gate must open now, please. She is waiting for me."),
])}
{dlg("The first meeting with Rook (Chapter 2, the Bridge of Choices)", [
    ("Rook", "So you are the Coder of whom the Keeper speaks. I expected someone faster."),
    ("The Coder", "I am only trying to reach my friend before it is too late. Who are you?"),
    ("Rook", "My name is Rook. I have never lost a duel in the Academy. I shall reach the Overlord first, and Eden will remember my name."),
    ("The Coder", "Eden needs all of us, not only one name."),
    ("Rook", "That is a kind thought. It will not help you cross the bridge. Let us see who arrives first."),
    ("(They race across the bridge. Rook arrives a few seconds earlier.)", ""),
    ("Rook", "Remember this, Coder. Speed is a gift, and you do not have it."),
    ("The Coder", "Perhaps not. But I shall arrive in the end."),
])}
{dlg("Rook in the Error Chamber (Chapter 5)", [
    ("Rook", "Do not come closer. My screen is losing its memory."),
    ("The Coder", "Then I shall help you. Please hold on."),
    ("Rook", "Why would you help me? I laughed at you on the bridge."),
    ("The Coder", "You are also a coder of Eden. That is enough."),
    ("(The Coder answers the questions; Rook's screen grows steady.)", ""),
    ("Rook", "My program is whole again. I owe you a debt, and I do not like debts."),
    ("The Coder", "Then walk with us, and the debt will be settled."),
])}
{dlg("The Fortress door (Chapter 6)", [
    ("Rook", "Go. I shall keep the door open as long as my program runs."),
    ("The Coder", "Rook, the door is heavy. It will close on you."),
    ("Rook", "Then you must be quick. Defeat the Overlord, Coder. That is the only duel that matters now."),
    ("Nibble", "The time is short. Please follow the red lights."),
])}
{dlg("The Overlord appears (Finale, version 1 lines)", [
    ("The Overlord", "Do you truly believe this is the end, little coder?"),
    ("The Overlord", "Allow me to introduce myself. I am the Overlord, master of every Bug in Eden."),
    ("The Coder", "The Overlord? But I answered every question. Why is she still locked in her cell?"),
    ("The Overlord", "Because I wrote the program that guards her cell, and I have broken it with my own hands. You will never repair it."),
    ("The Coder", "Please, let her go. She has done nothing to you."),
    ("The Overlord", "Then prove your worth, little coder. Repair my program, if you are able."),
])}
{dlg("The reunion (Finale)", [
    ("The Coder", "I have found her. Please wait a moment; I will enter the passcode."),
    ("The Coder", "The passcode begins with HOPE."),
    ("The Girl of Eden", "You came for me! Thank you, thank you so much."),
    ("The Coder", "I promised that I would bring you home. Eden is free at last."),
    ("The Keeper", "The Cipher Wheel turns once more. Eden is free because a student chose to understand, and did not give up."),
])}""")

    # ------------------------------------------------------------------ appendix C scene list
    scenes = [
        ("P1", "Night at the Eden Gate", "The Coder", "Eden Gate", "Opening narration", 6),
        ("P2", "The Keeper's welcome", "Keeper, Coder", "The fountain", "The quest, the Wheel, language choice", 16),
        ("P3", "The lantern", "Keeper, Nibble, Coder", "The Keeper's house", "Nibble is lit; hints explained", 8),
        ("P4", "The Academy door", "Professor Syntax, Coder", "The Academy", "Practice mode opens", 8),
        ("P5", "Mira's stall", "Mira, Coder", "The market", "The shop opens", 8),
        ("P6", "The first gate", "Keeper, Nibble, Byte Spider", "Village edge", "Tutorial gate; the empty map", 12),
    ]
    chapters = [
        ("1", "Garden Gate", "Typo Moth", "Mira shows the power-ups"),
        ("2", "River of Loops", "Loop Worm", "Rook's race"),
        ("3", "Library of Functions", "Scroll Beetle", "Professor Syntax is found"),
        ("4", "Tower of Objects", "Crown Wasp", "The first Duel"),
        ("5", "Data Tunnels", "Leak Slug", "Rook is rescued"),
        ("6", "Bug Fortress", "Zero-Day Scorpion", "Rook holds the door"),
    ]
    for n, place, boss, special in chapters:
        scenes += [
            (f"C{n}a", f"Arrival at the {place}", "Coder, Nibble", place, "Show the place and the danger", 8),
            (f"C{n}b", f"{boss} appears", f"{boss}, Coder", place, "Meet the general and learn his rule", 10),
            (f"C{n}c", f"{boss} is defeated", f"{boss}, Coder", place, "Map piece and a new rank", 10),
            (f"C{n}d", special, "Rook, Coder, others", place, "A story beat of the chapter", 12 if n != "1" else 8),
            (f"C{n}e", "The camp and the Girl's message", "Mira, Nibble, the Girl", place, "Shop, rest and message", 10),
        ]
    scenes += [
        ("F1", "The last stairs", "Coder, Nibble", "Overlord's Tower", "The joined map", 6),
        ("F2", "\"We have done it\"", "Coder", "Overlord's Tower", "Version 1 scene", 3),
        ("F3", "The voice in the dark", "Overlord, Coder", "Overlord's Tower", "The Overlord appears", 12),
        ("F4", "The broken program", "Overlord, Coder", "Overlord's Tower", "The final challenge rules", 8),
        ("F5", "The final challenge", "Rook (hint)", "Overlord's Tower", "The player repairs the program", 6),
        ("F6", "The Overlord is defeated", "Coder, Overlord", "Overlord's Tower", "The power ball; the passcode", 12),
        ("F7", "Her cell", "Coder, the Girl", "The Firewall", "The rescue and the reunion", 10),
        ("F8", "Eden is free", "Keeper, Mira, Professor, Rook, Nibble", "Eden Village", "The epilogue and credits", 24),
    ]
    rows = [[sid, title, who, where, purpose, str(n)] for sid, title, who, where, purpose, n in scenes]
    total = sum(n for *_, n in scenes)
    a(f"""<h2>Appendix C: Scene List</h2>
<p>All the scenes of the story in order, with a first estimate of the number of subtitle lines. The final script will
change these numbers. Estimated total: about {total} lines in {len(scenes)} scenes (the Girl's messages and the map lines
come in addition).</p>
{table(["ID", "Scene", "Characters", "Place", "Purpose", "Lines"], rows, "scenes")}""")

    return "\n".join(s)


CSS = """
  @page { size: A4; margin: 18mm 17mm 20mm 17mm; @bottom-center { content: counter(page); font-size: 9pt; color: #6b6f86; } }
  @page :first { @bottom-center { content: ""; } }
  body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #1b1f33; line-height: 1.5; font-style: normal; }
  .bg { position: fixed; top: 50%; left: 50%; width: 120mm; height: 120mm; margin: -60mm 0 0 -60mm; opacity: 0.05;
        background: url('LOGO') center / contain no-repeat; z-index: -1; }
  b, strong, th, h1, h2, h3 { font-weight: normal; }
  .game { font-weight: bold; }
  .cover { text-align: center; padding-top: 38mm; page-break-after: always; }
  .cover-logo { width: 52mm; }
  .title { font-size: 28pt; color: #14182b; margin: 12mm 0 3mm; border: none; }
  .subtitle { font-size: 17pt; color: #2e3763; margin: 0 0 8mm; }
  .meta { font-size: 11pt; margin: 0 0 6mm; text-align: center; }
  h2 { color: #14182b; font-size: 16pt; margin: 0 0 6pt; border-bottom: 1.5px solid #c9a24b; padding-bottom: 3pt;
       page-break-after: avoid; page-break-before: always; }
  h2:first-of-type { page-break-before: auto; }
  h3 { color: #2e3763; font-size: 11.5pt; margin: 11pt 0 3pt; page-break-after: avoid; }
  p { margin: 3pt 0 5pt; text-align: justify; }
  .note { font-size: 9.5pt; color: #4a4e66; }
  .tag { background: #c9a24b; color: #14182b; font-size: 8pt; padding: 1pt 5pt; border-radius: 3pt; }
  table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 9.3pt; page-break-inside: auto; }
  tr { page-break-inside: avoid; }
  th { background: #14182b; color: #e8e2cf; text-align: left; padding: 4pt 6pt; }
  td { border-bottom: 1px solid #ddd6c2; padding: 4pt 6pt; vertical-align: top; }
  tr:nth-child(even) td { background: #faf7ee; }
  table.scenes { font-size: 8.4pt; }
  ul, ol { margin: 3pt 0 6pt; padding-left: 20pt; }
  li { margin: 2pt 0; }
  ol.toc { columns: 2; column-gap: 12mm; font-size: 11pt; line-height: 1.8; }
  .gallery { display: flex; justify-content: space-around; align-items: flex-end; background: #14182b; border-radius: 6pt;
             padding: 8pt 6pt 4pt; margin: 6pt 0; page-break-inside: avoid; }
  figure { margin: 0 4pt; text-align: center; }
  figure img { display: block; margin: 0 auto; max-width: 100%; border-radius: 4pt; }
  figcaption { color: #e8e2cf; font-size: 8.5pt; margin-top: 3pt; }
  .box { border-left: 4pt solid #c9a24b; background: #faf7ee; padding: 5pt 9pt; margin: 8pt 0; page-break-inside: avoid; }
  .box p { margin: 2pt 0; }
  .scene { background: #14182b; color: #e8e2cf; border-radius: 6pt; padding: 7pt 10pt 8pt; margin: 8pt 0; page-break-inside: avoid; }
  .scene-title { color: #c9a24b; font-size: 9.5pt; letter-spacing: 0.5pt; margin-bottom: 4pt; }
  .scene p { margin: 2pt 0; text-align: left; font-size: 9.6pt; }
  .who { color: #c9a24b; margin-right: 3pt; }
  .who::after { content: ":"; }
  .stage { color: #9fa4c0; }
  .scene .note { color: #9fa4c0; font-size: 8.5pt; margin-top: 4pt; }
  .msg { border: 1.5px solid #c9a24b; border-radius: 6pt; padding: 6pt 10pt; margin: 7pt 0; background: #fffdf5; page-break-inside: avoid; }
  .msg-head { color: #2e3763; font-size: 9pt; margin-bottom: 2pt; }
  .msg p { margin: 2pt 0; }
"""


def main():
    from_logo = uri_file(LOGO)
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The Last Cipher of Eden - Version 2: The Story</title>'
            f"<style>{CSS.replace('LOGO', from_logo)}</style></head><body><div class=\"bg\"></div>{body()}</body></html>")
    edge = next((p for p in EDGE if os.path.exists(p)), None)
    if not edge:
        raise SystemExit("Microsoft Edge was not found.")
    work = tempfile.mkdtemp(prefix="eden_story_")
    try:
        page_path = os.path.join(work, "story.html")
        open(page_path, "w", encoding="utf-8").write(page)
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={os.path.join(work, 'profile')}", f"--print-to-pdf={PDF}",
                        "file:///" + page_path.replace("\\", "/")], capture_output=True, timeout=240)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"written {os.path.basename(PDF)} ({os.path.getsize(PDF) // 1024} KB)")


if __name__ == "__main__":
    main()
