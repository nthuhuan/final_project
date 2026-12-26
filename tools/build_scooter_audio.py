"""Reproduce the original crash of an oloo scooter (no external samples).

The knock at 0 s is the wheel dropping into a pothole, or the scooter tipping off
its balance. The clang at 0.12 s is where the falling scooter lies flat on screen.
"""
import math
from random import Random

from build_weather_audio import RATE, write

SECONDS = .9
FLAT = .12
# Ringing of a hollow aluminium stem and deck: hertz, loudness, decay per second.
FRAME = ((287, .9, 17), (463, .8, 15), (791, .75, 18), (1178, .7, 17), (1733, .6, 21),
         (2489, .5, 25), (3391, .36, 31), (4720, .25, 40), (6310, .15, 52))


def band_noise(rng, low, high):
    """White noise through a one-pole high-pass and two one-pole low-passes."""
    a, b = (1-math.exp(-math.tau*f/RATE) for f in (low, high))
    floor = first = second = 0.0
    while True:
        sample = rng.uniform(-1, 1)
        floor += a*(sample-floor)
        first += b*(sample-floor-first)
        second += b*(first-second)
        yield second


def crash():
    rng = Random(20261225)
    samples = [0.0]*round(RATE*SECONDS)

    def add(at, sound):
        for i in range(round(at*RATE), len(samples)):
            samples[i] += sound(i/RATE-at)

    def thud(gain, start, end, decay):
        """A low knock that drops in pitch, like something heavy meeting the road."""
        return lambda t: gain*math.exp(-decay*t)*math.sin(
            math.tau*(end*t+(start-end)*(1-math.exp(-38*t))/38))

    def clang(gain, pitch, damping=1.0):
        modes = [(f*pitch*rng.uniform(.985, 1.015), g*rng.uniform(.75, 1.1), d*damping) for f, g, d in FRAME]
        return lambda t: gain*min(1, t/.0008)*sum(
            g*math.exp(-d*t)*math.sin(math.tau*f*t) for f, g, d in modes)

    def burst(gain, low, high, decay):
        noise = band_noise(rng, low, high)
        return lambda t: gain*math.exp(-decay*t)*next(noise)

    # The wheel hits the edge of the hole.
    add(0, thud(1.0, 190, 62, 26))
    add(0, burst(1.8, 90, 1500, 60))
    add(0, clang(.16, 1.32, 2.6))
    # The whole scooter lands on its side.
    add(FLAT, thud(1.35, 165, 55, 19))
    add(FLAT, burst(2.6, 350, 6500, 38))
    add(FLAT, clang(.5, 1))
    # The handlebar bounces twice, higher and duller each time.
    add(.27, clang(.23, 1.21, 1.5))
    add(.27, burst(1.0, 500, 6000, 70))
    add(.385, clang(.12, 1.43, 1.9))
    add(.385, burst(.5, 700, 6000, 90))

    # Metal scrapes over asphalt in short grabs until the scooter stops.
    grit, grab = band_noise(rng, 1500, 5200), 0.0
    for i in range(round((FLAT+.02)*RATE), round(.62*RATE)):
        t = i/RATE-FLAT-.02
        if rng.random() < 115/RATE:
            grab = rng.uniform(.5, 1)
        grab *= math.exp(-46/RATE)
        samples[i] += 4.2*min(1, t/.03)*math.exp(-2.6*t)*max(0, 1-t/.48)*(.25+grab)*next(grit)

    # The front wheel is still ticking round when the rest is quiet.
    tick, gap = .47, .055
    while tick < SECONDS-.06:
        add(tick, burst(1.5*(1-tick), 1500, 6000, 300))
        tick += gap
        gap *= 1.22

    fade = round(.08*RATE)
    for i in range(fade):
        samples[-1-i] *= i/fade
    # Rounding off the peaks keeps the hit punchy at a moderate volume.
    return [math.tanh(1.25*v) for v in samples]


if __name__ == "__main__":
    write("scooter_fall.wav", crash())
