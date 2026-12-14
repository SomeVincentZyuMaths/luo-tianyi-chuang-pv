uniform sampler2D studySky, compassInk, celestialInk;
uniform float returnLight;

// The opening shares the sky catalogue of the main window. Sampling its
// direction, not the disc UV, keeps the stars at infinity as the camera passes.
vec3 roundLight(vec3 ray) {
    vec2 plane = ray.zy / max(.25, ray.x);
    vec2 uv = .5 + vec2(.52,-.63)*(plane - vec2(.08,.16));
    vec3 night = texture(studySky, clamp(uv, .002, .998)).rgb;
    return vec3(.035,.057,.127) + night*vec3(.71,.82,1.04);
}

vec3 instrument(vec3 p, vec3 n, vec3 v) {
    vec3 lamp = vec3(1.49,-.257,-2.28)-p;
    vec3 blue = normalize(vec3(3.74,.54,-1.34)-p);
    vec3 warm = normalize(lamp);
    float falloff = 1./(.67+1.08*dot(lamp,lamp));
    float sun = max(0.,dot(n,warm))*falloff;
    float edge = pow(max(0.,1.-abs(dot(n,v))),3.);
    vec3 fill = vec3(.37,.35,.42) + vec3(.16,.21,.34)*max(dot(n,blue),0.)
              + vec3(.91,.58,.32)*sun + vec3(.086,.085,.13)*max(0.,n.y);
    vec3 r = reflect(-v,n);
    vec3 base = albedo;
    float grain = blot(p.zy*42. + p.x*16.) + .51*blot(st*vec2(117.,11.));
    if (kind==61 || kind==65) {
        float strip = gauss(vec2((r.y-.38)/.13,(r.z+.35)/.94));
        float sky = gauss(vec2((r.x-.76)/.21,(r.y-.50)/.68));
        float key = pow(max(0.,dot(r,warm)),29.);
        if (kind==65) {
            float fine = lineAt(fract(st.x*144.+.5)-.5,.077);
            float major = lineAt(fract(st.x*24.+.5)-.5,.036);
            base *= 1.-.50*max(major, fine*smoothstep(.38,.57,st.y));
        }
        vec3 metal = base*(fill+.079*grain);
        metal += vec3(.69,.43,.18)*(strip*.76+key*.98);
        metal += vec3(.25,.38,.54)*sky + vec3(.20,.17,.135)*edge;
        return metal;
    }
    if (kind==62) base = texture(surveyInk,st).rgb;
    if (kind==63) {
        base = texture(compassInk,vec2(st.x,1.-st.y)).rgb;
        float glint = gauss((st-vec2(.28,.82))/vec2(.38,.14));
        return base*fill + vec3(.38,.53,.74)*(.38*edge+.11*glint);
    }
    if (kind==64) {
        base = texture(celestialInk,st).rgb;
        return base*(fill+.18) + vec3(.14,.27,.37)*edge
             + vec3(.54,.39,.25)*pow(max(0.,dot(warm,r)),21.);
    }
    if (kind==60 || kind==69) {
        vec2 board = abs(n.y)>.5 ? p.zx : vec2(p.z+p.x, p.y);
        float radial = blot(board*vec2(1.6,35.))+.43*blot(board*vec2(10.,143.));
        base += vec3(.10,.07,.047)*radial + grain*.018;
    }
    vec3 c = base*fill + .027*grain + .038*edge;
    // Soft contact shadows on the chart, desk and book covers.
    if (p.y<-.565 && n.y>.42) {
        vec2 xz = p.xz;
        float weight = gauss((xz-vec2(2.48,-.995))/vec2(.28,.26));
        float pocket = gauss((xz-vec2(1.694,-1.49))/vec2(.15,.14));
        float books = gauss((xz-vec2(2.40,-1.65))/vec2(.21,.28));
        if (kind==62 || kind==69 || kind==66)
            c *= 1.-min(.58,.54*weight+.52*pocket+.42*books);
    }
    return c;
}

void main() {
    vec3 p = world, v = normalize(eye-p);
    vec3 n = faceforward(normalize(facing),-v,normalize(facing));
    if (kind>=60) {
        vec3 surface = kind==68 ? roundLight(-v) : instrument(p,n,v);
        color = vec4(surface,1.);
        return;
    }
    originalRoom();
    if (abs(p.x)>3.60 && kind==1 && abs(n.x)>.86) {
        vec2 wall = p.zy-vec2(-1.34,.47);
        float pool = exp(-max(0.,length(wall)-.8)*3.9);
        float grain = blot(wall*2.5)+.39*blot(wall*21.);
        color.rgb = vec3(.184,.157,.214)+vec3(.113,.152,.231)*pool+.035*grain;
    }
    if (kind==12) {
        float grain = blot(p.xy*2.2)+.38*blot(p.xy*17.);
        float seam = exp(-abs(p.x-1.58)*2.45);
        color.rgb = vec3(.207,.182,.242)
                  + vec3(.066,.087,.15)*seam + .029*grain;
    }
    if (p.y < -1.44 && kind==2) {
        float shadow = gauss((p.xz-vec2(2.09,-1.18))/vec2(.89,.99));
        color.rgb *= 1.-.39*shadow;
    }
    if (returnLight>0. && p.z<-.16 && kind!=46 && kind!=13) {
        float lamp = gauss((p.xy-vec2(1.48,-.21))/vec2(.94,.80))
                   * smoothstep(1.45,2.32,-p.z);
        float pool = gauss((p.xy-vec2(.07,-.29))/vec2(1.45,1.45));
        vec3 grade = vec3(.70,.69,.79) + .12*pool + lamp*vec3(.19,.12,.05);
        color.rgb *= mix(vec3(1.), grade, returnLight);
    }
}
