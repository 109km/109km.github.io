# OutlierOS Episode 2 — Free Local Python Video Studio Starter Blueprint

> **Video:** [I Replaced $150/mo of AI Video Tools With Free Local Python](https://youtu.be/F0fVaX0i95A)  
> **Channel Hub:** https://109km.github.io/outlieros/  
> **Cost:** `$0.00/mo` · **API Keys:** `0` · **Offline-Capable:** `100%`

This starter bundle contains the real architecture, mascot sprite engine (`Pip`), redrawn 2D UI components, 30 fps virtual camera timeline, dual-resolution Python audio mixer, and native 16:9 cover template used to render Episode 2 of the OutlierOS 90-day 0 → 10,000 subscribers challenge.

---

## What It Replaces ($151/mo → $0/mo)

| Paid Cloud SaaS Category | Typical Tier | Local Free Replacement |
|---|---|---|
| Cloud Neural TTS Credits | ~$22/mo | Local Apple Silicon **Qwen3-TTS** (`mlx-audio`) or **Kokoro / Edge-TTS** |
| Cloud AI Video / Avatar Queue | ~$76/mo | Deterministic **2D HTML/CSS/SVG + Headless Chromium** (`30 fps`, sharp vector DOM) |
| Auto-Captions & Sync Editor | ~$29/mo | Local **faster-whisper** word-for-word ASR check + verbatim `.srt` export |
| Stock Music & SFX License | ~$24/mo | **CC0 1.0** sampled acoustic instruments (`VSCO 2 CE`, `VCSL`, `Karoryfer`) + Python 8-bit synth + FFmpeg two-pass `loudnorm` |
| **Total** | **$151/mo ($1,812/yr)** | **$0.00 / mo (No HTTP 429 quota walls)** |

---

## Included Files

- `lines.json` — All 25 Whisper-verified voiceover lines structured with the 5-Step Addictive Storytelling framework (*Stop / Stay / Feel / Finish / Send*).
- `timeline.json` — Locked timestamps with dramatic silence beats (`Wi-Fi: OFF` sweep and Spotlight Freeze) and a `3.2 s` poster-pure end hold.
- `mascot.js` — Original 16×12 square-pixel mascot (`Pip`) with 9 eye states, 4 arm states, pixel props, anticipation/squash-and-stretch jump physics, and beat-synced idle breathing.
- `ui.js` — Redrawn high-resolution macOS, billing dashboard, YouTube Studio, IDE, and split-race windows with live-measured `data-anchor` top edges.
- `main.js` & `index.html` — Deterministic 30 fps camera engine (push-ins, whip-pans with velocity-derived directional motion blur, circular dark-mode reveal, Spotlight Freeze, verbatim caption pill).
- `mix.py` — Dual-resolution Python audio mixer (CC0 acoustic band + 8-bit square-wave mascot voice + human-jitter keyboard/hop foley + automatic sidechain ducking under voiceover).
- `cover.html` — Native 1920×1080 split-screen thumbnail template.
- `subtitles_en.srt`, `FACTS.md`, `CREDITS.md` — Captions, verified numbers, and CC0 attributions.

---

## Quick Start (3 Stages)

### Stage 1 — Local Neural Voiceover + Whisper ASR Verification
1. Install Python 3.11+ with `mlx-audio` (Apple Silicon) or `kokoro-onnx`, plus `faster-whisper`, `numpy`, `scipy`, and `soundfile`.
2. Generate `48 kHz` 24-bit WAV clips from `lines.json` into `vo/tight/<id>.wav`.
3. Run `faster-whisper` (`base.en`) against `vo/tight/` to verify every word before rendering a single frame.

### Stage 2 — Deterministic 30 fps Visual Engine
Serve this directory over local HTTP (e.g. `python3 -m http.server 8000`) and open `index.html` in Chromium, or drive `window.render(t)` across frames `0..4755` via Playwright/headless Chromium (such as the open-source `lemo-opuscar` frame renderer):
```bash
node core/render/events.mjs ./ep02-local-studio-starter
node core/render/video.mjs ./ep02-local-studio-starter --fps 30 --workers 6 --out out/video.mp4
```

### Stage 3 — Python Dual-Layer Mix & Broadcast Mastering (-14.0 LUFS)
```bash
export LEMO_OPUSCAR_HOME=~/lemo-opuscar
python3 mix.py 0 158.538 out/mix.wav
ffmpeg -y -i out/video.mp4 -i out/mix.wav \
  -af "loudnorm=I=-14:TP=-1.2:LRA=7" \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart ep02_final.mp4
```

---

## Credits & License
- Starter code (`mascot.js`, `ui.js`, `main.js`, `index.html`, `cover.html`, `mix.py`): **MIT License** — remix freely for your own channel!
- Acoustic sample libraries referenced in `mix.py`: **CC0 1.0** (Versilian Studios VSCO 2 CE & VCSL, Karoryfer Samples).
