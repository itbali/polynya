shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// кристалл замка: тёмная глубина с жилами внутри, светлые рёбра и отсвет зала на гранях; emit разгорается по мере зарядки
#include "res://shaders/common.gdshaderinc"
uniform vec3 emit = vec3(0.04,0.2,0.33); uniform vec3 rim = vec3(0.2,0.6,0.9);
varying vec3 op; varying vec3 on; varying vec3 wv; varying vec3 wn;
void vertex(){ op=VERTEX; on=NORMAL; wv=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
float vein(vec3 p){ float a=texture(noise_tex,p.xy*0.55+p.z*0.31).r, b=texture(noise_tex,p.zy*0.9-p.x*0.4+0.37).g; return smoothstep(0.10,0.0,abs(a-0.5))*0.75+smoothstep(0.55,0.95,b)*0.55; }
void fragment(){
	vec3 V=normalize(CAMERA_POSITION_WORLD-wv); vec3 N=normalize(wn); float nv=clamp(dot(N,V),0.0,1.0);
	// луч уходит внутрь: три слоя на разной глубине дают параллакс
	vec3 D=refract(-V,N,0.66); vec3 lv=normalize((inverse(MODEL_MATRIX)*vec4(D,0.0)).xyz); float s=0.0; float w=1.0; for(int i=1;i<=3;i++){ s+=vein(op+lv*float(i)*0.11)*w; w*=0.62; }
	float fr=pow(1.0-nv,3.0); vec3 R=reflect(-V,N); float sky=smoothstep(-0.2,0.9,R.y)*0.55+0.45*pow(max(0.0,dot(R,normalize(vec3(0.35,0.75,0.45)))),24.0)*4.0;
	float fac=0.55+0.45*fract(sin(dot(floor(on*7.3+0.5),vec3(12.9,78.2,37.7)))*43758.5); // у каждой грани свой тон
	float e=max(emit.r,max(emit.g,emit.b)); vec3 c=emit/max(e,0.001);
	vec3 col=vec3(0.010,0.034,0.055)*fac+c*(e*0.10+0.035)*fac+c*s*(0.09+e*0.42)+rim*fr*(0.35+0.25*e)+vec3(0.42,0.62,0.78)*sky*(0.045+fr*0.55);
	ALBEDO=col+vec3(0.75,0.92,1.0)*max(0.0,e-1.6)*0.16*(0.35+s);
}
