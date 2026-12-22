
// Film-space optical emission. Origins are projected from the moving iris, every shutter sample.
vec3 fx24(vec3 c,vec2 p){
 float t=source;
 if(shot!=297.&&shot!=363.&&shot!=395.&&shot!=428.&&shot!=1829.&&shot!=815.&&shot!=886.)return c;
 vec4 material=texture(colors,uv);
 bool actor24=material.a>.35;
 if(shot==815.||shot==886.){
   bool close24=shot==886.;
   float live=close24?1.:(1.-smoothstep(827.7,831.,t));
   if(live<=.0)return c;
   for(int j=0;j<2;j++){
     vec2 port=close24?loc7(27,vec3(0.,0.,-.064)):loc7(j==0?30:39,vec3(0.,.057,.014));
     float build=smoothstep(886.,891.,t);
     if(!close24){
        // Both vanes become visible on the outside shoulder as the knee rises.
        vec2 root24=loc7(30,vec3(.0,.021,.0));
        port=mix(port,root24+vec2(float(j)*.028,.0),smoothstep(816.,823.,t));
     }
     vec2 ray24=close24?normalize(vec2(-1.,mix(j==0?1.19:.281,.55,build)-.13*smoothstep(892.,906.,t))):normalize(vec2(j==0?-.326:-.162,-1.));
     vec2 u=p-port;
     float h=dot(u,ray24),x=dot(u,vec2(ray24.y,-ray24.x));
     float age=smoothstep(819.,827.,t);
     float v=fb(vec3(x*38.,h*7.-t*.27,float(j)+.37*t));
     float len24=close24?.356+1.0*smoothstep(886.,892.,t):mix(1.19,j==0?.554:.47,age)*live;
     float y=sat(h/len24);
     float rad=close24?.026+(.135+.52*build)*pow(y,.736):(.019+.045*sin(y*3.14))*(1.-age*pow(y,2.37))*(1.-.465*age);
     float d=abs(x)/max(.003,rad)+.133*(.5-v);
     float tip24=close24?y+.42*(1.-build)*d*d:y;
     float plume=(1.-smoothstep(.929,1.051,d))*smoothstep(-.019,.019,h)*(1.-smoothstep(.9,1.021,tip24+.081*(v-.46)));
     if(!close24&&actor24&&length(u)>.054)plume*=.063;
     float glow=bell(d*.67)*smoothstep(-.02,.11,h)*(1.-smoothstep(.84,1.1,y));
     vec3 flame=mix(vec3(1.09,.672,.04),vec3(1.2,1.12,.823),smoothstep(.11,.74,1.-d+.27*v)*(1.-.73*y));
     if(close24){
        float rays=fb(vec3(atan(x,max(.001,h))*67.,h*3.-t*.23,t*.074));
        flame+=vec3(.131,.218,.306)*(1.-smoothstep(.29,.94,d));
        flame*=.923+.173*rays-.173*smoothstep(.651,.876,rays);
     }
     c+=vec3(.54,.27,.06)*live*(glow*(actor24?.13:.54)+1.65*bell(length(u)/.069));
     c=mix(c,flame,live*plume);
   }
   return c;
 }

 if(shot==297.||shot==363.){
   if(t<326.55||t>=384.)return c;
   float ignition=smoothstep(326.55,327.1,t);
   float rise=smoothstep(329.,352.,t), hot=smoothstep(344.,359.,t),blast=smoothstep(376.,384.,t);
   if(!actor24)c*=mix(vec3(1.),vec3(.53,.36,.29),rise);
   else c+=rise*vec3(.32,.19,.038)*smoothstep(.31,.68,c.r);
   for(int i=0;i<2;i++){
     vec2 a=loc7(i==0?39:30,vec3(0.,.104,.01));
     vec2 u=p-a;
     float tilt=i==0?.157-.103*rise:.313-.049*rise;
     vec2 forward=normalize(vec2(tilt,1.));
     float h=dot(forward,u),x=dot(vec2(forward.y,-forward.x),u);
     float tip=max(.0,h);
     float wide=mix(.022,.079,rise)+.012*hot;
     float rad=wide*(1.+tip*(.26+.56*rise+2.5*blast))+.072*blast;
     vec3 field=vec3(x*29.,h*5.-t*.35,t*.139+float(i)*32.);
     float noise24=fb(field),curl=fb(field*2.17+noise24);
     float v=.67*noise24+.33*curl;
     float d=abs(x+.006*hot*(curl-.5))/rad+(.047+.51*hot)*(v-.5);
     float open24=smoothstep(-.004,.023,h)*ignition;
     float size24=.039+rise*.025+blast*.035;
     float base=length(u*vec2(.85,1.06))/size24;
     float halo=bell(d*.63)*open24;
     float edge=1.-smoothstep(.96-.093*hot,1.018+.22*hot,d);
     float white=1.-smoothstep(.086,.222,abs(d)+.17*(noise24-.55));
     vec3 flame=mix(vec3(1.05,.57,.145),vec3(1.1,.29,.034),rise);
     flame=mix(flame,vec3(1.14,.867,.179),(.36+.69*rise)*(1.-smoothstep(.32,.98,d))*(.74+.48*v));
     flame=mix(flame,vec3(1.28,1.14,.827),white*hot*smoothstep(.15,.43,v));
     c+=vec3(.52,.151,.047)*halo*(.43+rise);
     c=mix(c,flame,edge*open24);
     c+=ignition*(vec3(.41,.31,.62)*bell(base*.58)+vec3(.56,.28,.063)*rise*bell(base*.31));
     c=mix(c,vec3(1.15,1.126,1.29),ignition*(1.-smoothstep(.53,1.18,base)));
     float press=smoothstep(352.4,354.6,t);
     vec2 rel=u-forward*(.017+.119*press);
     float ring=length(vec2(rel.x,(rel.y-.13*rel.x)*1.46))-.061-.32*press;
     c+=vec3(.84,.88,1.)*window(t,352.2,353.,355.,357.4)*(.66*bell(ring/.0025)+.086*bell(ring/.012));
     float rad2=smoothstep(379.,384.,t);
     float a2=length(vec2(x,(h-.19-.31*rad2)*2.81))-.041-.237*rad2;
     c+=vec3(1.2,1.,.74)*window(t,379.,380.,383.5,384.)*bell(a2/.024);
   }
   if(abs(material.a-.833)<.005&&t>355.4){
      float f24=abs(dot(texture(normalBuffer,uv).xyz*2.-1.,basis[2]));
      c=vec3(1.04,.956,.813)*(.94+.06*f24);
   }
   if(t>355.)c=grit9(c,p,(t-356.)*.042,118.3,29,.96*window(t,355.,357.,381.,384.),vec2(.32,1.42),.78);
 }else if(shot==1829.&&t<1873.5){
   for(int i=0;i<2;i++){
     vec2 q=p-loc7(i==0?30:39,vec3(0.,.099,.01));
     float h=q.y/(.255+.015*sin(t*.47+float(i)*2.));
     float n24=fb(vec3(q.x*43.,h*3.2-.41*t,t*.13));
     float d=abs(q.x+q.y*(i==0?.31:.067)+.01*(n24-.5))/(.02+.022*sin(3.14*sat(h)));
     float mask=smoothstep(-.03,.068,h)*(1.-smoothstep(.71,1.09,h+.29*(n24-.47)));
     if(!actor24)c+=mask*vec3(1.,.47,.11)*(.33*bell(.52*d)+.73*bell(d));
     c+=vec3(1.,.85,.64)*mask*bell(1.38*d)*(1.-smoothstep(.07,.71,h))*(actor24?.29:.96);
   }
 }else if(shot==395.||shot==428.){
    vec2 q=p+vec2(.027,.207);q.y-=q.x*.104;
    float radius=length(q),a=atan(q.y,q.x);
    float theta=fb(vec3(a*21.,radius*4.-t*.24,t*.041));
    float pulse24=window(t,419.,422.,426.,431.);
    float progress=sat((t-419.)/10.);
    float r=.109+.72*progress;
    float delta=radius-r-(theta-.45)*.103;
    float above=smoothstep(-.029,.017,q.y);
    float front=bell(delta/.056)+.59*bell(delta/.022);
    if(!actor24){
      c*=1.-.49*pulse24*above*bell((delta-.116)/.083);
      c+=vec3(1.21,.97,.578)*above*front*pulse24;
      float R=.69+.14*smoothstep(431.,441.,t);
      float dark=window(t,424.,429.,441.,444.);
      c*=1.-dark*.54*smoothstep(R+.018,R+.13,radius);
      c+=vec3(.67,.61,.41)*dark*bell((radius-R-.016*(theta-.5))/.028)*above;
      if(t>416.45&&t<442.){
        vec2 head=loc7(22,vec3(.0));
        float launch=window(t,416.48,417.,441.6,442.);
        float rush=smoothstep(432.,439.,t),near=smoothstep(439.,440.8,t);
        vec2 center=head+vec2(-.003+.029*rush,-.006-.026*rush+.045*near);
        vec2 tail=p-center;
        tail.y-=.216*tail.x;
        vec2 z=tail/vec2(1.35,1.);
        float w=.093+.061*rush+.205*near+.048*bell((t-418.)/2.7);
        float ang=atan(z.y,z.x);
        float spoke=fb(vec3(ang*22.,length(z)*3.-t*.151,t*.13));
        float grain=fb(vec3(tail*19.,t*.157));
        float l=length(z)/w;
        float d=l-.92-.64*(grain-.52)-1.06*max(.0,spoke-.465);
        float shock=(1.-smoothstep(-.23,.071,d))+.61*bell(d/.139);
        float rim24=bell((d-.12)/.36);
        float drag=window(t,423.,428.,436.,440.);
        vec2 dirt=p-vec2(.019-.18*rush,-.205);
        float plume=length(dirt/vec2(.261,.096))+.79*(grain-.54);
        float groundDust=drag*(1.-smoothstep(.63,1.18,plume));
        c=mix(c,vec3(.26,.079,.027)+.23*grain,groundDust*.93);
        float air=bell((l-1.21-.56*(grain-.5))/.47);
        c*=1.-.32*launch*air*(1.-.73*near)*(.4+.6*smoothstep(418.,423.,t));
        c+=vec3(.41,.38,.32)*bell((l-1.19-.43*(grain-.5))/.042)*smoothstep(.31,.62,spoke);
        c=mix(c,vec3(1.11,1.08,1.105),launch*sat(shock+.09*rim24));
        c+=launch*vec3(.461,.363,.318)*(.48*bell(l*.64)+rim24*.21);
        c+=vec3(.8,.71,.66)*launch*bell(q.y/.023)*bell(q.x/.716)*(1.-groundDust);
      }
    }else if(t>416.5&&t<442.){
       vec3 N=texture(normalBuffer,uv).xyz*2.-1.;
       float rim=pow(1.-sat(abs(dot(N,basis[2]))),3.);
       c+=vec3(1.,.881,.683)*rim*.63;
    }
 }
 return c;
}
