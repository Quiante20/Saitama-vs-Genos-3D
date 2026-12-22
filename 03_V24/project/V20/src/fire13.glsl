// Thermal pass. Distances are measured in film heights. Heat sources follow the
// projected rig. Shell advection, ash and the rising fire crown run on source time.
float f13L(vec3 c){return dot(c,vec3(.25,.61,.14));}
float f13Mask(float d,float w){return 1.-smoothstep(-w,w,d);}
float f13Burn(float q){return smoothstep(.33,.62,q);}
vec3 f13Temp(float q){
    vec3 color=mix(vec3(.11,.023,.023),vec3(.776,.165,.037),smoothstep(.06,.32,q));
    color=mix(color,vec3(1.01,.526,.058),smoothstep(.296,.488,q));
    color=mix(color,vec3(1.01,.853,.224),smoothstep(.453,.694,q));
    return mix(color,vec3(1.01,.987,.889),smoothstep(.641,.974,q));
}
// Advected optical depth at a moving flame surface. Compensate for the
// change of radius to avoid a static noise field over the explosion.
float f13Curl(vec2 q,float t,float seed){
    vec3 p=vec3(q,seed+t*.47);
    vec3 drift=ns(p*.74+vec3(.11,-.17,.12)*t).xyz-.5;
    return fb(p+1.128*drift+.386*(ns(p*2.381+.67*drift).xyz-.5));
}
// Small ejecta glow while the ash-stained tips stay nearly black.
vec3 f13Cinders(vec3 col,vec2 p,float sec,float speed,float count,float power){
    vec2 q=p*count;
    q.y-=sec*speed*count;
    q.x-=.093*q.y+.592*sec;
    vec2 cell=floor(q);
    vec4 rnd=ns(vec3(cell,57.84));
    vec2 local=fract(q)-.06-.88*rnd.xy;
    vec2 e=vec2(local.x-.207*local.y,local.y*(.38+.38*rnd.x));
    float hi=bell(length(e)/(.016+.039*rnd.z))+ .095*bell(length(e)/.158);
    float flicker=.6+.4*sin(12.3*rnd.x+sec*(3.+9.*rnd.y));
    return col+power*hi*smoothstep(.57,.81,rnd.w)*flicker*vec3(1.31,.923,.381);
}
// Thrusters at ignition. The pressure screen is a later event than the jet:
 // separate the near impact flash from the first uninterrupted view of the back.
vec3 f13Ignite(vec3 c,vec2 p,float t,vec4 mat,vec3 N){
    float q=(t-363.)/30.,flash=smoothstep(380.5,386.,t);
    float sweep=smoothstep(387.,398.,t);
    vec2 l=loc7(25,vec3(.0)),r=loc7(34,vec3(.0));
    vec2 a=p-l,b=p-r;
    a.x+=a.y*.04;b.x-=b.y*.214;
    vec2 u=abs(a.x)<abs(b.x)?a:b;
    float width=.081+.069*max(0.,u.y)+.048*smoothstep(366.,384.,t);
    float v=fb(vec3(u*vec2(35.,5.)-vec2(.0,q*12.),q*3.7));
    float d=abs(u.x)/width+.248*(v-.51);
    float wake=smoothstep(-.116,.097,u.y+(.23+.057*v)*flash);
    float aura=bell(d*.521)*wake;
    float jet=f13Mask(d-1.,.23)*wake;
    float heat=bell(d)*.39+.28+.17*v+.228*bell(u.y*4.);
    if(mat.a<.36){
        {
            vec3 back=grade(mat.rgb)*vec3(.79,.586,.403);
            c=mix(c,back,.832);
            c+=vec3(.55,.201,.035)*aura;
            c=mix(c,f13Temp(heat),jet);
        }
    }else{
        float white=smoothstep(.183,.416,min(mat.r,mat.b))*(.58+.42*sat(N.z+.43));
        vec3 ebony=mix(c*vec3(.28,.223,.214),vec3(.97,.304,.066),smoothstep(.873,1.24,mat.r-mat.b));
        c=mix(ebony,mix(c,vec3(1.,.988,.862),.656),white);
        c+=vec3(1.,.691,.26)*(aura*.76+.254*jet)*smoothstep(-.163,.083,u.y);
    }
    if(flash>.0){
        vec2 m=vec2(abs(p.x),p.y);
        float lane=abs(length((m-vec2(.669,.708))*vec2(.99,.84))-.615);
        float w=fb(vec3(p*5.-vec2(0.,.42*q),q));
        float h=.858-.321*sweep+.197*w+.421*bell(lane*12.)-.23*smoothstep(-.096,.345,-p.y);
        vec3 fire=f13Temp(h);
        float v=1.-smoothstep(.073,.473,-p.y+.131*(w-.45));
        float s=mat.a<.36?1.:.932;
        if(mat.a>.11&&mat.a<.36&&noise2d(floor(uv*7.))>.9)s*=.55;
        c=mix(c,fire,flash*s*(.883+.117*v));
        c=grit9(c,p,(t-381.)*.033,27.6,22,.483*flash*(1.-sweep),vec2(.436,.759),.632);
    }
    return c;
}
// The first wave folds back into the valley, then the rim is released.
// Keep the floor in the scene; the low, scraped sparks sit at its horizon.
vec3 f13Dome(vec3 c,vec2 p,float t,vec4 mat,vec3 N,vec3 rd){
    float sec=(t-399.)/30.;
    float surge=smoothstep(397.,416.,t),detach=smoothstep(418.,425.,t);
    float attack=window(t,403.,412.,417.,425.);
    float leave=smoothstep(431.,441.,t);
    vec2 a=p+vec2(.027,.207);
    a.y-=.104*a.x;
    float r=length(a);
    float R=.267+.343*surge+.049*detach+.139*leave;
    float theta=atan(a.y,a.x);
    float ray=rock(vec3(7.8*theta,6.*r-sec*7.,sec*.73));
    float streak=fb(vec3(theta*33.,r*2.-sec*11.,1.73));
    float ro=R+.048*(ray-.481)+.234*smoothstep(.57,.81,streak)*(1.-detach);
    float scaleR=max(.128,R);
    float inside=f13Curl(a*vec2(2.75,3.11)/scaleR-vec2(.0,sec*1.65),sec*1.42,8.);
    float fine=fb(vec3(a*vec2(8.4,19.)-vec2(0.,sec*3.24),1.09*sec));
    float lobe=.75*inside+.25*fine;
    float sd=r-ro+.157*(.51-lobe);
    float floorD=a.y+.006+.019*(fine-.5);
    float upper=smoothstep(-.036,.039,floorD);
    float eruption=f13Mask(sd,.063)*upper;
    float wave=R-.007+.033*detach;
    float wind=bell((r-wave)/.127);
    float chain=smoothstep(.442,.673,streak);
    float rim=bell((r-wave+.005*(fine-.5))/.017)*(.7+ray);
    float lip=bell((r-wave-.103-.046*(ray-.61))/.017)*chain;
    float flanks=smoothstep(-.082,.043,a.y);
    float flare=window(t,417.,424.,434.,440.)*bell(floorD/.023);
    if(mat.a<.36){
        // Recover the scene beneath the obsolete white dome and warm the ground.
        vec3 base=clamp(grade(mat.rgb),vec3(.0),vec3(.41));
        float g=fb(vec3(p*vec2(11.,51.),.341*sec));
        float range=bell((a.x-.02)/(.33+.452*surge));
        float groundL=smoothstep(.327,.615,N.z)*sat(range+.23);
        vec3 gnd=base*vec3(.571,.429,.293)+vec3(.913,.829,.632)*(range*(.043+.927*g)*(.822+.461*surge));
        gnd*=vec3(1.04,.951,.823)*(.634+.386*groundL);
        vec3 bg=mix(vec3(.027,.025,.028)+.063*base,gnd,1.-upper);
        float plume=bell((r-R)/.373);
        bg+=vec3(.316,.113,.013)*plume*(.32+.63*ray);
        float heat=.233+.84*inside+.131*ray+.174*attack-.119*detach
            +.146*bell(a.y/.208)+.15*leave;
        vec3 flame=f13Temp(heat);
        flame=mix(flame,vec3(.982,.925,.756),.441*attack+.114);
        float edgeGlow=bell(sd/.057)*(.13+.514*ray);
        float rolls = f13Curl((a-vec2(.0,sec*.226))*vec2(5.7,9.),sec,10.4);
        float boil = smoothstep(.411,.572,rolls+.1*inside-.132*sat(sd+.3));
        flame=mix(flame,mix(vec3(.705,.275,.034),vec3(.995,.871,.579),boil),.527*detach);
        c=mix(bg,flame,eruption);
        c+=vec3(.698,.53,.171)*edgeGlow*upper*(1.-detach);
        c+=vec3(1.21,1.01,.462)*(rim+.81*lip+.173*wind)*detach*flanks;
        c+=vec3(.837,.737,.511)*flare*(.52+.79*range);
        float shad=bell((a.x+.23*floorD)/(.019+abs(floorD)*.44))*smoothstep(.003,.127,-floorD);
        c*=1.-.81*shad*(1.-detach);
        float cracks=smoothstep(.57,.69,streak)*bell((r-wave-.096)/.12);
        c+=vec3(.551,.286,.037)*flanks*cracks*detach;
        c=mix(c,vec3(.991,.979,.939),.83*leave*bell((p.x-.095)*1.7)*bell(p.y*2.5));
    }else{
        float rimKey=pow(sat(1.-abs(dot(-rd,N))),2.);
        vec3 body=grade(mat.rgb)*vec3(.481,.446,.402)+.083*c;
        float face=(mat.a<.72)?1.:.0;
        float near=smoothstep(438.,442.,t);
        c=mix(c,body,.617+.269*leave-.317*near*face);
        c+=vec3(.687,.545,.281)*rimKey*(.288+.543*leave)+vec3(.168,.085,.034)*flare;
    }
    if(mat.a<.36){
        c=f13Cinders(c,p,sec,.519,15.,detach*flanks*.422);
        c=grit9(c,p,(t-399.)*.03,37.6,21,.578*detach*smoothstep(.121,.217,length(p)),vec2(.17,.563),.643);
    }
    float finalFlash=smoothstep(443.5,445.1,t);
    if(finalFlash>0.){
        float j=fb(vec3(atan(p.y,p.x)*38.,1.24,7.));
        c=mix(c,vec3(1.,.985,.942)-vec3(.059,.172,.313)*bell(length(p)/.149),finalFlash*f13Mask(length(p)-.762-.754*(j-.52),.088));
    }
    return c;
}

// V24. A rising, shearing flame front. Each billow has an illuminated
// underside, a cooler soot cap, and short-lived incandescent fissures.
vec3 f13Bore(vec3 c,vec2 p,float t){
    float u=clamp((t-1166.)/36.,0.,1.);
    float swell=1.-pow(1.-u,3.);
    vec2 ctr=vec2(.084-.31*swell,-.065-.32*swell);
    vec2 q=(p-ctr)*vec2(.89,1.);
    float r=length(q);
    float rad=.116+1.49*swell;
    vec2 adv=q/(.36+.77*swell)-vec2(.08,.38)*u;
    vec2 w=ns(vec3(adv*3.,9.+u*.7)).xy-.5;
    vec2 uvf=adv+w*.154;
    float cloud=f13Curl(uvf*3.55,u*1.3,17.);
    float froth=f13Curl(adv*9.12+1.65*w,u*1.4,43.);
    float whorl=fb(vec3(uvf*22.,8.+u));
    float m=.64*cloud+.27*froth+.09*whorl;
    float front=r-rad+(.48-m)*(.42+.32*swell);
    float heat=.62+.31*bell(r/(.17+.59*swell))-.28*r-.31*smoothstep(.38,1.,u);
    heat+=1.29*(m-.5)+.21*smoothstep(.47,.53,cloud)+.12*bell((froth-.52)*24.);
    float ash=smoothstep(.43,.86,u)*(1.-smoothstep(.315,.555,m))*(.38+.62*smoothstep(.18,.97,r));
    vec3 fire=f13Temp(heat);
    fire=mix(fire,vec3(.178,.076,.066)+vec3(.51,.31,.18)*froth,ash*.89);
    fire+=vec3(.48,.23,.042)*bell((front+.019)/.051);
    vec3 bg=grade(texture(colors,uv).rgb)*vec3(.59,.32,.20)+c*.137;
    vec3 outC=mix(bg,fire,f13Mask(front,.028)) +vec3(.61,.31,.061)*bell(front/.112);
    return f13Cinders(outC,p,u,.56,13.,.77);
}
// A column feeding the cap. Closest-ellipsoid normal and the remaining
// path through its interior give a pearlescent rolling edge. The boundary
// accelerates out at the ground while the crown keeps rising.
vec3 f13Column(vec3 c,vec2 p,float t,vec4 mat){
    float s=(t-1202.)/96.;
    float cold=smoothstep(.417,.769,s);
    float black=smoothstep(.649,.997,s);
    vec2 q=p-vec2(.122,-.114);
    float ll=q.y-.479*q.x;
    float cross0=ll+.041*sin(5.*p.x+.714);
    float k=f13Curl(vec2(q.x-1.13*s,cross0)*vec2(5.7,21.4),s*1.04,22.);
    float ash=fb(vec3(p*23.,3.67));
    vec3 terrain=grade(mat.rgb);
    float groundL=.59*f13L(terrain)+.41*ash;
    vec3 crust=mix(vec3(.028,.013,.021),vec3(.317,.04,.014),groundL);
    vec3 coolRock=mix(vec3(.117,.118,.089),vec3(.569,.57,.457),groundL);
    float v=bell((cross0+.123*(ash-.61))/(.168+.067*sat(-q.x)));
    float heat=v*(.37+.621*smoothstep(.315,.611,k))*(1.-.812*smoothstep(.0,.692,s));
    vec3 scar=f13Temp(.256+heat*(.644+.25*ash));
    vec3 col=mix(crust,scar,smoothstep(.061,.277,heat));
    col=mix(col,coolRock+vec3(.115,.046,.01)*v,cold);
    float wave=bell((cross0+.051)/.116)*bell((q.x+.87-1.3*s)/.182);
    col+=vec3(.996,.712,.217)*wave*(1.-cold);
    float v1=fb(vec3((q-vec2(.0,.17*s))*8.,4.9+1.81*s));
    float detail=f13Curl(q*vec2(19.,20.)-vec2(0.,3.4*s),s*2.,5.);
    float falloff=.213*(v1-.51)+.119*(detail-.468);
    float closest=100.,height=0.,side=0.;
    // Pressure-driven base billows.
    for(int j=0;j<20;j++){
        float i=float(j);
        float id=i*2.39996;
        float outward=sqrt((i+.45)/20.);
        float life=smoothstep(-.057,.732,s+.135*cos(id*1.68));
        vec2 ctr=vec2(cos(id),sin(id)*.693)*outward*(.189+.349*life);
        ctr+=vec2(.067*ctr.y,.018+.041*life+.021*cos(id+2.*s));
        vec2 d=(q-ctr)*vec2(.984,1.09);
        float rad=.142+.044*cos(id*1.19)+.079*life;
        float gap=length(d)-rad;
        if(gap<closest){closest=gap;height=d.y/rad;side=d.x/rad;}
    }
    float dist=closest+falloff;
    float facing=.53*height-.37*side+1.61*(v1-.447)+.479*(detail-.53);
    float lit=smoothstep(-.215,.013,facing)+.481*smoothstep(.286,.539,facing);
    vec3 hot=mix(vec3(.387,.117,.059),vec3(.972,.735,.384),.64*lit);
    vec3 dust=mix(vec3(.414,.38,.333),vec3(.931,.865,.761),.647*lit);
    vec3 trunk=mix(hot,dust,cold);
    float rim=bell((dist+.022)/.023);
    trunk+=vec3(.227,.181,.123)*rim*(.33+.67*sat(facing));
    trunk+=vec3(.188,.187,.173)*bell(length(q)/.349);
    col=mix(col,trunk,f13Mask(dist,.005));
    // Curling head. Individual bubbles cool from below into a soot shelf.
    vec2 top=vec2(.258+.048*s,.263+.302*s);
    vec2 eye0=(p-top)*vec2(.956,1.152);
    float inner=100.,tone=0.;
    for(int j=0;j<15;j++){
        float i=float(j),a=i*2.4;
        vec2 off=vec2(cos(a),sin(a))*(.079+.015*i+.066*s);
        float rad=.135+.044*sin(a*1.318)+.028*s;
        vec2 dd=eye0-off;
        float gap=length(dd)-rad+.125*(v1-.471)+.052*(detail-.534);
        if(gap<inner){inner=gap;tone=dd.y/rad;}
    }
    float head=inner+.43*falloff;
    float lip=1.-smoothstep(-.129,.017,head);
    float paint=.235+.437*lip+.147*sat(.5+tone)+.117*v1+.117*detail;
    paint+=.139*bell(length(eye0)/.32)-.113*cold+.12*sat(detail-.64);
    vec3 blaze=f13Temp(paint)-vec3(.0,.064,.059)*black;
    float soot=smoothstep(.044,.821,black)*smoothstep(.192,.342,-eye0.y-.104*(detail-.432)+.072*tone);
    vec3 coal=vec3(.148,.125,.117)+vec3(.131,.107,.092)*sat(.5+.61*tone+detail*.22)+vec3(.783,.302,.057)*smoothstep(.659,.843,detail);
    blaze=mix(blaze,coal,soot);
    col+=vec3(.436,.253,.077)*bell(max(head,0.)/.212)*(1.-cold*.824);
    col=mix(col,blaze,f13Mask(head,.008));
    // Swept rim of the pressure skirt over the shearing base.
    for(int i=0;i<3;i++){
        float x=float(i);
        vec2 a=q-vec2(-.119+x*.22,-.177+.191*s);
        vec2 b=a*vec2(.974,1.14);
        b.x+=b.y*.246;
        float ring=length(b)-.244-.291*s+.053*sin(8.*b.x+x*3.)+.037*(detail-.37);
        float edge=bell(ring/(.006+.012*max(.0,b.x)));
        float taper=bell((atan(b.y,b.x)-2.21+x*.48-.143*sin(s*3.))/.57);
        col+=vec3(1.,.811,.616)*edge*taper*(.74+.25*v1)*smoothstep(.087,.424,s);
    }
    return f13Cinders(col,p,s,.511,15.,(1.-cold)*.833);
}

// Swelling plasma in the palm, then a foreshortened beam. Its near side
// inherits the velocity of the wrist; a plasma edge races out ahead.
vec3 f13Beam(vec3 c,vec2 p,float t,vec4 mat,vec3 N,vec3 rd){
    if(shot==1053.){
        vec2 m=p-loc7(37,vec3(0.,0.,-.091));
        float k=smoothstep(1055.,1074.,t);
        float r=length(m);
        float v=f13Curl(p*5.62,t*.027,6.4);
        float f=bell(r/.285);
        float cross13=bell(m.y/.009)+bell(m.x/.011)+.79*bell((r-.427-.02*(v-.46))/.009);
        c=mix(c,c*vec3(.352,.239,.184),k);
        c+=vec3(.873,.517,.062)*f*k+vec3(.607,.497,.223)*cross13*k*(.511+v);
        c+=k*f*vec3(.617,.413,.125);
        if(mat.a>.36&&p.x>.143)c+=grade(mat.rgb)*vec3(.542,.448,.36)*k;
        return c;
    }
    if(shot==1082.||shot==1093.){
        float pass=window(t,1082.,1089.,1130.,1134.);
        vec2 m=p-loc7(37,vec3(0.,0.,-.079));
        float rim=pow(1.-sat(dot(-rd,N)),2.44);
        if(mat.a>.38){
            vec3 ink=grade(mat.rgb);
            float lit=smoothstep(-.368,.202,dot(N,basis*vec3(.83,.31,.119)));
            vec3 tone=mix(vec3(.286,.041,.017),vec3(1.,.781,.366),lit);
            c=mix(c,tone*(ink*.51+vec3(.486,.451,.39))+.481*rim*vec3(1.,.77,.21),.65*pass);
        }
        else{
            float g=fb(vec3(p*vec2(4.,6.)-vec2(t*.041,.0),.03*t));
            float z=fb(vec3(m*vec2(2.,31.)-vec2(.57*t,.0),.06*t));
            float reach=.108+.23*sqrt(max(.0,m.x+.037));
            float head=smoothstep(-.132,-.039,m.x+.053*(g-.504));
            float width=abs(m.y-.054*m.x+.065*(z-.501))-reach;
            float hot=f13Mask(width,.036)*head;
            float edge=bell(width/.079)*head;
            vec3 sky=mix(vec3(.096,.011,.014),vec3(.852,.193,.088),smoothstep(.36,.605,g-.053*p.y));
            c=mix(c,sky,pass*(.38+.49*smoothstep(.019,.348,p.y))*(1.-hot));
            c=mix(c,vec3(1.,.952,.868),hot*.961);
            c+=vec3(.879,.446,.039)*edge;
            float r=length(m*vec2(.756,.374));
            float d=fract(r*4.2-t*.067);
            float band=bell((d-.24)/.048)*bell((r-.362)/.271)*smoothstep(.041,.268,-m.x);
            c+=vec3(1.,.639,.19)*band*pass;
            float pulse=bell((length(m*vec2(.911,.41))-.412-.039*sin(t*.171))/.028)*smoothstep(.007,.093,-m.x);
            c+=vec3(1.073,.848,.49)*pulse*pass;
        }
        return c;
    }
    if(shot==1136.){
        float gate=smoothstep(1137.,1146.,t);
        vec2 z=p-vec2(.78,.056);
        float w=fb(vec3(z*vec2(3.,18.)+vec2(-.31*t,0.),1.71));
        float q=z.y-.269*z.x+.031*(w-.503);
        float a=.043+.271*max(0.,-z.x);
        float mask=f13Mask(abs(q)-a,.013)*smoothstep(-.071,-.004,-z.x);
        float head=f13Mask(z.x+1.57-gate*1.873+.145*(w-.51),.113);
        if(mat.a<.36){
            c=c*vec3(.82,.691,.523)+vec3(.139,.068,.027);
            c=mix(c,f13Temp(.598+.224*w+.229*bell(q/.112)),mask*head);
            c+=vec3(.617,.431,.148)*bell((abs(q)-a)/.046)*head;
            c=grit9(c,p,(t-1136.)*.022,13.6,16,gate*.627,vec2(.41,.374),.71);
        }
        return c;
    }
    vec2 a=vec2(.51,.103);
    vec2 v=p-a;
    float sh=fb(vec3(vec2(v.x,v.y-.211*v.x)*vec2(3.9,23.)+vec2(t*.436,0.),5.47));
    float heat=sat(-v.x*.821);
    float dist=abs(v.y-v.x*.236+.038*(sh-.503));
    float span=.029+.28*heat;
    float fire=f13Mask(dist-span,.016)*smoothstep(-.049,.037,-v.x);
    if(mat.a<.36){
        c=c*vec3(.877,.829,.781)+vec3(.139,.183,.207)*smoothstep(.016,.327,p.y);
        c=mix(c,mix(vec3(.996,.73,.047),vec3(1.,.974,.547),smoothstep(.287,.754,sh)),fire);
        c+=vec3(.643,.357,.053)*bell((dist-span)/.049)*smoothstep(.0,.127,-v.x);
        c+=vec3(.256,.241,.669)*bell(dist/(span*.287))*fire;
    }
    return c;
}
vec3 f13Wake(vec3 c,vec2 p,float t,vec4 mat){
    if(mat.a>.35)return c;
    float sec=(t-1298.)/30.;
    float h=p.y+.012;
    float r=abs(p.x)/(.026+.91*max(.0,-h));
    float k=fb(vec3(12.*p.x,51.*h,11.));
    float m=rock(vec3(31.*p.x,113.*h,1.));
    float fissure=smoothstep(.454,.709,.578*m+.422*k);
    float river=f13Mask(r-.975+.45*(k-.569),.073)*smoothstep(.013,.081,-h);
    vec3 rock0=mix(vec3(.039,.031,.029),vec3(.341,.269,.217),k);
    rock0=mix(rock0,vec3(.971,.321,.036),fissure);
    c=mix(c,rock0,.691*river);
    float height=smoothstep(.021,.311,h);
    float n1=f13Curl(p*vec2(6.,4.)-vec2(.013,.473)*sec,sec*.41,7.);
    float crack=smoothstep(.451,.601,n1+.09*bell(p.x/.149));
    c=mix(c,vec3(.068,.056,.053)*(.63+.67*n1),height*.807*smoothstep(.287,.611,crack));
    return f13Cinders(c,p,sec,.262,21.,3.21*(1.-river));
}

// The second blast is seen edge-on. The fracture in the canyon floor
// exposes incandescent rock, with larger tongues carried by the moving front.
vec3 f13Solar(vec3 c,vec2 p,float t,vec4 mat,vec3 N){
    float s=(t-2965.)/30.;
    float w=f13Curl(p*vec2(5.,7.)-vec2(-.218,1.4)*s,s,6.);
    float micro=fb(vec3(p*vec2(12.,31.)+vec2(.739,-2.)*s,1.7*s));
    if(shot==2965.){
        float k=smoothstep(2965.,2969.,t);
        vec2 ctr=mix(vec2(-.33,.037),vec2(.551,.398),k);
        vec2 v=p-ctr;
        float edge=length(v*vec2(1.,mix(.71,1.31,k)))-mix(.271,1.149,k);
        float border=edge+(.55-.463*k)*(w-.539)+.044*(micro-.551);
        float h=fb(vec3(p*vec2(7.,15.),.973));
        float d=rock(vec3(p*vec2(25.,53.),1.46));
        vec3 ground=mix(vec3(.177,.041,.034),vec3(.815,.161,.043),smoothstep(.323,.7,h+.29*(d-.56)));
        float streak=bell((border-.103)/.164);
        ground+=vec3(.898,.576,.037)*streak*smoothstep(.318,.657,h*.529+.471*d);
        float shroud=1.-smoothstep(2966.,2982.,t);
        float shine=bell((p.y-.41)/.726);
        float fire=.641+.218*shine+.183*(w-.53)+.059*micro;
        fire+=shroud*(.89*(w-.538)-.079);
        fire-=.263*bell(border/.029);
        vec3 cap=f13Temp(fire);
        float arc=bell((border+.041)/.017);
        cap+=vec3(.131,.099,.036)*arc;
        vec3 field=mix(ground,cap,f13Mask(border,.019));
        field+=vec3(.659,.326,.066)*bell((border-.017)/.018);
        field+=vec3(.436,.149,.028)*streak;
        field=mix(field,c,.681*shroud*smoothstep(.13,.33,border));
        if(mat.a>.36)return c;
        return f13Cinders(field,p,s,.539,15.,.701*streak);
    }
    float blast=window(t,3074.,3078.,3079.,3086.)+.413*window(t,3087.,3090.,3091.,3095.);
    float l=fb(vec3(p*vec2(2.,14.)+vec2(s*5.,-s*.78),1.51));
    float q=fb(vec3(p*vec2(2.,41.)+vec2(11.*s,-s*.31),5.38));
    float air=.089*(w-.48)+.117*(l-.52)+.046*(q-.569);
    float f=smoothstep(-.51,.091,p.x+air);
    if(mat.a<.36){
        vec3 back=mix(vec3(.068,.016,.026),vec3(.622,.117,.036),smoothstep(.283,.739,l-.155*p.y));
        vec3 glow=f13Temp(.719+air+.157*bell((p.y-.241)*2.5)+.061*(w-.537));
        c=mix(back,glow,f);
        c+=vec3(.491,.432,.292)*bell((p.x-.126-.035*(w-.42))/.064)*f;
        c=f13Cinders(c,p,s,.19,17.,.473);
    }else{
        float facing=dot(N,basis*vec3(.88,.452,-.11));
        vec3 skin=c*vec3(1.084,.928,.772)+vec3(.256,.203,.169)*smoothstep(-.113,.49,facing);
        vec3 low=mix(c*vec3(.681,.28,.17),c,smoothstep(-.54,.07,facing));
        c=mix(low,skin,.224+.749*smoothstep(-.464,-.061,p.x));
    }
    float blaze=smoothstep(.32,.66,.417*l+.393*w+.19*q);
    float flash=blast*(.349+.728*blaze);
    c=mix(c,vec3(1.,.98,.764),sat(flash));
    return c;
}

vec3 fire13(vec3 c,vec2 p,vec3 rd,float dist){
    if(!((shot>=363.&&shot<=428.)||(shot>=1053.&&shot<=1298.)||shot==2965.||shot==3026.))return c;
    vec4 mat=texture(colors,uv);
    vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
    float t=source;
    if(shot==1147.&&t>=1164.89)return vec3(.061,.057,.055);
    if(shot==1166.&&t<1166.88)return vec3(.969,.964,.951);
    if(shot==363.)return f13Ignite(c,p,t,mat,N);
    if(shot==395.||shot==428.)return f13Dome(c,p,t,mat,N,rd);
    if(shot==1166.||shot==1175.)return f13Bore(c,p,t);
    if(shot==1202.)return f13Column(c,p,t,mat);
    if(shot>=1053.&&shot<=1147.)return f13Beam(c,p,t,mat,N,rd);
    if(shot==1298.)return f13Wake(c,p,t,mat);
    if(shot==2965.||shot==3026.)return f13Solar(c,p,t,mat,N);
    return c;
}
