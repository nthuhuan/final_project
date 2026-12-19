"""Reproduce the original, seamless wind and turbine loops (no external samples)."""
from array import array
import math
from pathlib import Path
from random import Random
import sys
import wave


RATE = 22050
SECONDS = 4
DESTINATION = Path(__file__).resolve().parents[1] / "assets" / "audio"


def filtered_noise(seed, cutoff):
    rng = Random(seed)
    noise = [rng.uniform(-1, 1) for _ in range(RATE * SECONDS)]
    state = 0.0
    # Repeating the source settles the filter to its periodic boundary state.
    for _ in range(3):
        result = []
        for sample in noise:
            state += cutoff * (sample - state)
            result.append(state)
    return noise, result


def write(name, samples):
    peak = max(abs(v) for v in samples)
    pcm = array("h", (round(sample / peak * 24575) for sample in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(DESTINATION / name), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(pcm.tobytes())


def main():
    white, low = filtered_noise(20261212, 0.07)
    wind = []
    for i, (noise, soft) in enumerate(zip(white, low)):
        t = i / RATE
        swell = 0.70 + 0.18 * math.sin(math.tau * t / SECONDS) + 0.08 * math.sin(math.tau * t)
        wind.append(swell * (soft * 1.8 + noise * 0.10))
    write("campus_wind.wav", wind)

    white, low = filtered_noise(194988, 0.035)
    jet = []
    for i, (noise, rumble) in enumerate(zip(white, low)):
        t = i / RATE
        phase = math.tau * t
        rotation = 1 + 0.10 * math.sin(phase * 6)
        engine = (0.10 * math.sin(phase * 72) + 0.065 * math.sin(phase * 144)
                  + 0.035 * math.sin(phase * 288) + 0.018 * math.sin(phase * 1008))
        jet.append(rotation * engine + rumble * 1.9 + noise * 0.06)
    write("campus_jet.wav", jet)


if __name__ == "__main__":
    main()
