in vec2 uv;
uniform sampler2D film,depth,vectors,actorID;
uniform float focus;
uniform vec3 gate15;
out vec4 outPixel;
vec3 get(vec2 pt){
   vec4 p=texture(film,clamp(pt,0.,1.));return p.xyz/max(.1,p.w);
}
void main(){
    vec2 inputUV=(uv-.5)/max(gate15.z,1.)+.5+gate15.xy*vec2(.5625,1.);
    vec2 center=inputUV;
    float z=toDist(texture(depth,inputUV).r);
    float t0=tm*30.;
    vec2 mv=texture(vectors,inputUV).xy;
    float role=texture(actorID,inputUV).w;
    bool actor=role>.4;
    bool face=actor&&role<.723;
    float wave=window(t0,4921.,4926.,4933.,4942.);
    vec2 delta=(inputUV-vec2(.686,.576))*vec2(1.,.5625);
    if(wave>.0 && z>1.6)center-=delta*.014*wave*bell((length(delta)-(t0-4920.)*.033)*21.);
    if(shot==4895.){
        float u=window(t0,4897.,4900.,4906.,4913.);
        vec2 pp=(inputUV-vec2(.641,.67))*vec2(1.,.5625);
        float ring=length(pp)-.021*(t0-4897.);
        if(z>2.93)center-=pp*.067*bell(ring/.029)*u;
    }
    float cc=ign(gl_FragCoord.xy)*6.28;
    vec2 ax=vec2(cos(cc),sin(cc));
    float f=focus;
    float radius=min(.009,abs(1./z-1./max(.12,f))*.00259);
    if(actor)radius*=face?.265:.552;
    if(shot==2178.||shot==650.||shot==633.||shot==663.||shot==570.||shot==486.)radius*=.203;
    if(shot==2260.||shot==1886.||shot==941.||shot==910.||shot==2351.)radius*=.19;
    if(shot==3316.)radius*=.16;
    if(shot==1454.)radius*=.112;
    if(shot==1529.)radius*=.176;
    if(shot==2862.||shot==2889.)radius*=.116;
    if(shot==4609.&&z<.43)radius*=1.91;
    if(t0>4774.5 && t0<4842.5)radius*=.103;
    if(t0>2543. && t0<2574.)radius*=.448;
    float hit=beat.z;
    float burst=(shot==2178.||shot==2106.||shot==1969.||shot==663.||shot==1929.||shot==4609.)?1.:.0;
    float stop=shot==4895.?max(bell((t0-4898.3)/3.14),.81*bell((t0-4926.)/3.83)):.0;
    vec2 travel=pan.xy*vec2(-1.,1.);
    vec2 flow=travel/vec2(176.,88.);
    if(shot==2178.)flow=vec2(.041,-.014);
    if(shot==2106.)flow=vec2(.012,.099);
    if(shot==4609.)flow=vec2(-.082,.018)*bell((t0-4616.)/5.);
    if(shot==1969.)flow=vec2(.017,.013);
    if(shot==1929.)flow=vec2(.0,.109);
    vec2 smear=flow*burst*(.26+.69*hit+.43*beat.w);
    smear+=stop*vec2(.044,.029);
    if(shot==4895.&&t0>4921.)smear+=vec2(-.058,-.028)*hit;
    float material=face?.081:(actor?.249:.311);
    if(shot==2178.||shot==486.||shot==4609.)material*=.783;
    if(shot==4895.&&t0>=4899.&&t0<4921.)material=.024;
    if(shot==4775.||shot==4731.)material=.0;
    vec2 realMove=-mv*material;
    if(actor)smear*=.237;
    if(face)smear*=.048;
    smear=mix(realMove,realMove+smear,actor?.624:.837);
    smear*=min(1.,(actor?.043:.069)/max(.001,length(smear)));
    if((shot==1829.&&t0>1873.5)||shot==1902.||shot==2574.){smear=vec2(.0);radius=.00015;}
    vec3 col=get(center);
    vec3 sharp=col;
    vec3 halo=vec3(0.);
    float w=1.;
    for(int i=0;i<25;i++){
        float t=(float(i)+.52)/25.;
        vec2 p=ax*vec2(1.,1.78);
        vec2 near=center+p*sqrt(t)*radius;
        float depthQ=toDist(texture(depth,near).r);
        float factor=1.-smoothstep(.21,.55,abs(depthQ-z)/max(.14,min(z,depthQ)));
        vec3 sampleColor=get(near);
        sharp+=sampleColor*factor;w+=factor;
        vec3 q=get(center+p*(.023*t*t+.00073));
        float gate=smoothstep(.62,1.01,dot(q,vec3(.27,.57,.16)));
        halo+=max(vec3(.0),q-.63)*(.19+gate*.81);
        ax=mat2(-.7373689,.67549,-.67549,-.7373689)*ax;
    }
    col=mix(col,sharp/w,.906);
    if(dot(smear,smear)>.0000024){
        float t=.0;vec3 moving=vec3(.0);
        for(int j=0;j<13;j++){
            float d=(float(j)+.38)/13.;
            float wgt=1.-.876*d;
            vec2 coord=center+smear*(d-.167);
            float peer=texture(actorID,clamp(coord,0.,1.)).w;
            if(!actor&&peer>.4)wgt*=.319;
            moving+=get(coord)*wgt;
            t+=wgt;
        }
        float gate=shot==2178.?smoothstep(1.42,2.641,z):smoothstep(focus*.924,focus*1.34,z);
        float k=.113+.251*hit+gate*.392+stop*.373+.274*smoothstep(.012,.097,length(mv));
        if(face)k*=.313;
        if(actor&&(shot==486.||shot==1093.||shot==1829.))k*=.117;
        if(shot==2178.)k*=actor?.443:.971; if(actor && (shot==650.||shot==663.||shot==633.||shot==570.))k*=.173;
        col=mix(col,moving/t,min(.922,k));
    }
    vec3 veil=halo/25.;
    col+=vec3(.296,.265,.242)*veil*(1.-.47*col);
    float luma=dot(col,vec3(.24,.622,.138));
    col=mix(vec3(luma),col,.993);
    col=col*1.073-.028;
    col=mix(vec3(dot(col,vec3(.25,.64,.11))),col,.939);
    col+=vec3(-.003,.007,.011)*pow(max(.0,1.-luma),1.42);
    col+=vec3(.007,.002,-.005)*smoothstep(.44,.973,luma);
    col+=vec3((noise2d(gl_FragCoord.xy+floor(t0+.5)*.997)-.5)*.012);
    outPixel=vec4(clamp(col,0.,1.),1.);
}
