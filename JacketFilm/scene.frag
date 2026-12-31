#version 330
in vec2 uv;
out vec4 color;
uniform float t;
uniform int shot;
uniform vec3 steam;
uniform sampler2D img;
uniform sampler2D graintex;
float noise(vec2 p){return texture(graintex,p).r;}
void main(){
    vec3 c=texture(img,uv).rgb;
    float lum=dot(c,vec3(.28,.58,.14));
    float dapple=noise(uv*vec2(.035,.062)+vec2(.003,-.001)*t);
    c*=1.+.045*(dapple-.5)+.009*sin(t*2.4+uv.y*12.);
    float shine=smoothstep(.65,1.,lum);
    c+=vec3(.052,.032,.012)*shine*(.56+.44*sin(5.*t+uv.x*14.));
    if(shot==6) {
        vec2 p=(uv-vec2(.354,.546))*vec2(1.,9.);
        float radius=length(p);
        float r=radius*152.-t*22.;
        float activeArea=1.-smoothstep(.078,.115,radius);
        float bubble=noise(p*.19+vec2(cos(4.*t),sin(3.*t))*.008);
        float foam=sin(r+2.*bubble)*.094+sin(2.5*r)*.032+.24*(bubble-.5);
        c+=vec3(.52,.87,.97)*activeArea*foam;
        float h=(uv.y-.365)/.181;
        float stream=.354-.037*exp(-4.*h);
        float glint=1.-smoothstep(.001,.009,abs(uv.x-stream-.0025*sin(30.*h-23.*t)));
        c+=vec3(.14,.10,.08)*glint*step(0.,h)*step(h,1.)*(.55+.45*sin(58.*h-44.*t));
    }
    if(steam.z>0.){
        vec2 w=(uv-steam.xy)*vec2(1.,-1.7778)/steam.z;
        float h=w.y;
        if(h>0. && h<1. && abs(w.x)<.8) {
            float plume=0.;
            float q=h-.47*t;
            for(int i=0;i<3;i++){
                float j=float(i);
                float spread=.038+.058*h+.025*j;
                float center=.13*(j-1.)+.17*h*sin(5.1*h-2.9*t+2.*j)+.18*h*h;
                float r=w.x-center+.065*sin(q*13.+t*1.6+j);
                float n=noise(vec2(r*.043+j*.2,q*.034));
                plume+=exp(-r*r/(spread*spread))*(.28+.72*n)*(.66+.33*sin(q*9.+2.*j));
            }
            float a=.22*plume*smoothstep(0.,.11,h)*(1.-smoothstep(.24,1.,h));
            c=mix(c,vec3(1.,.94,.88),a);
        }
    }
    color=vec4(c,1.);
}
