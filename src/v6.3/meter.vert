#version 330
in vec2 corner;
in float amplitude;
uniform mat4 vp;
uniform vec2 offset,origin;
uniform vec4 barSize;
uniform vec3 anchor,axisR,axisU,axisF;
uniform float unit;
out vec2 ink;
flat out vec2 halfSize;
out float level;
void main(){
    float h=barSize.z+barSize.w*pow(amplitude,1.50);
    halfSize=.5*vec2(barSize.y,h);
    ink=(corner-.5)*(2.*halfSize+vec2(.037));
    float x=origin.x+(float(gl_InstanceID)-15.5)*barSize.x+ink.x;
    // Same cylindrical surface and optical baseline as the main vocal lettering.
    float a=x/8.2,bow=8.2*(1.-cos(a));
    float y=origin.y+.49*bow+.031*x+ink.y+.07*h;
    vec3 p=anchor+unit*(axisR*(8.2*sin(a))+axisU*y+axisF*bow);
    gl_Position=vp*vec4(p,1.);gl_Position.xy+=offset*gl_Position.w;
    level=amplitude;
}
