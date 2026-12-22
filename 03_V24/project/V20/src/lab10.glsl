
// Flashback, all measurements in metres. Keep the industrial shell in camera
// space only through ray projection. The actor buffer occludes every layer.
float l10line(float d,float r){return 1.-smoothstep(.75*r,r,abs(d));}
float l10dist(float x,float spacing){return abs(mod(x+.5*spacing,spacing)-.5*spacing);}
float l10rect(vec2 p,vec2 b,float w){
    vec2 q=abs(p)-b;
    return 1.-smoothstep(-w,w,max(q.x,q.y));
}
float l10track(vec2 p, vec2 a, vec2 b) {
    vec2 ab=b-a;
    return length(p-a-ab*sat(dot(p-a,ab)/max(.000001,dot(ab,ab))));
}
vec3 l10back(vec3 d,float y){return eye+d*(y-eye.y)/d.y;}
// A roofline seen from below, in three depth planes. The tilted blocks use
// the same perspective as the foreground. The dark stain spreads after the hit.
vec3 l11wall(vec3 under,vec3 d,vec3 origin,float width,float slope,float seed) {
    float t=(origin.y-eye.y+slope*(eye.x-origin.x))/(d.y-slope*d.x);
    vec3 W=eye+t*d;
    vec2 p=W.xz-origin.xz;
    float a=fb(W*vec3(2.7,1.4,2.8))-.5,grain=rock(W*vec3(11.,7.,8.))-.5;
    float chip=.071*grain+.089*a;
    float edge=width-abs(p.x)+chip;
    float roof=-p.y+chip-.079+.008*grain;
    if(seed==5.)roof+=.255*p.x;
    if(seed<1.5)roof-=.435*smoothstep(width-.55,width-.19,p.x+.33*a);
    if(min(edge,roof)<-.028)return under;
    float room=seed==5.?1.22:.712;
    float story=seed==5.?.636:.839;
    vec2 b=vec2(l10dist(p.x+.52*room,room),l10dist(p.y+.55*story,story));
    float mull=step(.53,abs(p.x)/width);
    float portal=max(b.x-(seed==5.?.512:.156),b.y-(seed==5.?.184:.195))+.055*grain;
    float dark=1.-smoothstep(-.018,.024,portal);
    if(seed==1.) dark*=step(.172,p.x)+step(p.x,-.446);
    float shadow=.27+.52*smoothstep(.0,.41,edge)+.18*smoothstep(.0,.24,roof);
    float floorSide=(seed==2.)?.33:1.;
    vec3 concrete=vec3(.058,.048,.045)*(.84+1.1*a+.83*grain)*shadow*floorSide;
    float run=fb(W*vec3(19.,3.,.73))-.5;
    concrete*=.76+.72*run+.22*smoothstep(.07,.24,b.y);
    concrete+=vec3(.037,.036,.035)*l10line(b.y-.387,.038);
    float vein=abs(p.x-.124*sin(p.y*4.)-.196*p.y-.09*grain-.08*a-.532);
    concrete*=1.-.81*l10line(vein,.023);
    concrete=mix(concrete,vec3(.0023,.0023,.0049)*(.7+grain),dark);
    concrete+=vec3(.046,.044,.043)*l10line(portal-.019,.023)*smoothstep(.16,.3,b.y);
    concrete+=vec3(.085,.095,.104)*(l10line(roof-.016,.038)+.51*l10line(edge-.023,.042));
    if(seed<3.) {
        float spread=1.42*smoothstep(4005.,4018.,source)+.36*smoothstep(4016.,4046.,source);
        float wet=length(vec2(p.x+.073,p.y*.198))-.42*run-.48*a-.22*grain;
        float wash=1.-smoothstep(spread-.25,spread+.21,wet);
        concrete=mix(concrete,vec3(.018,.0036,.006)*(.53+.54*grain+.79*run)+.097*concrete,.94*wash);
    }
    if(seed==5.)concrete*=.594+.89*fb(11.*W);
    return mix(under,concrete,smoothstep(-.011,.01,min(roof,edge)));
}
vec3 l10shell(vec3 d){
    vec3 sky=mix(vec3(.328,.398,.514),vec3(.716,.73,.762),fb(d*vec3(5.2,3.,7.91))+d.z*.169);
    if(shot==4051.) {
        vec3 pl=l10back(d,4.2);
        vec3 near=l11wall(sky,d,vec3(1.052,4.3,2.71),2.22,-.475,5.);
        return near;
    }
    vec3 C=l11wall(sky,d,vec3(-5.65,6.,2.766),2.92,.22,3.);
    C=l11wall(C,d,vec3(4.37,6.31,4.583),2.93,-.316,4.);
    C=l11wall(C,d,vec3(.617,4.84,4.39),1.56,.12,3.);
    C=l11wall(C,d,vec3(-3.239,4.716,5.244),.68,-1.37,2.);
    C=l11wall(C,d,vec3(-1.623,4.16,5.022),1.056,.266,1.);
    vec2 q=l10back(d,4.03).xz;
    if(q.x>1.45 && q.x<2.45){
        float s=q.y-2.883-.512*(q.x-1.514);
        float bar=min(l10dist(s,.193),min(l10dist(q.x,.376),l10dist(q.x-.75*s,.379)));
        C=mix(C,vec3(.009,.009,.014),l10line(bar,.023)*window(s,-.18,-.12,.233,.302));
    }
    float streak=l10track(q,vec2(-.614,4.619),vec2(1.53,2.86));
    float arc=window(source,4001.,4002.,4006.,4013.);
    C+=vec3(.192,.206,.218)*arc*l10line(streak,.039+.072*smoothstep(-.6,1.53,q.x));
    return C;
}
vec3 l10room(vec3 d) {
    vec3 X=l10back(d,4.);
    float rail=min(l10dist(X.x-.145,4.13),l10dist(X.z-.051,2.83));
    float pulse=.482+.092*sin(source*.169);
    float glow=bell(rail*30.)+.266*bell(rail*6.1)+.136*bell(rail*2.03);
    float grit=.428+rock(X*8.26);
    vec3 color=vec3(.014,.0028,.006)*grit;
    color+=vec3(.781,.121,.014)*l10line(rail,.02)*pulse*grit;
    color+=vec3(.424,.013,.003)*glow*pulse;
    color+=vec3(.115,.006,.001)*bell((X.z-.152)*.61)*grit;
    return color;
}
// Dark blue containment plates split at the instant of impact. Only the
// frontmost tapered shell is shaded. Each plate has its own moving silhouette.
void l10panel(inout vec3 col,inout float near,vec3 d,vec3 A,vec3 B,float ra,float rb,float seed){
    vec3 v=B-A,w=A-eye;
    float vd=dot(v,d), wd=dot(w,d);
    vec3 vl=v-d*vd, wl=w-d*wd;
    float k=clamp(-dot(wl,vl)/max(.000001,dot(vl,vl)),0.,1.);
    float h=wd+vd*k;
    vec3 gap=wl+k*vl;
    float loc=abs(k-.54);
    float R=mix(ra,rb,k)*(.787+.237*bell((k-.29)*3.67)+.119*bell((k-.857)*13.));
    float comb=.054*cos(9.*k+seed)+.043*cos(57.*k+seed)*smoothstep(.261,.483,loc);
    R*=1.+comb;
    float rad=dot(gap,gap)/(R*R);
    if(rad>1.)return;
    float thickness=R*sqrt(1.-rad);
    h-=thickness;
    if(h>near)return;
    near=h;
    vec3 N=normalize(-gap-d*thickness);
    vec3 L=normalize(vec3(-.73,-.26,.81));
    float ridge=dot(N,normalize(vec3(.214,.07,.842)));
    float edge=bell((ridge-.554)*37.)*smoothstep(.02,.156,k);
    float bevel=smoothstep(.391,.407,abs(k-.37+.069*ridge));
    float split=bell((k-.79-.083*ridge)*113.);
    N=normalize(mix(N,floor(N*4.2+.5)/4.2,.69));
    float ndl=dot(N,L);
    float lit=smoothstep(.073,.219,ndl);
    vec3 paint=mix(vec3(.004,.003,.024),vec3(.009,.013,.052),lit);
    paint+=vec3(.019,.019,.164)*smoothstep(.691,.91,ndl);
    paint+=vec3(.039,.051,.338)*edge*lit;
    paint*=1.-.66*split-.096*bevel;
    paint+=vec3(.021,.024,.161)*bell((k-.766-.088*ridge)*79.);
    paint*=.84+.293*fb(vec3((w+k*v)*6.9+seed));
    float pen=abs(k-.48+.221*N.x+.106*sin(5.412*N.y+seed)+.039*sin(19.*ridge-seed));
    float fissure=abs(ridge-.24*sin(seed)-.431*k-.117*N.y-.046*cos(18.*k+seed));
    float joint=length(vec2(pen,fissure*.371));
    float width=.092+.093*fract(seed*2.7);
    float vein=1.-smoothstep(width-.009,width+.009,joint);
    vein=max(vein,(1.-smoothstep(.014,.056,fissure))*(1.-smoothstep(.012,.319,pen)));
    paint+=vec3(.041,.766,.046)*(vein+.09*bell(joint*5.7));
    paint+=vec3(.246,.323,.114)*bell((joint-width)*148.)*lit;
    paint+=vec3(.051,.091,.016)*pow(rad,6.)*max(.0,ndl);
    paint*=1.-.854*smoothstep(.955,1.,rad);
    col=paint;
}
vec3 l10break(vec3 col,vec3 d) {
    float age=sat((source-4090.)/37.);
    vec3 X=vec3(-.928,1.36,3.49);
    float t=500.;
    float pop=.048*age;
    l10panel(col,t,d,X+vec3(-.2,.13,.03),X+vec3(.08,-.09,-.75),.602,.254,1.);
    l10panel(col,t,d,X+vec3(.08,-.09,-.71),X+vec3(.69,-.16,-1.134),.302,.24,2.);
    l10panel(col,t,d,X+vec3(.71,-.18,-1.106),X+vec3(1.26+pop,-.076,-1.663),.242,.161,2.41);
    l10panel(col,t,d,X+vec3(1.273+pop,-.09,-1.666),X+vec3(1.837,.091,-1.975-pop),.123,.085,2.54);
    l10panel(col,t,d,X+vec3(.03,-.02,-.775),X+vec3(.014,-.16,-1.44),.278,.142,6.5);
    l10panel(col,t,d,X+vec3(.014,-.16,-1.525-pop),X+vec3(.315,-.29,-2.096-pop),.134,.099,3.145);
    l10panel(col,t,d,X+vec3(-.34,-.2,.03),X+vec3(-.972,-.394,-.53),.31,.212,4.98);
    l10panel(col,t,d,X+vec3(-1.028-pop,-.384,-.55),X+vec3(-.98,-.21,-1.337),.194,.104,4.54);
    l10panel(col,t,d,X+vec3(.399,.15,.117),X+vec3(.779+pop,.38,.129+pop),.217,.104,2.4);
    l10panel(col,t,d,X+vec3(2.281+pop,.04,.419),X+vec3(2.716+pop,.041,.203+pop),.182,.108,5.4);
    l10panel(col,t,d,X+vec3(.377,-.143,-.862),X+vec3(.493,-.116,-.747),.209,.096,2.917);
    l10panel(col,t,d,X+vec3(.932,-.363,-1.379),X+vec3(1.213,-.324,-1.502),.193,.139,1.73);
    l10panel(col,t,d,X+vec3(.055,-.271,-1.65),X+vec3(.103,-.292,-1.862),.118,.147,6.373);
    l10panel(col,t,d,X+vec3(-1.034,-.381,-.659),X+vec3(-.969,-.421,-.994),.191,.141,4.336);
    l10panel(col,t,d,X+vec3(-.966,-.271,-1.133),X+vec3(-.783,-.271,-1.394),.133,.084,1.557);
    l10panel(col,t,d,X+vec3(2.294+pop,.015,.519),X+vec3(2.475+pop,.099,.438),.139,.175,6.73);
    // Branches progress along a finite fan of trajectories in the blast plane.
    vec2 delta=l10back(d,X.y).xz-X.xz;
    vec2 q=vec2(delta.x+.173*delta.y,.0);
    q.y=1.29*(delta.y-.173*delta.x);
    float angle=atan(q.y,q.x);
    float r=length(q);
    float burst=.0;
    for(int j=0;j<19;j++){
        float s=float(j);
        float phi=.767+s*.186+.347*sin(8.25*s);
        vec2 axis=vec2(cos(phi),sin(phi));
        float axial=dot(q,axis);
        float crossline=abs(dot(q,vec2(-axis.y,axis.x))-.046*cos(axial*7.+s));
        float extent=.938+.961*fract(s*.541)+.086*age;
        float width=(.13+.091*fract(s*.769))*sat(1.-axial/extent);
        float edge=min(min(width-crossline,extent-axial),axial+.123)+.055*(fb(vec3(delta*18.324,5.17))-.5);
        burst=max(burst,smoothstep(-.012,.021,edge));
    }
    float energy=bell(r*1.5);
    float star=1.-smoothstep(.412,.541,r+.098*sin(angle*9.)+.059*cos(angle*16.));
    float gn=fb(vec3(delta*5.82,age*1.82));
    vec3 bolt=mix(vec3(.054,1.348,.021),vec3(.511,3.99,.425),sat(energy+.61*(gn-.5)));
    col=mix(col,bolt,max(star,burst));
    col+=vec3(.04,.256,.033)*(energy+bell(r*1.19)*(.39+.74*gn));
    col+=vec3(.058,.454,.037)*bell((delta.y-.176*delta.x)*23.)*bell(delta.x*1.27);
    return col;
}
// Near and far drifting chips travel in world space as the lens pushes in.
vec3 l10dust(vec3 col,vec3 d,bool actor) {
    float age=(source-4090.)*.015;
    bool wide=shot==4090.;
    if(actor&&wide)return col;
    for(int i=0;i<3;i++) {
        float k=float(i);
        float y=(wide?.654:.237)+k*(wide?.964:.621);
        vec2 p=l10back(d,y).xz;
        float t=age*(.2+.097*k);
        p+=vec2(-.381*t,.422*t*t)+vec2(k*.286,k*.68);
        float cell=wide?.457:.311+.047*k;
        p/=cell;
        vec2 ij=floor(p);
        float rnd=noise2d(ij+k);
        float h=noise2d(ij+.731);
        vec2 o=vec2(.24+.53*rnd,.249+.527*h);
        vec2 v=fract(p)-o;
        vec2 dir=normalize(vec2(h-.532,rnd-.477)+.001);
        float u=dot(v,dir);
        float w=abs(dot(v,vec2(-dir.y,dir.x)));
        float s=wide?.006+.011*h:.012+.039*h;
        float core=wide?length(vec2(u*.271,w)):length(vec2(u,.879*w));
        float bright=smoothstep(.078,.184,abs(uv.x-.497));
        if(!wide&&actor)bright*=.17;
        if(!wide&&rnd<.27)bright=0.; if(wide)bright=.799*(.28+.72*smoothstep(.092,.34,uv.y));
        vec3 speck=mix(vec3(.575,1.917,.073),vec3(1.694,1.372,.174),step(.44,rnd));
        float visible=bright*(.63+.37*sin(.91*age+57.*h));
        col+=speck*visible*(1.67*bell(core/s)+.067*bell(length(v)/(s*2.31)));
    }
    return col;
}

vec3 l10profile(vec3 c,vec3 worldP){
    vec3 p=transpose(mat3(joints[0]))*(worldP-joints[0][3].xyz);
    if(p.z<-.114||p.z>.128)return c;
    float x=abs(p.x),z=p.z;
    if(p.y<-.069) {
        float q=x/.031;
        float u=z+.064+.0042*q*q;
        float height=.0041*(.711+.307*smoothstep(4053.,4073.,source));
        float lip=length(vec2(q,u/height));
        vec3 oral=mix(vec3(.009,.004,.012),vec3(.125,.045,.054),smoothstep(.0001,.0037,-u));
        c=mix(c,oral,1.-smoothstep(.894,1.045,lip));
        c+=vec3(.21,.125,.081)*bell((u+.0053)*961.)*bell((q-.51)*3.41);
    }
    // Brief cheek, temple and jaw scrapes drawn in skull coordinates.
    vec2 b=vec2(p.y,z);
    float m=l10track(b,vec2(-.054,-.061),vec2(-.057,-.067));
    m=min(m,l10track(b,vec2(-.051,-.061),vec2(-.052,-.064)));
    m=min(m,l10track(b,vec2(-.052,-.064),vec2(-.047,-.072)));
    m=min(m,l10track(b,vec2(-.066,.045),vec2(-.056,.053)));
    m=min(m,l10track(b,vec2(-.057,.043),vec2(-.054,.05)));
    m=min(m,l10track(b,vec2(-.058,.053),vec2(-.048,.059)));
    m=min(m,l10track(b,vec2(.021,-.014),vec2(.032,-.004)));
    m=min(m,l10track(b,vec2(.029,-.012),vec2(.033,-.006)));
    m=min(m,l10track(b,vec2(.034,-.009),vec2(.039,-.016)));
    c*=1.-.57*bell(m*2930.);
    return c;
}
float l10bead(vec2 p,vec2 o,float r) {
    vec2 d=(p-o)/r;
    d.y*=.615;
    float shiny=bell(length(d-vec2(-.224,.354))*2.76);
    return shiny-.213*bell((length(d)-.926)*6.38);
}
// Ink breakout follows the broken roof for seven frames. Each direction
// opens at its own rate before the pressure wave overtakes the camera.
vec3 l10outburst(vec3 col,vec3 d) {
    float amount=window(source,4003.,4005.,4010.7,4014.);
    if(amount<=.0)return col;
    vec2 q=l10back(d,3.85).xz-vec2(-1.893,4.974);
    float r=length(q);
    float theta=atan(q.y,q.x);
    float spikes=.15*cos(6.*theta+.054*r)+.1*cos(9.*theta+.16*r)+.088*cos(19.*theta-.68*r)+.089*sin(13.*theta-.22*r);
    float drift=fb(vec3(q*vec2(1.84,2.31),5.741))-.5;
    float edge=r*(1.+spikes)+drift*.81-.081*cos(33.*theta+.153*r);
    float outMax=.21+.311*max(0.,source-4003.)+.072*pow(max(.0,source-4003.),2.);
    float outMin=-.127+.65*smoothstep(4007.,4008.,source)+7.43*smoothstep(4008.91,4012.33,source);
    float alpha=window(edge,outMin-.062,outMin+.019,outMax-.044,outMax);
    alpha*=1.-.809*smoothstep(4010.,4012.3,source);
    float smoke=bell((edge-outMax)*1.23)*amount;
    col*=1.-.43*smoke;
    vec3 ink=vec3(.016,.004,.008)*(.83+drift);
    return mix(col,ink,alpha*amount*.967);
}
// Attach the flashback's pen accents to the moving head, not the frame.
vec3 l10ink(vec3 c,vec3 worldP){
    vec3 p=transpose(mat3(joints[0]))*(worldP-joints[0][3].xyz);
    if(p.y>-.043||p.z<-.134||p.z>.122)return c;
    float x=abs(p.x),z=p.z;
    if(z<-.043&&p.y<-.1023&&x<.0257){
        // The oral surface follows the character's actual jaw displacement.
        // Leave a dark margin inside the lip, then roll the incisors around it.
        float X=p.x/.0235;
        float Y=(z+.074)/.0275;
        float a=abs(X);
        float knot=l10dist(X,.273);
        float ridge=smoothstep(.071,.135,knot);
        float enamel=smoothstep(.641,.679,Y+.323*a*a-.052*ridge);
        float lower=1.-smoothstep(-.744,-.703,Y-.201*a*a+.059*ridge);
        float tongue=length(vec2((X-.213)/.93,(Y+.412-.181*X-.049*sin(X*4.61))/.394));
        vec3 oral=vec3(.023,.002,.003)+vec3(.063,.003,.004)*bell(a*2.52)*bell((Y-.271)*4.33);
        vec3 gum=mix(vec3(.217,.017,.023),vec3(.646,.134,.092),sat(-1.85*Y-.152+.17*X));
        gum+=vec3(.61,.258,.122)*bell((Y+.501-.14*X)*26.)*bell((X-.247)*3.37);
        oral=mix(oral,gum,1.-smoothstep(.91,1.04,tongue));
        vec3 enamelColor=vec3(1.241,1.054,.894)*(.91-.34*a-.133*ridge);
        oral=mix(oral,enamelColor,max(enamel,lower));
        return oral*mix(.194,1.,1.-smoothstep(.741,.967,length(vec2(X,Y*.973))));
    }
    float arch=.028-.275*x;
    float brow=bell((z-arch-.006*(1.-smoothstep(.023,.041,x)))*281.)*bell((x-.027)*43.);
    float cheek=bell((x-.046)*57.)*bell((z+.023)*79.);
    float forehead=bell((x-.012)*143.)*bell((z-.039)*51.);
    float eyelid=bell((z+.019-.259*(x-.03))*599.)*bell((x-.034)*56.);
    float line=smoothstep(.167,.783,sin(1640.*p.x+311.*p.z+.42*cos(311.*p.x)));
    float browline=bell((z-.044+.535*x)*121.)*bell((x-.017)*72.);
    float wedge=bell((x-.018)*139.)*bell((z-.018)*102.);
    float stress=.49*brow+.67*eyelid+.27*line*browline+.49*wedge+(.32*cheek+.57*forehead+.31*brow)*line;
    c*=1.-sat(stress)*smoothstep(.047,.066,-p.y);
    float u=smoothstep(4128.,4185.,source);
    float gloss=l10bead(p.xz,vec2(.046,-.039-.008*u),.00231);
    gloss+=l10bead(p.xz,vec2(-.052,-.029-.003*u),.00156);
    gloss+=l10bead(p.xz,vec2(.013,.063-.004*u),.00181);
    gloss+=l10bead(p.xz,vec2(.021,.061-.002*u),.00096);
    gloss+=l10bead(p.xz,vec2(.034,-.026-.006*u),.00132);
    gloss+=l10bead(p.xz,vec2(-.039,-.058-.004*u),.0014);
    gloss+=l10bead(p.xz,vec2(-.041,.042-.002*u),.00193);
    c+=vec3(1.046,.877,.687)*max(.0,gloss)+c*min(.0,gloss)*2.38;
    return c;
}
vec3 lab10(vec3 c,vec3 d,float dist) {
    vec4 base=texture(colors,uv);
    vec4 attr=texture(normalBuffer,uv);
    bool actor=base.a>.35;
    vec3 N=attr.xyz*2.-1.;
    float rim=pow(1.-sat(dot(N,-d)),2.6);
    if(shot==3999.||shot==4051.){
        if(!actor){
            c=l10shell(d);
            if(shot==3999.)c=l10outburst(c,d);
        }
        else {
            c=mix(c,base.rgb,.84);
            float sun10=dot(N,normalize(vec3(-.71,.333,.597)));
            c*=vec3(1.071,.937,.894)*(.864+.31*smoothstep(-.12,.001,sun10));
            c+=vec3(.271,.384,.518)*rim*sat(sun10+.29);
            if(shot==4051.&&base.a<.72)c=l10profile(c,eye+dist*d);
        }
        if(shot==3999.){
            float u=smoothstep(4001.,4050.,source);
            vec2 v=uv-vec2(.165,.263);
            vec2 q=vec2(1.778*v.x,v.y);
            float dust=fb(vec3(v*5.773,tm*1.18)+.83*n(vec3(13.*v,tm*.26)));
            float motes=smoothstep(.515,.711,dust+.11*bell(length(q)*6.1));
            float amount=bell(length(q)*2.74)*(.28+.66*motes)*(.537-.22*u);
            if(actor)amount*=.21;
            c=mix(c,vec3(.293,.297,.317),amount*.141);
            c+=vec3(4.07,4.33,4.64)*(1.-smoothstep(4000.,4002.,source));
        }
    }else{
        if(!actor){
            c=l10room(d);
            if(shot==4090.)c=l10break(c,d);
        }else if(shot==4090.){
            c=base.rgb*vec3(1.21,1.162,1.17);
            float lit=smoothstep(-.015,.05,dot(N,normalize(vec3(-.617,.612,.453))));
            c+=vec3(.221,.917,.091)*rim*lit+vec3(.913,.117,.021)*rim*(1.-lit);
        }else{
            c=base.rgb*vec3(1.216,.834,.703);
            float shade=smoothstep(.043,.163,dot(N,normalize(vec3(.256,-.611,.746))));
            c*=.372+.647*shade;
            float warmGlow=rim*sat(dot(N,normalize(vec3(-.919,-.109,.441)))+.163);
            c+=vec3(.851,.231,.067)*rim+vec3(.671,.492,.039)*warmGlow;
            if(base.a<.72)c=l10ink(c,eye+dist*d);
        }
        c=l10dust(c,d,actor);
    }
    return c;
}
