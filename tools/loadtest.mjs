// node tools/loadtest.mjs <url> — проверка загрузчика: обрыв на середине, продолжение, повторный вход из кэша. BLOCK=часть адреса, которую считать недоступной; NET=байт/с
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const url=process.argv[2],CUT=+(process.env.CUT||0),prof=fs.mkdtempSync(path.join(os.tmpdir(),'lt-')),port=9300+Math.floor(Math.random()*600),sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--mute-audio','--no-first-run','--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist',`--remote-debugging-port=${port}`,`--user-data-dir=${prof}`,'--window-size=960,540','about:blank'],{stdio:'ignore'});
const done=async c=>{ch.kill('SIGKILL');await sleep(300);fs.rmSync(prof,{recursive:true,force:true});process.exit(c)}; setTimeout(()=>{console.log('ВРЕМЯ ВЫШЛО');done(3)},+(process.env.TMAX||100000));
let t;for(let i=0;i<60;i++){try{t=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t=>t.type==='page');if(t)break}catch{}await sleep(250)}
const ws=new WebSocket(t.webSocketDebuggerUrl),P=new Map();let id=0,traf=0;await new Promise(r=>ws.onopen=r);const W=[];
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&P.has(m.id)){P.get(m.id)(m);P.delete(m.id)}else if(m.method==='Network.dataReceived')traf+=m.params.encodedDataLength;else if(m.method==='Runtime.consoleAPICalled'&&m.params.type!=='log')W.push(m.params.args.map(a=>a.value).join(' '));else if(m.method==='Runtime.exceptionThrown')W.push('EXC '+(m.params.exceptionDetails.exception?.description||'').slice(0,200))};
const cmd=(method,params={})=>new Promise(r=>{const i=++id;P.set(i,r);ws.send(JSON.stringify({id:i,method,params}))}),ev=async x=>(await cmd('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true})).result?.result?.value;
await cmd('Runtime.enable');await cmd('Network.enable');await cmd('Page.enable');if(process.env.BLOCK)await cmd('Network.setBlockedURLs',{urls:[`*${process.env.BLOCK}*`]});if(process.env.NET)await cmd('Network.emulateNetworkConditions',{offline:false,latency:20,downloadThroughput:+process.env.NET,uploadThroughput:-1});
const show=async n=>console.log(n,JSON.stringify(await ev(`({...window.PARTS_STAT,полоса:document.getElementById('num')?.textContent,ready:!!(window.GS||{}).ready,err:document.getElementById('err')?.textContent})`)),'сеть',(traf/1e6).toFixed(1),'МБ');
const until=async(x,ms)=>{const t0=Date.now();while(Date.now()-t0<ms){if(await ev(x))return (Date.now()-t0)/1e3;await sleep(150)}return -1};
await cmd('Page.navigate',{url});
if(CUT){await sleep(CUT);await show('до обрыва');traf=0;await cmd('Page.reload')}
console.log('готово за',await until('(window.GS||{}).ready||document.getElementById("err")?.style.display==="block"',+(process.env.TMAX||100000)-10000),'с');await show('загрузка');
if(!process.env.ONCE){traf=0;await cmd('Page.reload');await sleep(500);console.log('повторный вход за',await until('(window.GS||{}).ready',60000),'с');await show('повтор')}
console.log('предупреждения:',W.length,W.slice(0,4).join(' | ').slice(0,300));done(0);
