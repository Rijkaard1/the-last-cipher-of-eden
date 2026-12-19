// Tests 003_content_support.sql with PGlite, on top of the first scripts and migration 002. Run: node test_migration_003.js
const fs = require('fs');
const path = require('path');
let passed = 0, failed = 0;
const ok = (n, c, x = '') => { if (c) passed++; else { failed++; console.log('  FAIL: ' + n + ' ' + x); } };

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  for (const f of ['schema_postgres.sql', 'seed_postgres.sql', '002_server_support.sql', '003_content_support.sql']) await db.exec(fs.readFileSync(path.join(__dirname, f), 'utf8'));
  const q = async (s, a) => (await db.query(s, a)).rows;

  ok('the script leaves the list of migrations to the runner (still the three of 002)', (await q(`SELECT count(*)::int AS n FROM schema_migrations`))[0].n === 3);
  await db.query(`INSERT INTO programs (language_id, kind, title, program_lines, errors, passcode, content_version) VALUES (1, 'final', 'F', '["a"]', '[]', 'HOPE-1', 1)`);
  ok('a program has an empty description by default', (await q(`SELECT description FROM programs`))[0].description === '');
  await db.query(`UPDATE programs SET description = 'The Boss Bug has broken the program.'`);
  ok('a program keeps its description', (await q(`SELECT description FROM programs`))[0].description.startsWith('The Boss Bug'));
  ok('the index for the content call exists', (await q(`SELECT count(*)::int AS n FROM pg_indexes WHERE indexname = 'questions_version_ix'`))[0].n === 1);
  let refused = false;
  try { await db.query(`UPDATE programs SET description = NULL`); } catch (e) { refused = /^23/.test(e.code || ''); }
  ok('a description cannot be empty of value (NULL)', refused);

  console.log(`003_content_support: ${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
