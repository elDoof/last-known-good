shader_type spatial;
render_mode cull_back;
// Screens on devices. `kind` 0 draws a face whose expression follows `mood`; 1 scrolls lines of data.
// Moods: 0 calm, 1 angry, 2 hurt, 3 pleased, 4 dead signal.

uniform vec4 phosphor : source_color = vec4(1.0, 0.7, 0.28, 1.0);
uniform vec4 glass : source_color = vec4(0.05, 0.055, 0.045, 1.0);
uniform float brightness = 1.9;

instance uniform float kind = 0.0;
instance uniform float mood = 0.0;
instance uniform float blink = 0.0;
instance uniform vec2 look = vec2(0.0);
instance uniform float seed = 0.0;
instance uniform vec4 flash : source_color = vec4(0.0);
instance uniform float gone : hint_range(0.0, 1.0) = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float box(vec2 p, vec2 half_size) {
	vec2 d = abs(p) - half_size;
	return step(max(d.x, d.y), 0.0);
}

float eye(vec2 p, float side) {
	float open = 0.15 * (1.0 - blink);
	if (mood > 2.5 && mood < 3.5) {
		// Pleased: two little arches.
		float r = length(p + vec2(0.0, -0.05));
		return step(abs(r - 0.10), 0.028) * step(p.y, 0.05);
	}
	if (mood > 1.5 && mood < 2.5) {
		// Hurt: crosses.
		vec2 q = vec2(p.x + p.y, p.x - p.y) * 0.707;
		return max(box(q, vec2(0.12, 0.026)), box(q, vec2(0.026, 0.12)));
	}
	float body = box(p - look * 0.05, vec2(0.075, max(open, 0.014)));
	if (mood > 0.5 && mood < 1.5) {
		// Angry: a slanted lid cuts the inner corner.
		body *= step(-0.05 + p.x * side * 0.9, p.y + 0.03);
	}
	return body;
}

float face(vec2 uv) {
	vec2 p = (uv - 0.5) * vec2(1.25, 1.0);
	float lit = eye(p - vec2(-0.24, -0.06), 1.0) + eye(p - vec2(0.24, -0.06), -1.0);
	vec2 m = p - vec2(0.0, 0.24);
	if (mood > 0.5 && mood < 1.5) {
		lit += box(m, vec2(0.16, 0.035)) * step(0.5, fract(p.x * 11.0 + 0.25));
	} else if (mood > 1.5 && mood < 2.5) {
		lit += box(m - vec2(0.0, 0.02 * sin(p.x * 40.0)), vec2(0.14, 0.02));
	} else {
		lit += box(m, vec2(0.10, 0.017));
	}
	return min(lit, 1.0);
}

float data_lines(vec2 uv) {
	vec2 cell = vec2(22.0, 13.0);
	float scroll = floor(TIME * 2.2 + seed * 7.0);
	vec2 id = floor(vec2(uv.x * cell.x, uv.y * cell.y + scroll));
	float len = 5.0 + hash(vec2(id.y, seed)) * 16.0;
	float on = step(id.x, len) * step(1.0, id.x) * step(0.22, hash(id + seed));
	vec2 f = fract(vec2(uv.x * cell.x, uv.y * cell.y));
	return on * step(0.22, f.y) * step(f.y, 0.78) * step(f.x, 0.82);
}

void fragment() {
	vec2 uv = UV;
	vec2 grid = vec2(56.0, 44.0);
	vec2 cell = (floor(uv * grid) + 0.5) / grid;
	float lit = kind < 0.5 ? face(cell) : data_lines(uv);
	if (mood > 3.5) {
		lit = step(0.55, hash(floor(uv * grid) + floor(TIME * 24.0))) * 0.55;
	}
	float line = 0.72 + 0.28 * sin(uv.y * grid.y * 6.283);
	float roll = 1.0 + 0.10 * smoothstep(0.1, 0.0, abs(fract(uv.y - TIME * 0.13 + seed) - 0.5));
	float vignette = 1.0 - smoothstep(0.42, 0.78, length(uv - 0.5));
	float haze = 0.085 * vignette;
	ALBEDO = glass.rgb;
	ROUGHNESS = 0.12;
	METALLIC = 0.0;
	CLEARCOAT = 1.0;
	CLEARCOAT_ROUGHNESS = 0.04;
	EMISSION = phosphor.rgb * (lit * line * roll + haze) * brightness + flash.rgb * flash.a;
	if (gone > 0.0) {
		EMISSION *= 1.0 - smoothstep(0.0, 0.35, gone);
		if (hash(floor(uv * 9.0)) < gone) {
			discard;
		}
	}
}
