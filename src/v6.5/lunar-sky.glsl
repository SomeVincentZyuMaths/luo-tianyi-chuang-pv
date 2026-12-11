#define MODELLED_MOON
uniform vec3 lunarDirection;
uniform float lunarRadius,lunarShot;
vec3 lunarSky(vec3 background,vec3 ray){
    // Atmospheric scattering around the astronomical direction, behind every surface in the room.
    float distanceToLimb=max(0.,length(ray-lunarDirection)-lunarRadius);
    float inner=exp(-distanceToLimb/(.30*lunarRadius));
    float broad=exp(-distanceToLimb/(1.28*lunarRadius));
    float luminance=dot(background,vec3(.21,.72,.07));
    float exposure=.84-.29*smoothstep(.18,.72,luminance);
    vec3 c=background*mix(1.,exposure,lunarShot)*(1.-.18*inner);
    return c+vec3(.091,.088,.108)*inner+vec3(.022,.026,.045)*broad;
}
