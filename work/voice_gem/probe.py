import sys; sys.path.insert(0,'tools'); import gem,json
v,w=gem.design('polynya-vera-1','A native Russian woman in her mid-30s, dispatcher and engineer at a polar station. Warm, slightly husky, low-to-mid pitched voice; quick, intelligent, natural conversational Russian with no foreign accent.','female'); print('голос',v,'проба %.1f c'%gem.dur(w)); open('work/voice_gem/probe_design_sample.wav','wb').write(w)
t='Лёша, ты живой? Датчики костюма ожили. Слушай меня: портал пробило, станция теряет тепло. Возьми монтировку и выбивай дверь.'
for n,vo in(('design',v),('Sulafat','Sulafat'),('rupod','ru-ru-podcaster-1')):
    w=gem.tts(t,vo,'worried but focused, urgent, speaking over a radio','probe'); open(f'work/voice_gem/probe_{n}.wav','wb').write(w); print(n,'%.1f c'%gem.dur(w))
print('потрачено $%.4f'%gem.spent()); print(open(gem.LG).read())
