"""
Makes every sound of The Last Cipher of Eden from scratch (no downloaded files, so there is no
licence to worry about: the sounds belong to the team).

Writes WAV files (22 050 Hz, mono, 16-bit) to Assets/Resources/Sounds. AudioManager loads them
by name, so a sound can be replaced later by any WAV with the same file name.

Run from the TheLastCipherOfEden folder (only needs Python 3):
    python Tools/SoundMaker/make_sounds.py
"""
import math
import os
import random
import struct
import wave

RATE = 22050
TAU = 2 * math.pi
random.seed(413)   # the same sounds every time the script runs

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Assets", "Resources", "Sounds"))


def note(name):
    """Frequency of a note such as 'A4' or 'C#5'."""
    names = {"C": -9, "C#": -8, "D": -7, "D#": -6, "Eb": -6, "E": -5, "F": -4, "F#": -3,
             "G": -2, "G#": -1, "Ab": -1, "A": 0, "A#": 1, "Bb": 1, "B": 2}
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((names[pitch] + 12 * (octave - 4)) / 12)


def buffer(seconds):
    return [0.0] * int(seconds * RATE)


def add_tone(buf, start, length, freq, volume, attack=0.005, decay=None, release=0.05,
             harmonics=(1.0,), wrap=False, slide_to=None, vibrato=0.0):
    """
    Adds one tone to buf.
    decay      exponential fade time in seconds (bell-like); None keeps the volume flat.
    harmonics  strength of the 1st, 2nd, 3rd ... harmonic.
    wrap       write past the end back at the start (for seamless music loops).
    slide_to   frequency at the end of the tone (for falling or rising sounds).
    """
    n = int(length * RATE)
    s0 = int(start * RATE)
    total = len(buf)
    phase = 0.0
    for i in range(n):
        t = i / RATE
        f = freq if slide_to is None else freq + (slide_to - freq) * (i / n)
        if vibrato:
            f *= 1 + vibrato * math.sin(TAU * 5 * t)
        phase += TAU * f / RATE
        env = min(1.0, t / attack) if attack > 0 else 1.0
        if decay:
            env *= math.exp(-t / decay)
        if t > length - release:
            env *= max(0.0, (length - t) / release)
        v = 0.0
        for k, h in enumerate(harmonics, 1):
            v += h * math.sin(phase * k)
        idx = s0 + i
        if wrap:
            idx %= total
        elif idx >= total:
            break
        buf[idx] += volume * env * v


def add_noise(buf, start, length, volume, decay=0.02):
    s0 = int(start * RATE)
    last = 0.0
    for i in range(int(length * RATE)):
        if s0 + i >= len(buf):
            break
        last = 0.6 * last + 0.4 * random.uniform(-1, 1)   # softened noise
        buf[s0 + i] += volume * last * math.exp(-(i / RATE) / decay)


LOUDNESS = 1.15   # every sound is made this much louder than its peak below (never above 0.98)


def save(name, buf, peak=0.85):
    peak = min(0.98, peak * LOUDNESS)
    top = max(1e-9, max(abs(v) for v in buf))
    scale = peak / top
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v * scale)) * 32767)) for v in buf))
    print(f"  {name + '.wav':18} {len(buf) / RATE:5.2f} s")


BELL = (1.0, 0.0, 0.35, 0.0, 0.12)   # odd harmonics: a soft, clear bell
WARM = (1.0, 0.45, 0.2, 0.1)         # all harmonics: a warmer tone


# ============================================================ effects

def click():
    b = buffer(0.06)
    add_tone(b, 0, 0.06, 1500, 0.6, attack=0.001, decay=0.012, release=0.01)
    add_noise(b, 0, 0.03, 0.25, decay=0.004)
    save("click", b, peak=0.5)


def correct():
    b = buffer(0.7)
    add_tone(b, 0.00, 0.35, note("E5"), 0.5, decay=0.18, harmonics=BELL)
    add_tone(b, 0.11, 0.59, note("B5"), 0.5, decay=0.25, harmonics=BELL)
    save("correct", b)


def wrong():
    b = buffer(0.55)
    add_tone(b, 0.00, 0.22, 196, 0.5, attack=0.01, release=0.04, harmonics=WARM, slide_to=185)
    add_tone(b, 0.20, 0.35, 165, 0.5, attack=0.01, release=0.12, harmonics=WARM, slide_to=140)
    save("wrong", b, peak=0.7)


def bug_out():
    """Three correct in a row: a Bug is driven out of the cell."""
    b = buffer(0.9)
    for i, n in enumerate(["C5", "E5", "G5", "C6"]):
        add_tone(b, i * 0.08, 0.9 - i * 0.08, note(n), 0.4, decay=0.22, harmonics=BELL)
    save("bug_out", b)


def tick():
    """The last 5 seconds of the timer."""
    b = buffer(0.09)
    add_tone(b, 0, 0.09, 950, 0.6, attack=0.001, decay=0.02, release=0.02, harmonics=(1.0, 0.0, 0.3))
    save("tick", b, peak=0.55)


def clock_tick():
    """The timer, every second (first half of a tick-tock)."""
    b = buffer(0.07)
    add_tone(b, 0, 0.07, 720, 0.6, attack=0.001, decay=0.012, release=0.015, harmonics=(1.0, 0.0, 0.25))
    add_noise(b, 0, 0.02, 0.2, decay=0.003)
    save("clock_tick", b, peak=0.45)


def clock_tock():
    """The timer, every second (second half of a tick-tock: a little lower)."""
    b = buffer(0.07)
    add_tone(b, 0, 0.07, 560, 0.6, attack=0.001, decay=0.014, release=0.015, harmonics=(1.0, 0.0, 0.25))
    add_noise(b, 0, 0.02, 0.2, decay=0.003)
    save("clock_tock", b, peak=0.45)


def time_up():
    """The time ran out: three quick alarm beeps."""
    b = buffer(0.62)
    for i in range(3):
        add_tone(b, i * 0.19, 0.13, 1046, 0.5, attack=0.003, release=0.02, harmonics=(1.0, 0.0, 0.33, 0.0, 0.2))
    save("time_up", b, peak=0.7)


def level_complete():
    b = buffer(1.6)
    for i, n in enumerate(["C5", "E5", "G5"]):
        add_tone(b, i * 0.12, 1.0, note(n), 0.35, decay=0.4, harmonics=BELL)
    for n in ["C5", "E5", "G5", "C6"]:
        add_tone(b, 0.42, 1.18, note(n), 0.25, decay=0.6, harmonics=BELL)
    save("level_complete", b)


def boss():
    """The Boss Bug appears: a low, growing rumble."""
    b = buffer(2.6)
    add_tone(b, 0, 2.6, 55, 0.6, attack=1.2, release=0.8, harmonics=WARM, vibrato=0.01)
    add_tone(b, 0, 2.6, 58.3, 0.4, attack=1.4, release=0.8, harmonics=WARM)   # a clashing second voice
    add_tone(b, 0.9, 1.7, note("D3"), 0.25, attack=0.6, release=0.6, harmonics=WARM, slide_to=note("C#3"))
    add_noise(b, 0, 2.6, 0.1, decay=1.5)
    save("boss", b, peak=0.8)


def victory():
    b = buffer(3.2)
    for i, n in enumerate(["G4", "C5", "E5", "G5"]):
        add_tone(b, i * 0.14, 0.5, note(n), 0.35, decay=0.25, harmonics=BELL)
    for n in ["C4", "G4", "C5", "E5", "G5", "C6"]:
        add_tone(b, 0.62, 2.55, note(n), 0.22, attack=0.02, decay=1.1, harmonics=BELL)
    save("victory", b)


def defeat():
    """Game over and the bad ending."""
    b = buffer(2.8)
    for i, n in enumerate(["E4", "D4", "C4"]):
        add_tone(b, i * 0.35, 0.7, note(n), 0.35, attack=0.02, decay=0.45, harmonics=WARM)
    for n in ["A2", "E3", "A3", "C4"]:
        add_tone(b, 1.05, 1.75, note(n), 0.2, attack=0.05, decay=0.9, harmonics=WARM)
    save("defeat", b, peak=0.75)


# ============================================================ music (seamless loops)

def pad_chord(buf, start, length, names, volume):
    for n in names:
        f = note(n)
        for detune in (0.9985, 1.0015):   # two slightly different voices sound fuller
            add_tone(buf, start, length + 1.5, f * detune, volume, attack=1.2, release=1.5,
                     harmonics=(1.0, 0.25, 0.08), wrap=True)


def music_main():
    """Calm and a little mysterious: A minor, 24 seconds."""
    chords = [["A3", "C4", "E4"], ["F3", "A3", "C4"], ["C3", "E3", "G3", "C4"],
              ["G3", "B3", "D4"], ["A3", "C4", "E4"], ["E3", "G#3", "B3"]]
    length = 4.0
    b = buffer(length * len(chords))
    for i, chord in enumerate(chords):
        start = i * length
        pad_chord(b, start, length, chord, 0.06)
        root = note(chord[0]) / 2
        add_tone(b, start, length + 1.0, root, 0.12, attack=0.4, release=1.0, harmonics=(1.0, 0.3), wrap=True)
        # a slow bell melody on top: one chord note every half second, one octave higher
        pattern = [0, 2, 1, 2, 0, 1, 2, 1]
        for j, k in enumerate(pattern):
            if random.random() < 0.3:
                continue   # leave some gaps so it breathes
            f = note(chord[k % len(chord)]) * 2
            add_tone(b, start + j * 0.5, 1.4, f, 0.07, attack=0.004, decay=0.45, harmonics=BELL, wrap=True)
    save("music_main", b, peak=0.6)


def kick(buf, start, volume):
    """A soft drum: a low tone that drops quickly."""
    add_tone(buf, start, 0.22, 110, volume, attack=0.002, decay=0.07, release=0.03, slide_to=45, wrap=True)


def snare(buf, start, volume):
    """A light snare: a short burst of noise with a little tone."""
    s0 = int(start * RATE)
    last = 0.0
    for i in range(int(0.16 * RATE)):
        last = 0.3 * last + 0.7 * random.uniform(-1, 1)
        buf[(s0 + i) % len(buf)] += volume * last * math.exp(-(i / RATE) / 0.04)
    add_tone(buf, start, 0.1, 190, volume * 0.5, attack=0.001, decay=0.03, release=0.02, wrap=True)


def music_professional():
    """Professional level: steadier and more serious. E minor, 100 beats per minute, 19.2 seconds."""
    chords = [["E3", "G3", "B3"], ["C3", "E3", "G3"], ["A2", "C3", "E3"], ["B2", "D#3", "F#3"]]
    beat = 0.6
    length = 8 * beat
    b = buffer(length * len(chords))
    for i, chord in enumerate(chords):
        start = i * length
        pad_chord(b, start, length, chord, 0.05)
        root = note(chord[0]) / 2
        for j in range(8):    # a heartbeat-like pulse on every beat
            accent = 1.0 if j % 2 == 0 else 0.55
            add_tone(b, start + j * beat, 0.4, root, 0.2 * accent, attack=0.004, decay=0.16,
                     release=0.05, harmonics=WARM, wrap=True)
        pattern = [0, 1, 2, 1, 0, 2, 1, 2, 0, 1, 2, 1, 2, 1, 0, 1]
        for j, k in enumerate(pattern):   # a steady bell line on every half beat
            f = note(chord[k]) * 2
            add_tone(b, start + j * beat / 2, 0.7, f, 0.05, attack=0.003, decay=0.22, harmonics=BELL, wrap=True)
    save("music_professional", b, peak=0.6)


def music_legend():
    """Legend level: faster and darker. C minor, 120 beats per minute, 16 seconds."""
    chords = [["C3", "Eb3", "G3"], ["Ab2", "C3", "Eb3"], ["F2", "Ab2", "C3"], ["G2", "B2", "D3"]]
    beat = 0.5
    length = 8 * beat
    b = buffer(length * len(chords))
    for i, chord in enumerate(chords):
        start = i * length
        pad_chord(b, start, length, chord, 0.045)
        root = note(chord[0]) / 2
        for j in range(16):   # a driving pulse on every eighth note
            accent = 1.0 if j % 4 == 0 else 0.6
            add_tone(b, start + j * beat / 2, 0.24, root, 0.2 * accent, attack=0.003, decay=0.08,
                     release=0.03, harmonics=WARM, wrap=True)
        for j in range(8):
            if j % 2 == 0:
                kick(b, start + j * beat, 0.35)
        pattern = [0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2, 1, 2, 3, 2, 1]
        top = chord + [chord[0][:-1] + str(int(chord[0][-1]) + 1)]   # the chord plus the root an octave up
        for j, k in enumerate(pattern):   # a fast, rising and falling arpeggio
            f = note(top[k]) * 2
            add_tone(b, start + j * beat / 2, 0.4, f, 0.045, attack=0.002, decay=0.12, harmonics=BELL, wrap=True)
    save("music_legend", b, peak=0.62)


def music_boss():
    """The final Boss Bug: the most intense. D minor with drums, 135 beats per minute, about 14 seconds."""
    chords = [["D3", "F3", "A3"], ["Bb2", "D3", "F3"], ["G2", "Bb2", "D3"], ["A2", "C#3", "E3"]]
    beat = 60.0 / 135
    length = 8 * beat
    b = buffer(length * len(chords))
    for i, chord in enumerate(chords):
        start = i * length
        pad_chord(b, start, length, chord, 0.04)
        # a low drone a tritone apart: an uneasy, dangerous sound
        add_tone(b, start, length + 1.0, note(chord[0]) / 4, 0.1, attack=0.5, release=1.0,
                 harmonics=WARM, wrap=True)
        add_tone(b, start, length + 1.0, note(chord[0]) / 4 * 1.414, 0.04, attack=0.8, release=1.0, wrap=True)
        root = note(chord[0]) / 2
        for j in range(16):   # a pounding line that jumps between the root and its octave
            f = root if j % 2 == 0 else root * 2
            accent = 1.0 if j % 4 == 0 else 0.65
            add_tone(b, start + j * beat / 2, 0.2, f, 0.2 * accent, attack=0.002, decay=0.07,
                     release=0.03, harmonics=WARM, wrap=True)
        for j in range(8):    # drums: kick on beats 1 and 3, snare on 2 and 4
            if j % 2 == 0:
                kick(b, start + j * beat, 0.45)
            else:
                snare(b, start + j * beat, 0.16)
        for j in range(4):    # an alarm-like blip: two notes a half step apart
            t = start + j * 2 * beat + beat * 1.5
            add_tone(b, t, 0.1, note(chord[2]) * 4, 0.035, attack=0.002, decay=0.04, harmonics=BELL, wrap=True)
            add_tone(b, t + 0.11, 0.1, note(chord[2]) * 4 * 1.059, 0.035, attack=0.002, decay=0.04,
                     harmonics=BELL, wrap=True)
    save("music_boss", b, peak=0.62)


# ============================================================ voices (laughs, the growl, crying)
#
# A voice is made like a real one, in two steps: a buzzing source (the vocal cords, a sawtooth at the
# pitch of the voice, plus breath noise for the "h") is passed through resonances (formants) that give
# it a vowel. Each laugh, sob or growl is a list of syllables.

# vowel resonances: (frequency, bandwidth, strength)
MAN_A = [(730, 90, 1.0), (1090, 110, 0.5), (2440, 160, 0.22)]       # "ah", a young man
GIRL_A = [(850, 100, 1.0), (1220, 120, 0.55), (2810, 180, 0.28)]    # "ah", a girl
GIRL_UH = [(700, 110, 1.0), (1350, 130, 0.45), (2780, 200, 0.2)]    # "uh", a girl (sobbing)
BEAST_O = [(480, 120, 1.0), (820, 140, 0.6), (2400, 220, 0.18)]     # "oh", deep and dark (the Overlord)


def syllable(start, length, pitch_from, pitch_to, voiced=1.0, breath=0.3, h=0.04, vibrato=0.0):
    """One syllable: an "h" of breath for h seconds, then the voiced vowel sliding in pitch."""
    return (start, length, pitch_from, pitch_to, voiced, breath, h, vibrato)


def voice(seconds, syllables, formants, jitter=0.0, rough=0.0):
    """
    Makes a voice from syllables.
    jitter  random wobble of the pitch (a rough, unsteady voice)
    rough   a fast shudder in the loudness (a growl)
    """
    n = int(seconds * RATE)
    pitch = [0.0] * n
    vamp = [0.0] * n
    namp = [0.0] * n
    for start, length, f_from, f_to, voiced, breath, h, vibrato in syllables:
        s0 = int(start * RATE)
        m = int(length * RATE)
        for i in range(m):
            idx = s0 + i
            if idx >= n:
                break
            t = i / RATE
            env = max(0.0, min(1.0, t / 0.02, (length - t) / 0.06))
            f = f_from + (f_to - f_from) * (i / m)
            if vibrato:
                f *= 1 + vibrato * math.sin(TAU * 6 * t)
            v = voiced * env * max(0.0, min(1.0, (t - h) / 0.03))
            b = breath * env * (1.0 if t < h + 0.02 else 0.25)
            if v >= vamp[idx]:
                vamp[idx] = v
                pitch[idx] = f
            namp[idx] = max(namp[idx], b)

    src = [0.0] * n
    phase = 0.0
    soft = 0.0
    for i in range(n):
        f = pitch[i] or 100.0
        if jitter:
            f *= 1 + jitter * random.uniform(-1, 1)
        phase = (phase + f / RATE) % 1.0
        soft = 0.5 * soft + 0.5 * random.uniform(-1, 1)
        a = vamp[i]
        if rough:
            a *= 1 - rough * (0.5 + 0.5 * math.sin(TAU * 27 * i / RATE + random.uniform(-0.7, 0.7)))
        src[i] = a * (1 - 2 * phase) + namp[i] * soft

    out = [0.0] * n
    for freq, bandwidth, strength in formants:
        r = math.exp(-math.pi * bandwidth / RATE)
        b1 = 2 * r * math.cos(TAU * freq / RATE)
        b2 = -r * r
        y1 = y2 = 0.0
        for i, x in enumerate(src):
            y = (1 - r) * x + b1 * y1 + b2 * y2
            y2, y1 = y1, y
            out[i] += strength * y
    return out


def mix(buf, part, start=0.0, volume=1.0):
    """Adds a finished sound (a list) into buf, starting at start seconds."""
    top = max(1e-9, max(abs(v) for v in part))
    s0 = int(start * RATE)
    for i, v in enumerate(part):
        if s0 + i >= len(buf):
            break
        buf[s0 + i] += volume * v / top


def echo(buf, delay, gain, times):
    """A simple echo, as in a large dark hall."""
    d = int(delay * RATE)
    out = buf + [0.0] * (d * times)
    for k in range(1, times + 1):
        g = gain ** k
        for i, v in enumerate(buf):
            out[i + d * k] += g * v
    return out


BRASS = (1.0, 0.7, 0.5, 0.35, 0.2, 0.1)   # many harmonics: a bright, horn-like tone


def overlord_laugh():
    """The Overlord laughs: a deep, slow "mwa-ha-ha-ha-haaa" in a dark hall."""
    syl = [syllable(0.0, 0.34, 96, 88, breath=0.1, h=0.0)]
    for k in range(4):
        syl.append(syllable(0.44 + k * 0.24, 0.19, 94 - 3 * k, 86 - 3 * k, breath=0.5, h=0.05))
    syl.append(syllable(1.42, 0.62, 82, 60, breath=0.5, h=0.05))
    v = voice(2.1, syl, BEAST_O, jitter=0.03, rough=0.25)
    b = buffer(2.1)
    mix(b, v)
    add_tone(b, 0, 2.1, 45, 0.12, attack=0.3, release=0.6, harmonics=WARM)   # a low rumble under the voice
    save("overlord_laugh", echo(b, 0.13, 0.32, 3), peak=0.85)


def overlord_growl():
    """The injured Overlord growls: low, shuddering and rough, falling at the end."""
    v = voice(1.5, [syllable(0.0, 1.45, 72, 50, breath=0.55, h=0.07)], BEAST_O, jitter=0.09, rough=0.75)
    b = buffer(1.5)
    mix(b, v)
    add_tone(b, 0, 1.5, 40, 0.18, attack=0.15, release=0.5, harmonics=WARM, slide_to=32)
    add_noise(b, 0, 0.3, 0.15, decay=0.08)
    save("overlord_growl", echo(b, 0.11, 0.25, 2), peak=0.88)


def laugh():
    """
    The Coder and the girl laugh happily while they hug.

    The first version (a buzzing sawtooth voice) was replaced on 19 November 2026 by happy_laugh() below.
    Its voices are still worked out here, but not saved, so that the random numbers of every sound made after
    this one stay exactly the same.
    """
    coder = [syllable(0.05 + k * 0.15, 0.11, 200 - 8 * k, 190 - 8 * k, breath=0.45, h=0.035) for k in range(6)]
    girl = [syllable(k * 0.13, 0.1, 340 - 7 * k, 325 - 7 * k, breath=0.45, h=0.03) for k in range(7)]
    girl.append(syllable(0.95, 0.35, 330, 290, breath=0.4, h=0.04))
    voice(1.3, coder, MAN_A, jitter=0.01)
    voice(1.4, girl, GIRL_A, jitter=0.01)
    happy_laugh()


# ---- a softer, more natural voice for the happy laugh

GIRL_EH = [(800, 90, 1.0), (2000, 140, 0.55), (2900, 200, 0.3), (3900, 300, 0.12)]   # "heh", a girl
BOY_AH = [(720, 90, 1.0), (1150, 110, 0.6), (2500, 170, 0.28), (3500, 260, 0.1)]     # "hah", a young man


def natural_voice(rng, seconds, syllables, formants, breathiness=0.12):
    """
    A voice with a smooth vocal-cord pulse (not a buzzing sawtooth), breath mixed into every sound,
    and a little natural unsteadiness in pitch (jitter) and loudness (shimmer).
    Each syllable is (start, length, pitch at the start, pitch at the end, loudness, length of the breathy "h").
    """
    n = int(seconds * RATE)
    pitch = [0.0] * n
    amp = [0.0] * n
    aspir = [0.0] * n
    for start, length, f_from, f_to, loud, h in syllables:
        s0 = int(start * RATE)
        m = int(length * RATE)
        for i in range(m):
            idx = s0 + i
            if idx >= n or idx < 0:
                break
            t = i / RATE
            u = i / m
            # the voice swells in after the "h" and fades smoothly at the end
            env = loud * min(1.0, max(0.0, (t - h * 0.6) / 0.025)) * (1 - u) ** 0.7
            if env >= amp[idx]:
                amp[idx] = env
                pitch[idx] = f_from + (f_to - f_from) * (u ** 0.8)
            # the breathy "h" before each syllable
            if t < h:
                aspir[idx] = max(aspir[idx], loud * 0.9 * math.sin(math.pi * t / h))

    src = [0.0] * n
    phase, prev_g, soft = 0.0, 0.0, 0.0
    shimmer = 1.0
    for i in range(n):
        f = pitch[i] or 200.0
        f *= 1 + 0.012 * rng.uniform(-1, 1)            # jitter
        phase += f / RATE
        if phase >= 1.0:
            phase -= 1.0
            shimmer = 1 + 0.08 * rng.uniform(-1, 1)    # each pulse a little louder or softer
        p = phase
        if p < 0.4:                                     # the vocal cords open smoothly ...
            g = 0.5 * (1 - math.cos(math.pi * p / 0.4))
        elif p < 0.56:                                  # ... and close quickly
            g = math.cos(math.pi * (p - 0.4) / 0.32)
        else:
            g = 0.0
        pulse = (g - prev_g) * 8.0                      # the airflow change is what we hear
        prev_g = g
        soft = 0.55 * soft + 0.45 * rng.uniform(-1, 1)
        breath = soft * (breathiness * amp[i] * (0.3 + 0.7 * g) + aspir[i] * 0.6)
        src[i] = amp[i] * shimmer * pulse + breath

    out = [0.0] * n
    for freq, bandwidth, strength in formants:
        r = math.exp(-math.pi * bandwidth / RATE)
        b1 = 2 * r * math.cos(TAU * freq / RATE)
        b2 = -r * r
        y1 = y2 = 0.0
        for i, x in enumerate(src):
            y = (1 - r) * x + b1 * y1 + b2 * y2
            y2, y1 = y1, y
            out[i] += strength * y
    return out


def laugh_bout(rng, t0, count, period, length, pitch_start, pitch_end, fall, loud_start, loud_end, h):
    """
    A run of laughing syllables: "ha-ha-ha". Each one starts higher and falls in pitch; the run slowly
    gets lower and softer, and the timing is a little uneven, as in a real laugh.
    """
    out = []
    t = t0
    for k in range(count):
        u = k / max(1, count - 1)
        top = pitch_start + (pitch_end - pitch_start) * u
        out.append((t + rng.uniform(-0.012, 0.012), length * rng.uniform(0.9, 1.1), top, top * (1 - fall),
                    loud_start + (loud_end - loud_start) * u, h))
        t += period * (1 + 0.25 * u) * rng.uniform(0.94, 1.06)   # it slows down a little at the end
    return out


def happy_laugh():
    """The girl giggles high and quick ("heh-heh-heh"), the Coder laughs lower ("ha-ha-ha"), together."""
    rng = random.Random(2026)
    seconds = 2.4
    girl = laugh_bout(rng, 0.10, 9, 0.150, 0.115, 430, 330, 0.16, 1.0, 0.55, 0.045)
    girl += [(1.72, 0.22, 380, 520, 0.18, 0.20)]                                   # a quick breath in
    girl += laugh_bout(rng, 1.98, 3, 0.135, 0.10, 400, 360, 0.15, 0.6, 0.4, 0.04)  # and one last giggle
    boy = laugh_bout(rng, 0.32, 7, 0.185, 0.14, 205, 150, 0.18, 1.0, 0.5, 0.05)
    boy += [(1.78, 0.38, 165, 128, 0.45, 0.06)]                                    # a happy, falling "haaah"
    b = buffer(seconds)
    mix(b, natural_voice(rng, seconds, girl, GIRL_EH, breathiness=0.16), volume=0.85)
    mix(b, natural_voice(rng, seconds, boy, BOY_AH, breathiness=0.12), volume=0.8)
    save("laugh", echo(b, 0.07, 0.12, 2), peak=0.75)


def girl_cry():
    """The girl cries in her cell: a gasp, short sobs, a long wail; twice."""
    syl = []
    t = 0.0
    for cycle in range(2):
        syl.append(syllable(t, 0.28, 620, 680, voiced=0.12, breath=0.7, h=0.28))   # a sharp breath in
        t += 0.34
        for k in range(3):
            syl.append(syllable(t, 0.15, 430 + 15 * k, 390, breath=0.35, h=0.03))   # short sobs
            t += 0.2
        syl.append(syllable(t, 0.75, 460, 350, breath=0.3, h=0.03, vibrato=0.03))   # the long wail
        t += 0.95 + 0.1 * cycle
    v = voice(t + 0.2, syl, GIRL_UH, jitter=0.02)
    b = buffer(t + 0.2)
    mix(b, v)
    save("girl_cry", echo(b, 0.09, 0.2, 2), peak=0.7)


def key_beep():
    """One letter of the passcode typed on the cell's keypad."""
    b = buffer(0.08)
    add_tone(b, 0, 0.08, 1320, 0.6, attack=0.002, decay=0.035, release=0.02, harmonics=(1.0, 0.0, 0.3))
    add_noise(b, 0, 0.015, 0.2, decay=0.003)
    save("key_beep", b, peak=0.5)


def access_granted():
    """The whole passcode is in: two rising beeps and the lock clicks."""
    b = buffer(0.9)
    add_tone(b, 0.00, 0.14, note("E6"), 0.4, attack=0.003, release=0.03, harmonics=(1.0, 0.0, 0.3))
    add_tone(b, 0.15, 0.3, note("A6"), 0.4, attack=0.003, decay=0.15, harmonics=(1.0, 0.0, 0.3))
    add_tone(b, 0.48, 0.2, 140, 0.6, attack=0.001, decay=0.05, release=0.04, slide_to=60)   # the bolt
    add_noise(b, 0.48, 0.1, 0.35, decay=0.015)
    save("access_granted", b, peak=0.7)


def cell_open():
    """The cell opens: two heavy metal clanks and a ring of metal."""
    b = buffer(1.6)
    for k, start in enumerate((0.0, 0.32)):
        add_tone(b, start, 0.3, 120 - 20 * k, 0.6, attack=0.001, decay=0.08, release=0.05, slide_to=55)
        add_noise(b, start, 0.12, 0.45, decay=0.02)
        for partial, vol in ((523, 0.18), (1411, 0.12), (2353, 0.08), (3170, 0.05)):   # metal: uneven partials
            add_tone(b, start, 1.2, partial * (1 - 0.04 * k), vol, attack=0.002, decay=0.35)
    save("cell_open", b, peak=0.75)


def eden_saved():
    """Eden is saved: a bright, rising fanfare that ends in a long major chord with sparkles."""
    b = buffer(4.8)
    for i, n in enumerate(["G4", "C5", "E5"]):   # the rising call
        add_tone(b, i * 0.16, 0.2, note(n), 0.3, attack=0.02, release=0.05, harmonics=BRASS)
    chords = [(0.55, 0.45, ["F3", "A4", "C5", "F5"]), (1.05, 0.45, ["G3", "B4", "D5", "G5"]),
              (1.55, 3.1, ["C3", "G4", "C5", "E5", "G5"])]
    for start, length, names in chords:
        kick(b, start, 0.5)
        for n in names:
            add_tone(b, start, length, note(n), 0.17, attack=0.04, release=0.4 if length > 1 else 0.08,
                     harmonics=BRASS, vibrato=0.004 if length > 1 else 0.0)
    for j, n in enumerate(["C6", "E6", "G6", "C7", "G6", "E6", "G6", "C7"]):   # sparkles over the last chord
        add_tone(b, 1.7 + j * 0.18, 0.9, note(n), 0.08, attack=0.003, decay=0.3, harmonics=BELL)
    save("eden_saved", b, peak=0.85)


def defeat_scene():
    """The defeat scene: a deep bell tolls three times over a dark, falling drone."""
    b = buffer(4.0)
    add_tone(b, 0, 4.0, note("D2"), 0.25, attack=0.4, release=1.2, harmonics=WARM, slide_to=note("A1"))
    add_tone(b, 0, 4.0, note("F2"), 0.12, attack=0.6, release=1.2, harmonics=WARM, slide_to=note("C2"))
    for k, start in enumerate((0.0, 1.15, 2.3)):
        for partial, vol in ((1.0, 0.4), (2.0, 0.22), (2.4, 0.18), (3.0, 0.1), (4.2, 0.06)):   # a church bell
            add_tone(b, start, 1.6, note("D3") * partial * (1 - 0.03 * k), vol, attack=0.003, decay=0.6)
    add_noise(b, 0, 4.0, 0.06, decay=2.0)
    save("defeat_scene", b, peak=0.8)


def power_ball():
    """The Coder holds the white power ball: energy charges up with a rising hum, a shimmer and sparkles."""
    b = buffer(2.6)
    for f, vol in ((110, 0.3), (220, 0.2), (330, 0.1)):   # the hum, rising by an octave
        add_tone(b, 0, 2.6, f, vol, attack=0.5, release=0.6, harmonics=(1.0, 0.3), slide_to=f * 2, vibrato=0.012)
    n = len(b)
    for i in range(n):   # a fast shimmer in the loudness that speeds up as it charges
        t = i / RATE
        b[i] *= 0.75 + 0.25 * math.sin(TAU * (8 + 10 * t) * t)
    for j in range(14):   # small bright sparkles, closer together as it charges
        t = 0.3 + 2.0 * (j / 14) ** 0.8
        add_tone(b, t, 0.35, note(random.choice(["E6", "G6", "B6", "D7"])), 0.08, attack=0.002, decay=0.08, harmonics=BELL)
    add_noise(b, 0, 2.6, 0.05, decay=3.0)
    save("power_ball", b, peak=0.75)


def whoosh(buf, start, length, volume, bright_from=0.15, bright_to=0.75):
    """Rushing air: noise that swells and fades, getting brighter as it goes (a fast object flying past)."""
    s0 = int(start * RATE)
    n = int(length * RATE)
    low = 0.0
    for i in range(n):
        if s0 + i >= len(buf):
            break
        u = i / n
        k = bright_from + (bright_to - bright_from) * u     # how much of the new noise passes: more = brighter
        low += k * (random.uniform(-1, 1) - low)
        env = math.sin(math.pi * u) ** 1.5
        buf[s0 + i] += volume * env * low


def ball_throw():
    """The white power ball flies at the Overlord: a rising whoosh with a bright, rising hum."""
    b = buffer(0.6)
    whoosh(b, 0, 0.6, 1.0)
    add_tone(b, 0, 0.55, 300, 0.25, attack=0.05, release=0.12, harmonics=(1.0, 0.0, 0.3), slide_to=1300)
    for j in range(5):   # sparkles trailing behind the ball
        add_tone(b, 0.08 + j * 0.09, 0.2, note(["E6", "G6", "B6", "E7", "G7"][j]), 0.06, attack=0.002, decay=0.05,
                 harmonics=BELL)
    save("ball_throw", b, peak=0.75)


def ball_hit():
    """The ball hits: the white flash. A sharp bright crack, a deep boom, and a ring that fades."""
    b = buffer(1.2)
    add_noise(b, 0, 0.3, 0.9, decay=0.04)                                         # the crack
    add_tone(b, 0, 0.6, 110, 0.9, attack=0.002, decay=0.16, release=0.1, slide_to=38)   # the boom
    add_tone(b, 0, 0.5, 60, 0.5, attack=0.002, decay=0.2, release=0.1, harmonics=WARM)
    for partial, vol in ((880, 0.12), (1320, 0.1), (1980, 0.07), (2970, 0.05)):   # the bright ring of the flash
        add_tone(b, 0.01, 1.15, partial, vol, attack=0.002, decay=0.35)
    save("ball_hit", b, peak=0.9)


def step():
    """One soft footstep of the Coder walking on the map."""
    b = buffer(0.12)
    add_tone(b, 0, 0.12, 150, 0.6, attack=0.002, decay=0.025, release=0.03, slide_to=90)
    add_noise(b, 0, 0.05, 0.35, decay=0.008)
    save("step", b, peak=0.45)


def hop():
    """The Coder's small happy hop when he reaches the next stop."""
    b = buffer(0.35)
    add_tone(b, 0, 0.18, 420, 0.5, attack=0.004, decay=0.08, release=0.04, harmonics=(1.0, 0.0, 0.25), slide_to=880)
    add_tone(b, 0.12, 0.23, note("E6"), 0.25, attack=0.003, decay=0.08, harmonics=BELL)
    save("hop", b, peak=0.55)


def tension():
    """The Professional scene: 'the hardest part begins now'. A low swell and two dark, uneasy chords."""
    b = buffer(2.6)
    add_tone(b, 0, 2.6, note("D2"), 0.3, attack=0.5, release=1.0, harmonics=WARM, vibrato=0.006)
    kick(b, 0.0, 0.6)
    kick(b, 0.7, 0.5)
    for start, names in ((0.0, ["D3", "F3", "A3"]), (0.7, ["C#3", "E3", "G3"])):
        for n in names:
            add_tone(b, start, 1.6 if start else 1.9, note(n), 0.15, attack=0.03, decay=0.9, release=0.5,
                     harmonics=BRASS)
    save("tension", b, peak=0.8)


def hint_unlock():
    """The Professional scene: 'one hint is available for every question'. A bright chime of good news."""
    b = buffer(1.4)
    for i, n in enumerate(["A5", "C#6", "E6", "A6"]):
        add_tone(b, i * 0.09, 1.2 - i * 0.09, note(n), 0.3, attack=0.003, decay=0.35, harmonics=BELL)
    add_tone(b, 0.36, 1.0, note("E7"), 0.08, attack=0.003, decay=0.25, harmonics=BELL, vibrato=0.01)
    save("hint_unlock", b, peak=0.8)


HORN = (1.0, 0.55, 0.3, 0.15, 0.08, 0.04)   # a soft, round horn


def battle_won():
    """
    The Coder has beaten the Overlord: the end of a hard battle fought alone. An original, slow melody for one
    lone horn over quiet low strings and a faint wind in a large hall. It begins in D minor, tired and lonely,
    and its last note turns to D major: a quiet victory that cost a great deal.
    """
    rng = random.Random(413)
    seconds = 11.0
    b = buffer(seconds)

    # the faint wind over the empty battlefield
    low = 0.0
    for i in range(len(b)):
        t = i / RATE
        low += 0.02 * (rng.uniform(-1, 1) - low)
        b[i] += 0.05 * low * (0.6 + 0.4 * math.sin(TAU * 0.13 * t)) * min(1.0, t / 1.5) * min(1.0, (seconds - t) / 2.0)

    # a last, distant drum: the fighting is over
    add_tone(b, 0.0, 1.6, 62, 0.35, attack=0.005, decay=0.45, release=0.3, harmonics=WARM, slide_to=48)

    # quiet low strings: D minor, B flat, G minor, A, then D major at the very end
    chords = [(0.3, 3.0, ["D3", "F3", "A3"]), (3.3, 2.1, ["Bb2", "D3", "F3"]), (5.4, 1.5, ["G2", "Bb2", "D3"]),
              (6.9, 1.0, ["A2", "C#3", "E3"]), (7.9, 3.1, ["D3", "F#3", "A3"])]
    for start, length, names in chords:
        for n in names:
            for detune in (0.997, 1.003):
                add_tone(b, start, length + 0.4, note(n) * detune, 0.035, attack=0.6, release=0.8,
                         harmonics=(1.0, 0.4, 0.2, 0.1))

    # the lone horn: (note, beats); one beat is 0.375 seconds
    melody = [("D4", 1.33), ("A4", 2.67), ("G4", 1.33), ("F4", 1.33), ("E4", 1.33), ("F4", 3.2), (None, 0.8),
              ("D4", 1.33), ("F4", 1.33), ("A4", 1.33), ("C5", 2.4), ("Bb4", 1.07), ("A4", 3.6), (None, 0.8),
              ("G4", 1.33), ("A4", 1.33), ("A4", 1.07), ("D5", 6.5)]
    t = 0.6
    for name, beats in melody:
        length = beats * 0.375
        if name:
            last = name == "D5"
            add_tone(b, t, length + 0.06, note(name), 0.3, attack=0.07, release=0.6 if last else 0.14,
                     harmonics=HORN, vibrato=0.006 if last else 0.003)
            add_noise(b, t, 0.05, 0.03, decay=0.02)   # the breath at the start of each note
        t += length
    save("battle_won", echo(b, 0.23, 0.3, 3), peak=0.8)


def spider_scurry():
    """A Byte Spider on the language screen is tapped and runs away: quick little legs skittering off,
    fast at first, then fading and slowing into the distance."""
    rng = random.Random(4131)   # its own random numbers, so the other sounds stay the same
    seconds = 0.75
    b = buffer(seconds)
    t = 0.0
    gap = 0.018
    while t < seconds - 0.03:
        far = t / seconds                       # 0 at the start, 1 when it is gone
        loud = (1.0 - far) ** 1.6
        # one tiny leg tap: a short, dry tick with a little body
        add_noise(b, t, 0.012, 0.55 * loud, decay=0.0018)
        add_tone(b, t, 0.014, rng.uniform(2300, 3400) * (1.0 - 0.25 * far), 0.22 * loud,
                 attack=0.0005, decay=0.003, release=0.004)
        # eight legs do not tap in step: uneven gaps, slowly getting longer as it gets away
        t += gap * rng.uniform(0.55, 1.45)
        gap *= 1.025
    save("spider_scurry", b, peak=0.5)


VOICES_AND_STORY = (overlord_laugh, overlord_growl, laugh, girl_cry, key_beep, access_granted,
                    cell_open, eden_saved, defeat_scene, power_ball,
                    ball_throw, ball_hit, step, hop, tension, hint_unlock, battle_won, spider_scurry)


if __name__ == "__main__":
    print("Making sounds in " + OUT)
    # the new sounds come last, so the random numbers of the older sounds stay the same
    for make in (click, correct, wrong, bug_out, tick, clock_tick, clock_tock, time_up,
                 level_complete, boss, victory, defeat,
                 music_main, music_professional, music_legend, music_boss) + VOICES_AND_STORY:
        make()
    print("Done.")
