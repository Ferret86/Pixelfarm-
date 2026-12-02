shader_type canvas_item;
// Spiegelbild im Wasser: wellig verzerrt, blaeulich, halb durchsichtig und nach unten ausblendend.
// Die Maske berechnet die tatsaechliche Wasserform (dieselbe Formel wie wasser.gdshader bzw.
// pfuetze.gdshader), damit ausserhalb des sichtbaren Wassers nichts gespiegelt wird.
uniform float zeilen = 8.0;          // Zeilen im Spritesheet
uniform float staerke = 1.0;         // 0 = unsichtbar, 1 = volle Spiegelung
uniform vec2 fl_pos;                 // Weltposition der Wasserflaeche (linke obere Ecke)
uniform vec2 fl_groesse = vec2(240.0, 130.0);
uniform int form = 0;                // 0 = Teich, 1 = Pfuetze
uniform float keim = 0.0;
uniform float fuelle = 1.0;
varying vec2 wp;

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

float maske() {
	vec2 p = floor(wp - fl_pos);
	vec2 c = (p - fl_groesse * 0.5) / (fl_groesse * 0.5);
	float ang = atan(c.y, c.x);
	if (form == 0) {
		float r = length(c) + 0.045 * sin(ang * 5.0) + 0.03 * sin(ang * 9.0 + 1.3);
		float schaumbreite = 0.055 + 0.025 * sin(TIME * 1.8 + ang * 11.0);
		return step(schaumbreite, 1.0 - r);                              // erst hinter dem Uferschaum
	}
	float r = length(c) + 0.10 * sin(ang * 3.0 + keim) + 0.07 * sin(ang * 7.0 + keim * 2.3);
	float innen = fuelle * 0.92 - max(r, 0.0);
	return step(0.07, innen) * step(0.03, fuelle);                       // nicht auf dem nassen Rand
}

void fragment() {
	vec2 uv = UV;
	uv.x += sin(TIME * 3.0 + UV.y * 520.0) * 0.0013;
	vec4 c = texture(TEXTURE, uv);
	float hoehe = fract(UV.y * zeilen);                                  // 0 = Kopf, ~0.93 = Fuesse
	float verblassen = mix(0.35, 1.0, smoothstep(0.1, 0.9, hoehe));
	COLOR = vec4(mix(c.rgb, vec3(0.20, 0.46, 0.70), 0.42), c.a * 0.62 * verblassen * staerke * maske());
}
