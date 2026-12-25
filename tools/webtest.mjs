// node tools/webtest.mjs <url> <outprefix> [script.json]  — headless Chrome, без звука.
// script: [{wait:ms}|{shot:name}|{click:[x,y]}|{key:"KeyW",ms:500}|{move:[dx,dy]}|{eval:"js"}|{until:"js",timeout:ms}]
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const [,,url,out,sf]=process.argv; const steps=sf?JSON.parse(sf.startsWith('[')?sf:fs.readFileSync(sf)):[{wait:6000},{shot:'a'}];
const W=+(process.env.W||1280),HH=+(process.env.H||720);
const prof=fs.mkdtempSync(path.join(os.tmpdir(),'wt-')); const port=9300+Math.floor(Math.random()*600);
const ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',[...(process.env.HEADED?[]:['--headless=new']),'--mute-audio','--no-first-run','--no-default-browser-check','--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding',`--remote-debugging-port=${port}`,`--user-data-dir=${prof}`,`--window-size=${W},${HH}`,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms)); let ws,id=0; const pend=new Map(); const logs=[];
const done=async c=>{ try{ws?.close()}catch{} ch.kill('SIGKILL'); await sleep(300); fs.rmSync(prof,{recursive:true,force:true}); process.exit(c)};
setTimeout(()=>{console.log('HARD TIMEOUT');done(3)},+(process.env.TMAX||240000));
let tgt; for(let i=0;i<60;i++){ try{ tgt=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t=>t.type==='page'); if(tgt)break }catch{} await sleep(250) }
ws=new WebSocket(tgt.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){pend.get(m.id)(m);pend.delete(m.id)} else if(m.method==='Runtime.consoleAPICalled'){const t=m.params.args.map(a=>a.value??a.description??'').join(' '); logs.push([m.params.type,t]); if(process.env.V)console.log('  |',m.params.type,t.slice(0,300))} else if(m.method==='Runtime.exceptionThrown')logs.push(['EXC',m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text])};
const cmd=(method,params={})=>new Promise(r=>{const i=++id;pend.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const ev=async x=>{const r=await cmd('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true}); return r.result?.result?.value};
await cmd('Runtime.enable'); await cmd('Page.enable'); await cmd('Emulation.setDeviceMetricsOverride',{width:W,height:HH,deviceScaleFactor:+(process.env.DPR||1),mobile:false});
if(process.env.HEADED){await cmd('Page.bringToFront'); await cmd('Emulation.setFocusEmulationEnabled',{enabled:true})} if(process.env.FAKELOCK)await cmd('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{let el=null,exitAt=-1e9;const ch=()=>document.dispatchEvent(new Event('pointerlockchange'));Object.defineProperty(Document.prototype,'pointerLockElement',{get(){return el},configurable:true});Element.prototype.requestPointerLock=function(){window.PLREQ=(window.PLREQ||0)+1;if(performance.now()-exitAt<1300)return Promise.reject(new DOMException('The user has exited the lock before this request was completed.','SecurityError'));el=this;setTimeout(ch,0);return Promise.resolve()};Document.prototype.exitPointerLock=function(){if(el){el=null;setTimeout(ch,0)}};window.ESCLOCK=()=>{el=null;exitAt=performance.now();ch()}})()`});
if(process.env.INJECT)await cmd('Page.addScriptToEvaluateOnNewDocument',{source:fs.readFileSync(process.env.INJECT,'utf8')});
await cmd('Page.navigate',{url}); const kc={Space:' ',Enter:'Enter',Escape:'Escape'};
const key=async(t,c)=>{const k=c.startsWith('Key')?c[3].toLowerCase():c.startsWith('Digit')?c[5]:(kc[c]||c); const v=c.startsWith('Key')?c.charCodeAt(3):c.startsWith('Digit')?c.charCodeAt(5):({Space:32,Enter:13,Escape:27,ShiftLeft:16,ControlLeft:17}[c]||0); await cmd('Input.dispatchKeyEvent',{type:t,code:c,key:k,windowsVirtualKeyCode:v,nativeVirtualKeyCode:v})};
for(const s of steps){
 if(s.wait)await sleep(s.wait);
 if(s.shot){const r=await cmd('Page.captureScreenshot',{format:'jpeg',quality:85}); fs.writeFileSync(`${out}_${s.shot}.jpg`,Buffer.from(r.result.data,'base64'))}
 if(s.click){for(const type of['mouseMoved','mousePressed','mouseReleased']){await cmd('Input.dispatchMouseEvent',{type,x:s.click[0],y:s.click[1],button:'left',buttons:type==='mousePressed'?1:0,clickCount:1});await sleep(60)}}
 if(s.turn){for(let i=0;i<12;i++){await ev(`document.querySelector('canvas').dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerType:'mouse',clientX:640,clientY:360,movementX:${s.turn[0]/12},movementY:${s.turn[1]/12}}))`);await sleep(30)}} // поворот без границ окна
 if(s.move){for(let i=0;i<=10;i++){await cmd('Input.dispatchMouseEvent',{type:'mouseMoved',x:W/2+s.move[0]*i/10,y:HH/2+s.move[1]*i/10,button:'none'});await sleep(30)}}
 if(s.mouse){const b=['left','middle','right'][s.mouse[0]],m=[1,4,2][s.mouse[0]];await cmd('Input.dispatchMouseEvent',{type:'mousePressed',x:W/2,y:HH/2,button:b,buttons:m,clickCount:1});await sleep(s.mouse[1]);if(s.mouse[2])fs.writeFileSync(`${out}_${s.mouse[2]}.jpg`,Buffer.from((await cmd('Page.captureScreenshot',{format:'jpeg',quality:85})).result.data,'base64'));await cmd('Input.dispatchMouseEvent',{type:'mouseReleased',x:W/2,y:HH/2,button:b,buttons:0,clickCount:1})}
 if(s.key){await key('keyDown',s.key);await sleep(s.ms||80);await key('keyUp',s.key)}
 if(s.eval)console.log('eval:',JSON.stringify(await ev(s.eval)));
 if(s.until){const t0=Date.now();let ok=false;while(Date.now()-t0<(s.timeout||60000)){if(await ev(s.until)){ok=true;break}await sleep(400)}console.log('until',s.until.slice(0,60),ok,((Date.now()-t0)/1000).toFixed(1)+'s');if(!ok&&s.must)await done(2)}
}
[...new Set(logs.map(l=>String(l[1])).filter(l=>l.includes('FALLBACK')))].forEach(l=>console.log(l.trim().slice(0,160))); const bad=logs.filter(l=>['error','EXC'].includes(l[0])); console.log(`console: ${logs.length} lines, errors: ${bad.length}`); [...new Set(bad.map(l=>l[1]))].slice(0,12).forEach(l=>console.log('ERR',l.slice(0,400)));
if(process.env.WARN)[...new Set(logs.filter(l=>l[0]==='warning').map(l=>l[1]))].slice(0,12).forEach(l=>console.log('WARN',l.slice(0,300)));
await done(0);
