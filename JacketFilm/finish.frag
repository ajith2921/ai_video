#version 330
uniform sampler2D scene;
uniform sampler2D noiseTex;
uniform float t;
uniform float fade;
in vec2 uv;
out vec4 color;
void main(){
 vec3 c=texture(scene,uv).rgb;
 vec3 halo=textureLod(scene,uv,4.).rgb*.65+textureLod(scene,uv,5.8).rgb*.35;
 vec2 v=uv*2.-1.;
 float r=dot(v,v);
 c+=max(halo-.45,vec3(0.))*.095;
 c*=1.-.054*r*r;
 c+=vec3(.002,.004,.008)*(1.-c);
 c+=(texture(noiseTex,gl_FragCoord.xy/256.+fract(t*vec2(17.34,9.51))).r-.5)*.012;
 color=vec4(c*fade,1.);
}
