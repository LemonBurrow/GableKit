'use strict';
const GALLERY='https://gablekit.spunky-cream-9678.chatgpt.site';
const $=id=>document.getElementById(id), modal=document.querySelector('dialog'),toast=document.querySelector('output');
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// The static edition (itch.io, GitHub Pages) has no server: no gallery, studio or publishing.
const STATIC=document.documentElement.dataset.edition==='static',HOST=document.documentElement.dataset.host;
let lang=pickLanguage(savedLanguage(),navigator.languages||[navigator.language]);
function savedLanguage(){try{return localStorage.getItem('gk.language')}catch{return null}}
const t=(key,values={})=>TEXT[key][lang].replace(/\{(\w+)\}/g,(_,name)=>values[name]);
const fault=(key,extra={})=>Object.assign(Error(t(key)),{known:true},extra);
let mine=false,favorites=false,detailed=false,warned=false,shown=null,notice=()=>'',posts=[],examples=[],local=[],next=null,timer,epoch=0;
function notify(message){
  if(modal.open){$('alert').textContent=message;return}
  toast.hidden=false;toast.textContent=message;clearTimeout(timer);timer=setTimeout(()=>toast.hidden=true,7000);
}
function task(fn){return async e=>{
  const b=e?.currentTarget;
  if(b instanceof HTMLButtonElement)b.disabled=true;
  $('alert').textContent='';
  try{await fn(e)}
  catch(error){notify(error instanceof SyntaxError?t('jsonError'):error.known?error.message:t('unexpected'))}
  finally{if(b instanceof HTMLButtonElement&&!b.dataset.locked)b.disabled=false}
}}
function read(name,fallback){
  try{return JSON.parse(localStorage.getItem('gk.'+name))??fallback}
  catch{if(!warned){warned=true;notify(t('readError'))}return fallback}
}
function write(name,value){
  try{localStorage.setItem('gk.'+name,JSON.stringify(value))}
  catch{throw fault('writeError')}
}
const remove=name=>localStorage.removeItem('gk.'+name);
async function api(op,data){
  let r,value;
  try{
    r=await fetch('/api/'+op,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:AbortSignal.timeout(18000)});
    value=await r.json();
  }catch{throw fault('unavailable')}
  if(!r.ok)throw fault(Object.hasOwn(TEXT,'error'+r.status)?'error'+r.status:'unavailable',{status:r.status});
  return value;
}
function show(html){
  $('panel').innerHTML=html;$('alert').textContent='';toast.hidden=true;
  if(!modal.open)modal.showModal();modal.scrollTop=0;
}
$('close').onclick=()=>modal.close();
modal.onclose=()=>{if(location.hash)history.replaceState(null,'',location.pathname)};
const choices=(field,items)=>Object.fromEntries([['auto',t('auto')],...items.map(k=>[k,label(field+'.'+k,lang)])]);
const forms=()=>choices('form',['jetty','veranda','arcade','pods','reef','treehouse']);
const skins=()=>choices('covering',['planks','thatch','shell','leaves','tiles']);
function picker(id,name,items,value){
  return '<label>'+name+'<select id="'+id+'">'+Object.entries(items).map(([k,v])=>'<option value="'+esc(k)+'" '+(value===k?'selected':'')+'>'+esc(v)+'</option>').join('')+'</select></label>';
}
const set=(id,text)=>{if($(id))$(id).textContent=text};
function localize(){
  document.documentElement.lang=lang;
  for(const e of document.querySelectorAll('[data-t]'))e.textContent=t(e.dataset.t,{host:HOST});
  for(const id of ['world','use','prompt']){$(id).previousElementSibling.textContent=t(id);$(id).placeholder=t(id+'Example')}
  $('lang').ariaLabel=t('language');$('lang').value=lang;$('close').ariaLabel=t('close');
  const form=$('form')?.value,skin=$('covering')?.value;
  $('settings').innerHTML=picker('form',t('form'),forms(),form||'auto')+picker('covering',t('covering'),skins(),skin||'auto');
  const groups=['world','use','form','covering'],known=c=>label(c,lang);
  $('lexicon').innerHTML=[...groups,'details'].map(g=>'<dt>'+esc(t(g))+'</dt><dd>'+Object.keys(CONCEPTS).filter(c=>{
    const field=c.split('.')[0];return field!=='without'&&(groups.includes(field)?field===g:g==='details');
  }).map(c=>esc(known(c))).join(' · ')+'</dd>').join('');
  for(const w of examples){
    w.title=t(w.id);
    w.prompt=w.words.map(known).join(' ');
  }
  if(!STATIC){
    $('search').ariaLabel=$('search').placeholder=t('search');$('sort').ariaLabel=t('sort');
    const at=Math.max(0,$('sort').selectedIndex);
    $('sort').replaceChildren(...['newest','liked','byTitle'].map(k=>new Option(t(k))));$('sort').selectedIndex=at;
    set('policyRules',t('rules')+' '+t('policyReport'));
  }
  set('heading',STATIC?t('staticExamples'):t(mine?'mine':'heading'));set('notice',notice());
  status();results();draw();
}
let engine,ready=false,failed=false,running=false,serial=0,bootTimer;
const queue=[];
function status(){
  $('retry').hidden=!failed;
  $('status').textContent=t(failed?'engineError':!ready?'booting':running?'drawingStatus':STATIC?'staticReady':'ready');
}
function pump(){
  if(ready&&!running&&queue.length){running=true;engine.postMessage({id:queue[0].id,input:queue[0].input})}
  status();
}
function render(input,background=false){
  if(failed)return Promise.reject(fault('engineError'));
  return new Promise((resolve,reject)=>{
    const job={id:++serial,input,resolve,reject};
    if(background)queue.push(job);else queue.splice(running?1:0,0,job);
    pump();
  });
}
function boot(){
  failed=false;status();
  function stop(){
    clearTimeout(bootTimer);engine?.terminate();ready=running=false;failed=true;
    queue.splice(0).forEach(j=>j.reject(fault('engineError')));status();draw();
  }
  try{engine=new Worker('engine.js')}catch{return stop()}
  bootTimer=setTimeout(stop,90000);engine.onerror=stop;
  engine.onmessage=({data})=>{
    if(data.ready){clearTimeout(bootTimer);ready=true;draw();return pump()}
    if(!running||data.id!==queue[0].id)return stop();
    const job=queue.shift();running=false;
    if(data.failed||data.result.invalid)job.reject(fault('invalid'));
    else job.resolve(data.result);
    pump();
  };
}
$('retry').onclick=()=>{boot();draw()};
function art(w){
  const src=w.image||(w.png?'data:image/png;base64,'+w.png:'');
  return '<div class="art">'+(src?'<img alt="'+esc(w.title)+'" src="'+esc(src)+'">':'<span>'+t(failed?'engineError':'drawing')+'</span>')+'</div>';
}
async function painted(w,background=false){
  if(!w.png&&!w.image){
    const {items}=await render({spec:w.spec},background);
    Object.assign(w,items[0]);
  }
  return w;
}
const observer=new IntersectionObserver(entries=>{
  for(const {target,isIntersecting} of entries)if(isIntersecting){
    observer.unobserve(target);target.paint();
  }
},{rootMargin:'200px'});
function cards(target,list,open,variants=false){
  if(!variants)observer.disconnect();
  target.replaceChildren();
  for(const w of list){
    const item=document.createElement('article');
    const tag=t(variants?'option':w.image?'sample':w.hidden?'hidden':w.private?'private':'public');
    const meta=w.image?w.prompt:variants?forms()[w.effective]+' · '+t('seed',{n:w.spec.seed}):(w.nick||t('anonymous'))+(w.likes!=null?' · ♥ '+w.likes:'');
    item.innerHTML='<button class="tile">'+art(w)+'<span class="tag">'+tag+'</span><strong>'+esc(w.title)+'</strong><em>'+esc(meta)+'</em></button>';
    item.firstChild.onclick=task(()=>open(w));
    if(!variants&&!STATIC){
      const star=document.createElement('button');star.className='star';
      const on=read('stars',[]).includes(w.id);
      star.ariaLabel=t('favorite',{title:w.title});star.ariaPressed=on;star.textContent=on?'★':'☆';
      star.onclick=task(()=>{
        const stars=new Set(read('stars',[]));
        if(stars.has(w.id))stars.delete(w.id);else stars.add(w.id);
        write('stars',[...stars]);draw();
      });
      item.append(star);
    }
    target.append(item);
    if(ready&&!w.image&&!w.png){
      item.paint=async()=>{
        const box=item.querySelector('.art');
        try{await painted(w,true);box.outerHTML=art(w)}
        catch(e){box.textContent=e.message}
      };
      observer.observe(item);
    }
  }
}
function draw(){
  if(STATIC)return cards($('gallery'),examples,edit);
  const q=$('search').value.trim().toLowerCase(),stars=read('stars',[]);
  const list=(mine?local:ready?[...posts,...examples]:[...examples,...posts]).filter(w=>(!favorites||stars.includes(w.id))&&[w.title,w.nick,w.prompt].join(' ').toLowerCase().includes(q));
  if($('sort').selectedIndex===1)list.sort((a,b)=>(b.likes||0)-(a.likes||0));
  if($('sort').selectedIndex===2)list.sort((a,b)=>a.title.localeCompare(b.title,document.documentElement.lang));
  cards($('gallery'),list,async w=>w.image?edit(w):w.private?edit(await painted(w)):w.key?reopen(w.id,w.key):visit(w.id));
  if(!list.length)$('gallery').textContent=t(mine?'emptyMine':'empty');
  $('more').hidden=mine||!next;
}
function remember(w,key,slot){
  write('work.'+w.id,{id:w.id,key,prompt:w.prompt||''});
  if(slot)remove(slot);
}
async function owner(id,key){
  const w=await api('owner',{id,key});
  return {...w,key,share:!!w.prompt,prompt:w.prompt||read('work.'+w.id,{})?.prompt||''};
}
async function reopen(id,key){
  const w=await owner(id,key);
  remember(w,key);
  try{await painted(w)}catch(e){
    edit(w);
    for(const k of ['png','json','change','vary','apply','save'])$(k).disabled=true;
    notify(e.message);return;
  }
  edit(w);
}
const say=text=>{notice=text;set('notice',text())};
async function refresh(personal,more=false){
  const version=++epoch;
  mine=personal;
  set('heading',t(mine?'mine':'heading'));
  $('home').setAttribute('aria-pressed',!mine);$('mine').setAttribute('aria-pressed',mine);
  say(()=>'');draw();
  try{
    if(personal){
      const works=new Map();let missed=0;
      let names=[];try{names=Object.keys(localStorage)}catch{throw fault('readError')}
      for(const n of names.filter(n=>n.startsWith('gk.draft.'))){
        const w=read(n.slice(3));if(w)works.set(w.id,w);
      }
      local=[...works.values()];draw();
      for(const n of names.filter(n=>/^gk\.(work|pending)\./.test(n))){
        if(version!==epoch)return;
        const slot=n.slice(3),record=read(slot);
        try{
          const w=await owner(record.id,record.key);
          if(!record.id){w.prompt=w.prompt||record.prompt;remember(w,w.key,slot)}
          works.set(w.id,w);
        }catch{missed++}
      }
      if(version!==epoch)return;
      if(missed)say(()=>t('missed',{n:missed}));
      local=[...works.values()];
    }else{
      const result=await api('list',{before:more?next:Number.MAX_SAFE_INTEGER});
      if(version!==epoch)return;
      posts=more?posts.concat(result.items):result.items;next=result.next;
    }
  }catch(e){if(version===epoch)say(()=>e.known?e.message:t('unexpected'))}
  if(version===epoch)draw();
}
if(!STATIC){
  $('fav').onclick=()=>{$('fav').setAttribute('aria-pressed',favorites=!favorites);draw()};
  $('sort').onchange=$('search').oninput=draw;
  $('home').onclick=task(()=>refresh(false));$('mine').onclick=task(()=>refresh(true));$('more').onclick=task(()=>refresh(false,true));
}

function markPrevious(){if(shown){shown.stale=true;$('results').firstElementChild.textContent=t('previous')}}
function mode(detail){
  detailed=detail;markPrevious();$('settings').hidden=!detail;
  for(const id of ['world','use','prompt']){
    const input=$(id);input.parentNode.hidden=(id==='prompt')!==detail;input.required=!input.parentNode.hidden;
  }
  $('quick').setAttribute('aria-pressed',!detail);$('detail').setAttribute('aria-pressed',detail);
}
$('quick').onclick=()=>mode(false);$('detail').onclick=()=>mode(true);$('build').oninput=markPrevious;
function results(){
  if(!shown)return;
  const {data,read,items,notes,prompt,stale}=shown;
  $('results').hidden=false;$('results').firstElementChild.textContent=t(stale?'previous':'pick');
  $('notes').textContent=[data.spec?t('specified'):prompt,...explain(notes,read,lang,t)].join(' / ');
  cards($('choices'),items,edit,true);
}
async function make(data,title,prompt,parent=''){
  // The engine gets known words; everything shown, saved or published keeps the original text.
  const read=understand(data.prompt||'',lang),known='prompt' in data;
  const r=known&&!read.prompt?{needsCustom:true}:await render({...data,...(known?{prompt:read.prompt}:{}),count:3});
  if(r.needsCustom){
    if(parent)throw fault('useSupported');
    return custom(t('chooseHere'));
  }
  modal.close();
  shown={data,read,prompt,notes:r.notes,items:r.items.map((v,i)=>({...v,title:title.slice(0,57)+' '+(i+1),prompt,parent}))};
  results();
  $('results').scrollIntoView({block:'start'});
}
$('build').onsubmit=task(async e=>{
  e.preventDefault();if($('create').disabled)return;
  const prompt=detailed?$('prompt').value:$('world').value+' '+$('use').value;
  $('create').disabled=true;
  try{await make(detailed?{prompt,form:$('form').value,covering:$('covering').value}:{prompt},t('newBuilding'),prompt)}
  finally{$('create').disabled=false}
});
function download(name,blob){
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function jsonFile(name,data){download(name+'.json',new Blob([data],{type:'application/json'}))}
async function png(w){
  if(w.image){const r=await fetch(w.image);if(!r.ok)throw fault('downloadError');return download('gable.png',await r.blob())}
  download('gable.png',new Blob([Uint8Array.from(atob(w.png),c=>c.charCodeAt(0))],{type:'image/png'}));
}
function publicSpec(input){
  const s=structuredClone(input);
  if(typeof s.world==='object'&&!['cloud','fairy-grove','coral-kingdom','remix'].includes(s.world.name))s.world.name='studio';
  if(!['herbalist','smithy','bookshop','music-shop','observatory','reading-room','post-office'].includes(s.recipe.name))s.recipe.name='custom-shop';
  return s;
}
function draft(w,fields){
  const id=w.private?w.id:'d'+crypto.randomUUID();
  if(w.private&&read('draft.'+id)?.revision!==w.revision)throw fault('error409',{status:409});
  const item={id,spec:w.spec,title:fields.title,nick:fields.nick,prompt:w.prompt||'',parent:w.parent||'',private:true,revision:w.private?w.revision+1:1};
  write('draft.'+id,item);
  return {...item,design:w.design,png:w.png,image:w.image};
}
const known=(field,name,extra={})=>extra[name]||(WORDS[lang][field+'.'+name]?label(field+'.'+name,lang):name);
function summary(s){
  const world=typeof s.world==='string'?s.world:s.world.name;
  return [known('world',world,{'coral-kingdom':label('world.coral',lang),'fairy-grove':label('world.fairy',lang),studio:t('custom'),remix:t('remix')}),
    known('use',s.recipe.name,{'custom-shop':t('custom')}),forms()[s.form||'auto'],s.lot.join('×'),skins()[s.covering||'auto']].join(' · ');
}
function edit(original){
  // Samples and variants open as independent unpublished drafts.
  const w={...original},own=!!w.key,s=w.spec;
  const shown=JSON.stringify(s,null,2);
  show('<div>'+art(w)+'<p>'+esc(summary(s))+'</p>'+
    '<div class="row"><button id="png">'+t('transparentPng')+'</button><button id="json">'+t('designJson')+'</button><button id="vary">'+t('vary')+'</button></div>'+
    '<div class="row">'+picker('bodyEdit',t('form'),forms(),s.form||'auto')+picker('skinEdit',t('covering'),skins(),s.covering||'auto')+'<button id="change">'+t('apply')+'</button></div>'+
    '<details><summary>'+t('editSpec')+'</summary><p>'+t('specHelp')+'</p><textarea id="spec" aria-label="JSON" maxlength="20000">'+esc(shown)+'</textarea><button id="apply">'+t('redraw')+'</button></details></div>'+
    (STATIC?'<div><h2 id="dialog-title">'+esc(w.title)+'</h2><p>'+esc(w.prompt||t('noPrompt'))+'</p><p>'+t('staticKeep')+'</p><p><a href="'+GALLERY+'" target="_blank" rel="noopener noreferrer">'+t('staticSite')+'</a></p></div>':
    '<div><h2 id="dialog-title">'+(own?t('manage'):t('saveStudio'))+'</h2>'+
    '<label>'+t('title')+'<input id="title" maxlength="60" value="'+esc(w.title)+'"></label>'+
    '<label>'+t('nick')+'<input id="nick" maxlength="24" placeholder="'+t('anonymous')+'" value="'+esc(w.nick)+'"></label>'+
    '<p>'+esc(w.prompt||t('noPrompt'))+'</p>'+
    [['visible',t('visible'),w.visible??own],['share',t('share'),w.share],['remix',t('remixOn'),w.remix]].map(([id,name,checked])=>'<label><input id="'+id+'" type="checkbox" '+(checked?'checked':'')+'> '+name+'</label>').join('')+
    '<p>'+t('publishHelp')+' '+t('rules')+'</p>'+
    '<div class="row"><button class="cta" id="save"></button>'+(own?'<button id="backup">'+t('backup')+'</button>'+(w.hidden?'':'<button id="link">'+t('copyLink')+'</button>'):'')+
    (own||w.private?'<button id="remove">'+t('remove')+'</button>':'')+'</div></div>'));
  if(w.legacy)notify(t('legacy'));
  $('png').onclick=task(()=>png(w));$('json').onclick=()=>jsonFile('gable',w.design);
  $('vary').onclick=task(()=>make({spec:{...s,seed:crypto.getRandomValues(new Uint32Array(1))[0]}},t('variation'),w.prompt,w.parent));
  const fields=()=>STATIC?{}:({title:$('title').value.trim(),nick:$('nick').value.trim(),visible:$('visible').checked,share:$('share').checked,remix:$('remix').checked});
  async function redraw(controls){
    const spec=JSON.parse($('spec').value);
    if(controls){
      spec.form=$('bodyEdit').value;spec.covering=$('skinEdit').value;
      if(typeof spec.world==='object'){delete spec.world.covering;delete spec.world.form}
      delete spec.recipe.form;
    }
    const result=await render({spec});
    edit({...w,...fields(),...result.items[0],image:null,legacy:false});
  }
  $('change').onclick=task(()=>redraw(true));$('apply').onclick=task(()=>redraw(false));
  if(STATIC)return;
  const sync=()=>{
    $('share').disabled=!$('visible').checked||!w.prompt;$('remix').disabled=!$('visible').checked;
    $('save').textContent=t($('visible').checked?(own?'update':'publish'):own?'unpublish':'savePrivate');
  };
  $('visible').onchange=sync;sync();
  if(w.legacy)$('save').disabled=true;else if(w.hidden)notify(t('hiddenNotice'));
  const auth={id:w.id,key:w.key,revision:w.revision};
  function conflict(e){
    if(e.status===409&&(own||w.private)){
      const b=document.createElement('button');b.textContent=t('reload');b.id='reload';
      b.onclick=task(async()=>{
        if(own)return reopen(w.id,w.key);
        const current=read('draft.'+w.id);if(!current)throw fault('error404');
        edit(await painted(current));
      });
      $('save').replaceWith(b);$('remove').remove();
    }
    throw e;
  }
  async function erase(){
    if(own){await api('delete',auth);remove('work.'+w.id)}
    else{
      if(read('draft.'+w.id)?.revision!==w.revision)throw fault('error409',{status:409});
      remove('draft.'+w.id);
    }
  }
  $('save').onclick=task(async()=>{
    const f=fields();
    if(!f.title)throw fault('needTitle');
    if($('bodyEdit').value!==(s.form||'auto')||$('skinEdit').value!==(s.covering||'auto')||$('spec').value!==shown)throw fault('redrawFirst');
    try{
      if(!f.visible){
        const copy=await painted(w);
        const saved=draft(copy,f);
        if(own)await erase();
        edit(saved);notify(t('savedHere'));
      }else{
        if(!own&&!w.pending)w.pending={slot:'pending.'+crypto.randomUUID(),key:Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('')};
        const key=own?w.key:w.pending.key,slot=own?null:w.pending.slot;
        if(!own)write(slot,{id:'',key,prompt:w.prompt||''});
        const spec=publicSpec(s);
        const payload={id:own?w.id:'',key,revision:own?w.revision:0,title:f.title,nick:f.nick,share:f.share,remix:f.remix,prompt:f.share?w.prompt:'',parent:w.parent||'',spec};
        let r;
        try{r=await api('save',payload)}
        catch(e){if(slot&&[400,403,413,422,429].includes(e.status))remove(slot);throw e}
        const saved=r.recovered?{...r,key,share:!!r.prompt,prompt:r.prompt||w.prompt}:{...w,...f,...r,key,private:false,spec,pending:null};
        remember(saved,key,slot);
        edit(await painted(saved));
        if(!saved.hidden)notify(t(r.recovered?'recovered':'published'));
      }
    }catch(e){conflict(e)}
    await refresh(mine);
  });
  if(own){
    $('backup').onclick=()=>jsonFile('gable-key-'+w.id,JSON.stringify({id:w.id,key:w.key}));
    if($('link'))$('link').onclick=task(()=>link(w.id));
  }
  if(own||w.private)$('remove').onclick=task(async()=>{
    if(!confirm(t('confirmRemove')))return;
    try{await erase()}catch(e){conflict(e)}
    modal.close();await refresh(mine);
  });
}
async function copy(text){try{await navigator.clipboard.writeText(text)}catch{throw fault('copyFailed')}}
async function link(id){await copy(location.origin+'/#'+id);notify(t('linkCopied'))}
async function visit(id){
  if(!/^[a-f0-9]{32}$/.test(id))throw fault('error404');
  const w=await api('get',{id});
  let broken;
  try{await painted(w)}catch(e){broken=e.message}
  history.replaceState(null,'','/#'+id);
  show('<div>'+art(w)+'</div><div><h2 id="dialog-title">'+esc(w.title)+'</h2><p>'+esc(w.nick||t('anonymous'))+'</p>'+
    '<div class="row"><button id="like" aria-label="'+t('like')+' · '+w.likes+'">♥ '+w.likes+'</button><button id="link">'+t('copyLink')+'</button><button id="png">PNG</button><button id="json">JSON</button><button id="report">'+t('report')+'</button></div>'+
    (w.parent?'<button id="parent">'+t('viewOriginal')+'</button>':'')+
    (w.prompt?'<p>'+esc(w.prompt)+'</p><div class="row"><button id="copy">'+t('copyPrompt')+'</button><button id="reuse">'+t('reusePrompt')+'</button></div>':'<p>'+t('privatePrompt')+'</p>')+
    (w.remix?'<label>'+t('sameWorld')+'<input maxlength="240" id="other" placeholder="'+esc(t('otherUse'))+'"></label><button class="cta" id="mix">'+t('remix')+'</button>':'')+'</div>');
  $('link').onclick=task(()=>link(id));$('png').onclick=task(()=>png(w));$('json').onclick=()=>jsonFile('gable',w.design);
  $('like').onclick=task(async e=>{
    const b=e.currentTarget,updated=await api('like',{id});b.textContent='♥ '+updated.likes;b.ariaLabel=t('like')+' · '+updated.likes;b.dataset.locked='1';
    const post=posts.find(p=>p.id===id);if(post)post.likes=updated.likes;draw();
  });
  $('report').onclick=task(async e=>{
    const b=e.currentTarget;await api('report',{id});b.dataset.locked='1';notify(t('reported'));
  });
  if(broken){$('png').disabled=$('json').disabled=true;if($('mix'))$('mix').disabled=true;notify(broken)}
  if(w.parent)$('parent').onclick=task(()=>visit(w.parent));
  if(w.prompt){
    $('copy').onclick=task(async()=>{await copy(w.prompt);notify(t('copied'))});
    $('reuse').onclick=()=>{modal.close();mode(true);$('prompt').value=w.prompt;$('prompt').focus()};
  }
  if(w.remix)$('mix').onclick=task(()=>{
    const {world,form,covering}=w.spec,prompt=$('other').value;
    return make({fixed:{world,form,covering},prompt},t('remix'),prompt,id);
  });
}

function custom(message='',input={}){
  if(!examples.length)throw fault('waitExamples');
  const options=Object.fromEntries(examples.flatMap((w,i)=>w.spec.recipe.bays.map((b,j)=>[i+'-'+j,w.title+' · '+(j+1)+': '+t(b.opening)])));
  options.empty=t('leaveEmpty');
  const worlds=Object.fromEntries(examples.map((w,i)=>[i,label(w.words[0],lang)]));
  show('<div><h2 id="dialog-title">'+t('custom')+'</h2><p>'+esc(message)+'</p>'+
    '<label>'+t('buildingName')+'<input id="customTitle" maxlength="60"></label>'+
    picker('shape',t('world'),worlds)+picker('customForm',t('form'),forms())+picker('skin',t('covering'),skins())+
    picker('left',t('displayA'),options,'5-0')+picker('right',t('displayB'),options,'5-1')+
    '</div><div><label>'+t('worldJson')+'<textarea id="cw" maxlength="4000"></textarea></label>'+
    '<label>'+t('recipeJson')+'<textarea id="cr" maxlength="16000"></textarea></label>'+
    '<p>'+t('customHelp')+'</p><button id="render" class="cta">'+t('renderCustom')+'</button></div>');
  $('customTitle').value=t('customBuilding');
  const fmt=v=>JSON.stringify(v,null,2);
  $('cw').value=fmt(input.windows?input:examples[0].spec.world);
  $('cr').value=fmt(input.bays?input:examples[5].spec.recipe);
  $('shape').onchange=()=>$('cw').value=fmt(examples[$('shape').value].spec.world);
  $('left').onchange=$('right').onchange=task(()=>{
    const bay=id=>{if($(id).value==='empty')return null;const [i,j]=$(id).value.split('-');return examples[i].spec.recipe.bays[j]};
    const recipe={...JSON.parse($('cr').value),name:'custom-shop',bays:[bay('left'),bay('right')].filter(Boolean)};
    if(recipe.bays.some(b=>b.opening==='fire'))Object.assign(recipe,{roof:'vented',floors:1});
    $('cr').value=fmt(recipe);
  });
  $('render').onclick=task(()=>make({spec:{world:JSON.parse($('cw').value),recipe:JSON.parse($('cr').value),lot:[5,4],seed:crypto.getRandomValues(new Uint32Array(1))[0],form:$('customForm').value,covering:$('skin').value}},$('customTitle').value||t('custom'),detailed?$('prompt').value:[$('world').value,$('use').value].join(' ').trim()));
}
$('custom').onclick=task(()=>custom());
$('load').onclick=()=>$('file').click();
$('file').onchange=task(async e=>{
  const f=e.target.files[0];e.target.value='';
  if(!f)return;
  if(f.size>100000||!f.name.toLowerCase().endsWith('.json'))throw fault('fileError');
  const design=await f.text(),v=JSON.parse(design);
  if(!v||typeof v!=='object'||Array.isArray(v))throw fault('error400');
  if('key' in v){
    if(STATIC)throw fault('staticKey');
    if(Object.keys(v).length!==2||typeof v.id!=='string'||typeof v.key!=='string'||!/^[a-f0-9]{32}$/.test(v.id)||!/^[a-f0-9]{64}$/.test(v.key))throw fault('error400');
    await reopen(v.id,v.key);
  }else if(v.windows||v.bays&&!v.lot)custom('',v);
  else {
    if(!Number.isSafeInteger(v.seed))throw fault('error400');
    const result=await render({design});
    edit({...result.items[0],title:t('imported')});
  }
});
$('lang').append(...Object.entries(LANGUAGES).map(([code,name])=>{const o=new Option(name,code);o.lang=code;return o}));
$('lang').onchange=()=>{
  lang=$('lang').value;
  try{localStorage.setItem('gk.language',lang)}catch{}
  localize();
};
localize();
task(async()=>{
  const r=await fetch('examples.json');if(!r.ok)throw fault('noExamples');
  examples=(await r.json()).map(w=>({...w,image:w.image.replace(/^\//,''),words:w.prompt.split(' ').map((v,i)=>(i?'use.':'world.')+v)}));
  localize();
})();
boot();
if(!STATIC){
  refresh(false);
  window.onhashchange=task(async()=>{if(location.hash)await visit(location.hash.slice(1));else modal.close()});
  if(location.hash)window.onhashchange();
}
