if(unit11==0 && (k==10||k==11) && shot==4127. && local.y<-.023){
    // Catch lights on beads of sweat attached to the head.
    for(int j=0;j<12;j++){
        float i=float(j);
        vec3 h=fract(sin(i*vec3(32.71,28.17,69.34)+1.)*608.1);
        float dy=.010*smoothstep(4127.+h.x*13.,4178.,source);
        vec2 ctr=vec2((.044+.029*h.y)*(mod(i,2.)<1.?1.:-1.),-.059+.158*h.x-dy);
        vec2 q=(local.xz-ctr)*vec2(1.,.68)/(.0013+.0017*h.z);
        float drop=1.-smoothstep(.72,1.18,length(q));
        c=mix(c,c*.54+vec3(.6,.49,.35)*bell(length(q+vec2(-.27,.35))*1.68),drop);
    }
    float x=abs(local.x);
    float hatch=bell((x-.044)*50.)*bell((local.z+.026)*143.);
    c*=1.-.31*hatch*(.63+.37*sin(x*1950.+local.z*754.));
}
