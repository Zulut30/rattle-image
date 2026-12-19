import {cpSync, readFileSync, writeFileSync} from 'node:fs';
const read = f => JSON.parse(readFileSync(f,'utf8'));
const repo = process.env.GITHUB_REPOSITORY || '';
if (repo && !/^[\w.-]+\/[\w.-]+$/.test(repo)) throw Error('Invalid repository name');
const files = ['index.html','style.css','../assets/gallery','../assets/logo.svg','../assets/social-preview.png',
               '../assets/demo.mp4','../benchmarks/results.json','../docs'];
for (const f of files) cpSync(f,'dist/'+f.split('/').pop(),{recursive:true});
writeFileSync('dist/data.js',Object.entries({
  plates:read('dist/gallery/index.json'),timings:read('dist/results.json'),repo
}).map(([k,v])=>'const '+k+' = '+JSON.stringify(v)+';').join('\n'));
writeFileSync('dist/.nojekyll','');
const urls = ['', ...readdirSync('../docs').filter(f=>f.endsWith('.md')).map(f=>'docs/'+f.replace('.md','.html'))];
writeFileSync('dist/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls.map(path=>'<url><loc>https://zulut30.github.io/rattle-image/'+path+'</loc></url>').join('\n')+'\n</urlset>');

// Render the local, reviewed Markdown and link its evidence directly on the static site.
import {marked} from 'marked';
import {readdirSync} from 'node:fs';
for (const part of ['src','checks','codecs/src','cli/src','examples/src','kernels/src','kernels/proofs','model/src','tests']) {
  cpSync('../'+part,'dist/'+part,{recursive:true,filter:f=>!f.includes('__pycache__')});
}
for (const f of readdirSync('../docs').filter(f=>f.endsWith('.md'))) {
  const md = readFileSync('../docs/'+f,'utf8').replace('[launch checklist](../marketing/launch-checklist.md)','launch checklist in the source distribution');
  const html = marked.parse(md).replace(/href="([A-Z]+)\.md"/g,'href="$1.html"');
  writeFileSync('dist/docs/'+f.replace('.md','.html'),`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rattle Image · ${f.slice(0,-3)}</title>
<link rel="canonical" href="https://zulut30.github.io/rattle-image/docs/${f.slice(0,-3)}.html">
<meta name="description" content="Rattle Image ${f.slice(0,-3)} reference for the rimg image processing library and CLI on Linux."><link rel="icon" href="../logo.svg"><link rel="stylesheet" href="../style.css"></head>
<body><header><nav><a class="brand" href="../index.html"><img src="../logo.svg" width="42" alt="">Rattle Image</a>
<a href="API.html">API</a><a href="CLI.html">CLI</a><a href="BUILD.html">Build</a><a href="VERIFICATION.html">Verification</a></nav></header>
<main class="reference">${html.replaceAll('<table>', '<div class="scroll"><table>').replaceAll('</table>', '</table></div>')}</main></body></html>`);
}
