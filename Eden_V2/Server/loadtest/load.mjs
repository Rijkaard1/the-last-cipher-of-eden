// Load test of the Eden server (section 18 of the server design): "100 players sending a run a minute; one board read by 200 players".
// The aim: no error, and an answer under 500 ms (95% of the calls) once the server is awake.
//
//   node load.mjs                                    (against http://localhost:8080/api/v1)
//   BASE=https://eden-server.onrender.com/api/v1 PLAYERS=100 READERS=200 node load.mjs
//
// Settings (environment variables):
//   BASE           the address of the API, with /api/v1               default http://localhost:8080/api/v1
//   PLAYERS        players that send runs                               default 100
//   RUNS_EACH      runs that each player sends (one every INTERVAL_MS)  default 1
//   INTERVAL_MS    the time between the runs of one player              default 60000 (a run a minute); the first run of each player starts at a random moment inside it
//   READERS        players that read the board                          default 200
//   READS_EACH     board reads of each reader                           default 3
//   LANGUAGE       the language to play                                 default python (must be released, or the server must have Game__UnlockAll=true)
//   MAX_P95_MS     the limit for the 95th percentile of every call      default 500
//
// The test makes new players and runs on the server that it is aimed at: use a test server, not the one with real players.
// For the server on a computer, raise the limits of an address (one address makes all the calls), for example:
//   RateLimits__ProfileCreatePerHour=100000 RateLimits__PlayerPerMinute=100000 RateLimits__AnonymousPerMinute=100000 RateLimits__RunsPerMinute=100000 Game__UnlockAll=true
// Needs Node.js 18 or newer. No package is needed.

import { randomBytes, randomUUID } from 'node:crypto';

const BASE = (process.env.BASE ?? 'http://localhost:8080/api/v1').replace(/\/$/, '');
const PLAYERS = Number(process.env.PLAYERS ?? 100);
const RUNS_EACH = Number(process.env.RUNS_EACH ?? 1);
const INTERVAL_MS = Number(process.env.INTERVAL_MS ?? 60000);
const READERS = Number(process.env.READERS ?? 200);
const READS_EACH = Number(process.env.READS_EACH ?? 3);
const LANGUAGE = process.env.LANGUAGE ?? 'python';
const MAX_P95_MS = Number(process.env.MAX_P95_MS ?? 500);

const samples = new Map();      // name -> { times: [], statuses: Map }
const failures = [];            // what went wrong, with the text of the first ones

function newKey() { return randomBytes(32).toString('base64url'); }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function call(name, method, path, key, body, expected = [200, 201]) {
  const started = performance.now();
  let status = 0, json = null;
  try {
    const response = await fetch(BASE + path, {
      method,
      headers: { 'X-Client-Version': '2.0.0', ...(key ? { Authorization: 'Bearer ' + key } : {}), ...(body ? { 'Content-Type': 'application/json' } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    status = response.status;
    const text = await response.text();
    try { json = text ? JSON.parse(text) : null; } catch { json = null; }
  } catch (e) {
    status = 0;   // the network failed
    json = { code: String(e.cause?.code ?? e.message) };
  }
  const entry = samples.get(name) ?? { times: [], statuses: new Map() };
  entry.times.push(performance.now() - started);
  entry.statuses.set(status, (entry.statuses.get(status) ?? 0) + 1);
  samples.set(name, entry);
  if (!expected.includes(status)) failures.push(`${name}: ${method} ${path} gave ${status} ${json?.code ?? ''}`);
  return { status, json };
}

function percentile(sorted, p) { return sorted.length ? sorted[Math.min(sorted.length - 1, Math.ceil((p / 100) * sorted.length) - 1)] : 0; }

// ---- the questions, with their right answers (a real game has them in its files)
async function loadQuestions() {
  const { status, json } = await call('GET /content/questions', 'GET', `/content/questions/${LANGUAGE}?since=0`, null, null);
  if (status !== 200) throw new Error(`The questions of ${LANGUAGE} cannot be read (${status}). Release the language, or start the server with Game__UnlockAll=true.`);
  const byRegion = new Map();
  for (const q of json.questions) {
    const right = q.correctOrder ?? q.correctIndex;
    if (!byRegion.has(q.region)) byRegion.set(q.region, []);
    byRegion.get(q.region).push({ id: q.id, right });
  }
  return byRegion;
}

/** The answers of a run: the questions that are given, answered rightly, each in ms milliseconds. */
function answers(questions, ms) {
  return questions.map((q, i) => ({ seq: i + 1, questionId: q.id, given: q.right, timeMs: ms, usedHint: false }));
}

function runBody(mode, extra, list, ms) {
  const seconds = Math.ceil((list.length * ms) / 1000) + 10;
  const finished = new Date();
  const started = new Date(finished.getTime() - seconds * 1000);
  return { id: randomUUID(), mode, language: LANGUAGE, result: 'finished', clientVersion: '2.0.0', contentVersion: 1, startedAt: started.toISOString(), finishedAt: finished.toISOString(), answers: answers(list, ms), ...extra };
}

async function player(index, questions) {
  const key = newKey();
  const created = await call('POST /me', 'POST', '/me', key, { name: 'Load' + randomBytes(5).toString('hex') }, [201]);
  if (created.status !== 201) return;
  await sleep(Math.random() * Math.min(INTERVAL_MS, 60000));
  for (let round = 0; round < RUNS_EACH; round++) {
    const started = performance.now();
    // a Time Attack run of band 1: five answers of 36 seconds are the three minutes of the clock; it goes on the board
    const region1 = questions.get(1) ?? [];
    if (region1.length < 5) { failures.push('The language has fewer than 5 questions in region 1.'); return; }
    const run = runBody('time_attack', { band: 1, regionId: null }, region1.slice(0, 5), 36000);
    const result = await call('POST /runs (Time Attack)', 'POST', '/runs', key, run, [201]);
    if (result.json?.status !== 'verified') failures.push(`A run was not verified: ${result.json?.status} ${result.json?.rejectReason ?? ''}`);
    await call('GET /me', 'GET', '/me', key, null, [200]);
    await call('GET /me/history', 'GET', '/me/history', key, null, [200]);
    if (round + 1 < RUNS_EACH) await sleep(Math.max(0, INTERVAL_MS - (performance.now() - started)));
  }
  // the Daily Challenge (one for each player and day)
  const daily = await call('GET /daily', 'GET', `/daily/${LANGUAGE}`, key, null, [200]);
  if (daily.status === 200) {
    const all = [...questions.values()].flat();
    const list = daily.json.questionIds.map((id) => all.find((q) => q.id === id)).filter(Boolean);
    if (list.length === daily.json.questionIds.length) {
      const run = runBody('daily', { dailyDate: daily.json.date, regionId: null }, list, 5000);
      const result = await call('POST /runs (Daily)', 'POST', '/runs', key, run, [201]);
      if (result.json?.status !== 'verified') failures.push(`A Daily run was not verified: ${result.json?.status} ${result.json?.rejectReason ?? ''}`);
    }
  }
  await call('GET /friends', 'GET', '/friends', key, null, [200]);
}

async function reader() {
  const key = newKey();
  for (let i = 0; i < READS_EACH; i++) {
    await call('GET /leaderboards (one board)', 'GET', `/leaderboards/time_attack/${LANGUAGE}?band=1`, null, null, [200]);
    await sleep(50 + Math.random() * 200);
  }
}

async function main() {
  console.log(`Load test of ${BASE}: ${PLAYERS} players (${RUNS_EACH} run(s) each, one every ${INTERVAL_MS / 1000} s), ${READERS} readers of one board (${READS_EACH} reads each)`);
  const health = await call('GET /health', 'GET', '/health', null, null, [200]);
  if (health.status !== 200) { console.error('The server does not answer /health.'); process.exit(2); }
  const questions = await loadQuestions();

  const started = performance.now();
  await Promise.all([
    ...Array.from({ length: PLAYERS }, (_, i) => player(i, questions)),
    ...Array.from({ length: READERS }, () => reader()),
  ]);
  const seconds = (performance.now() - started) / 1000;

  console.log(`\nDone in ${seconds.toFixed(1)} s\n`);
  console.log('call'.padEnd(34) + 'calls'.padStart(7) + 'p50'.padStart(8) + 'p95'.padStart(8) + 'max'.padStart(8) + '   statuses');
  let worst = 0, total = 0, bad = 0;
  for (const [name, { times, statuses }] of [...samples].sort()) {
    const sorted = [...times].sort((a, b) => a - b);
    const p95 = percentile(sorted, 95);
    worst = Math.max(worst, p95);
    total += sorted.length;
    console.log(name.padEnd(34) + String(sorted.length).padStart(7) + percentile(sorted, 50).toFixed(0).padStart(8) + p95.toFixed(0).padStart(8) + sorted.at(-1).toFixed(0).padStart(8) + '   ' + [...statuses].map(([s, n]) => `${s}:${n}`).join(' '));
  }
  bad = failures.length;
  console.log(`\n${total} calls, ${bad} problem(s), slowest 95th percentile ${worst.toFixed(0)} ms (limit ${MAX_P95_MS} ms)`);
  for (const f of [...new Set(failures)].slice(0, 10)) console.log('  - ' + f);
  if (bad > 0 || worst > MAX_P95_MS) { console.log('RESULT: not passed'); process.exit(1); }
  console.log('RESULT: passed');
}

main().catch((e) => { console.error(e.message); process.exit(2); });
