"""Green slate, fine chalk and handwritten working, Reber 135."""
import packed_assets
from math import sin, cos
import random
import bpy
from mathutils import Matrix

def board_surface(mat):
    tr=mat.node_tree
    link=tr.links.new
    def node(kind,x,y):
        n=tr.nodes.new('ShaderNode'+kind);n.location=(x,y)
        return n
    p=tr.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value=.59
    cord=node('TexCoord',-1380,180).outputs['Object']
    def dust(scale,y,distort):
        k=node('VectorMath',-1150,y);k.operation='MULTIPLY'
        k.inputs[1].default_value=scale
        link(cord,k.inputs[0])
        n=node('TexNoise',-929,y)
        n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=4.5
        n.inputs['Distortion'].default_value=distort
        link(k.outputs[0],n.inputs[0])
        return n.outputs[0]
    broad=dust((1,1.5,3.2),465,.56)
    wipes=dust((1,2.7,45),91,.7)
    grain=dust((1,340,340),-258,.0)
    x=node('MixRGB',-654,270)
    x.inputs[0].default_value=.31
    link(broad,x.inputs[1]);link(wipes,x.inputs[2])
    ramp=node('ValToRGB',-381,245)
    lo,hi=ramp.color_ramp.elements
    lo.position=.283;lo.color=(.007,.008,.007,1.)
    hi.position=.77;hi.color=(.064,.067,.055,1.)
    mid=ramp.color_ramp.elements.new(.55)
    mid.color=(.024,.028,.023,1)
    link(x.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
    bm=node('Bump',-300,-120)
    bm.inputs['Distance'].default_value=.00085
    bm.inputs['Strength'].default_value=.29
    link(grain,bm.inputs['Height']);link(bm.outputs[0],p.inputs['Normal'])

def teach(batch,mat):
    colors=[mat('Calcium carbonate','e4e4d8',.85),mat('Broken blue chalk','bed9e4',.76),
            mat('Yellow chalk','f1d48d',.84),mat('Erased lettering','4a5954',.92)]
    white,blue,lemon,erased=colors
    font=packed_assets.font('Caveat.ttf')
    chalk_x=-41.3751
    rng=random.Random(196)
    uniform=rng.uniform
    words=[]
    def write(y,z,string,size=.205,ink=white,angle=None,maxw=2.45):
        ob=batch.text(ink,(chalk_x+.00041,y,z),string,size,'LEFT',uniform(-.084,.012))
        ob.data.font=font
        ob.data.resolution_u=7
        ob.data.offset=.00018 if ink!=erased else -.00025
        ob.matrix_world=ob.matrix_world@Matrix.Rotation(uniform(-.019,.02) if angle is None else angle,4,'Z')
        words.append((ob,maxw))
    def stroke(material,pts,r=.0049):
        for (y,z),(y1,z1) in zip(pts,pts[1:]):
            n=1+int(((y-y1)**2+(z-z1)**2)**.5/.052)
            prev=(chalk_x,y,z)
            for i in range(1,n+1):
                t=i/n
                q=(chalk_x,y+(y1-y)*t+uniform(-.0017,.0017),z+(z1-z)*t+uniform(-.0019,.0019))
                batch.tube(material,prev,q,r*uniform(.76,1.17),5)
                prev=q
    # Working left from a previous pass of the eraser.
    write(2.696,1.411,"x(0) = 0",.125,erased,.014)
    write(9.135,2.294,"sin (wt)",.146,erased,-.058)
    write(8.419,1.332,"c  /  2m",.132,erased,.046)
    write(1.332,2.316,"Free vibration",.196,lemon,.009,1.59)
    stroke(lemon,[(1.305,2.281),(1.78,2.28),(2.27,2.277),(2.59,2.29)],.0036)
    write(3.18,2.328,"4/22",.139,white,.031,.46)
    stroke(white,[(1.586,1.598),(1.585,1.989),(1.593,2.213)])
    for i in range(7):
        z=1.643+i*.089
        stroke(white,[(1.48+uniform(-.017,.014),z-.098),(1.59,z)],.0036)
    stroke(white,[(1.59,2.058),(1.772,2.066)]+[(1.82+i*.071,2.061+(-1)**i*uniform(.055,.074))
                                              for i in range(10)]+[(2.52,2.048),(2.648,2.046)])
    stroke(white,[(1.59,1.77),(1.91,1.776),(1.907,1.85),(2.191,1.851)])
    stroke(white,[(1.916,1.78),(1.914,1.682),(2.201,1.687)])
    stroke(white,[(2.067,1.705),(2.07,1.829)])
    stroke(white,[(2.069,1.77),(2.64,1.766)])
    stroke(white,[(2.627,1.609),(3.161,1.596),(3.175,2.175),(2.644,2.181),(2.634,1.583)])
    write(2.809,1.848,'m',.234)
    write(2.063,2.176,'k',.199,blue)
    write(2.148,1.513,'c',.203,blue)
    stroke(blue,[(3.24,1.95),(3.658,1.96),(3.557,2.021)])
    stroke(blue,[(3.657,1.96),(3.553,1.91)])
    write(3.385,2.023,'x',.18,blue)
    write(1.439,1.22,"m x'' + c x' + k x = 0",.241,white,.003,2.259)
    write(1.875,1.008,'x(0) = 0.12 m',.164,blue,-.01)
    write(7.936,2.323,'m = 2 kg,    k = 32 N/m',.205,white,-.008)
    write(8.107,2.109,'c = 4 N s/m',.188,white,.009)
    write(7.935,1.88,"x'' + 2 x' + 16 x = 0",.215,blue,.004)
    write(8.102,1.662,"s = -1 ± 3.87 i",.202)
    write(8.085,1.394,"T ≈ 6.283 / 3.87",.205,white,.016)
    write(8.512,1.129,'= 1.62 s',.215,lemon,.033)
    stroke(lemon,[(8.718,1.097),(9.496,1.133),(9.288,1.102),(9.553,1.108)],.0043)
    bpy.context.view_layer.update()
    for ob,width in words:
        span=max(c[0] for c in ob.bound_box)-min(c[0] for c in ob.bound_box)
        if span>width:ob.scale.x=width/span
