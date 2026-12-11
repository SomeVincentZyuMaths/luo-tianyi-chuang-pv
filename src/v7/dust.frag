#version 330
uniform sampler3D volume,fineDust;
uniform mat4 inverseVP;
uniform vec3 low,high,eye;
uniform vec2 size,offset;
uniform float bass;
out vec4 color;
void main(){
    vec4 h=inverseVP*vec4(2.*gl_FragCoord.xy/size-1.-offset,1.,1.);
    vec3 ray=normalize(h.xyz/h.w-eye);
    vec3 inv=sign(ray)/max(abs(ray),vec3(.00001));
    vec3 ca=(low-eye)*inv,cb=(high-eye)*inv;
    vec3 a=min(ca,cb),b=max(ca,cb);
    float begin=max(0.,max(a.x,max(a.y,a.z))),end=min(b.x,min(b.y,b.z));
    vec3 light=vec3(0.);float trans=1.;
    if(end>begin){
        float stepSize=(end-begin)/48.;
        for(int i=0;i<48;i++){
            vec3 world=eye+ray*(begin+(float(i)+.5)*stepSize);
            vec4 media=texture(volume,(world-low)/(high-low));
            if(media.r+media.g<.004) continue;
            float fine=texture(fineDust,world*.135).r;
            fine=.72*fine+.28*texture(fineDust,world*.382+vec3(.47,.12,.71)).r;
            float sculpt=smoothstep(.30,.68,fine);
            float scatter=media.r*.18*(.22+1.44*sculpt);
            float absorb=media.g*.082*(.35+1.10*(1.-sculpt));
            float fraction=1.-exp(-stepSize*(scatter+absorb));
            float albedo=scatter/max(.00001,scatter+absorb);
            vec3 ice=mix(vec3(.14,.116,.28),vec3(.50,.58,.88),media.a);
            vec3 rose=mix(vec3(.27,.16,.31),vec3(.81,.61,.64),media.a);
            vec3 glow=mix(ice,rose,smoothstep(.40,.78,media.b))*(.88+.32*sculpt+.13*bass);
            light+=trans*fraction*mix(vec3(.034,.030,.065),glow,albedo);
            trans*=1.-fraction;
        }
    }
    color=vec4(light,trans);
}
