#version 330
in float level;
uniform float direction;
out vec4 color;
void main(){
    vec3 c=direction>0.?vec3(.51,.82,.85):vec3(.15,.37,.38);
    color=vec4(c,.33+.31*level);
}
