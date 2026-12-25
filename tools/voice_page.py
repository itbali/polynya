"""voices.html — сравнение старых и новых реплик"""
import os,sys,re,html,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from voice_lines import L
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
G=[('Вера','напарница по рации','vera'),('Седов','руководитель опыта, катсцена и плёнки','sedov'),('Неизвестный','человек из «Полюса»','observer'),('Миша','лаборант за стеклом','misha'),('Гаврилов','техник, запись на плёнке','gavrilov'),('Руднева','учёный, запись на плёнке','rudneva'),('Боец «Полюса», старший','переклички в бою','sold_a'),('Боец «Полюса», второй','переклички в бою','sold_b'),('Костюм','голос системы','suit')]
o=[]
for t,s,k in G:
    o.append(f'<section><h2>{t}</h2><p class="s">{s}</p>')
    for n in [n for n in L if L[n][0]==k]:
        old=f'<button data-s="work/voice_silero/{n}.mp3">Было</button>' if os.path.exists(R+f'work/voice_silero/{n}.mp3') else ''; x=html.escape(re.sub(r'<[^>]*>\s*','',L[n][1])); o.append(f'<div class="r"><p>{x}<code>{n}</code></p><div class="p">{old}<button class="n" data-s="game/audio/{n}.mp3">Стало</button></div></div>')
    o.append('</section>')
open(R+'voices.html','w').write('''<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>ПОЛЫНЬЯ — голоса</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>
@font-face{font-family:Russo;src:url(game/fonts/Russo.ttf)}@font-face{font-family:Exo;src:url(game/fonts/Exo2.ttf)}
*{box-sizing:border-box}body{margin:0;background:#04080d;color:#dbe8f2;font:17px/1.5 Exo,system-ui,sans-serif}main{max-width:980px;margin:0 auto;padding:44px 24px 80px}
h1{font:400 clamp(34px,6vw,60px)/1 Russo,sans-serif;margin:0 0 12px}.l{color:#b4c8d7;max-width:60ch;margin:0 0 8px}h2{font:400 23px/1.2 Russo,sans-serif;margin:42px 0 2px;color:#eaf3fa}.s{color:#9fdcf0;margin:0 0 10px;font-size:15.5px}
.r{display:flex;gap:22px;align-items:center;justify-content:space-between;border-top:1px solid #122029;padding:13px 0}.r p{margin:0;flex:1}.r code{display:block;font:13px/1.4 ui-monospace,Menlo,monospace;color:#7f98ab}
.p{display:flex;gap:8px}button{font:400 15px/1 Russo,sans-serif;color:#dbe8f2;background:#13212c;border:0;padding:13px 16px;min-width:88px;cursor:pointer}button.n{background:#ffb848;color:#140d02}button:hover,button:focus-visible{outline:2px solid #fff2d6;outline-offset:1px}button.on{box-shadow:inset 0 -4px 0 #ff5a3c}a{color:#ffb848}
@media(max-width:620px){.r{flex-direction:column;align-items:stretch;gap:10px}button{flex:1}}
</style></head><body><main><h1>ГОЛОСА</h1><p class="l">Каждую реплику можно послушать в старой и новой озвучке, уже с обработкой, как в игре. У двух реплик сцены с костюмом старой версии нет. Если какая-то не нравится, назовите её код.</p><p class="l"><a href="snapshots/05_suit/index.html">Играть</a></p>'''+'\n'.join(o)+'''</main><script>
let a=new Audio(),b;document.addEventListener('click',e=>{const t=e.target.closest('button');if(!t)return;const same=b===t&&!a.paused;a.pause();b&&b.classList.remove('on');b=t;if(same)return;a=new Audio(t.dataset.s);t.classList.add('on');a.onended=()=>t.classList.remove('on');a.play()});
</script></body></html>'''); print('ok',len(L))
