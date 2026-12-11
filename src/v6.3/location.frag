#version 330
in vec3 world,norm,base;
in vec2 st;
flat in int kind;
uniform vec3 eye,key;
uniform mat4 lightVP;
uniform vec2 size;
uniform float clock;
uniform int location,reflected;
uniform sampler2D globe,dial,paper,mirror,stationSign;
uniform sampler2DShadow depthMap;
out vec4 color;
float blot(vec2 p){return texture(paper,p/8.).g-.5;}
float bell(vec2 p){return exp(-dot(p,p));}
float hair(float d,float width){
    float aa=max(.0002,fwidth(d)*.60);return 1.-smoothstep(max(0.,width-aa),width+aa,abs(d));
}
float ruled(float x,float width){
    float d=abs(fract(x+.5)-.5);
    return hair(d,width)*(1.-smoothstep(.24,.72,fwidth(x)));
}
const vec2 tap[8]=vec2[8](vec2(-.19,-.07),vec2(.11,.36),vec2(.39,-.34),vec2(-.52,.33),
    vec2(.08,-.67),vec2(.61,.53),vec2(-.69,-.39),vec2(-.28,.81));
float shade(vec3 p,vec3 n){
    vec3 q=(lightVP*vec4(p,1.)).xyz*.5+.5;
    if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.))))return 1.;
    float cosine=max(0.,dot(n,key));
    float bias=(location==13?.00037:.00022)+.00052*(1.-cosine);
    float radius=location==13?.0018:.0012;
    float s=0.;
    for(int j=0;j<8;j++)s+=texture(depthMap,vec3(q.xy+tap[j]*radius,q.z-bias));
    return s/8.;
}
float metalStrip(vec3 r,vec3 axis,float width,vec3 lengthAxis){
    return exp(-pow(dot(r,axis)/width,2.))*(.25+.75*smoothstep(-.22,.82,dot(r,lengthAxis)));
}
float lightSweep(vec3 v){
    float angle=.93*(clock-120.78)-1.32;
    vec2 aim=vec2(sin(angle),-cos(angle));
    return pow(abs(dot(aim,normalize(v.xz+vec2(.00001)))),13.);
}
vec3 reflectedAt(vec2 uv,vec2 shift,float softness){
    uv=clamp(uv+shift,vec2(.002),vec2(.998));
    vec2 dx=vec2(softness/size.x,0.),dy=vec2(0.,softness/size.y);
    return texture(mirror,uv).rgb*.40+
           .15*(texture(mirror,uv+dx).rgb+texture(mirror,uv-dx).rgb+
                texture(mirror,uv+dy).rgb+texture(mirror,uv-dy).rgb);
}
void main(){
    vec3 p=world,n=normalize(norm),v=normalize(eye-p);
    if(reflected!=0 && p.y<-.08)discard;
    n=faceforward(n,-v,n);
    float farZ=length(eye-p);
    float wash=blot(p.xz*2.3+p.y*.87)+.42*blot(p.xy*10.2+p.z*3.7);
    vec3 r=reflect(-v,n);
    float fres=pow(1.-abs(dot(n,v)),3.);
    float vis=shade(p,n);
    float keyLight=max(0.,dot(n,key))*vis;
    vec3 keyColor=location==13?vec3(.48,.40,.28):vec3(.34,.34,.47);
    vec3 fill=location==13?vec3(.38,.36,.405):vec3(.291,.303,.391);
    vec3 c=base*(fill+keyColor*keyLight+vec3(.106,.129,.17)*(.5+.5*n.y));
    float warm=0.;vec3 lampDir=key;
    if(location==14){
        float z=clamp(round((p.z-1.74)/3.75),-2.,9.)*3.75+1.74;
        vec3 lamp=vec3(-1.05,2.58,z),d=lamp-p;
        lampDir=normalize(d+vec3(.0001));
        warm=min(1.10,2.72/(.94+dot(d,d)))*(.32+.68*max(0.,dot(n,lampDir)));
        c+=base*vec3(.90,.62,.33)*warm;
    }else if(location==15){
        vec3 d=vec3(-.78,3.87,5.81)-p;lampDir=normalize(d+vec3(.0001));
        warm=.51/(1.+dot(d,d))*(.27+.73*max(0.,dot(n,lampDir)));
        c+=base*vec3(.76,.46,.24)*warm;
    }
    float narrow=metalStrip(r,normalize(vec3(.80,.54,.27)),.13,normalize(vec3(-.22,.65,-.63)));
    float soft=metalStrip(r,normalize(vec3(-.61,.37,.71)),.36,normalize(vec3(.57,.56,.40)));
    if(kind==1 || kind==2 || kind==8 || kind==12 || kind==18){
        float alloy=(kind==18?.24:kind==2?.65:1.);
        float patina=blot(p.xz*19.+p.y*4.)+.35*blot(st*vec2(13.,36.));
        float brush=blot(st*vec2(2.,68.));
        c+=alloy*(vec3(.49,.395,.239)*narrow+vec3(.202,.224,.30)*soft+
                vec3(.071,.077,.099)*fres)*(.77+.23*vis);
        c+=base*(.12*patina+.055*brush)+vec3(.250,.178,.115)*pow(max(0.,dot(r,lampDir)),28.)*warm;
        if(kind==8){
            float edge=min(st.y,1.-st.y);
            float major=ruled(st.x*36.,.052)*smoothstep(.03,.15,st.y);
            float minor=ruled(st.x*180.,.075)*smoothstep(.16,.30,st.y)*(1.-smoothstep(.70,.89,st.y));
            c*=1.-.48*max(major,minor);
            c+=vec3(.052,.041,.024)*hair(edge-.19,.025);
        }
    }else if(kind==4){
        vec2 board=abs(n.y)>.68?p.xz:(abs(n.z)>.60?p.xy:p.zy);
        float band=board.y*156.+2.2*sin(board.x*3.3)+3.0*blot(board*vec2(3.,8.));
        float grain=sin(band)*(.006+.005*sin(band*.31))*(1.-smoothstep(.43,2.5,fwidth(band)));
        c+=vec3(1.,.72,.52)*(grain+.027*blot(board*vec2(2.2,31.)))+.021*soft;
    }else if(kind==5 || kind==16 || kind==19){
        c+=vec3(.055,.046,.059)*wash;
        if(kind==16){
            float angle=atan(p.z-5.81,p.x+.78);
            float row=floor((p.y-.61)/.195);
            float h=ruled((p.y-.61)/.195,.035),vline=ruled(angle*5.73+.5*mod(row,2.),.023);
            c-=vec3(.049,.043,.045)*max(h,vline);
            float skirt=1.-smoothstep(.52,1.47,p.y);
            c*=1.-(.12+.09*blot(vec2(angle*7.,p.y*5.)))*skirt;
            c+=vec3(.074,.056,.053)*smoothstep(.90,2.80,p.y)*vis;
        }else if(location==13 && abs(n.z)>.8){
            float rad=length((p.xy-vec2(-.27,1.07))/vec2(.91,.92));
            float rim=exp(-pow((rad-1.02)/.39,2.));
            c+=vec3(.116,.095,.131)*rim;
            float h=ruled((p.y+.07)/.43,.012);
            float vert=ruled(p.x/.86+.50*mod(floor((p.y+.07)/.43),2.),.010);
            c*=1.-.088*max(h,vert);
        }else if(location==14 && abs(n.x)>.9){
            float row=floor(p.y/.29);
            c*=1.-.115*max(ruled(p.y/.29,.020),ruled(p.z/.61+mod(row,2.)*.5,.015));
        }
    }else if(kind==9){
        vec3 ink=texture(globe,vec2(st.x,1.-st.y)).rgb;
        c=ink*(.66+.52*keyLight+.23*max(n.y,0.))+
          vec3(.125,.153,.176)*soft+vec3(.101,.124,.13)*fres+.031*wash;
    }else if(kind==10){
        vec3 enamel=texture(dial,vec2(st.x,1.-st.y)).rgb;
        c=enamel*(.69+.20*keyLight+.11*warm)+soft*vec3(.055,.058,.063);
    }else if(kind==11 || kind==17){
        float ribs=.42+.58*max(0.,dot(n,normalize(vec3(-.32,.48,-.80))));
        float flash=location==15?lightSweep(v):.37;
        if(kind==11)c=vec3(1.07,.833,.569)*(.81+.21*ribs+.26*flash);
        else c=vec3(.62,.50,.38)*(.62+.38*ribs)+vec3(.72,.49,.27)*pow(abs(n.y),3.)+
               vec3(.60,.46,.28)*flash*(.28+.72*ribs);
    }else if(kind==20){
        float pane=blot(st*vec2(5.,9.));
        float reveal=smoothstep(.01,.19,min(min(st.x,1.-st.x),min(st.y,1.-st.y)));
        float curtain=.5+.5*cos(37.*st.x+.58*sin(4.*st.y)+p.z*.17);
        float drape=smoothstep(.29,.47,abs(st.x-.5)+.059*(1.-st.y));
        float interior=bell((st-vec2(.28+.32*sin(floor(p.z*.27)),.53))/vec2(.46,.64));
        c=base*(.46+.22*reveal+.13*pane+.21*interior)-vec3(.103,.074,.054)*drape*(.28+.72*curtain);
        c+=vec3(.081,.090,.125)*fres;
    }else if(kind==22){
        c=texture(stationSign,vec2(st.x,1.-st.y)).rgb*(.68+.19*warm+.20*keyLight)+.025*soft;
    }else if(kind==13){
        vec2 uv=gl_FragCoord.xy/size;
        vec2 tile=vec2(p.x/.67,p.z/.90);
        tile.y+=.5*mod(floor(tile.x),2.);
        vec2 cell=abs(fract(tile+.00001)-.5);
        float gap=smoothstep(.481,.500,max(cell.x,cell.y));
        float grain=blot(p.xz*22.)+.32*blot(p.xz*58.);
        float wet=smoothstep(-.20,.22,blot(p.xz*1.10)+.42*blot(p.xz*3.09));
        vec2 shift=vec2(blot(p.xz*5.7),blot(p.zx*10.3+3.1))*.0025;
        c+=vec3(.036,.033,.043)*grain;
        c*=1.-.27*gap;
        vec3 image=reflectedAt(uv,shift*(1.4-wet),1.+6.*(1.-wet));
        float sheen=(.105+.42*wet+.25*fres)*(1.-gap*.48);
        c=mix(c,image,clamp(sheen,0.,.77))+.032*warm*vec3(1.,.72,.49);
        float pillar=length(vec2((p.x+.16)/.34,(mod(p.z+1.875,3.75)-1.875)/.31));
        c*=1.-.24*exp(-pillar*pillar);
    }else if(kind==14){
        vec2 uv=gl_FragCoord.xy/size;
        vec2 flow=p.xz+vec2(.13,-.18)*clock;
        float noise=blot(flow*vec2(.43,1.9));
        float ripple=.055*sin(dot(p.xz,vec2(5.7,9.4))+clock*2.9+noise*4.)
                    +.039*sin(dot(p.xz,vec2(-4.2,14.1))+clock*2.+noise*1.5);
        float textureRipple=blot(flow*vec2(3.9,11.5))+ .43*blot(flow.yx*vec2(18.,7.));
        float micro=1./(1.+.035*farZ);
        vec2 slope=n.xz+vec2(ripple+textureRipple*.068,textureRipple*.18+ripple*.81)*micro;
        vec2 shift=vec2(-slope.x,slope.y)*vec2(.105,.49)/(1.+farZ*.011);
        vec3 image=reflectedAt(uv,shift,5.+min(12.,farZ*.11));
        float distanceFade=1.-exp(-.014*farZ);
        c=mix(vec3(.081,.125,.165),vec3(.232,.235,.307),distanceFade);
        c=mix(c,image,clamp(.23+.40*fres,.25,.68));
        float crest=smoothstep(.034,.20,slope.y+.44*slope.x);
        float ribs=smoothstep(-.035,.12,textureRipple+.46*ripple);
        c+=vec3(.076,.085,.120)*crest*(.26+.74*ribs)*micro;
        vec2 lampDelta=p.xz-vec2(-.78,5.81);
        vec2 lightAxis=normalize(eye.xz-vec2(-.78,5.81));
        float along=dot(lampDelta,lightAxis);
        float crossWave=abs(dot(lampDelta,vec2(lightAxis.y,-lightAxis.x)));
        float slip=exp(-crossWave*crossWave/(.028+.016*max(0.,along)))*smoothstep(-.35,.72,along)*exp(-max(0.,along)*.15);
        c+=vec3(.40,.255,.122)*slip*smoothstep(-.03,.12,slope.y+ripple)*(.46+.54*lightSweep(v));
        float reef=length((p.xz-vec2(-.78,5.81))/vec2(2.15,1.54));
        float foam=exp(-pow((reef-1.01-.071*sin(clock*1.5))/ .17,2.))
                 *smoothstep(.01,.34,textureRipple+.15*sin(reef*38.-clock*2.));
        c+=vec3(.252,.265,.293)*foam;
    }else if(kind==15 || kind==21){
        float strata=sin(p.y*32.+p.x*2.2-p.z*2.7+2.7*wash);
        float tide=1.-smoothstep(-.03,.24,p.y);
        c*=1.-.30*tide;
        c+=vec3(.077,.070,.080)*(wash+.32*strata)+vec3(.09,.105,.134)*soft*(.20+.80*tide);
        if(kind==15)c+=vec3(.105,.091,.103)*smoothstep(.13,.61,n.y)*(.5+.5*vis);
    }else{
        c+=vec3(.044,.049,.064)*soft+.025*wash;
    }
    if(location!=13){
        float fog=1.-exp(-max(0.,farZ-3.)*(location==14?.040:.015));
        vec3 air=location==14?vec3(.206,.200,.277):vec3(.249,.224,.299);
        c=mix(c,air,fog*.89);
    }
    color=vec4(max(vec3(0.),c),1.);
}
