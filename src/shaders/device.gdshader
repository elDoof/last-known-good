shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// The one surface shader for every device in the game. Models carry masks in vertex colour:
// R = baked occlusion, G = bevel that wears, B = height 0-1. Everything else is noise in object space.

uniform vec4 base : source_color = vec4(0.85, 0.8, 0.7, 1.0);
uniform vec4 wear_color : source_color = vec4(0.94, 0.9, 0.82, 1.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.5;
uniform float metal : hint_range(0.0, 1.0) = 0.0;
uniform float wear : hint_range(0.0, 1.0) = 0.5;
uniform float grime : hint_range(0.0, 1.0) = 0.5;
uniform float dust : hint_range(0.0, 1.0) = 0.25;
uniform float fade : hint_range(0.0, 1.0) = 0.0;
uniform float vary : hint_range(0.0, 1.0) = 0.1;
uniform float coat : hint_range(0.0, 1.0) = 0.0;
uniform float glow = 0.0;
uniform float grain = 0.12;
uniform bool masks = true;
uniform float noise_scale = 1.0;
uniform sampler3D noise : repeat_enable, filter_linear_mipmap;

instance uniform vec4 flash : source_color = vec4(0.0);
instance uniform float gone : hint_range(0.0, 1.0) = 0.0;
instance uniform float chill : hint_range(0.0, 1.0) = 0.0;

varying vec3 obj;
varying vec3 obj_normal;

void vertex() {
	obj = VERTEX * noise_scale;
	obj_normal = NORMAL;
}

void fragment() {
	float broad = texture(noise, obj * 0.42).r;
	float mid = texture(noise, obj * 1.9 + 0.37).r;
	float fine = texture(noise, obj * 9.0 + 0.11).r;
	float ao = masks ? COLOR.r : 1.0;
	float edge = masks ? COLOR.g : 0.0;
	float height = masks ? COLOR.b : 0.5;

	vec3 col = base.rgb * (1.0 + (broad - 0.5) * vary * 2.4);
	// Sun-yellowed ABS, in patches, mostly on top.
	col = mix(col, col * vec3(1.04, 0.86, 0.58), fade * smoothstep(0.38, 0.68, broad + obj_normal.y * 0.12));
	// Dirt collects in creases and low down.
	float crease = clamp((1.0 - ao) * 1.7 + (1.0 - height) * 0.22, 0.0, 1.0);
	float dirt = grime * clamp(crease * (0.45 + mid) + smoothstep(0.62, 0.8, mid) * 0.22, 0.0, 1.0);
	col = mix(col, vec3(0.032, 0.021, 0.013), dirt * 0.82);
	// Worn edges show the material below.
	float chip = edge * smoothstep(0.42, 0.58, mix(mid, fine, 0.45) + wear * 0.12) * wear;
	col = mix(col, wear_color.rgb, chip);
	// Dust settles on what faces up.
	vec3 up = (vec4(0.0, 1.0, 0.0, 0.0) * MODEL_MATRIX).xyz;
	float settle = dust * smoothstep(0.55, 0.98, dot(normalize(obj_normal), normalize(up))) * (0.35 + mid * 0.8);
	col = mix(col, vec3(0.42, 0.37, 0.28), settle * 0.6);
	// Frost for the Cooling Chambers and Lag.
	float rime = chill * smoothstep(0.35, 0.75, fine * 0.5 + mid * 0.5 + obj_normal.y * 0.25);
	col = mix(col, vec3(0.72, 0.83, 0.86), rime);

	ALBEDO = col;
	METALLIC = metal * (1.0 - dirt * 0.7) * (1.0 - settle) * (1.0 - rime);
	ROUGHNESS = clamp(roughness + (fine - 0.5) * 0.22 + dirt * 0.3 + settle * 0.4 - chip * 0.08, 0.04, 1.0);
	SPECULAR = 0.5;
	AO = ao;
	AO_LIGHT_AFFECT = 0.35;
	if (coat > 0.0) {
		CLEARCOAT = coat * (1.0 - dirt);
		CLEARCOAT_ROUGHNESS = 0.08;
	}
	NORMAL = normalize(NORMAL + (vec3(fine, texture(noise, obj * 9.0 + 0.61).r, mid) - 0.5) * grain * 0.5);
	EMISSION = base.rgb * glow + flash.rgb * flash.a * 1.6;
	if (gone > 0.0) {
		// Breaks up in blocks from the top down.
		vec3 cell = floor(obj * 14.0);
		float when = fract(sin(dot(cell, vec3(12.9, 78.2, 37.7))) * 43758.5) * 0.5 + (1.0 - height) * 0.5;
		if (when < gone * 1.02) {
			discard;
		}
		EMISSION += vec3(1.0, 0.32, 0.08) * smoothstep(0.08, 0.0, when - gone * 1.02) * 3.0;
	}
}
