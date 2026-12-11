#version 330
in vec2 local;
flat in vec4 photometry;
uniform sampler2D cloudImage;
uniform vec2 size;
out vec4 color;
void main(){
    float r=length(local),core=photometry.x;
    float psf=exp(-1.9*r*r/(core*core))+.065*exp(-r/(1.60*core));
    float lens=(exp(-abs(local.x)*2.4)*exp(-abs(local.y)/3.0)
               +exp(-abs(local.y)*2.4)*exp(-abs(local.x)/3.0));
    psf+=.038*lens*smoothstep(.62,.98,photometry.y);
    vec3 tint=mix(vec3(.51,.70,1.),vec3(1.,.80,.61),smoothstep(.33,.88,photometry.z));
    float transmission=texture(cloudImage,gl_FragCoord.xy/size).a;
    color=vec4(tint*psf*photometry.y*pow(max(.015,transmission),photometry.w),0.);
}
