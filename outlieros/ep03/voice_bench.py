#!/usr/bin/env python3
"""OutlierOS Ep. 03 — 5-Voice Free Local TTS Benchmark & Audition CLI (MIT License)

Benchmarks up to 5 free TTS voices on your own script, writes level-matched WAV clips,
and prints a Markdown table with real generation time and Real-Time Factor (RTF).

Usage:
  python3 voice_bench.py --text "Your test sentence here" --out ./auditions
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import time


DEFAULT_TEXT = (
    "Local Python rendered this frame offline at thirty frames per second with zero cloud bills."
)
DRY_PROMPT = (
    "Speak in a calm, understated, matter-of-fact tone like a senior software engineer "
    "talking quietly at a desk. Flat steady cadence, low-key delivery, zero excitement, zero drama."
)


def wav_duration(path: pathlib.Path) -> float:
    import soundfile as sf
    x, sr = sf.read(str(path))
    return len(x) / float(sr)


def main():
    ap = argparse.ArgumentParser(description="Benchmark free local & keyless TTS voices.")
    ap.add_argument("--text", default=DEFAULT_TEXT, help="Sentence to synthesize across all engines")
    ap.add_argument("--out", default="./voice_auditions", help="Output folder for WAVs + results.json")
    ap.add_argument("--kokoro-model", default="kokoro-v1.0.onnx", help="Path to kokoro-v1.0.onnx")
    ap.add_argument("--kokoro-voices", default="voices-v1.0.bin", help="Path to voices-v1.0.bin")
    ap.add_argument("--skip-qwen", action="store_true", help="Skip Qwen3-TTS MLX (1.95 GB)")
    args = ap.parse_args()

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    results = []

    # 1. macOS built-in say (zero install baseline)
    if shutil.which("say") and ffmpeg:
        aiff = out / "01_macos_say_daniel.aiff"
        wav = out / "01_macos_say_daniel.wav"
        t0 = time.perf_counter()
        subprocess.run(["say", "-v", "Daniel", "-o", str(aiff), args.text], check=True)
        gen_s = time.perf_counter() - t0
        subprocess.run([ffmpeg, "-y", "-i", str(aiff), "-ar", "48000", "-ac", "1", str(wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        aiff.unlink(missing_ok=True)
        dur = wav_duration(wav)
        results.append({"engine": "macOS say (Daniel)", "offline": True, "gen_s": round(gen_s, 2), "audio_s": round(dur, 2), "speed_x": round(dur / max(gen_s, 0.01), 1), "file": wav.name})

    # 2 & 3. Kokoro v1.0 ONNX (offline Apache 2.0)
    try:
        import soundfile as sf
        from kokoro_onnx import Kokoro
        if pathlib.Path(args.kokoro_model).exists() and pathlib.Path(args.kokoro_voices).exists():
            k = Kokoro(args.kokoro_model, args.kokoro_voices)
            for idx, (voice, spd, label) in enumerate([("bm_george", 0.98, "Kokoro v1.0 (bm_george UK)"), ("am_michael", 0.99, "Kokoro v1.0 (am_michael US)")], start=2):
                wav = out / f"0{idx}_kokoro_{voice}.wav"
                t0 = time.perf_counter()
                audio, sr = k.create(args.text, voice=voice, speed=spd, lang="en-us")
                gen_s = time.perf_counter() - t0
                sf.write(str(wav), audio, sr)
                dur = len(audio) / float(sr)
                results.append({"engine": label, "offline": True, "gen_s": round(gen_s, 2), "audio_s": round(dur, 2), "speed_x": round(dur / max(gen_s, 0.01), 1), "file": wav.name})
    except ImportError:
        print("[skip] kokoro-onnx not installed (pip install kokoro-onnx soundfile)")

    # 4. Edge-TTS (free keyless cloud neural)
    if ffmpeg:
        try:
            mp3 = out / "04_edge_brian.mp3"
            wav = out / "04_edge_brian.wav"
            t0 = time.perf_counter()
            subprocess.run([sys.executable, "-m", "edge_tts", "--voice", "en-US-BrianNeural", "--text", args.text, "--write-media", str(mp3)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            gen_s = time.perf_counter() - t0
            subprocess.run([ffmpeg, "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            mp3.unlink(missing_ok=True)
            dur = wav_duration(wav)
            results.append({"engine": "Edge-TTS (BrianNeural)", "offline": False, "gen_s": round(gen_s, 2), "audio_s": round(dur, 2), "speed_x": round(dur / max(gen_s, 0.01), 1), "file": wav.name})
        except Exception:
            print("[skip] edge-tts unavailable or offline (pip install edge-tts)")

    # 5. Qwen3-TTS 1.7B MLX (Apple Silicon offline, dry dev prompt)
    if not args.skip_qwen:
        try:
            import numpy as np, soundfile as sf
            from mlx_audio.tts.utils import load_model
            model = load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit")
            wav = out / "05_qwen3_ryan_dry.wav"
            t0 = time.perf_counter()
            res = list(model.generate_custom_voice(text=args.text, speaker="Ryan", language="English", instruct=DRY_PROMPT))
            gen_s = time.perf_counter() - t0
            audio = np.concatenate([np.asarray(r.audio, dtype=np.float32) for r in res])
            sr = int(res[0].sample_rate)
            sf.write(str(wav), audio, sr)
            dur = len(audio) / float(sr)
            results.append({"engine": "Qwen3-TTS 1.7B MLX (Dry)", "offline": True, "gen_s": round(gen_s, 2), "audio_s": round(dur, 2), "speed_x": round(dur / max(gen_s, 0.01), 1), "file": wav.name})
        except ImportError:
            print("[skip] mlx-audio not installed (Apple Silicon only: pip install mlx-audio)")

    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print("\n| Engine | Offline | Gen (s) | Audio (s) | Speed | File |")
    print("|---|---|---:|---:|---:|---|")
    for r in results:
        print(f"| {r['engine']} | {'Yes' if r['offline'] else 'No'} | {r['gen_s']} | {r['audio_s']} | {r['speed_x']}x RT | {r['file']} |")


if __name__ == "__main__":
    main()
