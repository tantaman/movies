"""Weather, time passing and the final visit to the square."""
import bpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import key,cam,s,end,pose,dolly,render
from math import pi,sin,cos
from mathutils import Vector
from village import build,floor,stone,earth,day
from detail import light
from studio.geometry import material
import world as g
from posture import character

if key=='shadow':
    stone()
    earth()
    sun=day()
    # Branches crossing the light source, beyond the camera's field of view.
    from random import Random
    U=Random(23).uniform
    bark=material('Overhanging plum',(.027,.019,.013))
    leaf=material('Sunlit leaf',(.046,.083,.023))
    for u in range(4):
        a=Vector((2.14,.12,1.31))
        b=Vector((U(1.43,2.84),2.73,1.49))
        g.rod(bark,a,b,.049,.013)
        for j in range(7):
            p=a.lerp(b,U(.23,1.))
            q=p+Vector((U(-.47,.51),U(-.38,.61),U(-.31,.41)))
            g.rod(bark,p,q,.017,.005)
            for i in range(15):
                t=q+Vector((U(-.23,.24),U(-.18,.21),U(-.07,.1)))
                g.oval(leaf,t,(.103,.047,.019),(U(0,1),U(-.46,.96),U(0,pi)),n=6)
else:
    build()
if key in ('old','shadow'):
    character(.821,-.185,floor,-1.836,'listen' if key=='old' else 'shadow')
    light('Facial bounce',(-1.01,-1.36,1.74),(.82,-.193,.56),(1,.817,.641),67,1.98)

views={
 'winter':((1.36,-2.15,.382),(.846,-1.74,.263),(-.071,-.01,.045),61,4.5,(0,-.104,.067)),
 'rain':((-.58,-.911,.382),(-.465,-.81,.296),(-.146,-.099,.056),69,7,(-.171,-.075,.07)),
 'lane':((1.18,-3.93,.271),(1.98,-5.42,.184),(-.476,.041,.24),51,3.6,(0,0,.074)),
 'empty':((-2.941,-4.18,.869),(-2.468,-3.764,.678),(.381,.827,.23),43,5.3,(0,0,.01)),
 'frost':((-.544,-.833,.053),(-.363,-.667,.091),(-.072,-.06,.097),78,4.8,(-.134,-.094,.153)),
 'stopped':((.197,-.552,.319),(.287,-.634,.364),(.022,-.08,.076),86,8,(.008,-.109,.064)),
 'old':((-1.07,-4.06,.619),(-.82,-3.73,.486),(.382,-.037,.327),54,4.5,(.75,-.146,.558)),
 'shadow':((.244,-1.216,-.237),(.349,-1.08,-.283),(.702,-.17,-.74),51,8,(.71,-.19,-.76))}
if key in ('winter','empty','frost','lane','rain'):
    from breeze import precipitate
    precipitate(key in ('winter','empty','frost'),key in ('empty','lane'),key!='winter')
dolly(*views[key])
render()
