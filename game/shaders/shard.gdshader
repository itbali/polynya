shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// осколок стекла: светлый край под углом, вспышка блика при вращении
void fragment(){
	vec3 n = normalize(NORMAL); float f = pow(1.0 - abs(dot(n, normalize(VIEW))), 2.0); float g = pow(abs(dot(n, normalize(vec3(0.3, 0.8, 0.5)))), 40.0);
	ALBEDO = mix(vec3(0.16, 0.24, 0.26), vec3(0.62, 0.78, 0.82), f) + vec3(1.6) * g; ALPHA = clamp(0.26 + 0.5 * f + g, 0.0, 0.95);
}
