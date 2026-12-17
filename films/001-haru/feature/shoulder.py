"""A hand across the son's back, evaluated against both seated performances."""
from math import pi, cos, sin, sqrt
from mathutils import Vector as V, Matrix as M
import numpy as np
from camera import s, end, pose
from palms import hand
import world as g


def ease(t):
    return .5-.5*cos(min(1,max(0,t))*pi)


def sleeve(top,elbow,wrist):
    """Sweep the fabric over both bones and relax the crease at the elbow."""
    a,b,c=[np.asarray(p) for p in (top,elbow,wrist)]
    u=(b-a)/np.linalg.norm(b-a)
    v=(c-b)/np.linalg.norm(c-b)
    stations=np.linspace(-.084,.985,73)
    upper=np.expand_dims(stations*2,1)
    straight=np.maximum(0,upper-1)
    spine=a+upper*(b-a)+straight*((c-b)-(b-a))
    for _ in range(43):
        spine[1:-1]=(spine[:-2]+2*spine[1:-1]+spine[2:])*.25
    # The end of the sleeve folds in on itself at the wrist.
    spine=np.vstack((spine,c-v*.008,c-v*.014,c-v*.036))
    t=np.r_[stations,.993,.979,.931][:,None]
    direction=np.gradient(spine,axis=0)
    direction[-6:]=v
    direction/=np.linalg.norm(direction,axis=1)[:,None]
    normal=np.cross(np.broadcast_to(np.cross(u,v),direction.shape),direction)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    side=np.cross(direction,normal)
    a=np.linspace(0,2*pi,53,endpoint=False)[None,:]
    r=np.interp(t[:,0],[-.084,-.06,-.011,.048,.141,.24,.416,.56,.7,.856,.946,.985],
                [.003,.04,.061,.079,.079,.075,.074,.079,.077,.071,.061,.063])
    r[-3:]=[.061,.046,.041]
    r=r[:,None]*(1+.041*np.sin(a*9+t*7)+.032*np.cos(a*13-3*t)
             +.061*np.exp(-((t-.49)/.157)**2)*np.cos(86*t+4*np.sin(a)))
    cloth=spine[:,None]+r[:,:,None]*(np.cos(a)[:,:,None]*normal[:,None]+np.sin(a)[:,:,None]*side[:,None])
    cloth[:,:,2]-=r*.185*np.sin(t*pi)**2
    return cloth.astype('f')


def comfort(father,son):
    body=father[2]
    child=son[2]
    arm,curl=hand('Left hand • listening',1,.92,None,short_wrist=True)
    g.parent=None
    shapes=[]
    last=None
    for f in [*range(1,end-1,2),end]:
        s.frame_set(f)
        t=(f-1)/(end-1)
        swing=ease((t-.216)/.256)
        lift=ease((t-.323)/.301)
        settle=ease((t-.6)/.154)
        arc=sin(lift*pi)
        shoulder=body.matrix_world @ V((.153,.001,-.199))
        # The root of the hand follows the son's breathing after contact.
        start=body.matrix_world @ V((.241,-.109,-.623))
        back=body.matrix_world @ V((.262,.208,-.591))
        # The hand follows the child's breath. Relax the fingertips gently
        # as he turns back to face the square.
        touch=child.matrix_world @ V((.011,.1717+.00285*ease((t-.819)/.115),-.21))
        wrist=start.lerp(back,swing).lerp(touch,lift)
        wrist+=V((-.044*arc,-.115*arc+.002*(lift-settle),.036*arc+.031*(lift-settle)))
        axis=(wrist-shoulder).normalized()
        d=(wrist-shoulder).length
        pole=V((-.504+.253*lift,-1,-.42))
        offset=(pole-axis*pole.dot(axis)).normalized()
        distance=(.292**2-.257**2+d*d)/(2*d)
        elbow=shoulder+axis*distance+offset*sqrt(max(.0001,.292**2-distance**2))
        forward=(wrist-elbow).normalized()
        fingers=V((-.962,.242,-.16)).normalized()
        along=forward.lerp(fingers,.31+.62*lift).normalized()
        up=V((-.4,-1,.1)).lerp(V((.035,-.961,.276)),lift)
        transverse=(-along).cross(up).normalized()
        dorsal=transverse.cross(-along).normalized()
        rotation=M((transverse,-along,dorsal)).transposed()
        arm.rotation_mode='QUATERNION'
        q=rotation.to_quaternion()
        if last is not None and q.dot(last)<0:q.negate()
        arm.rotation_quaternion=q
        last=q
        arm.keyframe_insert('rotation_quaternion',frame=f)
        pose(arm,f,wrist-dorsal*.017)
        curl.value=.23-.151*lift+.127*settle+.027*sin(t*21)
        curl.keyframe_insert('value',frame=f)
        points=sleeve(shoulder,elbow,wrist)
        if not shapes:
            rows,cols=points.shape[:2]
            quads=[]
            for i in range(rows-1):
                for j in range(cols):
                    a=i*cols+j
                    b=i*cols+(j+1)%cols
                    quads.append((a,b,b+cols,a+cols))
            panel=g.form(father[3],points.reshape(-1,3).tolist(),quads,smooth=True,name='Sleeve • embrace')
            panel.shape_key_add(name='Shoulder')
        shape=panel.shape_key_add(name='Reach %03d'%f,from_mix=False)
        shape.data.foreach_set('co',points.ravel())
        shapes.append((f,shape))
    for j,(f,shape) in enumerate(shapes):
        for idx in range(max(0,j-1),min(len(shapes),j+2)):
            shape.value=float(idx==j)
            shape.keyframe_insert('value',frame=shapes[idx][0])
    action=panel.data.shape_keys.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for channel in strip.channelbags:
                for curve in channel.fcurves:
                    for point in curve.keyframe_points:point.interpolation='LINEAR'
    s.frame_set(1)
