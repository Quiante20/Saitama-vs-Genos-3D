// The countershot has its own valley geometry. Cloud directions, drifting fines
// and weathering stay in world space while the lens opens up.
vec3 clearSky11(vec2 a) {
    vec2 d=a-vec2(.598,.546);
    float mist=smoothstep(.385,.754,a.y);
    vec3 c=mix(vec3(.091,.178,.437),vec3(.192,.314,.598),mist);
    c=mix(c,vec3(.852,.842,.763),pow(smoothstep(.60,.762,a.y),2.11));
    vec2 q=vec2(d.x,d.y+.73*d.x+.472*d.x*d.x);
    vec3 s=vec3(16.*q.x,20.21*q.y,21.3);
    s+=.354*(ns(1.18*s).rgb-.5)+.136*(ns(3.15*s).rgb-.5)+.057*(ns(8.3*s).rgb-.5);
    float deck=fb(s*1.55)+.092*(fb(3.17*s)-.5)+.026*(fb(17.*s)-.5);
    float slab=fb(s*.523+17.);
    float arc=bell((a.y-.232+.657*(a.x-.571))/.144)*bell((a.x-.746)/.15);
    float bank=bell((a.y-.457+1.05*(a.x-.501))/.107)*bell((a.x-.512)/.115);
    float streak=bell((a.y-.38+.64*(a.x-.702))/.092)*bell((a.x-.747)/.149);
    float bankL=bell((a.y-.339-.88*(a.x-.394))/.102)*bell((a.x-.312)/.106);
    float side=bell((a.y-.241+.47*(a.x-.072))/.127)*bell((a.x-.072)/.062);
    float far=smoothstep(.498,.69,a.y)*(.15+1.09*bell((a.x-.538)/.049)+.83*bell((a.x-.699)/.048));
    float vol=.316*arc+.239*bank+.225*streak+.238*bankL+.313*side+.262*far;
    float e=.636*deck+.364*slab+vol;
    float diff=.226+.769*smoothstep(.444,.651,deck+.157*(slab-.5));
    float edge=smoothstep(.664,.694,e);
    vec3 cloud=mix(vec3(.361,.521,.754),vec3(1.,.991,.936),diff);
    cloud=mix(cloud,vec3(.966,.977,.987),.7*(1.-smoothstep(.68,.761,e)));
    float wisps=smoothstep(.659,.714,fb(s*vec3(.79,3.67,1.))+vol*.24)*.79*smoothstep(.116,.22,vol);
    return mix(c,cloud,max(edge,wisps));
}
float canyonFoot11(vec2 v,vec2 origin,float len) {
    vec2 b=vec2(.992,-.121);
    v-=origin;
    float t=clamp(dot(v,b)/len,0.,1.);
    return bell(length(v-b*t*len)/(.212+.134*t))*(1.-t*.48);
}
// Short occlusion rays toward the lighting opening. Sample depth in camera
// space so the bits of stone sitting atop the dry wash get their own shadows.
float fissure11(vec3 p,vec3 n0,float span) {
    vec3 dir=vec3(.836,.545,.77);
    float shear=dot(n0,dir);
    vec3 local=(p-eye+n0*span*.016)*basis;
    vec3 light=dir*basis;
    float occluded=0.;
    float jitter=ign(gl_FragCoord.xy+cj*94.);
    for(int k=0;k<19;k++) {
        float v=(float(k)+.39+.92*jitter)/19.;
        float distanceRay=span*(.047+v*(.734+v*3.752));
        vec3 q=local+distanceRay*light;
        vec2 atuv=.5-q.xy/q.z*vec2(focal/36.,focal/20.25);
        if(max(abs(atuv.x-.5),abs(atuv.y-.5))>=.5)break;
        float delta=-q.z-toDist(texture(depth,atuv).r);
        if(texture(colors,atuv).a>.4)continue;
        float f=smoothstep(span*.032,span*.138,delta)*(1.-smoothstep(.317+.83*distanceRay,.57+1.465*distanceRay,delta));
        occluded=max(occluded,f*(1.-v*.28));
    }
    return occluded;
}
vec3 canyon11(vec3 subject,vec3 rd,float dist) {
    vec3 rayLocal=rd*basis;
    vec2 a=.5+rayLocal.xy*vec2(25.3/36.,-25.3/20.25)/-rayLocal.z;
    float progress=sat((source-5775.)/200.);
    bool empty=texture(depth,uv).x>=.999998;
    float id=texture(colors,uv).a;
    vec3 color;
    vec3 O=vec3(-36.88230825,51.13411619,4.2);
    vec3 F=vec3(.55303282,-.83315947,0.);
    vec3 R=vec3(-.83315947,-.55303282,0.);
    vec3 w=eye+rd*dist;
    vec3 p=vec3(dot(w-O,R),dot(w-O,F),w.z);
    if(id>.4 && !empty) {
        float l=dot(subject,vec3(.298,.56,.142));
        color=subject*(.44+.779*smoothstep(.372,.696,l));
        color+=vec3(.136,.113,.087)*smoothstep(.608,.758,l);
    } else if(empty) {
        color=clearSky11(a);
    } else {
        vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
        N=vec3(dot(N,R),dot(N,F),N.z);
        float occlusion=fissure11(w,texture(normalBuffer,uv).xyz*2.-1.,1.+smoothstep(29.,134.,p.y)*3.);
        vec3 grain=ns(.277*p).rgb;
        float grain2=rock(.89*p);
        float grain3=rock(3.21*p);
        float foreground=1.-smoothstep(68.,135.,p.y);
        float slash=smoothstep(-.03,.05,p.x-.16*p.y);
        bool stones=id>.143;
        bool footpath=abs(p.x+8.)<9.6 && p.y>32. && p.y<68.;
        if(stones || p.z<.114 && N.z>.43 || footpath && p.z<.48) {
            vec2 bed=p.xy+vec2(.25,.46)*(grain.y-.5);
            float bed1=fb(vec3(bed*vec2(.315,.461),8.));
            float bed2=rock(vec3(bed*.75,22.));
            vec3 gravel=vec3(bed*vec2(2.347,1.276),1.);
            float breakage=rock(gravel);
            float chip=smoothstep(.575,.616,bed2*.43+bed1*.37+.31*breakage);
            float line=smoothstep(.602,.631,bed1+.18*(bed2-.5)+.071*(breakage-.5));
            float g=dot(N,normalize(vec3(-.79,.12,.74)));
            color=vec3(.869,.818,.68)*(.591+.455*bed1+.296*(g-.38)+.371*(breakage-.499));
            color*=1.-.359*line-.167*chip;
            float fracture=fb(vec3(bed*vec2(.641,1.712),6.41)+.415*(grain-.5));
            float crust=bell((fracture-.518)*54.)*smoothstep(.487,.641,bed2+.07*(grain3-.5));
            color*=1.-.501*crust;
            color+=vec3(.164,.131,.085)*bell((fracture-.551)*60.)*smoothstep(.478,.581,bed2)*foreground;
            color+=smoothstep(.746,.804,bed1)*vec3(.375,.334,.295);
            if(stones) {
                float value=smoothstep(.21,.53,g+.42*(grain3-.465));
                color=vec3(.151,.138,.113)*(.548+grain2)+vec3(.43,.403,.291)*value;
                color+=vec3(.229,.196,.174)*smoothstep(.79,.83,g+.073*grain2);
                color*=.719+.342*grain2+.161*grain3;
            }
            float dark=1.-smoothstep(67.,76.,p.y-.18*p.x+2.21*(grain.y-.5));
            float flare=bell((p.y-213.)/36.);
            color*=.49+.53*dark+.39*flare;
            color*=1.-.43*(1.-smoothstep(-22.,-13.,p.x))*smoothstep(32.,43.,p.y);
            float shade=smoothstep(33.,36.,abs(p.x)-.23*p.y);
            color*=1.-.52*shade;
            float shadow=.0;
            for(int i=0;i<2;i++){
                int boot=i==0?11:33;
                vec3 origin=.5*(joints[boot][3].xyz+joints[boot+9][3].xyz)-O;
                vec2 xy=vec2(dot(origin,R),dot(origin,F));
                shadow=max(shadow,canyonFoot11(p.xy,xy,1.67));
                shadow=max(shadow,.781*bell(length(p.xy-xy)*2.67));
            }
            color*=1.-max(.72*shadow,.587*occlusion);
        } else {
            vec3 seams=vec3(.543*p.x,1.25*p.y,.31*p.z)+.24*(grain-.5);
            float crack=rock(seams*.74);
            float ridge=fb(seams*vec3(.236,.366,.36));
            float laminae=fb(vec3(.397*p.x,.17*p.y,1.66*p.z)+.289*grain);
            float g=dot(N,normalize(vec3(-.867,-.088,.586)));
            float score=p.y-p.x*.226-.24*p.z-.29*sqrt(max(.0,p.z))+.046*(grain3-.5)+.28*(grain.x-.5);
            float flute=fb(vec3(score*1.775,.056*p.z,.011*p.x));
            float dash=smoothstep(.673,.749,flute)*smoothstep(.332,.571,grain2*.277+.723*ridge);
            float plane=smoothstep(.71,.81,g+.32*(ridge-.5)+.315*(grain3-.5));
            float lit=smoothstep(.31,.64,g+.328*(crack-.471));
            float seamside=smoothstep(.649,.733,crack+.501*(ridge-.465));
            float rim=bell(dot(N,vec3(dot(rd,R),dot(rd,F),rd.z))/.206);
            float bounce=.088*bell((p.z-7.)/8.);
            float light=slash*smoothstep(41.,67.,p.y+4.7*(ridge-.5))*(.667+.333*smoothstep(.0,6.,p.z));
            float temp=.86+.28*grain2+.36*(ridge-.5)+.147*(laminae-.5);
            color=vec3(.076,.071,.072)*(.626+.486*grain.x+.31*crack+.32*N.z);
            color+=vec3(1.,.944,.887)*(.077*rim+.043*ridge+.025*grain3+bounce*.412);
            color*=temp*(.826+.422*flute);
            color+=vec3(.772,.632,.491)*(.052+.156*lit+.222*plane+.301*rim)*light*temp;
            color+=vec3(.34,.312,.233)*light*seamside*plane;
            color*=1.-(.426*light+.142)*occlusion;
            color+=vec3(.312,.284,.223)*dash*(.31+.723*light);
            color*=.84+.21*smoothstep(.298,.489,crack+.21*(grain2-.5));
            color+=vec3(.582,.528,.439)*smoothstep(.91,.958,N.z+.17*grain3)*(.146+.463*light);
            float mesas=smoothstep(177.,201.,p.y);
            vec3 mesaTone=vec3(.629,.601,.528)*(.621+.245*N.z+.223*ridge+.342*crack+.16*flute);
            color=mix(color,mesaTone,mesas);
        }
        float aerial=.181*smoothstep(52.,182.,p.y)*(.411+.589*slash);
        color=mix(color,vec3(.719,.674,.611),aerial);
    }
    // Large detached dust sheets, shearing along the walls and clearing first
    // over the vanishing point. No isolated puffs in front of either actor.
    vec3 hazePos=vec3(a*vec2(11.,6.)+vec2(1.4,.89)*progress,2.29+.811*progress);
    float hazeAmt=.845*fb(hazePos)+.155*fb(hazePos*3.);
    float clearing=1.-smoothstep(.0,.941,progress);
    float left=bell((a.x-.161)/.202)*bell((a.y-.451)/.45);
    float right=bell((a.x-.902)/.126)*bell((a.y-.414)/.342);
    float floorMist=bell((a.y-.722)/.126);
    float hazeGate=.737*left+.27*right+.54*floorMist;
    float veil=smoothstep(.178,.859,hazeAmt)*hazeGate*clearing*smoothstep(28.,63.,dist);
    color=mix(color,vec3(.604,.556,.461),min(.793,veil));
    return color;
}
