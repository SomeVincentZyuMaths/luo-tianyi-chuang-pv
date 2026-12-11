#version 330
uniform mat4 viewProj;
uniform vec3 hinge;
uniform float angle;
uniform float wind;
in vec3 pos, normal, color;
in float material;
out vec3 wp, local, ns, paint;
flat out int kind;
void main(){
    float c=cos(angle),s=sin(angle);
    mat3 rot=mat3(c,0,-s, 0,1,0, s,0,c);
    wp=hinge+rot*(pos-hinge); local=pos; ns=rot*normal;paint=color;
    if(material>12.5){
        float hem=clamp((1.85-pos.y)/1.2,0.,1.);
        wp.z+=wind*hem*hem*(.054+.034*sin(pos.x*15.+wind*2.));
        wp.x+=wind*hem*.023;
    }
    kind=int(material+.5);gl_Position=viewProj*vec4(wp,1);
}
