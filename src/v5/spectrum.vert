#version 330
in vec2 corner;
in float level;
out float volume;
void main(){
    float height=1.5+22.*pow(level,1.62);
    vec2 p=vec2(104.+float(gl_InstanceID)*5.6+corner.x*2.55,975.+(corner.y-.71)*height);
    gl_Position=vec4(p/vec2(960.,-540.)+vec2(-1.,1.),0.,1.);
    volume=level;
}
