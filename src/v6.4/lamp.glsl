uniform float moonCue;
void main(){
    paintedRoom();
    vec3 p=world,n=normalize(facing);
    if(kind==46){
        float rib=.5+.5*cos(12.*atan(p.x-1.49,p.z+2.28));
        float mantle=exp(-pow((p.y+.255)/.102,2.));
        float edge=pow(1.-abs(dot(n,normalize(eye-p))),1.7);
        color.rgb=mix(vec3(.84,.58,.37),vec3(1.18,.99,.74),.28+.43*mantle+.19*rib)
                  +vec3(.13,.094,.055)*edge;
        return;
    }
    if(p.z < -1.30 && p.z > -3.55){
        vec3 toLamp=vec3(1.49,-.257,-2.28)-p;
        float d=dot(toLamp,toLamp);
        float lampLight=(.24+.76*max(dot(n,normalize(toLamp)),0.))/(1.+d*3.2);
        color.rgb+=vec3(.16,.088,.037)*lampLight;
        vec2 shadow=p.xy+vec2(-.34,.26)*(-p.z);
        float arched=1.21-.16*pow(clamp(shadow.x/1.65,-1.,1.),2.);
        float pool=smoothstep(-.14,.21,min(min(1.48-abs(shadow.x),arched-shadow.y),shadow.y+1.05));
        pool*=.50+.50*smoothstep(.007,.13,abs(shadow.x-.04));
        color.rgb+=moonCue*(vec3(.059,.065,.092)*pool + vec3(.22,.139,.046)*(.37+.63*lampLight));
    }
    if(abs(p.z)<.60){
        float whiteRim=pow(max(dot(n,normalize(vec3(-.64,.74,.31))),0.),2.);
        float outline=exp(-min(abs(abs(p.x)-1.61),min(abs(p.y-1.21+.059*p.x*p.x),abs(p.y+1.16)))*3.9);
        float darkWall=kind==0?1.:0.;
        color.rgb+=moonCue*(vec3(.111,.136,.19)*outline*(.24+.76*whiteRim)
                          +darkWall*vec3(.012,.020,.043)*exp(-length(p.xy-vec2(-1.3,.9))*.7));
    }
}
