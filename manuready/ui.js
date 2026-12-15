const paths={
  file:"M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z M14 2v6h6 M8 14l3 3 5-6",
  chart:"M3 3v18h18 M8 16v-4m5 4V5m5 11V9",
  books:"M3 4h4v16H3z M10 4v16 M13 5l4-1 4 15-4 1z",
  grid:"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  lock:"M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3 M12 15v2",
  moon:"M20 15A9 9 0 0 1 9 3a9.4 9.4 0 1 0 11 12Z",
  sun:"M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2",
  screen:"M3 4h18v13H3z M12 17v4m-4 0h8",
  play:"M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0 M10 8l6 4-6 4z",
  plus:"M5 12h14M12 5v14",arrow:"M4 12h16m-6-6 6 6-6 6",
  folder:"M2 7V5a1 1 0 0 1 1-1h6l3 3h9a1 1 0 0 1 1 1v11H2z M2 10h20",
  layers:"M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5",
  sliders:"M3 6h6m4 0h8M3 17h10m4 0h4M9 4h4v4H9zM13 15h4v4h-4z",
  text:"M3 7V4h13v3M10 4v16m-4 0h8 M17 12h5m-5 4h5m-5 4h5",
  link:"M10 14l4-4 M8 10l-3 3a4.3 4.3 0 0 0 6 6l3-3M16 14l3-3a4.3 4.3 0 0 0-6-6l-3 3",
  image:"M3 4h18v16H3zM3 17l5-5 4 4 4-6 5 7M10 8a1 1 0 1 0-2 0 1 1 0 1 0 2 0",
  mail:"M2 5h20v14H2zM2 5l10 8L22 5",
  list:"M3 6l2 2 3-4m-5 9 2 2 3-4m-5 9 2 2 3-4M12 6h9m-9 7h9m-9 7h9",
  check:"M4 12l5 5L20 6",
  search:"M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6"
};
function icon(name){
  const i=node('i');
  i.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[name]+'"/></svg>';
  return i;
}
document.querySelectorAll('[data-icon]').forEach(i=>i.replaceWith(icon(i.dataset.icon)));
const themeMeta=document.querySelector('meta[name=appearance]').content;
el('alert').onclick=()=>statusText();
const media=matchMedia('(prefers-color-scheme: dark)');
function appearance(value,save=false){
  document.documentElement.dataset.mode=value;
  const effective=value==='auto'?(media.matches?'dark':'light'):value;
  document.documentElement.dataset.theme=effective;
  if(frame.contentDocument?.documentElement) frame.contentDocument.documentElement.dataset.theme=effective;
  document.querySelectorAll('button[data-mode]').forEach(b=>{
    if(b.tagName==='BUTTON') b.setAttribute('aria-pressed',String(b.dataset.mode===value));
  });
  if(save){
    if(themeMeta)fetch('/theme',{method:'POST',headers:headers(),body:JSON.stringify({value})})
      .then(r=>{if(!r.ok)throw Error()}).catch(()=>statusText('本次主题已切换，未能保存偏好。'));
    else localStorage.setItem('appearance',value);
  }
}
appearance(themeMeta||localStorage.getItem('appearance')||'auto');
media.onchange=()=>appearance(document.documentElement.dataset.mode);
document.querySelectorAll('button[data-mode]').forEach(b=>b.onclick=()=>appearance(b.dataset.mode,true));

function go(id){
  statusText();
  for(const [key,tab] of Object.entries({editor:'home',projects:'projectTab',guidePage:'guideTab',library:'libraryTab',toolbox:'toolTab',output:'last'})){
    el(key).hidden=key!==id;
    if(key===id)el(tab).setAttribute('aria-current','page');
    else el(tab).removeAttribute('aria-current');
  }
  window.scrollTo(0,0);
}
el('home').onclick=el('back').onclick=el('toEditor').onclick=()=>go('editor');
el('toolTab').onclick=el('allTools').onclick=()=>go('toolbox');
el('last').onclick=()=>go('output');
el('libraryTab').onclick=el('browse').onclick=()=>go('library');

let ranked=false;
let entries=[],policies={},byName=new Map(),byId=new Map(),mode='catalog',page=0;
const PAGE_SIZE=24, compared=new Set();
const fields={abstract:'摘要词数',text:'正文词数',items:'主图表数',refs:'文献条数',title_chars:'标题字符数'};
for(const [key,title] of Object.entries(fields)){
  const label=node('label',title),input=node('input');
  Object.assign(input,{type:'number',min:1,max:1000000,placeholder:'不限',id:'limit-'+key});
  label.append(input);el('limitFields').append(label);
}
function directoryOptions(){
  if(journal.value===':guide')return {guide:appliedGuide};
  if(!journal.value.startsWith('@'))return {};
  const limits={};
  for(const key of Object.keys(fields)){
    const input=el('limit-'+key);
    if(!input.validity.valid)throw Error('请为'+fields[key]+'填写有效的正整数');
    if(input.value)limits[key]=Number(input.value);
  }
  return {target:journal.value.slice(1),limits};
}
function updateTypes(){
  if(journal.value===':browse'){
    journal.value=journal.dataset.previous||'';
    switchMode('catalog');go('library');el('search').focus();
    return;
  }
  profile.replaceChildren();
  journal.dataset.previous=journal.value;
  if(journal.value===':guide')return showGuide();
  const dir=journal.value.startsWith('@');
  profile.disabled=!journal.value||dir;
  if(profile.disabled)profile.add(new Option(dir?'目录预检 · 可自定上限':'不限稿型',''));
  for(const p of profiles.filter(x=>x.journal===journal.value)) profile.add(new Option(p.article,p.id));
  el('limits').hidden=!dir;
  for(const field of el('limitFields').querySelectorAll('input'))field.value='';
  if(!dir)return preview();
  const d=byId.get(journal.value.slice(1)),policy=policies[d.policy],pane=el('preview');
  pane.replaceChildren(node('h3',policy?d.policy+' · 出版商通则':'通用预检'));
  pane.append(node('p',policy?policy[1]:'含基础检查与摘要识别。尚无专属规则，请按作者指南填写需要核对的上限。'));
  if(policy)pane.append(sources({sources:[policy[0]],verified:'2026-12-13'}));
}
journal.onchange=updateTypes;
profile.onchange=preview;
function applyProfile(p){
  journal.value=p.journal;updateTypes();profile.value=p.id;preview();go('editor');
}
function applyEntry(d){
  const value='@'+d.id;
  if(![...journal.options].some(o=>o.value===value))journal.add(new Option(d.alias||d.name,value));
  journal.value=value;updateTypes();go('editor');
}
function badge(text){return node('span',text,'chip')}
function scope(p){return p.level==='publisher'?'出版商通则':'期刊专属'}
function qLabel(d){return [...new Set(d.ranks.map(r=>r[1]).filter(q=>/^Q[1-4]$/.test(q)))].sort().join(' / ')||'—'}
function cas(d){return d.zone?d.field+' '+d.zone+'区':'—'}
function matchProfiles(d){return byName.get((d.alias||d.name).toUpperCase())||[]}
function choice(set,id){
  const pick=node('input'), label=node('label','对比','pick');
  pick.type='checkbox';pick.checked=set.has(id);label.prepend(pick);
  pick.onchange=()=>{
    if(pick.checked && set.size===3){pick.checked=false;return statusText('最多同时对比三项');}
    statusText();pick.checked?set.add(id):set.delete(id);
    draw();if(!el('comparison').hidden)showComparison();
  };
  return label;
}
function expand(title,detail){
  const more=node('details');more.append(node('summary',title),detail);return more;
}
function entryCard(d){
  const card=node('section',null,'entry'), header=node('div',null,'row');
  header.append(node('h3',d.alias||d.name),choice(compared,d.id));
  const rules=matchProfiles(d),chips=node('div',null,'badges');
  if(ranked)chips.append(badge('JCR '+qLabel(d)),badge(cas(d)));
  chips.append(badge(rules.length?scope(rules[0])+' · '+rules.length:d.policy?d.policy+' 通则':'通用预检'));
  const desc=node('div');
  desc.append(node('p',[d.publisher,d.issn.join(' / ')].filter(Boolean).join(' · ')));
  for(const [category,rank] of d.ranks)desc.append(ruleRow(category,rank));
  if(!d.ranks.length)desc.append(node('p',d.subjects.join(' · ')));
  if(d.topics.length)desc.append(node('p','中科院小类 · '+d.topics.join(' / ')));
  const policy=policies[d.policy];
  if(policy)desc.append(node('p',policy[1]));
  if(rules.length)desc.append(action('改用目录预检并自定上限',()=>applyEntry(d),'link'));
  const foot=node('div',null,'row');
  foot.append(expand('学科与刊号',desc),action(rules.length?'选择稿型':'选择期刊',()=>{
    if(!rules.length)return applyEntry(d);
    switchMode('policy');el('filterJournal').value=rules[0].journal;refreshList();
  },'link'));
  card.append(header,chips,foot);return card;
}
function draw(){
  const root=el('cards');
  const query=el('search').value.trim().toLowerCase();
  const set=mode==='catalog'?compared:chosen;
  const filtered=mode==='catalog'?entries.filter(d=>
    (!el('field').value||d.field===el('field').value)&&(!el('zone').value||String(d.zone)===el('zone').value)&&
    (!el('quartile').value||d.ranks.some(r=>r[1]===el('quartile').value))&&
    (!query||d.search.includes(query))):profiles.filter(p=>
    (!el('filterJournal').value||p.journal===el('filterJournal').value)&&
    [p.journal,p.article,p.id,p.note,...p.criteria.flat()].join(' ').toLowerCase().includes(query));
  root.replaceChildren(...filtered.slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE).map(mode==='catalog'?entryCard:profileCard));
  if(!filtered.length){
    const empty=node('div',null,'empty');
    empty.append(icon('search'),node('h2','没有匹配的结果'),node('p','试试其他刊名、ISSN 或调整分区筛选。'));
    root.append(empty);
  }
  el('found').textContent='共 '+filtered.length.toLocaleString()+' 项';
  el('compare').disabled=set.size<2;el('compare').textContent='并排比较 ('+set.size+'/3)';
  const pages=Math.ceil(filtered.length/PAGE_SIZE);
  el('pager').replaceChildren();
  if(pages>1){
    const move=n=>{page=n;draw();window.scrollTo(0,0)};
    const prev=action('上一页',()=>move(page-1)), next=action('下一页',()=>move(page+1));
    prev.disabled=!page;next.disabled=page>=pages-1;
    const jump=node('input');Object.assign(jump,{type:'number',min:1,max:pages,value:page+1});
    jump.setAttribute('aria-label','跳转页码');
    jump.onchange=()=>jump.validity.valid&&jump.value?move(Number(jump.value)-1):jump.value=page+1;
    el('pager').append(prev,jump,node('span','/ '+pages),next);
  }
}
function showComparison(){
  if(mode==='policy')return compare();
  const area=el('comparison');area.hidden=compared.size<2;area.replaceChildren();
  if(area.hidden)return;
  const table=node('table'),list=[...compared].map(id=>byId.get(id));
  for(const [label,get] of [['期刊',d=>d.alias||d.name],['ISSN',d=>d.issn.join(' / ')],['中科院',cas],
      ['JCR 学科',d=>d.ranks.map(r=>r.join(' · ')).join(' / ')||'—'],['出版商',d=>d.publisher],
      ['规则',d=>matchProfiles(d).length?scope(matchProfiles(d)[0]):d.policy?d.policy+' 通则':'通用预检']]){
    if(!ranked&&['中科院','JCR 学科','出版商'].includes(label))continue;
    const row=node('tr');row.append(node('th',label),...list.map(d=>node('td',get(d))));table.append(row);
  }
  area.append(action('清除比较',()=>{compared.clear();showComparison();draw()},'link'),table);
}
function refreshList(){page=0;draw()}
function switchMode(next){
  mode=next; const catalog=next==='catalog';
  for(const id of ['quartile','zone','field','filterJournal','search'])el(id).value='';
  for(const id of ['quartile','zone','field'])el(id).hidden=!catalog||!ranked;
  el('search').placeholder=catalog?(ranked?'搜索刊名、ISSN、出版商或学科':'搜索刊名或 ISSN'):'搜索期刊、稿型或规则';
  el('filterJournal').hidden=catalog;
  el('policiesTab').setAttribute('aria-pressed',!catalog);el('catalogTab').setAttribute('aria-pressed',catalog);
  el('comparison').hidden=true;refreshList();window.scrollTo(0,0);
}
el('catalogTab').onclick=()=>switchMode('catalog');
el('policiesTab').onclick=()=>switchMode('policy');
el('resetFilter').onclick=()=>{chosen.clear();compared.clear();switchMode(mode)};
el('compare').onclick=()=>{showComparison();el('comparison').scrollIntoView({block:'nearest'})};
el('search').oninput=refreshList;
for(const id of ['filterJournal','quartile','field','zone'])el(id).onchange=refreshList;
preview();
Promise.all(['/journals','/directory'].map(url=>fetch(url).then(r=>r.json()))).then(([data,directory])=>{
  profiles=data;entries=directory.entries;policies=directory.policies;
  for(const p of profiles){
    const key=p.journal.toUpperCase();
    if(!byName.has(key))byName.set(key,[]);
    byName.get(key).push(p);
  }
  journal.add(new Option('查找全部 '+entries.length.toLocaleString()+' 条期刊…',':browse'));
  for(const name of [...new Set(profiles.map(p=>p.journal))].sort()){
    journal.add(new Option(name,name));el('filterJournal').add(new Option(name,name));
  }
  for(const d of entries){
    byId.set(d.id,d);
    d.search=[d.alias,d.name,d.publisher,...d.issn,...d.issn.map(i=>i.replace('-','')),d.field,...d.subjects,...d.topics].join(' ').toLowerCase();
  }
  for(const f of [...new Set(entries.map(d=>d.field).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'zh')))el('field').add(new Option(f,f));
  for(let i=1;i<=4;i++){
    el('zone').add(new Option('中科院 '+i+' 区',i));el('quartile').add(new Option('JCR Q'+i,'Q'+i));
  }
  ranked=entries.some(d=>d.ranks.length);
  if(!ranked)el('edition').textContent='内置稿型对应的期刊目录，不含分区。投稿前请核对最新作者指南。';
  el('libraryInfo').textContent=entries.length.toLocaleString()+(ranked?' 条 SCIE 记录 · ':' 本期刊 · ')+profiles.filter(p=>!p.level).length+' 项期刊专属规则 · '+profiles.filter(p=>p.level).length+' 项出版商稿型策略';
  switchMode('catalog');document.body.dataset.ready='true';
  if(el('onlinePanel').open && typeof prepareSources==='function')prepareSources();
}).catch(()=>statusText('本地期刊库加载失败，请重新打开应用'));
