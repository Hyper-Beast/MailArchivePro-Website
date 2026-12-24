/** Run after build.py, with the generated directory served on localhost. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const releases = require('./changelog.json').slice().sort((a,b) =>
  b.date.localeCompare(a.date) || b.version.localeCompare(a.version,'en',{numeric:true}));
const base = process.argv[2] || 'http://127.0.0.1:8794';
const storeUrl = 'https://apps.microsoft.com/detail/9nf5ljnfhjbg?cid=mailarchivepro_website';

async function test() {
  const browser = await chromium.launch({channel:process.env.BROWSER_CHANNEL});
  const errors = [];
  try {
    const response = await fetch(base + '/sitemap.xml');
    const paths = [...(await response.text()).matchAll(/<loc>(.+?)<\/loc>/g)].map(m => new URL(m[1]).pathname);
    assert.equal(paths.length, 210);
    assert.equal(new Set(paths).size, paths.length);
    const verification = 'googlef1d60b955693db8b.html';
    const proof = await fetch(base + '/' + verification);
    assert.equal(proof.status, 200);
    assert.equal(await proof.text(), 'google-site-verification: ' + verification);
    const queue = paths.slice();
    async function visit() {
      const page = await browser.newPage({reducedMotion:'reduce'});
      page.on('pageerror', e => errors.push(e.message));
      page.on('response', r => { if (r.status() >= 400) errors.push(r.url()); });
      while (queue.length) {
        const route = queue.shift();
        await page.goto(base + route);
        const meta = await page.evaluate(async ({storeUrl,version}) => {
          await document.fonts.ready;
          const lang = document.documentElement.lang;
          const schema = JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent);
          const entries = [...document.querySelectorAll('.faq details')];
          const table = document.querySelector('.pricing tbody');
          if (table) {
            const rows = [...table.rows];
            const green = rows.filter(row => {
              const style = getComputedStyle(row.cells[1]);
              return style.color === 'rgb(116, 229, 196)' && Number(style.fontWeight) >= 600;
            });
            const unlimited = ['archiveReading','fileReading','convert','pstTools','repair','attachmentScan'];
            if (green.length !== unlimited.length || !green.every(row=>unlimited.includes(row.dataset.feature)))
              throw Error('Unlimited features must be highlighted: '+location.pathname);
            const rules = [...document.querySelectorAll('.pricing ol.rules > li')];
            const ai = table.querySelector('[data-feature=MCP] th span').textContent;
            if (!rows.slice(0,6).every(row=>row.querySelector('.included [aria-label]')?.textContent==='✓') ||
                !rows.slice(6).every(row=>getComputedStyle(row.cells[2]).color==='rgb(255, 218, 150)') ||
                !document.querySelector('#ai-fees').textContent.includes('MailArchive Pro') ||
                document.querySelector('.comparison strong').textContent!=='US$0') throw Error(location.pathname);
            if (ai.includes('MCP') || ai !== document.querySelector('.nav-mcp').textContent ||
                rules.length !== 4 || !rules.every((li,i)=>li.querySelector('b').textContent ===
                  rows[i+6].cells[0].firstElementChild.textContent.split(' · ')[0] && li.textContent.includes(['20','20','50','2'][i])))
              throw Error('Missing localized usage rules: '+location.pathname);
            const files = table.querySelector('[data-feature=fileReading]');
            if (!files || !files.cells[1].textContent || /20/.test(files.textContent) ||
                !rows.slice(0,6).every(row=>[1,2].every(i=>row.cells[i].textContent === files.cells[i].textContent)) ||
                (lang==='en-US' && files.cells[1].textContent!=='Free, Unlimited') ||
                (lang==='zh-CN' && files.cells[1].textContent!=='免费，无任何限制') ||
                (lang==='zh-TW' && files.cells[1].textContent!=='免費，無任何限制') ||
                rows.filter(row=>/20/.test(row.textContent)).length !== 2 ||
                !/OST.*PST/.test(table.querySelector('[data-feature=archiveReading]').cells[0].textContent) ||
                !/20/.test(table.querySelector('[data-feature=export]').cells[1].textContent) ||
                !/50/.test(table.querySelector('[data-feature=MCP]').cells[1].textContent) ||
                !/2/.test(table.querySelector('[data-feature=multi]').cells[1].textContent) ||
                !/20/.test(table.querySelector('[data-feature=attachmentSave]').cells[1].textContent) ||
                /20/.test(table.querySelector('[data-feature=attachmentSave]').cells[2].textContent) ||
                /20/.test(table.querySelector('[data-feature=attachmentScan]').textContent)) {
              throw Error('Unexpected reader limits: '+location.pathname);
            }
          }
          const repo = document.querySelector('header nav a.repo');
          if (repo?.href!=='https://github.com/Hyper-Beast/MailArchivePro-Website' ||
              repo.target!=='_blank' || !repo.relList.contains('noopener')) throw Error('Invalid GitHub link');
          if (document.querySelector('.hero .os')) throw Error('Unexpected system badge');
          if (entries.length) {
            const [cost, requirements] = entries.map(el=>el.querySelector('p').textContent);
            if (!['OST','PST','MSG','EML','PDF','20','50'].every(term=>cost.includes(term)) ||
                !['Windows 10', 'Windows 11', '1809', 'x64'].every(term=>requirements.includes(term))) {
              throw Error('Missing pricing or system details: '+location.pathname);
            }
          }
          const home = location.pathname==='/' || /^\/[a-z]{2}-[a-z]{2}\/$/.test(location.pathname);
          const canonical = document.querySelector('link[rel="canonical"]').href;
          const kind = home ? 'SoftwareApplication' : location.pathname.endsWith('/faq/') ? 'FAQPage' : 'WebPage';
          if(schema['@type'] !== kind || schema.url !== canonical ||
             schema.description !== document.querySelector('meta[name="description"]').content ||
             (!home && (schema.name !== document.title || schema.about['@id']!==new URL('/#software',canonical).href)))
            throw Error('Page metadata: '+location.pathname);
          if (schema['@type']==='FAQPage') {
            if (schema.mainEntity.length !== 28 || !schema.mainEntity.every((item, i) =>
              item.url === canonical+'#'+entries[i].id &&
              item.name === entries[i].querySelector('summary').textContent &&
              item.acceptedAnswer.text === entries[i].querySelector('p').textContent
            )) throw Error('Mismatched FAQ: '+location.pathname);
          }
          if (schema['@type']==='SoftwareApplication' && (schema.softwareVersion!==version ||
              schema.featureList.length<7 || !schema.featureList[4].includes('19'))) throw Error('Schema: '+location.pathname);
          if (location.pathname.endsWith('/ai-mcp/')) {
            const names = [...document.querySelectorAll('.tool-list code')].map(el=>el.textContent);
            if (new Set(names).size!==19 || !names.includes('search_messages') ||
                !names.includes('find_duplicate_attachments')) throw Error('MCP catalog');
          }
          return {
            canonical: new URL(document.querySelector('link[rel="canonical"]').href).pathname,
            alternate: document.querySelectorAll('link[hreflang]').length,
            languages: document.querySelectorAll('.languages a').length,
            jsonld: schema.inLanguage,
            logs: [...document.querySelectorAll('nav a[href$="/changelog/"], footer a[href$="/changelog/"]')].map(a=>a.pathname),
            lang, headings: document.querySelectorAll('h1').length,
            links: [...document.links].filter(a=>a.origin === location.origin).map(a=>a.pathname),
            images: [...document.images].filter(img=>img.hasAttribute('src')).every(img=>img.naturalWidth>0),
            feedback: [...document.querySelectorAll('.support-panel > a')].map(a=>a.href),
            store: [...document.links].filter(a=>a.hostname==='apps.microsoft.com')
              .map(a=>a.href===storeUrl && a.target==='_blank' && a.relList.contains('noopener') && a.relList.contains('noreferrer')),
            shots: [...document.querySelectorAll('[data-image]')].every(b => b.dataset.image.startsWith('/assets/'+lang+'-'))
          };
        }, {storeUrl,version:releases[0].version});
        assert.equal(meta.canonical,route);
        assert.equal(meta.jsonld,meta.lang);
        const log = (meta.lang === 'en-US' ? '/' : '/'+meta.lang.toLowerCase()+'/')+'changelog/';
        assert.deepEqual(meta.logs,[log,log,log]);
        if (route === log) {
          const actual = await page.locator('.release').evaluateAll(sections=>sections.map(s=>({
            id:s.id, link:s.querySelector('a').hash, version:s.querySelector('a').textContent,
            date:s.querySelector('time').dateTime, title:s.querySelector('h2').textContent,
            changes:[...s.querySelectorAll('li')].map(item=>item.textContent)
          })));
          assert.deepEqual(actual,releases.map(r=>({
            id:'v'+r.version,link:'#v'+r.version,version:r.version,date:r.date,...r.notes[meta.lang]
          })));
          assert.equal(await page.locator('.languages a[href$="/changelog/"]').count(),10);
        }
        assert.equal(meta.alternate,11);
        assert.equal(meta.languages,10);
        assert.equal(meta.headings,1);
        assert(meta.links.every(url=>paths.includes(url)));
        assert(meta.images && meta.shots);
        assert(meta.store.length && meta.store.every(Boolean), route);
        assert.deepEqual(meta.feedback, ['', '/issues/new?template=bug.yml', '/issues/new?template=feature.yml',
          '/discussions', '/releases'].map(path=>'https://github.com/Hyper-Beast/MailArchivePro-Website'+path));
        for (const width of [1440, 1121, 390, 320]) {
          await page.setViewportSize({width, height:850});
          const spill = await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
          if (spill>1) errors.push(route+' overflow at '+width+' by '+spill);
        }
      }
      await page.close();
    }
    await Promise.all([visit(),visit(),visit()]);
    console.log('Checked',paths.length,'routes at 4 widths.');
    const p = await browser.newPage();
    await p.clock.setFixedTime(new Date('2026-12-25T12:00:00Z'));
    p.setDefaultTimeout(5000);
    p.on('pageerror', e => errors.push(e.message));
    // Exercise the real link behavior without opening the external Store during tests.
    await p.context().route('https://apps.microsoft.com/**', route=>route.fulfill({body:'Store'}));
    await p.goto(base+'/');
    for (const link of await p.locator('a[href^="https://apps.microsoft.com/"]').all()) {
      const [tab] = await Promise.all([p.waitForEvent('popup'),link.click()]);
      await tab.waitForLoadState();
      assert.equal(tab.url(),storeUrl);
      assert.equal(await tab.evaluate(()=>window.opener),null);
      assert.equal(p.url(),base+'/');
      await tab.close();
    }
    const homes = paths.filter(x => x==='/' || /^\/[a-z]{2}-[a-z]{2}\/$/.test(x));
    assert.equal(homes.length, 10);
    const samples = require('./demo.json');
    const media = require('./media.json');
    for (const path of homes) {
      const lang = path==='/'?'en-US':path.slice(1,3)+'-'+path.slice(4,6).toUpperCase();
      const t=require('./locales/'+lang+'.json');
      const brief=await (await fetch(base+path+'llms.txt')).text();
      const deepLinks = [...brief.matchAll(/\]\((https:\/\/[^)\s]+#[^)\s]+)\)/g)].map(m=>new URL(m[1]));
      assert.equal(new Set(deepLinks.map(link=>link.href)).size,10);
      for (const link of deepLinks) {
        assert.equal(link.origin,'https://mailarchivepro.kirin.work');
        assert(link.pathname.startsWith(path) && paths.includes(link.pathname),link.href);
        const html=await (await fetch(base+link.pathname)).text();
        assert.equal(html.split('id="'+link.hash.slice(1)+'"').length,2,link.href);
      }
      for (const suffix of ['', 'faq/', 'pricing/', 'ai-mcp/', 'privacy/']) {
        const html=await (await fetch(base+path+suffix)).text();
        if (suffix !== 'pricing/') {
          for (const k of ['localData','aiData']) {
            assert(brief.includes(t[k]) && html.includes(t[k]),path+suffix+' '+k);
          }
        }
        if (suffix === 'privacy/') continue;
        for (const k of ['freeReading','freeConvert','freePst','freeRepair']) {
          assert(brief.includes(t[k]) && html.includes(t[k]),path+suffix+' '+k);
        }
      }
      await p.goto(base+path);
      assert.equal(await p.title(),t.pageTitle+' | MailArchive Pro');
      assert.equal(await p.textContent('h1'),t.viewerPrefix+t.viewerName+t.viewerSuffix);
      assert.equal(await p.getAttribute('meta[name=description]','content'),t.viewerMeta);
      assert.equal(await p.getAttribute('.hero .secondary','href'),'#ai-demo');
      assert.equal(await p.getAttribute('.showcase .shot','alt'),media[lang].captions[4]);
      assert.equal(await p.textContent('.showcase figcaption span'),media[lang].captions[4]);
      assert.equal(await p.locator('.hero + .showcase + #reading + #free-desktop + .demo-block #ai-demo').count(),1);
      assert.equal(await p.getAttribute('#reading a','href'),path+'email-rendering/');
      assert.equal(await p.locator('#reading .mail-demo.side [data-case="quote"] img').count(),2);
      assert.equal(await p.textContent('#reading>p'),t.quoteLine);
      assert(brief.includes('/email-rendering/#testing') && brief.includes(t.readingAnswer) && brief.includes(t.workflowAnswer));
      await p.locator('#reading .together').click();
      assert(await p.locator('#reading .wipe input').isVisible());
      assert.deepEqual(await p.locator('#reading dd').evaluateAll(list=>list.map(e=>e.textContent.replace(/\D/g,''))),['9257','18514']);
      assert(brief.includes(t.viewerMeta));
      for (const [slug, image, text] of [
        ['ost-viewer',1,t.openOst],['email-export',6,t.savePdf],
        ['email-rendering',5,t.htmlExample],['pst-splitter',13,t.splitAnswer],['pst-merger',14,t.mergeAnswer],
        ['orphaned-ost',1,t.orphanAnswer],['open-ost-offline',10,t.offlineAnswer],['ost-vs-pst',1,t.compareFilesAnswer]
      ]) {
        const href=path+slug+'/';
        assert(brief.includes(href));
        const html=await (await fetch(base+href)).text();
        assert(html.includes('class="shot" src="/assets/'+lang+'-'+image+'.webp"'));
        assert(html.includes('<p>'+text.replaceAll('&','&amp;').replaceAll("'",'&#x27;')+'</p>'),href);
      }
      const reader = await browser.newPage({viewport:{width:390,height:844}});
      await reader.goto(base+path+'email-rendering/');
      assert.equal(await reader.locator('.read-tools li').count(),4);
      assert((await reader.textContent('.method')).includes(t.renderPrivacy));
      const input=reader.locator('.wipe input');
      for(const [i,key] of ['quote','image','table','thread'].entries()){
        await reader.locator('.mail-choices button').nth(i).click();
        assert.equal(await reader.locator('.mail-pair:visible').count(),1);
        assert.deepEqual(await reader.locator('.mail-pair:visible img').evaluateAll(els=>els.map(el=>el.getAttribute('src'))),
          ['out','pro'].map(app=>'/assets/reading/'+lang+'-'+key+'.'+app+'.png'));
      }
      assert(await input.isHidden());
      await reader.locator('.together').click();
      await input.press('Home');
      assert.equal(await input.inputValue(),'0');
      await input.press('ArrowRight');
      assert.equal(await input.inputValue(),'1');
      await reader.locator('.together').click();
      assert(await input.isHidden());
      await reader.locator('[data-pos="100"]').click();
      assert(await input.isVisible());
      assert.equal(await input.inputValue(),'100');
      await reader.goto(base+path+'faq/#qreading');
      assert(await reader.locator('#qreading[open] p').isVisible());
      assert.equal(await reader.textContent('#qreading p'),t.readingAnswer);
      await reader.close();
      await p.locator('.more-prompts summary').click();
      const panel=p.locator('.examples');
      assert.equal(await p.locator('.more-prompts summary').textContent(),t.examples);
      assert.equal(await panel.locator('.examples-hint').textContent(),t.examplesLead+' '+t.examplesHint);
      const catalog = panel.locator('.sample-actions a');
      assert.equal(await catalog.textContent(),t.allAiTools.replace('{count}','19'));
      assert.equal(await catalog.getAttribute('href'),path+'ai-mcp/#ai-tools');
      for (const [index,op] of ['search_attachments','search_messages','find_duplicate_attachments'].entries()){
        await panel.locator('.choices button').nth(index).click();
        assert.equal(await panel.locator('.sample:visible blockquote').textContent(),t['prompt'+(index+1)]);
        assert((await panel.locator('.sample:visible .trace').textContent()).includes(op));
      }
      await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:s=>{window.copied=s;}}}));
      await panel.locator('.copy').click();
      assert.equal(await p.evaluate(()=>window.copied),t.prompt3);
      for (const width of [1280, 320]) {
        await p.setViewportSize({width,height:800});
        await p.locator('.support summary').click();
        const panel = p.locator('.support-panel');
        assert(await panel.isVisible());
        const box = await panel.boundingBox();
        assert(box.x>=-1 && box.x+box.width<=width+1 && box.y>=0, path);
        await p.keyboard.press('Escape');
        assert(!await panel.isVisible());
      }
      await p.setViewportSize({width:1280,height:800});
      assert.equal(await p.locator('.cards a').count(),16);
      for (const slug of ['msg-eml-viewer','email-export','attachment-center','ai-mcp','free-pst-tools','multi-mailbox-search']) {
        assert(paths.includes(path + slug + '/'));
        assert.equal(await p.locator('.cards a[href="'+path+slug+'/"]').count(),1);
      }
      assert.equal(await p.locator('.faq details').count(),28);
      assert.equal(await p.locator('.pricing tbody tr').count(),10);
      const count = media[lang].captions.length;
      const shots = await p.locator('[data-image]').evaluateAll(items=>items.map(item=>item.dataset.image));
      assert.equal(count,16);
      assert.equal(new Set(shots).size,count);
      const demo = p.locator('.conversation');
      const sample = samples[lang];
      assert.equal(await demo.locator('ol li').count(),3);
      assert.deepEqual(await demo.locator('ol li').allTextContents(),sample.subjects);
      assert.equal(await demo.locator('.answer').textContent(),sample.answer.replace('{quote}',sample.subjects[0]));
      assert.equal(await demo.locator('.quote-line strong').textContent(),sample.price);
      if(lang==='zh-CN'){
        assert.doesNotMatch(await demo.locator('ol').textContent(),/光纤|测试笔|报价/);
        assert.match(await demo.locator('.ask').last().textContent(),/上个月.*光纤测试笔.*报价/);
      }
      assert.equal(await demo.locator('figcaption').textContent(),sample.note);
      if (path==='/zh-cn/' || path==='/zh-tw/') {
        assert.match(await p.textContent('.cards'), /全部(转换|轉換)/);
      }
      await p.click('#show');
      assert(await p.isVisible('dialog'));
      for(let i=0;i<count;i++){
        await p.click('dialog .next');
        await p.locator('.viewport img').evaluate(async img=>{await img.decode();if(img.naturalWidth!==1600||img.naturalHeight!==900)throw Error(img.src)});
      }
      await p.keyboard.press('ArrowLeft');
      assert.equal(await p.textContent('.counter'),count+' / '+count);
      assert.equal(await demo.locator('figcaption').textContent(),sample.note);
      await p.click('.viewport img');
      assert(await p.isVisible('.viewport.zoom'));
      await p.keyboard.press('Escape');
      assert(!await p.isVisible('dialog'));
      await p.click('.faq details:first-of-type summary');
      assert(await p.isVisible('.faq details[open] p'));
      await catalog.click();
      await p.waitForURL(base+path+'ai-mcp/#ai-tools');
      assert.equal(await p.locator('#ai-tools + .tool-list code').count(),19);
      assert.equal(await p.locator('.sample-actions a').getAttribute('href'),path+'ai-mcp/#ai-tools');
    }
    await p.setViewportSize({width:390,height:844});
    await p.emulateMedia({reducedMotion:'reduce'});
    await p.goto(base+'/zh-cn/ai-mcp/');
    const chat = p.locator('.conversation');
    const control = chat.getByRole('button');
    assert.equal(await control.textContent(),samples['zh-CN'].replay);
    await p.emulateMedia({reducedMotion:'no-preference'});
    await p.reload();
    await chat.scrollIntoViewIfNeeded();
    await p.waitForSelector('.conversation[data-state=pause]');
    await control.click();
    assert.equal(await control.textContent(),samples['zh-CN'].resume);
    await control.click();
    await p.waitForSelector('.conversation[data-state=replay]',{timeout:12500});
    await control.click();
    assert.equal(await control.textContent(),samples['zh-CN'].pause);
    await p.emulateMedia({reducedMotion:'reduce'});
    await p.waitForSelector('.conversation[data-state=replay]');
    await p.goto(base+'/free-pst-repair/');
    await p.click('.languages summary');
    await p.click('.languages a[lang="zh-CN"]');
    await p.waitForURL(base+'/zh-cn/free-pst-repair/');
    await p.click('.hamburger');
    assert(await p.isVisible('nav a.repo'));
    await p.click('nav a[href="/zh-cn/pricing/"]');
    await p.waitForURL(base+'/zh-cn/pricing/');
    assert.equal(await p.textContent('.lifetime'),'US$4.99');
    await p.click('.hamburger');
    await p.click('nav a[href="/zh-cn/changelog/"]');
    await p.waitForURL(base+'/zh-cn/changelog/');
    assert.equal(await p.textContent('h1'),'更新日志');
    await p.click('.release:first-of-type .version a');
    await p.waitForURL(base+'/zh-cn/changelog/#v'+releases[0].version);
    await p.click('.languages summary');
    await p.click('.languages a[lang="en-US"]');
    await p.waitForURL(base+'/changelog/');
    assert.equal(await p.textContent('h1'),'What’s new');
    await p.setViewportSize({width:1280,height:800});
    await p.goto(base+'/');
    await p.click('.footer-links a[href="/changelog/"]');
    await p.waitForURL(base+'/changelog/');
    const promo = await browser.newPage({timezoneId:'Asia/Taipei',reducedMotion:'reduce'});
    promo.on('pageerror',e=>errors.push(e.message));
    const start = Date.parse('2026-12-07T00:00:00Z');
    const end = Date.parse('2027-01-07T00:00:00Z');
    await promo.clock.install({time:new Date(start-60000)});
    await promo.clock.pauseAt(new Date(start-1000));
    await promo.goto(base+'/zh-cn/');
    async function checkOffer(active) {
      assert.equal(await promo.locator('.holiday').count(),0);
      assert.equal(await promo.locator('time.offer-end').count(),1);
      assert.equal(await promo.isVisible('.pricing thead th:last-child .deal > span > time.offer-end'),active);
      assert.equal(await promo.isVisible('.deal'),active);
      assert.equal(await promo.textContent('.deal del'),'US$9.99');
      assert.match(await promo.textContent('.deal span'),/5 折|50\s*%/);
      assert.equal(await promo.textContent('.lifetime'),active?'US$4.99':'US$9.99');
      const note = promo.locator('.pricing .note');
      assert.equal(await note.textContent()===await note.getAttribute('data-holiday'),active);
      const metadata = JSON.parse(await promo.textContent('script[type="application/ld+json"]'));
      const schema = promo.url().endsWith('/pricing/') ? metadata.about : metadata;
      assert.equal(schema['@type'],'SoftwareApplication');
      assert.equal(schema.offers.length,2);
      assert.equal(schema.offers[0].price,'0');
      assert.equal(schema.offers[1].price,active?'4.99':'9.99');
      if (active) {
        assert.equal(Date.parse(schema.offers[1].validThrough),end-1000);
        assert.equal(await promo.getAttribute('.pricing .btn','href'),storeUrl);
        assert.match(await promo.textContent('.offer-end'),/08:00/);
        assert.equal(await promo.locator('.offer-end').evaluate(el=>getComputedStyle(el).display),'block');
      }
    }
    await checkOffer(false);
    await promo.locator('.ai-info').focus();
    await promo.keyboard.press('Enter');
    assert(await promo.isVisible('#ai-fees'));
    await promo.keyboard.press('Escape');
    assert(!await promo.isVisible('#ai-fees'));
    await promo.clock.fastForward(1000);
    await checkOffer(true);
    for (const home of homes) {
      for (const suffix of ['', 'pricing/']) {
        await promo.goto(base+home+suffix);
        await checkOffer(true);
        for (const width of [320,390,681,1280]) {
          await promo.setViewportSize({width,height:840});
          assert(await promo.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        }
      }
    }
    await promo.clock.fastForward(end-start-1);
    await checkOffer(true);
    await promo.clock.fastForward(1);
    await checkOffer(false);
    await promo.reload();
    await checkOffer(false);
    console.log('Holiday offer checked across 10 locales and both UTC boundaries.');
    console.log('Gallery, FAQ, language switch and mobile navigation checked.');
    assert.deepEqual(errors,[]);
  }finally{await browser.close();}
}
test().catch(e=>{console.error(e);process.exitCode=1;});
