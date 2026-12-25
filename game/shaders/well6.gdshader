shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// колодец света: столб между двумя сторонами, полосы бегут к середине, где верх меняется с низом
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap; uniform float amt = 0.0;
varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment(){
	float e=pow(abs(dot(normalize(NORMAL),normalize(VIEW))),1.6); float y=UV.y*2.0-1.0; float s=sign(y); float q=abs(y);
	float n=texture(noise_tex,vec2(UV.x*3.0+0.2*sin(q*6.0),q*1.3+TIME*0.45)).r, n2=texture(noise_tex,vec2(UV.x*7.0,q*0.5+TIME*0.8)).g;
	float st=pow(n,3.0)*2.2+pow(n2,5.0)*2.6; float ends=0.35+1.5*pow(q,7.0); float mid=0.6*exp(-q*q*30.0);
	float d=length(CAMERA_POSITION_WORLD-wp); vec3 c=mix(vec3(0.10,0.55,0.75),vec3(0.55,0.9,1.0),clamp(st*0.4,0.0,1.0));
	ALBEDO=c*(0.10+st*0.34+mid)*ends*(0.25+e)*amt*smoothstep(0.2,2.2,d);
}
