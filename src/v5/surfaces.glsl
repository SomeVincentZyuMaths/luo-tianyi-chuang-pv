// Extends the original painted room materials for reverse angles and the exterior.
void main(){
    if(kind==0){
        vec2 q=world.xy;
        vec3 c=limewash(world);
        float soffit=exp(-max(0.,2.62-q.y)*6.);
        float wash=gauss((q-vec2(-2.6,.9))/vec2(2.7,3.8));
        float run=blot(vec2(q.x*3.8+sin(q.y*.43)*.25,q.y*.57));
        c+=vec3(.016,.019,.033)*wash+vec3(.022,.015,.025)*run;
        c-=vec3(.038,.033,.042)*soffit;
        c+=vec3(.047,.029,.019)*gauss((q-vec2(0.,-1.58))/vec2(1.63,.81));
        color=vec4(c,1.);return;
    }
    if(kind==3 && eye.z<-.16){
        vec3 n=normalize(facing);
        float edgeLight=.5-.5*sign(world.x)*n.x;
        float fold=.5+.5*cos(24.*st.x+1.8*sin(4.*st.x+sign(world.x))+.68*st.y);
        float rim=smoothstep(.58,.99,st.x)*(.36+.64*edgeLight);
        vec3 c=mix(vec3(.163,.121,.211),vec3(.330,.233,.316),.68*edgeLight+.20*fold);
        c+=vec3(.094,.059,.063)*rim+vec3(.017,.012,.026)*(1.-st.y);
        c+=vec3(.033,.019,.029)*blot(st*vec2(17.,2.7));
        c+=vec3(.014,.012,.018)*blot(st*vec2(84.,10.));
        c+=vec3(.056,.034,.042)*(lineAt(st.y-.978,.0019)+lineAt(st.x-.974,.0020));
        color=vec4(c,1.);return;
    }
    if(kind<12){shadeRoom();return;}
    vec3 p=world,n=normalize(facing),c=albedo;
    if(kind==12){
        float lamp=gauss((p.xy-vec2(2.32,.55))/vec2(.65,.78));
        float warm=gauss((p.xy-vec2(2.30,-.02))/vec2(2.36,1.96));
        float window=exp(-2.1*distance(p.xy,clamp(p.xy,vec2(-1.61,-1.18),vec2(1.61,1.18))));
        c=mix(vec3(.55,.46,.49),c,clamp(.12+.48*warm,0.,1.));
        c+=vec3(.25,.18,.09)*lamp+vec3(.040,.048,.089)*window;
        c+=vec3(.030,.025,.028)*(blot(p.xy*2.4)+.40*blot(p.xy*16.));
        if(p.y>1.9)c*=.77;
    }else if(kind==13){
        c=albedo*(.90+.07*n.z+.035*sin(atan(p.x-2.32,p.z+.495)*24.))+.023;
    }else if(kind==16 || kind==17){
        vec2 q=kind==16?vec2(abs(n.x)>.63?p.z:p.x,p.y+2.51):vec2(p.x,p.z);
        q+=vec2(.033*blot(q*2.7),.029*blot(q*3.6));
        float pitch=kind==16?.200:.34;
        float row=floor(q.y/pitch);
        float across=q.x/(kind==16?.59:.40)+.5*mod(row,2.)+.058*sin(row*4.);
        float dx=abs(fract(across+.5)-.5),dy=abs(fract(q.y/pitch+.5)-.5);
        float joint=max(1.-smoothstep(.0,max(.034,fwidth(across)),dx),
                        1.-smoothstep(.0,max(.067,fwidth(q.y/pitch)),dy));
        c=albedo*(.78+.12*n.y)+vec3(.042,.030,.047)*(blot(q*1.5)+.45*blot(q*12.));
        c+=.016*sin(floor(across)*23.71+row*4.11);
        c-=vec3(.048,.039,.049)*joint;
    }else if(kind==18 || kind==19 || kind==15){
        float rim=.5+.5*dot(n,normalize(vec3(-.49,.71,.52)));
        c=albedo*(.56+.22*rim)+vec3(.010,.008,.018)*blot(p.xz*.9);
        c=mix(c,vec3(.29,.243,.342),.52*smoothstep(15.,59.,length(p-eye)));
    }else{
        c=albedo*(.73+.16*max(n.y,0.)+.098*n.x);
        c+=vec3(.030,.021,.037)*(blot(p.xz*2.3)+.4*blot(p.xy*6.));
    }
    color=vec4(c,1.);
}
