// Draws the ERD pictures in ./erd/*.png from the Mermaid files in ./erd/*.mmd, with Mermaid and Microsoft Edge.
// Needs the Mermaid command line tool of the Diagrams folder of version 1 (../../Diagrams/node_modules).
//   node render_erd.js
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');

const EDGE = ['C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', 'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'].find((p) => fs.existsSync(p));
if (!EDGE) throw new Error('Microsoft Edge was not found.');
const mmdc = path.join(__dirname, '..', '..', 'Diagrams', 'node_modules', '@mermaid-js', 'mermaid-cli', 'src', 'cli.js');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'eden_erd_'));
fs.writeFileSync(path.join(tmp, 'puppeteer.json'), JSON.stringify({ executablePath: EDGE, headless: true, args: ['--no-sandbox', '--disable-gpu'] }));
fs.writeFileSync(path.join(tmp, 'mermaid.json'), JSON.stringify({
  theme: 'base',
  themeVariables: { primaryColor: '#faf7ee', primaryBorderColor: '#2e3763', primaryTextColor: '#14182b', lineColor: '#2e3763', fontFamily: 'Segoe UI, Arial', fontSize: '15px' },
  er: { useMaxWidth: false, layoutDirection: 'TB', minEntityWidth: 150, entityPadding: 12 },
}));
for (const f of fs.readdirSync(path.join(__dirname, 'erd')).filter((x) => x.endsWith('.mmd'))) {
  const out = path.join(__dirname, 'erd', f.replace('.mmd', '.png'));
  const r = spawnSync(process.execPath, [mmdc, '-i', path.join(__dirname, 'erd', f), '-o', out, '-b', 'white',
    '-c', path.join(tmp, 'mermaid.json'), '-p', path.join(tmp, 'puppeteer.json'), '-s', '2', '-w', '2000'], { encoding: 'utf8' });
  console.log(f, r.status === 0 ? 'ok' : 'FAILED ' + (r.stderr || '').slice(0, 400));
}
fs.rmSync(tmp, { recursive: true, force: true });
