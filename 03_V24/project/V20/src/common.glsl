#version 430
uniform float tm;
uniform mat4 mvp, vpBig, vpSmall;
uniform mat3 basis;
uniform vec3 eye,sun;
uniform vec2 size,cj;
uniform float focal;
uniform sampler3D tex;
uniform sampler2D shadow1,shadow2;
float sat(float v){return clamp(v,0.,1.);}
float n(vec3 p){return textureLod(tex,p/128.,0.).r;}
vec4 ns(vec3 p){return textureLod(tex,p/128.,0.);}
float fb(vec3 p){
  return n(p)*.535+n(p*2.07+33.57)*.27+n(p*4.17+8.)*.133+n(p*8.54)*.062;
}
float rock(vec3 p){
  return ns(p).y*.529+ns(p*2.07+33.57).y*.27+ns(p*4.17+8.).y*.133+ns(p*8.54).y*.068;
}
float ign(vec2 v){return fract(52.982*fract(dot(vec2(.06711056,.00583715),v)));}
float noise2d(vec2 p){
  p=fract(p*vec2(.1031,.1099));
  p+=dot(p.yx,p+33.33);
  return fract(12.3*(p.x+p.y)*p.x);
}
vec3 ray(vec2 u){
  vec2 px=(u-.5)*vec2(36.,36.*size.y/size.x);
  return normalize(basis*vec3(px,-focal));
}
float toDist(float z){return 0.042*640./(640.*(1.-z)+.042*z);}
float linZ(vec3 p){return -((p-eye)*basis).z;}
float sha(vec3 p,vec3 nor){
    vec4 pos=vpSmall*vec4(p,1.);
    bool near=max(abs(pos.x),abs(pos.y))<.996 && dot(nor,sun)<.99999;
    vec3 q=(near?pos.xyz:(vpBig*vec4(p,1.)).xyz)*.5+.5;
    if(max(abs(q.x-.5),abs(q.y-.5))>.499) return 1.;
    float b=near?.000018:.00021;
    float nl=1.-abs(dot(sun,nor));
    float y=q.z-b*(.39+nl*2.);
    float s=0.;
    vec2 dd=vec2(.5,.5)/4096.;
    for(int i=0;i<4;i++){
        vec2 uv=q.xy+vec2((i&1)==1?dd.x:-dd.x,(i&2)==2?dd.y:-dd.y);
        float d=near?texture(shadow2,uv).r:texture(shadow1,uv).r;
        s+=smoothstep(-b,b,d-y);
    }
    return s*.25;
}

uniform vec4 status,expressA,expressB,wind,meta,spots[6],dustA[8],dustB[8],beams[12];
uniform mat4 joints[74];
uniform float shot,source;
float bell(float x){return exp(-x*x);}
float seg(vec3 P,vec3 A,vec3 B){
    vec3 AB=B-A;
    return length(P-A-AB*clamp(dot(P-A,AB)/max(.000001,dot(AB,AB)),0.,1.));
}

uniform vec4 launch;
uniform float age;

uniform vec4 lookG,lookS,tech;
float window(float t,float a,float b,float c,float d){return smoothstep(a,b,t)*(1.-smoothstep(c,d,t));}

uniform vec4 beat, pan;
