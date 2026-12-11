uniform float insideMoon;
uniform vec3 moonlightAxis;
void main(){
    windowMaterial();
    if(insideMoon<=0. || abs(world.z)>.78) return;
    vec3 n=normalize(facing);
    if(kind==3 || kind==20){
        n=faceforward(n,normalize(world-eye),n);
        float ridge=max(dot(n,moonlightAxis),0.);
        float hem=smoothstep(.61,.989,st.x);
        color.rgb+=insideMoon*vec3(.046,.064,.094)*(.18+.82*ridge)*(.31+.69*hem);
    }else if(kind==2 || kind==5 || kind==8){
        float bevel=max(dot(n,moonlightAxis),0.);
        float spill=.40+.60*smoothstep(-1.,.90,world.y);
        color.rgb+=insideMoon*vec3(.037,.052,.077)*bevel*spill;
    }
}
