shader_type spatial;
render_mode ambient_light_disabled, cull_back, diffuse_burley, specular_schlick_ggx;
// Архитектура: запечённый лайтмап (UV2) или цвет вершин + отражения из панорамы зоны.
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/lamp.gdshaderinc"
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D lightmap : filter_linear, repeat_disable, hint_default_black;
uniform vec3 tint = vec3(1.0);
uniform float sat = 1.0;
uniform float rough_mul = 1.0;
uniform float metal_add = 0.0;
uniform bool has_tex = true;
uniform bool use_lm = false;
uniform float normal_scale = 1.0;
uniform vec3 emit = vec3(0.0);
uniform float macro_amt = 0.35;
uniform float wet = 0.0;
uniform float fill_amt = 0.10;
uniform float cryst = 0.0;
uniform sampler2D ice_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D snow_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float ice_bias = 0.5;
uniform vec4 tri_far = vec4(0.0); // центр xz, радиус, множитель: дальние горы крупнее
uniform vec4 snowc = vec4(400.0,6.0,46.0,108.0); // центр двора и где равнина начинает таять
uniform vec3 snowf = vec3(0.050,0.085,0.125);
uniform vec4 snowk = vec4(0.0); // улица: направление на луну и сила рельефа наста
// цвета и шероховатость трёх слоёв трёхосевой смеси (скала, лёд/корка, верх) — по умолчанию как в разломе
uniform vec3 k_rock = vec3(0.62,0.72,0.85); uniform vec3 k_mid0 = vec3(0.02,0.07,0.12); uniform vec3 k_mid = vec3(0.55,0.92,1.25); uniform vec3 k_top = vec3(1.05); uniform vec3 k_rough = vec3(0.82,0.24,0.62); uniform vec2 k_tope = vec2(0.42,0.72);
uniform float k_sat = 1.0; uniform float top_tile = 2.6; uniform float top_nrm = 0.0; // top_nrm: рельеф верхнего слоя берётся из arm_tex
uniform vec4 caus = vec4(0.0); // блики воды: цвет и сила
uniform float tri = 0.0; // трёхосевая проекция: размер плитки в метрах, 0 — выкл.
varying vec3 wpos; varying vec3 wnrm;
// всё, что привязано к месту (рисунок, снег, блики), считается в осях главы: при перевороте мира ничего не сдвигается
void vertex(){ wpos=fp((MODEL_MATRIX*vec4(VERTEX,1.0)).xyz); wnrm=fd(normalize(mat3(MODEL_MATRIX)*NORMAL)); }
void fragment(){
	v_tp=(INV_VIEW_MATRIX*vec4(VERTEX,1.0)).xyz; vec3 CP=fp(CAMERA_POSITION_WORLD);
	vec3 alb=vec3(1.0); vec3 arm=vec3(1.0,rough_mul,metal_add); vec3 N=NORMAL;
	if(tri>0.0){
		// скала + лёд + снег: одна бесшовная смесь в мировых координатах
		vec3 g=normalize(wnrm); vec3 b=pow(abs(g),vec3(4.0)); b/=b.x+b.y+b.z; float ts=tri*(tri_far.w>0.0?mix(1.0,tri_far.w,smoothstep(tri_far.z,tri_far.z+6.0,length(wpos.xz-tri_far.xy))):1.0); vec3 q=wpos/ts; vec2 ux=q.zy, uy=q.xz, uz=q.xy;
		float n1=texture(noise_tex,wpos.xz*0.031+wpos.y*vec2(0.023,-0.017)).r, n2=texture(noise_tex,wpos.zy*0.11+wpos.x*0.07).g;
		vec3 rk=texture(albedo_tex,ux).rgb*b.x+texture(albedo_tex,uy).rgb*b.y+texture(albedo_tex,uz).rgb*b.z;
		vec3 ic=texture(ice_tex,ux*0.8).rgb*b.x+texture(ice_tex,uy*0.8).rgb*b.y+texture(ice_tex,uz*0.8).rgb*b.z; vec3 sn=texture(snow_tex,wpos.xz/top_tile).rgb; if(k_sat<1.0){ rk=mix(vec3(dot(rk,vec3(0.3,0.59,0.11))),rk,k_sat); ic=mix(vec3(dot(ic,vec3(0.3,0.59,0.11))),ic,k_sat); sn=mix(vec3(dot(sn,vec3(0.3,0.59,0.11))),sn,k_sat); }
		vec2 nx=texture(normal_tex,ux).rg*2.0-1.0, ny=texture(normal_tex,uy).rg*2.0-1.0, nz=texture(normal_tex,uz).rg*2.0-1.0;
		float ki=smoothstep(ice_bias-0.14,ice_bias+0.14,n1*0.75+n2*0.25); vec3 wn=normalize((vec3(0.0,nx.y,nx.x)*b.x+vec3(ny.x,0.0,ny.y)*b.y+vec3(nz.x,nz.y,0.0)*b.z)*mix(1.7,0.6,ki)+g);
		float ks=smoothstep(k_tope.x,k_tope.y,wn.y*((flp.y>0.5&&wpos.y>flp.y*0.5)?-1.0:1.0)+(n2-0.5)*0.55); wn=normalize(mix(wn,g,ks*0.7)); if(top_nrm>0.0){ vec2 nt=texture(arm_tex,wpos.xz/top_tile).rg*2.0-1.0; wn=normalize(wn+vec3(nt.x,0.0,-nt.y)*top_nrm*ks); } N=normalize((VIEW_MATRIX*vec4(fd(wn),0.0)).xyz);
		alb=mix(rk*k_rock,k_mid0+ic*k_mid,ki); alb=mix(alb,sn*k_top,ks); arm=vec3(1.0,mix(mix(k_rough.x,k_rough.y,ki),k_rough.z,ks),0.0);
	} else if(has_tex){
		alb=texture(albedo_tex,UV).rgb; alb=mix(vec3(dot(alb,vec3(0.3,0.59,0.11))),alb,sat);
		arm=texture(arm_tex,UV).rgb; arm.g=clamp(arm.g*rough_mul,0.05,1.0);
		vec3 nm=texture(normal_tex,UV).rgb*2.0-1.0; nm.xy*=normal_scale; nm.z=sqrt(max(0.0,1.0-dot(nm.xy,nm.xy)));
		N=normalize(TANGENT*nm.x+BINORMAL*nm.y+NORMAL*nm.z);
	}
	float moon=1.0; float glint=0.0; float ks_=0.0;
	if(snowk.w>0.0){
		// ветровой наст: рельеф из шума вдоль ветра, чистый снег, искры
		float dn=length(CP-wpos); vec2 w=vec2(wpos.x*0.94-wpos.z*0.34,wpos.x*0.34+wpos.z*0.94);
		#define HS(q) (texture(noise_tex,(q)*vec2(0.055,0.20)).r*0.85+texture(noise_tex,(q)*vec2(0.21,0.62)+0.3).g*0.30+texture(noise_tex,(q)*vec2(1.1,1.5)).b*0.07)
		float e=0.10+dn*0.003; float h0=HS(w), hx=HS(w+vec2(e,0.0)), hy=HS(w+vec2(0.0,e)); vec2 gr=vec2(hx-h0,hy-h0)/e*0.20*smoothstep(75.0,12.0,dn); vec2 fnr=(texture(arm_tex,w/1.9).rg+texture(arm_tex,w.yx/0.73+0.4).rg-1.0)*0.55*smoothstep(26.0,4.0,dn); gr-=fnr*vec2(1.0,-1.0);
		vec3 gw=vec3(gr.x*0.94+gr.y*0.34,0.0,-gr.x*0.34+gr.y*0.94); vec3 g2=normalize(wnrm); float up=smoothstep(0.35,0.75,g2.y); vec3 wn2=normalize(g2-gw*up);
		float isn=1.0; ks_=1.0; N=normalize(mix(N,(VIEW_MATRIX*vec4(fd(wn2),0.0)).xyz,isn));
		alb=mix(alb,mix(vec3(0.76,0.84,0.95),vec3(0.92,0.95,0.98),smoothstep(0.35,0.85,h0)),isn*0.9); arm.g=mix(arm.g,0.62,isn);
		moon=mix(1.0,clamp((dot(wn2,snowk.xyz)+0.10)/(max(dot(g2,snowk.xyz),0.0)+0.10),0.25,2.1),isn*snowk.w);
		vec2 gc=wpos.xz*38.0+wpos.y*19.0; vec2 gi=floor(gc); float gh=fract(sin(dot(gi,vec2(12.9898,78.233)))*43758.5453); vec3 vv=normalize(CP-wpos);
		glint=step(0.994,gh)*smoothstep(0.45,0.1,length(fract(gc)-0.5))*pow(max(0.0,sin(gh*6000.0+dot(vv,vec3(37.0,21.0,29.0))*3.0)),8.0)*smoothstep(14.0,3.0,dn)*isn;
	}
	{ vec3 d1=dFdx(N), d2=dFdy(N); float kk=min(0.6*(dot(d1,d1)+dot(d2,d2)),0.30); arm.g=sqrt(sqrt(clamp(arm.g*arm.g*arm.g*arm.g+kk,0.0,1.0))); } // рябь мелкого рельефа уходит в шероховатость
	vec3 WN=fd(normalize((INV_VIEW_MATRIX*vec4(N,0.0)).xyz)); vec3 GN=normalize(wnrm);
	// крупные разводы, чтобы плитка текстур не читалась
	float m1=texture(noise_tex,wpos.xz*0.043+wpos.y*0.061).r, m2=texture(noise_tex,vec2(wpos.x+wpos.z,wpos.y)*0.17).g;
	float mac=mix(1.0,0.55+0.9*m1*(0.6+0.8*m2),macro_amt); alb*=tint*mac; arm.g=clamp(arm.g+(m2-0.5)*0.25*macro_amt,0.06,1.0);
	float pud=0.0; if(wet>0.0&&GN.y>0.8){ pud=smoothstep(0.52,0.68,texture(noise_tex,wpos.xz*0.07).b)*wet; arm.g=mix(arm.g,0.06,pud); WN=normalize(mix(WN,GN,pud*0.9)); alb*=mix(1.0,0.55,pud); }
	float dk=dark(fp(wpos+normalize(wnrm)*0.15)); /* чуть внутрь комнаты: сама стена лежит ровно на границе тёмного объёма */ v_dk=dk; vec3 raw=use_lm?texture(lightmap,UV2).rgb*lm_scale:raw_vc(COLOR.rgb); vec3 base=mix(lift(raw),raw*0.55,dk);
	vec3 V=normalize(CP-wpos);
	// рельеф под запечённым светом: отношение освещённостей панорамы
	vec3 ig=irr_sh(fd(GN)), im=irr_sh(fd(WN)); float lg=dot(ig,vec3(0.333)), li=dot(im,vec3(0.333));
	float rel=clamp((li+0.02)/(lg+0.02),0.55,1.7); base*=mix(1.0,rel,0.8); base*=moon; base+=im*fill_amt*(1.0-dk)+base*glint*14.0;
	if(caus.w>0.0){ // свет сквозь толщу воды: сеть бликов там, куда достаёт солнце
		vec2 cq=(wpos.xz+wpos.y*vec2(0.53,0.36))*0.055; float tt=TIME*0.011; float c1=texture(noise_tex,cq+vec2(tt,-tt*0.7)).r, c2=texture(noise_tex,cq*1.37+vec2(-tt*0.8,tt)+0.37).r, c3=texture(noise_tex,cq*3.1+vec2(tt*1.6,tt*1.1)).g;
		float cw=pow(clamp(1.0-abs(c1-c2+(c3-0.5)*0.10)*7.0,0.0,1.0),3.0); float sunny=smoothstep(0.22,0.85,dot(base,vec3(0.333))); base+=caus.rgb*(caus.w*(cw-0.16)*sunny*clamp(WN.y*0.7+0.4,0.0,1.0));
	}
	float metal=arm.b; vec3 f0=mix(vec3(0.04),alb,metal);
	vec3 R=reflect(-V,WN); float nv=max(dot(WN,V),0.001);
	vec3 spec=env_spec(fd(R),fp(wpos),arm.g)*env_brdf(f0,arm.g,nv);
	float occ=clamp(dot(base,vec3(0.333))/(lg*0.9+0.03),0.12*(1.0-dk),1.4); spec*=occ*mix(1.0,arm.r,0.6);
	spec*=mix(1.0,min(1.0,(dot(base,vec3(0.45))+0.03)/max(dot(spec,vec3(0.333)),0.001)),smoothstep(0.25,0.6,arm.g)*(1.0-metal*0.6)); // шероховатое не бликует ярче своего света
	ALBEDO=alb; ROUGHNESS=arm.g; METALLIC=metal; NORMAL=N; SPECULAR=0.5; AO=1.0;
	vec3 em=emit;
	if(cryst>0.0){ float kn=texture(noise_tex,wpos.xz*0.8+wpos.y*0.6).g; em*=cryst*(0.06+0.9*pow(1.0-nv,2.2)+0.55*smoothstep(0.45,0.85,kn)*nv); }
	vec4 hz=haze_dk(fp(wpos),CAMERA_POSITION_WORLD,dk); ALBEDO=alb*(1.0-hz.a);
	EMISSION=mix((base*alb*(1.0-metal)*mix(1.0,arm.r,0.7)+spec)*flick+em,hz.rgb,hz.a);
	if(snowk.w>0.0) EMISSION=mix(EMISSION,snowf,smoothstep(snowc.z,snowc.w,length(wpos.xz-snowc.xy))); // равнина тает в дымке под горами
}
