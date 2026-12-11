// Center, height and presence use the same layout as the labels and note geometry.
uniform vec3 lanes[10];
uniform float gridPhase;

float noteY(float n){
    float height=lanes[0].y;
    return lanes[0].x+(67.-n)/44.*(height-2.*min(18.,height*.17));
}

void main(){
    vec2 p=vec2(uv.x,1.-uv.y)*vec2(1920.,1080.);
    vec3 bg=texture(scenery,uv).rgb;
    float lower=smoothstep(310.,670.,p.y);
    float wash=.29+.42*lower+.09*exp(-pow((p.y-280.)/132.,2.));
    vec3 c=mix(bg,vec3(.025,.034,.079)+bg*vec3(.42,.44,.54),wash);
    c*=1.-(.13+.20*lower)*smoothstep(.34,.83,dot(bg,vec3(.24,.67,.09)));
    float veil=smoothstep(292.,405.,p.y)*(1.-smoothstep(990.,1070.,p.y));
    c=mix(c,vec3(.050,.066,.128),veil*(.16+.13*lower));

    float y=p.y-arch(p.x);
    float field=smoothstep(296.,320.,p.x)*(1.-smoothstep(1746.,1772.,p.x));
    float first=lanes[0].x-lanes[0].y*.5, last=lanes[9].x+lanes[9].y*.5;
    float bounds=smoothstep(first-3.,first+5.,y)*(1.-smoothstep(last-5.,last+3.,y));
    float time=clock+(p.x-cursor)/speed, f=clamp(time*60.,0.,float(frames-1));
    float available=field*step(0.,time)*step(time,float(frames-1)/60.);
    float phase=(time-gridPhase)/beat;
    float grid=abs(fract(phase+.5)-.5)*beat*speed;
    float bar=abs(fract(phase*.25+.5)-.5)*4.*beat*speed;
    c+=ice*field*bounds*(line(grid,.62)*.043+line(bar,.82)*.069);
    float history=1.-smoothstep(cursor-15.,cursor+58.,p.x);
    float reading=exp(-abs(p.x-cursor)/65.);
#ifndef SEPARATE_VOCAL_STAVES
    const float pitchMarks[7]=float[](48.,53.,60.,65.,72.,77.,84.);
    for(int i=0;i<7;i++)
        c+=ice*line(y-noteY(pitchMarks[i]),.57)*field*.12*lanes[0].z*smoothstep(32.,98.,lanes[0].y);
#endif

    for(int i=1;i<10;i++){
        vec3 lane=lanes[i];
        float h=lane.y, local=y-lane.x;
        if(lane.z<.005 || abs(local)>h*.5 || h<2.)continue;
        float q=.5-local/max(1.,h-6.);
        vec3 pigment=i==1?ice:i==2||i==3||i==6?gold:i==4||i==7?rose:i==5?lilac:i==9?mint:ice;
        if(i==9){
            vec4 bass=valueAt(f);
            float d=abs(local+clamp(bass.r-41.,-14.,14.)*h*.021);
            float width=(.045+.075*bass.g)*h;
            float ribbon=1.-smoothstep(width,width+1.3,d)+.17*exp(-d/6.);
            c+=pigment*ribbon*(.42+.35*history+.25*reading)*sqrt(max(0.,bass.g))*available*lane.z;
        } else if(i<=5 && q>=0. && q<=1.){
            float s=i<=2 ? bandAt(vocalBands,f,q*15.)[i-1] : bandAt(colourBands,f,q*15.)[i-3];
#ifdef MERGED_VOCAL_TONE
            if(i<=2) s*=.57;
#endif
            float filament=.82+.18*cos(q*15.*6.28318);
            c+=pigment*pow(max(0.,s),1.08)*filament*(.50+.43*history+.26*reading)*available*lane.z;
        }
        float rail=i>=6 ? line(local,.55) : line(local-h*.46,.55);
        c+=pigment*rail*field*lane.z*.115;
    }
    c+=mix(ice,gold,.52)*(line(p.x-cursor,.76)+.22*exp(-abs(p.x-cursor)/4.))*bounds*.43;
    color=vec4(mix(bg,c,fade),1.);
}
