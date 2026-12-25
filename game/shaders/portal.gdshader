shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float power = 0.0;
uniform float gain = 1.0; uniform float core_k = 1.7;
uniform float eye = 0.0; // тень того, кто идёт с той стороны
uniform vec3 col_a = vec3(0.05,0.45,1.0);
uniform vec3 col_b = vec3(0.4,1.0,0.75);
void vertex(){ vec2 p=UV*2.0-1.0; float r=length(p); VERTEX.z+=(sin(r*14.0-TIME*3.0)*0.12+sin(p.x*7.0+TIME*2.0)*0.07)*power*(1.0-r*r); }
void fragment(){
	vec2 p=UV*2.0-1.0; float r=length(p), a=atan(p.y,p.x);
	float tw=a+2.6/(r+0.25)+TIME*0.7; vec2 q=vec2(cos(tw),sin(tw))*r;
	float n=texture(noise_tex,q*0.32+vec2(TIME*0.02,-TIME*0.03)).r, n2=texture(noise_tex,q*0.8-vec2(TIME*0.05,0.0)).g, n3=texture(noise_tex,vec2(a*0.95493*0.5,r*0.6-TIME*0.25)).b;
	float f=pow(clamp(n*0.9+n2*0.6,0.0,1.6),2.2); vec3 c=mix(col_a*0.15,col_a,f)+col_b*pow(n3,4.0)*1.6; 
	float core=exp(-r*r*7.0); c+=vec3(0.75,0.95,1.0)*core*core_k; float rim=smoothstep(0.80,0.98,r); c+=col_b*rim*(1.2+2.0*n3);
	float dk=eye*smoothstep(0.93,0.50,r+n2*0.10-n*0.06); c=mix(c,col_a*(0.05+0.30*f*f)+vec3(0.10,0.03,0.20)*n3*n3,dk);
	float edge=smoothstep(1.0,0.95,r+n2*0.05); float open=smoothstep(power*1.15,power*1.15-0.2,r);
	ALBEDO=c*(0.6+power*1.1)*gain; ALPHA=edge*open*clamp(0.55+f+core+rim+dk,0.0,1.0);
}
