shader_type canvas_item;
// Gras und Blumen wiegen sich im Wind: die Oberkante verschiebt sich, der Fuss bleibt stehen.
// Die Wiese steht ueberwiegend still; nur wo gerade eine Boee durchzieht, neigen sich die Halme.
// Laeuft die Figur hindurch, werden nahe Halme zur Seite gedrueckt, leicht niedergetreten
// und rascheln, solange sie sich bewegt.
uniform float staerke = 1.0;
uniform vec2 spieler = vec2(100000.0, 100000.0);   // Weltposition der Fuesse
uniform float bewegung = 0.0;                      // 0 = Figur steht, 1 = Figur laeuft
uniform float radius = 24.0;
uniform float druck = 6.0;
// Ruhe: 0 = Grafik unveraendert (Blumen), 1 = Farben ganz auf wenige nahe Gruentoene gezogen (Gras).
// Nimmt den Bueschen die fast schwarzen Konturen und grellen Glanzlichter, die in der Masse flimmern.
uniform float ruhe = 0.0;
uniform vec3 ton_dunkel = vec3(0.21, 0.39, 0.19);
uniform vec3 ton_mitte = vec3(0.30, 0.51, 0.25);
uniform vec3 ton_hell = vec3(0.40, 0.61, 0.31);

void vertex() {
	vec2 wp = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	// Boee: ein breites Band, das langsam ueber die Wiese wandert; dazwischen Windstille
	float band = sin(wp.x * 0.009 + wp.y * 0.005 - TIME * 0.5);
	float boee = smoothstep(0.55, 1.0, band);
	float wind = boee * (2.0 + sin(TIME * 1.3 + wp.x * 0.02) * 0.8);
	vec2 d = wp - spieler;
	float nah = clamp(1.0 - length(d * vec2(1.0, 1.7)) / radius, 0.0, 1.0);
	if (VERTEX.y < -1.0) {
		float rascheln = bewegung * sin(TIME * 12.0 + wp.x * 1.3 + wp.y) * 1.2;
		VERTEX.x += round(wind * staerke + nah * (sign(d.x) * druck + rascheln));
		VERTEX.y += round(sqrt(nah) * -VERTEX.y * 0.5);  // niedergetreten: Oberkante sinkt auf halbe Hoehe
	}
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	float h = dot(t.rgb, vec3(0.299, 0.587, 0.114));
	// vier feste Stufen, damit es Pixel-Art bleibt
	vec3 ruhig = h < 0.12 ? ton_dunkel : (h < 0.36 ? mix(ton_dunkel, ton_mitte, 0.6) : (h < 0.58 ? ton_mitte : ton_hell));
	COLOR.rgb = mix(COLOR.rgb, ruhig, ruhe);   // COLOR enthaelt hier bereits die Texturfarbe
}
