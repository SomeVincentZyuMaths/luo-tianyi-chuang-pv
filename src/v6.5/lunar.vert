#version 330
in vec3 point;
in vec2 coord;
uniform mat4 vp;
uniform vec3 eye,direction;
uniform mat3 basis;
uniform float radius;
uniform vec2 offset;
out vec2 uv;
out vec3 location;
void main(){
    location=point;
    uv=coord;
    vec3 celestial=eye+79.*(direction+radius*(basis*point));
    gl_Position=vp*vec4(celestial,1.);
    gl_Position.xy+=offset*gl_Position.w;
}
