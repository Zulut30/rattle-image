// The site compares checked-in exports. Detection rectangles use source coordinates.
type Area = {box:number[], confidence:number, text?:string, corrected?:boolean};
type Analysis = {face:Area[],object:Area[],text:Area[],size:string};
type Totals = {before:number,after:number,saved:number,files:{source:string,before:number,after:number}[]};
declare const mediaSamples: {
    ocr:Record<string,Analysis>,reviewed:Record<string,Analysis>,
    face:Record<string,Analysis>,subject:Record<string,Analysis>,
    compression:Totals,lossless:Totals,sizes:Record<string,string>,bytes:Record<string,number>
};
type Comparison = {
    key:string, label:string, title:string, note:string, prompt:string, left:string, right:string,
    before:string, after:string, data:string, link:string, size?:string,
    boxes?:Area[], paired?:boolean, detail?:boolean, position?:number
};
const mediaRoot='gallery/media/';
const original='gallery/art/panda.png';
const portraitSample=mediaSamples.face['astronaut.png'];
const objectSample=mediaSamples.subject['panda.png'];
const textSample=mediaSamples.ocr['captions.png'];
const reviewed=mediaSamples.reviewed['captions.png'];
const jpg=mediaSamples.compression.files.find(f=>f.source.endsWith('/panda-2k.png'))!;
const mb=(n:number)=>(n/1e6).toFixed(2)+' MB';
const kb=(n:number)=>(n/1000).toFixed(1)+' KB';
const bytes=mediaSamples.bytes;
const saved=(before:number,after:number)=>(100*(before-after)/before).toFixed(1)+'%';
const examples:Record<string,Comparison[]>={
    cut:[
      {key:'whole',label:'Full subject',title:'Keep the whiskers.',left:original,right:'edited.png',before:'Source',after:'Detail',position:44,
       note:'IS-Net finds the subject at 1024 px. Rattle follows fine edges at source resolution and reduces background color on translucent strands. No manual mask edits.',
       prompt:'Cut out the whole red panda from assets/gallery/art/panda.png. Use --subject detail --proof. Show the transparent PNG and its mask.',data:'refined-mask.png',link:'Inspect mask'},
      {key:'edit',label:'Old vs new',title:'Check the edges.',left:'whole.png',right:'edited.png',before:'Two passes',after:'Detail',position:30,
       note:'Look below the scarf and along the shoulder. The new automatic mask removes the rocks and keeps the fine whiskers. Both cuts use the same source.',
       prompt:'Compare --subject whole and --subject detail on assets/gallery/art/panda.png without manual edits.',data:'mask.png',link:'Two-pass mask'},
      {key:'whiskers',label:'Whiskers',title:'Follow each strand.',left:'whole.png',right:'edited.png',before:'Two passes',after:'Detail',position:52,
       note:'Both cutouts are enlarged 3.5× here. Move the divider across the right cheek to see which whiskers survive the automatic mask.',
       prompt:'Compare --subject whole and --subject detail on assets/gallery/art/panda.png. Show the same close-up of the whiskers in each cut.',data:'refined-mask.png',link:'Detail mask'},
      {key:'proof',label:'Dark / light',title:'Check for halos.',left:'dark.png',right:'light.png',before:'Dark',after:'Light',position:56,
       note:'The same transparent cutout on two solid backgrounds makes leftover color and missing hair easier to spot.',
       prompt:'Show both --proof backgrounds for the automatic detail cutout of assets/gallery/art/panda.png.',data:'edited.png',link:'Transparent PNG'},
      {key:'hair',label:'Portrait',title:'Hair and helmet.',left:'astronaut.png',right:'portrait-cut.png',size:portraitSample.size,before:'Source',after:'Detail',position:35,
       note:'The model keeps the suit and helmet in this portrait of Eileen Collins. Check fine hair against the checkerboard. Photo courtesy of NASA.',
       prompt:'Cut out assets/gallery/media/astronaut.png with --subject detail --proof and no manual edits.',data:'portrait-cut.png',link:'Open cutout'},
      {key:'compare',label:'Single pass',title:'Beyond the head.',left:'salient.png',right:'whole.png',before:'Single pass',after:'Two passes',position:48,
       note:'The single pass picked out the face and clasp. Compare it with the full subject at the same scale. Neither mask has manual edits.',
       prompt:'Compare --subject salient with --subject whole on assets/gallery/art/panda.png. Show both masks.',data:'mask.png',link:'Two-pass mask'}
    ],
    layers:[
      {key:'frame',label:'Frame',title:'Finish the card.',left:'layer.png',right:'framed.png',size:'660x460',before:'Composite',after:'Gold frame',
       note:'The RGBA frame sits above the illustration. Clearing hidden RGB in the transparent opening reduced the frame file from 270 KB to 5 KB. Visible pixels stayed identical.',
       prompt:'Place assets/gallery/media/frame.png over assets/gallery/media/layer.png at the original size.',data:'frame.png',link:'Frame PNG'},
      {key:'overlay',label:'Overlay',title:'Build a new scene.',left:'ground.png',right:'layer.png',size:'660x460',before:'Backdrop',after:'Subject',position:26,
       note:'The cutout, outline and glow are composited onto a separate duotone backdrop using straight alpha.',
       prompt:'Overlay assets/gallery/media/glow.png on assets/gallery/media/ground.png at 0,0.',data:'ground.png',link:'Backdrop PNG'},
      {key:'outline',label:'Outline',title:'Trace the silhouette.',left:'padded.png',right:'outline.png',size:'660x460',before:'Detail cut',after:'4 px outline',
       note:'A 4 px gold stroke follows the outside of the automatic mask. Padding leaves space around the stroke.',
       prompt:'Use assets/gallery/media/edited.png with 30 px padding and --outline 4,255,220,147,255.',data:'padded.png',link:'Padded PNG'},
      {key:'glow',label:'Glow',title:'Add a warm halo.',left:'outline.png',right:'glow.png',size:'660x460',before:'Outline',after:'17 px glow',
       note:'The soft orange glow follows the alpha channel behind the outline. The opaque fur stays sharp.',
       prompt:'Add --glow 17,255,113,35,245 behind assets/gallery/media/outline.png.',data:'outline.png',link:'Outline PNG'}
    ],
    detect:[
      {key:'face',label:'Face',title:'Find a face.',left:'astronaut.png',right:'astronaut.png',before:'Source',after:'YuNet',size:portraitSample.size,boxes:portraitSample.face,position:23,
       note:'The box comes from a local YuNet pass. The center is a suggested crop focus. Photo of Eileen Collins courtesy of NASA.',
       prompt:'Inspect assets/gallery/media/astronaut.png. Show face coordinates and suggest a crop focus.',data:'face.json',link:'Detection JSON'},
      {key:'object',label:'Subject',title:'Locate the focal point.',left:original,right:original,before:'Source',after:'Saliency',boxes:objectSample.object,position:8,
       note:'The strongest foreground region guides cropping. It covers the head and clasp here. Use the detail cutout to recover more of the silhouette.',
       prompt:'Inspect assets/gallery/art/panda.png. Show the main object bounds and suggest focus coordinates.',data:'subject.json',link:'Detection JSON'}
    ],
    ocr:[
      {key:'ocr',label:'Recognized',title:'Read the artwork.',left:'captions.png',right:'captions.png',before:'Source',after:'7 regions',size:textSample.size,boxes:textSample.text,position:0,
       note:'The Latin and Cyrillic readers got five of seven lines exactly right. Check short words even when confidence is high.',
       prompt:'Read assets/gallery/media/captions.png with --format all. Check every letter against the source.',data:'ocr.json',link:'Raw OCR JSON'},
      {key:'correct',label:'Reviewed',title:'Check the letters.',left:'captions.png',right:'captions.png',size:textSample.size,before:'Source',after:'Reviewed',boxes:reviewed.text,position:0,
       note:'Two human corrections restore the Polish Ł and the Cyrillic Маг. The transcript changes. The image stays untouched.',
       prompt:'For assets/gallery/media/captions.png, correct line 6 to Łowca and line 7 to Маг 20 HP. Export CSV and JSON with original readings.',data:'reviewed.json',link:'Reviewed JSON'}
    ],
    covers:[
      {key:'focus',label:'Focus',title:'Move the crop.',left:'center.png',right:'focused.png',size:'400x225',before:'Center',after:'Focus 33,25',
       note:'A centered 16:9 crop clips the ears. Raising the focus keeps them inside the thumbnail.',
       prompt:'Make a 400 × 225 thumbnail from assets/gallery/art/panda.png with --focus 33,25. Check both ears.',data:'sizes.json',link:'Preset profile'},
      ...['article','youtube','telegram','square','portrait','shorts','thumb','tile'].map(key=>({
        key,label:key[0].toUpperCase()+key.slice(1),title:mediaSamples.sizes[key].replace('x',' × '),left:original,right:key+'.png',before:'Source',after:key==='tile'?'Custom':'Preset',paired:true,
        note:'The source and export are shown at their own aspect ratios. A false text detection on the eye was reviewed and excluded.'+(key==='shorts'?' Focus was adjusted to 36%, 32% for Shorts alone.':''),
        prompt:'Export '+key+' at '+mediaSamples.sizes[key]+' from assets/gallery/art/panda.png. Check the focus and preview the result.',data:'sizes.json',link:'Preset profile'}))
    ],
    expand:[
      {key:'expand',label:'Local fill',title:'Keep every edge.',left:'fit.png',right:'backdrop.png',before:'Empty margins',after:'Blur fill',size:'800x400',
       note:'The original sits in an 800 × 400 canvas. Rattle fills the margins with a blurred duplicate and verifies the center. This mode works offline.',
       prompt:'Use --keep-all --blur-fill on assets/gallery/art/panda.png to make an 800 × 400 cover. Preserve the full image.',data:'fit.png',link:'Unfilled PNG'},
      {key:'outpaint',label:'API preview',title:'Review before upload.',left:original,right:'fit.png',before:'Source',after:'Pending fill',paired:true,
       note:'This is the actual preflight layout. The checkerboard marks the area for FLUX. No paid request was made. A finished AI example is available on the provider’s site.',
       prompt:'Preview a full-frame 800 × 400 outpainting job. Show margins and calculate the budget before sending anything. Keep it local.',data:'https://docs.bfl.ai/flux_tools/flux_outpainting',link:'FLUX example'}
    ],
    compress:[
      ...[false,true].map(detail=>({key:detail?'detail':'web',label:detail?'Eye detail':'2K web',title:'Same dimensions.',left:'gallery/art/panda-2k.png',right:'web.jpg',size:'2048x1365',before:mb(jpg.before)+' PNG',after:mb(jpg.after)+' JPEG',detail,
        note:'Adaptive quality selected 84 for this 4:4:4 JPEG. This export is lossy. Compare the fur at higher magnification.',
        prompt:'Optimize assets/gallery/art with --web. Keep transparent PNGs lossless and report byte savings.',data:'compression.json',link:'Web report'})),
      {key:'adaptive',label:'Old vs new',title:'Compare two JPEGs.',left:'web-q92.jpg',right:'web.jpg',size:'2048x1365',detail:true,
       before:mb(bytes['web-q92.jpg'])+' · Q92',after:mb(jpg.after)+' · Q84',
       note:'The previous encoder used quality 92 for every image. The new encoder picked 84 for this one. Compare the eye reflections in the same 2K crop. Both files are lossy.',
       prompt:'Compare assets/gallery/media/web-q92.jpg with the adaptive --web export of assets/gallery/art/panda-2k.png. Report file sizes and inspect the fur.',data:'compression.json',link:'Web report'},
      {key:'alpha',label:'Transparent frame',title:'An empty center.',left:'frame-before.png',right:'frame.png',size:'660x460',
       before:kb(bytes['frame-before.png']),after:kb(bytes['frame.png']),
       note:'Both frames look identical. Removing hidden RGB from fully transparent pixels leaves every visible color and alpha value intact. Keep the original for editing.',
       prompt:'Optimize assets/gallery/media/frame-before.png with --clear-hidden. Report cleared_pixels and check the visible frame.',data:'docs/MEDIA.html#transparent-layers',link:'Hidden RGB guide'},
      {key:'text-safe',label:'Text protection',title:'Keep lettering sharp.',left:'captions.png',right:'captions-optimized.png',size:textSample.size,
       before:kb(bytes['captions.png']),after:kb(bytes['captions-optimized.png']),
       note:'The detector found seven text regions, so --protect-text kept this image as a lossless PNG. Check the fine lettering and accents on both sides.',
       prompt:'Optimize assets/gallery/media/captions.png with --web --protect-text. Report the detected regions and verify the PNG is lossless.',data:'ocr.json',link:'Text regions'},
      {key:'png',label:'Lossless',title:'Identical pixels.',left:'gallery/art/panda-2k.png',right:'lossless.png',size:'2048x1365',before:mb(jpg.before)+' PNG',after:mb(bytes['lossless.png'])+' PNG',
       note:'The pixel values and metadata match. The encoder tries multiple row filters and keeps the original if no candidate is smaller.',
       prompt:'Losslessly optimize the PNGs in assets/gallery/art. Preserve the originals and return the savings report.',data:'lossless.json',link:'PNG report'}
    ]
};
function mediaPath(file:string) {
    return /^(https:|gallery\/|docs\/)/.test(file)? file : mediaRoot+file+'?v='+bytes[file];
}
const rangeMedia=el<HTMLInputElement>('media-slider');
function splitMedia(n:number) {
    rangeMedia.value=String(n);
    const frame=el('media-frame');
    frame.style.setProperty('--x',n+'%');
    frame.dataset.only=n===100?'before':n===0?'after':'split';
    document.querySelectorAll<HTMLButtonElement>('[data-split]').forEach(btn=>{
        btn.setAttribute('aria-pressed',String(btn.dataset.split===(n===0?'0':n===100?'100':'44')));
    });
}
rangeMedia.oninput=()=>splitMedia(Number(rangeMedia.value));
document.querySelectorAll<HTMLButtonElement>('[data-split]').forEach(btn=>btn.onclick=()=>splitMedia(Number(btn.dataset.split)));
const mediaTabs=Array.from(document.querySelectorAll<HTMLButtonElement>('[data-tool]'));
function showMedia(tool:string,item:Comparison,update=false) {
    const frame=el('media-frame');
    const [w,h]=(item.size||'600x400').split('x').map(Number);
    const paired=Boolean(item.paired);
    const transcript=tool==='ocr';
    frame.classList.toggle('transcript',transcript);
    const detection=tool==='detect';
    const info=el('media-info');
    info.replaceChildren();
    frame.classList.toggle('paired',paired);
    frame.classList.toggle('closeup',Boolean(item.detail));
    frame.classList.toggle('whiskers',item.key==='whiskers');
    frame.style.aspectRatio=paired?'3/2':item.detail?'3/2':w+'/'+h;
    frame.style.maxWidth=paired?'100%':'min(100%,'+(w/h*550)+'px)';
    el('media-slider').hidden=paired;
    el('media-slider').parentElement!.querySelector<HTMLElement>('.line')!.hidden=paired;
    document.querySelector<HTMLElement>('.media-bar .switch')!.hidden=paired;
    image('media-before').src=mediaPath(item.left);
    image('media-after').src=mediaPath(item.right);
    image('media-before').alt=item.before+' — '+item.title;
    image('media-after').alt=item.after+' — '+item.title;
    el('media-a').textContent=item.before;
    el('media-b').textContent=item.after;
    el('media-name').textContent=item.title;
    el('media-caption').textContent=item.note;
    el('media-command').textContent='$rattle-media '+item.prompt;
    const link=el<HTMLAnchorElement>('media-data');
    link.href=mediaPath(item.data);
    link.textContent=item.link+' ↗';
    const download=el<HTMLAnchorElement>('media-get');
    const source=el<HTMLAnchorElement>('media-source');
    source.hidden=tool!=='cut' && tool!=='compress';
    source.href=mediaPath(item.left);
    download.href=mediaPath(transcript?'reviewed.csv':detection?item.data:item.right);
    download.textContent=transcript?'Reviewed CSV ↓':detection?'Save JSON ↓':item.key==='outpaint'?'Save preview ↓':
        (source.hidden?'Save ':'After ')+(item.right.endsWith('jpg')?'JPEG':'PNG')+' ↓';
    const boxes=el('media-boxes');
    boxes.replaceChildren();
    for(const area of item.boxes||[]) {
        const [l,t,r,b]=area.box;
        const box=document.createElement('span');
        Object.assign(box.style,{left:l/w*100+'%',top:t/h*100+'%',width:(r-l)/w*100+'%',height:(b-t)/h*100+'%'});
        boxes.append(box);
        const row=document.createElement('div');
        row.textContent=transcript?area.text!:('['+area.box.join(', ')+'] · '+(area.confidence*100).toFixed(1)+'%');
        if(area.corrected) row.textContent+=' ✓';
        if(area.corrected) row.className='fixed';
        info.append(row);
    }
    if(tool==='compress'){
        const before=item.left.startsWith('gallery/')?jpg.before:bytes[item.left];
        const after=bytes[item.right];
        const stat=document.createElement('strong');
        stat.className='savings';
        stat.textContent=saved(before,after)+' smaller · '+(before-after).toLocaleString('en-US')+' bytes saved';
        info.append(stat);
        if(['web','detail','png'].includes(item.key)){
            const report=item.key==='png'?mediaSamples.lossless:mediaSamples.compression;
            info.append(report.files.length+' gallery files · '+mb(report.before)+' → '+mb(report.after)+' · '+saved(report.before,report.after)+' saved');
        }
    }
    if(tool==='expand'){
        const a=document.createElement('a');
        a.href='docs/MEDIA.html#paid-outpainting'; a.textContent='Budget and API setup ↗'; info.append(a);
    }
    const url=new URL(location.href);
    url.searchParams.set('media',item.key);
    url.hash='media';
    el<HTMLAnchorElement>('media-link').href=url.href;
    if(update) history.replaceState(null,'',url);
    mediaTabs.forEach((tab,i)=>{
        const selected=tab.dataset.tool===tool;
        tab.setAttribute('aria-pressed',String(selected));
        if(selected) el('media-index').textContent='0'+(i+1)+' / '+tab.textContent;
    });
    const options=el('media-options');
    if(options.dataset.group!==tool){
        options.replaceChildren();
        options.dataset.group=tool;
        examples[tool].forEach(sample=>{
            const button=document.createElement('button');
            button.dataset.sample=sample.key;
            button.textContent=sample.label;
            button.onclick=()=>showMedia(tool,sample,true);
            options.append(button);
        });
    }
    options.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.sample===item.key)));
    splitMedia(item.position??44);
}
for(const btn of mediaTabs) {
    const tool=btn.dataset.tool!;
    btn.onclick=()=>showMedia(tool,examples[tool][0],true);
}
const sectionKey=Object.keys(examples).find(group=>examples[group].some(e=>e.key===params.get('media')))||'cut';
showMedia(sectionKey,examples[sectionKey].find(e=>e.key===params.get('media'))||examples[sectionKey][0]);
for(const id of ['media-setup','media-models','prompt-whole','prompt-web']) copyCommand(id+'-copy',id);
copyCommand('media-copy','media-command');
