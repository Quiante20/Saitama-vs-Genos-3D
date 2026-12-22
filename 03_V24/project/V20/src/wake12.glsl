// Directional atmospheric strokes. The basis is rebuilt from the actual projected
// knuckle and elbow sockets for each temporal sample. Depth IDs reserve the actor.
vec3 flurry12(vec3 c,vec2 p){
    float slots[9]=float[9](2182.,2191.,2199.,2208.,2217.,2228.,2238.,2247.,2256.);
    int k=0;
    for(int j=1;j<9;j++)if(abs(source-slots[j])<abs(source-slots[k]))k=j;
    int hand=(k%2==0)?36:27;
    float dt=source-slots[k];
    float hit=window(dt,-2.47,-.42,.34,2.71);
    vec4 pix=texture(colors,uv);
    bool body=pix.a>.38, face=body&&pix.a<.72, metal=body&&texture(normalBuffer,uv).w<.5;
    if(face)return mix(c,grade(pix.rgb)*vec3(.978,.953,.961),.54);
    if(metal)c=mix(c,grade(pix.rgb*vec3(.89,.802,.71)),.34+.26*hit);
    if(pix.a>.11&&!body)return c*.66;
    // Torn basalt in the pressure cone. Keep a layer behind the silhouettes.
    if(!body){
        float load=window(source,2183.,2208.,2258.,2262.);
        c=mix(c,c*vec3(.76,.747,.732)+vec3(.06,.053,.049),.872);
        if(load>.01)c=grit9(c,p,(source-2179.)*.047,55.81,47,load*.98,vec2(-1.281,.245),1.662);
    }
    if(hit<.01)return c;
    vec2 a=loc7(hand,vec3(0.,0.,-.114)),b=loc7(hand-1,vec3(.0));
    vec2 v=normalize(b-a+vec2(.0001));
    vec2 xy=vec2(dot(p-a,v),dot(p-a,vec2(-v.y,v.x)));
    float key=float(k), signY=k%2==0?1.:-1.;
    float s=clamp(xy.x,-.2,1.8);
    float width=.061+.046*step(.5,signY)+.011*sin(2.63*key);
    float y=xy.y-.052*sin(1.86*s+.94*key)*s;
    float speed=smoothstep(.25,.66,length(b-a));
    float taper=smoothstep(-.14,.88,s);
    float seed=key+.36*floor(source+.5);
    float rough=fb(vec3(2.3*s+dt*.27,y*42.,seed));
    float streak=rock(vec3(.82*s+dt*.29,(y-.033*(rough-.5))*165.,seed*1.631));
    float broken=.56*rough+.44*streak;
    float edge=abs(y)-width*(1.37+.56*taper)+(.16+.17*taper)*(broken-.497);
    float tail=window(s,-.19,-.03,length(b-a)+.025,length(b-a)+.716);
    float pressure=hit*tail*speed;
    float core=(1.-smoothstep(.017,.074,edge))*smoothstep(.18,.408,broken);
    float grazing=bell((edge+.018)/.013)*smoothstep(.181,.523,streak);
    float ink=bell((edge-.013)/.009)*smoothstep(.39,.68,rough);
    float flare=bell((s+.028)/.28)*bell((abs(y)-width)/.041);
    vec3 air=mix(vec3(.463,.399,.353),vec3(.997,.957,.901),smoothstep(.237,.623,broken));
    float mask=body?(metal?.018:(signY>0.?.294:.017)):1.;
    c=mix(c,air,pressure*core*mask*.94);
    c=mix(c,vec3(.113,.077,.062),pressure*ink*mask);
    c+=pressure*mask*(vec3(.623,.634,.599)*grazing+vec3(.711,.493,.254)*flare);
    return c;
}

vec3 wake12(vec3 c,vec2 p,vec3 rd,float dist){
    if(shot==570.){
        vec4 ink=texture(colors,uv);
        float light=window(source,569.,572.,580.1,584.);
        vec2 focus12=loc7(28,vec3(.0,.0,-.08));
        float flame=bell(length((p-focus12)*vec2(1.35,1.46)));
        float glint=fb(vec3(p.x*2.-.34*source,(p.y-.187*p.x)*13.,.091*source));
        if(ink.a>.36){
            vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
            float r=1.-sat(dot(-rd,N));
            float heat=smoothstep(-.24,.45,-N.x-.08*N.z);
            float ember=glint*.38+.86*heat;
            float gold=smoothstep(.033,.171,c.r-c.b);
            float spark=pow(r,2.41)*(.291+.83*ember);
            c*=vec3(.64,.594,.56)+.42*heat;
            c+=vec3(.853,.541,.169)*spark+light*(ink.a<.72?.128:.8)*vec3(1.,.506,.12)*gold*smoothstep(.51,.91,c.r);
        }else{
            c*=.42+.39*glint;
            c+=vec3(1.,.581,.084)*flame*(.9+.38*light);
        }
    }
    if(shot==2178.)return flurry12(c,p);
    if(shot==486.||shot==650.||shot==663.){
        vec4 ink=texture(colors,uv);
        bool gen=ink.a>.35&&texture(normalBuffer,uv).w<.51;
        if(shot==486.&&gen){
            float near=1.-smoothstep(.67,1.76,dist);
            vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
            float rim=pow(1.-sat(dot(-rd,N)),3.);
            // Ink-blue shade under the boot, cold white glancing light on the edge.
            float fill=smoothstep(-.31,.17,N.z+.19*N.y);
            vec3 sole=mix(vec3(.039,.042,.079),vec3(.258,.263,.34),fill);
            sole+=vec3(.543,.596,.632)*rim;
            c=mix(c,sole+.19*c,.804*near);
        }
        if(ink.a<.12&&shot==486.){
            float fx=window(source,486.7,489.,515.,532.);
            float phase=p.y-.19*p.x;
            float st=rock(vec3(3.*p.x,phase*173.,floor(source)*.673));
            c*=1.-fx*.33*smoothstep(.084,.424,phase+.126*(st-.5));
        }
        if(shot==663.&&gen&&ink.a>.75&&max(ink.r,ink.g)<1.2)
            c=mix(c,grade(ink.rgb),.23*window(source,662.,664.,675.,688.));
    }
    if(shot==4895.&&source>4898.){
        vec2 f=loc7(5,vec3(0.,0.,-.122));
        float tick=source-4899.;
        bool body=texture(colors,uv).a>.35;
        // The compressed air splits around the wrist and peels into two
        // tapering vortices before the dust sheet overtakes the lens.
        vec2 q=p-f;
        float t=tick*.117;
        float noise=fb(vec3(q*vec2(3.,19.)-vec2(9.*t,0.),t*3.));
        float y=q.y-q.x*.211+.017*(noise-.5);
        float width=.086+.16*abs(q.x)+.029*sin(7.*q.x-t*4.);
        float tip=smoothstep(-.83,-.13,q.x-t*.311+.321);
        float stem=window(q.x,-.89,-.19,.22,.87)*window(tick,-.9,.62,4.3,12.);
        float curl=bell((abs(y)-width)/.008)+.28*bell((abs(y)-width*1.16)/.025);
        c+=vec3(.743,.812,.961)*curl*stem*tip*smoothstep(.26,.66,noise)*(body?.121:1.);
        float tau=tick-21.;
        float hatch=rock(vec3(2.3*p.x-.79*tau,(p.y-.28*p.x)*77.,floor(source)*.35));
        float line=p.y-.28*p.x+.31-.034*tau;
        float broken=line+.246*(noise-.491)+.088*(hatch-.5);
        float rise=window(tau,-2.,6.,15.5,24.);
        float blade=bell(broken/.063)*smoothstep(.277,.572,hatch);
        float spray=bell((broken+.137)/.022)*smoothstep(.391,.75,hatch);
        c=mix(c,vec3(1.,.974,.899),rise*(blade*.95+spray*.61)*(body?.57:.91));
    }
    return c;
}
