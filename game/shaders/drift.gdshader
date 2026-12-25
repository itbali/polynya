shader_type spatial;
// позёмка: струи сухого снега над настом
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
uniform float k = 0.3; uniform float sp = 1.0; uniform vec3 col = vec3(0.30,0.40,0.52);
varying vec3 w; varying float a0;
void vertex(){ w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; a0=COLOR.a; }
void fragment(){
	vec2 p=vec2(w.x*0.94-w.z*0.34, w.x*0.34+w.z*0.94); float t=TIME*sp;
	float n=texture(noise_tex,vec2(p.x*0.020-t*0.16,p.y*0.11)).r*0.6+texture(noise_tex,vec2(p.x*0.061-t*0.37,p.y*0.33+t*0.01)).g*0.4;
	float big=smoothstep(0.35,0.65,texture(noise_tex,vec2(p.x*0.007-t*0.03,p.y*0.012)).b);
	float dist=length(CAMERA_POSITION_WORLD-w); float a=smoothstep(0.50,0.74,n)*big*k*smoothstep(1.0,5.0,dist)*smoothstep(95.0,40.0,dist)*(1.0-smoothstep(0.0,0.12,dark(w)));
	ALBEDO=col; ALPHA=a;
}
