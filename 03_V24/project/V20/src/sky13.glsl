// The air arcs remain behind the silhouettes. Each persistent stroke
// has two radii, with the farther end eroding sooner than the near one.
float trailCurve13(vec2 p,vec2 x,vec2 y,vec2 z,vec2 w,vec2 thick,float reveal){
    if(reveal<.001)return 100.;
    vec2 a=x;
    float k=100.;
    for(int i=1;i<=23;i++){
        float t=min(reveal,float(i)/23.);
        float s=1.-t;
        vec2 b=s*s*s*x+3.*s*s*t*y+3.*s*t*t*z+t*t*t*w;
        vec2 v=b-a;
        float u=sat(dot(p-a,v)/max(.00000001,dot(v,v)));
        k=min(k,length(p-a-u*v)/max(.0003,mix(thick.x,thick.y,t-.04348*(1.-u))));
        if(t>=reveal)break;
        a=b;
    }
    return k;
}
vec3 sky13(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=1969.)return c;
    float t=source-1969.;
    float turn=smoothstep(16.,29.,t);
    float bank=smoothstep(24.,41.,t);
    float warp=smoothstep(40.,46.,t);
    vec4 m=texture(colors,uv);
    bool man=m.w>.4;
    vec2 gp=loc7(24,vec3(.0));
    vec2 sp=loc7(2,vec3(.0));
    vec2 d=p-vec2(.626-.2*turn-.85*bank+.36*warp,.324+.099*turn-.22*bank);
    vec3 g=vec3(d*vec2(5.4,7.73)+vec2(2.,5.),8.+t*.014);
    float billow=fb(g*1.193)+.161*rock(g*7.)-.235*length(d);
    vec3 cloud=mix(vec3(.586,.699,.872),vec3(.993,.998,1.),smoothstep(.56,.78,billow));
    vec3 blue=mix(vec3(.087,.167,.34),vec3(.209,.337,.59),.39+.57*fb(vec3(rd*11.+bank)));
    vec3 sky=mix(blue,cloud,smoothstep(.49,.61,billow));
    float r=fb(vec3(p*121.,.026*t))-.5;
    float a=fb(vec3(p*53.,.027*t))-.5;
    float rag=.26*r+.134*a;
    vec2 uvv=p+.012*vec2(r,a);
    float gap=100.,thin=100.;
    vec2 q=uvv;
    float h=smoothstep(4.,20.,t);
    float s=smoothstep(1.,12.,t);
    gap=trailCurve13(q,vec2(.126-.61*h,-.627),vec2(.336-.762*h,.051-.381*h),vec2(-.627-.11*h,.032+.31*h),vec2(-.167+.069*h,.418-.31*s),vec2(.046+.037*h,.003),1.);
    float u=smoothstep(10.,34.,t);
    q=uvv-vec2(.053*turn,-.12*turn);
    float x=mix(.973,.628,u);
    gap=min(gap,trailCurve13(q,vec2(x,-.663),vec2(.31+.28*u,-.042),vec2(-.028+.298*u,.136),vec2(-.642+.79*u,.791),vec2(.044,.016),smoothstep(-.9,5.,t)));
    thin=trailCurve13(q,vec2(1.23-.512*s,-.626),vec2(.815-.678*s,-.182),vec2(-.861,.105),vec2(-.08,.797),vec2(.031,.002),smoothstep(2.1,6.3,t))+(1.-window(t,2.,4.,5.,9.))*2.;
    thin=min(thin,trailCurve13(q,vec2(-1.,-.733+.56*turn),vec2(-.41,-.38+.18*turn),vec2(.56,.282-.19*turn),vec2(1.,.791-.306*turn),vec2(.023+.033*bank,.022),smoothstep(8.7,13.2,t)));
    thin=min(thin,trailCurve13(q,vec2(-1.,-.097+.365*turn),vec2(-.19,-.113+.516*turn),vec2(.322,.074+.076*turn),vec2(1.027,.236-.33*turn),vec2(.038,.012),smoothstep(17.1,20.8,t)));
    if(t>19.){
        q=uvv-vec2(.322*bank,.254*bank);
        gap=min(gap,trailCurve13(q,vec2(-.309-.77*bank,-.711),vec2(-.493-.22*bank,.241+.231*bank),vec2(.763,.074),vec2(.591,.713),vec2(.052+.178*bank,.006),smoothstep(19.,23.,t)));
    }
    float mustard=1.-smoothstep(.82,1.06,gap+rag);
    float white=1.-smoothstep(.83,1.13,thin+rag);
    float flecks=fb(vec3(p*19.+vec2(.035,-.054)*t,t*.042));
    float wisp=clamp(.47+1.36*(flecks-.5)+.64*a+.55*r,.08,1.);
    mustard*=wisp*(1.-smoothstep(.24,1.11,gap))*.82;
    white*=(.22+.78*wisp)*(1.-smoothstep(.31,1.12,thin))*.87;
    sky=mix(sky,vec3(.94,.804,.639),mustard);
    sky=mix(sky,vec3(.809,.872,.969),white);
    if(t>38.){
        vec3 chase=mix(blue,cloud,smoothstep(.451,.657,billow));
        float curl=trailCurve13(p,vec2(-1.152,-.12-.121*warp),vec2(-.143,-.211),vec2(.017,.121),vec2(.19,.701),vec2(.006,.003),1.);
        curl=min(curl,trailCurve13(p,vec2(-.427,-.619),vec2(-.03,-.104),vec2(.057,.141),vec2(.178,.721),vec2(.004,.007),1.));
        chase=mix(chase,vec3(.912,.943,1.),1.-smoothstep(.68,1.3,curl));
        sky=mix(sky,chase,smoothstep(42.1,42.95,t));
    }
    vec2 v=normalize(loc7(23,vec3(.0))-gp+vec2(.001));
    if(t<5.)v=normalize(vec2(-.941,1.));
    if(t>40.)v=normalize(vec2(1.,-.42));
    if(t>8.&&t<21.)v=normalize(vec2(1.,.186));
    float d1=dot(p-gp,v),d2=dot(p-gp,vec2(-v.y,v.x));
    float push=(1.-smoothstep(2.8,4.3,t))+window(t,8.,9.,11.,12.)+window(t,15.9,16.3,19.8,21.)+smoothstep(41.,43.,t);
    float z=.7+.93*smoothstep(44.,46.,t)+2.7*smoothstep(47.,48.6,t);
    float edge=abs(abs(d2)-.014*z)-.012*z+.04*abs(d1)+.019*a;
    float burn=window(d1,-.571*z,-.24*z,-.043*z,.026*z)*push;
    sky+=vec3(1.,.548,.036)*burn*(bell(d2/(.052*z))*.798+1.-smoothstep(-.004,.017,edge));
    sky+=vec3(.786,.82,.456)*burn*(1.-smoothstep(-.008,.004,edge));
    float flare=window(t,38.,39.,42.,42.65);
    if(flare>.001){
        vec2 u=p-loc7(0,vec3(.0));
        float z1=min(abs(.42*u.x+u.y),abs(.51*u.y-u.x));
        vec3 gleam=vec3(1.24,1.04,.356)*flare*(bell(z1/.007)*.88+.39*bell(z1/.031)+bell(length(u)/.081));
        sky+=gleam;
        c+=gleam*.69;
    }
    if(man){
        if(texture(normalBuffer,uv).w<.52)c+=burn*vec3(.61,.349,.01)*bell(d2/(.127*z));
        return c;
    }
    float rush=t-49.;
    sky+=vec3(1.17,.71,.027)*smoothstep(.043,.74,p.x)*bell((p.y+.068)/.237)*window(t,48.2,49.,49.12,49.81)*(.384+1.26*fb(vec3(p.x*3.,p.y*42.,t)));
    float wash=1.-smoothstep(-.009,.008,abs(p.y+.131*p.x+.193)+.084*r-(.048+.527*smoothstep(-.46,1.26,rush))*(.85-.31*p.x));
    return mix(sky,vec3(.773,.844,.925),wash*smoothstep(-.45,1.,rush));
}
