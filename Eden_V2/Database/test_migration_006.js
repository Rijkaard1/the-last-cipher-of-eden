const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

async function main() {
  const { PGlite } = await import('@electric-sql/pglite');
  const db = new PGlite();
  const sql = name => fs.readFileSync(path.join(__dirname, name + '.sql'), 'utf8');
  const insert = (kind, passcode, title = 'Gate') => db.query(
    `INSERT INTO programs (language_id, kind, title, program_lines, errors, passcode, content_version)
     VALUES (1, $1, $2, '[]', '[]', $3, 1)`, [kind, title, passcode]);
  try {
    for (const name of ['schema_postgres', 'seed_postgres', '002_server_support', '003_content_support',
                        '004_social_support', '005_question_tags']) await db.exec(sql(name));
    await insert('final', 'HOPE-1');
    await insert('fixer', null);
    await db.transaction(tx => tx.exec(sql('006_scorpion_programs')));
    await insert('scorpion', '123');
    await insert('scorpion', '456', 'Relay');
    assert.deepEqual((await db.query('SELECT passcode FROM programs ORDER BY id')).rows.map(r => r.passcode),
      ['HOPE-1', null, '123', '456']);
    await assert.rejects(insert('scorpion', null, 'Missing'), { code: '23514' });
    await assert.rejects(insert('final', null, 'Missing'), { code: '23514' });
    await assert.rejects(insert('fixer', '123', 'Extra'), { code: '23514' });
    await assert.rejects(insert('scorpion', '999'), { code: '23505' });
    console.log('006_scorpion_programs: 5 passed');
  } finally {
    await db.close();
  }
}

main().catch(e => { console.error(e); process.exitCode = 1; });
