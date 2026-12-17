#!/usr/bin/env python3
"""Crate Circuit audio: fully synthesized with numpy only,
deterministic. Workshop clunks, an alarm bell, rolling wheels, a
spin-out squeal, coin clinks and two cheerful gamelan-flavoured
loops (pentatonic plucks + soft gong). No downloads, no sampled
or AI audio; every waveform comes from oscillators and seeded
filtered noise.

Outputs sounds/wav/<name>.wav (22050 Hz 16-bit mono),
sounds/<name>.sound and sounds/sounds.go.
Run: python3 tools/synth_audio.py
"""
import math
import os
import wave

import numpy as np

SR = 22050
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WAV_DIR = os.path.join(PROJ, "sounds", "wav")
SOUND_DIR = os.path.join(PROJ, "sounds")
os.makedirs(WAV_DIR, exist_ok=True)
rng = np.random.default_rng(29)


def t_axis(dur):
    return np.arange(int(round(dur * SR)), dtype=np.float64) / SR


def midi(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def env(n, attack=0.005, decay=None):
    e = np.ones(n)
    a = min(n, int(attack * SR))
    if a > 0:
        e[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    if decay:
        e *= np.exp(-np.arange(n) / (decay * SR))
    return e


def tone(freq, dur, decay=0.15, harmonics=(1.0, 0.4, 0.15)):
    t = t_axis(dur)
    x = np.zeros_like(t)
    for i, amp in enumerate(harmonics):
        x += amp * np.sin(2 * np.pi * freq * (i + 1) * t)
    return x * env(len(t), decay=decay)


def noise(dur, decay=0.1, lowpass=0.2):
    x = rng.standard_normal(int(round(dur * SR)))
    # one-pole lowpass, coefficient lowpass in 0..1 (smaller=darker)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += lowpass * (v - acc)
        y[i] = acc
    return y * env(len(y), decay=decay)


def sweep(f0, f1, dur, decay=0.2):
    t = t_axis(dur)
    phase = 2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * dur))
    return np.sin(phase) * env(len(t), decay=decay)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def place(buf, sig, start):
    i = int(round(start * SR))
    if i >= len(buf):
        return buf
    end = min(len(buf), i + len(sig))
    buf[i:end] += sig[:end - i]
    return buf


def normalize(x, peak=0.8):
    m = np.max(np.abs(x))
    return x * (peak / m) if m > 0 else x


def write_wav(name, x, peak=0.8):
    x = normalize(np.asarray(x, dtype=np.float64), peak)
    frames = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    path = os.path.join(WAV_DIR, name + ".wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(frames.tobytes())
    print(name, "%.2fs" % (len(x) / SR), os.path.getsize(path), "bytes")


def melody(notes, beat, decay=0.22, harmonics=(1.0, 0.35, 0.12)):
    """notes: list of (midi or None, beats)."""
    total = sum(b for _, b in notes) * beat
    buf = np.zeros(int(round(total * SR)) + SR // 2)
    at = 0.0
    for m, b in notes:
        if m is not None:
            place(buf, tone(midi(m), b * beat + 0.25, decay, harmonics), at)
        at += b * beat
    return buf


def music_loop(bpm, bars_melody, bass_notes, gong_every=8):
    beat = 60.0 / bpm
    total_beats = sum(b for _, b in bars_melody)
    dur = total_beats * beat
    buf = np.zeros(int(round(dur * SR)))
    # melody plucks (wrap-safe: notes near the end decay past the
    # seam, so add them wrapped to keep the loop continuous)
    at = 0.0
    for m, b in bars_melody:
        if m is not None:
            sig = tone(midi(m), b * beat + 0.3, decay=0.20)
            i = int(round(at * SR))
            idx = (i + np.arange(len(sig))) % len(buf)
            np.add.at(buf, idx, sig * 0.55)
        at += b * beat
    # bass pulse on each beat
    for i in range(int(total_beats)):
        m = bass_notes[i % len(bass_notes)]
        sig = tone(midi(m), beat, decay=0.16, harmonics=(1.0, 0.2))
        j = int(round(i * beat * SR))
        idx = (j + np.arange(len(sig))) % len(buf)
        np.add.at(buf, idx, sig * 0.4)
    # soft gong
    for i in range(0, int(total_beats), gong_every):
        sig = tone(midi(45), 2.2, decay=0.9, harmonics=(1.0, 0.5, 0.33, 0.2))
        j = int(round(i * beat * SR))
        idx = (j + np.arange(len(sig))) % len(buf)
        np.add.at(buf, idx, sig * 0.30)
    # shaker ticks on off-beats
    for i in range(int(total_beats)):
        sig = noise(0.05, decay=0.02, lowpass=0.7)
        j = int(round((i + 0.5) * beat * SR))
        idx = (j + np.arange(len(sig))) % len(buf)
        np.add.at(buf, idx, sig * 0.10)
    return buf


# Pentatonic-ish scale degrees (C major pentatonic around C5=72)
P = [72, 74, 76, 79, 81, 84, 86, 88]

MENU_MELODY = [(P[0], 1), (P[2], 1), (P[4], 1), (P[3], 1),
               (P[2], 1), (P[1], 1), (P[2], 2),
               (P[0], 1), (P[2], 1), (P[4], 1), (P[5], 1),
               (P[4], 1), (P[3], 1), (P[2], 2),
               (P[4], 1), (P[3], 1), (P[2], 1), (P[1], 1),
               (P[2], 1), (P[3], 1), (P[4], 2),
               (P[3], 1), (P[2], 1), (P[1], 1), (P[0], 1),
               (P[1], 1), (None, 1), (P[0], 2)]
GAME_MELODY = [(P[4], 0.5), (P[4], 0.5), (P[5], 0.5), (P[4], 0.5),
               (P[2], 1), (P[3], 1),
               (P[4], 0.5), (P[4], 0.5), (P[6], 0.5), (P[5], 0.5),
               (P[4], 1), (P[2], 1),
               (P[3], 0.5), (P[3], 0.5), (P[4], 0.5), (P[3], 0.5),
               (P[2], 1), (P[1], 1),
               (P[2], 0.5), (P[3], 0.5), (P[4], 0.5), (P[5], 0.5),
               (P[4], 2)]


def main():
    write_wav("sfx_click", tone(880, 0.09, decay=0.03), 0.5)
    # fit part: wooden clunk + metallic tick
    write_wav("sfx_fit", mix(tone(140, 0.22, decay=0.06,
                                  harmonics=(1.0, 0.6, 0.3)),
                             noise(0.08, decay=0.02, lowpass=0.35) * 0.8,
                             place(np.zeros(int(0.25 * SR)),
                                   tone(1560, 0.08, decay=0.02), 0.03)), 0.85)
    write_wav("sfx_refuse", mix(sweep(220, 140, 0.28, decay=0.18),
                                tone(110, 0.28, decay=0.15)), 0.7)
    # race start: alarm bell rings
    bell = np.zeros(int(0.9 * SR))
    for i in range(6):
        place(bell, tone(2093, 0.16, decay=0.05,
                         harmonics=(1.0, 0.6, 0.4)), i * 0.13)
    write_wav("sfx_bell", bell, 0.7)
    # rolling wheels: filtered noise swell
    roll = noise(0.7, decay=10, lowpass=0.12)
    roll *= np.sin(np.pi * np.arange(len(roll)) / len(roll)) ** 1.5
    write_wav("sfx_roll", roll, 0.65)
    # spin-out: descending squeal + thud
    write_wav("sfx_spin", mix(sweep(1400, 300, 0.55, decay=0.3),
                              place(np.zeros(int(0.7 * SR)),
                                    tone(90, 0.3, decay=0.1), 0.4)), 0.75)
    write_wav("sfx_win", melody([(P[0], 0.5), (P[2], 0.5), (P[4], 0.5),
                                 (P[5], 0.5), (P[7], 1.5)], 0.16), 0.85)
    write_wav("sfx_lose", melody([(P[3], 1), (P[2], 1), (P[1], 1),
                                  (P[0] - 12, 2)], 0.22), 0.75)
    # coin: two bright clinks
    coin = np.zeros(int(0.35 * SR))
    place(coin, tone(1975, 0.12, decay=0.04), 0)
    place(coin, tone(2637, 0.18, decay=0.06), 0.07)
    write_wav("sfx_coin", coin, 0.6)
    write_wav("sfx_pause", tone(520, 0.14, decay=0.06), 0.5)
    write_wav("sfx_star", mix(tone(1568, 0.3, decay=0.12),
                              tone(2093, 0.3, decay=0.12),
                              tone(2637, 0.35, decay=0.14)), 0.65)
    write_wav("bgm_menu", music_loop(96, MENU_MELODY, [48, 43, 45, 43]), 0.7)
    write_wav("bgm_game", music_loop(132, GAME_MELODY, [48, 48, 43, 45]), 0.7)

    sounds = [
        ("sfx_click", "sfx", 0.55, 0), ("sfx_fit", "sfx", 0.8, 0),
        ("sfx_refuse", "sfx", 0.7, 0), ("sfx_bell", "sfx", 0.75, 0),
        ("sfx_roll", "sfx", 0.6, 0), ("sfx_spin", "sfx", 0.8, 0),
        ("sfx_win", "sfx", 0.85, 0), ("sfx_lose", "sfx", 0.8, 0),
        ("sfx_coin", "sfx", 0.6, 0), ("sfx_pause", "sfx", 0.5, 0),
        ("sfx_star", "sfx", 0.65, 0),
        ("bgm_menu", "music", 0.42, 1), ("bgm_game", "music", 0.42, 1),
    ]
    for name, group, gain, looping in sounds:
        with open(os.path.join(SOUND_DIR, name + ".sound"), "w") as f:
            f.write('sound: "/sounds/wav/%s.wav"\nlooping: %d\ngroup: "%s"\n'
                    'gain: %.2f\npan: 0.0\nspeed: 1.0\n'
                    % (name, looping, group, gain))
    lines = ["components {", '  id: "audio_manager"',
             '  component: "/audio/audio.script"', "}"]
    for name, _, _, _ in sounds:
        lines += ["components {", '  id: "%s"' % name,
                  '  component: "/sounds/%s.sound"' % name, "}"]
    with open(os.path.join(SOUND_DIR, "sounds.go"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("sounds.go + .sound files:", len(sounds))


if __name__ == "__main__":
    main()
