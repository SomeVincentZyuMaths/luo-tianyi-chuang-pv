#version 330
uniform sampler2D paper;
uniform vec2 resolution;
uniform vec2 score; // openness, drum attack
out vec4 color;

float glint(vec2 p, vec2 center, vec2 radius) {
    vec2 q = abs((p-center)/radius);
    return 1.-smoothstep(.90,1.10,pow(q.x,.60)+pow(q.y,.60));
}
void main() {
    vec2 uv = gl_FragCoord.xy/resolution;
    vec2 p = vec2(uv.x, 1.-uv.y)*vec2(1920.,1080.);
    vec3 ink = mix(vec3(.142,.110,.218),vec3(.207,.156,.285),uv.y);
    vec2 aura = (p-vec2(1410.,475.))/vec2(605.,488.);
    float bloom = exp(-dot(aura,aura)*1.20);
    ink = mix(ink, vec3(.373,.290,.405),bloom*(.72+score.x*.15));
    float beam = (p.x+.61*p.y-1640.)/265.;
    float lit = exp(-beam*beam);
    ink += lit*vec3(.024,.016,.022)*(.5+.5*uv.y);
    float soft = texture(paper,p/912.).g-.50;
    float fine = texture(paper,p/256.).r-.50;
    ink += vec3(fine*.018 + soft*.023);
    // Interrupted graphite arcs and register stars sit behind the object.
    vec2 orb = p-vec2(1409.,511.);
    orb = mat2(.979,-.204,.204,.979)*orb;
    vec2 ellipse = orb/vec2(404.,335.);
    float dist = length(ellipse), theta = atan(ellipse.y,ellipse.x);
    float mask = smoothstep(-.28,.20,sin(theta*2.+.44));
    float arc = (1.-smoothstep(.0007,.0044,abs(dist-1.)))*mask;
    float arc2 = (1.-smoothstep(.0003,.0027,abs(dist-1.027)))*smoothstep(.45,.94,cos(theta+1.91));
    ink = mix(ink, vec3(.69,.56,.65),arc*.32 + arc2*.24);
    float stars = glint(p,vec2(1060.,194.),vec2(9.,15.))
                + glint(p,vec2(1806.,319.),vec2(7.,11.))
                + glint(p,vec2(1755.,862.),vec2(10.,14.))
                + glint(p,vec2(1048.,790.),vec2(5.,8.));
    ink = mix(ink, vec3(.90,.78,.64), clamp(stars,0.,1.)*(.68+.12*score.y));
    // A soft, off-axis contact shadow keeps the floating sill grounded.
    vec2 shadow = (p-vec2(1401.,866.))/vec2(242.,21.);
    ink *= 1.-.15*exp(-dot(shadow,shadow)*1.12);
    color = vec4(ink,1.);
}
