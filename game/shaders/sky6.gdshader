shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled;
// Пустота шестой главы: ни верха, ни низа. Туманность из жил той стороны стекается к кольцу, дальние глыбы — силуэты
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap; uniform float dawn = 0.0; // 1 — обычная ночь дома, для финалов
varying vec3 dir;
float h3(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
float tn(vec3 d,float s,vec2 o){ vec3 w=pow(abs(d),vec3(4.0)); w/=w.x+w.y+w.z; return texture(noise_tex,d.yz*s+o).r*w.x+texture(noise_tex,d.xz*s+o+0.37).r*w.y+texture(noise_tex,d.xy*s-o+0.71).r*w.z; }
void vertex(){ dir=normalize(VERTEX); }
void fragment(){
	vec3 d=normalize(dir); vec3 g=normalize(vec3(0.0,-0.02,-1.0)); float k=dot(d,g); float a=acos(clamp(k,-1.0,1.0));
	vec3 u=normalize(cross(g,vec3(0.0,1.0,0.0))), v=cross(u,g); float az=atan(dot(d,v),dot(d,u)); // закрутка вокруг кольца
	float tw=az+0.9/(a+0.35)-TIME*0.012; vec3 q=normalize(g*cos(a)+(u*cos(tw)+v*sin(tw))*sin(a));
	float n=tn(q,0.42,vec2(TIME*0.0016,0.0)), n2=tn(q,1.15,vec2(0.0,TIME*0.0022)), n3=tn(q,3.1,vec2(0.3));
	float cl=smoothstep(0.36,0.72,n*0.65+n2*0.40); float fil=pow(1.0-clamp(abs(n2-0.5)*7.0,0.0,1.0),3.0)*smoothstep(0.34,0.62,n);
	vec3 base=mix(vec3(0.018,0.052,0.078),vec3(0.030,0.092,0.125),0.5+0.5*d.y*0.0+0.5*cl); vec3 c=base*(0.62+0.5*n3);
	c+=vec3(0.02,0.15,0.20)*cl*(0.35+0.75*n3); c+=vec3(0.10,0.42,0.52)*fil*0.42*(0.4+n3); c+=vec3(0.16,0.10,0.34)*pow(max(0.0,tn(q,0.8,vec2(0.5))-0.42)*3.0,2.0)*0.55;
	c+=vec3(0.20,0.62,0.85)*exp(-a*a*26.0)*0.55+vec3(0.10,0.30,0.45)*exp(-a*a*3.2)*0.34; // кольцо светит издалека
	vec3 p=d*95.0; vec3 id=floor(p); float s=h3(id); if(s>0.9955){ vec3 f=fract(p)-0.5; c+=vec3(0.6,0.9,1.0)*smoothstep(0.16,0.0,length(f))*(0.4+0.5*sin(TIME*1.3+s*900.0)); }
	// дальние острова: тёмные пятна с холодной кромкой по обе стороны плоскости
	float el=d.y; float is=tn(vec3(d.x,el*2.6,d.z),2.1,vec2(0.13,0.4)); float m=smoothstep(0.615,0.64,is)*smoothstep(0.02,0.10,abs(el))*smoothstep(0.75,0.45,abs(el)); c=mix(c,vec3(0.012,0.034,0.050)+vec3(0.05,0.16,0.20)*smoothstep(0.66,0.62,is),m*0.85);
	if(dawn>0.0){ // полярная ночь: звёзды и сияние; купол лежит вверх ногами вместе с миром
		vec3 e=vec3(d.x,-d.y,d.z); float h=e.y; vec3 nt=mix(vec3(0.050,0.105,0.150),vec3(0.008,0.020,0.045),smoothstep(-0.02,0.55,h)); vec2 p2=e.xz/max(h+0.22,0.08); float w=texture(noise_tex,p2*0.035+vec2(TIME*0.004,0.0)).r; float bd=p2.x*0.55+p2.y*0.25+(w-0.5)*3.6; float cur=exp(-pow(abs(fract(bd*0.32)-0.5)*4.6,2.0))*texture(noise_tex,vec2(bd*0.9,p2.y*0.05+TIME*0.01)).g; nt+=(vec3(0.06,0.62,0.40)*cur+vec3(0.22,0.10,0.45)*cur*cur)*smoothstep(0.03,0.30,h)*0.75;
		vec3 q3=d*120.0; float s3=h3(floor(q3)); if(s3>0.994&&h>0.0){ vec3 f3=fract(q3)-0.5; nt+=vec3(0.85,0.93,1.0)*smoothstep(0.17,0.0,length(f3))*smoothstep(0.0,0.2,h)*(0.5+0.5*fract(s3*917.0)); }
		c=mix(c,nt,dawn);
	}
	ALBEDO=c;
}
