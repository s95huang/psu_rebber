"""Scanned tile maps and physical surface detail for the approach to Reber."""
import packed_assets
from random import Random
from math import sin, cos
import bpy


def scanned(mat,key,scale,tone,amount,relief,shade=.25):
    tree=mat.node_tree
    link=tree.links.new
    def node(kind,x,y):
        item=tree.nodes.new('ShaderNode'+kind)
        item.location=(x,y)
        return item
    p=tree.nodes.get('Principled BSDF')
    old=p.inputs['Base Color'].links[0].from_socket
    a=node('TexCoord',-1470,720)
    mapping=node('VectorMath',-1250,840)
    mapping.operation='MULTIPLY'
    mapping.inputs[1].default_value=scale
    link(a.outputs['Object'],mapping.inputs[0])
    def image(suffix,y):
        tex=node('TexImage',-1030,y)
        im=packed_assets.image(key+suffix+'.jpg')
        if suffix: im.colorspace_settings.name='Non-Color'
        if not im.packed_file: im.pack()
        tex.image=im
        tex.projection='BOX'
        link(mapping.outputs[0],tex.inputs[0])
        return tex.outputs[0]
    rgb=image('',1120)
    depth=image('_height',772)
    natural=node('VectorMath',-710,1120)
    natural.operation='MULTIPLY'
    natural.inputs[1].default_value=tone
    link(rgb,natural.inputs[0])
    blend=node('MixRGB',-461,657)
    blend.inputs[0].default_value=amount
    link(old,blend.inputs[1])
    link(natural.outputs[0],blend.inputs[2])
    mottling=node('TexNoise',-723,829)
    mottling.inputs['Scale'].default_value=.49
    mottling.inputs['Detail'].default_value=6
    link(a.outputs['Object'],mottling.inputs[0])
    mask=node('MapRange',-455,927)
    for k,v in enumerate([.26,.74,1.-shade,1.+shade],1):mask.inputs[k].default_value=v
    link(mottling.outputs[0],mask.inputs[0])
    final=node('VectorMath',-214,664)
    final.operation='SCALE'
    link(mask.outputs[0],final.inputs['Scale'])
    link(blend.outputs[0],final.inputs[0])
    link(final.outputs[0],p.inputs['Base Color'])
    bump=node('Bump',-205,-333)
    bump.inputs['Strength'].default_value=.48
    bump.inputs['Distance'].default_value=relief
    link(depth,bump.inputs['Height'])
    link(bump.outputs[0],p.inputs['Normal'])

def parking_glass(material):
    # Reflect the actual parked vehicles through a smoked coating with
    # slightly uneven float glass. Both door leaves are single sheets.
    portal=material('Arcade / entrance glass','a7b5b3',.047,.95)
    t=portal.node_tree
    p=t.nodes.get('Principled BSDF')
    a=t.nodes.new('ShaderNodeBsdfTransparent')
    a.location=(74,403)
    a.inputs[0].default_value=(.245,.302,.272,1)
    mix=t.nodes.new('ShaderNodeMixShader')
    mix.location=(379,299)
    mix.inputs[0].default_value=.54
    t.links.new(a.outputs[0],mix.inputs[1])
    t.links.new(p.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs[0])
    portal.diffuse_color=(.12,.16,.15,.40)
    portal.surface_render_method='BLENDED'
    return portal

def walkway(coll,Batch,material):
    # Only millimetre-scale surface variation. No baked-in lighting.
    seed=Random(905)
    pick=seed.uniform
    b=Batch(coll,'Alumni lot / seams, aggregate, expansion joints')
    joint=material('Alumni lot / joints','6f665e',.93)
    old=material('Alumni lot / sealant','514d4c',.87)
    edge=material('Alumni lot / worn edges','ad9d8e',.95)
    for x in [-19.98+i*1.536 for i in range(27)]:
        b.box(x,32.916,-.710,.012,2.16,.002,joint)
    for y in (32.98,33.986):
        b.box(0,y,-.710,40.11,.011,.002,joint)
    for x in (.069,2.43):
        b.box(x,38.5,-.689,.021,9,.002,edge)
    for i in range(6):
        b.box(1.25,34+1.511*i,-.690,2.375,.027,.004,joint)
    # A few small irregular hairlines with tapered widths.
    def crack(x,y,z,a,length,m):
        x0=x;y0=y
        for j in range(length):
            t=a+pick(-.56,.56)
            r=pick(.026,.105)
            x,y=x0+cos(t)*r,y0+sin(t)*r
            w=pick(.0011,.0038)*(1.-.7*j/length)
            b.quad([(x0+w,y0,z),(x+w,y,z),(x-w,y,z),(x0-w,y0,z)],m)
            x0,y0=x,y
    for i in range(3):
        crack(pick(.87,1.42),35.511+1.511*i,-.6875,pick(.76,2.12),seed.randint(10,21),joint)
    for i in range(28):
        x=seed.choice([-1.,1.])*pick(4.8,29)
        crack(x,pick(35.,43.),-.7073,pick(.75,1.97),seed.randrange(21,83),old)
    tufts=[material('Alumni lot / bluegrass '+str(i),v,.85)
           for i,v in enumerate(('506637','768248','607541','3a5426','53602f','a89e68'))]
    for sign in (-1,1):
        for i in range(4400):
            x=pick(.01,21)*sign+(2.5 if sign>0 else 0)
            y=pick(34.012,34.441)
            t=pick(-3.14,3.14)
            for j in range(3):
                t+=2.11
                h=pick(.018,.074)
                dx,dy=cos(t)*.005,sin(t)*.005
                b.quad([(x-dx,y-dy,-.655),(x+dx,y+dy,-.655),
                        (x-dy*h*112,y+dx*h*112,-.655+h)],seed.choice(tufts))
    b.finish()
