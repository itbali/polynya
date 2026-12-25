shader_type spatial;
render_mode ambient_light_disabled, blend_mix, depth_draw_never, cull_back, specular_schlick_ggx;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/lamp.gdshaderinc"
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float rough = 0.7;
uniform float gloss = 0.0;
uniform float fade = 1.0;
varying vec3 wpos; varying vec3 wn;
void vertex(){ wpos=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
	v_tp=(INV_VIEW_MATRIX*vec4(VERTEX,1.0)).xyz;
	vec4 t=texture(albedo_tex,UV); vec3 V=normalize(CAMERA_POSITION_WORLD-wpos); float dk=dark(wpos+(INV_VIEW_MATRIX*vec4(NORMAL,0.0)).xyz*0.15); v_dk=dk; vec3 raw=raw_vc(COLOR.rgb); vec3 l=mix(lift(raw),raw*0.55,dk);
	ALBEDO=t.rgb; ROUGHNESS=rough; ALPHA=t.a*fade; SPECULAR=0.5;
	EMISSION=l*t.rgb*flick+gloss*(1.0-dk)*env_spec(reflect(-V,wn),wpos,rough)*env_brdf(vec3(0.04),rough,max(dot(wn,V),0.01));
	vec4 hz=haze_dk(wpos,CAMERA_POSITION_WORLD,dk); EMISSION=mix(EMISSION,hz.rgb,hz.a);
}
