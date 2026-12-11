#version 330
in vec2 stroke;
flat in vec4 style;
flat in float gainAt;
uniform float warm,opacity;
out vec4 color;
void main(){
    float outside=max(max(-stroke.x,stroke.x-style.x),0.);
    float line=length(vec2(outside,stroke.y));
    float point=distance(stroke,vec2(style.x,0.));
    float edge=min(line-style.y,point-style.y*style.z);
    float ink=1.-smoothstep(-.58,.63,edge);
    float halo=exp(-max(0.,edge)*1.07);
    vec3 lead=mix(vec3(.78,.96,1.),vec3(.060,.24,.28),warm);
    vec3 backing=mix(vec3(1.,.72,.50),vec3(.54,.24,.13),warm);
    vec3 pigment=mix(lead,backing,style.w);
    color=vec4(pigment,opacity*gainAt*(.84*ink+.14*halo));
}
