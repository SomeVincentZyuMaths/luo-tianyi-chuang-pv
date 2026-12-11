#version 330
uniform mat4 inverseVP;
uniform vec3 eye;
uniform vec2 offset,size;
uniform int location;
uniform float clock;
uniform sampler2D paper;
out vec4 color;
#include "celestial.glsl"
float veil(vec2 p){return texture(paper,p/8.).g-.5;}
void main(){
    vec4 h=inverseVP*vec4(gl_FragCoord.xy/size*2.-1.-offset,1.,1.);
    vec3 ray=normalize(h.xyz/h.w-eye);
    vec3 c=stars(ray);
    if(location==13){
        c=c*vec3(.82,.91,.97)+vec3(.021,.023,.040);
    }else{
        float alt=asin(clamp(ray.y,-1.,1.)), az=atan(ray.x,ray.z);
        float nearHorizon=exp(-pow((alt-.017)/.19,2.));
        float coast=location==15?1.:0.;
        vec2 sheet=ray.xz/(max(.08,abs(ray.y+.10)))*.52;
        float bank=veil(sheet*.71+vec2(clock*.002,0.))+.42*veil(sheet*2.7);
        vec3 haze=mix(vec3(.268,.241,.315),vec3(.372,.310,.394),coast)+bank*vec3(.045,.038,.055);
        c=c*vec3(.70,.77,.88)+vec3(.015,.017,.041);
        c=mix(c,haze,nearHorizon*.87);
        float b=.035+.012*sin(az*5.+.4)+.008*sin(az*13.)+.009*bank;
        c=mix(c,vec3(.170,.163,.239),(.28+.39*coast)*(1.-smoothstep(b-.007,b+.009,alt)));
        if(location==15){
            vec3 moon=normalize(vec3(.28,.172,1.));
            float d=length(ray-moon),aa=max(fwidth(d),.00015);
            vec2 q=vec2(dot(ray-moon,normalize(cross(vec3(0.,1.,0.),moon))),ray.y-moon.y)/.0106;
            float disk=1.-smoothstep(.0106-aa,.0106+aa,d);
            float lit=1.-smoothstep(.91,1.04,length(q-vec2(.45,-.16)));
            c=mix(c,vec3(.41,.39,.48)+vec3(.62,.53,.37)*(1.-lit),disk);
            c+=vec3(.089,.073,.083)*exp(-d*44.);
        }
    }
    color=vec4(c,1.);
}
