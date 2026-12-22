// Remaining low dust at the next cut. Wind carries it past the far leg.
vec3 wake23(vec3 color,vec2 p,vec3 rd,float dist){
    if(source<105.99||source>=154.)return color;
    float t=(source-106.)/30.;
    float opt=0.,l=0.;
    for(int i=0;i<11;i++){
        float z=.15+.102*float(i);
        if(z>dist)break;
        vec3 pt=eye+rd*z;
        float k=fb(vec3(pt.xy*7.1-vec2(.92*t,.58*t),pt.z*7.3-1.12*t));
        float b=rock(vec3(pt.xy*13.7-vec2(.81*t,.47*t),pt.z*13.4-1.78*t));
        float ht=.72+.13*smoothstep(.05,.49,p.x)+.115*t+.46*(k-.49)+.12*(b-.5);
        float right=bell((p.x-.59-.21*t+.19*(k-.5))/.34);
        float left=bell((p.x+.45+.26*t-.23*(k-.5))/.20);
        float a=(right+.26*left)*smoothstep(-.07,.14,ht-pt.z)*smoothstep(.35,.64,k+.44*(b-.47));
        if(pt.z<.15)continue;
        opt+=a;l+=k*a;
    }
    float alpha=(1.-exp(-.62*opt))*(1.-smoothstep(.0,1.32,t));
    return mix(color,vec3(.965,.902,.812)*(.68+.47*l/max(.001,opt)),alpha);
}
