shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// столб света в мутной воде (или луч замка): края мягкие, внутри плывут полосы
uniform vec3 col = vec3(1.0); uniform float soft = 2.2; uniform float flow = 0.02; uniform vec2 ends = vec2(0.25,0.30); uniform vec2 gnd = vec2(-100.0,-99.0); uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment(){
	float e=pow(abs(dot(normalize(NORMAL),normalize(VIEW))),soft); float n=texture(noise_tex,vec2(UV.x*0.9+TIME*flow*0.35,UV.y*0.10+TIME*flow)).r, n2=texture(noise_tex,wp.xz*0.09+vec2(TIME*0.012)).g;
	float d=length(CAMERA_POSITION_WORLD-wp); float v=smoothstep(0.0,ends.x,UV.y)*smoothstep(1.0,1.0-ends.y,UV.y); ALBEDO=col*e*v*(0.25+1.25*n)*(0.5+n2)*smoothstep(1.0,7.0,d)*smoothstep(gnd.x,gnd.y,wp.y);
}
