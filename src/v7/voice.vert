#version 330
in vec2 corner;
uniform sampler2D scoreImage;
uniform mat4 vp;
uniform int frame;
uniform vec2 offset,size,origin;
uniform vec3 anchor,axisR,axisU,axisF;
uniform float unit,span;
out vec2 stroke;
flat out vec4 style;
flat out float gainAt;
vec4 fetchNote(int i){return texelFetch(scoreImage,ivec2(max(0,i)%1024,max(0,i)/1024),0);}
vec4 at(float x,float midi){
    float a=x/8.2, bow=8.2*(1.-cos(a));
    float y=origin.y-.89+.052*clamp(midi-64.,-21.,19.)+.49*bow+.031*x;
    vec3 p=anchor+unit*(axisR*(8.2*sin(a))+axisU*y+axisF*bow);
    vec4 c=vp*vec4(p,1.);c.xy+=offset*c.w;return c;
}
void main(){
    int lane=gl_InstanceID/72, i=gl_InstanceID%72;
    int first=frame-144+2*i,last=first+2;
    float x=float(i)/72.;
    vec4 n0=fetchNote(first),n1=fetchNote(last);
    vec2 a=lane==0?n0.xy:n0.zw,b=lane==0?n1.xy:n1.zw;
    if(first<0 || min(a.y,b.y)<.01 || abs(a.x-b.x)>6.5){
        gl_Position=vec4(2.,2.,1.,1.);stroke=vec2(0.);style=vec4(0.);gainAt=0.;return;
    }
    vec4 start=at(origin.x+(x-.5)*span,a.x);
    vec4 end=at(origin.x+(x+1./72.-.5)*span,b.x);
    vec2 along=(end.xy/end.w-start.xy/start.w)*size*.5;
    float lengthPx=max(.001,length(along));
    vec2 tangent=along/lengthPx, normal=vec2(-tangent.y,tangent.x);
    float width=(lane==0?1.52:1.19)*clamp(unit*size.y*abs(vp[1][1])/end.w/85.,.77,1.32);
    float bead=i==71?3.0:(abs(a.x-b.x)>.58?1.63:1.);
    float padding=width*max(2.4,bead*2.0);
    float fraction=corner.x*.5+.5;
    vec4 c=mix(start,end,fraction);
    c.xy+=2.*(tangent*corner.x*padding+normal*corner.y*padding)*c.w/size;
    gl_Position=c;
    stroke=vec2(fraction*lengthPx+corner.x*padding,corner.y*padding);
    style=vec4(lengthPx,width,bead,float(lane));
    gainAt=smoothstep(0.,.17,x)*(.40+.60*min(a.y,b.y));
}
