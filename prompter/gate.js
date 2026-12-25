// Суфлёр подставляет этот файл в страницу игры. Игра догружается сама и замирает на первом кадре зала, пока ведущий не даст команду.
(()=>{const P=performance,raw=P.now.bind(P),raf=requestAnimationFrame.bind(window),ctx=[];let held=false,at=0,lost=0,q=[],n=0,state='loading';
P.now=()=>(held?at:raw())-lost; // часы игры стоят вместе с ней, иначе после паузы она проскочит сцену
const run=cb=>raf(()=>{if(held){q.push(cb);return}cb(P.now());if(state==='loading'&&up())hold()});
window.requestAnimationFrame=cb=>held?(q.push(cb),0):run(cb);
for(const k of['AudioContext','webkitAudioContext'])if(window[k]){const A=window[k];window[k]=class extends A{constructor(...a){super(...a);ctx.push(this);if(held)this.suspend()}resume(){return held?Promise.resolve():super.resume()}}}
const one=location.pathname.includes('01_minute'),up=()=>one?!document.getElementById('status')&&++n>20:!!(window.GS&&GS.ready); // у версии «1 минута» сигнала готовности нет
addEventListener('beforeunload',e=>e.stopImmediatePropagation()); // игра спросила бы «Покинуть страницу?» прямо в записи; этот файл загружен раньше неё, поэтому успевает первым
const lock=Element.prototype.requestPointerLock;Element.prototype.requestPointerLock=function(...a){return state==='live'?lock.apply(this,a):Promise.resolve()}; // на паузе мышь свободна, иначе клик по сцене уйдёт в игру
const say=s=>{state=s;parent.postMessage({gate:s},'*')};
function hold(){at=raw();held=true;ctx.forEach(c=>c.suspend());say('ready')}
window.GATE={get state(){return state},get audio(){return ctx.map(c=>c.state)},go(){if(!held)return;lost+=raw()-at;held=false;ctx.forEach(c=>c.resume());const a=q;q=[];a.forEach(run);say('live');
 const c=document.querySelector('canvas');focus();c.focus();for(const t of['mousedown','mouseup'])c.dispatchEvent(new MouseEvent(t,{bubbles:true,clientX:2,clientY:2,button:1}))}}; // щелчок средней кнопкой: игра просит захват мыши, но не стреляет
})();
