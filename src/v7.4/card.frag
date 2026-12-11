#version 330
uniform sampler2D windowScene;
uniform float elapsed;
in vec2 uv;
out vec4 color;
void main(){
    vec2 at=vec2(.52,.53)+(uv-vec2(.72,.55))*(.98-.016*elapsed/5.);
    vec3 room=texture(windowScene,clamp(at,vec2(.001),vec2(.999))).rgb;
    float paper=1.-smoothstep(.22,.70,uv.x);
    vec3 night=mix(room*vec3(.80,.83,.94),room*vec3(.26,.28,.40)+vec3(.020,.025,.065),paper*.98);
    night*=1.-.15*smoothstep(.46,.84,distance(uv,vec2(.66,.58)));
    float rise=smoothstep(0.,.34,elapsed);
    color=vec4(mix(vec3(.010,.012,.027),night,rise),1.);
}
