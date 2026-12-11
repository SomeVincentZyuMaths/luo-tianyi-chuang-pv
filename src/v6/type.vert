#version 330
in vec2 local,coord;
in vec3 timing;
uniform mat4 vp;
uniform vec2 offset;
uniform vec3 anchor,axisR,axisU,axisF;
uniform float letterSize,role,echoBend,lyricSlant;
out vec2 uv,surface;
out vec3 vocal;
void main(){
    vec2 q=local*letterSize;
    bool echo=role>.5 && role<1.5;
    float radius=letterSize*(echo?3.55:8.2);
    float angle=q.x/radius;
    float bow=radius*(1.-cos(angle));
    float rise=.49*bow+.031*q.x;
    float bend=echo?echoBend:1.;
    float slant=role<.5?lyricSlant:.018;
    float along=mix(q.x,sin(angle)*radius,bend);
    vec3 world=anchor+axisR*(along+slant*q.y)+axisU*(q.y+rise*bend)+axisF*(bow*bend);
    gl_Position=vp*vec4(world,1.);gl_Position.xy+=offset*gl_Position.w;
    uv=coord;vocal=timing;surface=local;
}
