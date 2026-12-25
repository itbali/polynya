shader_type spatial;
render_mode ambient_light_disabled, blend_mix, depth_draw_never, cull_disabled, specular_schlick_ggx;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/lamp.gdshaderinc"
uniform vec3 col = vec3(0.7,0.85,0.9);
uniform float a = 0.10;
uniform float dirt = 0.25;
uniform vec3 glow = vec3(0.0);
uniform float liquid = 0.0;
uniform float milk = 0.0; // мутная плёнка: рассеивает свет комнаты с обеих сторон
varying vec3 wpos; varying vec3 wn;
void vertex(){ wpos=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
	v_dk=0.0; v_tp=(INV_VIEW_MATRIX*vec4(VERTEX,1.0)).xyz;
	vec3 V=normalize(CAMERA_POSITION_WORLD-wpos); vec3 n=FRONT_FACING?wn:-wn; float nv=max(dot(n,V),0.01); float f=0.04+0.96*pow(1.0-nv,5.0);
	float d=texture(noise_tex,wpos.xy*0.23+wpos.zz*0.19).r*texture(noise_tex,vec2(wpos.x+wpos.z,wpos.y)*0.9).g;
	vec3 s=env_spec(reflect(-V,n),wpos,0.08);
	float bub=0.0; if(liquid>0.0){ vec2 q=vec2(UV.x*7.0,UV.y*5.0-TIME*0.35); vec2 c=fract(q)-0.5; float h=texture(noise_tex,floor(q)*0.131).b; bub=smoothstep(0.10*h,0.04*h,length(c*vec2(1.0,1.4)-vec2(sin(TIME+h*20.0)*0.2,0.0)))*step(0.55,h); }
	ALBEDO=col*0.4; ROUGHNESS=0.08; SPECULAR=0.5;
	EMISSION=(s*f*2.0+col*d*dirt*0.25)*flick+glow*(0.55+0.45*(1.0-nv)+bub*0.8);
	if(milk>0.0){ vec3 il=(irr_sh(n)*0.45+irr_sh(-n)*0.55); float st=0.55+0.45*texture(noise_tex,vec2((wpos.x+wpos.z)*0.31,wpos.y*0.05)).g; EMISSION+=il*col*milk*st*(1.0+0.6*pow(1.0-nv,2.0)); }
	ALPHA=clamp(a+f*0.6+d*dirt+bub*0.3,0.0,0.97);
}
