#version 330
in vec3 pos,normal,tint;
in vec2 coord;
in float material,part;
uniform mat4 vp;
uniform vec2 offset;
uniform vec3 hinge;
uniform vec4 motion;
uniform float doorAngle;
out vec3 world,facing,albedo;
out vec2 st;
flat out int kind;
mat2 swivel(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}
#include "cloth.glsl"
void main(){
    vec3 p=pos,n=normal;
    st=coord; albedo=tint;kind=int(material+.5);
    if(part>3.5){
        vec2 pin=vec2(1.694,-2.865);
        p.xz=pin+swivel(doorAngle)*(p.xz-pin);n.xz=swivel(doorAngle)*n.xz;
    }else if(part>1.5){
        float side=part<2.5?-1.:1.;
        vec3 delta=air(st,side);
        vec3 dx=(air(st+vec2(.001,0.),side)-delta)/(-side*.66*.001);
        vec3 dy=(air(st+vec2(0.,.001),side)-delta)/(-2.586*.001);
        mat3 J=mat3(vec3(1.,0.,0.)+dx,vec3(0.,1.,0.)+dy,vec3(0.,0.,1.));
        n=normalize(transpose(inverse(J))*n);
        p+=delta;
    }else if(part>.5){
        p.xz=hinge.xz+swivel(motion.x)*(p.xz-hinge.xz);n.xz=swivel(motion.x)*n.xz;
        p.x+=motion.y*clamp((hinge.x-pos.x)/1.54,0.,1.);
    }
    world=p;facing=n;
    gl_Position=vp*vec4(p,1.);gl_Position.xy+=offset*gl_Position.w;
}
