#version 330
in vec3 world,facing;
in vec2 st;
in float boundary;
flat in float side,grain,loose;
uniform vec3 eye;
uniform vec2 size;
uniform float elapsed;
uniform sampler2D transmitted;
out vec4 color;
#include "catalog"
#include "optics"
void main(){
    vec3 v=normalize(eye-world);
    vec3 n=faceforward(normalize(facing),-v,normalize(facing));
    float dist=length(st-vec2(.61,.185));
    float arrival=elapsed-dist/7.2;
    float crack=smoothstep(-.008,.019,arrival);
    float released=loose*smoothstep(.04,.38,arrival);
    if(side>.5 && crack<.01)discard;
    n=normalize(n+vec3(.0048*sin(3.2*st.y+2.4*st.x),.0039*cos(st.y-4.6*st.x),0.));
    vec2 uv=gl_FragCoord.xy/size;
    vec3 refr=refract(-v,n,.658);
    vec2 disp=(refr.xy+v.xy)*mix(.001,.046,released);
    vec3 through=texture(transmitted,clamp(uv+disp,.001,.999)).rgb;
    through.r=texture(transmitted,clamp(uv+disp*1.11,.001,.999)).r;
    through.b=texture(transmitted,clamp(uv+disp*.91,.001,.999)).b;
    vec3 c=paneLight(world,n,st,v,through,grain,released);
    float aa=clamp(fwidth(boundary),.00013,.025);
    float edge=(1.-smoothstep(.00065,.00125+aa,boundary))*crack;
    vec3 mirror=reflect(-v,n);
    float silver=exp(-pow((dot(mirror,normalize(vec3(.53,.81,-.28)))-.35)/.33,2.));
    float lamp=exp(-pow((mirror.x*.68+mirror.y*.61+.18)/.24,2.));
    float flash=exp(-max(arrival,0.)*5.5);
    vec3 facet=mix(vec3(.17,.29,.35),vec3(.78,.82,.87),clamp(.15+.49*silver+.35*lamp+.49*flash,0.,1.));
    // Each rotating face can catch the broad amber wall behind the camera or a narrower blue rim.
    float key=dot(mirror,normalize(vec3(.19,.26,-.95)));
    float amber=smoothstep(.71,.97,key)*(.56+.44*lamp);
    float silk=exp(-pow((mirror.x*.46+mirror.y*.87+.11)/.13,2.));
    c=mix(c,c*vec3(.77,.85,.95)+vec3(.29,.177,.058)*amber
          +vec3(.102,.132,.151)*silk,released);
    float innerBevel=exp(-boundary/.0064)*crack*(1.-edge);
    c+=innerBevel*vec3(.085,.110,.125)*(.24+.76*silver);
    c=mix(c,facet,edge*(.28+.26*flash+.22*silver));
    if(side>.5) c=mix(c,facet,.62+.25*silver);
    c+=edge*(vec3(.14,.16,.18)*flash+vec3(.095,.065,.041)*lamp);
    // Infinitesimal, clipped side facets have ill-conditioned perspective derivatives.
    // Use the incident pixel when a facet cannot resolve a finite optical sample.
    if(any(isnan(c))||any(isinf(c))) c=textureLod(transmitted,uv,0.).rgb*vec3(.89,.94,.98);
    color=vec4(c,1.);
}
