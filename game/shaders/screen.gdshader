shader_type spatial;
render_mode unshaded, cull_back;
// экраны пультов: процедурная графика
uniform int kind = 0; uniform float power = 1.0; uniform float seed = 0.0; uniform vec3 col = vec3(0.25,1.0,0.65);
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void fragment(){
	vec2 u=vec2(UV.x,1.0-UV.y); float t=TIME; vec3 c=vec3(0.0); float g=0.0;
	vec2 e=smoothstep(vec2(0.0),vec2(0.03,0.04),u)*smoothstep(vec2(0.0),vec2(0.03,0.04),1.0-u); float edge=e.x*e.y;
	if(kind==0){ float y=0.5+0.22*sin(u.x*18.0-t*4.0)*sin(u.x*3.0+t)+0.05*sin(u.x*70.0+t*9.0); g=smoothstep(0.02,0.0,abs(u.y-y))+0.18*(step(0.97,fract(u.x*8.0))+step(0.97,fract(u.y*6.0))); }
	else if(kind==1){ vec2 q=floor(u*vec2(34.0,15.0)); float row=q.y+floor(t*3.0); g=step(0.45,h(vec2(q.x,row)))*step(q.x,4.0+26.0*h(vec2(row,3.0)))*step(0.25,fract(u.y*15.0))*step(0.2,fract(u.x*34.0)); }
	else if(kind==2){ vec2 q=u*2.0-1.0; q.x*=1.5; float r=length(q), a=atan(q.y,q.x); g=smoothstep(0.02,0.0,abs(fract(r*3.0)-0.5)-0.46)*0.4; float sw=fract((a+t*1.5)/6.2831); g+=pow(sw,6.0)*step(r,1.0)*0.8; g+=smoothstep(0.06,0.0,length(q-vec2(0.4,0.3)))*pow(sin(t*3.0)*0.5+0.5,2.0)*2.0; g*=step(r,1.02); }
	else if(kind==3){ float i=floor(u.x*12.0); float hh=0.2+0.65*abs(sin(i*1.7+t*(0.6+0.2*h(vec2(i,1.0))))); g=step(u.y,hh)*step(0.15,fract(u.x*12.0))*step(0.25,fract(u.y*18.0)); }
	else if(kind==4){ float b=step(0.5,fract(t*0.9)); vec2 q=abs(u-0.5); g=(step(q.x,0.38)*step(q.y,0.3)-step(q.x,0.35)*step(q.y,0.26))*b+b*step(abs(u.x-0.5),0.02+0.02*step(u.y,0.6))*step(abs(u.y-0.55),0.13)+b*step(length((u-vec2(0.5,0.33))*vec2(1.4,1.0)),0.035); }
	else { float y=0.5+0.3*exp(-pow((fract(u.x*2.0-t*0.5)-0.5)*14.0,2.0))*sin(u.x*90.0); g=smoothstep(0.03,0.0,abs(u.y-y)); }
	vec3 k=kind==4?vec3(1.0,0.12,0.06):(kind==3?vec3(1.0,0.65,0.2):(kind==0?vec3(0.3,0.8,1.0):col));
	c=k*g*2.2+k*0.06; c*=0.75+0.25*sin(u.y*420.0+t*20.0); c*=edge*(0.92+0.08*h(vec2(t,seed)));
	ALBEDO=c*power+vec3(0.004);
}
