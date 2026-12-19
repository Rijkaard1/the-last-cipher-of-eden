// Tests 002_server_support.sql with PGlite, on top of schema_postgres.sql and seed_postgres.sql. Run: node test_migration_002.js
const fs = require('fs');
const path = require('path');
let passed = 0, failed = 0;
const ok = (n, c, x = '') => { if (c) passed++; else { failed++; console.log('  FAIL: ' + n + ' ' + x); } };

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  for (const f of ['schema_postgres.sql', 'seed_postgres.sql', '002_server_support.sql']) await db.exec(fs.readFileSync(path.join(__dirname, f), 'utf8'));
  const q = async (s, a) => (await db.query(s, a)).rows;
  const works = async (n, s, a) => { try { await db.query(s, a); ok(n, true); } catch (e) { ok(n, false, e.message); } };
  const fails = async (n, s, a) => {
    try { await db.query(s, a); ok(n + ' (should be refused)', false); }
    catch (e) { ok(n + ' [' + e.code + ']', /^23|^P0001$/.test(e.code || ''), e.message); }
  };

  ok('three migrations are recorded', (await q(`SELECT count(*)::int AS n FROM schema_migrations`))[0].n === 3);
  const ids = {};
  for (const [name, role] of [['alice', 'player'], ['bob', 'player'], ['tina', 'teacher']]) {
    ids[name] = (await q(`INSERT INTO players (name, friend_code, role) VALUES ($1, upper(substr(md5($1 || 'f'), 1, 8)), $2) RETURNING id`, [name, role]))[0].id;
    await q(`INSERT INTO player_keys (key_hash, player_id) VALUES (md5($1) || md5($1 || 'k'), $2)`, [name, ids[name]]);
  }
  for (let i = 1; i <= 12; i++)
    await q(`INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version)
             VALUES (1, $1::integer, 1, 2, 'quick', 'Question', '["a","b"]', '0', 'e', 1)`, [i]);
  const qids = (await q(`SELECT id FROM questions ORDER BY id`)).map((r) => r.id);

  await works('a class keeps its set of questions', `INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to, question_count, question_ids)
      VALUES ($1, 'ABC123', 'DTI413', 1, 1, 1, 5, $2)`, [ids.tina, qids.slice(0, 5)]);
  await fails('a class with the wrong number of questions in its set', `INSERT INTO classes (teacher_id, code, name, language_id, region_from, region_to, question_count, question_ids)
      VALUES ($1, 'ABC124', 'X', 1, 1, 1, 5, $2)`, [ids.tina, qids.slice(0, 4)]);
  await works('a Duel keeps its 10 questions', `INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, expires_at, question_ids)
      VALUES ($1, $2, 1, 1, 42, now() + interval '48 hours', $3)`, [ids.alice, ids.bob, qids.slice(0, 10)]);
  await fails('a Duel with 9 questions', `INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, expires_at, question_ids)
      VALUES ($1, $2, 1, 1, 42, now() + interval '48 hours', $3)`, [ids.alice, ids.bob, qids.slice(0, 9)]);

  const client = '33333333-3333-3333-3333-333333333333';
  await works('a purchase with a client id', `INSERT INTO purchases (player_id, item_id, price_paid, client_id) VALUES ($1, 1, 30, $2)`, [ids.alice, client]);
  await fails('the same purchase sent a second time', `INSERT INTO purchases (player_id, item_id, price_paid, client_id) VALUES ($1, 1, 30, $2)`, [ids.alice, client]);
  await works('two purchases without a client id', `INSERT INTO purchases (player_id, item_id, price_paid) VALUES ($1, 1, 30), ($1, 1, 30)`, [ids.alice]);

  await works('a run with claims and a flag', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, result, client_version, claims, flag)
      VALUES ('44444444-4444-4444-4444-444444444444', $1, 1, 1, now(), 'won', '2.0.0', '{"worldCoins": 12, "flies": 3}', 'fast_answers')`, [ids.alice]);
  await fails('claims that are not an object', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, result, client_version, claims)
      VALUES ('55555555-5555-5555-5555-555555555555', $1, 1, 1, now(), 'won', '2.0.0', '[1,2]')`, [ids.alice]);
  await fails('a flag with spaces', `INSERT INTO runs (id, player_id, mode_id, language_id, started_at, result, client_version, flag)
      VALUES ('66666666-6666-6666-6666-666666666666', $1, 1, 1, now(), 'won', '2.0.0', 'looks strange')`, [ids.alice]);

  console.log(`002_server_support: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
