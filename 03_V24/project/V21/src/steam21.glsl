
// Integrate scattering along the camera ray through an advecting plume.
// The nozzle follows a shell vertex. Vapor above it trails the moving joint.
in vec2 uv;
out vec4 result;
uniform sampler2D prevFilm,zbuf,ids;
uniform vec4 vents[24];
float puff(int i,vec3 rd,float endZ,float seconds){
    vec3 src=vents[i].xyz;
    vec3 a=src-eye;
    float d=dot(a.xy,rd.xy)/max(.05,dot(rd.xy,rd.xy));
    vec3 at=rd*d-a;
    float h=at.z;
    float maxH=(i<4?.72:.79)+.072*sin(13.2*float(i));
    if(h<-.055 || h>maxH || length(at.xy)>.132 || d>endZ+.14)return 0.;
    float seed=7.53+float(i)*51.719;
    float drift=seconds*(.83+.17*sin(seed));
    float height=max(0.,h);
    float emitted=drift-height*1.72;
    float r=clamp(height*2.5,0.,1.);
    vec2 tail=mix(src.xy,vents[i+8].xy,smoothstep(.0,.113,height));
    tail=mix(tail,vents[i+16].xy,smoothstep(.113,.265,height));
    vec2 w=tail-src.xy;
    w.x+=height*(.025*sin(seed)+.058*sin(emitted*4.45+seed)+.022*sin(13.8*emitted+seed));
    w.y+=height*.048*cos(emitted*5.+seed);
    w+=.012*r*vec2(sin(42.*height-4.*drift+seed),cos(28.*height-5.*drift+seed));
    float rad=(i<4?.0080:.0089)+height*.039;
    rad*=.96+.22*sin(10.*emitted+seed)+.135*cos(22.*emitted+seed);
    vec2 u=at.xy-w;
    float shell=rad*2.42+.009;
    if(length(u)>shell)return 0.;
    float plume=0.;
    float stepSize=rad*.59;
    for(int j=-4;j<=4;j++){
        float depth=d+float(j)*stepSize;
        vec3 local=rd*depth-a;
        vec2 offset=local.xy-w;
        vec3 npos=vec3(offset*44.+seed,local.z*17.-drift*11.);
        vec4 field=ns(npos);
        vec2 swirl=(field.rg-.5)*rad*(1.02+2.48*r);
        vec2 rel=(offset+swirl)/rad;
        float core=exp(-dot(rel,rel)*1.68);
        vec2 twin=rel+vec2(.83*sin(seed+emitted*8.1),.27);
        float split=exp(-dot(twin,twin)*4.);
        float fleck=n(npos*2.55+27.);
        float breakup=smoothstep(.21,.76,.67*field.r+.33*fleck);
        float vapor=mix(.92,1.47*breakup,.56+.44*r);
        float coil=.51+.49*sin(22.*emitted+seed+4.*field.g+3.*fleck);
        vapor*=mix(1.,.45+.96*coil,smoothstep(.015,.30,height));
        float shape=(core+.27*split)*vapor+.135*exp(-.38*dot(rel,rel));
        float visible=1.-smoothstep(endZ-.003,endZ+.004,depth);
        plume+=shape*visible*smoothstep(-.009,.02,local.z);
    }
    float fade=(1.-smoothstep(.13,maxH,height));
    float flow=.82+.12*sin(6.1*emitted+seed)+.08*sin(14.43*emitted+seed);
    return plume*.59*flow*fade*vents[i].w;
}
void main(){
    vec4 f=texture(prevFilm,uv);
    vec3 c=f.rgb/max(.01,f.a);
    vec3 rd=ray(uv+cj/size);
    float endZ=toDist(texture(zbuf,uv).r)/dot(rd,-basis[2]);
    float t=tm*30.;
    float density=0.;
    for(int i=0;i<8;i++)density+=puff(i,rd,endZ,tm);
    float light=smoothstep(108.,151.,t);
    float steam=1.-exp(-density*.63*light);
    vec3 mist=mix(vec3(.795,.837,.906),vec3(1.,.968,.899),.64+.27*sin(uv.y*5.));

    result=vec4(mix(c,mist,steam),1.);
}
