"""The listeners in the scholar's reverse, including Haru behind the others."""
import numpy as np
from math import pi,radians
import world as geo
from camera import end,pose
from mathutils import Vector
from wardrobe import textile,surface


def work_cloth(head):
    """Folded indigo cotton, slightly twisted above the brow."""
    cloth=textile('Work cloth',(.032,.06,.087),107)
    edge=textile('Worn selvedge',(.138,.172,.169),123)
    geo.parent=head
    a,t=np.meshgrid(np.linspace(-pi,pi,187),np.linspace(-1,1,33))
    front=np.maximum(np.cos(a),0)
    z=.035+.026*np.cos(a)+.005*np.sin(2*a+.12)+t*(.014+.002*np.sin(3*a))
    folds=.00155*np.sin(t*9+.81*np.cos(a*5))*(.63+.37*np.sin(4*a-4*t))+.001*np.cos(t*14+3*a)
    r=1+.026*(1-t*t)+folds/.091
    r+=.072*np.sin(a)**2*(.65+.35*t)
    x=.090*r*np.sin(a)
    y=.009-(.116-.016*front)*r*np.cos(a)
    obj=surface('Cotton band',cloth,x,y,z)
    obj.modifiers.new('Folded edges','SOLIDIFY').thickness=.0011
    for row in (4,6,29):
        geo.cord(edge,list(zip(x[row]*1.004,y[row]*1.004,z[row])),.00041)
    geo.oval(cloth,(.038,.115,.012),(.024,.018,.019),n=28)
    for i in (-1,1):
        a,t=np.meshgrid(np.linspace(-1,1,21),np.linspace(0,1,41))
        x=.034+i*.035*t+.021*a+.018*t*np.cos(t*4+i)
        y=.117+.016*t+.003*np.sin(7*a+10*t)
        z=.019-.142*t+.009*np.sin(1.7*a)+.014*i*t
        surface('Knot end',cloth,x,y,z)
    geo.parent=None


def costume(actor,kind):
    _,head,body,_=actor
    if kind=='elder':
        work_cloth(head)
        head.scale.x*=1.073
        head.scale.z*=.958
        colour=(.056,.064,.045)
    else:
        head.scale.x*=1.04
        head.scale.z*=.956
        colour=(.133,.068,.025)
        fringe=next(o for o in head.children if o.name.startswith('Fringe'))
        fringe.scale.x=-1
    dyes={k:textile(k+' • '+kind,tuple(c*gain for c in colour),75)
          for k,gain in [('Plant dyed hemp',1),('Folded facing',1.47),('Faded stitches',2.22)]}
    for obj in body.children_recursive:
        for slot in obj.material_slots:
            mat=slot.material
            if mat and mat.name.split('.')[0] in dyes:
                slot.material=dyes[mat.name.split('.')[0]]


def listen(actor,close,looks,smile=0):
    """Clear the source dialogue, then direct the eyes and eyelids together."""
    _,head,body,_=actor
    # Leave a strip of neck above the layers of the collar.
    for piece in body.children:
        if piece!=head and not piece.name.startswith('Throat'):
            piece.location.z-=.018
            if piece.name.startswith('Overrobe'):
                creases(piece,actor[0].location.x*13)
    face=next(o for o in head.children if o.name.startswith('Face •'))
    keys=face.data.shape_keys
    if keys:
        keys.animation_data_clear()
        for k in list(keys.key_blocks)[1:]:k.value=0
        for time,lift in [(0,.14),(.37,.39),(.62,.097),(.87,.21),(1,.19)]:
            n=1+(end-1)*time
            for name,v in [('Brow lift',lift),('Mouth corners',smile*(time+.19))]:
                k=keys.key_blocks[name]
                k.value=v
                k.keyframe_insert('value',frame=n)
    blink=[]
    for f in close:blink.extend([(f-2,0),(f,1),(f+1,.88),(f+4,0)])
    if keys:
        key=keys.key_blocks['Blink']
        for f,v in blink:
            key.value=v
            key.keyframe_insert('value',frame=f)
    for eye in head.children:
        if not eye.name.startswith('Gaze'):continue
        eye.animation_data_clear()
        pivot=eye.location.copy()
        side=1 if pivot.x>0 else -1
        for f,v in blink:
            pose(eye,f,pivot+Vector((0,.006*v,0)))
        for f,pitch,yaw in looks:
            pose(eye,f,r=(radians(pitch),0,radians(yaw-side*1.2)))


def creases(robe,phase):
    """Pull folds from collar to armhole and let them hang towards the sash."""
    me=robe.data
    xyz=np.empty(len(me.vertices)*3,dtype='f')
    me.vertices.foreach_get('co',xyz)
    x,y,z=xyz.reshape(-1,3).T
    a=np.abs(x)
    h=-z
    # Let the fronts stay under the crossed lapels at the centre line.
    front=np.clip(-y/.051,0,1)*np.clip((a-.036)/.048,0,1)
    front*=np.clip((h-.157)/.05,0,1)*np.clip((.533-h)/.074,0,1)
    side=np.where(x>0,1,-1)
    corner=np.exp(-((a-.147)/.081)**2)
    def fold(delta,radius):
        t=delta/radius
        return np.exp(-t**2)-.49*np.exp(-((t-1.51)/1.75)**2)
    shift=.008*np.sin(phase+side*1.38)
    v=a-.05-.338*(h-.171)+.014*np.sin(11*h+side+.62*phase)
    drape=fold(v-shift,.010)+.88*fold(v-.038,.013)
    angle=.41+.18*np.sin(2*phase+side)
    r=h-.237-angle*(.212-a)-.057*np.exp(-a/.09)+.009*np.cos(phase*2+side)
    drape+=.96*fold(r+shift,.013)+.39*fold(r-.03,.014)
    drape+=.78*fold(h-.409+shift-.51*(a-.19),.017)
    y-=.0085*front*corner*drape
    # Compress into the weight of each hanging sleeve.
    cuff=front*np.exp(-((a-.249)/.068)**2)
    y-=.0037*cuff*np.sin(99*h+7*side+np.sin(31*a+phase))
    x+=.002*side*cuff*np.sin(134*h+phase)
    me.vertices.foreach_set('co',xyz)
    me.update()
