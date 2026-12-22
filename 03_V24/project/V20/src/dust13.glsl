// Pressure wake from the held punch. Work after tonemapping so the
// ash shadows and sun-facing shelves use the same two values in every cut.
float mote13(float seed){
    return fract(14.762*fract(.7316*seed+1.931)*fract(.461872*seed-.219));
}

// Optical depth is the soft union of intersecting ellipsoid profiles.
// The height field is shaded along its gradient to separate the billows.
float rimDust13(float a,float b,float s){
    float x=max(.0,s-abs(a-b));
    return max(a,b)+.25*x*x/s;
}
vec4 fall13(vec2 p,vec2 org,vec2 axis,float len,float r0,float r1,float sec,float seed,float roll){
    vec2 perp=vec2(-axis.y,axis.x);
    vec2 q=vec2(dot(p-org,axis),dot(p-org,perp));
    float phase=sec*.612+seed;
    vec3 turbulence=vec3(8.2*q.x-1.67*sec,8.71*q.y+.756*sec,seed+.438*sec);
    vec3 flow=ns(turbulence).xyz-.5;
    float low=n(turbulence*.63+flow*.547);
    float hi=n(1.99*turbulence+1.23*flow);
    float rad=mix(r0,r1,sat(q.x/len));
    q.y+=rad*(.182*(low-.5)+.037*(hi-.5)+.091*flow.z);
    q.x+=rad*(.122*flow.y+.074*(low-.5));
    float h=-1.,z=-1.;
    for(int j=0;j<10;j++){
        float n0=float(j);
        float k=n0+31.93*seed;
        float s0=mote13(k),s1=mote13(k+.98),s2=mote13(k+3.62);
        float f=n0*.11111;
        float reach=len*f;
        float radius=mix(r0,r1,f)*(.792+.341*s0);
        float turn=phase+6.283*s2;
        vec2 base=vec2(reach,radius*(.152*sin(turn)+.24*(s1-.51)));
        vec2 d=(q-base)/radius;
        float v=1.-dot(d,d);
        h=rimDust13(h,radius*v,.015);
        z=rimDust13(z,v,.113);
        for(int l=0;l<3;l++){
            float ix=float(l);
            float spin=turn+2.094*ix;
            float size=.382+.189*fract(s2*13.53+ix*.364);
            vec2 offset=vec2(.447*cos(spin),(.582+.13*s1)*sin(spin));
            vec2 u=(d-offset)/size;
            float a=1.-dot(u,u);
            float face=cos(spin+1.571)*roll;
            h=rimDust13(h,radius*(a*size+.619+.163*face),.0087);
            z=rimDust13(z,a,.085);
        }
    }
    float relief=rad*(.095*(n(turbulence)-.54)+.062*flow.x);
    h+=relief;
    // Evaluate gradients outside branches, since groups of 2 x 2 fragments
    // can span an otherwise well-defined silhouette.
    vec2 slope=vec2(dFdx(h),dFdy(h))*size.y;
    vec3 N=normalize(vec3(-slope,1.1));
    float d=dot(N,normalize(vec3(-.26,.775,.42)));
    float l=.352+.38*d+.663*(low-.5)+.139*(hi-.5)+.248*h/rad+.24*q.y/rad;
    vec3 shadow=vec3(.588,.557,.537);
    vec3 sand=vec3(.752,.73,.691);
    vec3 sunlit=vec3(.837,.815,.765);
    vec3 color=mix(shadow,sand,smoothstep(.316,.535,l));
    color=mix(color,sunlit,smoothstep(.789,.929,l));
    color+=.029*(hi-.5)+.044*(low-.5);
    color*=1.-.166*(1.-smoothstep(-.31,.377,z))*smoothstep(-.1,.41,-q.y/rad);
    color+=.056*bell((z-.051)/.075)*smoothstep(.072,.46,q.y/rad)-.097*bell((z-.013)/.051);
    return vec4(color,smoothstep(-.038,.037,z));
}


// Dry pressure fractures in the exposed bed. Each slab has its own
// fractured edge, a sunward bevel and a sunken seam on the shaded side.
float shale13(vec2 uv0){
    vec2 x=floor(uv0),u=fract(uv0);
    float a=3.,b=4.,seed=0.;
    vec2 toEdge=vec2(0.);
    for(int i=0;i<9;i++){
        vec2 v=vec2(i%3,i/3)-1.;
        vec3 hash=ns(vec3((x+v)*2.+.5,11.5)).xyz;
        vec2 d=v-u+.049+.902*hash.xy;
        float dist2=dot(d,d);
        if(dist2<a){
            b=a;
            a=dist2;
            seed=hash.z;
            toEdge=d;
        }else b=min(dist2,b);
    }
    float bevel=1.-smoothstep(.057,.263,b-a);
    float shadow=1.-smoothstep(.016,.131,b-a);
    return (seed-.47)*.17+bevel*.237*dot(vec2(-.685,-1.72),toEdge)-shadow*(.054+.062*seed);
}
vec3 overhead13(vec3 c,vec2 p){
    float t=source-4950.;
    float sec=t/30.;
    float opening=smoothstep(0.,27.,t);
    float sweep=smoothstep(34.,138.,t);
    float first=smoothstep(.9,7.1,t);
    vec2 q=p*vec2(1.,.953)-vec2(.05,-.06);
    vec3 sandPos=vec3((p-vec2(.32,.21))*(1.+.182*opening+.032*sweep),14.36);
    vec3 g=ns(sandPos*8.).rgb-.5;
    float j=rock(sandPos*4.+.434*g);
    float b=fb(sandPos*vec3(31.,42.,4.)+g);
    float fine=fb(sandPos*vec3(171.,297.,5.)+g*3.82);
    float crags=n(sandPos*vec3(26.,48.,1.)+1.117*b);
    float v=1.09*(j-.5)+.564*(b-.5)+.206*(fine-.5)+.134*(crags-.5)+.794;
    vec3 plateau=mix(vec3(.345,.305,.207),vec3(.88,.841,.709),smoothstep(.443,1.016,v));
    plateau+=.129*smoothstep(.635,.774,b+(.465-fine)*.226);
    plateau+=.082*smoothstep(.454,.821,crags)-.088*smoothstep(.566,.828,fine);
    vec2 bed=sandPos.xy*vec2(39.,61.)+vec2(.24*crags+.39*fine,.419*b+.334*fine);
    plateau+=shale13(bed)*smoothstep(.292,.683,b+.81*(j-.5)+.281*(crags-.5))*1.44;
    plateau-=.104*smoothstep(.619,.84,crags);
    float stone=smoothstep(.29,.35,p.x+.259*(j-.47)+.084*(b-.5))*smoothstep(.17,.477,p.y+.288*(b-.5));
    plateau=mix(plateau,vec3(.132,.158,.111)*(.33+1.96*j),stone);
    vec3 ground=mix(c*vec3(1.,.954,.86),plateau,.748)+vec3(.093,.081,.048);
    ground=mix(ground,plateau,1.-smoothstep(-.83,-.733,p.x));
    float shade=smoothstep(-.231,.124,.82*p.x+.57*p.y-.159+.091*(b-.5));
    ground*=1.-shade*.266;
    // Expanding dust ring vents high on the lee side, leaving a horseshoe.
    vec2 center=vec2(-.198-.047*sweep,-.161-.058*sweep);
    vec2 r0=p-center;
    vec2 r=vec2(r0.x+.033*r0.y,(r0.y-.187*r0.x)*1.435);
    float radius=.222+.171*smoothstep(12.,48.,t)+.203*smoothstep(45.,151.,t);
    
    vec3 shell=vec3(r*41.,5.1+.255*sec);
    float lumps=n(shell*.594+.227*ns(1.427*shell).xyz);
    float grit=n(shell*1.733+1.238*lumps);
    float d=length(r)-radius+.059*(lumps-.5)+.025*(grit-.483);
    float width=.044+.018*smoothstep(.072,.56,-r.y)+.026*(lumps-.5);
    float clip13=smoothstep(5.,47.,t)*(1.-smoothstep(139.,219.,t))*(1.-smoothstep(.153,.305,dot(r,vec2(.772,.638))+.132*(lumps-.5)));
    float w=clip13*smoothstep(-.027,.344,lumps+.42*grit-.167)*(1.-smoothstep(width-.007,width+.003,abs(d)));
    vec3 roll=mix(vec3(.61,.551,.495),vec3(.843,.826,.762),smoothstep(.031,.286,lumps-.319+.41*(grit-.5)-.366*sign(r.y)*d/.047));
    ground*=1.-.221*bell((d-.027)/.061)*clip13;
    ground=mix(ground,roll,.926*w);

    // Three distinct banks in depth; dust is rolling away on both sides.
    vec4 pile=fall13(p,vec2(.531,.434),vec2(.86,.51),.431,.35,.406,sec,4.715,-1.);
    vec4 high=fall13(p,vec2(.142-.032*sweep,.381+.086*sweep),vec2(-.797,.604),.728,.19,.249,sec,1.292,1.);
    vec4 nearB=fall13(p,vec2(.34+.051*sweep,.024+.053*sweep),vec2(.869,-.495),.906,.102,.264,sec,3.984,-1.);
    vec4 nearA=fall13(p,vec2(.518+.042*sweep,.137+.084*sweep),vec2(.941,-.339),.734,.106,.209,sec,3.511,-1.);
    ground=mix(ground,pile.rgb,pile.a);
    ground=mix(ground,high.rgb,high.a);
    ground=mix(ground,nearA.rgb*.972,nearA.a);

    vec2 tip=vec2(-.528,-.329)+vec2(.246,.191)*smoothstep(3.,117.,t)+vec2(.099,.061)*sweep;
    vec2 axis=normalize(vec2(1.,.681));
    vec2 dxy=vec2(dot(p-tip,axis),dot(p-tip,vec2(-axis.y,axis.x)));
    float cord=sat(dxy.x/.907);
    float dis=abs(dxy.y+.021*(b-.5)+.019*(fine-.5))-.061*cord-.126*cord*cord;
    float wedge=window(dxy.x,-.028,.043,.777,.948)*(1.-smoothstep(-.006,.009,dis));
    vec3 shaft=mix(vec3(.817,.791,.746),vec3(.94,.917,.844),smoothstep(-.022,.062,dxy.y+.114*(b-.536)));
    float rip=smoothstep(.276,.524,grit-.29*(b-.5));
    vec4 plume=fall13(p,tip+axis*.245,axis,.762,.057,.163,sec,6.35,-1.);
    float thin=smoothstep(23.,105.,t);
    ground=mix(ground,shaft,wedge*(1.-.665*thin));
    ground=mix(ground,plume.rgb,plume.a*(1.-.514*thin*(1.-cord))*smoothstep(.117,.318,cord));
    float lance=window(dxy.x,-.041,.068,.556,.898)*bell((dxy.y+.021+.097*cord*cord+.032*(b-.5))/(.002+.03*cord));
    ground=mix(ground,vec3(.891,.864,.818),lance*(.56+.31*rip)*(1.-.743*thin));
    ground=mix(ground,nearB.rgb,nearB.a);
    float soft=fb(vec3(3.9*p-.046*t,4.173+.017*t));
    vec3 veil=vec3(.739,.713,.677)*(.86+.222*soft);
    return mix(veil,ground,first*(.962+.023*grit));
}

// Air rebounds from the glove. Lower strata race ahead, a crest briefly
// curls back over the raised arm, then splits into separate shear ribbons.
vec3 sweep13(vec3 c,vec2 p){
    float t=source-4921.;
    if(t<-.5)return c;
    float crest=window(t,12.4,15.8,16.4,18.4);
    float e=smoothstep(21.,27.,t);
    float delta=t-15.9;
    vec2 q=p;
    q.y-=.236*q.x;
    vec3 drift=vec3(q*vec2(4.1,14.7)+vec2(-.43,-.031)*t,9.23+.034*t);
    vec3 sw=ns(drift).xyz-.5;
    float f=fb(drift+sw*.58)-.5;
    float g=fb(2.43*drift+3.*sw)-.5;
    float h=rock(6.2*drift+2.04*sw)-.5;
    float grain=.084*g+.143*f+.052*sw.z+.031*h;
    float wr=.078*f+.036*g+.008*h;
    float base=-.619+.537*smoothstep(-.72,3.19,t)-.067*smoothstep(7.1,11.5,t);
    base+=.103*sin(1.21*t-.75*p.x)+.079*cos(2.3*p.x-.511*t)-.213*crest;
    base+=.059*smoothstep(.12,.421,p.x);
    float l0=base-q.y+grain;
    float l1=.076-abs(q.y-base-.119+.062*cos(p.x*4.2+.25*t)+.074*sw.x)+grain*.648;
    l1-=.106*bell((p.x+.043-.717*sin(.709*t))/.38);
    l1-=.312*crest;
    float sheet=max(l0,l1);
    float dr=window(t,-.371,1.88,21.2,25.2);
    // Crest. The outer front advects with the wake but the inside remains
    // attached to the last quarter of the forearm until the pressure breaks.
    vec2 u=p-vec2(.324+.046*delta,.039+.026*delta);
    float upper=.423-.543*u.x*u.x-u.y+wr+.026*sin(22.13*u.x+delta);
    float lower=u.y-.202+.376*u.x*u.x+.036*u.x-.61*grain;
    float cut=u.x+.281*u.y-.021+.047*sin(19.*u.y)+grain*1.66;
    float hook=min(upper,max(cut,lower));
    hook=min(hook,u.x+.617+grain);
    hook=max(hook,-.323-u.y+.146*u.x+wr);
    hook-=.523*(1.-crest);
    float form=max(sheet,hook);
    float back=.018-.30*f-.16*sw.x+.091*cos(q.y*24.+.14*t)-.291*q.y;
    vec3 chalk=mix(vec3(.845,.827,.772),vec3(.668,.629,.605),smoothstep(.074,.402,back));
    chalk+=vec3(.035,.037,.042)*smoothstep(.118,.325,q.y);
    chalk+=g*.036+h*.015;
    chalk+=.037*bell((form-.018)/.013);
    float actor=step(.4,texture(colors,uv).a);
    float gap=bell((p.x+.19)/.64)*smoothstep(.011,.108,p.y)*actor;
    float veil=smoothstep(-.008,.008,sheet)*dr;
    veil*=1.-.975*gap;
    float curl=smoothstep(-.005,.006,hook)*smoothstep(.341,.921,crest);
    c=mix(c,chalk,max(veil,curl)*.965);
    // Angular gravel silvers against the dust as it passes the lens.
    for(int i=0;i<8;i++){
        float k=float(i);
        float age=t-18.37-2.181*mote13(k+179.);
        vec2 center=vec2(-1.17+.236*k,-.413+.298*mote13(k+4.2));
        vec2 d=p-center-vec2(.183,.094)*age;
        d.y-=d.x*(.31+.731*mote13(k+721.1));
        d.x+=(.331+.416*mote13(k+244.))*d.y;
        d/=vec2(.022+.091*mote13(k+152.),.012+.062*mote13(k+94.13));
        float face=max(abs(d.x+.419*d.y),max(abs(d.y-.396*d.x),abs(.402*d.x+1.237*d.y)))-.197*sin(7.*d.x+k);
        float shade=window(age,-1.09,.06,1.38,3.15)*(1.-smoothstep(.85,1.12,face));
        c=mix(c,vec3(.043,.039,.045)+.132*smoothstep(-.61,-.42,d.y-.264*d.x),shade);
    }
    float curtain=smoothstep(-.041,.046,grain*1.41+1.19*e-.296-q.y-.517*p.x);
    vec3 grit=mix(vec3(.445,.43,.436),vec3(.728,.708,.676),smoothstep(.104,.286,f+.1*sw.y+.22*g));
    return mix(c,grit,e*.226+.774*smoothstep(21.,23.72,t)*curtain);
}

// Broken ring moving past the two torsos in the reverse shot.
vec3 low13(vec3 c,vec2 p){
    float t=source-5093.;
    if(t>39.)return c;
    float decay=1.-smoothstep(8.,38.,t);
    vec3 q=vec3(3.52*p.x-.102*t,19.2*p.y,9.513+.017*t);
    float plume=fb(q)-.5;
    float torn=rock(q*2.26+plume)-.5;
    float v=p.y+.242+.071*p.x*p.x-.037*sin(3.9*p.x-.113*t)-.052*plume-.031*torn-.029*sin(.314*t);
    float width=(.041+.019*sin(.214*t)+.058*plume+.044*torn)*(.49+.51*decay);
    float cloud=(1.-smoothstep(width-.007,width+.006,abs(v)))*decay;
    float lip=bell((v-width)/.004)*decay;
    float actor=texture(colors,uv).a;
    vec3 trail=mix(vec3(.782,.772,.738),vec3(.992,.979,.925),smoothstep(-.044,.037,v+.102*plume));
    float floorDust=decay*smoothstep(.21,.412,-p.y+.231*plume+.106*torn);
    if(actor<.4)c=mix(c,trail,.498*floorDust);
    c=mix(c,trail,.071*floorDust);
    float protect=actor>.4 ? .447+.553*smoothstep(.37,.483,abs(p.x)) : 1.;
    return mix(c,trail,(.555*cloud+.194*lip)*protect);
}

// Project the remaining suspended dust and high clouds into the canyon's
// reference lens so they follow the pullback instead of sliding on screen.
vec3 distance13(vec3 c,vec3 rd,float dist){
    vec3 l=rd*basis;
    vec2 a=.5+l.xy*vec2(25.3/36.,-25.3/20.25)/-l.z;
    float t=(source-5775.)/200.;
    bool sky13=texture(depth,uv).r>=.999998;
    if(!sky13 && texture(colors,uv).a>.4)return c;
    if(sky13){
        vec2 q=vec2(a.x,a.y+.795*a.x+.51*(a.x-.57)*(a.x-.57));
        vec3 w=vec3(q*vec2(17.,31.)-vec2(.091,.032)*t,11.53);
        vec3 v=ns(.79*w).xyz-.5;
        float cloud=fb(w+v*.64)+.193*(rock(w*3.18+.78*v)-.5);
        float swell=bell((q.y-.759)/.151)*bell((a.x-.816)/.183)+.87*bell((q.y-.907)/.108)*bell((a.x-.524)/.141);
        float gate=smoothstep(.67,.724,cloud+.373*swell);
        float bright=smoothstep(.528,.575,cloud+.101*bell((q.y-.631)/.051));
        vec3 sun=mix(vec3(.609,.694,.81),vec3(.975,.983,.992),bright);
        c=mix(c,sun,gate*.746*smoothstep(.063,.384,swell)*(1.-smoothstep(.411,.794,c.r)));
    }
    vec3 pos=vec3(a*vec2(12.2,7.)+vec2(-2.031,1.49)*t,16.177+.48*t);
    float mass=fb(pos+.855*(ns(pos*.71).xyz-.5));
    float fines=rock(pos*vec3(2.1,4.9,1.)+mass);
    float veil=smoothstep(.176,.812,.743*mass+.257*fines);
    float column=.693*bell((a.x-.242)/.212)*bell((a.y-.508)/.382);
    column+=.388*bell((a.x-.792)/.193)*bell((a.y-.619)/.317);
    column+=.532*bell((a.y-.808+.092*(mass-.5))/.096);
    float phase=(1.-smoothstep(.0,.887,t))*.71+.29;
    vec3 ochre=mix(vec3(.242,.224,.192),vec3(.617,.568,.476),smoothstep(.293,.835,a.y+.212*(fines-.5)));
    float strength=veil*column*phase*smoothstep(21.,59.,dist);
    c*=1.-.209*phase*bell((a.y-.782)/.092)*smoothstep(.411,.589,a.x);
    return mix(c,ochre,.718*strength);
}

vec3 dust13(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot==4895.)return sweep13(c,p);
    if(shot==4950.)return overhead13(c,p);
    if(shot==5093.)return low13(c,p);
    if(shot==5775.)return distance13(c,rd,dist);
    return c;
}
