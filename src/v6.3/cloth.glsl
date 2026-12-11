// A broad pressure front passes from the heading to the hem, away from the tie.
vec3 air(vec2 uv,float side){
    float u=uv.x,v=uv.y;
    float topArc=sin(3.141593*clamp(v/.525,0.,1.));
    float skirt=smoothstep(.55,.95,v);
    float panel=topArc*topArc;
    float freeEdge=.20+.80*smoothstep(0.,1.,u);
    float phase=motion.w*(side<0.?1.14:1.06)+side*.88-1.48*v+.21*u;
    float breath=.84*sin(phase)+.16*sin(1.47*phase+.65*side);
    float swell=.85*sin(phase-.58)+.15*sin(.65*phase+side);
    float openAir=clamp(motion.z,-.07,.18);
    float pleat=sin(13.2*u+.64*side+.70*v);
    float travel=(.061*panel+.092*skirt)*freeEdge;
    float billow=(.079*panel+.112*skirt)*(.35+.65*u);
    float dx=side*travel*(breath+.81*openAir);
    float dz=billow*(swell+openAir*1.52)+.012*(panel+skirt)*pleat*swell;
    float lift=skirt*freeEdge*(.013*swell*swell+.007*(1.+breath));
    return vec3(dx,lift,dz);
}
