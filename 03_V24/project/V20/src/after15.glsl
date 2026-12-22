// Optical contact comes from the same two hand transforms as the rendered armour.
float cone15(vec2 x,vec2 a,vec2 b,float ra,float rb){
    vec2 dv=b-a;
    float u=sat(dot(x-a,dv)/max(.00001,dot(dv,dv)));
    return length(x-a-u*dv)-mix(ra,rb,u);
}
vec3 after15(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=2965.)return c;
    vec4 m=texture(colors,uv);
    float t=source-2965.;
    float s=t/30.;
    vec2 edgeA=loc7(44,vec3(.0,-.164,.0)), edgeB=loc7(59,vec3(.0,-.164,.0));
    vec2 contact=.5*(edgeA+edgeB);
    vec2 a=p-contact;
    float k=smoothstep(.0,5.36,t);
    float phase=smoothstep(4.,23.,t);
    float d=length(a);
    float heat=fb(vec3(a*vec2(4.,8.)+vec2(-.462*s,1.53*s),1.26*s));
    float coal=fb(vec3(a*vec2(11.,17.)+vec2(-.59*s,-.89*s),.86*s));
    float plume=f13Curl(a*vec2(3.12,5.04)-vec2(-.287,1.51)*s,s,6.);
    float tremor=.012*sin(1.521*t)*exp(-.16*t);
    float u=a.x+.108*a.y;
    float v=a.y+.554*a.x-.234*a.x*a.x;
    float rim15=min(u+.017*sin(8.2*a.y-.537*s)+.052*a.y*a.y,v);
    float nova=length((a-vec2(.12,.094))*vec2(.91,1.22))-.203;
    float skin15=mix(-nova,rim15,k);
    float push=smoothstep(.039,.483,d);
    float wrinkle=.161*(plume-.521)+.057*(coal-.53)+.023*(fb(vec3(a*31.,7.*s))-.499);
    skin15+=push*(tremor+wrinkle*(.074+.845*(1.-k)+.28*exp(-.087*t)));
    float l=fb(vec3(a*vec2(6.8,14.7)+.791*(heat-.54),.021));
    float chip=rock(vec3(a*vec2(42.,68.)+.619*coal,3.1));
    float strata=fb(vec3(a*vec2(21.,39.)+.24*chip,.21));
    float crust=l+.162*chip+.31*(strata-.541)+.13*(coal-.527);
    float pic=smoothstep(.41,.516,crust);
    float burn=bell((skin15+.038)/.164);
    vec3 ground=mix(vec3(.228,.042,.029),vec3(.688,.158,.039),pic)*(.817+.339*l);
    float cells=fb(vec3(a*vec2(12.,23.)+2.71*(strata-.52),4.5));
    ground+=vec3(.941,.622,.119)*burn*smoothstep(.371,.682,crust+.492*(cells-.517));
    ground*=.521+.479*smoothstep(.31,.409,cells+.437*(crust-.56));
    ground+=vec3(.673,.446,.141)*smoothstep(.552,.628,cells+.084*strata)*exp(-3.72*d);
    
    ground=mix(ground,vec3(.81,.504,.139)+.458*(plume-.344),.512*(1.-k));
    ground*=1.-.361*smoothstep(.045,.36,-skin15);
    // Project the coat, torso and each foot into a single cast shadow.
    vec2 aa=loc7(33,vec3(.0,-.064,-.104)),bb=loc7(42,vec3(.0,-.064,-.104));
    vec2 body=.5*(aa+bb)-vec2(.038,.017);
    vec2 shadow=vec2(-.359,-.216);
    float shade=min(cone15(p,aa,body+.17*shadow,.005,.017),cone15(p,bb,body+.17*shadow,.005,.015));
    shade=min(shade,cone15(p,body+.17*shadow,body+shadow,.017,.037));
    shade+=.013*(strata-.47)+.009*(coal-.51);
    ground=mix(ground,vec3(.219,.032,.018)+.099*l,.882*(1.-smoothstep(-.001,.009,shade)));
    float lime=smoothstep(.31,.45,heat+.262*(coal-.521));
    float bright=.703+.142*smoothstep(-.31,.262,p.y)+.088*heat+.04*lime;
    bright+=.285*(1.-phase)*(lime-.58)+.171*(plume-.52);
    vec3 core=f13Temp(bright);
    float light=smoothstep(-.16,.16,p.y+.181*plume);
    vec3 vivid=mix(vec3(1.,.878,.187),vec3(1.,.984,.746),light);
    core=mix(core,vivid,phase*.764);
    core+=vec3(.071,.046,.062)*bell((d-.217)/.71);
    float contour=bell((skin15+.006)/.014);
    vec3 front=mix(ground,core,smoothstep(-.008,.008,skin15));
    front=mix(front,vec3(1.114,.414,.047),contour*.706);
    front+=vec3(.52,.397,.117)*bell((skin15+.038)/.039)*smoothstep(.48,.641,plume);
    // Hot air rolls out along the foot of the dome.
    float fx=a.x+.033*(coal-.51)-.137*s;
    float roll=length(vec2(sin(fx*24.)*.074,skin15+.102+.034*sin(fx*27.)));
    float crest=.072+.041*(coal-.51)+.014*(strata-.54);
    float vapor=smoothstep(.334,.633,a.x)*(1.-smoothstep(.013,.057,skin15))*smoothstep(6.,18.,t);
    front=mix(front,vec3(1.05,.851,.335),vapor*bell((roll-crest)/.014));
    if(m.a>.36){
        vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
        float side=sat(dot(N,normalize(vec3(.92,.08,.42))));
        float outline=pow(sat(1.-abs(dot(N,rd))),3.);
        vec3 shade15=mix(vec3(.057,.016,.008),vec3(.524,.12,.012),smoothstep(.221,.622,side));
        front=shade15+vec3(1.03,.527,.112)*outline+.113*grade(m.rgb);
    }else front=f13Cinders(front,p,s,.511,13.,.298*burn);
    float power=.307+.127*sin(1.172*t)*exp(-.091*t);
    front+=vec3(1.,.69,.164)*bell(d/.043)*power;
    float trace=cone15(p,edgeA,edgeB,.012,.013);
    front+=vec3(1.47,1.04,.483)*bell(max(.0,trace)/.009);
    return front;
}
