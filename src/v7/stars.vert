#version 330
in vec2 corner;
in vec3 position,properties;
uniform mat4 vp;
uniform vec2 size,offset;
uniform vec4 music,voices;
uniform float defocus;
out vec2 local;
flat out vec4 photometry;
void main(){
    vec3 place=position;
    float mag=properties.x,seed=properties.y;
    float channel=properties.z;
    float hit=channel<.08?music.y:channel<.20?music.z:channel<.36?music.w:0.;
    if(channel<0.){
        vec2 singer=channel < -1.5?voices.zw:voices.xy;
        place.y+=.34*singer.x;
        place.x-=.16*singer.x;
        mag*=.27+.73*singer.y;
        hit=singer.y*.77;
    }
    vec4 clip=vp*vec4(place,1.);
    float intrinsic=.57+1.36*mag+.48*hit;
    float aperture=defocus*(.7+mag);
    float core=sqrt(intrinsic*intrinsic+aperture*aperture);
    float nearSize=clamp(sqrt(max(.05,position.z)/max(.2,clip.w)),.62,2.25);
    float radius=(4.7+7.6*mag+aperture*2.)*nearSize;
    gl_Position=clip;
    gl_Position.xy+=clip.w*(offset+corner*radius*2./size);
    local=corner*radius/nearSize;
    photometry=vec4(core,(.12+.81*mag)*(1.+hit*.98)*intrinsic*intrinsic/(core*core),
                    seed,clamp(position.z/67.,.07,1.));
}
