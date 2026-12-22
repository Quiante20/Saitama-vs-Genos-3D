// Emissive channels follow the moving alloy panels, not the camera.
if(character==1){
    bool arm23=(unit11>=25&&unit11<=30)||(unit11>=34&&unit11<=39);
    float h23=0.;
    if(shot==297.||shot==363.)h23=.43+.56*smoothstep(303.,330.,source);
    if(source>=553.&&source<633.)h23=.69;
    if(source>=1529.&&source<1683.)h23=.4;
    if(source>=2106.&&source<2262.)h23=.55;
    if(source>=2312.&&source<2411.)h23=.64;
    if(source>=2862.&&source<2965.)h23=.60;
    if(source>=3196.&&source<3999.)h23=.69;
    if(source>=4286.&&source<4731.)h23=.94;
    if(source>=4895.&&source<5267.)h23=.72;
    if(source>=5267.&&source<5400.)h23=.72-.60*smoothstep(5267.,5342.,source);
    if(arm23 && h23>0.){
        if(unit11==27||unit11==28||unit11==36||unit11==37)h23*=.14;
        if(k==29||k==30||k==96||k==95)c+=vec3(2.62,.573,.032)*h23*(k==95?.38:1.)*(k==30?1.51:1.);
        if((unit11==30||unit11==39) && (k==91||k==93)){
          float lip=local.z-.031+.035*smoothstep(.03,.114,abs(local.x))-.009*sin(local.y*26.);
          float line=bell(lip/.0052)*smoothstep(.02,.085,abs(local.x));
          c+=vec3(2.61,.75,.03)*line*h23;
        }
        if((k>=21&&k<=28)||k==91||k==93){
           float rim23=pow(1.-abs(dot(normalize(nor),normalize(eye-world))),3.);
           c+=vec3(.19,.054,.006)*h23*rim23;
        }
    }
    // Moulded tread on the previously blank soles.
    if((unit11==33||unit11==42)&&k==20&&local.z<-.090){
        float d23=local.y+.39*abs(local.x);
        float rib23=smoothstep(.18,.33,abs(fract(d23*48.)-.5));
        float pad23=(1.-smoothstep(.041,.054,abs(local.x)))*smoothstep(-.184,-.156,local.y);
        float fade23=smoothstep(.094,.102,-local.z);
        c+=vec3(.026,.024,.030)*pad23*fade23*(.46+.52*rib23);
    }
}
