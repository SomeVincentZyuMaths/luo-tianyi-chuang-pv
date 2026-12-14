#version 330
in vec2 uv;
uniform float credits;
uniform sampler2D scenery;
out vec4 color;

const vec2 size = vec2(1920., 1080.);
const vec3 ink = vec3(.055, .062, .122);

// Soften narrow brass highlights as they travel behind the names.
vec3 softRoom(float radius) {
    vec3 sum = texture(scenery, uv).rgb * 4.;
    for (int i=0; i<12; ++i) {
        float angle = float(i) * .52359878;
        vec2 delta = vec2(cos(angle), sin(angle)) * radius / size;
        float weight = i%2==0 ? 2. : 1.;
        sum += weight*texture(scenery, clamp(uv+delta/weight, .001, .999)).rgb;
    }
    return sum / 22.;
}

void main() {
    vec2 p = vec2(uv.x, 1.-uv.y) * size;
    float left = 1.-smoothstep(625.,915.,p.x);
    float corners = .33*left*max(1.-smoothstep(91.,165.,p.y), smoothstep(945.,1013.,p.y));
    float column = 1.-smoothstep(580.,1080.,p.x);
    if (credits<=0. || column<=0.) {
        color = vec4(ink, corners);
        return;
    }
    float fade = credits*column;
    vec3 room = softRoom(5.4*fade);
    float light = dot(room, vec3(.23,.69,.08));
    float density = .62+.17*smoothstep(.27,.68,light);
    vec3 paper = mix(room, ink, density);
    float alpha = mix(corners, 1., fade);
    color = vec4(mix(ink, paper, fade/alpha), alpha);
}
