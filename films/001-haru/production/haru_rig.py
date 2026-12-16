"""Haru's deform skeleton. Rest space is hip-centred, forward is -Y."""
from math import sin,cos,pi,tau,radians,sqrt
import bpy
from mathutils import Vector as V, Matrix as M, Euler
import world as g
from crossing_motion import phase, ease, foot, pelvis, LEG

def rot(x=0,y=0,z=0):
    return Euler(tuple(map(radians,(x,y,z)))).to_matrix().to_4x4()

def transform(p,r):
    return M.Translation(p) @ r

def suffix(side):
    return '.L' if side>0 else '.R'

class Rig:
    def __init__(self):
        data=bpy.data.armatures.new('Haru • anatomy')
        self.obj=g.place(bpy.data.objects.new('Haru • walk rig',data),(0,0,0))
        bpy.context.view_layer.objects.active=self.obj
        self.obj.select_set(True)
        data.display_type='STICK'
        bpy.ops.object.mode_set(mode='EDIT')
        def bone(name,p,q,parent=None):
            b=data.edit_bones.new(name)
            b.head=p
            b.tail=q
            if parent: b.parent=data.edit_bones[parent]
        bone('Root',(0,0,-.935),(0,-.19,-.935))
        bone('Pelvis',(0,0,0),(0,0,.12),'Root')
        bone('Spine',(0,0,.12),(0,0,.37),'Pelvis')
        bone('Chest',(0,0,.37),(0,0,.55),'Spine')
        bone('Neck',(0,0,.55),(0,0,.68),'Chest')
        bone('Head',(0,0,.68),(0,0,.81),'Neck')
        bone('Load',(0,.207,.51),(0,.207,.61),'Chest')
        for side in (-1,1):
            tag=suffix(side)
            x=.087*side
            bone('Thigh'+tag,(x,0,0),(x,0,-LEG),'Pelvis')
            bone('Shin'+tag,(x,0,-LEG),(x,0,-2*LEG),'Thigh'+tag)
            bone('Foot'+tag,(x,0,-2*LEG),(x,-.15,-2*LEG),'Shin'+tag)
            x=.197*side
            bone('Clavicle'+tag,(0,0,.46),(x,0,.46),'Chest')
            bone('UpperArm'+tag,(x,0,.46),(x,0,.166),'Clavicle'+tag)
            bone('Forearm'+tag,(x,0,.166),(x,0,-.091),'UpperArm'+tag)
            bone('Hand'+tag,(x,0,-.091),(x,0,-.237),'Forearm'+tag)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.copy() for b in data.bones}
        self.prev={}
        self.bones=data.bones

    def attach(self,o,name,offset=(0,0,0)):
        # Bone parenting uses the tail as its origin. Cancel that and rest roll.
        o.parent=self.obj
        o.parent_type='BONE'
        o.parent_bone=name
        o.matrix_parent_inverse=M.Translation((0,-self.bones[name].length,0)) @ self.rest[name].to_3x3().inverted().to_4x4()
        o.location=offset
        o.rotation_euler=(0,0,0)

    def skin(self,o,weights):
        groups={}
        for i,row in enumerate(weights):
            for name,w in row.items():
                if w<=0: continue
                if name not in groups:
                    groups[name]=o.vertex_groups.new(name=name)
                groups[name].add([i],w,'REPLACE')
        mod=o.modifiers.new('Haru • skin','ARMATURE')
        mod.object=self.obj
        mod.use_deform_preserve_volume=True
        sub=o.modifiers.new('Soft edges','SUBSURF')
        sub.levels=sub.render_levels=1

    def fabric(self,m,name,x,z,lengths,profile,bones):
        n=40
        tag=suffix(1 if x>0 else -1)
        weights=[]
        rings=[]
        for t,r in reversed(profile):
            h=z-lengths[0]*min(t,1)-lengths[1]*max(t-1,0)
            rings.append((h,r,r*.96))
            w=ease((t-.75)/.50)
            weights.extend([{bones[0]+tag:1-w,bones[1]+tag:w}]*n)
        o=g.lathe(m,(0,0,0),rings,n)
        o.name=name+tag
        for v in o.data.vertices:
            t,r=profile[-1-v.index//n]
            a=tau*(v.index%n)/n
            k=1+.055*sin(7*a+2*t)+.038*sin(12*a-3*t)+.018*sin(5*a+18*t)
            v.co.x=x+v.co.x*k
            v.co.y*=k
            v.co.z+=.012*sin(3*a+6*t)*sin(pi*t/2)
        self.skin(o,weights)

    def bake(self,frame,mats):
        world={}
        for b in self.bones:
            name=b.name
            rest=self.rest[name]
            target=mats[name] @ rest.to_3x3().to_4x4()
            world[name]=target
            if b.parent:
                parent=b.parent.name
                target=self.rest[parent] @ world[parent].inverted() @ target
            local=rest.inverted() @ target
            p=self.obj.pose.bones[name]
            p.location=local.translation
            q=local.to_quaternion()
            if name in self.prev and self.prev[name].dot(q)<0: q.negate()
            self.prev[name]=q
            p.rotation_quaternion=q
            p.keyframe_insert('location',frame=frame,group=name)
            p.keyframe_insert('rotation_quaternion',frame=frame,group=name)

    def animate(self,script,frames):
        ground=V((0,0,g.ground))
        for f in range(1,frames+1):
            t=phase(f,script['steps'])
            pos,yaw,sockets=pelvis(t)
            hip=V(pos)+ground
            gait=1-ease((t-4.8)/1.2)
            a=pi*t
            turn=ease((f-67)/29)
            breath=sin(.087*f)
            back=rot(12+1.1*sin(2*a-.45)*gait+.4*breath,-2+1.6*sin(a-.2)*gait,
                     5.5*cos(a-.29)*gait-17*turn)
            center=hip+back @ V((0,0,.368))
            skull=hip+back @ V((0,0,.68+.003*breath))
            mats={
                'Root':M.Translation((1.06,hip.y,g.ground)),
                'Pelvis':transform(hip,rot(0,5.93*sin(a)*gait,yaw)),
                'Spine':transform(hip+V((0,0,.12)),rot(6,0,-9*turn)),
                'Chest':transform(center,back),
                'Neck':transform(skull+back @ V((0,0,-.13)),back),
                'Head':transform(skull,rot(8+.6*cos(2*a-.5)*gait+20*ease((f-68)/24),
                                          -1+sin(a)*gait,1.6*cos(a)*gait-51*ease((f-65)/22))),
                'Load':transform(skull+back @ V((0,.207,-.17)),back @ rot(2*sin(a-.6)*gait,
                                     -13+2*sin(2*a-.8)*gait,7))}
            for side in (-1,1):
                tag=suffix(side)
                point,pitch,toe=foot(side,t)
                ankle=V(point)+ground
                socket=V(sockets[side])+ground
                axis=(ankle-socket).normalized()
                forward=V((.085*side,-1,0))
                bend=(forward-axis*axis.dot(forward)).normalized()
                knee=(socket+ankle)*.5+bend*sqrt(LEG**2-(socket-ankle).length_squared*.25)
                def segment(name,p,q):
                    rotation=V((0,0,-1)).rotation_difference(q-p).to_matrix().to_4x4()
                    mats[name+tag]=transform(p,rotation)
                segment('Thigh',socket,knee)
                segment('Shin',knee,ankle)
                mats['Foot'+tag]=transform(ankle,rot(pitch,0,toe))
                shoulder=skull+back @ V((side*.197,0,-.22))
                mats['Clavicle'+tag]=transform(skull+back @ V((0,0,-.22)),back)
                if side<0:
                    wrist=skull+back @ V((-.129,-.18,-.337))
                    axis=(wrist-shoulder).normalized()
                    d=(wrist-shoulder).length
                    along=(.294**2-.257**2+d*d)/(2*d)
                    pole=back @ V((-.39,.25,-1))
                    elbow=shoulder+axis*along+(pole-axis*axis.dot(pole)).normalized()*sqrt(.294**2-along**2)
                    palm=back @ rot(150,10,4)
                else:
                    swing=18*cos(a-.38)*gait
                    elbow=shoulder+back @ rot(swing-6,-9,0) @ V((0,0,-.294))
                    lower=back @ rot(swing-23+4*sin(a)*gait,5,0)
                    wrist=elbow+lower @ V((0,0,-.257))
                    palm=lower @ rot(4,3,8)
                segment('UpperArm',shoulder,elbow)
                segment('Forearm',elbow,wrist)
                mats['Hand'+tag]=transform(wrist,palm)
            self.bake(f,mats)
        self.obj.animation_data.action.name='Haru • carry, listen, stop'
