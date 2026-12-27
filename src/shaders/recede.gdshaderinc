// Air between the fight and its surroundings: what stands behind the fighters loses colour and light, so that machines
// stay readable in front of other machinery. BattleStage switches it on; elsewhere a set keeps its full colours.
uniform float recede : hint_range(0.0, 1.0) = 0.0;
uniform vec3 recede_haze : source_color = vec3(0.0);
const float RECEDE_FROM = 0.5; // metres behind the line of the fighters
const float RECEDE_TO = 3.4;

float receded(vec3 place) {
	return recede * smoothstep(RECEDE_FROM, RECEDE_TO, -place.z);
}

vec3 recede_paint(vec3 paint, float away) {
	return mix(paint, vec3(dot(paint, vec3(0.2126, 0.7152, 0.0722))), 0.5 * away) * (1.0 - 0.55 * away);
}
