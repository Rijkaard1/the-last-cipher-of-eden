// Prepares the server for the demonstration: a teacher with a class, three students, a friendship, some runs on the boards.
//
//   ADMIN_KEY=<the key of an administrator> BASE=https://eden-server.onrender.com/api/v1 node demo_setup.mjs
//
// ADMIN_KEY is the player key of a player whose role was set to admin by one SQL statement (see DEPLOYMENT.md, step "The first administrator").
// The server must have Game__UnlockAll=true (every mode open) and the language released, or the runs are refused.
// The script writes demo_players.local.json (the keys of the demo players: secret, not in git) and prints what to show.
// It can be run again: it makes new demo players each time (names Demo..._<random>), so use it once before the demonstration.
// Needs Node.js 18 or newer.

import { randomBytes, randomUUID } from 'node:crypto';
import { writeFileSync } from 'node:fs';

const BASE = (process.env.BASE ?? 'http://localhost:8080/api/v1').replace(/\/$/, '');
const ADMIN_KEY = process.env.ADMIN_KEY;
const LANGUAGE = process.env.LANGUAGE ?? 'python';
if (!ADMIN_KEY) { console.error('Set ADMIN_KEY to the key of an administrator.'); process.exit(2); }

const newKey = () => randomBytes(32).toString('base64url');
const suffix = randomBytes(2).toString('hex');

async function call(method, path, key, body, expected = [200, 201, 204]) {
  const response = await fetch(BASE + path, {
    method,
    headers: { 'X-Client-Version': '2.0.0', ...(key ? { Authorization: 'Bearer ' + key } : {}), ...(body ? { 'Content-Type': 'application/json' } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await response.text();
  const json = text ? JSON.parse(text) : null;
  if (!expected.includes(response.status)) throw new Error(`${method} ${path} gave ${response.status} ${json?.code ?? ''} ${json?.detail ?? json?.title ?? ''}`);
  return json;
}

async function newPlayer(name, role) {
  const key = newKey();
  const me = await call('POST', '/me', key, { name });
  return { key, id: me.id, name, friendCode: me.friendCode };
}

function answersFor(questions, ids, ms, right = true) {
  return ids.map((id, i) => {
    const q = questions.get(id);
    return { seq: i + 1, questionId: id, given: right ? q.right : (typeof q.right === 'number' ? (q.right + 1) % 2 : [...q.right].reverse()), timeMs: ms, usedHint: false };
  });
}

function runBody(mode, extra, answers, ms) {
  const finished = new Date();
  const started = new Date(finished.getTime() - (answers.length * ms / 1000 + 10) * 1000);
  return { id: randomUUID(), mode, language: LANGUAGE, result: 'finished', clientVersion: '2.0.0', contentVersion: 1, startedAt: started.toISOString(), finishedAt: finished.toISOString(), answers, ...extra };
}

const content = await call('GET', `/content/questions/${LANGUAGE}?since=0`, null, null, [200]);
const questions = new Map(content.questions.map((q) => [q.id, { region: q.region, right: q.correctOrder ?? q.correctIndex }]));
const region1 = content.questions.filter((q) => q.region === 1).map((q) => q.id);
if (region1.length < 5) throw new Error('The language has fewer than 5 questions in region 1.');

// 1. a teacher code from the administrator, and a teacher
const code = await call('POST', '/admin/teacher-codes', ADMIN_KEY);
const teacher = await newPlayer('DemoTeacher_' + suffix);
await call('POST', '/me/teacher', teacher.key, { code: code.code });

// 2. three students, and two of them are friends
const students = [];
for (let i = 1; i <= 3; i++) students.push(await newPlayer(`DemoStudent${i}_${suffix}`));
await call('POST', '/friends', students[0].key, { friendCode: students[1].friendCode });
await call('POST', `/friends/${students[0].friendCode}/accept`, students[1].key);

// 3. a class of 5 questions from chapters 1 to 2; the students join and play it (the first one makes mistakes)
const cls = await call('POST', '/classes', teacher.key, { name: 'Demo class', language: LANGUAGE, regionFrom: 1, regionTo: 2, questionCount: 5 });
for (const [i, s] of students.entries()) {
    await call('POST', '/classes/join', s.key, { code: cls.code });
    await call('POST', '/runs', s.key, runBody('class', { classId: cls.id }, answersFor(questions, cls.questionIds, 6000 + i * 2000, i !== 0), 6000));
}

// 4. every student plays Time Attack (band 1) and the Daily Challenge, so that the boards have names
for (const [i, s] of students.entries()) {
    const ids = region1.slice(0, 5);
    await call('POST', '/runs', s.key, runBody('time_attack', { band: 1 }, answersFor(questions, ids, 36000 - i, true), 36000));
    const daily = await call('GET', `/daily/${LANGUAGE}`, s.key, null, [200]);
    await call('POST', '/runs', s.key, runBody('daily', { dailyDate: daily.date }, answersFor(questions, daily.questionIds, 5000 + i * 1000, true), 5000));
}

// 5. a Duel against the ghost of Rook for the first student (the Duels open after chapter 4, or with Game__UnlockAll)
let duel = null;
try {
    const made = await call('POST', '/duels', students[0].key, { language: LANGUAGE, band: 1 });
    await call('POST', '/runs', students[0].key, runBody('duel', { duelId: made.id }, answersFor(questions, made.questionIds, 5000, true), 5000));
    duel = made.id;
} catch (e) { console.log('Duel skipped: ' + e.message); }

writeFileSync('demo_players.local.json', JSON.stringify({ base: BASE, teacher, students, class: { id: cls.id, code: cls.code } }, null, 2));
console.log(`
The demonstration is prepared on ${BASE}

  Teacher   ${teacher.name}   friend code ${teacher.friendCode}
  Class     "${cls.name}"   code ${cls.code}   (a new player joins with this code; the teacher sees the results)
  Students  ${students.map((s) => `${s.name} (${s.friendCode})`).join('\n            ')}
  Friends   ${students[0].name} and ${students[1].name}
  Boards    Time Attack band 1, and the Daily Challenge of today, have the three students
  Duel      ${duel ? 'one ghost Duel was played by ' + students[0].name : 'none'}

The keys of these players are in demo_players.local.json (secret, not in git).
`);
