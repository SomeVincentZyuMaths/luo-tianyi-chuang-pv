#version 330
in vec3 world,norm,base;
in vec2 st;
flat in int kind;
uniform vec3 eye;
uniform mat4 keyVP;
uniform sampler2D chart,dial,paper,behind;
uniform sampler2DShadow depthMap;
uniform vec2 size;
out vec4 color;

float dye(vec2 p){return texture(paper,p/8.).g-.5;}
float bell(vec2 v){return exp(-dot(v,v));}
const vec2 taps[12]=vec2[12](vec2(.16,-.06),vec2(-.22,.20),vec2(.44,.19),vec2(-.32,-.48),
    vec2(.12,.52),vec2(.51,-.44),vec2(-.73,-.01),vec2(.19,-.79),vec2(.72,.48),vec2(-.45,.77),
    vec2(-.65,-.67),vec2(.93,-.12));
float visibility(vec3 p,vec3 n,vec3 light){
    vec4 h=keyVP*vec4(p,1.);
    vec3 q=h.xyz/h.w*.5+.5;
    if(any(lessThan(q,vec3(0)))||any(greaterThan(q,vec3(1))))return 1.;
    float bias=.00032+.00072*(1.-max(0.,dot(n,light)));
    float sum=0.;
    for(int i=0;i<12;i++)sum+=texture(depthMap,vec3(q.xy+taps[i]*(.0026+.0020*max(0.,.39-p.y)),q.z-bias));
    return sum/12.;
}
void main(){
    vec3 p=world, v=normalize(eye-p), n=normalize(norm);
    n=faceforward(n,-v,n);
    vec3 l=normalize(vec3(-1.43,2.45,.23)-p);
    vec3 r=reflect(-v,n);
    if(kind==13){
        vec2 uv=gl_FragCoord.xy/size;
        vec3 image=texture(behind,uv+.00055*n.xz).rgb;
        float edge=pow(1.-abs(dot(v,n)),3.);
        float reflection=bell(vec2((r.x+.65)/.16,(r.z+.38)/.74));
        color=vec4(image*vec3(.972,.986,.993)+vec3(.055,.086,.090)*(.27+edge)
                   +vec3(.22,.228,.192)*reflection,1.);
        return;
    }
    float shadow=visibility(p,n,l);
    vec2 footprint=p.xz+vec2(.80,-.44)*p.y;
    float ray=dot(footprint,vec2(.876,.482));
    float light=smoothstep(-1.00,-.51,ray)*(1.-smoothstep(.86,1.37,ray));
    float mullion=1.-.57*exp(-pow((ray+.35)/.075,2.))-.31*exp(-pow((ray-.78)/.064,2.));
    float sun=light*mullion*max(.0,dot(n,l))*shadow;
    float cool=clamp(.37+.34*n.y+.22*n.z,0.,1.);
    vec3 pigment=base;
    float noise=dye(p.xz*29.)+.36*dye(p.xy*85.);
    if(kind==0){
        vec2 plane=abs(n.y)>.52?p.xz:p.xy;
        float across=plane.y+.013*sin(2.3*plane.x)+.008*dye(plane*vec2(1.7,6.));
        float coarse=dye(vec2(plane.x*.72,across*19.))+.46*dye(vec2(plane.x*1.91,across*57.));
        float theta=across*770.+2.3*sin(plane.x*5.2+across*67.)+2.1*coarse;
        float vessels=sin(theta)*(1.-smoothstep(.52,3.1,fwidth(theta)));
        pigment+=vec3(.100,.069,.048)*coarse+.011*vessels;
    }else if(kind==1 || kind==2){
        if(kind==1)pigment=texture(chart,st).rgb;
        pigment+=.018*dye(st*vec2(37.,18.))+.012*noise;
    }else if(kind==4){
        pigment=texture(dial,vec2(st.x,1.-st.y)).rgb;
    }else if(kind==7 || kind==8){
        vec2 cloth=vec2(p.x,p.y+.28*p.z);
        float weft=sin(695.*cloth.x+.65*sin(33.*cloth.y))*cos(766.*cloth.y);
        weft*=1.-smoothstep(.7,2.9,max(fwidth(695.*cloth.x),fwidth(766.*cloth.y)));
        pigment+=.031*noise+weft*(kind==7?.013:.007);
    }else if(kind==11){
        pigment+=.073*dye(p.xy*2.6)+.026*dye(p.xy*17.);
    }
    vec3 fill=mix(vec3(.40,.405,.54),vec3(.59,.59,.69),cool);
    vec3 lit=pigment*(fill+vec3(.65,.535,.35)*sun);
    lit+=vec3(.033,.023,.014)*light*shadow*max(n.y,0.);
    if(kind==0){
        float sheen=pow(max(0.,dot(n,normalize(v+l))),17.);
        lit+=vec3(.095,.071,.043)*sheen*shadow;
    }
    if(kind==3){
        float window=bell(vec2((r.x+.54)/.29,(r.z+.19)/.85));
        float sky=bell(vec2((r.x-.57)/.62,(r.z+.54)/.47));
        float bright=pow(max(0.,dot(n,normalize(v+l))),35.);
        lit=pigment*(.42+.29*sun+.085*noise)+window*vec3(.53,.40,.23)
            +sky*vec3(.19,.22,.23)+vec3(.27,.21,.13)*bright*shadow;
    }
    if(kind==7)lit+=vec3(.068,.069,.066)*pow(1.-abs(dot(n,v)),3.);
    if(kind==1 || kind==2 || kind==0){
        vec2 d=(p.xz-vec2(.415,-.118))/vec2(.155,.148);
        float compassContact=exp(-max(dot(d,d)-.56,0.)*3.1);
        float bagContact=bell((p.xz-vec2(-.63,-.425))/vec2(.40,.17));
        lit*=1.-.17*compassContact-.21*bagContact;
    }
    color=vec4(lit,1.);
}
