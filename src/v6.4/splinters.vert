#version 330
in vec3 pos,normal,pivot,velocity,spin;
in vec2 paneUV;
in float distanceToEdge,cutFace,seed,mobile;
uniform mat4 vp;
uniform vec2 offset;
uniform vec3 hinge;
uniform vec2 sash,releaseSash;
uniform float elapsed;
out vec3 world,facing;
out vec2 st;
out float boundary;
flat out float side,grain,loose;
mat2 turn(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
mat2 hingeTurn(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}
void main(){
    float radius=length(pivot.xy-vec2(.61,.185));
    float t=max(elapsed-.018-radius/6.6-seed*.027,0.);
    // Initial impulse, then suspended time during the instrumental camera pass.
    float travel=.69*log(1.+2.05*t)+.040*t;
    vec2 joint=mix(sash,releaseSash,mobile);
    vec3 base=pivot;
    base.xz=hinge.xz+hingeTurn(joint.x)*(base.xz-hinge.xz);
    base.x+=joint.y*clamp((hinge.x-pivot.x)/1.54,0.,1.);
    vec3 p=pos-pivot,n=normal;
    p.xz=hingeTurn(joint.x)*p.xz;n.xz=hingeTurn(joint.x)*n.xz;
    vec3 angle=spin*(travel+.12*(1.-exp(-t*2.4)))*mobile;
    p.xy=turn(angle.z)*p.xy;n.xy=turn(angle.z)*n.xy;
    p.yz=turn(angle.x)*p.yz;n.yz=turn(angle.x)*n.yz;
    p.xz=turn(angle.y)*p.xz;n.xz=turn(angle.y)*n.xz;
    world=base+p+mobile*(velocity*travel-vec3(0.,.092*travel*travel,0.));
    facing=n;st=paneUV;boundary=distanceToEdge;side=cutFace;grain=seed;loose=mobile;
    gl_Position=vp*vec4(world,1.);gl_Position.xy+=offset*gl_Position.w;
}
