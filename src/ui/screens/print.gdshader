shader_type canvas_item;
// Prints a picture in one ink, as slanted dots, on whatever is behind it.

uniform vec4 ink : source_color = vec4(0.1, 0.1, 0.09, 1.0);
uniform float grid = 7.0;                         // Dot spacing in pixels.
uniform float light_ink : hint_range(0.0, 1.0) = 0.0;  // 1 when the ink is lighter than the sheet.
uniform float slip = 0.0;                         // Rows printed out of place, 0 to 1.

varying vec2 px;

float hash(float n) {
	return fract(sin(n * 91.345) * 47453.545);
}

void vertex() {
	px = VERTEX;
}

void fragment() {
	float band = floor(px.y / 22.0);
	float jump = (hash(band) - 0.5) * step(0.62, hash(band + 7.0)) * slip * 0.22;
	vec4 c = texture(TEXTURE, UV + vec2(jump, 0.0));
	// The picture arrives with its alpha multiplied in. Pushed to three clear tones, as a cheap press would.
	float lum = smoothstep(0.10, 0.74, dot(c.rgb / max(c.a, 0.01), vec3(0.3, 0.59, 0.11)));
	float dark = mix(1.0 - lum, lum, light_ink);
	vec2 p = mat2(vec2(0.819, 0.574), vec2(-0.574, 0.819)) * px / grid;
	float d = length(fract(p) - 0.5);
	float want = sqrt(clamp(dark * 1.06 - 0.03, 0.0, 1.0)) * 0.74;
	float a = smoothstep(want + 0.07, want - 0.07, d) * step(0.4, c.a);
	// A thin solid edge keeps the shape readable where the picture is pale.
	vec2 o = TEXTURE_PIXEL_SIZE * 2.4;
	float around = texture(TEXTURE, UV + vec2(o.x + jump, 0.0)).a * texture(TEXTURE, UV - vec2(o.x - jump, 0.0)).a
		* texture(TEXTURE, UV + vec2(jump, o.y)).a * texture(TEXTURE, UV + vec2(jump, -o.y)).a;
	a = max(a, step(0.4, c.a) * (1.0 - step(0.4, around)));
	COLOR = vec4(ink.rgb, ink.a * a * COLOR.a);
}
