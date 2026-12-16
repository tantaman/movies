"""A short rasp of air inside a wooden cavity. No pitch sweep or discrete echo."""
import numpy as np

def call(word, clarity, rate=48000):
    t = np.arange(round(.72 * rate)) / rate
    freq = np.fft.rfftfreq(len(t), 1 / rate)
    rng = np.random.default_rng(814)
    contrast = clarity * (1 if word == 'b' else -1)

    def grain(bands):
        spectrum = np.fft.rfft(rng.standard_normal(len(t)))
        response = sum(weight / (1 + ((freq - center) / width)**2)
                       for center, width, weight in bands)
        x = np.fft.irfft(spectrum * response * np.minimum(freq / 90, 1), n=len(t))
        return x / x.std()

    def envelope(attack, decay):
        return -np.expm1(-t / attack) * np.exp(-t / decay)

    # The same enclosure in both sounds. The distinction lives in the
    # proportion of grain to low resonance as the sound falls away.
    body = grain([(138, 16, 1), (211, 24, .78), (339, 30, .38)])
    edge = grain([(486, 42, .85), (774, 64, .56), (1190, 106, .32)])
    air = grain([(940, 500, .5), (2180, 900, .24)])
    x = body * envelope(.021, .151 - contrast * .035)
    x += (.51 + contrast * .32) * edge * envelope(.014, .109 + contrast * .024)
    x += .21 * air * envelope(.026, .087)
    x += .38 * grain([(305, 210, 1), (1670, 950, .26)]) * envelope(.006, .026)
    x *= np.clip((.72 - t) / .06, 0, 1)
    return x * (.037 / np.sqrt(np.mean(x*x)))
