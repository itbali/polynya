shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// вода в затопленном отсеке: рябь, отражение ламп зала, мазут; zap — ток по поверхности
#include "res://shaders/common.gdshaderinc"
uniform float zap = 0.0; uniform vec3 deep = vec3(0.006,0.014,0.016); uniform float a0 = 0.80; uniform vec4 drop = vec4(0.0);
varying vec3 w;
void vertex(){ w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; float k=sin(w.x*0.9+TIME*1.1)*0.5+sin(w.z*1.3-TIME*0.8+w.x*0.4)*0.5; VERTEX.y+=k*0.018; }
float hgt(vec2 p){ return texture(noise_tex,p*0.21+vec2(TIME*0.021,TIME*0.013)).r*0.62+texture(noise_tex,p*0.57-vec2(TIME*0.034,-TIME*0.019)).g*0.38; }
void fragment(){
	vec2 p=w.xz; float e=0.05; float h=hgt(p); vec3 N=normalize(vec3((h-hgt(p+vec2(e,0.0)))*0.85,0.16,(h-hgt(p+vec2(0.0,e)))*0.85));
	vec3 V=normalize(CAMERA_POSITION_WORLD-w); if(V.y<0.0) N=-N; float nv=max(dot(N,V),0.0); float fr=0.03+0.97*pow(1.0-nv,5.0); float dk=1.0-0.97*dark(w);
	float oil=smoothstep(0.50,0.66,texture(noise_tex,p*0.045+vec2(0.3,TIME*0.002)).r); vec3 film=0.5+0.5*cos(6.2831*(h*2.4+nv*1.6)+vec3(0.0,2.1,4.2));
	vec3 r=env_spec(reflect(-V,N),w,0.06)*dk; vec3 c=deep*(1.0+irr_sh(vec3(0.0,1.0,0.0))*3.0*dk)+r*(fr*1.15+oil*0.05*film);
	if(zap>0.0){ float t=TIME*3.1; float n1=texture(noise_tex,p*0.16+vec2(floor(t*7.0)*0.137,floor(t*5.0)*0.291)).r; float ln=smoothstep(0.030,0.0,abs(n1-0.5)); float n2=texture(noise_tex,p*0.05+vec2(t*0.05,0.0)).g; c+=vec3(0.45,0.80,1.0)*ln*smoothstep(0.42,0.60,n2)*zap*2.6; c+=vec3(0.06,0.14,0.22)*zap*(0.35+0.65*h); }
	vec4 f=haze(w,CAMERA_POSITION_WORLD); ALBEDO=mix(c,f.rgb,f.a); ALPHA=clamp(a0+fr*0.3+oil*0.08,0.0,1.0);
}
