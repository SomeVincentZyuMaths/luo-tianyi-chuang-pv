#version 330
in vec2 uv;
in float power;
out vec4 color;
void main(){
    float d=length(uv);
    float glow=(exp(-4.4*d*d)-exp(-4.4))*.18+.18*exp(-d*d*36.);
    color=vec4(1.,.735,.486,power*max(0.,glow));
}
