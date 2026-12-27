shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// The fighting floor: a base texture set, a second set breaking through it, optional tile joints,
// and a value falloff that keeps the light on the fighters. Vertex colour R is baked occlusion.

uniform sampler2D base_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D base_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D base_orm : repeat_enable, filter_linear_mipmap;
uniform sampler2D over_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grunge : repeat_enable, filter_linear_mipmap;
uniform vec3 base_tint : source_color = vec3(1.0);
uniform vec3 over_tint : source_color = vec3(1.0);
uniform vec3 wash : source_color = vec3(0.5);
uniform float wash_amount = 0.0; // pulls a loud texture towards one quiet colour, keeping its drawing
uniform float base_scale = 0.3;
uniform float over_scale = 0.3;
uniform float over_amount = 0.5; // 0 none, 1 everywhere
uniform float rough_mul = 1.0;
uniform float rough_add = 0.0;
uniform float over_rough = 0.85;
uniform float metal = 0.0;
uniform float bump = 1.0;
uniform float tile = 0.0; // metres, 0 for none
uniform float joint = 0.02;
uniform float checker = 0.0;
uniform vec3 joint_color : source_color = vec3(0.01);
uniform float falloff_start = 7.0;
uniform float falloff_end = 26.0;
uniform float falloff = 0.5;
#include "res://src/shaders/lamps.gdshaderinc"
#include "res://src/shaders/recede.gdshaderinc"

varying vec3 world;

float hash2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world.xz;
	float ao = COLOR.r;
	float broad = texture(grunge, p * 0.037).r;
	float mid = texture(grunge, p * 0.16 + 0.4).r;
	vec3 base = texture(base_albedo, p * base_scale).rgb * base_tint;
	base = mix(base, wash * dot(base, vec3(0.6, 1.2, 0.6)) * 2.0, wash_amount);
	vec3 orm = texture(base_orm, p * base_scale).rgb;
	vec3 over = texture(over_albedo, p * over_scale + 0.27).rgb * over_tint;
	float mask = smoothstep(1.0 - over_amount, 1.25 - over_amount, broad * 0.65 + mid * 0.55 + (1.0 - ao) * 0.35);
	vec3 col = mix(base, over, mask);
	float rough = mix(orm.g * rough_mul + rough_add, over_rough, mask);
	if (tile > 0.0) {
		vec2 cell = floor(p / tile);
		vec2 f = abs(fract(p / tile) - 0.5) * tile;
		float width = max(joint, fwidth(p.x) + fwidth(p.y));
		float line = smoothstep(tile * 0.5 - width, tile * 0.5 - width * 0.4, max(f.x, f.y)) * min(1.0, joint * 2.0 / width);
		col *= 0.86 + 0.28 * hash2(cell);
		col *= 1.0 - checker * mod(cell.x + cell.y, 2.0);
		rough += (hash2(cell + 3.0) - 0.5) * 0.12;
		col = mix(col, joint_color, line * (1.0 - mask * 0.6));
		rough = mix(rough, 1.0, line);
	}
	float away = smoothstep(falloff_start, falloff_end, length((p - vec2(1.2, 0.5)) * vec2(0.8, 1.0)));
	col *= (0.82 + 0.36 * mid) * mix(0.25, 1.0, ao) * (1.0 - falloff * away);
	col = recede_paint(col, receded(world));
	ALBEDO = col;
	ROUGHNESS = clamp(rough, 0.05, 1.0);
	float shine = metal * orm.b * (1.0 - mask);
	METALLIC = shine;
	SPECULAR = 0.35;
	vec3 relief = texture(base_normal, p * base_scale).rgb;
	float depth = bump * (1.0 - mask * 0.5);
	NORMAL_MAP = relief;
	NORMAL_MAP_DEPTH = depth;
	AO = ao;
	vec2 slope = (relief.rg * 2.0 - 1.0) * depth;
	EMISSION = col * (1.0 - shine) * lamps_on(world, normalize(vec3(slope.x, 1.0, -slope.y)));
}
