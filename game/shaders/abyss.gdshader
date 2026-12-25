shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled;
// Небо той стороны: поверхность воды снизу. Окно Снелла со светилом, рябь, дальние горы в дымке.
#include "res://shaders/common.gdshaderinc"
uniform vec3 sun = vec3(-0.45,0.84,-0.30);
uniform float fall = 0.0; // 0 — покой, 1 — вода обрушивается
varying vec3 dir;
void vertex(){ dir=normalize(VERTEX); }
float wave(vec2 p,float t){ return texture(noise_tex,p*0.045+vec2(t*0.010,t*0.006)).r*0.60+texture(noise_tex,p*0.13-vec2(t*0.017,-t*0.012)).g*0.28+texture(noise_tex,p*0.41+vec2(-t*0.03,t*0.026)).b*0.12; }
void fragment(){
	vec3 d=normalize(dir); vec3 hz=haze(CAMERA_POSITION_WORLD+d*900.0,CAMERA_POSITION_WORLD).rgb; vec3 c=hz;
	if(d.y>0.015){
		vec2 p=d.xz/d.y; float t=TIME*(1.0+fall*3.0); vec2 q=p*7.0; float e=0.42; float w0=wave(q,t); vec2 gr=vec2(wave(q+vec2(e,0.0),t)-wave(q-vec2(e,0.0),t),wave(q+vec2(0.0,e),t)-wave(q-vec2(0.0,e),t))/(2.0*e)*(1.15+fall*1.6);
		vec2 pp=p+gr*1.15; vec3 n=normalize(vec3(pp.x,1.0,pp.y)); float zen=acos(n.y); float win=smoothstep(1.02,0.74,zen);
		float s=max(dot(n,normalize(sun)),0.0); float net=pow(clamp(1.0-abs(w0-0.5)*9.0,0.0,1.0),2.5);
		vec3 deep=vec3(0.030,0.022,0.068)+vec3(0.10,0.07,0.17)*net*0.35;
		vec3 lit=vec3(0.115,0.085,0.215)+vec3(0.62,0.44,0.34)*pow(s,5.0)+vec3(1.5,1.10,0.70)*pow(s,26.0)+vec3(9.0,6.6,4.0)*pow(s,240.0); lit*=0.72+0.55*w0+1.5*net*pow(s,6.0);
		c=mix(deep,lit,win); float L=52.0*(1.0-fall*0.55)/max(d.y,0.02); c=mix(hz,c,exp(-L*0.0062));
	}
	float az=atan(d.x,-d.z), el=degrees(asin(clamp(d.y,-1.0,1.0))); // подводные хребты: три слоя, дальние бледнее
	for(int i=2;i>=0;i--){ float k=float(i); float r=(texture(noise_tex,vec2(az*(0.10+0.05*k)+k*0.37,0.13+k*0.21)).r*0.75+texture(noise_tex,vec2(az*(0.55+k*0.2),0.4+k*0.1)).g*0.25); float h=1.5+k*3.6+(r-0.32)*(26.0+k*9.0); float m=smoothstep(0.35,-0.35,el-h); c=mix(c,mix(hz*vec3(0.42,0.38,0.52),hz,0.42+0.22*k),m); }
	ALBEDO=c;
}
