#!/usr/bin/env python3
"""
YouTube Outlier Finder (Zero-API, Zero-Dependency)
--------------------------------------------------
Finds breakout "outlier" videos on small/growing YouTube channels by comparing
each video's view count against the channel's true median baseline views.

Outputs:
  - output/outliers.json
  - output/outliers_report.md
  - output/dashboard.html
  - (optional) ../../channel-os/02-outlier-swipe-file.md
"""

from __future__ import annotations

import argparse
import concurrent.futures
import dataclasses
import datetime as dt
import html
import json
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


@dataclasses.dataclass
class OutlierVideo:
    video_id: str
    title: str
    url: str
    thumbnail: str
    views: int
    published_text: str
    duration_text: str
    query: str
    channel_name: str
    channel_url: str
    channel_subs: int | None
    channel_median_views: int
    channel_sample_size: int
    outlier_score: float
    views_to_subs: float | None


def fetch_html(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
            "Cookie": "CONSENT=YES+cb; SOCS=CAI",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def extract_yt_initial_data(page_html: str) -> dict[str, Any] | None:
    decoder = json.JSONDecoder()
    markers = (
        "var ytInitialData = ",
        "var ytInitialData=",
        'window["ytInitialData"] = ',
        'window["ytInitialData"]=',
    )
    for marker in markers:
        idx = page_html.find(marker)
        if idx == -1:
            continue
        start = page_html.find("{", idx + len(marker) - 1)
        if start == -1:
            continue
        try:
            obj, _ = decoder.raw_decode(page_html, start)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return None


def parse_compact_number(text: str | None) -> int | None:
    if not text:
        return None
    cleaned = text.strip().upper().replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*([KMB])?", cleaned)
    if not m:
        return None
    val = float(m.group(1))
    suffix = m.group(2)
    mult = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suffix or "", 1)
    return int(round(val * mult))


def parse_duration_seconds(duration_text: str) -> int | None:
    if not duration_text:
        return None
    parts = [p for p in duration_text.strip().split(":") if p.isdigit()]
    if not parts:
        return None
    nums = [int(p) for p in parts]
    if len(nums) == 2:
        return nums[0] * 60 + nums[1]
    if len(nums) == 3:
        return nums[0] * 3600 + nums[1] * 60 + nums[2]
    return None


def walk_dict(obj: Any, target_key: str) -> list[Any]:
    found: list[Any] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == target_key:
                found.append(v)
            else:
                found.extend(walk_dict(v, target_key))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(walk_dict(item, target_key))
    return found


def get_text(node: Any) -> str:
    if not node:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, dict):
        if "simpleText" in node:
            return str(node["simpleText"])
        if "runs" in node and isinstance(node["runs"], list):
            return "".join(str(r.get("text", "")) for r in node["runs"])
    return ""


def search_youtube(query: str, max_results: int = 18) -> list[dict[str, Any]]:
    # sp=EgIQAQ%3D%3D filters to Videos only (excludes channels/playlists)
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={encoded}&sp=EgIQAQ%253D%253D"
    page_html = fetch_html(url)
    data = extract_yt_initial_data(page_html)
    if not data:
        return []

    renderers = walk_dict(data, "videoRenderer")
    results: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for vr in renderers:
        if not isinstance(vr, dict):
            continue
        vid = vr.get("videoId")
        if not vid or vid in seen_ids:
            continue

        title = get_text(vr.get("title"))
        view_text = get_text(vr.get("viewCountText"))
        views = parse_compact_number(view_text)
        duration_text = get_text(vr.get("lengthText"))
        duration_sec = parse_duration_seconds(duration_text)
        published_text = get_text(vr.get("publishedTimeText"))

        # Skip livestreams (no duration) and Shorts (<= 65s)
        if not views or not duration_sec or duration_sec <= 65:
            continue

        owner_runs = (
            vr.get("ownerText", {}).get("runs")
            or vr.get("longBylineText", {}).get("runs")
            or []
        )
        if not owner_runs:
            continue
        channel_name = str(owner_runs[0].get("text", "Unknown"))
        browse_endpoint = (
            owner_runs[0]
            .get("navigationEndpoint", {})
            .get("browseEndpoint", {})
        )
        canonical_base = browse_endpoint.get("canonicalBaseUrl")
        browse_id = browse_endpoint.get("browseId")

        if canonical_base:
            channel_url = f"https://www.youtube.com{canonical_base}"
        elif browse_id:
            channel_url = f"https://www.youtube.com/channel/{browse_id}"
        else:
            continue

        thumbs = vr.get("thumbnail", {}).get("thumbnails", [])
        thumbnail = (
            thumbs[-1]["url"]
            if thumbs and isinstance(thumbs[-1], dict) and "url" in thumbs[-1]
            else f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
        )

        seen_ids.add(vid)
        results.append(
            {
                "video_id": vid,
                "title": title,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "thumbnail": thumbnail,
                "views": views,
                "published_text": published_text or "Recent",
                "duration_text": duration_text,
                "query": query,
                "channel_name": channel_name,
                "channel_url": channel_url.rstrip("/"),
            }
        )
        if len(results) >= max_results:
            break

    return results


def fetch_channel_baseline(channel_url: str) -> dict[str, Any] | None:
    videos_url = f"{channel_url}/videos"
    try:
        page_html = fetch_html(videos_url)
    except Exception:
        return None

    data = extract_yt_initial_data(page_html)
    if not data:
        return None

    # 1. Extract subscriber count from header metadataRows or legacy subscriberCountText
    subs: int | None = None
    header_node = data.get("header", data)
    for rows in walk_dict(header_node, "metadataRows"):
        if not isinstance(rows, list):
            continue
        for row in rows:
            for part in row.get("metadataParts", []):
                txt = part.get("text", {}).get("content", "")
                if "subscriber" in txt.lower():
                    subs = parse_compact_number(txt)
                    break
            if subs is not None:
                break
        if subs is not None:
            break

    if subs is None:
        for sub_node in walk_dict(header_node, "subscriberCountText"):
            txt = get_text(sub_node)
            if "subscriber" in txt.lower():
                subs = parse_compact_number(txt)
                if subs is not None:
                    break

    if subs is None:
        m_sub = re.search(
            r'"(?:content|simpleText)"\s*:\s*"([\d.,]+\s*[KMB]?\s*subscribers?)"',
            page_html,
            flags=re.IGNORECASE,
        )
        if m_sub:
            subs = parse_compact_number(m_sub.group(1))

    # 2. Extract recent long-form video view counts (modern lockupViewModel + legacy renderers)
    recent_views: list[int] = []

    for lvm in walk_dict(data, "lockupViewModel"):
        if not isinstance(lvm, dict):
            continue
        found_view: int | None = None
        for rows in walk_dict(lvm, "metadataRows"):
            if not isinstance(rows, list):
                continue
            for row in rows:
                for part in row.get("metadataParts", []):
                    a11y = str(part.get("accessibilityLabel", "")).lower()
                    content = str(part.get("text", {}).get("content", ""))
                    if "view" in a11y or "view" in content.lower():
                        found_view = parse_compact_number(content)
                        break
                if found_view is not None:
                    break
            if found_view is not None:
                break
        if found_view is not None and found_view > 0:
            recent_views.append(found_view)
        if len(recent_views) >= 24:
            break

    if not recent_views:
        for key in ("videoRenderer", "gridVideoRenderer"):
            for vr in walk_dict(data, key):
                if not isinstance(vr, dict):
                    continue
                v_txt = get_text(vr.get("viewCountText"))
                v_num = parse_compact_number(v_txt)
                if v_num is not None and v_num > 0:
                    recent_views.append(v_num)
                if len(recent_views) >= 24:
                    break
            if recent_views:
                break

    if len(recent_views) < 3:
        return None

    median_views = int(round(statistics.median(recent_views)))
    return {
        "subs": subs,
        "median_views": max(median_views, 1),
        "sample_size": len(recent_views),
    }


def fmt_num(n: int | None) -> str:
    if n is None:
        return "N/A"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def generate_markdown_report(
    outliers: list[OutlierVideo],
    queries: list[str],
    max_subs: int,
    min_views: int,
    min_outlier: float,
) -> str:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# Live YouTube Outlier Swipe File",
        "",
        f"> **Generated:** {now}  ",
        f"> **Filters:** Max Subscribers `<= {fmt_num(max_subs)}` | Min Views `>= {fmt_num(min_views)}` | Min Outlier Score `>= {min_outlier:.1f}x`  ",
        f"> **Queries Scanned:** {', '.join(f'`{q}`' for q in queries)}",
        "",
        "## Top Breakout Outlier Videos",
        "",
        "| Rank | Outlier Score | Views | Channel Median | Subs | Views/Subs | Video Title & Link | Channel | Query |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
    ]
    for i, ov in enumerate(outliers, start=1):
        safe_title = ov.title.replace("|", "\\|")
        safe_ch = ov.channel_name.replace("|", "\\|")
        vts = f"{ov.views_to_subs:.1f}x" if ov.views_to_subs is not None else "N/A"
        lines.append(
            f"| {i} | **{ov.outlier_score:.1f}x** | {fmt_num(ov.views)} | "
            f"{fmt_num(ov.channel_median_views)} | {fmt_num(ov.channel_subs)} | {vts} | "
            f"[{safe_title}]({ov.url}) ({ov.duration_text}) | "
            f"[{safe_ch}]({ov.channel_url}) | `{ov.query}` |"
        )

    if not outliers:
        lines.append("| - | - | - | - | - | - | No outliers matched the current thresholds. Try lowering `--min-outlier` or raising `--max-subs`. | - | - |")

    lines.extend(
        [
            "",
            "## How to Use This Swipe File Before Scripting",
            "1. Pick the top 3–5 titles with the highest **Outlier Score** and **Views/Subs** ratio.",
            "2. Ask: *What concrete curiosity gap, time/money constraint, or tool proof made strangers click?*",
            "3. Inspect the thumbnail visual contrast—limit text to 2–4 words and never repeat the title verbatim.",
            "4. Adapt the **proven structural premise** to your own real engineering build.",
            "",
        ]
    )
    return "\n".join(lines)


def generate_html_dashboard(
    outliers: list[OutlierVideo],
    queries: list[str],
    max_subs: int,
    min_views: int,
    min_outlier: float,
) -> str:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    data_json = json.dumps([dataclasses.asdict(o) for o in outliers])
    queries_html = "".join(
        f'<span class="pill">{html.escape(q)}</span>' for q in queries
    )
    top_score = f"{outliers[0].outlier_score:.1f}x" if outliers else "0.0x"
    median_out = (
        f"{statistics.median([o.outlier_score for o in outliers]):.1f}x"
        if outliers
        else "0.0x"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>YouTube Outlier Finder — Channel OS Dashboard</title>
  <style>
    :root {{
      --bg: #070b14;
      --surface: #0f1626;
      --surface-2: #161f35;
      --border: #23304f;
      --text: #eef2ff;
      --muted: #94a3b8;
      --accent: #22d3ee;
      --green: #34d399;
      --amber: #fbbf24;
      --red: #f87171;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at top right, #111c36 0%, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
      padding: 32px 24px 64px;
    }}
    .container {{ max-width: 1280px; margin: 0 auto; }}
    header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-end;
      gap: 16px;
      margin-bottom: 24px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 20px;
    }}
    h1 {{
      margin: 0 0 6px;
      font-size: 28px;
      letter-spacing: -0.02em;
    }}
    .subtitle {{ color: var(--muted); font-size: 14px; margin: 0; }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-bottom: 22px;
    }}
    .stat-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
    }}
    .stat-label {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}
    .stat-value {{ font-size: 26px; font-weight: 700; margin-top: 6px; color: var(--accent); }}
    .stat-value.green {{ color: var(--green); }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      margin-bottom: 18px;
    }}
    input, select {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 14px;
      font-size: 14px;
      outline: none;
    }}
    input {{ flex: 1; min-width: 240px; }}
    input:focus, select:focus {{ border-color: var(--accent); }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 24px; }}
    .pill {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: var(--muted);
      font-size: 12px;
      padding: 4px 10px;
      border-radius: 999px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
      gap: 20px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .card:hover {{ transform: translateY(-3px); border-color: var(--accent); }}
    .thumb-wrap {{ position: relative; aspect-ratio: 16 / 9; background: #000; overflow: hidden; }}
    .thumb-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .badge {{
      position: absolute;
      top: 10px;
      left: 10px;
      background: rgba(7, 11, 20, 0.9);
      border: 1px solid var(--green);
      color: var(--green);
      font-weight: 800;
      font-size: 14px;
      padding: 5px 10px;
      border-radius: 8px;
      backdrop-filter: blur(6px);
    }}
    .badge.hot {{ border-color: var(--amber); color: var(--amber); }}
    .duration {{
      position: absolute;
      bottom: 8px;
      right: 8px;
      background: rgba(0, 0, 0, 0.85);
      color: #fff;
      font-size: 12px;
      padding: 3px 7px;
      border-radius: 6px;
      font-weight: 600;
    }}
    .card-body {{ padding: 16px; display: flex; flex-direction: column; gap: 10px; flex: 1; }}
    .title {{
      color: var(--text);
      text-decoration: none;
      font-weight: 700;
      font-size: 15px;
      line-height: 1.35;
    }}
    .title:hover {{ color: var(--accent); }}
    .channel {{ font-size: 13px; color: var(--muted); }}
    .channel a {{ color: var(--muted); text-decoration: none; }}
    .channel a:hover {{ color: var(--text); text-decoration: underline; }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-top: auto;
      padding-top: 10px;
      border-top: 1px solid var(--border);
    }}
    .metric {{ background: var(--surface-2); border-radius: 8px; padding: 8px; text-align: center; }}
    .metric .k {{ font-size: 10px; color: var(--muted); text-transform: uppercase; }}
    .metric .v {{ font-size: 14px; font-weight: 700; margin-top: 3px; }}
    .query-tag {{ font-size: 11px; color: var(--accent); opacity: 0.9; }}
    .empty {{ text-align: center; padding: 60px 20px; color: var(--muted); }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>YouTube Outlier Finder <span style="color:var(--accent)">// Channel OS</span></h1>
        <p class="subtitle">Generated {html.escape(now)} &middot; Max Subs &le; {fmt_num(max_subs)} &middot; Min Views &ge; {fmt_num(min_views)} &middot; Min Score &ge; {min_outlier:.1f}x</p>
      </div>
      <div class="subtitle">0 &rarr; 10,000 Subs in 90 Days &middot; Ep. 1 Open-Source Tool</div>
    </header>

    <div class="stats">
      <div class="stat-card">
        <div class="stat-label">Outliers Found</div>
        <div class="stat-value" id="stat-count">{len(outliers)}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Top Outlier Multiplier</div>
        <div class="stat-value green">{top_score}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Median Outlier Score</div>
        <div class="stat-value">{median_out}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Queries Scanned</div>
        <div class="stat-value">{len(queries)}</div>
      </div>
    </div>

    <div class="pills">{queries_html}</div>

    <div class="controls">
      <input id="search" type="text" placeholder="Filter by title, channel, or query..." />
      <select id="sort">
        <option value="outlier_score">Sort by Outlier Score (Views / Median)</option>
        <option value="views_to_subs">Sort by Views / Subs Ratio</option>
        <option value="views">Sort by Total Views</option>
        <option value="channel_subs">Sort by Smallest Channel First</option>
      </select>
    </div>

    <div class="grid" id="grid"></div>
  </div>

  <script>
    const DATA = {data_json};
    const grid = document.getElementById("grid");
    const searchEl = document.getElementById("search");
    const sortEl = document.getElementById("sort");
    const statCount = document.getElementById("stat-count");

    function fmt(n) {{
      if (n === null || n === undefined) return "N/A";
      if (n >= 1e6) return (n / 1e6).toFixed(1) + "M";
      if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
      return String(n);
    }}

    function esc(s) {{
      return String(s).replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
    }}

    function render() {{
      const q = searchEl.value.trim().toLowerCase();
      const sortKey = sortEl.value;
      let items = DATA.filter(d =>
        !q ||
        d.title.toLowerCase().includes(q) ||
        d.channel_name.toLowerCase().includes(q) ||
        d.query.toLowerCase().includes(q)
      );

      items.sort((a, b) => {{
        if (sortKey === "channel_subs") {{
          return (a.channel_subs ?? 1e12) - (b.channel_subs ?? 1e12);
        }}
        return (b[sortKey] ?? -1) - (a[sortKey] ?? -1);
      }});

      statCount.textContent = items.length;
      if (!items.length) {{
        grid.innerHTML = '<div class="empty">No matching outlier videos found.</div>';
        return;
      }}

      grid.innerHTML = items.map(d => {{
        const hot = d.outlier_score >= 8 ? "hot" : "";
        const vts = d.views_to_subs !== null ? d.views_to_subs.toFixed(1) + "x" : "N/A";
        return `
          <article class="card">
            <a class="thumb-wrap" href="${{esc(d.url)}}" target="_blank" rel="noopener">
              <img src="${{esc(d.thumbnail)}}" alt="${{esc(d.title)}}" loading="lazy" />
              <span class="badge ${{hot}}">${{d.outlier_score.toFixed(1)}}x OUTLIER</span>
              <span class="duration">${{esc(d.duration_text)}}</span>
            </a>
            <div class="card-body">
              <div class="query-tag"># ${{esc(d.query)}} &middot; ${{esc(d.published_text)}}</div>
              <a class="title" href="${{esc(d.url)}}" target="_blank" rel="noopener">${{esc(d.title)}}</a>
              <div class="channel">
                <a href="${{esc(d.channel_url)}}" target="_blank" rel="noopener">${{esc(d.channel_name)}}</a>
                &middot; ${{fmt(d.channel_subs)}} subs
              </div>
              <div class="metrics">
                <div class="metric"><div class="k">Views</div><div class="v">${{fmt(d.views)}}</div></div>
                <div class="metric"><div class="k">Ch. Median</div><div class="v">${{fmt(d.channel_median_views)}}</div></div>
                <div class="metric"><div class="k">Views/Subs</div><div class="v">${{vts}}</div></div>
              </div>
            </div>
          </article>
        `;
      }}).join("");
    }}

    searchEl.addEventListener("input", render);
    sortEl.addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    default_queries_file = script_dir / "seed_queries.json"
    default_out_dir = script_dir / "output"

    parser = argparse.ArgumentParser(
        description="Zero-API YouTube Outlier Finder for small/growing channels."
    )
    parser.add_argument(
        "--queries",
        type=str,
        default="",
        help="Comma-separated YouTube search queries (overrides --queries-file).",
    )
    parser.add_argument(
        "--queries-file",
        type=Path,
        default=default_queries_file,
        help="Path to JSON file containing a 'queries' list.",
    )
    parser.add_argument(
        "--per-query",
        type=int,
        default=10,
        help="Max candidate videos to inspect per search query (default: 10).",
    )
    parser.add_argument(
        "--max-subs",
        type=int,
        default=100_000,
        help="Exclude mega-channels above this subscriber count (default: 100000).",
    )
    parser.add_argument(
        "--min-views",
        type=int,
        default=5_000,
        help="Minimum views required for a video candidate (default: 5000).",
    )
    parser.add_argument(
        "--min-outlier",
        type=float,
        default=2.0,
        help="Minimum outlier multiplier (video views / channel median) (default: 2.0).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=default_out_dir,
        help="Output directory for JSON, Markdown, and HTML dashboard.",
    )
    parser.add_argument(
        "--sync-channel-os",
        action="store_true",
        help="Also write the Markdown report to ../../channel-os/02-outlier-swipe-file.md.",
    )
    args = parser.parse_args()

    if args.queries.strip():
        queries = [q.strip() for q in args.queries.split(",") if q.strip()]
    elif args.queries_file.exists():
        raw = json.loads(args.queries_file.read_text(encoding="utf-8"))
        queries = [str(q).strip() for q in raw.get("queries", []) if str(q).strip()]
    else:
        print("Error: provide --queries or a valid --queries-file.", file=sys.stderr)
        return 1

    print(
        f"[Outlier Finder] Scanning {len(queries)} queries "
        f"(max_subs<={fmt_num(args.max_subs)}, min_views>={fmt_num(args.min_views)}, "
        f"min_outlier>={args.min_outlier:.1f}x)",
        flush=True,
    )

    candidates: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        future_map = {
            pool.submit(search_youtube, q, args.per_query): q for q in queries
        }
        for fut in concurrent.futures.as_completed(future_map):
            q = future_map[fut]
            try:
                found = fut.result()
            except Exception as exc:
                print(f"  [warn] search failed for {q!r}: {exc}", flush=True)
                continue
            kept = 0
            for item in found:
                if item["views"] >= args.min_views and item["video_id"] not in candidates:
                    candidates[item["video_id"]] = item
                    kept += 1
            print(
                f"  -> {q!r}: {len(found)} long-form videos, kept {kept} >= {fmt_num(args.min_views)} views",
                flush=True,
            )

    unique_channels = sorted({item["channel_url"] for item in candidates.values()})
    print(
        f"[Outlier Finder] Fetching baselines for {len(unique_channels)} unique channels...",
        flush=True,
    )
    channel_cache: dict[str, dict[str, Any] | None] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        ch_futures = {
            pool.submit(fetch_channel_baseline, ch_url): ch_url
            for ch_url in unique_channels
        }
        for fut in concurrent.futures.as_completed(ch_futures):
            ch_url = ch_futures[fut]
            try:
                channel_cache[ch_url] = fut.result()
            except Exception:
                channel_cache[ch_url] = None

    outliers: list[OutlierVideo] = []
    for item in candidates.values():
        ch_url = item["channel_url"]
        baseline = channel_cache.get(ch_url)
        if not baseline:
            continue

        subs = baseline["subs"]
        if subs is not None and subs > args.max_subs:
            continue

        median_views = baseline["median_views"]
        score = round(item["views"] / median_views, 2)
        if score < args.min_outlier:
            continue

        vts = round(item["views"] / subs, 2) if subs and subs > 0 else None
        outliers.append(
            OutlierVideo(
                video_id=item["video_id"],
                title=item["title"],
                url=item["url"],
                thumbnail=item["thumbnail"],
                views=item["views"],
                published_text=item["published_text"],
                duration_text=item["duration_text"],
                query=item["query"],
                channel_name=item["channel_name"],
                channel_url=ch_url,
                channel_subs=subs,
                channel_median_views=median_views,
                channel_sample_size=baseline["sample_size"],
                outlier_score=score,
                views_to_subs=vts,
            )
        )

    outliers.sort(key=lambda o: (o.outlier_score, o.views), reverse=True)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.out_dir / "outliers.json"
    md_path = args.out_dir / "outliers_report.md"
    html_path = args.out_dir / "dashboard.html"

    json_path.write_text(
        json.dumps([dataclasses.asdict(o) for o in outliers], indent=2),
        encoding="utf-8",
    )
    md_content = generate_markdown_report(
        outliers, queries, args.max_subs, args.min_views, args.min_outlier
    )
    md_path.write_text(md_content, encoding="utf-8")

    html_content = generate_html_dashboard(
        outliers, queries, args.max_subs, args.min_views, args.min_outlier
    )
    html_path.write_text(html_content, encoding="utf-8")

    if args.sync_channel_os:
        swipe_path = script_dir.parent.parent / "channel-os" / "02-outlier-swipe-file.md"
        swipe_path.parent.mkdir(parents=True, exist_ok=True)
        swipe_path.write_text(md_content, encoding="utf-8")

    print(f"\n[Done] Found {len(outliers)} small-channel outliers!")
    for rank, ov in enumerate(outliers[:10], start=1):
        print(
            f"  {rank:2d}. [{ov.outlier_score:5.1f}x] {fmt_num(ov.views):>6s} views "
            f"(med {fmt_num(ov.channel_median_views):>6s} | subs {fmt_num(ov.channel_subs):>6s}) "
            f"- {ov.title[:68]}"
        )
    print(f"\nDashboard : {html_path}")
    print(f"Markdown  : {md_path}")
    print(f"JSON      : {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
