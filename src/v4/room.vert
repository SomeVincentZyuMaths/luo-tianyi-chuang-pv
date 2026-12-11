#version 330
in vec3 pos, normal, tint;
in vec2 coord;
in float material, part;
uniform mat4 vp;
uniform vec2 offset;
uniform vec3 hinge;
uniform vec4 motion; // yaw, free-edge flex, delayed curtain sway, song clock
out vec3 world, facing, albedo;
out vec2 st;
flat out int kind;
void main(){
    vec3 p=pos, n=normal;
    st=coord; albedo=tint; kind=int(material+.5);
    if(part>.5 && part<1.5){
        float c=cos(motion.x), s=sin(motion.x);
        mat2 swivel=mat2(c,-s,s,c);
        p.xz=hinge.xz+swivel*(p.xz-hinge.xz);
        n.xz=swivel*n.xz;
        p.x+=motion.y*clamp((hinge.x-pos.x)/1.54,0.,1.);
    }else if(part>1.5){
        float side=part<2.5?-1.:1.;
        float hem=coord.y*coord.y*(.32+.68*coord.x);
        float breeze=.012*sin(motion.w*1.14+side+coord.x*3.5)+motion.z;
        p.x+=side*hem*breeze;
        p.z+=hem*(.39*breeze+.011*sin(motion.w*1.56-coord.y*3.+side));
        p.y+=hem*abs(breeze)*.16;
        n.x-=side*hem*breeze*.65;
    }
    world=p; facing=n;
    gl_Position=vp*vec4(p,1.);
    gl_Position.xy+=offset*gl_Position.w;
}
