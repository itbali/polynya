shader_type spatial;
render_mode ambient_light_disabled, cull_back, diffuse_burley, specular_schlick_ggx;
// Подвижные объекты: рассеянный свет и отражения из панорамы текущей зоны + настоящие источники.
#include "res://shaders/common.gdshaderinc"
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
varying vec3 wpos; varying vec3 opos;
void vertex(){ wpos=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; opos=VERTEX; }
void fragment(){
	vec3 alb=vec3(1.0); vec3 arm=vec3(1.0,rough_mul,metal_add); vec3 N=NORMAL;
	if(has_tex){
		alb=texture(albedo_tex,UV).rgb; alb=mix(vec3(dot(alb,vec3(0.3,0.59,0.11))),alb,sat);
		if(has_arm){ arm=texture(arm_tex,UV).rgb; arm.g=clamp(arm.g*rough_mul,0.05,1.0); }
		vec3 nm=texture(normal_tex,UV).rgb*2.0-1.0; nm.z=sqrt(max(0.0,1.0-dot(nm.xy,nm.xy)));
		N=normalize(TANGENT*nm.x+BINORMAL*nm.y+NORMAL*nm.z);
	}
	if(vcol) alb*=COLOR.rgb;
	alb*=tint; if(!FRONT_FACING) N=-N;
	vec3 WN=normalize((INV_VIEW_MATRIX*vec4(N,0.0)).xyz); vec3 V=normalize(CAMERA_POSITION_WORLD-wpos); float nv=max(dot(WN,V),0.001);
	vec3 irr=env_lod(WN,wpos,6.0)*0.6+env_lod(WN,wpos,8.0)*0.4; irr=max(irr,vec3(0.012,0.015,0.02));
	vec3 f0=mix(vec3(0.04),alb,arm.b); vec3 spec=env_spec(reflect(-V,WN),wpos,arm.g)*env_brdf(f0,arm.g,nv);
	float fr=pow(1.0-nv,3.0);
	ALBEDO=alb; ROUGHNESS=arm.g; METALLIC=arm.b; NORMAL=N; SPECULAR=0.5;
	EMISSION=(irr*alb*(1.0-arm.b)*arm.r+spec*arm.r)*amb*flick+texture(emit_tex,UV).rgb*emit_e+emit+rim*fr+irr*alb*sss*fr*2.0+vec3(1.0,0.25,0.1)*hit;
	if(dissolve>0.0){ float n=texture(noise_tex,opos.xy*0.6+opos.z*0.4).g; if(n<dissolve*1.1) discard; EMISSION+=vec3(0.2,0.8,1.0)*4.0*smoothstep(0.08,0.0,n-dissolve*1.1); }
}
