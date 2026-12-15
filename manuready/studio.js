// Explicit user actions only. Report snapshots omit original files and raw citation text.
const studio={result:null,refs:[],project:'',history:[],source:null};
const sheet=el('sheet'),bodyArea=el('sheetBody'),msg=el('sheetMsg');
async function localPost(route,data,binary=false){
  const r=await fetch('/'+route,{method:'POST',headers:headers(),body:JSON.stringify(data)});
  if(!r.ok)throw Error(await r.text());
  return binary?r.blob():r.json();
}
function saveBlob(file,name){
  const a=node('a');a.href=URL.createObjectURL(file);a.download=name;
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),45000);
}
function guarded(button,fn){
  return async()=>{
    if(button.disabled)return;
    statusText();msg.textContent='';button.disabled=true;
    try{await fn()}catch(e){if(sheet.open)msg.textContent=e.message;else statusText(e.message)}
    finally{button.disabled=false}
  };
}
function bind(id,fn){el(id).onclick=guarded(el(id),fn)}
function showSheet(title,button,fn){
  el('sheetTitle').textContent=title;bodyArea.replaceChildren();msg.textContent='';
  const submit=node('button',button,'blue');submit.id='sheetSubmit';
  submit.onclick=guarded(submit,async()=>{
    el('dismiss').disabled=true;bodyArea.inert=true;
    try{await fn()}finally{el('dismiss').disabled=false;bodyArea.inert=false}
  });
  el('sheetActions').replaceChildren(submit);
  sheet.showModal();sheet.scrollTop=0;
}
el('dismiss').onclick=()=>sheet.close();
sheet.oncancel=e=>{if(el('dismiss').disabled)e.preventDefault()};
function resetStudio(){studio.result=null;studio.refs=[];studio.project=''}
function attachStudio(result,refs=[],project=''){
  Object.assign(studio,{result,refs,project});
  el('reviewStandard').hidden=!result.standard;
  if(result.standard){
    const rows=result.standard.rows;
    el('reviewStandard').textContent='逐项复核 '+rows.filter(x=>x.decision!=='待核对').length+' / '+rows.length;
  }
  el('verifyDoi').textContent=result.doi?'DOI 结果 · '+result.doi.length:'核对 DOI · '+refs.length;
  el('verifyDoi').disabled=!refs.length&&!result.doi;
  el('verifyDoi').title=refs.length?'查看待查询的 DOI 列表':'仅从当前稿件文献区或 BibTeX 提取 DOI';
  el('reportInfo').textContent=project||'尚未归档';
}
async function present(result,refs,project){
  const {html}=await localPost('render',{result});
  releaseReport();attachStudio(result,refs,project);
  link('html',html,'text/html;charset=utf-8');
  link('json',JSON.stringify(result,null,2),'application/json');
  el('severity').value=el('find').value='';
  frame.onload=()=>{
    if(!frame.contentDocument?.querySelector('.report'))return;
    frame.contentDocument.documentElement.dataset.theme=document.documentElement.dataset.theme;filterResults();
  };
  frame.srcdoc=html;el('last').hidden=false;el('clear').disabled=false;go('output');
}
bind('pdf',async()=>{
  const btn=el('pdf');btn.textContent='正在排版…';
  try{saveBlob(await localPost('pdf',{result:studio.result},true),'ManuReady-report.pdf')}
  finally{btn.textContent='导出 PDF'}
});
el('reviewStandard').onclick=()=>{
  const result=structuredClone(studio.result), review=result.standard;
  showSheet(review.name+' · 逐项复核','更新报告',async()=>{
    await present(result,studio.refs,studio.project);
    sheet.close();el('reportInfo').textContent='已更新 · 请重新归档';
  });
  bodyArea.append(node('p','程序只定位可能相关的文字。请回到稿件核实，再选择复核状态。修改仅对本次报告生效。'));
  const detail=node('div',null,'checkRows');
  for(const r of review.rows){
    const row=node('div'),info=node('div'),picker=node('select');
    picker.setAttribute('aria-label',r.number+' '+r.label);
    for(const label of ['待核对','已确认','需补充','不适用'])picker.add(new Option(label,label));
    picker.value=r.decision;picker.onchange=()=>r.decision=picker.value;
    info.append(node('strong',r.number+'   '+r.label),node('p',r.hits.join(' ｜ ')||'未定位，请核对原文'));
    row.append(info,picker);detail.append(row);
  }
  bodyArea.append(detail);
};
el('verifyDoi').onclick=()=>{
  if(!studio.refs.length){
    el('severity').value=el('find').value='';filterResults();
    const item=frame.contentDocument.querySelector('.doi');if(item){item.open=true;item.scrollIntoView()}return;
  }
  const unique=[...new Set(studio.refs.map(x=>x.doi))];
  const choices=node('div',null,'doiPreview');
  const selected=()=>new Set(Array.from(choices.querySelectorAll('input:checked'),x=>x.value));
  showSheet('联网核对 DOI','向 Crossref 查询',async()=>{
    const keys=selected();
    if(!keys.size||keys.size>100)throw Error('请选择 1 至 100 个 DOI');
    msg.textContent='逐条查询中，请稍候…';
    const result=structuredClone(studio.result);
    const refs=studio.refs.filter(r=>keys.has(r.doi));
    const checked=await localPost('doi',{references:refs});
    const stamp=new Date().toISOString();
    const existing=new Map((result.doi||[]).map(r=>[JSON.stringify([r.doi,r.file,r.location]),r]));
    result.doi=studio.refs.map(({doi,file,location})=>{
      const prior=existing.get(JSON.stringify([doi,file,location]));
      if(!keys.has(doi))return prior||{doi,file,location,state:'未选择'};
      const fresh=checked.shift();
      if(fresh.state==='本次未查询'&&prior)return prior;
      return {...fresh,checked:stamp};
    });
    await present(result,studio.refs,studio.project);sheet.close();
    el('reportInfo').textContent='已更新 · 请重新归档';
    frame.addEventListener('load',()=>frame.contentDocument.querySelector('.doi')?.scrollIntoView(),{once:true});
  });
  const bar=node('div',null,'row'),count=node('span');
  const update=()=>count.textContent='已选 '+selected().size+' / '+unique.length;
  unique.forEach((doi,index)=>{
    const label=node('label',doi),input=node('input');
    Object.assign(input,{type:'checkbox',value:doi,checked:index<100});
    input.onchange=update;label.prepend(input);choices.append(label);
  });
  bar.append(count,action('清空选择',()=>{for(const input of choices.querySelectorAll('input'))input.checked=false;update()},'link'));
  bodyArea.append(node('p','只将勾选的 DOI 发送到 Crossref，题名、年份和首作者在本机比对。每批最多 100 个，网络异常时停止。未收录不代表文献虚假。'),bar,choices);
  update();
};
el('redactTool').onclick=()=>{
  const file=node('input'),terms=node('textarea');
  Object.assign(file,{type:'file',accept:'.docx,.md,.txt,.tex',id:'blindFile'});
  Object.assign(terms,{id:'blindTerms',placeholder:'每行一个姓名、机构或其他需遮盖的内容'});
  showSheet('制作匿名审稿副本','下载新副本',async()=>{
    const f=file.files[0];if(!f||f.size>50*1024**2)throw Error('请选择 50 MiB 以内的文件');
    const ext=f.name.split('.').pop().toLowerCase();
    if(!['docx','txt','tex','md'].includes(ext))throw Error('不支持此文件格式');
    const copy=await localPost('redact',{files:await encode(new Map([[f.name,f]])),
      terms:terms.value.split('\n').map(x=>x.trim()).filter(Boolean)},true);
    saveBlob(copy,'Anonymous-review.'+ext);sheet.close();bodyArea.replaceChildren();
    statusText('已生成副本，请打开核对正文、修订痕迹和附件。');
  });
  bodyArea.append(node('p','支持 DOCX 及 UTF-8 文本、Markdown、LaTeX。遮盖邮箱、ORCID 和自定词条。Word 副本还会移除批注及部分文档属性，匿名化修订者。'),
    file,terms,node('p','会替换所有匹配处，包括文献中的同名文字。保留修订内容，图片、嵌入对象与隐藏字段仍需人工检查。PDF 仅支持匿名风险检查。'));
};

// Project groups are labels on immutable report snapshots.
const records=(action,data={})=>localPost('archive',{action,...data});
el('storeReport').onclick=()=>{
  const project=node('input');Object.assign(project,{placeholder:'例如 心血管队列研究',value:studio.project,maxLength:100,id:'projectName'});
  const list=node('datalist');list.id='projectChoices';project.setAttribute('list',list.id);
  showSheet('保存到投稿项目','保存新记录',async()=>{
    await records('save',{project:project.value,data:studio.result});
    studio.project=project.value.trim();el('reportInfo').textContent=studio.project+' · 已保存';sheet.close();
  });
  bodyArea.append(node('p','输入新项目名或选择已有项目。仅在本机保存报告快照，可能含文件名和版本差异原文，不含上传文件。'),project,list);
  records('list').then(items=>{for(const k of new Set(items.map(r=>r.project)))list.append(new Option(k,k))}).catch(e=>msg.textContent=e.message);
  project.focus();
};
el('newRun').onclick=()=>go('editor');
bind('projectTab',async()=>{go('projects');await showProjects()});
async function showProjects(current){
  const items=await records('list'),names=[...new Set(items.map(x=>x.project))];
  const groups=el('groups'),timeline=el('timeline');
  if(!names.includes(current))current=names[0];
  groups.replaceChildren();timeline.replaceChildren();
  if(!current){
    groups.append(node('p','还没有保存的项目'));
    const blank=node('div',null,'empty');blank.append(icon('folder'),node('h2','为第一次检查留个记录'),
      node('p','完成检查后，点击“保存到项目”，即可在此回看每次修改。'),action('前往工作台',()=>go('editor'),'link'));
    timeline.append(blank);return;
  }
  for(const n of names){
    const pick=action(n,()=>showProjects(n).catch(e=>statusText(e.message)));
    pick.setAttribute('aria-pressed',String(n===current));groups.append(pick);
  }
  const head=node('div',null,'row');
  head.append(node('h2',current),action('重命名',()=>{
    const input=node('input');input.value=current;input.maxLength=100;
    showSheet('重命名项目','保存',async()=>{
      if(names.includes(input.value.trim())&&input.value.trim()!==current)throw Error('项目名称已存在');
      await records('rename',{id:items.find(x=>x.project===current).id,project:input.value});
      if(studio.project===current){studio.project=input.value.trim();el('reportInfo').textContent=studio.project}
      sheet.close();await showProjects(input.value.trim());
    });bodyArea.append(input);
  },'link'));timeline.append(head);
  for(const item of items.filter(x=>x.project===current)){
    const row=node('div',null,'snapshot'),desc=node('div');
    desc.append(node('strong',item.summary),node('p',item.stamp.replace('T',' ')));
    const open=node('button','打开');
    open.onclick=guarded(open,async()=>{
      const entry=await records('read',{id:item.id});await present(entry.data,[],entry.project);
    });
    row.append(desc,open,action('删除',()=>{
      showSheet('删除这份检查记录？','确认删除',async()=>{
        await records('delete',{id:item.id});sheet.close();await showProjects(current);
      });bodyArea.append(node('p',item.summary+' · '+item.stamp+'。删除后无法恢复，不影响原始文稿。'));
    },'link'));timeline.append(row);
  }
}

// The stored versions are user-approved numerical overrides, never executable rules.
const sourceProfile=el('sourceProfile'),sourceUrl=el('sourceUrl');
function restoreOrigin(data){
  if(!sourceProfile.length)prepareSources();
  sourceProfile.value=data.base;sourceProfile.onchange();sourceUrl.value=data.url;sourceUrl.onchange();
  studio.source={base:data.base,url:data.url,retrieved:data.retrieved,digest:data.digest};
}
function prepareSources(){
  if(!profiles.length)return;
  sourceProfile.replaceChildren();
  for(const p of [...profiles].sort((a,b)=>a.journal.localeCompare(b.journal))){
    if(p.sources.length)sourceProfile.add(new Option(p.journal+' · '+p.article,p.id));
  }
  sourceProfile.value=profile.value||'plos-one';if(!sourceProfile.value)sourceProfile.selectedIndex=0;
  sourceProfile.onchange();
}
sourceProfile.onchange=()=>{
  sourceUrl.replaceChildren();
  const p=profiles.find(x=>x.id===sourceProfile.value);
  if(!p)return;
  for(const url of p.sources)sourceUrl.add(new Option(url,url));
  sourceUrl.onchange();
};
sourceUrl.onchange=()=>{
  studio.source=null;el('ruleDiff').replaceChildren();el('webStatus').textContent=sourceUrl.value;
  loadVersions().catch(e=>statusText(e.message));
};
async function loadVersions(){
  const id=sourceProfile.value+' | '+sourceUrl.value,versions=el('ruleVersions');
  const items=(await records('list',{kind:'guide'})).filter(r=>r.project===id);
  if(id!==sourceProfile.value+' | '+sourceUrl.value)return;
  versions.replaceChildren();
  for(const row of items)versions.add(new Option(row.stamp.replace('T',' ')+' · '+row.summary.split(' · ')[0],row.id));
  if(!items.length)versions.add(new Option('尚无本地限额版本',''));
  el('previousGuide').disabled=!items.length;
}
el('onlinePanel').ontoggle=()=>{if(el('onlinePanel').open&&!sourceProfile.length)prepareSources()};
bind('fetchGuide',async()=>{
  const p=profiles.find(x=>x.id===sourceProfile.value),url=sourceUrl.value;
  if(!p||!url)throw Error('请先选择指南来源');
  sourceProfile.disabled=sourceUrl.disabled=true;el('webStatus').textContent='正在读取公开指南…';
  try{
    const remote=await localPost('fetch',{url});
    const old=el('ruleVersions').value?(await records('read',{kind:'guide',id:Number(el('ruleVersions').value)})).data.limits:p;
    resetSource();el('guideText').value='';el('guideName').value=(p.journal+' · '+p.article).slice(0,120);
    studio.source={base:p.id,url,retrieved:remote.retrieved,digest:remote.digest};displayCandidates(remote.candidates);
    el('guideSource').textContent='官网来源 · '+url+' · 应用后保留其余内置稿型要求。';
    el('ruleDiff').replaceChildren();
    for(const [key,label] of Object.entries(guideLabels)){
      const value=guideField(key).value;
      if(value||old[key])el('ruleDiff').append(ruleRow(label,(old[key]||'未设')+' → '+(value||'待确认')));
    }
    el('webStatus').textContent='已提取 '+remote.candidates.length+' 条候选。左侧为原限额，右侧为本次提取值。请复核后应用。';
  }catch(e){el('webStatus').textContent=e.message}
  finally{sourceProfile.disabled=sourceUrl.disabled=false}
});
bind('keepGuide',async()=>{
  if(!studio.source||studio.source.url!==sourceUrl.value)throw Error('请先抓取官网指南或载入已保存版本');
  const guide=readGuide();if(!guide)return;
  const {url,retrieved,digest}=studio.source;
  await records('save',{kind:'guide',project:sourceProfile.value+' | '+url,data:{...guide,url,retrieved,digest}});
  await loadVersions();el('webStatus').textContent='已保存本地规则版本。点击“确认并应用”用于检查。';
});
bind('previousGuide',async()=>{
  const {data}=await records('read',{kind:'guide',id:Number(el('ruleVersions').value)});
  resetSource();restoreOrigin(data);el('guideText').value='';el('guideName').value=data.name;draft(data.limits);
  el('ruleDiff').replaceChildren();el('guideSource').textContent=data.url;
  el('webStatus').textContent='已载入限额 · 原始抓取时间 '+new Date(data.retrieved).toLocaleString();
});
