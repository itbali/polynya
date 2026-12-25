shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled;
// Небо пятой главы: купол вращается вместе с уровнем, поэтому после переворота горы свисают сверху
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D line_tex : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
#include "res://shaders/gap5.gdshaderinc"
varying vec3 dir;
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void vertex(){ dir=normalize(VERTEX); }
void fragment(){
	vec3 d=normalize(dir); float el=degrees(asin(clamp(d.y,-1.0,1.0))); vec3 g=gap5(d,noise_tex,TIME);
	vec3 c=mix(g*1.15,vec3(0.010,0.050,0.066),smoothstep(3.0,14.0,el)); // выше начинается вода
	vec2 u=vec2(atan(d.x,-d.z)*90.0,el*1.6); vec2 id=floor(u); float s=h2(id); if(s>0.972&&el>0.0){ vec2 f=fract(u)-0.5; c+=vec3(0.7,0.95,1.0)*smoothstep(0.17,0.0,length(f))*(0.35+0.35*sin(TIME*1.7+s*700.0))*smoothstep(9.0,4.0,el); }
	float az=atan(d.x,-d.z)/radians(130.0)+0.223; float f=fract(az*0.5)*2.0; float u2=f>1.0?2.0-f:f; float v2=0.925-(el+1.6)/8.6*0.888; // хребет вдвое ниже, чем на озере: вершины почти касаются воды
	if(v2>0.0&&v2<1.0){
		vec4 m=textureGrad(line_tex,vec2(clamp(u2,0.002,0.998),clamp(v2,0.0,0.995)),dFdx(d.xz)*0.5,vec2(dFdx(v2),dFdy(v2)));
		vec3 mc=pow(m.rgb,vec3(1.3))*vec3(0.20,0.34,0.40)+m.rgb*g*0.55; float mist=smoothstep(2.2,-1.4,el+1.2*(texture(noise_tex,vec2(az*3.0+TIME*0.0012,el*0.09)).r-0.5)); mc=mix(mc,g*0.55,0.22+0.75*mist); c=mix(c,mc,m.a);
	}
	vec3 lo=mix(g*0.50,vec3(0.020,0.040,0.062),smoothstep(-1.0,-13.0,el)); c=mix(c,lo,smoothstep(0.2,-1.3,el)); // дальняя тундра
	ALBEDO=c;
}
