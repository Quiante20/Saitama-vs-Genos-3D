
        // Deploy the six existing rear iris panels, hinged on the inner ring.
        if((a==30||a==39)&&kind==91.&&source>355.&&source<385.){
           vec3 axis=vec3(0.,.997875,-.06516);
           vec3 rel=pos-vec3(0.,.069,.012);
           float h=dot(rel,axis);
           vec3 direction=rel-axis*h;
           float r=length(direction);
           if(h>.0205&&h<.0302&&r>.0318&&r<.0482){
              val=124.;float length24=(r-.032)*smoothstep(355.5,361.,source);
              float spread24=smoothstep(365.,381.,source);
              float phi=atan(-direction.z,direction.x);
              float part=(floor((phi+.014)/1.04719755)+.445)*1.04719755;
              vec3 mid=vec3(cos(part),-.06516*sin(part),-.997875*sin(part));
              p+=length24*(axis*(7.55-4.8*spread24)+mid*(.36+4.15*spread24));
              p+=(mid*r-direction)*smoothstep(355.5,361.,source)*.36;
           }
        }
