#version 330
uniform sampler2D sceneTex,grain;
uniform vec2 dims;
uniform vec4 look; // exposure, lyric-side shading, opening fade, clock
in vec2 uv;
out vec4 outColor;
void main(){
    vec3 col=texture(sceneTex,uv).rgb;
    // A shallow halation catches bright surfaces but leaves dark glass and typography crisp.
    vec2 px=vec2(2.25)/dims;
    vec3 nearGlow=(texture(sceneTex,uv+vec2(px.x,px.y)).rgb+
                   texture(sceneTex,uv+vec2(-px.x,px.y)).rgb+
                   texture(sceneTex,uv+vec2(px.x,-px.y)).rgb+
                   texture(sceneTex,uv-px).rgb)*.25;
    col+=max(nearGlow-vec3(.70,.70,.71),vec3(0))*.14;
    vec2 q=(uv-.50)*vec2(1.02,1.);
    col*=1.018-.22*dot(q,q);
    float side=look.y<0.?uv.x:1.-uv.x;
    float shade=(1.-smoothstep(.02,.55,side))*(1.-smoothstep(.09,.46,abs(uv.y-.46)));
    col=mix(col,col*vec3(.48,.47,.62),abs(look.y)*shade);
    vec2 texel=vec2(ivec2(gl_FragCoord.xy)+ivec2(mod(floor(look.w*24.),19.)*13.,mod(floor(look.w*24.),23.)*7.));
    float g=texture(grain,texel/256.).r-.5;
    col=(col-.40)*1.035+.40+g*.013;
    col=mix(vec3(.086,.063,.13),clamp(col*look.x,0.,1.),look.z);
    outColor=vec4(col,1);
}
