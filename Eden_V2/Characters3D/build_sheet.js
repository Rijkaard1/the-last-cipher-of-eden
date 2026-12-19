// Builds one self-contained options sheet (3D figures you can turn, plus the subtitle preview).
// Run in this folder:   npm run keeper      (or: node build_sheet.js keeper)
// Reads src/<name>_designs.js and writes <name>_options/<Name>_Options.html (three.js and fonts are embedded).
const fs = require('fs');
const path = require('path');
const esbuild = require('esbuild');

const name = process.argv[2] || 'keeper';
const here = __dirname;
const designs = path.join(here, 'src', name + '_designs.js');
if (!fs.existsSync(designs)) { console.error('Missing ' + designs); process.exit(1); }

const out = esbuild.buildSync({
  entryPoints: [path.join(here, 'src', 'viewer.js')],
  bundle: true, minify: true, format: 'iife', write: false,
  alias: { designs },
});
const script = out.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');

const fontDir = path.join(here, 'fonts');
const face = (family, file, weight) =>
  `  @font-face { font-family: "${family}"; font-weight: ${weight}; src: url(data:font/ttf;base64,${fs.readFileSync(path.join(fontDir, file)).toString('base64')}) format("truetype"); }`;
const fonts = [
  face('Chakra Petch', 'ChakraPetch-Regular.ttf', 400),
  face('Chakra Petch', 'ChakraPetch-SemiBold.ttf', 600),
  face('Orbitron', 'Orbitron-Bold.ttf', 700),
].join('\n');

// the title comes from META in the designs file
const metaSrc = fs.readFileSync(designs, 'utf8');
const title = (metaSrc.match(/title:\s*'([^']+)'/) || [, name])[1];

const refName = (metaSrc.match(/reference:\s*'([^']+)'/) || [])[1];
let ref = '';
if (refName) {
  const file = path.join(here, '..', '..', 'Characters', refName);
  ref = 'data:image/svg+xml;base64,' + fs.readFileSync(file).toString('base64');
}

const html = fs.readFileSync(path.join(here, 'src', 'sheet.html'), 'utf8')
  .replace('%%TITLE%%', () => title)
  .replace('%%FONTS%%', () => fonts)
  .replace('%%REF%%', () => ref)
  .replace('%%SCRIPT%%', () => script);

const folder = path.join(here, name + '_options');
fs.mkdirSync(folder, { recursive: true });
const file = path.join(folder, name.split('_').map((w) => w[0].toUpperCase() + w.slice(1)).join('_') + '_Options.html');
fs.writeFileSync(file, html);
console.log('Wrote ' + file + ' (' + Math.round(html.length / 1024) + ' KB)');
