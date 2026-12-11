#version 330
in vec3 pos, normal, tint;
in float part, material;
uniform mat3 tilt;
uniform vec3 placement;
uniform float opening, hinge;
out vec3 local, nrm, paint;
flat out int surface;

void main() {
    vec3 p = pos, n = normal;
    if (part > .5) {
        float c = cos(opening), s = sin(opening);
        mat2 turn = mat2(c, -s, s, c);
        vec2 pivot = vec2(hinge, .12);
        p.xz = pivot + turn * (p.xz - pivot);
        n.xz = turn * n.xz;
    }
    p = tilt * p;
    float perspective = 1.0 / (1.0 - p.z / 12.0);
    vec2 pixel = placement.xy + vec2(p.x, -p.y) * placement.z * perspective;
    gl_Position = vec4(pixel.x / 960.0 - 1.0, 1.0 - pixel.y / 540.0, -p.z / 8.0, 1.);
    local = pos;
    nrm = tilt * n;
    paint = tint;
    surface = int(material + .5);
}
