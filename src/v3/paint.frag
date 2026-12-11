#version 330
in vec3 local, nrm, paint;
flat in int surface;
uniform sampler2D paper;
uniform vec3 music; // seconds, drum attack, openness
uniform float glazing;
uniform float rippleAge;
out vec4 color;

float hill(float x, float values[9]) {
    float u = clamp(x, 0., .9999) * 8.;
    int i = int(u);
    return mix(values[i], values[i + 1], fract(u));
}
float stroke(vec2 p, vec2 a, vec2 b, float w) {
    vec2 v = b - a;
    float t = clamp(dot(p - a, v) / dot(v, v), 0., 1.);
    return 1. - smoothstep(w, w + .004, length(p - a - v * t));
}
float sparkle(vec2 p, vec2 center, vec2 size) {
    vec2 q = abs((p - center) / size);
    return 1. - smoothstep(.91, 1.06, pow(q.x, .62) + pow(q.y, .62));
}
vec3 landscape(vec2 pos, float grain) {
    vec2 uv = pos / vec2(3.0, 2.65) + .5;
    uv.x += .008 * sin(music.x * .12) + .026 * music.z;
    vec3 gold = vec3(.978,.870,.667);
    vec3 sky = mix(gold, vec3(.792,.693,.717), smoothstep(.45, 1.02, uv.y) * (.63 + .25 * music.z));
    sky += .042 * exp(-dot((uv - vec2(.33,.69)) * 3., (uv - vec2(.33,.69)) * 3.));
    // A cut-paper moon sits above three folded ridges.
    vec2 moon = pos - vec2(-.69, .535 + .07 * music.z);
    float disk = 1. - smoothstep(.236, .248, length(moon));
    float bite = smoothstep(.208, .219, length(moon - vec2(.102,.068)));
    sky = mix(sky,vec3(1.,.963,.806), disk * bite);
    sky += .029 * exp(-dot(moon,moon)*7.);
    float cloud = stroke(pos, vec2(-1.04,.30), vec2(-.78,.326), .007)
                + stroke(pos, vec2(-.80,.327), vec2(-.49,.32), .006)
                + stroke(pos, vec2(.48,.44), vec2(.84,.47), .009)
                + stroke(pos, vec2(.82,.47), vec2(1.04,.463), .006);
    sky = mix(sky, vec3(1.,.936,.772), min(1., cloud) * .78);
    float stars = sparkle(pos,vec2(.68,.79),vec2(.040,.063))*(.75+.24*cos(music.x*.97))
                + sparkle(pos,vec2(.44,.61),vec2(.020,.032))*(.76+.23*sin(music.x*.74))
                + sparkle(pos,vec2(-1.04,.80),vec2(.023,.037))
                + sparkle(pos,vec2(.93,.91),vec2(.016,.026))*(.7+.29*sin(music.x*.81));
    sky = mix(sky, vec3(1.,.97,.81), clamp(stars,0.,1.));
    float farRidge = hill(uv.x, float[9](.38,.425,.388,.495,.428,.334,.389,.45,.41));
    float midRidge = hill(uv.x, float[9](.245,.30,.27,.227,.273,.347,.268,.219,.261));
    float nearRidge = hill(uv.x, float[9](.165,.188,.151,.113,.126,.179,.149,.163,.206));
    float farFace = 1.-smoothstep(farRidge-.002, farRidge+.002, uv.y);
    vec3 farInk = mix(vec3(.827,.699,.674),vec3(.885,.749,.701),smoothstep(.34,.45,uv.y));
    sky = mix(sky, farInk, farFace);
    float fold = max(0., 1.-abs(uv.x - .374)*8.0);
    sky = mix(sky, vec3(.922,.796,.721), farFace * smoothstep(.247 + .19*fold,.252 + .19*fold,uv.y) * fold * .85);
    vec3 middle = mix(vec3(.679,.577,.678),vec3(.772,.654,.699),uv.x);
    middle = mix(middle,vec3(.637,.659,.699),music.z*.48);
    sky = mix(sky, middle,
              1.-smoothstep(midRidge-.002,midRidge+.002,uv.y));
    sky = mix(sky, vec3(.518,.467,.606),1.-smoothstep(nearRidge-.002,nearRidge+.002,uv.y));
    // A pale road recedes into the hills.
    float y = uv.y;
    float road = .58 + .10*sin(y*16.+.3) - .13 * y;
    float rw = max(.001, (.210-y)*.135);
    float path = (1.-smoothstep(rw, rw+.002, abs(uv.x-road))) * (1.-smoothstep(.165,.217,y));
    sky = mix(sky, vec3(.916,.795,.715), path * .76);
    float edge = min(1.50-abs(pos.x),1.325-abs(pos.y));
    float reveal = .11*exp(-max(0.,edge)*10.);
    float muntin = .056*exp(-abs(pos.x-.075)*12.)*(1.-music.z*.74);
    sky = mix(sky,vec3(.387,.302,.459),reveal+muntin);
    return sky + grain * .017;
}

void main() {
    vec3 n = normalize(nrm);
    float grain = texture(paper, local.xy * .96 + local.z * .13).r - .5;
    if (glazing > .5) {
        float ribbon = local.x - .68 * local.y - .13*sin(music.x*.21) + .32*music.z;
        float broad = 1.-smoothstep(.095,.157,abs(ribbon+.56));
        float thin = 1.-smoothstep(.008,.020,abs(ribbon+.33));
        float second = 1.-smoothstep(.025,.045,abs(ribbon-1.03));
        float edge = 1.-smoothstep(.008,.026,abs(abs(local.y)-1.205));
        float angled = pow(1.-clamp(abs(n.z),0.,1.),1.4);
        float alpha = .036 + .135*broad + (.205+.027*music.y)*thin + .11*second + .19*edge + angled*.27;
        if (rippleAge>=0. && rippleAge<.90) {
            float d=length((local.xy-vec2(.48,.09))*vec2(1.,.94));
            float wave=1.-smoothstep(.010,.027,abs(d-rippleAge*2.23));
            float echo=1.-smoothstep(.004,.022,abs(d-rippleAge*2.23+.070));
            alpha += (wave*.45+echo*.14)*(1.-smoothstep(.16,.90,rippleAge));
        }
        color = vec4(mix(vec3(.85,.83,.90),vec3(1.,.98,.85),max(broad,thin)), alpha);
        return;
    }
    if (surface == 1) {
        color = vec4(landscape(local.xy,grain),1.);
        return;
    }
    if (surface == 2) {
        float f = clamp((local.y + 1.32)*3.9,0.,1.);
        color = vec4(mix(vec3(.25,.26,.52),vec3(.38,.64,.84),f) + grain*.018, 1.);
        return;
    }
    float diffuse = dot(n, normalize(vec3(-.43,.72,.75)));
    float value = .83 + .198 * max(0.,diffuse) + .068 * smoothstep(.58,.86,diffuse);
    vec3 ink = paint * value;
    ink += vec3(.017,.007,.040) * max(0., -diffuse);
    ink += max(0., n.y) * vec3(.037,.027,.015);
    color = vec4(ink + grain*.018,1.);
}
