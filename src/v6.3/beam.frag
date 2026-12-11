#version 330
uniform mat4 vp,inverseVP;
uniform vec3 eye;
uniform vec2 offset,size;
uniform float clock;
out vec4 color;
void main(){
    vec4 h=inverseVP*vec4(gl_FragCoord.xy/size*2.-1.-offset,1.,1.);
    vec3 ray=normalize(h.xyz/h.w-eye),lamp=vec3(-.78,3.87,5.81);
    float a=.93*(clock-120.78)-1.32;
    vec3 axis=normalize(vec3(sin(a),-.032,-cos(a))),w=eye-lamp;
    float b=dot(ray,axis),v=dot(w,ray);
    float s=clamp((dot(w,axis)-b*v)/max(.0002,1.-b*b),-18.,18.);
    float t=dot(lamp+s*axis-eye,ray);
    if(t<.025)discard;
    float distance=length(eye+t*ray-lamp-s*axis),travel=abs(s),width=.069+.074*travel;
    float density=exp(-2.35*distance*distance/(width*width))*exp(-travel*.127)
                 *smoothstep(.15,.74,travel)*(1.-smoothstep(14.,18.,travel));
    if(density<.003)discard;
    vec4 z=vp*vec4(eye+t*ray,1.);
    gl_FragDepth=z.z/z.w*.5+.5;
    color=vec4(.99,.787,.595,.30*density);
}
