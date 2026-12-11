// Fractions of a stop confined to the outer putty corners. All coordinates are on the sash.
vec3 cornerLight(vec3 source,vec2 st,vec3 normal,vec3 towardEye){
    bool left=st.x<0.;
    float jamb=abs(st.x-(left?-1.57:1.521));
    float head=abs(st.y-(1.207-.164*st.x*st.x/(1.65*1.65)));
    float sill=abs(st.y+1.087);
    vec2 reach=left?vec2(.285,.160):vec2(.188,.115);
    float pocket=1.-smoothstep(.06,1.,length(vec2(jamb,head)/reach));
    float foot=1.-smoothstep(.0,1.,length(vec2(jamb,sill)/vec2(.115,.075)));
    float bevel=1.-smoothstep(.0,.014,min(jamb,head));
    float graze=1.-clamp(abs(dot(normal,towardEye)),0.,1.);
    float shine=pocket*(.050+.042*bevel+.045*graze)+foot*(.017+.016*graze);
    return mix(source,vec3(.76,.81,.89),shine);
}
