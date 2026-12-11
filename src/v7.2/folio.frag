#version 330
uniform sampler2D scenery,levels,colourBands,vocalBands;
uniform vec2 size;
uniform float clock,beat,cursor,speed,interlude,solo,fade;
uniform int frames;
in vec2 uv;
out vec4 color;

const vec3 ice=vec3(.53,.86,.98), mint=vec3(.44,.93,.79);
const vec3 gold=vec3(1.,.74,.45), rose=vec3(.97,.62,.70), lilac=vec3(.77,.70,1.);
float line(float delta,float radius){return 1.-smoothstep(radius-.55,radius+.7,abs(delta));}
float arch(float x){float u=(x-cursor)/840.;return -16.*u*u+3.*u;}
ivec2 address(int i){return ivec2(i%1024,i/1024);}
vec4 valueAt(float f){
    int i=int(floor(f)),j=min(i+1,frames-1);
    return mix(texelFetch(levels,address(i),0),texelFetch(levels,address(j),0),fract(f));
}
vec3 bandAt(sampler2D tex,float f,float k){
    int i=int(floor(f)),j=min(i+1,frames-1);
    int lo=int(clamp(floor(k),0.,15.)), hi=min(lo+1,15);
    ivec2 a=address(i),b=address(j);
    vec3 u=mix(texelFetch(tex,ivec2(a.x,a.y*16+lo),0).rgb,
               texelFetch(tex,ivec2(b.x,b.y*16+lo),0).rgb,fract(f));
    vec3 v=mix(texelFetch(tex,ivec2(a.x,a.y*16+hi),0).rgb,
               texelFetch(tex,ivec2(b.x,b.y*16+hi),0).rgb,fract(f));
    return mix(u,v,fract(clamp(k,0.,15.)));
}

void main(){
    vec2 p=vec2(uv.x,1.-uv.y)*vec2(1920.,1080.);
    vec3 bg=texture(scenery,uv).rgb;
    float luminance=dot(bg,vec3(.24,.67,.09));
    float lower=smoothstep(310.,670.,p.y);
    float editorial=.29+.42*lower+.09*exp(-pow((p.y-280.)/132.,2.));
    // Lift deep blue shadows and hold down the bright paper on the desk shot.
    vec3 canvas=mix(bg,vec3(.025,.034,.079)+bg*vec3(.42,.44,.54),editorial);
    canvas*=1.-(.13+.20*lower)*smoothstep(.34,.83,luminance);
    float veil=smoothstep(292.,405.,p.y)*(1.-smoothstep(990.,1070.,p.y));
    canvas=mix(canvas,vec3(.050,.066,.128),veil*(.16+.13*lower));
    vec3 c=canvas;
    float bow=arch(p.x), y=p.y-bow;
    float field=smoothstep(296.,320.,p.x)*(1.-smoothstep(1746.,1772.,p.x));
    float time=clock+(p.x-cursor)/speed;
    float f=clamp(time*60.,0.,float(frames-1));
    float valid=step(0.,time)*step(time,float(frames-1)/60.);
    float phase=time/beat;
    float grid=abs(fract(phase+.5)-.5)*beat*speed;
    float bar=abs(fract(phase*.25+.5)-.5)*4.*beat*speed;
    float bounds=smoothstep(419.,441.,y)*(1.-smoothstep(950.,980.,y));
    c+=ice*field*bounds*(line(grid,.62)*.043+line(bar,.85)*.068);
    float guide[7]=float[](434.,464.,506.,536.,578.,608.,650.);
    for(int i=0;i<7;i++){
        float at=guide[i];
        c+=ice*line(y-at,.62)*field*.11*(1.-interlude);
    }
    float levelsY[7]=float[](697.,737.,777.,829.,884.,925.,966.);
    float shiftY[7]=float[](0.,19.,38.,80.,0.,0.,0.);
    for(int i=0;i<7;i++) c+=mix(ice,lilac,.6)*line(y-levelsY[i]-shiftY[i]*interlude,.6)*field*.10
                              *(1.-solo)*(i>=4?1.-interlude:1.);
    float history=1.-smoothstep(cursor-15.,cursor+58.,p.x);
    float reading=exp(-abs(p.x-cursor)/65.);
    vec4 v=valueAt(f);
    float available=field*valid;
    // The bass is a continuous ribbon. Position is fundamental pitch, thickness is energy.
    float pitch=clamp(v.r-41.,-14.,14.);
    float center=829.+80.*interlude-pitch*1.2, d=abs(y-center);
    float bcore=1.-smoothstep(2.+4.2*v.g,3.2+4.2*v.g,d);
    float bass=bcore+.19*exp(-d/7.);
    c+=mint*bass*(.40+.34*history+.24*reading)*sqrt(max(0.,v.g))*available*(1.-solo);

    for(int j=0;j<2;j++){
        float q=((j==0?749.:865.)+41.-y)/82.;
        if(solo<=0. || q<0. || q>1.)continue;
        float intensity=bandAt(vocalBands,f,q*15.)[j];
        c+=mix(ice,gold,float(j))*(.18+1.00*pow(max(0.,intensity),1.1))*intensity
           *available*solo*(.55+.38*history+.18*reading)*(.82+.18*cos(q*15.*6.283));
    }

    for(int j=0;j<3;j++){
        float baseline=884.+41.*float(j);
        float height=34.;
        if(interlude>.001){
            float focusY=496.+float(j)*59.;
            float focusHeight=49.;
            float q=(focusY+focusHeight*.5-y)/focusHeight;
            if(q>=0. && q<=1.){
                float s=bandAt(colourBands,f,q*15.)[j];
                vec3 pigment=j==0?gold:j==1?rose:lilac;
                float glow=pow(max(0.,s),1.18)*(.25+.46*history+.29*reading);
                c+=pigment*glow*available*interlude*(.82+.18*cos(q*15.*6.283));
            }
        }
        float q=(baseline+height*.5-y)/height;
        if(q<0. || q>1.)continue;
        float s=bandAt(colourBands,f,q*15.)[j];
        vec3 pigment=j==0?gold:j==1?rose:lilac;
        float filament=.77+.23*cos(q*15.*6.283);
        c+=pigment*pow(max(0.,s),1.12)*available*filament*(.38+.45*history+.27*reading)*(1.-solo)*(1.-interlude);
    }
    float filmline=line(p.x-cursor,.78)+.22*exp(-abs(p.x-cursor)/4.);
    c+=mix(ice,gold,.52)*filmline*bounds*.42;
    color=vec4(mix(bg,c,fade),1.);
}
