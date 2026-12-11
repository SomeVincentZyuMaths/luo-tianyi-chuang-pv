#version 330
uniform sampler2D src;
uniform ivec2 size;
out vec4 outColor;
const vec3 w=vec3(.2126,.7152,.0722);
float sampleByte(int x,int y){
    if(y<size.y){
        float l=dot(texelFetch(src,ivec2(x,size.y-1-y),0).rgb,w);
        return (16.+219.*l)/255.;
    }
    bool u=y<size.y+size.y/4;
    int idx=(y-size.y-(u?0:size.y/4))*size.x+x;
    ivec2 c=ivec2((idx%(size.x/2))*2,size.y-1-(idx/(size.x/2))*2);
    vec3 rgb=(texelFetch(src,c,0).rgb+texelFetch(src,c+ivec2(1,0),0).rgb+
              texelFetch(src,c+ivec2(0,-1),0).rgb+texelFetch(src,c+ivec2(1,-1),0).rgb)*.25;
    float yy=dot(rgb,w);
    float val=u?(rgb.b-yy)/(2.*(1.-w.b)):(rgb.r-yy)/(2.*(1.-w.r));
    return (128.+224.*val)/255.;
}
void main(){
    int x=int(gl_FragCoord.x)*4,y=int(gl_FragCoord.y);
    outColor=vec4(sampleByte(x,y),sampleByte(x+1,y),sampleByte(x+2,y),sampleByte(x+3,y));
}
