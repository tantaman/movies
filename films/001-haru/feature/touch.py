"""Match-cut hands, the gifted plum and the moment the voice falls silent."""
import bpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import key,s,end,pose,dolly,render,OUT,cam
from math import sin,cos,pi
from mathutils import Vector
import world as g
from palms import hand,reach_position,reach_rotation,reach_curl
from detail import boards,ume,illuminate,append_box
from stages import grove
from studio.geometry import material

def act(pivot,curl,keys):
    for t,p,r,c in keys:
        f=1+t*(end-1)
        pose(pivot,f,p,r)
        curl.value=c
        curl.keyframe_insert('value',frame=f)

illuminate(key in ('hand','hands'),key=='hands')
if key=='hand':
    append_box(OUT)
    grove(key,1.7)
    arm,curl=hand('Haru',pose='lid')
    act(arm,curl,[
        (0,reach_position,reach_rotation,reach_curl),
        (.32,(.176,-.015,.224),(.134,.11,-1.46),.23),
        (.49,(.117,.012,.177),(.067,.029,-1.47),.075),
        (.59,(.109,.012,.155),(0,0,-1.47),.006),
        (1,(.108,.012,.155),(0,0,-1.47),.006)])
    dolly((-.309,-.568,.466),(-.219,-.493,.387),(.072,-.029,.201),74,8,(.053,-.019,.194),(.006,0,.149))
elif key=='hands':
    boards()
    left,curl=hand('Haru rests',-1,pose='rest')
    act(left,curl,[(0,(-.14,-.014,.001),(0,0,1.47),.008),(.61,(-.138,-.014,.001),(0,0,1.47),.008),
                   (1,(-.13,-.015,.002),(.006,0,1.48),.023)])
    right,curl=hand('Shizu reaches',-1,.857,(.052,.062,.047),pose='rest')
    act(right,curl,[(0,(.284,.014,.073),(.16,.23,-1.21),.33),
                    (.36,(.156,.006,.073),(.11,.17,-1.32),.23),
                    (.55,(.077,.004,.048),(.067,.11,-1.44),.14),
                    (.73,(.072,.001,.0289),(-.023,.063,-1.48),.021),
                    (1,(.071,.001,.0298),(-.022,.054,-1.48),.015)])
    dolly((.101,-.461,.331),(.058,-.434,.277),(-.022,0,.044),66,10,(0,0,.043))
elif key in ('memory','fruit','giving'):
    grove('plum',1.36)
    handroot,curl=hand('His grandfather',1,1,(.045,.034,.023),pose='offer')
    # Downward-pointing finger axis rotates toward the lens, palm up.
    act(handroot,curl,[(0,(.095,.119,.091),(.061,pi,-.74),.46),
                       (.41,(.077,.081,.11),(.011,pi,-.79),.32),
                       (.62,(.075,.078,.113),(.003,pi,-.79),.28),
                       (1,(.07,.074,.11),(.01,pi,-.81),.25)])
    g.parent=handroot
    fruit=g.group('A plum',(.001,-.079,-.0305),(0,pi,-.56))
    g.parent=fruit
    ume()
    g.parent=None
    if key in ('memory','giving'):
        other,curl=hand('Haru reaches',-1,.57,(.018,.033,.054),pose='reach')
        act(other,curl,[(0,(-.322,-.125,.092),(.21,.04,1.96),.44),
                        (.37,(-.193,-.084,.112),(-.19,.03,1.97),.31),
                        (.71,(-.117,-.048,.158),(-.138,.01,1.98),.19),
                        (.94,(-.098,-.030,.1746),(.099,.11,1.97),.18),
                        (1,(-.098,-.030,.1746),(.099,.11,1.97),.18)])
        if key=='giving':
            dolly((-.189,-.46,.31),(-.123,-.408,.288),(-.018,.014,.132),66,9.6,(.011,-.009,.148))
        else:
            dolly((.074,-.485,.39),(-.016,-.449,.342),(.003,.013,.132),70,10,(.011,-.009,.148))
    else:
        dolly((-.236,-.412,.273),(-.123,-.374,.267),(.021,.015,.145),89,7,(.009,-.001,.143))
    # Keep the pit in focus while the offering comes forward.
    for i in range(0,end,3):
        s.frame_set(1+i)
        fruit_center=fruit.matrix_world.translation
        cam.data.dof.focus_distance=(cam.location-fruit_center).length-.016
        cam.data.dof.keyframe_insert('focus_distance',frame=1+i)
render()
