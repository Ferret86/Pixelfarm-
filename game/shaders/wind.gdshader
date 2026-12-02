shader_type canvas_item;
// Gras und Blumen wiegen sich im Wind: die Oberkante verschiebt sich, der Fuss bleibt stehen.
// Boeen laufen als Welle ueber die Wiese, weil die Phase von der Weltposition abhaengt.
// Laeuft die Figur hindurch, werden nahe Halme zur Seite gedrueckt, leicht niedergetreten
// und rascheln, solange sie sich bewegt.
uniform float staerke = 1.0;
uniform vec2 spieler = vec2(100000.0, 100000.0);   // Weltposition der Fuesse
uniform float bewegung = 0.0;                      // 0 = Figur steht, 1 = Figur laeuft
uniform float radius = 24.0;
uniform float druck = 6.0;

void vertex() {
	vec2 wp = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	float wind = sin(TIME * 1.7 + wp.x * 0.045 + wp.y * 0.03) * 1.4 + sin(TIME * 0.55 + wp.x * 0.012) * 2.0;
	vec2 d = wp - spieler;
	float nah = clamp(1.0 - length(d * vec2(1.0, 1.7)) / radius, 0.0, 1.0);
	if (VERTEX.y < -1.0) {
		float rascheln = bewegung * sin(TIME * 24.0 + wp.x * 1.3 + wp.y) * 1.6;
		VERTEX.x += round(wind * staerke + nah * (sign(d.x) * druck + rascheln));
		VERTEX.y += round(sqrt(nah) * -VERTEX.y * 0.5);  // niedergetreten: Oberkante sinkt auf halbe Hoehe
	}
}
