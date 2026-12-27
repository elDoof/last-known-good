shader_type canvas_item;
// For things in the fiction that are screens: dark glass, phosphor tint, scanlines, slight curve, slow roll.

uniform vec4 phosphor : source_color = vec4(1.0, 0.7, 0.28, 1.0);
uniform vec4 glass : source_color = vec4(0.098, 0.106, 0.09, 1.0);
uniform float amount : hint_range(0.0, 1.0) = 1.0;
uniform float curve : hint_range(0.0, 0.3) = 0.06;
uniform bool tint = false;

// In fragment() COLOR already includes the texture, so the plain tint has to come from here.
varying vec4 tint_in;

void vertex() {
	tint_in = COLOR;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	p *= 1.0 + curve * amount * dot(p.yx, p.yx) * vec2(0.6, 1.0);
	vec2 uv = p * 0.5 + 0.5;
	vec4 c = texture(TEXTURE, uv);
	if (tint) {
		float lum = dot(c.rgb, vec3(0.3, 0.59, 0.11)) * c.a;
		c = vec4(mix(glass.rgb, phosphor.rgb, lum), 1.0);
	}
	float line = 0.5 + 0.5 * sin(uv.y / TEXTURE_PIXEL_SIZE.y * 2.094);
	c.rgb *= 1.0 - 0.16 * amount * line;
	c.rgb *= 1.0 + 0.05 * amount * smoothstep(0.08, 0.0, abs(fract(uv.y - TIME * 0.07) - 0.5));
	c.rgb *= 1.0 - 0.45 * amount * smoothstep(0.55, 1.5, length(p));
	float inside = step(abs(p.x), 1.0) * step(abs(p.y), 1.0);
	COLOR = mix(glass, c, inside) * vec4(1.0, 1.0, 1.0, tint_in.a);
}
