const el = id => document.getElementById(id);
const files = new Map(), old = new Map();
const frame = document.querySelector('iframe');
function statusText(message = '') {
  el('alert').textContent = message;
  el('alert').hidden = !message;
}
function refresh(){
  el('drop').classList.toggle('compact',!!files.size);
  el('clear').disabled=!(files.size||old.size||el('rule').files.length||!el('last').hidden);
  el('picked').hidden = !files.size;
  el('start').disabled = !files.size;
  el('number').textContent = '已选择 ' + files.size + ' 份文件';
  el('names').replaceChildren();
  const main = el('main'), selected = main.value;
  main.replaceChildren();
  for(const name of files.keys()){
    const row = document.createElement('div');
    row.className = 'row';
    row.textContent = name;
    const remove = node('button','移除','link');
    remove.onclick = ()=>{files.delete(name);refresh()};
    row.append(remove);
    el('names').append(row);
    if(/\.(docx|tex|pdf|txt|md)$/i.test(name)) main.add(new Option(name, name));
  }
  if(files.has(selected) && main.dataset.pinned) main.value = selected;
  else {
    delete main.dataset.pinned;
    const best = [...main.options].find(o=>/(^|\/)(main|manuscript|正文)\./i.test(o.value));
    const preferred = best || [...main.options].find(o=>/clean|清洁稿|无痕稿/i.test(o.value)) ||
      [...main.options].find(o=>!/response|rebuttal|cover|title[ _-]*page|marked|tracked|supplement|回复|投稿信|标题页|标记稿|补充/i.test(o.value));
    if(preferred) main.value = preferred.value;
  }
  if(!main.length) main.add(new Option('仅检查附件', ''));
  el('oldText').textContent = old.size ? old.size + ' 份旧版文件' : '可选，用于比较修订差异';
  el('ruleText').textContent = el('rule').files[0]?.name || '可选，与期刊策略一同检查';
}
el('main').onchange=()=>{el('main').dataset.pinned='true'};
function append(incoming, target){
  statusText();
  const batch = new Map();
  for(const f of incoming){
    const key = f.webkitRelativePath?.replace(/^[^/]+\//,'') || f.name;
    if(target.has(key) || batch.has(key)) return statusText('路径重复，请清空后重选 ' + key);
    batch.set(key, f);
  }
  batch.forEach((v,k)=>target.set(k,v));
  refresh();
}
document.querySelectorAll('[data-input]').forEach(b=>{
  const input = el(b.dataset.input);
  b.onclick = ()=>input.click();
  input.onchange = ()=>{
    if(input.id==='rule') return refresh();
    append(input.files,input.id.startsWith('old') ? old : files);
    input.value = '';
  };
});
el('clear').onclick = ()=>{
  releaseReport();
  files.clear(); old.clear(); el('rule').value = ''; statusText(); refresh();
};
el('drop').ondragover = e=>{e.preventDefault();el('drop').classList.add('over')};
el('drop').ondragleave = ()=>el('drop').classList.remove('over');
el('drop').ondrop = e=>{
  e.preventDefault(); el('drop').ondragleave();
  if([...e.dataTransfer.items].some(i=>i.webkitGetAsEntry?.()?.isDirectory))
    return statusText('请使用“选择文件夹”导入目录');
  append(e.dataTransfer.files, files);
};
const encode = group => Promise.all([...group].map(([name,file])=>new Promise((resolve,reject)=>{
  const reader = new FileReader();
  reader.onload = ()=>resolve([name, reader.result.split(',')[1]]);
  reader.onerror = ()=>reject(new Error('读取失败 ' + name));
  reader.readAsDataURL(file);
})));
function link(id, content, type){
  el(id).href = URL.createObjectURL(new Blob([content],{type}));
}
function headers(){
  return {'Content-Type':'application/json','X-ManuReady':document.querySelector('meta[name=token]').content};
}
function releaseReport(){
  for(const id of ['html','json']){
    if(el(id).href)URL.revokeObjectURL(el(id).href);
    el(id).removeAttribute('href');
  }
  resetStudio();
  frame.onload=null;frame.removeAttribute('srcdoc');el('last').hidden=true;
}
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function advance(n,msg){
  el('stage').textContent=msg;
  el('pct').textContent=n+'%';
  el('progress').querySelector('progress').value=n;
}
el('progress').oncancel=e=>e.preventDefault();
async function check(demo){
  statusText();
  const options=directoryOptionsSafe();
  if(!options)return;
  const dialog=el('progress');
  dialog.showModal();
  let value=8;
  advance(value,'正在准备稿件');
  let timer;
  el('editor').inert = true;
  try {
    if(!demo && [...files.values(),...old.values()].reduce((sum,f)=>sum+f.size,0)>70*1024**2)
      throw new Error('文件合计超过 70 MiB，请使用命令行');
    await wait(220);
    const payload = demo ? {demo:true} : {
      files: await encode(files), old: await encode(old), main:el('main').value,
      rules:await el('rule').files[0]?.text()
    };
    Object.assign(payload,options,{profile:profile.value,settings:activeSettings(),standard:el('standardPick').value});
    value=30;
    advance(value,'正在核对稿件与规则');
    timer=setInterval(()=>{
      value+=Math.ceil((86-value)*0.12);
      advance(value,'正在核对稿件与规则');
    },100);
    const response = await fetch('/check',{method:'POST',body:JSON.stringify(payload),
      headers:headers()});
    if(!response.ok) throw new Error(await response.text());
    const {result,html,references} = await response.json();
    await wait(700);
    clearInterval(timer);
    advance(92,'正在整理检查报告');
    releaseReport();
    attachStudio(result,references);
    link('html',html,'text/html;charset=utf-8');
    link('json',JSON.stringify(result,null,2),'application/json');
    el('severity').value=''; el('find').value='';
    await new Promise((resolve,reject)=>{
      const timeout=setTimeout(()=>reject(Error('报告加载超时，请重试')),30000);
      frame.onload=()=>{
        if(!frame.contentDocument?.querySelector('main.report'))return;
        clearTimeout(timeout);
        frame.contentDocument.documentElement.dataset.theme=document.documentElement.dataset.theme;
        filterResults();resolve();
      };
      frame.srcdoc=html;
    });
    await wait(250);
    advance(100,'检查完成');await wait(300);
    el('last').hidden=false;el('clear').disabled=false;go('output');
  }catch(error){statusText(error.message||'检查未完成，请重新选择文件')}
  finally{clearInterval(timer);dialog.close();el('editor').inert=false}
}
function directoryOptionsSafe(){
  try{return directoryOptions()}catch(error){statusText(error.message);return null}
}
el('demo').onclick=()=>check(true);
el('start').onclick=()=>check(false);
refresh();

function node(tag,text,style){
  const item=document.createElement(tag);
  if(text) item.textContent=text;
  if(style) item.className=style;
  return item;
}
function action(title, callback, style=''){
  const button=node('button',title,style);
  button.onclick=callback;
  return button;
}
function filterResults(){
  const query=el('find').value.trim().toLowerCase(), level=el('severity').value;
  const doc=frame.contentDocument;
  let count=0;
  for(const group of doc.querySelectorAll('.issue-group')){
    let visible=0;
    for(const issue of group.querySelectorAll('article')){
      issue.hidden=!(issue.textContent.toLowerCase().includes(query) &&
        (!level || level===group.dataset.level || issue.dataset.code.startsWith(level)));
      if(!issue.hidden) visible++;
    }
    group.querySelector('summary b').textContent=visible;
    group.hidden=!visible && !!(level||query);
    if(level||query) group.open=true;
    count+=visible;
  }
  doc.body.classList.toggle('filtering',!!(query||level));
  const empty=doc.getElementById('noMatches');
  if(empty)empty.hidden=count>0||!(query||level);
  doc.documentElement.scrollTop=0;
  el('matches').textContent=count+' 项发现';
}
el('find').oninput=el('severity').onchange=filterResults;

let profiles=[];
const chosen=new Set();
const journal=el('journal'), profile=el('profile');
function sources(p){
  const links=node('div',null,'sources');
  for(const [index,url] of p.sources.entries()){
    const a=node('a',index?'作者指南 ↗':'官方要求 ↗');
    a.href=url; a.target='_blank'; a.rel='noopener noreferrer';
    links.append(a);
  }
  links.append(node('small',p.verified+' 核对'));
  return links;
}
function ruleRow(label,value){
  const line=node('div',null,'rule');
  line.append(node('span',label),node('strong',value));
  return line;
}
function preview(){
  const p=profiles.find(x=>x.id===profile.value), pane=el('preview');
  pane.replaceChildren();
  if(!p){
    pane.append(node('h3','基础检查'));
    const list=node('ul');
    for(const text of ['正文与补充材料编号','图表引用与参考文献','样本量与统计结果一致性','Excel 字段及隐私风险','LaTeX 依赖与文件清单']){
      const li=node('li',text); li.prepend(icon('check')); list.append(li);
    }
    pane.append(list,node('p','选定目标期刊后，额外核对该稿型的格式要求。'));
    return;
  }
  pane.append(node('h3',scope(p)+' · 叠加基础检查'));
  const more=node('details');
  more.append(node('summary','完整规则与复核事项'));
  for(const [key,label,value] of p.criteria){
    (['sections','parts'].includes(key)?more:pane).append(ruleRow(label,value));
  }
  more.append(node('p',p.note));
  pane.append(more,sources(p));
}
function profileCard(p){
    const card=node('section',null,'entry'), heading=node('div',null,'row');
    heading.append(node('small',p.journal),choice(chosen,p.id));
    card.append(heading,node('h2',p.article),badge(scope(p)));
    const rules=node('details'); rules.append(node('summary','查看规则'));
    for(const [,name,value] of p.criteria) rules.append(ruleRow(name,value));
    rules.append(node('p',p.note),sources(p));
    const badges=node('div',null,'badges');
    for(const [,name,value] of p.criteria.filter(c=>c[2].length<24).slice(0,3))
      badges.append(node('span',name+' '+value));
    card.append(badges,rules,action('使用此策略',()=>applyProfile(p)));
    return card;
}
function compare(){
  const area=el('comparison'); area.replaceChildren(); area.hidden=chosen.size<2;
  if(area.hidden) return;
  const picked=profiles.filter(p=>chosen.has(p.id));
  const table=node('table'), head=node('tr');
  head.append(node('th','核对项'));
  for(const p of picked){
    const th=node('th',p.journal+' · '+p.article);
    th.append(action('使用此策略',()=>applyProfile(p),'link'));
    head.append(th);
  }
  table.append(head);
  const rows=new Map(picked.flatMap(p=>p.criteria.map(([k,l])=>[k,l])));
  for(const [key,label] of [...rows,['note','计数与复核']]){
    const tr=node('tr'); tr.append(node('th',label));
    for(const p of picked) tr.append(node('td',key==='note'?p.note:p.criteria.find(c=>c[0]===key)?.[2]||'—'));
    table.append(tr);
  }
  area.append(action('清除比较',()=>{chosen.clear();compare();draw()},'link'),table,
    node('p','— 表示本策略未收录该项。具体适用条件请以官方指南为准。'));
}
