shader_type canvas_item;
uniform sampler2D scr : hint_screen_texture, repeat_disable, filter_linear;
uniform float vig = 0.55; uniform float grain = 0.035; uniform float ca = 0.6; uniform float hurt = 0.0; uniform float low = 0.0; uniform float flash = 0.0; uniform vec3 flash_col : source_color = vec3(1.0);
uniform float letter = 0.0; uniform float fade = 0.0; uniform float eyes = 0.0; uniform float warp = 0.0; uniform vec3 lift = vec3(0.0); uniform vec3 gain = vec3(1.0); uniform float contrast = 1.0; uniform float satur = 1.05; uniform float scope = 0.0;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void fragment(){
	vec2 u=SCREEN_UV, d=u-0.5; float r2=dot(d,d); if(warp>0.0){ u+=d*sin(length(d)*24.0-TIME*9.0)*0.02*warp; }
	vec2 o=d*r2*0.012*(ca+hurt*3.0+warp*3.0); vec3 c=vec3(texture(scr,u+o).r,texture(scr,u).g,texture(scr,u-o).b);
	// лёгкая резкость
	vec2 px=SCREEN_PIXEL_SIZE; vec3 b=(texture(scr,u+vec2(px.x,0.0)).rgb+texture(scr,u-vec2(px.x,0.0)).rgb+texture(scr,u+vec2(0.0,px.y)).rgb+texture(scr,u-vec2(0.0,px.y)).rgb)*0.25; c+=clamp((c-b)*0.35,-0.06,0.06);
	c=c*gain+lift*(1.0-c); float l=dot(c,vec3(0.3,0.59,0.11)); c=mix(vec3(l),c,satur*(1.0-low*0.6)); c=(c-0.5)*contrast+0.5;
	float v=1.0-r2*vig*1.25; c*=v; c=mix(c,vec3(0.45,0.0,0.0),hurt*smoothstep(0.08,0.5,r2)*1.2); c*=1.0-low*0.25*(0.5+0.5*sin(TIME*4.0))*smoothstep(0.05,0.5,r2);
	c+=(h(u*vec2(1920.0,1080.0)+fract(TIME)*91.0)-0.5)*grain*(1.2-l);
	c=mix(c,flash_col,flash);
	if(eyes>0.0){ float e=abs(d.y)+d.x*d.x*0.35; c*=1.0-smoothstep(0.62*(1.0-eyes)-0.12,0.62*(1.0-eyes)+0.02,e); }
	if(scope>0.0){ float asp=SCREEN_PIXEL_SIZE.y/SCREEN_PIXEL_SIZE.x; float q=length(d*vec2(asp,1.0))/0.44; c=mix(c,(c*vec3(1.05,1.02,0.94)+0.012)*(1.0-0.75*smoothstep(0.80,0.99,q))*(1.0-smoothstep(0.985,0.998,q))+vec3(0.10,0.05,0.02)*smoothstep(0.012,0.0,abs(q-1.006)),scope); }
	c*=1.0-fade; c*=step(letter*0.115,SCREEN_UV.y)*step(letter*0.115,1.0-SCREEN_UV.y);
	COLOR=vec4(max(c,vec3(0.0)),1.0);
}
