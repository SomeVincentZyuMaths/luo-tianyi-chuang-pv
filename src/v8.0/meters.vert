#version 330
in vec2 corner;
in vec4 bounds;
in vec4 tint;
in float level;
out vec2 p;
flat out float halfHeight;
flat out float energy;
flat out float vocal;
flat out vec4 ink;

void main() {
    halfHeight = bounds.y;
    vocal = bounds.z;
    energy = level;
    ink = tint;
    p = vec2(mix(-10., 226., corner.x), (corner.y*2.-1.)*(halfHeight+4.));
    vec2 pos = p + vec2(bounds.w, bounds.x);
    gl_Position = vec4(pos/vec2(960.,-540.) + vec2(-1.,1.), 0., 1.);
}
