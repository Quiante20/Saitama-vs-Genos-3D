in vec2 uv;
uniform sampler2D colors,normalBuffer,depth;
out vec4 frag;
const vec3 haze=vec3(.483,.601,.85);
vec3 sky(vec3 rd) {
    float su=max(0.,dot(rd,sun));
    float a=clamp(rd.z,.0,1.);
    float warm=pow(su,11.);
    vec3 c=mix(vec3(.67,.849,1.16),vec3(.019,.102,.355),1.-exp(-a*6.6));
    c*=1.+.37*warm;
    c+=vec3(1.,.698,.427)*(.31*pow(su,28.)+.89*pow(su,138.)+3.42*pow(su,1220.)+9.*pow(su,9400.));
    vec3 hp=rd*2.72/(a+.035);hp.xy+=vec2(.024*tm,2.1);
    float curl=n(hp*.46);
    hp+=.23*(ns(hp*3.62).rgb-.5)+.065*(ns(hp*13.77).rgb-.5);
    float d=.693*fb(hp*.79+.59*curl)+.196*fb(hp*3.87)+.094*fb(hp*10.25)+.027*fb(hp*30.76);
    float edge=smoothstep(.514,.548,d);
    vec3 cloud=mix(vec3(.49,.71,.926),vec3(1.65,1.58,1.43),smoothstep(.537,.607,d)+.14*(curl-.5));
    cloud+=vec3(1.,.84,.60)*(.37*warm+.26*smoothstep(.50,.57,d)*(1.-smoothstep(.55,.63,d)));
    c=mix(c,cloud,.92*edge*smoothstep(.02,.16,a));
    return c;
}
vec3 atmosphere(vec3 c,vec3 rd,float d,vec3 P){
    float su=max(0.,dot(rd,sun));
    float h=max(.0, P.z);
    float fog=1.-exp(-max(0.,d-4.)*(.0034+.00115*pow(su,5.))*exp(-.023*h));
    vec3 glow=haze*.85+vec3(.347,.213,.136)*pow(su,9.);
    vec3 col=mix(c,glow,fog);
    col+=vec3(1.,.6,.26)*.168*pow(su,35.)*(1.-exp(-d*.028));
    return col;
}
vec3 at(vec2 atuv) {
    vec3 rd=ray(atuv+cj/size);return rd*toDist(texture(depth,atuv).r)/dot(rd,-basis[2]);
}
float cavity(vec3 P,vec3 N,float len,out float outline){
    float occ=0.,sum=.001;
    outline=0.;
    float angle=ign(gl_FragCoord.xy)*6.283185;
    vec2 axis=vec2(cos(angle),sin(angle));
    float radius=clamp(0.49*size.x*focal/(36.*len),6.,62.);
    for(int i=0;i<13;i++){
        float r=(float(i)+.25)/13.;
        vec2 pp=uv+axis*(r*r*radius+1.21)/size;
        vec3 dif=at(pp)-P;
        float h=max(.0001,length(dif));
        float u=1.-smoothstep(.0,.24+.023*len,h);
        float weight=1.-.6*r;
        occ+=sat(dot(N,dif/h)-.055)*weight*u;
        sum+=weight;
        if(i<3)outline+=smoothstep(.007,.045,(length(P+dif)-len)/len);
        axis=mat2(-.7373689,.67549,-.67549,-.7373689)*axis;
    }
    return max(.22,1.-3.85*occ/sum);
}
vec3 grade(vec3 c){
    c*=.731;
    vec3 v=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
    v=clamp(v,0.,1.);
    float y=dot(v,vec3(.25,.64,.11));
    v=mix(vec3(y),v,1.046);
    v+=vec3(-.003,.005,.021)*pow(1.-y,3.)+vec3(.012,.005,-.004)*y;
    v*=1.-.089*pow(length(uv*2.-1.),2.);
    return pow(max(v,vec3(.001)),vec3(.455));
}



uniform sampler2D paint;
float halo(vec3 C,vec3 D,float l,float radius){
    float dp=dot(C,D);
    float rr=length(cross(C,D))/max(radius,.0001);
    return smoothstep(-.4,.15,(l-dp)/radius)*smoothstep(.0,radius,dp)*(3.*bell(rr*4.)+.754*bell(rr*1.42)+.22*bell(rr*.617));
}
float hotray(vec3 A,vec3 B,vec3 D,float l,float r){
    vec3 v=B-A;
    vec3 q=cross(v,D);
    float h=clamp(-dot(cross(A,D),q)/max(.0001,dot(q,q)),0.,1.);
    vec3 p=A+h*v;
    return halo(p,D,l,r*(.679+.511*h))*(2.+.56*n((p+eye)*9.+tm*32.));
}
vec3 clouds(vec3 c,vec3 rd,float L) {
    // Analytic support intervals of the smoke volumes, sampled in world space.
    float a=1999.,b=.0;
    int count=0;
    for(int i=0;i<8;i++){
       vec4 P=dustA[i];if(P.w<.001)break;
       count++;
       vec3 d=P.xyz-eye;
       float t=dot(rd,d),D=t*t-dot(d,d)+1.44*P.w*P.w;
       if(D<0.)continue;
       a=min(a,t-sqrt(D));b=max(b,t+sqrt(D));
    }
    a=max(.01,a);b=min(b,L);
    if(meta.x==5.&&rd.z<-.01)a=max(a,(6.991-eye.z)/rd.z);
    if(a>=b)return c;
    int slices=meta.x==5.?48:23;
    float h=(b-a)/float(slices);
    float rand=ign(gl_FragCoord.xy+cj*98.);
    float tr=1.;vec3 color=vec3(.0);
    for(int k=0;k<slices;k++){
       vec3 w=eye+rd*(a+(float(k)+rand)*h);float amount=.0;
       for(int i=0;i<count;i++){
           vec3 delta=(w-dustA[i].xyz)/dustA[i].w;
           float r=dot(delta,delta);
           amount+=dustB[i].x*exp(-r*2.6)*(1.-smoothstep(.521,1.46,r))/dustA[i].w;
       }
       if(amount<.003)continue;
       vec3 P=w*1.7-vec3(.583,0.,.778)*tm;
       P+=.987*(ns(P).xyz-.5);
       if(meta.x==5.){
            float seconds=tm-165.;
            P=w*vec3(.728,.527,.937)-vec3(seconds*.742,sign(w.y)*seconds*.242,.436*seconds);
            P+=.719*(ns(P*1.6+7.).xyz-.5)+.214*(ns(P*4.8-2.18).xyz-.5);
       }
       float f=.76*fb(P)+.24*fb(P*4.71);
       float d=(.103+smoothstep(.315,.669,f))*amount;
       if(meta.x==5.){
          float x=max(0.,w.x);
          float seconds=tm-165.;
          float head=6.35+1.641*seconds+.226*w.z;
          float stagger=.371*sin(.82*w.y+1.61)+.178*cos(w.y*2.343-2.11*seconds);
          float back=head-x-.271*abs(w.y)+stagger;
          float radius=.671+.058*x+.304*seconds;
          float wall=abs(w.y)-(.051+.213*x+.082*x*seconds);
          float lobe=.566*sin(x*1.86+w.y*.672-.91*seconds)+.321*sin(x*1.069-w.y*1.427+seconds);
          float roll=wall-(.813+.124*lobe)*radius;
          float z=w.z-.25*radius;
          float slope=length(vec2(.879*roll,z))-(1.+.239*lobe)*radius;
          float crest=length(vec2(back*.826,z))-(1.662+.611*stagger)*radius;
          float turn=smoothstep(-2.*radius,1.56*radius,back);
          float bank=1.-smoothstep(-.161,.516,(slope+.074)/radius-2.94*(f-.46));
          float billow=1.-smoothstep(-.11,.248,(crest+.1)/radius-2.11*(f-.452));
          float erosion=(.16+.292*smoothstep(.377,.58,f));
          d=.079*d+erosion*(.833*turn*bank*smoothstep(.39,2.66,x)+1.743*billow);
          d*=.613+.581*smoothstep(.353,.57,f);
          d+=.019*amount*turn*bell((wall-.17)/1.556);
          d*=smoothstep(.0031,.028,amount);
       }
       float k0=sat(.341+(f-.49)*1.82+.229*w.z-.081*amount);
       vec3 ink=mix(vec3(.204,.153,.137),vec3(1.203,.898,.617),k0)*(.68+.32*status.x);
       if(meta.x==5.||meta.x==4.)ink=mix(vec3(.292,.278,.263),vec3(1.21,1.076,.896),k0);
       if(meta.x==5.){
            float contour=rock(P*1.42-vec3(.58,.528,.639));
            float self=fb(P+vec3(.49,.317,.626));
            float light=sat(.278+.122*w.z+.87*(f-.491)-1.412*(self-.461));
            ink=mix(vec3(.119,.092,.079),vec3(1.183,1.054,.895),light);
            ink*=.579+.468*smoothstep(.225,.731,1.-contour);
            ink+=vec3(.038,.032,.023)*w.z;
       }
       if(status.w>.0){
          float turbulence=smoothstep(.404,.579,f+.056*(.76-w.z*.096));
          ink=mix(ink*.141,vec3(2.792,.537,.031)*(.169+2.087*(f-.307)),turbulence);
          ink+=vec3(1.893,.87,.33)*smoothstep(.574,.743,f);
          ink+=vec3(1.478,.582,.024)*status.w*smoothstep(.433,.673,f);
       }
       float cover=1.-exp(-h*4.98*d);
       color+=tr*ink*cover;tr*=1.-cover;
       if(tr<.017)break;
    }
    return color+c*tr;
}
uniform vec4 pins[6];
// The luminous core, offshoots and arc sparks share moving shoulder, elbow and wrist anchors.
float filament(vec2 xy,vec2 a,vec2 b,float seed,float scale){
    vec2 axis=b-a;
    float w=length(axis);
    if(w<.007 || w>1.23)return 0.;
    axis/=w;
    float u=dot(xy-a,axis)/w;
    float h=dot(xy-a,vec2(-axis.y,axis.x));
    if(u<-.014||u>1.02||abs(h)>w*.43+.029)return 0.;
    float fr=floor((source+seed)*.57);
    float y=0.;
    float f=3.76;
    for(int i=0;i<5;i++){
       float s=f*u;
       float kink=mix(noise2d(vec2(floor(s)+f*1.3,seed+fr)),noise2d(vec2(floor(s)+f*1.3+1.,seed+fr)),fract(s));
       y+=(kink-.5)*.714/f;
       f*=2.17;
    }
    float e=sin(3.14159*sat(u));
    float d=abs(h-w*(y+.109*sin(seed*.7+fr*.24))*sqrt(e))+.219*w*max(0.,abs(u-.5)-.5);
    float core=max(.00073,.00152*scale*(1.12-.536*u));
    return (8.12*bell(d/core)+.697*bell(d/(core*3.3))+.077*bell(d/.022))*smoothstep(-.013,.082,u)*(1.-smoothstep(.83,1.026,u));
}
vec3 corona(vec2 xy,float L){
    float flicker=floor(source*.57);
    float power=.0;
    for(int i=0;i<2;i++){
        float dir=float(i*2-1);
        int m=3*i;
        vec4 root=pins[m];
        float s=root.w;
        if(root.z<.08||root.z>38.)continue;
        for(int j=0;j<3;j++){
            vec4 p=pins[m+j];
            if(p.z<.0)continue;
            float seed=8.91*float(i)+2.818*float(j)+4.;
            float g=noise2d(vec2(seed,flicker));
            float z=noise2d(vec2(flicker,seed+4.37));
            vec2 base=p.xy+vec2(dir*(.162+.239*g),.234-.368*z)*s;
            vec2 b=base+vec2(dir*(.461+.83*z),1.178*(g-.354))*s;
            float fall=.287+.74*smoothstep(.04,.51,g);
            power+=fall*filament(xy,base,b,seed,1.23);
            power+=fall*.297*filament(xy,b,b+vec2(dir*.451,g-.681)*s,seed+.823,.718);
            if(j<2)power+=.62*filament(xy,base,pins[m+j+1].xy+vec2(.27*dir,.027)*s,seed+5.,.846);
            for(int k=0;k<6;k++){
                float a=float(k)*2.249+seed;
                float t=fract(source*.079+seed+float(k)*.838);
                vec2 q=base+s*t*vec2(cos(a)*.532+dir*.679,sin(a)*.91+.317);
                float r=length(xy-q);
                power+=bell(r/(.00147+s*.019*(1.-t)))*(2.93-2.4*t);
            }
            power+=.294*fall*bell(length(xy-base)/max(.016,.37*s));
        }
    }
    return vec3(.235,.478,1.496)*power+vec3(.29,.163,.04)*smoothstep(.96,5.039,power)*power;
}
vec3 pressure(vec3 c,vec3 raydir,float L){
   vec3 axis=normalize(vec3(1.,-.125,.291));
   vec3 side=normalize(cross(axis,vec3(.0,.0,1.)));
   vec3 up=cross(side,axis);
   float seed=0.;
   float event=source-4900.;
   float wisps=.0;
   for(int j=0;j<6;j++){
       float v=float(j);
       float t=(event-1.316*v)/18.;
       if(t<0.||t>1.49)continue;
       vec3 normal=normalize(axis+side*(.217+.163*sin(v*3.))+up*.071*cos(2.61*v));
       float d=dot(normal,raydir);
       vec3 C=vec3(.35,-.013,1.638)-eye-axis*(.059+.391*t+.007*v);
       if(abs(d)<.02)continue;
       float h=dot(C,normal)/d;
       vec3 R=raydir*h-C;
       float radius=length(R);
       float a=atan(dot(up,R),dot(side,R));
       float twist=sin(3.*a+4.*t+.49*v);
       float r=.071+(.211+.007*v)*pow(t,.741)+.031*twist;
       float q=fb(33.*R+vec3(v,4.*t,-t));
       float gap=radius-r+(q-.5)*.042;
       float part=smoothstep(-.45,.72,cos(a*2.+.61*v+2.443*t)+.76*sin(3.*a-1.082*v)+1.9*(q-.49));
       float occ=smoothstep(-.015,.052,L-h)*smoothstep(.0,.72,h);
       float cover=window(t,.0,.126,.248,1.127)*occ*part;
       wisps+=cover*(.113*bell(gap/.0067)+.071*bell(gap/.016)+.044*bell((gap+.021)/.029));
   }
   return c+vec3(.91,1.076,1.283)*wisps;
}
vec3 wake(vec3 c,vec3 rd,float L){
    float a=max(.0,(source-4950.)/30.);
    float z=(.25-eye.z)/min(-.001,rd.z);
    vec3 w=eye+z*rd;
    float x=w.x;
    if(x<-.51 || z>L+1.3)return c;
    float wall=6.35+1.641*a-.271*abs(w.y)+.336*sin(.85*w.y);
    float shadow=bell((x-wall+.726)/(.971+.29*a));
    c*=1.-.537*shadow;
    vec3 p=w*vec3(1.46,2.13,1.)-vec3(.97*a,.0,-.164*a);
    float n0=fb(p*.713);
    float n1=rock(p*3.14+.731*n0);
    float radius=.099+.262*max(.0,x);
    float lat=abs(w.y+.089*sin(.911*x+.59*a)+.093*(n0-.5));
    float wave=lat-radius+(.37+.142*radius)*(n0-.5)+.241*(n1-.5);
    float b=1.-smoothstep(.077,.621+radius*.417,wave);
    float edge=bell((wave+.021)/(.151+.077*radius));
    float s=window(x,-.37,.481,wall-.728,wall+.433)*(1.-.76*smoothstep(2.11,5.52,a));
    float ridge=fb(vec3(p.x*.42,p.y*4.21+.27*sin(p.x*1.31),5.136+1.86*n0));
    float wisp=sin(.151*x+a*.956)+.54*sin(.443*x-.773*a);
    vec3 roll=mix(vec3(.25,.182,.129),vec3(.734,.614,.411),sat(.417+.473*ridge+.669*(n1-.5)));
    c*=1.-.498*edge*(1.-n1)*s;
    c=mix(c,roll,sat(s*b*(.276+.376*(ridge-.387)+.227*(n1-.46))));
    float coil=bell((wave+.416+radius*.118+(.076+.037*radius)*wisp)/(.08+.042*radius));
    c+=s*vec3(.497,.427,.336)*(.673*edge+.427*coil)*smoothstep(.358,.666,ridge+.053*n1);
    return c;
}
uniform vec4 trail[18];
vec3 slipstream(vec3 c,vec3 rd,float L){
    if(trail[0].w+trail[9].w+trail[2].w+trail[11].w<.011)return c;
    bool kicks=shot==486.||shot==4609.||shot==815.||shot==840.||shot==886.;
    bool dash=shot>=1829.&&shot<=2148.;
    bool ember=shot>=549.&&shot<=663.;
    float radius=kicks?.09:(dash?.144:.058);
    float vapor=0.,rim=0.;
    for(int m=0;m<2;m++){
        float maxFog=0.,maxCurl=0.;
        for(int j=0;j<8;j++){
            int index=9*m+j;
            float strength=trail[index].w;
            if(strength<.006)continue;
            vec3 a=trail[index].xyz-eye,v=trail[index+1].xyz-trail[index].xyz;
            vec3 d=cross(v,rd);
            float h=sat(-dot(cross(a,rd),d)/max(.000001,dot(d,d)));
            vec3 P=a+v*h;
            float t=dot(rd,P);
            if(t<.04||t>L+.103)continue;
            float time=(float(j)+h)*.125;
            float width=radius*(1.+.143*time);
            vec3 radial=P-rd*t;
            float dist=length(radial)/width;
            if(dist>2.28)continue;
            float side=dot(radial,normalize(d+vec3(.000001)))/width;
            float dither=n((P+eye)*12.23+radial*18.3+vec3(.0,tm*7.,.0))-.5;
            float ring=abs(dist-(.7+.183*cos(3.14*side+6.283*time)+.267*dither));
            float density=window(time,-.037,.149,.284,1.04)*strength*smoothstep(-.045,.063,L-t);
            maxFog=max(maxFog, density*bell(dist*.897)*(.836+.457*dither));
            maxCurl=max(maxCurl,density*(bell(ring*5.52)+.231*bell((dist-1.32-dither*.63)*13.3)));
        }
        vapor+=maxFog;rim+=maxCurl;
    }
    float arm=(shot==2178.||shot==2260.)?1.:0.;
    vec3 milk=ember?vec3(1.887,.834,.102):vec3(.828,.952,1.134);
    if(dash)milk=vec3(.951,.867,.657);
    c=mix(c,milk,min(.487,(.061+.067*arm)*vapor+.049*rim));
    return c+milk*((ember?.694:.067+.034*arm)*rim+.029*vapor);
}

// Camera-space light through streaks and a layered rolling front of pulverised stone.
// The character ID and front depth are from the geometry buffer, including moving cloth.
float field(vec2 p,float t){
    float g=fb(vec3(p*vec2(2.7,3.3),.633*t));
    return g*.81+.19*rock(vec3(p*26.,1.75*t));
}
vec3 crush(vec3 c,vec2 xy,float id,float z,float t){
    vec2 p=xy;
    float noise=field(p*1.91+vec2(.481,-.261)*t,t);
    float h2=field(p*4.81-vec2(-.1,.38)*t,t);
    vec3 rockTint=vec3(.176,.141,.117);
    if(shot==2260.){
        vec2 st=p+vec2(-.166*t,.062*t);
        float v=rock(vec3(st*6.8,8.));
        float fault=rock(vec3(st*vec2(12.,5.8)+2.1*v,t*.5));
        float world=.062+.445*smoothstep(.37,.603,fault);
        world*=.173+.795*smoothstep(.39,.59,v+.101*noise);
        world*=.27+.55*smoothstep(.32,.59,rock(vec3(st*38.+1.387*v,.337*t)));
        c=vec3(1.18,1.,.871)*world;
        p.x+=t*.392;p.y-=t*.192;
    }
    float bottom=0.;
    for(int j=0;j<3;j++){
        float a=float(j);
        float h=p.y+.166*p.x;
        float base=.34*(noise-.5)+.164*(h2-.51);
        float u=t-.081*a;
        float cover=0.;
        if(shot==2260.){
            vec2 q=p-vec2(.996-.324*a,-.656+.057*a);
            float scallop=.097*sin(16.*p.x+a*1.93+2.*u)+.043*cos(27.*p.x+1.73*a-.571*u);
            cover=(.152+.964*u)-length(q*vec2(.668,.847))+base+scallop-.129*a;
            if(a>1.5)cover=max(cover,.233+u*.48-length(p+vec2(.32,.683))+base+.071*scallop);
        }else if(shot==4895.){
            float slope=.162+.144*a;
            float phase=p.x-slope*3.-2.61*(u-.383);
            float crest=.323*bell(phase*1.383)+.156*bell((phase+.688)*3.36);
            cover=crest-.475-h+.36*(noise-.56)+.096*(h2-.41);
            cover-=1.-window(u,-.03,.19,.609,.87);
        }else{
            cover=.301-h+base-.364*a+.061*u;
        }
        float density=smoothstep(-.036,.003,cover);
        float shade=.141+.757*smoothstep(-.103,.148,noise-.435+.092*a);
        float edge=bell((cover-.027)*17.);
        vec3 pigment=mix(vec3(.358,.276,.216),vec3(.927,.851,.761),shade);
        if(shot==2260.)pigment*=.59+.42*smoothstep(.381,.54,noise+.092*sin(18.*p.x+8.*p.y-.126*t))-.142*bell((cover-.013)*14.);
        pigment+=vec3(.331,.298,.251)*edge*shade;
        float front=shot==4895.?density*.916:density;
        c=mix(c,pigment,front);
    }
    return c;
}

// Pressure in the primary view is calculated at the surfaces of expanding ellipsoids.
// Solve a quadratic in camera-ray distance. A nearer fragment blocks the rear rim.
vec3 shock(vec3 c,vec3 rd,float z,vec3 centre,vec3 normal,float radius,float width,float gain,float age){
    if(gain<.002 || radius<.034)return c;
    vec3 p=eye-centre;
    float d=dot(rd,normal),q=dot(p,normal);
    float h=1.+4.61*d*d;
    float b=(dot(p,rd)+4.61*d*q)/h;
    float det=b*b-(dot(p,p)+4.61*q*q-radius*radius)/h;
    if(det<0.)return c;
    float hit=-b-sqrt(det);
    if(hit<.052 || hit>z+.026)return c;
    vec3 v=p+hit*rd;
    vec3 nrm=normalize(v+4.61*normal*dot(v,normal));
    float pl=sat(1.-abs(dot(nrm,rd)));
    float k=fb(10.51*v/radius+vec3(.71,1.3,-2.4)*age);
    float crack=smoothstep(.372,.662,k+.059*cos(37.*v.z));
    float trace=pow(pl,2.47)*(.066+.861*crack);
    float ripple=abs(dot(normal,v)/radius+.068+.094*(k-.5));
    float slice=bell(ripple/width)*(.116+.727*crack);
    float light=sat(.61+.371*dot(nrm,sun));
    c=mix(c,c*.492+vec3(.53,.574,.629),gain*.26*trace);
    return c+gain*light*(slice*.23+trace*.72)*vec3(.653,.823,1.061);
}
vec3 lensDust(vec3 c,vec2 xy,float id){
    float t=source;
    if(shot!=4895. || t<4920.)return c;
    vec2 p=xy;
    float tau=(t-4921.)/30.;
    float cloud=.0, shade=.0;
    for(int j=0;j<3;j++){
        float s=float(j);
        float dt=tau-.078*s;
        vec2 D=vec2(p.x-3.126*dt+.179*s,p.y-.243*p.x-.259*dt+.106*s);
        float n1=fb(vec3(D*vec2(2.87,5.76),.866*s+dt*2.142));
        float n2=rock(vec3(D*vec2(6.,26.)+2.6*n1,s+dt*3.31));
        float top=.196*bell((p.x-.451+2.573*dt-.338*s)*3.112)+.133*bell((D.x+1.36)*3.328);
        float head=smoothstep(.07,.476,dt)*.291;
        float crest=top+head+.416*(n1-.55)+.138*(n2-.523);
        float ht=D.y+.393-crest;
        float a=window(dt,-.061,.143,.213,.477)*(1.-smoothstep(-.062,.023,ht));
        float q=window(t,4934.,4935.,4935.8,4937.);
        float tail=D.y+.164-.24*s-.41*(n1-.5)+.13*(n2-.39);
        float L=bell((D.x+1.41-.256*s)*1.677);
        a+=q*L*bell(tail/(.157+.091*n1));
        a+=.461*window(t,4942.,4945.,4947.,4950.)*bell((ht+.092)*4.);
        float hull=sat(a);
        shade+=hull*(.187+.731*smoothstep(.293,.681,n1+.213*(n2-.386))+.171*bell(ht*18.));
        cloud+=hull;
    }
    vec3 stone=vec3(.955,.889,.786)*(.346+.733*shade/max(.01,cloud));
    return mix(c,stone,1.-exp(-1.676*cloud));
}
vec3 art(vec3 c,vec2 xy,float z,float id){
    bool bg=id<.117;
    bool chip=id>.118&&id<.27;
    float t=source;
    float l=dot(c,vec3(.257,.638,.105));
    if(bg){
        if(shot==106.||shot==182.||shot==535.||shot==450.||shot==4286.||shot==4520.||shot==4566.||shot==4641.||shot==2411.){
            float r=rock(vec3(xy*vec2(4.,2.),3.97));
            float top=smoothstep(-.36,.318,xy.y);
            float fac=shot==4641.?1.:shot==2411.?.82:top;
            c=mix(c,mix(l*vec3(1.,.844,.627),c,.131)*.27,fac*.812);
            c+=.082*bell((r-.724)*7.5)*fac;
        }
        if(shot==5267.||shot==5633.){
            vec2 p=xy+vec2(.001,-.0003)*(t-5267.);
            float d=fb(vec3(p*4.6,t*.016));
            c=mix(c,vec3(.35,.304,.246)*(.358+1.43*d),shot==5267.?.986:.873);
        }
        if(shot==486.||shot==4609.||shot==2312.){
            float v=clamp(.36-.766*xy.y,.0,1.);
            c=mix(vec3(.086,.057,.046),vec3(.919,.748,.537),v)*(.38+1.491*sat(l));
            if(shot==486.)c*=.66+.891*bell((xy.y+.139)*4.4);
        }
        if(shot==4895.||shot==5093.||shot==1787.||shot==1902.||shot==815.||shot==840.){
            float cloud=smoothstep(.393,.889,l);
            if(z>75.)c=mix(c*vec3(.518,.552,.739),c,cloud);
        }
    }
    bool blue=shot==650.||shot==663.||shot==710.;
    bool speed=shot==2178.||shot==2106.||shot==549.||shot==570.||shot==582.||shot==633.||blue;
    if(speed){
        vec2 axis=shot==2106.?vec2(.159,1.):blue?vec2(1.,.286):vec2(1.,-.203);
        float u=dot(xy,axis)+t*.394;
        float v=dot(xy,vec2(-axis.y,axis.x));
        float n1=fb(vec3(.597*u,13.76*v,.174*t));
        float n2=fb(vec3(2.21*u,173.31*v,.18*t));
        float n3=n(vec3(.853*u,452.*v,t*.119));
        float mask=.19+.81*smoothstep(.247,.741,n1-.136+n2*.31);
        float ray=smoothstep(.611,.786,n3+.243*(n2-.333));
        if(bg){
            vec3 base=blue?vec3(.097,.236,.728):vec3(.311,.226,.192);
            float m=mask*(.77+.53*n2)*(.638+.96*beat.z);
            c=mix(c,base*(.083+1.371*m*m),shot==2178.?.941:.86);
            c*=.731+.446*ray;
            c+=vec3(.373,.341,.324)*smoothstep(.642,.95,n2)*m;
            if(shot==2178.){
                float h=abs(v-.032-.04*sin(t*.241)-.046*(n2-.456));
                float bow=smoothstep(-.732,.617,xy.x)*(1.-smoothstep(.13,.387,h));
                c=mix(c,vec3(.847,.756,.684)*(.516+.813*mask),bow*.822);
            }
        }else if(!chip&&id>.718)c+=vec3(.118,.095,.074)*ray*mask;
    }
    if(shot==2178.&&chip)c*=.104;
    if(shot==2178.&&bg){
        float pan=smoothstep(2179.,2248.,source);
        vec2 q=xy+vec2(pan*.84,.031);
        float height=q.y+.139*q.x;
        float curl=field(vec2(1.03*q.x+.092*t,7.47*height),.139*t);
        float dust=1.-smoothstep(.171,.261,abs(height-.003-.104*(curl-.511)));
        float tail=smoothstep(-.121,.39,q.x+.386+.219*(curl-.516));
        float streak=fb(vec3(.77*q.x+t*.39,61.*height,t*.117));
        vec3 plume=vec3(.753,.697,.616)*(.354+1.16*curl);
        c=mix(c,plume,.763*tail*dust);
        c+=vec3(.796,.431,.119)*bell((height+.217-.047*sin(.68*t))*22.)*smoothstep(.451,.782,streak)*(.24+.817*beat.z);
    }
    if(shot==4609.&&id<.27){
        float q=xy.y-.177*xy.x;
        float rim=fb(vec3(xy.x*1.83+source*.181,q*36.,.381*source));
        c*=.774+.389*rim;
        c+=vec3(.217,.156,.093)*bell((q+.194)*9.111)*window(t,4615.,4619.,4621.,4627.)*rim;
    }
    if((shot==815.||shot==840.)&&id<.27){
        vec3 raydir=ray(uv);
        vec3 cloud=sky(normalize(raydir+vec3(.0,.0,.523)));
        c=mix(c,cloud*.649,.944);
        float phi=atan(xy.y+.098,xy.x-.037);
        float fringe=bell((length((xy+vec2(-.037,.098))*vec2(.851,1.))-.501-.03*sin(3.*phi+.13*t))*40.);
        c+=vec3(.119,.231,.401)*fringe*window(t,831.,839.,863.,870.)*smoothstep(-.55,.54,sin(phi-.63));
    }
    if((shot==535.||shot==582.||shot==633.||shot==604.)&&bg)c*=vec3(.533,.416,.319);
    if(shot==4641.&&bg)c*=vec3(.217,.324,.548);
    if(shot==4286.&&bg)c*=.229;
    if(shot==4520.&&bg)c*=.613;
    if(shot==1929.&&bg){
        float p=smoothstep(-.19,.29,xy.y);
        float sky=smoothstep(1953.,1964.,t);
        c+=vec3(.122,.103,.077)*(.21+p)*(.61+beat.w)*(1.-sky);
    }
    if(shot==2106.&&bg)c*=.574;
    if(shot==650.&&bg)c*=.613;
    if(shot==2260.){
        if(chip)return c*.258;
        c=crush(c,xy,id,z,(t-2262.)/41.);
    }
    if(shot==4895.&&t>4920.){
        float tau=(t-4921.)/31.;
        vec3 cleanDust=c;
        c=lensDust(c,xy,id);
        float m=field(xy*vec2(1.42,2.62)-vec2(4.281,2.482)*tau,tau*6.7);
        float v=xy.y-xy.x*.239-.284*(m-.5);
        float fog=.0;
        for(int k=0;k<4;k++){
            float u=tau-.114*float(k);
            float front=xy.x+1.32-3.371*u;
            float lip=.079*sin(4.*front+.73*float(k))+.098*(m-.5);
            float h=abs(v+.284-.364*u+.123*float(k)-lip);
            fog+=window(u,-.03,.103,.373,.711)*bell(front*1.133)*(1.-smoothstep(.023,.069+.092*m,h));
        }
        float wave=window(t,4935.,4937.,4938.,4939.);
        float cur=xy.x+1.034-(t-4931.14)*.279;
        float cover=1.-smoothstep(.17,.413,abs(cur+v*.54+.491*(m-.541)));
        float a=sat(.687*fog+.582*wave*cover+.557*smoothstep(4944.,4948.,t)*smoothstep(.234,.52,m));
        float flank=window(t,4935.84,4937.,4938.,4939.);
        a+=.831*flank*bell((v-.18+.148*sin(5.*xy.x)-.271*(m-.5))/.21);
        float clearing=window(t,4933.,4934.,4934.14,4935.);
        a*=1.-clearing;
        c=mix(c,vec3(.951,.862,.757)*(.554+.687*m),sat(a));
        float shelter=window(t,4934.,4935.,4935.9,4937.);
        float band=smoothstep(.004,.102,v+.113*(m-.5));
        // A pocket of clear air opens behind the leading edge of the pressure front.
        float wake=v+.068*sin(7.*xy.x-18.*tau)+.21*(m-.5);
        float peel=window(t,4924.,4931.,4940.,4947.)*smoothstep(-.147,.072,wake);
        c=mix(c,cleanDust,max(shelter*band*.934,peel*(bg?.63:.924)));
    }
    if(shot==2178.&&bg){
        float tau=(source-2178.)*.102;
        float sm=fb(vec3(xy*vec2(4.913,13.1)+vec2(source*.413,.0),source*.114));
        float m=1.-smoothstep(.16,.287,abs(xy.y+.14*xy.x-.112*(sm-.49)));
        m*=window(source,2183.,2204.,2243.,2266.);
        c=mix(c,vec3(.766,.721,.673)*(.396+.831*sm),.55*m);
    }
    if(shot==750.){
        vec2 q=xy;
        float a=shot==750.?(t-750.)/65.:(t-1929.)/40.;
        float cloud=fb(vec3(q*vec2(22.,37.),a*6.));
        float edge;
        if(shot==750.){
            float b=length((q-vec2(-.09,.0))*vec2(.974,1.21));
            float arc=atan(q.y,q.x);
            edge=abs(b-.237-.093*sin(arc*2.22+2.26*a)-.77*a);
            edge=min(edge,abs(b-.12-.189*cos(arc*1.43-3.48*a)-.587*a));
        }else{
            edge=abs(abs(q.x)-(.869-.82*a)*(.677+q.y*1.03)+.041*sin(q.y*3.2));
        }
        float fade=1.-smoothstep(.009,.047,edge+(cloud-.46)*.057);

    }
    if(shot==910.||shot==941.||shot==2069.||shot==2351.){
        float tau=shot==910.?(t-910.)/29.:shot==941.?(t-941.)/49.:shot==2351.?(t-2351.)/60.:(t-2069.)/20.;
        float r=length(xy-vec2(shot==2351.?-.267:.0,.0));
        float f=fb(vec3(27.*xy,2.56*tau));
        float wave=bell((r-.114-.792*tau+(f-.519)*.143)/.081);
        if(id<.45)c+=vec3(.443,.37,.281)*wave*(.61+f);
    }
    if(shot==4775.){
        float h=rock(vec3(5.*xy,t*.124));
        c*=.771+.52*h;
    }
    if(shot==4127.&&bg){
        c*=vec3(.606,.164,.067);
        float sparks=.0;
        for(int j=0;j<12;j++){
            float p=float(j);
            vec2 q=vec2(.43+.376*cos(p*13.929),.52*sin(p*21.33+source*.017));
            float r=length(xy-q);
            sparks+=.311*bell(r*19.)+2.19*bell(r*67.);
        }
        c+=vec3(.582,1.,.132)*sparks;
    }
    return c;
}

uniform vec4 flight[104];
vec3 jetwake(vec3 c,vec3 rd,float L){
    // Look back through actual world positions. Wake dust stays behind the bodies.
    if(texture(colors,uv).a>(shot==750.?.352:.119))return c;
    bool earth=shot==1929.||shot==1922.;
    if(shot==750.){
        // Soft earth and the shadow of the ridge in fixed world coordinates.
        vec3 g=eye+rd*L;
        float a=fb(g*vec3(.441,.793,.283));
        float x=rock(g*vec3(1.341,4.65,.881));
        float y=rock(g*.142);
        vec3 sand=vec3(.564,.481,.362)*(.071+.841*a+.551*x+.204*y);
        float ridge=1.-smoothstep(-.12,.26,-g.x*.059+g.y*.077-1.803+.78*(y-.41));
        c=mix(vec3(.021,.017,.024)*(.22+1.31*x),sand,ridge);
    }
    for(int b=0;b<2;b++){
        float best=0.,hot=0.;
        for(int k=0;k<51;k++){
            int i=k+52*b;
            if(flight[i+1].w<.1||flight[i].w<.1)continue;
            vec3 A=flight[i].xyz-eye,V=flight[i+1].xyz-flight[i].xyz;
            vec3 N=cross(V,rd);
            float w=sat(-dot(cross(A,rd),N)/max(.00001,dot(N,N)));
            vec3 p=A+w*V;float t=dot(p,rd);
            if(t<.033||(shot!=750.&&t>L+.03))continue;
            float age=(float(k)+w)/51.;
            float wide=earth?.102+.264*age:.079+.161*age;
            if(shot==1929.)wide=mix(wide,.066+.153*age,smoothstep(1953.,1962.,source-18.*age));
            if(shot==750.)wide=.119+.612*smoothstep(.0,.648,age);
            if(shot==1969.)wide=.061+.0037*t+.81*age;
            float dist=length(p-rd*t)/wide;
            if(dist>1.85)continue;
            vec3 curl=(p+eye)*7.3+(rd*t-p)*9.+vec3(0.,.17*source,-.11*source);
            float ch=.51*n(curl)+.31*n(curl*2.16)+.18*n(curl*4.43);
            float q=dist+(.5-ch)*.69;
            float value=(1.-smoothstep(.29,1.17,q))*window(age,.005,.09,.621,1.02); if(shot==1969.)value=(1.-smoothstep(.70,1.04,q+.23*(ch-.5)))*window(age,.001,.043,.789,1.01);
            if(shot==750.){
                value=(1.-smoothstep(.21,1.29,dist+(q-dist)*2.21))*window(age,.002,.023,.47,.994)*(.58+.30*ch);
                hot=max(hot,(1.-smoothstep(.15,.67,q))*(1.-smoothstep(.046,.193,age)));
            }
            best=max(best,value*(.511+.58*ch));
            if(b==1)hot=max(hot,(1.-smoothstep(.0,.46,q))*(1.-smoothstep(.017,.261,age)));
        }
        vec3 edge=earth?vec3(.868,.706,.503):vec3(1.17,1.23,1.45);
        if(shot==750.)edge=vec3(1.129,.931,.649);
        c=mix(c,edge,min(.918,best*(earth?.745:1.08)));
        if(b==1)c+=vec3(3.84,1.336,.094)*hot;
    }
    return c;
}

// Pin the beginnings of streaks to the current projected bones including the camera roll.
vec2 loc7(int j,vec3 p){
    vec3 v=(joints[j]*vec4(p,1.)).xyz-eye;
    vec3 a=v*basis;
    return a.xy*(focal/20.25)/max(.01,-a.z);
}
float flash7(vec2 uv0,vec2 a,vec2 b,float phase,float w){
    vec2 v=b-a;
    float f=dot(uv0-a,v)/dot(v,v);
    float span=clamp(f,.0,1.);
    vec2 pt=a+span*v;
    vec2 seed=vec2(phase,0.);
    float wave=0.;
    float freq=5.;
    for(int k=0;k<5;k++){
        float x=span*freq;
        float d=mix(noise2d(vec2(floor(x),phase)),noise2d(vec2(floor(x)+1.,phase)),fract(x))-.5;
        wave+=d*pow(5./freq,.81);
        freq*=2.;
    }
    pt+=vec2(-v.y,v.x)*wave*(.034+.224*span);
    float u=length(uv0-pt)/w;
    return bell(u)+.27*bell(u*.436)+.062*bell(u*.126);
}
vec3 master7(vec3 c,vec2 uv0,vec3 rd,float z){
    float id=texture(colors,uv).a;
    vec4 G=texture(normalBuffer,uv);
    vec3 N=G.xyz*2.-1.;
    bool man=id>.36;
    bool genos=man&&G.w<.5;
    bool dust=id>.118&&id<.27;
    float t=source;
    float l=dot(c,vec3(.264,.638,.098));
    float edge=pow(1.-sat(dot(N,-rd)),2.7);
    if(shot==486.){
        vec2 p=uv0;
        float m=p.y-p.x*.163;
        float burst=window(t,486.,488.,490.,494.)+smoothstep(526.,532.,t);
        float k=rock(vec3((p-vec2(.004*t,.0))*vec2(8.,36.),8.));
        float cloud=fb(vec3(p*vec2(5.,9.)+.026*t,.073*t));
        float ground=1.-smoothstep(.116,.337,m+.138*(cloud-.5));
        float chalk=bell((m+.001+.214*(cloud-.5))/.32);
        if(!man){
            if(dust)c=mix(vec3(.246,.217,.176),c,.44);
            else{
                vec3 wall=mix(vec3(.007,.006,.014),vec3(.087,.079,.126),k*k);
                vec3 clay=vec3(1.12,.92,.59)*(.066+.819*sat(l)+.269*k)*(.296+1.351*smoothstep(.29,.617,k));
                float mist=smoothstep(.213,.714,cloud)*chalk;
                vec3 cliff=mix(wall,clay,ground);
                c=cliff*.832+vec3(.85,.711,.542)*mist*.612;
                float streak=abs(p.y+.32-p.x*.212-.092*k);
                c+=vec3(.936,.862,.761)*bell(streak/.188)*ground;
                c*=1.-.96*smoothstep(.409,.545,-m-.056*k-.054*sin(p.x*3.))-0.;
                c+=burst*vec3(1.168,1.064,.898)*chalk*(.63+1.38*cloud);
                float haze=smoothstep(-.293,.192,m);
                c=mix(c,vec3(.042,.033,.037)*(.467+1.97*cloud),haze*(.767-.417*burst));
                c=mix(c,vec3(.731,.621,.411)*(1.01+.328*cloud),.356*ground);
            }
        }else if(genos){
            float b=sat(.21+.87*dot(N,normalize(basis*vec3(-.275,.823,.156))));
            float band=smoothstep(.531,.634,b);
            vec3 base=vec3(.009,.005,.021)+vec3(.092,.086,.146)*b;
            c=mix(c*.148+base*.179,c*.63+vec3(.083,.081,.132),band)+vec3(.419,.387,.389)*edge;
            c+=vec3(.562,.682,.941)*burst*(edge+b*b);
            c+=vec3(.361,.361,.443)*pow(b,3.31)*smoothstep(.011,.483,-p.x);
        }else c=c*.997+vec3(.171,.158,.136)*edge;
        if(!man||burst>.36){
            float e=.0;
            for(int j=0;j<3;j++){
                float r=floor(t*.436)+13.*float(j);
                vec2 a=loc7(32,vec3(.0,.0,-.059));
                vec2 b=(j==0)?vec2(-.314+.42*(noise2d(vec2(r,21.))-.5),.571):j==1?vec2(.212+.384*noise2d(vec2(r,1.)),-.521):vec2(.577,.593);
                e+=flash7(p,mix(a,vec2(.047,.025),float(j)*.421),b,r,.0035+burst*.0045)*(j<2?1.:smoothstep(506.,519.,t));
            }
            c+=vec3(.967,1.27,4.212)*e*(.873+burst*1.73);
        }
        c+=vec3(1.3,1.121,1.)*burst*.042;
    }
    if((shot==486.||shot==1093.||shot==1082.)&&(!man||shot!=486.)){
        float time0=(t-(shot==486.?491.:1094.))*(shot==486.?.081:.198);
        float isHot=(shot==486.?0.:1.);
        for(int j=0;j<14;j++){
            float u=float(j)*43.387;
            vec3 seed=vec3(noise2d(vec2(u,.187)),noise2d(vec2(17.,u)),noise2d(vec2(u,34.611)));
            float a=u+.357*time0*(seed.z-.351);
            float size0=.014+.038*seed.z*seed.z;
            vec2 C=vec2((seed.x-.48)*1.661,(seed.y-.5)*1.241);
            if(isHot>.5){size0*=1.621;C.y-=.427;}
            C+=vec2(-.04-.036*seed.z,.101+.052*seed.x)*time0;
            C.y-=.019*time0*time0;
            vec2 q=mat2(cos(a),sin(a),-sin(a),cos(a))*(uv0-C)/size0;
            if(dot(q,q)>2.3)continue;
            float e=max(max(dot(q,vec2(.858,.441)),dot(q,vec2(-.678,.736))),max(dot(q,vec2(.473,-.852)),dot(q,vec2(-.827,-.632))));
            e=max(e,dot(q,vec2(-.053,-.971))-.173);
            float key=smoothstep(-.039,.031,dot(q,vec2(-.85,.318))-.246);
            vec3 slag=mix(vec3(.056,.044,.035),vec3(.336,.288,.207),key)+.107*sat(.6+q.y);
            slag*=1.-.838*isHot;
            c=mix(c,slag,1.-smoothstep(.687,.86,e));
        }
    }
    if(shot==1082.||shot==1093.){
        vec2 a=loc7(37,vec3(0.,.015,-.074));
        vec2 v=uv0-a+vec2(.011,-.024);
        float dist=length(v);
        float rock0=rock(vec3(uv0*vec2(7.,9.),8.));
        float fire=fb(vec3(uv0*vec2(6.,8.)-t*vec2(.033,.014),t*.049));
        float big=1.-smoothstep(1083.,1091.,t)+smoothstep(1130.,1135.,t);
        float w=.229+.047*sin(.38*t)+.169*(1.-smoothstep(1094.,1107.,t))+1.611*big;
        float b=v.y-.061*v.x-.039*(fire-.417);
        float cone=sqrt(max(0.,v.x+.173))*.627+.041;
        float u=abs(b)/(cone*w*2.54+.017);
        if(!man&&!dust){
            float light=smoothstep(-.29,.491,.117-uv0.y+.54*(rock0-.52));
            c=mix(vec3(.129,.006,.002),vec3(.897,.041,.003),fire)*(.266+1.373*sat(l));
            c+=vec3(.428,.086,.003)*light*light*(.3+.68*c.r)+vec3(.279,.021,.004)*rock0;
        }else if(genos){
            float rim=max(.0,dot(N,normalize(basis*vec3(.642,.41,.351))));
            c=c*vec3(.716,.419,.176)+vec3(1.023,.539,.066)*rim*rim+vec3(.67,.257,.016)*edge;
        }else if(dust)c*=vec3(.265,.073,.05);
        float inner=1.-smoothstep(.947,1.012,u+.193*(fire-.5));
        float w0=smoothstep(-.181,-.061,v.x+big*.8-.112*abs(b)+.126*(fire-.48));
        float rays=0.;
        for(int j=0;j<3;j++){
            float rr=.369*fract(.051*t+.346*float(j))+.133+.21*big;
            float hh=length(v*vec2(1.,.475));
            rays+=bell((hh-rr+.006*(fire-.5))/(.002+.009*sat(abs(v.y)*2.1)))*smoothstep(.07,.364,abs(v.y));
        }
        float cut=dust&&z<2.04?.048:1.;
        float tip=smoothstep(-.034,.168,v.x+big*.442+.079*(fire-.49)-.087*abs(b));
        c+=cut*vec3(2.623,.849,.012)*(.165*bell(dist/.203)+rays*1.193+bell((u-.99)/.29)*w0*2.);
        c+=cut*vec3(4.3,3.321,.174)*w0*inner;
        c+=cut*vec3(11.,11.,10.)*w0*tip*(1.-smoothstep(.734,.91,u+.131*(fire-.44)));
        c+=cut*vec3(4.8,3.659,1.317)*bell(dist/(.048+.129*big));
        c+=vec3(5.8,4.123,2.76)*big*big;
    }
    if(shot==1093.){
        float dt=t-1095.;
        for(int j=0;j<8;j++){
            float f=float(j);
            float r=noise2d(vec2(f,138.));
            float angle=r*7.1+.115*dt;
            vec2 pt=vec2(mix(-.84,.791,f/7.)+.193*(noise2d(vec2(f,18.))-.5),-.526-.337*noise2d(vec2(f,39.))+.20*bell(f-1.));
            pt.y+=.081+.106*r+(.035+.052*r)*dt-.0041*dt*dt;
            pt.x+=.052*(r-.46)*dt;
            vec2 a=mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*(uv0-pt);
            a/=max(.019,(.048+.069*r)*(1.-.053*dt));
            float d=max(max(abs(a.x+.173*a.y),abs(a.y*(.524+.73*r))),max(.641*a.x+.918*a.y,-.615*a.x-.713*a.y));
            float keep=(1.-smoothstep(.664,1.133,d))*(1.-smoothstep(1106.,1111.,t));
            c=mix(c,vec3(.031,.009,.006)+vec3(.184,.047,.008)*smoothstep(.39,.713,a.x+.137*a.y),keep);
        }
    }
    if(shot==1829.){
        vec2 p=uv0;
        float charge=smoothstep(1831.,1871.,t);
        float gone=step(1873.5,t);
        if(gone>.5){man=false;dust=false;l=.25;}
        float drift=rock(vec3(p*vec2(6.,4.),t*.012));
        float y=p.y+.212-.155*p.x-.197*p.x*p.x;
        float ash=fb(vec3(p*vec2(2.8,3.2)-.6*drift,t*.012));
        float fire=smoothstep(.19,.712,ash);
        float lobe=bell((p.x-.041)*1.969)*bell((y-.019)*3.453);
        vec3 smoke=mix(vec3(.003,.006,.013),vec3(.058,.049,.042),fire);
        smoke+=vec3(2.39,.447,.112)*lobe*(.111+fire*fire*1.381);
        smoke+=vec3(.266,.047,.007)*fire*bell((y-.131)*3.64);
        float h=y+.047-.061*drift-.021*sin(7.1*p.x+.23);
        h+=.073*bell((p.x-.061)*3.182)-.048*max(.0,p.x);
        float uvw=clamp(.223-min(h,.113),.112,1.43);
        vec2 pts=vec2(p.x*4.2/uvw,3.28/uvw);
        float n0=rock(vec3(pts,2.86));
        float sc=rock(vec3(pts*3.4+n0*1.87,.014*t));
        float crest=h+.047*(n0-.563)+.026*(sc-.57);
        vec3 crag=vec3(.012,.008,.011)*(.248+.817*sc+.461*sat(l));
        float heat=smoothstep(.538,.731,n0+.521*(sc-.5))*(.92+sin(t*.263+11.*n0)*.12);
        crag+=vec3(4.28,.356,.007)*heat+vec3(4.611,3.197,.177)*heat*heat*heat;
        crag+=vec3(.161,.158,.184)*smoothstep(.574,.737,sc-.331*(n0-.5))*smoothstep(-.204,.018,h);
        smoke+=vec3(3.24,1.047,.051)*smoothstep(.336,.818,sc)*bell((h-.027)*19.)*(1.-smoothstep(.046,.093,h));
        vec3 scene=mix(crag,smoke,smoothstep(-.003,.003,crest));
        if(!man){
            if(dust)c*=.046;
            else c=scene;
        }else {
            c=c*vec3(1.062,.874,.663)+vec3(1.887,.836,.134)*edge;
            c+=vec3(.737,.374,.116)*max(.0,dot(N,normalize(vec3(.1,-.071,-1.))))*sat(.31+3.*l);
            float after=sat(.487*gone+2.06*gone*gone+.166*sin(p.y*612.+1.38*t)*gone);
            c=mix(c,scene,after);
        }
        if(t<1873.5){
            for(int j=0;j<2;j++){
                float side=j==0?-1.:1.;
                vec2 a=loc7(j==0?25:34,vec3(0.,0.,.064));
                vec2 b=loc7(j==0?28:37,vec3(0.,.0,-.062));
                vec2 r=p-a;
                float d=r.x+(.151-.093*side)*r.y;
                float q=bell(d/(.019+.051*max(.0,r.y)))*smoothstep(-.026,.016,r.y);
                float e=flash7(p,b,vec2(b.x+side*.079,-.314+.048*side),floor(t*.739)+11.*side,.0096);
                if(!man){
                    c+=vec3(2.63,.489,.026)*q*(.773+.373*drift)+vec3(5.39,3.54,1.567)*q*q*bell(r.y*7.);
                    c+=vec3(.759,.331,.019)*bell(d*12.)*smoothstep(-.01,.043,r.y);
                    c+=vec3(2.945,2.201,5.821)*e;
                }
                c+=vec3(.932,.539,1.98)*bell(length(p-b)*22.)*.659;
            }
        }
        if(t>=1880.5)for(int j=0;j<6;j++){
            float a=float(j)*1.062+1.18;
            vec2 b=vec2(sin(a)*1.02,cos(a)*.739);
            float f=flash7(p,vec2(.071,-.239),b,floor(t*.91)+float(j)*7.,.009+.012*smoothstep(1882.,1885.,t));
            c+=vec3(1.489,1.193,3.611)*f*smoothstep(1879.,1884.,t);
        }
    }
    return c;
}

vec3 accents7(vec3 c,vec2 p,vec3 rd,float L){
    vec4 G=texture(normalBuffer,uv);
    vec3 normal=2.*G.xyz-1.;
    float t=source;
    float cat=texture(colors,uv).a;
    bool person=cat>.42;
    bool robot=person&&G.w<.52;
    float rim=pow(1.-sat(dot(normal,-rd)),2.187);
    float light=dot(c,vec3(.251,.647,.102));
    if(shot==428.||shot==395.){
        float late=smoothstep(430.,440.,t);
        float s=length((p+vec2(.016,.168))*vec2(1.,1.127));
        float q=fb(vec3(p*vec2(5.,8.),t*.076));
        if(person){
            float under=sat(dot(normal,basis*normalize(vec3(-.648,.797,-.111))));
            c=c*mix(.239,.792,late)+vec3(1.87,1.483,.694)*rim*(.119+1.79*under);
            if(cat<.77)c*=.963;
        }else{
            if(t<441.){
                float wall=smoothstep(.611,.749,s-.177*(q-.5));
                float floor0=smoothstep(-.174,-.069,p.y-.141*p.x);
                c*=1.-.813*floor0*wall;
                c+=vec3(4.623,3.221,1.634)*bell(s/(.301+.298*late))*(.25+.868*q);
                c+=vec3(3.22,2.87,1.753)*bell((s-.714)*97.)*floor0;
                c+=vec3(2.12,1.93,1.611)*bell((p.y-.128*p.x+.181)/.013)*window(t,417.,428.,436.,440.);
            }else c*=vec3(1.614,1.61,1.879);
        }
    }else if(shot==477.){
        if(!person){
            float k=rock(vec3(p*vec2(6.,19.),34.));
            float pool7=bell(length(p*vec2(.981,1.839)+vec2(-.107,.39))*.944);
            float bed=1.-smoothstep(.017,.266,p.y-.128*p.x+.126*(k-.52));
            c=c*.157+pool7*bed*vec3(2.677,1.974,1.061)*(.19+2.43*light+k*k);
            c+=vec3(1.719,1.324,.961)*bell((length(p-loc7(24,vec3(.0)))-.239)/.036)*smoothstep(482.,486.,t);
        }else if(!robot)c=.073*c+vec3(.728,.619,.536)*rim;
    }else if(shot==535.||shot==549.||shot==570.||shot==582.||shot==604.||shot==633.||shot==870.){
        vec3 N=normal*basis;
        float noise=fb(vec3(p*vec2(3.1,6.32),.127*t));
        float key=smoothstep(-.031,.281,dot(N,normalize(vec3(-.898,.486,.077))));
        if(robot){
            c*=.466+.437*key+.211*rim;
            if(cat<.739)c*=.287+.936*key;
            c+=vec3(1.11,.867,.548)*rim*(.19+.98*key);
        }
        if(shot==549.||shot==570.||shot==582.){
            float near=window(t,563.,572.,581.,596.);
            float h=p.y-.29*p.x;
            float flame=bell((h+.192)/.637);
            if(!person){
                float stripe=fb(vec3(p.x*2.7,h*52.,t*.26));
                c=c*vec3(.33,.217,.173)+vec3(1.673,.266,.036)*pow(stripe,2.)*flame*near;
            }else{
                float field=sat(.716+.917*N.y-.271*N.x);
                c+=near*vec3(1.257,.402,.079)*rim*field*1.652;
                c+=near*vec3(.981,.336,.021)*max(.0,light-.326);
            }
            vec2 a=loc7(37,vec3(.0,.0,-.079));
            vec2 b=loc7(28,vec3(.0,.0,-.089));
            float flare=length(p-mix(a,b,smoothstep(573.,578.,t)));
            c+=vec3(7.321,2.374,.343)*bell(flare/.22)*near;
            if(t>583.&&person)c+=vec3(.233,.184,.107)*key;
        }
        if(shot==604.){
            float swipe=smoothstep(609.,618.,t);
            vec2 start=mix(vec2(-.641,.071),loc7(37,vec3(.0,.0,-.068)),swipe);
            vec2 h=p-start;
            float d=length(h)-.251*(noise-.537);
            c+=vec3(7.811,2.629,.113)*bell(d/.376)*(.367+noise);
            c+=vec3(4.41,4.09,1.17)*bell(d/.161);
            if(!person)c+=vec3(.97,.114,.023)*smoothstep(.13,.73,noise);
        }
        if(shot==633.){
            vec2 h=p-loc7(24,vec3(.0,.0,.213));
            vec2 rotated=vec2(h.x+.25*h.y,h.y-.28*h.x);
            float u=atan(rotated.y*2.66,rotated.x);
            float d=length(rotated*vec2(1.,2.66));
            float sweep=sin(u-.406*(t-633.));
            float path=bell((d-.666)/.078)+.319*bell((d-.67)/.19);
            if(!person){
                float cloud=smoothstep(.517,.752,noise);
                c=mix(vec3(.021,.031,.118),vec3(.441,.523,.716),cloud)+.097*c;
            }
            if(!person||rotated.y<.0)c+=vec3(4.719,1.942,.046)*path*smoothstep(-.077,.533,sweep);
            c+=vec3(3.42,2.13,.359)*bell(length(p-loc7(37,vec3(.0,.0,-.067)))/.097);
        }
        if(shot==870.){
            float d=abs(p.x-.032*p.y-.224);
            c+=vec3(8.33,4.769,.312)*(1.-smoothstep(.079,.181,d));
            c+=vec3(4.117,3.871,3.291)*bell(d/.081);
        }
    }else if(shot==650.||shot==663.){
        float v=p.y-.246*p.x;
        float energy=fb(vec3(p.x*.351,42.*v,t*.11));
        if(t<671.){
            float d=length((p-vec2(-.16,.191))*vec2(.77,1.761));
            float u=d-.439+.014*(energy-.5)+.051*sin(.476*t);
            float arc=(1.-smoothstep(.012,.044,abs(u)))*smoothstep(-.006,.214,p.y+.261*p.x);
            c+=vec3(4.66,1.973,.066)*arc;
            c+=vec3(1.98,1.479,.295)*bell(u/.035)*smoothstep(.061,.226,p.y);
        }
        if(!robot&&t>=663.){
            c+=vec3(.527,.919,3.982)*flash7(p,vec2(-.97,-.323),vec2(.959,.245),floor(t*.489),.0057);
        }
        if(robot){
            vec2 a=loc7(28,vec3(.0,.0,-.04));vec2 b=loc7(37,vec3(.0,.0,-.04));
            c+=vec3(2.628,1.116,.097)*(bell(length(p-a)/.121)+bell(length(p-b)/.148));
        }
        float blast=window(t,690.,699.,706.,710.);
        if(blast>.0){
            float k=smoothstep(-.071,.003,p.x-.103*p.y+.22*(energy-.4));
            vec3 reveal=mix(vec3(5.97,4.83,2.316),clamp(texture(colors,uv).rgb*.187,.0,.486),k);
            c=mix(c,reveal,blast*.995);
        }
    }else if(shot==1969.){
        if(!person){
            vec3 a=rd*vec3(3.31,4.7,3.7)+vec3(.011*t,67.,1.);
            float cloud=smoothstep(.564,.82,fb(a));
            float streak=1.-smoothstep(.024,.21,distance(c.r,c.b));
            float tail=smoothstep(.817,1.642,light)*streak;
            vec3 sky7=mix(vec3(.019,.034,.157),vec3(1.13,1.21,1.42),cloud);
            c=mix(mix(sky7,c,.247),c,max(tail,smoothstep(.671,1.56,c.r)));
        }
    }
    if(shot==2178.){
        float u=smoothstep(2187.,2243.,t);
        float h=p.y+.224*p.x;
        float stripe=fb(vec3(.718*p.x+t*.382,h*29.,.129*t));
        float n1=n(vec3(p.x*1.23,367.*h,21.+floor(t*.818)));
        float wave=smoothstep(.311,.749,stripe);
        if(!person){
            if(cat<.1)c*=.38+.579*stripe;
            else c*=.157;
        }else{
            c*=.639+.293*wave;
            c+=vec3(1.04,.729,.369)*rim*.537;
            if(!robot)c=mix(c,vec3(1.113,.987,.871),.091+.144*u);
        }
        for(int j=0;j<2;j++){
            int index=j==0?27:36;
            vec2 hand=loc7(index,vec3(.0,.0,-.107));
            vec2 elbow=loc7(index-1,vec3(.0,.0,.0));
            vec2 flow=elbow-hand;
            float L=length(flow);
            float dv=dot(p-hand,normalize(flow));
            float o=length(p-hand-normalize(flow)*dv);
            float ramp0=smoothstep(.146,.572,L);
            float edge=window(dv,-.068,.016,.77,1.914)*bell(o/(.111+max(.0,dv)*.132));
            float k=smoothstep(.679,.824,n1)*edge;
            c+=ramp0*vec3(.791,.626,.456)*k*(.681+.663*wave);
            c*=1.-.596*edge*ramp0*(1.-smoothstep(.138,.326,n1));
            if(!person)c+=vec3(1.174,1.036,.914)*edge*ramp0*(.14+wave);
        }
        float curl=abs(h+.061+.291*sin(.172*t+1.82*p.x)+.094*(stripe-.497));
        float wake=bell(curl/.139)*u*smoothstep(-.6,.184,p.x+.719);
        c+=vec3(.147,.269,.567)*wake*(.41+.927*wave);
        c+=vec3(.881,.697,.251)*bell((h+.266*sin(t*.664))/.023)*.381*wave;
    }
    return c;
}


// V8. World-grounded hot cracks, stratified clouds and moving rim lights.
vec3 magma8(vec2 p,float t,float heat){
    float a=rock(vec3(p*.92,3.437));
    float b=rock(vec3(p*3.1+1.6*a,17.91));
    float m=fb(vec3(p*.51+.341*a,t*.023));
    float h=a+.653*(b-.486)+.22*(m-.47)+.169*heat;
    vec3 stone=vec3(.012,.007,.014)*(.46+1.04*b);
    stone+=vec3(.378,.131,.097)*smoothstep(.657,.837,b)*smoothstep(.3,.591,a);
    float u=smoothstep(.491,.813,h);
    return stone+vec3(2.93,.179,.008)*u*u+vec3(5.61,2.817,.137)*smoothstep(.656,.913,h);
}
vec3 steam8(vec2 p,float t){
    vec3 q=vec3(p*vec2(3.5,4.),t*.007);
    float f=fb(q+vec3(4.,-t*.047,.0));
    float a=fb(2.2*q+.741*f+vec3(2.1,-t*.038,2.));
    float b=rock(6.*q+vec3(a,f,.017*t));
    float k=.72*f+.49*a+.154*(b-.5);
    vec3 smoke=mix(vec3(.154,.128,.128),vec3(.579,.494,.414),smoothstep(.384,.657,k));
    smoke+=smoothstep(.536,.565,k)*vec3(.198,.163,.156)+smoothstep(.643,.667,k)*vec3(.364,.343,.301);
    return smoke*(.729+.526*b);
}
vec3 retake8(vec3 c,vec2 p,vec3 rd,float dist){
    float cat=texture(colors,uv).a;
    vec4 G=texture(normalBuffer,uv);
    vec3 N=G.xyz*2.-1.;
    float rim=pow(1.-sat(dot(N,-rd)),2.27);
    bool actor=cat>.36;
    bool robot=actor&&G.w<.52;
    bool face=actor&&cat<.729;
    bool chip=cat>.118&&cat<.27;
    float t=source;
    if(shot==263.||shot==450.||shot==535.||shot==582.||shot==710.){
        if(actor){
            if(robot){
                c+=vec3(.947,.711,.379)*rim*sat(-N.x+.173);
                if(face)c+=smoothstep(.041,.19,c.r)*vec3(.068,.053,.039)*smoothstep(-.031,.073,dot(N,vec3(-.63,-.57,.028)));
            }else if(face)c=mix(c,c*vec3(1.31,1.21,1.136)+vec3(.051,.028,.022),.683);
            else if(G.w>.94&&c.b>.128)c+=vec3(.283,.29,.331)*(.46+.54*rim);
        }else if(shot==582.)c*=.431;
    }
    if(shot==1053.){
        float v=fb(vec3(p*5.,.016*t));
        if(!actor)c=mix(c,steam8(p,t),.91*smoothstep(.267,.512,v+.176*p.y));
        if(actor)c*=1.69;
    }
    if(shot==1298.||shot==1341.||shot==1454.||shot==1529.||shot==1593.||shot==1652.||shot==1677.){
        vec2 q=p;
        float smoke=fb(vec3(p*4.12+vec2(.0,-.036*t),t*.014));
        bool wide=shot==1298.||shot==1341.;
        float o=shot==1298.?.0:.328;
        if(!actor && (!chip||dist>5.)){
            vec3 banks=steam8(q+vec2(.08*smoke,.0),t);
            if(wide){
                float h=.018-p.y+(shot==1341.?.021:-.05)+.105*(smoke-.5);
                float d=max(.096,h+.101);
                float w=abs(p.x-o)/d;
                vec3 stone=magma8(vec2((p.x-o)*6./d,3.68/d),t,-.271);
                float path=(1.-smoothstep(.671,1.304,w+1.37*(smoke-.5)+.136*sin(1.728/d)))*smoothstep(.015,.092,h);
                stone+=.12*banks*smoothstep(.463,.792,smoke);
                vec3 crest=mix(banks,stone,path);
                c=mix(c,crest,.872+.115*path);
            }else{
                float u=shot==1652.?smoothstep(1657.,1666.,t)*smoothstep(.168,.332,p.y+smoke*.12):.0;
                c=mix(c,banks,.916*(1.-u));
            }
        }else if(actor){
            float k=smoothstep(-.04,.38,N.z-.281*N.x);
            c=vec3(1.074,1.021,.926)*c*(.89+.321*k);
            c+=rim*vec3(1.08,.904,.619)*(.23+.54*k);
            if(face&&robot)c+=smoothstep(.041,.19,c.r)*vec3(.093,.077,.038)*k;
            if(face&&!robot)c=c*1.179+.046;
            if(!robot&&!face&&c.b>.111)c+=vec3(.216,.247,.301);
        }
        if(shot==1529.||shot==1593.||shot==1652.||shot==1677.){
            float z=window(t,1537.,1551.,1559.,1573.);
            float qy=p.y+.475-.027*(t-1540.)-.214*p.x+.156*(smoke-.5);
            float veil=bell(qy/.114)*z;
            c=mix(c,vec3(1.296,1.169,.948),veil*(.024+.139*smoke));
            float gate=window(t,1627.,1634.,1643.,1651.)+window(t,1656.,1661.,1667.,1676.);
            float boost=window(t,1648.,1664.,1675.,1684.);
            for(int j=0;j<2;j++){
                vec2 a=loc7(j==0?26:35,vec3(0.,0.,-.048));
                float s=j==0?-1.:1.;
                vec2 b=a+vec2(.194*s,-.37);
                if(gate>.0)c+=vec3(1.82,2.29,6.75)*gate*flash7(p,a,b,floor(t*.591)+s,.005);
                c+=vec3(1.921,.639,.025)*boost*bell(length(p-a)/.147);
            }
        }
    }
    if(shot==1683.||shot==1886.){
        bool closeup=shot==1683.;
        float blow=closeup?smoothstep(1683.,1702.,t):.217;
        float finale=closeup?smoothstep(1751.,1783.,t):.0;
        vec3 w=eye+rd*dist;
        float s0=rock(vec3(p*vec2(6.,5.),5.4));
        float h=p.y-.219*p.x+.131-(s0-.5)*.31;
        if(!actor&&!chip){
            vec2 point=closeup?w.xy*vec2(15.,12.):vec2(p.x*12.,p.y*14.);
            vec3 lava=magma8(point,t,.241+.124*blow+.131*finale);
            float sky=closeup?.0:smoothstep(.029,.13,h);
            c=mix(lava,vec3(.004,.008,.014)*(.642+.98*s0),sky);
        }else if(chip)c=c*.163+vec3(.6,.043,.002)*sat(-N.z)*s0;
        else{
            c*=vec3(1.04,.361,.137);
            c+=vec3(.621,.103,.013)*rim*(.191+.807*max(-N.z,.0));
        }
        float spark=closeup?window(t,1718.,1733.,1753.,1773.):.853;
        for(int j=0;j<2;j++){
            float s=j==0?-1.:1.;
            vec2 a=closeup?loc7(j==0?27:36,vec3(.0,.0,-.123)):vec2(s*.276,-.16);
            vec2 v=p-a;
            float y=-v.y;
            float x=abs(v.x-.072*s*y+.056*y*(s0-.5));
            if(closeup){
                float d=max(.009,.024+.061*y+.019*finale);
                float f=window(y,-.025,.03,.37,.631);
                float flow=bell(x/d)+.278*bell(x/(d*3.7));
                c+=vec3(11.211,5.04,.92)*flow*f*(.274+blow);
                c+=vec3(4.,.957,.014)*bell(length(vec2(x*.49,y-.247))/.127)*blow;
                c+=vec3(6.68,2.739,.029)*bell(length(v)/.065)*blow;
            }
            if(spark>.0)for(int k=0;k<3;k++){
                float m=float(k);
                vec2 b=a+vec2((m-1.08)*s*.616+.102*sin(t*.21+m),-.383+.56*mod(m+1.,1.77)+.151*sin(2.65*s+.41*t));
                c+=vec3(2.136,3.471,11.6)*flash7(p,a,b,s*(.315+floor(t*.637))+m*4.13,.003+.004*spark)*spark;
            }
        }
        if(!actor)c+=vec3(2.681,.691,.007)*bell((p.y+.061)*4.8)*finale;
    }

    if(shot==1787.||shot==1902.){
        float a=rock(vec3(p*vec2(5.1,8.)+vec2(.0,-.013*t),3.08));
        float ridge=.274+.352*p.y+.176*(a-.5)-(.32+p.x+.382);
        float tear=shot==1902.?window(t,1907.,1911.,1915.,1922.):.0;
        if(!actor){
            if(rd.z>.0)c=mix(c,c*vec3(.533,.538,.831),.62);
            c=mix(c,vec3(.018,.019,.025)*(.231+1.52*a),smoothstep(.018,.122,ridge));
            float v=length(p-vec2(.386,-.512));
            c+=vec3(.289,.353,.424)*tear*smoothstep(.17,.76,a)*bell((v+.213*(a-.45)-.068*(t-1907.))/.117);
        }else if(face)c*=1.14;
        if(tear>.0){
            float u=p.y-.077*p.x;
            float stroke=fb(vec3(p.x*1.92+2.91*t,u*158.,t*.057));
            c+=vec3(1.02,.978,.921)*smoothstep(.692,.887,stroke)*tear;
        }
    }
    if(shot==1922.||shot==1929.){
        if(!actor){
            vec3 P=eye+dist*rd;
            float rough=fb(P*vec3(3.68,.816,.46));
            float dust=window(t,1926.,1931.,1948.,1956.);
            float warm=smoothstep(.182,.541,c.r);
            float broad=.0;
            if(abs(P.x)<27. && t<1959. && dist<48.){
                for(int k=0;k<2;k++){
                    float s=k==0?-1.:1.;
                    vec3 foot=joints[k==0?2:24][3].xyz;
                    float dy=foot.y-P.y;
                    float mid=foot.x-s*.177*dy;
                    float d=abs(P.x-mid+.281*(rough-.476));
                    float radius=.076+.079*max(.0,dy)+.212*rough;
                    float tail=window(dy,-.091,.361,11.,39.);
                    broad=max(broad,bell(d/radius)*tail);
                }
            }
            vec3 rockdust=vec3(1.314,1.203,1.03)*(.715+.618*rough);
            c=mix(c,rockdust,sat((.407*broad+.74*broad*dust)*(.639+.631*rough)));
            if(!chip)c=mix(c,vec3(.536,.474,.364)*(.721+.694*rough),.39*dust*(1.-warm)*(1.-broad));
        }
    }
    if(shot==2178.){
        for(int j=0;j<2;j++){
            int m=(j==0?27:36);
            vec2 a=loc7(m,vec3(.0,.0,-.095));
            vec2 fore=loc7(m-1,vec3(.0));
            vec2 v=fore-a;
            float z=length(v);
            vec2 u=v/max(.0001,z);
            vec2 q=vec2(dot(p-a,u),dot(p-a,vec2(-u.y,u.x)));
            float k=smoothstep(.319,.696,z);
            float arc=length((q-vec2(.069,.0))*vec2(.683,1.))-.133;
            float gate=window(q.x,-.167,-.079,.052,.14);
            float wave=fb(vec3(p.x*1.46,p.y*39.,source*.54));
            float wake=bell((arc+.046*(wave-.53))/.012)*gate;
            if(!robot)c+=vec3(1.794,1.561,1.164)*wake*k*(.22+.943*wave);
            if(!actor)c+=vec3(.749,.692,.578)*k*bell(q.y/.162)*window(q.x,-.078,.02,.38,.96);
        }
    }
    if(shot==2862.||shot==2889.){
        float h=window(t,2883.,2895.,2947.,2965.);
        if(!actor)c=c*.942+vec3(.327,.26,.163)*(.683+.389*rock(vec3(p*9.2,2.)));
        if(robot){
            if(!face)c+=vec3(.749,.311,.071)*rim*h*.394;
            else c*=1.087;
        }
        for(int j=0;j<2;j++){
            vec2 center=loc7(j==0?27:36,vec3(.0,.0,-.026));
            float ring=length(p-center);
            float push=window(t,2885.,2889.,2894.,2907.);
            c+=vec3(1.692,.603,.069)*bell((ring-.156-.017*(t-2887.))/.021)*push*.397;
        }
    }
    if(shot==3026.||shot==3128.){
        float f=fb(vec3(p*vec2(4.2,4.61)+vec2(-.056*t,.041*t),.057*t));
        float v=shot==3026.?p.x-.173+.319*p.y:-p.x-.067+.189*p.y;
        float hot=smoothstep(-.392,.491,v+.474*(f-.493));
        vec3 bright=vec3(6.817,2.931,.398)*(.627+.531*f);
        if(!actor){
            c=mix(vec3(.286,.024,.009),bright,smoothstep(-.657,.289,v+1.019*(f-.5)));
            c+=vec3(3.36,2.439,.951)*hot;
        }else{
            float back=sat(.5+.61*(shot==3026.?N.x:-N.x));
            c=c*mix(vec3(.661,.213,.127),vec3(1.415,.893,.42),back);
            c+=vec3(5.159,1.411,.092)*rim*(.165+.847*back);
            c+=vec3(1.336,.461,.032)*pow(back,4.2)*smoothstep(.022,.17,c.r);
            if(!robot)c*=vec3(.93,.39,.339);
        }
        c+=vec3(2.89,1.192,.142)*hot*hot*(.164+.281*f);
        c+=vec3(1.07,.62,.088)*bell((p.y-.101*p.x+.156+.038*sin(.134*t))/.023)*hot;
    }
    if(shot==3172.){
        if(!actor)c=mix(c,vec3(.041,.091,.313)*(.837+.613*fb(vec3(rd*5.14))),.871);
        else if(robot)c+=vec3(.823,.662,.369)*rim*.6;
        else if(face)c*=1.139;
        float afterglow=(1.-smoothstep(3196.,3208.,t));
        c=mix(c,actor?c*vec3(1.31,.85,.56)+vec3(.617,.243,.021):vec3(.184,.028,.019),afterglow);
        c+=vec3(.342,.133,.016)*afterglow*bell((p.x+.51)*6.);
    }

    return c;
}
vec3 finish(vec3 c,vec3 rd,float L) {
    vec2 xy=uv-.5;xy.x*=1.77778;
    float rho=length(xy);
    if(meta.x==1.){
        float a=clamp((source-4731.)/44.,0.,1.);vec2 st=.5+(uv-.5)*(1.04-.079*a);
        float m=texture(paint,st).r;
        return vec3(.002,.0005,.001)+m*vec3(1.07,.00002,.00018)*smoothstep(.0,.21,a);
    }
    c=art(c,xy,L,texture(colors,uv).a);
    vec3 unlit=c;
    if(shot==750.||shot==1922.||shot==1929.||shot==2020.)c=jetwake(c,rd,L);
    else c=slipstream(c,rd,L);
    c=clouds(c,rd,L);
    float glow=.0;
    for(int i=0;i<6;i++){
        vec4 p=spots[i];
        if(p.w<=.0)break;
        vec3 q=p.xyz-eye;
        glow+=halo(q,rd,L,p.w);
        float line=abs(dot(q-rd*dot(q,rd),basis[1]));
        glow+=.262*bell(line/(.012*p.w))*smoothstep(-.3,.0,L-dot(q,rd))*bell(length(cross(rd,q))/(p.w*2.39));
    }
    for(int i=0;i<6;i++){
        vec4 p=beams[2*i],q=beams[2*i+1];if(p.w<=0.)break;
        glow+=hotray(p.xyz-eye,q.xyz-eye,rd,L,p.w)*q.w;
    }
    if(shot<2519.){
        float turbulence=fb(rd*35.+vec3(tm*1.357,0.,-tm*3.49));
        float curls=rock(rd*57.+n(46.*rd-tm*3.)+tm*2.41);
        float a=smoothstep(.249,.733,.631*turbulence+.369*curls);
        if(status.w>0.){
            glow=glow*(.149+.695*a*a);
            c+=vec3(1.11,.337,.042)*status.w*bell((a-.62)/.182)*smoothstep(.11,1.05,glow);
        }
        glow*=.594;
        if(shot==395.||shot==428.||shot==663.||shot==1683.) {
            float rad=length(xy-vec2(.0,-.098));
            float wave=smoothstep(.229,.813,turbulence)*smoothstep(.191,.649,curls);
            c*=1.-.27*smoothstep(.83,3.6,c.r)*(1.-wave);
            glow*=.564+.841*wave;
            c+=vec3(1.631,.657,.174)*wave*wave*smoothstep(.167,1.538,glow);
        }
    }
    if(meta.x==6.){
        if(shot==4090.)c+=glow*vec3(.044,1.36,.103);else c=mix(c,vec3(dot(c,vec3(.32,.56,.12))),.46);
        c*=vec3(.977,.907,.898);
    } else c+=glow*vec3(2.671,.841,.067)+glow*glow*vec3(.86,.767,.413);
    if(meta.x==2.){
        vec4 G=texture(normalBuffer,uv);
        vec3 N=G.xyz*2.-1.;
        float edge=1.-sat(dot(N,-rd));
        float tear=fb(vec3(xy.x*197.,xy.y*101.,floor(source*.51)*.37));
        if(G.w>.61&&G.w<.87){
            vec3 B=transpose(basis)*N;
            float slash=bell((B.x-.35*B.y+.26+.249*(tear-.5))/.163);
            float crest=sat(-.341+1.634*c.r+.117*B.y+.296*B.z+.319*(tear-.44));
            float etched=smoothstep(.164,.651,edge+.858*(tear-.47));
            c=mix(vec3(.007,.0001,.002),vec3(1.83,.054,.103),crest);
            c+=vec3(2.63,1.117,1.08)*slash*smoothstep(.35,.81,crest);
            c*=1.-.984*etched;
            c*=1.-.78*smoothstep(.213,.467,edge);
        }else if(G.w>.89){
            if(c.g<1.)c=c*vec3(1.317,.639,.409)+vec3(.166,.011,.016)*edge*edge;
        }else if(G.w<.15){
            c=vec3(.007,.0,.003)+vec3(.136,.007,.016)*bell((rho-.214)*5.762)*tear;
        }
    }
    if(meta.x==4.){
        c=pressure(c,rd,L);
        vec3 normal=normalize(vec3(1.,-.141,.29));
        float u=source-4898.;
        vec3 origin=vec3(.295,-.013,1.65);
        c=shock(c,rd,L,origin-.019*u*normal,normal,.081+.036*u,.091,window(u,.0,1.,4.1,13.),u*.168);
        c=shock(c,rd,L,origin-.011*u*normal,normal,.089+.011*u,.059,.781*window(u,1.2,3.,7.4,17.),u*.127);
        c=shock(c,rd,L,origin+.057*(u-24.)*normal,normal,.16+.187*(u-23.),.124,.81*window(u,22.,25.,27.3,34.5),u*.551);
    }
    if(shot==486.||shot==4609.){
        bool early=shot==486.;
        float d=source-(early?488.:4614.);
        vec3 A=early?joints[33][3].xyz:joints[42][3].xyz;
        vec3 N=early?vec3(-.476,-.873,-.1):vec3(.731,-.681,.044);
        c=shock(c,rd,L,A-.019*d*N,N,.094+.05*d,.089,.776*window(d,.0,1.,4.2,9.9),.195*d);
    }
    if(shot==2178.){
        for(int j=0;j<2;j++){
            int m=9*j;
            vec3 v=trail[m].xyz-trail[m+3].xyz;
            float intensity=smoothstep(.113,.466,length(v));
            if(intensity>.02)c=shock(c,rd,L,trail[m].xyz,normalize(v),.183,.138,.613*intensity,source*.313);
        }
    }
    if((shot==428.||shot==395.)&&source<441.){
        vec2 h=vec2(xy.x,xy.y+.191);
        float q=smoothstep(399.,441.,source);
        float v=length(h);
        float wave=bell((v-(.212+.478*q))/.012)+.24*bell((v-(.209+.478*q))/.044);
        c+=vec3(1.22,.71,.176)*smoothstep(-.04,.031,h.y)*wave*window(source,410.,425.,435.,442.);
    }
    if(shot==815.||shot==840.){
        vec2 v=xy+vec2(.199,.078);
        float r=length(v);
        float phi=atan(v.y,v.x);
        float h=source-828.;
        float edge=.305+.019*h+.018*sin(2.*phi+.049*h);
        float q=window(source,828.,836.,847.,866.)*smoothstep(2.11,2.582,L);
        float width=.014+.024*smoothstep(.05,.8,cos(phi-.22*h));
        float u=bell((r-edge)/width)+.212*bell((r-edge+.052)/.012);
        c+=q*smoothstep(-.42,.74,cos(phi*1.77-.1*h))*u*vec3(.432,.576,.812);
    }
    if(meta.x==5.)c=wake(c,rd,L);
    float a=atan(xy.y,xy.x);
    if(status.y>.0){
        float fw=meta.x==2.?176.:88.;
        vec2 seed=vec2(floor(a*fw),floor(source*.42));
        float r=noise2d(seed);
        float u=noise2d(seed+.415);
        float ink=smoothstep(.414+.265*r,.898,rho)*status.y;
        float thin=bell((fract(a*fw)-.464)/(.018+.142*u));
        if(meta.x==2.){
            c*=1.-.957*thin*ink;
            c+=vec3(.258,.006,.006)*ink*smoothstep(.46,.951,u);
        }else c+=vec3(.274,.235,.198)*ink*thin;
    }
    if(meta.z>.01){
        vec2 d=xy+vec2(.023*sin(tm*8.),.018*cos(tm*5.));
        float r=length(d);float ang=atan(d.y,d.x);
        float root=meta.z;
        float lock=smoothstep(2586.,2611.,source);
        float sweep=cos(ang+tm*2.628);
        float vane=bell((r-.292)*94.)*smoothstep(.956,.997,cos(ang*4.-(1.-lock)*4.6));
        float pointer=bell((r-.319)*167.)*smoothstep(.968,.991,cos(4.*ang+.786));
        float marker=bell((r-.257)/.002)+.58*bell((r-.268)/.001)+.76*bell((r-.213)/.0013);
        marker+=.71*bell((r-.239)/.012)*pow(abs(sin(56.*ang)),21.);
        marker+=.51*bell(min(abs(d.x),abs(d.y))/.00127)*(smoothstep(.016,.061,r)-smoothstep(.132,.151,r));
        marker+=.32*bell((abs(d.x)-.529)/.002)*step(.48,fract(d.y*57.));
        marker+=.21*bell((abs(d.y)-.351)/.0023);
        marker+=.10*bell((d.y-.49*sin(tm*3.71))/.012);
        marker+=.86*vane+.752*pointer+.61*smoothstep(.773,.992,sweep)*bell((r-.229)/.0067);
        marker+=.15*bell((r-.261)/.041)*smoothstep(.86,.99,sweep);
        c=mix(c,c*vec3(.477,.376,.301)+vec3(1.17,.543,.047)*(.089+marker+glow),sat(root));
    }
    if(meta.w>.003)c+=meta.w*corona(xy,L);
    c+=vec3(1.73,.731,.21)*status.z*status.z*(meta.x==5.?.012:.091);
    c=mix(c,c*vec3(.68,.128,.074)+vec3(.023,.0,.0),wind.w);
    float burn=pow(meta.y,1.511)*(.39+.81*bell(rho*1.937));
    if(shot==363.||shot==663.){
        float fire=fb(vec3(xy*8.,.221*source));
        float shell=rock(vec3(xy*14.1,source*.417));
        float q=shot==363.?window(source,381.,385.,398.,401.):window(source,696.,701.,706.,710.);
        float v=dot(c,vec3(.26,.61,.13));
        c=mix(c,c/(1.+.077*v)*(.382+.898*smoothstep(.296,.641,fire)),q);
        burn*=.04+.91*smoothstep(.23,.676,fire*shell+.32*shell);
        c+=vec3(1.86,.461,.003)*bell((fire+shell-.994)*8.47)*q;
    }
    if(shot==604.||shot==570.||shot==582.){
        float y=dot(c,vec3(.251,.647,.102));
        c=mix(c,c/(1.+.213*y)*vec3(1.37,.83,.393),smoothstep(.526,3.16,y)*.957);
        burn*=.431;
    }
    if(shot==604.){
        float f=fb(vec3(xy*vec2(4.,7.),.29*source));
        float m=smoothstep(.343,.718,f);
        c=min(c,vec3(5.0,2.192,.348)*(.561+1.78*m)+.071);
        float idx=texture(colors,uv).a;
        if(idx>.533&&idx<.712)c=mix(c,unlit,.835);
    }
    if(shot==633.)c=min(c,vec3(5.,3.47,1.01));
    if(shot==2178.)burn*=.121;
    if(shot==486.||shot==1082.||shot==1093.||shot==1829.)return master7(c,xy,rd,L);
    return accents7(c+burn*vec3(2.21,1.318,.821),xy,rd,L);
}

// V9. Draw edges after volumetric lighting. Work at the actual film sampling
// density so ink does not swell when the lens tracks away from the face.
vec3 contour9(vec3 c, float L, vec3 rd){
    float mat=texture(colors,uv).w;
    if(mat<.35)return c;
    vec4 bu=texture(normalBuffer,uv);
    vec3 N=bu.xyz*2.-1.;
    float ze=toDist(texture(depth,uv).r);
    float span=max(1.,floor(size.x/1560.+.5));
    vec2 dx=vec2(span,0.)/size, dy=vec2(.0,span)/size;
    float gap=0., crease=0.;
    for(int j=0;j<4;j++){
        vec2 q=uv+(j<2?dx:dy)*((j%2)==0?1.:-1.);
        vec4 v=texture(normalBuffer,q);
        float z=toDist(texture(depth,q).r);
        float jump=(z-ze)/max(.09,ze);
        gap=max(gap,jump);
        float bend=1.-dot(N,v.xyz*2.-1.);
        crease=max(crease,smoothstep(.158,.574,bend)*(1.-smoothstep(.057,.163,abs(jump))));
    }
    float skin=1.-smoothstep(.68,.85,mat);
    float ink=max(.86*smoothstep(.012,.055,gap),(.58-.313*skin)*crease);
    float light=dot(c,vec3(.232,.651,.117));
    float warm=sat(dot(N,basis*normalize(vec3(-.63,.61,.19))));
    vec3 edge=mix(vec3(.019,.013,.028),vec3(.101,.064,.043),warm);
    float mask=(1.-smoothstep(.783,.985,light))*.79+.21;
    return mix(c,min(c,edge+.18*c),ink*mask*.834);
}
// Each shard has its own trajectory, angular velocity, broad faces and bevel.
// Its position is evaluated in the lens frustum, not sampled from a plate.
vec3 grit9(vec3 c,vec2 p,float time0,float off,int count,float gain,vec2 aim,float size0){
    for(int j=0;j<count;j++){
        float k=float(j)+off;
        vec3 r=vec3(fract(k*.6180339),fract(k*.439817),fract(k*.73205));
        float age=fract(time0*(.54+r.y*.72)+r.z);
        vec2 o=(r.xy-.5)*vec2(2.13,1.394);
        o+=aim*(age-.5)*(.317+1.09*r.z);
        o.y-=.35*(age-.47)*(age-.47);
        float rad=(.009+.076*pow(r.z,3.))*size0*(.73+.89*age);
        vec2 d=p-o;
        if(max(abs(d.x),abs(d.y))>rad*1.83)continue;
        float tilt=k*7.547+age*(3.+5.*r.y);
        vec2 q=mat2(cos(tilt),sin(tilt),-sin(tilt),cos(tilt))*d/rad;
        q.y*=1.+.83*r.x;
        float h=max(max(q.x-.22*q.y,-q.x-.371*q.y-.19),max(q.y+.26*q.x,-q.y+.217*q.x));
        h=max(h,dot(q,vec2(-.67,.91))+.083);
        float inside=1.-smoothstep(.834,.89,h);
        float a=smoothstep(.021,.046,dot(q,vec2(.76,.41))-.12);
        float b=smoothstep(.36,.396,q.y-.23*q.x);
        vec3 m=mix(vec3(.009,.006,.009),vec3(.071,.049,.039),a)+vec3(.163,.114,.063)*b;
        if(off>90.)m+=vec3(1.331,.317,.038)*smoothstep(.58,.89,h)*sat(q.y+.274);
        c=mix(c,m,gain*inside*window(age,.0,.13,.82,1.));
    }
    return c;
}

vec3 atmosphere9(vec3 c,vec2 p,vec3 rd,float dist){
    float mat=texture(colors,uv).w;
    vec4 gb=texture(normalBuffer,uv);
    vec3 N=gb.xyz*2.-1.;
    bool body=mat>.35, G=body&&gb.w<.52, face=body&&mat<.72;
    bool stone=mat>.1&&mat<.3;
    float t=source;
    float l=dot(c,vec3(.256,.65,.094));
    float rim=pow(1.-sat(dot(N,-rd)),2.6);
    if(!body&&!stone&&shot<477.){
        float glow=fb(rd*vec3(53.,11.,23.)+.028*tm);
        if(shot==0.||shot==72.||shot==106.||shot==182.||shot==263.||shot==450.){
            float floor9=smoothstep(-.032,.094,-rd.z+.067*(glow-.5));
            vec3 sunlit=vec3(.876,.741,.511)*(.346+.631*sat(l*1.77)+.269*glow);
            vec3 wall=vec3(.057,.046,.047)*(.316+1.33*glow)*(.36+sat(l));
            c=mix(c,mix(wall,sunlit,floor9),.736);
            if(shot==182.||shot==106.)c*=.41+.59*smoothstep(.13,.311,-rd.z);
            if(shot==263.){
                float a=smoothstep(-.006,.119,-rd.z);
                c=c*(.472+.516*a)+vec3(.088,.067,.046)*(.66+.915*glow)*(1.-a);
            }
        }
    }
    if(shot==395.||shot==428.){
        vec2 a=p+vec2(.054,.246);
        float rad=length(a),phase=atan(a.y,a.x);
        float f=smoothstep(398.,424.,t);
        float arc=rad-.271-f*.512;
        vec3 cell=vec3(a*vec2(5.,6.)/(.71+.54*f)-vec2(.0,t*.024),.039*t);
        float q=fb(cell+.39*rock(cell*1.681));
        float w=fb(vec3(phase*5.,rad*3.-t*.211,.013*t));
        float h=arc+.246*(q-.553)+.084*(w-.5);
        float band=smoothstep(.297,.631,q+.107*w);
        float region=(1.-smoothstep(-.104,.072,h))*smoothstep(-.107,.096,a.y-.104*a.x);
        if(!body&&!stone){
            vec3 coal=mix(vec3(.116,.023,.008),vec3(2.34,.442,.013),smoothstep(.241,.462,q));
            vec3 molten=mix(coal,vec3(7.41,3.74,.477),band);
            molten+=vec3(5.,3.72,2.)*smoothstep(.574,.804,q+.061*w);
            c=mix(c,molten,.852*region);
            c*=1.-.516*smoothstep(.012,.127,h)*smoothstep(.011,.152,a.y);
            c+=vec3(5.51,3.03,.671)*bell((arc+.011*(w-.514))/.011)*smoothstep(-.14,.043,a.y);
            c+=vec3(1.713,.826,.263)*bell((a.y-.123*p.x-.031)/.021)*(.387+.713*f);
        }else if(G){
            c*=vec3(.733,.679,.631);
            c+=rim*vec3(2.223,1.52,.576)*smoothstep(-.21,.281,(N*basis).y);
        }
        if(!body)c=grit9(c,p,(t-399.)*.03,141.6,29,.92,vec2(.18,.352),.878);
    }
    if(shot==486.){
        float s=p.y-.198*p.x;
        float streak=n(vec3(p.x*4.2-.31*t,s*213.,3.1));
        if(!body&&!stone){
            float stripe=smoothstep(.581,.917,streak)*smoothstep(.143,.76,abs(p.x));
            c+=vec3(.448,.413,.346)*stripe;
            c*=.374+.691*(1.-smoothstep(.05,.342,s));
        }
        if(stone)c*=vec3(.513,.478,.403);
        if(G){
            float near9=1.-smoothstep(.66,1.426,dist);
            c=mix(c,c*vec3(.463,.441,.44)+vec3(.026,.021,.016),near9);
            c+=vec3(.756,.738,.613)*rim*near9;
        }
        if(!body){
            vec2 q=loc7(33,vec3(.0,.0,-.034));
            float wake=length((p-q)*vec2(.88,1.));
            float f=window(t,487.,490.,501.,529.);
            float d=bell((wake-.278-.071*(streak-.5))/.044);
            c+=f*vec3(1.271,1.177,1.031)*d*smoothstep(-.03,.166,p.x-q.x);
        }
    }
    if(shot==570.||shot==582.||shot==604.||shot==633.||shot==650.||shot==663.){
        if(G&&face){
            vec3 old=texture(colors,uv).rgb;
            c=mix(c,old*vec3(.973,.787,.673)+rim*vec3(1.928,.983,.212),.49);
        }
        if(shot==650.&&body&&!G)c*=.561+.76*rim;
        if((shot==650.||shot==663.)&&!body&&t<668.){
            vec2 d=p+vec2(.121,-.068);
            float phi=atan(d.y,d.x);
            float gate=smoothstep(.157,.773,sin(phi-.104*(t-650.)+.09));
            c*=.399+.601*gate;
        }
        if(shot==633.||shot==650.){
            vec2 d=p-loc7(23,vec3(.0,.0,-.251));
            float u=atan(d.y*2.,d.x);
            float r=length(d*vec2(1.,2.));
            float a=sin(u-.356*(t-632.));
            float line=bell((r-.594+.069*sin(2.*u+.097*t))/.014);
            if(!body)c+=vec3(4.32,1.556,.056)*line*smoothstep(-.36,.75,a);
        }
        if(shot==570.||shot==604.){
            vec2 d=p-loc7(37,vec3(.0,.0,-.088));
            float r=length(d);
            float n=fb(vec3(4.12*d,.026*t));
            float cone=abs(d.y-.386*d.x-.12*(n-.5));
            float arc=(1.-smoothstep(.238,.313,cone))*(1.-smoothstep(.1,.94,r));
            if(!body)c+=vec3(3.67,.572,.014)*arc*sat(n+.143);
            if(G&&!face)c+=vec3(1.07,.413,.038)*arc*rim;
        }
    }
    if(shot==750.){
        float q=fb(vec3(p*vec2(9.,15.),.033*t));
        vec2 origin=loc7(24,vec3(.0));
        if(!body){
            float warm=smoothstep(.368,.937,l);
            float stripe=fb(vec3(p*vec2(5.,21.),.012*t));
            vec3 desert=vec3(.489,.417,.312)*(.321+1.11*stripe)*(.619+.761*sat(l));
            c=mix(c,desert,(1.-warm)*.169);
            c+=vec3(2.351,.943,.041)*bell(length(p-origin)/.029);
            vec2 foot=p-vec2(-.235+.083*smoothstep(802.,814.,t),-.35+.039*smoothstep(801.,814.,t));
            float s=smoothstep(798.,815.,t);
            float r=length(foot)+.146*(q-.531);
            float wave=bell((r-.696*s)/.052);
            float orb=1.-smoothstep(.327*s,.458*s+.004,r);
            c+=vec3(1.274,1.167,1.012)*wave*smoothstep(800.,804.,t);
            c+=vec3(5.,2.353,.078)*orb*sat(2.*s);
            c+=vec3(4.,3.436,2.27)*orb*smoothstep(.461,.617,q)*s;
        }
    }
    if(shot==910.||shot==941.||shot==2148.||shot==2351.||shot==2260.){
        float start=shot==910.?910.:shot==941.?941.:shot==2260.?2262.:shot;
        float age=(t-start)/27.;
        float fog=smoothstep(.19,.541,age);
        vec2 v=p-vec2(shot==2351.?-.276:.0,.0);
        vec3 q=vec3(v*vec2(6.,7.)/(.496+age*.72),.066*t);
        float n=fb(q+.517*rock(q*1.631));
        float r=length(v)-.684*age+.466*(n-.51);
        if(!body&&!stone){
            vec3 cloud=mix(vec3(.103,.081,.061),vec3(.97,.82,.653),smoothstep(.244,.726,n));
            c=mix(c,cloud,(1.-smoothstep(-.184,.269,r))*.578*fog);
        }
        if(!body)c=grit9(c,p,age*.64,51.7,31,.93,vec2(.27,.745),1.15);
    }
    if(shot==1053.){
        vec2 a=loc7(37,vec3(.0,.0,-.091));
        vec2 v=p-a;
        float r=length(v);
        float k=smoothstep(1056.,1068.,t),blast=smoothstep(1073.,1081.,t);
        float core=bell(r/(.066+k*.058+.379*blast));
        float g=fb(vec3(p*5.,t*.041));
        float beam=bell(v.y/.012)*bell(v.x/.88)+bell(v.x/.009)*bell(v.y/.41);
        c*=mix(1.,(.048+.573*sat(1.-r))*(.697+.43*g),k);
        c+=vec3(5.17,2.682,.319)*(core+.361*beam)*k;
        c+=vec3(2.001,.984,.197)*bell(r/.438)*k*(.262+.44*g);
        if(!G)c=grit9(c,p,t*.018,87.13,16,.854,vec2(.047,.487),1.21);
    }
    if(shot==1082.||shot==1093.){
        vec2 v=p-loc7(37,vec3(.0,.0,-.086));
        float n=fb(vec3(v*vec2(5.,14.)-vec2(.31,.016)*t,.041*t));
        float r=length(v);
        float angle=atan(v.y,v.x);
        float ray=smoothstep(.517,.742,rock(vec3(angle*24.,r*2.-t*.72,7.)));
        if(G){
            float plane=dot(N,basis*normalize(vec3(.842,.377,.209)));
            vec3 heat=mix(vec3(.047,.012,.009),vec3(1.37,.451,.044),smoothstep(.021,.17,plane));
            c=mix(c,texture(colors,uv).rgb*heat+rim*vec3(3.,1.47,.305),.671);
        }else if(!stone){
            c*=vec3(.836,.731,.552)*(.417+.839*n);
        }
        float white=bell(r/.144)+.27*bell(r/.354);
        c+=vec3(3.16,1.39,.134)*(white+.46*ray*bell(r/.472));
        c+=vec3(2.47,.898,.026)*bell(v.y/.021)*bell(v.x/.7);
        if(!body&&p.y<-.213)c=grit9(c,p,t*.043,153.1,17,1.,vec2(-.39,.57),1.237);
    }
    if(shot==1136.||shot==1147.){
        vec2 a=vec2(.499,.116);
        float r=smoothstep(.0,1.328,a.x-p.x);
        float n=fb(vec3(p*vec2(3.,24.)-vec2(.49,.04)*t,7.));
        float d=abs(p.y-a.y-.26*(p.x-a.x)+.038*(n-.47));
        float width=.021+.253*r;
        float mask=(1.-smoothstep(width*.926,width,d))*smoothstep(-.02,.066,a.x-p.x);
        if(shot==1147.){
            if(!body)c*=.485;
            c+=vec3(5.51,2.947,.081)*mask*(.581+.816*n)+vec3(5.1,4.94,2.44)*bell(d/(.011+.034*r))*mask;
        }
    }
    if(shot==1166.||shot==1175.||shot==1202.){
        vec2 q=p-vec2(.156,.112);
        float a=t-1165.;
        vec3 pc=vec3(q*5.84/(.891+.457*smoothstep(1183.,1255.,t)),.032*t);
        float f=fb(pc+.766*rock(pc*1.931));
        float r=length(q*vec2(.93,.966))+.342*(f-.521);
        float w=.239+.198*smoothstep(1168.,1192.,t)+.073*smoothstep(1192.,1251.,t);
        float h=1.-smoothstep(w-.082,w+.036,r);
        float b=smoothstep(.296,.652,f);
        vec3 smoke=mix(vec3(.049,.019,.026),vec3(.867,.642,.449),smoothstep(.21,.79,f));
        vec3 cloud=mix(vec3(.316,.022,.002),vec3(4.136,.717,.014),smoothstep(.323,.373,f));
        cloud+=vec3(3.56,2.384,.381)*smoothstep(.488,.538,f)+vec3(1.95,1.627,.451)*smoothstep(.639,.716,f);
        float heat=1.-smoothstep(1211.,1277.,t)*(.334+.604*smoothstep(-.41,.166,-q.y));
        vec3 mass=mix(smoke,cloud,heat);
        c=mix(c,mass,.862*h);
        c+=vec3(1.74,.362,.008)*bell((r-w)*24.)*(.117+b*.694)*heat;
        if(!body)c=grit9(c,p,a*.012,115.3,21,.753,vec2(-.166,.521),1.28);
    }

    if(!body&&!stone&&(shot==1298.||shot==1341.||shot==1454.||shot==1529.||shot==1593.||shot==1652.)){
        float bank9=shot==1341.?.328:shot==1454.?.476:.0;
        vec2 q=p-vec2(bank9,.0);
        float left9=sign(q.x);
        vec3 z=vec3(.043*t,7.4,1.57);
        float r=fb(vec3(p*vec2(6.,9.)+.014*t*vec2(.18,-.76),.014*t));
        float cloud=0., light9=0.;
        for(int j=0;j<6;j++){
            float seed=float(j)+.5*left9;
            vec2 o=vec2(left9*(.159+.154*float(j)+.043*sin(3.71*seed+.027*t)),.087+.12*cos(seed*1.97+.028*t));
            vec2 d=(q-o)*vec2(.846,1.18);
            float radius=.143+.105*fract(seed*.761)+.02*sin(seed+.056*t);
            float sd=length(d)-radius+.191*(r-.512);
            float lit9=smoothstep(-.086,.081,d.y-.4*d.x+.18*(r-.416));
            float solid=1.-smoothstep(-.011,.022,sd);
            light9=mix(light9,.32+.49*lit9+.193*r,solid);
            cloud=max(cloud,solid);
        }
        float rising=smoothstep(.021,.223,p.y+.077*r);
        float upper=(shot==1298.||shot==1341.)?.71:.38;
        vec3 sky9=vec3(.093,.136,.192)*(.456+.83*r);
        vec3 plume=vec3(1.018,.921,.818)*light9;
        c=mix(c,mix(sky9,plume,cloud),upper*(rising+cloud*(1.-rising)));
        if(shot==1298.||shot==1341.)c+=vec3(.586,.477,.338)*bell((q.y+.019-.131*(r-.5))/.084)*(.67+r);
    }
    if(shot==1683.){
        vec2 a=loc7(27,vec3(.0,.0,-.123));
        vec2 b=loc7(36,vec3(.0,.0,-.123));
        float pulse9=smoothstep(1684.,1692.,t);
        float z9=.0;
        for(int j=0;j<2;j++){
            vec2 o=(j==0?a:b)+vec2(.0,.052);
            vec2 h=p-o;
            // Diffuse return light follows the floor. Keep the legs opaque to the light column.
            float d=abs(h.x+.196*h.y);
            float fall=window(-h.y,-.013,.036,.277,.412);
            float jet=fall*(bell(d/.019)+.51*bell(d/.049));
            float ellipse=length((h-vec2(.061,-.29))*vec2(.71,1.49));
            float flash=window(t,1713.,1728.,1756.,1768.);
            if(!body){
                float wave=bell((ellipse-.153+.021*sin(1.219*t+3.7*h.x))/.013);
                c=c*vec3(.839,.724,.56);
                c+=vec3(6.22,2.43,.118)*jet*pulse9;
                c+=vec3(2.01,.756,.054)*wave*(.337+.941*flash);
                c+=vec3(.667,.359,.182)*bell(ellipse/.191)*pulse9;
            }else z9+=(1.-smoothstep(.024,.219,length(p-o)));
        }
        if(G){
            vec3 plate=texture(colors,uv).rgb;
            float field9=fb(vec3(p*2.3,.104*t));
            float brim=pow(1.-sat(dot(N,-rd)),2.61);
            c=mix(plate*vec3(.723,.432,.33)+brim*vec3(.617,.108,.028),c,.027+.223*sat(z9));
            c+=vec3(.273,.045,.011)*smoothstep(.321,.772,field9)*max(-N.z,.0);
        }
    }
    if(shot==1829.&&t>1873.5)body=false;
    if(shot==1683.||shot==1829.||shot==1886.){
        float value=dot(c,vec3(.262,.63,.108));
        if(!body){
            float flow=fb(vec3(p*vec2(9.,17.)-vec2(.016,.036)*t,.024*t));
            if(shot==1683.){
                float screen=1.-smoothstep(.01,.352,abs(p.y));
                c=c*vec3(1.17,.831,.618)*(.369+1.05*flow);
                c+=screen*vec3(.213,.011,.002)*flow;
            }
            if(shot==1829.){
                float s=length((p-vec2(.017,-.213))*vec2(.981,1.563));
                float pool=bell(s/.553);
                c*=.291+.682*pool+.19*flow;
                c+=vec3(.687,.336,.173)*pool*(.112+flow);
            }
            if(shot!=1829.||t<1873.5)c=grit9(c,p,t*.019,192.7,23,.851,vec2(.094,.716),.708);
        }else if(shot==1829.){
            c*=mix(.471,1.18,smoothstep(-.28,.143,(N*basis).y));
            c+=vec3(2.453,1.02,.149)*rim;
        }
    }
    if(shot==1969.&&!body){
        float h=fb(vec3(rd*17.3+vec3(.0,.0,t*.016)));
        vec3 blue=mix(vec3(.015,.037,.179),vec3(.076,.139,.387),h);
        float light=smoothstep(.415,.81,l);
        c=mix(blue,c,.414+.586*light);
    }
    if(shot==2178.){
        // The wake starts at the active wrist. Project the entire elbow-to-fist
        // segment so the streak narrows when it turns away from the lens.
        float z=0.,v=0.,tip=0.,edge=0.;
        vec3 direct9=texture(colors,uv).rgb;
        float h=p.y+.179*p.x;
        float row=fb(vec3(p.x*.913+t*.176,h*43.,t*.217));
        float grain=n(vec3(2.831*p.x+t*.112,h*376.,3.+floor(t)));
        for(int j=0;j<2;j++){
            int hand=j==0?27:36;
            vec2 a=loc7(hand,vec3(.0,.0,-.107));
            vec2 b=loc7(hand-1,vec3(.0));
            vec2 e=b-a;
            float d=length(e);
            vec2 axis=e/max(.001,d);
            float x=dot(p-a,axis);
            float y=dot(p-a,vec2(-axis.y,axis.x));
            float drift=fb(vec3(x*.761,y*64.,t*.319));
            float w=smoothstep(.97,1.388,length(joints[hand][3].xyz-joints[23][3].xyz));
            float m=smoothstep(.269,.843,d)*smoothstep(.58,1.12,length(joints[hand][3].xyz-joints[23][3].xyz));
            float width=(.099+.113*sat(x))*(j==0?.84:1.14);
            float s=abs(y+.053*(drift-.5))-.052*sat(x);
            float q=window(x,-.093,.042,d+.18,d+.636);
            float line=bell(s/width)*q;
            float cut=bell((s-width*.827)/.012)*window(x,-.036,.039,d+.23,d+.571);
            z=max(z,line*m);
            v=max(v,m*cut*(.369+.901*drift));
            edge=max(edge,m*line*.852*smoothstep(.449,.714,drift));
            tip=max(tip,m*bell((length(vec2(x*.81,y))-.167)/.019)*window(x,-.227,-.127,-.008,.113));
        }
        if(!body){
            if(!stone){
                vec3 speed9=mix(vec3(.029,.021,.019),vec3(.429,.352,.298),sat(row*1.193+.341*(grain-.52)));
                c=mix(c,speed9,.894-.381*z);
                c+=vec3(.742,.681,.579)*(.383*grain+.461)*z;
            }else c*=.043;
        }else if(G){
            c=mix(c,direct9*(.427+.657*row)+vec3(.652,.428,.228)*rim,.653);
            c+=vec3(.649,.451,.271)*edge;
        }else{
            c=mix(c,direct9*vec3(.692,.613,.538),.716-.23*z);
        }
        c+=vec3(1.312,1.20,1.083)*((body?.072:.513)*tip+v*(body?.051:.476))*(.524+.413*grain);
        if(!face)c+=vec3(.597,.393,.216)*z*smoothstep(.659,.847,grain)*1.58;
        // Held impact drawings break into a broad chalk-white core and torn edges.
        float accent=window(t,2178.,2181.,2259.,2262.);
        float rd9=fb(vec3(.54*p.x+.271*t,32.*h,t*.348));
        float rf=fb(vec3(.722*p.x-.32*t,148.*h,.21*t));
        float ribbon=smoothstep(.26,.841,z+.092*(rd9-.42));
        if(!face){
            vec3 chalk=mix(vec3(.132,.092,.067),vec3(1.41,1.187,.954),smoothstep(.276,.583,.614*rd9+.386*rf));
            float stroke=smoothstep(.341,.645,rf+.289*(grain-.484));
            c=mix(c,chalk,accent*ribbon*(G?.152:body?.085:.463)*stroke);
            c+=vec3(.693,.479,.162)*ribbon*pow(sat(rf+.113),8.);
        }
        if(!body)c*=.71+.243*rd9;
        if(!face&&!G)c=grit9(c,p,(t-2176.)*.031,27.45,24,.973*window(t,2187.,2209.,2257.,2264.),vec2(-1.139,.486),1.417);
        // Dark plates stay in front of the pressure cone; keep facial silhouettes clear.
        if(!body||(!face&&!G))c=grit9(c,p,(t-2178.)*.035,32.9,42,.93*smoothstep(2182.,2209.,t),vec2(-.813,.42),1.086);
    }
    if(shot==2965.){
        // The hot front expands away from the wrist into the valley.
        vec2 a=loc7(24,vec3(.013,.0,.495));
        float phase=smoothstep(2964.,2974.,t);
        vec2 q=p-a;
        vec2 axis=normalize(vec2(.871,.476));
        vec2 m=vec2(dot(q,axis),dot(q,vec2(-axis.y,axis.x)));
        float r=length((m-vec2(1.527,.013))*vec2(.949,.871));
        vec3 warp=vec3(m.x*4.-.061*t,m.y*6.,.039*t);
        float n=fb(warp+.749*rock(warp*2.143));
        float per=1.239+.122*phase+.196*(n-.527);
        float fire=1.-smoothstep(per-.052,per+.043,r);
        float edge=bell((r-per+.063)*21.);
        float bridge=bell(m.y/(.017+.361*max(.0,m.x)))*smoothstep(-.025,.117,m.x);
        vec3 shadow=vec3(.275,.028,.008)*(.177+n+.581*sat(l));
        vec3 gold=mix(vec3(2.873,.389,.031),vec3(5.21,2.799,.376),smoothstep(.204,.507,n));
        gold+=vec3(2.1,1.62,1.102)*smoothstep(.481,.782,n+.086*phase);
        if(body){
            c=c*vec3(.386,.137,.039)+rim*vec3(2.341,1.231,.094);
        }else{
            vec3 scorch=shadow+vec3(1.312,.368,.021)*smoothstep(.19,.546,n)*bell((r-per)*4.21);
            c=mix(scorch,gold,fire);
            c+=vec3(2.536,.632,.015)*edge+vec3(1.733,1.423,.406)*bridge;
            float spike=rock(vec3(atan(m.y,m.x-1.338)*51.,r*6.+t*.219,.47));
            c+=vec3(1.823,.623,.039)*bell((r-per)*4.3)*smoothstep(.576,.826,spike);
            c=grit9(c,p,.019*t,126.9,17,(1.-fire)*.846,vec2(-.386,.466),.65);
        }
    }
    if(shot==3560.&&!body){
        vec3 world9=eye+rd*dist;
        vec2 q=world9.xy;
        vec3 seed=vec3(q*.723,.015*t);
        float block=rock(vec3(q*1.916,2.));
        float v=fb(vec3(q*.428,3.163));
        float h=length((q-vec2(3.61,-.349))*vec2(.123,.261))+.157*(block-.513)+.146*(v-.5);
        float ring=bell((h-.969)*11.);
        float hot=smoothstep(.28,.772,block+.153*(v-.47));
        float fire=smoothstep(.32,.86,fb(seed*1.721)+.214*hot)*hot;
        vec3 mantle=vec3(.027,.018,.022)+vec3(1.97,.137,.014)*fire+vec3(3.151,1.532,.276)*smoothstep(.489,.786,fire);
        float ash=1.-smoothstep(.751,1.041,h);
        vec3 sand=vec3(.667,.561,.412)*(.469+.512*v+.217*block)*(.549+.796*sat(l));
        float crag9=rock(vec3(q*vec2(1.85,3.75),1.66));
        vec3 bed=sand*(.536+.846*crag9);
        float valley=length((q-vec2(.0,-2.45))*vec2(.057,.082))+.18*(v-.373);
        bed=mix(bed,vec3(.091,.071,.064)*(.27+1.431*crag9),smoothstep(.94,1.17,valley));
        c=mix(bed,mantle,ash);
        c*=1.-.49*ring;
        c+=vec3(.542,.46,.359)*ring*smoothstep(.511,.721,block);
        c+=vec3(.214,.164,.101)*ash*fb(seed*.561)*(.66-.49*smoothstep(3560.,3743.,t));
    }
    if(shot==2862.||shot==2889.){
        float jolt=bell((t-2885.)/3.)+.73*bell((t-2897.)/2.)+.58*bell((t-2914.)/3.)+.95*bell((t-2957.)/2.4);
        for(int j=0;j<2;j++){
            vec2 o=loc7(j==0?27:36,vec3(.0,.0,-.088));
            vec2 d=p-o;float h=length(d);
            float a=atan(d.y,d.x);
            float tw=bell((h-.196)/.023);
            float g=smoothstep(.861,.995,sin(a*19.+.092*t));
            c+=vec3(2.21,.951,.103)*g*tw*jolt;
            c+=vec3(.873,.396,.118)*bell(h/.269)*jolt;
        }
        if(body&&G)c+=vec3(.578,.459,.34)*rim*.592;
    }
    if(shot==4090.||shot==4127.){
        vec2 q=p+vec2(.362,-.189);
        float a=atan(q.y,q.x);
        float f=fb(vec3(5.3*a,length(q)*13.-t*.198,.054*t));
        float r=length(q);
        if(shot==4090.&&!body){
            float bloom=(1.-smoothstep(.07,.352+.417*(f-.456),r));
            float spray=smoothstep(.367,.697,f)*bell(r/.457);
            c+=vec3(.092,2.614,.112)*(bloom+spray);
            c+=vec3(1.041,4.296,.792)*bell(r/.102);
        }
        for(int j=0;j<17;j++){
            float seed=float(j)*13.122;
            float age=fract((t-4090.)*.012+fract(seed*.391));
            float phi=seed+age*.23;
            float w=.014+.012*sin(seed);
            vec2 q0=(shot==4090.?q:p)+vec2(.64*cos(phi),.47*sin(phi))*(.317+1.67*age);
            float d=length(q0)/w;
            if(!body||abs(p.x)>.49)c+=vec3(.884,2.713,.279)*(bell(d)+.103*bell(d*.244))*window(age,.0,.19,.83,1.);
        }
    }
    if(shot==5267.||shot==5633.){
        c*=vec3(1.116,1.137,1.);
        if(G)c+=rim*vec3(.788,.634,.438);
    }
    return c;
}

void main(){
  vec3 rd=ray(uv+cj/size);
  float z=texture(depth,uv).r;
  vec3 P=at(uv);
  float dist=length(P);vec3 c;
  if(z>=.999998){
      c=sky(rd)*status.x;dist=500.;
  }else{
      vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
      c=texture(colors,uv).rgb;
      float line=0.;
      float ao=cavity(P,N,dist,line);ao=mix(1.,ao,.59);
      c*=ao*(1.-.268*line/3.);
      c=atmosphere(c,rd,dist,P+eye);
  }
  c=finish(c,rd,dist);
  if(source<3315.5)c=retake8(c,(uv-.5)*vec2(1.77778,1.),rd,dist);
  c=atmosphere9(c,(uv-.5)*vec2(1.77778,1.),rd,dist);
  if(meta.x==6.)c=lab10(c,rd,dist);
  vec3 rgb=grade(max(vec3(.0),c)*beat.x);
  rgb=(rgb-.413)*(1.+beat.y)+.413;
  if(shot!=1829.||source<1873.5)rgb=contour9(rgb,dist,rd);
  if(shot==2178.)rgb=rush10(rgb,(uv-.5)*vec2(1.77778,1.));
  if(shot==1829.)rgb=pressure10(rgb,(uv-.5)*vec2(1.77778,1.));
  if(shot==1886.)rgb=ejection10(rgb,(uv-.5)*vec2(1.77778,1.));
  if(shot==1902.)rgb=vanish10(rgb,(uv-.5)*vec2(1.77778,1.));
  if(shot==2574.||shot==2713.)rgb=run10Film(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);
  if(shot==5775.)rgb=canyon11(rgb,rd,dist);
  rgb=wake12(rgb,(uv-.5)*vec2(1.77778,1.),rd,dist);
  frag=vec4(rgb+vec3((ign(gl_FragCoord.xy)-.5)*.009),1.);
}
