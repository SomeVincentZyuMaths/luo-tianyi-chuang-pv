#version 330
in vec3 pos,normal,tint,pivot;
in vec2 uv;
in float material,seed,edge;
uniform mat4 vp;
uniform vec2 offset;
uniform float time;
out vec3 world,norm,base;
out vec2 st;
out float boundary;
flat out int kind;
flat out float speck;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
    vec3 p=pos,n=normal;
    kind=int(material+.5); speck=seed;
    if(kind>=40){
        float t=clamp(time-75.86,0.,9.);
        float yaw=(.028+.080*seed)*t*(2.*fract(seed*9.73)-1.);
        float pitch=.055*sin(.36*t+seed*5.)+.014*t*(seed-.4);
        vec3 q=p-pivot;
        q.xz=rot(yaw)*q.xz; n.xz=rot(yaw)*n.xz;
        q.yz=rot(pitch)*q.yz; n.yz=rot(pitch)*n.yz;
        p=pivot+q+vec3(pivot.xy*.010*t,.012*t*(seed-.45));
    }
    world=p; norm=n; base=tint; st=uv; boundary=edge;
    gl_Position=vp*vec4(p,1.);gl_Position.xy+=offset*gl_Position.w;
}
