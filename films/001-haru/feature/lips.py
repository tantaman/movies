"""Subtle jaw, lip and cheek motion for narrated speech and reaction shots."""
import numpy as np
from studio.geometry import material

# Intervals follow the recorded storyteller, with held closures at the stops.
cues={
 # Mouth movements for Haru's answer. Hold during “he would say”.
 'hear':[(1,.23),(3,.064),(4,0),(20,0),(21,.16),(22,.31),(24,.08),(25,.27),(26,.14),
         (28,.25),(29,.08),(30,.21),(31,.09),(32,.27),(33,.16),(35,.43),(36,.1),
         (37,.22),(38,.08),(40,0),(46,0),(48,.34),(50,.14),(52,.29),(54,.18),(56,.23),
         (57,.04),(59,.22),(61,.11),(64,.32),(66,.19),(67,.32),(69,.05),(71,.17),
         (72,.02),(74,.29),(75,.11),(77,.27),(78,.09),(80,.39),(82,.12),(83,.16),
         (85,.06),(87,.25),(89,.36),(91,.19),(92,.035),(96,0)],
 'sister':[(1,.04),(6,.19),(8,.01),(11,.42),(13,.05),(15,.23),(17,0),(18,.292),(20,.481),(22,.189),(25,.054),(27,.01)],
 'guess':[(1,0),(53,0),(55,.31),(56,.12),(58,.5),(60,.17),(61,.06),(62,.41),
          (63,.18),(65,.29),(66,0),(67,.27),(68,0),(69,.1),(71,.59),(72,.44)],
 'plum':[(1,0),(9,0),(12,.5),(16,.77),(20,.32),(24,.59),(29,.26),(35,.09),(42,0)],
 'monk':[(1,0),(9,.07),(13,.27),(16,.09),(21,.36),(24,0),(31,.17),(35,.3),(40,.08),
         (44,.23),(49,.08),(53,.28),(56,.14),(59,.32),(64,0),(71,.08),(76,0)],
 'scholar':[(1,0),(20,.04),(26,0),(30,.37),(32,.18),(35,.47),(38,.09),(40,.24),
            (43,.12),(45,.41),(47,0),(49,.12),(53,0),(58,.41),(61,.26),(63,.42),
            (65,.1),(67,.24),(70,.1),(72,.02)],
 'home':[(1,0),(51,.02),(54,.38),(57,.18),(59,.07),(61,.32),(64,.35),(66,.08),(68,.12),(72,0)],
 'child':[(1,0),(25,0),(29,.43),(31,.14),(33,.33),(36,.12),(42,.19),(46,.37),(49,0),
          (51,.2),(56,.08),(60,.3),(64,.1),(67,.24),(70,0)],
 'son':[(1,.1),(4,.25),(6,0),(11,.36),(13,.11),(16,.25),(19,.12),(24,.04),(33,.09),
        (36,.48),(40,.09),(43,.32),(45,0),(48,.09),(51,.45),(55,.09),(59,.24),(62,.12),(66,0),(79,.08)],
 'marriage':[(1,.1),(12,.33),(20,.07),(26,.36),(35,.18),(41,.09),(49,0),(55,.36),
             (60,.19),(66,.37),(74,.13),(81,0)]
}

def articulation(face,key,young):
    if key not in cues:
        return
    # The lip seam gets an inset oral surface. Only the lower lip and mandible
    # descend. The centre of the upper lip moves a fraction of the jaw travel.
    data=face.data
    xyz=np.empty(len(data.vertices)*3,dtype='f')
    data.vertices.foreach_get('co',xyz)
    x,y,z=xyz.reshape(-1,3).T
    # Recover the sculpt's vertical coordinate before the shorter child jaw.
    d=-z.copy()
    if young:
        for _ in range(5):
            h=np.clip((d-.006)/.11,0,1)
            d=-z+.009*h*h*(3-2*h)
    px=d/.000196+530
    mid=887
    half=.017 if young else .0198
    if not face.get('oral_aperture'):
        inside=(y<-.051)&(abs(x)<half)&(abs(px-mid)<1.5)
        lining=material('Inner lip',(.022,.0031,.0026),.76)
        data.materials.append(lining)
        # Vectorised polygon selection on the structured quad grid.
        corner=np.empty(len(data.loops),dtype='i')
        data.loops.foreach_get('vertex_index',corner)
        assert len(corner)==len(data.polygons)*4
        mask=inside[corner.reshape(-1,4)].all(axis=1)
        assert mask.any(),key
        data.polygons.foreach_set('material_index',mask.astype('i'))
    shape=face.shape_key_add(name='Part lips',from_mix=False)
    move=xyz.copy().reshape(-1,3)
    u=np.clip(1-(x/half)**2,0,1)
    weight=np.clip((-y-.047)/.015,0,1)
    upper=np.exp(-((px-mid)/34)**2)
    fall=(px>mid)*np.clip((px-mid)/173,0,1)
    move[:,2]+=weight*(np.where(px>mid,-.007,.0013)*u**.77*upper-.0044*fall)
    move[:,1]+=weight*(.0019*fall-.0008*u*upper)
    shape.data.foreach_set('co',move.ravel())
    for frame,value in cues[key]:
        shape.value=value*(1.5 if key=='hear' else 1)
        shape.keyframe_insert('value',frame=frame)

    if key=='hear' and face.get('oral_aperture'):
        # Lip rounding leads the vowel. Keep the cheek and jaw weights
        # separate so the corners can narrow without closing the mouth.
        rounded=face.shape_key_add(name='Rounded vowel',from_mix=False)
        q=xyz.copy().reshape(-1,3)
        focus=weight*np.exp(-((px-mid)/63)**2-(x/.024)**4)
        q[:,0]-=.148*x*focus
        q[:,1]-=.0022*focus
        rounded.data.foreach_set('co',q.ravel())
        for f,v in [(1,0),(24,0),(26,.71),(28,.12),(29,.39),(31,0),(33,.16),(36,0),
                    (45,0),(47,.88),(49,.25),(51,0),(54,0),(57,.71),(59,0),
                    (70,0),(72,.36),(74,0),(80,0),(83,.66),(85,0),(96,0)]:
            rounded.value=v
            rounded.keyframe_insert('value',frame=f)

def mouth(face,young,speaking=False):
    """Cut the oral opening while the face is still in rest position."""
    import bmesh
    import world as geo
    from wardrobe import surface
    data=face.data
    # The structured head has adjacent rows either side of the lip seam.
    def row(d):
        z=(530-d)*.000196
        if young:
            t=np.clip((-z-.006)/.11,0,1)
            z+=.009*t*t*(3-2*t)
        return z
    level=(row(886)+row(888))*.5
    half=.017 if young else .0198
    verts=np.empty(len(data.vertices)*3,dtype='f')
    data.vertices.foreach_get('co',verts)
    x,y,z=verts.reshape(-1,3).T
    seam=(abs(z-level)<.00028)&(y<-.051)
    roof=seam&(z>level)
    sort=np.argsort(x[roof])
    def front(xval):
        return np.interp(xval,x[roof][sort],y[roof][sort])
    remove=seam&(abs(x)<half)
    corners=np.empty(len(data.loops),dtype='i')
    data.loops.foreach_get('vertex_index',corners)
    holes=np.flatnonzero(remove[corners.reshape(-1,4)].all(axis=1))
    # Recess the lip margins and close them at rest.
    z[remove]=level+.000027*np.sign(z[remove]-level)
    y[remove]+=.00046
    data.vertices.foreach_set('co',verts)
    bm=bmesh.new()
    bm.from_mesh(data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in holes],context='FACES_ONLY')
    bm.to_mesh(data)
    bm.free()
    data.update()
    face['oral_aperture']=True
    parent=geo.parent
    geo.parent=face.parent
    # An arched recess stops stray light from passing through the mouth.
    lining=material('Inside of mouth',(.047,.006,.004),.8,glow=(.008,.0011,.0013))
    enamel=material('Upper teeth',(.422,.329,.227),.37,glow=(.031,.021,.016))
    a,t=np.meshgrid(np.linspace(-1.4,1.4,53),np.linspace(-1,1,24))
    x0=a*half
    surface('Oral cavity',lining,x0,front(x0)+.0103+.004*(1-a*a)+.001*t,level+.011*t,True)
    # The upper incisors just catch the bounce on broader vowels. Sides
    # disappear farther into the recess, with a small difference in length.
    for side in (-1,1):
        u=0
        for i,width in enumerate((.373,.313,.293)):
            x1=side*(u+width*.5)*half
            u+=width
            aa,v=np.meshgrid(np.linspace(0,2*np.pi,36),np.linspace(0,1,14))
            shape=lambda t:np.sign(t)*abs(t)**.54
            taper=(.95+.05*v)*np.maximum(0,1-(1-v)**16)**.3
            xx=x1+shape(np.sin(aa))*width*.51*half*taper
            yy=front(xx)+.0042+.0011*i-.00167*shape(np.cos(aa))*taper
            zz=level-(.003 if speaking else .00118)+.00016*side+.00023*i+.00022*np.sin(aa)**2+.008*v
            surface('Upper incisor',enamel,xx,yy,zz)
    if speaking:
        # A low tongue behind the teeth, visible only through broader vowels.
        tongue=material('Oral tissue',(.176,.035,.023),.49,glow=(.023,.004,.0026))
        surface('Tongue',tongue,x0,front(x0)+.009+.003*a*a+.003*t*t,
                level-.006+.0034*t-.004*a*a,True)
    geo.parent=parent

