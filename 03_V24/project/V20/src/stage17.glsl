vec3 stage17(vec3 c,vec2 p,vec3 rd,float dist){
    float t=source;
    vec4 pixel=texture(colors,uv);
    bool actor=pixel.a>.36;
    if(shot==3316.||shot==3262.){
        if(actor){
            bool yellow=texture(normalBuffer,uv).w>.51;
            if(yellow)c=c*vec3(1.13,1.09,1.015)+vec3(.042,.029,.008);
            else c=mix(c,grade(pixel.rgb*vec3(1.1,1.02,.98)),.24);
        }else{
            float warm=smoothstep(-.24,.24,-rd.z);
            c=c*mix(vec3(.86,.93,1.02),vec3(1.28,1.19,1.05),warm)+vec3(.064,.049,.021)*warm;
        }
        if(shot==3262.){
            vec2 q=p-loc7(25,vec3(.0));
            vec2 dir=normalize(vec2(-.58,.81));
            float a=dot(q,dir);
            float side=dot(q,vec2(dir.y,-dir.x));
            float dash=window(t,3261.7,3263.,3268.,3271.);
            float curve=side+.87*a*a-.041+.035*sin(t*.59);
            float blade=bell(curve/.009)+.34*bell(curve/.034);
            c+=vec3(1.2,.89,.32)*blade*window(a,-.33,-.11,.15,.43)*dash;
            if(!actor){
               float u=(t-3262.)/20.;
               vec2 a=p-vec2(.245,-.037);
               float r=length(a);
               float n=fb(vec3(a*vec2(5.,10.),u));
               float jet=bell((a.y-.38*a.x+.17+.19*(n-.5))/.092)*window(u,0.,.28,.74,1.44);
               c=mix(c,vec3(.92,.86,.73),jet*(1.-smoothstep(-.31,.03,a.x))*.86);
            }
        }
    }
    if(shot==2574.&&t<2683.){
       float s=t<2650.?t-2598.:t-2674.;
       vec2 a=p-(t<2650.?vec2(.5,.08):vec2(-.37,.24));
       vec2 b=vec2(a.x+.57*a.y,a.y-.57*a.x);
       float z=bell((b.x-.17*s)/.125)*bell(b.y/.009)*bell(s/1.18);
       c+=vec3(.91,.76,.38)*z;
    }
    return c;
}
