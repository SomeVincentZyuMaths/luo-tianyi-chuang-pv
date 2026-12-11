#version 330
uniform sampler2D scene, bloom, paper;
uniform vec2 size;
uniform float clock;
out vec4 color;
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec2 dy=vec2(0.,4.2/size.y);
    vec3 glow=texture(bloom,uv).rgb*.20;
    for(int i=1;i<=5;i++){
        float w=exp(-float(i*i)/8.0)*.20;
        glow+=w*(texture(bloom,uv+float(i)*dy).rgb+texture(bloom,uv-float(i)*dy).rgb);
    }
    vec3 c=texture(scene,uv).rgb;
    c+=glow*vec3(.13,.108,.093)*(1.-c*.88);
    vec2 px=uv*vec2(1920.,1080.);
    float fine=texture(paper,(px+.5)/256.).r-.5;
    float flick=texture(paper,(px*.81+vec2(31.,71.)*floor(clock*12.))/256.).r-.5;
    float grain=.012*fine+.005*flick;
    c+=grain*(.85+.30*(1.-c));
    color=vec4(c,1.);
}
