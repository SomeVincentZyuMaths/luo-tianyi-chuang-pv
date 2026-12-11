#version 330
uniform mat4 inverseVP;
uniform vec3 eye;
uniform float clock;
uniform sampler2D sky;
in vec2 uv;
out vec4 outColor;
void main(){
    vec4 p=inverseVP*vec4(uv*2.-1.,.9,1.);
    vec3 dir=normalize(p.xyz/p.w-eye);
    const float pi=3.14159265;
    vec2 sphere=vec2(.5+atan(dir.x,-dir.z)/(2.*pi),.5-asin(clamp(dir.y,-1.,1.))/pi);
    vec3 col=texture(sky,sphere).rgb;
    for(int k=0;k<2;k++){
        vec2 grid=k==0?vec2(1260.,630.):vec2(413.,207.);
        vec2 pp=sphere*grid, ij=floor(pp);ij.x=mod(ij.x,grid.x);
        float id=fract(sin(dot(ij,vec2(52.127,13.713)))*19283.457);
        vec2 center=vec2(fract(id*109.73),fract(id*221.37))*.68+.16;
        vec2 dist=(fract(pp)-center)*vec2(max(.22,cos(asin(dir.y))),1.);
        float rr=length(dist),aa=max(.020,.45*length(fwidth(pp)));
        float rad=k==0?.041+.040*fract(id*38.):.018+.022*fract(id*67.);
        float core=1.-smoothstep(max(0.,rad-aa),rad+aa,rr);
        float halo=exp(-rr*rr/max(.00004,rad*rad*4.2));
        float intensity=(core+.35*halo)*(k==0?.52:.80)*smoothstep(.0,.14,dir.y);
        if(k==1&&id>.984)intensity+=.22*(exp(-abs(dist.x)*240.-abs(dist.y)*17.)+exp(-abs(dist.y)*230.-abs(dist.x)*20.));
        if(id>(k==0?.945:.961))col+=vec3(.83,.84,.91)*intensity*(.66+.34*id)*(.92+.08*cos(clock*.72+id*91.));
    }
    vec3 m=normalize(vec3(.154,.165,-1.)), mr=normalize(cross(m,vec3(0,1,0))), mu=normalize(cross(mr,m));
    vec2 delta=vec2(dot(dir,mr),dot(dir,mu));
    float r=length(delta);
    if(dot(dir,m)>.8){
        float soft=.0007;
        float disc=1.-smoothstep(.019-soft,.019+soft,r);
        float cut=1.-smoothstep(.0191-soft,.0191+soft,length(delta-vec2(-.008,.0035)));
        col+=vec3(.18,.117,.083)*exp(-r*46.);
        col=mix(col,vec3(.90,.813,.751),disc*.24);
        col=mix(col,vec3(1.,.925,.769),disc*(1.-cut)*.96);
    }
    outColor=vec4(col,1);
}
