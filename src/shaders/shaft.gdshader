shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Dusty light beam. UV.y runs from the lamp (0) to the far end (1).

uniform vec3 color : source_color = vec3(1.0);
uniform float strength = 0.25;
uniform sampler2D grunge : repeat_enable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;

void fragment() {
	float edge = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 2.2);
	float along = smoothstep(0.0, 0.06, UV.y) * pow(1.0 - UV.y, 1.3);
	float drift = 0.55 + 0.9 * texture(grunge, vec2(UV.x * 0.8 + TIME * 0.004, UV.y * 0.35 - TIME * 0.006)).r;
	float depth = textureLod(depth_texture, SCREEN_UV, 0.0).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float soft = clamp((VERTEX.z - behind.z / behind.w) * 0.8, 0.0, 1.0);
	ALBEDO = color * strength;
	ALPHA = edge * along * drift * soft;
}
