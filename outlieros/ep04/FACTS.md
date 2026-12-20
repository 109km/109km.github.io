# Episode 4 Verified Hardware & Math Facts — Mac Mini Local AI

- **Base Mac mini M4 (Apple official specs):**
  - Starting price: `$599` (`16 GB` Unified Memory, `256 GB` SSD)
  - RAM options: `16 GB`, `24 GB`, `32 GB` (soldered / non-upgradeable)
  - Memory bandwidth: **`120 GB/s`**
- **Mac mini M4 Pro (Apple official specs):**
  - Starting price: `$1,399` (`24 GB` Unified Memory)
  - RAM options: `24 GB`, `48 GB`, `64 GB`
  - Memory bandwidth: **`273 GB/s`** (~`2.28×` base M4)
- **LLM Memory & Speed Physics (4-bit Q4_K_M quantization):**
  - Approximate weight footprint: `~0.60–0.65 GB` per billion parameters (e.g., `8B` ≈ `5 GB`, `14B` ≈ `9 GB`, `32B` ≈ `20 GB`, `70B` ≈ `40–42 GB`)
  - Default macOS GPU wired memory cap: `~75%` of total Unified Memory (`~12 GB` on 16GB, `~24 GB` on 32GB, `~48 GB` on 64GB)
  - Token generation speed rule (memory-bandwidth bound):
    `tok/s ≈ (Memory Bandwidth GB/s ÷ Active Model Size GB) × 0.75–0.85`
  - Dense 32B (`~20 GB` active) on Base M4 (`120 GB/s`): `120 / 20 × 0.8 ≈ 4.8 tok/s`
  - Dense 32B (`~20 GB` active) on M4 Pro (`273 GB/s`): `273 / 20 × 0.8 ≈ 10.9 tok/s`
  - Mixture-of-Experts 30B-A3B (`~17 GB` total in RAM, `~2 GB` active per token) on Base M4 (`120 GB/s`): `120 / 2 × 0.75–0.85 ≈ 45–50+ tok/s`
- **Pro-Dev macOS Tuning:**
  - `sudo sysctl iogpu.wired_limit_mb=<MB>` adjusts the macOS Metal GPU wired memory ceiling (resets on reboot; keep at least `6–8 GB` free for macOS).
- **Interactive Tool URL:** `https://109km.github.io/outlieros/ep04/`
