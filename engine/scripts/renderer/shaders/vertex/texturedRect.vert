#version 330 core

/* 3f 2f */
in vec3 in_vert;
in vec2 in_uv;

/* flat out uint id; */
out vec2 out_uv;

void main() {
    /* id = uint(gl_VertexID / 6); */ /* to get the id of the object from vertex id to be used for uniform color access */
    out_uv = in_uv; /* x, y */
    gl_Position = vec4(in_vert, 1.0); /* x, y, d, h */
}