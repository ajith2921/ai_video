#version 330
in vec2 corner;
uniform float t;
uniform float density;
uniform float seed;
out vec2 p;
out float idx;
out float br;
out float defocus;
float rnd(float n){return fract(sin(n*89.247+seed)*3758.136);}
void main(){
  float i=float(gl_InstanceID);
  float r=rnd(i+1.);
  float s=rnd(i+11.);
  float m=rnd(i+402.);
  float z=.44+1.98*r;
  float phase=6.28*s;
  float a=t*(1.8+1.4*m)+phase;
  float b=sin(1.9*t+phase);
  float rot=2.3*b+phase+t*.43;
  float tilt=.2+.8*abs(cos(a));
  vec2 pos=vec2(1.54*rnd(i+49.)-.4,1.5*rnd(i+21.)-.4);
  pos+=vec2((.161*t+.068*sin(a*1.06)+.079*sin(.85*t+phase))/z, (.202*t+.033*b+.01*sin(a*2.))/z);
  pos=mod(pos+.18,1.36)-.18;
  float size=(.009+.026*m)*density;
  float coc=abs(z-1.13)*.36+.017;
  if(i>=23.){coc=.25;size=.0015+.0028*r;tilt=1.;}
  vec2 delta=corner*vec2(1.,tilt)*size;
  vec2 shape=vec2(cos(rot)*delta.x+sin(rot)*delta.y,cos(rot)*delta.y-sin(rot)*delta.x);
  vec2 proj=pos+shape*vec2(1.,.5625)/z;
  float dz=(z-1.35)*.65;
  if(i>=23.) dz=.06;
  gl_Position=vec4(proj*2.-1.,dz/z,1.);
  br=.5+.5*abs(sin(a));
  p=corner;
  defocus=coc;
  idx=i;
}
