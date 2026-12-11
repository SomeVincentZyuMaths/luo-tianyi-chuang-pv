#version 330
uniform sampler2D reflectance,normals;
uniform float radius;
in vec2 uv;
in vec3 location;
out vec4 color;
void main(){
    vec3 normal=normalize(texture(normals,uv).rgb*2.-1.);
    vec3 soil=texture(reflectance,uv).rgb;
    float rock=clamp((dot(soil,vec3(.27,.59,.14))-.36)*1.57+.16,.12,1.07);
    vec3 sun=normalize(vec3(-.73,.36,.58));
    float incidence=max(0.,dot(normal,sun));
    vec3 view=normalize(vec3(0.,0.,1.)-radius*location);
    float emergence=clamp(dot(normal,view),.035,1.);
    float scatter=2.*incidence/(incidence+emergence+.065);
    float light=mix(pow(incidence,.72),min(scatter,1.18),.49);
    float day=smoothstep(-.014,.078,dot(normal,sun));
    vec3 earthshine=vec3(.115,.128,.183)*(.52+.52*rock);
    vec3 regolith=rock*vec3(1.14,1.075,.955)+(soil-vec3(dot(soil,vec3(.27,.59,.14))))*.26;
    color=vec4(earthshine+regolith*(.055*day+.985*light),1.);
}
