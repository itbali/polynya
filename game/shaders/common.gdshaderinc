uniform sampler2D pano : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform vec3 pano_c = vec3(0.0);
uniform vec3 pano_mn = vec3(-10.0);
uniform vec3 pano_mx = vec3(10.0);
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float lm_scale = 1.0;
uniform float flick = 1.0;
uniform float pano_scale = 1.0;
uniform float fog_d = 0.0;
uniform vec3 fog_c = vec3(1.0);
uniform float lift_c = 0.55;
uniform float lift_g = 0.55;
// подъём теней: тёмные места светлеют, светлые не трогаем, цвет сохраняется
vec3 lift(vec3 l){ float y=max(max(l.r,max(l.g,l.b)),0.0006); return y<lift_c?l*pow(y/lift_c,lift_g-1.0):l; }
vec3 raw_vc(vec3 c){ return pow(c,vec3(2.2))*8.0; }
vec3 decode_vc(vec3 c){ return lift(raw_vc(c)); }
// переворот мира (Flip): запечённый свет хранится в координатах главы, поэтому точки и направления возвращаем туда. flp = вкл, 2N, 2cz
global uniform vec4 flp;
vec3 fd(vec3 d){ return flp.x>0.5?vec3(d.x,-d.y,-d.z):d; }
vec3 fp(vec3 p){ return flp.x>0.5?vec3(p.x,flp.y-p.y,flp.z-p.z):p; }
// тёмные места: коробки зоны (центр+сила, половины+cos поворота, мягкость краёв x-,x+,z-,z+). Внутри запечённый свет не поднимается
uniform int dkn = 0; uniform vec4 dk0[10]; uniform vec4 dk1[10]; uniform vec4 dk2[10];
global uniform float dk_cam; // темнота там, где камера
global uniform vec3 fl_pos; global uniform vec3 fl_dir; global uniform vec4 fl_c; // фонарик: где, куда, цвет рассеяния в воздухе и cos края
float dark(vec3 w){ w=fp(w); float k=0.0; for(int i=0;i<dkn;i++){ vec3 d=w-dk0[i].xyz; float cy=dk1[i].w, sy=sqrt(max(0.0,1.0-cy*cy)); float hy=dk1[i].y-abs(d.y); if(hy>0.0){ vec2 q=vec2(d.x*cy-d.z*sy,d.x*sy+d.z*cy); vec4 e=clamp(vec4(dk1[i].x+q.x,dk1[i].x-q.x,dk1[i].z+q.y,dk1[i].z-q.y)/dk2[i],0.0,1.0); e=e*e*(3.0-2.0*e); k=max(k,dk0[i].w*e.x*e.y*e.z*e.w*smoothstep(0.0,0.05,hy)); } } return k; }
vec2 eq_uv(vec3 d){ return vec2(0.5+atan(d.x,-d.z)*0.15915494,acos(clamp(d.y,-1.0,1.0))*0.31830989); }
vec3 box_proj(vec3 d,vec3 p){
	vec3 a=(pano_mx-p)/d, b=(pano_mn-p)/d; vec3 f=max(a,b); float t=max(min(min(f.x,f.y),f.z),0.0); return normalize(p+d*t-pano_c);
}
vec3 env_lod(vec3 d,vec3 p,float lod){ return lift(textureLod(pano,eq_uv(fd(d)),lod).rgb*pano_scale); }
uniform vec3 sh[9];
// рассеянная освещённость зоны: сферические гармоники (без швов и шума у полюсов)
vec3 irr_raw(vec3 n){ n=fd(n); return max(sh[0]+sh[1]*n.y+sh[2]*n.z+sh[3]*n.x+sh[4]*n.x*n.y+sh[5]*n.y*n.z+sh[6]*(3.0*n.z*n.z-1.0)+sh[7]*n.x*n.z+sh[8]*(n.x*n.x-n.y*n.y),vec3(0.0005))*pano_scale; }
vec3 irr_sh(vec3 n){ return lift(irr_raw(n)); }
vec3 env_spec(vec3 r,vec3 p,float rough){ vec3 d=box_proj(fd(r)+vec3(1e-4),clamp(fp(p),pano_mn+0.05,pano_mx-0.05)); return mix(textureLod(pano,eq_uv(d),rough*(2.0-rough*0.7)*4.6).rgb*pano_scale,irr_raw(r),smoothstep(0.5,0.8,rough)); }
vec3 env_brdf(vec3 f0,float rough,float nv){
	const vec4 c0=vec4(-1.0,-0.0275,-0.572,0.022); const vec4 c1=vec4(1.0,0.0425,1.04,-0.04);
	vec4 r=rough*c0+c1; float a=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 ab=vec2(-1.04,1.04)*a+r.zw; return f0*ab.x+ab.y;
}

// дымка: цвет берётся из размытой панорамы, поэтому воздух светится в сторону ламп. dk — темнота в точке. Луч фонарика рассеивается на пыли
vec4 haze_dk(vec3 w,vec3 cam,float dk){
	vec3 v=w-cam; float d=length(v); v/=max(d,0.001); float f=1.0-exp(-max(d-0.6,0.0)*fog_d); vec2 e=eq_uv(fd(v)); vec3 a=textureLod(pano,e,8.0).rgb, h=textureLod(pano,e,5.6).rgb; float la=dot(a,vec3(0.333)), lh=dot(h,vec3(0.333)); h*=min(1.0,(la*1.8+0.01)/max(lh,0.0001));
	vec3 c=lift(mix(a,h,0.6)*pano_scale)*fog_c*(1.0-0.5*(dk+dk_cam)*0.97);
	if(fl_c.a>0.0){
		float ct=dot(v,fl_dir); if(ct>fl_c.a){ float r=(1.0-ct)/(1.0-fl_c.a); float k=1.0-sqrt(r); k*=k; vec3 q=cam+v*min(d*0.7,3.2); float n=texture(noise_tex,q.xz*0.21+vec2(q.y*0.17+TIME*0.012,TIME*0.009)).r*0.6+texture(noise_tex,q.zy*0.63+q.x*0.31-TIME*0.02).g*0.6;
			c+=fl_c.rgb*k*max(0.0,0.72-1.0/max(d,1.39))*(0.35+1.1*n*n)/max(f,0.004); }
	}
	return vec4(c,f);
}
vec4 haze(vec3 w,vec3 cam){ return haze_dk(w,cam,0.0); }
