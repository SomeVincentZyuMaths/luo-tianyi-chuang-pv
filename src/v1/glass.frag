#version 330
uniform sampler2D skyTex, girlTex; uniform float clock;uniform float beat;
in vec2 original;in vec2 vloc;in float ed;in float id;in float face;in float travels;
out vec4 frag;
void main(){
 float dist=length(original-vec2(1.015,.464));
 float cover=smoothstep(.0,.25,clock-dist*1.95-id*.07);
 float melt=1.-smoothstep(14.5+id,17.6,clock);
 float edge=1.-smoothstep(.00045,.00235,ed);
 float rim=1.-smoothstep(.0025,.007,ed);
 vec2 refl=vec2(original.x/1.7778,original.y)+vec2(.045*sin(id*70.+clock*.23),-.030*cos(id*37.+clock*.19))*(.47+travels);
 vec3 sky=texture(skyTex,clamp(refl,.001,.999)).rgb;
 vec3 c=mix(sky*1.32,vec3(.51,.55,.69),.19+.22*id);
 vec2 guv=(original-vec2(.74,.12))/vec2(.40,.81);
 if(all(greaterThan(guv,vec2(0.))) && all(lessThan(guv,vec2(1.)))){
    vec4 gir=texture(girlTex,guv);
    c=mix(c,gir.rgb*vec3(1.22,1.26,1.40),gir.a*.72);
 }
 float glint=pow(.5+.5*cos(id*32.+clock*.99+face*1.1),6.);
 c+=vec3(.21,.27,.30)*glint*(.2+travels*.7)*(.81+.33*beat);
 c=mix(c,vec3(.76,.84,.85),edge*(.56+.39*glint));
 c+=vec3(.10,.075,.06)*rim;
 float fill=smoothstep(2.,5.,clock)*(.24+.34*id+.11*glint);
 float alpha=cover*melt*clamp(fill+edge*(.61+.20*glint)+rim*.10,0.,.94);
 frag=vec4(clamp(c,0.,1.),alpha);
}
