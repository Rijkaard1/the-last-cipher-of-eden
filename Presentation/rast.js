const sharp=require('sharp');const path=require('path');
const C=process.argv[2];
const list=process.argv.slice(3);
(async()=>{for(const f of list){const out='img/'+path.basename(f).replace('.svg','.png');
await sharp(path.join(C,f),{density:192}).png().toFile(out);const m=await sharp(out).metadata();console.log(out,m.width,m.height);}})();
