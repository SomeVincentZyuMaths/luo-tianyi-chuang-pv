uniform sampler2D sky;
vec3 stars(vec3 d){
    vec3 center=normalize(vec3(-.24,.23,1.));
    vec3 tangent=normalize(vec3(-.73,.64,0.)-center*dot(vec3(-.73,.64,0.),center));
    vec3 pole=normalize(cross(tangent,center));
    vec2 uv=vec2(.5+atan(dot(d,tangent),dot(d,center))/6.2831853,
                 .5-asin(clamp(dot(d,pole),-1.,1.))/3.1415927);
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    dx.x-=round(dx.x);dy.x-=round(dy.x);
    vec3 resolved=textureGrad(sky,uv,dx,dy).rgb;
    vec2 texel=1./vec2(textureSize(sky,0));
    // The diffuse exposure carries the dust lanes. Only the stronger stellar cores pierce it.
    vec3 dust=textureGrad(sky,uv,vec2(max(length(dx/texel)*3.4,4.)*texel.x,0.),
                                vec2(0.,max(length(dy/texel)*3.4,4.)*texel.y)).rgb;
    vec3 detail=resolved-dust;
    float peak=max(detail.r,max(detail.g,detail.b));
    float silver=smoothstep(.075,.37,peak);
    vec3 c=dust+detail*(.20+1.08*silver);
    float light=dot(c,vec3(.213,.715,.072));
    c=mix(vec3(light),c,1.18)*vec3(.93,.90,1.03);
    c*=.79+.19*smoothstep(.12,.79,light);
    return max(c,vec3(0.));
}
