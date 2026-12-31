#version 330
in vec2 st;
out vec2 uv;
uniform sampler2D depthmap;
uniform vec4 camera;
uniform vec2 aim;
uniform vec4 masks[2];
uniform vec4 poses[2];
uniform int shot;
uniform float t;
uniform float phase;
mat3 turn(vec3 a){
    vec3 c=cos(a),s=sin(a);
    return mat3(c.z,s.z,0,-s.z,c.z,0,0,0,1)*
           mat3(c.y,0,-s.y,0,1,0,s.y,0,c.y)*
           mat3(1,0,0,0,c.x,s.x,0,-s.x,c.x);
}
void main(){
    uv=st;
    float depth=texture(depthmap,st).r;
    float foreground=smoothstep(.15,.52,depth);
    float z=1.95-.95*depth;
    vec2 world=(st-.5)*z;
    const vec2 ratio=vec2(.5625,1.);
    for(int i=0;i<2;i++){
        vec4 m=masks[i];
        if(m.z<=0.)continue;
        vec2 pivot=m.xy+m.zw*vec2(.50,.68);
        vec2 local=(st-pivot)/m.zw;
        float bind=(1.-smoothstep(.32,.66,length((local+vec2(0.,.22))*vec2(1.42,1.))))*foreground;
        vec3 point=vec3((st-pivot)*ratio*z,clamp(z-poses[i].w,-.085,.085));
        vec3 diff=(turn(poses[i].xyz)*point-point)*bind;
        world+=diff.xy/ratio;
        z+=diff.z;
    }
    if(shot==0||shot==7||shot==11||shot==10) {
        float blend=shot==0 ? smoothstep(.47,.61,st.x) : 0.;
        float stepTime=t*10.7+blend*1.65;
        float walk=shot==11?.0038:.0064;
        world+=foreground*vec2(.007*sin(stepTime*.5),walk*cos(stepTime))*z;
    }
    if(shot==1||shot==4){
        float weight=shot==1?smoothstep(.46,.71,st.x):1.-smoothstep(.32,.57,st.x);
        float tremor=sin(t*32.)*sin(t*3.25);
        world+=vec2(.0025,.0033)*weight*tremor*foreground*z;
    }
    if(shot==2||shot==3||shot==8||shot==9){
        float lift=smoothstep(.06,.88,phase);
        float mask=foreground*smoothstep(.15,.42,st.y)*(1.-smoothstep(.58,.85,st.y));
        if(shot==2) world+=vec2(-.009,.024)*smoothstep(.35,.48,st.y)*(1.-smoothstep(.65,.85,st.y))*lift*(1.-smoothstep(.31,.59,st.x))*z;
        if(shot==3) world+=vec2(-.004,.024)*mask*(lift-.73)*z;
        if(shot==8) world+=vec2(-.052,-.013)*smoothstep(.39,.51,st.y)*(1.-smoothstep(.61,.76,st.y))*(lift-.5)*smoothstep(.1,.4,st.x)*(1.-smoothstep(.6,.94,st.x))*z;
        if(shot==9) {
            float hold=smoothstep(.396,.514,st.y)*(1.-smoothstep(.63,.82,st.y));
            world+=vec2(.005,-.029)*hold*(lift-.63)*(1.-smoothstep(.39,.56,st.x))*z;
        }
    }
    float zcam=z-camera.z;
    vec2 film=(world-camera.xy)/zcam;
    film=(film-aim)*camera.w+aim;
    gl_Position=vec4(film*2.*zcam,(zcam-1.35)*.65,zcam);
}
