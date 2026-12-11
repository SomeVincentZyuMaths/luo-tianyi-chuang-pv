#version 330
in vec3 world, facing;
in vec2 st;
uniform vec3 eye;
uniform vec3 strike; // time after impact, signed rebound, attack envelope
out vec4 color;
void main(){
    vec3 v=normalize(eye-world), n=normalize(facing);
    vec2 q=st;
    float coupling=mix(.14,1.,smoothstep(-.06,.03,q.x));
    float attack=strike.z*coupling;
    float radius=length((q-vec2(.34,-.075))*vec2(.91,1.13));
    float front=radius-max(strike.x,0.)*2.72;
    float flex=exp(-front*front/.030)*attack;
    n.x+=.12*strike.y*coupling+.09*flex*(q.x-.34);
    n.y+=.038*strike.y*coupling-.054*flex*q.y;
    n=normalize(n);
    vec3 r=reflect(-v,n);
    float fres=pow(clamp(1.-abs(dot(n,v)),0.,1.),2.2);
    float drift=q.x+.39*q.y-2.30*r.x+.58*r.y+.036*sin(q.y*3.2);
    float band=smoothstep(.23,.43,drift)*(1.-smoothstep(.77,1.08,drift));
    float glint=exp(-pow((drift-.292)/.057,2.));
    float edge=exp(-pow((drift-.258)/.011,2.));
    float rake=exp(-pow((drift+1.02)/.17,2.));
    float cloud=exp(-pow((drift-.64)/.149,2.));
    float alpha=.039+.21*fres+(.145+.27*attack)*band+.073*glint+(.050+.085*attack)*edge+.058*rake;
    alpha+=.20*flex*(.35+.65*band);
    vec3 tint=mix(vec3(.43,.44,.58),vec3(.83,.83,.80),
        clamp(.22+.46*band+.29*glint+.35*flex,0.,1.));
    tint=mix(tint,vec3(.40,.44,.62),cloud*(.48+.36*attack));
    color=vec4(tint,alpha);
}
