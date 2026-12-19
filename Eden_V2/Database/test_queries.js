// Runs the main queries of queries.sql against sample data in PGlite. Run: node test_queries.js
const fs = require('fs');
const path = require('path');
let passed = 0, failed = 0;
const ok = (n, c, x = '') => { if (c) passed++; else { failed++; console.log('  FAIL: ' + n + ' ' + x); } };

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  for (const f of ['schema_postgres.sql', 'seed_postgres.sql']) await db.exec(fs.readFileSync(path.join(__dirname, f), 'utf8'));
  const sql = fs.readFileSync(path.join(__dirname, 'queries.sql'), 'utf8');
  const parts = sql.split(/\n(?=-- Q\d+\.)/).filter((p) => /^-- Q\d+\./.test(p));
  const Q = {};
  for (const p of parts) Q[parseInt(p.match(/^-- Q(\d+)\./)[1], 10)] = p;
  const q = async (s, a) => (await db.query(s, a)).rows;

  const id = {};
  for (const n of ['ann', 'ben', 'cat']) {
    id[n] = (await q(`INSERT INTO players (name, friend_code, coins) VALUES ($1, upper(substr(md5($1 || 'f'), 1, 8)), 100) RETURNING id`, [n]))[0].id;
  }
  await q(`INSERT INTO players (name, friend_code, role) VALUES ('tom', 'TOMTOM01', 'teacher')`);
  // ten questions in two topics of language 1, region 1
  for (let i = 1; i <= 40; i++) {
    await q(`INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version)
             VALUES (1, $1::integer, 1, $2::integer, 'quick', 'Question ' || ($1::integer)::text, '["a","b"]', '0', 'e', 1)`, [i, i % 2 ? 2 : 3]);
  }
  const qs = (await q(`SELECT id, topic_id FROM questions ORDER BY id`));
  const run = async (rid, player, score, mode = 3, band = 1) => {
    await q(`INSERT INTO runs (id, player_id, mode_id, language_id, band, started_at, finished_at, result, score, client_version, verified)
             VALUES ($1, $2, $3, 1, $4, now() - interval '2 minutes', now(), 'finished', $5, '2.0.0', true)`, [rid, player, mode, band, score]);
  };
  const r1 = '00000000-0000-0000-0000-000000000001', r2 = '00000000-0000-0000-0000-000000000002', r3 = '00000000-0000-0000-0000-000000000003';
  await run(r1, id.ann, 500); await run(r2, id.ben, 800); await run(r3, id.ann, 900);
  // ann answered 12 questions of topic 2: 3 right, and 12 of topic 3: 9 right
  let seq = 1;
  for (let i = 0; i < 12; i++) await q(`INSERT INTO run_answers (run_id, seq, question_id, is_correct, time_ms) VALUES ($1, $2, $3, $4, 3000)`, [r1, seq++, qs.filter((x) => x.topic_id === 2)[i].id, i < 3]);
  for (let i = 0; i < 12; i++) await q(`INSERT INTO run_answers (run_id, seq, question_id, is_correct, time_ms) VALUES ($1, $2, $3, $4, 2000)`, [r1, seq++, qs.filter((x) => x.topic_id === 3)[i].id, i < 9]);

  await db.query(Q[1], [r1]);
  const ts = await q(`SELECT topic_id, answered, correct FROM topic_stats WHERE player_id = $1 ORDER BY topic_id`, [id.ann]);
  ok('Q1 writes two topic rows', ts.length === 2 && ts[0].answered === 12 && ts[0].correct === 3 && ts[1].correct === 9, JSON.stringify(ts));
  await db.query(Q[1], [r1]);
  ok('Q1 adds to the numbers the second time', (await q(`SELECT answered FROM topic_stats WHERE topic_id = 2`))[0].answered === 24);

  await db.query(Q[2], [r1]); await db.query(Q[2], [r3]); await db.query(Q[2], [r1]);
  ok('Q2 keeps only the best score of the player (900, not 500)', (await q(`SELECT score FROM leaderboard_best WHERE player_id = $1`, [id.ann]))[0].score === 900);
  await db.query(Q[2], [r2]);
  const board = await q(Q[3].replace(/^-- .*\n/gm, ''), ['time_attack', 'python', 1]);
  ok('Q3 shows ann first and ben second', board.length === 2 && board[0].name === 'ann' && Number(board[0].position) === 1 && board[1].name === 'ben', JSON.stringify(board));
  const q4 = Q[4].replace(/^--.*\n/gm, '');
  const todayDate = (await q(`SELECT bangkok_today()::text AS d`))[0].d;
  const today = await q(q4, [3, 1, 1, todayDate]);
  ok('Q4 shows the best run of each player today', today.length === 2 && today[0].score === 900, JSON.stringify(today));
  // the day starts at 00:00 in Bangkok (17:00 UTC of the day before): 16:59 UTC is still the 17th, 17:01 UTC is already the 18th
  await q(`INSERT INTO runs (id, player_id, mode_id, language_id, band, started_at, finished_at, result, score, client_version, verified) VALUES
           ('00000000-0000-0000-0000-0000000000a1', $1, 4, 1, 0, '2026-12-17T16:50:00Z', '2026-12-17T16:59:00Z', 'finished', 111, '2.0.0', true),
           ('00000000-0000-0000-0000-0000000000a2', $2, 4, 1, 0, '2026-12-17T17:00:00Z', '2026-12-17T17:01:00Z', 'finished', 222, '2.0.0', true)`, [id.ann, id.ben]);
  const day18 = await q(q4, [4, 1, 0, '2026-12-18']);
  ok('Q4 counts a run of 00:01 Bangkok in the new day and a run of 23:59 Bangkok in the old day', day18.length === 1 && day18[0].name === 'ben', JSON.stringify(day18));
  const day17 = await q(q4, [4, 1, 0, '2026-12-17']);
  ok('Q4 for the 17th shows both runs', day17.length === 2, JSON.stringify(day17));
  await q(`INSERT INTO friend_links (player_id, friend_id, status) VALUES ($1, $2, 'accepted')`, [id.cat, id.ben]);
  await q(`INSERT INTO runs (id, player_id, mode_id, language_id, band, started_at, result, score, client_version, verified) VALUES ('00000000-0000-0000-0000-000000000004', $1, 3, 1, 1, now(), 'finished', 100, '2.0.0', true)`, [id.cat]);
  await db.query(Q[2], ['00000000-0000-0000-0000-000000000004']);
  const fr = await q(Q[5].replace(/^-- .*\n/gm, ''), [3, 1, 1, id.cat]);
  ok('Q5 shows cat and her friend ben, not ann', fr.length === 2 && fr.map((x) => x.name).sort().join() === 'ben,cat', JSON.stringify(fr));
  const weak = await q(Q[6].replace(/^-- .*\n/gm, ''), [id.ann, 1]);
  ok('Q6 finds the weakest topic (variables, 25 percent)', weak.length === 1 && weak[0].topic === 'variables' && Number(weak[0].accuracy_percent) === 25, JSON.stringify(weak));
  const draw = await q(Q[7].replace(/^-- .*\n/gm, ''), [1, 1, id.ann]);
  ok('Q7 draws 24 different questions', draw.length === 24 && new Set(draw.map((x) => x.id)).size === 24, String(draw.length));

  const teacher = (await q(`SELECT id FROM players WHERE name = 'tom'`))[0].id;
  const cls = (await q(`INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to) VALUES ($1, 'CLS001', 'DTI413', 1, 1, 2) RETURNING id`, [teacher]))[0].id;
  await q(`INSERT INTO class_members VALUES ($1, $2)`, [cls, id.ann]);
  await q(`UPDATE runs SET class_id = $1 WHERE id = $2`, [cls, r1]);
  const rows = await q(Q[9].replace(/^-- .*\n/gm, ''), [cls]);
  ok('Q9 shows ann with her answers and accuracy', rows.length === 1 && Number(rows[0].answers) === 24 && Number(rows[0].accuracy_percent) === 50, JSON.stringify(rows));
  const hard = await q(Q[10].replace(/^-- .*\n/gm, ''), [cls]);
  ok('Q10 lists the questions missed most', hard.length === 10 && Number(hard[0].correct_percent) === 0, JSON.stringify(hard[0]));

  await db.query(Q[11].replace(/^-- .*\n/gm, ''), [id.ben, 3, 60]);
  const after = await q(`SELECT coins FROM players WHERE id = $1`, [id.ben]);
  const inv = await q(`SELECT quantity FROM inventory WHERE player_id = $1 AND item_id = 3`, [id.ben]);
  const pur = await q(`SELECT price_paid FROM purchases WHERE player_id = $1`, [id.ben]);
  ok('Q11 buys a Shield: coins 100 to 40, one item, one record', after[0].coins === 40 && inv[0].quantity === 1 && pur.length === 1);
  await db.query(Q[11].replace(/^-- .*\n/gm, ''), [id.ben, 3, 60]);
  const again = await q(`SELECT coins FROM players WHERE id = $1`, [id.ben]);
  ok('Q11 refuses a purchase the player cannot pay (still 40 coins, no second record)', again[0].coins === 40 && (await q(`SELECT count(*)::int AS n FROM purchases WHERE player_id = $1`, [id.ben]))[0].n === 1);

  console.log(`\n${passed} checks passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
