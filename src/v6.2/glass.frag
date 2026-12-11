#version 330
in vec3 world,facing;
in vec2 st;
uniform vec3 eye,strike;
uniform sampler2D transmitted,paper;
uniform vec2 size;
out vec4 color;
#include "celestial.glsl"
void main(){
    vec3 v=normalize(eye-world),n=faceforward(normalize(facing),-v,normalize(facing));
    float bow=sin(2.55*st.x+3.40*st.y)+.31*sin(7.5*st.x-3.2*st.y);
    vec2 delta=(st-vec2(.34,-.04))*vec2(.96,1.07);
    float wave=exp(-pow((length(delta)-max(0.,strike.x)*2.69)/.115,2.))*strike.z;
    n=normalize(n+vec3(.0036*bow,.0042*cos(4.*st.x-2.8*st.y),0.)+
                vec3(wave*delta*.17+vec2(.086,.021)*strike.y,0.));
    vec3 mirror=reflect(-v,n);
    float graze=pow(1.-clamp(abs(dot(v,n)),0.,1.),3.0);
    vec2 uv=gl_FragCoord.xy/size;
    vec2 bend=(vec2(.73*bow+.38*n.x,.63*cos(st.x*5.+st.y)+.38*n.y)
               +vec2(6.,-3.5)*wave+vec2(7.,2.)*strike.y)/vec2(1920.,1080.);
    vec3 through=texture(transmitted,uv+bend).rgb;
    through.r=texture(transmitted,uv+bend*1.21).r;
    through.b=texture(transmitted,uv+bend*.75).b;
    float outside=smoothstep(-.06,.15,eye.z-world.z);
    float rake=st.x*.42+st.y*.18+mirror.x*1.72-mirror.y*.91;
    float soft=exp(-pow((rake+.27)/.49,2.));
    vec3 night=stars(mirror)*vec3(.91,.95,1.08);
    vec3 room=mix(vec3(.177,.150,.219),vec3(.66,.54,.45),exp(-pow((rake-.57)/.34,2.)));
    float light=dot(through,vec3(.21,.72,.07));
    float rim=exp(-min(abs(st.x+.012),abs(st.x-.039))*28.);
    float f=.039+.40*graze+.037*soft+.021*rim;
    vec3 c=mix(through*vec3(.984,.991,1.),mix(room,night,outside),f);
    c+=night*outside*(.100+.074*soft)*(1.-.64*smoothstep(.28,.76,light));
    c+=vec3(.041,.053,.078)*soft*(.28+graze)+vec3(.25,.32,.43)*wave*(.42+.58*soft);
    float polish=texture(paper,st*vec2(.73,.31)).g-.5;
    c+=vec3(.007,.008,.010)*polish*(soft+.24*rim);
    color=vec4(c,1.);
}
