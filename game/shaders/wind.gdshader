shader_type canvas_item;
// Gras und Blumen wiegen sich im Wind: die Oberkante verschiebt sich, der Fuss bleibt stehen.
// Boeen laufen als Welle ueber die Wiese, weil die Phase von der Weltposition abhaengt.
uniform float staerke = 1.0;
void vertex() {
	vec2 wp = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	float wind = sin(TIME * 1.7 + wp.x * 0.045 + wp.y * 0.03) * 1.4 + sin(TIME * 0.55 + wp.x * 0.012) * 2.0;
	if (VERTEX.y < -1.0) { VERTEX.x += round(wind * staerke); }
}
