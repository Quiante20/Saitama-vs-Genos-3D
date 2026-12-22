// The palms converge in world space. Effects follow the projected point of contact.
vec3 ochre14(vec2 g,vec2 p){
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
    
    return ground;
}
float shard14(vec2 v,float t,float seed){
    float d=length(v);
    float a=atan(v.y,v.x)*2.0113+seed;
    float x=fract(a)-.5, k=floor(a);
    float L=.106+.381*fract(sin(47.92*k+31.*seed)*473.13);
    float r=d/L;
    x+=.058*sin(19.*r+k)+.176*sin(3.*r+k);
    float blade=abs(x+.134*r)-.421*(1.-r);
    float mask=1.-smoothstep(-.03,.02,blade);
    return mask*(1.-smoothstep(.43,.86,r-.28*t))*smoothstep(.16,.24,r+.09-t*.21);
}
vec3 mech14(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot!=2862.&&shot!=2889.)return c;
    float t=source;
    float glow=smoothstep(2941.1,2964.5,t);
    float hot=smoothstep(2955.,2964.65,t);
    float bump=bell((t-2870.2)/1.18);
    float k=bell((t-2889.52)/1.35)+.77*bell((t-2906.62)/1.79);
    vec4 m=texture(colors,uv);
    vec2 a=(loc7(44,vec3(0.,-.129,.051))+loc7(59,vec3(0.,-.129,.051)))*.5;
    vec2 q=p-a;
    float d=length(q);
    vec3 warm14=vec3(1.,.518,.094);
    float flicker=.852+.108*sin(1.083*t)+.037*sin(2.834*t);
    if(m.a<.391){
        vec2 g=eye.xy+(rd.xy*(.015-eye.z))/min(-.018,rd.z);
        c=ochre14(g*.374,p);
        float shade=bell(length((p-vec2(.144,-.466))*vec2(2.5,5.4)));
        c*=.891-.438*shade;
        c+=.312*glow*warm14*bell((p.y+.394)/.41);
    }else{
        vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
        float rim=1.-sat(abs(dot(N,rd)));
        if(abs(m.a-.846)<.028){
            float core=smoothstep(.342,1.56,m.r);
            float dark=1.-smoothstep(.014,.14,m.g);
            vec3 metal=grade(max(m.rgb*vec3(1.48,1.49,1.38)-.002,.0));
            metal=mix(metal,metal*vec3(.47,.433,.384),dark);
            metal+=core*(.73+.37*k+.76*glow)*vec3(.83,.424,.074);
            c=mix(c,metal,.853);
            c+=(.058+.116*k+.194*glow)*pow(rim,5.)*vec3(1.,.786,.45);
            float cut=1.-smoothstep(.008,.036,abs(m.r-.038));
            c+=warm14*(.119+.321*k+.534*glow)*max(.0,.11-cut*dark*.084)*(.53+rim);
            c+=warm14*(.089+.398*glow)*pow(sat(N.z*.7+.73*N.y),9.);
        }else{
            c=mix(c,grade(m.rgb),.639);
            if(m.a>.93&&c.g<.585)c+=vec3(.467,.228,.012)*smoothstep(.341,.651,c.r)*smoothstep(.064,.291,c.r-c.b);
            c+=warm14*(.039+.26*glow+.136*bump)*(.16+pow(rim,2.));
        }
        c+=warm14*(.087*glow+.11*k)*bell(d/.53);
        float bloom=0.;
        for(int i=0;i<10;i++){
            float j=6.2831853*.1*float(i);
            vec2 z=vec2(cos(j),sin(j))*(.005+.024*fract(.361*float(i)));
            vec4 f=texture(colors,uv+z*vec2(.5625,1.));
            bloom+=smoothstep(.74,2.7,f.r)*.098;
        }
        c+=bloom*warm14*(.641+.594*k+glow);
    }
    if(t>2868.5&&t<2876.){
        float age=t-2869.15;
        vec2 v=q/(.71+.181*max(0.,age));
        float spark=shard14(v,age,.9)+shard14(v*.796,age,11.27)*.706;
        spark*=smoothstep(-.177,.172,q.y+.088*abs(q.x));
        c+=warm14*bump*(.052+.49*bell(length(q)*3.01));
        c=mix(c,vec3(1.52,.85,.158)+.37*bell(d/.19),sat(spark*window(t,2869.,2870.,2871.,2875.)));
    }
    if(t>2879.&&t<2907.){
        for(int i=0;i<2;i++){
            float age=t-2880.1-1.57*float(i);
            float u=sat(age/9.);
            vec2 center=loc7(30+9*i,vec3(.0,.03,.04));
            vec2 v=p-center-vec2((float(i)*2.-1.)*.312,.232)*u;
            float vap=fb(vec3(v*vec2(12.,15.),.081*age));
            float g=length(v*vec2(1.2,1.))+.183*(vap-.48)+.049*(fb(vec3(v*29.,.11*age))-.51);
            float puff=1.-smoothstep(.039+.081*u,.089+.144*u,g);
            c=mix(c,vec3(.969,.936,.847),puff*.732*window(age,0.,2.5,6.,13.)*(abs(m.a-.846)<.027?.21:1.));
        }
    }
    c+=vec3(.462,.238,.039)*(k*.222+glow*.29)*bell(d/.49)*flicker;
    vec2 z=q-vec2(.036,-.058);
    float spread=length(z);
    float shine=bell(spread/(.203+.257*hot));
    float plate=1.-smoothstep(.006,.041,abs(m.a-.846));
    float diffuse=plate*(1.-smoothstep(.001,.136,m.r));
    c=mix(c,vec3(.921,.836,.758)+c*.37,diffuse*smoothstep(2949.,2960.,t)*sat(.78+.47*q.x-.496*q.y));
    c+=vec3(1.26,.861,.376)*shine*(glow*.143+.747*hot)*(.862+flicker*.161)*(.86-.275*diffuse);
    if(t>2958.){
        float rays=shard14(z*.511,1.7,.421)+shard14(z*.711,1.6,71.312);
        c+=vec3(1.4,.969,.491)*smoothstep(2958.,2964.,t)*(.073+.383*rays)*shine;
    }
    return c;
}
