#version 330
in vec3 world,norm;
in vec2 st;
in float boundary;
flat in int kind;
flat in float speck;
uniform vec3 eye;
uniform vec2 size;
uniform sampler2D behind,paper;
out vec4 color;
#include "celestial.glsl"

void main(){
    vec3 ray=normalize(world-eye), n=faceforward(normalize(norm),ray,normalize(norm));
    vec3 mirror=reflect(ray,n), transmitted=refract(ray,n,.686);
    float fresnel=.035+.72*pow(1.-abs(dot(ray,n)),3.8);
    float grain=texture(paper,(st*vec2(3.,14.)+speck)/8.).g-.5;
    vec2 uv=gl_FragCoord.xy/size;
    vec2 shift=(transmitted.xy-ray.xy)*(.028+.019*speck);
    if(kind!=40)shift*=2.7;
    vec3 view=texture(behind,clamp(uv+shift,.001,.999)).rgb;
    view.r=texture(behind,clamp(uv+shift*1.09,.001,.999)).r;
    view.b=texture(behind,clamp(uv+shift*.91,.001,.999)).b;
    vec3 skyColor=stars(mirror);
    float warm=exp(-pow((mirror.x*.62+mirror.y*.79-.34)/.21,2.))
               *smoothstep(-.90,.56,mirror.z+.22);
    float silver=exp(-pow((mirror.x*.89-mirror.y*.46+.36)/.24,2.));
    float grazing=1.-abs(dot(n,ray));
    float edgeAA=max(.00075,fwidth(boundary));
    float lip=1.-smoothstep(.0004,.0015+edgeAA,boundary);
    vec3 c;
    if(kind==40){
        vec3 ghost=stars(normalize(mix(ray,transmitted,.83)));
        vec3 body=mix(view,ghost,.27+.26*speck)*vec3(.936,.970,1.01);
        // A warm arched opening behind the camera is caught independently by each facet.
        vec2 uvw=mirror.xy/max(.38,abs(mirror.z));
        uvw=mat2(.96,-.28,.28,.96)*uvw-vec2(-.14,.19);
        float head=.50-.20*uvw.x*uvw.x;
        float opening=smoothstep(-.11,.10,min(min(.63-abs(uvw.x),head-uvw.y),uvw.y+.34));
        opening*=.43+.57*smoothstep(.015,.052,abs(uvw.x-.04));
        float pick=.42+.58*smoothstep(.15,.84,speck);
        vec3 reflection=skyColor*1.09+vec3(.32,.181,.166)*warm
                        +vec3(.17,.21,.265)*silver+vec3(.63,.43,.29)*opening*pick;
        c=mix(body,reflection,clamp(fresnel+.20+speck*.19,0.,.91));
        c+=vec3(.018,.025,.032)*(.39+.69*grazing+.64*grain);
        c+=vec3(.19,.23,.265)*lip*(.17+.76*silver+.63*warm);
    }else{
        float illuminated=clamp(.13+.63*silver+.70*warm+.21*grazing+.15*grain,0.,1.);
        c=mix(view*.69,skyColor,.21)+mix(vec3(.055,.070,.098),vec3(.64,.74,.76),illuminated)*.77;
        c+=vec3(.26,.139,.099)*warm;
        if(kind==42)c*=.83+.17*grain;
    }
    color=vec4(c,1.);
}
