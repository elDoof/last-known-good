shader_type canvas_item;
// Draws a card texture as if it were a rigid object: perspective tilt, foil that follows the tilt,
// misregistered inks for corrupted cards, playable edge light, and a punch-card dissolve.

uniform vec2 tilt = vec2(0.0);          // radians around X and Y
uniform float foil : hint_range(0.0, 1.0) = 0.0;
uniform float corrupt : hint_range(0.0, 1.0) = 0.0;
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;
uniform float dim : hint_range(0.0, 1.0) = 0.0;
uniform vec4 rim_color : source_color = vec4(1.0, 0.7, 0.28, 0.0);
uniform vec2 margin = vec2(0.0833, 0.0625); // empty border around the card inside the texture
uniform float eye = 2.4;                 // camera distance in card widths
uniform vec4 title_box = vec4(0.21, 0.045, 0.93, 0.13); // left, top, right, bottom, as shares of the card
uniform vec4 text_box = vec4(0.075, 0.545, 0.925, 0.92);

const float WORDS_FOIL = 0.22;           // how much of each effect is left where there is something to read
const float WORDS_SLIP = 0.45;

// Where does the view ray through this pixel meet the tilted card?
vec2 project(vec2 uv, vec2 aspect) {
	vec2 p = (uv - 0.5) * aspect;
	float cx = cos(tilt.x), sx = sin(tilt.x), cy = cos(tilt.y), sy = sin(tilt.y);
	vec3 u = vec3(cy, 0.0, -sy);
	vec3 v = vec3(sx * sy, cx, sx * cy);
	vec3 n = cross(u, v);
	vec3 origin = vec3(0.0, 0.0, -eye);
	vec3 dir = vec3(p, eye);
	float t = dot(n, -origin) / dot(n, dir);
	vec3 hit = origin + t * dir;
	return vec2(dot(hit, u), dot(hit, v)) / aspect + 0.5;
}

float inside_box(vec2 p, vec4 box) {
	return step(box.x, p.x) * step(box.y, p.y) * step(p.x, box.z) * step(p.y, box.w);
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

vec3 spectrum(float t) {
	return 0.55 + 0.45 * cos(6.28318 * (t + vec3(0.0, 0.33, 0.67)));
}

// In fragment() COLOR already includes the texture, so the plain tint has to come from here.
varying vec4 tint_in;

void vertex() {
	tint_in = COLOR;
}

void fragment() {
	vec2 aspect = vec2(1.0, TEXTURE_PIXEL_SIZE.x / TEXTURE_PIXEL_SIZE.y);
	vec2 uv = project(UV, aspect);
	vec4 base = texture(TEXTURE, uv);
	vec2 inside = (uv - margin) / (1.0 - 2.0 * margin);
	float words = max(inside_box(inside, title_box), inside_box(inside, text_box));
	if (corrupt > 0.0) {
		// Each ink plate lands a little off, and slips further now and then.
		float slip = step(0.93, hash(vec2(floor(TIME * 7.0), 3.0))) * 0.012;
		float band = step(0.82, hash(vec2(floor(uv.y * 26.0), floor(TIME * 5.0)))) * slip;
		vec2 off = vec2(0.0042 + band, 0.002) * corrupt * mix(1.0, WORDS_SLIP, words);
		float r = texture(TEXTURE, uv + off).r;
		float b = texture(TEXTURE, uv - off * vec2(1.0, -1.0)).b;
		base.rgb = mix(base.rgb, vec3(r, base.g * 0.97, b), corrupt);
	}
	bool on_card = all(greaterThan(inside, vec2(0.0))) && all(lessThan(inside, vec2(1.0)));
	if (on_card) {
		float sweep = inside.x * 0.8 + inside.y * 0.5 + tilt.y * 2.2 - tilt.x * 1.6;
		float gloss = smoothstep(0.12, 0.0, abs(fract(sweep * 0.55 + 0.2) - 0.5)) * 0.10;
		base.rgb += gloss * base.a * (0.4 + min(length(tilt) * 4.0, 1.0));
		if (foil > 0.0) {
			float grain = hash(floor(inside * vec2(90.0, 126.0)));
			vec3 rainbow = spectrum(sweep * 1.4 + grain * 0.12);
			float lum = dot(base.rgb, vec3(0.3, 0.59, 0.11));
			float where = smoothstep(0.25, 0.75, lum) * (0.55 + 0.45 * sin(sweep * 14.0 + grain));
			base.rgb = mix(base.rgb, base.rgb * 0.62 + rainbow * 0.55, foil * where * 0.6 * mix(1.0, WORDS_FOIL, words));
		}
	}
	base.rgb = mix(base.rgb, vec3(dot(base.rgb, vec3(0.33))) * 0.62, dim * 0.72);
	if (rim_color.a > 0.0 && !on_card) {
		vec2 d = max(max(-inside, inside - 1.0), 0.0) * vec2(1.0, 1.4);
		float glow = smoothstep(0.075, 0.0, length(d)) * rim_color.a;
		base = mix(base, vec4(rim_color.rgb, 1.0), glow * (0.8 + 0.2 * sin(TIME * 3.0)) * (1.0 - base.a * 0.4));
	}
	if (dissolve > 0.0) {
		// Punched out in rows, like a card going through a reader.
		vec2 cell = floor(inside * vec2(26.0, 18.0));
		float when = hash(cell) * 0.45 + inside.y * 0.55;
		float gone = step(when, dissolve * 1.05);
		float hot = smoothstep(0.09, 0.0, when - dissolve * 1.05) * (1.0 - gone);
		base.rgb = mix(base.rgb, vec3(0.91, 0.39, 0.17), hot);
		base.a *= 1.0 - gone;
	}
	COLOR = base * tint_in;
}
