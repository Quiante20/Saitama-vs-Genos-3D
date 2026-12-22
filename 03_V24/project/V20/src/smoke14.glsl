// Backlit rolling ash, projected into the same lens as the actors.
vec3 plume14(vec3 b,vec2 p,vec2 o,vec2 r,float dark,float blur,float ang){
    vec2 q=(p-o)/r;
    q.x+=ang*q.y;
    float d=length(vec2(q.x,max(q.y,-.53)));
    if(d>1.18)return b;
    float sunlit=q.y+.32*q.x+.21*sqrt(max(0.,1.-d*d));
    float value=.657+.09*sunlit+.159*smoothstep(.252,.331,sunlit)+.065*smoothstep(.577,.636,sunlit)-dark;
    vec3 hue=vec3(1.,.966,.912)*clamp(value,.406,1.);
    hue+=vec3(.0,.006,.023)*(1.-value);
    return mix(b,hue,(1.-smoothstep(1.-blur,1.+blur,d))*smoothstep(-1.26,-.45,q.y));
}
vec3 bank14(vec2 p,float t,bool closeup){
    vec2 a=p;
    float g=fb(vec3(a*vec2(12.,5.),.6));
    float cliff=fb(vec3(a*vec2(46.,14.),2.))+.51*(fb(vec3(a*vec2(151.,69.),1.))-.5);
    vec3 sky14=mix(vec3(.075,.161,.39),vec3(.916,.951,1.),smoothstep(.463,.531,fb(vec3(a*6.,9.))));
    float y=.346+.042*g+.074*(cliff-.5);
    if(closeup)y=.434+.08*g+.037*(cliff-.5);
    if(a.y<y){
        sky14=vec3(.37,.309,.248)+vec3(.703,.632,.545)*(cliff-.47)+.38*(g-.4);
        if(closeup)sky14=vec3(.081,.076,.094)+.114*(cliff-.5);
    }
    if(abs(a.y-y-.007)<(.024+.03*(cliff-.4))*smoothstep(.3,.42,g))
        sky14=vec3(.166,.239,.091)*(.68+cliff)+.35*max(0.,cliff-.59);
    if(!closeup){
        vec2 impact=(a-vec2(.54,.449))*vec2(.932,.985);
        float d=length(impact)+.062*(g-.5)+.048*(cliff-.5)+.085*abs(impact.x);
        vec3 hollow=mix(vec3(.12,.123,.152),vec3(.282,.107,.042),smoothstep(.14,.206,d));
        hollow+=vec3(.52,.22,.09)*max(.0,cliff-.437)*smoothstep(.12,.19,d);
        float cut=1.-smoothstep(.194,.253,d);
        float imprint=fb(vec3(a*vec2(19.,41.),1.317));
        hollow*=.46+.87*imprint;
        hollow+=vec3(.85,.238,.043)*smoothstep(.5,.692,cliff)*smoothstep(.079,.18,d);
        vec3 basalt=vec3(.368,.303,.242)+vec3(.596,.582,.489)*(cliff-.431)+.143*(imprint-.582);
        sky14=mix(sky14,basalt,cut*(1.-smoothstep(.316,.368,a.y)));
        sky14=mix(sky14,vec3(.113,.105,.109)+.149*(imprint-.509),smoothstep(.239,.398,a.y+.19*(g-.41))*smoothstep(-.37,-.077,a.x));
        sky14=mix(sky14,hollow,(1.-smoothstep(.163,.197,d))*smoothstep(.061,.109,.487-a.y));
        for(int i=0;i<4;i++){
            float j=float(i);
            float u=d-.204-.056*j-.013*t;
            float arc=bell(u/(.0021+.0043*g))*(.12+.88*smoothstep(.062,.136,.546-a.y));
            sky14+=vec3(.583,.601,.639)*arc*smoothstep(.251,.523,cliff+.29*sin(11.*a.x+5.*j+3.*t));
        }
    }
    vec2 q=a;
    q-=vec2(.028*t,.027*t);
    vec2 bend=(ns(vec3(q*6.615,1.+t*.147)).xy-.5)*.039+(ns(vec3(q*19.,3.+.106*t)).xy-.5)*.013+(ns(vec3(q*57.,5.+.271*t)).xy-.5)*.004;
    vec3 b=sky14;
    if(!closeup){
        q+=bend*2.83;
        b=plume14(b,q,vec2(-.481,.305),vec2(.178,.234),.021,.025,-.24);
        b=plume14(b,q,vec2(-.393,.185),vec2(.109,.162),.099,.035,.14);
        b=plume14(b,q,vec2(-.809,.063),vec2(.129,.243),.035,.028,.1);
        b=plume14(b,q,vec2(-.619,.073),vec2(.205,.193),.0,.037,.04);
        b=plume14(b,q,vec2(-.087,.124),vec2(.16,.174),.0,.037,.23);
        b=plume14(b,q,vec2(.101,.07),vec2(.106,.133),.042,.028,.14);
        b=plume14(b,q,vec2(.904,.202),vec2(.164,.192),.0,.044,-.31);
        b=plume14(b,q,vec2(.776,.045),vec2(.128,.184),.03,.052,-.302);
        b=plume14(b,q,vec2(.627,-.049),vec2(.109,.087),.0,.083,-.05);
        b=plume14(b,q,vec2(.195,-.041),vec2(.204,.163),.085,.051,.16);
        b=plume14(b,q,vec2(.365,-.121),vec2(.151,.138),.023,.046,.15);
        b=plume14(b,q,vec2(-.225,-.021),vec2(.204,.185),.019,.057,-.089);
        b=plume14(b,q,vec2(-.095,-.079),vec2(.131,.134),.061,.083,.12);
        b=mix(b,vec3(.748,.704,.639)+.182*(g-.5),smoothstep(.067,.169,-a.y)*.941);
        vec2 f=a/vec2(.34-a.y,.34-a.y);
        vec3 v=vec3(f*vec2(9.,66.),.3);
        float sand=fb(v)+.34*(fb(v*3.1)-.5);
        vec3 soil=vec3(.781,.735,.612)+.84*(sand-.462)-.29*(1.-smoothstep(.218,.374,sand))-.12*cliff;
        vec2 feet=loc7(2,vec3(.0)) - vec2(.0,.144);
        soil*=1.-.56*bell(length((a-feet+vec2(.036,.0))*vec2(8.,99.)));
        soil+=.112*(smoothstep(.39,.47,sand+.193*(cliff-.553))-.61);
        b=mix(b,soil,smoothstep(.145,.188,-a.y+.019*(sand-.5)));
        vec2 ash=a*vec2(19.,21.)-vec2(t*.521,t*1.26);
        float h=n(vec3(floor(ash),9.));
        vec2 uv14=fract(ash)-.5;
        b+=vec3(.95,.59,.14)*(.198*bell(length(uv14)*3.)+bell(length(uv14)*15.))*smoothstep(.69,.777,h)*smoothstep(-.17,.149,a.y);
    }else{
        q+=bend*2.611;
        b=plume14(b,q,vec2(-.194,.255),vec2(.394,.359),.061,.08,-.271);
        b=plume14(b,q,vec2(-.445,-.094),vec2(.311,.423),.034,.083,-.231);
        b=plume14(b,q,vec2(-.732,-.294),vec2(.303,.289),.01,.073,-.24);
        b=plume14(b,q,vec2(.51,.266),vec2(.623,.531),.019,.07,.02);
        b=plume14(b,q,vec2(.721,-.085),vec2(.483,.422),.128,.113,.23);
        b=plume14(b,q,vec2(.849,-.272),vec2(.369,.432),.02,.061,.036);
        b=plume14(b,q,vec2(.531,-.441),vec2(.377,.372),.018,.067,-.068);
        b=mix(b,vec3(1.,.951,.891),.153+.37*smoothstep(.138,.503,-a.y));
    }
    vec2 drift=a-vec2(.03,.021)*t;
    float swirls=fb(vec3(drift*vec2(7.,11.)+1.1*bend,.132*t));
    float small=fb(vec3(drift*vec2(21.,30.)+.8*bend,.35*t));
    float lint=fb(vec3(drift*36.,.022*t));
    float edge=smoothstep(.362,.439,swirls+.311*(small-.54)+.145*(lint-.553));
    b+=vec3(1.,.997,1.02)*((.129*edge+.094*small+.039*lint-.163)+.041*(cliff-.471));
    return b;
}
vec3 smoke14(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=1454.&&shot!=1529.)return c;
    bool closeup=shot==1529.;
    float t=(source-shot)/30.;
    vec4 m=texture(colors,uv);
    if(m.a<.403||dist>18.)c=bank14(p,t,closeup);
    else{
        vec3 beauty=grade(m.rgb);
        c=mix(c,beauty,.48);
        if(!closeup && dist<2.)c=pow(max(c,.0),vec3(1.63,1.86,2.05));
        if(abs(m.a-.846)<.019){
            float core=smoothstep(.413,1.59,m.r);
            c=mix(grade(m.rgb)*.82+vec3(.064,.032,.008)*smoothstep(.018,.067,m.r),vec3(1.21,.834,.264),core)+.063*c;
        }
        if(closeup&&abs(m.a-.846)>.023){
            float warm=max(0.,m.r-m.b);
            float metalMask=smoothstep(.094,.257,warm)+.616*(1.-smoothstep(.055,.233,m.b));
            float cover=smoothstep(-.133,.193,p.x)*sat(metalMask+.486*smoothstep(-.28,-.12,p.y));
            vec3 darkened=pow(max(c,.0),vec3(1.913,2.36,2.669))*.732+vec3(1.,.71,.215)*smoothstep(.193,.639,warm);
            c=mix(c,darkened,cover);
            c+=vec3(.226,.201,.159)*(1.-smoothstep(-.32,-.123,p.y))*smoothstep(.127,.256,m.b);
        }
    }
    if(closeup){
        float f=source-1551.;
        vec2 z=p-vec2(-.497+.0065*f,-.079+.017*f);
        vec2 u=z+.122*(ns(vec3(z*9.,t*.63)).xy-.5)+.043*(ns(vec3(z*34.,t)).xy-.5);
        u.x-=.532*u.y;
        float vapor=length(u*vec2(5.211,6.37));
        vapor=min(vapor,length((u-vec2(.093,.051))*vec2(7.78,8.644)));
        vapor=min(vapor,length((u+vec2(.003,.23))*vec2(3.21,4.42)));
        float opacity=(1.-smoothstep(.512,1.361,vapor))*(.77+.316*fb(vec3(z*11.,t)));
        c=mix(c,vec3(.913,.91,.893)+.128*(fb(vec3(z*27.,t))-.46),opacity*smoothstep(-11.,-1.,f)*(1.-smoothstep(9.,29.,f)));
    }
    return c;
}
