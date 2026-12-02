shader_type canvas_item;
// Spiegelbild im Wasser: wellig verzerrt, blaeulich, halb durchsichtig und nach unten ausblendend.
uniform float zeilen = 8.0;          // Zeilen im Spritesheet
uniform float staerke = 1.0;         // 0 = unsichtbar, 1 = volle Spiegelung
void fragment() {
	vec2 uv = UV;
	uv.x += sin(TIME * 3.0 + UV.y * 520.0) * 0.0013;
	vec4 c = texture(TEXTURE, uv);
	float hoehe = fract(UV.y * zeilen);                                 // 0 = Kopf, ~0.93 = Fuesse
	float verblassen = mix(0.35, 1.0, smoothstep(0.1, 0.9, hoehe));
	COLOR = vec4(mix(c.rgb, vec3(0.20, 0.46, 0.70), 0.42), c.a * 0.62 * verblassen * staerke);
}
