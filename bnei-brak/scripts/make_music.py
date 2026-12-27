#!/usr/bin/env python3
"""Arranges four traditional Hasidic tunes and renders them to assets/music/*.mp3.

Needs: pip install mido, plus fluidsynth, ffmpeg and the FluidR3_GM soundfont (MIT).
The melodies are traditional. The arrangement (harmony, instruments, ornaments) is written here.

    python3 scripts/make_music.py
"""
import os, random, re, subprocess, sys, tempfile
import mido

SOUNDFONT = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'music')
TPB = 480                      # MIDI ticks per quarter note
rnd = random.Random(613)       # fixed seed: the same file comes out on every run

# --- melodies, one string per bar, in ABC notation -------------------------------------------------
# D freygish (Ahava Rabbah): the scale that makes a tune sound Hasidic. Eb, F# and Bb.
FREYGISH = {'E': -1, 'F': 1, 'B': -1}
AMIN = {}

KHOSIDL = {
    'key': FREYGISH, 'unit': 0.25, 'bar': 2.0,
    'A': [('D', 'DEDE FGFE'), ('D', 'F2D2 A,2D2'), ('D', 'FGFG ABAG'), ('D', 'A2F2 D2F2'),
          ('D', 'DFAc BAGF'), ('Cm', 'GFED C4'), ('Cm', '=B,CDE FGFE'), ('D', 'FED6')],
    'B': [('D', 'A8'), ('D', 'A8'), ('Gm', 'A4 A4'), ('D', 'A4 A4'),
          ('D', 'ABAB A3G'), ('D', 'FGFG A4'), ('D', 'ABAB A3G'), ('Cm', 'FGFE D4'),
          ('D', 'ABAB A3G'), ('Cm', 'FGAB c4'), ('Cm', 'cBBA AGGF'), ('D', 'FGFE D4')],
    'C': [('D', 'F3E DCDE'), ('D', 'FGFE D4'), ('Gm', 'DBAG FGAB'), ('D', 'A4 d4'),
          ('Cm', 'cBAG FGAB'), ('Cm', 'cBAG FEDC'), ('Cm', '=B,CDE FGFE'), ('D', 'FED6')],
}
BELZ = {
    'key': AMIN, 'unit': 0.5, 'bar': 2.0,
    'A': [('Am', 'c>B AA'), ('Am', 'AA AA'), ('Dm', 'Ad dc/B/'), ('Am', 'c2 c2'),
          ('C', 'e>d cc'), ('C', 'cc cc'), ('E', 'Ad dc/B/'), ('Am', 'A2 A2')],
    'B1': [('Dm', 'ed ed'), ('Am', 'dc/B/ c2'), ('Dm', 'cB Ad'), ('Am', 'dc/B/ c2'),
           ('Dm', 'ed ed'), ('Am', 'dc/B/ c2'), ('G', 'c/B/A ff'), ('C', 'e4')],
    'B2': [('Dm', 'ed ed'), ('Am', 'dc/B/ c2'), ('Dm', 'cB Ad'), ('Am', 'dc/B/ c2'),
           ('Dm', 'ed ed'), ('Am', 'dc/B/ c2'), ('F', 'c/B/A BG'), ('Am', 'A4')],
}
SIMAN_TOV = {
    'key': AMIN, 'unit': 0.5, 'bar': 4.0,
    'A1': [('Am', 'AAAE AAAE'), ('Am', 'AAAE AAA2'), ('Am', 'cccA cccA'), ('Am', 'cccA ccc2'),
           ('Dm', 'dddc dddc'), ('Am', 'ddde cBA2'), ('G', 'A2d2 d2cB'), ('C', 'c4 z3E')],
    'A2': [('Am', 'AAAE AAAE'), ('Am', 'AAAE AAA2'), ('Am', 'cccA cccA'), ('Am', 'cccA ccc2'),
           ('Dm', 'dddc dddc'), ('Am', 'ddde cBA2'), ('E', 'A2d2 d2cB'), ('Am', 'A4 z3G')],
    'B': [('C', 'cde2 e2ee'), ('F', 'f2f2 e4'), ('G', 'zf2e eddc'), ('C', 'e4 z3G'),
          ('C', 'cde2 e2ee'), ('F', 'f2f2 e4'), ('G', 'zf2e eddc'), ('C', 'c4 z3E')],
    'C': [('Am', 'ABc2 c2cc'), ('Dm', 'd2d2 c4'), ('E', 'zd2c cBBA'), ('Am', 'c4 z3E'),
          ('Am', 'ABc2 c2cc'), ('Dm', 'd2d2 c4'), ('E', 'zd2c cBBA'), ('Am', 'A4 z4')],
}
# The melody of Hava Nagila began as a wordless nigun of the Sadigura Hasidim.
SADIGURA = {
    'key': FREYGISH, 'unit': 0.5, 'bar': 4.0,
    'A1': [('D', 'D4 D4'), ('D', 'z2F2 E2D2'), ('D', 'F4 F4'), ('D', 'z2A2 G2F2'),
           ('Gm', 'G4 G4'), ('Gm', 'z2B2 A2G2'), ('Cm', 'F4 EDE2'), ('D', 'F8')],
    'A2': [('D', 'D4 D4'), ('D', 'z2F2 E2D2'), ('D', 'F4 F4'), ('D', 'z2A2 G2F2'),
           ('Gm', 'G4 G4'), ('Gm', 'z2B2 A2G2'), ('Cm', 'F4 EDE2'), ('D', 'D8')],
    'B1': [('D', 'F2F4E2'), ('D', 'D2D2D4'), ('Cm', 'E2E4D2'), ('Cm', 'C2C2C4'),
           ('Cm', 'C4 E3D'), ('Cm', 'C2C2G4'), ('D', 'F4 DED2'), ('D', 'F8')],
    'B2': [('D', 'F2F4E2'), ('D', 'D2D2D4'), ('Cm', 'E2E4D2'), ('Cm', 'C2C2C4'),
           ('Cm', 'C4 E3D'), ('Cm', 'C2C2G4'), ('D', 'F4 DED2'), ('D', 'D8')],
    'C': [('Gm', 'G6BA'), ('Gm', 'G6BA'), ('Gm', 'G2BAG2BA'), ('Gm', 'G4G3D'),
          ('Gm', 'GGGGB3A'), ('Gm', 'G2B2A2G2'), ('Gm', 'GGGGB3A'), ('Gm', 'G2B2A2G2'),
          ('Cm', 'AAAAc3B'), ('Cm', 'A2c2B2A2'), ('Cm', 'AAAAc3B'), ('Cm', 'A2c2B2A2'),
          ('D', 'AAAAd4'), ('D', 'AAAAd4'), ('D', 'D4D4'), ('D', 'B2A2G2F2'), ('Gm', 'G8'), ('Gm', 'G8')],
}

STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
CHORD = {'Am': (9, 'm'), 'Dm': (2, 'm'), 'Gm': (7, 'm'), 'Cm': (0, 'm'), 'C': (0, 'M'),
         'D': (2, 'M'), 'E': (4, '7'), 'F': (5, 'M'), 'G': (7, 'M')}
SHAPE = {'m': (0, 3, 7), 'M': (0, 4, 7), '7': (0, 4, 10)}
TOKEN = re.compile(r"([_=^]?)([A-Ga-gz])([,']*)(\d*)(/?)(>?)")


def parse_bar(text, key, unit, bar_len):
    """One ABC bar -> [(start_beat, length_beats, midi pitch)]."""
    t, notes, local, dotted = 0.0, [], {}, False
    for acc, letter, octv, num, half, dot in TOKEN.findall(text.replace(' ', '')):
        length = (int(num) if num else 1) * unit * (0.5 if half else 1)
        if dotted:
            length, dotted = length * 0.5, False
        if dot:
            length, dotted = length * 1.5, True
        if letter != 'z':
            name = letter.upper()
            if acc:                       # an accidental holds until the end of the bar
                local[name] = {'_': -1, '=': 0, '^': 1}[acc]
            pitch = 60 + STEP[name] + local.get(name, key.get(name, 0)) + (12 if letter.islower() else 0)
            pitch += 12 * octv.count("'") - 12 * octv.count(',')
            notes.append((t, length, pitch))
        t += length
    # don't touch: a bar that does not add up silently shifts everything after it off the beat
    assert abs(t - bar_len) < 1e-6, f'bar "{text}" is {t} beats, expected {bar_len}'
    return notes


class Song:
    """Collects notes per instrument in beats, then writes them as a MIDI file."""
    CH = {}

    def __init__(self, bpm):
        self.bpm, self.ev, self.patch = bpm, [], {}
        self.t = 0.0
        self.tempos = [(0.0, bpm)]

    def voice(self, name, ch, program, vol, pan, reverb=60):
        self.patch[name] = (ch, program, vol, pan, reverb)

    def note(self, name, start, length, pitch, vel, loose=0.012):
        # tiny timing and loudness differences, so the band does not sound like a machine
        start = max(0, start + rnd.gauss(0, loose))
        vel = int(max(18, min(120, vel + rnd.gauss(0, 4))))
        self.ev.append((name, start, max(0.04, length), pitch, vel))

    def bend(self, name, start, frm, secs):
        self.ev.append((name, start, secs, 'bend', frm))

    def write(self, path):
        mid = mido.MidiFile(ticks_per_beat=TPB)
        msgs = []
        for t, bpm in self.tempos:
            msgs.append((t, 0, mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))))
        for ch, prog, vol, pan, rev in self.patch.values():
            if ch != 9:
                msgs.append((0, 1, mido.Message('program_change', channel=ch, program=prog)))
            for cc, val in ((7, vol), (10, pan), (91, rev)):
                msgs.append((0, 1, mido.Message('control_change', channel=ch, control=cc, value=val)))
        for name, start, length, pitch, val in self.ev:
            ch = self.patch[name][0]
            if pitch == 'bend':
                for i in range(7):
                    k = i / 6
                    msgs.append((start + length * k, 2, mido.Message('pitchwheel', channel=ch, pitch=int(val * (1 - k)))))
            else:
                msgs.append((start, 3, mido.Message('note_on', channel=ch, note=pitch, velocity=val)))
                msgs.append((start + length, 1, mido.Message('note_off', channel=ch, note=pitch)))
        msgs.sort(key=lambda m: (round(m[0] * TPB), m[1]))
        track, last = mido.MidiTrack(), 0
        for t, _, m in msgs:
            tick = round(t * TPB)
            track.append(m.copy(time=tick - last))
            last = tick
        mid.tracks.append(track)
        mid.save(path)


def melody(song, name, bars, tune, at, *, up=0, vel=88, legato=0.92, ornaments=0.5, scale=None):
    """Plays the tune on one instrument with the ornaments a klezmer player would add."""
    t = at
    for _, text in bars:
        for start, length, pitch in parse_bar(text, tune['key'], tune['unit'], tune['bar']):
            p, s = pitch + up, t + start
            accent = 8 if start == 0 else (3 if start % 1 == 0 else -3)
            graced = False
            if length >= 0.5 and rnd.random() < ornaments:
                kind = rnd.random()
                if kind < 0.45:                      # a quick note from above, the "krekhts" sob
                    song.note(name, s - 0.09, 0.08, p + (1 if ornaments > .4 else 2), vel - 22, 0.003)
                    graced = True
                elif kind < 0.75 and length >= 1:    # slide up into a long note
                    song.bend(name, s, -1700, 0.16)
            if length >= 1.9 and ornaments > 0.3 and rnd.random() < 0.6:   # trill, then settle
                n = 6
                for i in range(n):
                    song.note(name, s + i * 0.12, 0.12, p + (1 if i % 2 else 0), vel - 4 - i, 0.002)
                song.note(name, s + n * 0.12, (length - n * 0.12) * legato, p, vel - 4, 0.004)
            else:
                song.note(name, s, length * legato, p, vel + accent, 0.004 if graced else 0.010)
        t += tune['bar']
    return t


def fit(pc, low):
    """The pitch of class `pc` at or just above `low`: keeps chords in one hand position."""
    return low + (pc - low) % 12


def band(song, bars, tune, at, *, feel, transpose=0, vel=60, drums=True, pad=False):
    """Bass, chords and percussion under the melody."""
    t, bar = at, tune['bar']
    for i, (name, _) in enumerate(bars):
        root, kind = CHORD[name]
        root = (root + transpose) % 12
        tones = [fit(root + x, 55) for x in SHAPE[kind]]
        low = fit(root, 36)
        fifth = low + 7 if low + 7 <= 48 else low - 5
        if feel == 'slow':
            song.note('bass', t, bar * 0.9, low, vel - 2)
            for k, p in enumerate(sorted(tones) + [min(tones) + 12]):      # broken chord on the tsimbl
                song.note('tsimbl', t + k * 0.5, 1.0, p, vel - 16 + (4 if k == 0 else 0), 0.02)
            if pad:
                for p in tones:
                    song.note('accordion', t, bar * 0.98, p, vel - 22)
        else:
            pulse = 0.5 if bar == 2.0 else 1.0        # oom-pah, in the tune's own beat
            steps = int(bar / pulse)
            for k in range(steps):
                b = t + k * pulse
                if k % 2 == 0:
                    song.note('bass', b, pulse * 0.8, low if k % 4 == 0 else fifth, vel + 14)
                    if drums:
                        song.note('drums', b, 0.1, 36, vel - 6)
                else:
                    for p in tones:
                        song.note('accordion', b, pulse * 0.45, p, vel - 8)
                    if drums:
                        song.note('drums', b, 0.1, 54, vel - 20)        # tambourine on the off-beat
            if drums and i % 4 == 3:
                song.note('drums', t + bar - pulse, 0.1, 38, vel - 14)
                song.note('drums', t + bar - pulse / 2, 0.1, 38, vel - 8)
        t += bar
    return t


def standard_band(song):
    song.voice('clarinet', 0, 71, 104, 52, 55)
    song.voice('violin', 1, 40, 92, 84, 60)
    song.voice('accordion', 2, 21, 70, 40, 45)
    song.voice('bass', 3, 32, 104, 64, 25)
    song.voice('tsimbl', 4, 15, 88, 96, 65)
    song.voice('drums', 9, 0, 78, 64, 35)
    song.voice('men', 5, 52, 100, 64, 85)
    song.voice('cello', 6, 42, 88, 44, 65)


def street():
    """Rebbe Akiva street: a strolling khosidl."""
    s, k = Song(92), KHOSIDL
    standard_band(s)
    t = band(s, k['A'][:2], k, 0, feel='walk', vel=56)
    for part, lead, second, up2 in (('A', 'clarinet', None, 0), ('A', 'clarinet', 'violin', 0),
                                    ('B', 'violin', None, 0), ('C', 'clarinet', 'cello', -12),
                                    ('C', 'violin', 'tsimbl', 12), ('B', 'clarinet', 'cello', -12),
                                    ('A', 'clarinet', 'violin', 0)):
        band(s, k[part], k, t, feel='walk', vel=60)
        end = melody(s, lead, k[part], k, t, up=12 if lead == 'clarinet' and part == 'A' else 0, vel=90)
        if second:
            melody(s, second, k[part], k, t, up=up2, vel=66, ornaments=0.2)
        if part == 'B':                               # the tune holds one note here: answer it
            for j, p in enumerate((62, 66, 69, 74, 72, 70, 69, 67)):
                s.note('tsimbl', t + 0.5 + j * 0.375, 0.4, p + 12, 64)
        t = end
    s.note('bass', t, 1.5, 38, 78)
    for p in (62, 66, 69):
        s.note('accordion', t, 1.5, p, 60)
    return s, t + 3


def nigun():
    """Mincha at Itzkovitz: men humming a slow nigun, then the instruments join."""
    s, k = Song(63), BELZ
    standard_band(s)
    t = band(s, [('Am', ''), ('Am', '')], k, 0, feel='slow', vel=58)
    plan = (('A', False), ('A', True), ('B1', True), ('B2', True), ('A', True), ('B1', True), ('B2', True), ('A', False))
    for n, (part, full) in enumerate(plan):
        band(s, k[part], k, t, feel='slow', vel=56 + (4 if full else 0), pad=full)
        melody(s, 'men', k[part], k, t, up=-12, vel=84, legato=1.0, ornaments=0)
        if full:
            melody(s, 'cello', k[part], k, t, up=-12, vel=58, legato=1.0, ornaments=0)
        if n in (2, 3, 5):
            melody(s, 'clarinet', k[part], k, t, vel=70, legato=0.98, ornaments=0.45)
        elif n in (4, 6):
            melody(s, 'violin', k[part], k, t, vel=72, legato=1.0, ornaments=0.4)
        t += len(k[part]) * k['bar']
    band(s, [('Am', '')], k, t, feel='slow', vel=50, pad=True)
    s.note('men', t, 2.6, 57, 70)
    return s, t + 4


def simcha():
    """The food and the ending: a freylekhs medley, Siman Tov into the Sadigura nigun and back."""
    s, st, sa = Song(232), SIMAN_TOV, SADIGURA
    standard_band(s)
    t = band(s, [('Am', ''), ('Am', '')], st, 0, feel='dance', transpose=-2, vel=58)
    s.note('clarinet', t - 0.5, 0.45, 62 + 0, 84)
    # Siman Tov is moved down a tone to G minor so it flows into the D freygish / G minor of the next tune
    def siman(t, parts):
        for part, lead, second in parts:
            band(s, st[part], st, t, feel='dance', transpose=-2, vel=62)
            melody(s, lead, st[part], st, t, up=-2, vel=92, legato=0.8, ornaments=0.35)
            melody(s, second, st[part], st, t, up=10 if second == 'violin' else -14, vel=62, legato=0.8, ornaments=0.15)
            t += len(st[part]) * st['bar']
        return t
    t = siman(t, (('A1', 'clarinet', 'cello'), ('A2', 'clarinet', 'violin'), ('B', 'violin', 'clarinet'), ('C', 'clarinet', 'violin')))
    for part, lead, second in (('A1', 'clarinet', 'cello'), ('A2', 'clarinet', 'violin'), ('B1', 'violin', 'cello'),
                               ('B2', 'clarinet', 'violin'), ('C', 'clarinet', 'violin')):
        band(s, sa[part], sa, t, feel='dance', vel=62)
        melody(s, lead, sa[part], sa, t, up=12 if lead == 'clarinet' and part != 'C' else 0, vel=92, legato=0.84, ornaments=0.4)
        melody(s, second, sa[part], sa, t, up={'cello': -12, 'violin': 0}[second], vel=66, legato=0.84, ornaments=0.15)
        t += len(sa[part]) * sa['bar']
    t = siman(t, (('A2', 'violin', 'clarinet'), ('B', 'clarinet', 'violin'), ('C', 'clarinet', 'violin')))
    for p in (55, 58, 62, 67):
        s.note('accordion', t, 1.2, p, 76)
    s.note('bass', t, 1.2, 43, 96)
    s.note('drums', t, 0.1, 36, 90)
    return s, t + 6


def render(name, build):
    song, beats = build()
    secs = beats * 60 / song.bpm
    with tempfile.TemporaryDirectory() as tmp:
        mid, wav = os.path.join(tmp, 'a.mid'), os.path.join(tmp, 'a.wav')
        song.write(mid)
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.6', '-r', '44100', '-o', 'synth.reverb.room-size=0.7',
                        '-o', 'synth.reverb.level=0.7', '-F', wav, SOUNDFONT, mid], check=True)
        out = os.path.join(OUT, name + '.mp3')
        # loudness: the player's LEVEL in js/music.js assumes files of about -18 to -20 dB RMS, so all three must match.
        # the fades let the player restart a track at its end without a click.
        chain = (f'highpass=f=45,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2,'
                 f'loudnorm=I=-14.5:TP=-1.5:LRA=9,afade=t=in:d=1.2,afade=t=out:st={secs - 3:.2f}:d=3')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-t', f'{secs:.2f}', '-af', chain,
                        '-ar', '44100', '-ac', '2', '-b:a', '112k', out], check=True)
    print(f'{name}: {secs:.1f}s  {os.path.getsize(out) // 1024} KB')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, build in (('street', street), ('nigun', nigun), ('simcha', simcha)):
        if len(sys.argv) < 2 or name in sys.argv[1:]:
            render(name, build)
