    if(k>=90&&k<=99){
        vec3 cameraDir=normalize(eye-world);
        vec3 Nm=normalize(transpose(mat3(joints[unit11]))*N);
        vec3 Ns=transpose(basis)*N;
        vec3 R=reflect(-cameraDir,N);
        float face=abs(dot(N,cameraDir));
        float rim=pow(1.-sat(face),3.);
        float lit=dot(N,normalize(vec3(-.44,-.60,.72)));
        float key=smoothstep(.27,.41,lit)*.38+.64*smoothstep(.66,.728,lit);
        float sky=smoothstep(.25,.61,R.z);
        float lightcard=smoothstep(.601,.659,R.z-.198*R.x)*(1.-smoothstep(.836,.882,R.z-.198*R.x));
        float glint=pow(sat(dot(R,normalize(vec3(-.412,-.651,.689)))),61.);
        float strip=bell((R.x+.68-.07*R.z)/.061)*smoothstep(-.64,.361,R.z);
        vec3 dark=vec3(.0176,.0136,.0117);
        vec3 tint16=vec3(.998,.869,.807);
        vec3 cold=vec3(.86,.796,.764);
        float grade=1.273;
        if(k==90)grade=.253;
        if(k==92)grade=2.47;
        if(k==93)grade=.94;
        if(k==98)grade=1.37;
        float pores=1.+.073*(n(618.*local)-.5);
        vec3 enamel=dark*(.746+key*1.038)+cold*(.022*sky+.04*strip);
        enamel+=tint16*(.081*lightcard*(.65+.35*key)+.151*glint+.087*rim);
        enamel*=grade*pores;
        if(k==91||k==93||k==92){
            float facet=smoothstep(.302,.352,Ns.y-.17*Ns.x)*(1.-smoothstep(.566,.596,Ns.y-.21*Ns.x));
            float narrow=bell((Ns.x+.532-.07*Ns.y)/.079);
            if(val==1.)enamel+=tint16*(.061*facet+.038*narrow)*smoothstep(.16,.58,face);
            else enamel+=vec3(.989,.879,.816)*(.041*facet+.05*narrow)*smoothstep(.22,.51,face);
            if(k==92)enamel+=.107*tint16*(.34+.66*key);
        }
        if(k==94){
            float sheen=val>.5?pow(sat(cos(val*.899-.74+1.15*Ns.x+.42*cameraDir.z)),4.):0.;
            enamel=dark*.822+tint16*(.013*sky+.119*sheen+.014*lightcard+.046*rim);
        }
        float ramp16=tech.x;
        float intro16=1.-step(263.,source);
        if(intro16>.5)ramp16=smoothstep(5.3,19.6,source);
        float energy=ramp16;
        float limbScale=1.;
        float route16=0.;
        if(k==95||k==96){
            float t=-local.z;
            float s=(unit11<34)?-1.:1.;
            float angle=atan(local.x*s,-local.y);
            if(val<.5){
                energy*=.9+.16*sat(-local.z*12.);
            }else if(val<1.5){
                float q=t/.316;
                float a=.314+.141*cos(q*5.1)-.017*sin(q*15.);
                float width=.054+.081*bell((t-.155)/.059)+.64*bell((t-.087)/.043);
                route16=abs(angle-a);
                float fork=1.-smoothstep(width,width+.081,route16);
                fork=max(fork,(1.-smoothstep(.027,.061,abs(angle-a-1.286)))*.091);
                float rise=smoothstep(.012,.062,t)*(1.-smoothstep(.219,.289,t));
                limbScale=fork*rise;
                if(intro16>.5)energy=smoothstep(6.4+19.*t,18.+19.*t,source);
            }else if(val<2.5){
                float q=t/.28;
                float a=.474+.262*sin(4.1*q)-.119*q;
                float d=abs(angle-a);
                limbScale=(1.-smoothstep(.068,.132,d))*.718;
                limbScale*=smoothstep(.021,.059,t)*(1.-smoothstep(.23,.258,t));
                if(intro16>.5)energy=smoothstep(11.,23.,source);
            }else{
                limbScale=(val<4.1?.849:.672);
                if(intro16>.5)energy=smoothstep(12.3,23.4,source);
            }
            if(val>=4.)limbScale=1.01;
            if(val>=4.98&&val<=5.1)limbScale=1.17;
            if(val>5.1)limbScale=.559;
            if(val>=5.9){
                limbScale=val>6.4?1.89:(val<6.05?1.441:.762);
                if(source>=294.&&source<451.)energy=max(energy,.961);
            }
            if(val>.9&&val<1.5)limbScale*=1.-.143*sat(4.*abs(angle-.324));
            
            float level=limbScale*energy;
            if(val>2.5)level*=.906+.125*cos(91.*local.z);
            if(val<.5)level*=.805+.44*sat(s*local.x*8.-9.*local.z+.19);
            if(val>1.&&val<1.5)level*=.79+.27*sat(1.67-4.2*abs(angle-.41));
            if(val>6.1&&val<7.)level*=1.72;
            if(val>=4.29&&val<4.6)level*=.279+.622*sat(.3+3.21*abs(Nm.x));
            float core16=smoothstep(.339,.987,level);
            vec3 amber16=mix(vec3(1.711,.151,.003),vec3(3.212,1.232,.213),core16);
            vec3 power16=level*amber16*(.761+.23*key+.154*rim);
            if(shot==1529.||shot==1593.||shot==1652.||shot==1683.||shot==2862.||shot==2889.)power16*=1.64;
            enamel=enamel*.39+power16;
        }else{
            float cast16=0.;
            if(val==1.)cast16=bell((length(local.xz+vec2(.0,.012))-.062)/.013)*smoothstep(.032,.084,-local.y);
            if(val==2.)cast16=bell((local.z+.091)/.038);
            if(val>=4.)cast16=.21*bell((local.z+.104)/.013);
            enamel+=vec3(.178,.045,.002)*ramp16*cast16*(.127+rim+sky*.181);
        }
        if(k!=95&&k!=96)enamel+=tint16*(.201*pow(1.-face,5.))*smoothstep(-.77,-.12,Ns.y);
        if(source>=263.)enamel+=vec3(.158,.066,.019)*tech.x*(.36*key+.47*rim)*(.3+.72*sat(tech.y+status.z));
        if(k==91||k==93){
            float elbow16=bell((local.z+.248)/.015);
            float flute16=bell((local.z+.046)/.018);
            if(val==1.)enamel*=vec3(.66,.664,.689);
            float edge16=smoothstep(.514,.817,abs(Ns.x));
            if(val==2.)enamel+=tint16*(.077*edge16*flute16+.022*elbow16);
            if(val==3.)enamel+=tint16*(.061*edge16+.014*elbow16)*key;
            if(val>4.)enamel+=tint16*(.026*sat(Ns.x+.42)+.056*rim);
        }
        if(k==94)enamel+=vec3(.911,.461,.131)*.058*ramp16*rim;
        if(k!=96&&k!=95){
            float glow16=.0;
            float shoulder16=(unit11==30||unit11==39)?1.:0.;
            if(shoulder16>.5){
                float rr=length(local.xz+vec2(.0,.012));
                float back16=length(local.xz-vec2(.0,.012));
                glow16+=.25*bell((rr-.054)/.017)*smoothstep(.0,.081,-local.y);
                glow16+=1.31*bell(back16/.061)*smoothstep(.029,.086,local.y);
                glow16+=.42*bell((abs(local.x)-.098)/.014)*bell((local.z-.007)/.038);
            }else if(unit11==25||unit11==34){
                glow16+=.461*bell((local.z+.087)/.057)*smoothstep(.02,.073,-local.y);
            }
            enamel+=vec3(.673,.209,.031)*glow16*ramp16*(.1+.741*rim+.421*sky);
        }
        if(shot==4090.)enamel*=vec3(.136,.391,.484);
        col=vec4(enamel*clamp(status.x,.53,1.37),.845);
        surf=vec4(.5*N+.5,.36);return;
    }
