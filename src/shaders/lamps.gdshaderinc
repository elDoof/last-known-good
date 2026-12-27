// The small lamps of a region set. They cast no shadow, give no gloss and light nothing but the set, so the shaders of
// the set add them up themselves: as lights of the engine each one costs about 0.25 ms of graphics time per frame.
// RegionLamps fills the arrays. The falloff is the one the engine uses for an OmniLight3D with attenuation 0.9.
const int LAMPS = 8;
uniform vec4 lamp_at[LAMPS];    // place in the world, range
uniform vec4 lamp_light[LAMPS]; // linear colour times energy
uniform int lamp_count = 0;

vec3 lamps_on(vec3 place, vec3 facing) {
	vec3 sum = vec3(0.0);
	for (int i = 0; i < lamp_count; i++) {
		vec3 way = lamp_at[i].xyz - place;
		float far = max(length(way), 0.0001);
		float part = far / lamp_at[i].w;
		part *= part;
		float fade = max(1.0 - part * part, 0.0);
		sum += lamp_light[i].rgb * fade * fade * pow(far, -0.9) * max(dot(facing, way) / far, 0.0);
	}
	return sum;
}
