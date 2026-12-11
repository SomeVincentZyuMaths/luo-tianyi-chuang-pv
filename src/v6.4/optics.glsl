// Near-normal reflections are directionally lit. The transmitted ink remains readable in the darks.
vec3 paneLight(vec3 world,vec3 n,vec2 st,vec3 view,vec3 through,float grain,float airborne){
    vec3 mirror=reflect(-view,n);
    vec3 night=stars(mirror);
    float front=clamp(abs(dot(n,view)),0.,1.);
    float fresnel=.055+.69*pow(1.-front,3.4);
    float exterior=smoothstep(-.19,.24,mirror.z);
    vec2 q=mirror.xy/max(.32,abs(mirror.z));
    float glow=exp(-dot((q-vec2(-.45,.30))*vec2(1.1,2.2),(q-vec2(-.45,.30))*vec2(1.1,2.2)));
    // Warm practical in the room and a mullioned patch of reflected light on the opposite wall.
    vec2 r=q-vec2(.23,.18);
    float top=.39-.16*r.x*r.x;
    float arch=smoothstep(-.17,.095,min(min(.56-abs(r.x),r.y+.33),top-r.y));
    arch*=.44+.56*smoothstep(.011,.085,abs(r.x+.08));
    float swath=dot(mirror,normalize(vec3(-.61,.37,.70)))+.062*st.x-.031*st.y;
    float ribbon=exp(-pow((swath-.69)/.12,2.));
    float ceiling=exp(-pow((r.y+.35+r.x*.24)/.15,2.));
    vec3 inside=vec3(.135,.117,.170)+vec3(.56,.365,.218)*arch+vec3(.14,.12,.16)*ceiling;
    vec3 outside=vec3(.047,.062,.102)+night*1.28+vec3(.17,.219,.295)*ribbon;
    vec3 moon=normalize(vec3(.445,.427,1.));
    float m=length(mirror-moon);
    outside+=vec3(.44,.48,.58)*exp(-m*30.)+vec3(.78,.76,.68)*(1.-smoothstep(.010,.019,m));
    vec3 env=mix(inside,outside,exterior);
    float pane=.09+.043*ribbon+.042*glow;
    float brightInterior=exterior*smoothstep(.28,.73,dot(through,vec3(.21,.72,.07)))*(1.-airborne);
    float reflection=clamp(fresnel+pane+airborne*(.22+.17*grain),0.,.91)*(1.-.26*brightInterior);
    float skim=exp(-pow((st.x*.42+st.y*.26+mirror.x*1.51-mirror.y*.96+.23)/.42,2.));
    vec3 c=mix(through*vec3(.955,.974,.997),env,reflection);
    c+=vec3(.025,.031,.046)*skim*(.48+fresnel)+vec3(.013,.016,.022)*ribbon;
    c+=night*exterior*(.082+.052*skim)*(1.-.64*brightInterior);
    return c;
}
