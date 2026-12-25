// какие программы собираются посреди игры: признаки варианта и поля материала
(()=>{const G=WebGL2RenderingContext.prototype,src=new WeakMap,at=new WeakMap,ss=G.shaderSource,as=G.attachShader,lp=G.linkProgram;window.PRG=[];
G.shaderSource=function(s,t){src.set(s,t);return ss.call(this,s,t)};G.attachShader=function(p,s){(at.get(p)||at.set(p,[]).get(p)).push(src.get(s)||'');return as.call(this,p,s)};
G.linkProgram=function(p){const t=(at.get(p)||[]).join('\n');const d=[...new Set([...t.matchAll(/^#define (\w+)/gm)].map(m=>m[1]))].filter(x=>/^(DISABLE_|USE_|BASE_PASS|ADDITIVE|MODE_|RENDER|UNSH|LIGHT_|FOG_|APPLY|SECOND|LIGHTMAP)/.test(x));const m=(t.match(/MaterialUniforms\s*\{([^}]*)\}/)||[,''])[1].replace(/\s+/g,' ');window.PRG.push([Math.round(performance.now()),d.join(' '),m,t.length]);return lp.call(this,p)};
let p=0;window.LONG=[];const f=t=>{if(p&&t-p>45)LONG.push([Math.round(t),Math.round(t-p)]);p=t;requestAnimationFrame(f)};requestAnimationFrame(f);
window.LATE=()=>JSON.stringify({old:PRG.filter(x=>x[0]<=T0).map(x=>[0,...x.slice(1)]),long:LONG.filter(x=>x[0]>T0).map(x=>[x[0]-T0|0,x[1]]),prg:PRG.filter(x=>x[0]>T0).map(x=>[x[0]-T0|0,...x.slice(1)])},null,0)})();
