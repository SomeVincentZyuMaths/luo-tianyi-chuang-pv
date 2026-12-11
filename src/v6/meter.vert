#version 330
in vec2 corner;
in float amplitude;
uniform mat4 vp;
uniform vec2 offset,origin;
// Bin spacing, stroke width, quiet height and audio-driven height in scene units.
uniform vec4 barSize;
uniform float direction;
out float level;
void main(){
    float x=origin.x+float(gl_InstanceID)*barSize.x+corner.x*barSize.y;
    float y=origin.y+(corner.y-.42)*(barSize.z+barSize.w*pow(amplitude,1.65));
    vec3 at=vec3(-direction*x,y+.027*x*x,direction*.17);
    gl_Position=vp*vec4(at,1.);gl_Position.xy+=offset*gl_Position.w;
    level=amplitude;
}
