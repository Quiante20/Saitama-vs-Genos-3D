in vec3 world,nor,tint,local;
flat in int character;
flat in int unit11;
in float id, val;
layout(location=0) out vec4 col;
layout(location=1) out vec4 surf;
uniform sampler2D earth;
uniform float residue;
in vec4 pastClip;
layout(location=2) out vec2 velocity;
void main(){
    vec3 w=world;
    vec2 uv=gl_FragCoord.xy/size;
    velocity=vec2(0.);
    if(pastClip.w>.049){
        vec2 delta=uv-(.5+.5*pastClip.xy/pastClip.w);
        velocity=delta*min(1.,.277/max(.0001,length(delta)));
    }
    if(residue>.0001){
        float grain=ign(gl_FragCoord.xy+23.81*cj);
        float streak=n(vec3(4.*uv.x,208.*uv.y,tm*4.37));
        if(shot==1902.){
            float m=n(vec3(.95*uv.x,129.*uv.y,source*.218));
            if(m+.026*grain>residue*(.37+.76*uv.y)+.091*streak)discard;
        }else if(grain>residue*(.23+1.37*streak))discard;
        velocity=vec2(-.174,.019);
    }
    int k=int(floor(id+.1));
    vec3 dir=normalize(eye-w);
    vec3 N=normalize(nor);
    vec3 geoN=normalize(cross(dFdx(w),dFdy(w)));
    if(dot(N,dir)<0.) N=-N;
    float dist=distance(eye,w);
    if(k==64){
        float stone=fb(local*63.+2.*tint);
        float burn=rock(126.*local+17.*tint);
        float bottom=pow(sat(-N.z*.62+.422),2.);
        float vein=smoothstep(.621,.726,burn+.102*bottom+.173*(stone-.5));
        vec3 body=vec3(.054,.021,.017)*(.12+.54*stone+.61*abs(N.z));
        body+=vec3(.92,.083,.007)*(.267+.761*stone)*bottom*(.076+.89*vein);
        body+=vec3(3.23,.873,.026)*vein*vein*(.201+bottom*.984);
        body+=vec3(.115,.13,.23)*pow(1.-sat(dot(dir,N)),4.);
        col=vec4(body,.266);surf=vec4(N*.5+.5,.41);return;
    }
    if(k==62){
        col=vec4(vec3(.014,.011,.013)*(.28+1.62*abs(dot(N,sun))),.182);surf=vec4(N*.5+.5,.43);return;
    }
    if(k==63){
        float d=sat(abs(dot(N,dir)));
        float light=pow(sat(abs(N.z)),1.42);
        float a=smoothstep(.0,.267,local.z);
        float line=.033+.068*d+.416*light;
        float mask=window(val,.031,.228,.586,.986);
        float fade=(1.-smoothstep(.091,.266,local.z))*(.171+.731*mask)*(1.-.687*smoothstep(2224.,2243.,source));
        if(ign(gl_FragCoord.xy+cj*32.19)>fade)discard;
        vec3 cc=vec3(.911,.879,.83)*line*(.36+.64*d);
        cc+=vec3(2.73,1.39,.237)*a*(.36+.219*sin(917.*local.x+tm*33.1));
        col=vec4(cc,.895);surf=vec4(N*.5+.5,.36);return;
    }
    float a=fb(w*.32);
    float e=rock(w*2.26);
    vec3 off=ns(w*61.).rgb-.5;
    vec3 low=ns(w*5.9).rgb-.5;
    float bright=1.;
    float rough=.0;
    float metallic=0.;
    vec3 base;
    float ao=1.;
    if(k==0){
        vec4 flatbed=texture(earth,w.xy*.118);
        float grit=flatbed.r;
        float trace=flatbed.a;
        vec3 m=vec3(flatbed.g-.5,flatbed.b-.5,.0);
        N=normalize(mix(N,geoN,.18)+1.67*m+.155*off+.115*low);
        float patches=smoothstep(.27,.76,.81*a+.37*(e-.375));
        base=mix(vec3(.235,.123,.062),vec3(.595,.428,.269),patches);
        float lane=smoothstep(.26,.75,fb(w*vec3(.37,.18,.15)+8.33));
        base=mix(base,vec3(.71,.536,.36),.53*lane);
        base*=.75+grit*.49+.27*(e-.58)+.19*low.g;
        base*=.40+.60*trace;
        base*=1.-.40*smoothstep(9.,23.,abs(w.x));
        base*=.72+.38*fb(w*vec3(1.76,2.94,1.));
        float d=length(w.xy-vec2(-2.32,-2.51));
        ao=.72+.28*smoothstep(.0,.39,d);
        rough=.12;
    }else if(k==1||k==2){
        float tall=k==1?1.:0.;
        vec3 p=w*(k==1?1.:8.);
        float z=p.z+1.2*a+.115*e+.3*n(p*.23)+.038*p.x-.045*p.y;
        float bands=fb(vec3(.066*p.xy,z*3.6));
        float band2=fb(vec3(p.x*.021,z*.47,.014*p.y));
        float cracks=smoothstep(.27,.42,fb(vec3(p.xy*.94,p.z*.205)));
        float rust=smoothstep(.29,.81,.17*bands+.41*band2+.46*a);
        base=mix(vec3(.365,.147,.075),vec3(.675,.418,.256),rust);
        if(k==2) z*=.25;
        float lines=.5+.5*cos(z*6.8+2.*sin(.7*z));
        base*=val*(.73+.36*bands+.21*band2+.31*(e-.5)+.17*low.x+.13*off.y);
        base*=mix(.61,1.,cracks)*mix(.84,1.,smoothstep(.12,.31,lines));
        base*=mix(.72,1.,smoothstep(.27,.37,bands));
        base+=vec3(.102,.081,.058)*smoothstep(.58,.77,band2);
        N=normalize(mix(N,geoN,k==1?.66:.79)+.34*low+.15*off+.17*(ns(.85*p).rgb-.5));
        if(k==2)base=vec3(.466,.293,.19)*val*(.65+.56*e+.30*off.x+.39*low.y);
        base=mix(base,vec3(.62,.45,.31)*val,smoothstep(.55,.92,N.z)*.49);
        ao=mix(.71,1.,smoothstep(.53,1.04,val))*mix(.68,1.,smoothstep(-1.,.5,N.z));
        ao*=mix(1.,.72+.28*smoothstep(1.,7.,w.z),tall);
        if(k==2){
           vec3 plow=ns(w*16.).rgb-.5;
           N=normalize(N+plow*.35+.32*off);
           float stain=smoothstep(.25,.82,fb(w*8.33+1.38*a));
           base*=.80+.41*stain;
           base+=vec3(.076,.061,.04)*smoothstep(.21,.0,max(w.z,.0));
           base*=.68+.32*smoothstep(-.07,.09,w.z);
        }
        rough=.10;
    }else if(k>=10){base=tint;metallic=val;rough=.21;
    }else if(k==6){
        vec3 ink=mix(vec3(.59,.032,.008),vec3(.98,.76,.48),smoothstep(1.36,1.62,val));
        base=ink*(.54+.68*e+.23*off.z);
        N=normalize(N+.09*off);
    }else{
        float fleck=fb(36.*w+6.*a);
        if(k==3)base=mix(vec3(.036,.043,.057),vec3(.16,.142,.117),smoothstep(.33,.66,fleck))*val;
        else if(k==4)base=vec3(.75,.056,.012)*val;
        else base=vec3(.82,.75,.56);
        base=mix(base,vec3(.074,.039,.022),smoothstep(.67,.76,fleck));
        metallic=k==3?.85:.33;
        rough=.55;
        N=normalize(mix(N,geoN,.47)+.13*off);
    }
    float ndl=dot(N,sun);
    float sh=sha(w,geoN);
    float facing=sat(ndl);
    float key=.77*facing+.23*smoothstep(.08,.18,ndl);
    float area=.72+.28*sat(N.z*.5+.5);
    vec3 indirect=mix(vec3(.236,.144,.122),vec3(.17,.295,.47),sat(N.z*.56+.46));
    indirect+=vec3(.11,.065,.044)*(1.-facing)*area;
    indirect*=.80+.20*(.45+.55*a);
    vec3 light=vec3(1.69,1.395,1.08);
    vec3 H=normalize(dir+sun);
    float spec=pow(sat(dot(H,N)),mix(15.,74.,metallic));
    float rim=pow(1.-max(0.,dot(N,dir)),4.);
    vec3 c=base*(light*key*sh+indirect*ao);
    if(k==6)c*=.41+.59*smoothstep(-.18,.68,ndl*.5+val*.216+.32*e);
    c+=sh*light*spec*(.092+metallic*.87)*rough;
    c+=rim*(vec3(.093,.136,.195)*(.47+N.z*.41)*ao+base*.11)*(.92+metallic);
    if(k==6){
       c+=base*vec3(.72,.63,.41)*sat(-ndl+.38)*(.42+.58*sh);
       c+=rim*vec3(.23,.17,.055);
    }


    if(k>=10){
        vec4 E=character==0?expressA:expressB;
        vec4 L=character==0?lookS:lookG;
        float facing=sat(dot(N,dir)),edge=pow(1.-facing,3.1);
        float hard=val;
        float lit=(.33*smoothstep(-.07,.092,ndl)+.67*sat(ndl))*sh;
        vec3 lamp=normalize(vec3(-.762,-.519,.573));
        if(shot==4641.||shot==4286.||shot==2411.)lamp=normalize(vec3(-.98,.25,.226));
        float fill=sat(dot(N,lamp));
        vec3 bounce=mix(vec3(.423,.268,.233),vec3(.347,.493,.808),sat(.71*N.z+.39));
        vec3 envDir=reflect(-dir,N);
        vec3 reflection=mix(vec3(.35,.171,.108),vec3(.25,.472,.95),smoothstep(-.15,.12,envDir.z));
        reflection*=.23+.72*abs(envDir.z);
        reflection+=vec3(1.,.838,.64)*.71*bell((envDir.z+.044)*14.);
        float sheen=pow(sat(dot(envDir,sun)),178.)*sh+2.4*pow(sat(dot(envDir,lamp)),139.);
        float panel=pow(sat(dot(envDir,normalize(vec3(.03,-.84,.29)))),22.);
        c=tint*(bounce*(.784+.212*N.z)+light*lit+vec3(.615,.578,.565)*fill);
        c+=tint*edge*.152;
        c+=vec3(1.,.857,.615)*edge*(.02+.231*sh)*sat(ndl+.37);
        if(k==10||k==11){
            float x=abs(local.x),y=local.z;
            float mid=E.z;
            float mask=smoothstep(.043,.066,-local.y);
            float eyeH=smoothstep(.009,.0002,abs(y-.012-.346*(x-.032)));
            float occlusion=mask*(.54*bell((x-.034)*41.)*bell((y-.006)*77.)+.41*eyeH*mid);
            float front=dot(N,lamp);
            float keySide=smoothstep(-.071,.068,front+.073);
            float oil=.073+.178*bell(73.*x)*bell((y+.032)*42.)+.054*bell((x-.036)*93.)*bell((y+.025)*63.);
            float specSkin=oil*pow(sat(dot(envDir,lamp)),54.);
            vec3 shadeA=vec3(.352,.269,.292)+vec3(.177,.241,.358)*sat(.53+N.z);
            vec3 shadeB=vec3(.592,.503,.486)*(.659+.534*fill);
            c=tint*(shadeA+shadeB*keySide+lit*vec3(1.13,.953,.761))*(.805+.195*sh);
            c+=specSkin*vec3(1.,.76,.63);
            c*=1.-occlusion*vec3(.684,.819,.819);
            c+=vec3(1.,.666,.433)*edge*(.13+.46*lit);
            // Subtle warm return at the cheeks, jaw occlusion and a paired glabella crease.
            float cheek=bell((x-.041)*53.)*bell((y+.026)*67.)*mask;
            float phil=bell((x-.0042)*447.)*bell((y+.051)*157.)*mask;
            float corner=bell((x-(character==0?.011:.021)-.002*E.x)*183.)*bell((y+.064-.0032*L.w)*341.)*mask;
            float fold=bell((x-.0051-.143*y)*590.)*bell((y-.016)*131.)*mask;
            c*=vec3(1.031,1.,.974)+vec3(.035,-.068,-.059)*cheek;
            c*=1.-.086*phil-(.249*corner+.125*fold)*E.z;
            c+=vec3(.587,.273,.177)*edge*(.46+.41*sat(-N.z))*mask;
            float lip=bell((y+.071+E.x*.008)*561.)*bell(x*91.)*mask;
            c+=vec3(.097,.043,.034)*lip;
            float eyeFold=bell((y-.009-.227*(x-.033))*268.)*bell((x-.033)*51.);
            c*=1.-.141*eyeFold*mask;
            float underMask=smoothstep(.047,.084,-local.y);
            float naso=bell((x-.0088+.241*(y+.04))*477.)*bell((y+.046)*83.);
            float noseFold=bell((y+.041+.243*x)*1087.)*bell((x-.006)*218.);
            float relief=smoothstep(-.042,.004,local.x+.433*y-.004);
            float cheek2=bell((x-.043)*44.)*bell((y+.026)*74.);
            float lipLeft=bell((y+.061-.033*x)*572.)*bell(x*54.);
            float glint=bell((y+.073+.014*E.x)*511.)*bell((x-.005)*94.);
            float lowerCrease=bell((y+.016-.217*(x-.031))*680.)*bell((x-.036)*70.);
            float pressure=bell((x-.005-.24*y)*761.)*bell((y-.017)*165.);
            float sweat=bell((x-.056)*918.)*bell((y+.026)*211.)*smoothstep(.0,.037,local.x);
            c*=1.-underMask*(.116*naso*E.z+.219*noseFold+.124*lipLeft+.161*pressure*E.z);
            c+=underMask*(.089*glint*vec3(1.18,.68,.448)+.036*cheek2*vec3(.68,.303,.164));
            if(character==1){
                float hotFace=(shot==182.||shot==535.||shot==582.||shot==870.||shot==1593.||shot==2411.||shot==4286.||shot==4520.||shot==4641.)?1.:0.;
                float plane=smoothstep(-.056,.044,-N.x+.394*N.z+.142*relief-.157);
                float shade=smoothstep(.003,.011,y+.146*x-.01*relief);
                c*=.896+.116*plane-.249*shade*underMask-.08*hotFace*(1.-plane);
                c+=vec3(.221,.179,.124)*hotFace*underMask*plane*(.346+.37*cheek2);
                c*=1.-.191*underMask*lowerCrease*(.32+.701*E.z);
                if(shot==4641.||shot==2411.)c+=vec3(.434,.366,.269)*sweat*.451;
                float shadow=mask*smoothstep(-.02,.024,y+.15*x);
                c*=1.-(.17+.313*mid)*shadow;
                c*=1.-.21*mask*mid*bell((x-.0127+1.12*(y-.012))*431.)*bell((y-.016)*158.);
                c*=1.-.17*mask*mid*bell((x-.034)*69.)*bell((y+.012)*662.);
                if(shot==4286.||shot==535.||shot==582.||shot==2411.||shot==3855.||shot==4520.){
                    float split=smoothstep(-.014,.004,local.x+.327*y+.017-.027*sat(E.z))*mask;
                    float fringe=bell((x-.046)*68.)*bell((y+.047)*28.);
                    c*=(.713+.35*lit+.219*fill)*(1.-.351*split);
                    c+=vec3(.832,.487,.33)*edge*fringe;
                }
                if(shot==5267.||shot==5633.)c*=vec3(.916,.981,1.028);
                if(shot==535.||shot==2411.||shot==4520.||shot==4286.||shot==3316.){
                    float bounceLight=smoothstep(-.04,.012,-local.x+.13*y);
                    float jaw=1.-smoothstep(-.072,.011,y);
                    c+=vec3(.433,.361,.297)*mask*(.28+.72*bounceLight)*(.18+.81*jaw);
                    float underEye=bell((y+.013-.224*(x-.026))*728.)*bell((x-.037)*78.);
                    c*=1.-.39*mask*underEye*mid;
                }
                c*=1.-.219*bell((y-.016-.192*(x-.023))/.018)*mask;
                if(shot==4641.){
                    float rimSide=smoothstep(.195,.391,-N.x+.114*N.z);
                    c=c*(.239+.19*rimSide+.623*edge)+vec3(.361,.282,.23)*rimSide*edge;
                    c+=vec3(1.46,1.04,.796)*edge*rimSide;
                }
            }else{
                c*=1.-mask*E.z*(.961*smoothstep(-.035,.004,y)*smoothstep(.032,.012,y));
                if(shot==4127.){
                    float browLine=smoothstep(.024,.086,y+.711*(x-.023));
                    float crease=mask*bell((x-.012+.128*y)*621.)*bell((y-.021)*58.);
                    float wrinkle=mask*bell((y+.022+.19*(x-.033))*884.)*bell((x-.036)*86.);
                    c*=1.-.426*crease-.341*wrinkle-.379*browLine;
                    c+=vec3(.296,.069,.012)*edge;
                }
                if(shot==4127.){
                    float wr=bell((y+.019-.041*(x-.033)-.16*abs(x-.033))*812.)*bell((x-.031)*66.);
                    float wr2=bell((y+.024-.06*(x-.031))*921.)*bell((x-.036)*83.);
                    c*=1.-.443*mask*(wr+.483*wr2+.712*naso+.452*pressure);
                    c*=.831+.229*smoothstep(-.12,.014,-N.x-.054);
                    c+=vec3(.391,.308,.292)*sweat;
                }
                if(shot==4895.)c*=mix(1.,.356+.381*lit,smoothstep(-.028,.069,-local.y-.44*local.z));
            }
        }else if(k==12){
            vec2 P=1000.*vec2(local.x,local.z);
            float s=sign(P.x);
            vec2 q=P-vec2(s*(character==0?33.64:33.01)+L.x,(character==0?-1.77:-.53)+L.y);
            if(character==0){
                float n=length(q);
                float closed=1.-smoothstep(.18,.82,E.z);
                float e=mix(1.51,2.183,closed)-.376*E.w;
                c=mix(vec3(.018,.008,.009),vec3(.86,.899,.926),smoothstep(e-.23,e+.18,n))*(1.-.231*smoothstep(.99,8.,P.y));
                c*=1.-.087*smoothstep(1.3,7.1,P.y);
                if(shot==4127.){
                    c*=1.-.34*bell((P.y-6.)*.267);
                    c+=.431*bell(length(q-vec2(-1.1,1.2))*1.42);
                }
                c+=vec3(.63,.624,.572)*bell(length(q-vec2(-.681,.713))*2.77);
                if(E.z>.36)c=c*1.21+vec3(.29);
            }else{
                float radius=(source<3316.?6.37:5.77)-1.15*E.w+.305*E.z;
                if(shot==5633.)radius+=.37;
                float r=length(q)/radius; if(shot==2544.)r*=1.+.111*smoothstep(2543.,2549.,source);
                float a=atan(q.y,q.x);
                float hf=.071*sin(53.*a+sin(8.*a))+.037*sin(87.*a+.93)+.113*cos(19.*a+.72);
                vec3 amber=mix(vec3(1.32,.478,.018),vec3(1.791,1.43,.312),sat(.5-.59*q.y/radius+.41*hf));
                amber*=.894+.92*hf*bell((r-.761)*4.);
                amber+=vec3(.281,.213,.146)*bell((r-.442)*57.);
                amber+=vec3(1.29,.669,.084)*bell((r-.85)*39.);
                vec3 dark=vec3(.005,.006,.012)+vec3(.017,.015,.026)*sat(-P.y*.109);
                float iris=(1.-smoothstep(.896,1.,r))*smoothstep(.265-.093*E.w,.351-.074*E.w,r);
                amber+=vec3(.431,.174,-.014)*bell((r-.613)*4.)*sin(a*33.+r*5.41)*.371;
                amber*=.82+.18*smoothstep(-.331,.241,-q.y/radius)+.059*sin(a*151.+.47*cos(a*73.));
                if(shot==5633.)amber=mix(amber,vec3(.741,.731,.243)*(.61+.419*hf),.614);
                dark+=vec3(.031,.028,.022)*bell((r-1.)*3.);
                if(shot==5267.||shot==5633.)amber=amber*.266+vec3(.146,.117,.043);
                if(shot==4641.)amber*=1.37;
                float upper=smoothstep(.0,6.72,P.y-(abs(P.x)-33.)*.226);
                amber*=1.-.352*upper;
                if(source<3316. && shot!=2544.)amber*=1.27+.49*E.z;
                c=mix(dark*vec3(.33,.34,.344),amber,iris);
                c+=vec3(.079,.074,.062)*bell((P.y-.382*abs(P.x)+11.34)*1.14)*bell((abs(P.x)-41.6)*.276);
                c+=vec3(.12,.089,.051)*bell((r-1.257)*5.7)*sat(1.-upper);
                c+=vec3(.041,.039,.036)*pow(sat(.67+.4*cos(a-2.)) ,8.)*bell((r-1.92)*2.);
                c+=vec3(.076,.054,.041)*bell((r-.25)*24.);
                if(shot==4641.||shot==2411.||shot==4286.)c+=vec3(.138,.049,.003)*bell((r-1.)*2.6);
                c+=vec3(2.371,2.278,2.157)*bell(length(q-vec2(-2.02,2.46))*1.33);
                c+=vec3(.41,.23,.165)*bell(length(q-vec2(2.7,-2.919))*1.97);
                c+=vec3(.019,.013,.004)*bell(r*.67);
                if(meta.x==7.){
                    c*=.55;
                    c+=vec3(2.,.373,.025)*iris;
                    float reflection=bell((q.x-1.9)*.513)*bell((q.y+.612)*.218);
                    c+=reflection*vec3(3.49,.268,.03);
                }
                if(shot==2544.){
                    float scale=sat((source-2543.)/16.);
                    float ticks=bell((r-1.38)*24.)*smoothstep(.39,.63,abs(cos(a*24.)))+bell((r-1.56)*41.);
                    ticks+=bell((r-1.146)*83.)+.36*bell((r-.752)*17.)*(.36+.581*sin(7.*a+tm*7.));
                    ticks+=bell(min(abs(q.x),abs(q.y))*11.)*step(.22,r)*(1.-step(1.72,r));
                    c=mix(c,c*.111+vec3(.851,.429,.047)*ticks,scale);
                }
            }
            c=mix(c,vec3(.027,.016,.012),smoothstep(.772,.933,E.y));
        }else if(k==42){
            float x=tint.x,y=tint.y;
            float teeth=L.z;
            float edgeLine=smoothstep(.686,.961,abs(y))+.99*smoothstep(.87,.99,abs(x));
            float whiten=smoothstep(.242,.698,teeth)*(.98-.75*smoothstep(.231,.497,E.x));
            float upper=smoothstep(.51-.72*teeth+.69*E.x,.62-.72*teeth+.69*E.x,y);
            float lower=1.-smoothstep(-.71+.223*teeth,-.59+.224*teeth,y);
            float gap=abs(y+.066-.138*sin(2.714*x))-(.043+.037*smoothstep(.3,.79,abs(x)));
            float clenched=(.17+.81*smoothstep(.01,.121,gap));
            vec3 enamel=mix(vec3(.297,.219,.171),vec3(.932,.796,.636),.29+.67*sat(y+.4))*(1.-.262*pow(abs(x),4.));
            c=mix(vec3(.015,.002,.007),vec3(.242,.037,.048),1.-smoothstep(-.76,-.07,y));
            c=mix(c,enamel*mix(1.,clenched,whiten),max(.83*upper*sat(E.x*3.+teeth),max(lower*teeth,whiten)));
            if(character==0 && shot==4127.){
                float incisor=smoothstep(.372+.268*x*x,.411+.321*x*x,y);
                float low=1.-smoothstep(-.743-.13*x*x,-.612-.13*x*x,y);
                c=mix(c,vec3(.527,.084,.116),bell((y+.54)*5.)*bell(x*1.29));
                c=mix(c,vec3(.932,.86,.721),max(incisor,.886*low));
            }
            c*=1.-.361*smoothstep(.369,.984,y);
            c+=vec3(.127,.091,.048)*bell((y+.291)*9.)*bell(2.41*x)*whiten;
            c=mix(c,vec3(.022,.004,.008),sat(edgeLine));
        }else if(k==13||k==15||k==16)c=tint*(.391+.36*sat(ndl)+.11*fill);
        else if(k==17||k==18||k==19){
            c=mix(tint,vec3(.823,.714,.513),.233)*(vec3(.27,.249,.239)+fill*.415+lit*light*1.04)*(.721+.279*sh);
            c+=tint*(.234*bell((local.z-.064+local.x*.305)*116.)+.46*panel);
            c*=.932+.118*sin(local.x*1999.+local.z*291.+sin(local.y*334.)*3.);
            c+=vec3(1.4,.887,.381)*edge*lit;
            float strand=sin(local.x*803.+local.z*303.+sin(65.*local.y)*2.);
            float stripe=bell((local.z+.34*local.x+.117*local.y-.086+.002*strand)*139.);
            c*=.851+.123*sh+.035*strand;
            c+=vec3(.424,.345,.184)*stripe*sat(.76+.34*N.z);
            if(shot==4641.)c*=.48+1.21*sh*lit;
        }else if(k==29||k==30||k==44||k==45){
            float power=mix(.083,2.07+2.36*status.z,tech.x);
            if(k==44||k==45)power*=.41+.621*tech.y;
            c=tint*power+vec3(.134,.021,.003)*tech.x;
        }else if(k==38||k==39){
            c*=vec3(.78,.78,.72);
            c+=.048*panel+sheen*.184+.087*edge;
            c*=.973+.066*ns(w*660.).x;
        }else if(k==41||k==20||k==40){c*=.89+fill*.174;}
        else if(hard>.36){
            float seam=bell((envDir.z-.071*sin(w.x*11.))*22.);
            c=tint*(.187+lit*.319)+reflection*(.027+.54*edge+.44*tint)+sheen*vec3(.91,.796,.613)*.822+panel*.114;
            c+=vec3(1.073,.95,.87)*(.064+.344*edge)*seam;
            c*=vec3(.88,.733,.563);
            c+=vec3(1.133,.488,.053)*tech.x*bell((envDir.x+.416)*17.)*.192;
            if(k==24)c+=vec3(.21,.18,.137)*bell((envDir.y+.684)*37.)*sat(N.z+.137);
            c+=vec3(.98,.776,.535)*lit*edge*.72;
            if(character==1)c+=vec3(.228,.067,.004)*bell((envDir.z+.134)*14.)*(.63+status.z);
        }else {
            c*=.954+.071*n(w*969.);
            c+=.061*panel;
            if(k==34)c*=vec3(1.11,1.013,.7);
            if(k==31&&character==1){
                float band=abs(local.x);
                float stripe=-local.z+.442*band;
                float bars=bell((stripe-.319)*122.)+bell((stripe-.353)*134.)+bell((stripe-.387)*141.);
                float vent=bell((band-.069)*32.)*bars*smoothstep(.04,.092,-local.y);
                c+=vec3(1.71,.727,.064)*vent*tech.x*(1.4-.39*sh);
            }
            if(k==43){
                float hem=min(.486*(1.-abs(local.x)),1.-local.y);
                float cord=bell((hem-.021)*261.);
                c*=vec3(.921,.963,1.024)*(1.-.23*cord+.114*bell((hem-.016)*291.));
                c+=.18*edge*vec3(.752,.855,1.)+.106*cord*sin(629.*(local.x+local.y));
            }
            if(k==43||k==32)c=c*vec3(.954,1.023,1.116)+vec3(.312,.363,.436)*(.321+.573*sat(-dot(N,sun)));
        }
        if(meta.x==2.&&k!=12) {
            if(character==1){
                c*=vec3(.093,.063,.073);
                c+=vec3(1.776,.661,.201)*pow(sat(1.-dot(dir,N)),2.271)*smoothstep(-.04,.286,N.z-.51*N.x);
            }
            else if(k!=38&&k!=39){
                if(k==10)c=c*vec3(.441,.227,.137)*(.253+.891*sat(-N.x))*smoothstep(.001,.044,-local.z+local.x*.344+.027);
                else c*=.017;
            }
        }
        if(meta.x==2.&&k==12)c=vec3(320.);
        if(shot==4641.&&character==1&&k!=10&&k!=11&&k!=12) {
            float gold=dot(N,vec3(-.711,.183,.481));
            float line=pow(sat(1.-facing),4.);
            if(k==17||k==18||k==19)c=c*(.516+.534*sat(gold))+line*vec3(1.677,1.385,.834)*sat(gold+.36);
            if(k==31)c*=.248+.784*line;
        }
        if(shot==4641.&&character==0&&k!=12){
            c=c*.047+vec3(1.284,1.167,1.101)*bell((facing-.157)*5.1)*smoothstep(.06,.74,N.z+.338*N.x);
        }
        if(shot==4641.&&character==0&&k==12)c*=2.36;
        if(shot==4641.&&character==0&&k==38)c+=vec3(.381,.022,.013)*(.16+.87*sat(dot(N,normalize(vec3(-.45,-.73,.66)))));
    }
    if(character>=0 && meta.x!=2.){
        float edge=pow(1.-abs(dot(dir,N)),2.09);
        float cold=sat(.56+.648*N.z-.37*N.x);
        float key=pow(sat(dot(N,normalize(vec3(-.81,-.11,.67)))),1.52);
        float hot=0.;
        if(shot==106.||shot==182.||shot==395.||shot==428.||shot==486.||(shot>=535.&&shot<=663.)||
          shot==1652.||shot==2106.||shot==2178.||shot==4520.||shot==4609.||shot==4641.)hot=1.;
        if(k>=17&&k<=19){
            c*=vec3(1.04,1.093,1.137);
            c+=vec3(1.261,1.09,.717)*(.541*key+edge*cold*(.211+hot));
            if(shot==5267.)c*=vec3(.786,.842,.871);
        }
        if(character==1&&k>=21&&k<=28){
            vec3 R=reflect(-dir,N);
            float rim=pow(sat(dot(R,normalize(vec3(.612,-.77,.243)))),87.);
            float stripe=bell((R.z+.27*R.x+.11)*22.);
            float side=pow(sat(.532+.636*R.y),5.);
            c*=.766+.121*cold;
            c+=vec3(.794,.928,1.24)*(.427*stripe+.291*side)*(.468+.371*edge);
            c+=vec3(1.86,1.224,.411)*(rim+.159*edge)*(.453+.584*hot);
        }
        if(k==31||k==34){
            float side=sat(dot(N,normalize(vec3(-.571,-.561,.741))));
            float thin=radians(180.)*.5;
            float lift=smoothstep(.493,.552,side);
            c*=.815+.234*lift+.146*side;
            c+=vec3(.234,.224,.213)*edge*(.44+.413*key);
            float fold=bell((local.z+.311+.374*abs(local.x))*376.)*smoothstep(.028,.103,abs(local.x));
            c*=1.-.176*fold*smoothstep(.02,.072,-local.y);
        }
        if(k==43){
            float hem=smoothstep(.962,.974,local.y)*(1.-smoothstep(.979,.993,local.y));
            c*=.779+.243*sat(dot(N,sun)+.448)-.212*hem;
            c+=vec3(.421,.398,.374)*edge;
        }
        if(k>=20&&k<=41&&character==1){
            float metal=(k==31||k==32)?0.:1.;
            float white=sat(.529+dot(N,vec3(-.33,.47,.724)));
            float streak=pow(sat(dot(reflect(-dir,N),normalize(vec3(.087,-.22,.994)))),18.);
            c+=vec3(1.84,1.26,.642)*(edge*cold*.108+streak*.423)*metal;
            c+=hot*vec3(1.578,1.121,.535)*(edge*(.053+key*.66)+.042*key);
            c+=vec3(.37,.351,.306)*(1.-metal)*white*(.376+.54*hot);
        }
        if(shot==486.||shot==4609.||shot==2178.||shot==4895.){
            float rim=pow(sat(dot(N,normalize(vec3(-.6,.8,.2)))),3.);
            c+=vec3(.748,.649,.527)*edge*(.13+.376*key+.381*rim);
            if(k==34)c+=vec3(.34,.235,.027)*key;
            if(k==38||k==39)c*=1.367;
        }
        if(shot==4641.&&character==1){
            float key=smoothstep(.17,.55,dot(N,vec3(-.796,.487,.348)));
            c+=vec3(2.01,1.894,1.609)*edge*(.136+.857*key);
        }
    }
    if(k==0&&wind.z>.01){
        float v=abs(w.y-1.7+.38*sin(w.x*.57)+.21*(e-.5));
        float trail=1.-smoothstep(1.03,1.74,v+1.27*(a-.5));
        float hot=smoothstep(.448,.729,rock(w*3.1)+.183*(e-.4));
        c=mix(c,vec3(.036,.016,.023)+hot*hot*vec3(3.3,.557,.018),trail*wind.z*smoothstep(.91,3.11,w.x));
    }
    if(shot<450. && character==1){
        if(k>=21&&k<=28)c=c*vec3(.361,.281,.235)+vec3(.261,.237,.239)*pow(1.-sat(dot(N,dir)),3.);
        if(k==30&&shot==0.)c*=.19;
        if(k==29)c*=vec3(1.34,1.29,.915);
        if(k==31&&shot<=182.){
            vec2 a=vec2(abs(local.x),-local.z);
            float m=bell((a.y-.231-.65*(.122-a.x))*61.)*bell((a.x-.076)*25.);
            m+=bell((a.y-.283-.61*(.122-a.x))*65.)*bell((a.x-.065)*27.);
            c+=m*vec3(2.37,1.63,.448)*smoothstep(.042,.084,-local.y)*tech.x;
        }
    }
    c*=status.x;
    for(int i=0;i<6;i++){
        vec4 P=spots[i];
        if(P.w<=.0) break;
        vec3 delta=P.xyz-w;
        float r2=dot(delta,delta);
        float L=P.w*P.w;
        c+=vec3(1.618,.515,.039)*(.131+.71*sat(dot(normalize(delta),N))+.29*pow(sat(dot(N,normalize(dir+normalize(delta)))),21.))*L/(.013+.242*L+r2);
    }
    if(shot==4609.&&character==0){
        c*=dist<.74?vec3(.174,.182,.219):vec3(.741,.641,.591);
    }
    if(shot==4895.&&k==43)c=vec3(.641,.696,.759)*(.61+.316*N.z+.291*N.x)+.385*c;
    if(shot==4127.&&k==15&&abs(local.x)<.013)c=mix(c,vec3(.126,.053,.033),.864);
    if(character==0&&k==15&&abs(local.x)<.012&&local.z>-.04)c=mix(c,vec3(.273,.162,.114),.7);
    if(character<0 && (k==0 || k==1 || k==2)){
        float lum=dot(c,vec3(.261,.63,.109));
        c=mix(c,lum*vec3(1.109,1.,.891),.415);
        if(k==1)c*=.784;
        if(k==0)c*=1.082;
        if(shot==910.||shot==941.||shot==2351.||shot==2069.){
            if(k==2)c*=.31+1.833*sat(dot(N,normalize(vec3(-.87,-.154,.634))));
            else if(k==0)c*=.336;
        }
    }
    float category=character<0?(k==2 && shot!=2260.&&shot!=5267.?.19:.0):(k==10||k==11||k==12||k==42?.62:1.);
    if(residue>.0){c=mix(c,vec3(.163,.158,.149),.42);category=.915;}
    if(shot==428.&&character==1&&k==12&&source>=438.){
        float amber=smoothstep(.011,.217,c.r)*smoothstep(-.017,.136,c.r-c.b);
        c+=vec3(4.3,1.872,.047)*amber;
    }
    if(shot==486.&&character==1){
        if(k==31){
            vec2 a=vec2(abs(local.x),-local.z);
            float m=bell((a.y-.228-.72*(.122-a.x))*64.)*bell((a.x-.081)*25.);
            m+=bell((a.y-.277-.612*(.122-a.x))*77.)*bell((a.x-.064)*27.);
            c*=vec3(.019,.014,.027);
            c+=m*vec3(18.31,9.94,.678)*smoothstep(.036,.073,-local.y);
        }
        if(k==40||k==20||k==21||k==41)c*=.177;
        if(k==29||k==30)c*=12.11;
    }
    if(character==1&&source<3316.){
        if((k==29||k==30)&& (shot==1529.||shot==1593.||shot==1652.||shot==1683.||shot==2862.||shot==2889.))
            c*=vec3(4.5,3.2,1.018)*(.79+.21*sin(source*.53+local.z*32.));
        if(k==11&&(shot==535.||shot==582.||shot==3026.||shot==2411.)){
            float side=smoothstep(-.053,.028,local.x-.32*local.z);
            c*=mix(vec3(1.17,1.13,1.07),vec3(.577,.498,.491),side);
        }
    }
    // Art-directed material response. The bands follow the world-space light
    // and articulated normals; the rim is strongest on the light-facing side.
    if(character>=0){
        vec3 Ns=N*basis;
        float side=dot(Ns,normalize(vec3(-.69,.73,.29)));
        float edge9=1.-smoothstep(.018,.29,abs(dot(N,dir)));
        float high=smoothstep(.023,.13,side+.067*(sh-.5));
        float cool=smoothstep(-.621,.689,Ns.y);
        float warm=pow(sat(dot(Ns,normalize(vec3(-.47,.36,-.81)))),2.);
        float k9=high*.561+.296*sat(side)+.143*sh;
        if(k==43 || (k==32&&character==0)){
            float a=abs(dot(N,normalize(vec3(-.67,-.21,.742))));
            float band9=smoothstep(.328,.426,a);
            vec3 silk9=mix(vec3(.318,.339,.411),vec3(.893,.884,.787),.636*band9+.364*a);
            silk9+=vec3(.147,.166,.19)*cool+.317*edge9;
            c=mix(c,silk9*(.337+.732*status.x),shot==477.?.23:.736);
            if(k==43){
                float depth9=local.y;
                float q=local.x+.094*sin(4.74*depth9-3.53*tm+.62*sin(local.x*7.6))*(.39+.612*depth9);
                float ribs=sin(q*9.87+depth9*1.09)+.31*sin(q*18.67-depth9*4.477);
                float fold9=smoothstep(-1.037,-.27,ribs)*.37+.63*smoothstep(-.51,.07,ribs);
                float delta9=dot(N,basis*normalize(vec3(-.63,.72,.35)));
                float wrap9=smoothstep(-.527,.609,delta9);
                float hem9=min(.572*(1.-abs(local.x)),1.-depth9);
                float press9=bell((hem9-.016)/.003);
                c*=.449+.231*wrap9+.319*fold9-.199*press9;
                c+=vec3(.191,.17,.137)*smoothstep(.86,1.21,ribs)*(.31+.691*wrap9);
                if(shot==1341.)c*=.681;
            }
        }
        if(k==10 || k==11){
            bool g9=(character==1);
            float front9=smoothstep(.046,.083,-local.y);
            float crown=front9*smoothstep(-.001,.059,local.z+.157*abs(local.x));
            float plane=side+(g9?-.008:.222)-.469*crown*(g9?1.:.025);
            float split9=smoothstep(-.027,.049,plane);
            float glow9=pow(sat(Ns.z),1.77);
            vec3 color9=g9?vec3(1.19,.838,.571):vec3(1.11,.644,.411);
            vec3 secondary=g9?vec3(.201,.142,.125):vec3(.383,.176,.111);
            float value=dot(c,vec3(.271,.601,.128));
            vec3 planeShade=mix(secondary*(.671+.433*cool),color9*(.767+.193*glow9),split9);
            float conserve=smoothstep(.016,.154,value)*(.63+.37*sh);
            c=mix(c,planeShade*(.21+.839*status.x),conserve*(g9?.434:.547));
            c+=vec3(1.03,.773,.526)*warm*edge9*.539;
            if(g9){
                float brow9=bell((local.z-.269*abs(local.x)+.002)*88.);
                c*=1.-.229*front9*brow9;
                if(shot==535.||shot==2411.||shot==182.||shot==4286.||shot==582.||shot==3316.){
                    // Faceted cheek shadow with light reflected up from the desert floor.
                    float slash9=smoothstep(-.002,.002,.54*local.x+.85*local.z+.002);
                    c*=1.-front9*slash9*.286;
                    c+=vec3(.142,.111,.087)*front9*(1.-slash9)*smoothstep(-.049,-.018,local.z);
                }
            }
            if(shot==4127.)c*=1.-.4*smoothstep(.012,.08,local.z);
        }
        if(character==1){
            if(k>=17&&k<=19){
                float hband=bell((local.z+.12*local.x-.057+sin(92.*local.x+local.y*21.)*.005)*133.);
                float blade=smoothstep(.31,.62,abs(Ns.x+.245*Ns.y));
                c=c*vec3(.99,1.018,1.07)*(.551+.288*k9+.239*blade)+vec3(.092,.079,.043)*k9;
                c+=vec3(.663,.557,.311)*hband*(.061+.36*blade)*high;
                c+=vec3(1.22,1.12,.851)*edge9*smoothstep(.05,.62,side);
            }else if(k==31&&shot!=486.){
                c=mix(c,vec3(1.017,1.043,1.06)*(.241+.823*k9)*(.373+.677*status.x),.364);
            }else if(k>=21&&k<=28){
                vec3 refl=reflect(-dir,N)*basis;
                float strip=1.-smoothstep(.038,.07,abs(refl.y-.137*refl.x-.372));
                float strip2=bell((refl.y+.351+.073*refl.x)*49.);
                c*=.566+.179*cool+.137*high;
                c+=vec3(.467,.411,.331)*strip*(.146+.438*warm+.166*k9);
                c+=vec3(.33,.388,.456)*strip2*(.21+.29*cool);
                c+=vec3(.734,.602,.391)*edge9*high*.386;
            }else if(k==29||k==30){
                float charge9=tech.x;
                if(shot==0.||shot==106.||shot==182.)c+=vec3(1.647,.484,.017)*charge9*charge9;
                if(shot==2178.)c+=vec3(3.5,.784,.059)*(.38+.62*beat.z);
            }
        }else if(k==34){
            c*=vec3(1.043,1.105,.866)*(.726+.331*k9);
            c+=vec3(.153,.102,.023)*high;
        }
    }
    if((shot==3999.||shot==4051.)&&character==0&&k>=31&&k<=39){
        c=vec3(.72,.427,.282)*(.46+.51*smoothstep(-.12,.066,dot(N,normalize(vec3(-.44,-.57,.72)))));
        if(unit11==2||unit11==9||unit11==18||unit11==10||unit11==19)c=vec3(.122,.082,.061)*(.521+.491*sat(N.z+.31));
        if(k==36||k==35)c*=.192;
    }
    if(shot==3999.&&character==1&&unit11==23){
        vec3 loc=transpose(mat3(joints[23]))*(world-joints[23][3].xyz);
        float arc=loc.z+.437-.045*sin(loc.x*14.);
        float core=length(vec2(loc.x*5.2,arc*8.6))+.051*cos(67.*loc.x)+.038*sin(128.*arc);
        float sclera=bell((core-.68)*8.5);
        c=mix(vec3(.017,.021,.032),c,.09+.62*smoothstep(.78,1.19,core));
        c+=vec3(.013,1.33,4.8)*bell(core*2.88);
        c+=vec3(.08,.47,.751)*sclera;
        c+=vec3(.368,.228,.082)*bell((core-.972)*20.);
        c+=vec3(.855,1.1,1.21)*bell((core-.67)*23.);
    }
    if(shot==4090.&&character==1&&k==31)c*=vec3(.063,.043,.061);
    col=vec4(c,category);
    surf=vec4(N*.5+.5,character==1?.36:((k==38||k==39)?.76:1.));
}
