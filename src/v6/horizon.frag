#version 330
uniform mat4 inverseVP;
uniform vec3 eye;
uniform vec2 offset,size;
uniform sampler2D paper;
uniform float clock;
out vec4 color;
#include "celestial.glsl"
float cloud(vec2 p){return texture(paper,p/8.).g-.5;}
float meteor(vec2 field,vec2 start,vec2 travel,float elapsed){
    if(elapsed<=0. || elapsed>=1.)return 0.;
    vec2 path=normalize(travel),delta=start+travel*elapsed-field;
    float trail=dot(delta,path),side=dot(delta,vec2(-path.y,path.x));
    float pixel=max(.0004,length(fwidth(field))*.54);
    float needle=exp(-pow(side/(pixel+.00035),2.)-pow(trail/.048,2.))*smoothstep(-.002,.002,trail);
    float tip=exp(-dot(delta,delta)/.000004);
    return (.61*needle+.54*tip)*smoothstep(0.,.16,elapsed)*(1.-smoothstep(.46,1.,elapsed));
}
void main(){
    vec4 farPoint=inverseVP*vec4(gl_FragCoord.xy/size*2.-1.-offset,1.,1.);
    vec3 ray=normalize(farPoint.xyz/farPoint.w-eye);
    float el=asin(ray.y),az=atan(ray.x,ray.z);
    vec3 c=stars(ray);
    c+=vec3(.010,.007,.021);
    if(ray.z>.38){
        vec2 field=ray.xy/ray.z;
        float glint=meteor(field,vec2(-.53,.64),vec2(.36,-.21),(clock-52.59)/1.09)
                   +meteor(field,vec2(.17,.92),vec2(.26,-.25),(clock-119.78)/.94);
        c+=glint*vec3(.72,.78,.95);
        // A near, thin bank moves against the distant panorama as the lens travels through the window.
        vec2 at=eye.xy+(21.-eye.z)*field;
        float billow=cloud(at*vec2(.23,.72))+.40*cloud(at*vec2(.67,1.86));
        float contour=-2.56+.48*sin(at.x*.34)+.76*billow;
        float mist=exp(-pow((at.y-contour)/.91,2.))*smoothstep(-.32,.60,billow+.22);
        c=mix(c,vec3(.28,.257,.386),mist*.22);
    }
#ifdef MODELLED_MOON
    c=lunarSky(c,ray);
#else
    // Earthshine on the dark limb, a softly lit sliver and a restrained aureole.
    vec3 center=normalize(vec3(.445,.427,1.));
    vec3 right=normalize(cross(vec3(0.,1.,0.),center)),up=cross(center,right);
    vec2 q=vec2(dot(ray,right),dot(ray,up))/.0128;
    float r=length(q), aa=max(.007,fwidth(r));
    if(dot(ray,center)>.95){
        vec3 n=vec3(q,sqrt(max(0.,1.-r*r)));
        float lit=pow(max(0.,dot(n,normalize(vec3(-.79,.36,-.49)))),.59);
        float maria=cloud(q*1.03)+.37*cloud(q*3.8);
        vec3 moon=vec3(.165,.172,.246)+vec3(.94,.84,.68)*lit*(.91+.16*maria);
        c=mix(c,moon,(1.-smoothstep(1.-aa,1.+aa,r))*.96);
        c+=vec3(.060,.054,.072)*exp(-r*.55);
    }
#endif
    // The window overlooks high cloud. Only its lower lip catches the reflected light.
    vec2 xy=ray.xz*2.75+eye.xz*.0011;
    float folds=cloud(xy)+.37*cloud(xy*3.3);
    float lip=-.33+.043*folds+.016*sin(az*3.)+.008*sin(az*11.);
    float haze=exp(-pow((el-lip)/.13,2.));
    c+=haze*vec3(.073,.048,.080);
    vec2 cloudUV=ray.xz/max(.11,-ray.y)*1.12+eye.xz*.011+vec2(clock*.0009,0.);
    float vapor=cloud(cloudUV*.92)+.46*cloud(cloudUV*3.1)+.21*cloud(cloudUV*9.);
    vec3 veil=mix(vec3(.085,.092,.150),vec3(.215,.183,.268),clamp(.61+vapor*.55,0.,1.));
    c=mix(c,veil,(1.-smoothstep(lip-.092,lip+.075,el))*.95);
    color=vec4(c,1.);
}
