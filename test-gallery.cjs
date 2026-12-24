// NODE_PATH=... node test-gallery.cjs [URL] [bench|4g]
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const url=process.argv[2]||'http://127.0.0.1:18743/',mode=process.argv[3],tmp=process.env.TMPDIR;
(async()=>{const browser=await chromium.launch();try{
for(const width of (mode==='4g'?[360]:mode?[1280,360]:[360,1280,320,768,390])){
 const mobile=width<600, height=mobile?800:900;
 const p=await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:mobile?2:1,colorScheme:width===390?'dark':'light',reducedMotion:width===320?'reduce':'no-preference',permissions:['clipboard-read','clipboard-write']});
 p.setDefaultTimeout(4500);let errors=[],max=[],external=[];
 p.on('pageerror',e=>errors.push(String(e)));p.on('request',r=>{if(r.url().includes('-max.jpg'))max.push(r.url());if(!r.url().startsWith(url))external.push(r.url())});
 await p.addInitScript(()=>{window.cls=0;new PerformanceObserver(l=>{for(let e of l.getEntries())if(!e.hadRecentInput)cls+=e.value}).observe({type:'layout-shift',buffered:true}); new PerformanceObserver(l=>window.lcp=l.getEntries().at(-1).startTime).observe({type:'largest-contentful-paint',buffered:true})});
 const c=await p.context().newCDPSession(p);
 if(mode==='4g'){await c.send('Network.enable');await c.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:200000,uploadThroughput:95000})}
 await p.goto(url);await p.waitForTimeout(mode==='4g'?2800:mode?1550:1300);
 const stats=await p.evaluate(()=>({lcp:window.lcp,cls,overflow:document.documentElement.scrollWidth-innerWidth,bytes:performance.getEntriesByType('resource').reduce((n,e)=>n+e.encodedBodySize,0),age:document.querySelector('#wiek').innerText}));
 console.log(width,JSON.stringify(stats),'max:',max.length,'external:',external.length,'errors:',errors);
 if(mode==='bench'){await p.close();continue}
 assert.equal(max.length,0);assert.equal(external.length,0);assert.equal(stats.overflow,0);assert.equal(stats.cls,0);
 await p.screenshot({path:`${tmp}/pp${width}.png`,scale:'css'});
 const $=s=>p.locator(s),hero=$('.intro figure img').first(),dialog=$('dialog');
 await hero.click();await p.waitForSelector('dialog[open]');assert.equal(await $('.st .count').textContent(),'1 / 30');
 await p.waitForFunction(()=>document.querySelector('dialog .st img').src.endsWith('-max.jpg'));assert.match(p.url(),/#foto-pL1008178$/);
 await p.keyboard.press('ArrowRight');await p.waitForFunction(()=>document.querySelector('.st .count').textContent==='2 / 30',null,{timeout:1500});assert.equal(await $('.st .count').textContent(),'2 / 30');assert.match(p.url(),/#foto-p16$/);const link=p.url();
 await p.goBack();await p.waitForSelector('dialog[open]',{state:'hidden'});
 await $('#copy').click();assert.match(await p.evaluate(()=>navigator.clipboard.readText()),/183 cm/);
 await $('#email').click();assert.equal(await p.evaluate(()=>navigator.clipboard.readText()),'kontakt@polanowski.ovh');
 await p.goto(link);await p.reload();await p.waitForSelector('dialog[open]');assert.equal(await $('.st .count').textContent(),'2 / 30');
 await p.keyboard.press('Escape');await p.waitForSelector('dialog[open]',{state:'hidden'});assert.equal(p.url(),url);
 if(mobile){await hero.tap();await p.waitForTimeout(300);
 const touch=(type,...points)=>c.send('Input.dispatchTouchEvent',{type:'touch'+type,touchPoints:points.map(([x,y],id)=>({x,y,id}))});
 await touch('Start',[240,350]);await touch('Move',[70,350]);await touch('End');await p.waitForTimeout(500);assert.equal(await $('.st .count').textContent(),'2 / 30');
 await touch('Start',[100,350],[200,350]);await touch('Move',[50,350],[250,350]);await touch('End');assert.match(await $('dialog .st img').evaluate(i=>i.style.transform),/scale\(2\)/);
 await $('.zoom').tap();await touch('Start',[180,300]);await touch('Move',[180,500]);await touch('End');await p.waitForSelector('dialog[open]',{state:'hidden'});
 }
 assert.deepEqual(errors,[]);await p.close();
}
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
