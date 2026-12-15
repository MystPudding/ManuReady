// Pass the port of a local test instance. Uses only synthetic fixtures.
const {chromium}=require('playwright'), assert=require('node:assert/strict'), fs=require('node:fs');
(async()=>{
  const url='http://127.0.0.1:'+process.argv[2]+'/';
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true});
  const errors=[],external=[];
  try{
    const page=await browser.newPage({viewport:{width:1240,height:830}});
    page.setDefaultTimeout(8000);
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
    page.on('request',req=>{if(!req.url().startsWith(url)&&!req.url().startsWith('blob:'))external.push(req.url())});
    const shot=async name=>page.screenshot({animations:'disabled',path:'build/'+name+'.png'});
    const click=sel=>page.click('#'+sel);
    const widths=async()=>{
      for(const width of [375,850,980,1240]){
        await page.setViewportSize({width,height:830});
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow at '+width);
      }
    };
    await page.goto(url);await page.waitForSelector('body[data-ready=true]');
    await widths();await shot('home');
    await click('demo');await page.waitForSelector('#progress[open]');await page.waitForSelector('#output');
    const report=page.frameLocator('iframe');
    assert.equal(await report.locator('.issue-group article').count(),24);
    await widths();await shot('demo');
    await click('back');await click('revision');await click('configure');
    await page.check('#blind');await page.check('#declarations input[value=funding]');
    await page.check('#declarations input[value=ethics]');await widths();await shot('options');
    await click('applySettings');await click('initial');await click('revision');
    await click('quickGuide');await click('sampleGuide');await click('parseGuide');
    await page.waitForSelector('.quote');assert.equal(await page.locator('.quote').count(),5);
    await widths();await shot('guide');
    const download=page.waitForEvent('download');await click('saveGuide');const saved=await download;
    const raw=fs.readFileSync(await saved.path());
    assert.equal(JSON.parse(raw).limits.text,3500);
    await page.setInputFiles('#guideFile',{name:'author.txt',mimeType:'text/plain',buffer:Buffer.from('Abstract: 100 words.\nAbstract: 250 words.')});
    await click('parseGuide');await page.waitForSelector('.quote');
    assert.equal(await page.inputValue('#cap-abstract'),'');
    await page.locator('.quote').first().click();assert.equal(await page.inputValue('#cap-abstract'),'100');
    await page.setInputFiles('#guideJSON',{name:'guide.json',mimeType:'application/json',buffer:raw});
    await page.waitForFunction(()=>document.querySelector('#cap-text').value==='3500');
    await page.fill('#cap-abstract','2');await click('useGuide');
    await page.setInputFiles('#files',['Response.txt','Clean manuscript.txt'].map((name,i)=>({name,mimeType:'text/plain',
      buffer:Buffer.from(i?'Title: Test case\nAbstract: One two three\nIntroduction\nContact: test@example.org\nFunding: None.\nReferences\n1. A.':'sample')})));
    assert.equal(await page.inputValue('#main'),'Clean manuscript.txt');
    await click('start');await page.waitForSelector('#output');
    await page.click('[data-mode=dark] button[data-mode=dark],button[data-mode=dark]');
    await shot('dark');await widths();
    const codes=await report.locator('.issue-group article').evaluateAll(items=>items.map(item=>item.dataset.code));
    for(const code of ['blind.email','declaration.ethics','package.marked','format.abstract'])assert(codes.includes(code),code);
    assert(!codes.includes('package.response')&&!codes.includes('declaration.funding'));
    await page.selectOption('#severity','blind.');assert.equal(await report.locator('article:visible').count(),1);
    await page.fill('#find','no match please');await report.locator('#noMatches').waitFor();
    await page.fill('#find','');await page.selectOption('#severity','');
    for(const id of ['html','json']){
      const event=page.waitForEvent('download');await click(id);
      const exported=fs.readFileSync(await (await event).path(),'utf8');
      assert(exported.includes('blind.email')&&!exported.includes('test@example.org'));
    }
    await click('guideTab');await shot('guide-dark');await click('libraryTab');
    await page.fill('#search','PLOS ONE');await page.waitForSelector('#cards .entry');
    await click('toolTab');await page.waitForSelector('#toolList .tile');await click('home');
    await click('clear');assert(await page.isDisabled('#start'));
    await click('toolTab');await click('redactTool');
    await page.setInputFiles('#blindFile',{name:'name.txt',mimeType:'text/plain',buffer:Buffer.from('Test Person mail@example.org')});
    await page.fill('#blindTerms','Test Person');
    const clean=page.waitForEvent('download');await click('sheetSubmit');
    assert.equal(fs.readFileSync(await (await clean).path(),'utf8'),'[Anonymous] [Anonymous]');
    await click('home');await page.selectOption('#standardPick','prisma');
    await page.setInputFiles('#files',{name:'review.md',mimeType:'text/plain',buffer:Buffer.from('# A systematic review\nAbstract: Test\nIntroduction\nTest [1].\n## References\n1. Page. PRISMA. 2021. 10.1136/bmj.n71')});
    await click('start');await page.waitForSelector('#output');await click('verifyDoi');
    assert((await page.textContent('.doiPreview')).includes('10.1136/bmj.n71'));
    await page.uncheck('.doiPreview input');await click('sheetSubmit');
    assert((await page.textContent('#sheetMsg')).includes('请选择'));await click('dismiss');
    await click('reviewStandard');await page.locator('.checkRows select').first().selectOption('已确认');
    await shot('review-list');await click('sheetSubmit');await page.waitForSelector('#sheet',{state:'hidden'});
    await click('storeReport');await page.fill('#projectName','Synthetic Study');await click('sheetSubmit');
    await page.waitForSelector('#sheet',{state:'hidden'});await click('projectTab');await page.waitForSelector('.snapshot');
    await shot('history');await page.locator('.snapshot button').first().click();
    await page.waitForSelector('#output');assert((await page.textContent('#reviewStandard')).includes('1 /'));
    const pdfEvent=page.waitForEvent('download',{timeout:20000});await click('pdf');
    const pdfPath=await (await pdfEvent).path();assert.equal(fs.readFileSync(pdfPath).subarray(0,4).toString(),'%PDF');
    fs.copyFileSync(pdfPath,'build/studio.pdf');
    await click('projectTab');await page.locator('.snapshot .link').first().click();await click('sheetSubmit');
    await page.waitForSelector('#sheet',{state:'hidden'});
    await click('guideTab');await page.click('#onlinePanel summary');await page.waitForSelector('#sourceProfile option',{state:'attached'});
    if(process.env.MANUREADY_TEST_PUBLIC==='1'){
      await page.selectOption('#sourceProfile','plos-one');await click('fetchGuide');
      await page.waitForFunction(()=>document.querySelector('#ruleDiff').childElementCount>0,null,{timeout:25000});
      assert.equal(await page.inputValue('#cap-abstract'),'300');
      await click('keepGuide');await page.waitForFunction(()=>document.querySelector('#webStatus').textContent.includes('已保存'));
      await page.fill('#cap-abstract','5');await click('previousGuide');
      await page.waitForFunction(()=>document.querySelector('#cap-abstract').value==='300');
      await shot('guide-live');await click('useGuide');await click('start');await page.waitForSelector('#output');
      await click('verifyDoi');await click('sheetSubmit');
      await report.locator('.doi').waitFor({timeout:22000});
      assert((await report.locator('.doi').innerText()).includes('Page'));
      assert((await report.locator('body').innerText()).includes('本地限额'));
      await shot('doi-live');await click('guideTab');
      console.log('PASS public PLOS ONE fetch, restore, apply and Crossref DOI comparison');
    }
    await widths();await shot('webguide');
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    console.log('PASS workspace, overrides, guide, report, downloads, local requests and responsive widths');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
