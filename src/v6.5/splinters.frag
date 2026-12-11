#version 330
in vec3 world,facing;
in vec2 st;
in float boundary;
flat in float side,grain,loose;
uniform vec3 eye;
uniform vec2 size;
uniform float elapsed;
uniform sampler2D transmitted;
out vec4 color;
#include "corner.glsl"
void main(){
    float arrival=elapsed-length(st-vec2(.61,.185))/7.2;
    float crack=smoothstep(-.008,.019,arrival);
    if(side>.5 && crack<.01) discard;
    float released=loose*smoothstep(.035,.40,arrival);
    vec3 v=normalize(eye-world),n=faceforward(normalize(facing),-v,normalize(facing));
    ivec2 pixel=clamp(ivec2(gl_FragCoord.xy),ivec2(0),ivec2(size)-1);
    vec3 through=texelFetch(transmitted,pixel,0).rgb;
    vec3 face=cornerLight(through,st,n,v);
    vec3 ray=reflect(-v,n);
    float skim=1.-clamp(abs(dot(v,n)),0.,1.);
    // A tumbling plane intercepts two broad studio lights. Its transmitted stars stay registered.
    float cool=smoothstep(.64,.94,dot(ray,normalize(vec3(-.38,.78,.50))));
    float warm=smoothstep(.69,.965,dot(ray,normalize(vec3(.24,.33,-.91))));
    float frost=(1.-smoothstep(.0010,.006+clamp(fwidth(boundary),.00012,.009),boundary))*crack;
    float edge=(1.-smoothstep(.00055,.00135+clamp(fwidth(boundary),.00012,.016),boundary))*crack;
    float flash=exp(-max(arrival,0.)*6.8);
    vec3 source=mix(vec3(.095,.13,.19),vec3(.76,.60,.42),warm);
    source+=vec3(.24,.31,.37)*cool;
    float coat=.075+.14*skim*skim+.16*warm+.10*cool;
    face=mix(face,source,coat*released);
    vec3 rim=mix(vec3(.23,.34,.40),vec3(.75,.81,.83),clamp(.18+.36*cool+.33*warm+.38*flash,0.,1.));
    face+=frost*vec3(.027,.037,.045)*(.54+.46*grain);
    face=mix(face,rim,edge*(.31+.40*flash+.15*skim));
    if(side>.5) face=mix(through*.70,rim,.54+.22*skim);
    color=vec4(face,1.);
}
