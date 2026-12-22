"""Remove the old homogeneous smoke where contour-shaded dust is now drawn."""
def patch(shader):
    a=shader.index("    if(shot==4895.&&t>4920.){")
    b=shader.index("    if(shot==2178.&&bg){",a)
    shader=shader[:a]+shader[b:]
    old='    c=clouds(c,rd,L);'
    assert shader.count(old)==1
    return shader.replace(old,'    if(shot!=4950.&&shot!=4895.&&shot!=5093.)c=clouds(c,rd,L);')
