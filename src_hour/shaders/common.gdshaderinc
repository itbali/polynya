uniform sampler2D pano : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform vec3 pano_c = vec3(0.0);
uniform vec3 pano_mn = vec3(-10.0);
uniform vec3 pano_mx = vec3(10.0);
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float lm_scale = 1.0;
uniform float flick = 1.0;
uniform float pano_scale = 1.0;
vec3 decode_vc(vec3 c){ return pow(c,vec3(2.2))*8.0; }
vec2 eq_uv(vec3 d){ return vec2(0.5+atan(d.x,-d.z)*0.15915494,acos(clamp(d.y,-1.0,1.0))*0.31830989); }
vec3 box_proj(vec3 d,vec3 p){
	vec3 a=(pano_mx-p)/d, b=(pano_mn-p)/d; vec3 f=max(a,b); float t=max(min(min(f.x,f.y),f.z),0.0); return normalize(p+d*t-pano_c);
}
vec3 env_lod(vec3 d,vec3 p,float lod){ return textureLod(pano,eq_uv(d),lod).rgb*pano_scale; }
vec3 env_spec(vec3 r,vec3 p,float rough){ vec3 d=box_proj(r+vec3(1e-4),clamp(p,pano_mn+0.05,pano_mx-0.05)); return textureLod(pano,eq_uv(d),rough*(2.0-rough*0.7)*4.6).rgb*pano_scale; }
vec3 env_brdf(vec3 f0,float rough,float nv){
	const vec4 c0=vec4(-1.0,-0.0275,-0.572,0.022); const vec4 c1=vec4(1.0,0.0425,1.04,-0.04);
	vec4 r=rough*c0+c1; float a=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 ab=vec2(-1.04,1.04)*a+r.zw; return f0*ab.x+ab.y;
}
