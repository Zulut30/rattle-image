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
let scene = 'summit';
let active = 'duotone';
const pathFor = (key = '') => 'gallery/' + scene + (key ? '-' + key : '') + '.png';
const divider = el<HTMLInputElement>('divider');
function split() { el('compare').style.setProperty('--x',divider.value + '%'); }
divider.oninput = split;
function render() {
    image('before').src = pathFor();
    image('after').src = pathFor(active);
    el('effect').textContent = effects.get(active)!;
    el('count').textContent = effects.size + ' EFFECTS';
    el<HTMLAnchorElement>('download').href = pathFor(active);
    el('command').textContent = 'rimg ' + scene + '.png result.png ' + plates.operations[active];
    el('verify').textContent = 'rimg verify ' + scene + '.png ' + scene + '-restored.png';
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
el('copy').onclick = async () => {
    try {
        await navigator.clipboard.writeText(el('command').textContent!);
        el('copy').textContent = 'Copied';
    } catch {
        const range = document.createRange();
        range.selectNodeContents(el('command'));
        window.getSelection()?.removeAllRanges();
        window.getSelection()?.addRange(range);
        el('copy').textContent = 'Selected';
    }
    setTimeout(() => { el('copy').textContent = 'Copy'; },1800);
};
const sizeChoice = el<HTMLSelectElement>('size');
el('context').textContent = timings.cpu + '. ' + timings.engine + '. One processing thread.';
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
    el('github').textContent = 'GitHub ↗';
}
sizeChoice.onchange = updateRows;
render();
updateRows();
