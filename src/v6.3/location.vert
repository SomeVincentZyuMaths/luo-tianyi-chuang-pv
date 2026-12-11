#version 330
in vec3 pos,normal,tint;
in vec2 uv;
in float material,seed;
uniform mat4 vp;
uniform vec2 offset;
uniform float clock;
out vec3 world,norm,base;
out vec2 st;
flat out int kind;
#include "waves.glsl"
void main(){
    world=pos;norm=normal;base=tint;st=uv;kind=int(material+.5);
    if(seed>.5){
        vec3 axis=seed<1.5?normalize(vec3(.96,.18,.16)):seed<2.5?normalize(vec3(.43,.83,-.38)):normalize(vec3(.107,.300,.057));
        float t=clock-12.23;
        float a=seed<1.5?.114*sin(t*.54-.38):seed<2.5?-.105*sin(t*.57+.42):t*.096;
        vec3 pivot=vec3(-.34,.873,.04),q=world-pivot;
        world=pivot+q*cos(a)+cross(axis,q)*sin(a)+axis*dot(axis,q)*(1.-cos(a));
        norm=norm*cos(a)+cross(axis,norm)*sin(a)+axis*dot(axis,norm)*(1.-cos(a));
    }
    if(kind==14){
        vec3 wave=swell(pos.xz,clock);
        world.y+=wave.x;norm=normalize(vec3(-wave.y,1.,-wave.z));
    }
    gl_Position=vp*vec4(world,1.);
    gl_Position.xy+=offset*gl_Position.w;
}
