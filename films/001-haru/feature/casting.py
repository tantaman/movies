"""Correspondence between portraits, skin landmarks and character builds.

Each row describes a face on an unretouched 1774 x 887 double portrait.
The three x measurements are offsets from the midline to the iris, temple and
outer ear. Vertical measurements run from brows to chin in the source image.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Plate:
    name: str
    center: int
    eye: int
    temple: int
    ear: int
    levels: tuple
    coat: tuple
    age: int

indigo=(.012,.024,.041)
peat=(.044,.036,.028)
bark=(.086,.048,.028)
ink=(.023,.019,.031)

atlas={
    'boy': Plate('family',451,122,293,376,(327,410,561,663,817),indigo,5),
    'youth': Plate('family',451,122,293,376,(327,410,561,663,817),(.025,.047,.057),11),
    'elder': Plate('family',1344,137,300,392,(263,361,548,665,837),peat,74),
    'girl': Plate('children',1341,125,297,381,(278,365,535,635,794),(.104,.032,.024),7),
    'son': Plate('children',459,124,302,382,(274,363,529,639,800),(.045,.064,.045),8),
    'monk': Plate('visitors',1340,125,289,367,(258,325,490,605,787),bark,43),
    'scholar': Plate('visitors',454,121,269,359,(262,326,507,609,775),ink,54),
    'bride': Plate('shizu',451,128,299,392,(249,331,514,634,806),(.137,.043,.035),28),
    'wife': Plate('shizu',1345,130,308,400,(243,331,517,643,809),(.05,.073,.06),78),
}

parts={
    'guess':'boy','ears':'boy','road':'youth','plum':'elder','council':'elder',
    'child':'girl','sister':'girl','son':'son','monk':'monk','scholar':'scholar','pass':'scholar',
    'marriage':'bride','home':'wife',
}

def remap(o,plate):
    import numpy as np
    uv=o.data.uv_layers.active.data
    data=np.empty(len(uv)*2,dtype='f')
    uv.foreach_get('uv',data)
    x=data[::2]*1254-637
    y=(1-data[1::2])*1254
    temple=plate.temple
    offsets=[0,plate.eye*.54,plate.eye,plate.eye*1.47,temple*.87,temple,plate.ear]
    u=plate.center+np.sign(x)*np.interp(abs(x),[0,80,154,226,320,380,457],offsets)
    v=np.interp(y,[-106,145,434,532,745,888,1125],[0,max(8,plate.levels[0]-237),*plate.levels])
    # Keep the iris from the plate off the moving lid.
    mask=np.clip((97-abs(abs(x)-154))/24,0,1)
    edge=532-7*np.clip((abs(x)-154)/71,-1,1)-np.sign(x)*1.25
    v+=mask*18*np.tanh((y-edge)/9)*np.clip(1-abs(y-edge)/86,0,1)
    if o.name.startswith(('Face','Occiput')):
        # Keep the jaw and underside within the actual outline of the face
        # on the atlas. The hidden cranium had been sampling the backdrop.
        f=np.clip((y-744)/365,0,1)
        q=np.clip((abs(x)-117)/201,0,1)
        u-=np.sign(x)*(11+68*f**2.3)*q
        if o.name.startswith('Occiput'):
            u=plate.center+(u-plate.center)*(.91-.31*f)
            v-=np.clip((v-plate.levels[-1]+76)/76,0,1)*37
    if o.name.startswith('Auricle'):
        # The ears sit 65 mm behind the eye plane and need their own vertical anchors.
        v=np.interp(y,[490,628,768],[plate.levels[1]-28,plate.levels[1]+70,plate.levels[2]+45])
    data[::2]=u/1774
    data[1::2]=1-v/887
    uv.foreach_set('uv',data)
