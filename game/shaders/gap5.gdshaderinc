// Щель между Посёлком и висящим океаном: полоса ночного неба с сиянием. Одна и та же у купола и у дальнего края воды, поэтому шва нет
vec3 gap5(vec3 d,sampler2D n,float t){
	float az=atan(d.x,-d.z); float so=0.5+0.5*cos(az-0.9); float c1=texture(n,vec2(az*0.62+t*0.0011,0.31)).r*0.6+texture(n,vec2(az*2.1-t*0.0023,0.73)).g*0.4; float ray=texture(n,vec2(az*7.5+t*0.004,0.12)).b;
	vec3 c=mix(vec3(0.030,0.105,0.135),vec3(0.055,0.300,0.215),smoothstep(0.34,0.66,c1)*(0.45+0.75*so)); c+=vec3(0.16,0.10,0.34)*smoothstep(0.56,0.30,c1)*0.35; return c*(0.72+0.45*ray);
}
