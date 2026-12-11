#version 330
in vec2 in_pos;
out vec2 uv;
void main(){gl_Position=vec4(in_pos,0.0,1.0);uv=vec2(in_pos.x*.5+.5,.5-in_pos.y*.5);}
