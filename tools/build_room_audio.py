"""Reproduce the two small sounds of room 103: a phone buzzing on wood and the light switch."""
import math
from random import Random

from build_weather_audio import RATE, write


def buzz():
    """Two pulses of a vibration motor, rattling a little against the bed frame."""
    rng, samples = Random(103), []
    for i in range(round(RATE*.8)):
        t = i/RATE
        age = t if t < .32 else t-.42
        on = 0 <= age < .32 and t < .74
        envelope = min(1, age/.02, (.32-age)/.04) if on else 0
        phase = math.tau*t*155
        motor = math.sin(phase)+.45*math.sin(2*phase+.6)+.22*math.sin(3*phase)
        rattle = rng.uniform(-1, 1)*max(0, math.sin(phase))**6*.5
        samples.append(envelope*(motor+rattle))
    return samples


def switch():
    """A dry click with a short ring of glass."""
    rng, samples = Random(7), []
    for i in range(round(RATE*.16)):
        t = i/RATE
        click = rng.uniform(-1, 1)*math.exp(-t*420)
        ring = .22*math.sin(math.tau*3150*t)*math.exp(-t*46)+.12*math.sin(math.tau*4720*t)*math.exp(-t*60)
        samples.append(click+ring)
    return samples


if __name__ == "__main__":
    write("phone_buzz.wav", buzz())
    write("light_switch.wav", switch())
