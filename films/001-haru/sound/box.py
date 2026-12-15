"""Scratch stems. Same breath, different vowel release. Deterministic at 48 kHz."""
from array import array
from math import exp, sin, tau
from random import Random
import wave

RATE = 48000


def utterance(word):
    rng = Random(99)
    pulse = 0
    samples = []
    for i in range(int(.63 * RATE)):
        t = i / RATE
        pulse += tau * (184 + 14 * exp(-9*t) - 8*t) / RATE
        bend = (1 if word == 'a' else -1) * exp(-100*(t-.23)**2)
        air = rng.uniform(-1, 1)
        voice = (.4*sin(pulse) + .42*sin(3*pulse) + .25*sin(4*pulse)
                 + (.16 + .12*bend)*sin(6*pulse) + (.16 - .12*bend)*sin(8*pulse)
                 + .06*sin(12*pulse) + air*(.03 + .37*exp(-40*t)))
        samples.append(voice * (1-exp(-50*t))*exp(-6*t)*(1-t/.63))
    return samples


def perceived(word, contrast):
    """Two resonances trade prominence. Keep pitch, attack and energy matched."""
    if word not in ('a', 'b') or not 0 <= contrast <= 1:
        raise ValueError('Expected word a/b and contrast between zero and one')
    direction = contrast if word == 'a' else -contrast
    rng = Random(99)
    pulse = 0
    samples = []
    for i in range(int(.72 * RATE)):
        t = i / RATE
        pulse += tau * (161 + 8*exp(-21*t) - 5*t) / RATE
        # A common wooden onset opens onto a round or a bright vowel.
        vowel = direction * (1-exp(-36*t)) * exp(-7*(t-.17)**2)
        body = (.31*sin(pulse) + .18*sin(2*pulse)
                + (.29+.28*vowel)*sin(3*pulse) + (.29-.28*vowel)*sin(7*pulse)
                + .08*sin(10*pulse))
        tap = exp(-40*t)*(.4*sin(tau*1173*t) + .22*rng.uniform(-1,1))
        envelope = (1-exp(-94*t))*exp(-4*t)*(1-t/.72)
        samples.append((tap+body)*envelope)
    gain = .075 / (sum(x*x for x in samples)/len(samples))**.5
    return [s*gain for s in samples]


def write(path, data):
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', ''))
        out.writeframes(array('h', (int(x*32767) for x in data)).tobytes())


def build(shot, folder):
    count = shot['frames'] * RATE // shot['fps']
    voice = array('f', [0]) * count
    for cue in shot['cues']:
        start = (cue['frame']-1) * RATE // shot['fps']
        sound = (perceived(cue['word'], cue['contrast']) if 'contrast' in cue
                 else utterance(cue['word']))
        for i, sample in enumerate(sound):
            for echo, gain in [(0, .47), (2683, .06), (4331, .028)]:
                if start+i+echo < count:
                    voice[start+i+echo] += sample*gain
    rng = Random(43)
    wind = stream = 0
    air = array('f')
    for i in range(count):
        t = i / RATE
        wind = .994*wind + .0016*rng.uniform(-1,1)
        stream = .84*stream + .003*rng.uniform(-1,1)
        insects = .0016*sin(3920*tau*t)*(1+sin(42*tau*t))*max(0,sin(4*t))**3
        fade = min(1, t*3, (count-i)/RATE)
        air.append(fade*(wind*(.9+.35*sin(1.3*t)) + stream + insects))
    write(folder/'voice.wav', voice)
    write(folder/'air.wav', air)
    write(folder/'mix.wav', (x+y for x,y in zip(voice, air)))
