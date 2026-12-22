in vec3 pos,normal,pigment;
in float kind,value,joint;
out vec3 world,nor,tint,local;
uniform mat4 pastVP,pastJoint[74];
out vec4 pastClip;
out float id,val;
flat out int unit11;
flat out int character;
uniform sampler2D silk;
uniform int vertexOffset;
uniform vec4 drive[222];
layout(std430,binding=4) readonly buffer Displacements {uint fields[];};
void deform(inout vec3 p,inout vec3 N,int j){
    int offset=36*(gl_VertexID+(j<22?0:vertexOffset));
    for(int u=0;u<12;u++){
        float a=drive[3*j+u/4][u%4];
        if(abs(a)<.00001)continue;
        int start=offset+u*3;
        vec2 ab=unpackHalf2x16(fields[start]);
        vec2 cd=unpackHalf2x16(fields[start+1]);
        vec2 ef=unpackHalf2x16(fields[start+2]);
        p+=a*vec3(ab,cd.x);N+=a*vec3(cd.y,ef);
    }
    N=normalize(N);
}
vec3 cloth(float x,float u){
    vec2 st=(vec2(x*.5+.5,u)*32.+.5)/33.;
    return textureLod(silk,st,0.).xyz;
}
void main(){
    unit11=int(joint+.1);
    pastClip=vec4(.0);
    tint=pigment;id=kind;val=value;world=pos;local=pos;nor=normal;character=-1;
    if(joint< -2.5) {
        // Each stone is a closed faceted prism on a radial hinge, with delayed lift.
        float a=pigment.x;float row=pigment.y;float seed=pigment.z;
        float scale=1.;
        float k=source-910.;
        if(shot==2058.||shot==2069.){k=(source-2058.)*1.67;scale=.414;}
        if(shot==2351.){k=source-2347.;scale=.568;}
        float life=max(0.,k/30.-row*.136-.091*seed);
        float pull=smoothstep(.0,.274,life)*(.5+.81*seed);
        float th=-pull*(.913+.17*sin(a*81.))+.186*sin(k*.211+a)*bell((life-.263)/.251);
        mat2 tilt=mat2(cos(th),sin(th),-sin(th),cos(th));
        world.xz=tilt*world.xz;nor.xz=tilt*nor.xz;
        world.x+=1.482+row*1.44+.38*pull+.28*(seed-.53);
        world.z+=-.227+1.191*pull+.876*bell((life-.297)/.237)+pull*(.739*seed-.32)*sin(33.*seed+a*7.);
        mat2 twist=mat2(cos(a),sin(a),-sin(a),cos(a));
        world.xy=twist*world.xy;nor.xy=twist*nor.xy;
        world*=scale;
        if(shot==941.)world.z*=.604;
        if(shot==2351.){
            world.xz=vec2(-world.z-.786,world.x+1.691);
            nor.xz=vec2(-nor.z,nor.x);
        }
    }else if(joint< -1.5) {
        float r=launch.w;
        float t=age-.237*pigment.z-.378*fract(pigment.y*56.);
        if(t<.0){gl_Position=vec4(2,2,2,1);return;}
        float phi=6.28*pigment.x;
        float fraction=fract(78.67*pigment.x+.84*pigment.z);
        float z=1.77+5.4*pigment.z;
        float l=min(2.*z/9.8,t);
        float q=(.17+l*(1.66+5.09*fraction))*r;
        float v=23.*l*pigment.y;
        mat2 R=mat2(cos(v),sin(v),-sin(v),cos(v));
        world*=r*(.32+.589*pigment.y);
        world.xz=R*world.xz;nor.xz=R*nor.xz;
        world+=launch.xyz+vec3(q*cos(phi),q*sin(phi),r*(.062+max(.0,t*(z-4.905*t))));
        // The contact blast kicks debris up and to camera right, clear of the toe.
        if(shot==72.){
            world+=basis*vec3(.166,.083,0.)*smoothstep(.004,.176,t);
            if(dot(vec3(q*cos(phi),q*sin(phi),r*(.062+max(.0,t*(z-4.905*t))))+basis*vec3(.166,.083,0.)*smoothstep(.004,.176,t),basis[2])>-.113){gl_Position=vec4(2.,2.,2.,1.);return;}
        }
        if(shot==2178.||shot==2260.){
            float since=(source-2185.-pigment.y*16.)*.041;
            float hit=fract(max(0.,since)+.435*pigment.x);
            float z0=-1.7-3.28*pigment.z;
            float sel=step(.61,pigment.y)*smoothstep(-.423,.074,since);
            if(shot==2260.)sel=1.96*step(.483,pigment.y);else sel*=1.46;
            world=pos*sel*(.247+.699*fraction)*(.47+.529*hit);
            world.xz=R*world.xz;
            if(sel<.001){gl_Position=vec4(2.,2.,2.,1.);return;}
            vec2 span=vec2(36.,20.25)/focal*(-z0);
            vec2 center=vec2(.93-fract(.681*pigment.x+hit)*1.86,.71-1.41*fraction+.16*sin(phi+hit*4.71));
            world=eye+basis*(world+vec3(span*center,z0));
            nor=basis*nor;val*=.125;id=62.;
        }
        if(shot==1886.){
            // Projected ejecta. Centre depths, scale, spin and ballistic phase
            // are assigned per rock, not per vertex, so each hull stays rigid.
            float seed=fract(376.529*pigment.x+7.57*pigment.z);
            float seq=(source-1885.)/30.;
            float spread=1.89*(pigment.y-.5);
            float vz=1.31+2.62*fraction-.34*abs(spread);
            float life=seq+.151-.146*seed;
            float height=-.485+vz*life-4.63*life*life;
            if(fract(53.692*pigment.z)<.38){gl_Position=vec4(2.,2.,2.,1.);return;}
            float z0=-(1.87+6.37*pigment.z);
            float xi=spread*(.609+.681*life)+height*.13;
            vec2 span=vec2(36.,20.25)/focal*(-z0);
            vec2 k=vec2(xi,height+.126*xi+.119*sin(44.*pigment.x));
            float rot=phi+life*(1.94+4.81*pigment.x);
            mat2 rw=mat2(cos(rot),sin(rot),-sin(rot),cos(rot));
            world=pos*(1.04+1.37*seed+13.6*pow(seed,6.))*.21*span.y;world.xy=rw*world.xy;world.xz=R*world.xz;
            world=eye+basis*(world+vec3(span*k,z0));
            nor=normal;nor.xy=rw*nor.xy;nor.xz=R*nor.xz;id=64.;nor=basis*nor;
        }
        if(shot==4950.){
            float k=fract(11.91*pigment.z+.31*pigment.y);
            float trail=(.327+1.813*k)*q+3.351*t;
            float width=(.084+.325*k)*trail;
            world.x=trail+.581*world.x;
            world.y=.477*world.y+sign(sin(phi))*width;
            world.z*=.39+.63*fract(12.4*k);
        }
    }else if(joint>=0.){
        int a=int(joint+.1);
        int b=a%22;
        character=min(1,a/22);if(a>=44)b=24;
        mat4 M=joints[a];
        if(M[3].w==.0){gl_Position=vec4(2.,2.,2.,1.);return;}
        vec3 p=pos;vec3 N=normal;
        if((shot==3999.||shot==4051.)&&character==0){
            if(a==21||(a==1&&kind!=10.&&kind!=34.)||(a==2&&kind!=34.)||((a==4||a==13)&&kind==39.)){
                gl_Position=vec4(2.,2.,2.,1.);return;
            }
        }
        if(shot==3999.&&character==0){
            if((a==4||a==13)&&kind==38.){
                float len11=length(p.xy);
                float radius11=.042-.010*smoothstep(.085,.246,-p.z);
                p.xy*=radius11/max(.00001,len11);
            }
            if(a==5||a==14)p.xy*=.89;
        }
        if(shot==4051.&&a==1&&kind==10.){
            float base=smoothstep(.102,.232,-p.z);
            p.xy*=1.+base*vec2(.52,.62);
        }
        if(b==1 && kind==32.0 && p.z<-.09){
           p.x*=1.03;
           p.z+=.018;
        }
        if(a<44 && b!=21)deform(p,N,a);
        if(shot==3743.&&a==1&&(kind==32.||kind==36.||kind==26.)){
            float drape=smoothstep(.069,.245,abs(pos.x));
            bool snap16=(kind==36.||kind==26.)&&abs(pos.x)>.069;
            p.z-=snap16?.022:.049*drape;
            if(abs(pos.x)>.07&&!snap16)p.x*=1.-.045*drape;
        }
        if(shot==4127.&&a==4&&kind==39.)p.xy*=.88;
        if(b==0){
            float ax=abs(p.x);
            // Project the oral ribbon clear of the vertical lip relief at high vowels.
            if(kind==42.)p.y-=.00112+.00065*abs(tint.x);
            if(shot==4051.&&character==0&&kind==42.)p.y+=.018;
            if(character==0 && shot==4127. && kind==10.){
                // Flashback: scowl through the inner brow and a scooped lower orbit.
                float front9=smoothstep(.053,.071,-p.y);
                float frown9=bell((ax-.0105-.243*(p.z-.026))*191.)*bell((p.z-.034)*54.);
                float bag9=bell((ax-.034)*64.)*bell((p.z+.018-.179*(ax-.026))*190.);
                float shock9=.88+.12*sin(.48*source);
                tint*=1.-front9*(.46*frown9+.31*bag9)*shock9;
                p.y+=front9*(.00103*bag9-.00164*frown9);
            }
            if(character==0&&shot==4127.&&kind==42.){
                p.x*=1.85;
                p.y+=.002*abs(tint.x);
                p.z+=.003*(1.-tint.x*tint.x)*tint.y;
                p.z=-.073+(p.z+.066)*2.711;
                p.y-=.00773;
            }
            if(shot==4127.&&character==0&&kind==15.){
                if(abs(pos.x)>.0117 && pos.z>.012){p.z+=.0168-.501*abs(p.x);p.y-=.0031;}
                if(abs(pos.x)<.012){p.y-=.00067;}
            }
            if(kind==17.||kind==18.||kind==19.){
                float swept=window(source,4920.,4928.,4950.,4951.)+.861*window(source,4938.,4944.,5092.,5128.)+
                           .91*window(source,2950.,3038.,3121.,3181.)+.72*window(source,5266.,5267.,5282.,5356.);
                swept=min(1.,swept);
                float wi=tech.w*(.5+.5*sin(14.7*tm+p.x*55.+p.y*44.));
                float t=smoothstep(.058,.106,length(vec3(p.x,p.y*.932,p.z*.887)));
                float toss=.0;
                if(shot==2178.)toss=.008*sin(1.07*source+83.*p.x+31.*p.z);
                if(shot==4609.)toss=.017*window(source,4612.,4618.,4623.,4639.);
                if(shot==4895.)toss=.019*bell((source-4926.)*.331)-.009*bell((source-4933.)*.38);
                // Light at the ends, anchored at the roots. Staggered locks catch up after the blast.
                float fringe9=smoothstep(.060,.101,-pos.y)*(1.-smoothstep(.043,.116,pos.z));
                float recoil9=window(source,5266.,5268.,5282.,5354.+6.*sin(52.*pos.x));
                float curl9=sin(49.*pos.x+22.*pos.z+tm*8.6);
                float fan9=.31+.57*smoothstep(.011,.046,abs(pos.x));
                swept*=1.-fringe9*recoil9*(1.-fan9);
                float fall=t*(.0061*wi+.045*swept+toss);
                p.x+=.0066*fringe9*(.28*wi+recoil9)*curl9;
                p.z+=.0045*fringe9*recoil9*curl9;
                p.x+=t*toss*.415;
                // Leading locks pivot up and out of the brow before the crown streams back.
                float halo9=recoil9*smoothstep(.032,.094,-pos.y);
                p.y+=fall*(.46+.8*(1.-smoothstep(-.084,.124,p.y)))*(1.-.91*halo9);
                p.y-=.005*halo9*fringe9;
                p.z+=halo9*fringe9*(.009+.009*curl9);
                p.x+=halo9*fringe9*(.009*sin(78.*pos.x)+.005*curl9);
                p.z+=fall*(.21-.74*sign(p.y))+.0041*t*wi;
                p.x*=1.+.047*wi*t+.233*swept*t;
                p.z+=.017*swept*t;
                if(halo9>.0){
                    vec2 cap9=vec2(p.x/.083,(p.z-.026)/.116);
                    float brow9=-.101*sqrt(max(.0,1.-dot(cap9,cap9)));
                    p.y=mix(p.y,min(p.y,brow9),smoothstep(.01,.52,halo9));
                }
                if(shot==2411.)p.z+=fringe9*(.012+.011*bell((abs(p.x)-.034)*67.));
                if(shot==535.||shot==4286.||shot==4520.||shot==4641.||shot==3316.){
                    float fringe=smoothstep(.058,.111,-p.y)*(1.-smoothstep(.036,.083,p.z));
                    p.z-=.008*fringe*(.761+.239*sin(p.x*87.));
                    p.y-=.004*fringe;
                }
            }
        }
        if(b==21){
            p=cloth(pos.x,pos.y);
            N=normalize(cross(cloth(pos.x+.044,pos.y)-cloth(pos.x-.044,pos.y),cloth(pos.x,pos.y+.022)-cloth(pos.x,pos.y-.022)));
        }
        world=(M*vec4(p,1.)).xyz;
        if(b==21)world.z=max(.047+.022*sin(world.x*18.)+.029*pos.y,world.z);
        nor=mat3(M)*N;
        if(pastJoint[a][3].w>.0)pastClip=pastVP*pastJoint[a]*vec4(p,1.);
        if(b==1&&(kind==31.||kind==34.)&&pos.z<-.489&&joints[a+1][3].w>.5){
            float w16=smoothstep(.489,.607,-pos.z);
            vec4 waist16=vec4(p.xy,p.z+.706,1.);
            world=mix(world,(joints[a+1]*waist16).xyz,w16);
            nor=normalize(mix(nor,mat3(joints[a+1])*N,w16));
            pastClip=mix(pastClip,pastVP*pastJoint[a+1]*waist16,w16);
        }
    }
    if(joint> -1.5&&joint<0.)pastClip=pastVP*vec4(world,1.);
    gl_Position=mvp*vec4(world,1.);
    if(shot==2178.&&joint>=0.&&gl_Position.w>.051){
        int bone=int(joint+.5);
        int base10=bone<34?25:34;
        // Follow a curved motion plane rather than scaling across the image.
        if(bone>=base10&&bone<=base10+2){
            vec4 a=mvp*joints[base10+2]*vec4(0.,0.,-.09,1.);
            vec4 b=mvp*joints[base10+1]*vec4(0.,0.,0.,1.);
            float length10=length(joints[base10+2][3].xyz-joints[base10][3].xyz);
            float push10=smoothstep(.558,1.08,length10);
            vec2 dir10=normalize(a.xy/max(.097,a.w)-b.xy/max(.097,b.w)+vec2(.001));
            float local10=bone==base10?0.:(bone==base10+1?clamp(-pos.z/.283,0.,1.):1.);
            float band10=gl_Position.y/gl_Position.w-.32*gl_Position.x/gl_Position.w*dir10.y;
            float ink10=.55*sin(157.04*band10+7.24*source)+.27*sin(61.46*band10-2.49*source);
            float push=local10*(.161+.083*ink10)*push10;
            gl_Position.xy+=gl_Position.w*(dir10*push+vec2(dir10.y,-dir10.x)*.096*push10*local10*(1.-local10)*4.);
        }
    }
    if(shot==4520.||shot==4566.){
        if(joint>=0.&&joint<22.){
            float streak=window(source,4563.41,4565.42,4566.4,4568.7);
            float b=gl_Position.y/max(.085,gl_Position.w);
            gl_Position.x+=gl_Position.w*streak*(.09*sin(b*112.+source*2.47)+.05*sin(b*198.-source*1.81)+.34*(b+.294));
        }
    }
    if(shot==1902. && joint>=0.){
        float k=window(source,1904.,1906.,1910.,1914.)*.17;
        float h=gl_Position.y/max(.02,gl_Position.w);
        float w1=.032*sin(h*72.+source*3.)+.017*sin(h*163.-source*1.9);
        gl_Position.x+=gl_Position.w*k*(w1-.034);
    }
}
