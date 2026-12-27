shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Painted sky on the inside of a cylinder: three-stop gradient, one glow, layered cloud, ordered dither.

uniform vec3 haze : source_color; // the fog colour: the ground ends in it, so there is no horizon line
uniform float haze_height = 0.045;
uniform vec3 low : source_color;
uniform vec3 middle : source_color;
uniform vec3 high : source_color;
uniform float middle_at = 0.25; // height above the horizon, 0-1
uniform vec3 glow_color : source_color = vec3(0.0);
uniform vec2 glow_at = vec2(0.0, 0.05); // direction from the stage: x across, y up
uniform vec2 glow_size = vec2(0.5, 0.2);
uniform vec3 cloud_color : source_color = vec3(0.0);
uniform float cloud = 0.0;
uniform vec2 cloud_scale = vec2(0.8, 4.0);
uniform float dither = 0.0; // 1 is a visible print dot
uniform sampler2D grunge : repeat_enable, filter_linear_mipmap;
uniform sampler2D blue_noise : repeat_enable, filter_nearest;

varying vec3 dir;

void vertex() {
	dir = VERTEX;
}

void fragment() {
	vec3 d = normalize(dir);
	float up = d.y;
	vec2 at = vec2(d.x / max(0.2, -d.z), up);
	vec3 col = mix(low, middle, smoothstep(-0.02, middle_at, up));
	col = mix(col, high, smoothstep(middle_at, middle_at * 2.6, up));
	vec2 g = (at - glow_at) / glow_size;
	col += glow_color * exp(-dot(g, g));
	vec2 uv = at * cloud_scale * 0.12 + vec2(TIME * 0.0006, 0.0);
	float body = texture(grunge, uv).r * 0.65 + texture(grunge, uv * 2.7 + 0.31).r * 0.45;
	col = mix(col, cloud_color, cloud * smoothstep(0.30, 0.62, body) * smoothstep(-0.02, 0.10, up));
	col = mix(haze, col, smoothstep(0.0, haze_height, up));
	float n = texture(blue_noise, FRAGCOORD.xy / 128.0).r - 0.5;
	if (dither > 0.0) {
		float steps = 11.0;
		float l = dot(col, vec3(0.33)) + 0.0001;
		float coarse = texture(blue_noise, floor(FRAGCOORD.xy / 3.0) / 128.0).r;
		col = mix(col, col * (floor(l * steps * 4.0 + coarse) / (steps * 4.0)) / l, dither);
	}
	ALBEDO = max(vec3(0.0), col + n * 0.006);
}
