// Matte twill, broad warm key and low sky bounce.
if(unit11==24 && k==41){
    vec3 n22=normalize(nor);
    float key22=dot(n22,normalize(vec3(-.56,-.36,.77)));
    float lum22=smoothstep(.12,1.,key22)*(.69+.31*sh);
    float edge22=pow(1.-abs(dot(n22,normalize(eye-world))),3.);
    float hip22=smoothstep(.034,.19,abs(local.x));
    float occ22=1.-.44*smoothstep(.014,.057,local.z);
    float twill22=sin(dot(local,vec3(1190.,513.,-1170.)))*.024;
    float a22=abs(local.x);
    float pull22=local.z+.027+.39*(a22-.146);
    float crease22=bell((pull22+.005*sin(31.*a22))/.012)*bell((a22-.14)/.052);
    float thigh22=bell((local.z+.12+.53*(a22-.235))/.052)*hip22;
    c=(vec3(.018,.011,.005)+vec3(.043,.030,.020)*lum22*(.6+.40*hip22)
      +vec3(.013,.009,.005)*edge22+vec3(.006,.005,.004)*thigh22)*occ22*(1.+twill22)*(1.-.29*crease22);
}
