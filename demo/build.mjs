import {cpSync, readFileSync, readdirSync, statSync, writeFileSync} from 'node:fs';
const read = f => JSON.parse(readFileSync(f,'utf8'));
const repo = process.env.GITHUB_REPOSITORY || '';
if (repo && !/^[\w.-]+\/[\w.-]+$/.test(repo)) throw Error('Invalid repository name');
const files = ['index.html','style.css','../assets/gallery','../assets/logo.svg','../assets/social-preview.png',
               '../assets/demo.mp4','../benchmarks/results.json','../docs'];
for (const f of files) cpSync(f,'dist/'+f.split('/').pop(),{recursive:true});
const mediaDir='dist/gallery/media/';
const mediaBytes=Object.fromEntries(readdirSync(mediaDir).filter(f=>/\.(png|jpg|json|csv)$/.test(f))
  .map(f=>[f,statSync(mediaDir+f).size]));
writeFileSync('dist/data.js',Object.entries({
  mediaSamples:{bytes:mediaBytes,...Object.fromEntries(['ocr','reviewed','face','subject','compression','lossless','sizes'].map(k=>[k,read(mediaDir+k+'.json')]))},
  artPlan:read('dist/gallery/art/plan.json'),
  recipes:read('dist/gallery/batch/recipes.json'),
  plates:read('dist/gallery/index.json'),timings:read('dist/results.json'),repo
}).map(([k,v])=>'const '+k+' = '+JSON.stringify(v)+';').join('\n'));
writeFileSync('dist/.nojekyll','');
const urls = ['', ...readdirSync('../docs').filter(f=>f.endsWith('.md')).map(f=>'docs/'+f.replace('.md','.html'))];
writeFileSync('dist/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls.map(path=>'<url><loc>https://zulut30.github.io/rattle-image/'+path+'</loc></url>').join('\n')+'\n</urlset>');

// Render the local, reviewed Markdown and link its evidence directly on the static site.
import {marked} from 'marked';
for (const part of ['src','checks','codecs/src','cli/src','examples/src','kernels/src','kernels/proofs','model/src','tests']) {
  cpSync('../'+part,'dist/'+part,{recursive:true,filter:f=>!f.includes('__pycache__')});
}
const references = {
  MEDIA: ['Install rattle-media for Codex', 'Prepare local models, extract characters, read text, compose covers and compress PNG images with Rattle Image.'],
  SKILLS: ['Install the Rattle Image Codex skills', 'Set up Rattle Image in Codex for local Real-ESRGAN neural upscaling, Lanczos-3 comparisons and transparent art cuts.'],
  API: ['Image processing API in Rattle', 'Learn the Rattle API for pixel buffers, sampling, color formulas and transforms.'],
  BUILD: ['Build Rattle Image on Linux', 'Build the Rattle compiler and rimg CLI, run pixel tests and reproduce the AnTT checks.'],
  CLI: ['rimg CLI commands and filters', 'Use the image processing CLI written in Rattle for resizing, filtering and comparing PNG or QOI files.'],
  RESEARCH: ['Rattle language and toolchain notes', 'Explore the Rattle programming language, compiler provenance, AnTT and codec design.'],
  VERIFICATION: ['Rattle contracts and AnTT proofs', 'Check which Rattle contracts and AnTT proofs cover the image library, CLI and reversible pixel scramble.'],
};
for (const f of readdirSync('../docs').filter(f=>f.endsWith('.md'))) {
  const [label, description] = references[f.slice(0,-3)] ?? [f.slice(0,-3), 'Documentation for the Rattle programming language example.'];
  const title = label + ' · Rattle Image';
  const link = 'https://zulut30.github.io/rattle-image/docs/' + f.slice(0,-3) + '.html';
  const md = readFileSync('../docs/'+f,'utf8').replace('[launch checklist](../marketing/launch-checklist.md)','launch checklist in the source distribution');
  const html = marked.parse(md)
    .replace(/href="\.\.\/((?:scripts|skills)\/[^"]+|NOTICE\.md)"/g,'href="https://github.com/Zulut30/rattle-image/blob/main/$1"')
    .replace(/href="([A-Z]+)\.md(?=["#])/g,'href="$1.html')
    .replace(/<h([1-6])>(.*?)<\/h\1>/g, (_,level,text) => {
      const id = text.replace(/<[^>]+>/g,'').toLowerCase().replace(/[^a-z0-9 -]/g,'').trim().replace(/ +/g,'-');
      return '<h'+level+' id="'+id+'">'+text+'</h'+level+'>';
    });
  writeFileSync('dist/docs/'+f.replace('.md','.html'),`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<link rel="canonical" href="${link}">
<meta name="description" content="${description}">
<meta property="og:title" content="${title}">
<meta property="og:type" content="article">
<meta property="og:description" content="${description}">
<meta property="og:url" content="${link}">
<meta property="og:image" content="https://zulut30.github.io/rattle-image/social-preview.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${title}">
<meta name="twitter:description" content="${description}">
<meta name="twitter:image" content="https://zulut30.github.io/rattle-image/social-preview.png">
<link rel="icon" href="../logo.svg"><link rel="stylesheet" href="../style.css"></head>
<body><header><nav><a class="brand" href="../index.html"><img src="../logo.svg" width="42" alt="">Rattle Image</a>
<a href="API.html">API</a><a href="CLI.html">CLI</a><a href="BUILD.html">Build</a><a href="VERIFICATION.html">Verification</a></nav></header>
<main class="reference"><small>Written in <a href="https://github.com/anthropics/rattle">Rattle</a> · Independent project</small>${html.replaceAll('<table>', '<div class="scroll"><table>').replaceAll('</table>', '</table></div>')}</main></body></html>`);
}
