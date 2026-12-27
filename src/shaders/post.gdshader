shader_type canvas_item;
// Whole-frame finish: photographic vignette, fine grain, and the misprint burst used for corruption.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform float amount : hint_range(0.0, 1.0) = 1.0;
uniform float misprint : hint_range(0.0, 1.0) = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec3 c = texture(screen, uv).rgb;
	if (misprint > 0.001) {
		float row = floor(uv.y * 40.0);
		float slip = (hash(vec2(row, floor(TIME * 18.0))) - 0.5) * step(0.7, hash(vec2(row, floor(TIME * 9.0))));
		vec2 off = vec2(0.008 + slip * 0.03, 0.003) * misprint;
		c.r = texture(screen, uv + off).r;
		c.b = texture(screen, uv - off).b;
		// Magenta plate halftone creeping in.
		vec2 cell = fract(uv / SCREEN_PIXEL_SIZE / 7.0) - 0.5;
		float dot_size = 0.42 * misprint * (1.0 - dot(c, vec3(0.33)));
		c = mix(c, vec3(0.76, 0.25, 0.44), step(length(cell), dot_size) * 0.6 * misprint);
	}
	vec2 p = uv * 2.0 - 1.0;
	c *= 1.0 - 0.20 * amount * smoothstep(0.75, 1.65, length(p));
	c += (hash(uv * 700.0 + fract(TIME)) - 0.5) * 0.018 * amount;
	COLOR = vec4(c, 1.0);
}
