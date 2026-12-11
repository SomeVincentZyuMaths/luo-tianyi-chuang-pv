// Reproject a single observation into the fixed sky dome. Its directions are shared by all reflections.
uniform sampler2D fieldPlate;
uniform vec3 fieldDirection;
uniform vec4 fieldLens;  // two tangent half-angles, roll, and mix
vec3 stars(vec3 ray){
    vec3 base=galacticBase(ray);
    // Near edge-on triangles can produce undefined implicit texture footprints on helper pixels.
    if(any(isnan(base))||any(isinf(base))) base=vec3(.084,.083,.137);
    vec3 front=normalize(fieldDirection);
    vec3 right=normalize(cross(front,vec3(0.,1.,0.)));
    vec3 up=cross(right,front);
    float depth=dot(ray,front);
    vec2 p=vec2(dot(ray,right),dot(ray,up))/max(.04,depth);
    float co=cos(fieldLens.z),si=sin(fieldLens.z);
    p=mat2(co,si,-si,co)*p/fieldLens.xy;
    vec2 uv=.5+.5*p*vec2(1.,-1.);
    vec2 sampleUV=clamp(uv,.001,.999);
    vec3 photo=texture(fieldPlate,sampleUV).rgb;
    if(any(isnan(photo))||any(isinf(photo))) photo=textureLod(fieldPlate,sampleUV,3.).rgb;
    float blend=(1.-smoothstep(.70,1.,max(abs(p.x),abs(p.y))))*smoothstep(.05,.36,depth)*fieldLens.w;
    vec3 veil=vec3(.024,.024,.048);
    vec3 observed=base*.49+veil+photo*vec3(.94,.94,.98);
    return mix(base,observed,blend);
}
