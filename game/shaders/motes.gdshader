shader_type spatial;
// пылинки вокруг камеры: видны только там, где их достаёт фонарик
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
global uniform vec3 fl_pos; global uniform vec3 fl_dir; global uniform vec4 fl_c;
varying float a;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
void vertex(){
	float i=float(INSTANCE_ID); vec3 r=vec3(h(i+0.17),h(i+7.31),h(i+3.77)); float B=9.0; vec3 dr=vec3(sin(TIME*0.21+i),-0.35+0.6*sin(TIME*0.13+i*1.7),cos(TIME*0.17+i*2.3))*0.16+TIME*vec3(0.03,-0.02,0.02)*(0.5+r.x);
	vec3 c=CAMERA_POSITION_WORLD+(-CAMERA_DIRECTION_WORLD)*0.0; vec3 w=(fract(r+(dr-c)/B)-0.5)*B+c; vec3 v=w-c; float d=length(v); v/=max(d,0.01);
	float ct=dot(v,fl_dir); float k=clamp((ct-fl_c.a)/(1.0-fl_c.a),0.0,1.0); a=k*k*smoothstep(0.35,1.0,d)*smoothstep(B*0.5,B*0.3,d)/(0.5+d*0.55)*step(0.001,fl_c.r)*(0.4+0.6*h(i+1.9))*(0.65+0.35*sin(TIME*(0.8+r.y)+i));
	float s=(0.0035+0.0065*h(i+5.1))*(1.0+d*0.18); if(a<0.003) s=0.0;
	POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(w,1.0)+vec4(VERTEX.xy*s,0.0,0.0));
}
void fragment(){ float r=length(UV-0.5)*2.0; ALBEDO=vec3(1.0,0.96,0.88)*a*1.4*smoothstep(1.0,0.0,r); }
