#version 330
uniform mat4 inverseVP;
uniform vec3 eye;
uniform vec2 offset,size;
uniform sampler2D sky,paper;
out vec4 color;
float ink(vec2 q){return texture(paper,q/8.).g-.5;}
float mountain(float a,float layer){
    return .42*sin(3.*a+layer*1.7)+.31*sin(6.*a-.37*layer)+.17*sin(13.*a+.8*layer)
          +.08*cos(23.*a+layer)+.036*sin(52.*a)+.020*cos(94.*a-layer)
          +.015*sin(161.*a+.9*layer)+.009*cos(241.*a+2.*layer);
}
float ridge(vec3 dir,float distance,float base,float height,float layer){
    vec2 at=eye.xz+normalize(dir.xz)*distance;
    float az=atan(at.x,at.y);
    float horizon=(base+height*mountain(az,layer)-eye.y)/distance;
    float slope=dir.y/max(.001,length(dir.xz));
    return 1.-smoothstep(horizon-.0024,horizon+.0024,slope);
}
void main(){
    vec2 ndc=gl_FragCoord.xy/size*2.-1.-offset;
    vec4 farPoint=inverseVP*vec4(ndc,1.,1.);
    vec3 d=normalize(farPoint.xyz/farPoint.w-eye);
    float az=atan(d.x,d.z), el=asin(d.y);
    vec2 uv=vec2(.5+az/6.283185,(el+.32)/1.42);
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    dx.x-=round(dx.x);dy.x-=round(dy.x);
    vec3 c=textureGrad(sky,uv,dx,dy).rgb;
    vec2 moon=vec2(atan(sin(az+.255),cos(az+.255))*cos(.193),el-.193);
    float rad=.027, aa=max(.00024,fwidth(length(moon)));
    float disc=1.-smoothstep(rad-aa,rad+aa,length(moon));
    float bite=smoothstep(.0247-aa,.0247+aa,length(moon-vec2(-.010,.0064)));
    c+=vec3(.098,.071,.058)*exp(-dot(moon,moon)/.0026);
    c=mix(c,vec3(.982,.866,.700),disc*bite*.97);
    vec2 pigment=vec2(16.*sin(az)+12.*cos(az),el*26.+9.*cos(az));
    float grain=ink(pigment)+.50*ink(pigment*3.26)+.22*ink(pigment*9.13);
    float pathGlow=.5+.5*cos(az+.26);
    c=mix(c,vec3(.429,.348,.463)+vec3(.055,.031,.030)*pathGlow+grain*.068,ridge(d,112.,3.5,7.1,0.));
    c=mix(c,vec3(.331,.280,.392)+grain*.055,ridge(d,68.,.9,4.65,1.));
    c=mix(c,vec3(.245,.212,.316)+grain*.041,ridge(d,37.,-1.10,2.2,2.));
    c=mix(c,vec3(.188,.159,.238)+grain*.032,ridge(d,23.,-2.24,.85,3.));
    if(d.y<-.001){
        float depth=(-2.49-eye.y)/d.y;
        vec2 p=eye.xz+d.xz*depth;
        float farFade=1.-smoothstep(21.,35.,depth);
        vec3 ground=mix(vec3(.143,.124,.194),vec3(.214,.179,.269),smoothstep(0.,32.,depth));
        ground+=vec3(.034,.029,.041)*(ink(p*.86)+.37*ink(p*4.));
        float lane=.15+1.55*sin(p.y*.181-.3)+.88*sin(p.y*.355+.4);
        float width=.64+.1*sin(p.y*.51);
        float dirt=(1.-smoothstep(width-.20,width+.18,abs(p.x-lane)))*smoothstep(-.5,2.5,p.y);
        float rut=exp(-pow((abs(p.x-lane)-width*.61)/.090,2.));
        ground+=vec3(.100,.070,.073)*dirt*(.76+.46*ink(p*3.3)+.17*rut);
        float inLight=exp(-pow(p.x/1.42,2.)-pow((p.y-1.1)/1.63,2.));
        ground+=vec3(.116,.068,.037)*inLight;
        vec2 pastHouse=max(max(vec2(-5.10,-4.95)-p,p-vec2(5.10,.29)),0.);
        ground*=1.-.34*exp(-length(pastHouse)*2.7);
        if(depth>0.)c=mix(c,ground,farFade);
    }
    color=vec4(c,1.);
}
