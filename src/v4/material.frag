#version 330
in vec3 world, facing, albedo;
in vec2 st;
flat in int kind;
uniform vec3 eye, keyPos;
uniform mat4 keyVP, sillVP;
uniform sampler2DShadow roomShadow, sashShadow;
uniform sampler2D paper;
out vec4 color;

float sat(float a){return clamp(a,0.,1.);}
float blot(vec2 p){return texture(paper,p/8.).g-.5;}
float tooth(vec2 p){return texture(paper,p/256.).r-.5;}
float gauss(vec2 p){return exp(-dot(p,p));}
float lineAt(float d,float width){
    float aa=max(fwidth(d)*.65,.0007);
    return 1.-smoothstep(max(0.,width-aa),width+aa,abs(d));
}
const vec2 taps[9]=vec2[9](vec2(0),vec2(.52,.12),vec2(-.23,.50),vec2(-.52,-.17),
    vec2(.18,-.57),vec2(.72,.69),vec2(-.75,.63),vec2(-.64,-.78),vec2(.78,-.67));
float visible(sampler2DShadow map, mat4 lens, vec3 p, float radius, float bias){
    vec4 light=lens*vec4(p,1.);
    vec3 q=light.xyz/light.w*.5+.5;
    if(light.w<=0. || any(lessThan(q,vec3(0))) || any(greaterThan(q,vec3(1))))return 1.;
    float v=0.;
    for(int i=0;i<9;i++)v+=texture(map,vec3(q.xy+taps[i]*radius,q.z-bias));
    return v/9.;
}
vec3 limewash(vec3 p){
    vec2 q=p.xy;
    float brush=blot(q*1.75)+.43*blot(q*5.4)+.17*blot(q*18.);
    vec3 c=mix(vec3(.123,.093,.204),vec3(.206,.152,.261),
        .28+.44*gauss((q-vec2(.1,.37))/vec2(3.7,2.4))+.13*blot(q*.68));
    float head=1.32-.16*pow(clamp(q.x/1.65,-1.,1.),2.);
    vec2 outside=max(vec2(abs(q.x)-1.65,max(q.y-head,-1.20-q.y)),0.);
    float rim=exp(-3.6*length(outside));
    c+=vec3(.063,.032,.037)*rim*(.62+.38*gauss((q-vec2(-1.,.8))/1.8));
    float below=max(0.,-1.20-q.y);
    float lipShadow=(1.-smoothstep(1.67,1.88,abs(q.x-.028)))*
        smoothstep(.015,.07,below)*exp(-below*10.);
    c-=vec3(.061,.046,.052)*lipShadow;
    c+=vec3(.030,.025,.035)*brush;
    float fibers=blot(vec2(q.x*23.+q.y*.7,q.y*1.5));
    c+=vec3(.010,.008,.013)*fibers;
    return c;
}
float fibre(vec2 uv){
    float warp=.40*sin(uv.x*3.7+.8*sin(uv.y*19.))+.34*sin(uv.x*9.+uv.y*11.);
    float phase=uv.y*309.+warp*2.3+.66*sin(uv.y*83.+uv.x*1.7);
    float band=sin(phase)*.007+sin(phase*.49+.8)*.007;
    return band*1.32*(1.-smoothstep(.60,2.5,fwidth(phase)))+
           .038*blot(vec2(uv.x*2.1,uv.y*28.))+.016*blot(vec2(uv.x*7.,uv.y*86.));
}
float distanceToSegment(vec2 p,vec2 a,vec2 b){
    vec2 ab=b-a;
    return length(p-a-ab*clamp(dot(p-a,ab)/dot(ab,ab),0.,1.));
}
vec3 printInk(vec2 uv){
    vec2 q=(uv-vec2(.50,.525))*vec2(1.07,1.);
    float r=length(q), edge=lineAt(r-.345,.0022);
    float disk=1.-smoothstep(.339,.344,r);
    float coast=.55*sin(q.x*13.+2.*sin(q.y*8.))+.26*sin(19.*q.y-7.*q.x)+
        .22*sin(32.*q.x+13.*q.y)+.10*sin(61.*q.y+19.*q.x)+.34*q.x;
    float land=smoothstep(.16,.20,coast);
    vec3 ink=mix(vec3(.66,.75,.70),vec3(.43,.63,.58),land);
    float contours=lineAt(sin((coast-.18)*15.),.10)*smoothstep(.17,.30,coast);
    ink=mix(ink,vec3(.80,.83,.72),contours*.42);
    float route=distanceToSegment(q,vec2(-.25,-.12),vec2(-.06,-.01));
    route=min(route,distanceToSegment(q,vec2(-.06,-.01),vec2(.07,.155)));
    route=min(route,distanceToSegment(q,vec2(.07,.155),vec2(.24,.105)));
    ink=mix(ink,vec3(.93,.84,.67),lineAt(route,.0033)*.86);
    for(int i=0;i<3;i++){
        vec2 dotAt=i==0?vec2(-.25,-.12):(i==1?vec2(.07,.155):vec2(.24,.105));
        ink=mix(ink,vec3(.98,.92,.75),1.-smoothstep(.006,.011,length(q-dotAt)));
    }
    vec3 c=mix(albedo,ink,disk);
    c=mix(c,vec3(.65,.71,.64),edge*.65);
    float marks=lineAt(uv.y-.104,.0022)*(1.-smoothstep(.0,.011,max(.085-uv.x,uv.x-.27)));
    return mix(c,vec3(.59,.63,.56),marks*.61);
}
void main(){
    vec3 p=world,n=normalize(facing);
    if(kind==0){color=vec4(limewash(p),1.);return;}
    vec3 L=normalize(keyPos-p), V=normalize(eye-p);
    float facingLight=max(0.,dot(n,L));
    float sh=visible(roomShadow,keyVP,p,.0027,.00065+.0008*(1.-facingLight));
    vec3 base=kind==6?printInk(st):albedo;
    float lamp=gauss((p.xy-vec2(-.42,.39))/vec2(1.80,1.57));
    float second=gauss((p.xy-vec2(1.47,.38))/vec2(.78,1.25));
    float rear=smoothstep(.4,2.3,-p.z);
    float pool=.18+.64*lamp+.19*second;
    float indirect=.81+.052*n.y+.034*n.z;
    vec3 c=base*(vec3(.98,.96,1.0)*indirect+
        vec3(.184,.163,.112)*facingLight*(.18+.82*sh)+vec3(.143,.120,.060)*pool);
    c+=vec3(.033,.027,.016)*pool;
    c-=vec3(.067,.053,.034)*(1.-sh)*(.50+.50*facingLight);
    if(kind==1 || kind==7 || kind==6){
        float spots=gauss((p.xy-vec2(-.43,.82))/vec2(.72,.94))+
          .63*gauss((p.xy-vec2(1.46,.80))/vec2(.55,.71));
        c+=rear*vec3(.055,.053,.041)*spots*sh;
        c+=vec3(.026,.023,.019)*(blot(p.xy*3.5)+.42*blot(p.xy*13.)+.14*blot(p.xy*40.));
        if(kind==1 && p.z<-2.6 && abs(n.z)>.8){
            float ceiling=1.17+.035*cos(p.x*.85)-p.y;
            c-=vec3(.049,.042,.037)*smoothstep(.015,.04,ceiling)*exp(-max(0.,ceiling)*13.);
            float sides=smoothstep(.55,2.55,abs(p.x+.12));
            float low=1.-smoothstep(-1.45,.68,p.y);
            c-=vec3(.086,.072,.042)*(.57*sides+.63*low);
            vec2 poolCenter=vec2(-.26+.15*p.y,.32);
            c+=vec3(.032,.034,.023)*gauss((p.xy-poolCenter)/vec2(.65,.97))*sh;
        }
    }
    if(kind==2 || kind==8){
        c+=fibre(st)*vec3(1.,.85,.75);
        float inside=smoothstep(-.4,.65,-p.z);
        c*=mix(vec3(.81,.78,.88),vec3(1.),inside);
        c+=vec3(.085,.058,.036)*max(n.y,0.)*(1.-inside);
    }
    if(kind==3){
        float edge=pow(1.-abs(dot(n,V)),1.7);
        float fold=(.50+.50*n.x);
        c=base*(.71+.24*fold+.16*n.z)+vec3(.073,.044,.064)*edge;
        float inner=smoothstep(.56,.99,st.x);
        c+=vec3(.126,.078,.054)*inner*(.28+.72*max(0.,-sign(p.x)*n.x));
        float hem=lineAt(st.y-.978,.0017)+lineAt(st.x-.974,.0019);
        c+=vec3(.044,.031,.031)*hem;
        c+=.030*blot(st*vec2(14.,2.))+.010*tooth(st*vec2(480.,610.));
        c+=vec3(.006,.013,.040)*smoothstep(.40,1.,st.y);
    }
    if(kind==4){
        c+=vec3(.026,.025,.021)*blot(st*21.);
        c+=.008*tooth(st*430.);
    }
    if(kind==5){
        float shine=pow(max(0.,dot(n,normalize(V+L))),24.);
        c=base*(.74+.23*facingLight)+vec3(.23,.16,.08)*shine;
    }
    if(kind==8){
        float proj=visible(sashShadow,sillVP,p,.0021,.00038);
        float lit=gauss((p.x-.04)/vec2(1.6,2.));
        c+=vec3(.171,.142,.099)*max(0.,n.y)*lit;
        c*=1.-(.37+.07*lit)*(1.-proj)*max(0.,n.y);
        c-=vec3(.032,.027,.031)*(1.-smoothstep(.24,.42,p.z));
    }
    if(kind==9){
        float dusk=smoothstep(-1.20,.67,p.y);
        c=mix(vec3(.75,.60,.59),vec3(.38,.40,.46),dusk)*(.89+.12*n.z);
        c+=vec3(.038,.030,.045)*blot(p.xy*3.1);
    }
    if(kind==11){
        float grain=fibre(st*vec2(.8,.78));
        c+=grain*vec3(2.3,1.7,1.1)+vec3(.026,.012,.002)*sin(st.y*18.+.13*sin(st.x*9.));
        c-=vec3(.028,.034,.027)*smoothstep(.04,.22,abs(st.y-.034));
    }
    color=vec4(clamp(c,0.,1.),1.);
}
