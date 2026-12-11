void main(){
    shadeLinenRoom();
    vec3 n=normalize(facing),v=normalize(eye-world);
    if(kind==3 || kind==20){
        float seam=lineAt(st.y-.975,.00155)+lineAt(st.x-.976,.00145);
        float thread=blot(vec2(st.x*82.+st.y*.72,st.y*8.3));
        vec3 grazing=normalize(vec3(-sign(world.x)*.72,.17,.69));
        float ridge=.5+.5*dot(faceforward(n,-v,n),grazing);
        color.rgb+=vec3(.027,.026,.039)*ridge*ridge+.016*thread+
                   vec3(.022,.017,.022)*seam*(.37+.63*ridge);
    }
    if((kind==2 || kind==8) && world.y<-.92 && world.y>-1.37 && abs(world.z)<.68){
        float shade=visible(sashShadow,sillVP,world,.00265,.00042);
        color.rgb*=1.-.115*(1.-shade)*(.25+.75*max(0.,n.y));
    }
    if(kind==5 && abs(world.z)<.40){
        vec3 r=reflect(-v,n);
        float strip=gauss(vec2((r.x+.45)/.13,(r.y-.52)/.77));
        color.rgb+=vec3(.113,.089,.057)*strip;
    }
}
