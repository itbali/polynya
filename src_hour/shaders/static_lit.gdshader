shader_type spatial;
render_mode ambient_light_disabled, cull_back, diffuse_burley, specular_schlick_ggx;
// Архитектура: запечённый лайтмап (UV2) или цвет вершин + отражения из панорамы зоны.
#include "res://shaders/common.gdshaderinc"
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
uniform float fill_amt = 0.22;
varying vec3 wpos; varying vec3 wnrm;
void vertex(){ wpos=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wnrm=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
	vec3 alb=vec3(1.0); vec3 arm=vec3(1.0,rough_mul,metal_add); vec3 N=NORMAL;
	if(has_tex){
		alb=texture(albedo_tex,UV).rgb; alb=mix(vec3(dot(alb,vec3(0.3,0.59,0.11))),alb,sat);
		arm=texture(arm_tex,UV).rgb; arm.g=clamp(arm.g*rough_mul,0.05,1.0);
		vec3 nm=texture(normal_tex,UV).rgb*2.0-1.0; nm.xy*=normal_scale; nm.z=sqrt(max(0.0,1.0-dot(nm.xy,nm.xy)));
		N=normalize(TANGENT*nm.x+BINORMAL*nm.y+NORMAL*nm.z);
	}
	vec3 WN=normalize((INV_VIEW_MATRIX*vec4(N,0.0)).xyz); vec3 GN=normalize(wnrm);
	// крупные разводы, чтобы плитка текстур не читалась
	float m1=texture(noise_tex,wpos.xz*0.043+wpos.y*0.061).r, m2=texture(noise_tex,vec2(wpos.x+wpos.z,wpos.y)*0.17).g;
	float mac=mix(1.0,0.55+0.9*m1*(0.6+0.8*m2),macro_amt); alb*=tint*mac; arm.g=clamp(arm.g+(m2-0.5)*0.25*macro_amt,0.06,1.0);
	float pud=0.0; if(wet>0.0&&GN.y>0.8){ pud=smoothstep(0.52,0.68,texture(noise_tex,wpos.xz*0.07).b)*wet; arm.g=mix(arm.g,0.06,pud); WN=normalize(mix(WN,GN,pud*0.9)); alb*=mix(1.0,0.55,pud); }
	vec3 base=use_lm?texture(lightmap,UV2).rgb*lm_scale:decode_vc(COLOR.rgb);
	vec3 V=normalize(CAMERA_POSITION_WORLD-wpos);
	// рельеф под запечённым светом: отношение освещённостей панорамы
	vec3 ig=env_lod(GN,wpos,6.0), im=env_lod(WN,wpos,6.0); float lg=dot(ig,vec3(0.333)), li=dot(im,vec3(0.333));
	float rel=clamp((li+0.02)/(lg+0.02),0.55,1.7); base*=mix(1.0,rel,0.8); base+=im*fill_amt;
	float metal=arm.b; vec3 f0=mix(vec3(0.04),alb,metal);
	vec3 R=reflect(-V,WN); float nv=max(dot(WN,V),0.001);
	vec3 spec=env_spec(R,wpos,arm.g)*env_brdf(f0,arm.g,nv);
	float occ=clamp(dot(base,vec3(0.333))/(lg*0.9+0.03),0.12,1.4); spec*=occ*mix(1.0,arm.r,0.6);
	ALBEDO=alb; ROUGHNESS=arm.g; METALLIC=metal; NORMAL=N; SPECULAR=0.5; AO=1.0;
	EMISSION=(base*alb*(1.0-metal)*mix(1.0,arm.r,0.7)+spec)*flick+emit;
}
