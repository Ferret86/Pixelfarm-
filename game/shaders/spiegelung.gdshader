shader_type canvas_item;
// Spiegelbild im Wasser: wellig verzerrt, blaeulich und halb durchsichtig.
void fragment() {
	vec2 uv = UV;
	uv.x += sin(TIME * 3.0 + UV.y * 520.0) * 0.0013;
	vec4 c = texture(TEXTURE, uv);
	COLOR = vec4(mix(c.rgb, vec3(0.20, 0.46, 0.70), 0.42), c.a * 0.6);
}
