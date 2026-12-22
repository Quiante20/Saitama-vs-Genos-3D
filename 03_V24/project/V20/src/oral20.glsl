// Evaluate the animated aperture at actual skin fragments in the head's rest coordinates.
    if((unit11==0||unit11==22)&&(k==10||k==11)&&local.y<-.042&&local.z<-.030){
        bool g19=unit11==22;
        vec4 a19=g19?jawG19:jawS19;
        vec4 b19=g19?lipG19:lipS19;
        float speak19=clamp(a19.x,0.,1.38), tight19=clamp(a19.y,0.,1.);
        bool scream19=!g19&&shot==4127.;
        float width19=(g19?18.1:9.8)*(1.+(g19?.137:.44)*speak19+.135*tight19+.19*a19.z-.27*a19.w+.065*b19.y+.064*b19.z);
        if(scream19)width19*=1.85;
        float x19=local.x*1000./max(5.,width19);
        float u19=min(1.,abs(x19)),sq19=u19*u19;
        float arc19=sqrt(max(0.,1.-sq19));
        float mid19=(g19?-64.8:-61.25)-.72*sq19+(5.3*a19.z-.47*tight19)*sq19+1.56*b19.x*x19
                    +arc19*(-2.61*speak19+.26*tight19+.78*b19.z-.57*a19.w+.31*b19.y)
                    +tight19*.62*(x19+sin(x19*4.2))*arc19;
        float open19=max(.64,.91+6.92*speak19+3.1*tight19+1.39*a19.w-.52*b19.y+.65*b19.z);
        if(scream19){open19*=2.55;mid19-=4.7;}
        if(g19 && (shot==4286. || shot==4520.)){
            open19*=.76; arc19=pow(arc19,.57);
            mid19-=1.55*sq19-.39*arc19-.36*x19;
            open19*=1.-.132*sq19+.06*x19;
            mid19+=.26*cos(3.4*x19)*speak19;
        }
        if(!g19 && scream19){open19*=1.06;arc19=pow(arc19,.83);mid19-=1.2;}
        float half19=open19*arc19;
        float v19=local.z*1000.-mid19;
        float dist19=max(abs(v19)-half19,(abs(x19)-1.)*width19);
        float aa19=clamp(fwidth(v19)*.53,.10,1.35);
        float alpha19=1.-smoothstep(-aa19,aa19,dist19);
        float y19=clamp(v19/max(.1,half19),-1.,1.);
        float teeth19=clamp(b19.w,0.,1.);
        float white19=smoothstep(.24,.69,teeth19)*(1.-.76*smoothstep(.23,.50,speak19));
        float gap19=abs(y19+.065-.13*sin(2.7*x19));
        float enamel19=max(white19,max(.84*smoothstep(.51-.72*teeth19+.69*speak19,.63-.72*teeth19+.69*speak19,y19)*sat(speak19*3.+teeth19),
                           teeth19*(1.-smoothstep(-.71+.223*teeth19,-.59+.224*teeth19,y19))));
        vec3 interior19=mix(vec3(.023,.003,.008),vec3(.29,.042,.059),1.-smoothstep(-.81,-.11,y19));
        vec3 tooth19=mix(vec3(.35,.24,.19),vec3(.95,.83,.70),sat(.62+.53*y19))*(1.-.26*sq19*sq19);
        if(scream19){
            interior19+=vec3(.37,.058,.075)*bell((y19+.53)*5.)*bell(x19*1.4);
            enamel19=max(smoothstep(.36+.265*sq19,.42+.32*sq19,y19),.89*(1.-smoothstep(-.74-.13*sq19,-.61-.13*sq19,y19)));
            tooth19=vec3(.92,.85,.72);white19=0.;
        }
        if(g19 && (shot==4286. || shot==4520. || shot==182. || shot==3855. || shot==3461. || shot==3316.)){
            float release20=smoothstep(.11,.38,speak19);
            float depth20=1.-smoothstep(.48,.98,abs(y19));
            float upper20=smoothstep(.32+.16*sq19,.43+.15*sq19,y19);
            float lower20=1.-smoothstep(-.58-.10*sq19,-.43-.08*sq19,y19);
            enamel19=mix(enamel19,max(upper20,1.16*lower20)*min(1.,.23+teeth19*1.11),release20);
            white19*=1.-release20;
            interior19=mix(interior19,vec3(.067,.014,.013),.49*depth20);
            tooth19*=1.085;
        }
        if(!g19 && source>=3196. && source<3256. || !g19 && source>=5132. && source<5183.){
            interior19=mix(interior19,vec3(.37,.168,.102),.72);
            enamel19*=.25;
        }
        vec3 oral19=mix(interior19,tooth19*mix(1.,.21+.79*smoothstep(.03,.15,gap19),white19),enamel19);
        float line19=1.-smoothstep(.28,.86,-dist19);
        oral19=mix(oral19,vec3(.026,.005,.009),line19);
        oral19*=clamp(.47+.56*dot(c,vec3(.3,.59,.11)),.36,1.07);
        if(g19){
            float crease19=bell((v19+open19+5.69-.69*sq19)*1.94)*bell(x19*3.25);
            c*=1.-.57*crease19;
        }
        c=mix(c,oral19,alpha19);
    }
    if(k==12 && (unit11==0||unit11==22)){
       float close20=unit11==0?expressA.y:expressB.y;
       c=mix(c,vec3(.034,.018,.022),smoothstep(.57,.79,close20));
    }
