// Appended to the previous room materials, with their shadow maps and paint textures.
uniform sampler2D surveyInk;
void main(){
    vec3 p=world,n=normalize(facing),v=normalize(eye-p);
    if(kind==3 || kind==20){
        n=faceforward(n,-v,n);
        float inward=-sign(p.x);
        vec3 key=normalize(vec3(inward*.73,.40,.70)), lamp=normalize(vec3(.46,.34,-.69));
        float moon=.42+.58*dot(n,key), warm=.43+.57*dot(n,lamp);
        float wrap=clamp(.56*moon+.34*warm+.12,0.,1.);
        float hemLight=smoothstep(.73,1.,st.x);
        float pool=.77+.23*smoothstep(-1.26,.87,p.y);
        float grazing=pow(1.-abs(dot(n,v)),2.6);
        float weave=blot(st*vec2(30.,6.))+.40*blot(st*vec2(92.,21.));
        float thread=sin(612.*st.x+.83*sin(23.*st.y))*(1.-smoothstep(.5,2.6,fwidth(st.x*612.)));
        vec3 linen=mix(vec3(.117,.107,.164),vec3(.315,.266,.355),smoothstep(.14,.91,wrap))*pool;
        linen+=vec3(.057,.058,.085)*moon*hemLight+vec3(.046,.031,.020)*warm;
        linen+=vec3(.032,.027,.045)*grazing+.023*weave+.004*thread;
        if(kind==20) linen+=vec3(.025,.022,.025)*(.45+.55*wrap);
        color=vec4(linen,1.);return;
    }
    previousSurface();
    if(kind==6){
        vec2 q=(st-vec2(.50,.525))*vec2(1.07,1.);
        float r=length(q);
        vec2 uv=vec2(.52,.48)+mat2(.76,.26,.26,-.76)*q;
        vec3 print=texture(surveyInk,uv).rgb*vec3(.91,.97,.96);
        vec3 stock=mix(albedo,print,1.-smoothstep(.335,.342,r));
        stock=mix(stock,vec3(.54,.60,.52),lineAt(r-.343,.0018)*.73);
        float crossHair=(lineAt(q.x,.0011)+lineAt(q.y,.0011))*smoothstep(.30,.34,r)*(1.-smoothstep(.344,.368,r));
        stock=mix(stock,vec3(.51,.56,.49),crossHair*.68);
        color.rgb*=stock/max(printInk(st),vec3(.15));
    }
    if(p.z < -1.08 && (kind<12 || kind==22 || kind==23)){
        // Grazing window light crosses wall, instrument, bench and floor continuously.
        vec2 q=p.xy+vec2(.37,-.23)*(-p.z);
        float head=1.24-.13*pow(clamp(q.x/1.68,-1.,1.),2.);
        float aperture=smoothstep(-.23,.21,min(min(1.51-abs(q.x),head-q.y),q.y+1.09));
        float stile=1.-.45*exp(-pow((q.x-.035)/(.14+.024*abs(p.z)),2.));
        float moon=aperture*stile;
        float lamplight=gauss((p.xy-vec2(.83,.79))/vec2(1.38,.98));
        float fill=.29+.45*moon+.26*lamplight;
        color.rgb*=mix(vec3(.78,.777,.87),vec3(1.03,1.012,.978),fill);
        color.rgb+=vec3(.046,.052,.060)*moon+vec3(.062,.037,.012)*lamplight;
        if(kind==1 || kind==9){
            float plaster=blot(p.xy*1.36)+.32*blot(p.xy*8.1);
            color.rgb+=vec3(.037,.026,.021)*plaster*(.52+.48*fill);
        }
    }
    if((kind==2 || kind==8) && abs(p.z)<.63){
        float inner=smoothstep(.83,1.64,abs(p.x));
        float rim=pow(1.-abs(dot(n,v)),3.);
        color.rgb*=.91+.085*max(0.,n.y)-.058*inner;
        color.rgb+=vec3(.038,.041,.055)*rim*(.43+.57*smoothstep(.16,1.06,p.y));
    }
    if(kind==0){
        float pool=gauss((p.xy-vec2(-1.32,.93))/vec2(2.2,1.71));
        color.rgb*=vec3(.93,.93,1.01);
        color.rgb+=vec3(.024,.017,.029)*pool;
    }
}
