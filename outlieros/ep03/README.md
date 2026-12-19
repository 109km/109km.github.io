# OutlierOS Episode 3 — 5-Voice Free Local TTS Benchmark CLI

> **Channel Hub:** https://109km.github.io/outlieros/  
> **Interactive Audio Lab:** https://109km.github.io/outlieros/ep03/  
> **Winner:** **Kokoro v1.0 ONNX (`am_michael`)** — `325 MB` Apache 2.0, `4.7x` real-time on Apple Silicon, `100%` offline, `$0.00`.

## Quick Start

```bash
curl -sLO https://109km.github.io/outlieros/ep03/voice_bench.py
pip install kokoro-onnx soundfile edge-tts
python3 voice_bench.py --text "Your test sentence here" --out ./voice_auditions
```

Add `--skip-qwen` if you are not on Apple Silicon (or don't want to download the 1.95 GB Qwen3-TTS MLX model).

## Measured Apple Silicon Benchmark (Dec 19, 2026)

| # | Engine & Voice | Offline | Model Size | Speed (`RTF`) | Verdict |
|---|---|---|---:|---:|---|
| 1 | macOS `say` (`Daniel`) | Yes | `0 MB` | `11.4x RT` | Too robotic for YouTube |
| 2 | `Qwen3-TTS 1.7B MLX` (`Ryan`, dry prompt) | Yes | `1.95 GB` | `2.8x RT` | Calmer, heavy RAM |
| 3 | `Edge-TTS` (`en-US-BrianNeural`) | No (Cloud) | `0 MB` | `4.3x RT` | Natural, needs Wi-Fi |
| 4 | `Kokoro v1.0 ONNX` (`bm_george` UK) | Yes | `325 MB` | `5.2x RT` | Crisp UK runner-up |
| 5 | **`Kokoro v1.0 ONNX` (`am_michael` US)** | **Yes** | **`325 MB`** | **`4.7x RT`** | **Winner — calm dev tone** |

## License
- `voice_bench.py` & `mascot.js`: MIT License.
- Kokoro v1.0 weights: Apache 2.0.
