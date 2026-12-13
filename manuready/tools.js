// All tool inputs stay in this window. Export only on explicit user action.
const tools = [
  ['text','字数统计','核对摘要与正文篇幅',countText],
  ['image','图片分辨率','按排版宽度估算 DPI',imageCheck],
  ['mail','投稿信助手','生成英文投稿信草稿',coverLetter],
  ['link','DOI 整理','提取、去重并生成链接',doiList],
  ['list','投稿清单','逐项确认投稿材料',checklist],
  ['layers','修订回复','按审稿人整理逐条回复',responses]
];
function openTool(index){
  go('toolbox');
  const panel=el('workbench');panel.hidden=false;
  for(const item of panel.children)item.hidden=true;
  let slot=el('tool-'+index);
  if(!slot){
    slot=node('div');slot.id='tool-'+index;panel.append(slot);
    slot.append(node('h2',tools[index][1]));tools[index][3](slot);
  }
  slot.hidden=false;
  [...el('toolList').children].forEach((b,i)=>b.setAttribute('aria-pressed',i===index));
  panel.scrollIntoView({block:'nearest'});
}
function tile(index){
  const [key,title,description]=tools[index],button=action('',()=>openTool(index),'tile');
  const line=node('div');line.append(node('strong',title),node('small',description));
  button.append(icon(key),line,icon('arrow'));return button;
}
tools.forEach((_,i)=>{el('toolList').append(tile(i));if(i<3)el('shortcuts').append(tile(i))});
function input(root,title,placeholder,type='text'){
  const label=node('label',title),box=node(type==='area'?'textarea':'input');
  if(type!=='area')box.type=type;
  box.placeholder=placeholder;label.append(box);root.append(label);return box;
}
function save(name,txt){
  const a=node('a');a.href=URL.createObjectURL(new Blob([txt],{type:'text/plain;charset=utf-8'}));
  a.download=name+'.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function exportText(root,name,get){
  const bar=node('div',null,'actions'),message=node('small');
  const exportButton=action('保存 TXT',()=>{const text=get();if(text.trim())save(name,text);else message.textContent='暂无可保存内容'});
  bar.append(action('复制内容',async()=>{
    try{
      const text=get();if(!text.trim()){message.textContent='暂无可复制内容';return}
      await navigator.clipboard.writeText(text);message.textContent='已复制';
    }catch{message.textContent='无法访问剪贴板，请手动复制'}
  },'blue'),exportButton,message);
  root.append(bar);
}
function countText(root){
  const text=input(root,'待统计文本','粘贴摘要、标题或正文…','area');
  const limit=input(root,'英文词数上限（可选）','例如 250','number');limit.min=1;
  const stats=node('div',null,'badges');root.append(stats);
  text.oninput=limit.oninput=()=>{
    const s=text.value,n=(s.match(/[\p{Script=Latin}0-9]+(?:[-'’][\p{Script=Latin}0-9]+)*/gu)||[]).length;
    stats.replaceChildren(badge(n+' 英文词（含数字）'),badge((s.match(/\p{Script=Han}/gu)||[]).length+' 汉字'),badge([...s].length+' 字符（含空格）'));
    if(+limit.value>0)stats.append(badge(n>+limit.value?'超出 '+(n-limit.value)+' 词':'剩余 '+(limit.value-n)+' 词'));
  };text.oninput();
}
function imageCheck(root){
  const files=input(root,'选择图片','', 'file');files.accept='image/png,image/jpeg,image/webp';files.multiple=true;
  const width=input(root,'目标排版宽度（mm）','85','number'),dpi=input(root,'目标 DPI','300','number');
  width.value=85;dpi.value=300; width.min=dpi.min=1;
  const info=node('div');root.append(node('p','支持 PNG、JPEG、WebP。按像素宽度估算印刷分辨率，不修改图片。'),info);
  let batch=0,images=[];
  function show(){
    info.replaceChildren();
    if(!(width.value>0&&dpi.value>0))return info.append(node('p','请输入正数'));
    for(const [name,w,h] of images){
      const resolution=w*25.4/width.value;
      info.append(ruleRow(name,w?w+' × '+h+' px · '+resolution.toFixed(1)+' DPI · '+(resolution>=dpi.value?'达到目标':'低于目标'):'无法解码'));
    }
  }
  width.oninput=dpi.oninput=show;
  files.onchange=async()=>{
    const id=++batch;images=[];show();
    for(const f of files.files){
      try{
        const bitmap=await createImageBitmap(f);
        if(id===batch)images.push([f.name,bitmap.width,bitmap.height]);bitmap.close();
      }catch{if(id===batch)images.push([f.name,0,0])}
      if(id!==batch)return;show();
    }
  };
}
function doiList(root){
  const text=input(root,'参考文献','粘贴包含 DOI 的参考文献或链接…','area');
  const msg=node('p');root.append(msg);
  const out=input(root,'去重后的链接','本地提取，不联网验证 DOI 有效性','area');out.readOnly=true;
  text.oninput=()=>{
    const matches=text.value.match(/\b10\.\d{4,9}\/[^\s<>"，。；、]+/ig)||[];
    const ids=new Set();
    for(let doi of matches){
      doi=doi.replace(/[.,;:]+$/,'');
      while(doi.endsWith(')')&&doi.split(')').length>doi.split('(').length)doi=doi.slice(0,-1);
      ids.add(doi.toLowerCase());
    }
    msg.textContent='识别 '+matches.length+' 条 · 去重后 '+ids.size+' 条 · 请复核末尾标点';
    out.value=[...ids].map(x=>'https://doi.org/'+x).join('\n');
  };exportText(root,'DOI',()=>out.value);
}
function coverLetter(root){
  const title=input(root,'论文标题','Manuscript title'),journalName=input(root,'目标期刊','Journal name'),
    kind=input(root,'稿型','Research Article'),finding=input(root,'主要发现及与期刊的契合点（英文）','In this study, …','area'),
    name=input(root,'通讯作者及联系方式','Name, affiliation, email');
  if(journal.value)journalName.value=journal.selectedOptions[0].text;
  const generate=action('生成英文草稿',()=>{
    if(!title.value.trim()||!journalName.value.trim())return statusText('请填写标题和期刊名称');
    statusText();
    out.value=['Dear Editor,','Please consider our manuscript entitled “'+title.value.trim()+'” for publication in '+journalName.value.trim()+' under the article type “'+(kind.value.trim()||'Research Article')+'”.',finding.value.trim()||'[Summarize the study and its relevance to the journal.]','[Add the declarations required by this journal after verification.]','Thank you for considering our submission.','Sincerely,\n'+(name.value.trim()||'[Corresponding author]')].join('\n\n');
  });root.append(generate,node('p','重新生成会覆盖下方草稿。请自行确认声明并替换方括号内容。'));
  const out=input(root,'可编辑草稿','','area');out.rows=12;exportText(root,'Cover Letter',()=>out.value);
}
function checklist(root){
  const items=['目标期刊与稿型符合研究范围','标题、摘要、正文及图表符合作者指南','作者顺序、单位及通讯方式已核实','所有作者已审阅并同意提交本版本','适用的伦理审批、知情同意和注册信息已核实','经费、利益冲突、数据可得性及 AI 使用披露已复核','参考文献、图表、补充材料引用一一对应','匿名评审及隐私要求已检查','投稿信、报告规范清单及附件已备齐','投稿系统生成的 PDF 已逐页核对'];
  const state=node('p');root.append(state);
  const boxes=items.map(t=>{const label=node('label',t,'task'),b=node('input');b.type='checkbox';label.prepend(b);root.append(label);return b});
  function update(){state.textContent='已核对 '+boxes.filter(b=>b.checked).length+' / '+items.length+' 项'}
  boxes.forEach(b=>b.onchange=update);update();
  exportText(root,'Submission checklist',()=>items.map((t,i)=>(boxes[i].checked?'[x] ':'[ ] ')+t).join('\n'));
}
function responses(root){
  const group=node('div');root.append(group);
  function add(){
    const record=node('section');
    input(record,'审稿人','Reviewer 1');input(record,'审稿意见','原文','area');
    input(record,'逐条回复','说明修改或保留原文的依据','area');input(record,'对应位置','Page 4, lines 82–90');
    record.append(action('移除此条',()=>record.remove(),'link'));group.append(record);
  }
  add();root.append(action('添加一条意见',add));
  exportText(root,'Response to reviewers',()=>[...group.children].map((r,i)=>{
    const [reviewer,comment,response,location]=[...r.querySelectorAll('input,textarea')].map(e=>e.value);
    return [reviewer||'Reviewer','Comment '+(i+1)+': '+comment,'Response: '+response,'Location: '+location].join('\n');
  }).join('\n\n'));
}
