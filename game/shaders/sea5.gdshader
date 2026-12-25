shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Океан над Посёлком: одна и та же поверхность — потолок для двора и вода под ногами на льдинах. Всё считается в осях главы
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/gap5.gdshaderinc"
uniform vec3 mid = vec3(1700.0,0.0,0.0);
uniform sampler2D floes : hint_default_white,filter_linear_mipmap,repeat_disable; // расстояние до льдины по воде: 0 — подо льдом, 1 — дальше 4 м
varying vec3 w;
float swell(vec2 p,float t){ return sin(p.x*0.11+t*0.52+sin(p.y*0.06)*1.4)*0.5+sin(p.y*0.17-t*0.63+p.x*0.05)*0.32+sin((p.x+p.y)*0.31+t*0.95)*0.12; }
void vertex(){ w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; vec3 q=fp(w); float r=length(q.xz-mid.xz); VERTEX.y-=swell(q.xz,TIME)*0.10*smoothstep(12.0,60.0,r)*4.0*(1.0-smoothstep(170.0,300.0,r)); w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
float hgt(vec2 p){ float t=TIME; return texture(noise_tex,p*0.026+vec2(t*0.0052,t*0.0031)).r*0.46+texture(noise_tex,p*0.083-vec2(t*0.0110,-t*0.0074)).g*0.32+texture(noise_tex,p*0.31+vec2(-t*0.026,t*0.021)).b*0.15+texture(noise_tex,p*0.93+vec2(t*0.06,t*0.045)).r*0.07; }
float whale(vec2 p,vec2 c,float a,float L){ vec2 d=p-c; float s=sin(a),k=cos(a); d=vec2(d.x*k+d.y*s,-d.x*s+d.y*k)/L; d.y+=sin(d.x*2.6+TIME*0.9)*0.045*smoothstep(0.3,-1.0,d.x); float b=0.20*sqrt(max(0.0,1.0-pow(abs(d.x)*1.05,2.4)))*mix(0.35,1.0,smoothstep(-1.0,0.35,d.x)); float tail=smoothstep(0.05,0.0,abs(d.x+0.98)-0.05*(1.0-abs(d.y)*2.2))*step(abs(d.y),0.30); float fin=smoothstep(0.04,0.0,abs(d.x-0.28+abs(d.y)*0.55)-0.06)*step(abs(d.y),0.40); return max(smoothstep(0.05,-0.03,abs(d.y)-b),max(tail,fin*0.8)); }
void fragment(){
	vec3 q=fp(w), cam=fp(CAMERA_POSITION_WORLD); vec2 p=q.xz; vec3 v=cam-q; float dist=length(v); v/=dist; float far=smoothstep(20.0,110.0,dist);
	float e=0.10+dist*0.004; float h=hgt(p); vec2 gr=vec2(h-hgt(p+vec2(e,0.0)),h-hgt(p+vec2(0.0,e)))/e; vec3 N=normalize(vec3(-gr.x*0.62*(1.0-0.6*far),-1.0,-gr.y*0.62*(1.0-0.6*far))); // нормаль смотрит на посёлок
	float nv=clamp(dot(N,v),0.0,1.0); float fr=0.02+0.98*pow(1.0-nv,5.0);
	float r=length(p-mid.xz); float wave=smoothstep(0.38,0.66,h);
	vec3 c=mix(vec3(0.0035,0.0190,0.0270),vec3(0.0140,0.0720,0.0820),wave); // толща
	float par=texture(noise_tex,(p+v.xz/max(-v.y,0.18)*3.0)*0.012-vec2(TIME*0.002,0.0)).r; c*=0.55+1.0*par; // глубина с параллаксом
	c+=vec3(0.135,0.066,0.022)*exp(-r*r/3400.0)*(0.25+0.9*wave); // снизу её греют огни домов
	vec2 pp=p+v.xz/max(-v.y,0.18)*1.4; float n1=texture(noise_tex,pp*0.018+vec2(TIME*0.0015,0.2)).r+0.35*texture(noise_tex,pp*0.061-vec2(TIME*0.004,0.0)).g; float ln=smoothstep(0.050,0.0,abs(fract(n1*3.0)-0.5)); float pl=texture(noise_tex,pp*0.0062+vec2(-TIME*0.006,TIME*0.004)).b; c+=vec3(0.040,0.420,0.360)*ln*smoothstep(0.50,0.72,pl)*0.50*(1.0-0.7*far); // светящиеся жилы
	float t=TIME*0.032; float wh=max(whale(p,mid.xz+vec2(cos(t)*66.0,sin(t)*48.0),t+1.5708+0.10,15.0),whale(p,mid.xz+vec2(cos(-t*0.7+2.0)*96.0,sin(-t*0.7+2.0)*82.0),-t*0.7+2.0-1.5708,22.0)); c*=1.0-0.72*wh;
	float fd4=texture(floes,(p+v.xz/max(-v.y,0.30)*0.35-mid.xz)/150.0+0.5).r*4.0; float shelf=exp(-fd4*1.15)*step(max(abs(p.x-mid.x),abs(p.y-mid.z)),74.0); c+=vec3(0.010,0.135,0.150)*shelf*(0.55+0.9*wave)*(1.0-0.6*far); // подводная часть льдин просвечивает
	vec3 rf=reflect(-v,N); rf.y=-abs(rf.y); vec3 rw=fd(rf); vec3 s=env_spec(rw,w,0.05); c=mix(c,s*0.9,fr*0.85); c+=s*0.05*smoothstep(0.62,0.80,h);
	c+=vec3(0.55,0.72,0.75)*smoothstep(0.735,0.80,h+0.06*texture(noise_tex,p*1.7).r)*0.20; // пена на гребнях
	float fe=texture(floes,(p-mid.xz)/150.0+0.5).r*4.0; float lap=0.16+0.12*sin(TIME*0.9+p.x*0.7+p.y*0.5)+0.35*(texture(noise_tex,p*0.21+TIME*0.01).r-0.5); c+=vec3(0.42,0.60,0.64)*smoothstep(lap+0.10,lap-0.06,fe)*(0.45+0.8*texture(noise_tex,p*0.9-TIME*0.02).g)*0.45*(1.0-far); // шуга и пена у кромки
	vec3 hz=gap5(-v,noise_tex,TIME); float f=1.0-exp(-pow(max(dist-24.0,0.0)/118.0,1.7)); c=mix(c,hz*0.72,clamp(f,0.0,1.0)*0.97);
	ALBEDO=c;
}
