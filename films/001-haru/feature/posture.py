"""New performances for the published Haru rig, with locked foot contacts."""
from math import sin,cos,pi,sqrt,degrees
import bpy
import world as g
from mathutils import Vector as V, Matrix as M, Euler
from haru_rig import Rig,transform,rot,suffix
from crossing_motion import LEG
from aging import winter, clean_lids
from edit import OUT
from camera import end
from wardrobe import kasa
from palms import hand,reach_position,reach_rotation,reach_curl

def dress_hands(col):
    # The close insert and the wide share one sculpt and identical joint axes.
    # Leave the original articulated grips available in the asset library.
    for o in col.objects:
        if o.parent_bone.startswith(('Thumb','Index','Middle','Ring','Little')) or (
                o.parent and o.parent.name in ('Free hand','Grip')):
            o.hide_render=o.hide_viewport=True
    wrists={}
    for side,label in [(1,'Free hand'),(-1,'Grip')]:
        pivot,curl=hand('Haru • '+label,side,1,None,short_wrist=True)
        pivot.parent=col.objects[label]
        pivot.location=(-.014*side,0,.018)
        # Dorsum out, fingers down, thumb pointing forward.
        axes=M(((0,0,side),(side,0,0),(0,1,0)))
        pivot.rotation_euler=axes.to_euler()
        wrists[side]=(pivot,curl,axes.to_4x4())
    return wrists


def late_coat(col,rig,base):
    """Fit the older Haru's coat to the same shoulders and arm joints."""
    from types import SimpleNamespace
    import numpy as np
    from wardrobe import dress,textile,surface
    from company import braid
    chest=col.objects['Haru • shoulders']
    head=col.objects['Haru • head']
    for obj in chest.children:
        if obj.name.startswith(('Neck','Crossed collar','Work coat','Sash','Thread')):
            obj.hide_render=obj.hide_viewport=True
    for o in head.children:
        if o.name.startswith('Groom • swept hair'):
            for material,value in zip(o.data.materials,(.077,.129,.213,.309)):
                bs=material.node_tree.nodes.get('Principled BSDF')
                bs.inputs['Base Color'].default_value=(value,value*.991,value*.946,1)
    braid(head,True,False)
    g.parent=chest
    fabric=dress(SimpleNamespace(age=79,coat=(.019,.035,.059)),'Haru')
    def soft(t):
        u=np.clip(t,0,1)
        return u*u*(3-2*u)
    body=next(o for o in chest.children if o.name.startswith('Shoulders'))
    for p in body.data.vertices:
        x,y,z=p.co
        waist=float(soft((-z-.248)/.305))
        p.co.x*=.956-.146*waist
        p.co.y+=.023*waist
        # Shallow diagonal creases gather the fabric above the sash.
        gather=max(0,1-abs(z+.503)/.151)
        p.co.y+=gather*(.0052*sin(107*z+14*x)+.0036*sin(174*z-26*x))
        p.co.z+=.0037*sin(24*x+15*y)*waist
    body.data.update()
    sash=textile('Wrap • walnut brown',(.079,.047,.031),51)
    edge=textile('Binding • old indigo',(.029,.049,.076),82)
    # The inner returns close against the coat as he bows.
    a,t=np.meshgrid(np.linspace(-pi,pi,171),
                    np.r_[.026,.002,-.007,.0,np.linspace(.02,.98,49),1.,1.007,.998,.974])
    radius=.187-.019*t+.0037*np.sin(6*a+2*t)+.0023*np.cos(4.6*pi*t+.66*np.sin(3*a+t))
    radius[:3]-=np.array([.043,.009,.003])[:,None]
    radius[-3:]-=np.array([.003,.009,.043])[:,None]
    hem=-.642+.106*t+.007*np.cos(a*2)+.007*np.sin(a+t)
    x,y=radius*np.cos(a),.019+.008*t+.802*radius*np.sin(a)
    surface('Wrapped sash',sash,x,y,hem)
    thread=textile('Hem • walnut',(.108,.064,.043),89)
    for i in (5,-6):
        g.cord(thread,list(zip(x[i],y[i],hem[i])),.00054)
    # The upper hem follows the ribcage into the sash. Below the belt
    # the fabric settles over the hips and the moving thighs.
    g.parent=base
    skirt=col.objects['Work coat • indigo.002']
    skirt.hide_render=skirt.hide_viewport=True
    a,h=np.meshgrid(np.linspace(-pi,pi,109),np.r_[-.137,-.143,-.144,np.linspace(-.14,.117,39)])
    drape=soft((.114-h)/.257)
    w=1+.024*np.sin(9*a+4*h)+.012*np.sin(16*a+11*h)+.011*np.cos(23*a-5*h)
    w[:2]*=np.array([.946,.984])[:,None]
    x=w*(.142+.079*drape)*np.cos(a)
    y=.023-.026*drape+w*(.109+.056*drape)*np.sin(a)
    z=h+.005*drape*np.cos(5*a-3*h)
    tails=surface('Coat • skirt',fabric,x,y,z)
    turn=soft((h+.124)/.201)
    thigh=.36*soft((.055-h)/.18)*(1-turn)
    left=thigh*soft((x+.054)/.108)
    rig.skin(tails,[{'Chest':u,'Pelvis':1-v-u,'Thigh.L':l,'Thigh.R':v-l}
                    for u,v,l in zip(turn.flat,thigh.flat,left.flat)])
    # The sleeve has a folded cuff and a little weight beneath the elbow.
    # The first rings blend into the chest, with no separate shoulder pad.
    for side in (-1,1):
        tag=suffix(side)
        trousers=col.objects['Trousers'+tag]
        for p in trousers.data.vertices:
            tuck=.36*float(soft((p.co.z+.201)/.178))
            p.co.x-=tuck*(p.co.x-.065*side)
            p.co.y*=1-tuck
        trousers.data.update()
        col.objects['Sleeve'+tag].hide_viewport=True
        col.objects['Sleeve'+tag].hide_render=True
        path=np.r_[np.linspace(-.224,1.896,112),1.927,1.969,1.978,1.978,1.966,1.916]
        a,t=np.meshgrid(np.linspace(-pi,pi,75) if side==1 else np.linspace(0,2*pi,75),path)
        h=.46-.294*np.minimum(t,1)-.257*np.maximum(t-1,0)
        center=side*(.129+.068*soft((t+.223)/.462))
        r=np.interp(t,[-.224,-.18,-.08,.071,.35,.7,1.,1.31,1.68,1.85,1.95],
                         [.012,.052,.079,.091,.087,.081,.083,.084,.075,.065,.065])
        r[-6:]=np.array([.066,.067,.066,.047,.045,.044])[:,None]
        droop=np.exp(-((t-1.07)/.54)**2)
        wrinkles=.046*np.sin(7*a+2.26*t)+.033*np.cos(13*a-2*t)+.022*np.sin(17*a+t*11)
        wrinkles+=.018*np.cos(35*t+5*np.sin(3*a))*np.exp(-((t-1.15)/.83)**2)
        wrinkles+=.029*np.sin(43*t+2.83*np.sin(2*a)+.88*np.sin(5*a+11*t))*np.exp(-((t-.976)/.176)**2)
        wrinkles+=.024*np.cos(43*t+np.sin(4*a))*np.exp(-((t-1.788)/.17)**2)
        r*=1+wrinkles
        x=center+r*np.cos(a)
        y=r*np.sin(a)*(.98+.16*droop)+.009*droop
        z=h+.008*np.sin(2*a+5*t)*np.sin(np.clip(t,0,2)*pi/2)
        sleeve=surface('Worn sleeve'+tag,fabric,x,y,z,True)
        sleeve.data.materials.append(edge)
        for f in sleeve.data.polygons:
            if f.index//(a.shape[1]-1)>=len(path)-7:f.material_index=1
        weights=[]
        for u in path:
            chest_weight=1-float(soft((u+.158)/.431))
            fore=float(soft((u-.68)/.64))
            weights.extend([{'Chest':chest_weight,'UpperArm'+tag:1-chest_weight-fore,
                             'Forearm'+tag:fore}]*a.shape[1])
        rig.skin(sleeve,weights)
    g.parent=None

def character(x,y,z,heading,action='listen'):
    with bpy.data.libraries.load(str(OUT.parent/'crossing/Haru-38.blend')) as (src,dst):
        dst.collections=['Haru • 38 • cedar']
    col=dst.collections[0]
    bpy.context.scene.collection.children.link(col)
    model=col.objects['Haru • walk rig']
    model.animation_data_clear()
    # The sleeves and trousers deform in object space. Move their bind
    # frames with the parent of the entire ensemble, including the rig.
    base=g.group('Mark',(x,y,z),(0,0,heading))
    for part in col.objects:
        if part.parent is None:part.parent=base
    for b in model.pose.bones:
        b.matrix_basis=M.Identity(4)
    chest=col.objects['Haru • shoulders']
    for o in chest.children:
        if ((o.active_material and o.active_material.name in ('Straw binding','Sandal'))
                or o.name.startswith('Work coat') and o.location.x<-.07):
            o.hide_render=True
    for o in col.objects['Cedar • inertia'].children_recursive:
        o.hide_render=True
    face=col.objects['Face • forehead to mandible']
    clean_lids(face)
    work=action=='plant'
    if work:
        kasa(col.objects['Haru • head'])
    else:
        winter()
        from sandals import wardrobe
        wardrobe(col)
        # Let the shoulder fall into the loose sleeve.
        cap=col.objects['Work coat • indigo']
        cap.scale.z*=.8
        cap.scale.x*=.95
        cap.location.z-=.009
        if action=='listen':
            wrists=dress_hands(col)
    # Retain the published skin weighting, facial controls and local bone axes.
    rig=Rig.__new__(Rig)
    rig.obj=model
    rig.bones=[b for b in model.data.bones if not b.name.startswith(
        ('Eye','Thumb','Index','Middle','Ring','Little'))]
    rig.rest={b.name:b.matrix_local.copy() for b in rig.bones}
    rig.prev={}
    if action=='listen':late_coat(col,rig,base)
    def segment(a,b):
        return transform(a,V((0,0,-1)).rotation_difference(b-a).to_matrix().to_4x4())
    for f in [*range(1,end,2),end]:
        t=(f-1)/(end-1)
        breath=sin(11*t-.7)
        roll=sin(5*t+1)
        lean=.5-.5*cos(4*pi*t)
        reach=0
        if work:
            bend=57+26*lean
            twist=9*sin(2*pi*t)
            hip=V((.027*sin(2*pi*t),.087,.75-.128*lean))
            head=rot(bend+8,1,twist-5)
        else:
            reach=min(1,max(0,(t-.567)/.433))
            reach=reach**2*(3-2*reach)
            bend=11.5+.91*breath+2.66*t+19.3*reach
            twist=-3.5*roll
            hip=V((.013*roll,.012+.027*reach,.92+.002*breath-.021*reach))
            head=rot(27+9*t+1.1*breath,1.7*roll,5*roll-3)
        back=rot(bend,-2,twist)
        skull=hip+back @ V((0,0,.68+.003*breath))
        centre=hip+back @ V((0,0,.37))
        p={'Root':M.Identity(4),'Pelvis':transform(hip,rot(bend*.19)),
           'Spine':transform(hip+back @ V((0,0,.12)),back),
           'Chest':transform(centre,back),'Neck':transform(skull+back @ V((0,0,-.13)),back),
           'Head':transform(skull,head),'Load':transform(skull+back @ V((0,.207,-.17)),back)}
        for side in (-1,1):
            tag=suffix(side)
            foot=V((side*(.153 if work else .114),side*(.12 if work else .046),.071))
            joint=hip+V((.087*side,0,0))
            v=foot-joint
            normal=v.normalized()
            pole=V((.19*side,-1,0))
            knee=(joint+foot)*.5+(pole-normal*normal.dot(pole)).normalized()*sqrt(max(0,LEG**2-v.length_squared*.25))
            p['Thigh'+tag]=segment(joint,knee)
            p['Shin'+tag]=segment(knee,foot)
            p['Foot'+tag]=transform(foot,rot(0,0,side*9))
            shoulder=skull+back @ V((.197*side,0,-.22))
            p['Clavicle'+tag]=transform(skull+back @ V((0,0,-.22)),back)
            upper=rot(10-22*lean if work else 8+breath,-side*(12 if work else 8),0)
            lower=rot(-25+13*lean if work else -9-breath,side*(25 if work else 4),0)
            elbow=shoulder+upper @ V((0,0,-.294))
            wrist=elbow+lower @ V((0,0,-.257))
            if reach and side==1 and action=='listen':
                # Raise the arm towards the near edge of the lid before the
                # insert cuts to the hand. The hand is still in free space.
                goal=rot(0,0,-degrees(heading)) @ (V(reach_position)-V((x,y,z)))
                wrist=wrist.lerp(goal,reach)
                ray=wrist-shoulder
                axis=ray.normalized()
                along=(.294**2-.257**2+ray.length_squared)/(2*ray.length)
                outward=V((.41,.36,-1))
                elbow=shoulder+axis*along+(outward-axis*axis.dot(outward)).normalized()*sqrt(max(0,.294**2-along**2))
                # Turn from the resting orientation to palm-down over the
                # lid. Interpolate the shortest arc through the wrist.
                target=rot(0,0,-degrees(heading)) @ Euler(reach_rotation).to_matrix().to_4x4() @ wrists[side][2].inverted()
                lower=lower.to_quaternion().slerp(target.to_quaternion(),reach).to_matrix().to_4x4()
            if not work and action=='listen':
                pivot,curl,axes=wrists[side]
                if side==1:
                    pivot.location=V((-.014,0,.018))*(1-reach)
                    pivot.keyframe_insert('location',frame=f)
                curl.value=.497+(reach_curl-.497)*reach if side==1 else .77+.03*breath
                curl.keyframe_insert('value',frame=f)
            p['UpperArm'+tag]=segment(shoulder,elbow)
            p['Forearm'+tag]=segment(elbow,wrist)
            p['Hand'+tag]=transform(wrist,lower)
        rig.bake(f,p)
    model.animation_data.action.name='Planting rice' if work else 'A morning beside the stone'
    return model
