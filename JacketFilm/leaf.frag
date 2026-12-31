#version 330
in vec2 p;
in float br;
in float idx;
in float defocus;
out vec4 color;
void main(){
  if(idx>=23.){
    float d=length(p);
    color=vec4(1.,.79,.45,.48*br*(1.-smoothstep(.05,1.2,d)));
    return;
  }
  float x=p.x;
  float y=p.y+.13*x*x+.07*x;
  float w=.40*(1.-x*x)+.013*sin(30.*x);
  float d=max(abs(y)-w,abs(x)-1.);
  float stem=max(abs(y)-.018,abs(x+.96)-.29);
  d=min(d,stem);
  float edge=max(fwidth(d),defocus);
  float a=(1.-smoothstep(-edge,edge,d))*(.88-defocus);
  vec3 base=mix(vec3(.83,.32,.047),vec3(1.,.78,.23),fract(idx*.673));
  vec3 pigment=base*(.63+.39*br+.11*sign(y))+.15*smoothstep(.06,0.,abs(y));
  color=vec4(pigment,a);
}
