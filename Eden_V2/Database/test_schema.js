// Tests schema_postgres.sql and seed_postgres.sql with PGlite (PostgreSQL in WebAssembly).
// Run:  npm install   then   node test_schema.js
// It loads both files, adds sample data, and checks that good data is accepted and bad data is refused.
const fs = require('fs');
const path = require('path');

let passed = 0, failed = 0;
function ok(name, cond, extra = '') { if (cond) { passed++; } else { failed++; console.log('  FAIL: ' + name + ' ' + extra); } }

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  await db.exec(fs.readFileSync(path.join(__dirname, 'schema_postgres.sql'), 'utf8'));
  await db.exec(fs.readFileSync(path.join(__dirname, 'seed_postgres.sql'), 'utf8'));
  const q = async (sql, params) => (await db.query(sql, params)).rows;
  // a bad row must be refused by a rule of the database (code 23xxx or a RAISE), not by a mistake in the SQL itself
  const fails = async (name, sql, params) => {
    try { await db.query(sql, params); ok(name + ' (should be refused)', false); }
    catch (e) { ok(name + ' [' + e.code + ']', /^23|^P0001$/.test(e.code || ''), e.message); }
  };
  const works = async (name, sql, params) => { try { await db.query(sql, params); ok(name, true); } catch (e) { ok(name, false, e.message); } };

  console.log('Seed data');
  for (const [t, n] of [['ranks', 8], ['languages', 9], ['regions', 8], ['modes', 9], ['topics', 29], ['items', 12], ['achievements', 30], ['content_versions', 1]]) {
    const r = await q(`SELECT count(*)::int AS n FROM ${t}`);
    ok(`${t} has ${n} rows`, r[0].n === n, `found ${r[0].n}`);
  }

  console.log('Sample data');
  const ids = {};
  for (const [name, role] of [['alice', 'player'], ['bob', 'player'], ['tina', 'teacher']]) {
    const r = await q(`INSERT INTO players (name, friend_code, role) VALUES ($1, upper(substr(md5($1 || 'f'), 1, 8)), $2) RETURNING id`, [name, role]);
    ids[name] = r[0].id;
    await q(`INSERT INTO player_keys (key_hash, player_id) VALUES (md5($1) || md5($1 || 'k'), $2)`, [name, ids[name]]);
  }
  ok('three players created, with no account, e-mail or password (each computer has a key)', Object.keys(ids).length === 3);
  await works('a costume can be worn', `UPDATE players SET costume_id = 10 WHERE id = $1`, [ids.alice]);
  await db.query(`INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version)
                  VALUES (1, 1, 1, 2, 'multiple_choice', 'Which function prints?', '["echo()","print()"]', '1', 'print() displays text.', 1)`);
  await db.query(`INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, correct, explanation, content_version)
                  VALUES (1, 2, 3, 28, 'order_lines', 'Put in order', '[2,1,0]', 'A value must exist first.', 1)`);
  const qid = (await q(`SELECT id FROM questions WHERE source_id = 1`))[0].id;

  const runId = '11111111-1111-1111-1111-111111111111';
  await works('a run is saved', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, finished_at, result, score, bugs_at_end, client_version, verified)
     VALUES ($1, $2, 3, 1, now() - interval '3 minutes', now(), 'finished', 1200, 1, '2.0.0', true)`, [runId, ids.alice]);
  await works('an answer is saved', `INSERT INTO run_answers (run_id, seq, question_id, given, is_correct, time_ms, points) VALUES ($1, 1, $2, '1', true, 4200, 130)`, [runId, qid]);
  await works('the best score is saved', `INSERT INTO leaderboard_best (mode_id, language_id, band, player_id, score, run_id, achieved_at) VALUES (3, 1, 1, $1, 1200, $2, now())`, [ids.alice, runId]);
  await q(`INSERT INTO runs (id, player_id, mode_id, language_id, started_at, result, score, client_version, verified) VALUES ('22222222-2222-2222-2222-222222222222', $1, 3, 1, now(), 'finished', 900, '2.0.0', true)`, [ids.bob]);
  await q(`INSERT INTO leaderboard_best VALUES (3, 1, 1, $1, 900, '22222222-2222-2222-2222-222222222222', now())`, [ids.bob]);
  const board = await q(`SELECT name, position::int AS position FROM v_leaderboard WHERE mode = 'time_attack' ORDER BY position`);
  ok('the leaderboard view ranks alice first and bob second', board.length === 2 && board[0].name === 'alice' && board[0].position === 1 && board[1].position === 2, JSON.stringify(board));

  await works('topic statistics are saved', `INSERT INTO topic_stats (player_id, language_id, topic_id, answered, correct, total_time_ms) VALUES ($1, 1, 2, 10, 7, 52000)`, [ids.alice]);
  const acc = await q(`SELECT accuracy_percent::float AS a, average_seconds::float AS s FROM v_topic_accuracy`);
  ok('accuracy is 70 percent and 5.2 seconds on average', acc[0].a === 70 && acc[0].s === 5.2, JSON.stringify(acc));

  const cls = await q(`INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to) VALUES ($1, 'ABC123', 'DTI413', 1, 1, 3) RETURNING id`, [ids.tina]);
  await works('a student joins the class', `INSERT INTO class_members (class_id, player_id) VALUES ($1, $2)`, [cls[0].id, ids.alice]);
  await q(`UPDATE runs SET class_id = $1 WHERE id = $2`, [cls[0].id, runId]);
  const res = await q(`SELECT name, runs::int AS runs, answers::int AS answers, accuracy_percent::float AS a FROM v_class_results`);
  ok('the class results show alice with 1 run and 100 percent', res.length === 1 && res[0].runs === 1 && res[0].a === 100, JSON.stringify(res));

  const dq = [qid, qid, qid, qid, qid, qid, qid, qid, qid, qid];
  const daily = await q(`INSERT INTO daily_challenges (challenge_date, language_id, seed, question_ids) VALUES (bangkok_today(), 1, 42, $1) RETURNING id`, [dq]);
  await works('a daily result is saved', `INSERT INTO daily_results (daily_id, player_id, run_id, score, total_time_ms) VALUES ($1, $2, $3, 1200, 45000)`, [daily[0].id, ids.alice, runId]);
  await works('a friend link is saved', `INSERT INTO friend_links (player_id, friend_id) VALUES ($1, $2)`, [ids.alice, ids.bob]);
  await works('a duel is created', `INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, expires_at) VALUES ($1, $2, 1, 2, 7, now() + interval '48 hours')`, [ids.alice, ids.bob]);
  await works('a ghost duel against Rook has no human opponent', `INSERT INTO duels (challenger_id, is_ghost, language_id, band, seed, expires_at) VALUES ($1, true, 1, 2, 8, now() + interval '48 hours')`, [ids.alice]);
  ok('xp for level 1 is 100 and for level 10 is 550', (await q(`SELECT xp_for_next_level(1) AS a, xp_for_next_level(10) AS b`))[0].a === 100 && (await q(`SELECT xp_for_next_level(10) AS b`))[0].b === 550);

  console.log('Bad data must be refused');
  const hash = (c) => c.repeat(64);
  await fails('the same key hash twice (one computer cannot belong to two players)', `INSERT INTO player_keys (key_hash, player_id) VALUES (md5('alice') || md5('alicek'), $1)`, [ids.bob]);
  await fails('a key hash that is not 64 hexadecimal characters (a key must never be stored as it is)', `INSERT INTO player_keys (key_hash, player_id) VALUES ('my-secret-key', $1)`, [ids.bob]);
  await fails('a key of a player that does not exist', `INSERT INTO player_keys (key_hash, player_id) VALUES ($1, gen_random_uuid())`, [hash('a')]);
  await fails('the same friend code twice', `INSERT INTO players (name, friend_code) VALUES ('other', (SELECT friend_code FROM players WHERE name = 'alice'))`);
  await fails('a name with a space', `INSERT INTO players (name, friend_code) VALUES ('bad name', 'ZZZZ0002')`);
  await fails('a name that is too short', `INSERT INTO players (name, friend_code) VALUES ('ab', 'ZZZZ0003')`);
  await fails('a friend code in lower case', `INSERT INTO players (name, friend_code) VALUES ('other', 'abcd1234')`);
  await works('two players with the same name (the name is only shown on boards)', `INSERT INTO players (name, friend_code) VALUES ('alice', 'ZZZZ0005')`);
  console.log('Optional account');
  await works('a player adds an account (username and password hash together)', `UPDATE players SET username = 'Alice_01', password_hash = '$argon2id$v=19$m=19456,t=2,p=1$x$y' WHERE id = $1`, [ids.alice]);
  await fails('the same username in another case', `UPDATE players SET username = 'ALICE_01', password_hash = 'h' WHERE id = $1`, [ids.bob]);
  await fails('a username without a password', `UPDATE players SET username = 'bobby' WHERE id = $1`, [ids.bob]);
  await fails('a password without a username', `UPDATE players SET password_hash = 'h' WHERE id = $1`, [ids.bob]);
  await fails('a username with a space', `UPDATE players SET username = 'bad name', password_hash = 'h' WHERE id = $1`, [ids.bob]);
  await works('players with no account all have an empty username (NULLs do not clash)', `UPDATE players SET username = NULL, password_hash = NULL WHERE id IN ($1, $2)`, [ids.bob, ids.tina]);
  await works('a second computer is added to the same player', `INSERT INTO player_keys (key_hash, player_id) VALUES ($1, $2)`, [hash('b'), ids.alice]);
  await fails('negative coins', `UPDATE players SET coins = -1 WHERE id = $1`, [ids.alice]);
  await fails('level 51', `UPDATE players SET level = 51 WHERE id = $1`, [ids.alice]);
  await fails('a power-up as a costume', `UPDATE players SET costume_id = 1 WHERE id = $1`, [ids.alice]);
  await fails('a class made by a player who is not a teacher', `INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to) VALUES ($1, 'ZZZ999', 'x', 1, 1, 2)`, [ids.alice]);
  await fails('a class code in lower case', `INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to) VALUES ($1, 'abc999', 'x', 1, 1, 2)`, [ids.tina]);
  await fails('a class that ends before it starts (regions)', `INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to) VALUES ($1, 'QQQ111', 'x', 1, 4, 2)`, [ids.tina]);
  await fails('an answer with no question and no program', `INSERT INTO run_answers (run_id, seq, is_correct, time_ms) VALUES ($1, 2, true, 100)`, [runId]);
  await fails('an answer with a question and a program', `INSERT INTO run_answers (run_id, seq, question_id, program_id, is_correct, time_ms) VALUES ($1, 3, $2, 1, true, 100)`, [runId, qid]);
  await fails('the same answer number twice', `INSERT INTO run_answers (run_id, seq, question_id, is_correct, time_ms) VALUES ($1, 1, $2, true, 100)`, [runId, qid]);
  await fails('6 Bugs at the end of a run', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, result, bugs_at_end, client_version) VALUES (gen_random_uuid(), $1, 1, 1, now(), 'lost', 6, '2.0.0')`, [ids.alice]);
  await fails('a run that finishes before it starts', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, finished_at, result, client_version) VALUES (gen_random_uuid(), $1, 1, 1, now(), now() - interval '1 hour', 'lost', '2.0.0')`, [ids.alice]);
  await fails('a run saved twice with the same id', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, result, client_version) VALUES ($1, $2, 1, 1, now(), 'lost', '2.0.0')`, [runId, ids.alice]);
  await fails('a friend link to oneself', `INSERT INTO friend_links (player_id, friend_id) VALUES ($1, $1)`, [ids.alice]);
  await fails('a duel against oneself', `INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, expires_at) VALUES ($1, $1, 1, 1, 1, now() + interval '1 day')`, [ids.alice]);
  await fails('a ghost duel with a human opponent', `INSERT INTO duels (challenger_id, opponent_id, is_ghost, language_id, band, seed, expires_at) VALUES ($1, $2, true, 1, 1, 1, now() + interval '1 day')`, [ids.alice, ids.bob]);
  await fails('a daily challenge with 9 questions', `INSERT INTO daily_challenges (challenge_date, language_id, seed, question_ids) VALUES (bangkok_today() + 1, 1, 1, $1)`, [dq.slice(0, 9)]);
  await fails('two daily challenges for one language and day', `INSERT INTO daily_challenges (challenge_date, language_id, seed, question_ids) VALUES (bangkok_today(), 1, 1, $1)`, [dq]);
  await fails('a second daily attempt by the same player', `INSERT INTO daily_results (daily_id, player_id, run_id, score, total_time_ms) VALUES ($1, $2, '22222222-2222-2222-2222-222222222222', 5, 5)`, [daily[0].id, ids.alice]);
  await fails('more correct answers than answers', `INSERT INTO topic_stats (player_id, language_id, topic_id, answered, correct) VALUES ($1, 1, 3, 2, 3)`, [ids.alice]);
  await fails('an item for sale with no price', `INSERT INTO items (id, code, kind, name, price, for_sale, max_carry) VALUES (99, 'x', 'power_up', 'X', NULL, true, 3)`);
  await fails('a power-up with no carry limit', `INSERT INTO items (id, code, kind, name, price, for_sale, max_carry) VALUES (98, 'y', 'power_up', 'Y', 10, true, NULL)`);
  await fails('a multiple-choice question with no choices', `INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, correct, explanation, content_version) VALUES (1, 9, 1, 2, 'multiple_choice', 'q', '1', 'e', 1)`);
  await fails('a question with no explanation', `INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version) VALUES (1, 10, 1, 2, 'quick', 'q', '["a"]', '0', NULL, 1)`);
  await fails('the same question number twice in a language', `INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version) VALUES (1, 1, 1, 2, 'quick', 'q', '["a"]', '0', 'e', 1)`);
  await fails('a final program with no passcode', `INSERT INTO programs (language_id, kind, title, program_lines, errors, content_version) VALUES (1, 'final', 'F', '[]', '[]', 1)`);
  await fails('a fixer program with a passcode', `INSERT INTO programs (language_id, kind, title, program_lines, errors, passcode, content_version) VALUES (1, 'fixer', 'G', '[]', '[]', 'HOPE-1', 1)`);
  await fails('a region number 9', `INSERT INTO regions (id, code, name, difficulty_multiplier, hint_rule, question_count) VALUES (9, 'x', 'x', 1.0, 'free', 1)`);
  await fails('a teacher code that was used with no time', `INSERT INTO teacher_codes (code, expires_at, used_by) VALUES ('TEACHER123', now() + interval '1 day', $1)`, [ids.tina]);
  await works('a good program is accepted', `INSERT INTO programs (language_id, kind, title, program_lines, errors, passcode, content_version) VALUES (1, 'final', 'Factorial', '["a","b"]', '[{"line":1}]', 'HOPE-5040', 1)`);

  console.log('Bangkok time');
  ok('bangkok_today() is the date in Bangkok', (await q(`SELECT bangkok_today()::text AS d`))[0].d === new Date(Date.now() + 7 * 3600e3).toISOString().slice(0, 10));
  ok('Bangkok 00:00 on 18 December is 17:00 UTC on 17 December', (await q(`SELECT extract(epoch FROM bangkok_day_start('2026-12-18'::date))::bigint AS e`))[0].e == Date.UTC(2026, 11, 17, 17) / 1000);
  ok('a week starts on Monday (bangkok_week_start() is a Monday and is not after today)', (await q(`SELECT extract(isodow FROM bangkok_week_start())::int AS d, bangkok_week_start() <= bangkok_today() AS b`))[0].d === 1);

  console.log('Deleting a player');
  await db.query(`DELETE FROM players WHERE id = $1`, [ids.alice]);
  const left = await q(`SELECT (SELECT count(*) FROM players WHERE id = $1)::int AS p, (SELECT count(*) FROM runs WHERE player_id = $1)::int AS r, (SELECT count(*) FROM run_answers WHERE run_id = $2)::int AS a, (SELECT count(*) FROM leaderboard_best WHERE player_id = $1)::int AS b, (SELECT count(*) FROM topic_stats WHERE player_id = $1)::int AS t, (SELECT count(*) FROM player_keys WHERE player_id = $1)::int AS k`, [ids.alice, runId]);
  ok('everything of the player is deleted with the player (and its keys)', left[0].p === 0 && left[0].r === 0 && left[0].a === 0 && left[0].b === 0 && left[0].t === 0 && left[0].k === 0, JSON.stringify(left));
  ok("bob's data stays", (await q(`SELECT count(*)::int AS n FROM runs WHERE player_id = $1`, [ids.bob]))[0].n === 1);

  console.log(`\n${passed} checks passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
