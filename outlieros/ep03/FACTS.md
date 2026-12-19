# Episode 3 Facts & Benchmark Sheet — OutlierOS

- **Trigger Event (Real Live YouTube Comment on Ep 2, Dec 19, 2026):**
  - Commenter: `@NK5LLC` on `https://www.youtube.com/watch?v=F0fVaX0i95A`
  - Quote: `"JFC That AI voice is horrible. It's sounds like the over-excited little boy in every Disney cartoon. So dramatic all the time for no reason."`
- **Root Cause Verified in Code (`gen_vo.py` line 24):**
  - Default Qwen3-TTS prompt: `"Speak clearly, warmly, and engagingly like a friendly Vox or Kurzgesagt documentary narrator explaining an intuitive idea to a beginner. Natural brisk pace, warm smile in the voice, crisp diction."` at `1.14x` tempo.
- **Measured Apple Silicon 5-Voice Benchmark (Same 2-Sentence Tech Script, Dec 19, 2026):**
  1. `macOS say (Daniel)` — `0 MB`, Offline, `1.19 s` gen for `13.56 s` audio (`11.4×` real-time, `RTF 0.088`)
  2. `Qwen3-TTS 1.7B MLX (Ryan, Dry Dev Prompt)` — `1,950 MB`, Offline, `4.60 s` load, `5.80 s` gen for `16.48 s` audio (`2.8×` real-time, `RTF 0.352`)
  3. `Edge-TTS (en-US-BrianNeural)` — `0 MB` local, Cloud Free Keyless, `2.87 s` for `12.43 s` audio (`4.3×` real-time, `RTF 0.231`)
  4. `Kokoro v1.0 ONNX (bm_george)` — `325 MB` Apache 2.0, Offline, `0.43 s` load, `2.75 s` gen for `14.31 s` audio (`5.2×` real-time, `RTF 0.192`)
  5. `Kokoro v1.0 ONNX (am_michael)` — `325 MB` Apache 2.0, Offline, `0.43 s` load, `3.13 s` gen for `14.78 s` audio (`4.7×` real-time, `RTF 0.212`) — **WINNER**
- **Challenge Day:** Day 3 / 90 (`@OutlierOS`, `https://109km.github.io/outlieros/ep03/`)
