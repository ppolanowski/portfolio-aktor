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
 const touch=(type,x)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:x?[{x,y:400}]:[]});
 await p.evaluate(()=>{window.pos=()=>new DOMMatrix(getComputedStyle(document.querySelector('dialog .st img')).transform).m41;document.addEventListener('touchstart',()=>window.before=pos(),true)});
 await swipe(1);await p.waitForTimeout(35);await touch('touchStart',width*.25);
 const [before,held]=await p.evaluate(()=>[window.before,pos()]);console.log('catch',width,before,held);assert.ok(before<0&&Math.abs(before-held)<1);
  const checkBars=async()=>assert.equal(await p.evaluate(()=>{
 const bars=[...document.querySelectorAll('dialog .bar')],photos=[...document.querySelectorAll('.intro img,.gallery img')];
 return bars.length===2&&bars.every((bar,i)=>{
 const img=document.querySelector(i?'dialog .bk':'dialog .st img'),a=img.getBoundingClientRect(),b=bar.getBoundingClientRect();
 return Math.abs(a.left+a.width/2-b.left-b.width/2)<1&&Math.abs(b.top-a.bottom-8)<1&&bar.querySelector('.cap').textContent===photos[i].closest('figure').querySelector('figcaption').textContent&&bar.querySelector('.count').textContent===`${i+1} / ${photos.length}`
 })}),true);
 await checkBars();await p.waitForTimeout(350);assert.equal(await p.evaluate(()=>pos()),held);
 await touch('touchMove',width*.35);assert.ok(Math.abs(await p.evaluate(()=>pos())-held-width*.1)<1);
 await touch('touchMove',width*.25-held);await p.waitForTimeout(150);await touch('touchEnd');await p.waitForTimeout(750);assert.equal(new URL(p.url()).hash,'#foto-'+photos[0]);
 for(const [seq,index] of [[[1,1],2],[[1,-1],2],[[-1,-1],0]]){
 for(const s of seq)await swipe(s);await p.waitForTimeout(800);
 console.log(width,seq,p.url().split('#').pop());assert.equal(new URL(p.url()).hash,'#foto-'+photos[index]);assert.deepEqual(errors,[])}await p.close();
}}finally{await b.close()}})();
