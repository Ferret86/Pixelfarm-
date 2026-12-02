shader_type canvas_item;
// Pfuetze: waechst mit der Fuellung von der Mitte aus, spiegelt den Himmel und zeigt Tropfenringe.
uniform vec2 groesse = vec2(70.0, 36.0);
uniform float fuelle = 0.0;          // 0 = trocken, 1 = voll
uniform float regen = 0.0;
uniform float keim = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void fragment() {
	vec2 p = floor(UV * groesse);
	vec2 c = (p - groesse * 0.5) / (groesse * 0.5);
	float ang = atan(c.y, c.x);
	float r = length(c) + 0.10 * sin(ang * 3.0 + keim) + 0.07 * sin(ang * 7.0 + keim * 2.3);
	float innen = fuelle * 0.92 - max(r, 0.0);                          // > 0 = Wasser
	vec3 col = mix(vec3(0.42, 0.56, 0.66), vec3(0.55, 0.68, 0.78), smoothstep(0.0, 0.35, innen));
	col *= 1.0 - 0.18 * step(innen, 0.06);                              // dunkler nasser Rand
	vec2 zelle = floor(p / 14.0);
	vec2 mitte = (zelle + 0.3 + 0.4 * vec2(hash(zelle + keim), hash(zelle + keim + 3.1))) * 14.0;
	float t = fract(TIME * 1.3 + hash(zelle + keim + 9.7));
	float d = abs(length((p - mitte) * vec2(1.0, 1.6)) - t * 5.0);
	col += 0.28 * regen * step(d, 0.7) * (1.0 - t);
	// trocken (fuelle = 0) bleibt die Flaeche vollstaendig leer, damit dort auch nichts gespiegelt wird
	COLOR = vec4(col, 0.82 * step(0.02, innen) * step(0.03, fuelle));
}
