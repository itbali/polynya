shader_type spatial;
render_mode unshaded, cull_front, blend_mix, depth_draw_never, shadows_disabled;
// Океан, повисший над Посёлком: виден только в стороне берега, снизу подсвечен огнями домов.
#include "res://shaders/common.gdshaderinc"
varying vec3 dir;
void vertex(){ dir=normalize(VERTEX); }
float wave(vec2 p,float t){ return texture(noise_tex,p*0.045+vec2(t*0.010,t*0.006)).r*0.60+texture(noise_tex,p*0.13-vec2(t*0.017,-t*0.012)).g*0.28+texture(noise_tex,p*0.41+vec2(-t*0.03,t*0.026)).b*0.12; }
void fragment(){
	vec3 d=normalize(dir); float a=0.0; vec3 c=vec3(0.0);
	if(d.y>0.02){
		vec2 p=d.xz/d.y; vec2 q=p*4.0; float w=wave(q,TIME); float net=pow(clamp(1.0-abs(w-0.5)*9.0,0.0,1.0),2.5);
		float az=atan(d.x,-d.z); float side=smoothstep(1.25,0.25,abs(az)); float el=degrees(asin(d.y)); float edge=smoothstep(3.0,9.0,el+(w-0.5)*14.0);
		vec3 deep=vec3(0.010,0.030,0.045)+vec3(0.05,0.16,0.20)*net*0.55; vec3 warm=vec3(0.95,0.52,0.20)*exp(-el*0.085)*(0.12+0.55*net)*side;
		c=deep*(0.5+0.8*w)+warm; a=side*edge*(1.0-smoothstep(40.0,75.0,el));
	}
	ALBEDO=c; ALPHA=a;
}
