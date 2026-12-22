"""Excise the old straight arcs; retain the emissive spill for the lens pass."""
def patch(shader):
    for old, new in (
        ("*e*(.873+burst*1.73);", "*e*.052;"),
        ("vec3(2.945,2.201,5.821)*e;", "vec3(2.945,2.201,5.821)*e*.038;"),
        ("if(t>=1880.5)for(int j=0;j<6;j++){", "if(false)for(int j=0;j<6;j++){"),
        ("if(t<671.){", "if(t<666.){"),
        ("c+=vec3(.527,.919,3.982)*flash7(", "c+=vec3(.027,.049,.182)*flash7("),
        ("if(gate>.0)c+=vec3(1.82,2.29,6.75)*gate*flash7(", "if(false)c+=vec3(1.82,2.29,6.75)*gate*flash7("),
        ("if(spark>.0)for(int k=0;k<3;k++){","if(false)for(int k=0;k<3;k++){"),
        ("*flow*f*(.274+blow);","*flow*f*(.274+blow)*.12;"),
        ("vec3(4.,.957,.014)*bell(length(vec2(x*.49,y-.247))/.127)*blow;", "vec3(1.1,.167,.004)*bell(length(vec2(x*.49,y-.247))/.127)*blow;"),
        ("vec3(6.22,2.43,.118)*jet*pulse9;", "vec3(1.2,.31,.018)*jet*pulse9;"),
        ("float blast=window(t,690.,699.,706.,710.);","float blast=0.;"),
    ):
        if shader.count(old)!=1:
            raise ValueError(f"Unexpected source in arc13: {old}")
        shader=shader.replace(old,new,1)
    return shader
