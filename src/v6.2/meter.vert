#version 330
in vec2 corner;
in float amplitude;
uniform mat4 vp;
uniform vec2 offset,origin;
uniform vec4 barSize;
uniform float direction;
out vec2 ink;
flat out vec2 halfSize;
out float level;
void main(){
    float width=barSize.y, height=barSize.z+barSize.w*pow(amplitude,1.65);
    halfSize=.5*vec2(width,height);
    ink=(corner-.5)*(2.*halfSize+vec2(.006));
    float x=origin.x+float(gl_InstanceID)*barSize.x+.5*width+ink.x;
    float y=origin.y+.08*height+ink.y;
    vec3 at=vec3(-direction*x,y+.027*x*x,direction*.17);
    gl_Position=vp*vec4(at,1.);gl_Position.xy+=offset*gl_Position.w;
    level=amplitude;
}
