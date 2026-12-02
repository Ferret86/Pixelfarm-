shader_type canvas_item;
// Teich in drei Schichten (modus): 0 = Wasserflaeche, 1 = erdiger Uferrand darunter,
// 2 = Uferschaum darueber. Spiegelbilder liegen zwischen 0 und 2, damit sie erst auf dem
// offenen Wasser sichtbar sind und nicht auf Schaum oder Ufer.
uniform vec2 groesse = vec2(240.0, 130.0);
uniform int modus = 0;
uniform float regen = 0.0;           // 0..1, erzeugt Tropfenringe

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float tropfenringe(vec2 p) {
	vec2 zelle = floor(p / 18.0);
	vec2 mitte = (zelle + 0.25 + 0.5 * vec2(hash(zelle), hash(zelle + 3.1))) * 18.0;
	float t = fract(TIME * 1.1 + hash(zelle + 9.7));
	float d = abs(length((p - mitte) * vec2(1.0, 1.6)) - t * 6.0);
	return step(d, 0.7) * (1.0 - t);
}

void fragment() {
	vec2 p = floor(UV * groesse);
	vec2 c = (p - groesse * 0.5) / (groesse * 0.5);
	float ang = atan(c.y, c.x);
	float r = length(c) + 0.045 * sin(ang * 5.0) + 0.03 * sin(ang * 9.0 + 1.3);
	float rand = 1.0 - r;                                               // 0 am Ufer, waechst zur Mitte
	float schaumbreite = 0.055 + 0.025 * sin(TIME * 1.8 + ang * 11.0);
	if (modus == 1) {
		vec3 erde = mix(vec3(0.45, 0.33, 0.22), vec3(0.36, 0.26, 0.17), step(0.5, hash(floor(p / 2.0))));
		COLOR = vec4(erde, step(r, 1.0));
	} else if (modus == 2) {
		COLOR = vec4(0.93, 0.98, 1.0, 0.9 * step(rand, schaumbreite) * step(r, 1.0));
	} else {
		vec3 col = mix(vec3(0.33, 0.66, 0.80), vec3(0.15, 0.40, 0.66), smoothstep(0.0, 0.5, rand));
		float welle = sin(p.y * 0.9 + sin(p.x * 0.11 + TIME * 1.1) * 2.2 + TIME * 1.6);
		col += 0.055 * step(0.86, welle);
		col += 0.28 * step(0.993, hash(floor(p / 2.0) + floor(TIME * 3.0)));   // Glitzern
		col += 0.30 * regen * tropfenringe(p);
		col *= 1.0 - 0.12 * regen;
		// Wasserflaeche endet kurz innerhalb des Schaums: dort beginnt die Spiegelung
		COLOR = vec4(col, step(schaumbreite * 0.6, rand));
	}
}
