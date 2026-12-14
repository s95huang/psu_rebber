"""Reber first floor. The survey establishes the turn and room locations.
Surface treatments extrapolate from the west vestibule photograph.
"""
from math import pi, sin, cos
from random import Random


def furnish(b):
    c=b.public
    rnd=Random(117)
    mat=b.material
    painted=b.coursed('Hall | painted block','ded7c7','ded9c9','c8c2b4',.398,.198,.0024)
    soft=mat('Hall | enamel casings','d3d2c7',.44,.14)
    dark=mat('Hall | shadow gaps','292925',.61)
    base=mat('Hall | coved rubber','635f55',.39)
    back=mat('Hall | linen','a69372',.86,variation=('75593c',242,.0007))
    lights=mat('Hall | recessed T8','edf7ff',.45,0,4.7)
    diffuser=mat('Hall | stippled acrylic','dee2df',.53,0,1.47,variation=('d4d3c9',189,.0004))
    tile=mat('Hall | fissured tile','e8e4d8',.8,variation=('c1bdac',127,.002))
    veneer=mat('Hall | quarter sawn oak','b38354',.37,variation=('875430',6,.00048))
    tree=veneer.node_tree
    direction=tree.nodes.new('ShaderNodeVectorMath')
    direction.operation='MULTIPLY'
    direction.inputs[1].default_value=(7.5,5,.46)
    tree.links.new(tree.nodes.get('Texture Coordinate').outputs['Object'],direction.inputs[0])
    tree.links.new(direction.outputs[0],tree.nodes.get('Noise Texture').inputs[0])
    # Wall returns enclose the actual perpendicular cross-passage, opposite 135.
    t=b.Batch(c,'Hall | blockwork and cove')
    for x0,x1,y0,y1 in [(-32.775,-2.05,11.144,11.292),(-32.775,-2.04,13.708,13.853)]:
        t.span(x0,x1,y0,y1,0,3.12,painted)
        t.span(x0,x1,y0-.009,y1+.009,0,.107,base)
        t.span(x0,x1,y0-.014,y1+.014,0,.013,base)
    for x in (-32.775,-35.32):
        t.box(x,17.90,.058,.03,8.075,.116,base)
    t.finish()
    t=b.Batch(c,'Hall | north return',(-35.325,12.40,0),pi/2)
    t.box(2.134,.002,1.52,6.76,.01,3.04,painted)
    t.box(2.134,-.011,.057,6.76,.026,.114,base)
    t.box(2.134,-.021,.008,6.76,.036,.016,base)
    t.finish()
    # Alternating 12-inch composition tiles with a narrow, worn joint.
    floors=[mat('Hall | waxed vinyl '+str(i),h,.157+i*.012,variation=('958f82',65,.00037))
            for i,h in enumerate(('c6bca8','cac1ac','d2c9b6','cdc2ab','c9baa8'))]
    t=b.Batch(c,'Hall | staggered flecks and hairline joints')
    for i in range(110):
        for j in range(9):
            w=.3048
            x,y=-35.32+i*w,11.147+j*w
            t.span(x,min(x+w-.0016,-1.834),y,y+w-.0016,0,.0024,rnd.choice(floors))
    t.finish()
    def door(x,y,number,angle):
        t=b.Batch(c,'Hall | '+number,(x,y,0),angle)
        if number!='135':
            t.box(0,-.013,1.068,.938,.032,2.135,dark)
            t.box(0,-.028,1.071,.91,.039,2.103,veneer)
            for sign in (-1,1):
                t.box(.49*sign,-.031,1.069,.054,.072,2.138,soft)
                t.box(.459*sign,-.038,1.069,.009,.076,2.138,soft)
            t.box(0,-.031,2.157,1.035,.071,.056,soft)
            for z in (.232,1.085,1.944):
                t.pipe((-.458,-.072,z),(-.458,-.072,z+.107),.008,b.nickel)
            t.box(0,-.048,.117,.875,.003,.185,b.nickel)
            for z,r in ((.967,.038),(1.068,.024)):
                t.pipe((.381,-.047,z),(.381,-.062,z),r,b.nickel,24)
            t.box(.381,-.064,1.068,.002,.005,.014,dark)
            t.pipe((.381,-.06,.967),(.381,-.129,.967),.015,b.nickel)
            t.pipe((.381,-.129,.967),(.267,-.129,.967),.012,b.nickel)
            t.pipe((.267,-.129,.967),(.267,-.093,.967),.011,b.nickel)
        p=-2.852 if number=='135' else .675
        t.box(p,-.012,1.448,.233,.023,.174,b.navy)
        t.label(number,p,-.025,1.479,.127,b.white,'bold')
        t.box(p,-.025,1.403,.211,.003,.051,b.paper)
        t.label('REBER BUILDING',p,-.028,1.405,.142,dark,'sans')
        if number in ('136','138','132'):
            t.box(.242,-.05,1.52,.22,.002,.279,b.paper)
            t.box(.242,-.052,1.642,.18,.001,.01,b.slate)
            for k in range(11):
                length=rnd.uniform(.58,1)*.168
                t.box(.154+length/2,-.052,1.62-k*.013,length,.001,.003,base)
            t.box(.242,-.053,1.659,.055,.002,.02,soft)
        t.finish(.002)
    for x,num in [(-4.37,'140'),(-10.093,'139'),(-15.227,'138'),(-19.56,'137'),(-24.34,'136'),(-34.05,'135')]:
        door(x,11.292,num,pi)
    for x,num in [(-4.69,'123'),(-9.06,'125'),(-16.125,'127'),(-22.754,'128')]:
        door(x,13.708,num,0)
    door(-35.318,14.165,'132',pi/2)
    # Framed pin board with individual sheets, pinned corners, spec tables
    # and small data plots, no banner or full-wall graphics.
    def board(x,y,angle):
        t=b.Batch(c,'Hall | cork and anodized frame',(x,y,1.486),angle)
        t.box(0,-.023,0,1.85,.043,1.014,b.alum)
        t.box(0,-.047,0,1.811,.01,.971,back)
        for sign in (-1,1):
            t.box(sign*.917,-.049,0,.019,.023,1.014,b.frame)
            t.box(0,-.049,sign*.496,1.827,.023,.019,b.frame)
        papers=(b.paper,b.white,soft,mat('Hall | buff sheet','e9d9a7'),mat('Hall | copy paper','b7cbcd'))
        for i,(x0,z,w,h) in enumerate([(-.697,.243,.279,.381),(-.389,.197,.216,.279),
                (-.135,.226,.216,.279),(.204,.144,.367,.49),(.61,.194,.27,.354),
                (-.638,-.191,.215,.279),(-.286,-.172,.326,.382),(.063,-.304,.23,.277),
                (.357,-.293,.216,.279),(.66,-.217,.216,.279)]):
            slope=rnd.uniform(-.053,.049)
            u=x0-w*.412
            color=(b.slate,b.navy,b.red,b.charcoal)[i%4]
            def strip(u0,v,width,height,ink,offset=.003):
                t.quad([(X,-.052-offset,Z+(X-x0)*slope) for X,Z in
                         ((u0,v),(u0+width,v),(u0+width,v+height),(u0,v+height))],ink)
            strip(x0-w/2,z-h/2,w,h,papers[(0,1,3,1,4,0,1,2,3,1)[i]],.001)
            strip(u,z+h*.31,w*rnd.uniform(.46,.80),h*.037,color)
            strip(u,z+h*.265,w*.79,.002,color)
            for j in range(21):
                if j%6==0:continue
                if i%3 and 3<j<13:continue
                strip(u,z+h*(.225-.030*j),w*rnd.uniform(.44,.83),.0026,base)
            t.pipe((x0,-.055,z+h*.445),(x0,-.066,z+h*.445),.0057,color)
            if i%3:
                for k in range(14):
                    strip(u+w*(k*.05+.022),z-h*.122,.033*w,h*(.03+.143*sin(k*.24)**2),color)
                strip(u,z-h*.133,w*.78,.003,b.slate)
        t.finish()
    board(-26.737,11.293,pi)
    board(-11.94,13.706,0)
    # Cast-iron drinking fountain and shallow metal fire cabinet.
    t=b.Batch(c,'Hall | drinking fountain',(-28.64,13.706,0))
    t.box(0,-.046,1.129,.609,.095,.974,b.alum)
    t.box(0,-.104,1.217,.478,.028,.637,base)
    t.box(0,-.132,1.215,.427,.034,.588,b.nickel)
    t.box(0,-.168,1.497,.59,.244,.193,b.alum)
    t.box(0,-.292,1.515,.392,.006,.091,dark)
    t.box(0,-.296,1.516,.107,.008,.033,b.exitlit)
    t.pipe((0,-.184,1.416),(0,-.184,1.386),.016,dark)
    for s in (-1,1):t.box(.265*s,-.129,1.145,.048,.079,.593,b.alum)
    t.box(0,-.285,.703,.56,.474,.317,b.alum)
    t.box(0,-.309,.864,.609,.485,.039,b.nickel)
    t.box(0,-.307,.883,.542,.431,.008,base)
    t.box(0,-.529,.804,.383,.019,.076,dark)
    t.box(0,-.54,.805,.345,.011,.049,b.nickel)
    for j in range(10):
        t.box(0,-.524,.578+j*.014,.441,.01,.006,b.slate)
    t.pipe((.212,-.453,.875),(.212,-.453,.956),.023,b.nickel)
    t.pipe((.212,-.452,.948),(.182,-.432,.957),.014,b.nickel)
    t.finish(.009)
    t=b.Batch(c,'Hall | recessed cabinet',(-31.96,13.706,0))
    t.box(0,-.026,1.224,.396,.075,.762,b.frame)
    for side in (-1,1):
        t.box(side*.17,-.116,1.224,.061,.114,.762,b.frame)
        t.box(0,-.116,1.224+side*.351,.355,.114,.06,b.frame)
    t.quad([(-.143,-.167,.901),(.143,-.167,.901),(.143,-.167,1.549),(-.143,-.167,1.549)],b.glass)
    t.box(0,-.077,1.224,.282,.003,.623,dark)
    t.pipe((0,-.079,.98),(0,-.079,1.369),.078,b.red,20)
    t.pipe((0,-.079,1.368),(0,-.079,1.408),.078,b.red,20,.026)
    t.box(0,-.16,1.217,.113,.004,.136,b.paper)
    t.pipe((0,-.081,1.418),(.109,-.081,1.441),.012,b.nickel)
    t.box(-.048,-.032,2.21,.138,.07,.142,b.red)
    t.box(-.048,-.072,2.217,.087,.025,.043,b.white)
    t.pipe((-.048,-.021,2.23),(-.048,-.021,3.08),.01,b.alum)
    t.finish(.004)
    for x,y,a in [(-30.354,11.296,pi),(-25.1,13.707,0),(-17.2,11.293,pi),(-7.34,13.706,0)]:
        t=b.Batch(c,'Hall | utilities',(x,y,0),a)
        t.pipe((0,-.017,.367),(0,-.017,3.04),.011,soft,10)
        for z in (.64,1.506,2.516):
            t.box(0,-.015,z,.042,.033,.014,b.alum)
        t.box(0,-.033,.321,.075,.061,.122,soft)
        for z in (.298,.344):
            for i in (-1,1):t.box(i*.007,-.065,z,.002,.003,.008,dark)
        t.finish(.002)
    _planters(b,c,rnd)
    t=b.Batch(c,'Hall | fluorescent fittings, return grilles and T grid')
    for i in range(55):
        x=-35.32+i*.61
        if i%2==0:t.box(x,12.5,3.011,.021,2.45,.019,soft)
        if i%10==2:
            t.box(x,13.11,2.998,.584,.577,.041,dark)
            for k in range(23):t.box(x-.256+k*.023,13.11,2.971,.015,.569,.031,soft)
    for j in range(5):t.box(-18.62,11.28+j*.61,3.011,33.39,.017,.02,soft)
    t.span(-35.32,-1.88,11.15,13.85,3.018,3.14,tile)
    for i in range(9):
        x=-34.71+3.66*i
        y=12.5
        t.box(x,y,2.994,1.218,.395,.062,soft)
        t.box(x,y,2.961,1.178,.359,.017,diffuser)
        for j in (-1,1):t.box(x,y+.085*j,2.948,1.147,.067,.013,lights)
        b.area('Hall | cool fluorescent',(x,y,2.91),1.21,(24,13,22,26)[i%4],color=(.86,.926,1.) if i%3 else (1,.897,.702),ratio=.39)
    t.finish()
    # The door is not in the line of sight down the hall.
    t=b.Batch(c,'Hall | exit marker',(-34.13,12.47,2.736),pi/2)
    t.box(0,0,0,.38,.062,.203,soft)
    t.box(0,-.034,0,.344,.006,.173,dark)
    t.box(0,0,.193,.052,.038,.19,soft)
    t.label('EXIT',-.028,-.042,.002,.214,b.exitlit,'bold')
    t.label('>',.121,-.042,.002,.043,b.exitlit,'bold')
    t.finish()
    b.area('Hall | north stair daylight',(-34.06,15.03,2.364),2.23,104,color=(.448,.67,1.),target=(-33.37,11.035,.403))


def _planters(b,c,rng):
    # Variegated silk foliage. Placement is illustrative.
    pots=b.material('Hall | ribbed planter','544039',.32)
    leaves=[b.material('Hall | ficus '+str(k),h,.4)
            for k,h in enumerate(('344222','52612e','314724','798644','49612c'))]
    for x,y in [(-34.899,11.594),(-17.66,13.38),(-5.265,11.68)]:
        t=b.Batch(c,'Hall | ficus',(x,y,0))
        t.pipe((0,0,.006),(0,0,.401),.169,pots,48,.222)
        for z in (.032,.371,.4):
            t.pipe((0,0,z),(0,0,z+.013),.18+z*.134,pots,48)
        t.pipe((0,0,.413),(0,0,.416),.202,b.bark,32)
        for f in range(9):
            a=f*2.4
            h=rng.uniform(.918,1.768)
            r=.241*(1.86-h)+.049
            def point(k):
                return (r*k*cos(a),r*k*sin(a),.412+k*(h-.412))
            t.pipe(point(0),point(1),.012,b.bark,8,.005)
            for j in range(11):
                v=j*.055+.389
                u,w,z=point(v)
                ang=2.39*j+a
                cx,cy=cos(ang),sin(ang)
                d=rng.uniform(.078,.161)
                m=rng.choice(leaves)
                end=(u+cx*d,w+cy*d,z+.019)
                t.pipe((u,w,z),end,.0019,b.bark,5,.0012)
                for k in (-1,0,1):
                    q=ang+.76*k
                    X,Y,Z=end
                    dx=.102*cos(q)
                    dy=.102*sin(q)
                    mid=(X+.67*dx,Y+.67*dy,Z+.011)
                    tip=(X+1.14*dx,Y+1.14*dy,Z-.045)
                    for side in (-1,1):
                        edge=(X+.51*dx+.269*dy*side,Y+.51*dy-.269*dx*side,Z-.006)
                        t.quad([end,edge,tip,mid],m)
        t.finish()
