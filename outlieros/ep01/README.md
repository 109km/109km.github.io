# YouTube Outlier Finder (Zero-API, Zero-Dependency)

Built live for **Episode 1** of the *0 → 10,000 Subscribers in 90 Days* experiment.

This CLI scans YouTube search results for any niche, filters for **small/growing channels**, computes each creator's true **median baseline views** from their recent uploads, and surfaces **outlier videos**—videos punching 3x to 30x+ above the creator's normal baseline.

## Why Median (Not Average)?
If a 2,000-sub channel normally gets `600` views and one video hits `180,000` views, the **mean** inflates to `18,000+` (hiding how big the breakout really was). Using the **median** preserves the true baseline (`600`) so real breakouts stand out immediately.

## Requirements
- **Python 3.10+** (standard library only — zero `pip install` needed, zero API keys required).

## Quick Start

```bash
# Run with default Tech/AI Build-in-Public seed queries
python3 projects/ep01-outlier-finder/outlier_finder.py --sync-channel-os

# Or pass custom queries & filters
python3 projects/ep01-outlier-finder/outlier_finder.py \
  --queries "vibe coding saas,claude code workflow,local ai agent" \
  --max-subs 50000 \
  --min-views 10000 \
  --min-outlier 2.5
```

## Outputs
- `output/dashboard.html` — Interactive dark-mode visual dashboard (open directly in your browser)
- `output/outliers_report.md` — Clean Markdown summary table
- `output/outliers.json` — Raw structured data for downstream scripts
- `../../channel-os/02-outlier-swipe-file.md` — Updated automatically when `--sync-channel-os` is passed
