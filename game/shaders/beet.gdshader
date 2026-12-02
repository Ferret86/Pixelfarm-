shader_type canvas_item;
// Beete: Eine kleine Karte (ein Pixel pro Bodenfeld) sagt, wo umgegraben (1) und wo gegossen (2) ist. Der Shader malt dort
// Erde mit groben Schollen, laesst die Kanten unregelmaessig auslaufen und dunkelt den Rand ab.
uniform sampler2D karte : filter_nearest;
uniform vec2 zellen = vec2(31.0, 20.0);     // Groesse der Karte in Feldern
uniform float feld = 32.0;                  // Kantenlaenge eines Feldes in Pixeln
uniform float naesse = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float zustand(vec2 px) { return texture(karte, (floor(px / feld) + 0.5) / zellen).r * 255.0; }

void fragment() {
	vec2 px = floor(UV * zellen * feld);
	vec2 p = px + vec2(noise(px / 7.0), noise(px / 7.0 + 31.7)) * 7.0 - 3.5;   // verwackelte Kante
	if (zustand(p) < 0.5) {
		COLOR = vec4(0.0);
	} else {
		float n = noise(px / 5.0) * 0.6 + noise(px / 2.3) * 0.4;
		vec3 col = mix(vec3(0.37, 0.25, 0.16), vec3(0.46, 0.32, 0.20), step(0.5, n));
		float scholle = noise(px / 3.6 + 11.0);
		col = mix(col, vec3(0.27, 0.18, 0.11), step(0.60, scholle));                        // Schollenschatten
		col = mix(col, vec3(0.56, 0.40, 0.26), step(0.60, noise(px / 3.6 + 11.0 + vec2(0.35, -0.35))) * step(scholle, 0.60));
		float rand = 0.0;                                                                   // dunkler Rand zum Gras
		rand = max(rand, step(zustand(p + vec2(0.0, -3.0)), 0.5));
		rand = max(rand, step(zustand(p + vec2(-3.0, 0.0)), 0.5));
		rand = max(rand, step(zustand(p + vec2(3.0, 0.0)), 0.5));
		col = mix(col, vec3(0.20, 0.13, 0.08), rand * 0.85);
		col *= 1.0 - 0.22 * naesse;
		col *= 1.0 - 0.30 * step(1.5, zustand(p)) * (1.0 - naesse);     // gegossenes Feld ist dunkler
		COLOR = vec4(col, 1.0);
	}
}
