#version 330
in vec3 wp,local,ns,paint;
flat in int kind;
uniform vec3 eye;
uniform mat4 lightVP;
uniform sampler2D cast;
uniform vec4 music; // time, drums, bass, voice
out vec4 outColor;
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float band(float x,float a,float b,float feather){return smoothstep(a-feather,a+feather,x)*(1.-smoothstep(b-feather,b+feather,x));}
void main(){
    float t=music.x;
    vec3 n=normalize(ns),v=normalize(eye-wp);
    float d=distance(wp,eye);
    vec3 col=paint;
    if(kind==9||kind==10){
        float fog=1.-exp(-max(0.,d-14.)*.0075);
        float faceLight=kind==9?(.95+.09*dot(n,normalize(vec3(-.7,.7,-.25)))):.98;
        col=paint*faceLight;
        if(kind==10){
            float r=noise(wp.xz*1.9);
            col+=vec3(.024,.016,.020)*(r-.40);
        }
        col=mix(col,vec3(.50,.423,.515),min(.63,fog));
        outColor=vec4(col,1);return;
    }
    if(kind==7){
        col=mix(paint,vec3(1.,.951,.784),.28);
        outColor=vec4(col,1);return;
    }
    if(kind==8){
        float slat=cos(atan(wp.z-.62,wp.x-3.42)*27.);
        col=paint*(.92+.06*slat+.09*max(n.y,0.))+vec3(.09,.065,.03);
        outColor=vec4(col,1);return;
    }
    vec3 moon=normalize(vec3(-.38,.68,-.64)), lamp=vec3(3.39,1.60,.59);
    vec3 ld=lamp-wp;
    float fall=1./(1.+.46*dot(ld,ld));
    float lampFace=.25+.75*max(0.,dot(n,normalize(ld)));
    float inside=smoothstep(-.53,-.03,wp.z);
    float outsideFront=smoothstep(.12,.74,-n.z)*(1.-smoothstep(-.43,-.14,wp.z));
    float wash=exp(-.20*pow(wp.x-.08,2.)-.17*pow(wp.y-2.0,2.)-.135*pow(wp.z,2.));
    float moonFace=.30+.70*max(dot(n,moon),0.);
    vec3 illum;
    vec3 key=normalize(vec3(-1.49,3.72,3.85)-wp);
    float facing=max(0.,dot(n,key));
    if(kind==13)facing=abs(dot(n,key));
    vec4 lp=lightVP*vec4(wp,1);
    vec3 suv=lp.xyz/lp.w*.5+.5;
    float shadow=1.;
    if(lp.w>0.&&all(greaterThan(suv,vec3(0)))&&all(lessThan(suv,vec3(1)))){
        float check=0.,bias=.00048+.0013*(1.-facing);
        for(int k=0;k<9;k++){
            vec2 delta=vec2(k%3-1,k/3-1)*.00155;
            check+=step(suv.z-bias,texture(cast,suv.xy+delta).r);
        }
        shadow=mix(.25,1.,check/9.);
    }
    vec3 direct=vec3(.48,.376,.232)*facing*shadow;
    illum=vec3(.43,.389,.516)+direct+vec3(.12,.13,.19)*moonFace+
          vec3(.29,.205,.10)*wash+vec3(.65,.41,.166)*fall*lampFace;
    if(wp.z>5.9)illum+=vec3(.56,.36,.16)*exp(-.055*pow(wp.x-.3,2.));
    illum=mix(illum,vec3(.55,.51,.62)+vec3(.11,.115,.16)*moonFace,outsideFront*.90);
    col=paint*illum;
    if(wp.z>.015 && wp.z<6.3){
        float sx=wp.x+.84*wp.z, sy=wp.y+.81*wp.z;
        float feather=.020+.028*wp.z;
        float light=band(sx,-1.48,1.48,feather)*band(sy,1.245,3.31,feather);
        float sashShut=1.-smoothstep(93.433,97.4,t);
        light*=1.-sashShut*(.64*exp(-pow((sx-.77)/(feather+.035),2.)));
        light*=1.-sashShut*(.57*exp(-pow((sy-2.97)/(feather+.034),2.)));
        col+=vec3(.16,.153,.16)*light*(.36+.64*max(n.y,0.));
    }
    if(kind==13){
        float fold=.5+.5*sin(wp.x*42.+wp.y*.41);
        col+=vec3(.068,.052,.066)*fold+vec3(.045,.050,.070)*pow(1.-abs(dot(n,v)),2.);
        col+=(noise(wp.xy*78.)-.5)*.020;
    }
    if(kind==1||kind==6){
        vec2 uv=abs(n.z)>.52?wp.xy:(abs(n.x)>.52?wp.zy:wp.xz);
        col+=(noise(uv*19.)-.50)*.018+(noise(uv*2.1)-.50)*.019;
        if(abs(n.z)>.78&&wp.z>-.10&&wp.z<.13){
            float sidelight=smoothstep(-3.9,1.2,wp.x+wp.y*.46);
            col*=.82+.18*sidelight;
            float trimShadow=band(abs(wp.x),1.60,1.79,.045)*band(wp.y,1.02,3.52,.09);
            col*=1.-.18*trimShadow;
        }
    }
    if(kind==2||kind==4){
        vec2 q=abs(n.y)>.63?wp.xz:(abs(n.z)>.57?wp.xy:wp.zy);
        bool grainX=kind==4||abs(n.y)>.63||(wp.y>3.25||wp.y<1.24);
        float g=grainX?q.y:q.x;float d2=grainX?q.x:q.y;
        float wave=g*73.+1.37*sin(d2*4.+.3*sin(g*7.))+.42*cos(g*23.);
        col+=(.014*cos(wave)+.007*sin(wave*1.91)+.018*(noise(q*7.)-.5))*
               (1.-smoothstep(.32,1.7,fwidth(wave)));
    }
    if(kind==4){
        float sx=wp.x-.49*wp.z, sz=wp.z;
        float beam=band(sx,-1.47,1.48,.085+sz*.033)*band(sz,.17,4.35,.20);
        beam*=.48+.52*smoothstep(.05,.15,abs(sx-.72));
        col+=vec3(.17,.105,.043)*beam;
        float nearLeg=exp(-2.5*pow(wp.x-1.8,2.)-2.8*pow(wp.z-1.21,2.));
        col*=1.-.25*nearLeg;
        float close=smoothstep(95.62,97.98,t);
        float door=band(wp.x+.88*wp.z,-mix(.41,.018,close),.0,.034)*band(wp.z,.26,5.9,.18);
        col+=vec3(.30,.18,.064)*door*(1.-smoothstep(95.62,97.98,t));
    }
    if(kind==3){
        vec3 h=normalize(v+normalize(ld));
        float shine=pow(max(0.,dot(n,h)),22.)*.57+
                    pow(sat(1.-abs(dot(n,v))),3.)*.19;
        col+=vec3(.94,.79,.48)*shine;
    }
    if(kind==5){
        col+=(noise(wp.xy*152.)-.50)*.023;
        col+=vec3(.055,.080,.077)*pow(sat(1.-abs(dot(n,v))),2.);
    }
    if(kind==1||kind==2||kind==4||kind==6)col=mix(col,col*vec3(.981,1.067,1.020)+vec3(0.,.010,.002),smoothstep(.22,.76,max(col.r,col.g)));
    outColor=vec4(clamp(col,0.,1.),1);
}
