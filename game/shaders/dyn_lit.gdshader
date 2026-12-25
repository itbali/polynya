shader_type spatial;
render_mode ambient_light_disabled, cull_back, diffuse_burley, specular_schlick_ggx;
// Подвижные объекты: рассеянный свет и отражения из панорамы текущей зоны + настоящие источники.
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/lamp.gdshaderinc"
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D emit_tex : source_color, filter_linear_mipmap, hint_default_black;
uniform vec3 tint = vec3(1.0);
uniform float sat = 1.0;
uniform float rough_mul = 1.0;
uniform float metal_add = 0.0;
uniform bool has_tex = true;
uniform bool has_arm = true;
uniform bool vcol = false;
uniform vec3 emit = vec3(0.0);
uniform float emit_e = 0.0;
uniform vec3 rim = vec3(0.0);
uniform float hit = 0.0;
uniform float dissolve = 0.0;
uniform float amb = 1.0;
uniform float sss = 0.0;
uniform bool mirror = false; // зеркальная копия (левая рука): грани вывернуты, нормаль не переворачивать
uniform vec3 slide = vec3(0.0); // сдвиг перчатки/рукава вдоль руки в сцене с костюмом
uniform float vm = 0.0; // подсветка оружия в руках: ключ слева сверху, контур справа, сила — от света зоны
vec3 vml(vec3 N,vec3 V,vec3 L,vec3 alb,vec3 f0,float r,float me){ vec3 H=normalize(L+V); float nl=max(dot(N,L),0.0), nh=max(dot(N,H),0.0), a=max(r*r,0.03), q=nh*nh*(a*a-1.0)+1.0; return nl*(alb*(1.0-me*0.55)+f0*min(a*a/(q*q)*0.25,9.0)); }
uniform vec4 wnd[12]; // раны: место в позе покоя (xyz) и радиус
uniform vec3 wdr[12]; // куда летела пуля (в позе покоя): рана ищется вдоль её пути до самой кожи
uniform int wn = 0;
uniform vec4 rest = vec4(0.0,0.0,0.0,1.0); // центр и размер рамки, в которой записан цвет вершин
uniform vec3 blood = vec3(0.30,0.012,0.008);
uniform float char_k = 0.0; // обугливание от разряда
uniform float wet = 0.0;
uniform float swim = 0.0; // плывущее тело: волна от головы к хвосту, метры
varying vec3 wpos; varying vec3 opos; varying vec3 rpos;
void vertex(){ VERTEX+=slide; if(swim>0.0){ float k=clamp(VERTEX.z*0.045+0.5,0.0,1.3); VERTEX.y+=sin(TIME*0.75-VERTEX.z*0.10)*swim*(0.15+2.6*k*k); VERTEX.y+=cos(TIME*0.75+1.2)*abs(VERTEX.x)*0.10*swim; } wpos=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; opos=VERTEX; rpos=(COLOR.rgb-0.5)*rest.w+rest.xyz; }
void fragment(){
	v_tp=(INV_VIEW_MATRIX*vec4(VERTEX,1.0)).xyz;
	vec3 alb=vec3(1.0); vec3 arm=vec3(1.0,rough_mul,metal_add); vec3 N=NORMAL;
	if(has_tex){
		alb=texture(albedo_tex,UV).rgb; alb=mix(vec3(dot(alb,vec3(0.3,0.59,0.11))),alb,sat);
		if(has_arm){ arm=texture(arm_tex,UV).rgb; arm.g=clamp(arm.g*rough_mul,0.05,1.0); }
		vec3 nm=texture(normal_tex,UV).rgb*2.0-1.0; nm.z=sqrt(max(0.0,1.0-dot(nm.xy,nm.xy)));
		N=normalize(TANGENT*nm.x+BINORMAL*nm.y+NORMAL*nm.z);
	}
	if(vcol) alb*=COLOR.rgb;
	alb*=tint; vec3 burn=vec3(0.0);
	if(wn>0){
		float nz=texture(noise_tex,rpos.xy*3.1+rpos.z*1.7).g, n2=texture(noise_tex,rpos.zy*9.0+rpos.x*5.0).g; float hole=0.0, smear=0.0;
		for(int i=0;i<wn;i++){ vec4 w=wnd[i]; vec3 d=rpos-w.xyz; d-=wdr[i]*clamp(dot(d,wdr[i]),-w.w*6.0,w.w); float r=w.w*(0.72+0.56*nz); float l=length(d); hole=max(hole,smoothstep(r*0.55,r*0.30,l)); smear=max(smear,smoothstep(r*1.9,r*0.7,l+(n2-0.5)*r*1.3)); float dn=-d.y; if(dn>0.0) smear=max(smear,smoothstep(r*0.42,r*0.12,length(d.xz)+(nz-0.5)*r*0.5)*smoothstep(r*7.0,r*2.0,dn+n2*r*2.0)*0.9); }
		alb=mix(alb,blood*(0.55+0.6*n2),smear*0.92); alb=mix(alb,blood*0.10,hole); arm.g=mix(arm.g,0.16,max(smear,hole)*0.85); arm.b*=1.0-smear; arm.r=mix(arm.r,0.35,hole);
	}
	if(char_k>0.0){ float c=texture(noise_tex,rpos.xy*2.3+rpos.z*2.9).g; float k=smoothstep(c*0.9,c*0.9+0.25,char_k*1.2); alb=mix(alb,alb*alb*0.12+vec3(0.0028,0.0023,0.0022)*(0.4+1.6*c),k); arm.g=mix(arm.g,0.92,k); arm.b*=1.0-k; float e=texture(noise_tex,rpos.yx*7.0+rpos.z*6.0).g; burn=vec3(2.6,0.55,0.06)*smoothstep(0.66,0.82,e)*k*(1.0-char_k)*0.9; }
	arm.g=mix(arm.g,arm.g*0.62,wet); if(!FRONT_FACING && !mirror) N=-N;
	vec3 WN=normalize((INV_VIEW_MATRIX*vec4(N,0.0)).xyz); vec3 V=normalize(CAMERA_POSITION_WORLD-wpos); float nv=max(dot(WN,V),0.001);
	float dk=dark(wpos), lk=1.0-0.985*dk; v_dk=dk; vec3 irr=irr_sh(WN); irr=(irr*1.1+vec3(0.022,0.026,0.032))*lk;
	vec3 f0=mix(vec3(0.04),alb,arm.b); vec3 spec=env_spec(reflect(-V,WN),wpos,arm.g)*env_brdf(f0,arm.g,nv)*mix(1.0,0.55,smoothstep(0.45,0.85,arm.g))*lk;
	float fr=pow(1.0-nv,3.0);
	ALBEDO=alb; ROUGHNESS=arm.g; METALLIC=arm.b; NORMAL=N; SPECULAR=0.5;
	EMISSION=(irr*alb*(1.0-arm.b)*arm.r+spec*arm.r)*amb*flick+texture(emit_tex,UV).rgb*emit_e*(1.0-char_k)*(1.0-0.9*dk)+emit+rim*fr+irr*fr*(0.03+alb*0.5)+irr*alb*sss*fr*2.0+vec3(1.0,0.35,0.2)*hit*(0.02+0.16*fr)+burn;
	if(vm>0.0){ float e=vm*(1.0-0.82*dk)*(0.16+0.75*dot(irr_sh(vec3(0.0,1.0,0.0)),vec3(0.333))); EMISSION+=e*(alb*(0.12+0.25*arm.b)+vml(N,VIEW,normalize(vec3(-0.5,0.8,0.5)),alb,f0,arm.g,arm.b)*vec3(1.0,0.98,0.94)*1.15+vml(N,VIEW,normalize(vec3(0.85,0.35,-0.45)),alb,f0,arm.g,arm.b)*vec3(0.7,0.88,1.0)*1.6); }
	vec4 hz=haze_dk(wpos,CAMERA_POSITION_WORLD,dk); EMISSION=mix(EMISSION,hz.rgb,hz.a);
	if(dissolve>0.0){ float n=texture(noise_tex,opos.xy*0.6+opos.z*0.4).g; if(n<dissolve*1.1) discard; EMISSION+=vec3(0.2,0.8,1.0)*4.0*smoothstep(0.08,0.0,n-dissolve*1.1); }
}
