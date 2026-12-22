// Advect density outwards on the strike plane. Integrate to the first visible surface.
vec3 ground20(vec3 c,vec2 p,vec3 rd,float dist){
 if(shot!=486.)return c;
 float t=source,age=t-486.;
 float lift=smoothstep(527.63,530.15,t), hit=smoothstep(486.7,489.4,t);
 float kind=texture(colors,uv).a;
 bool man=kind>.35, stone=kind>.1&&kind<.30;
 float d=p.y-.194*p.x;
 float edge=fb(vec3((p+vec2(.003*age,0))*vec2(7.,10.),2.+.031*age));
 float sand=rock(vec3(p*vec2(31.,77.)+vec2(.20*age,0.),.03*age));
 float glow=smoothstep(.11,.46,c.b-c.r);
 float L=dot(c,vec3(.28,.56,.16));
 float veil=0., ridge=0.;
 float end20=min(9.,dist);
 for(int i=0;i<12;i++){
    float depth=.55+float(i)*.48;
    if(depth>end20)break;
    vec3 a=eye+depth*rd;
    vec2 v=a.xy-vec2(-.36,.26);
    float r=length(v);
    float rad=1.54+.021*age;
    float density=fb(vec3(1.63*v-.029*age*v/(r+.19),1.64*a.z-.014*age));
    float sheet=bell((r-rad-.87*(density-.5))/.89);
    float z=.32+.73*sheet+1.15*(density-.5)+lift*1.63;
    float layer=(1.-smoothstep(z-.27,z+.28,a.z))*smoothstep(-.17,.11,a.z);
    float a0=layer*(.28+.99*sheet)*(.32+density)*(.59+.41*smoothstep(.4,1.65,depth));
    veil+=a0;ridge+=a0*density;
 }
 float disp=(edge-.5)*.36+(sand-.5)*.029;
 float roll=length((p-vec2(-.16,.026))*vec2(.76,1.))+disp*.38;
 float rim=smoothstep(.392,.535,roll)*smoothstep(.116,.36,-d-disp*.36);
 float wall=1.-smoothstep(-.07,.22,d+disp-lift*.25);
 float spikes=smoothstep(.29,.72,fb(vec3(22.*p.x-8.4*p.y+.024*age,3.6*p.y-.28*lift,5.)));
 float flash=lift*(1.-smoothstep(.015,.54,d-.26*spikes+.27*disp))*(1.-smoothstep(.14,.81,p.x+.51*d));
 float fog=1.-exp(-.89*veil);
 vec3 ochre=mix(vec3(.43,.344,.264),vec3(1.,.943,.831),smoothstep(.24,.68,.58*edge+.42*ridge/max(.01,veil)));
 if(!man){
    vec3 dust=mix(ochre,vec3(.991,.929,.815),.54*wall+.27*flash);
    float alpha=max(.82*fog,.62*wall+.25*edge);
    if(stone)alpha*=smoothstep(.48,2.51,dist)*.79;
    c=mix(c,dust,hit*clamp(alpha,0.,.946)*(1.-glow));
    float stream=rock(vec3(6.*p.x+.24*age,119.*d,8.));
    c+=hit*(1.-glow)*wall*vec3(.112,.087,.054)*(stream-.41);
    c=mix(c,vec3(.106,.079,.068)*(.79+.42*edge),hit*rim*(1.-glow)*.88);
    vec2 a20=vec2(p.x-.225*p.y+.003*age,d);
    float adv=age*.017;
    float vapor=fb(vec3(a20*vec2(5.,7.)-vec2(0.,adv+.49*lift)+.46*edge,4.+.023*age));
    float detail=fb(vec3(a20*vec2(13.,17.)-vec2(.41*adv,adv+.69*lift)+.68*vapor,8.+.011*age));
    float top=.105+.158*sin(5.46*p.x+1.79)+.28*(vapor-.50)+.19*(detail-.54);
    float dust20=1.-smoothstep(-.017,.022,d-top-.19*lift);
    float ring=bell((d+.097-.31*(vapor-.5))/.263);
    vec3 sand20=mix(vec3(.37,.299,.216),vec3(.978,.912,.774),smoothstep(.24,.685,vapor*.7+.3*detail));
    sand20*=.8+.19*smoothstep(.39,.47,detail);
    float coat=hit*dust20*ring*(.49+.29*edge)*(1.-.93*glow)*(1.-rim*.85);
    c=mix(c,sand20,coat*(stone?.23:1.));
    c=mix(c,vec3(.045,.041,.048),hit*lift*(1.-flash)*smoothstep(.16,.38,d-disp)*.84*(1.-glow));
    c=mix(c,sand20*.84+vec3(.16,.14,.116),flash*.92*(1.-glow));
    float fan=smoothstep(.32,.71,fb(vec3(18.*p.x-7.2*p.y+.17*lift,4.8*p.y-.58*lift,8.5)));
    float crown=1.-smoothstep(-.02,.025,d-.01-.32*fan-.14*vapor);
    float sweep=lift*(1.-smoothstep(.19,.61,p.x+.59*d))*(1.-glow);
    c=mix(c,vec3(.036,.029,.04),sweep*(1.-crown)*.85);
    c=mix(c,mix(vec3(.68,.54,.345),vec3(1.,.968,.862),smoothstep(.12,.69,vapor-.66*d+.29*detail)),.81*sweep*crown);
    float roll20=1.-smoothstep(.024,.145,abs(roll-.481+.11*detail));
    c=mix(c,vec3(.151,.113,.076),roll20*hit*smoothstep(.18,.4,-d)*(.55+.37*detail)*(1.-flash)*(1.-glow));

 }else{
    float near=1.-smoothstep(1.2,2.,dist);
    c=mix(c,ochre,hit*(.106*fog+.109*flash)*(1.-near));
    c=mix(c,vec3(.956,.90,.796),lift*smoothstep(.29,.79,-p.x)*.092*wall);
 }
 return c;
}
