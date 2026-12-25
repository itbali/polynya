shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float amt = 1.0; uniform float hit = 0.0; uniform vec3 col = vec3(0.15,0.6,1.0);
varying vec3 op;
void vertex(){ op=VERTEX; }
void fragment(){
	float f=pow(1.0-abs(dot(normalize(NORMAL),normalize(VIEW))),2.5); vec2 u=UV*vec2(22.0,13.0); u.x+=mod(floor(u.y),2.0)*0.5; vec2 g=abs(fract(u)-0.5); float hex=smoothstep(0.40,0.5,max(g.x,g.y));
	float n=texture(noise_tex,UV*2.0+TIME*0.06).r; ALBEDO=col*(f*1.15+hex*(0.16+0.30*f)*(n+hit*1.6)+hit*(0.25+0.35*f)+0.012)*amt*step(1.0-amt,n+amt*0.7);
}
