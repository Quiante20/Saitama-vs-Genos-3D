// Skidding step. The heel and toe cast a connected shadow, driven from
// sole positions; the two counter-rotating eddies follow the boot's wake.
float sole14(vec2 p,vec2 a,vec2 b){
    vec2 v=b-a;
    return length(p-a-v*sat(dot(p-a,v)/max(dot(v,v),.0001)));
}
vec3 sand14(vec2 g,vec2 p){
    vec3 v=vec3(g*vec2(3.38,5.51),25.2);
    float roll=fb(v*.717);
    vec4 a=ns(v);
    v.xy+=.47*(a.xy-.5);
    float rubble=fb(3.71*v+.44*ns(v*7.36).xyz);
    float crack=rock(v*vec3(11.,17.,1.)+a.yzx);
    float k=.42*roll+.31*a.x+.19*rubble+.08*crack;
    vec3 ground=mix(vec3(.316,.244,.151),vec3(.963,.888,.731),smoothstep(.231,.702,k));
    float brush=fb(v*vec3(3.,12.,1.)+vec3(.1,a.x,.0));
    float line=smoothstep(.445,.492,brush+.334*(roll-.48)+.168*(crack-.55));
    float cleft=smoothstep(.481,.562,crack+.31*(brush-.5));
    float chalk=(.67*line+.33*cleft-.5);
    vec4 striae=ns(v*vec3(7.,12.,1.));
    float chip=fb(v*vec3(3.1,5.,1.)+.231*a.xyz+.207*striae.xyz);
    float slate=smoothstep(.503,.532,chip+.32*(rubble-.46));
    float edge=smoothstep(.421,.451,chip-.069*(striae.z-.64));
    ground+=(slate*.24+edge*.1-.176)*smoothstep(.17,.66,.89-roll-.33*p.y);
    float pat=sat(2.1*(.58-k));
    ground+=chalk*(.184+pat*.25);
    ground*=1.-.499*smoothstep(.115,.359,.51-rubble+.17*(line-.5))*smoothstep(.15,.79,pat);
    ground=mix(ground,vec3(.861,.817,.724),.186*bell((p.x-.02)/.313)+.114*smoothstep(.02,.43,p.y));
    vec2 f0=loc7(33,vec3(0.,-.039,-.104));
    vec2 f1=loc7(42,vec3(0.,-.038,-.104));
    vec2 toe0=loc7(33,vec3(0.,-.165,-.095));
    vec2 toe1=loc7(42,vec3(0.,-.165,-.095));
    vec2 q=p-f0;
    vec2 d=f1-f0;
    float along=sat(dot(q,d)/dot(d,d));
    float h=dot(q,normalize(vec2(-d.y,d.x)))+.047*sin(along*3.14);
    float shade=1.-smoothstep(.064,.082+.068*along,abs(h)+.034*(rubble-.5));
    shade*=1.-smoothstep(.032,.077,abs(dot(q-along*d,normalize(d))));
    float f=min(sole14(p,f0,toe0),sole14(p,f1,toe1));
    float contact=(1.-smoothstep(.05,.105,f))*.69+.21*bell(f/.135);
    float darkness=max(min(.986,1.33*contact),.74*shade);
    return mix(ground,ground*vec3(.193,.169,.163)+vec3(.033,.02,.022),darkness);
}
// A lobed turbulent plume. The center line is a bent swept segment,
// evaluated in the moving frame of the eddy and perturbed by two scales.
float curl14(vec2 q,vec2 a,vec2 b,float wa,float wb,float seed,float t,float turbulence){
    vec2 v=b-a;
    float u=sat(dot(q-a,v)/max(.0001,dot(v,v)));
    float w=mix(wa,wb,u);
    vec2 d=(q-a-u*v)/max(w,.001);
    vec3 texel=vec3(q*14.4+vec2(-.256*t,-.147*t),seed+t*.089);
    float k=length(d)+turbulence*(.443*(fb(texel*2.24)-.5)+1.11*(n(texel*.736)-.5)+.59*(n(texel*1.349)-.5));
    return .38*(1.-smoothstep(.08,1.43,k))+.62*(1.-smoothstep(.79,1.058,k));
}
vec3 step14(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=72.)return c;
    float t=source-76.;
    vec4 m=texture(colors,uv);
    bool man=m.a>.36;
    if(man){
        vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
        float light=sat(dot(N,basis*normalize(vec3(-.87,.48,.228))));
        float line=1.-smoothstep(.068,.39,abs(dot(N,rd)));
        vec3 shade=mix(vec3(.043,.043,.059),vec3(.159,.151,.166),smoothstep(.33,.397,light));
        c=mix(c,shade+.041*light,.948);
        c*=1.-.5*line;
    }else{
        vec2 g=eye.xy+(rd.xy*(.015-eye.z))/min(-.018,rd.z);
        c=sand14(g,p);
    }
    if(t<=.01)return c;
    float kick=smoothstep(.0,3.21,t);
    float a=smoothstep(.0,13.4,t),u=smoothstep(9.,31.,t);
    vec2 q=p;
    vec2 origin=loc7(33,vec3(0.,-.092,-.094));
    float r=smoothstep(.0,2.1,t);
    vec3 n1=vec3(p*9.7+vec2(-.112*t,-.363*t),17.1+.171*t);
    vec4 seed=ns(n1);
    vec2 wav=.103*(seed.xy-.5)+.047*(ns(2.16*n1).xz-.5)+.022*(ns(4.11*n1).yz-.5);
    vec2 w=p-.098*vec2(u,.24*u)+wav;
    // The dense leeward side catches a cooler shadow under his stance.
    vec2 from=vec2(-.255,-.214);
    vec2 to=vec2(-.312+.539*a,-.234+.539*a+.046*u);
    float shaft=curl14(w,from,to,.074+.095*a,.119+.011*a,13.4,t,.761);
    float curl=curl14(w,vec2(-.276+.17*a,-.193+.23*a),vec2(-.29+.451*a,-.181+.12*a),.043+.088*a,.081+.071*a,7.1,t,.93);
    float horn=curl14(w,vec2(-.262+.38*a,-.21+.133*a),vec2(-.12+.423*a,-.179+.072*a+.131*u),.037+.123*a,.017+.054*a,7.81,t,1.13);
    float head=curl14(w,vec2(-.15+.311*a,-.17+.382*a),vec2(-.12+.341*a,-.163+.459*a),.041+.121*a,.029+.062*a,2.81,t,1.22);
    float dark=sat(.945*shaft+.896*curl+1.16*horn+.845*head);
    float diff=fb(n1*1.04);
    float broad=curl14(w,from,to,.161,.287,31.84,t,.64);
    vec3 soil=mix(vec3(.247,.206,.156),vec3(.529,.491,.409),smoothstep(.241,.837,diff));
    if(!man)c=mix(c,soil,sat(.826*dark+.37*broad)*r);
    // The bright front breaks toward the lens, then splits around the far shin.
    vec2 x=p+.968*wav;
    vec2 lead=vec2(-.237+.794*a+.121*u,-.337+.082*a);
    vec2 tip=vec2(-.031+.547*a+.171*u,-.17+.43*a+.244*u);
    float low=curl14(x,origin+vec2(.015,-.028),lead,.057+.037*a,.102+.069*a,13.15,t,.92);
    float top=curl14(x,lead,tip,.239,.12+.018*u,2.11,t,1.08);
    float loft=curl14(x,vec2(-.222+.231*a,-.369),vec2(-.201+.286*a+.143*u,-.173+.091*a+.128*u),.063+.121*a,.057+.057*a,7.61,t,.871);
    float flick=curl14(x,lead,vec2(-.091+1.03*a,-.292+.446*a+.396*u),.084+.061*a,.053+.045*u,6.3,t,.737);
    float start=smoothstep(2.1,10.,t);
    float fog=sat(.514*low+.47*max(top*start,loft)+.754*flick*start);
    float roll=fb(vec3(x*11.+vec2(-.191*t,-.37*t),3.1+.074*t));
    float l=sat(.666+1.147*(roll-.51)+.806*(p.y+.11)-.218*p.x+.208*low-.378*u+.31*min(0.,p.y+.26));
    vec3 powder=mix(vec3(.475,.407,.318),vec3(.892,.849,.763),l);
    float mist=sat(.057+.137*u)*smoothstep(-.246,.304,p.x+.208*roll)*smoothstep(4.,13.,t);
    float wrap=curl14(x,vec2(.389,-.024),vec2(.623+.19*u,.264+.183*u),.041,.057+.121*u,15.4,t,1.352);
    float opacity=sat(.863*fog+.283*low+.273*loft+.396*top*start+mist+.57*wrap*start);
    vec2 nearToe=loc7(33,vec3(.0,-.152,-.091));
    vec2 farToe=loc7(42,vec3(.0,-.152,-.091));
    float swale=1.-smoothstep(.024,.175,length((x-farToe-vec2(-.142,.309))*vec2(1.4,.942)));
    opacity*=1.-.91*swale*start;
    float anchor=1.-smoothstep(.071,.215,length(p-nearToe));
    if (!man)opacity*=1.-.865*anchor;
    if(man){
        opacity*=smoothstep(-.053,.447,p.x)+.134*bell((p.y+.418)/.066);
    }
    float base=1.-smoothstep(.026,.134,abs(p.y+.444-.141*p.x+.055*wav.y));
    if(!man)c*=1.-.506*kick*base*smoothstep(-.49,-.133,p.x);
    c=mix(c,powder,sat(opacity*kick));
    if (!man)c*=1.-.376*anchor*kick;
    return c;
}
