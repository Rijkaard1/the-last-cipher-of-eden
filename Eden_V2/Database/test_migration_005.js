// Tests 005_question_tags.sql with PGlite, on top of the first scripts and migrations 002 to 004. Run: node test_migration_005.js
const fs = require('fs');
const path = require('path');
let passed = 0, failed = 0;
const ok = (n, c, x = '') => { if (c) passed++; else { failed++; console.log('  FAIL: ' + n + ' ' + x); } };

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  for (const f of ['schema_postgres.sql', 'seed_postgres.sql', '002_server_support.sql', '003_content_support.sql', '004_social_support.sql']) await db.exec(fs.readFileSync(path.join(__dirname, f), 'utf8'));
  const q = async (s, a) => (await db.query(s, a)).rows;

  const insert = (id, type, tags) => db.query(
    `INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, choices, correct, explanation, content_version${tags ? ', tags' : ''})
     VALUES (1, ${id}, 1, 1, '${type}', 'A question', '["a","b","c","d"]', '1', 'Because.', 1${tags ? `, '${tags}'` : ''})`);

  await insert(1, 'multiple_choice');
  await db.exec(fs.readFileSync(path.join(__dirname, '005_question_tags.sql'), 'utf8'));
  ok('a question that existed before has no tags', (await q(`SELECT tags FROM questions WHERE source_id = 1`))[0].tags.length === 0);
  await insert(2, 'predict_output', '{close_choices}');
  ok('a question can carry the tag close_choices', (await q(`SELECT tags FROM questions WHERE source_id = 2`))[0].tags[0] === 'close_choices');
  await insert(3, 'fill_blank');
  ok('a question without tags gets an empty list, not NULL', (await q(`SELECT tags FROM questions WHERE source_id = 3`))[0].tags.length === 0);
  ok('the types fill_blank and predict_output already exist', (await q(`SELECT count(*)::int AS n FROM questions WHERE type IN ('fill_blank','predict_output')`))[0].n === 2);
  ok('the questions with a tag can be found', (await q(`SELECT count(*)::int AS n FROM questions WHERE 'close_choices' = ANY(tags)`))[0].n === 1);
  let refused = false;
  try { await db.query(`UPDATE questions SET tags = NULL`); } catch (e) { refused = /^23/.test(e.code || ''); }
  ok('tags can not be NULL', refused);
  ok('the script leaves the list of migrations to the runner (still the three of 002)', (await q(`SELECT count(*)::int AS n FROM schema_migrations`))[0].n === 3);

  console.log(`005_question_tags: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
