#version 330
in vec3 world,facing;
in vec2 st;
uniform vec3 eye,strike;
uniform sampler2D transmitted,paper;
uniform vec2 size;
out vec4 color;
#include "catalog"
#include "optics"
void main(){
    if(strike.x>=0. && st.x>.029) discard;
    vec3 view=normalize(eye-world),n=faceforward(normalize(facing),-view,normalize(facing));
    float bow=sin(2.55*st.x+3.40*st.y)+.31*sin(7.5*st.x-3.2*st.y);
    float emboss=texture(paper,st*vec2(.73,.31)).g-.5;
    n=normalize(n+vec3(.0051*bow,.0049*cos(4.*st.x-2.8*st.y),0.));
    vec2 uv=gl_FragCoord.xy/size;
    vec2 bend=(vec2(1.03*bow+.5*n.x,.78*cos(st.x*5.+st.y)+.49*n.y)+vec2(2.,.7)*strike.y)/vec2(1920.,1080.);
    vec3 through=texture(transmitted,uv+bend).rgb;
    through.r=texture(transmitted,uv+1.24*bend).r;
    through.b=texture(transmitted,uv+.80*bend).b;
    vec3 c=paneLight(world,n,st,view,through,.0,.0);
    float rim=min(min(abs(st.x+.012),abs(st.x-.039)),min(abs(st.x-1.521),abs(st.x+1.57)));
    c+=vec3(.042,.063,.079)*(1.-smoothstep(.001,.012,rim))+.007*emboss;
    if(any(isnan(c))||any(isinf(c))) c=textureLod(transmitted,uv,0.).rgb*vec3(.96,.98,1.);
    color=vec4(c,1.);
}
