#!/usr/bin/env python3
"""Dual-resolution soundtrack & foley mixer for OutlierOS Ep 02 (living-screencast).

Layer 1 (Hi-Fi World): CC0 1.0 sampled acoustic upright piano, jazz upright bass,
vibraphone, glockenspiel, cajon, hihat, shaker, toms, clash (VSCO 2 CE, VCSL, Karoryfer).
Layer 2 (Mascot Voice): 8-bit pulse/square chiptune counter-melody + hop/land/cheer pips.
Layer 3 (Foley): human-jitter mechanical keyboard thocks, trackpad clicks, whip swishes,
429 error bonk, Wi-Fi switch toggle + offline low-pass filter sweep.
Layer 4 (VO): Local Qwen3-TTS (Ryan, 48 kHz) with smooth sidechain ducking (+10.5 dB over bed).
"""
import json
import os
import pathlib
import sys

LEMO_ROOT = pathlib.Path(os.environ.get("LEMO_OPUSCAR_HOME", "~/lemo-opuscar")).expanduser()
sys.path.insert(0, str(LEMO_ROOT))

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

from core.audio import sampler as S
from core.audio.sfx import SR, add, bp, click, compress, ding, env_exp, hp, limit, lp, noise, norm, pop, t_, thump, whoosh

PROJ = pathlib.Path(__file__).resolve().parent


def square_note(freq, dur, duty=0.25, vel=0.5):
    tt = t_(dur)
    phase = (tt * freq) % 1.0
    raw = np.where(phase < duty, 1.0, -1.0)
    # Soft attack + musical decay, gently bandlimited so it sounds retro-clean not harsh
    env = np.minimum(1.0, tt / 0.008) * np.exp(-tt / max(0.08, dur * 0.65))
    return lp(raw * env, 4600, o=2) * vel


def chirp_8bit(f0, f1, dur=0.11, vel=0.45):
    tt = t_(dur)
    freqs = np.linspace(f0, f1, len(tt))
    phase = (np.cumsum(freqs) / SR) % 1.0
    raw = np.where(phase < 0.35, 1.0, -1.0)
    env = np.minimum(1.0, tt / 0.004) * np.exp(-tt / (dur * 0.55))
    return lp(raw * env, 5200, o=2) * vel


def key_thock(rng, vel=0.35):
    d = 0.055
    tt = t_(d)
    pitch = 0.90 + rng.random() * 0.22
    th = np.sin(2 * np.pi * 165 * pitch * tt) * env_exp(d, 0.012) * 0.65
    cl = hp(noise(d), 2800) * env_exp(d, 0.0022) * 0.55
    mid = bp(noise(d), 900, 2200) * env_exp(d, 0.006) * 0.45
    return norm(th + cl + mid) * vel


def error_bonk(vel=0.55):
    d = 0.34
    tt = t_(d)
    a = np.sin(2 * np.pi * 196 * tt) * env_exp(d, 0.14)
    b = np.sin(2 * np.pi * 185 * tt) * env_exp(d, 0.14) * 0.85
    c = thump(0.5, 68)[:len(tt)]
    return norm(a + b + c * 0.6) * vel


def build_score(dur, acts, wifi_t, finale_t):
    """Build two versions of the CC0 acoustic band: bright (light) + low-passed (offline dark)."""
    S.seed(42)
    bpm = 108.0
    beat = 60.0 / bpm  # ~0.5556 s
    bar = beat * 4.0   # ~2.2222 s

    # Warm uplifting studio progression: Cmaj9 -> Am9 -> Fmaj7 -> G6
    prog = [
        ("C2", ["C4", "E4", "G4", "B4", "D5"]),
        ("A1", ["A3", "C4", "E4", "G4", "B4"]),
        ("F2", ["F3", "A3", "C4", "E4", "A4"]),
        ("G2", ["G3", "B3", "D4", "E4", "A4"]),
    ]

    events = []
    n_bars = int(dur / bar) + 1
    act2_s, act3_s = acts["act2"][0], acts["act3"][0]
    act4_s, act5_s = acts["act4"][0], acts["act5"][0]

    for b in range(n_bars):
        t0 = b * bar
        if t0 >= dur - 2.2:
            break
        bass_root, chord = prog[b % 4]

        # Quiet breath right before Wi-Fi OFF click (1.25s silence beat)
        in_wifi_silence = (wifi_t - 1.15 <= t0 <= wifi_t + 0.25)
        if in_wifi_silence:
            continue

        # Piano comping (upright, CC0 VSCO 2 CE)
        vel_p = 0.46 if t0 < act2_s else (0.38 if t0 < act3_s else 0.50)
        for idx, note_p in enumerate(chord[:4]):
            events.append((t0 + idx * 0.018, "upright", note_p, bar * 0.88, vel_p * (0.95 - idx * 0.05), -0.25 + idx * 0.12))
        # Syncopated upper sparkle on beat 2.5
        events.append((t0 + beat * 2.5, "upright", chord[4], beat * 1.1, vel_p * 0.72, 0.22))

        # Jazz upright bass (Karoryfer Sneakybass, CC0)
        if t0 >= 2.0:
            events.append((t0, "jazz_bass", bass_root, beat * 1.8, 0.58, -0.08))
            events.append((t0 + beat * 2.0, "jazz_bass", bass_root, beat * 1.4, 0.50, -0.05))
            events.append((t0 + beat * 3.5, "jazz_bass", bass_root, beat * 0.45, 0.46, -0.05))

        # Tight acoustic percussion (VCSL CC0) — drops out in Act 2 tension & pre-Wi-Fi suspense
        drums_on = (t0 >= 4.2 and not (act2_s <= t0 < act2_s + 14.0) and not (wifi_t - 4.0 <= t0 < wifi_t + 0.6))
        if drums_on:
            events.append((t0, "cajon", "bass", 0.35, 0.52, 0.0))
            events.append((t0 + beat * 1.0, "cajon", "slap", 0.25, 0.40, 0.08))
            events.append((t0 + beat * 2.0, "cajon", "bass", 0.35, 0.46, 0.0))
            events.append((t0 + beat * 2.5, "cajon", "tone", 0.25, 0.36, -0.08))
            events.append((t0 + beat * 3.0, "cajon", "slap", 0.25, 0.42, 0.08))
            for h in range(8):
                events.append((t0 + h * (beat * 0.5), "hihat", "closed", 0.14, 0.26 if h % 2 == 0 else 0.18, 0.25))
            events.append((t0 + beat * 1.5, "shaker", "down", 0.2, 0.22, -0.28))

        # Vibraphone warmth in Act 3 & Act 5
        if (act3_s <= t0 < act4_s) or (t0 >= act5_s):
            events.append((t0 + beat * 1.5, "vibraphone", chord[2], beat * 1.8, 0.34, 0.32))
            if b % 2 == 1:
                events.append((t0 + beat * 3.0, "glockenspiel", chord[4], beat * 1.5, 0.24, -0.35))

    # Finale warm Cmaj9 resolved chord right as end card lands
    for idx, p in enumerate(["C3", "G3", "B3", "D4", "E4", "G4"]):
        events.append((finale_t + idx * 0.035, "upright", p, 4.2, 0.56, -0.25 + idx * 0.10))
    events.append((finale_t, "vibraphone", "E5", 4.0, 0.40, 0.25))
    events.append((finale_t + 0.12, "glockenspiel", "G5", 3.5, 0.28, -0.25))

    band = S.render(events, dur=dur, master=False)
    band = S.room(band, size=0.38, mix=0.14)

    # Create warm low-passed "Offline Night Mode" version after Wi-Fi OFF until Finale opens filter
    band_dark = np.zeros_like(band)
    band_dark[:, 0] = lp(band[:, 0], 1150, o=2)
    band_dark[:, 1] = lp(band[:, 1], 1150, o=2)

    n = len(band)
    tt = np.arange(n) / SR
    # Smooth crossfade mask: 1.0 during offline dark mode (wifi_t .. finale_t), 0.0 bright otherwise
    dark_in = np.clip((tt - wifi_t) / 0.85, 0.0, 1.0)
    dark_out = np.clip((tt - finale_t) / 0.90, 0.0, 1.0)
    dark_mix = np.clip(dark_in - dark_out, 0.0, 1.0)[:, None]
    out = band * (1.0 - dark_mix) + band_dark * dark_mix

    # Add gentle 8-bit mascot counter-melody motifs in Act 3 & Act 4 right-side win
    chip = np.zeros((n, 2), np.float32)
    motif = [523.25, 659.25, 783.99, 987.77, 783.99, 659.25]  # C5 E5 G5 B5 G5 E5
    t_cur = act3_s + 0.5
    idx = 0
    while t_cur < act5_s - 2.0:
        if not (wifi_t - 1.5 <= t_cur <= wifi_t + 0.8):
            f = motif[idx % len(motif)]
            pan = 0.38 if t_cur >= act4_s else 0.18
            add(chip, square_note(f, 0.18, duty=0.25, vel=0.16), t_cur, gain=1.0, pan=pan)
            idx += 1
        t_cur += beat * 2.0

    return out + chip


def main():
    t0_arg = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    t1_arg = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    out_path = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else (PROJ / "out/mix.wav")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tl = json.loads((PROJ / "timeline.json").read_text())
    dur = max(float(tl["duration"]), t1_arg)
    n_samples = int(round(dur * SR))

    ev_file = PROJ / "events.json"
    ev_list = json.loads(ev_file.read_text()).get("ev", []) if ev_file.exists() else []

    wifi_t = next((e["t"] for e in ev_list if e.get("type") == "wifi_off"), tl["acts"]["act4"][0] + 14.0)
    finale_t = next((e["t"] for e in ev_list if e.get("type") == "finale_chord"), tl["duration"] - 4.0)

    # 1. Voiceover track + speech activity envelope for clean sidechain ducking
    vo_buf = np.zeros((n_samples, 2), np.float32)
    speech_mask = np.zeros(n_samples, np.float32)
    for item in tl["vo"]:
        wav_p = PROJ / "vo/tight" / f"{item['id']}.wav"
        x, sr_in = sf.read(wav_p, dtype="float32")
        if x.ndim > 1:
            x = x.mean(axis=1)
        # Normalize each clip gently to consistent conversational level before mixing
        rms = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
        x = x * (0.165 / rms)
        x = compress(x, thr=0.35, ratio=2.6, att=0.005, rel=0.07)
        s = int(round(item["start"] * SR))
        e = min(n_samples, s + len(x))
        if e > s:
            vo_buf[s:e, 0] += x[:e - s]
            vo_buf[s:e, 1] += x[:e - s]
            m0 = max(0, s - int(0.08 * SR))
            m1 = min(n_samples, e + int(0.18 * SR))
            speech_mask[m0:m1] = 1.0

    # Smooth speech envelope (attack 60ms, release 240ms) for silky music ducking
    from scipy.ndimage import uniform_filter1d
    duck_env = uniform_filter1d(speech_mask, size=int(0.22 * SR))
    # Bed gain: 0.25 under speech (~ -12 dB), 0.72 during pauses/end-hold
    bed_gain = (0.72 - 0.47 * duck_env)[:, None]

    # 2. Dual-resolution musical score (CC0 acoustic + 8-bit mascot)
    music = build_score(dur, tl["acts"], wifi_t, finale_t)
    # Normalize music bed RMS so ducked speech separation hits ~ +11 dB sweet spot
    m_rms = float(np.sqrt(np.mean(music ** 2)) + 1e-9)
    music = music * (0.155 / m_rms)

    # 3. Foley & 8-bit mascot action SFX from events.json
    foley = np.zeros((n_samples, 2), np.float32)
    rng = np.random.default_rng(109)
    asr_freqs = [523.25, 659.25, 783.99, 880.00, 1046.50]

    for e in ev_list:
        et = float(e["t"])
        kind = e.get("type")
        if kind == "pop":
            add(foley, pop(0.32), et, gain=0.65, pan=float(rng.uniform(-0.25, 0.25)))
        elif kind == "click":
            add(foley, click(1.15, 0.45), et, gain=0.75, pan=0.1)
        elif kind == "key":
            add(foley, key_thock(rng, 0.30), et, gain=0.60, pan=float(rng.uniform(-0.15, 0.15)))
        elif kind == "whip":
            add(foley, whoosh(0.28, 0.36), et, gain=0.62, pan=0.0)
        elif kind == "error429":
            add(foley, error_bonk(0.50), et, gain=0.78, pan=-0.15)
        elif kind == "hop":
            add(foley, chirp_8bit(280, 620, 0.10, 0.36), et, gain=0.62, pan=0.12)
        elif kind == "land":
            add(foley, chirp_8bit(240, 130, 0.08, 0.34), et, gain=0.58, pan=0.12)
        elif kind == "alert":
            add(foley, chirp_8bit(660, 990, 0.11, 0.36), et, gain=0.65, pan=-0.1)
        elif kind == "asr_hop":
            idx = int(e.get("idx", 0)) % len(asr_freqs)
            add(foley, square_note(asr_freqs[idx], 0.14, 0.30, 0.28), et, gain=0.62, pan=-0.2 + idx * 0.1)
        elif kind == "lufs_lock":
            add(foley, ding(0.32), et, gain=0.55, pan=0.15)
        elif kind == "chapter":
            # Acoustic tom fill + soft clash at chapter seams
            add(foley, S.hit("toms", "high", 0.45), max(0, et - 0.18), gain=0.35, pan=-0.15)
            add(foley, S.hit("toms", "low", 0.50), max(0, et - 0.08), gain=0.38, pan=0.15)
            add(foley, S.hit("clash", "short", 0.32), et, gain=0.22, pan=0.0)
        elif kind == "cell_burst":
            add(foley, whoosh(0.24, 0.35), et, gain=0.65, pan=0.0)
            add(foley, chirp_8bit(440, 880, 0.12, 0.32), et + 0.04, gain=0.55, pan=0.2)
        elif kind == "wifi_off":
            add(foley, click(0.85, 0.55), et, gain=0.85, pan=0.35)
            add(foley, thump(0.55, 62), et + 0.04, gain=0.72, pan=0.0)
        elif kind == "cheer":
            for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
                add(foley, square_note(f, 0.16, 0.30, 0.28), et + k * 0.065, gain=0.65, pan=0.25)

    # Combine all stems, apply subtle fade-out on last 0.4s, and look-ahead limit
    mix = vo_buf + music * bed_gain + foley * (0.90 - 0.35 * duck_env)[:, None]
    fade = int(0.45 * SR)
    if fade < n_samples:
        mix[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]

    mix[:, 0] = limit(mix[:, 0], ceil=0.88)
    mix[:, 1] = limit(mix[:, 1], ceil=0.88)

    sf.write(str(out_path), mix.astype(np.float32), SR, subtype="PCM_24")
    vo_rms = float(np.sqrt(np.mean(vo_buf[speech_mask > 0.5] ** 2)) + 1e-9)
    bed_rms = float(np.sqrt(np.mean((music * bed_gain)[speech_mask > 0.5] ** 2)) + 1e-9)
    sep_db = 20 * np.log10(vo_rms / bed_rms)
    print(f"Wrote {out_path} ({dur:.2f}s) | VO-over-bed separation: +{sep_db:.1f} dB")


if __name__ == "__main__":
    main()
