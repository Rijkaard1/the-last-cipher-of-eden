// Tests 004_social_support.sql with PGlite, on top of the first scripts and migrations 002 and 003. Run: node test_migration_004.js
const fs = require('fs');
const path = require('path');
let passed = 0, failed = 0;
const ok = (n, c, x = '') => { if (c) passed++; else { failed++; console.log('  FAIL: ' + n + ' ' + x); } };

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  for (const f of ['schema_postgres.sql', 'seed_postgres.sql', '002_server_support.sql', '003_content_support.sql', '004_social_support.sql']) await db.exec(fs.readFileSync(path.join(__dirname, f), 'utf8'));
  const q = async (s, a) => (await db.query(s, a)).rows;
  const refuses = async (s, a) => { try { await db.query(s, a); return false; } catch (e) { return /^23/.test(e.code || ''); } };

  const player = async (n) => (await q(`INSERT INTO players (name, friend_code) VALUES ($1, $2) RETURNING id`, ['Player' + n, 'ABCDEFG' + n]))[0].id;
  const a = await player(1), b = await player(2);

  const duel = async (status, extra = '') => (await q(
    `INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, status, expires_at, finished_at ${extra ? ', ' + extra.split('=')[0] : ''})
     VALUES ($1, $2, 1, 1, 7, $3, now() + interval '2 days', ${status === 'finished' ? 'now()' : 'NULL'} ${extra ? ', ' + extra.split('=')[1] : ''}) RETURNING id`, [a, b, status]))[0].id;

  ok('a new Duel has no finish time and no reward', (await q(`SELECT finished_at, reward_given FROM duels WHERE id = $1`, [await duel('created')]))[0].reward_given === false);
  ok('a finished Duel needs its finish time', await refuses(`INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, status, expires_at) VALUES ($1, $2, 1, 1, 7, 'finished', now() + interval '2 days')`, [a, b]));
  ok('an open Duel cannot have a finish time', await refuses(`INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, status, expires_at, finished_at) VALUES ($1, $2, 1, 1, 7, 'sent', now() + interval '2 days', now())`, [a, b]));
  ok('a finished Duel is accepted', (await duel('finished')) !== undefined);
  ok('a reward needs a winner', await refuses(`INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, status, expires_at, finished_at, reward_given) VALUES ($1, $2, 1, 1, 7, 'finished', now() + interval '2 days', now(), true)`, [a, b]));
  ok('Rook\'s numbers need a ghost Duel', await refuses(`INSERT INTO duels (challenger_id, opponent_id, language_id, band, seed, status, expires_at, ghost_score, ghost_time_ms) VALUES ($1, $2, 1, 1, 7, 'created', now() + interval '2 days', 100, 50000)`, [a, b]));
  ok('Rook\'s score and time come together', await refuses(`INSERT INTO duels (challenger_id, language_id, band, seed, is_ghost, status, expires_at, ghost_score) VALUES ($1, 1, 1, 7, true, 'created', now() + interval '2 days', 100)`, [a]));
  ok('a ghost Duel keeps Rook\'s numbers', (await q(`INSERT INTO duels (challenger_id, language_id, band, seed, is_ghost, status, expires_at, finished_at, ghost_score, ghost_time_ms) VALUES ($1, 1, 1, 7, true, 'finished', now() + interval '2 days', now(), 640, 100000) RETURNING ghost_score`, [a]))[0].ghost_score === 640);
  ok('a question is not off by an administrator by default', (await q(`SELECT count(*)::int AS n FROM questions WHERE admin_off`))[0].n === 0);
  await db.query(`INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version) VALUES (1, 1, 1, 1, 'multiple_choice', 'Q?', '["a","b"]', '1', 'E', 1)`);
  ok('a question that is on cannot be marked as switched off by an administrator', await refuses(`UPDATE questions SET admin_off = true`));
  await db.query(`UPDATE questions SET active = false, admin_off = true`);
  ok('a question switched off by an administrator is kept', (await q(`SELECT admin_off FROM questions`))[0].admin_off === true);
  const ids = (await q(`SELECT indexname FROM pg_indexes WHERE indexname IN ('duels_challenger_ix', 'duels_wins_ix', 'friend_links_friend_ix', 'class_members_player_ix', 'classes_teacher_ix')`)).length;
  ok('the five indexes exist', ids === 5, String(ids));
  ok('the migration leaves the list of migrations to the runner', (await q(`SELECT count(*)::int AS n FROM schema_migrations`))[0].n === 3);

  console.log(`004_social_support: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
