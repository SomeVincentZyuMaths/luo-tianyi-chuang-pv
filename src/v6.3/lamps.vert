#version 330
in vec2 corner;
uniform mat4 vp;
uniform vec3 eye,axisR,axisU;
uniform vec2 offset;
uniform int location;
out vec2 uv;
out float power;
void main(){
    bool coast=location==15;
    vec3 center=coast?vec3(-.78,3.87,5.81):vec3(-1.05,2.565,float(gl_InstanceID-2)*3.75+1.74);
    float radius=coast?.68:.46;
    vec3 v=normalize(eye-center);
    vec3 p=center+normalize(axisR)*corner.x*radius+normalize(axisU)*corner.y*radius+v*(coast?.23:.14);
    gl_Position=vp*vec4(p,1.);gl_Position.xy+=offset*gl_Position.w;
    uv=corner;power=coast?1.:.76;
}
