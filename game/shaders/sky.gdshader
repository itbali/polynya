shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D line_tex : source_color, repeat_disable, filter_linear_mipmap_anisotropic;
uniform float noon = 0.0; // полдень полярной ночи: багровая полоса на юге
uniform float storm = 0.0;
varying vec3 dir;
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void vertex(){ dir=normalize(VERTEX); }
void fragment(){
	vec3 d=normalize(dir); float y=max(d.y,0.0); vec3 c=mix(vec3(0.030,0.075,0.12),vec3(0.006,0.014,0.040),smoothstep(0.0,0.55,y));
	float so=0.5+0.5*normalize(d.xz+vec2(0.0001)).y; // 1 — юг
	if(noon>0.0){
		vec3 n0=mix(vec3(0.052,0.105,0.225),vec3(0.012,0.032,0.100),smoothstep(0.0,0.60,y)); float w=pow(so,2.6);
		vec3 s0=mix(vec3(1.55,0.46,0.11),vec3(0.95,0.225,0.130),smoothstep(0.02,0.15,y)); s0=mix(s0,vec3(0.300,0.110,0.215),smoothstep(0.11,0.30,y)); s0=mix(s0,n0,smoothstep(0.24,0.66,y));
		float cl=texture(noise_tex,vec2(atan(d.x,d.z)*0.55,y*5.5)).r*0.6+texture(noise_tex,vec2(atan(d.x,d.z)*1.7,y*14.0+0.4)).g*0.4; s0*=1.0+0.55*smoothstep(0.42,0.66,cl)*smoothstep(0.42,0.08,y)-0.35*smoothstep(0.60,0.40,cl)*smoothstep(0.34,0.05,y);
		c=mix(c,mix(n0,s0,w),noon);
	}
	vec2 u=d.xz/(1.0+d.y)*160.0; vec2 id=floor(u); float s=h2(id); if(s>0.985){ vec2 f=fract(u)-0.5-(vec2(h2(id+3.0),h2(id+7.0))-0.5)*0.6; c+=vec3(0.7,0.85,1.0)*smoothstep(0.16,0.0,length(f))*(s-0.985)*90.0*(0.6+0.4*sin(TIME*2.0+s*900.0))*smoothstep(0.02,0.2,y)*(1.0-noon*0.55*so)*(1.0-storm); }
	vec3 a=vec3(0.0); float jit=fract(52.9829189*fract(dot(FRAGCOORD.xy,vec2(0.06711056,0.00583715)))); for(int i=0;i<18;i++){ float k=(float(i)+jit)/18.0; float hh=0.55+k*0.55; vec2 p=d.xz/(y+0.10)*hh; float w=texture(noise_tex,p*0.055+vec2(TIME*0.0016,0.3)).r*0.75+texture(noise_tex,p*0.21-vec2(TIME*0.003,0.0)).g*0.25; float b=smoothstep(0.44,0.52,w)*smoothstep(0.68,0.55,w); float ray=0.45+0.9*texture(noise_tex,vec2(p.x*0.7+p.y*0.3,0.5+TIME*0.004)).b; a+=mix(vec3(0.04,0.95,0.40),vec3(0.30,0.10,0.85),pow(k,1.2))*b*ray*(1.0-k*0.7); }
	c+=a*0.085*smoothstep(0.02,0.25,y)*(1.0-noon*(0.25+0.65*so))*(1.0-storm*0.85);
	// звёздная дымка у горизонта и нарисованный хребет: 130° на картину, дальше зеркально
	float az=atan(d.x,-d.z)/radians(130.0)+0.223; float f=fract(az*0.5)*2.0; float u2=f>1.0?2.0-f:f;
	float el=degrees(asin(clamp(d.y,-1.0,1.0))); float v2=0.925-(el+0.35)/17.0*0.888;
	if(v2>0.0){
		vec4 m=textureGrad(line_tex,vec2(clamp(u2,0.002,0.998),clamp(v2,0.0,0.995)),dFdx(d.xz)*0.5,vec2(dFdx(v2),dFdy(v2)));
		float g=a.g*0.5+0.12; vec3 mc=pow(m.rgb,vec3(1.25))*vec3(0.36,0.44,0.56); mc+=m.rgb*vec3(0.02,0.16,0.085)*g; // отсвет сияния на снегу
		float mist=smoothstep(3.6,-0.6,el+1.6*(texture(noise_tex,vec2(az*3.0+TIME*0.0012,el*0.05)).r-0.5)); mc=mix(mc,mix(vec3(0.050,0.085,0.125),mix(vec3(0.055,0.090,0.180),vec3(0.300,0.120,0.120),pow(so,3.0)),noon),mist*0.85+0.10+0.18*noon);
		c=mix(c,mc,m.a);
	}
	{ float g=texture(noise_tex,vec2(atan(d.x,-d.z)*0.8-TIME*0.02,y*2.0)).r; c=mix(c,mix(vec3(0.075,0.110,0.200),vec3(0.190,0.110,0.150),pow(so,3.0)*0.8)*(0.8+0.4*g),clamp(storm*1.25*(1.0-smoothstep(0.1,1.1,y)*0.45),0.0,0.97)); }
	ALBEDO=c;
}
