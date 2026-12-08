#version 330 core

/* uniform vec4 cols[32]; */ /* rgba */
uniform sampler2D texture0;

/* flat in uint id; */ /* from vert shader */
in vec2 out_uv;

out vec4 f_color;

void main() {
    f_color = vec4(texture(texture0, out_uv).rgba); /* spirv ignores and optimizes this anyway */
    /* f_color = cols[id]; */
}