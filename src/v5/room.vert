#version 330
in vec3 pos, normal, tint;
in vec2 coord;
in float material, part;
uniform mat4 vp;
uniform vec2 offset;
uniform vec3 hinge;
uniform vec4 motion;
uniform float doorAngle;
out vec3 world, facing, albedo;
out vec2 st;
flat out int kind;
mat2 swivel(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}
void main(){
    vec3 p=pos,n=normal;
    st=coord; albedo=tint; kind=int(material+.5);
    if(part>3.5){
        vec2 pin=vec2(1.694,-2.865);
        p.xz=pin+swivel(doorAngle)*(p.xz-pin);
        n.xz=swivel(doorAngle)*n.xz;
    }else if(part>1.5){
        float side=part<2.5?-1.:1., hem=coord.y*coord.y*(.32+.68*coord.x);
        float breeze=.018*sin(motion.w*1.14+side+coord.x*3.5)+motion.z;
        p.x+=side*hem*breeze;
        p.z+=hem*(.39*breeze+.011*sin(motion.w*1.56-coord.y*3.+side));
        p.y+=hem*abs(breeze)*.16; n.x-=side*hem*breeze*.65;
    }else if(part>.5){
        p.xz=hinge.xz+swivel(motion.x)*(p.xz-hinge.xz);
        n.xz=swivel(motion.x)*n.xz;
        p.x+=motion.y*clamp((hinge.x-pos.x)/1.54,0.,1.);
    }
    if(kind==15)p.x+=.046*sin(p.z*1.4+motion.w*1.28+p.x*.7)*max(p.y+2.49,0.);
    world=p;facing=n;
    gl_Position=vp*vec4(p,1.);gl_Position.xy+=offset*gl_Position.w;
}
