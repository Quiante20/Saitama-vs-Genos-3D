// Fractional exposures of a rendered mesh. The ink is sampled in the
// direction of the stroke, so gaps along the silhouette keep their taper.
float blade10(vec2 u){
    if(any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.))))return 0.;
    return step(.35,texture(colors,u).a);
}
vec3 pressure10(vec3 c,vec2 p){
    float t=floor(source+.5);
    vec3 tint=vec3(.038,.024,.026);
    float line=p.y-.214*p.x+.013*p.x*p.x;
    float grain=fb(vec3(3.*p.x+24.,line*294.,t*.493));
    float broken=textureLod(tex,vec3(.14*p.x,2.84*line,.1131*t),0.).z;
    float scrape=rock(vec3(p.x*4.4,line*104.,t*2.6));
    float ink=smoothstep(.287,.68,grain*.45+broken*.34+scrape*.21);
    if(t>=1874.&&t<1882.){
        float dwell=t<1876.?1.:0.;
        vec2 v=vec2(1.,.376);
        float r=(.164-.127*dwell);
        vec2 q=uv+v*r*((scrape-.5)*1.24+(grain-.5)*1.51+.43*(broken-.5));
        float a=blade10(q);
        float b=blade10(q+v*(.006+.051*(1.-dwell))*sign(broken-.5));
        float d=blade10(q-v*(.011+.013*(1.-dwell)));
        float core=a*.62+.22*b+.16*d;
        float k=(t==1874.?1.03:t==1875.?.507:t==1876.?0.:t==1877.?.913:t==1878.?.741:t==1879.?.523:t==1880.?1.08:.62);
        float tone=.312+.731*ink;
        float silhouette=mix((.237+1.05*ink)*core,(.54*a+.31*b+.15*d)*tone,dwell);
        if(t>=1877.){
            float accel=dot(v,p);
            float edge=abs(a-b)+abs(a-d);
            silhouette+=edge*.56*smoothstep(.45,.78,broken)*smoothstep(.229,.78,grain);
            silhouette*=.368+smoothstep(.26,.71,grain);
        }
        c=mix(c,tint+vec3(.118,.103,.091)*smoothstep(.46,.69,scrape),sat(k*silhouette));
    }
    return c;
}
vec3 vanish10(vec3 c,vec2 p){
    // First the surprise, then two unoccupied frames; one torn exposure
    // at the old position before the new figure tears away over the left edge.
    float t=floor(source+.5);
    vec3 dir=ray(uv);
    float skyLum=fb(dir*vec3(24.,24.,29.)+vec3(.04*tm,71.,16.));
    float cloud=smoothstep(.493,.656,skyLum-.14*p.y-.031);
    float flank=rock(vec3(p*vec2(9.,7.)+5.,.07*tm));
    float bank=smoothstep(.08,.127,-p.x+.462*p.y-.679+.336*(flank-.5));
    vec3 bg=mix(vec3(.084,.168,.376),vec3(.323,.51,.754),.49-.68*p.y);
    bg=mix(bg,mix(vec3(.629,.746,.885),vec3(1.,.997,.949),smoothstep(.51,.673,skyLum)),cloud);
    bg=mix(bg,vec3(.029,.049,.071)+.141*flank*flank,bank);
    float l=p.y-.522*p.x;
    float fine=noise2d(vec2(floor(469.*l),t*.641));
    float string=fb(vec3(p.x*2.3,l*127.,t*1.01));
    float j=.64*(fine-.5)+1.41*(string-.5);
    float stretch=(t<1905.?.0:t==1905.?.017:t<=1907.?.047:t==1910.?.091:t==1913.?.212:.017);
    vec2 off=vec2(1.,.912);
    if(t<1908.||t==1911.||t==1912.){
        float center=1.;
        for(int k=-1;k<=1;k+=2)center*=blade10(uv+off*.031*float(k));
        stretch*=1.-.938*center;
    }
    vec2 st=uv+off*(stretch*j+((t==1910.||t==1913.)?.098*(string-.49):.0));
    vec4 data=texture(colors,st);
    float show=blade10(st);
    float rim=abs(show-blade10(st+.0021*off));
    float old=step(.907,data.a)*(1.-step(.925,data.a));
    vec3 pig=grade(data.rgb*.81);
    if(data.a<.82)pig=mix(pig,vec3(.989,.783,.613),.125);
    if(old>.5){
        show*=step(.26,string)*step(.0,p.x+.034+.36*(string-.5));
        pig=mix(vec3(.906,.736,.596),vec3(.798,.816,.811),step(p.y,-.19));
    }
    if(t==1908.||t==1909.)show*=t==1908.?.063:0.;
    if(t>=1914.)show=.0;
    if(t<=1904.)return mix(bg,c,show);
    if(t==1910.)pig=mix(pig,vec3(.862,.693,.539),.43);
    vec3 fg=mix(pig,vec3(.038,.026,.027),.57*rim);
    vec3 res=mix(bg,fg,sat(show));
    if(t>=1913.&&t<=1919.){
        float stripe=fb(vec3(.921*p.x,l*276.,t*.73));
        float m=smoothstep(.72,.84,stripe)*smoothstep(-.52,.59,p.x);
        res+=vec3(.761,.791,.84)*m;
        float sail=smoothstep(.32,.556,p.x-.092*(t-1914.)-1.81*(p.y+.319)+.316*j);
        res=mix(res,vec3(.729,.779,.842),sat(sail*(.546+.814*string)));
    }
    return res;
}


// A narrow pressure front follows the actual projected forearm. Its centre and
// arc change with the moving hand, including on the two recovery exposures.
vec3 rush10(vec3 base,vec2 p){
    float t=source;
    float beats[9]=float[9](2182.,2191.,2199.,2208.,2217.,2228.,2238.,2247.,2256.);
    float dt=130.;
    int side=0;
    for(int j=0;j<9;j++)if(abs(t-beats[j])<abs(dt)){dt=t-beats[j];side=j%2;}
    int joint=(side==0?36:27);
    vec2 a=loc7(joint,vec3(0.,0.,-.071));
    vec2 e=loc7(joint-1,vec3(0.));
    vec2 v=normalize(e-a+vec2(.0001));
    vec2 d=vec2(-v.y,v.x);
    float h=dot(d,p-a);
    float x=dot(v,p-a);
    float span=length(e-a);
    float push=window(dt,-2.72,-.23,.22,2.94);
    float wind=window(dt,-2.86,-.43,.85,3.96);
    float j=floor(t+.5);
    float u=p.y+.234*p.x-.053*sin(p.x*3.9+t*.323);
    float grit=fb(vec3(.618*p.x,u*147.,.17*j));
    float rib=rock(vec3(1.5*p.x,u*43.,j*.811));
    float m=texture(colors,uv).a;
    float isG=1.-step(.5,texture(normalBuffer,uv).w);
    bool body=m>.38,face=body&&m<.72;
    if(!body && m<.14){
        vec3 gray=mix(vec3(.084,.054,.049),vec3(.703,.599,.502),rib);
        float y=clamp(.43+1.51*u,.0,1.);
        vec3 puffs=mix(gray,vec3(.807,.777,.756),.27+.56*grit);
        float haze=bell((u-.06)/.331)*smoothstep(.254,.713,rib);
        base=mix(base,gray*(1.08-.68*y),.64+.237*push);
        base=mix(base,puffs,haze*(.49+.42*wind));
        base+=vec3(.51,.242,.037)*smoothstep(.689,.845,grit)*(.23+push);
    }
    if(m>.11&&m<.23)return base*.276;
    float width=mix(.038,.101,sat(span*.83))+.047*sat(x);
    float arc=h-.05*pow(sat(x),2.)*sign(v.y)-.026*(rib-.5);
    float fine=rock(vec3(x*1.35,(arc-.007*sin(x*12.))*262.,.81*j));
    float rough=fb(vec3(x*.76,arc*53.,j*1.94));
    float edge=abs(arc)+.037*(rough-.5);
    float band=window(x,-.103-.109*push,.07,span+.16,span+.91);
    float crest=bell((edge-1.31*width)/.021)*band;
    float path=bell(edge/(width*1.67))*band;
    float film=(.034+.529*wind)*smoothstep(.11,.53,span);
    float impact=bell((dt+.02)/.643);
    vec3 gold=vec3(1.0,.753,.322);
    vec3 chalk=mix(vec3(.412,.323,.28),vec3(.998,.968,.887),smoothstep(.26,.66,rough));
    float drag=smoothstep(.26,.737,fine+.36*(rough-.51));
    float weight=body?(face?.04:isG>.5?.173:.225):1.;
    film*=body?(isG>.5?.278:(face?.032:.243)):1.;
    base=mix(base,chalk,sat(film*path*(.537+.707*drag)*weight));
    base+=film*crest*(.11+.877*drag)*mix(vec3(.92,.91,.89),gold,smoothstep(.27,.88,fine));
    float streak=(1.-smoothstep(.0021,.0121,abs(edge-width*(1.53+.049*rough))))*band;
    base+=gold*film*streak*(.12+.91*fine);
    // The impact paints across the field for a single exposed drawing.
    float flash=bell((u+.04)/.198)*smoothstep(.329,.689,grit)*impact;
    base+=vec3(.543,.424,.284)*flash*(body?.092:.81);
    if(t>2221.&&t<2259.){
        float arcBeat=bell((t-2225.)/2.2)+bell((t-2237.)/2.18)+bell((t-2255.)/1.478);
        float bolt=flash7(p,vec2(-.91,.09),vec2(.86,-.057),j*1.23,.0026);
        base+=vec3(.32,.505,1.)*bolt*arcBeat*.2;
    }
    return base;
}

vec3 ejection10(vec3 rgb,vec2 p){
    float t=source-1886.;
    vec4 s=texture(colors,uv);
    float shock=bell((t+.51)/1.093)+.294*bell((t-6.9)/.81)+.824*bell((t-12.23)/.961);
    float plume=fb(vec3(3.8*p.x,3.8*p.y-.31*t,5.91+.032*t));
    float back=bell(length((p-vec2(.041,-.223))*vec2(2.726,2.119)));
    float sky=clamp(plume*1.3-.127,.0,1.);
    vec3 cloud=vec3(.007,.009,.022)+.064*sky+back*vec3(1.04,.41,.137)*(.25+.61*plume);
    float bolt=flash7(p,vec2(-.93,-.23),vec2(.96,.354),floor(3.+.62*t),.006+.013*shock);
    bolt+=flash7(p,vec2(.18,-.33),vec2(-.21,.61),floor(7.+.53*t),.002+.007*shock);
    cloud+=bolt*vec3(.713,1.16,3.97)*.012;
    if(abs(s.a-.266)<.002){
        vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
        return grade(s.rgb+vec3(.441,.53,.947)*shock*pow(sat(N.z),4.)*.538);
    }
    return mix(grade(cloud),rgb,1.-smoothstep(-.403,-.199,p.y-.128*p.x+.047*(plume-.5)));
}
