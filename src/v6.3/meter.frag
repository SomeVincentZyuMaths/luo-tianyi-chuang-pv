#version 330
in vec2 ink;
flat in vec2 halfSize;
in float level;
uniform float direction,opacity;
out vec4 color;
void main(){
    float radius=min(halfSize.x,halfSize.y);
    vec2 q=abs(ink)-halfSize+radius;
    float d=length(max(q,0.))+min(max(q.x,q.y),0.)-radius;
    float aa=max(.001,.64*fwidth(d));
    vec3 pigment=direction>0.?vec3(.61,.84,.88):vec3(.125,.326,.345);
    color=vec4(pigment,opacity*(.50+.32*level)*(1.-smoothstep(-aa,aa,d)));
}
