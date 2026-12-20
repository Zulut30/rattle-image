type Sample = {shape: string, op: string, median_ms: number, mp_s: number, median_peak_kib: number};
declare const plates: {operations: Record<string,string>, comparisons: Record<string,string>};
declare const timings: {engine: string, cpu: string, measurements: Sample[]};
declare const repo: string;
const el = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const image = (id: string) => el<HTMLImageElement>(id);
const effects = new Map(Object.entries({
    duotone:'Duotone', pixelate:'Pixelate', sobel:'Sobel', dither:'Dither', ascii:'ASCII',
    gameboy:'Four greens', shift:'RGB shift', posterize:'Posterize', scramble:'Scramble',
    blur:'Blur', sharpen:'Sharpen', invert:'Invert',
}));
const params = new URLSearchParams(location.search);
let scene = params.get('scene') === 'harbor' ? 'harbor' : 'summit';
const initial = params.get('filter') || '';
let active = effects.has(initial) ? initial : 'duotone';
const pathFor = (key = '') => 'gallery/' + scene + (key ? '-' + key : '') + '.png';
const divider = el<HTMLInputElement>('divider');
function split() { el('compare').style.setProperty('--x',divider.value + '%'); }
divider.oninput = split;
function render() {
    image('before').src = pathFor();
    image('after').src = pathFor(active);
    const description = scene === 'summit' ? 'mountain sunset over a lake' : 'night skyline across the harbor';
    image('before').alt = 'Original ' + description;
    image('after').alt = effects.get(active) + ' effect on a ' + description;
    el('effect').textContent = effects.get(active)!;
    el('count').textContent = effects.size + ' EFFECTS';
    el<HTMLAnchorElement>('download').href = pathFor(active);
    el('command').textContent = 'rimg assets/gallery/' + scene + '.png result.png ' + plates.operations[active];
    el('verify').textContent = 'rimg verify assets/gallery/' + scene + '.png assets/gallery/' + scene + '-restored.png';
    el('diff').textContent = plates.comparisons[scene];
    for (const b of document.querySelectorAll<HTMLButtonElement>('[data-scene]')) {
        b.setAttribute('aria-pressed',String(b.dataset.scene === scene));
    }
    for (const b of document.querySelectorAll<HTMLButtonElement>('[data-effect]')) {
        b.setAttribute('aria-pressed',String(b.dataset.effect === active));
        b.querySelector('img')!.src = pathFor(b.dataset.effect);
    }
    const trip = document.querySelector('.trip')!;
    trip.replaceChildren();
    for (const [k,v] of [['','Original'],['scramble','Scrambled'],['restored','Restored']]) {
        const card = document.createElement('figure');
        const preview = new Image();
        preview.src = pathFor(k);
        preview.alt = scene + ' · ' + v;
        const caption = document.createElement('figcaption');
        caption.textContent = v;
        card.append(preview,caption);
        trip.append(card);
    }
}
for (const [key,label] of effects) {
    const b = document.createElement('button');
    b.dataset.effect = key;
    const icon = new Image();
    icon.alt = '';
    b.append(icon,label);
    b.onclick = () => { active = key; render(); };
    el('filters').append(b);
}
for (const b of document.querySelectorAll<HTMLButtonElement>('[data-scene]')) {
    b.onclick = () => { scene = b.dataset.scene!; render(); };
}
el('share').onclick = async () => {
    const link = new URL('https://zulut30.github.io/rattle-image/');
    link.search = new URLSearchParams({scene, filter: active}).toString();
    link.hash = 'effects';
    if (location.origin === link.origin) history.replaceState(null, '', link.href);
    try {
        await navigator.clipboard.writeText(link.href);
        el('share').textContent = 'Copied';
    } catch {
        window.prompt('Copy this link', link.href);
    }
    setTimeout(() => { el('share').textContent = 'Copy link'; },1800);
};
function copyCommand(buttonId: string, codeId: string) {
    const button = el(buttonId);
    const code = el(codeId);
    const original = button.textContent;
    button.onclick = async () => {
        try {
            await navigator.clipboard.writeText(code.textContent!);
            button.textContent = 'Copied';
        } catch {
            const range = document.createRange();
            range.selectNodeContents(code);
            window.getSelection()?.removeAllRanges();
            window.getSelection()?.addRange(range);
            button.textContent = 'Selected';
        }
        setTimeout(() => { button.textContent = original; },1800);
    };
}
copyCommand('copy','command');
copyCommand('batch-copy','batch-command');

declare const recipes: Record<string, {flags: string, width: number, height: number}>;
const descriptions: Record<string, string> = {
    catalog: 'Remove the flat outer background, trim empty space and add six pixels of padding. Bicubic scaling smooths curves and a light sharpening pass brings out detail.',
    sprite: 'Clear the outside background and trim the margins. Each original pixel becomes a 4 × 4 block of identical color. The cream reflections inside the lens stay intact.',
    edges: 'Cut 16 pixels from each side and eight from the top and bottom. A Sobel filter followed by a threshold turns strong edges into white outlines.',
};
const choices = document.querySelectorAll<HTMLButtonElement>('[data-recipe]');
function recipe(key: string) {
    const {width,height,flags} = recipes[key];
    const result = image('result');
    result.src = 'gallery/batch/' + key + '.png';
    result.alt = key === 'edges' ? 'Camera outlines on black' : 'Camera with the background removed';
    result.style.imageRendering = key === 'catalog' ? 'auto' : 'pixelated';
    el('result-size').textContent = 'Result · ' + width + ' × ' + height;
    el<HTMLAnchorElement>('batch-download').href = result.src;
    el('recipe-note').textContent = descriptions[key];
    el('batch-command').textContent = 'rimg batch assets/gallery/batch/input output/' + key + ' --format png ' + flags;
    for (const button of choices) button.setAttribute('aria-pressed',String(button.dataset.recipe === key));
}
for (const button of choices) button.onclick = () => recipe(button.dataset.recipe!);
recipe('catalog');

const sizeChoice = el<HTMLSelectElement>('size');
el('context').textContent = 'v0.1.0 · ' + timings.cpu + '. ' + timings.engine + '. One processing thread.';
for (const shape of new Set(timings.measurements.map(m => m.shape))) {
    sizeChoice.add(new Option(shape.replace('x',' × '),shape));
}
function updateRows() {
    el('results').replaceChildren();
    for (const m of timings.measurements.filter(m => m.shape === sizeChoice.value)) {
        const row = document.createElement('tr');
        const label = ['encode','decode'].includes(m.op) ? 'PNG ' + m.op : m.op;
        for (const v of [label, m.median_ms+' ms', m.mp_s.toFixed(2), (m.median_peak_kib/1024).toFixed(1)]) {
            const td = document.createElement('td');
            td.textContent = v;
            row.append(td);
        }
        el('results').append(row);
    }
}
if (repo) {
    el<HTMLAnchorElement>('github').href = 'https://github.com/'+repo;
    el('github').textContent = 'Star on GitHub ↗';
}
sizeChoice.onchange = updateRows;
render();
updateRows();

declare const artPlan: Record<string, string[]>;
const artBase = 'gallery/art/';
const source = 'assets/' + artBase + 'panda.png';
const artCompare = el('art-compare');
const artSplit = el<HTMLInputElement>('art-split');
artSplit.oninput = () => artCompare.style.setProperty('--x',artSplit.value + '%');
const notes: Record<string,string> = {
    general:'Stronger noise removal. Compare the whiskers and eye reflections. Neural models can change fine details.',
    weak:'Gentler noise removal keeps more fur texture and grain. The model still predicts details, including the compass markings.',
    'panda-2k':'Keep the full frame. Lanczos-3 interpolates between existing pixels without inventing new objects.',
    'panda-detail':'Apply a 22% unsharp mask before resizing. Compare the whiskers and the edges of the compass.',
    'panda-3x':'Every third pixel center lines up with the source. Sampling back at those centers gave zero differing RGB pixels on this image.',
};
const outputs = document.querySelectorAll<HTMLButtonElement>('[data-output]');
const zooms = document.querySelectorAll<HTMLButtonElement>('[data-zoom-to]');
const layouts = document.querySelectorAll<HTMLButtonElement>('[data-layout]');
let output = 'general';
let zoom = 'eyes';
let layout = 'pair';
function showOutput() {
    const neural = output === 'general' || output === 'weak';
    const paired = neural && layout === 'pair';
    const detail = zoom !== 'full';
    const file = (neural ? 'panda-' : '') + output + '.png';
    const full = artBase + (neural ? 'sr/' : '') + file;
    const before = neural ? 'Lanczos-3' : 'Original';
    const after = neural ? (output === 'general' ? 'Real-ESRGAN' : 'Real-ESRGAN · WDN') :
        output === 'panda-detail' ? '2K + detail' : output === 'panda-3x' ? 'Exact 3×' : 'Lanczos-3';
    const size = output === 'panda-3x' ? '1800 × 1200' : '2048 × 1365';
    const link = el<HTMLAnchorElement>('art-save');
    link.href = full;
    link.textContent = 'Save PNG · ' + size + ' ↓';
    image('art-after').src = neural && detail ? artBase + 'sr/' + output + '-' + zoom + '.png' : full;
    image('art-before').src = neural
        ? artBase + (detail ? 'sr/2k-' + zoom + '.png' : 'panda-2k.png')
        : artBase + 'panda.png';
    const region = detail ? 'Red panda’s ' + zoom : 'Red panda on a mountain pass';
    image('art-before').alt = region + ' · ' + before;
    image('art-after').alt = region + ' · ' + after;
    artCompare.dataset.zoom = zoom;
    artCompare.dataset.neural = String(neural);
    artCompare.dataset.view = paired ? 'pair' : 'slider';
    el('layouts').hidden = !neural;
    artSplit.hidden = paired;
    el('art-base-save').hidden = !neural;
    el('art-baseline').textContent = before;
    el('art-label').textContent = after;
    el('art-caption').textContent = neural
        ? (detail ? 'Same 512 × 448 crop from two 2K images' : 'Both images are 2048 × 1365')
        : '600 × 400 source and ' + size + ' output';
    el('art-note').textContent = notes[output];
    el('sr-setup').hidden = !neural;
    el('art-command').textContent = neural
        ? 'python3 scripts/prepare-sr.py --model ' + output + '\n' +
          'python3 scripts/art.py ' + source + ' output/' + file + ' --sr4x .cache/sr-' + output + '.bin --long-edge 2048'
        : ['rimg',source,file,...artPlan[file]].join(' ');
    for (const b of outputs) b.setAttribute('aria-pressed',String(b.dataset.output === output));
    for (const b of zooms) b.setAttribute('aria-pressed',String(b.dataset.zoomTo === zoom));
    for (const b of layouts) b.setAttribute('aria-pressed',String(b.dataset.layout === layout));
}
for (const b of outputs) b.onclick = () => { output = b.dataset.output!; showOutput(); };
for (const b of zooms) b.onclick = () => { zoom = b.dataset.zoomTo!; showOutput(); };
for (const b of layouts) b.onclick = () => { layout = b.dataset.layout!; showOutput(); };
showOutput();

const cuts: Record<string,string> = {
    avatar:'Circle', card:'Card', hexagon:'Hexagon', oval:'Oval', compass:'Diamond', banner:'Banner',
};
function chooseCut(key: string) {
    const file = key + '.png';
    const flags = artPlan[file];
    const [x,y,w,h] = flags[1].split(',').map(Number);
    const scale = Number(flags[3])/Math.max(w,h);
    Object.assign(el('cut-window').style,{
        left: x/6+'%', top:y/4+'%', width:w/6+'%', height:h/4+'%',
    });
    el('cut-region').textContent = 'Source region · ' + w + ' × ' + h + ' px at (' + x + ', ' + y + ')';
    el('cut-size').textContent = cuts[key] + ' · ' + Math.round(w*scale) + ' × ' + Math.round(h*scale) + ' · RGBA';
    el<HTMLAnchorElement>('cut-save').href = artBase + file;
    el('cut-save').textContent = 'Save ' + cuts[key].toLowerCase() + ' PNG ↓';
    el('cut-command').textContent = ['rimg',source,file,...flags].join(' ');
    for (const b of el('cut-options').querySelectorAll('button')) {
        b.setAttribute('aria-pressed',String(b.dataset.cut === key));
    }
}
for (const [key,label] of Object.entries(cuts)) {
    const b = document.createElement('button');
    const thumb = new Image();
    thumb.alt = '';
    thumb.loading = 'lazy';
    thumb.src = artBase + key + '.png';
    b.dataset.cut = key;
    b.append(thumb,label);
    b.onclick = () => chooseCut(key);
    el('cut-options').append(b);
}
chooseCut('avatar');
for (const key of ['art','cut','install','prompt-up','prompt-cut']) {
    const codeId = key === 'install' ? 'install-code' : key.startsWith('prompt') ? key : key+'-command';
    copyCommand(key+'-copy',codeId);
}
// Keep the filter deep links shared by the original gallery useful.
if (!location.hash && (params.has('scene') || effects.has(initial))) {
    el('effects').scrollIntoView();
}
