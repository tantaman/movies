"""Grade the display-referred Blender images before the video range conversion."""
# The darkest interior, rice field and rain shots need a gentler toe to
# preserve faces, the strap and the outline of each leg against the timber.
levels=(0,.05,.10,.20,.40,.65,.85,1)
daylight=(.010,.052,.103,.212,.410,.662,.849,.985)
shade=(.013,.067,.120,.240,.442,.690,.855,.979)
dusk=(.012,.068,.129,.254,.459,.695,.862,.986)
night=(.014,.082,.144,.282,.482,.699,.867,.979)
settings={
    'shade':'monk scholar marriage gift lesson red knowing argument stopped last paddy',
    'dusk':'rain approach reaction broom naming test empty doubt frost',
    'night':'walk lane awake arrival',
}
looks={k:label for label,group in settings.items() for k in group.split()}
curves={'daylight':(daylight,0),'shade':(shade,.002),'dusk':(dusk,.004),'night':(night,.006)}


def curve(values,shift):
    warmth=(1,1,.71,.372,-.12,-.323,-.34,-.19)
    y=[v+shift*t for v,t in zip(values,warmth)]
    return "'"+' '.join(f'{x}/{n:.4f}' for x,n in zip(levels,y))+"'"


def filters(k,card=False):
    # Keep the vignette in RGB. Performing this on limited-range luma
    # pushes shadow detail below video black. Grade in 16-bit channels,
    # then encode in 4:2:0 only once, at the delivery boundary.
    chain=['format=rgb24']
    if not card:
        values,cool=curves[looks.get(k,'daylight')]
        channels=[curve(values,d) for d in (-.48*cool,0,cool)]
        chain.extend(['vignette=PI/9.5','format=rgb24','format=gbrp16le',
                      'curves=interp=pchip:r={}:g={}:b={}'.format(*channels),
                      'colorchannelmixer=.941:.053:.006:0:.016:.978:.006:0:.016:.053:.931'])
    chain.extend(['scale=iw:ih:flags=lanczos+accurate_rnd:out_color_matrix=bt709:out_range=tv',
                  'format=yuv420p',
                  'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'])
    return chain


def delivery_format(stream):
    return (stream.get('color_space'),stream.get('color_transfer'),
            stream.get('color_primaries'),stream.get('color_range'))==('bt709','bt709','bt709','tv')
