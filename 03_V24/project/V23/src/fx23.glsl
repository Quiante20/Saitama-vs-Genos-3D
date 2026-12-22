// Additional short-lived effects. p is in units of picture height, y up.
float burst23(vec2 p,float age23,float seed,float size23){
    if(age23<0.||age23>11.)return 0.;
    float g=0.;
    for(int i=0;i<26;i++){
        float h=float(i)+seed;
        vec3 f=fract(sin(h*vec3(72.81,36.42,93.14))*2398.13);
        float a=f.x*6.283185;
        vec2 dir=vec2(cos(a),sin(a));
        float t=age23-1.45*f.z;
        if(t<0.)continue;
        vec2 q=p/size23+vec2(0.,.0023*t*t);
        float s=dot(q,dir),l=(.023+.063*f.y)*t+.038;
        float d=length(q-s*dir);
        float tail=smoothstep(l-.018-.22*l,l,s)*(1.-smoothstep(l,l+.009,s));
        g+=tail*(.83*bell(d/.0023)+.41*bell(d/.008))*(1.-smoothstep(2.,10.,t));
    }
    return g+bell(length(p)*12./size23)*bell((age23-1.)*.83);
}
vec3 detail23(vec3 c,vec2 p,vec3 rd,float dist){
    float f=source;
    bool actor=texture(colors,uv).a>.35;
    if(f>=2862.&&f<2965.){
        float g=burst23(p-vec2(.283,-.158),f-2870.8,3.,1.22)
               +burst23(p-vec2(.025,-.15),f-2892.4,44.,.58)
               +burst23(p-vec2(.46,-.057),f-2902.6,72.,.54)
               +burst23(p-vec2(.18,-.109),f-2951.5,53.,.79);
        c+=vec3(1.26,.85,.27)*g;
    }
    if(f>=1298. && f<1454.&&!actor){
        // Wind carries incandescent flecks above the scorched ground.
        float t=(f-1298.)/30.;
        vec2 a=vec2(p.x+.062*t,p.y-.14*t);
        for(int j=0;j<3;j++){
            vec2 q=a*(12.+float(j)*6.)+float(j)*14.6;
            vec3 r=fract(sin(dot(floor(q),vec2(18.43,81.77))*vec3(6.52,3.29,1.78))*263.7);
            vec2 v=fract(q)-.23-.54*r.xy;
            v.x+=.093*sin(3.4*t+6.28*r.x);
            float v1=bell(length(v*vec2(32.,21.)))*.91+bell(length(v)*11.)*.25;
            c+=vec3(1.,.63,.249)*v1*step(.82,r.z)*(.6+.4*sin(t*6.+r.y*8.))*(1.-smoothstep(.06,.49,p.y));
        }
    }
    if(f>=1082.&&f<1136.){
        // Spalling debris, growing and accelerating toward the camera.
        float t=f-1082.;
        for(int i=0;i<22;i++){
            float h=float(i)+3.;
            vec4 r=fract(sin(h*vec4(45.612,97.45,52.11,73.49))*1531.227);
            float u=fract(t*(.038+.041*r.x)+r.y);
            vec2 pos=vec2(-.06+.73*r.z,-.41+.13*r.x)+vec2(1.42*(r.w-.41),1.18*r.y+.41)*u-vec2(.0,.29*u*u);
            vec2 q=p-pos;
            float rad=(.008+.047*r.z)*smoothstep(.0,.65,u);
            if(abs(q.x)+abs(q.y)>rad*2.7||rad<.001)continue;
            float a=h+u*6.;
            q=mat2(cos(a),-sin(a),sin(a),cos(a))*q/rad;
            float d=max(max(abs(q.x)*.84,abs(q.y)*1.28),abs(q.x*.62+q.y*.83));
            vec3 rock23=mix(vec3(.102,.035,.019),vec3(.63,.244,.051),smoothstep(.17,.22,q.y-.39*q.x));
            c=mix(c,rock23,(1.-smoothstep(.77,1.15,d))*window(u,0.,.2,.81,1.)*.87);
        }
    }
    if(f>=2089.&&f<2106.){
        float t=f-2089.;
        float r=rock(vec3(p.x*179.,p.y*3.-t,8.));
        if(!actor)c=mix(c,vec3(.235,.195,.163)*(.49+1.46*r),.79);
        c*=1.-.18*smoothstep(.46,.76,r)*window(t,0.,3.,13.,17.);
    }
    if(f>=2178.&&f<2262.){
        // A pulse of chalk and stones follows each arm extension.
        float t=f-2178.;
        float u=fract((t-3.)/9.22);
        float h=p.y+.21*p.x+.19;
        float m=fb(vec3(p.x*4.+u*3.,h*9.,4.1+floor(t/9.22)));
        float puff=(1.-smoothstep(-.28,.14,h-.58*(m-.5)+.12-.24*u))*(1.-smoothstep(.6,.91,abs(p.x)));
        float impulse=window(u,0.,.16,.54,1.);
        c=mix(c,vec3(.91,.85,.79)*(.86+.23*m),puff*impulse*(actor?.25:.74));
        float stroke=rock(vec3(.6*p.x+u*9.,(h+.067*p.x)*186.,19.));
        c+=vec3(.72,.58,.47)*smoothstep(.69,.84,stroke)*impulse*bell(h*3.6);
    }
    if(f>=4286. && f<4379. && !actor){
        float d=abs(p.x);
        float warm=fb(vec3(p*vec2(7.,3.)+vec2(0.,-.036*f),.013*f));
        c+=vec3(.33,.19,.071)*smoothstep(.28,.75,d)*smoothstep(.29,.72,warm)*(1.-smoothstep(-.33,.35,p.y));
    }
    return c;
}
