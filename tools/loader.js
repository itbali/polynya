// Загрузка пакетов игры (станция и новые главы) кусками: сначала R2, при сбое — сервер игры. Готовые куски лежат в Cache Storage: обрыв или повторный вход ничего не качает заново.
(()=>{if(!window.DecompressionStream||!window.crypto||!crypto.subtle){window.PARTS_WRAP=e=>{e.startGame=()=>Promise.reject(Error('Этот браузер слишком старый для игры. Откройте её в свежем Chrome, Edge, Firefox или Safari.'));return e};return}
const P=__PARTS__,q=new URLSearchParams(location.search),R2='https://polynya-files.dyuzhev.dev/',HOME=new URL('../../parts/',location.href).href;
const B={vps:[HOME],r2:[R2]}[q.get('src')]||[R2,HOME],F=window.fetch.bind(window),S=window.PARTS_STAT={r2:0,vps:0,cache:0,retry:0,ms:0};let bad=0; // R2 подвёл трижды подряд — остальные куски сразу просим у запасного сервера
const nap=ms=>new Promise(r=>{const t=setTimeout(done,ms);function done(){clearTimeout(t);removeEventListener('online',done);r()}addEventListener('online',done)});
const store=caches.open('polynya-parts').catch(()=>null),PK=P.packs||{},use=new Set([P,...Object.values(PK)].flatMap(p=>p.parts.map(q=>HOME+q[0]+'.bin')));
const pack=(P,threads,stubborn)=>{const n=P.parts.length,got=new Float64Array(n),off=[];P.parts.reduce((a,p,i)=>(off[i]=a,a+p[1]),0);
async function net(i,url){ // один кусок из сети: молчит 20 секунд — обрываем и пробуем снова
 const c=new AbortController();let t=setTimeout(()=>c.abort(),20000);
 try{const r=await F(url,{signal:c.signal,mode:'cors',credentials:'omit'});if(!r.ok)throw Error('HTTP '+r.status);const b=new Uint8Array(P.parts[i][2]);let k=0;const rd=r.body.getReader();
  for(;;){const{done,value}=await rd.read();if(done)break;if(k+value.length>b.length)throw Error('лишние байты');b.set(value,k);k+=value.length;got[i]=k;clearTimeout(t);t=setTimeout(()=>c.abort(),20000)}
  if(k!==b.length)throw Error('обрыв');return b}finally{clearTimeout(t)}}
async function open(i,b,out){ // распаковать, сверить хеш, положить на место
 const d=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();if(d.byteLength!==P.parts[i][1])throw Error('размер');
 const h=[...new Uint8Array(await crypto.subtle.digest('SHA-256',d))].slice(0,16).map(x=>x.toString(16).padStart(2,'0')).join('');if(h!==P.parts[i][0])throw Error('хеш');out.set(new Uint8Array(d),off[i])}
async function part(i,out,cache){const name=P.parts[i][0]+'.bin',key=HOME+name;
 if(cache)try{const r=await cache.match(key);if(r){await open(i,await r.arrayBuffer(),out);got[i]=P.parts[i][2];S.cache++;return}}catch(e){cache.delete(key).catch(()=>{})}
 for(let a=0;;a++)try{const base=B[(a+(bad>2?1:0))%B.length],b=await net(i,base+name);await open(i,b,out);S[base===R2?'r2':'vps']++;if(base===R2)bad=0;if(cache)cache.put(key,new Response(b)).catch(()=>{});return}
  catch(e){S.retry++;got[i]=0;if(B[(a+(bad>2?1:0))%B.length]===R2)bad++;console.warn('кусок',i,e&&e.message);if(a>=11&&!stubborn)throw Error('Не удалось загрузить игру: связь прерывается.\nОбновите страницу, загрузка продолжится с того же места.');if(a>=B.length-1)await nap(Math.min(12000,800*2**(a-1)))}}
let job=null;return{got,load:()=>job||(job=(async()=>{const t=performance.now(),out=new Uint8Array(P.size),cache=await store;
 let k=0;const w=async()=>{while(k<n)await part(k++,out,cache)};await Promise.all(Array.from({length:threads},w));S.ms=Math.round(performance.now()-t);return out.buffer})())}};
const main=pack(P,5),got=main.got,load=()=>main.load().then(b=>{store.then(c=>c&&c.keys().then(K=>K.forEach(r=>use.has(r.url)||c.delete(r)))).catch(()=>{});return b});
// новые главы докачиваются следом, в два потока, чтобы не мешать игре; связь пропала — ждём и продолжаем
if(P.packs)window.ACTS_LOAD=(f,n='acts.pck')=>{const D=PK[n];if(!D)return Promise.reject(Error('нет пакета '+n));const a=pack(D,2,true),id=setInterval(()=>f(a.got.reduce((x,y)=>x+y,0)/D.gz),500);return a.load().finally(()=>clearInterval(id))};
// движок: пакет приходит готовым буфером, полоса загрузки показывает настоящий трафик
window.PARTS_WRAP=e=>{const pf=e.preloadFile,sg=e.startGame;
e.preloadFile=function(f,p){return typeof f==='string'&&f.endsWith('index.pck')?load().then(b=>pf.call(this,b,p||f)):pf.call(this,f,p)};
e.startGame=function(o){const cb=o&&o.onProgress;if(!cb)return sg.call(this,o);const T=P.gz+P.wasm;let w=0,end=false;const tick=()=>{const c=got.reduce((a,b)=>a+b,0)+w*P.wasm;cb(end||c>=T-1?T:c,T)},id=setInterval(tick,200);
 return sg.call(this,Object.assign({},o,{onProgress:(c,t)=>{if(t>0)w=Math.min(1,c/t)}})).finally(()=>{end=true;tick();clearInterval(id)})};return e};
})();
