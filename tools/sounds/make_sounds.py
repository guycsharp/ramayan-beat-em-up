"""Makes every sound effect and all the music of the game from scratch, without any recordings.

Needs numpy and ffmpeg. From the game's folder:
python tools/sounds/make_sounds.py assets/audio [NAME ...]
"""
import os
import subprocess
import sys
import wave
import zlib

import numpy as np

RATE = 44100
random = np.random.default_rng(1)


# Building blocks

def seconds(length):
    return np.arange(int(length * RATE)) / RATE


def noise(length):
    return random.uniform(-1, 1, int(length * RATE))


def band(sound, low, high):
    """Keeps only the pitches between low and high, with soft edges."""
    size = len(sound)
    pitch = np.fft.rfftfreq(size, 1 / RATE)
    keep = 1 / (1 + (low / np.maximum(pitch, 1)) ** 4) / (1 + (pitch / high) ** 4)
    return np.fft.irfft(np.fft.rfft(sound) * keep, size)


def fade(length, attack, decay):
    t = seconds(length)
    return np.minimum(t / max(attack, 1e-4), 1) * np.exp(-np.maximum(t - attack, 0) / decay)


def tone(pitch, shape=((1, 1.0),)):
    """pitch holds the frequency at every moment, shape the overtones and how loud each is."""
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    return sum(loud * np.sin(phase * number) for number, loud in shape)


def slide(length, start, end, speed):
    return end + (start - end) * np.exp(-seconds(length) / speed)


def ringing(length, overtones, decay):
    t = seconds(length)
    return sum(loud * np.sin(2 * np.pi * pitch * t + index) * np.exp(-t / (decay / (1 + index * 0.35)))
               for index, (pitch, loud) in enumerate(overtones))


def swept_noise(length, start, end, width=0.6):
    """A rush of air whose pitch moves from start to end."""
    source = noise(length)
    pieces = 24
    result = np.zeros(len(source))
    places = np.linspace(0, len(source), pieces + 1)
    middle = np.arange(len(source))
    for index in range(pieces):
        centre = start * (end / start) ** (index / (pieces - 1))
        at = (places[index] + places[index + 1]) / 2
        window = np.clip(1 - abs(middle - at) * pieces / len(source), 0, 1)
        result += band(source, centre * (1 - width / 2), centre * (1 + width)) * window
    return result / np.abs(result).max()


def layers(*parts):
    """Each part is a sound, or a sound, its loudness and when it starts."""
    parts = [part if isinstance(part, tuple) else (part, 1.0, 0.0) for part in parts]
    size = max(len(sound) + int(at * RATE) for sound, _, at in parts)
    result = np.zeros(size)
    for sound, loud, at in parts:
        start = int(at * RATE)
        result[start:start + len(sound)] += sound * loud
    return result


# Instruments. Each returns one note.

def pluck(pitch, length, bright=1.0):
    """A string in the manner of a veena, with the buzz that blooms after the pluck."""
    t = seconds(max(length, 0.5) + 0.7)
    result = np.zeros(len(t))
    for number in range(1, 15):
        if pitch * number > 9000:
            break
        bloom = 1 + 0.9 * np.sin(np.pi * np.minimum(t * 3.5, 1)) * (number > 3)
        loud = np.sin(number * 0.9) ** 2 / number ** (1.35 - 0.35 * bright) + 0.12 / number
        stretch = number * (1 + 0.00012 * number ** 2)
        result += loud * bloom * np.sin(2 * np.pi * pitch * stretch * t) * np.exp(-t * (1.1 + 0.42 * number))
    result *= np.minimum(t / 0.003, 1) * np.minimum((t[-1] - t) / 0.15, 1)
    return result


def flute(pitch, length, before=None):
    """A bamboo flute that slides in from the note before."""
    t = seconds(length + 0.12)
    start = before or pitch * 0.97
    path = pitch + (start - pitch) * np.exp(-t / 0.035)
    path = path * (1 + 0.0055 * np.sin(2 * np.pi * 5.3 * t) * np.clip((t - 0.18) / 0.25, 0, 1))
    body = tone(path, ((1, 1.0), (2, 0.28), (3, 0.13), (4, 0.03)))
    breath = band(random.uniform(-1, 1, len(t)), pitch * 1.5, 6500) * 0.10
    shape = np.minimum(t / 0.05, 1) * np.minimum((t[-1] - t) / 0.11, 1)
    return (body * (0.88 + 0.12 * np.sin(2 * np.pi * 5.3 * t)) + breath) * shape


def horn(pitch, length, before=None):
    """A reed horn in the manner of a nagaswaram, for war."""
    t = seconds(length + 0.08)
    start = before or pitch * 0.95
    path = pitch + (start - pitch) * np.exp(-t / 0.03)
    path = path * (1 + 0.007 * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - 0.15) / 0.2, 0, 1))
    shape = [(number, np.exp(-((number * pitch - 1050) / 900) ** 2) + 0.25 / number)
             for number in range(1, 13) if number * pitch < 8000]
    return tone(path, shape) * 0.45 * np.minimum(t / 0.03, 1) * np.minimum((t[-1] - t) / 0.07, 1)


def strings(pitch, length):
    """A soft held chord note."""
    t = seconds(length + 0.6)
    shape = [(number, 1 / number ** 1.7) for number in range(1, 9) if number * pitch < 6000]
    voices = sum(tone(np.full(len(t), pitch * detune) * (1 + 0.002 * np.sin(2 * np.pi * 4.6 * t + turn)), shape)
                 for detune, turn in ((0.997, 0), (1.0, 2), (1.0035, 4)))
    return voices / 3 * np.minimum(t / 0.35, 1) * np.minimum((t[-1] - t) / 0.55, 1)


def low_drum():
    return tone(slide(0.5, 125, 72, 0.045)) * fade(0.5, 0.002, 0.16) + band(noise(0.5), 200, 1500) * fade(0.5, 0.001, 0.012) * 0.7


def high_drum():
    return ringing(0.3, ((310, 1), (622, 0.6), (935, 0.35), (1240, 0.12)), 0.09) * 0.6 + band(noise(0.3), 1500, 6000) * fade(0.3, 0.001, 0.01) * 0.7


def tap_drum():
    return ringing(0.12, ((430, 1), (870, 0.4)), 0.025) * 0.4 + band(noise(0.12), 900, 5000) * fade(0.12, 0.001, 0.012) * 0.5


def war_drum():
    return (tone(slide(0.9, 105, 48, 0.06)) * fade(0.9, 0.002, 0.26) * 1.3
            + band(noise(0.9), 80, 900) * fade(0.9, 0.001, 0.05) * 1.1)


def stick():
    return band(noise(0.15), 700, 5500) * fade(0.15, 0.001, 0.022) * 1.2 + ringing(0.15, ((220, 0.5),), 0.03)


def bells():
    return ringing(0.9, ((3120, 0.5), (3190, 0.5), (5240, 0.35), (7610, 0.2)), 0.28) * 0.35


def shaker():
    return band(noise(0.09), 4500, 11000) * fade(0.09, 0.015, 0.02) * 0.6


def gong():
    return ringing(3.0, ((82, 1), (131, 0.7), (196, 0.6), (287, 0.45), (411, 0.3), (603, 0.22), (892, 0.12)), 1.4)


# Music

class Track:
    """A piece that repeats without a seam: whatever rings past the end carries on at the start."""

    def __init__(self, beats_per_minute, bars, scale, base, beats_in_bar=4):
        self.beat = 60 / beats_per_minute
        self.beats_in_bar = beats_in_bar
        self.bars = bars
        self.scale = scale
        self.base = base
        self.size = int(bars * beats_in_bar * self.beat * RATE)
        self.dry = np.zeros((self.size, 2))
        self.echo = np.zeros((self.size, 2))

    def pitch(self, step):
        """Step 0 is the home note. One octave higher is as many steps up as the scale has."""
        octave, place = divmod(step, len(self.scale))
        return self.base * 2 ** (octave + self.scale[place] / 12)

    def add(self, sound, beat, loud, side=0.0, echo=0.25):
        places = (int(beat * self.beat * RATE) + np.arange(len(sound))) % self.size
        both = sound[:, None] * loud * np.array([1 - max(side, 0), 1 + min(side, 0)])
        np.add.at(self.dry, places, both)
        np.add.at(self.echo, places, both * echo)

    def melody(self, instrument, tune, bar, loud, octave=0, side=0.0, echo=0.35):
        """A tune is steps of the scale with lengths in beats: "4/1.5 -/1 3". "-" is a rest."""
        beat = bar * self.beats_in_bar
        before = None
        length = 1.0
        for word in tune.split():
            step, _, given = word.partition("/")
            length = float(given) if given else length
            if step != "-":
                pitch = self.pitch(int(step) + octave * len(self.scale))
                if instrument is pluck:
                    note = pluck(pitch, length * self.beat)
                else:
                    note = instrument(pitch, length * self.beat, before)
                self.add(note, beat, loud * random.uniform(0.92, 1.0), side, echo)
                before = pitch
            else:
                before = None
            beat += length

    def rhythm(self, drums, pattern, bars, loud, side=0.0, echo=0.12):
        """One letter for each equal part of a bar. Capitals are louder, dots are silent."""
        step = self.beats_in_bar / len(pattern)
        for bar in bars:
            for index, letter in enumerate(pattern):
                if letter == ".":
                    continue
                strength = loud * (1.0 if letter.isupper() else 0.55) * random.uniform(0.88, 1.0)
                swing = random.normal(0, 0.004)
                self.add(drums[letter.lower()](), max(bar * self.beats_in_bar + index * step + swing, 0),
                         strength, side, echo)

    def drone(self, loud, fifth=7):
        """The four strings of a tanpura, over and over."""
        notes = [self.base * 2 ** ((fifth - 12) / 12), self.base, self.base, self.base / 2]
        count = self.bars * self.beats_in_bar
        for beat in range(count):
            self.add(pluck(notes[beat % 4], self.beat * 3.2, 1.4), beat, loud, (beat % 4 - 1.5) * 0.25, 0.5)

    def chords(self, steps, loud, bars_each=2):
        for index in range(self.bars // bars_each):
            for step in steps[index % len(steps)]:
                note = strings(self.pitch(step), bars_each * self.beats_in_bar * self.beat)
                self.add(note, index * bars_each * self.beats_in_bar, loud, (step % 3 - 1) * 0.4, 0.5)

    def finished(self):
        length = 2.2
        room = random.normal(size=(int(length * RATE), 2)) * np.exp(-seconds(length) / 0.42)[:, None]
        room = np.stack([band(room[:, side], 250, 5200) for side in (0, 1)], axis=1)
        room /= np.sqrt((room ** 2).sum(axis=0))
        room = np.vstack([room, np.zeros((max(self.size - len(room), 0), 2))])[:self.size]
        wet = np.fft.irfft(np.fft.rfft(self.echo, axis=0) * np.fft.rfft(room, axis=0), self.size, axis=0)
        return self.dry + wet * 1.3


TABLA = {"g": low_drum, "n": high_drum, "t": tap_drum, "s": shaker, "b": bells}
WAR = {"d": war_drum, "k": stick, "g": low_drum, "b": bells, "s": shaker}
BRIGHT = (0, 2, 4, 7, 9)
RAIN = (0, 2, 5, 7, 10)
HEROIC = (0, 2, 4, 7, 11)
NIGHT = (0, 3, 5, 8, 10)
DAWN = (0, 1, 4, 5, 7, 8, 11)
DREAD = (0, 1, 3, 6, 7, 8, 11)


def music_menu():
    track = Track(72, 16, BRIGHT, 146.83)
    track.drone(0.16)
    track.chords([(0, 2, 3), (-1, 1, 3), (0, 2, 4), (0, 2, 3)], 0.10, 4)
    tune_a = "2/1.5 3/0.5 4/2 5/1.5 4/0.5 3/2 2/1 3/1 2/0.5 1/0.5 0/3 -/2"
    tune_b = "5/1.5 6/0.5 7/2 6/1 5/1 4/2 3/1 4/1 5/0.5 4/0.5 3/3 -/2"
    for bar, tune in ((0, tune_a), (4, tune_b), (8, tune_a), (12, "4/1 5/1 4/1 3/1 2/2 3/2 1/1.5 2/0.5 0/4 -/2")):
        track.melody(flute, tune, bar, 0.30, 1)
    track.melody(pluck, "0/1 2 3 5 3 2 3 2 1 3 4 6 4 3 1 3 " * 4, 0, 0.13, 1, 0.35)
    track.rhythm(TABLA, "g..t.nt.g.t..nt.", range(8, 16), 0.22)
    track.rhythm(TABLA, "b.......", range(0, 16, 2), 0.10, 0.5, 0.5)
    return track


def music_forest():
    track = Track(104, 24, BRIGHT, 164.81)
    track.drone(0.10)
    track.chords([(0, 2, 3), (-1, 1, 4), (0, 3, 4), (0, 2, 3)], 0.06, 2)
    riff = "0/0.5 2 3 2 4 3 2 1 0 2 3 5 4 3 2 3 "
    track.melody(pluck, riff * 12, 0, 0.17, 1, 0.3)
    tune_a = "5/1 4/0.5 3/0.5 4/2 3/1 2/0.5 1/0.5 2/2 0/1 1/0.5 2/0.5 3/1 5/1 4/3 -/1"
    tune_b = "7/1.5 6/0.5 5/1 6/1 5/0.5 4/0.5 3/1 4/2 5/1 4/0.5 3/0.5 2/1 1/1 0/3 -/1"
    for bar, tune in ((4, tune_a), (8, tune_a), (12, tune_b), (16, tune_b), (20, tune_a)):
        track.melody(flute, tune, bar, 0.27, 1)
    track.rhythm(TABLA, "G.tnt.n.g.tnG.nt", range(24), 0.34)
    track.rhythm(TABLA, "..s...s.", range(4, 24), 0.22, -0.4)
    return track


def music_river():
    track = Track(88, 20, RAIN, 146.83)
    track.drone(0.12)
    track.chords([(0, 2, 3), (-1, 1, 3), (0, 2, 4), (0, 1, 3)], 0.09, 2)
    track.melody(pluck, "0/0.5 3 5 7 5 3 4 3 1 3 6 8 6 3 4 3 " * 10, 0, 0.15, 1, 0.35)
    tune_a = "3/2 4/1 5/1 4/1.5 3/0.5 2/2 1/1 2/1 3/1 2/0.5 1/0.5 0/3 -/1"
    tune_b = "5/2 6/1 7/1 6/1.5 5/0.5 4/2 5/1 4/1 3/1 2/1 3/3 -/1"
    for bar, tune in ((4, tune_a), (8, tune_b), (12, tune_a), (16, tune_b)):
        track.melody(flute, tune, bar, 0.27, 1)
    track.rhythm(TABLA, "g..n..g.t.n.", range(2, 20), 0.30)
    track.rhythm(TABLA, "b...", range(0, 20, 2), 0.09, 0.4, 0.6)
    return track


def music_cave():
    track = Track(76, 16, DAWN, 110.0)
    track.drone(0.17, 7)
    track.chords([(0, 4), (1, 4), (0, 5), (-1, 3)], 0.12, 4)
    for bar, tune in ((2, "4/3 5/1 4/2 3/1 2/1 1/3 0/3 -/2"), (6, "7/3 8/1 7/2 6/1 5/1 4/4 -/4"),
                      (10, "4/2 3/1 2/1 1/2 2/1 1/1 0/5 -/3")):
        track.melody(flute, tune, bar, 0.22, 1, -0.2, 0.7)
    track.melody(pluck, "0/2 1/1 0/1 4/2 -/2 5/2 4/1 3/1 1/2 -/2 " * 4, 0, 0.18, 1, 0.4, 0.7)
    track.rhythm(WAR, "D.....g.", range(0, 16), 0.32, 0, 0.5)
    track.rhythm({"k": tap_drum}, "...k..k.....k...", range(4, 16), 0.16, 0.5, 0.8)
    return track


def music_war():
    track = Track(126, 32, NIGHT, 146.83)
    track.chords([(0, 3), (0, 3), (-1, 2), (0, 3)], 0.08, 2)
    track.melody(pluck, "0/0.5 0 2 0 3 2 0 -1 0 0 2 3 4 3 2 -1 " * 16, 0, 0.24, 0, -0.2, 0.1)
    tune_a = "5/1.5 7/0.5 6/1 5/1 4/1.5 3/0.5 2/2 3/1 4/1 5/1 3/1 2/3 -/1"
    tune_b = "7/1 7/0.5 8/0.5 7/1 5/1 6/1 5/0.5 4/0.5 5/2 4/1 3/1 2/1 3/1 0/3 -/1"
    for bar, tune in ((4, tune_a), (8, tune_a), (12, tune_b), (20, tune_a), (24, tune_b), (28, tune_b)):
        track.melody(horn, tune, bar, 0.19, 0, 0.15)
    track.melody(flute, "5/4 4/4 3/2 4/2 2/4", 16, 0.22, 1)
    track.rhythm(WAR, "D.k.d.kkD.kdk.kk", range(32), 0.42)
    track.rhythm(WAR, "..s...s...s...ss", range(32), 0.24, 0.4)
    return track


def music_lanka():
    track = Track(116, 28, DAWN, 130.81)
    track.chords([(0, 2, 4), (1, 3, 5), (0, 2, 4), (-1, 1, 4)], 0.09, 2)
    track.melody(pluck, "0/0.5 4 2 4 1 4 2 1 0 4 5 4 3 2 1 2 " * 14, 0, 0.21, 0, -0.25, 0.15)
    tune_a = "4/1 5/0.5 4/0.5 3/1 2/1 1/1.5 2/0.5 0/2 2/1 3/1 4/1 6/1 7/3 -/1"
    tune_b = "7/1 8/0.5 7/0.5 6/1 5/1 4/1.5 5/0.5 4/2 3/1 2/1 1/1 2/1 0/3 -/1"
    for bar, tune in ((4, tune_a), (8, tune_b), (16, tune_a), (20, tune_b), (24, tune_b)):
        track.melody(horn, tune, bar, 0.19, 1, 0.15)
    track.rhythm(WAR, "D..kd.k.D.k.d.kk", range(28), 0.40)
    track.rhythm(TABLA, "g.tnt.n.g.tng.nt", range(12, 28), 0.26, 0.3)
    track.rhythm(WAR, "b...", range(0, 28, 2), 0.10, -0.4, 0.5)
    return track


def music_boss():
    track = Track(148, 32, DREAD, 130.81)
    track.chords([(0, 4), (1, 5), (0, 4), (-1, 3)], 0.10, 2)
    track.melody(pluck, "0/0.5 0 1 0 2 0 1 -1 0 0 4 3 2 1 0 -1 " * 16, 0, 0.27, 0, -0.2, 0.08)
    tune_a = "4/1.5 5/0.5 4/1 3/1 2/2 1/2 0/1 1/1 2/1 3/1 4/3 -/1"
    tune_b = "7/1 8/1 7/1 6/1 5/1.5 4/0.5 5/2 4/1 3/1 2/1 1/1 0/3 -/1"
    for bar, tune in ((4, tune_a), (8, tune_b), (12, tune_a), (20, tune_b), (24, tune_a), (28, tune_b)):
        track.melody(horn, tune, bar, 0.20, 1, 0.1)
    track.rhythm(WAR, "D.kkd.kkDkkdkdkk", range(32), 0.44)
    track.rhythm(WAR, "D.......", range(0, 32), 0.30)
    track.rhythm(WAR, "s.s.s.s.", range(16, 32), 0.2, 0.4)
    return track


# Effects

def swing(high):
    return swept_noise(0.24, high * 0.5, high, 0.7) * fade(0.24, 0.07, 0.06)


def thump(pitch, length=0.3):
    return tone(slide(length, pitch * 2.2, pitch, 0.03)) * fade(length, 0.002, length / 3.5)


def crack(low, high, decay, length=0.3):
    return band(noise(length), low, high) * fade(length, 0.001, decay)


def clang(pitch):
    return ringing(0.5, ((pitch, 1), (pitch * 1.47, 0.7), (pitch * 2.09, 0.5), (pitch * 2.93, 0.3)), 0.11)


def notes(pitches, gap, instrument=pluck, length=0.4):
    return layers(*[(instrument(pitch, length), 0.5, index * gap) for index, pitch in enumerate(pitches)])


def conch():
    """The blast of a shell, before magic."""
    t = seconds(1.1)
    path = 233 * (1 - 0.18 * np.exp(-t / 0.09)) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))
    body = tone(path, ((1, 1), (2, 0.55), (3, 0.3), (4, 0.16), (5, 0.08)))
    return (body + band(noise(1.1), 300, 2500) * 0.12) * np.minimum(t / 0.12, 1) * np.minimum((1.1 - t) / 0.35, 1)


def roar(low, length):
    t = seconds(length)
    rough = 1 + 0.5 * np.sign(np.sin(2 * np.pi * 27 * t)) * np.abs(np.sin(2 * np.pi * 27 * t)) ** 0.5
    path = low * (1.25 - 0.45 * t / length) * (1 + 0.03 * band(noise(length), 5, 60))
    body = tone(path, [(number, 1 / number ** 0.7) for number in range(1, 16)])
    return band(body * rough + noise(length) * 1.2, 70, 1300) * np.minimum(t / 0.08, 1) * np.minimum((length - t) / 0.4, 1)


def boom(length=1.6):
    return layers(thump(42, length), (crack(40, 500, length / 5, length), 1.6, 0.0))


def crumble(length):
    result = np.zeros(int(length * RATE))
    for _ in range(26):
        at = int(random.uniform(0, length - 0.2) ** 1.2 * RATE)
        piece = crack(random.uniform(90, 400), random.uniform(700, 2200), 0.03, 0.15) * random.uniform(0.2, 1)
        size = min(len(piece), len(result) - at)
        result[at:at + size] += piece[:size]
    return result


def crackle(length, high=6000):
    sparks = noise(length) * (random.random(int(length * RATE)) > 0.9985) * 14
    return band(sparks, 800, high)


EFFECTS = {
    "swing_1": lambda: swing(1500), "swing_2": lambda: swing(1900), "swing_3": lambda: swing(1200),
    "hit_blade_1": lambda: layers((clang(1450), 0.35, 0), (crack(900, 6000, 0.035), 1.0, 0), (thump(85), 0.6, 0)),
    "hit_blade_2": lambda: layers((clang(1720), 0.3, 0), (crack(1200, 7000, 0.03), 1.0, 0), (thump(95), 0.6, 0)),
    "hit_blunt_1": lambda: layers((thump(62), 1.2, 0), (crack(150, 1800, 0.03), 1.0, 0)),
    "hit_blunt_2": lambda: layers((thump(74), 1.2, 0), (crack(200, 2300, 0.025), 1.0, 0)),
    "hit_pierce": lambda: layers((crack(1800, 8000, 0.018), 1.0, 0), (thump(120, 0.2), 0.7, 0.005)),
    "hit_fire": lambda: layers((swept_noise(0.6, 1600, 250) * fade(0.6, 0.01, 0.16), 1.0, 0), (crackle(0.6), 0.6, 0), (thump(60), 0.6, 0)),
    "hit_water": lambda: layers((swept_noise(0.5, 3500, 500) * fade(0.5, 0.004, 0.11), 1.0, 0), (thump(110, 0.2), 0.4, 0)),
    "hit_wind": lambda: swept_noise(0.5, 400, 1500) * fade(0.5, 0.12, 0.12),
    "hit_lightning": lambda: layers((crack(1500, 12000, 0.05, 0.6), 1.2, 0), (crackle(0.6, 10000), 1.0, 0), (thump(50, 0.6), 0.8, 0.02)),
    "launch": lambda: layers((ringing(0.3, ((190, 1), (381, 0.6), (575, 0.3)), 0.07), 0.5, 0), (swing(2400), 0.8, 0.01)),
    "grab": lambda: layers((swing(900), 0.7, 0), (thump(90, 0.2), 0.7, 0.1)),
    "rally": lambda: layers((war_drum(), 0.8, 0), (war_drum(), 1.0, 0.17), (stick(), 0.8, 0.30)),
    "shockwave": lambda: boom(1.1),
    "jump": lambda: swept_noise(0.22, 500, 1100) * fade(0.22, 0.05, 0.05),
    "defeat": lambda: layers((swept_noise(0.4, 900, 200) * fade(0.4, 0.03, 0.1), 0.5, 0), (thump(55, 0.4), 1.2, 0.2), (crack(100, 1100, 0.05), 0.8, 0.2)),
    "boss_appears": lambda: layers((gong(), 0.8, 0), (war_drum(), 1.0, 0), (war_drum(), 1.0, 0.35), (roar(75, 1.5), 0.5, 0.2)),
    "fury": lambda: roar(95, 1.4),
    "yield": lambda: notes((523, 392, 330), 0.18, flute, 0.3),
    "fruit": lambda: notes((587, 740, 880, 1175), 0.07),
    "go": lambda: notes((880, 1175), 0.12),
    "victory": lambda: layers((notes((294, 370, 440, 587, 740, 880), 0.13, horn, 0.24), 0.7, 0), (horn(587, 1.2), 0.4, 0.8), (horn(880, 1.2), 0.35, 0.8), (gong(), 0.35, 0.8), (war_drum(), 0.8, 0.8)),
    "fallen": lambda: layers((notes((440, 392, 349, 294), 0.32, flute, 0.42), 0.9, 0), (gong(), 0.35, 0.96)),
    "menu_move": lambda: tap_drum(),
    "menu_choose": lambda: layers((high_drum(), 0.7, 0), (notes((587, 880), 0.06), 0.6, 0)),
    "magic_begin": conch,
    "magic_fire": lambda: layers((boom(1.7), 0.8, 0), (swept_noise(1.7, 2200, 180) * fade(1.7, 0.02, 0.5), 1.0, 0), (crackle(1.7), 0.9, 0)),
    "magic_water": lambda: layers((swept_noise(1.8, 350, 2800) * fade(1.8, 0.35, 0.4), 1.0, 0), (boom(1.2), 0.5, 0)),
    "magic_wind": lambda: layers((swept_noise(1.7, 300, 1800) * fade(1.7, 0.4, 0.4), 1.0, 0), (swept_noise(1.4, 1500, 400) * fade(1.4, 0.2, 0.4), 0.7, 0.3)),
    "magic_light": lambda: layers((crack(900, 12000, 0.09, 1.6), 1.0, 0), (boom(1.6), 0.8, 0.03), (notes((1175, 1480, 1760, 2349), 0.05), 0.35, 0), *[(crack(1500, 9000, 0.03), 0.6, 0.1 * n) for n in range(1, 7)]),
    "magic_earth": lambda: layers((boom(1.8), 1.0, 0), (crumble(1.8), 0.9, 0)),
    "magic_roar": lambda: layers((roar(80, 1.4), 1.0, 0), (boom(1.6), 0.8, 0.1), (crumble(1.8), 0.9, 0.1)),
}
# Heard so often that they must stay in the background.
QUIET = {"swing": 0.4, "jump": 0.4, "menu_move": 0.4, "menu_choose": 0.6, "launch": 0.7, "go": 0.6}
MUSIC = {name[len("music_"):]: made for name, made in list(globals().items()) if name.startswith("music_")}


def save(sound, path, loudness):
    """Even loudness for all, with the loudest peaks rounded off."""
    sound = sound / np.sqrt((sound ** 2).mean()) * loudness
    sound = np.tanh(sound * 1.1) / 1.1 * 0.95
    channels = 1 if sound.ndim == 1 else sound.shape[1]
    plain = path[:-4] + ".wav"
    with wave.open(plain, "wb") as file:
        file.setnchannels(channels)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((sound * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", plain, "-c:a", "libvorbis",
                    "-q:a", "4", path], check=True)
    os.remove(plain)


def main(folder, names):
    global random
    os.makedirs(os.path.join(folder, "music"), exist_ok=True)
    os.makedirs(os.path.join(folder, "effects"), exist_ok=True)
    for name, made in {**EFFECTS, **MUSIC}.items():
        if names and name not in names:
            continue
        # The same sound every time, whichever others are made with it.
        random = np.random.default_rng(zlib.crc32(name.encode()))
        if name in MUSIC:
            save(made().finished(), os.path.join(folder, "music", name + ".ogg"), 0.13)
        else:
            sound = made()
            # Short sounds are compared by their loudest part, or the long ones would drown them.
            loud = np.sqrt(np.convolve(sound ** 2, np.ones(2205) / 2205, "same").max())
            save(sound, os.path.join(folder, "effects", name + ".ogg"),
                 0.28 * QUIET.get(name.rstrip("_123"), 1.0) * np.sqrt((sound ** 2).mean()) / loud)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
