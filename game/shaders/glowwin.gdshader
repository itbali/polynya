shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// дальние дома: тёмные коробки с горящими окнами; дымка съедает низ
uniform vec3 haze_c = vec3(0.05,0.085,0.13); uniform float haze_k = 0.45; uniform float on = 0.42;
varying vec3 w; varying vec3 n; varying float seed;
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void vertex(){ w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; n=normalize(mat3(MODEL_MATRIX)*NORMAL); seed=floor(MODEL_MATRIX[3].x*0.37+MODEL_MATRIX[3].z*0.61); }
void fragment(){
	vec3 c=vec3(0.010,0.014,0.022)*(0.6+0.5*max(n.y,0.0));
	if(abs(n.y)<0.5){ vec2 u=vec2(abs(n.x)>0.5?w.z:w.x,w.y)/vec2(1.9,2.9); vec2 id=floor(u), f=fract(u); float k=h2(id+seed); float lit=step(1.0-on,k); float m=smoothstep(0.24,0.28,f.x)*smoothstep(0.76,0.72,f.x)*smoothstep(0.28,0.32,f.y)*smoothstep(0.78,0.74,f.y); c+=mix(vec3(1.0,0.62,0.26),vec3(0.62,0.80,1.0),step(0.86,h2(id+seed+3.0)))*m*lit*(0.5+0.8*h2(id+9.0)); }
	ALBEDO=mix(c,haze_c,haze_k);
}
