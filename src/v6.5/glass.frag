#version 330
in vec3 world,facing;
in vec2 st;
uniform vec3 eye,strike;
uniform sampler2D transmitted;
uniform vec2 size;
out vec4 color;
#include "corner.glsl"
void main(){
    if(strike.x>=0. && st.x>.029) discard;
    ivec2 pixel=clamp(ivec2(gl_FragCoord.xy),ivec2(0),ivec2(size)-1);
    vec3 through=texelFetch(transmitted,pixel,0).rgb;
    color=vec4(cornerLight(through,st,normalize(facing),normalize(eye-world)),1.);
}
