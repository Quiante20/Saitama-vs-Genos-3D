// V13. Time is still in the 30 Hz reference exposure domain. A shared domain
// displacement keeps every bifurcation welded to its parent during the pulse.
vec2 ionWarp13(vec2 x,float tick){
    vec4 lo=ns(vec3(10.6*x,tick));
    vec4 hi=ns(vec3(34.1*x,-tick));
    vec4 tip=ns(vec3(109.7*x,tick+4.1));
    return (lo.xy+lo.zw-1.)*.081+(hi.xy+hi.zw-1.)*.034+(tip.xy+tip.zw-1.)*.0092;
}
float path13(vec2 p0,vec2 a,vec2 b,float radius){
    vec2 ab=b-a, q=p0-a;
    float h=sat(dot(q,ab)/max(dot(ab,ab),1.e-7));
    return length(q-h*ab)/radius;
}
#define AX13(a,b,r) d=min(d,path13(z,a,b,r))
#define L13(x,y,X,Y,r) AX13(vec2(x,y),vec2(X,Y),r)

vec3 arc13(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=486.&&shot!=663.&&shot!=1593.&&shot!=1683.&&shot!=1829.&&shot!=1886.)return c;
    float t=source;
    vec4 raw=texture(colors,uv), nor=texture(normalBuffer,uv);
    bool body=raw.a>.36;
    bool chip=abs(raw.a-.266)<.002;
    float rim=pow(1.-sat(dot(nor.xyz*2.-1.,-rd)),1.93);
    float d=99.,energy=1.,violet=.0,ash=.0;
    float tick=t*.179;
    vec2 z=p+ionWarp13(p,tick);
    if(shot==486.){
        float last=smoothstep(519.,529.,t);
        float kick=bell((t-488.)/1.57)+.69*window(t,491.,496.,500.,504.)+.72*window(t,506.,510.,527.8,529.)+.52*last;
        energy=kick*(1.-smoothstep(531.,533.,t));
        float w=.0035+.0047*bell((t-488.)/1.1)+.003*last;
        z=mix(p,z,.79);
        vec2 heel=loc7(33,vec3(.0)),elbow=loc7(35,vec3(.0)), knee=loc7(42,vec3(.0));
        vec2 v=mix(heel,vec2(-.39,.53),.57);
        AX13(heel,v,w); AX13(v,vec2(-.46,.53),w*.72);
        AX13(v,v+vec2(-.22,.15),w*.34);
        AX13(heel,mix(heel,knee,.43)+vec2(-.03,.17),w*.73);
        if(t>505.){
            vec2 g=elbow+vec2(.141,.168);
            AX13(elbow,g,w*1.4);AX13(g,vec2(.81,.581),w*1.48);
            AX13(g,g+vec2(.008,.19),w*.53);
            L13(-.04,.27,-.002,.53,w*.56);
        }
        if(t<500.||t>519.){
            AX13(knee,vec2(.34,-.361),w*.74); L13(.34,-.361,.56,-.52,w*.76);
            if(t>519.){AX13(heel,vec2(-1.,.33),w*1.43); AX13(v,vec2(-.15,.56),w*.88);}
        }
        if(body)energy*=.34+.57*rim;
    }else if(shot==663.){
        if(t>693.){
            // The near side of the white cape falls into silhouette as a moving
            // wall of light sweeps past it. Its arc reverses curvature twice.
            float k=smoothstep(693.8,697.,t);
            float run=smoothstep(700.5,705.,t);
            float tail=smoothstep(706.,709.,t);
            vec2 q=p-vec2(-.264,.042);
            float v=p.y-.423*p.x;
            float streak=fb(vec3(.814*p.x-.136*t,v*67.,t*.054));
            float ray=length(q)+.017*(streak-.5);
            float cut=mix(ray-.24-.712*k,abs(v+.094+.042*run)-mix(.91,.283,run),smoothstep(700.5,702.4,t));
            float gold=bell(cut/.109)+.37*bell((cut+.23)/.074)+.096*cos(cut*27.+v*3.+streak*1.3);
            vec3 orb=vec3(.997,.984,.952)-vec3(.013,.039,.434)*(gold+.206)+vec3(.086*(streak-.5));
            vec3 sky=vec3(.111,.208,.497)+vec3(.91,.93,1.)*pow(streak,3.6)+vec3(.25,.29,.46)*bell(cut/.071);
            vec3 field=mix(sky,orb,1.-smoothstep(-.019,.024,cut));
            field=mix(field,vec3(.528,.512,.510),tail*.82*bell(cut/.23));
            float wing=length((p-vec2(-.22,-.127))*vec2(.65,.91))+.16*(streak-.5)-.424;
            field=mix(field,vec3(1.,1.,.965),tail*bell(wing/.081));
            float radius=.148+.54*bell((t-701.96)/.71)-.552*bell((t-703.)/.51)+.48*bell((t-704.)/.71)-.31*bell((t-705.)/.94)+.42*bell((t-707.)/.81)-.074;
            float bend=.61*bell((t-701.)/.69)+.91*bell((t-702.1)/.85)-.337*bell((t-703.)/.58)+.654*bell((t-704.)/.57)+.44*bell((t-707.)/.64)-.36*bell((t-708.4)/.59);
            float edge=.051-.179*run+.442*bell((t-701.)/.641)+.252*bell((t-707.)/.56)+.115*sin((t-699.)*2.9);
            float lip=p.x-edge-bend*p.y-radius*p.y*p.y+.044*sin(5.35*p.y+.201*t);
            lip=mix(min(.115+.154*cos(p.x*5.4)-p.y,.356+p.x+.25*p.y),lip,smoothstep(698.,699.,t));
            float fold=bell((lip-.24-.191*sin(p.y*4.1))/.24);
            vec3 fabric=vec3(.068,.066,.081)+vec3(.013,.022,.034)*fold+vec3(.061,.058,.073)*smoothstep(.045,.57,p.y);
            fabric+=vec3(.067,.047,.022)*smoothstep(.24,.37,-p.y+.147*sin(5.*p.x))*smoothstep(.19,.61,lip);
            fabric+=vec3(.89,.89,.88)*bell(lip/.016);
            float wake=1.-smoothstep(707.,709.9,t);
            for(int j=0;j<16;j++){
                float id=float(j);
                vec2 point=vec2(.99-2.1*fract(noise2d(vec2(id,12.))+.071*t),.59-1.22*fract(noise2d(vec2(id,23.))+.108*t));
                vec2 dir=vec2(.57+.34*sin(id),.77);
                float shard=path13(p,point,point+dir*(.036+.13*noise2d(point+id)),.003+.009*noise2d(vec2(2.,id)));
                field=mix(field,vec3(.094,.097,.147),wake*(1.-smoothstep(.57,1.1,shard))*.74);
            }
            field=mix(field,fabric,smoothstep(-.012,.011,lip)*smoothstep(697.45,698.,t));
            float keep=body?(nor.w<.52?1.-smoothstep(698.08,698.92,t):1.-smoothstep(697.04,697.94,t)):.0;
            c=mix(c,field,(1.-keep)*mix((1.-smoothstep(.0,.011,cut))*smoothstep(693.5,695.,t),1.,smoothstep(697.1,697.86,t)));
            if(body&&nor.w<.52&&t>696.5&&t<699.){
                float front=smoothstep(697.,698.,t)*smoothstep(-.024,.032,lip);
                c=mix(c,grade(raw.rgb)*.95,.493*window(t,696.5,697.3,698.1,698.93)*(1.-front));
                c=mix(c,fabric,front);
            }
            if(t>=695.)return c;
        }
        z=mix(p,z,.71);
        float w=.006+.0045*bell((t-664.)/2.)+.006*bell((t-691.)/4.);
        L13(-.96,-.411,-.61,-.263,w);L13(-.61,-.263,-.434,-.274,w);
        L13(-.434,-.274,-.221,-.07,w);L13(-.221,-.07,.143,-.008,w);
        L13(.143,-.008,.368,.138,w);L13(.368,.138,.91,.271,w);
        L13(-.434,-.274,-.41,-.409,w*.21);L13(.368,.138,.53,.302,w*.26);
        energy=(body?.13:1.)*window(t,662.,663.,691.,695.);
        for(int j=0;j<2;j++){
            vec2 a=loc7(j==0?28:37,vec3(.0,.0,-.04));
            vec2 h=p-a;
            float k=length(h);
            float flash=window(t,665.,670.,691.,695.);
            float flame=bell((k+.095*(fb(vec3(h*19.,t*.17))-.5))/.092)*flash;
            c+=vec3(1.,.763,.062)*flame*.75+vec3(1.,1.,.87)*bell(k/.041)*flash;
        }
    }else if(shot==1593.){
        float beat=.45*bell((t-1613.)/1.5)+window(t,1616.,1621.,1626.,1628.7)+window(t,1628.5,1631.,1636.,1644.);
        if(beat<.01)return c;
        z=mix(p,z,.93);
        for(int j=0;j<2;j++){
            float s=j==0?-1.:1.;
            vec2 a=loc7(j==0?25:34,vec3(.0));
            vec2 b=loc7(j==0?26:35,vec3(.0));
            vec2 fork=a+vec2(.139*s,.116);
            vec2 up=a+vec2(.091*s,.531);
            float root=.009+.006*beat;
            AX13(a,fork,root); AX13(fork,up,root*.86); AX13(fork,fork+vec2(s*.358,.372),root*.88);AX13(fork,b,root*.71);
            AX13(fork,fork+vec2(.271*s,.17),root*.49);
            AX13(a,b+vec2(.067*s,-.234),root*.41);
            AX13(fork,b+vec2(.24*s,-.098),root*.53);
            float light=bell(length(p-a)/.227);
            c+=vec3(.17,.26,.51)*beat*light*(body?.29+rim:.81);
        }
        energy=beat*smoothstep(.197,.34,abs(p.x));
    }else if(shot==1683.){
        float plasma=window(t,1736.,1737.,1747.7,1749.4);
        float boil=smoothstep(1747.2,1749.,t);
        float heat=smoothstep(1683.,1695.,t);
        float grit=fb(vec3(p*vec2(29.,64.),t*.047));
        float sparkle=rock(vec3(p*vec2(59.,149.),t*.022));
        vec3 relight=vec3(.0);
        if(!body&&!chip)c*=mix(vec3(.32,.29,.47),vec3(.98,.84,.69),smoothstep(.387,.68,grit));
        if(body)c*=vec3(.76,.62,.62);
        for(int j=0;j<2;j++){
            float s=j==0?-1.:1.;
            vec2 a=loc7(j==0?27:36,vec3(.0,.0,-.123));
            vec2 h=p-a;
            float y=-h.y;
            float offset=j==0?-.021-.059*y:.064+.365*y;
            float x=h.x-offset;
            // Ion column, white filament and yellow corona. Thin at contact.
            float maxDepth=.321-.026*s;
            float floorFlash=bell((y-maxDepth)/.061);
            float flow=fb(vec3(63.*x,11.*y-t*.48,t*.26));
            float col=window(y,-.061,.009,maxDepth-.017,maxDepth+.016);
            float width=.029+.011*(1.-sat(y/maxDepth))+.034*(flow-.5);
            float strike=col*(1.-smoothstep(.006,.027,abs(x)-width*.5));
            float plume=col*bell(x/.077);
            float ring=length(vec2(x*.68,(y-maxDepth)*1.74));
            float r=ring+.049*(grit-.5)+.022*(sparkle-.5);
            float ph=fract((t-1683.)*.087+.17*s);
            float wave=bell((r-.041-.241*ph)/.013)*(1.-ph*ph);
            float basin=1.-smoothstep(.044+.107*boil,.139+.199*boil,r);
            float molten=smoothstep(.32,.63,sparkle*.6+grit*.4);
            float fire=basin*(.39+.631*boil)*(.25+1.21*molten)+.39*wave;
            vec2 spire=vec2(x*55.,y*6.+.42*t);
            float flame=fb(vec3(spire,t*.051));
            float rising=smoothstep(.39,.71,flame)*boil*bell((y-.185)/.151)*bell(x/.224);
            fire+=rising;
            float mount=length(h*vec2(.87,1.36));
            float radial=abs(mount-.144+.01*(grit-.5));
            float vent=bell(radial/.018)*(.42+.5*flow);
            vec3 light=vec3(1.,.31,.05)*(plume*.89+vent+bell(mount/.107)+floorFlash*bell(x/.27)*.52);
            light+=vec3(1.24,1.14,.14)*fire+vec3(1.05,1.07,.49)*strike+vec3(1.,.98,.84)*col*bell(x/.018);
            light+=vec3(.72,.54,.16)*wave*boil+vec3(.57,.48,.26)*floorFlash*bell(x/.12);
            if(!body&&!chip)relight+=light;
            else if(body)relight+=light*(rim*.26+.012)+vec3(1.,.61,.21)*bell(length(vec2(x,y))/.062)*.66;
        }
        // Remove specular speck from the shoe where the old floor reflection leaked.
        vec2 shoepos=loc7(42,vec3(.0));
        if(length((p-shoepos)*vec2(1.35,.78))<.143&&min(c.g,c.r)>.41)c*=.125;
        c+=relight*(.26+.74*heat);
        if(!body&&boil>.01)c=mix(c,vec3(1.,.886,.198),smoothstep(.64,1.27,relight.g)*.45*boil);
        c*=1.-plasma*(.31+.16*grit);
        violet=.26;
        if(t<1736.||t>1786.5)return c;
        if(t<1752.5){
            // Held graphic silhouette, F1737–48. Re-strike one branch at a time.
            z=p+ionWarp13(p,312.+.066*(t-1737.))*1.06;
            float w=.017+.009*bell((t-1744.)/3.);
            L13(-.99,.024,-.49,-.069,w); L13(-.49,-.069,-.253,-.25,w); L13(-.253,-.25,-.043,-.162,w);
            L13(-.043,-.162,-.102,.13,w); L13(-.102,.13,.015,.56,w);
            L13(-.043,-.162,.122,-.045,w); L13(.122,-.045,.363,-.081,w);
            L13(.363,-.081,.49,.308,w); L13(.49,.308,.542,.54,w);
            L13(-.043,-.162,.115,-.55,w*.76); L13(-.043,-.162,-.307,-.52,w*.64);
            L13(.363,-.081,.612,-.34,w*.97); L13(.612,-.34,.817,.51,w*.71);
            L13(.612,-.34,1.,-.114,w*.7); L13(.612,-.34,.697,-.55,w*.54);
            L13(.364,-.08,.733,-.169,w*.82);L13(.733,-.169,.912,-.544,w*.65);
            L13(.49,.308,.645,.57,w*.73);L13(.612,-.34,.412,-.56,w*.76);
            L13(-.49,-.069,-.774,-.202,w*.88); L13(-.774,-.202,-.96,-.041,w*.86);
            L13(-.708,-.54,-.435,-.122,w*.52); L13(-.49,-.069,-.132,.04,w*.73);
            L13(.49,.308,.341,.536,w*.72); L13(.363,-.081,.199,.37,w*.73);
            L13(.199,.37,.322,.57,w*.52); L13(.199,.37,.175,.56,w*.38);
            L13(-.49,-.069,-.782,.54,w); L13(-.49,-.069,-.343,.57,w*.89);
            L13(-.49,-.069,-.708,-.54,w*.8);L13(-.49,-.069,-.221,.332,w*.83);
            L13(-.221,.332,-.51,.557,w*.71);L13(-.221,.332,-.178,.58,w*.55);
            L13(-.253,-.25,-.591,-.372,w*.72);L13(-.591,-.372,-.97,-.263,w*.62);
            L13(-.78,.247,-.49,-.069,w*.63);L13(-.78,.247,-.99,.232,w*.42);
            energy=window(t,1736.,1737.,1750.,1753.);
            ash=smoothstep(1748.,1749.,t);
            c+=(vec3(.66,.56,.58)*smoothstep(.197,.54,abs(p.x))+vec3(.186,.12,.15))*bell((t-1748.)/.91)+vec3(.09,.13,.33)*plasma*(body?.22+rim:.51);
        }else if(t<1765.){
            L13(-1.,.37,-.53,.226,.014); L13(-.53,.226,.473,.19,.015);L13(.473,.19,.99,-.122,.016);
            energy=window(t,1752.,1753.,1756.,1760.);
            ash=smoothstep(1755.,1758.,t);
        }else if(t<1779.5){
            L13(.705,.55,.471,.049,.022); L13(.471,.049,.193,-.56,.021);
            L13(.471,.049,.677,-.018,.006);
            energy=window(t,1766.,1768.,1774.,1780.);
            ash=smoothstep(1773.,1778.,t);
        }else{
            L13(-.58,.57,.02,-.211,.024); L13(.02,-.211,.077,-.58,.028);
            L13(-.63,.192,-.73,-.121,.012); L13(-.73,-.121,-.64,-.217,.011);
            L13(.466,.59,.528,.203,.017); L13(.528,.203,.382,-.034,.012);
            energy=window(t,1779.,1781.,1785.,1787.);
        }
    }else if(shot==1829.&&t<1873.5){
        energy=smoothstep(1836.,1850.,t);
        violet=.43;
        z=mix(p,z,.54);
        for(int j=0;j<2;j++){
            float s=j==0?-1.:1.;
            vec2 hand=loc7(j==0?28:37,vec3(.0,.0,-.05));
            vec2 jet=loc7(j==0?25:34,vec3(.0));
            vec2 foot=vec2(hand.x+s*.088,-.321+.058*s);
            vec2 fork=mix(hand,foot,.62)+vec2(.029*s,.0);
            AX13(hand,fork,.0095); AX13(fork,foot,.013);
            AX13(fork,foot+vec2(s*.092,.042),.0047);
            AX13(fork,foot+vec2(-s*.064,-.046),.0053);
            vec2 h=p-jet;
            float core=h.x-.061*s*h.y+.025*(n(vec3(h*vec2(73.,14.),t*.21))-.5);
            float beam=bell(core/(.012+.04*max(.0,h.y)))*smoothstep(.013,.064,h.y);
            c+=vec3(.99,.71,.27)*beam*(body?.09:.78);
            c+=vec3(.73,.68,.98)*energy*(bell(length(p-hand)/.044)+.75*bell(length((p-foot)*vec2(.62,1.7))/.038));
        }
    }else{
        if(t<1880.5||t>1900.)return c;
        float peak=window(t,1882.9,1884.,1886.1,1888.1);
        float w=.003+.022*peak;
        energy=window(t,1880.5,1882.,1887.,1891.);
        if(t>1894.){w=.015;energy=window(t,1895.,1896.9,1898.,1900.);}
        z=p+ionWarp13(p,434.+t*.046)*.93;
        z.y+=.058;
        L13(-1.,-.286,-.59,-.159,w); L13(-.59,-.159,-.342,.204,w*.95);
        L13(-.342,.204,-.146,.142,w);L13(-.146,.142,.036,-.039,w);
        L13(-.59,-.159,-.252,.006,w*.73);L13(-.252,.006,.036,-.039,w*.82);
        L13(.036,-.039,.178,.244,w); L13(.178,.244,.327,.192,w*.82);
        L13(.327,.192,.68,.559,w*.62); L13(.178,.244,.229,.577,w*.48);
        L13(.036,-.039,.473,.053,w*.76);L13(.473,.053,.713,.241,w*.61);L13(.713,.241,.853,.48,w*.53);
        L13(.713,.241,.936,.247,w*.48); L13(.473,.053,.812,.085,w*.43);L13(.473,.053,.453,.31,w*.39);
        if(t>1894.){L13(-.32,.571,-.22,.126,.005);L13(-.22,.126,-.354,-.48,.016);}
        if(chip||body||(shot==1886.&&raw.a>.125))return c;
        if(shot==1829.)c*=.71-.20*peak;
        c+=vec3(.022,.053,.102)*peak;
    }
    if(energy<.001||d>15.)return c;
    float broken=smoothstep(.583,.71,n(vec3(121.*p,.165*t)));
    float r=d*(1.04+.52*(n(vec3(p*49.,.12*t))-.5));
    vec3 hue=mix(vec3(.075,.293,1.),vec3(.49,.26,1.),violet);
    vec3 light=(1.-smoothstep(.67,1.14,r))*vec3(.956,.99,1.);
    light+=hue*(.67*bell(d/1.91)+.35*bell(d/4.4)+.177*bell(d/9.));
    float amplitude=energy*mix(1.,broken*1.37,ash);
    float spill=bell(d/2.36)*amplitude;
    return c*(1.-.79*sat(spill))+light*amplitude;
}
#undef AX13
#undef L13
