#version 330
in vec3 wp,local,ns,paint;
flat in int kind;
uniform vec3 eye;
uniform vec4 music;
uniform float angle;
uniform float bands[24];
uniform sampler2D portrait;
out vec4 outColor;
float sat(float x){return clamp(x,0.,1.);}
float gaussian(float x,float s){return exp(-x*x/(s*s));}
float strip(float x,float lo,float hi,float f){return smoothstep(lo-f,lo+f,x)*(1.-smoothstep(hi-f,hi+f,x));}
void overlay(inout vec3 prem,inout float a,vec3 c,float k){
    k=clamp(k,0.,1.);prem=mix(prem,c,k);a=a*(1.-k)+k;
}
void main(){
    float t=music.x, dx=t-71.642;
    float hit=dx<0.?0.:exp(-2.1*dx);
    float recoil=hit*sin(dx*21.);
    vec3 V=normalize(eye-wp), N=normalize(ns);
    float fres=pow(1.-abs(dot(N,V)),2.6);
    vec2 q=local.xy;
    vec3 prem=vec3(0);float a=0.;
    overlay(prem,a,vec3(.49,.54,.67),.060+.16*fres);
    // Reflected ceiling light and glazing highlights retain a faint second surface.
    float sl=q.x+.57*q.y+.24*V.x+.20*V.y;
    float wash=strip(sl,.22,.59,.11)*strip(q.y,1.24,3.34,.12);
    overlay(prem,a,vec3(.94,.82,.68),wash*(.066+.06*fres));
    float glint=gaussian(sl-.21-.102*recoil,.012)+.5*gaussian(sl-.254+.057*recoil,.008);
    overlay(prem,a,vec3(.81,.91,.88),glint*(.15+.15*hit));
    float oblique=gaussian(sl-1.83,.029)+.28*gaussian(sl-1.75,.015);
    overlay(prem,a,vec3(.89,.78,.76),oblique*(.12+.06*fres));
    float contact=sat(1.-min(min(q.x+1.465,1.465-q.x),min(q.y-1.26,3.28-q.y))/.048);
    overlay(prem,a,vec3(.57,.74,.72),pow(contact,2.)*.33);
    // A true logarithmic spectrum grows out of an etched lower edge of this leaf.
    float bx=(q.x+1.415)/2.83*24.;int id=int(clamp(floor(bx),0.,23.));
    float mask=strip(q.x,-1.415,1.415,.013);
    float cell=abs(fract(bx)-.5);
    float column=(1.-smoothstep(.423,.485,cell))*mask;
    float instrumental=smoothstep(71.64,75.87,t)*(1.-smoothstep(92.38,93.44,t));
    float loud=.14+.22*music.y+.16*music.z+.66*instrumental;
    float b=bands[id];
    float adjacent=bands[clamp(id+(fract(bx)>.5?1:-1),0,23)];
    float shoulder=mix(b,adjacent,.48*smoothstep(.17,.50,cell));
    float hh=(.012+.32*pow(shoulder,1.40))*loud;
    float base=1.344+.012*sin(q.x*2.18);
    float y=q.y-base;
    float body=column*strip(y,-.006,hh,.008);
    float root=mask*gaussian(y,.011+.005*loud);
    float tail=column*strip(-y,.006,.53*hh,.013)*exp(-abs(y)*15.);
    vec3 hue=mix(vec3(.58,.82,.81),vec3(.97,.83,.64),.37+.35*sin(float(id)*.36+.64));
    float micro=.78+.22*(.5+.5*cos(bx*31.416));
    float washBand=1.-.57*smoothstep(.0,max(.008,hh),max(0.,y));
    overlay(prem,a,hue,body*micro*washBand*(.12+.47*instrumental+.07*b));
    overlay(prem,a,vec3(.91,.88,.75),root*(.27+.42*instrumental));
    overlay(prem,a,hue,tail*(.12+.37*instrumental)*micro);
    float note=column*gaussian(y-hh,.007)*(.09+.30*b)*instrumental;
    overlay(prem,a,vec3(.95,.93,.78),note);
    // The portrait first resolves on impact; both surfaces slip against the stopped camera.
    float presence=smoothstep(71.61,71.86,t)*(1.-smoothstep(73.39,75.20,t));
    if(presence>.0005){
        vec2 artUV=vec2((q.x-.20)/.89+.5+.065*(V.x-.04),.49-(q.y-2.12)/1.05+.027*V.y);
        vec2 offset=vec2(.018+.075*recoil,.002+.013*recoil);
        vec4 fg=texture(portrait,clamp(artUV-offset*.24,0.,1.));
        vec4 ghost=texture(portrait,clamp(artUV+offset,0.,1.));
        float clip=strip(artUV.x,.001,.999,.025)*strip(artUV.y,.001,.996,.02);
        float fade=1.-smoothstep(.82,1.0,artUV.y);
        float edge=abs(ghost.a-fg.a);
        overlay(prem,a,vec3(.64,.90,.88),edge*presence*clip*fade*(.25+.22*hit));
        overlay(prem,a,fg.rgb,fg.a*presence*clip*fade*.64);
    }
    float impulse=hit*gaussian(length((q-vec2(-.04,2.13))*vec2(1.,1.2))-max(0.,dx)*.94,.017);
    overlay(prem,a,vec3(.86,.90,.86),impulse*.40);
    outColor=vec4(prem/max(a,.0001),a);
}
