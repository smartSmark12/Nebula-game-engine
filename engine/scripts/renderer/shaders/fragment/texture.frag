#version 330 core

uniform sampler2D texture0;

in vec2 out_uv; /* technically in-uv here but naming yk */

out vec4 f_color;

void main() {
    f_color = vec4(texture(texture0, out_uv).rgba); /* spirv ignores and optimizes this anyway */
}