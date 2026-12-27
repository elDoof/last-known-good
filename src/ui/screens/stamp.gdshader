shader_type canvas_item;
render_mode blend_mul;
// Stamp ink on paper: it darkens what is under it and is missing where the rubber did not touch.

uniform float wear : hint_range(0.0, 1.0) = 0.45;
uniform float seed = 1.0;

varying vec2 px;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7)) + seed) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	px = VERTEX;
}

void fragment() {
	float pressure = noise(px * 0.012 + 3.0);
	float grain = noise(px * 0.42) * 0.6 + noise(px * 0.95) * 0.4;
	float gone = smoothstep(1.02 - wear * 0.62, 1.10 - wear * 0.62, grain + (0.5 - pressure) * 0.55);
	float a = COLOR.a * (0.92 - 0.75 * gone);
	COLOR = vec4(mix(vec3(1.0), COLOR.rgb, a), 1.0);
}
