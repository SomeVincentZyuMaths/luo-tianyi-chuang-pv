#version 330
uniform sampler2D atlas;
uniform vec4 plane;
uniform vec2 viewport;
uniform float clock,darkInk;
in vec2 uv,timing;
in float sweep;
out vec4 color;
float mask(vec2 p){return texture(atlas,p).r;}
void main(){
    vec2 dx=dFdx(uv)*viewport.x/1920.,dy=dFdy(uv)*viewport.y/1080.;
    float face=mask(uv);
    vec2 radial=normalize(gl_FragCoord.xy-.5*viewport+vec2(.001));
    vec2 smear=(dx*radial.x+dy*radial.y)*plane.z*plane.z*3.1;
    face=.64*face+.18*(mask(uv+smear)+mask(uv-smear));
    float outline=max(max(mask(uv+dx*1.6),mask(uv-dx*1.6)),max(mask(uv+dy*1.6),mask(uv-dy*1.6)));
    float shade=mask(uv-1.8*dx+2.5*dy);
    float phase=clamp((clock-timing.x)/max(.001,timing.y-timing.x),-.12,1.12);
    float sung=1.-smoothstep(phase-.050,phase+.050,sweep);
    vec3 idle=mix(vec3(.785,.749,.841),vec3(.280,.231,.302),darkInk);
    vec3 gold=mix(vec3(1.,.852,.616),vec3(.473,.220,.215),darkInk);
    vec3 ink=mix(idle,gold,sung);
    if(phase>0.&&phase<1.)ink+=vec3(.091,.092,.075)*exp(-14.*abs(sweep-phase));
    vec3 key=mix(vec3(.13,.097,.19),vec3(.94,.846,.726),darkInk);
    float rim=max(outline*.78,shade*.51)*(1.-face);
    float a=face+rim;
    color=vec4((ink*face+key*rim)/max(a,.001),a*plane.w);
}
