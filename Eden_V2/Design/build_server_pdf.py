"""
Builds Eden_V2_Server_Design.pdf: the design of the server (API) of version 2 of The Last Cipher of Eden.
Same page style as the story, the design document and the database design (HTML printed to PDF by Microsoft Edge).

Run from anywhere:
    python build_server_pdf.py
The contract that this document explains is ../Server/openapi.yaml; the database is in ../Database.
"""
import os
import shutil
import subprocess
import tempfile

import build_story_pdf as st

HERE = st.HERE
PDF = os.path.join(HERE, "Eden_V2_Server_Design.pdf")
GAME = st.GAME
table = st.table
box = st.box


def code(text):
    return f"<pre>{st.esc(text.strip(chr(10)))}</pre>"


def svg_architecture():
    def rect(x, y, w, h, fill, stroke, lines, tcolor="#14182b", size=11):
        t = "".join(f'<text x="{x + w / 2}" y="{y + 20 + i * 15}" text-anchor="middle" font-size="{size if i else size + 1}" '
                    f'font-weight="{700 if i == 0 else 400}" fill="{tcolor}">{l}</text>' for i, l in enumerate(lines))
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>{t}'

    def arrow(x1, y1, x2, y2, label="", dy=-6):
        lab = (f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 + dy}" text-anchor="middle" font-size="9.5" fill="#2e3763">{label}</text>'
               if label else "")
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#2e3763" stroke-width="1.6" marker-end="url(#a)"/>{lab}')

    return f"""<svg viewBox="0 0 700 330" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2e3763"/></marker></defs>
{rect(10, 20, 175, 110, "#e8e2cf", "#c9a24b", ["Unity game (Windows)", "Core rules (shared)", "SQLite + outbox", "HTTP client, retry"])}
{rect(262, 20, 190, 190, "#14182b", "#c9a24b", ["Eden.Server.Api", "Endpoints, player key, limits,", "error shape, logs"], "#e8e2cf")}
{rect(277, 100, 160, 44, "#2e3763", "#c9a24b", ["Domain services", "RunVerifier, Boards, ..."], "#e8e2cf", 10)}
{rect(277, 152, 160, 44, "#2e3763", "#c9a24b", ["Eden.Core (the same files", "as the game)"], "#e8e2cf", 10)}
{rect(530, 20, 160, 100, "#e8e2cf", "#2e3763", ["PostgreSQL", "27 tables + migration 002", "Render database"])}
{rect(530, 150, 160, 60, "#faf7ee", "#2e3763", ["In-memory cache", "questions, boards (30 s)"])}
{arrow(185, 75, 262, 75, "HTTPS / JSON")}
{arrow(452, 75, 530, 75, "SQL")}
{arrow(452, 180, 530, 180, "")}
<rect x="10" y="245" width="680" height="70" rx="7" fill="#faf7ee" stroke="#c9a24b" stroke-dasharray="5 4"/>
<text x="24" y="266" font-size="11" font-weight="700" fill="#14182b">Render</text>
<text x="24" y="284" font-size="10" fill="#2e3763">Web service (a Docker image of Eden.Server.Api) and PostgreSQL database; HTTPS is provided by Render.</text>
<text x="24" y="300" font-size="10" fill="#2e3763">The game never connects to the database. Only the server holds the database address.</text>
</svg>"""


def svg_pipeline():
    steps = ["1 Key and\nversion", "2 Known\nrun?", "3 Shape\nchecks", "4 Content\nchecks", "5 Timeline\nchecks", "6 Replay\nthe rules", "7 Rewards\nand caps", "8 One\ntransaction"]
    out = ['<svg viewBox="0 0 700 120" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">'
           '<defs><marker id="b" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#2e3763"/></marker></defs>']
    w, gap = 74, 14
    for i, s in enumerate(steps):
        x = 6 + i * (w + gap)
        fill = "#14182b" if i in (5, 7) else "#e8e2cf"
        col = "#e8e2cf" if i in (5, 7) else "#14182b"
        l1, l2 = s.split("\n")
        out.append(f'<rect x="{x}" y="22" width="{w}" height="46" rx="6" fill="{fill}" stroke="#c9a24b" stroke-width="1.4"/>'
                   f'<text x="{x + w / 2}" y="42" text-anchor="middle" font-size="9.5" font-weight="700" fill="{col}">{l1}</text>'
                   f'<text x="{x + w / 2}" y="56" text-anchor="middle" font-size="9.5" fill="{col}">{l2}</text>')
        if i < len(steps) - 1:
            out.append(f'<line x1="{x + w}" y1="45" x2="{x + w + gap - 1}" y2="45" stroke="#2e3763" stroke-width="1.5" marker-end="url(#b)"/>')
    out.append('<text x="350" y="96" text-anchor="middle" font-size="10" fill="#d1495b">A failure in steps 4 to 6 stores the run as rejected with a reason (steps 1 and 3: an error, nothing stored); nothing is paid.</text>')
    out.append('<text x="350" y="112" text-anchor="middle" font-size="10" fill="#2e3763">Step 8 writes the run, the answers, the statistics, the board, XP, coins and achievements together, or nothing at all.</text></svg>')
    return "".join(out)


def body():
    s = []
    a = s.append
    a(f"""<section class="cover">
<img class="cover-logo" src="{st.uri_file(st.LOGO)}">
<h1 class="title">{GAME}</h1>
<p class="subtitle">Version 2: Server Design</p>
<p class="meta">First draft for review</p>
<p class="meta">DTI413 Innovation Project<br>Digital Technology Innovation, Faculty of Science and Technology<br>
Kasem Bundit University</p>
<p class="meta">Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant</p>
<p class="meta">18 December 2026</p>
</section>""")

    a("""<h2>Contents</h2>
<ol class="toc">
<li>Purpose and Principles</li>
<li>Architecture</li>
<li>Conventions of the API</li>
<li>Errors</li>
<li>Players, the Player Key and the Optional Account</li>
<li>The Calls</li>
<li>Examples</li>
<li>How a Run Is Checked</li>
<li>Scores, XP and Coins</li>
<li>Sync With the Game</li>
<li>Boards, Daily Challenge, Shop and Achievements</li>
<li>Friends, Duels and Classes</li>
<li>Administration</li>
<li>Changes to the Database</li>
<li>Security and Privacy</li>
<li>Hosting on Render</li>
<li>Code Layout</li>
<li>Testing</li>
<li>Order of Work</li>
<li>Decisions and Open Decisions</li>
<li>Changes to Appendix B of the Game Design Document</li>
</ol>
<p class="note">This document explains <i>Eden_V2/Server/openapi.yaml</i>, the exact list of calls, their bodies and their answers (52 calls on 44 paths; the file
was checked with an OpenAPI validator). The database is described in <i>Eden_V2_Database_Design.pdf</i>. Numbers for scores, prices and limits are the first values of the
Game Design Document; where this document adds a rule, it is marked <span class="tag">Proposal</span>. Steps S1 to S7 of the code (section 19) are written and tested. The server is not deployed yet.</p>""")

    a(f"""<h2 class="first">1. Purpose and Principles</h2>
<p>The server is the only part of version 2 that the players do not run themselves. It has four jobs: <b>know which player is calling</b> (the player key, and an optional account), <b>remember</b>
(runs, saves, purchases), <b>judge</b> (is a result true, who is first in a board) and <b>connect</b> (friends, Duels, classes). It does not serve the
questions during play: they are inside the game, so every mode that does not need other people works offline.</p>
<h3>Principles</h3>
<ol>
<li><b>The game is not trusted.</b> A player owns the computer, so the game can be changed. The server never accepts a score, a correct flag, a coin count or an XP number from the game. It receives only <i>what the player did</i> (the answers and the times) and calculates everything else.</li>
<li><b>Repeating a call is safe.</b> The game makes the id of every run and every purchase. Sending the same one twice gives the same answer and changes nothing.</li>
<li><b>One call, one meaning, one error shape.</b> Every error has a stable code. The game turns the code into a formal English message; the server never sends text for players.</li>
<li><b>Few round trips.</b> A free server wakes slowly, so the game sends its outbox in one batch call (<i>/sync</i>).</li>
<li><b>No background jobs.</b> A server on a free plan sleeps. Everything that could be a timer (a Duel that expires, the Daily Challenge of a new day, the week of a board) is done <i>when it is first needed</i>.</li>
<li><b>The database is the second guard.</b> The server checks, and the database checks again with its CHECK, UNIQUE and FOREIGN KEY rules.</li>
</ol>
<h3>What the server does not do</h3>
<ul>
<li>It does not send the question files at play time (only a new release, on request).</li>
<li>It has no real-time connection (no WebSocket). A Duel is a challenge with 48 hours to answer.</li>
<li>It does not ask anybody to sign up: the game introduces itself by itself. An account (a username and a password) is <b>optional</b> (section 5). It sends and stores no e-mail, so a lost password is reset by an administrator (section 13).</li>
<li>It has no payments of any kind.</li>
</ul>""")

    a(f"""<h2>2. Architecture</h2>
<figure class="erd">{svg_architecture()}<figcaption>Picture 1: the parts of version 2 and where the server sits</figcaption></figure>
{table(["Part", "Choice", "Why"],
       [["Language and framework", "C# with ASP.NET Core, minimal API endpoints (the current long-term-support version of .NET when the work starts)", "Decided in the Game Design Document, section 13.2: the scoring code can be the same C# files as in the game"],
        ["Database access", "Npgsql with Dapper, plain SQL with parameters", "The queries are already written and tested in <i>queries.sql</i>; no layer hides them"],
        ["Identity", "A secret player key (256 random bits) made by the game; the server stores only its SHA-256 hash. A profile may have up to 5 keys (one for each computer)", "Section 5. No sign-up is needed, so nothing for a player to forget or to type"],
        ["Optional account", "A username and a password, added later by the player. There are no tokens: the key is the session", "Section 5.3"],
        ["Password hash", "Argon2id (a library such as Konscious.Security.Cryptography), only for players who add an account", "Recommended by OWASP; see section 15"],
        ["Rate limits", "The rate limiter that is built into ASP.NET Core", "One server instance, so a counter in memory is enough"],
        ["Cache", "In memory: the question bank (about 2,200 questions) and the boards (30 seconds)", "Checking a run then needs no question queries"],
        ["Logs", "Structured logs to the console (Render keeps them); a request id in every line", "No player keys or full request bodies are ever logged"],
        ["Hosting", "Render: a Docker web service and a PostgreSQL database", "Decided on 18 December 2026"]])}
<h3>2.1 One shared set of rules</h3>
<p>The files that hold the rules (Bug cage, streak, timer, scoring, final challenge) are plain C# with no Unity code. They live in one folder, <i>Eden.Core</i>.
The Unity project reads them through an assembly definition and the server project includes the same files. There is <b>one copy</b>, so the game and the server cannot
disagree about how a score is calculated. Both run the same test fixtures (section 18).</p>""")

    a(f"""<h2>3. Conventions of the API</h2>
{table(["Topic", "Rule"],
       [["Address", "<i>https://&lt;service&gt;.onrender.com/api/v1/...</i>. The number 1 changes only if a call must break the game of an earlier version."],
        ["Format", "JSON, UTF-8, names in camelCase. Times are ISO 8601 with the Bangkok offset (<i>2026-12-18T16:30:00+07:00</i>). Dates without a time are Bangkok dates (<i>2026-12-18</i>)."],
        ["Ids", "Things that players make (runs, Duels, classes, purchases) have a uuid. Fixed things are named by a code (<i>python</i>, <i>time_attack</i>, <i>shield</i>), never by a number that could change."],
        ["Questions", "A question is named by its number in the question file of its language (<i>questionId</i>, the <i>source_id</i> of the database). The game never needs the server's own id."],
        ["Headers", "<i>Authorization: Bearer &lt;player key&gt;</i> and <i>X-Client-Version: 2.0.0</i> on every call; <i>X-Request-Id</i> is made by the server and returned."],
        ["Old game", "A version below the minimum (shown by <i>/status</i>) gets status 426 and the code <i>client_too_old</i>. The game then asks the player to update and keeps playing offline."],
        ["Idempotent calls", "<i>POST /runs</i>, <i>POST /shop/purchases</i> and <i>PUT /me/saves</i> can be sent again with no harm. The first answer is 201, a repeat is 200 with the same body."],
        ["Pages", "Lists use a cursor: <i>nextCursor</i> is returned when there is more; the game sends it back as <i>cursor</i>. A board always returns the top 50."],
        ["Size", "A request body is at most 256 KB (a run of 400 answers is about 60 KB). A bigger one gets 413."],
        ["Time zone", "<b>Bangkok time (Asia/Bangkok, UTC+7, no daylight saving) everywhere.</b> The Daily Challenge changes at 00:00 in Bangkok, \"today\" and \"this week\" (Monday to Sunday) start then, and every time that the server writes carries <i>+07:00</i>. The server also accepts a time with another offset and converts it. The database keeps an exact moment (<i>timestamptz</i>) and has three functions, <i>bangkok_today()</i>, <i>bangkok_day_start(date)</i> and <i>bangkok_week_start()</i>; the connection of the server uses <i>Timezone=Asia/Bangkok</i>."],
        ["Time", "The server uses its own clock for every rule. The clock of the game is used only to order events and is checked against the server's (section 8)."],
        ["Languages", "<i>python, java, csharp, javascript, typescript, cpp, rust, sql, php</i>. A language that is not yet released (wave 2 or 3) gets 422 <i>language_not_released</i> in online calls."],
        ["Order of the unlock", "The server knows which modes a player has unlocked from the verified Story runs. A setting of the server (<i>UnlockAll</i>) opens everything for the demonstration (section 16)."]])}""")

    a(f"""<h2>4. Errors</h2>
<p>Every error has the same body, in the style of RFC 9457 (problem details):</p>
{code('''
{
  "status": 422,
  "code": "validation_failed",
  "title": "The request was refused.",
  "fields": { "name": "Use 3 to 20 letters, digits or underscores." },
  "retryAfterSeconds": null
}''')}
<p>The <i>code</i> never changes. The <i>title</i> and <i>detail</i> are for the team and the logs; the game shows its own formal English text for each code.</p>
{table(["Status", "Code", "Meaning"],
       [["401", "unknown_key", "The server does not know this player key (a new server, or a database that was reset). The game calls <i>POST /me</i> once with the same key, then repeats the call"],
        ["401", "invalid_credentials", "Wrong username or password when logging in (the same answer for an unknown name, so names cannot be probed)"],
        ["403", "player_banned", "The player is banned: the server refuses the key"],
        ["409", "username_taken", "The username is in use (in any case: Rook and rook are the same)"],
        ["409", "already_has_account / no_account", "<i>POST /me/account</i> on a profile that has an account; or log out, change password or reset on a profile that has none"],
        ["409", "local_progress_exists", "At login: the fresh profile of this computer has runs. The game asks the player, then repeats with <i>replaceLocal</i>"],
        ["403", "forbidden", "The call needs a role (teacher or administrator) or concerns somebody else's data"],
        ["404", "not_found", "Unknown friend code, class, Duel or run. A thing that belongs to somebody else is also 404, so its existence is not shown"],
        ["409", "run_id_taken", "A run with this id exists for another player"],
        ["409", "already_friends / request_exists", "Friends"],
        ["409", "player_blocked, friend_limit, own_class, duel_finished, cannot_ban_admin", "A request to a player that the sender has blocked; 200 friends; the teacher of a class who joins it as a student; declining a Duel that is finished; banning an administrator"],
        ["403", "mode_locked, not_friends", "A Duel before chapter 4 is finished; a Duel against a player who is not a friend"],
        ["410", "class_closed", "The class is closed or past its deadline"],
        ["413", "payload_too_large", "More than 256 KB"],
        ["422", "validation_failed", "A field is missing or wrong (the body names each field). Never retried"],
        ["422", "teacher_code_invalid", "The teacher code is unknown, used or ended"],
        ["422", "name_not_allowed", "The name has a word from the list of refused words (the format is checked by <i>validation_failed</i>)"],
        ["422", "language_not_released, insufficient_coins, carry_limit, already_owned, not_for_sale, not_owned", "Rules of the shop (<i>not_owned</i>: wearing a costume that the player does not own) and of the languages"],
        ["422", "not_enough_questions", "The bank does not have enough questions for a Duel of this band or for a class with these chapters and this number of questions"],
        ["426", "client_too_old", "The game must be updated"],
        ["429", "rate_limited", "Too many calls; <i>retryAfterSeconds</i> and the header <i>Retry-After</i> say when to try again"],
        ["503", "unavailable", "The database or the server is not ready (also while the server wakes up). The game waits and tries again"]])}
<p>A <b>rejected run is not an error</b>. The call worked: the run is stored with the answer <i>status: rejected</i> and a reason (section 8). Only a body that cannot be understood is 422 and is not stored.</p>""")

    a(f"""<h2>5. Players, the Player Key and the Optional Account</h2>
<p><b>Nobody has to open an account to play.</b> The game starts and can be played at once: there is no sign-up screen, no password to choose and no e-mail to give. What identifies a player to the server is a long secret
<b>player key</b> that the game makes for itself. A player who wants to be safe if the computer is lost or changed can <b>add an account later</b> (username and password) in Settings, under <i>Protect my progress</i>.</p>
<h3>5.1 How it works without an account</h3>
{table(["Moment", "What happens"],
       [["First start (offline is fine)", "The game makes the key: 32 random bytes from the cryptographic generator of the system, written as 43 characters (base64url). It is stored in the game's own SQLite file (<i>local_profile.player_key</i>). The start screen has one optional text box for the name that boards will show; if the player skips it the game uses <i>Player</i> and four digits, for example <i>Player4821</i>. The name can be changed at any time. Nothing else is asked."],
        ["First contact with the server", "The game calls <i>POST /me</i> with the key in the <i>Authorization</i> header and the name in the body. The server stores the SHA-256 hash of the key (table <i>player_keys</i>), makes the <b>friend code</b> (8 characters), and returns the profile (201). Sending the same key again returns the profile that exists (200). The player sees nothing: this happens in the background, together with the first <i>/sync</i>."],
        ["Every later call", "<i>Authorization: Bearer &lt;key&gt;</i>. The server hashes it, finds the player by the hash (one indexed read; the player's row is read at every call, so a ban works at once) and uses the player's id for everything. The key is never put in a URL."],
        ["Change the name", "<i>PUT /me/name</i>. Names are not unique and are not used to log in."],
        ["Become a teacher", "<i>POST /me/teacher</i> with a code from the course supervisors. The role of the player becomes <i>teacher</i>."],
        ["Delete my data", "<i>DELETE /me</i>, after the game has asked the player to confirm (a profile with an account must also send its password). One <i>DELETE FROM players</i>; the database removes everything of the player, with its keys. The game then makes a new key."],
        ["Add a friend", "By <b>friend code</b>, not by name (names are not unique). The profile page shows the player's own code, written as <i>K7MQ-4RXD</i>."]])}
<h3>5.2 The key</h3>
{table(["", "Rule"],
       [["Form", "256 random bits, text form base64url (43 characters). Too long to guess, so the server can use a fast hash (SHA-256) for keys"],
        ["Stored by the server", "Only the SHA-256 hash, in <i>player_keys.key_hash</i> (unique). A copy of the database cannot be used to play as somebody, because a hash cannot be turned back into a key"],
        ["Kept by the game", "In the SQLite file in the player's data folder. It is not shown on any screen, not written to a log, and not included in a cloud save or a run. <span class='tag'>Proposal</span> to protect it with Windows DPAPI (open decision 3)"],
        ["Sent", "Only over HTTPS, only in the <i>Authorization</i> header"],
        ["Changed", "It does not change. A new key means a new computer, and the first time it is a new player"]])}
<h3>5.3 The optional account</h3>
{table(["Flow", "Steps"],
       [["Protect my progress", "Settings, then <i>Protect my progress</i>: the player chooses a username and a password (typed twice). The game calls <i>POST /me/account</i>. The server checks the rules (5.4), stores the Argon2id hash and the username on the same profile; nothing else changes, no progress is lost. The profile page now shows <i>Account: protected</i>. After the first online contact the game shows a small hint once, and never forces it."],
        ["Log in on another computer", "Settings, then <i>I already have an account</i>: username and password. The game first sends the runs that wait in its outbox, then calls <i>POST /auth/login</i> with the key of this computer in the header. The server checks the password and <b>adds this key to the profile</b> of the account. Then the game loads the profile, saves and items from the server. If this computer had already made a fresh profile that has <b>progress</b> (a run, XP, coins, or the role teacher), the server answers 409 <i>local_progress_exists</i>; the game warns the player that the progress of this computer will be replaced, and repeats with <i>replaceLocal</i> if the player agrees."],
        ["Change the password", "<i>PUT /me/password</i> with the old and the new password. The keys of all <b>other</b> computers are removed, so they must log in again."],
        ["Log out", "<i>POST /auth/logout</i> removes the key of this computer from the profile. The profile stays with the account. The game makes a new key and starts a new player here. A profile <b>without</b> an account cannot log out (409 <i>no_account</i>): its key is the only way back, so a mistake cannot lose it."],
        ["Lost password", "There is no e-mail. A supervisor checks who the player is (for example in the class) and an administrator calls <i>POST /admin/players/{{friendCode}}/reset-password</i>, which gives a temporary password; the player changes it at once (section 13)."],
        ["Lost save file, with an account", "The player starts the game, chooses <i>I already have an account</i> and logs in: everything comes back. <b>This is the point of the account.</b>"],
        ["Lost save file, no account", "The profile cannot be recovered. The game says so when it hints about <i>Protect my progress</i>."]])}
<h3>5.4 Rules for names, usernames and passwords</h3>
<ul>
<li><b>Name</b> (on boards): 3 to 20 letters, digits or underscores; not unique; a word from a short refused list is not accepted (<span class="tag">Proposal</span>).</li>
<li><b>Username</b> (to log in): the same format, <b>private</b> (never shown on a board, in a class list or to friends), unique whatever the case (Rook and rook are one name; the database checks this). The username and the password hash are always set together.</li>
<li><b>Password</b>: 8 to 128 characters; not equal to the username; not in a list of the 100 most common passwords. No other rule (no forced symbols), as the guidance of NIST advises.</li>
<li><b>Argon2id</b> with the minimum values that OWASP gives (19 MiB of memory, 2 passes, 1 lane). At most 4 hashes are computed at the same time, so a burst of logins cannot use all the memory of a small server. For an unknown username the server still computes a hash, so the time of the answer does not show whether a name exists.</li>
<li>A profile keeps at most <b>5 keys</b>; when a sixth computer logs in, the key used longest ago is removed.</li>
</ul>
<h3>5.5 What this means for a player</h3>
<ul>
<li><b>Without an account, the save file is the profile.</b> Copying the game's data folder to another computer moves the player. A player who loses the file and has no account starts again as a new player.</li>
<li><b>Anyone who has the key is that player</b>, and anyone who has the password can log in. The profile holds game data only, no money and no personal data. The key and the password are treated alike in the code and the logs.</li>
<li><b>A ban is by profile.</b> A banned player could start again with a new key. Accounts do not prevent this; the limits in section 15 and the review list keep it small.</li>
</ul>
<h3>5.6 Who may call what</h3>
{table(["Group", "No key yet", "Player", "Teacher", "Administrator"],
       [["System: health, status, content", "Yes", "Yes", "Yes", "Yes"],
        ["<i>POST /me</i> (first contact) and <i>POST /auth/login</i>", "Yes (the key in the header is new)", "Yes", "Yes", "Yes"],
        ["Me, account, saves, runs, sync, shop, history", "-", "Yes", "Yes", "Yes"],
        ["Boards (read)", "Yes (without the player's own position)", "Yes", "Yes", "Yes"],
        ["Daily, Duels, friends", "-", "Yes", "Yes", "Yes"],
        ["Join a class", "-", "Yes", "Yes", "Yes"],
        ["Create a class, see its results", "-", "-", "Yes, own classes only", "Yes"],
        ["Teacher codes, bans, password reset, questions, review of runs", "-", "-", "-", "Yes"]])}
<p>The role is stored in <i>players.role</i> and read from the database at every call that needs it, so a ban or a role change works at once.</p>""")

    a(f"""<h2>6. The Calls</h2>
<p>The full contract, with every field, is in <i>openapi.yaml</i>. The paths are written without <i>/api/v1</i>.</p>
{table(["Group", "Calls", "Purpose"],
       [["System", "GET /health, GET /health/db, GET /status, GET /content/questions/{{language}}?since=", "Awake? Database reachable? Time, minimum game version, content version and the Daily date; a new release of questions"],
        ["Auth", "POST /auth/login, POST /auth/logout", "Section 5.3: log in on another computer, log out of this one"],
        ["Me", "POST /me (first contact), GET /me, DELETE /me, PUT /me/name, POST /me/account, PUT /me/password, POST /me/teacher, PUT /me/profile, GET /me/inventory, GET /me/achievements, GET /me/stats, GET /me/history", "Section 5; costume, items, achievements, statistics, run history"],
        ["Saves", "GET /me/saves, GET and PUT /me/saves/{{language}}", "The cloud save of the Story (one for each language)"],
        ["Sync", "POST /sync", "The outbox in one call: runs, saves and purchases, in order"],
        ["Runs", "POST /runs, GET /runs/{{id}}", "Send a run; read one back"],
        ["Shop", "GET /shop, POST /shop/purchases", "Items and prices; buy one"],
        ["Boards", "GET /leaderboards/{{mode}}/{{language}}?band=&scope=", "Time Attack, Survival, Boss Rush, Code Fixer; scope all, today, week or friends"],
        ["Daily", "GET /daily/{{language}}, GET /daily/{{language}}/board", "Today's 10 questions and its board. The result is sent as a normal run"],
        ["Friends", "GET and POST /friends, POST /friends/{{friendCode}}/accept, DELETE /friends/{{friendCode}}, POST /friends/{{friendCode}}/block", "Requests, friends, blocks"],
        ["Duels", "GET and POST /duels, GET and DELETE /duels/{{id}}", "Challenge, inbox, decline. The result is sent as a normal run"],
        ["Classes", "GET and POST /classes, POST /classes/join, GET /classes/{{id}}, /results, /export, POST /close, DELETE /members/me", "Teacher and student"],
        ["Admin", "POST /admin/teacher-codes, POST and DELETE /admin/players/{{friendCode}}/ban, POST /admin/players/{{friendCode}}/reset-password, PUT /admin/questions/{{id}}/active, GET /admin/runs", "Section 13"]])}
<p>The two modes with a result sent by another call in the first list of the Game Design Document (<i>POST /daily/.../result</i> and <i>POST /duels/{{id}}/result</i>) now use
<i>POST /runs</i> with a <i>dailyDate</i> or a <i>duelId</i>. One way of sending a result means one place where it is checked.</p>""")

    a(f"""<h2>7. Examples</h2>
<h3>7.1 First contact (made by the game, not by the player)</h3>
{code('''
POST /api/v1/me
Authorization: Bearer kQ3x0n7V...(43 characters, made by the game at its first start)
{ "name": "Paing_H" }

201 Created
{ "id": "8d1f...", "name": "Paing_H", "friendCode": "K7MQ4RXD", "role": "player", "level": 1, "xp": 0, "xpForNextLevel": 100,
  "coins": 0, "rank": "Beginner", "duelRating": 1000, "dailyStreak": 0, "unlockedModes": ["story", "practice", "daily", "class"] }''')}
<h3>7.2 Sending a run (Time Attack, a part of the answers)</h3>
{code('''
POST /api/v1/runs
{
  "id": "3f1c2a52-8d0e-4e5b-9a27-6a0f1d4b7c10",
  "mode": "time_attack", "language": "python", "band": 1,
  "startedAt": "2026-12-18T16:30:00+07:00", "finishedAt": "2026-12-18T16:33:02+07:00",
  "result": "finished", "clientVersion": "2.0.0", "contentVersion": 1,
  "clientScore": 1340, "bugsAtEnd": 0,
  "answers": [
    { "seq": 1, "questionId": 214, "given": 1, "timeMs": 6100, "usedHint": false },
    { "seq": 2, "questionId": 17,  "given": 0, "timeMs": 4400, "usedHint": false, "powerUp": "fifty_fifty" }
  ]
}

201 Created
{
  "id": "3f1c2a52-8d0e-4e5b-9a27-6a0f1d4b7c10", "status": "verified",
  "score": 1295, "xpEarned": 148, "coinsEarned": 31, "leveledUpTo": 3, "boardPosition": 7,
  "newAchievements": [ { "code": "first_blood", "name": "First Bug", "coinReward": 20 } ],
  "answers": [ { "seq": 1, "isCorrect": true, "points": 142, "bugAdded": false }, ... ],
  "player": { "level": 3, "xp": 212, "coins": 151, ... }
}''')}
<p>The score is <b>1,295</b>, not the 1,340 that the game showed. The game replaces its number with the server's and keeps the difference out of sight.</p>
<h3>7.3 The same run again</h3>
<p>The same body gives <i>200 OK</i> and the same answer. Nothing is counted twice.</p>
<h3>7.4 A refused body and a rejected run</h3>
{code('''
POST /api/v1/runs       (the field "answers" is missing)
422  { "status": 422, "code": "validation_failed", "fields": { "answers": "This field is required." } }

POST /api/v1/runs       (an answer of 120 ms to a question that has code to read)
201  { "id": "...", "status": "rejected", "rejectReason": "too_fast", "score": 0, "xpEarned": 0, "coinsEarned": 0 }''')}""")

    a(f"""<h2>8. How a Run Is Checked</h2>
<p>This is the part of the server that protects the boards. A run arrives as <b>answers</b> only. The game does not say which answers were right, how many points they gave or
how many coins were earned; the server finds out.</p>
<figure class="erd">{svg_pipeline()}<figcaption>Picture 2: the steps of <i>POST /runs</i></figcaption></figure>
<h3>8.1 The steps</h3>
<ol>
<li><b>Key and version.</b> A key that the server knows, a player that is not banned, a game version that is not too old, a body under 256 KB.</li>
<li><b>Known run?</b> If the id exists for this player, return the stored result (200). If it exists for another player: 409 <i>run_id_taken</i>.</li>
<li><b>Shape.</b> Every field present and of the right type; <i>seq</i> runs 1, 2, 3 ... without gaps; the number of answers is not above the limit of the mode; the mode, language and region exist. Failure: 422, nothing stored.</li>
<li><b>Content.</b> All questions are found (in memory) and belong to the language; each is in a region that the mode allows; no question appears twice (Survival may repeat after the whole pool is used); for a Daily, Duel or class run the set of questions equals the fixed set. A program is found by its language, kind and title.</li>
<li><b>Timeline.</b> Times are possible (section 8.3).</li>
<li><b>Replay.</b> The server plays the run again with the real rules of <i>Eden.Core</i> and the real correct answers: streak, Bug cage, power-ups, hints, timer, generals, final program. The end state must equal the one the game reported.</li>
<li><b>Rewards.</b> Score, XP and coins are calculated (section 9); what the game claimed about the world is capped.</li>
<li><b>One transaction.</b> The player's row is locked (<i>SELECT ... FOR UPDATE</i>), so two runs of one player are never applied at the same moment. The run, its answers, the topic statistics (Q1), the board (Q2), the daily or Duel result, XP, level, rank, coins, counters and achievements are written together. Any failure undoes all of it.</li>
</ol>
<h3>8.2 Reasons for rejection</h3>
<p>A rejected run is saved with <i>verified = false</i> and its reason, so the team can read it (<i>GET /admin/runs?kind=rejected</i>). It adds nothing to XP, coins, statistics or a board.
The game keeps playing; it marks the run as not verified and shows the player a short formal message.</p>
{table(["Code", "Meaning"],
       [["unknown_question, unknown_program", "A question or program that is not in the bank"],
        ["wrong_language, wrong_region", "A question of another language, or of a region that this mode does not use"],
        ["duplicate_question", "The same question twice in one run"],
        ["set_mismatch", "A Daily, Duel or class run that does not use exactly the fixed questions"],
        ["bad_sequence, too_many_answers", "Numbers with gaps, or more answers than the mode allows"],
        ["too_fast", "An answer in under 300 ms (nobody can read a question and click in that time)"],
        ["too_slow", "An answer later than the time limit of its region plus 3 seconds (a delay of the computer is allowed, a longer time is not)"],
        ["timeline_impossible", "The sum of the times is longer than the time between the start and the end of the run, or the start is in the future (more than 5 minutes ahead of the server), or older than 90 days"],
        ["replay_mismatch", "The replay ends differently from what the game reported (result or Bugs at the end)"],
        ["bad_answer", "An answer that is not one of the choices, lines to put in order that are not a list of every number once, a time-out written after only a few seconds, or an unreadable log line"],
        ["hint_not_allowed", "A hint where the region gives none (the Crown Wasp's decree, and every mode without hints), a paid hint in a shop region without an Extra Hint, or a second hint in the final challenge"],
        ["mode_locked, mode_not_supported", "<i>mode_locked</i> is stored as a rejected run; <i>mode_not_supported</i> is an error 422 (the mode is not checked yet) and nothing is stored"],
        ["power_up_not_owned, power_up_not_allowed", "A power-up that the player does not have, or one used where it is not allowed (final program, Daily, Duel)"],
        ["mode_locked", "The mode is not yet unlocked for this player"],
        ["daily_date_mismatch, daily_already_played", "A Daily run that was not played on its date (Bangkok time), or a second attempt"],
        ["duel_not_yours, duel_expired", "A Duel run for a Duel that does not belong to the player, or that ended"],
        ["class_not_member, class_closed", "A class run by a player who did not join, or after the deadline"],
        ["content_outdated", "The game used an older question release and a question was corrected since, so the replay differs. The game loads the new release"]])}
<h3>8.3 The timeline checks in detail</h3>
<ul>
<li>The time of every answer is between 300 ms and (the limit of its region + 3 s). A Freeze power-up adds 10 s to the limit of that question; the Loop Worm's restart adds one more full limit for the first timeout.</li>
<li>The total of all answer times must not be greater than (<i>finishedAt</i> - <i>startedAt</i>) + 5 s. A pause makes the run longer than the answers, never shorter.</li>
<li>The game's clock is compared with the server's clock at every call (the server returns its time in <i>/status</i>); a clock that is wrong by a day does not matter, because the game stores the offset it measured.</li>
</ul>
<h3>8.4 Soft flags: verified, but a person should look</h3>
<p>Some runs are not impossible, only strange. They count, and the server writes a short word in <i>runs.flag</i> for the administrator's list.</p>
{table(["Flag", "When"],
       [["fast_answers", "10 answers or more, all correct, with at least 80% of them under 1.5 seconds"],
        ["claims_capped", "The game claimed more world coins or flies than the region has; the extra was cut off"],
        ["many_runs", "More than 40 verified runs in one hour from one player"],
        ["sudden_best", "A new best score at least 3 times the player's earlier best, in a board of the first 10"]])}""")

    a(f"""<h2>9. Scores, XP and Coins</h2>
<p>All formulas come from sections 3 and 8 of the Game Design Document. They are written once, in <i>Eden.Core</i>, with whole numbers only (rounding half up), and they are tested with fixtures that
the game also runs, so the number that the game shows during play is the number that the server returns.</p>
<h3>9.1 Rules replayed for each mode</h3>
{table(["Mode", "What the server replays", "Run ends when", "Score kept for a board", "Limit of answers"],
       [["Story (one run for each region or the finale)", "18 stage questions in 3 stages of 2 gates and 3 questions, then the general's 6 hit points (a wrong answer adds a Bug and a new question); Bug cage and streak; Bugs at the end of each stage; the final program attempt by attempt", "The region is cleared (<i>won</i>), 5 Bugs (<i>lost</i>), or the player leaves (<i>abandoned</i>)", "No board", "60 (finale: 40)"],
        ["Practice", "Correctness and the explanation count only; no Bugs", "The set is finished", "No board; XP at half value, no coins", "100"],
        ["Time Attack", "The 3 minutes: a wrong answer costs 5 s, a caught fly adds 5 s (a claim, capped)", "The time ends", "Points", "150"],
        ["Survival", "Harder every 5 answers; Bug cage and streak; 5 Bugs end it", "5 Bugs", "Number of answers, then points", "400"],
        ["Boss Rush", "The six generals in a row; 3 Bugs allowed", "The sixth general falls or 3 Bugs", "20,000 - 10 x seconds + 2,000 x Bugs left <span class='tag'>Proposal</span> (a win only)", "80"],
        ["Code Fixer", "10 programs, one attempt for each click on a line with a chosen fix, 3 mistakes", "10 programs or 3 mistakes", "Points", "80 attempts"],
        ["Daily Challenge", "The fixed 10 questions; no power-ups", "10 questions", "Points, then total time (a separate board)", "10"],
        ["Duel", "The fixed 10 questions; no Bugs, no power-ups", "10 questions", "Points, then time (decides the winner)", "10"],
        ["Class Mode", "The fixed set of the class", "The set is finished", "None; the teacher sees the result", "50"]])}
<h3>9.1.1 What is checked in step S4, and what is not yet</h3>
<p>The rules are in <i>Eden_V2/Core/Eden.Core</i> (plain C#, .NET Standard 2.1, no Unity and no database code). The server and the game use the same files.</p>
{table(["Mode", "State", "Notes"],
       [["Story: the Prologue and the regions 1 to 6", "<b>Checked</b>", "18 stage questions, then the general's 6 hit points. A stage ends every 6 answers: -100 points for each Bug in the cage, +25 XP and +10 coins. The general gives +500, +150 XP, +100 coins, removes 2 Bugs, and the region gives +100 XP and +50 coins. Rules of the generals that are checked: the Typo Moth (40 s), the Loop Worm (the timer restarts once), the Scroll Beetle (lines in order take 2 hit points), the Crown Wasp (no hints in the region), the Leak Slug (30 s, 1 s less with every answer, never below 8 s)"],
        ["Story: the finale", "<b>Checked</b>", "Attempts on the final program: a click on a fine line adds a Bug, a wrong fix is a mistake, the 4th mistake loses, one free hint, no power-ups. All lines fixed: 1,000 points + 200 for each unused mistake, +1,000 XP"],
        ["Practice", "<b>Checked</b>", "One region, no Bugs, hints free, half XP, no coins"],
        ["Time Attack", "<b>Checked</b>", "Band 1 to 3. A wrong answer costs 5 more seconds; the Pop-up Flies are a claim (each gives 5 seconds, at most 8 count); the last question may be cut short by the clock. Board score = the points"],
        ["Survival", "<b>Checked</b>", "5 Bugs end the run. Board score = answers x 1,000,000 + points (the number of answers first, then the points)"],
        ["Daily Challenge", "<b>Checked</b> (S5)", "10 answers, each with the limit and the multiplier of its own region, no Bugs, no hints, no power-ups. Which questions they are, the date and the one attempt are checked by the server (section 11.2)"],
        ["Duel, Class Mode", "<b>Checked</b> (S6)", "The fixed set of the Duel (10 questions) or of the class (5 to 50): no Bugs, no hints, no power-ups. Which questions they are and who may play are checked by the server (sections 12.2 and 12.3). A Duel pays no coins for its answers (the winner gets 100 from the server) and Class Mode gives XP and no coins"],
        ["Boss Rush, Code Fixer", "Later", "They need the rules of the generals in a row and the Code Fixer programs (there are none yet). Also 422 <i>mode_not_supported</i>"],
        ["The Zero-Day Scorpion's programs", "Later", "The fight of region 6 is checked as six normal questions until the programs of the fight exist"]])}
<p><b>Rules that the design left open and that were decided here</b> (they are in the fixtures, so a change shows at once): the streak bonus counts the answer itself (10 for the first correct answer after a wrong one, up to 50); the streak of the bonus is not reset by the removal of a Bug; the XP of a player is the XP <i>inside</i> the level (it starts again at every level-up); at level 50 the XP stays 0; a Shield or a Streak Saver stays ready until the next wrong answer; the seconds of a Freeze are not counted against the player; the finale starts with 0 Bugs; the world coins that a region can give are a provisional table (20 for the Prologue, 114 for a region) to be filled when the regions are built.</p>
<h3>9.2 The points of a correct answer</h3>
{code('''
timeBonus   = round(50 * timeLeft / timeLimit)            // timeLeft = timeLimit - timeMs/1000
points      = round((100 + timeBonus) * regionMultiplier)  // 1.0 for the Prologue and region 1 ... 2.0 for region 6
points     += min(10 * streakLength, 50)                   // streak bonus, up to +50
// wrong answer: 0.   End of a stage: -100 for each Bug in the cage.   General defeated: +500.
// Final program: +1,000, and +200 for each of the 3 mistakes that were not used.''')}
<h3>9.3 XP and level</h3>
{code('''
xpAnswer = round(10 * multiplier) + round(5 * timeLeft / timeLimit)     // for a correct answer
stage +25    region +100    general +150    game finished +1,000       // Practice: half of everything
xpForNextLevel(L) = 100 + 50 * (L - 1)                                 // the same as the database function; the level stops at 50''')}
<h3>9.4 Coins</h3>
{table(["Source", "Rule in the server"],
       [["Correct answer", "2, or 3 if the answer took less than half of the time. Not in Practice"],
        ["Stage +10, region +50, general +100", "From the replay"],
        ["Coins and chests in the world", "<b>A claim.</b> The log of answers cannot prove them, so <i>claims.worldCoins</i> is accepted up to the number of coins and chests placed in that region (a table in <i>Eden.Core</i>, filled when each region is built). More is cut off and the run gets the flag <i>claims_capped</i>"],
        ["Daily Challenge", "50, plus 10 for each day of the streak, up to +70. The streak counts Bangkok dates"],
        ["Duel won", "100, at most 3 rewarded wins in a Bangkok day <span class='tag'>Proposal</span> (so two friends cannot trade wins for coins)"],
        ["Boss Rush clean win", "300"],
        ["Class Mode", "XP only, no coins <span class='tag'>Proposal</span>"],
        ["Achievements", "The coin reward of the achievement, added when it is earned"]])}
<p>The rank is raised when a Story run of region <i>n</i> is <i>won</i> (region 1 gives Apprentice ... region 6 gives Master; the finale gives Legend). It never goes down.</p>""")

    a(f"""<h2>10. Sync With the Game</h2>
<p>This section is the server's side of section 9 of the Database Design. The game writes everything to its own SQLite database and a line to the <i>outbox</i>. When the computer is online:</p>
<ol>
<li>The game calls <i>GET /health</i> first, with a long wait (up to 60 seconds), because a sleeping server needs about a minute to wake. It shows <i>Connecting...</i> in a corner and the player keeps playing.</li>
<li>It calls <i>GET /status</i>: if its version is too old, it stops sending; if there is a new content version, it asks for the new questions.</li>
<li>It sends up to 20 lines of the outbox in <i>POST /sync</i>, in order. The server applies each line in its own transaction and returns one result for each: <i>done</i>, <i>rejected</i>, <i>conflict</i> or <i>retry</i>.</li>
<li>The game updates the local profile from the <i>player</i> object of the answer (level, XP, coins, rank): the server's numbers replace the local ones.</li>
</ol>
{table(["Line", "What the server does", "Result"],
       [["run", "The steps of section 8", "<i>done</i> with the RunResult (verified or rejected, both are final)"],
        ["save", "Compares <i>updatedAt</i>. A newer save on the server is not overwritten", "<i>done</i>, or <i>conflict</i> with the server's save; the game asks the player which to keep"],
        ["purchase", "The clientId makes it safe to repeat. The coins must be enough (Q11); if not, <i>insufficient_coins</i>", "<i>done</i>, or <i>rejected</i>: the game takes the item back and tells the player"],
        ["a failure of the server (5xx)", "The batch stops here", "<i>retry</i>: the game waits (30 s, then 1, 2, 4 ... up to 5 minutes) and sends again"]])}
<h3>10.1 Rules</h3>
<ul>
<li><b>Order matters.</b> Runs come before the purchases that were made with their coins, because the outbox is in the order of events.</li>
<li><b>Achievements and counters are not sent.</b> The server calculates them from the verified runs and returns the new achievements. (The database design had lines for them in the outbox; they are not needed, and a line the player can edit would let a player give himself coins. The game still shows an achievement at once and the server confirms it.)</li>
<li><b>The first contact.</b> The game has been playing before the server was reached. After <i>POST /me</i> it sends the runs it has stored, oldest first, then the saves. Runs older than 90 days are not accepted. If the server later answers <i>unknown_key</i> (a reset database), the game introduces itself again and sends the runs of the last 90 days again; older ones stay only on the computer.</li>
<li><b>Two computers.</b> The save with the newer <i>updatedAt</i> wins; if the two times are within 2 minutes of each other, the player is asked.</li>
<li><b>Nothing blocks the play.</b> A failed sync never stops a game. The player sees a small icon: synced, waiting, or error.</li>
</ul>""")

    a(f"""<h2>11. Boards, Daily Challenge, Shop and Achievements</h2>
<h3>11.1 Leaderboards</h3>
<ul>
<li>A board is the best verified score of each player in one mode, language and band (table <i>leaderboard_best</i>; the best score is kept when a run is saved, as query Q2 does). The band is 1 to 3 for Time Attack and 0 for the others. Only a <b>finished</b> run of Time Attack or Survival enters a board; Boss Rush and Code Fixer have boards too, which stay empty until those modes are checked.</li>
<li><b>Scopes.</b> <i>all</i> (Q3), <i>friends</i> (Q5: the accepted friends and the player), <i>today</i> and <i>week</i> (Q4: the best finished run of each player since 00:00 in Bangkok, today or Monday of this week; the first day of the period is passed to the query). The position is a row number: players with the same score are in the order in which they reached it. A test checks that a run of ten days ago is in neither <i>today</i> nor <i>week</i>.</li>
<li><b>Survival</b> keeps the number of answers first and the points second in one number (answers x 1,000,000 + points). The answer of the call splits it again: <i>score</i> is the points and <i>answers</i> the number of questions.</li>
<li>The answer holds the top 50 and the player's own position and score (<i>me</i>), even below 50. A board can be read <b>without a key</b> (then <i>me</i> is empty); the board of friends needs a key. A language that is not released gets 422.</li>
<li>The top 50 of <i>all</i>, <i>today</i> and <i>week</i> is kept in memory for 30 seconds, so a busy board costs one query every 30 seconds and not one for each viewer. (So a ban or a new score can take up to 30 seconds to show.) The position of the player is read at every call.</li>
<li>A banned player is not shown (the queries ignore banned players).</li>
</ul>
<h3>11.2 Daily Challenge</h3>
<ol>
<li><b>The set.</b> At the first call of the day for a language the server makes the challenge: a seed (FNV-1a over the Bangkok date and the language code), and 10 active questions drawn with that seed (the generator SplitMix64, in <i>Eden.Core</i>, so every computer gives the same numbers): one from each of the regions 1 to 6, then again one from the regions 1 to 4, never the same question twice. It is written with <i>INSERT ... ON CONFLICT DO NOTHING</i> and then read, so two players calling at the same moment get the same set. No timer is needed. A language with fewer than 10 questions in the regions 1 to 6 answers 503 until it has them.</li>
<li><i>GET /daily/{{language}}</i> holds the id, the date, the 10 question numbers, whether the player has played, the player's score and the streak (the streak is alive when the player played yesterday or today).</li>
<li><b>The result</b> is a run with <i>mode = daily</i> and <i>dailyDate</i>. The checks, in this order: the date is today in Bangkok (<i>daily_date_mismatch</i>); the challenge exists and every question of the log belongs to it (<i>set_mismatch</i>); the player has no result for this challenge yet (<i>daily_already_played</i>); then the replay: 10 answers, no Bugs, no hints, no power-ups; each question has the time limit and the multiplier of its own region. A run that was left early (<i>abandoned</i>) also uses the attempt of the day, so the questions cannot be tried again.</li>
<li><b>Coins.</b> 2 or 3 for each correct answer (as in every mode), and the coins of the day: 50, and 10 more for every earlier day of the streak, up to +70 (the first day 50, the second 60, the eighth day and later 120). <span class="tag">Proposal</span> The streak counts Bangkok dates: a day that is missed starts it again at 1.</li>
<li>The board is the table <i>daily_results</i> (Q8): points, then total time, then who finished first. <i>GET /daily/{{language}}/board?date=</i> also reads an earlier day.</li>
</ol>
<h3>11.3 Shop</h3>
<ul>
<li><i>GET /shop</i> lists the 11 items for sale with the number that the player owns and the carry limit (the Golden Cipher is not for sale).</li>
<li><i>POST /shop/purchases</i> is <b>one transaction with the player's row locked</b>: the price is read from the table <i>items</i>, never from the request; the coins go down, the item goes into the inventory, and the purchase is written with the id of the game (<i>client_id</i>, unique). The same id again gives 200 and the same answer and costs nothing; the id of another player gives 409 <i>purchase_id_taken</i>. The reasons for refusing are told: <i>insufficient_coins</i>, <i>carry_limit</i> (3 of each power-up, 1 Cage Key), <i>already_owned</i> (a costume only once), <i>not_for_sale</i>, and 404 for an unknown item. A refused purchase costs nothing. (Query Q11 does the same in one statement; the transaction was chosen because it can say why.)</li>
<li>Power-ups are taken out of the inventory when a run that used them is verified. Wearing a costume is <i>PUT /me/profile</i> with <i>costumeCode</i> (or null for none): only a costume that the player owns (<i>not_owned</i>).</li>
<li>In <i>POST /sync</i> a purchase line is applied like the others: a purchase that the shop refuses is <i>rejected</i> for good (the game takes the item back and tells the player), and the lines after it go on.</li>
</ul>
<h3>11.4 Achievements</h3>
<p>The table <i>achievements</i> holds the text and the coin reward. The <b>rule</b> of each one is a small function in <i>Eden.Core</i> (<i>Achievements</i>), so the game can show the banner at once with the same rule. The server never takes an achievement from the game: a line that the player can edit would let a player give himself coins. After each verified run and each purchase, <b>in the same transaction</b>, the counters are raised, every rule is tested, and the new achievements are written with their coins; the answer of the call lists them (<i>newAchievements</i>) and <i>GET /me/achievements</i> lists all 30 with the date and, for those that count something, the progress.</p>
{table(["Group", "How they are earned now"],
       [["Story (9)", "The Prologue and each region won in the Story give First Steps and the six region achievements; the finale gives Legend of Eden. <b>Eden Reborn</b> needs the epilogues: not yet"],
        ["Skill (6)", "Perfect Stage (a stage of 6 answers all right), Flawless Region (a region won with no wrong answer), Streak 10 and Streak 25 (in one run), Lightning (10 correct answers under 3 seconds: a counter over all runs), No Hints (the Library won with no hint)"],
        ["Collection (4)", "Polyglot and All Nine (the finale won in 3 and in 9 languages), Collector (all 6 costumes: the Golden Cipher comes only with the best epilogue, so not yet), Coin Hoard (a counter of the coins earned in runs and in the Daily Challenge, not counting achievements)"],
        ["Modes (8)", "Time Master (30 correct answers in one Time Attack), Survivor (100 answers in one Survival), Daily Seven (a streak of 7). <b>Not yet</b>: Boss Rusher, Code Fixer 50, Duelist, Rival Friend, Teacher's Pet"],
        ["Fun (3)", "Bug Hunter (a counter of Bugs that left the cage by a streak or a defeated general), Pop-up Hunter (a counter of the flies of Time Attack that count; the flies near the camps of the Story are not claimed yet), Big Spender (a counter of the coins spent in the shop)"]])}
<p>The counters are in the table <i>player_counters</i>: <i>bugs_driven_out</i>, <i>fast_correct_answers</i>, <i>coins_earned</i>, <i>coins_spent</i> and <i>flies_caught</i>. A test checks that the 30 rules are the 30 rows of the table <i>achievements</i>.</p>
<h3>11.5 The question bank and the content call</h3>
<p>The questions are inside the game, so it works offline. The server also holds them (the bank), for three reasons: it checks answers against them (section 8), it draws the sets of the Daily Challenge, Duels and classes, and it can give a new release to the game.</p>
{table(["Part", "How it works"],
       [["The files", "<i>Eden_V2/Content/questions/&lt;language&gt;.json</i>, one for each language, in the format of Appendix A of the Game Design Document with a <i>region</i> and a <i>topic</i> for every question. <i>Content/manifest.json</i> holds the content version of the folder, a note, and the list of released languages. The files of version 1 stay untouched in the game of version 1"],
        ["Provisional placement", "The 495 questions of version 1 have only a difficulty and a type. The command <i>convert-v1</i> gave each a topic (from its type and its words) and a region (each difficulty has two regions, filled evenly, in the order of the topics). This is a <b>first guess</b>, written into the files so that the team can correct any question by hand. The real question plan replaces it. The importer prints how many questions each region has: all 54 pairs of language and region are below the 24 that a region needs, so many more questions must be written"],
        ["The checks", "The importer lists <b>every</b> problem of the files, not only the first: an unknown topic or region, a correct answer that does not exist, two equal choices, a missing explanation, a repeated id, a wrong order of lines, a final program with a line that is not there or a fix that does not exist. A contraction (<i>don't</i>) is a warning, because the game text must be formal English. A file with an error is never imported"],
        ["The importer", "<i>tools/Eden.Tools.ImportQuestions</i>: <i>check</i>, <i>convert-v1</i> and <i>import</i>. One transaction, all or nothing. It can run again and again: a question that has not changed is not touched, a changed one gets the new content version, a new one is added. Nothing is deleted: a question that is left out can be switched off (<i>--deactivate-missing</i>), because old answers point to it"],
        ["At start-up", "The server runs the same import when it starts, from the files that are shipped in its image (<i>content/</i>). So a new free database, which Render deletes after 30 days, is rebuilt without any manual step. If the files have an error, the server does not start, so a bad release is seen at once"],
        ["Versions", "A change of a question is published by <b>raising the content version</b> in the manifest. Only the questions that changed get the new number, so the game can ask for <i>?since=N</i>. If the number is not raised, the database is changed but the games do not learn about it"],
        ["<i>GET /content/questions/{{language}}?since=N</i>", "No key is needed. The answer holds the questions that are newer than N in the question-file format (a type is a name such as <i>CorrectLoop</i>; lines to put in order come as <i>lines</i> and <i>correctOrder</i>), the numbers of the questions that were switched off since (<i>removed</i>), and the final program if it is newer. A language that is not released gets 422 <i>language_not_released</i> (the setting <i>Game__UnlockAll</i> opens all of them for the demonstration); an unknown language gets 404"]])}""")

    a(f"""<h2>12. Friends, Duels and Classes</h2>
<h3>12.1 Friends</h3>
<ul>
<li><b>Request.</b> <i>POST /friends</i> with a friend code writes one row <i>(me, friend, pending)</i>. The answer is the same whether the other player has blocked the sender or not, so a block is not shown.</li>
<li><b>Accept.</b> <i>POST /friends/{{friendCode}}/accept</i> sets the row to <i>accepted</i> and adds the opposite row, so that a query on one side finds the friend (Q5 reads <i>player_id</i>).</li>
<li><b>Refuse, cancel, remove.</b> <i>DELETE /friends/{{friendCode}}</i> deletes the rows in both directions. <b>Block</b> deletes them and writes <i>(me, other, blocked)</i>.</li>
<li>At most 20 requests a day for each player, and 200 friends.</li>
<li><b>Built in S6.</b> Two requests, one from each player, make a friendship at once. A block can be lifted only by the player who set it: <i>DELETE /friends/{{friendCode}}</i> removes the rows of the caller and the other player's rows except a block, so a blocked player cannot remove the block. A player who asks somebody that he or she has blocked gets 409 <i>player_blocked</i>. The 20 requests a day are counted in memory for each key (a refused request counts too), and a banned player is not shown in any list.</li>
</ul>
<h3>12.2 Duels</h3>
{table(["Step", "What happens"],
       [["1 Challenge", "<i>POST /duels</i> with the opponent's friend code (a friend) or none (the ghost of Rook), the language and the band. The server draws the 10 questions, writes them in the Duel (<i>question_ids</i>, migration 002) and returns them. A friend must be accepted and not blocked"],
        ["2 The challenger plays", "The game plays at once and sends a run with <i>mode = duel</i> and the <i>duelId</i>. The server checks the questions and links the run (<i>challenger_run_id</i>). With a friend, the status becomes <i>sent</i>; the challenge waits in the friend's inbox for 48 hours"],
        ["3 The opponent plays", "<i>GET /duels?box=inbox</i> lists the Duels waiting. The opponent plays the same 10 questions and sends a run with the same <i>duelId</i>"],
        ["4 Result", "When both runs are verified, the winner is the higher score, then the shorter total time (a tie is a draw). The status becomes <i>finished</i>. The rating changes by an Elo step with a factor of 24: <i>change = round(24 x (result - expected))</i>, where the result is 1, 0.5 or 0 and the expected value comes from the two ratings. The rating stays between 0 and 4000"],
        ["Ghost", "Rook's run is not stored. The server plays Rook's side from the seed: for each question he is right with a chance that depends on the player's rating (for example 55% at 800, 70% at 1,000, 85% at 1,300) and takes a fixed number of seconds. The Duel ends at once. A ghost Duel gives coins on a win, but <b>no rating change</b> <span class='tag'>Proposal</span>"],
        ["Expiry", "No timer. When a Duel is read or listed after its end time, and it was not played, it is set to <i>expired</i> then"],
        ["Decline", "<i>DELETE /duels/{{id}}</i> by the opponent sets <i>expired</i>"]])}
<p>While a Duel is open, the opponent's score is hidden from the other side. The database allows a <i>winner_id</i> of null; for a ghost Duel null means that the ghost won or that it was a draw, and
<i>rating_change</i> is 0.</p>
<p><b>Built in S6.</b> The details that the design left open:</p>
<ul>
<li>The 10 questions are drawn with a random seed, 5 from each of the two regions of the band (the same bands as Time Attack: chapters 1 to 2, 3 to 4, 5 to 6). Only the challenger needs chapter 4; the friend who is challenged plays without the lock.</li>
<li>A Duel run must answer all 10 questions of the Duel, each once, in any order; otherwise it is rejected with <i>set_mismatch</i> and the Duel stays open. A player plays a Duel once (<i>duel_already_played</i>); a third player gets <i>duel_not_yours</i>; a Duel that is finished, declined or past its end gets <i>duel_expired</i>.</li>
<li>When the second run is verified, the Duel is decided <b>in the same transaction</b>: the Duel and both players are locked in a fixed order, the two ratings change, and the winner gets the coins and the counter even if the winner is the player who sent the first run (the result of that player is then waiting in <i>GET /duels/{{id}}</i>). <i>duels.rating_change</i> is the change of the challenger; the opponent has the same number with the other sign.</li>
<li>The coins of a win (100) count wins over a friend and over Rook together: the first 3 of a Bangkok day pay, the next ones pay nothing. A Duel pays no coins for its answers and gives XP as the Daily Challenge does.</li>
<li>Rook is right with the chance 55% up to the rating 800, 70% at 1,000 and 85% from 1,300 (a straight line between the points), answers every question in 10 seconds, and scores what a player scores who answers in 10 seconds. His score and time are kept in the Duel (migration 004), so the Duel always shows the same result. A ghost Duel needs no friend and ends with the run of the player.</li>
<li>Achievements: <i>Duelist</i> counts wins over players, <i>Rival Friend</i> counts wins over Rook.</li>
<li><i>GET /duels?box=</i> <i>inbox</i> (sent to me, not yet played by me), <i>sent</i> (made by me, waiting) or <i>finished</i> (finished or expired, the 50 newest). A Duel that the challenger has not played is not shown to the opponent.</li>
</ul>
<h3>12.3 Classes</h3>
<ul>
<li><b>Create.</b> Only a teacher (or administrator). The server makes the code of 6 characters from the letters and digits without the confusing ones (no 0, O, 1, I, L); the database requires 6 capital letters or digits. It also draws the class's <b>fixed set</b> of questions, spread evenly over the chosen regions and topics, and stores it in <i>classes.question_ids</i>.</li>
<li><b>Join.</b> <i>POST /classes/join</i> with the code; a closed class gets 410. A student gets the set in <i>GET /classes/{{id}}</i>.</li>
<li><b>Play.</b> A run with <i>mode = class</i> and <i>classId</i>. It is accepted until the deadline, and a student may repeat the set; the teacher sees the best score and the number of runs.</li>
<li><b>Results.</b> <i>GET /classes/{{id}}/results</i> is for the teacher of that class only: one line for each student with the name (Q9, view <i>v_class_results</i>) and the questions most students missed (Q10). <i>/export</i> returns the same as a CSV file. A student sees only his or her own results.</li>
<li><b>Leaving.</b> A student who leaves disappears from the teacher's list. A teacher whose data are deleted takes the class with them.</li>
</ul>
<p><b>Built in S6.</b></p>
<ul>
<li>The set has 5 to 50 questions (the default is 10) and is spread evenly over the chosen chapters 1 to 6, one question from each chapter in turn, with a random seed. The call has no topics, so the set is not spread over topics. Too few questions in the chapters give 422 <i>not_enough_questions</i>. A deadline must be in the future. A class is closed when the teacher closes it or the deadline has passed.</li>
<li>The code may be typed in any case and with a dash (<i>abc-xyz</i>). More than 10 wrong codes in 10 minutes from one player give 429. The teacher of a class cannot join it (409 <i>own_class</i>). The first class that a player joins earns <i>Teacher's Pet</i>.</li>
<li>A class run must answer every question of the set once; a student may play the set again. A student sees the class, its questions, and the own number of runs and best score (<i>myRuns</i>, <i>myBestScore</i>); only the teacher of the class sees the results (403 for others).</li>
<li>The results have one line for each student, also one who has not played (0 runs), by name; and the 10 questions that were missed most (those that every answer got right are not listed). The CSV file has the columns <i>name, runs, best_score, answers, correct_answers, accuracy_percent</i>; a cell that starts with <i>=</i>, <i>+</i>, <i>-</i> or <i>@</i> is defused, because a spreadsheet would run it.</li>
</ul>""")

    a(f"""<h2>13. Administration</h2>
<p>There is no admin website in version 2. The calls exist, and the team uses them from a small command-line tool or from the API page of the server. They need the role <i>admin</i>.</p>
{table(["Call", "Use"],
       [["POST /admin/teacher-codes", "Makes a teacher code of 12 capital letters and digits that ends after 14 days. The supervisors of the course give it to a teacher (Game Design Document, section 7.1)"],
        ["POST /admin/players/{{friendCode}}/reset-password", "A player cannot recover a password by e-mail, because the game stores none. A supervisor checks who the player is, the call sets a temporary password (shown once), and the player changes it with <i>PUT /me/password</i> at once (decided)"],
        ["POST and DELETE /admin/players/{{friendCode}}/ban", "Bans a player (the player disappears from the boards and the friend lists, and the server refuses the key) or lifts the ban. The friend code is shown on the profile page, so a player can read it to a supervisor. An administrator cannot be banned (409 <i>cannot_ban_admin</i>), so the team cannot lock itself out"],
        ["PUT /admin/questions/{{id}}/active", "Switches a wrong question off (never deletes it). The next release of the game removes it from the files. <i>{{id}}</i> is the number in the database; with <i>?language=python</i> it is the number in the question file of that language. A question that was switched off is marked (<i>questions.admin_off</i>, migration 004), so the importer does not switch it on again when the server starts; the draws of the Daily Challenge, Duels and classes stop using it at once"],
        ["GET /admin/runs?kind=rejected or flagged", "The list for review, with the reason or the flag"]])}
<p>The first administrator is made by the team with one SQL statement on the database (<i>UPDATE players SET role = 'admin' WHERE friend_code = ...</i>); no call can make an administrator. An administrator is a player like the others, with the role <i>admin</i>: the command-line tool uses that player's key, which is kept in a file outside git.</p>
<p>A player who has no account and has lost the save file cannot be helped by an administrator: nothing proves that the new player is the old one (section 5.5).</p>""")

    a(f"""<h2>14. Changes to the Database</h2>
<p>Designing the calls showed five things that the first database design did not have. They are in <i>Eden_V2/Database/002_server_support.sql</i> and are tested in <i>test_migration_002.js</i> (11 checks, all pass).</p>
{table(["Change", "Why the server needs it"],
       [["Table <i>schema_migrations</i>", "The server's start-up routine runs the numbered scripts that are not yet recorded (promised in section 11 of the Database Design)"],
        ["<i>classes.question_ids</i>", "A class has one fixed set, so every student answers the same questions even if the bank grows later. The number must equal <i>question_count</i>"],
        ["<i>duels.question_ids</i>", "The same for a Duel: 10 questions, fixed at the moment of the challenge, because the opponent may play two days later"],
        ["<i>purchases.client_id</i> (unique)", "The game makes the id of a purchase, so a purchase made offline and sent twice is counted once"],
        ["<i>runs.claims</i> and <i>runs.flag</i>", "What the game claimed about the world (coins, flies) is kept for checking; a short word marks a strange run for review"]])}
<h3>14.0 Migration 003 (step S3)</h3>
<p><i>Eden_V2/Database/003_content_support.sql</i> adds <i>programs.description</i> (the text that is shown with the final program; the question files of version 1 have it and the first schema had no place for it) and an index on <i>(language, content version)</i> for the content call. Migrations from 003 on do not record themselves: the migration runner of the server writes the row in <i>schema_migrations</i>. Tested in <i>test_migration_003.js</i> (5 checks).</p>
<h3>14.0b Migration 004 (step S6)</h3>
<p><i>Eden_V2/Database/004_social_support.sql</i> adds <i>duels.finished_at</i> (the moment when the Duel was decided; the rewarded wins of a Bangkok day are counted from it) and <i>duels.reward_given</i>, <i>duels.ghost_score</i> and <i>duels.ghost_time_ms</i> (Rook's two numbers, so that a ghost Duel always shows the same result), <i>questions.admin_off</i> (a question that an administrator switched off), and five indexes for the lists of Duels, friends and classes. A finished Duel must have its finish time, and a reward needs a winner. Tested in <i>test_migration_004.js</i> (13 checks).</p>
<h3>14.1 Changes made to the first scripts: optional account, Bangkok time</h3>
<p>Nothing is deployed yet, so the decisions of 18 December (an account is optional; Bangkok time) were written straight into <i>schema_postgres.sql</i>, <i>queries.sql</i>, <i>schema_sqlite.sql</i> and the tests, instead of a third migration. <i>Eden_V2_Database_Design.pdf</i> was rebuilt to match.</p>
{table(["Change", "Detail"],
       [["Table <i>players</i> holds the identity", "<i>id</i>, <i>name</i> (3 to 20 letters, digits or underscores, <b>not</b> unique), <i>friend_code</i> (8 capital letters or digits, unique), <i>username</i> and <i>password_hash</i> (both empty, or both filled; the username is unique whatever the case), <i>role</i>, <i>created_at</i>, <i>last_seen_at</i>, <i>banned_at</i> and the game columns. The first draft's tables <i>accounts</i> and <i>refresh_tokens</i> are gone"],
        ["New table <i>player_keys</i>", "The SHA-256 hash of each key (64 hexadecimal characters, unique) and its player. One row for each computer; the server keeps at most 5 for a player. Deleted with the player"],
        ["<i>players.account_id</i> is now <i>players.id</i>", "Every foreign key (runs, saves, purchases, friends, Duels, classes ...) points to <i>players (id)</i>. The type <i>account_role</i> is now <i>player_role</i>"],
        ["Views", "<i>v_leaderboard</i>, <i>v_class_results</i> and <i>v_daily_board</i> return <i>name</i> (never the username)"],
        ["Bangkok time", "Functions <i>bangkok_today()</i>, <i>bangkok_day_start(date)</i> and <i>bangkok_week_start()</i>. Query Q4 takes the first day of the period as <i>$4</i> and is tested at the border of midnight in Bangkok (16:59 and 17:01 UTC)"],
        ["SQLite in the game", "<i>local_profile</i> holds <i>player_key</i>, <i>player_id</i>, <i>friend_code</i>, <i>name</i> and an optional <i>username</i> (the password is never stored in the game)"],
        ["Tests", "72 checks for the schema, 14 for the queries, 11 for migration 002 and 14 for SQLite: <b>111 checks, all pass</b> (migration 003 added 5 more later: 116)"]])}
<h3>14.2 Which query serves which call</h3>
{table(["Query", "Call"],
       [["Q1 topic statistics", "POST /runs (step 8)"],
        ["Q2 best score", "POST /runs"],
        ["Q3 top 50", "GET /leaderboards (scope all)"],
        ["Q4 today or this week", "GET /leaderboards (scope today or week; from 00:00 in Bangkok)"],
        ["Q5 friends' board", "GET /leaderboards (scope friends)"],
        ["Q6 weakest topic", "GET /me/stats"],
        ["Q7 draw questions", "Used by the game's own Story draw only if it asks the server; the server uses it for class, Duel and Daily sets with a seed instead of <i>random()</i>"],
        ["Q8 daily board", "GET /daily/{{language}}/board"],
        ["Q9, Q10 class", "GET /classes/{{id}}/results"],
        ["Q11 purchase", "POST /shop/purchases"]])}
<p>About 15 more queries will be written when each call is built (insert a run and its answers, the week's board, the daily draw, friends, Duels, history with a cursor). Each is added to <i>queries.sql</i> with a test, as the first eleven were.</p>""")

    a(f"""<h2>15. Security and Privacy</h2>
{table(["Threat", "Defence"],
       [["A changed game sends a perfect score", "The server recomputes everything from the answers (section 8). A flag and a review catch the strange cases that are still possible"],
        ["A bot answers faster than a human", "300 ms minimum; the <i>fast_answers</i> flag; at most 30 runs a minute and 40 an hour for a player"],
        ["A stolen database", "Only SHA-256 hashes of player keys and Argon2id hashes of passwords (for players who added an account) are stored. A hash cannot be turned back into a key, so the copy cannot be used to play as somebody. There is no e-mail and no real name to steal"],
        ["A stolen or copied key", "Whoever has the key is that player. The key is never shown, logged, sent in a URL or sent over plain HTTP. The harm is limited to the game data of one player"],
        ["Guessing passwords", "10 logins a minute from one address, and 5 failures in 10 minutes for one username (answer 429, never a permanent lock, so nobody can lock another player out for good)"],
        ["Probing usernames", "The same answer and the same time for a wrong username and a wrong password. The username is private: it is never shown on a board or to a friend, so it cannot be collected from the game"],
        ["Guessing a key", "A key has 256 random bits, so guessing is not possible. The server still answers 429 after 30 calls with an unknown key in a minute from one address"],
        ["Spam of new players", "<i>POST /me</i> is limited to 60 an hour for each address (a class may share one address); a name with a refused word is not accepted; the administrator can ban. A banned player can start again with a new key: this cannot be fully prevented without accounts, and it is accepted"],
        ["Injection", "Every query has parameters ($1, $2); no SQL is built from text of the player. Input is checked for length and format before it reaches the database"],
        ["Seeing another player's data", "Every call that concerns a player reads the player id from the key, never from the request. A resource that belongs to another player is answered 404"],
        ["A student reads a class", "Only the teacher who owns the class (checked in the call), and only names"],
        ["Too large or too many requests", "256 KB limit; limits by address and by player (table below)"],
        ["Cross-site abuse", "The game is not a browser, so no cookies and no CORS. The server sends no CORS header at all"],
        ["Secrets", "The database address is an environment variable of the Render service; it is in no file of the project and never in the game"],
        ["Logs", "No player key and no request body in a log (the <i>Authorization</i> header is removed before logging). A name and a friend code may be logged"],
        ["A transport attack", "HTTPS only (Render redirects http to https); the game refuses a certificate that is not valid"]])}
<h3>15.1 Rate limits (first values)</h3>
{table(["Call", "Limit"],
       [["POST /me", "60 an hour for each address (a whole class may use one school address)"],
        ["POST /auth/login", "10 a minute for each address; 5 failures in 10 minutes for each username"],
        ["POST /me/account", "20 an hour for each address"],
        ["Any call with an unknown key", "30 a minute for each address"],
        ["POST /runs and POST /sync", "30 a minute for each player"],
        ["POST /friends", "20 a day for each player"],
        ["All other calls", "120 a minute for each player; 60 a minute for each address without a key"]])}
<h3>15.2 Personal data</h3>
<p>The server stores a name that the player chooses (the game advises against a real name), a hash of the player key and the game data, and, for a player who added an account, a username and an Argon2id password hash. It stores no real name, e-mail, age or location. The IP address is used for the limits in memory and is not written to the database.
The game shows this on its first screen. <i>Delete my data</i> works at once and completely (tested in the database). Runs are kept for two years; the statistics stay.</p>""")

    a(f"""<h2>16. Hosting on Render</h2>
<p>The decision of 18 December 2026 is a Render web service built from a Docker image and a Render PostgreSQL database. The file <i>render.yaml</i> (a Render Blueprint) will describe both, so the whole server can be recreated from the repository:</p>
{code('''
services:
  - type: web
    name: eden-server
    runtime: docker
    dockerfilePath: ./Eden_V2/Server/Dockerfile   # render.yaml sits in the root of the git repository
    dockerContext: ./Eden_V2
    plan: free                      # to change before real players
    healthCheckPath: /api/v1/health
    envVars:
      - key: ConnectionStrings__Default   # the only secret; Render fills it, it is never in git
        fromDatabase: { name: eden-db, property: connectionString }
      - key: Game__MinClientVersion
        value: 2.0.0
      - key: Game__UnlockAll        # true only for the demonstration
        value: "false"
databases:
  - name: eden-db
    plan: free                      # expires after 30 days: see below''')}
<h3>16.1 Start-up</h3>
<ol>
<li>The server reads its settings from environment variables.</li>
<li>It takes a database lock (<i>pg_advisory_lock</i>), runs the numbered scripts of <i>Eden_V2/Database</i> that are not in <i>schema_migrations</i>, and releases the lock. If the database is empty, the first scripts are <i>schema_postgres.sql</i> and <i>seed_postgres.sql</i>.</li>
<li>It imports the question files that are shipped with the server (section 11.5), then (from step S4) loads the questions and programs into memory, and starts to answer. <i>/health</i> answers as soon as the web server runs; <i>/health/db</i> only when the database answers (this one is not used as Render's health check, so a sleeping database does not restart the service).</li>
</ol>
<h3>16.2 Free-plan limits (to check again on the day we deploy)</h3>
<ul>
<li>The free web service sleeps after 15 minutes without traffic and needs about a minute to wake (from the Game Design Document, section 16). The game is built for this: it shows <i>Connecting...</i> and plays offline.</li>
<li>The free database expires 30 days after it is created, with a grace period of 14 days, and holds 1 GB. Before real players, and before the demonstration, the database must move to a paid plan, or be saved with the backup tool (<i>Eden.Tools.Backup</i>, which needs no <i>pg_dump</i>; see <i>Server/DEPLOYMENT.md</i>) and loaded into a new database.</li>
<li><b>Before the demonstration:</b> wake the server an hour before, keep it awake with a call to <i>/health</i> every 10 minutes during the demonstration, set <i>Game__UnlockAll</i> only if the demonstration needs every mode open, and keep the video of a run as a backup.</li>
</ul>
<h3>16.3 Environments</h3>
{table(["Environment", "Server", "Database", "Use"],
       [["Local", "<i>dotnet run</i> on a computer of the team", "PostgreSQL in Docker (or PGlite for the tests)", "Daily work"],
        ["Test", "The Render service", "The Render database", "Playtests and the demonstration"],
        ["Reset", "-", "Drop and recreate from the scripts; the question importer fills the bank", "Whenever the free database ends"]])}""")

    a(f"""<h2>17. Code Layout</h2>
{code('''
Eden_V2/
  Content/                       the question files of version 2 and manifest.json
  Core/
    Eden.Core/                   plain C# rules, scoring and the replay of a run, shared with the game (.NET Standard 2.1, no Unity code)
    Eden.Core.Tests/             the rules and the fixtures
    fixtures/                    37 files: a run in, the points, XP, coins, Bugs or the reason of rejection out
  Server/
    openapi.yaml                 the contract (done)
    Dockerfile, render.yaml      written in S1 (not yet built with Docker or deployed); DEPLOYMENT.md: the first deploy, the demonstration, backup, what can go wrong
      loadtest/load.mjs            the load test (Node.js, no package)
      ops/                         demo_setup.mjs, keepalive.ps1, purge_old_runs.sql
    EdenServer.sln
    src/
      Eden.Server.Api/           endpoints, player-key check, rate limits, error shape, logs, start-up
      Eden.Server.Domain/        small helpers (client version, Bangkok time, errors); later the services of S5 and S6:
                                 LeaderboardService, DailyService, DuelService, ClassService, ShopService, AchievementRules
      (the run checker is Eden.Core.RunReplay, with RunService in the Api project, which looks the questions up)
      Eden.Server.Data/          Npgsql + Dapper, the SQL, the migration runner
    tools/
      Eden.Tools.ImportQuestions/   reads the question files and fills the bank (checks region and topic)
      Eden.Tools.Backup/            backup, inspect and restore of the whole database as one zip file (no pg_dump)
    tests/
      Eden.Server.Tests/         the calls, against a real PostgreSQL''')}
<p>The importer is needed because the seed file holds only the fixed data: the 495 questions of version 1 and the new ones enter the bank through the importer, with their region and topic, one content version at a time. The question files themselves are in <i>Eden_V2/Content</i> and are copied into the image of the server.</p>""")

    a(f"""<h2>18. Testing</h2>
{table(["Test", "What it checks", "How"],
       [["Core tests", "Bug cage, streak, timer, every scoring formula, XP, level, unlocks, power-ups, the rules of the generals, the clock of Time Attack", "Done: 117 tests, with 37 fixture files that were worked out by hand (the working is in the file). The same fixtures are to run in the game; a difference between game and server fails the test"],
        ["Run replay tests", "Each reason for rejection has a run that triggers it, and a run that is just inside the limit that passes", "Unit tests on <i>RunVerifier</i> with a fake question bank"],
        ["Call tests", "Every call: the right answer, 401 without a key, 403 for another role, 404 for another player's data, 422 for a bad body, the same answer when repeated", "ASP.NET Core in-memory server, against a real PostgreSQL in a container"],
        ["Contract test", "The server and <i>openapi.yaml</i> agree", "Done: a test compares the routes that the server has with the 52 calls of the file (the same method and path), and the file is validated (valid)"],
        ["Database tests", "The schema, migration 002 and the queries", "Done: 116 checks (72 schema, 14 queries, 11 migration 002, 5 migration 003, 14 SQLite) with PGlite and SQLite"],
        ["Sync test", "A run sent twice, a batch with a rejected line, a server failure in the middle, a first contact with runs that were played before it", "The call tests with a fake game client"],
        ["Security tests", "Login limits and a wrong password, limits for unknown keys, a call with the key of another player, a student asking for a class result, SQL in a name, a 300 KB body, no key in any log line", "Done (S7): 14 call tests against a real PostgreSQL. Every call that needs a player answers 401 without a key, with a short key, with a key of wrong characters and with a key that nobody has; a key in the address or in another header is not a key; a body that names another player changes nothing; extra fields cannot give a role, coins or a level; 12 texts with SQL and other attacks go into 20 calls and always give a 4xx, never 500, and the tables stay; a class name with SQL is kept as plain text; broken, huge, deeply nested and strange JSON in 9 calls; no key, password, body or hash of a key in any log line; no CORS header and no cookie; the limits of runs and of calls. They found two real faults, now fixed (see 18.1)"],
        ["Time zone tests", "A Daily Challenge, a run and a board around midnight in Bangkok (16:59 and 17:01 UTC), and a time sent with another offset", "Unit tests with a fake clock; the database test of Q4 is done"],
        ["Load test", "100 players sending a run a minute; one board read by 200 players", "Done on a computer (S7): <i>Server/loadtest/load.mjs</i> (Node.js). 100 players with 2 runs each and 200 readers of one board: 1,602 calls, no error, the slowest 95th percentile 482 ms (a burst of 100 new profiles at the same moment), the board 337 ms, a run 34 ms. <b>Not yet run against Render</b>: the aim there is no error and under 500 ms after the server is awake"],
        ["Game against server", "The real Windows game against the real service, after a night of sleep", "Playtest (section 14 of the Game Design Document)"]])}""")

    a(f"""<h3>18.1 What the hardening step (S7) found and added</h3>
<ul>
<li><b>A null character in a text caused 503.</b> A text with the character U+0000 (a name, a shop item code) made PostgreSQL refuse the value, and the server answered 503 as if the database were down. Now the body is refused with 422, and every "data exception" of PostgreSQL (class 22) is a 422 too, so a text that the database cannot store never looks like a failure of the server. A database that is not UTF-8 gave the same answer for letters outside its code page; it is a 422 now.</li>
<li><b>A name that ends with a new line was accepted by the server and refused by the database.</b> In .NET the end of a pattern with <i>$</i> matches before a last new line, in PostgreSQL it does not; <i>"abc\\n"</i> passed the check of the server and then made a 503. The four patterns (name, key, friend code, teacher code) now end with <i>\\z</i>.</li>
<li><b>Tests that were only possible with a real PostgreSQL.</b> PGlite (the small PostgreSQL that the tests used until now) runs one query stream at a time: calls that overlap give 503 and COPY does not work. All the tests of the server were run again on a real PostgreSQL 19 (241 pass), and the load test needs one.</li>
<li><b>Backup without pg_dump.</b> <i>Eden.Tools.Backup</i> writes every table as a CSV file inside one zip, in one snapshot (<i>REPEATABLE READ</i>, read only), so the game can go on. A restore empties the tables and loads the files in one transaction (a failed restore changes nothing), checks the scripts and the tables, and sets the counters of the numbers that the database gives. Tests: every table comes back with the same rows (checked by a checksum of the text of the rows), including a class name with quotes, a comma, a new line and Thai letters; a broken file changes nothing; the file has no player key. The file holds personal data: private, never in git.</li>
<li><b>Runs are kept for two years</b> (15.2): <i>ops/purge_old_runs.sql</i>, run by hand after a backup. The statistics, XP, coins and achievements stay; board entries that point to an old run go with it. Tested.</li>
<li><b>The demonstration:</b> <i>ops/demo_setup.mjs</i> prepares a teacher, a class, three students, a friendship, names on the boards and a ghost Duel in one command; <i>ops/keepalive.ps1</i> keeps the free service awake. Both were run against the published program and a real PostgreSQL.</li>
<li><b>Not tested:</b> the Docker image and Render itself; real concurrency of two runs of one player (the lock on the row of the player is the design, and the call tests do not overlap calls); the load against the service that real players will use.</li>
</ul>""")

    a(f"""<h2>19. Order of Work</h2>
<p>These steps replace the single line "Phase 2: Server and database" of the tracker. Each step ends with its tests passing and the service deployed.</p>
{table(["Step", "Result", "Depends on"],
       [["S1 Skeleton (<b>done</b> except the deployment)", "Solution, <i>/health</i>, <i>/health/db</i>, <i>/status</i>, the error shape, the Dockerfile, the migration runner. Written and tested on 18 December 2026: 38 unit and call tests, and 2 tests against a real PostgreSQL (PGlite as a server). Deploying to Render waits for the decision to create the Render resources", "-"],
        ["S2 Players (<b>done</b>)", "<i>POST /me</i> and the check of the player key, <i>/me</i>, name, teacher code, delete; the optional account (add, log in, log out, change password, reset by an administrator); rate limits; call tests. Written and tested on 18 December 2026: 99 server tests, of which 29 run against a real PostgreSQL (after S3: 154 and 40)", "S1"],
        ["S3 Content (<b>done</b>)", "The importer; the question bank in the database; <i>/content/questions</i>. Written and tested on 18 December 2026: 154 server tests in all, of which 40 run against a real PostgreSQL. 495 questions and 9 final programs are imported", "S1"],
        ["S4 Core and runs (<b>done</b>)", "<i>Eden.Core</i> (new, in <i>Eden_V2/Core</i>; version 1 stays untouched), the replay of a run, <i>POST /runs</i>, <i>GET /runs/{id}</i>, <i>POST /sync</i>, history, statistics, inventory, saves, the modes that open with the chapters, the shared fixtures. Written and tested on 18 December 2026: 88 tests of the Core and 173 of the server (59 against a real PostgreSQL). The modes that are checked are listed in section 9.1.1", "S2, S3"],
        ["S5 Online features 1 (<b>done</b>)", "Boards, Daily Challenge, shop, achievements. Written and tested on 18 December 2026: 117 tests of the Core (37 fixtures) and 194 of the server (80 against a real PostgreSQL). While testing, a real bug was found and fixed: a run sent with the time zone +07:00 (what the game sends) was refused by the database, which takes only UTC; the tests now send +07:00 too", "S4"],
        ["S6 Online features 2 (<b>done</b>)", "Friends, Duels, classes, administration. Written and tested on 18 December 2026: 140 tests of the Core (41 fixtures) and 220 of the server (106 against a real PostgreSQL), and 13 checks for migration 004. The run checker now checks the modes Duel and Class Mode; the Core has the rules of a Duel (winner, Elo step, Rook's side) and the draw of a fixed set; the achievements Duelist, Rival Friend and Teacher's Pet can be earned (27 of 30)", "S5"],
        ["S7 Hardening (<b>done</b> except the deployment)", "Load test, security tests, backup, the deployment notes, the demonstration setup. Written and tested on 19 December 2026: 140 tests of the Core and 241 of the server (all pass on a real PostgreSQL; 237 on PGlite, which cannot stream COPY). See 18.1. The server has still not been built with Docker or run on Render", "S6"]])}
<p>The online layer of the 2D game (phase 3 of the tracker) can begin after S2 and S4. The 3D slice (phase 4) does not need the server.</p>""")

    a(f"""<h2>20. Decisions and Open Decisions</h2>
<h3>20.1 Decided (18 December 2026)</h3>
<ol>
<li><b>Bangkok date and time.</b> The Daily Challenge, the "today" and "week" boards and the daily limits use Bangkok time (UTC+7). The server writes times with <i>+07:00</i>.</li>
<li><b>No account is needed to play; an account is optional.</b> Nobody has to sign up, choose a password or log in. A secret player key made by the game identifies the player. A player may add a username and a password later to recover the profile on another computer (section 5). Chosen on 18 December 2026 after the cost of "no accounts at all" (a lost save file loses the profile) was seen.</li>
<li><b>Lost passwords.</b> There is no e-mail, so there is no automatic recovery. A supervisor checks who the player is and an administrator sets a temporary password, which the player changes at once (sections 5.3 and 13). Accepted by the project owner on 18 December 2026.</li>
</ol>
<h3>20.2 Open</h3>
<ol>
<li><b>Coins from Duels and classes</b> <span class="tag">Proposal</span>. At most 3 rewarded Duel wins a Bangkok day; class runs give XP and no coins; ghost Duels give no rating change.</li>
<li><b>Boss Rush board score</b> <span class="tag">Proposal</span>. 20,000 minus 10 for each second plus 2,000 for each Bug left. Any formula works if higher is better.</li>
<li><b>Protecting the key on the computer</b> <span class="tag">Proposal</span>. Windows DPAPI would stop another Windows user, or a copied file, from reading the key. The cost is that copying the data folder would no longer move a player who has no account; a player with an account logs in instead.</li>
<li><b>A shared Core.</b> One folder of C# files used by the game and the server. It means the game's rules code must be moved out of Unity folders and kept free of Unity types. Accept?</li>
<li><b>Refused names.</b> A short list of refused words in the server's code. Who keeps the list, and should a supervisor be able to rename a player (an administrator call)?</li>
<li><b>Hosting plan.</b> When to move the database to a paid plan (before the first playtest with students, or only before the demonstration).</li>
<li><b>Argon2id library.</b> Konscious.Security.Cryptography.Argon2 works on the development computer (Windows) and its tests pass. It is plain C#, so it should work in the Docker image; this is confirmed on the first deploy.</li>
<li><b>Demonstration unlock.</b> The setting <i>Game__UnlockAll</i> opens every mode on the server. The game's test keys F7 to F12 stay as they are (rule of the project).</li>
<li><b>Player-facing text for a rejected run.</b> Suggested: "This result could not be verified, so it was not added to the leaderboards." (formal English)</li>
</ol>""")

    a(f"""<h2>21. Changes to Appendix B of the Game Design Document</h2>
<p>The first list of calls was a sketch. The design above changes it as follows. The Game Design Document is not rewritten; this section is the record.</p>
{table(["First list", "Now"],
       [["POST /daily/{{language}}/result", "Removed: the result is <i>POST /runs</i> with <i>dailyDate</i>"],
        ["POST /duels/{{id}}/result", "Removed: the result is <i>POST /runs</i> with <i>duelId</i>"],
        ["GET /duels/inbox", "<i>GET /duels?box=inbox</i> (also <i>sent</i> and <i>finished</i>)"],
        ["POST /auth/register, POST /auth/login, POST /auth/logout", "Changed. <b>No account is needed.</b> <i>POST /me</i> is the first contact, made by the game itself; an optional account is added with <i>POST /me/account</i>; <i>POST /auth/login</i> and <i>/auth/logout</i> only attach or remove the key of a computer. There is no register call and no token. <i>POST /me/teacher</i> uses a teacher code"],
        ["PUT /me/profile", "Kept, but only for the costume. The name changes with <i>PUT /me/name</i>"],
        ["POST /friends with a username", "Now a <b>friend code</b> (8 characters), because names are not unique"],
        ["GET /questions/version", "<i>GET /status</i> (the content version is one of its fields) and <i>GET /content/questions/{{language}}?since=</i>"],
        ["GET /classes/{{id}}/export", "Kept (CSV)"],
        ["-", "New: <i>POST /me</i>, <i>PUT /me/name</i>, <i>POST /me/account</i>, <i>PUT /me/password</i>, <i>POST /me/teacher</i>, <i>POST /sync</i>, <i>/shop</i> and <i>/shop/purchases</i>, <i>GET /me/inventory</i>, <i>GET /me/achievements</i>, accept and block for friends, close a class, leave a class, <i>/health</i>, <i>/status</i> and the administrator calls"]])}""")

    return "\n".join(s).replace("{{", "{").replace("}}", "}")


def main():
    css = st.CSS.replace("LOGO", st.uri_file(st.LOGO)) + """
  h2 { page-break-before: auto; margin-top: 20pt; }
  h2.first { page-break-before: always; margin-top: 0; }
  pre { background: #14182b; color: #e8e2cf; font-family: Consolas, monospace; font-size: 8.2pt; padding: 6pt 9pt; border-radius: 5pt; white-space: pre-wrap; page-break-inside: avoid; }
  figure.erd { margin: 8pt 0; text-align: center; page-break-inside: avoid; }
  figure.erd figcaption { color: #2e3763; font-size: 9pt; margin-top: 3pt; }
"""
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The Last Cipher of Eden - Version 2: Server Design</title>'
            f'<style>{css}</style></head><body><div class="bg"></div>{body()}</body></html>')
    edge = next((p for p in st.EDGE if os.path.exists(p)), None)
    if not edge:
        raise SystemExit("Microsoft Edge was not found.")
    work = tempfile.mkdtemp(prefix="eden_srv_")
    try:
        page_path = os.path.join(work, "server.html")
        open(page_path, "w", encoding="utf-8").write(page)
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={os.path.join(work, 'profile')}", f"--print-to-pdf={PDF}",
                        "file:///" + page_path.replace("\\", "/")], capture_output=True, timeout=240)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"written {os.path.basename(PDF)} ({os.path.getsize(PDF) // 1024} KB)")


if __name__ == "__main__":
    main()
