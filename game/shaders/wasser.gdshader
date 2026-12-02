shader_type canvas_item;
// Teich: unregelmaessiges Ufer, Tiefenverlauf, wandernde Wellen, Glitzern und atmender Uferschaum.
uniform vec2 groesse = vec2(240.0, 130.0);
uniform bool nur_ufer = false;       // true = erdiger Uferrand (liegt unter dem Wasser)

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void fragment() {
	vec2 p = floor(UV * groesse);
	vec2 c = (p - groesse * 0.5) / (groesse * 0.5);
	float ang = atan(c.y, c.x);
	float r = length(c) + 0.045 * sin(ang * 5.0) + 0.03 * sin(ang * 9.0 + 1.3);
	if (nur_ufer) {
		vec3 erde = mix(vec3(0.45, 0.33, 0.22), vec3(0.36, 0.26, 0.17), step(0.5, hash(floor(p / 2.0))));
		COLOR = vec4(erde, step(r, 1.0));
	} else {
		float rand = 1.0 - r;                                           // 0 am Ufer, waechst zur Mitte
		vec3 col = mix(vec3(0.33, 0.66, 0.80), vec3(0.15, 0.40, 0.66), smoothstep(0.0, 0.5, rand));
		float welle = sin(p.y * 0.9 + sin(p.x * 0.11 + TIME * 1.1) * 2.2 + TIME * 1.6);
		col += 0.055 * step(0.86, welle);
		col += 0.28 * step(0.993, hash(floor(p / 2.0) + floor(TIME * 3.0)));   // Glitzern
		float schaum = step(rand, 0.055 + 0.025 * sin(TIME * 1.8 + ang * 11.0));
		col = mix(col, vec3(0.93, 0.98, 1.0), schaum * 0.9);
		COLOR = vec4(col, step(r, 1.0));
	}
}
