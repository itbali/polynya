// свет ламп для всех материалов. У фонарика игрока своя форма: яркая середина, мягкий ореол и слабый край без кромки. Узнаём его по цвету
varying vec3 v_tp; varying float v_dk; // v_dk — темнота в точке: мигающие лампы (их бликовость 0.613) не светят сквозь стены в тёмные комнаты
float torch_k(vec3 lc){ if(abs(lc.g-lc.r*0.9222)>lc.r*0.004||abs(lc.b-lc.r*0.7874)>lc.r*0.004) return 1.0;
	vec3 q=v_tp-fl_pos; float th=acos(clamp(dot(q,fl_dir)/max(length(q),0.01),-1.0,1.0)); return 0.72*exp(-th*th*28.0)+0.21*exp(-th*th*6.0)+0.07*(1.0-smoothstep(0.25,0.95,th)); }
void light(){
	float nl=dot(NORMAL,LIGHT); if(nl>0.0){
		float at=ATTENUATION*torch_k(LIGHT_COLOR); if(abs(SPECULAR_AMOUNT-1.226)<0.010) at*=1.0-v_dk; DIFFUSE_LIGHT+=LIGHT_COLOR*(at*nl*0.31831);
		vec3 H=normalize(VIEW+LIGHT); float nh=max(dot(NORMAL,H),0.0), lh=max(dot(LIGHT,H),0.0), nv=max(dot(NORMAL,VIEW),0.001); float a=ROUGHNESS*ROUGHNESS, a2=max(a*a,0.0004); float d=(nh*a2-nh)*nh+1.0;
		float D=a2*0.31831/(d*d), G=0.5/mix(2.0*nl*nv,nl+nv,a); vec3 f0=mix(vec3(0.04),ALBEDO,METALLIC); float p=1.0-lh, p2=p*p; vec3 F=f0+(1.0-f0)*(p2*p2*p);
		SPECULAR_LIGHT+=LIGHT_COLOR*(at*nl*D*G*SPECULAR_AMOUNT)*F;
	}
}
