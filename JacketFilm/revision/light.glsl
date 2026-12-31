uniform vec4 masks[2];
uniform sampler2D lids1,lids2,half1,half2;
uniform vec2 blink;
uniform float phase;
uniform float clockTime;
uniform vec4 link;
uniform vec2 cue;
uniform sampler2D depthmap;
vec3 act(vec3 c,vec4 rect,sampler2D closed,sampler2D mid,float speed){
    if(rect.z<=0.||speed<.01)return c;
    vec2 q=(uv-rect.xy)/rect.zw;
    float radius=length((q-vec2(.505,.444))*vec2(1.,1.52));
    float mask=1.-smoothstep(.176,.294,radius);
    if(mask>.001){
      vec3 a=texture(mid,q).rgb;
      vec3 b=texture(closed,q).rgb;
      c=mix(c,mix(a,b,smoothstep(.48,.97,speed)),mask*smoothstep(.015,.48,speed));
    }
    return c;
}
vec3 fall(vec3 c){
   float dep=texture(depthmap,uv).r;
   float cool=smoothstep(-.025,.132,max(c.b,c.g)-c.r);
   float bg=1.-smoothstep(.21,.55,dep);
   float grey=dot(c,vec3(.24,.63,.13));
   vec3 bronze=grey*vec3(1.74,1.16,.60)+vec3(.062,.016,.004);
   vec3 amber=mix(bronze,vec3(1.,.72,.31)*grey*1.35,smoothstep(.23,.55,grey));
   c=mix(c,amber,bg*cool*.93);
   c=mix(c,vec3(c.r*1.12+.027,c.g*1.005+.005,c.b*.91),bg*.95);
   c=mix(c,vec3(grey*.98,grey,grey*1.065),.09*cool*(1.-bg));
   float cold=0.;
   if(shot==1||shot==2) cold=smoothstep(.48,.69,uv.x)*smoothstep(1.96,2.68,clockTime);
   if(shot==4) cold=(1.-smoothstep(.34,.56,uv.x))*smoothstep(10.,10.45,clockTime);
   c=mix(c,grey*vec3(.89,.98,1.07),.59*cold*(1.-bg));
   return c;
}
vec3 light(vec3 c){
    if(link.x<0.)return c;
    float s=(clockTime-cue.x)/cue.y;
    if(s<-.15||s>1.72)return c;
    float u=clamp(s,0.,1.);
    float peak=u*u*(3.-2.*u);
    vec2 px=vec2(1.,1.7778);
    vec2 line=(link.zw-link.xy)*px;
    vec2 pos=(uv-link.xy)*px;
    float h=clamp(pos.x/line.x,0.,1.);
    float curve=sin(h*3.14159)*(.044*sin(h*6.283-.8-2.6*s)-.038);
    vec2 offset=(pos-line*h);
    float visibility=smoothstep(-.12,.12,s)*(1.-smoothstep(.95,1.45,s));
    float segment=(.48+.52*smoothstep(peak-.65,peak-.08,h))*(1.-smoothstep(peak,peak+.025,h));
    vec3 energy=vec3(0.);
    if(s<1.44&&length(offset)<.3&&segment>.001){
      for(int i=0;i<3;i++){
         float k=float(i);
         float dy=sin(h*3.14159)*(.009+.006*k)*sin(13.*h-4.*s+k*2.4);
         float d=length(offset-vec2(0.,curve+dy));
         vec3 core=vec3(1.,.92,.58)*exp(-d*d*128000.);
         vec3 halos=vec3(1.,.51,.095)*(.45*exp(-d*117.)+.21*exp(-d*33.));
         energy+=segment*(core+halos)*(.96-.19*k)*(1.-smoothstep(.98,1.35,s));
      }
    }
    float y=sin(peak*3.14159)*(.044*sin(peak*6.283-.8-2.6*s)-.038);
    float r=length(pos-line*peak-vec2(0.,y));
    energy+=vec3(1.,.56,.105)*(.84*exp(-r*16.)+1.34*exp(-r*62.))+vec3(1.,.97,.72)*exp(-r*r*4000.);
    float sp=s-1.;
    if(sp>-.05&&sp<.7){
        vec2 v=pos-line;
        float theta=atan(v.y,v.x);
        float band=floor((theta+3.142)*7.);
        float rnd=fract(sin(band*433.35)*337.5);
        float spread=(1.-exp(-max(sp,0.)*3.6))*(.065+.125*rnd);
        vec2 delta=v-vec2(cos((band+.5)/7.-3.142),sin((band+.5)/7.-3.142))*spread;
        energy+=vec3(1.,.79,.27)*(exp(-dot(delta,delta)*48000.)+.46*exp(-length(delta)*90.))*(1.-smoothstep(.05,.56,sp));
    }
    float strength=shot==0?.63:.91;
    return c+energy*strength*visibility;
}
