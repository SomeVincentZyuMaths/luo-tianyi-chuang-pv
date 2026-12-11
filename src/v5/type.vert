#version 330
in vec2 pos,st,span;
in float across;
uniform vec2 centerPx,pivot;
uniform vec4 plane;
out vec2 uv,timing;
out float sweep;
void main(){
    vec2 q=pos-pivot;
    float z=plane.x+.00083*q.x*sin(plane.y);
    q.x*=cos(plane.y);
    vec2 nd=(centerPx-vec2(960.,540.)+q)/vec2(960.,-540.);
    const float near=.068,far=9.;
    gl_Position=vec4(nd,((far+near)*z-2.*far*near)/(far-near),z);
    uv=st;timing=span;sweep=across;
}
