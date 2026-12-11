uniform vec4 musicLight;
uniform float brassShot;
uniform sampler2D sightInk;
void main(){
    vec3 p=world,n=normalize(facing),v=normalize(eye-world);
    n=faceforward(n,-v,n);
    if(kind>=50 && kind<=56){
        vec3 key=normalize(vec3(-.48,1.26,-1.07)),blue=normalize(vec3(.58,.66,1.0));
        vec3 r=reflect(-v,n);
        float face=max(dot(n,key),0.),edge=pow(1.-abs(dot(n,v)),2.8);
        float shadow=visible(roomShadow,keyVP,p,.00125,.00033);
        float woodContact=smoothstep(-1.079,-.96,p.y);
        float occlusion=(.74+.26*woodContact)*(.76+.24*shadow);
        float grain=blot(p.xy*91.+p.z*41.)+.36*blot(p.yz*212.);
        if(kind==55){
            float saw=blot(vec2(p.x*.98,p.z*74.))+.32*blot(vec2(p.x*3.8,p.z*197.));
            color=vec4(albedo*(.54+.37*face)+vec3(.065,.034,.020)*saw+.026*edge,1.);return;
        }
        if(kind==52 || kind==54){
            color=vec4(albedo*(.64+.45*face)*occlusion+.027*grain+.045*edge,1.);return;
        }
        float gold=exp(-pow((r.x+.56)/.33,2.)-pow((r.y-.46)/.66,2.));
        float sky=exp(-pow((r.x-.52)/.66,2.)-pow((r.y-.60)/.27,2.));
        float lip=pow(max(dot(n,normalize(key+v)),0.),54.);
        float cold=pow(max(dot(n,normalize(blue+v)),0.),23.);
        vec3 brass=albedo*(.35+.38*face+.048*grain);
        brass+=vec3(.57,.40,.19)*gold+vec3(.17,.235,.30)*sky;
        brass+=vec3(.49,.38,.23)*lip*(.90+.22*musicLight.w)+vec3(.12,.15,.21)*cold;
        brass+=vec3(.085,.078,.070)*edge;
        if(kind==51) brass*=.79;
        if(kind==56){
            vec2 plate=(st-.5)*.46;
            float radius=length(plate), angle=atan(plate.y,plate.x);
            float faceMask=smoothstep(.173,.177,radius)*(1.-smoothstep(.193,.197,radius));
            float print=texture(sightInk,st).r*faceMask;
            float hairline=sin(radius*36000.)*(1.-smoothstep(.75,3.0,fwidth(radius*36000.)));
            float cut=sin(angle*256.)*(1.-smoothstep(.9,3.,fwidth(angle*256.)));
            brass+=vec3(.022,.018,.013)*hairline+.026*cut*smoothstep(.210,.217,radius);
            brass=mix(brass,vec3(.145,.128,.116),print*.93);
        }
        color=vec4(brass*occlusion,1.);return;
    }
    inheritedWindow();
    if(abs(p.z)<.87 && (kind==2 || kind==3 || kind==20 || kind==8 || kind==21)){
        float rim=clamp(.5+.5*dot(n,normalize(vec3(.70,.36,.48))),0.,1.);
        float light=exp(-dot((p.xy-vec2(-.78,-.65))*vec2(.63,1.17),
                             (p.xy-vec2(-.78,-.65))*vec2(.63,1.17)));
        float grazing=pow(1.-abs(dot(n,v)),2.15);
        color.rgb+=vec3(.103,.060,.028)*light*(.4+.6*rim)*(.50+.50*brassShot);
        color.rgb+=vec3(.023,.042,.073)*grazing*(.61+.39*musicLight.x);
        if(kind==3 || kind==20){
            float threads=sin(st.x*1220.)*cos(st.y*2050.)*(1.-smoothstep(.72,3.,fwidth(st.y*2050.)));
            float fold=.5+.5*dot(n,normalize(vec3(-sign(p.x)*.70,.22,.81)));
            color.rgb=(color.rgb-vec3(.019,.017,.023))*(.86+.21*fold)+.012*threads;
            color.rgb+=vec3(.074,.055,.065)*pow(fold,3.0)*smoothstep(.48,.93,st.x);
        }
        if(kind==2 || kind==8){
            float grain=blot(vec2(st.x*2.1,st.y*96.))+.32*blot(vec2(st.x*7.8,st.y*224.));
            color.rgb+=vec3(.067,.046,.032)*grain;
        }
    }
}
