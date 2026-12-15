// Session-only preferences. Saving a guide exports just its name and confirmed limits.
const stageOptions={
  required:{cover:'投稿信',title:'独立标题页',response:'逐条回复',clean:'清洁稿',marked:'标记稿',checklist:'报告规范清单',supplement:'补充材料'},
  declarations:{funding:'基金资助',ethics:'伦理审批',interest:'利益冲突',consent:'知情同意',data:'数据可得性',authors:'作者贡献'}
};
function defaultsFor(stage){
  return {stage,required:stage==='revision'?['response','clean','marked']:[],declarations:[],blind:false};
}
let currentStage='initial';
const stages={initial:defaultsFor('initial'),revision:defaultsFor('revision')};
function activeSettings(){return stages[currentStage]}
function displayStage(){
  for(const s of Object.keys(stages))el(s).setAttribute('aria-pressed',String(currentStage===s));
  const {required,declarations,blind}=activeSettings();
  const notes=[];
  if(required.length)notes.push(required.length+' 项必交材料');
  if(declarations.length)notes.push(declarations.length+' 项必查声明');
  if(blind)notes.push('匿名审稿');
  el('scopeNote').textContent=notes.join(' · ')||'可指定必交材料、声明与匿名要求';
  el('scopeNote').title=[...required.map(k=>stageOptions.required[k]),...declarations.map(k=>stageOptions.declarations[k])].join('、');
}
for(const s of Object.keys(stages))el(s).onclick=()=>{currentStage=s;displayStage()};
for(const [group,options] of Object.entries(stageOptions)){
  for(const [key,label] of Object.entries(options)){
    const row=node('label',label), box=node('input');
    Object.assign(box,{type:'checkbox',value:key});
    row.prepend(box);el(group).append(row);
  }
}
function fillSettings(s){
  for(const group of Object.keys(stageOptions)){
    for(const input of el(group).querySelectorAll('input'))input.checked=s[group].includes(input.value);
  }
  el('blind').checked=s.blind;
}
el('configure').onclick=()=>{
  el('configTitle').textContent=el(currentStage).textContent+' · 检查设置';
  fillSettings(activeSettings());el('config').showModal();
};
el('restoreSettings').onclick=()=>fillSettings(defaultsFor(currentStage));
el('cancelSettings').onclick=()=>el('config').close();
el('applySettings').onclick=()=>{
  for(const group of Object.keys(stageOptions))
    activeSettings()[group]=Array.from(el(group).querySelectorAll('input:checked'),box=>box.value);
  activeSettings().blind=el('blind').checked;
  el('config').close();displayStage();
};
displayStage();

const guideLabels={title_words:'标题词数',title_chars:'标题字符数',abstract:'摘要词数',text:'正文词数',items:'主图表总数',refs:'参考文献条数'};
const guideField=k=>el('cap-'+k);
let appliedGuide=null;
for(const [key,label] of Object.entries(guideLabels)){
  const row=node('label',label),input=node('input');
  Object.assign(input,{id:'cap-'+key,type:'number',min:1,max:1000000,step:1,placeholder:'不限'});
  row.append(input);el('guideFields').append(row);
}
el('guideTab').onclick=el('quickGuide').onclick=()=>go('guidePage');
el('guideBack').onclick=()=>go('editor');
el('chooseGuide').onclick=()=>el('guideFile').click();
el('loadGuide').onclick=()=>el('guideJSON').click();
function showGuide(){
  profile.disabled=true;profile.add(new Option('自定指南 · 已确认',''));
  el('limits').hidden=true;
  const pane=el('preview');
  pane.replaceChildren(node('h3',appliedGuide.name));
  for(const [key,n] of Object.entries(appliedGuide.limits))pane.append(ruleRow(guideLabels[key],'≤ '+n.toLocaleString()));
  if(appliedGuide.base)pane.append(node('p','上限覆盖所选稿型对应项目，其余内置要求继续检查。'));
  pane.append(action('编辑指南',()=>{
    resetSource();el('guideText').value='';el('guideName').value=appliedGuide.name;
    if(appliedGuide.base)restoreOrigin(appliedGuide);
    draft(appliedGuide.limits);el('guideSource').textContent='已载入当前检查使用的限额。可直接修改后重新应用。';
    go('guidePage');
  },'link'));
}
function draft(values={}){
  for(const key of Object.keys(guideLabels))guideField(key).value=values[key]??'';
}
function resetSource(){
  studio.source=null;el('ruleDiff').replaceChildren();
  el('guideFile').value='';
  el('guideSource').textContent='PDF、DOCX、TXT 或 MD · 最大 10 MiB';
  el('candidates').replaceChildren();
  draft();statusText();
}
el('guideText').oninput=resetSource;
el('sampleGuide').onclick=()=>{
  resetSource();
  el('guideName').value='示例期刊 · Research Article';
  el('guideText').value='Title: up to 18 words.\nAbstract must not exceed 250 words.\nMain text: 3,500 words.\n图表合计不超过 6 项。\nMaximum 40 references.';
};
el('guideFile').onchange=()=>{
  const file=el('guideFile').files[0];if(!file)return;
  studio.source=null;el('ruleDiff').replaceChildren();
  if(file.size>10*1024**2){resetSource();return statusText('请选择不超过 10 MiB 的文件')}
  el('guideText').value='';el('guideName').value=file.name.replace(/\.[^.]+$/,'').slice(0,120);
  el('guideSource').textContent=file.name;
  el('candidates').replaceChildren();draft();statusText();
};
function displayCandidates(rows){
  const area=el('candidates'),values={};area.replaceChildren();
  const conflicts=new Set();
  for(const {key,value} of rows){
    if(values[key]&&values[key]!==value)conflicts.add(key);
    values[key]=value;
  }
  for(const key of conflicts)delete values[key];
  draft(values);
  area.append(node('p',!rows.length?'未找到明确的上限，请对照原文手动填写。':
    conflicts.size?'同一项目有不同数值，已留空。点击原文选择适用值。':'已预填候选上限。点击原文可重新选用该值。'));
  for(const {key,value,quote,location} of rows){
    const item=action('',()=>{guideField(key).value=value;guideField(key).focus()},'quote');
    item.append(node('strong',guideLabels[key]+'  '+value),node('small',location),node('span',quote));
    area.append(item);
  }
}
el('parseGuide').onclick=async()=>{
  statusText();
  const section=el('guidePage').querySelector('.guideGrid');
  section.inert=true;el('parseGuide').textContent='正在提取…';
  try{
    const file=el('guideFile').files[0];
    const payload=file?{files:await encode(new Map([[file.name,file]]))}:{text:el('guideText').value};
    const response=await fetch('/guide',{method:'POST',headers:headers(),body:JSON.stringify(payload)});
    if(!response.ok)throw Error(await response.text());
    displayCandidates(await response.json());
  }catch(e){statusText(e.message)}
  finally{section.inert=false;el('parseGuide').replaceChildren('提取上限',icon('arrow'))}
};
function checkedGuide(data){
  if(typeof data?.name!=='string'||!data.name.trim()||data.name.length>120)throw Error('请填写期刊与稿型名称');
  if(!data.limits||typeof data.limits!=='object'||Array.isArray(data.limits)||!Object.keys(data.limits).length)
    throw Error('请先核对并填写至少一项上限');
  for(const [key,n] of Object.entries(data.limits)){
    if(!Object.hasOwn(guideLabels,key)||!Number.isInteger(n)||n<1||n>1000000)
      throw Error('指南上限无效，请使用 1 至 1,000,000 的整数');
  }
  const clean={name:data.name.trim(),limits:data.limits};
  if(data.base){
    const base=profiles.find(p=>p.id===data.base);
    if(!base||!base.sources.includes(data.url))throw Error('指南来源与当前内置稿型不匹配');
    Object.assign(clean,{base:data.base,url:data.url,digest:data.digest,retrieved:data.retrieved});
  }
  return clean;
}
function readGuide(){
  statusText();const limits={};
  for(const key of Object.keys(guideLabels)){
    const input=guideField(key);
    if(!input.reportValidity())return null;
    if(input.value)limits[key]=input.valueAsNumber;
  }
  try{return checkedGuide({name:el('guideName').value,limits,...(studio.source||{})})}
  catch(e){statusText(e.message);return null}
}
el('useGuide').onclick=()=>{
  const data=readGuide();if(!data)return;
  appliedGuide=data;
  const option=Array.from(journal.options).find(o=>o.value===':guide')||new Option('',':guide');
  option.textContent=data.name;
  if(!option.parentNode)journal.add(option,1);
  journal.value=':guide';updateTypes();go('editor');
};
el('saveGuide').onclick=()=>{
  const data=readGuide();if(!data)return;
  const a=node('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
  a.download='ManuReady-guide.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
};
el('guideJSON').onchange=async event=>{
  const file=event.target.files[0];if(!file)return;
  try{
    if(file.size>65536)throw Error('请载入由指南页面保存的 JSON');
    const data=checkedGuide(JSON.parse(await file.text()));
    resetSource();el('guideText').value='';el('guideName').value=data.name;
    if(data.base)restoreOrigin(data);
    el('guideSource').textContent='已载入 '+file.name+'，请核对后应用。';draft(data.limits);
  }catch(e){statusText(e instanceof SyntaxError?'无法读取指南 JSON':e.message)}
  finally{event.target.value=''}
};
