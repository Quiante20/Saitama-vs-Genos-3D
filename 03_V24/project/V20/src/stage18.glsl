// 60 Hz retakes. Projection and trail samples come from pursuit18.
vec3 streak18(vec3 c,vec2 p,bool body){
    float t=source;
    float rise=smoothstep(1946.,1961.,t);
    if(!body){
        vec3 sand=vec3(.74,.673,.55);
        float sandy=fb(vec3(p*vec2(12.,46.),t*.083));
        float value=dot(c,vec3(.3,.54,.16));
        float flood=1.-smoothstep(1938.,1950.,t);
        float terraces=fb(vec3(6.*p.x,46.*p.y+t*.33,4.))+ .42*rock(vec3(p*vec2(31.,109.),t*.09));
        c=mix(c,sand*(.39+.71*terraces),flood*.94);
        value=mix(value,.39+.71*terraces,flood);
        c=mix(c,sand*(.41+.63*value+.44*sandy),.79*(1.-rise));
        c=mix(c,c*vec3(.66,.71,.91),rise*.58);
    }
    float rough=fb(vec3(p*vec2(24.,31.),t*.063));
    for(int j=0;j<2;j++){
        float best=9.,at=0.,side=0.;
        for(int i=0;i<51;i++){
            vec4 a=flight[52*j+i],b=flight[52*j+i+1];
            vec2 v=b.xy-a.xy;
            float s=clamp(dot(p-a.xy,v)/max(.0000001,dot(v,v)),0.,1.);
            vec2 r=p-a.xy-v*s;
            float age=(float(i)+s)/51.;
            float wide=(.010+.07*age)*(1.-.69*rise);
            wide+=.021*(1.-smoothstep(1929.,1936.,t));
            float d=length(r)/(wide*(.66+.71*rough));
            if(d<best){best=d;at=age;side=dot(r,normalize(vec2(-v.y,v.x)+.000001));}
        }
        float braid=fb(vec3(16.*p+vec2(.071*t,-.054*t),at*2.4));
        float swirl=fb(vec3(47.*p+vec2(.083*t,-.077*t),at*4.1));
        float fray=.54*rough+.27*braid+.19*swirl;
        float v=(1.-smoothstep(.10,1.46,best+2.3*(.47-fray)))*window(at,.0,.026,.47,1.);
        v*=mix(.97,.19+.65*smoothstep(.34,.61,fray),smoothstep(.02,.27,at));
        vec3 dust=mix(vec3(.64,.575,.47),vec3(1.03,.98,.88),smoothstep(-.002,.002,side+.004*(rough-.5)));
        if(j==1){
            float f=bell(best*1.53)*(1.-smoothstep(.045,.17,at));
            c+=vec3(1.3,.58,.05)*f*.72;
            dust=mix(dust,vec3(1.22,.894,.22),1.-smoothstep(.031,.145,at));
        }
        if(!body){
            c=mix(c,dust,v*.87);
            c+=vec3(.24,.193,.118)*bell(best*2.82)*(1.-smoothstep(.04,.37,at));
        }
    }
    return c;
}
vec3 strike18(vec3 c,vec2 p,bool body,bool metal){
    float t=source;
    float beats[9]=float[9](2182.,2191.,2199.,2208.,2217.,2228.,2238.,2247.,2256.);
    float dust=fb(vec3(2.2*p.x+.17*t,17.*p.y+4.2*p.x,.096*t));
    float chips=rock(vec3(2.7*p.x+.42*t,158.*(p.y+.233*p.x),.4*t));
    if(!body){
        float rubble=1.-smoothstep(.04,.17,max(c.r,c.b));
        c=mix(c,vec3(.43,.36,.315)*(.47+.94*dust+.21*chips),.72*(1.-.73*rubble));
    } else if(metal)c=mix(c,c*vec3(.96,.884,.796),.44);
    vec2 pivot=loc7(0,vec3(.0));
    for(int j=0;j<9;j++){
        float dt=t-beats[j];
        if(dt< -3.7||dt>5.1)continue;
        float h=window(dt,-3.7,-.41,1.1,5.1);
        float k=float(j);
        float alt=mod(k,2.)-.5;
        vec2 a=loc7(j%2==0?36:27,vec3(0.,0.,-.083));
        float dir=mod(k,3.)-1.;
        vec2 endp=mix(a,pivot+vec2(-.21,.066+.23*alt),.76);
        vec2 v=normalize(vec2(1.,-.24+.15*dir));
        vec2 u=p-endp;
        float x=dot(u,v)+.14*dt;
        float y=dot(u,vec2(-v.y,v.x))+.046*x*x*alt;
        float n=rock(vec3(x*2.5-dt*.23,119.*y,k*4.3+floor(t)*.21));
        float g=fb(vec3(2.1*x+.33*t,41.*y,k*5.7));
        float edge=abs(y+.051*(g-.5))-.035-.084*smoothstep(-.13,.88,x)+.062*(n-.5);
        float pen=window(x,-.34+.21*g,-.045,1.09,1.8)*h;
        float ink=bell(edge/.009)*smoothstep(.28,.58,n);
        float opacity=(1.-smoothstep(-.013,.009,edge))*pen;
        vec3 haze=mix(vec3(.42,.365,.34),vec3(.987,.944,.87),.42+.62*g);
        float shield=body?(metal?.27:.49):1.;
        c=mix(c,haze,opacity*shield*.89);
        c=mix(c,vec3(.075,.056,.044),ink*pen*shield);
        c+=vec3(1.,.674,.26)*bell((edge+.021)/.014)*pen*shield*smoothstep(.36,.82,n);
        // Curved secondary strokes above and below the leading fist.
        for(int m=0;m<2;m++){
            vec2 b=p-pivot;
            float z=b.y+(.22-.09*dir)*b.x+(m==0?-.29:.28)+.033*dt+.026*sin(b.x*3.+k);
            float s=b.x+.258*dt-.12*alt;
            float line=abs(z+.042*(n-.5))-.029-.033*g;
            float phase=window(s,-.37,-.14,.64,1.16)*h;
            c=mix(c,vec3(.145,.099,.073),phase*bell(line/.012)*shield);
            c+=vec3(.91,.522,.153)*phase*bell(z/.029)*shield*(.47+.61*chips);
        }
    }
    if(t>2229.){
        vec2 a=loc7(25,vec3(.0));
        float dx=p.x-a.x;
        float y=p.y-a.y+.27*dx+.186*(fb(vec3(8.*p.x,.13*t,4.))-.5)+.062*(rock(vec3(p.x*51.,floor(t*.5),2.))-.5);
        float spark=window(t,2229.,2236.,2259.,2262.)*window(dx,-1.28,-.91,-.05,.08)*(.62+.38*sin(2.13*t));
        c+=vec3(.39,.592,1.28)*(bell(y/.006)+.39*bell(y/.048))*spark;
    }
    return c;
}
vec3 stage18(vec3 c,vec2 p,vec3 rd,float dist){
    float t=source;
    float cat=texture(colors,uv).a;
    bool body=cat>.36,gen=body&&texture(normalBuffer,uv).w<.51;
    if(shot==1922.||shot==1929.)return streak18(c,p,body);
    if(shot==2020.||shot==2058.||shot==2069.){
        vec2 pin=loc7(24,vec3(.0)); if(t>2058.)pin=vec2(.065,.204);
        float shock=window(t,2038.5,2041.,2044.,2049.);
        vec2 q=p-pin;
        float l=fb(vec3(9.*q,4.11));
        float kink=.21*q.y+.126*(l-.5)+.081*sin(7.3*q.y)+.02*(rock(vec3(q*53.,8.))-.5);
        float crush=bell((q.x+kink)/(.005+.015*abs(q.y)))+.56*bell((q.x-.28*q.y+kink)/.004)*smoothstep(.21,.49,-q.y);
        if(t<2032.&&!body){
            float g=fb(vec3(17.*p.x,38.*p.y+.87*t,8.));
            c=mix(c,vec3(.72,.646,.53)*(.38+.82*g),.92*(1.-smoothstep(2027.,2032.,t)));
        }
        float spall=window(t,2044.,2051.,2067.,2077.);
        float crack=step(q.y,.0)*smoothstep(0.,.12,q.y+.09*(t-2044.))*crush*spall;
        if(!body)c=mix(c,vec3(.058,.045,.039),min(.61,.77*crack)*(1.-smoothstep(2053.,2059.,t))*(1.-smoothstep(.52,.83,dot(c,vec3(.28,.6,.12)))));
        float ring=length(q*vec2(.53,1.))-.069*(t-2041.);
        float air=bell((ring+.086*(l-.5))/.032)*window(t,2040.,2043.,2052.,2057.);
        c+=vec3(.96,.869,.56)*(air*.48+shock*(1.61*bell(length(q)/.118)+.54*bell(q.y/.014)*bell(q.x/.55)));
        float rumble=window(t,2052.,2066.,2074.,2082.);
        c+=vec3(.43,.39,.31)*rumble*bell((p.y+.14+.33*(l-.5))/.128);
    }
    if(shot==2178.)return strike18(c,p,body,gen);
    if(shot==3316.){
        if(!body)c*=vec3(.723,.748,.768);
        if(!body&&t>=3345.&&t<3461.){
            vec2 step19=loc7(20,vec3(.0,-.056,-.105));
            vec2 butt19=loc7(2,vec3(.0,0.,-.108));
            vec2 j19=p-mix(step19,butt19,smoothstep(3403.,3406.,t));
            j19.y-=.144*j19.x;
            float sit19=smoothstep(3403.,3407.,t);
            vec2 radius19=mix(vec2(.026,.0049),vec2(.078,.011),sit19);
            float shade19=bell(length(j19/radius19));
            c*=1.-smoothstep(3350.,3352.,t)*(.47*shade19+.18*bell(length(j19/(2.1*radius19))));
            float panic19=window(t,3370.,3372.,3398.,3401.);
            vec2 base19=loc7(0,vec3(0.,0.,.156));
            for(int n19=0;n19<3;n19++){
                float h19=float(n19),a19=(h19-1.)*.78+.19*sin(.52*t);
                vec2 delta19=vec2(sin(a19),cos(a19))*(.013+.007*sin(.93*t+3.3*h19));
                delta19.y+=.017*fract((t-3370.)*.097+.383*h19);
                c=mix(c,vec3(1.2),panic19*(1.-smoothstep(.0013,.00325,length(p-base19-delta19))));
            }
        }
        if(body&&!gen)c=mix(c,grade(texture(colors,uv).rgb),.36);
        if(gen&&cat<.72)c*=vec3(1.13,1.09,1.025);
    }
    if(shot==4609.&&body){
        if(!gen)c*=.611;
        else if(cat>.72){
            vec3 rgb=texture(colors,uv).rgb;
            float d=smoothstep(.07,.3,dot(rgb,vec3(.28,.61,.11)));
            if(dist<.83)c=mix(c,vec3(.061,.047,.061)+.108*c,.88);
            else c=c*vec3(1.127,1.07,.98);
        }
    }
    if(shot==4641.&&body&&!gen){
        vec3 a=texture(colors,uv).rgb;
        float eyes=smoothstep(.525,.899,min(c.r,min(c.g,c.b)))*float(cat<.72);
        float glove=smoothstep(.19,.42,c.r-c.g);
        vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
        float edge=pow(1.-sat(dot(N,-rd)),3.3);
        vec3 low=vec3(.009,.014,.037)+c*(.066+.28*glove)+vec3(.693,.768,.944)*edge;
        c=mix(low,vec3(1.1,1.13,1.17),eyes);
    }
    if(shot==4895.){
        float hold=window(t,4896.,4901.,4919.,4926.);
        if(!body&&p.y>-.11)c=mix(c,vec3(.108,.191,.396)+vec3(.094,.148,.171)*(.5-p.y),.79*hold);
        if(body&&t>4920.&&t<4943.){
            vec3 clean=grade(max(texture(colors,uv).rgb*beat.x,vec3(0.)));
            c=mix(c,clean,.59*window(t,4920.,4924.,4938.,4943.)*smoothstep(-.14,.091,p.y));
        }
    }
    if(shot==5267.&&body)c=c*vec3(1.072,1.048,1.012)+.013;
    return c;
}
