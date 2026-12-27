shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// The one surface shader for region sets. Vertex colour: R occlusion, G worn edge, B random per piece,
// A palette index / 255. One material draws a whole region, so a set costs a handful of draw calls.

const int COLORS = 64;
uniform vec4 pal_a[COLORS]; // linear colour, roughness
uniform vec4 pal_b[COLORS]; // linear wear colour, metal
uniform vec4 pal_c[COLORS]; // wear, grime, glow, kind (0 steady, 1 blinks, 2 window)
uniform vec4 case_mix[5];   // the plastics that the palette entry "case" picks from
uniform int case_index = 44;
uniform sampler2D grunge : repeat_enable, filter_linear_mipmap;
uniform sampler2D streaks : repeat_enable, filter_linear_mipmap;

uniform float value = 1.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform float mono = 0.0; // 1 repaints everything in tint, keeping a trace of the original value
uniform vec3 soil : source_color = vec3(0.05, 0.04, 0.03);
uniform float soil_height = 0.8;
uniform vec3 settle_color : source_color = vec3(0.4, 0.35, 0.28);
uniform float settle = 0.2;
uniform vec3 lift : source_color = vec3(0.0); // air in front of the foreground frame, so it never goes black
uniform float glow_scale = 1.0;
uniform float steady = 0.0; // accessibility: no blinking
#include "res://src/shaders/lamps.gdshaderinc"
#include "res://src/shaders/recede.gdshaderinc"

varying flat vec4 v_a;
varying flat vec4 v_b;
varying flat vec4 v_c;
varying flat float v_seed;
varying vec3 v_obj;
varying vec3 v_obj_normal;
varying vec3 v_world;
varying vec3 v_facing; // the normal in the world

float hash(float p) {
	return fract(sin(p * 91.345) * 47453.5453);
}

void vertex() {
	int index = clamp(int(COLOR.a * 255.0 + 0.5), 0, COLORS - 1);
	vec3 origin = MODEL_MATRIX[3].xyz;
	v_seed = fract(COLOR.b * 7.13 + hash(dot(origin, vec3(1.7, 3.1, 2.3))));
	v_a = pal_a[index];
	v_b = pal_b[index];
	v_c = pal_c[index];
	if (index == case_index) {
		v_a = case_mix[int(v_seed * 4.999)];
	}
	v_a.rgb *= 0.82 + 0.36 * hash(v_seed + 0.31);
	v_obj = VERTEX;
	v_obj_normal = NORMAL;
	v_facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = abs(v_obj_normal);
	vec2 uv = n.y > max(n.x, n.z) ? v_obj.xz : (n.x > n.z ? v_obj.zy : v_obj.xy);
	uv += v_seed * 5.0;
	float broad = texture(grunge, uv * 0.13).r;
	float fine = texture(grunge, uv * 0.71 + 0.3).r;
	float run = texture(streaks, uv * vec2(0.45, 0.22)).r;
	float ao = COLOR.r;

	vec3 col = v_a.rgb;
	float dirt = v_c.y * clamp((1.0 - ao) * 0.9 + broad * 0.35 + run * 0.55 * (1.0 - abs(v_facing.y)), 0.0, 1.0);
	col = mix(col, col * vec3(0.30, 0.25, 0.20), dirt);
	float chip = COLOR.g * smoothstep(0.25, 0.6, fine + 0.1) * v_c.x;
	col = mix(col, v_b.rgb, chip * 0.7);
	col = mix(col, tint * (0.55 + 0.45 * smoothstep(0.0, 0.5, dot(v_a.rgb, vec3(0.33)))) * (1.0 - dirt * 0.35), mono);
	// Whatever falls in this region lies on everything that faces up.
	float lying = settle * smoothstep(0.30, 0.85, v_facing.y + (fine - 0.4) * 0.5) * (0.5 + 0.5 * ao);
	col = mix(col, settle_color, clamp(lying, 0.0, 1.0));
	// The foot of every object takes the colour of the ground it stands in.
	float foot = (1.0 - smoothstep(0.0, soil_height, v_world.y + (broad - 0.4) * 0.7)) * 0.75;
	col = mix(col, soil, foot);

	float shade = mix(0.35, 1.0, ao);
	float away = receded(v_world);
	vec3 paint = recede_paint(col * value * shade, away);
	float metal = v_b.a * (1.0 - dirt * 0.6) * (1.0 - clamp(lying + foot, 0.0, 1.0)) * (1.0 - mono);
	ALBEDO = paint;
	METALLIC = metal;
	ROUGHNESS = clamp(v_a.a + (fine - 0.4) * 0.3 + dirt * 0.25 + lying * 0.4, 0.06, 1.0);
	SPECULAR = 0.4;
	AO = ao;
	AO_LIGHT_AFFECT = 0.2;

	float lamp = 1.0;
	if (v_c.w > 1.5) {
		// Windows: uneven, and one in nine is a failing tube.
		lamp = 0.45 + 0.55 * hash(v_seed + 0.77);
		lamp *= mix(1.0 - step(0.89, hash(v_seed + 0.13)) * step(0.55, hash(floor(TIME * 9.0) + v_seed)) * 0.8, 1.0, steady);
	} else if (v_c.w > 0.5) {
		float rate = 0.7 + 3.0 * hash(v_seed + 0.41);
		lamp = mix(step(0.45, hash(floor(TIME * rate + v_seed * 9.0) + v_seed)), 0.7, steady);
	}
	EMISSION = v_a.rgb * v_c.z * lamp * glow_scale * (1.0 - foot) * (1.0 - 0.45 * away) + lift + recede_haze * 0.07 * away;
	EMISSION += paint * (1.0 - metal) * mix(1.0, ao, 0.2) * lamps_on(v_world, normalize(v_facing));
}
