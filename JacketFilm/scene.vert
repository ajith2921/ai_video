#version 330
in vec2 st;
out vec2 uv;
uniform sampler2D depthmap;
uniform vec4 camera;
uniform vec2 aim;
uniform int shot;
uniform float t;
void main(){
    uv=st;
    float depth=texture(depthmap,st).r;
    float nearpart=smoothstep(.18,.54,depth);
    float z=1.95-.95*depth;
    vec2 world=(st-.5)*z;
    float walk=0.;
    if(shot==0||shot==7||shot==11||shot==10) {
        float blend=shot==0 ? smoothstep(.47,.61,st.x) : 0.;
        float stepTime=t*9.85+blend*1.1;
        walk=(shot==11?.0025:.0043);
        world+=nearpart*vec2(.0036*sin(stepTime*.5),walk*cos(stepTime))*z;
    }
    if(shot==1||shot==4){
        float weight=shot==1?smoothstep(.46,.71,st.x):1.-smoothstep(.32,.57,st.x);
        float tremor=sin(t*32.)*sin(t*3.25);
        world+=vec2(.0014,.0019)*weight*tremor*nearpart*z;
    }
    float zcam=z-camera.z;
    vec2 film=(world-camera.xy)/zcam;
    film=(film-aim)*camera.w+aim;
    gl_Position=vec4(film*2.*zcam,(zcam-1.35)*.65,zcam);
}
