// Height and both derivatives come from the same travelling waves.
vec3 swell(vec2 p,float t){
    const vec2 k[4]=vec2[4](vec2(1.64,.73),vec2(-.88,2.16),vec2(.65,-.46),vec2(3.71,1.56));
    const vec4 amp=vec4(.038,.019,.060,.009), speed=vec4(.94,1.24,.66,1.68);
    vec3 wave=vec3(0.);
    for(int i=0;i<4;i++){
        float phase=dot(k[i],p)+speed[i]*t+.91*float(i);
        wave+=amp[i]*vec3(sin(phase),k[i]*cos(phase));
    }
    return wave;
}
