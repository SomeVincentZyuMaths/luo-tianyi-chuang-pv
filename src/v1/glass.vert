#version 330
in vec2 origin;in vec2 center;in vec4 props;in float edge;
uniform float clock; uniform float beat;
out vec2 original;out vec2 vloc;out float ed;out float id;out float face;out float travels;
const vec2 hit=vec2(1.015,.464);
void main(){
 float dist=length(center-hit);float delay=dist*.79+props.x*.40;
 float progress=clamp((clock-3.62-delay)/8.2,0.,1.65);
 float a=progress*(props.y*2.-1.)*(2.3+props.w*3.);
 float tilt=progress*(props.z-.5)*4.6;
 vec2 local=origin-center;
 mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
 vec2 o=rot*vec2(local.x*cos(tilt),local.y);
 vec2 direction=normalize(center-hit+vec2(.012,.017));
 float speed=.53+props.x*1.1;
 vec2 shift=direction*progress*progress*speed+vec2(sin(props.w*8.+clock*.33)*.017*progress,-.074*progress);
 vec2 p=center+o*(1.+.19*progress)+shift;
 gl_Position=vec4(p.x/1.7777778*2.-1.,1.-p.y*2.,0,1);
 original=origin;vloc=local;ed=edge;id=props.x;face=cos(tilt);travels=progress;
}
