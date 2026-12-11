#version 330
in vec2 uv;
uniform float credits;
out vec4 color;

void main() {
    vec2 p = vec2(uv.x, 1.-uv.y) * vec2(1920.,1080.);
    float left = 1.-smoothstep(625.,915.,p.x);
    float top = 1.-smoothstep(91.,165.,p.y);
    float bottom = smoothstep(945.,1013.,p.y);
    float corners = .33*left*max(top,bottom);

    // Extend the margin smoothly over the left wall. Window and sky stay in live light.
    float column = 1.-smoothstep(490.,1000.,p.x);
    float opacity = mix(corners,.57*column,credits);
    color = vec4(.060,.062,.112,opacity);
}
