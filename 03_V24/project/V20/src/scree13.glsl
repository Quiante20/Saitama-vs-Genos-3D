// Dust fronts have a moving envelope. Overlap curved slabs in the viewer's
// plane, shade their exposed caps and erode the silhouette in material space.
vec3 dustBank13(vec3 c,vec2 p,vec2 offset,vec2 scale,float phase,float seed,float amount,float light){
    if(amount<.002)return c;
    vec2 q=(p-offset)/scale;
    if(max(abs(q.x),abs(q.y))>1.77)return c;
    vec3 a=vec3(q*vec2(4.5,4.9)-vec2(phase*.58,phase*1.11),seed+phase*.41);
    vec4 v=ns(a);
    vec2 warp=(v.xy-.5)*.163+(ns(a*2.91+v.zyx).yz-.5)*.074;
    vec2 z=q+warp;
    float ed=fb(3.1*a+v.yzw)-.5;
    float best=-3.,shine=0.,rim=0.;
    for(int i=0;i<25;i++){
        float j=float(i),k=j+31.17*seed;
        vec3 s=fract(k*vec3(.618034,.75487766,.5698403));
        float b=j*2.39996+seed-.085*phase;
        float r=.98*sqrt(j/25.);
        vec2 core=vec2(cos(b),sin(b))*r;
        float rad=.31+.24*s.x+.13*cos(s.y*5.21+phase)+.12*(1.-r);
        vec2 d=(z-core)/rad;
        float e=1.-dot(d,d)+ed*.39;
        if(e<-.2)continue;
        float h=sqrt(max(.0,e));
        float depth=h*rad-.42*r*r+.12*s.y+min(.0,e)*2.;
        if(depth>best){
            best=depth;
            shine=.61*d.y-.41*d.x+.57*h+.27*z.y-.11*z.x+.21*(s.z-.5)+ed*.71;
            rim=(1.-smoothstep(.01,.13,h))*sat(.5-d.x*.51+d.y*.32);
        }
    }
    float edge=best+.27;
    float cover=.74*smoothstep(-.019,.01,edge)+.26*smoothstep(-.076,.18,edge);
    float lamp=.153+.273*smoothstep(-.33,.021,shine)+.17*smoothstep(.03,.24,shine)+.237*smoothstep(.364,.477,shine)+.164*sat(shine)+.247*rim;
    vec3 shadow=vec3(.268,.234,.223);
    vec3 smoke=mix(shadow,vec3(.972,.921,.833),lamp);
    smoke+=(ed*.096+.042*(v.w-.5));
    smoke=(.88*smoke+.047)*light;
    return mix(c,smoke,cover*amount);
}
// Delayed pressure wave running up the spall cone. Broken crests are torn
// from the outer envelope ahead of the darker aerated sediment.
vec3 crown13(vec3 c,vec2 v,float radius,float width,float age,float gain){
    float l=length(v);
    vec3 a=vec3(v/max(l,.01)*8.1,age*.71);
    float drift=fb(a),d=l-radius+(drift-.5)*width*1.93;
    float fine=fb(a*3.91+vec3(0.,0.,d*28.));
    float m=bell((d+.38*width)/width)*(.37+.53*drift);
    m+=bell(d/(.121*width+.001))*smoothstep(.184,.694,fine)*1.31;
    m+=bell((d-width*.46)/(.082*width+.001))*smoothstep(.48,.634,drift+.19*(fine-.5));
    return mix(c,vec3(1.018,.968,.838),sat(m*gain));
}
vec3 scree13(vec3 c,vec2 p,vec3 rd,float dist){
    float t=source;
    vec4 s=texture(colors,uv);
    bool man=s.a>.4;
    bool stone=s.a>.15&&!man;
    vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
    vec3 X=eye+rd*dist;
    if(shot==72.&&man){
        float k=.73*smoothstep(.32,.758,c.r)*(1.-smoothstep(-.16,.134,p.y))*smoothstep(84.,97.,t);
        c=mix(c,grade(s.rgb)*.94,k);
    }
    if(shot==72.&&!man){
        float a=smoothstep(76.,99.,t),b=smoothstep(78.,89.,t);
        c=dustBank13(c,p,vec2(-.151+.53*a,-.308+.411*a),vec2(.09+.513*a,.067+.472*a),.069*(t-76.),7.34,.829*b,.751);
        c=dustBank13(c,p,vec2(.087+.611*a,-.344+.228*a),vec2(.081+.341*a,.056+.357*a),.11*(t-78.),1.27,.72*b,.904);
        c=crown13(c,(p-vec2(-.29,-.301))*vec2(.91,3.41),.75*a,.043,.19*t,b*(1.-a)*.87);
    }
    if(shot==106.&&!man){
        float a=1.-smoothstep(114.,165.,t);
        c=dustBank13(c,p,vec2(.561,-.413+.008*(t-106.)),vec2(.67,.536),.028*(t-106.),1.59,a*.77,.928);
    }
    if(shot==477.&&!man){
        float a=smoothstep(477.,486.,t);
        float q=smoothstep(478.,485.,t);
        c=dustBank13(c,p,vec2(.434+.04*a,.141+.014*a),vec2(.016+.041*a,.045+.049*a),a,2.731,.57*(1.-.53*a),.901);
        c=dustBank13(c,p,vec2(.32+.12*a,.092),vec2(.08+.147*a,.019+.04*a),a*1.5,6.711,.38,.881);
        c=crown13(c,(p-vec2(.112,.103))*vec2(1.05,1.),.05+.276*q,.026,a,q*.81);
        c*=.68+.32*(1.-smoothstep(.021,.213,p.y-.069*p.x));
    }
    if(shot==486.&&!man){
        float h=window(t,486.,490.,496.,502.)+.76*window(t,521.,529.,533.,535.);
        float u=t<508.?t-486.:t-523.;
        float a=smoothstep(0.,9.,u);
        vec2 d=p-vec2(-.42+.036*u,-.146);
        c=dustBank13(c,p,vec2(.08,-.56+.092*h),vec2(1.08,.219+.112*h),.11*t,1.412,.66*h,1.11);
        c=dustBank13(c,p,vec2(.84,.041),vec2(.293,.55),.067*t,3.82,.63*h,.964);
        c=crown13(c,d*vec2(.84,1.46),a*1.31,.082,.16*u,h);
    }
    if(shot==750.&&!man){
        float a=smoothstep(798.,814.,t);
        vec2 o=vec2(-.235+.083*a,-.35+.039*a);
        vec2 d=p-o;
        float r=length(d);
        c=mix(c,c*vec3(.92,.909,.86),.81);
        if(a>.01){
            c=crown13(c,d,.701*a,.032,.041*t,.85);
            c=crown13(c,d,.877*a,.062,.21*t,.83);
            float b=fb(vec3(d*12.,a*2.));
            c=mix(c,vec3(.99,.74,.185),.69*(1.-smoothstep(.22*a,.36*a,r+.087*(b-.5))));
        }
    }
    if(shot==910.||shot==941.||shot==989.||shot==2058.||shot==2069.||shot==2351.){
        if(!man){
            vec3 w=vec3(X*vec3(3.21,3.21,5.57));
            float lit=sat(.44+.67*dot(N,normalize(vec3(-.51,-.3,.78))));
            float grit=rock(w)+.38*(fb(w*4.2)-.5);
            float stoneLight=.53+.94*lit+.32*smoothstep(.59,.687,grit);
            vec3 ash=vec3(.498,.418,.34)*(.39+.769*grit)*stoneLight;
            ash+=vec3(.181,.167,.149)*smoothstep(.73,.94,lit);
            if(stone)c=mix(c,ash,.759);
            else if(dist<120.&&rd.z<.1)c=mix(c,ash*.653,.44);
            if(shot==910.){
                float a=smoothstep(909.,932.,t);
                vec2 v=p-vec2(.0,.046);
                float r=length(v),b=fb(vec3(v*26.,a));
                float seam=abs(fract(atan(v.y,v.x)*2.06901+b*.26)-.5);
                float split=(1.-smoothstep(.0,.024,seam))*smoothstep(.12,.18,r)*(1.-smoothstep(.42,.68,r));
                c*=1.-.49*split*a;
                float th=atan(v.y,v.x)*.95492965;
                float electric=abs(fract(th+.12*b+.046*fb(vec3(v*107.,.21*t)))-.51);
                float k=window(t,911.,914.,919.,925.)*(1.-smoothstep(.17,.41,r-.27*a));
                c+=vec3(.381,.489,.973)*k*(bell(electric/.014)+.311*bell(electric/.063));
                c=crown13(c,v,.659*a,.047,a,.65*a);
                c=crown13(c,v,.447*a,.023,a,.89*a);
                c=mix(c,vec3(.112,.087,.078)*(.74+.63*b),.76*(1.-smoothstep(.128*a,.193*a+.01,r+.067*(b-.5))));
            }
            if(shot==941.){
                float a=smoothstep(941.,970.,t),b=smoothstep(941.,958.,t);
                float h=-.44+.729*a+.619*smoothstep(961.,986.,t);
                vec2 v=p-vec2(-.033,-.459);
                float y=sat((p.y+.447)/(h+.51));
                v.x-=.017*sin(9.*y)-.073*y;
                float d=length(vec2(v.x,max(.0,p.y-h)))-(.099+.249*a)*(.75+.34*y);
                float n1=fb(vec3(v*vec2(17.,6.),33.)-vec3(.0,3.8*a,a));
                float crest=d+(n1-.5)*.117;
                vec3 wall=mix(vec3(.41,.351,.313),vec3(.93,.878,.784),smoothstep(-.013,.033,sin(y*12.+a*4.-v.x*4.)*.082-.242*v.x+n1-.443));
                wall=mix(vec3(.529,.468,.427),vec3(.876,.816,.716),smoothstep(-.129,.114,sin(y*12.+a*4.-v.x*4.)*.096-.28*v.x+n1-.443));
                float mask=(1.-smoothstep(-.03,.023,crest))*smoothstep(-.508,-.256,p.y)*smoothstep(941.,946.,t);
                if(stone&&p.y<-.154)mask*=.16;
                c=mix(c,wall,mask*.91);
                c=dustBank13(c,p,vec2(.027,h*.923),vec2(.081+.294*a,.09+.249*a),a*2.1,4.41,.798*smoothstep(941.,949.,t),.937);
                c=dustBank13(c,p,vec2(-.01,-.419),vec2(.186+.563*b,.046+.152*b),b*1.61,6.7,(stone?.4:.838)*b,.89);
                vec2 ring=(p-vec2(.005,-.101+.582*smoothstep(941.,954.,t)))*vec2(.98,3.81);
                ring.y-=ring.x*.64;
                float k=window(t,941.,944.,952.,958.);
                c=crown13(c,ring,.156+.533*b,.082,a,k);
                c+=vec3(.524,.71,1.693)*k*bell((length(ring)-.156-.533*b)/.039);
                float q=p.x-.153*p.y;
                vec3 electric=vec3(.0);
                for(int j=0;j<2;j++){
                    float x0=(j==0?-1.:1.)*(.164+.45*b);
                    float arc=q-x0-.072*(fb(vec3(p.y*17.,t*.216,float(j)*13.))-.5);
                    electric+=vec3(.401,.586,1.28)*(bell(arc/.004)+.43*bell(arc/.019));
                }
                c+=electric*k*window(p.y,-.46,-.24,-.13+.516*b,-.067+.589*b);
                float fly=smoothstep(962.,986.,t);
                
                float terrain=fb(vec3(p*vec2(6.,5.),.017*t));
                if(!stone)c*=.67+.33*(1.-smoothstep(.03,.268,p.y-.091*p.x));
                if(fly>.001){
                    c=dustBank13(c,p,vec2(.0,-.36+.56*fly),vec2(.281+1.*fly,.133+.351*fly),fly*1.65,3.344,.87*fly,.864);
                    // Three expanding crowns are broken into points by separate shear layers.
                    for(int j=0;j<3;j++){
                        float f=float(j);
                        float h=sat((t-963.-f*3.69)/18.4);
                        float qu=p.x+.43*h*(p.x-.19*f);
                        float rip=n(vec3(63.*qu,12.3*f,6.6+h*.622));
                        float r2=n(vec3(181.*qu,.182*f,8.6*h));
                        float lip=-.437+.978*h-.114*abs(qu)-.208*f+.151*(rip-.5)+.082*(r2-.5)+.341*(terrain-.5);
                        float band=lip-p.y+.116*p.x;
                        float k=smoothstep(-.024,.024,band)*smoothstep(.0,.3,h);
                        float fold=smoothstep(.064,.158,band+.062*(rip-.5)+.113*(terrain-.5));
                        vec3 line=mix(vec3(.939,.874,.768),vec3(.509,.462,.42),fold);
                        c=mix(c,line*(.672+.46*terrain),k*(.714+.18*rip)*(stone?.57:1.)*(1.-.363*smoothstep(981.,989.,t)));
                    }
                    c=grit9(c,p,t*.012,47.3,29,.73*fly,vec2(-.115,.685),.613);
                }
            }
            if(shot==989.)c=dustBank13(c,p,vec2(.0,.131),vec2(1.15,.81),.151*(t-989.),14.78,.731,.843);
            if(shot==2058.||shot==2069.){
                float a=smoothstep(2059.,2084.,t);
                c=mix(c,vec3(dot(c,vec3(.38,.53,.09)))*vec3(1.,.942,.879),.638);
                c=dustBank13(c,p,vec2(-.213,.71*a-.469),vec2(.55,.391),2.*a,6.43,.497,.866);
                c=dustBank13(c,p,vec2(.317,.86*a-.459),vec2(.591,.311),1.97*a,8.7,.64,.79);
                c=grit9(c,p,.013*t,14.159,25,.85*a,vec2(-.28,.691),.948);
            }
            if(shot==2351.){
                float a=(t-2351.)/60.;
                c=dustBank13(c,p,vec2(-.36,-.56+.18*a),vec2(.546,.321),1.112*a,4.188,.73,.93);
                c=grit9(c,p,.009*t,13.637,29,.85,vec2(.162,-.491),.92);
            }
        }
    }
    if(shot==1787.&&!man){
        float a=1.-smoothstep(1802.,1829.,t);
        c=dustBank13(c,p,vec2(-.947,.266+.133*(1.-a)),vec2(.432,.54),.013*t,2.22,.91*a,.263);
    }
    if(shot==1886.){
        float a=(t-1886.)/15.;
        if(stone){
            float hot=smoothstep(.065,.76,s.r);
            vec3 base=vec3(.049,.039,.052)+vec3(.068,.045,.036)*sat(dot(N,sun));
            float bottom=sat(-dot(N,basis[1]));
            c=mix(base+.154*c,grade(s.rgb)*vec3(1.06,.81,.76),hot);
            float patina=fb(X*18.);
            c+=vec3(.243,.056,.017)*bottom*bottom+vec3(.163,.099,.052)*patina*patina;
            c+=vec3(.284,.063,.013)*bell((p.y-.14*p.x+.41)/.17);
        }else{
            vec2 v=p*vec2(1.,2.69);
            float b=fb(vec3(v*vec2(8.,10.),4.72)-vec3(.0,.398*a,a));
            float h=p.y-.142*p.x+.139*(b-.5);
            float glow=bell((h+.45)/.211);
            float lava=smoothstep(.431,.68,b+.148*fb(vec3(v*59.,.14*t)));
            vec3 basalt=vec3(.098,.026,.018)+vec3(.972,.138,.006)*lava+vec3(.593,.53,.156)*pow(lava,5.);
            c*=vec3(.571,.493,.51);
            c=mix(c,basalt,1.-smoothstep(-.309,-.24,h));
            c+=vec3(.319,.048,.012)*glow;
            c=grit9(c,p,.018*t,157.6,68,.94,vec2(.226,.666),.341);
        }
    }
    if(shot==1929.&&!man){
        float a=smoothstep(1929.,1951.,t);
        float k=window(t,1929.,1934.,1955.,1966.);
        vec2 v=p+vec2(.0,.651-.082*a);
        c=crown13(c,v*vec2(.63,1.21),.928-.08*a,.018,.023*t,k);
        c=crown13(c,v*vec2(.74,1.11),.935-.09*a,.031,.038*t,k*.74);
    }
    if(shot==2020.&&!man){
        float a=smoothstep(2019.,2033.,t),b=smoothstep(2039.,2056.,t);
        vec2 v=p-vec2(.0,-.064);
        float r=length(v);
        float l=fb(vec3(v*vec2(12.,27.),2.+.39*a));
        float ring=r+.041*(l-.5);
        vec3 earth=mix(vec3(.256,.203,.151),vec3(.721,.638,.497),l);
        float crack=abs(fract(atan(v.y,v.x)*2.87+.18*l)-.5);
        earth*=1.-.55*(1.-smoothstep(.006,.026,crack))*smoothstep(.12,.23,r)*(1.-smoothstep(.28,.49,r));
        c=mix(c,earth,.48);
        c=dustBank13(c,p,vec2(.0,-.01+.26*a),vec2(.48,.93),a*2.,3.44,.84*(1.-a),.799);
        c*=1.-bell((ring-.238*b)/.041)*.741*b;
        c=crown13(c,v*vec2(.91,1.52),.146+.507*b,.035,.14*t,.859*b);
        c=dustBank13(c,p,vec2(.0,.018+.21*b),vec2(.161+.129*b,.183+.331*b),b*2.,1.227,.87*b,1.054);
    }
    if(shot==2148.&&!man){
        float a=smoothstep(2148.,2175.,t);
        vec2 v=p*vec2(.88,1.);
        float r=length(v);
        vec3 wt=vec3(v*13./(.73+a),t*.026);
        float grit=rock(wt*1.23);
        float light=.5+.29*smoothstep(.212,.699,grit)+.24*fb(wt*2.8);
        vec3 ash=vec3(.436,.354,.287)*(.38+.89*grit)*light;
        c=mix(c,ash,.68);
        c=dustBank13(c,p,vec2(.092,.0),vec2(.12+1.15*a,.091+.963*a),a*1.32,4.37,.95,.892);
        c=dustBank13(c,p,vec2(-.179,.07),vec2(.03+.69*a,.05+.59*a),a*1.86,7.641,.94,.973);
        c=crown13(c,v,.068+.661*a,.034,a,.65);
        c=grit9(c,p,.012*t,8.59,103,.978,vec2(-.079,.887),.832);
    }
    if(shot==2178.&&!man&&!stone){
        c=max(c,vec3(.122,.093,.082));
        float a=smoothstep(2178.,2229.,t);
        float b=fb(vec3(.96*p.x+.168*t,14.*(p.y+.172*p.x),1.1));
        float mask=bell((p.y+.181*p.x+.115+.07*sin(t*.49))/.216);
        c=mix(c,vec3(.959,.892,.81),mask*(.11+.43*a)*smoothstep(.28,.561,b));
    }
    if(shot==2260.&&!man){
        float a=smoothstep(2260.,2282.,t),u=(t-2260.)/51.;
        if(!stone){
            vec3 a1=vec3(p*7.71,8.1)+vec3(.57,-.01,.19)*u;
            c=mix(c,vec3(.454,.389,.328)*(.28+1.19*rock(a1)+.361*fb(a1*4.5)),.59);
            c=dustBank13(c,p,vec2(.812-.34*a,.12*u),vec2(.21+.64*a,.13+.51*a),2.3*u,1.9,.986,.934);
            c=dustBank13(c,p,vec2(-.071-.68*u,-.52+.264*a),vec2(.089+.516*a,.04+.514*a),2.4*u,3.76,.949,.873);
            c=dustBank13(c,p,vec2(.434-.62*u,-.162+.38*u),vec2(.567,.627),2.7*u,7.352,.95*a,.945);
        }else{
            c=mix(c,vec3(.056,.041,.036)+vec3(.221,.171,.139)*pow(sat(dot(N,sun)),2.),.84);
        }
        c=grit9(c,p,.014*t,31.92,38,.946,vec2(-.437,.594),.594);
    }
    if(shot==2312.&&!man){
        float u=smoothstep(2312.,2347.,t);
        c=dustBank13(c,p,vec2(-.544-.65*u,.073),vec2(.86,.83),1.31*u,14.14,.832,.984);
    }
    if(shot==2788.){
        float a=window(t,2793.,2796.,2798.1,2803.6);
        vec3 flare=vec3(.0);
        for(int i=0;i<2;i++){
            float side=i==0?-1.:1.;
            vec2 d=p-loc7(i==0?34:25,vec3(.0));
            float v=d.x-side*(.029+.083*d.y)+.127*d.y;
            float strip=fb(vec3(v*94.,4.*d.y-.51*t,24.1+side));
            float rad=(.021+.056*a)*(.66+.54*strip);
            float u=abs(v)/rad;
            float h=smoothstep(-.063,.047,d.y)*a;
            flare+=vec3(1.29,.427,.011)*h*(1.-smoothstep(.64,1.44,u));
            flare+=vec3(.962,.899,.634)*h*(1.-smoothstep(.31,.718,u));
            flare+=vec3(.419,.128,.016)*a*bell(length(d*vec2(1.,.48))/.17);
        }
        c+=flare*(man?.124:1.);
        if(!man&&t>2796.6){
            float k=window(t,2796.6,2798.,2803.,2811.);
            c=grit9(c,p,(t-2797.)*.023,41.51,24,.864*k,vec2(-.231,.874),1.25);
        }
    }
    if(shot==2788.&&!man){
        float u=smoothstep(2794.,2814.,t);
        c=dustBank13(c,p,vec2(-.514,-.537+.102*u),vec2(.34,.188),2.21*u,1.34,.91*u,1.01);
        c=dustBank13(c,p,vec2(.471,-.516+.11*u),vec2(.339,.221),2.*u,4.91,.91*u,.966);
    }
    if(shot==3262.&&!man){
        float a=smoothstep(3262.,3284.,t),u=(t-3262.)/54.;
        c=dustBank13(c,p,vec2(-.496-.215*u,-.348+.293*a),vec2(.172+.36*a,.142+.321*a),1.104*u,4.85,.979*a,.993);
        c=dustBank13(c,p,vec2(-.604-.261*u,-.363+.13*a),vec2(.304+.25*a,.129+.175*a),2.4*u,1.42,.922*a,.921);
        c=grit9(c,p,.008*t,12.23,19,.92*a*(1.-u),vec2(-.487,.871),.767);
    }
    return c;
}
