const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch();try{
for(const width of [390,576,1366]){
 const p=await b.newPage({viewport:{width,height:844},hasTouch:true,isMobile:true});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(process.argv[2]||'http://127.0.0.1:18743/');
 await p.locator('.intro img').first().tap();await p.waitForTimeout(900);
 const c=await p.context().newCDPSession(p);
 async function swipe(s){for(const [type,x] of [['touchStart',.7],['touchMove',.55],['touchMove',.3],['touchEnd',0]])await c.send('Input.dispatchTouchEvent',{type,touchPoints:x?[{x:width*(s>0?x:1-x),y:400}]:[]})}
 const photos=await p.evaluate(()=>Array.from(document.querySelectorAll('.intro img,.gallery img'),a=>a.src.split('/').pop().split('-')[0]));
 for(const [seq,index] of [[[1,1],2],[[1,-1],2],[[-1,-1],0]]){
 for(const s of seq)await swipe(s);await p.waitForTimeout(800);
 console.log(width,seq,p.url().split('#').pop());assert.equal(new URL(p.url()).hash,'#foto-'+photos[index]);assert.deepEqual(errors,[])}await p.close();
}}finally{await b.close()}})();
