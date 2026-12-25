shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D dtex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float n0=0.4; uniform float n1=3.5; // вблизи ореол гаснет
varying vec4 cc; varying float vz;
void vertex(){
	float s=length(MODEL_MATRIX[0].xyz); vec4 c=VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.0); float d=length(c.xyz); cc=COLOR; cc.a=smoothstep(n0,n1,d);
	c.xy+=VERTEX.xy*s; POSITION=PROJECTION_MATRIX*c; vz=-c.z;
}
void fragment(){
	vec2 p=UV*2.0-1.0; float r=length(p); float g=pow(max(0.0,1.0-r),2.6)+0.5*exp(-r*r*30.0)*max(0.0,1.0-r);
	float z=texture(dtex,SCREEN_UV).r; vec4 q=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.0-1.0,z*2.0-1.0,1.0); float sz=-q.z/q.w; float soft=clamp((sz-vz+0.35)/0.7,0.0,1.0);
	ALBEDO=cc.rgb*g*cc.a*soft;
}
