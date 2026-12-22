// Lopsided grain-edged smoke, vertical tearing through the cracks.
float chipsLip14(float x,float tf,float i){
    float m=x*26.1+i*76.7;
    float f=fract(tf*.61);
    float u=floor(tf*.61);f=f*f*(3.-2.*f);
    float t=.0;
    for(int j=0;j<3;j++){
        float seed=i+float(j)*7.11;
        float w=m*(.38+.491*float(j))+1.22*noise2d(vec2(floor(6.82*x+i),seed));
        float lo=noise2d(vec2(seed,floor(w)));
        float hi=noise2d(vec2(seed,floor(w)+1.));
        float a=noise2d(vec2(u,floor(w)+i));
        float b=noise2d(vec2(u+1.,floor(w)+i));
        float tri=1.-abs(fract(w)-.486)*2.;
        t+=(.62*mix(lo,hi,fract(w))+.67*mix(a,b,f)*tri+.127*tri)/3.;
    }
    return t;
}
float airSpark14(vec2 d,vec2 a,vec2 b,float seed,float tf,float w){
    vec2 v=b-a;
    float h=sat(dot(d-a,v)/dot(v,v));
    float k=length(v);
    vec2 offset=vec2(-v.y,v.x)/k;
    float ext=(n(vec3(h*k*11.,seed,tf*.27))-.5)*.106+(n(vec3(h*k*43.,seed,tf*.43))-.5)*.038;
    float r=length(d-a-v*h-offset*ext);
    float jitter=fb(vec3(d*23.,seed+.398*tf));
    return bell(r/w)*.937+.871*bell(r/(w*3.2))*jitter+bell(r/(w*7.71))*.172;
}
vec3 frontSpray14(vec3 c,vec2 p,float tf,float rise,float k,float tn){
    float wr=fb(vec3(p*vec2(11.,4.),tf*.1196+tn));
    float shadow=wr*.151-.081;
    float h=rise+.227*(chipsLip14(p.x+.171*shadow,tf*.84,tn)-.531)+1.36*shadow+.049*(fb(vec3(p*24.,tn+.11*tf))-.5);
    float q=h-p.y+.07*(noise2d(vec2(floor(p.x*17.34),tn))-.5);
    float mask=smoothstep(-.006,.004,q)*(1.-smoothstep(.185,.319,q));
    float shade=smoothstep(.037,.053,q+.46*shadow+.057*(wr-.56));
    vec3 hue=mix(vec3(.893,.842,.724),vec3(.534,.507,.438),shade)*(.839+.226*wr);
    return mix(c,hue,k*mask);
}
vec3 fault14(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=910.&&shot!=941.&&shot!=989.)return c;
    float f=source;
    vec4 s=texture(colors,uv);
    bool rock14=abs(s.a-.295)<.001,chip14=abs(s.a-.289)<.001,actor=s.a>.35;
    vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
    vec3 X=eye+rd*dist;
    vec2 dx=vec2(.00125,0.),dy=vec2(.0,.00222);
    float edge=.0;
    float z=toDist(texture(depth,uv).r);
    if(rock14||chip14){
        for(int i=0;i<4;i++){
            vec2 h=uv+(i<2?dx:dy)*(i%2==0?1.:-1.);
            float delta=abs(toDist(texture(depth,h).r)-z);
            float crease=dot(N,texture(normalBuffer,h).xyz*2.-1.);
            edge=max(edge,max(1.-smoothstep(.21,.491,crease),smoothstep(.077,.304,delta)));
        }
        c=s.rgb*(1.-.697*edge);
        c+=.054*(fb(27.*X)-.5);
    }else if(actor)c=grade(s.rgb);
    else c=vec3(.112,.096,.071);
    float t=f-910.;
    if(f>=930.&&f<943.){
        float k=smoothstep(929.,935.,f);
        vec2 h=p*vec2(1.,.74);
        float puff=fb(vec3(h*vec2(7.,3.71),f*.032));
        float crest=length(h*vec2(.754,1.19))-.179*k+.134*(puff-.5)+.224*(chipsLip14(p.x,t*.63,61.)-.524);
        float shield=bell((crest-.462*k)/.136);
        vec3 smoked=mix(vec3(.536,.514,.492),vec3(.872,.826,.731),smoothstep(.27,.412,shield+.137*puff));
        smoked*=.886+.209*puff;
        if(chip14)return c*1.041;
        c=mix(c,smoked,smoothstep(.0,.04,k+.223-crest));
        c=frontSpray14(c,p,f,-.37+.49*k+.163*sin(p.x*4.2),.59*(1.-smoothstep(936.,941.,f)),37.);
        return c;
    }
    if(shot==910.){
        float a=smoothstep(911.,915.,f);
        vec2 h=p+vec2(-.053,.054);
        float spray=0.;
        if(!actor&&!chip14){
            float coarse=fb(vec3(X.xy*1.35,14.1));
            float fine=fb(vec3(X.xy*19.,17.));
            if(a<1.){coarse=fb(vec3(p*7.,14.1));fine=fb(vec3(p*43.,17.));}
            c*=.471+.358*coarse+.093*fine;
            c=mix(vec3(.674,.621,.523)*(.62+.611*coarse+.131*fine),c,.012+.988*a);
            c*=1.-.62*bell(length((p-vec2(.065,-.189))*vec2(3.41,11.3)))*(1.-a);
            float rib=chipsLip14(p.x,t*.351,7.);
            float whisker=chipsLip14(p.x,t*.32,4.86);
            float lift=.0+.206*pow(max(.0,rib),1.729)+.081*whisker;
            float s0=texture(normalBuffer,uv).w,prev=z;
            for(int i=1;i<=14;i++){
                float l=float(i)/14.;
                vec2 q=uv-vec2((whisker-.5)*.071*l+.011*sin(7.42*l+23.*p.y),l*lift);
                float z1=toDist(texture(depth,q).r);
                float seed=texture(normalBuffer,q).w;
                float mask=smoothstep(.11,.36,abs(z1-prev));
                mask*=smoothstep(.042,.094,abs(s0-seed))*(1.-smoothstep(.3,.391,texture(colors,q).a));
                float key=smoothstep(.112,.398,seed+rib*.319);
                spray=max(spray,mask*key*(1.-smoothstep(.123,.907,l)));
                prev=z1;s0=seed;
            }
            float raw=fb(vec3(p*vec2(13.,21.),f*.031));
            float g=smoothstep(.096,.214,spray);
            vec3 ty=mix(vec3(.569,.53,.458),vec3(.848,.812,.718),1.-smoothstep(.166,.57,spray+.347*(raw-.56)));
            c=mix(c,ty,a*.72*g);
            float wave=length(h*vec2(.86,1.36));
            float tier=wave-.056*t+.193*(raw-.52)+.094*(whisker-.49);
            float breath=bell(tier/.088)+.57*bell((tier-.191)/.088);
            float plume=fb(vec3(p*vec2(10.,7.)+vec2(.0,-.27*t),.16*t));
            float vtx=window(t,1.3,4.1,12.,16.);
            c=mix(c,mix(vec3(.512,.481,.421),vec3(.903,.884,.822),smoothstep(.263,.548,raw+.417*plume-.13)),vtx*sat(.449*breath+.36*spray+.36*smoothstep(.556,.688,plume+.13*(raw-.384))));
            float rr=length(h*vec2(.91,1.41));
            float shock=t*.123+.061*raw;
            c+=vec3(.228,.204,.154)*bell((rr-shock)/.062)*window(t,1.,3.,6.,8.);
        }else if(actor){
            c=mix(c,vec3(.821,.749,.647),.157);
        }
        float impact=window(t,-.5,.5,3.1,5.);
        float h0=fb(vec3(p*vec2(5.,6.),.15*t));
        float light=1.-smoothstep(.057,.272,abs(p.y-.017+.243*p.x)+.321*(h0-.5));
        c+=vec3(.553,.46,.011)*light*impact*(1.-smoothstep(-.551,.006,p.x));
        float spar=0.;
        if(t<14.){
            float g=window(t,2.27,4.28,7.,10.1)+.477*window(t,12.,12.6,13.5,14.);
            for(int i=0;i<11;i++){
                float x=float(i);
                float th=6.283*x/11.+.072*sin(x*5.3+.57*t);
                vec2 u=vec2(cos(th),sin(th)*.63);
                vec2 start=vec2(.088,-.051)+(.069+.056*t)*u;
                vec2 next=vec2(.088,-.051)+(.191+.039*t)*vec2(cos(th+.577),.63*sin(th+.577));
                spar+=airSpark14(p,start,next,x*27.,t,.0057)*g;
                if(i%2==0)spar+=airSpark14(p,start,1.365*u,x*13.,t,.0064)*g;
            }
            spar+=airSpark14(p,vec2(.144,-.067),vec2(.154,.604),72.,t,.011)*(1.-smoothstep(8.,10.,t));
            spar+=airSpark14(p,vec2(.12,-.043),vec2(.04,.613),49.,t,.018)*impact;
            float pulse=fb(vec3(p*vec2(21.,14.),t*.197));
            c+=vec3(.234,.297,.516)*min(spar,1.39)*(.277+.482*pulse);
            c+=vec3(.143,.187,.511)*g*bell((length(h)-.411)/.31)*smoothstep(.48,.78,pulse);
            float w=fb(vec3(p*vec2(6.,8.)-vec2(.0,.14*t),13.));
            float rr=length((p-vec2(.03,-.073))*vec2(.87,1.42));
            float tear=rr+.137*(w-.54)+.044*(fb(vec3(p*24.,.17*t))-.4);
            float tide=bell((tear-.161-.03*t)/.069)+.748*bell((tear-.288-.04*t)/.062);
            vec3 fume=mix(vec3(.421,.398,.359),vec3(.825,.791,.737),smoothstep(.296,.547,w));
            c=mix(c,fume,sat(tide*.683*window(t,1.,5.,10.,15.)));
            c+=vec3(.374,.411,.663)*g*bell((tear-.321)/.067)*smoothstep(.421,.636,w);
            c*=vec3(.813,.815,.837);
            c+=vec3(.891,.829,.828)*impact*bell(length(p-vec2(.111,.132))/.264)*h0;
        }
        if(!chip14&&t>3.){
            float rr0=length((p-vec2(.04,-.032))*vec2(.816,1.26));
            float roll=fb(vec3(p*vec2(8.,12.)-vec2(.077*t,.141*t),.063*t));
            float bend=fb(vec3(p*vec2(17.,27.),.347*t));
            float inner=rr0+.136*(roll-.5)+.047*(bend-.494);
            float pen=1.-smoothstep(.034,.058,abs(inner-.331-.0121*t));
            vec3 hue=mix(vec3(.411,.379,.316),vec3(.839,.793,.704),smoothstep(.392,.53,roll+.239*(bend-.491)));
            c=mix(c,hue,pen*.551*window(t,4.,9.,19.,24.));
            float energy=window(t,2.,4.,8.,11.);
            c+=vec3(.448,.527,.783)*energy*airSpark14(p,vec2(.151,-.062),vec2(.114,.629),72.,t,.008);
        }
        if(!chip14&&t>4.)c=grit9(c,p,t*.019,23.89,72,.858*smoothstep(3.,16.,t),vec2(-.01,.68),.437);
        return c;
    }
    if(shot==941.){
        float age=f-943.;
        float blow=smoothstep(943.,966.,f);
        float h=smoothstep(944.,954.,f);
        vec2 v=p;
        v.y-=.144*v.x;
        float rough=fb(vec3(p*7.31,f*.004));
        if(!rock14){
            vec3 wall=vec3(.074,.086,.102)+vec3(.11,.095,.082)*rock(vec3(p*vec2(14.,2.),57.));
            float margin=v.y-(.329+.124*v.x+.184*(rough-.5));
            vec3 sky=mix(vec3(.179,.284,.512),vec3(.897,.943,.996),smoothstep(.468,.632,rough+.021-p.x*.052));
            c=mix(wall,sky,smoothstep(.011,.019,margin));
            c+=vec3(.153,.213,.094)*bell(margin/.019);
        }
        float above=smoothstep(946.,956.,f);
        float orbit=(age-2.)*.058;
        vec2 q=v-vec2(.01,.083+.171*h);
        float radius=.244+.468*h+.24*blow;
        float dist0=length(q*vec2(1.,3.32));
        float skirt=window(dist0,.51*radius,.58*radius,.946*radius,radius);
        vec3 halo=vec3(.785,.796,.943)*(.736+.24*q.x/radius+.21*bell((dist0-radius*.931)/.113));
        float lp=1.-smoothstep(950.,966.,f);
        if(!rock14){
            c=mix(c,halo,skirt*lp);
            c+=vec3(.165,.226,.465)*bell((dist0-radius*.854)/.104)*lp;
            float bolt=.0;
            for(int j=0;j<2;j++){
                float side=j==0?-1.:1.;
                float x=side*(radius*.986-.031);
                float amp=1.-smoothstep(952.,957.,f)+window(f,959.,960.,966.,969.);
                bolt+=amp*.683*airSpark14(v,vec2(x,.106+.196*h),vec2(x+.027,-.683),side*7.1,age,.006);
                bolt+=amp*airSpark14(v,vec2(x,.086+.184*h),vec2(x+.082,-.34),side*27.1,age,.002);
            }
            c+=vec3(.596,.683,1.41)*bolt;
            float reach=.216+.535*smoothstep(946.,955.,f)+.254*blow;
            float peak=-.513+reach;
            vec2 z1=v-vec2(.093-.083*blow,peak);
            float tear=chipsLip14(v.x,age*.36,13.);
            float width=.113+.108*h+.076*blow+.158*max(.0,-v.y)+.011*sin(v.y*12.);
            z1.x+=v.y*.057;
            float d=length(vec2(z1.x,max(z1.y+.46*width,.0)*1.05))-width;
            d+=.031*(rough-.51)+.061*(tear-.551);
            float top=1.-smoothstep(-.008,.005,d);
            float l=(v.x+.05+.083*blow)/width;
            float twist=fb(vec3(v*vec2(8.,11.),17.+age*.018));
            float shade=.317+.624*smoothstep(-.67,-.21,l+.571*(rough-.5));
            float layer=z1.y-.268*l+.181*l*l+.12*(twist-.56)+.419;
            float pattern=sin(layer*18.+.146*age);
            shade=mix(shade,.476,smoothstep(.545,.806,pattern)*(1.-smoothstep(.0,.6,l))*.79);
            vec3 cloud=mix(vec3(.293,.258,.231),vec3(.949,.901,.828),shade);
            cloud+=.057*(twist-.5)+.082*smoothstep(-.036,.01,d);
            c=mix(c,cloud,top);
            float dim=window(f,943.,944.,960.,967.);
            for(int i=0;i<48;i++){
                float j=float(i);
                float ang=j*2.3999+.19*blow;
                vec2 a=vec2(cos(ang)*(.237+.681*h),-.127+.281*h+.068*sin(ang));
                a.y+=.04*fract(j*.193)+.071*blow;
                float size0=.005+.021*fract(j*.6714)*(1.-.788*h);
                vec2 d=v-a;
                float r=max(abs(d.x+.37*d.y),abs(d.y-.23*d.x))/size0;
                c=mix(c,vec3(.167,.153,.133)+smoothstep(.0,.21,d.y/size0)*.437,dim*(1.-smoothstep(.651,1.02,r)));
            }
        }
        float front=smoothstep(968.4,980.,f);
        float base=-.42+.893*front-.389*abs(v.x*.19+.27);
        float fold=front*.378*sin(v.x*2.376+31.3)*.263;
        base+=fold+.124*(rough-.5);
        c=frontSpray14(c,v,age*.7,base,front*(rock14?.49:1.),14.);
        c=frontSpray14(c,v,age*.541,-.574+front*.432+.127*sin(v.x*4.62+1.388)+.224*(rough-.5),front*(rock14?.84:.99),8.);
        c=frontSpray14(c,v,age*.764,-.681+.538*front+.155*sin(v.x*3.761-1.36)+.25*(rough-.5),front*.94,24.);
        if(front>.0)c=grit9(c,p,f*.008,71.28,24,.74*front,vec2(.14,.831),.418);
        return c;
    }
    vec2 v=p;
    float age=(f-989.)/10.;
    v.x+=v.y*.353-age*.137;
    float r=fb(vec3(v*vec2(6.,1.46)-vec2(.0,age*.981),.7));
    float edge0=fb(vec3(v*vec2(3.66,6.19)-vec2(.0,age*3.73),7.1));
    vec3 smoked=mix(vec3(.172,.153,.133),vec3(.847,.796,.689),smoothstep(.363,.811,r+.218*v.x+.221*v.y));
    c=mix(smoked,smoked*.633,smoothstep(.436,.592,edge0)*smoothstep(.166,.62,age));
    c+=.061*(fb(vec3(v*vec2(177.,1.72),age*2.))-.5);
    c=grit9(c,p,age*.47,31.7,8,.59,vec2(-.41,1.08),1.31);
    return c;
}
