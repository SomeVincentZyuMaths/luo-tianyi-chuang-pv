#version 330
in vec2 in_pos;
in vec4 box; in vec4 atlas; in vec4 base; in vec4 lit; in vec4 state;
out vec2 at;out vec2 loc;out vec4 ink;out vec4 light;out vec4 ctl;
void main(){
 vec2 pos=box.xy+in_pos*box.zw;
 gl_Position=vec4(pos.x/960.-1.,1.-pos.y/540.,0.,1.);
 at=atlas.xy+in_pos*atlas.zw;loc=in_pos;ink=base;light=lit;ctl=state;
}
