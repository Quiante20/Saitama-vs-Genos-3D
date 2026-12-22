    if(unit11==23&&k==31&&shot!=3999.&&shot!=4090.){
        vec2 p16=vec2(abs(local.x),-local.z);
        float on16=source<263.?smoothstep(6.,19.,source):tech.x;
        float front16=smoothstep(.035,.093,-local.y);
        float bands16=0.;
        float bounce16=0.;
        for(int j16=0;j16<5;j16++){
            float f16=float(j16);
            float z16= j16==0?.234:j16==1?.285:j16==2?.334:j16==3?.411:.463;
            float a16=j16==0?.785:j16==1?.703:j16==2?.454:j16==3?-.741:-.77;
            float center16=(j16==1?.088:(j16<3?.09:.087));
            float h16=j16==1?.041:j16==2?.033:j16==0?.032:.037;
            float v16=(p16.x-center16)/h16;
            float u16=(p16.y-z16+a16*(p16.x-center16)+.0016*cos(4.*v16))/(j16==1?.011:.0105);
            float dist16=u16*u16+v16*v16;
            float q16=on16;
            if(source<33.)q16=smoothstep(5.4+1.12*f16,17.+1.13*f16,source);
            float amp16=j16==1?1.:j16==4?.586:.776;
            bands16+=q16*amp16*exp(-dist16*1.33);
            bounce16+=q16*amp16*exp(-dist16*.28);
        }
        if(source<263.){
            float tone16=sat(dot(N,normalize(vec3(-.61,-.5,.607))));
            float side16=smoothstep(.397,.486,tone16);
            vec3 cotton16=mix(vec3(.391,.409,.451),vec3(.769,.851,.878),.47*side16+.37*tone16);
            c=mix(c,cotton16,.39*front16);
        }
        if(source<263.){
            float fold16=local.z+.373-.028*local.x+.57*local.x*local.x;
            float taper16=exp(-pow(abs((local.x-.011)/.123),4.));
            float line16=.519*bell(fold16/.00165)+.191*bell((fold16+.0022)/.0048);
            c*=1.-front16*taper16*line16*.804;
            c+=.058*front16*taper16*bell((fold16-.004)/.0056);
        }
        c+=front16*(vec3(1.16,.519,.025)*bands16+vec3(.095,.051,.001)*bounce16);
    }


    if(character==0&&k==34&&shot!=3999.&&shot!=4051.){
        float lift16=smoothstep(-.41,.38,dot(N,normalize(vec3(-.53,-.37,.83))));
        float front16=unit11==1?smoothstep(.008,.088,-local.y):.0;
        float room16=(shot==3743.||shot==3849.||shot==1341.||shot==4188.)?1.:.46;
        vec3 cloth16=vec3(.92,.499,.079)*(.63+.39*lift16);
        float fold16=(local.z+.585+.062*local.x+.006*sin(24.*local.x))*192.;
        float mid16=exp(-pow(abs((local.x+.027)/.081),4.));
        if(unit11==1)cloth16*=1.-front16*mid16*(.17*bell(fold16)+.09*bell(fold16+1.5));
        float shadow16=smoothstep(.022,.21,dot(c,vec3(.32,.55,.13)));
        c=mix(c,cloth16,room16*shadow16*(.47+.42*front16));
    }
