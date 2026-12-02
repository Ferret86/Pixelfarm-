shader_type canvas_item;
// Wiese: Farbflecken aus Rauschen, pixelgenau gerastert, plus ziehende Wolkenschatten.
uniform float wolken_staerke = 0.16;
uniform float naesse = 0.0;         // 0..1, nasser Boden ist dunkler und satter
varying vec2 wp;

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = floor(wp);
	float n = noise(p / 52.0) * 0.6 + noise(p / 19.0) * 0.4;
	vec3 c = mix(vec3(0.37, 0.58, 0.29), vec3(0.41, 0.63, 0.31), step(0.46, n));
	c = mix(c, vec3(0.46, 0.68, 0.34), step(0.64, n));
	c *= 1.0 - 0.07 * step(0.94, hash(p));                       // einzelne dunkle Halme
	c += 0.05 * step(0.975, hash(p + 7.0));                      // einzelne helle Halme
	float wolke = noise((p + vec2(TIME * 14.0, TIME * 6.0)) / 150.0);
	c *= 1.0 - wolken_staerke * smoothstep(0.52, 0.68, wolke);
	c = mix(c, c * vec3(0.72, 0.80, 0.78), naesse);
	COLOR = vec4(c, 1.0);
}
