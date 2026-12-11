#version 330
in vec2 ink;
flat in vec2 halfSize;
in float level;
uniform float direction;
out vec4 color;
void main(){
    float r=min(halfSize.x,halfSize.y);
    vec2 q=abs(ink)-(halfSize-r);
    float sdf=length(max(q,0.))+min(max(q.x,q.y),0.)-r;
    float aa=max(.0002,.62*fwidth(sdf));
    float coverage=1.-smoothstep(-aa,aa,sdf);
    vec3 c=direction>0.?vec3(.54,.80,.82):vec3(.15,.355,.36);
    color=vec4(c,(.35+.31*level)*coverage);
}
