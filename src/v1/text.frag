#version 330
uniform sampler2D fonts;
in vec2 at;in vec2 loc;in vec4 ink;in vec4 light;in vec4 ctl;
out vec4 frag;
void main(){
 float a=texture(fonts,at).r;
 float s=(ctl.z>.5)?loc.y:loc.x;
 float w=1.-smoothstep(ctl.x-.06,ctl.x+.06,s);
 vec3 color=mix(ink.rgb,light.rgb,w);
 color+=vec3(.075,.063,.038)*exp(-12.*abs(ctl.x-s))*ctl.y;
 frag=vec4(color,a*ink.a);
}
