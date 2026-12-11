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

vec3 air(vec2 uv,float side){
    float v=uv.y, u=uv.x;
    float breath=.72*sin(motion.w*.84+.51*side-.82*v)
                +.28*sin(motion.w*1.13+1.8*side-.64*v);
    float lower=smoothstep(.55,1.,v), upper=sin(3.14159*clamp(v/.535,0.,1.));
    float weight=(lower+.19*upper*upper)*(.37+.63*u);
    float openWind=clamp(motion.z,-.08,.18);
    return weight*vec3(side*(.011*breath+.095*openWind),
                       .0016*breath*breath, .017*breath+.16*openWind);
}

void main(){
    vec3 p=pos,n=normal;
    st=coord; albedo=tint; kind=int(material+.5);
    if(part>3.5){
        vec2 pin=vec2(1.694,-2.865);
        p.xz=pin+swivel(doorAngle)*(p.xz-pin); n.xz=swivel(doorAngle)*n.xz;
    }else if(part>1.5){
        float side=part<2.5?-1.:1.;
        vec3 d=air(st,side);
        // Inverse-transpose for the small local displacement gradients along x and y.
        vec3 dx=(air(st+vec2(.002,0.),side)-d)/(-side*.66*.002);
        vec3 dy=(air(st+vec2(0.,.002),side)-d)/(-2.586*.002);
        n=normalize(n-vec3(dot(n,dx),dot(n,dy),0.));
        p+=d;
    }else if(part>.5){
        p.xz=hinge.xz+swivel(motion.x)*(p.xz-hinge.xz); n.xz=swivel(motion.x)*n.xz;
        p.x+=motion.y*clamp((hinge.x-pos.x)/1.54,0.,1.);
    }
    world=p;facing=n;
    gl_Position=vp*vec4(p,1.); gl_Position.xy+=offset*gl_Position.w;
}
