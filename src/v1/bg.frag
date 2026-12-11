#version 330
in vec2 uv; out vec4 frag;
uniform sampler2D skyTex, roomTex, girlTex, ridgeTex, grainTex, moonTex;
uniform float letterSide;
uniform int mode;
uniform vec4 win;           // center and half-size in screen-height units
uniform vec4 look;          // warm room, figure opacity, portrait magnification, landscape
uniform vec4 anim;          // shot progress, time, drum transient, bass
uniform vec4 optic;         // door angle, optical cut, master exposure, random shift
const float AR=1.77777778;
float sat(float x){return clamp(x,0.,1.);}
float e(float a,float b,float x){return smoothstep(a,b,x);}
float hair(float dist,float w){return 1.-smoothstep(w,w+.00125,abs(dist));}
float hash(vec2 p){return fract(sin(dot(p,vec2(123.7,47.31)))*4375.854);}
float arch(vec2 p,vec4 w){
    vec2 n=(p-w.xy)/max(w.zw,vec2(.001));
    float a=(abs(n.x)-1.+.016*cos(3.4*n.y))*w.z;
    float b=(-n.y-1.+.155*n.x*n.x)*w.w;
    float c=(n.y-1.+.023*n.x*n.x)*w.w;
    return max(a,max(b,c));
}
float dust(vec2 p,float scale,float speed){
    vec2 v=p*scale+vec2(anim.y*speed,anim.y*speed*-.62);
    vec2 i=floor(v);float r=hash(i);
    vec2 g=fract(v)-(.17+.65*vec2(hash(i+.33),hash(i+1.258)));
    return (1.-smoothstep(.008,.067,length(g)))*step(.87,r)*(.45+.55*sin(anim.y*.76+r*64.)*.5+.275);
}
vec3 heaven(vec2 s,float layer){
    vec2 pan=vec2(.025*sin(anim.y*.023+layer),.02*cos(anim.y*.026-layer));
    vec2 q=.5+(s-.5)*(.86+.035*layer)+pan;
    vec3 c=texture(skyTex,clamp(q,.001,.999)).rgb;
    float ir=exp(-4.2*length((s-vec2(.67,.62))*vec2(1.4,1.)));
    c+=ir*vec3(.037,.022,.013);
    return c;
}
float arc(vec2 p,vec2 center,vec2 scale,float radius,float width){
    return hair(length((p-center)*scale)-radius,width);
}
vec3 paper(vec2 p, bool dusk){
    vec3 top=vec3(.98,.91,.755),bottom=vec3(.825,.657,.574);
    vec3 c=mix(top,bottom,sat(.12+.65*p.y+.08*sin(p.x*2.3)));
    float light=exp(-2.0*length((p-vec2(1.14,.31))*vec2(.82,1.2)));
    c+=vec3(.095,.083,.059)*light;
    float sx=p.x+.41*p.y+.024*sin(3.2*p.y+anim.y*.040)+.035*anim.x;
    float slat=(1.-e(.012,.105,abs(sx-.13)))+.44*(1.-e(.018,.112,abs(sx-1.83)));
    float shade=1.-e(.10,.52,p.x+.25*p.y);
    c=mix(c,vec3(.29,.21,.38),.14*slat+.17*shade);
    float caustic=1.-e(.005,.026,abs(sx-.22));
    c+=vec3(.027,.023,.015)*caustic;
    c+=.013*sin((p.y+.085*cos(p.x*2.))*17.)*exp(-2.1*p.y)*vec3(1.,.7,.2);
    if(dusk) c=mix(c,vec3(.72,.55,.66),.17+.16*p.y);
    return c;
}
vec3 pane(vec2 p, vec3 back){
    vec4 w=win;
    if(w.z<.01) return back;
    float d=arch(p,w); vec2 q=(p-w.xy)/w.zw; vec2 n=q*.5+.5;
    bool lightMode=(mode==1 || mode==5);
    float shadow=exp(-max(0.,arch(p-vec2(.014,.017),w))*30.)*(1.-e(-.006,.015,-d));
    vec3 c=mix(back,lightMode?vec3(.255,.167,.284):vec3(.024,.022,.071),shadow*(lightMode?.25:.38));
    float od=arch(p,vec4(w.xy,w.zw+vec2(.012,.014)));
    float od2=arch(p,vec4(w.xy+vec2(.002,-.002),w.zw+vec2(.021,.022)));
    c=mix(c,lightMode?vec3(.40,.295,.36):vec3(.69,.52,.41),hair(od,.00065)*(lightMode?.39:.55));
    c=mix(c,lightMode?vec3(.995,.94,.78):vec3(.42,.40,.58),hair(od2,.00025)*(.31+.12*sin(p.x*13.)));
    if(d<.007){
        vec2 sceneUV=n; sceneUV.x+=.017*(n.y-.5)*sin(anim.y*.16);
        vec3 night=heaven(sceneUV,1.)*vec3(1.05,1.04,1.04);
        vec3 room=texture(roomTex,clamp(vec2(.49+(sceneUV.x-.5)*.92+.012*anim.x,.48+(sceneUV.y-.5)*.91),.004,.996)).rgb;
        float warm=look.x;
        vec3 ins=mix(night,room,warm);
        float ghost=exp(-5.5*length((n-vec2(.76,.77))*vec2(1.1,1.)));
        ins+=vec3(.15,.07,.045)*ghost*(1.-warm)*(.85+.28*anim.w);
        float gh=w.w*1.73*look.z,gw=gh*.498;
        float gx=w.x-w.z*(.23+.022*sin(anim.y*.12))+.007*anim.x;
        float gy=w.y-.69*w.w+.003*sin(anim.y*.53);
        vec2 guv=vec2((p.x-gx)/gw+.5,(p.y-gy)/gh);
        if(all(greaterThan(guv,vec2(0.))) && all(lessThan(guv,vec2(1.)))){
            vec4 fig=texture(girlTex,guv);
            vec3 fc=fig.rgb*mix(vec3(1.07,1.19,1.27),vec3(1.10,1.04,.99),warm);
            fc=mix(fc,vec3(.33,.285,.53),.14*(1.-warm));
            if(mode==2) fc=mix(fc,vec3(.47,.39,.58),.16);
            ins=mix(ins,fc,fig.a*look.y);
        }
        float mpos=w.x+w.z*(.23+.009*sin(anim.y*.13));
        float mull=abs(p.x-mpos);
        ins=mix(ins,vec3(.105,.088,.18), (1.-e(.0035,.0065,mull))*(.49+.30*warm));
        ins+=vec3(.24,.21,.16)*hair(p.x-mpos+.008,.00085)*(.4+.2*warm);
        float gl=n.x+.37*n.y+.08*sin(anim.y*.065+optic.w)-.94;
        ins+=vec3(.067,.085,.091)*(exp(-22.*abs(gl))+.36*exp(-80.*abs(gl-.10)))*(.65+.35*warm)*(.84+.28*anim.z);
        ins+=vec3(.018,.025,.035)*(1.-e(.0,.32,abs(n.x-.92)));
        float innerShadow=exp(-max(0.,-d)*44.);
        ins=mix(ins,vec3(.16,.12,.24),.26*innerShadow);
        c=mix(c,ins,1.-e(-.0014,.0006,d));
        c=mix(c,mix(vec3(.58,.48,.60),vec3(.73,.55,.38),warm),hair(d+.001,.00125)*.72);
        float edge=hair(d+.006,.0006);
        c+=edge*vec3(.17,.15,.13)*(.52+.48*sin(n.x*5.+n.y*2.));
    }
    return c;
}
vec3 doorway(vec2 p){
    float tm=anim.y;float op=optic.x;
    float size=win.z;float floorY=.486+.256*size;vec2 ctr=win.xy;
    float x=ctr.x,y=floorY;
    float dw=.222*size,dh=.495*size, left=x-dw*.5,right=x+dw*.5;
    vec3 c=mix(vec3(.060,.054,.120),vec3(.20,.143,.223),sat(.13+.44*p.y+.20*exp(-2.9*distance(p,vec2(x,.55)))));
    float under=e(floorY-.003,floorY+.007,p.y);
    c=mix(c,vec3(.107,.095,.160)+vec3(.041,.022,.020)*(p.y-floorY),under*.66);
    float wall=exp(-9.*length((p-vec2(x+.015,.55))*vec2(.81,1.)));
    c+=vec3(.20,.111,.065)*wall*(.35+.65*op);
    float depth=p.y-floorY;
    float ll=left+depth*(-1.15-.10*op),rr=left+.028+op*.155+depth*(.27+.70*op);
    float lightbeam=e(ll-.018,ll+.009,p.x)*(1.-e(rr-.005,rr+.026,p.x))*under;
    c=mix(c,vec3(.776,.543,.439)+vec3(.10,.064,.035)*exp(-7.*max(0.,depth)),lightbeam*(.41+.42*op)*exp(-1.3*max(0.,depth)));
    vec2 u=(p-vec2(left,y-dh))/vec2(dw,dh);
    float rect=max(max(left-p.x,p.x-right),max(y-dh-p.y,p.y-y));
    c=mix(c,vec3(.42,.325,.43),hair(rect-.008,.0014)*.65);
    c+=hair(rect-.015,.0005)*vec3(.11,.078,.065);
    if(rect<0.){
        vec3 r=texture(roomTex,clamp(vec2(.44+u.x*.4,.02+u.y*.87),.01,.99)).rgb;
        vec3 sun=mix(vec3(.90,.58,.39),vec3(1.,.91,.71),1.-u.y);
        r=mix(sun,r,.39);
        float leaf=.91-.81*op; float edgeX=1.-leaf;
        float slab=e(edgeX-.004,edgeX+.002,u.x);
        float face=sat((u.x-edgeX)/max(leaf,.005));
        vec3 wood=mix(vec3(.19,.133,.215),vec3(.36,.257,.29),face*.65+op*.13);
        wood+=vec3(.075,.048,.035)*hair(u.x-edgeX-.014,.002);
        c=mix(r,wood,slab);
        float knob=distance((p-vec2(left+dw*(edgeX+.07),y-.25*size))*vec2(1.,1.),vec2(0.));
        c=mix(c,vec3(.91,.73,.57),(1.-e(.002,.0036,knob))*slab);
    }
    c+=vec3(.055,.046,.043)*exp(-20.*abs(p.y-floorY))*(.3+.7*wall);
    c+=vec3(.92,.74,.56)*dust(p,15.,.040)*(.2+.6*wall);
    return c;
}
vec3 portraitClose(vec2 p){
    float warm=look.x;float t=anim.y;
    vec2 s=vec2(p.x/AR,p.y);
    vec3 sky=heaven(vec2(.12+s.x*.81,.22+s.y*.58),.6);
    vec3 base=mix(vec3(.072,.060,.141),sky,.76);
    vec3 inside=texture(roomTex,clamp(vec2(.04+.64*s.x,.21+.54*s.y),.001,.999)).rgb;
    float behind=e(.70,1.43,p.x+.12*p.y);
    base=mix(base,inside,warm*(.18+.64*behind));
    float gh=1.98+.11*anim.x;
    float left=.932+.015*anim.x;
    float top=.051+.010*sin(t*.16);
    vec2 a=vec2((p.x-left)/(gh*.498),(p.y-top)/gh);
    if(all(greaterThan(a,vec2(0.))) && all(lessThan(a,vec2(1.)))){
       vec4 figure=texture(girlTex,a);
       vec3 i=figure.rgb*mix(vec3(1.12,1.18,1.27),vec3(1.15,1.115,1.03),warm);
       i=mix(i,sky,.08+.07*(1.-warm));
       base=mix(base,i,figure.a*.997);
    }
    float f=p.x+.25*p.y-1.31-.055*sin(t*.10);
    base+=vec3(.08,.108,.121)*(exp(-18.*abs(f))+.39*exp(-46.*abs(f-.044)))*(.84+.22*anim.z);
    float nearEdge=abs(p.x+.015*p.y-1.691);
    base=mix(base,vec3(.109,.090,.176),1.-e(.004,.011,nearEdge));
    base+=vec3(.19,.15,.15)*hair(nearEdge-.014,.0008);
    float g=length((p-vec2(.973,.452))*vec2(1.1,1.));
    base+=vec3(.045,.050,.060)*exp(-6.*g);
    return base+dust(p,18.,.031)*vec3(.24,.23,.25);
}
vec3 openVista(vec2 p,bool lunar){
    vec2 s=vec2(p.x/AR,p.y);
    vec3 sky=heaven(vec2(.43+(s.x-.5)*.88+anim.x*.026,.50+(s.y-.5)*.88),.32);
    float h=lunar?.756:.695;
    vec2 ctr=win.xy;
    float radius=win.z*(1.+anim.x*.044);
    float fog=exp(-pow(abs(s.y-h)/(lunar?.156:.244),1.36));
    vec3 col=mix(sky,vec3(.105,.100,.202),lunar?.18:.25);
    vec3 peach=lunar?vec3(.51,.365,.427):vec3(.905,.645,.499);
    float spread=.65+.35*exp(-1.56*abs(p.x-ctr.x));
    col=mix(col,peach,(lunar?.44:.86)*fog*spread);
    col+=vec3(.107,.056,.035)*exp(-2.8*length((p-ctr)*vec2(1.,1.28)));
    float or1=arc(p,ctr+vec2(.02,.018),vec2(.81,1.06),radius*1.39,.00047);
    float or2=arc(p,ctr-vec2(.064,.011),vec2(.81,1.06),radius*1.67,.00027);
    col=mix(col,vec3(.81,.76,.74),(.27*or1+.20*or2)*(.54+.46*sin(3.5*p.y+1.1)));
    vec2 m=(p-ctr)/max(radius,.001);float rad=length(m);
    if(lunar){
        col+=vec3(.055,.074,.087)*exp(-abs(rad-1.)*8.);
        if(rad<1.01){
            vec3 normal=vec3(m,sqrt(max(0.,1.-rad*rad)));
            float nd=dot(normal,normalize(vec3(-.79,-.45,-.33)));
            float lit=e(-.10,.08,nd);
            float textureVal=texture(moonTex,clamp(.50+m*.46+vec2(.002*anim.x,.0),.001,.999)).r;
            vec3 shade=mix(vec3(.158,.149,.237),vec3(.305,.278,.389),textureVal);
            vec3 pearl=mix(vec3(.57,.596,.672),vec3(1.,.94,.796),clamp(.24+(textureVal-.16)*1.31+.25*nd,0.,1.));
            vec3 globe=mix(shade,pearl,lit);
            globe+=vec3(.16,.136,.105)*exp(-abs(rad-.995)*62.)*(.16+.84*lit);
            col=mix(col,globe,1.-e(.996,1.006,rad));
        }
    }else{
        col+=vec3(.25,.132,.047)*exp(-rad*rad*.58);
        float disk=1.-e(.993,1.009,rad);
        vec3 sun=mix(vec3(.990,.791,.573),vec3(1.,.934,.745),1.-sat(.47+.5*m.y));
        col=mix(col,sun,disk*.905);
        float haze=exp(-25.*abs(s.y-h+.021*sin(p.x*3.7)));
        col=mix(col,peach,haze*.19);
    }
    float top=lunar?.602:.536;
    vec2 mtuv=vec2(.46+(s.x-.5)*.87+(anim.x-.5)*.024,(s.y-top)/(1.-top));
    if(mtuv.y>0.){
        vec4 mt=texture(ridgeTex,clamp(mtuv,.0,1.));
        vec3 shade=lunar?mt.rgb:mix(mt.rgb,vec3(.68,.461,.443),.21*(1.-mtuv.y));
        col=mix(col,shade,mt.a*.97);
    }
    if(!lunar && s.y>.805){
        float y=sat((s.y-.806)/.198);
        float road=ctr.x+(sin(y*6.0-1.1)*y*.28-y*.29);
        float line=1.-e(.0008+.008*y*y,.002+.018*y*y,abs(p.x-road));
        col=mix(col,vec3(.81,.600,.505),line*.43*e(.01,.20,y));
    }
    col+=vec3(.25,.26,.31)*dust(p,18.,.028);
    return col;
}
void main(){
    vec2 p=vec2(uv.x*AR,uv.y);float t=anim.y;
    vec3 col;bool isPaper=(mode==1 || mode==5);
    if(mode==3) col=doorway(p);
    else if(mode==7) col=portraitClose(p);
    else if(mode==6 || mode==8) col=openVista(p,mode==6);
    else{
        if(isPaper) col=paper(p,mode==5);
        else{
            vec2 z=uv;z.x+=anim.x*.023;z.y+=sin(t*.058)*.012;
            vec3 sky=heaven(z,0.);
            float intensity=(mode==0?.45:(mode==4?.76:.93));
            col=mix(vec3(.063,.052,.126),sky,intensity);
            float bloom=exp(-3.7*length((uv-vec2(.73,.74))*vec2(1.4,1.)));
            col+=vec3(.12,.058,.042)*bloom;
            if(mode==2 || mode==4){
                float dawn=(mode==4?.42:.70)*look.w;
                float rise=exp(-7.6*abs(uv.y-.75))*(.49+.5*exp(-2.3*abs(uv.x-.65)));
                col+=vec3(.39,.211,.115)*rise*dawn*(.87+.25*anim.w);
                if(look.w>.001){
                    vec2 tuv=vec2(.48+(uv.x-.5)*.89+.019*(anim.x-.5), (uv.y-.58)/.45);
                    if(tuv.y>0.){
                        vec4 mt=texture(ridgeTex,clamp(tuv,.0,1.));
                        col=mix(col,mt.rgb,mt.a*look.w*.88);
                    }
                }
                // Fine elliptical pencil arcs echo the curved glazing.
                vec2 cp=vec2(-.085,1.296);
                float strok=arc(p,cp,vec2(.83,1.16),1.18,.00038)+arc(p,cp,vec2(.83,1.16),1.193,.00026)*.48;
                col=mix(col,vec3(.73,.62,.65),strok*.20*e(.03,.37,p.x)*(1.-e(1.30,1.66,p.x)));
            }
            float meteor=0.;
            float loc=mod(t+2.3,12.65);
            if(loc<1.14){
                vec2 head=vec2(1.53-loc*.352,.08+loc*.135);
                vec2 v=vec2(-.352,.135),d=p-head;
                float along=dot(d,normalize(-v));float perp=abs(d.x*normalize(v).y-d.y*normalize(v).x);
                meteor=(1.-e(.0005,.0025,perp))*e(-.004,.001,along)*(1.-e(.0,.163,along))*sin(3.14159*loc/1.14);
            }
            col+=vec3(.65,.61,.60)*meteor*.75;
            col+=dust(p,22.,.029)*vec3(.21,.32,.33);
        }
        col=pane(p,col);
        if(isPaper){
            col+=dust(p,13.,.028)*vec3(.15,.115,.077);
            float cast=1.-e(.008,.085,abs(p.x+.5*p.y-(1.94+.025*anim.x)));
            col=mix(col,vec3(.39,.28,.42),cast*.12);
        }
    }
    if(!isPaper && mode!=3 && abs(letterSide)>.5){
        float focus=letterSide<0.?.225:.749;
        float shade=exp(-pow((uv.x-focus)/.267,2.)-pow((uv.y-.498)/.385,2.));
        col=mix(col,vec3(.070,.060,.127),shade*(mode==8?.34:.325));
    }
    float vign=dot(uv-.5,uv-.5);
    col*=1.-(isPaper?.118:.28)*vign;
    float grain=texture(grainTex,gl_FragCoord.xy/256.+vec2(floor(t*13.)*.143,floor(t*13.)*.317)).r-.5;
    float fixed=texture(grainTex,gl_FragCoord.xy/373.+vec2(.37,.14)).r-.5;
    col+=vec3(grain*.020+fixed*.008)*(isPaper?.86:1.);
    col=mix(col,vec3(1.,.843,.689),optic.y*.32);
    col*=optic.z;
    frag=vec4(clamp(col,0.,1.),1.);
}
