#version 330
in float volume;
uniform sampler2D scene;
uniform vec2 size;
uniform float opacity;
out vec4 color;
void main(){
    float l=dot(texture(scene,gl_FragCoord.xy/size).rgb,vec3(.213,.715,.072));
    vec3 ink=mix(vec3(.84,.74,.70),vec3(.72,.86,.82),volume);
    ink=mix(ink,vec3(.30,.22,.29),smoothstep(.35,.64,l));
    color=vec4(ink,opacity*(.42+.38*volume));
}
