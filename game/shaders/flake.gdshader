shader_type spatial;
// снежинки метели: гаснут у самой камеры и не залетают в дома
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
uniform vec4 col = vec4(0.42,0.55,0.82,0.5);
void vertex(){ vec3 w=(MODEL_MATRIX*vec4(0.0,0.0,0.0,1.0)).xyz; COLOR.a*=smoothstep(0.5,2.4,distance(w,CAMERA_POSITION_WORLD))*(1.0-smoothstep(0.0,0.1,dark(w))); }
void fragment(){ ALBEDO=col.rgb*COLOR.rgb; vec2 q=UV*2.0-1.0; ALPHA=col.a*COLOR.a*max(0.0,1.0-dot(q,q)); }
