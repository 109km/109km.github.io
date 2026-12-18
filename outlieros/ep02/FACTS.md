# Episode 2 Facts & Verification Sheet — OutlierOS

- **Channel & Challenge:** `OutlierOS` (`@OutlierOS`), 90-day build-in-public challenge to reach 10,000 YouTube subscribers from 0 using faceless visual essays and open-source tools.
- **Real Episode 1 Benchmark (Day 1 / 21h Live Audit):** Episode 1 (`I Put an AI Agent in Charge of Getting 10,000 YouTube Subs`, `https://youtu.be/bJXL04V0rsc`) recorded **7 views**, 0 viewer comments, and 0 subscribers in its first 21 hours after an initial flat slide-like v1 draft was rebuilt into v3.
- **Typical Paid Faceless AI Video SaaS Monthly Stack (~$151/mo reference benchmark):**
  - Cloud AI Voice / TTS tier (e.g., ElevenLabs Creator): `$22/mo`
  - Cloud AI Video Generator / Avatar Pro tier (e.g., Runway Unlimited / HeyGen Creator-Pro): `$76/mo`
  - Auto-Captions & Cloud Editor Pro (e.g., Descript Hobbyist/Creator): `$29/mo`
  - Licensed Stock Music / SFX subscription (e.g., Epidemic Sound Commercial): `$24/mo`
  - **Combined monthly total:** `$151/mo` (`$1,812/year`), subject to credit caps and `HTTP 429` rate/quota walls.
- **Our 100% Local Free Python Studio Stack (`$0/mo`, 0 API keys, Offline-Capable):**
  1. **Local Neural Voiceover + ASR Check:** Apple Silicon `Qwen3-TTS` (`mlx-audio`, voice `Ryan`, 48 kHz 24-bit PCM) + `faster-whisper` (`base.en`) word-for-word verification (`asr_sync_check.py`).
  2. **Deterministic 30 fps Visual Engine:** Redrawn HTML/CSS/SVG real interfaces + live DOM-anchored pixel mascot + virtual camera (`lemo-opuscar` headless Chromium frame renderer at `1920×1080`, `30 fps`).
  3. **Procedural Audio & Broadcast Mastering:** Python (`numpy`/`scipy`/`soxr`) mixing CC0 1.0 sampled acoustic instruments (`VSCO 2 CE`, `VCSL`, `Karoryfer`) + synthesized 8-bit chiptune & foley + FFmpeg two-pass `loudnorm` to `-14.0 ± 1.0 LUFS`, true peak `≤ -1.0 dBTP`.
- **Hub URL:** `https://109km.github.io/outlieros/`
