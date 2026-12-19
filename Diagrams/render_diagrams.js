// Draws the diagrams of ../Eden_Design_Diagrams.md as PNG pictures in ./png, using Mermaid and Microsoft Edge
// (already on Windows). The Mermaid code is read from the .md file, so the pictures always match it.
//
//   01, seq_01 to seq_17, 06 to 08  the diagrams of the .md file (use case, one sequence diagram for each use case, activity, class)
//   09 to 13  the whole-game activity diagram cut into its five stages (./views/*.mmd), big enough to read
//   14 to 18  the two class diagrams cut into focused views; they are made from the .md file too: each view takes
//             some classes with all their members, and the other classes it needs as plain boxes
//
// Usage (inside this Diagrams folder):  node render_diagrams.js
const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

const MD = path.join(__dirname, "..", "Eden_Design_Diagrams.md");
const EDGE = ["C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe"].find((p) => fs.existsSync(p));
if (!EDGE) throw new Error("Microsoft Edge was not found.");

const SEQ_NAMES = ["start_adventure", "view_how_to_play", "read_story_and_briefing", "choose_language", "answer_question",
  "view_question_warning", "use_hint", "receive_map_reward", "fix_final_program", "watch_story_scene", "pause_game", "resume_game",
  "leave_adventure", "turn_sound_on_or_off", "try_again", "return_to_main_menu", "exit_game"];   // one for each use case UC1 to UC17
const MASTER_NAMES = ["01_use_case",
  ...SEQ_NAMES.map((n, i) => "seq_" + String(i + 1).padStart(2, "0") + "_" + n),
  "06_activity_whole_game", "07_class_game_rules", "08_class_screens"];

// ---------- class views ----------
// from: index (0 or 1) of the class diagram in the .md file (0 = game rules, 1 = screens)
const CLASS_VIEWS = [
  { name: "14_class_a_session", from: 0, dir: "TB",
    full: ["GameSession", "GameRules", "AnswerResult", "BugCell", "CountdownTimer", "GameState"],
    plain: ["QuestionBank", "FinalChallenge"] },
  { name: "15_class_b_questions", from: 0, dir: "TB",
    full: ["QuestionBank", "QuestionSet", "Question", "FinalChallenge", "FinalChallengeData", "ProgramError",
      "Language", "Difficulty", "QuestionType", "FixResult"],
    plain: ["GameSession"] },
  { name: "16_class_c_manager", from: 1, dir: "TB",
    full: ["GameManager", "QuestionLoader", "UIManager", "PauseUI", "BriefingScene", "AudioManager", "SoundToggle"],
    plain: ["GameSession", "Sfx"] },
  { name: "17_class_d_screens", from: 1, dir: "TB",
    full: ["QuestionUI", "ReactionUI", "MapWalker", "FinalUI", "BossWatcher"],
    plain: ["GameManager", "UIManager", "StoryUI", "GameText"] },
  { name: "18_class_e_story", from: 1, dir: "TB",
    full: ["StoryUI", "Beat", "IdleMotion", "PopIn", "ShooSpider"],
    plain: ["AudioManager", "GameText"] },
];

function parseClassDiagram(code) {
  const blocks = {};
  const rest = code.replace(/\n {4}class (\w+) \{\n([\s\S]*?)\n {4}\}/g, (_, name, body) => { blocks[name] = body; return ""; });
  const relations = [];
  rest.split("\n").forEach((line) => {
    const t = line.trim();
    if (!t || t === "classDiagram" || t.startsWith("direction")) return;
    const bare = t.match(/^class (\w+)$/);
    if (bare) { blocks[bare[1]] = blocks[bare[1]] || ""; return; }
    const m = t.match(/^(\w+)\s+(?:"[^"]*"\s+)?[<|*o.\-]+[>|*o.\-]*\s+(?:"[^"]*"\s+)?(\w+)/);
    if (m) relations.push({ a: m[1], b: m[2], line: "    " + t });
  });
  return { blocks, relations };
}

function classView(spec, diagrams) {
  const { blocks, relations } = parseClassDiagram(diagrams[spec.from]);
  const names = [...spec.full, ...spec.plain];
  const out = ["classDiagram", "    direction " + spec.dir, ""];
  for (const n of names) {
    if (!(n in blocks)) {
      // a class that the diagram only mentions in a relationship (like GameSession in the screens diagram)
      if (spec.full.includes(n)) throw new Error(`Class ${n} is not in class diagram ${spec.from + 1}`);
      out.push(`    class ${n}`);
      continue;
    }
    if (spec.full.includes(n)) {
      out.push(blocks[n] === "" ? `    class ${n}` : `    class ${n} {\n${blocks[n]}\n    }`);
    } else {
      const stereo = blocks[n].split("\n").map((l) => l.trim()).find((l) => l.startsWith("<<"));
      out.push(stereo ? `    class ${n} {\n        ${stereo}\n    }` : `    class ${n}`);
    }
  }
  out.push("");
  relations.filter((r) => names.includes(r.a) && names.includes(r.b)).forEach((r) => out.push(r.line));
  return out.join("\n") + "\n";
}

// ---------- drawing ----------
const md = fs.readFileSync(MD, "utf8").replace(/\r\n/g, "\n");
const masters = [...md.matchAll(/```mermaid\n([\s\S]*?)```/g)].map((m) => m[1]);
if (masters.length !== MASTER_NAMES.length) throw new Error(`Expected ${MASTER_NAMES.length} diagrams, found ${masters.length}.`);
const classMasters = masters.filter((c) => c.startsWith("classDiagram"));

const jobs = masters.map((code, i) => ({ name: MASTER_NAMES[i], code }));
fs.readdirSync(path.join(__dirname, "views")).filter((f) => f.endsWith(".mmd")).sort().forEach((f, i) => {
  jobs.push({ name: String(9 + i).padStart(2, "0") + "_" + f.replace(/\.mmd$/, ""), code: fs.readFileSync(path.join(__dirname, "views", f), "utf8") });
});
CLASS_VIEWS.forEach((v) => jobs.push({ name: v.name, code: classView(v, classMasters) }));

const tmp = path.join(__dirname, "_tmp");
fs.mkdirSync(tmp, { recursive: true });
fs.mkdirSync(path.join(__dirname, "png"), { recursive: true });
fs.writeFileSync(path.join(tmp, "puppeteer.json"), JSON.stringify({ executablePath: EDGE, headless: true, args: ["--no-sandbox", "--disable-gpu"] }));

function config(job) {
  const flow = { useMaxWidth: false, htmlLabels: true, nodeSpacing: 35, rankSpacing: 28, padding: 10, curve: job.name.startsWith("01_") ? "linear" : "basis" };
  return {
    theme: "neutral", securityLevel: "loose", themeVariables: { fontFamily: "Calibri, Arial, sans-serif" },
    flowchart: flow,
    class: { useMaxWidth: false },
    sequence: { useMaxWidth: false, wrap: true, mirrorActors: false, actorMargin: 60, width: 200, height: 44, boxMargin: 8, boxTextMargin: 6,
      noteMargin: 8, messageMargin: 42, diagramMarginX: 10, diagramMarginY: 10 },
  };
}

const mmdc = path.join(__dirname, "node_modules", "@mermaid-js", "mermaid-cli", "src", "cli.js");
const only = process.argv[2];   // optional: render only the jobs whose name contains this text
for (const job of jobs) {
  if (only && !job.name.includes(only)) continue;
  fs.writeFileSync(path.join(tmp, job.name + ".mmd"), job.code);
  fs.writeFileSync(path.join(tmp, job.name + ".json"), JSON.stringify(config(job)));
  const r = spawnSync(process.execPath, [mmdc, "-i", path.join(tmp, job.name + ".mmd"), "-o", path.join(__dirname, "png", job.name + ".png"),
    "-b", "white", "-c", path.join(tmp, job.name + ".json"), "-p", path.join(tmp, "puppeteer.json"), "-s", "3", "-w", "2200"], { encoding: "utf8" });
  if (r.status !== 0) { console.error(job.code, r.stdout, r.stderr); throw new Error("Diagram " + job.name + " failed"); }
  console.log("drawn", job.name);
}
fs.rmSync(tmp, { recursive: true, force: true });
