#version 330
uniform sampler2D atlas;
uniform float clock,warm,alpha,role;
in vec2 uv,surface;
in vec3 vocal;
out vec4 color;
void main(){
    vec3 m=texture(atlas,uv).rgb;
    float phase=clamp((clock-vocal.x)/max(.004,vocal.y-vocal.x),-.15,1.15);
    float lit=1.-smoothstep(phase-.075,phase+.075,vocal.z);
    vec3 body=mix(mix(vec3(.71,.79,.92),vec3(.93,1.,.995),lit),
                  mix(vec3(.20,.29,.35),vec3(.065,.235,.26),lit),warm);
    float a=smoothstep(.09,.93,m.r)*.96;
    vec2 shift=dFdx(uv)*.92;
    float fringe=texture(atlas,uv+shift).r-texture(atlas,uv-shift).r;
    vec3 edge=mix(vec3(.52,.79,.96),vec3(.33,.62,.62),warm);
    if(role>.5 && role<1.5){
        float wash=.5+.5*sin(surface.x*1.2+surface.y*2.1+clock*.31);
        body=mix(mix(vec3(.30,.55,.94),vec3(.49,.88,.92),wash),
                 mix(vec3(.17,.55,.57),vec3(.39,.65,.67),wash),warm);
        float scan=.96+.04*cos(surface.y*178.);
        float rim=clamp(m.r-m.g,0.,1.);
        a=(.25+.18*wash)*mix(m.r,m.g,.43)*scan+.11*rim;
        edge=body;
    }
    float halo=m.g*(1.-m.r)*mix(.52,.23,warm);
    float shade=m.b*(1.-m.r)*mix(.68,.14,warm);
    if(role>.5 && role<1.5){halo*=.40; shade=0.;}
    vec3 ink=body*a+edge*halo+vec3(.065,.069,.15)*shade;
    float opacity=a+halo+shade;
    color=vec4(ink/max(.0001,opacity)+vec3(.060,-.012,-.085)*fringe,clamp(opacity,0.,1.)*alpha);
}
