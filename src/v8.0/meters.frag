#version 330
in vec2 p;
flat in float halfHeight;
flat in float energy;
flat in float vocal;
flat in vec4 ink;
out vec4 color;

float capsule(vec2 local, float width, float radius) {
    float d = length(vec2(local.x-clamp(local.x,0.,width),local.y));
    return 1.-smoothstep(radius-.65,radius+.65,d);
}

void main() {
    vec3 tint = ink.rgb;
    float active = smoothstep(.015,.67,energy);
    float reach = (1.-smoothstep(141.,223.,p.x))*smoothstep(-1.,1.,p.x);
    float body = 1.-smoothstep(halfHeight-1.,halfHeight+.1,abs(p.y));
    float wash = .04 + active*(.16 + .10*energy)*exp(-max(0.,p.x)/157.);
    vec3 base = vec3(.016,.026,.061) + tint*wash;
    float alpha = reach * body * (.56 + .28*active);
    vec3 rgb = base * alpha;

    // The illuminated edge is anchored to the row; its height stays steady.
    vec2 edge = vec2(p.y+halfHeight-2.,p.x);
    float spine = capsule(edge, max(0.,2.*halfHeight-4.), 1.35+.67*active);
    float halo = exp(-abs(p.x)/4.6)*body*energy;
    float guide = .44 + .54*active;
    rgb = mix(rgb, tint*guide, spine) + .25*tint*halo;
    alpha = max(alpha, max(spine*guide, .24*halo));

    // Long scales under the two singers, short inline scales in the rhythm section.
    float left = mix(134.,17.,vocal);
    vec2 q = p - vec2(left,16.*vocal);
    float width = 198.-left;
    float track = capsule(q,width,1.3);
    float bar = capsule(q,width*energy,1.75+.52*vocal)*smoothstep(.005,.055,energy);
    float d = length(q-vec2(width*energy,0.));
    float pearl = (1.-smoothstep(1.25,3.2,d))*active;
    float light = max(0., .27*track + .70*bar);
    rgb = mix(rgb,tint,light) + tint*exp(-.26*d)*.21*active;
    rgb = mix(rgb,vec3(1.),.83*pearl);
    alpha = max(alpha, max(light,pearl));
    color = vec4(rgb/max(.001,alpha),alpha*ink.a);
}
