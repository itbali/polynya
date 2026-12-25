shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
uniform vec3 col = vec3(1.0); uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment(){
	float e=pow(abs(dot(normalize(NORMAL),normalize(VIEW))),2.0); float n=texture(noise_tex,wp.xz*0.15+vec2(TIME*0.01,wp.y*0.1-TIME*0.015)).r;
	float d=length(CAMERA_POSITION_WORLD-wp); ALBEDO=col*e*pow(1.0-UV.y,1.6)*(0.55+0.7*n)*smoothstep(0.3,2.5,d);
}
