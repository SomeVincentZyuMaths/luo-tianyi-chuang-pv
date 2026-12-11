#version 330
uniform sampler2D frameImage,geometryDepth;
uniform vec2 size;
uniform float focalDistance,table;
out vec4 color;
float distanceAt(vec2 uv){
    float z=texture(geometryDepth,uv).r;
    return .035*180./(180.-z*(180.-.035));
}
const vec2 iris[18]=vec2[18](
    vec2(.23,.09),vec2(-.14,.30),vec2(-.25,-.13),vec2(.16,-.32),
    vec2(.53,.04),vec2(.29,.47),vec2(-.28,.52),vec2(-.57,.06),vec2(-.28,-.46),
    vec2(.30,-.50),vec2(.88,.11),vec2(.52,.69),vec2(-.06,.90),vec2(-.69,.54),
    vec2(-.89,-.12),vec2(-.49,-.72),vec2(.10,-.88),vec2(.67,-.54));
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    float depth=distanceAt(uv);
    float radius=min(mix(11.8,8.8,table),abs(focalDistance/depth-1.)*mix(12.,20.,table));
    if(table<.5 && depth>170.)radius=min(radius,1.26);
    vec3 src=texture(frameImage,uv).rgb, sum=src;
    float weights=1.;
    if(radius>.48){
        for(int i=0;i<18;i++){
            vec2 p=uv+iris[i]*radius/vec2(1920.,1080.);
            float other=distanceAt(p);
            float w=other>depth*.96?1.:smoothstep(.60,.95,other/depth);
            vec3 light=texture(frameImage,p).rgb;
            w*=1.+.45*smoothstep(.48,.85,max(light.r,max(light.g,light.b)));
            sum+=light*w;weights+=w;
        }
    }
    vec3 c=sum/weights;
    float peripheral=smoothstep(.21,.79,length((uv-vec2(.51,.52))*vec2(.95,.76)));
    c*=1.-peripheral*mix(.13,.15,table);
    color=vec4(c,1.);
}
