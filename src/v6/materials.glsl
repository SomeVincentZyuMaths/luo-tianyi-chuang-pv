void main(){
    vec3 p=world,n=normalize(facing),v=normalize(eye-p);
    if(kind==3 || kind==20){
        n=faceforward(n,-v,n);
        vec3 inward=normalize(vec3(-sign(p.x)*.78,.29,.53));
        float ridge=.5+.5*dot(n,inward);
        float filaments=blot(st*vec2(38.,3.4))+.38*blot(st*vec2(98.,12.));
        float warp=sin(520.*st.x+.76*sin(39.*st.y))*(1.-smoothstep(.5,2.5,fwidth(520.*st.x)));
        float nap=pow(1.-abs(dot(n,v)),2.2);
        float warm=smoothstep(.63,1.,st.x)*(.30+.70*ridge);
        vec3 c=mix(vec3(.079,.068,.132),vec3(.269,.213,.332),smoothstep(.10,.91,ridge));
        c+=vec3(.071,.061,.094)*nap+vec3(.093,.061,.042)*warm;
        c+=vec3(.031,.022,.043)*filaments+.007*warp;
        if(kind==20)c+=vec3(.056,.044,.049)*(.43+.57*ridge);
        color=vec4(c,1.);return;
    }
    if(kind==21){
        float twine=blot(p.xy*103.)+.45*blot(p.zy*69.);
        color=vec4(albedo*(.55+.34*max(0.,dot(n,normalize(vec3(-.62,.71,-.30)))))+.033*twine,1.);return;
    }
    shadeSet();
    if(kind==5 && abs(p.z)<.40){
        vec3 r=reflect(-v,n);
        float strip=gauss(vec2((r.x+.50)/.37,(r.y-.42)/.66));
        float softbox=gauss(vec2((r.x-.44)/.68,(r.y-.69)/.49));
        float patina=.83+.22*blot(p.xy*54.+p.z*27.);
        vec3 bronze=albedo*(.42+.32*max(0.,dot(n,normalize(vec3(-.74,.65,-.28)))));
        bronze+=vec3(.45,.32,.17)*strip+vec3(.26,.25,.30)*softbox;
        bronze+=vec3(.061,.076,.109)*pow(1.-abs(dot(n,v)),2.);
        color.rgb=bronze*patina;
    }
    if((kind==2 || kind==8) && abs(p.z)<.62){
        float streak=blot(st*vec2(2.3,51.))+.40*blot(st*vec2(5.,122.));
        float lightSide=smoothstep(-1.65,1.0,-p.x+.29*p.y);
        color.rgb*=vec3(.845,.832,.871)+.062*lightSide;
        color.rgb+=vec3(.043,.027,.022)*streak;
        color.rgb+=vec3(.041,.035,.044)*pow(1.-abs(dot(n,v)),3.1)*(.42+.58*lightSide);
    }
    if(kind==12){
        float well=exp(-length(max(abs(p.xy-vec2(0.,.03))-vec2(1.60,1.12),0.))*4.6);
        color.rgb=mix(color.rgb,color.rgb*vec3(.52,.54,.69),.61+.24*well);
        color.rgb+=vec3(.018,.014,.027)*(blot(p.xy*2.3)+.30*blot(p.xy*22.));
    }
    if(kind==22){
        float across=st.y+.014*sin(st.x*2.7)+.009*blot(st*3.4);
        float latewood=blot(vec2(st.x*.69,across*15.))+ .36*blot(vec2(st.x*1.6,across*47.));
        float pore=blot(vec2(st.x*4.1,across*157.));
        vec3 key=normalize(keyPos-p);
        float face=max(0.,dot(n,key));
        float varnish=pow(max(0.,dot(n,normalize(key+v))),18.);
        color.rgb=albedo*(.81+.21*face+.035*n.y)+vec3(.041,.028,.019)*latewood
                  +vec3(.016,.011,.008)*pore+vec3(.044,.031,.022)*varnish;
    }
    if(kind==23){
        float fuzz=pow(1.-abs(dot(n,v)),2.1);
        float nap=blot(st*vec2(18.,5.4))+.42*blot(st*vec2(25.,49.));
        vec3 key=normalize(keyPos-p);
        color.rgb=albedo*(.72+.23*max(0.,dot(n,key))+.075*n.y)
                 +vec3(.108,.085,.102)*fuzz+vec3(.032,.026,.033)*nap;
    }
    if(p.z<-1.65 && (kind<12 || kind==22 || kind==23)){
        // A large warm interior source is crossed by a cool, soft-edged projection of the casement.
        vec2 hit=p.xy+vec2(.35,.31)*(-p.z);
        float lintel=1.23-.16*pow(clamp(hit.x/1.65,-1.,1.),2.);
        float light=smoothstep(-.10,.27,min(min(1.54-abs(hit.x),lintel-hit.y),hit.y+1.10));
        light*=.58+.42*smoothstep(.012,.18,abs(hit.x+.009));
        float lamplight=gauss((p.xy-vec2(1.76,.84))/vec2(1.42,1.10));
        float roomfill=gauss((p.xy-vec2(-.42,.60))/vec2(2.15,1.80));
        color.rgb*=mix(vec3(.73,.72,.78),vec3(1.,.99,.94),.23+.41*roomfill+.33*lamplight);
        color.rgb+=vec3(.027,.040,.062)*light+vec3(.044,.027,.013)*lamplight;
        if(kind==1 && abs(n.z)>.8){
            float pooling=gauss((p.xy-vec2(-1.38,-1.01))/vec2(1.04,.46));
            color.rgb*=1.-.16*pooling;
        }
        if(kind==4){
            float nap=blot(st*vec2(27.,43.))+.36*blot(st*vec2(129.,83.));
            color.rgb+=vec3(.032,.023,.025)*nap;
            color.rgb*=.94+.075*smoothstep(-.30,.80,n.y);
        }
    }
    if(kind==2 && n.y>.82 && p.y< -1.44){
        float row=floor((p.z+.17)/.215);
        float ends=abs(fract((p.x+row*.719)/1.93+.5)-.5)*1.93;
        float seam=min(ends,abs(fract((p.z+.17)/.215+.5)-.5)*.215);
        float joint=1.-smoothstep(.001,.006+fwidth(seam),seam);
        float contact=gauss((p.xz-vec2(-1.35,-2.34))/vec2(.97,.39))
                      +.67*gauss((p.xz-vec2(.11,-2.14))/vec2(.22,.20));
        color.rgb*=1.-.26*clamp(contact,0.,1.)-.067*joint;
        color.rgb+=vec3(.021,.014,.013)*blot(vec2(p.x*.80,(p.z+.011*sin(p.x*2.3))*19.));
    }
}
