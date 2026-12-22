// Shot 67 sees light, dust and a moving subject through Genos's amber optics.
// Four-by-six stencil letters. Telemetry is kept in the display plane, independent
// of scene motion blur; the drawing underneath it is the moving 3D scene.
float visorLine(vec2 q,vec2 size){
    vec2 d=abs(q)-size;
    return 1.-smoothstep(-.00065,.0007,max(d.x,d.y));
}
float visorText(vec2 q,float scale,int offset,int count) {
    const int chars[62]=int[](0xf66666,0x699f99,0xe99ea9,0x788b97,0xf8e88f,0xf66666,0x0,0x88888f,0x699996,0x78861e,0xf66666,0xf66666,0x699f99,0xe99ea9,0x788b97,0xf8e88f,0xf66666,0x0,0x88888f,0x699996,0x788887,0x9acaa9,0x0,0x699996,0x9ddbb9,0xe9e99e,0x722227,0x699996,0x88888f,0x699996,0x788b97,0x722227,0x788887,0x699f99,0x88888f,0x0,0xe99ea9,0xf8e88f,0x699f99,0x788887,0xf66666,0x722227,0x699996,0x9ddbb9,0xe99e88,0xf8e88f,0xe99ea9,0x788887,0xf8e88f,0xe99e88,0xf66666,0x722227,0x699996,0x9ddbb9,0x699f99,0x9ddbb9,0x699f99,0x88888f,0x996222,0x78861e,0x722227,0x78861e);
    vec2 z=vec2(q.x,-q.y)/scale;
    if(z.x<0.||z.y<0.||z.y>=6.||z.x>=float(count)*5.)return 0.;
    int i=int(z.x)/5;int x=int(z.x)%5;
    if(x==4)return 0.;
    int shift=23-int(z.y)*4-x;
    return float((chars[offset+i]>>shift)&1);
}
float visorBars(vec2 q,float seek){
    vec2 ix=floor(q*vec2(97.,109.));
    float gate=step(.392,noise2d(ix+seek));
    return gate*(1.-smoothstep(.12,.28,abs(fract(q.y*109.)-.5)));
}
vec3 run10Hud(vec3 rgb,vec2 p,vec3 rd,float dist,bool body){
    float t=source;
    float k=smoothstep(2666.,2681.,t);
    float found=smoothstep(2682.,2684.,t);
    float info=smoothstep(2654.,2659.,t);
    float sweep=smoothstep(2659.,2686.,t);
    float shade=dot(rgb,vec3(.28,.59,.13));
    
    vec3 w=eye+rd*min(dist,70.);
    float sand=fb(.39*w+vec3(.031*t,-.7,.016*t));
    float mist=rock(.77*w+vec3(.004*t,1.,.016*t));
    float bright=smoothstep(.27,.721,.664*sand+.336*mist);
    float signal=.136+.233*shade+.489*bright;
    signal*=1.1-.655*dot(p,p);
    vec3 gold=vec3(1.,.798,.256);
    vec3 pale=vec3(1.,.921,.64);
    vec3 shadow=vec3(.139,.077,.027);
    vec3 tone=mix(shadow,vec3(1.153,.958,.531),signal);
    if(body){
        vec3 framed=mix(vec3(.062,.028,.017),pale,shade*.91);
        framed+=vec3(.344,.151,.03)*max(rgb.r-rgb.b,.0);
        float strong=smoothstep(2616.,2628.,t);
        float cloth=smoothstep(.66,.94,min(rgb.r,min(rgb.g,rgb.b)));
        framed=mix(framed*.731,vec3(1.062,.936,.607),cloth);
        framed=mix(framed,vec3(.122,.047,.014),smoothstep(.093,.217,rgb.r-rgb.b)*.556);
        tone=mix(tone,framed,.881+.119*strong);
    }
    // Peripheral scan flare, strongly linked to the changing light in the sand.
    tone+=gold*.055*bell((p.y-.439*sin(t*.091))/.043);
    float r=length(p),a=atan(p.y,p.x);
    vec2 h=abs(p);
    float ring=bell((r-.247)/.008)*(.684+.316*sweep);
    float engraved=bell((r-.274)/.0012)+.813*bell((r-.262)/.0015);
    float mk=bell((r-.302)/.0019)*step(.345,fract(32.*a/6.283185));
    float scan=pow(.5+.5*cos(a+.138*t),21.);
    tone+=gold*(.351*ring+.074*bell((r-.247)/.025)+.27*mk+.258*engraved);
    tone+=pale*(.427+.5*scan)*bell((r-.255)/.00146);
    float radial=bell(p.y/.0011)*window(h.x,.076,.08,.198,.208);
    radial+=bell(p.x/.0013)*(window(p.y,-.195,-.191,-.085,-.08)+.418*window(p.y,.079,.084,.118,.123));
    float inner=bell((r-.078)/.00135);
    float box=visorLine(h-vec2(.144,.112),vec2(.063,.0015))+visorLine(h-vec2(.204,.077),vec2(.0013,.036));
    tone+=pale*(.287*radial+.461*k*(.62*inner+box));
    vec2 target=loc7(2,vec3(0.,0.,0.));
    float lock=length(p-target);
    float hit=smoothstep(2682.,2684.,t);
    tone+=gold*hit*(.214*bell((lock-.136)/.0015)+.118*bell((lock-.139)/.021));
    tone+=pale*hit*.28*bell((lock-.145)/.0031)*smoothstep(.83,.88,cos(atan(p.y-target.y,p.x-target.x)*4.+.051*t));
    // Bowed, etched-glass margins and challenge-state ribbon.
    vec2 q=p*(1.-vec2(p.y*p.y*.11,p.x*p.x*.107));
    float rim=bell((abs(q.x)-.813)/.00139)*step(abs(q.y),.384)+bell((abs(q.y)-.384)/.00139)*step(abs(q.x),.813);
    float scale=step(.78,fract(19.*q.x))*window(abs(q.y),.455,.457,.476,.48);
    float number=step(.36,fract(10.*q.x))*step(.39,fract(245.*q.x))*bell((abs(q.y)-.437)/.0022);
    tone+=gold*(.228*rim+.296*scale+.369*number+.34*bell((abs(q.y)-.472)/.0017));
    tone+=gold*(.456*bell((p.x-.39)/.00186)*step(h.y,.31)+.29*visorLine(vec2(p.x-.407,fract(p.y*17.)-.5),vec2(.009,.022)));
    vec2 z=p-vec2(-.55,.244);
    tone=mix(tone,shadow,.619*visorLine(z,vec2(.178,.038)));
    tone+=gold*.261*bell((abs(z.y)-.038)/.00155)*step(abs(z.x),.178);
    float letters=found>.5?visorText(z-vec2(-.167,.012),.00464,11,14):visorText(z-vec2(-.167,.012),.00464,0,11);
    tone=mix(tone,z.x>-.018&&found<.5?vec3(1.,.345,.109):pale,letters*.937);
    tone+=gold*.446*visorBars(p,floor(t*.15))*visorLine(z-vec2(-.019,.027),vec2(.142,.0036));
    tone=mix(tone,shadow,k*.56*visorLine(z+vec2(.0,.089),vec2(.178,.047)));
    tone=mix(tone,pale,.894*k*(visorText(z-vec2(-.166,-.083),.0035,25,19)+visorText(z-vec2(-.166,-.055),.00294,44,10)));
    tone+=gold*.251*visorBars(p,floor(t*.176))*visorLine(z+vec2(.012,.242),vec2(.123,.038));
    vec2 pane=p-vec2(.628,.103);
    if(abs(pane.x)<.146&&abs(pane.y)<.226){
        tone=mix(tone,vec3(.098,.059,.021),.692*info);
        tone+=info*gold*.239*(bell((abs(pane.y)-.222)/.00173)+bell((abs(pane.x)-.143)/.00166));
        if(pane.y>.092||pane.y<-.152)tone+=info*pale*.277*visorBars(pane,4.+floor(t*.074));
        tone+=pale*info*.716*visorText(pane-vec2(-.048,.101),.00246,54,8);
        vec2 icon=pane+vec2(.0,.043);
        vec2 b=vec2(abs(icon.x),icon.y);
        float top=1.-smoothstep(.015,.018,length(icon-vec2(.0,.085)));
        float limb=bell((b.x-.023+.125*b.y)/.008)*window(b.y,-.098,-.091,.004,.009);
        float torso=visorLine(icon-vec2(.0,.032),vec2(.026,.032));
        float support=bell((b.x-.041+.112*b.y)/.007)*window(b.y,-.016,-.009,.059,.064);
        tone+=pale*info*.178*(top+limb+torso+support);
        tone+=info*gold*bell((icon.y-.088+.177*sweep)/.00142)*.621;
        tone+=info*gold*.534*step(.048,b.x)*step(b.x,.124)*step(.942,fract(35.*b.y))*step(.39,fract(14.*b.x));
    }
    tone=mix(tone,shadow,info*.62*visorLine(p-vec2(.628,-.243),vec2(.143,.11)));
    tone+=info*gold*.233*visorBars(pane,floor(t*.1))*visorLine(p-vec2(.628,-.243),vec2(.139,.1));
    tone+=info*gold*.416*visorLine(p-vec2(.628,-.13),vec2(.139,.0012));
    return tone;
}

// A continuous low-angle sky. The rising rock horizon is below this framing.
vec3 sprintSky(vec2 p){
    vec2 q=p-vec2((source-2713.)*.00079,.003*sin(source*.092));
    vec3 a=vec3(q*4.79,7.881);
    float fine=fb(2.53*a)-.478;
    float w=(fb(a)-.465)*.276+fine*.123+(rock(a*6.69)-.49)*.055;
    float south=length((q+vec2(.528,.572))*vec2(.916,1.))-.226;
    south=min(south,length((q+vec2(.632,.425))*vec2(.941,1.))-.187);
    float north=length((q-vec2(.47,.547))*vec2(.69,1.))-.146;
    north=min(north,length((q-vec2(.571,.487))*vec2(.927,1.))-.138);
    south=min(south,length((q+vec2(.402,.378))*vec2(1.14,1.))-.184);
    south=min(south,length((q+vec2(.241,.534))*vec2(.86,1.))-.147);
    north=min(north,length((q-vec2(.327,.518))*vec2(.86,1.))-.141);
    vec2 k=q+vec2(.364,.113);
    float sprig=length(k*vec2(.824,1.34))-.038;
    sprig=min(sprig,length((k-vec2(.066,.062))*vec2(.936,1.3))-.011);
    sprig=min(sprig,length((k+vec2(.069,.083))*vec2(.661,1.9))-.034);
    sprig=min(sprig,length((k-vec2(.024,.019))*vec2(.964,.97))-.028);
    float d=min(min(south,north),sprig)+w+.038*(rock(a*17.11)-.48);
    vec3 blue=vec3(.082,.155,.362)+vec3(.047,.061,.083)*(.488-p.y+.42*fine);
    vec3 cloud=mix(vec3(.562,.671,.864),vec3(1.03,1.035,1.042),smoothstep(-.045,.078,-d*.417-.171*fine-.303*w+.503*(fb(a*1.255+vec3(11.,.766,4.))-.51)-.127*max(.0,-q.y-.344)));
    return mix(blue,cloud,1.-smoothstep(-.004,.009,d));
}

vec3 jet10(vec3 c,vec2 p){
    float t=source;
    if(t<2750.5||t>2778.)return c;
    // Two streams travel from projected shoulder plates until the roll breaks them.
    vec2 point=vec2(-.429,.353);
    float cut=smoothstep(2761.33,2763.77,t);
    vec2 a=mix(loc7(23,vec3(0.,.036,-.178)),point,cut);
    vec2 r=p-a;
    vec2 d=normalize(vec2(1.,-.369));
    vec2 q=vec2(dot(r,d),dot(r,vec2(-d.y,d.x)));
    float tremor=fb(vec3(6.8*q.x,74.*q.y,.331*t))-.503;
    float separation=smoothstep(2760.,2765.,t);
    float plume=0.;
    float edge=0.;
    float start=.093*max(.0,t-2764.2);
    for(int k=0;k<2;k++){
        float side=2.*float(k)-1.;
        float u=q.x;
        float steam=bell((u-.239)/.225);
        float core=side*(.016+.062*separation*steam);
        core+=.014*sin(12.1*u+.5*t)*(.164+cut)+.11*(1.-cos(1.27*u))*cut;
        float radius=.008+.004*steam+.034*bell((t-2762.53)/1.044)*steam;
        float dist=abs(q.y-core-.014*tremor);
        float fade=smoothstep(start,start+.063,u)*(1.-smoothstep(1.18,1.8,u));
        plume+=fade*bell(dist/radius);
        edge+=fade*bell(dist/(radius*2.81));
    }
    float splash=bell((t-2762.71)/1.23);
    float disp=length(q*vec2(.59,1.));
    float ang=atan(q.y,q.x);
    float contour=disp+.069*tremor+.009*sin(ang*18.);
    float wave=bell((contour-.033-.034*(t-2761.))/.037)*splash;
    float shoot=window(t,2750.,2753.,2773.,2778.);
    c+=shoot*vec3(.562,.228,.058)*(.312*edge+bell(length(q)*7.)*.554*splash);
    vec3 jet=mix(vec3(1.261,.578,.108),vec3(1.28,1.118,.763),sat(.841*splash+.291*plume));
    c=mix(c,jet,shoot*sat(.96*plume+.988*wave));
    float spark=pow(.5+.5*sin(ang*35.+cos(ang*23.)),12.)*pow(.5+.5*sin(ang*27.),2.);
    spark*=bell((disp-.058-.028*(t-2762.)-.101*tremor)/.052)*window(t,2760.,2763.,2765.,2770.);
    c+=vec3(1.44,.667,.16)*spark;
    return c;
}
vec3 run10Film(vec3 rgb,vec2 p,vec3 rd,float dist){
    float mat=texture(colors,uv).w;bool body=mat>.35;
    if(shot==2574.)return run10Hud(rgb,p,rd,dist,body);
    float t=source;
    bool runner=body&&texture(normalBuffer,uv).w>.52;
    if(!body)rgb=sprintSky(p);
    if(!runner)rgb=jet10(rgb,p);
    else rgb=mix(rgb,rgb*vec3(1.121,1.079,1.023)+vec3(.024,.013,.006),.707);
    // Uneven nib streaks along the shins and speed-doubled glove, kept off the head.
    vec2 rel=p-loc7(2,vec3(.0,.0,.0));
    vec2 a=vec2(.853,.522);vec2 h=vec2(dot(rel,a),dot(rel,vec2(-a.y,a.x)));
    float phrase=(t-2720.)*.837758;
    float cross=abs(sin(phrase));
    float scratch=fb(vec3(h.x*5.1-.71*t,h.y*176.,floor(t)*.833));
    float lower=smoothstep(.0,.142,-rel.y)*smoothstep(.019,.139,-h.y);
    lower*=1.-smoothstep(.34,.563,abs(h.x));
    float ink=smoothstep(.501,.657,scratch)*lower*(.538+.461*cross);
    ink*=.75+.25*fract(h.y*28.+floor(t));
    ink=max(ink,smoothstep(.492,.675,rock(vec3(h.x*3.84-.44*t,h.y*97.,floor(t)*.475)))*lower*cross*.447);
    rgb=mix(rgb,vec3(.017,.027,.071),ink);
    rgb+=vec3(.723,.532,.164)*smoothstep(.653,.756,1.-scratch)*lower*.412;
    if(runner&&texture(normalBuffer,uv).a>.71&&texture(normalBuffer,uv).a<.8){
        float trace=fb(vec3(p.x*5.7-.23*t,126.*(p.y-.117*p.x),floor(t)*.511));
        rgb*=1.+(trace-.5)*cross*.59;
    }
    return rgb;
}
