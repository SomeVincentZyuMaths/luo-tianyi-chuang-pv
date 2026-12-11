#version 330
uniform sampler2D scene,bloom,paper;
uniform vec2 size;
uniform float clock,exposure;
out vec4 color;
void main(){
    vec2 uv=gl_FragCoord.xy/size,dy=vec2(0.,4.2/size.y);
    vec3 glow=texture(bloom,uv).rgb*.20;
    for(int i=1;i<=5;i++){
        float w=exp(-float(i*i)/8.)*.20;
        glow+=w*(texture(bloom,uv+float(i)*dy).rgb+texture(bloom,uv-float(i)*dy).rgb);
    }
    vec3 c=texture(scene,uv).rgb;
    c+=glow*vec3(.130,.110,.107)*max(vec3(.11),1.-c*.86);
    vec3 highlight=max(vec3(0.),c-.84);
    c=min(c,.84)+.16*(1.-exp(-highlight/.16));
    vec2 px=uv*vec2(1920.,1080.);
    float grain=.011*(texture(paper,(px+.5)/256.).r-.5)
               +.004*(texture(paper,(px*.81+vec2(31.,71.)*floor(clock*12.))/256.).r-.5);
    color=vec4((c+grain*(1.12-.28*c))*exposure,1.);
}
