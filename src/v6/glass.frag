#version 330
in vec3 world,facing;
in vec2 st;
uniform vec3 eye,strike;
uniform sampler2D transmitted,paper;
uniform vec2 size;
out vec4 color;
#include "celestial.glsl"
float field(vec2 p){return texture(paper,p/8.).g-.5;}
void main(){
    vec3 v=normalize(eye-world),n=normalize(facing);
    n=faceforward(n,-v,n);
    float body=sin(2.8*st.x+4.1*st.y)+.34*sin(7.5*st.x-3.2*st.y);
    float radius=length((st-vec2(.34,-.04))*vec2(.96,1.07));
    float wave=exp(-pow((radius-max(0.,strike.x)*2.69)/.115,2.))*strike.z;
    n.xy+=vec2(.0040*body,.0046*cos(4.*st.x-2.8*st.y));
    n.xy+=wave*(st-vec2(.34,-.04))*.17+vec2(.086,.021)*strike.y;
    n=normalize(n);
    vec3 reflected=reflect(-v,n);
    vec2 uv=gl_FragCoord.xy/size;
    float edge=pow(1.-abs(dot(v,n)),2.8);
    vec2 bend=vec2(.78*body+.4*n.x,.66*cos(st.x*5.+st.y)+.4*n.y);
    bend+=vec2(6.,-3.5)*wave+vec2(7.,2.)*strike.y;
    bend/=vec2(1920.,1080.);
    vec3 through=texture(transmitted,uv+bend).rgb;
    through.r=texture(transmitted,uv+bend*1.24).r;
    through.b=texture(transmitted,uv+bend*.72).b;
    float rake=st.x*.47+st.y*.18+reflected.x*1.72-reflected.y*.91;
    float tint=exp(-pow((rake+.27)/.47,2.));
    float paneEdge=exp(-min(abs(st.x+.012),abs(st.x-.039))*24.);
    float outside=smoothstep(-.04,.16,eye.z-world.z);
    vec3 cool=stars(reflected)*vec3(.82,.92,1.12);
    vec3 warm=mix(vec3(.185,.152,.226),vec3(.64,.51,.43),exp(-pow((rake-.58)/.33,2.)));
    vec3 reflection=mix(warm,cool,outside);
    float f=.041+.30*edge+.048*tint+.032*paneEdge;
    vec3 c=mix(through*vec3(.981,.987,1.0),reflection,f);
    c+=outside*(.125+.098*tint)*cool;
    c+=vec3(.068,.079,.118)*tint*(.30+edge);
    c+=vec3(.25,.32,.43)*wave*(.42+.58*tint);
    c+=vec3(.010,.009,.013)*field(st*vec2(6.,2.6))*tint;
    color=vec4(c,1.);
}
