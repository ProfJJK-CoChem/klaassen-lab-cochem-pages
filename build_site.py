#!/usr/bin/env python3
"""Deterministic builder for Klaassen Lab CoChem GitHub Pages (`site/`) & Google Sites (`embeds/`).

Usage:
    py -3 build_site.py
    py -3 build_site.py --embed-asset-base https://profjjk-cochem.github.io/klaassen-lab-cochem-pages/assets
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import re
import shutil
import sys
from pathlib import Path
from typing import Dict

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
SRC_DIR = ROOT / "src"
ASSETS_DIR = ROOT / "assets"
SITE_DIR = ROOT / "site"
EMBEDS_DIR = ROOT / "embeds"

sys.path.insert(0, str(SRC_DIR))
import templates  # noqa: E402

RASTER_DATA_URI_RE = re.compile(r"data:image/(?:png|jpe?g|webp|gif);base64,[A-Za-z0-9+/=]+", re.IGNORECASE)

FORBIDDEN_PATTERNS = [
    re.compile("D:" + r"\\__CoChem", re.IGNORECASE),
    re.compile("C:" + r"\\Users\\ansac", re.IGNORECASE),
    re.compile("G:" + r"\\My Drive", re.IGNORECASE),
    re.compile(r"classroom\.github\.com/a/", re.IGNORECASE),
    re.compile(r"ferpa", re.IGNORECASE),
    re.compile(r"Academic Operations", re.IGNORECASE),
    re.compile(r"Zero-Mock", re.IGNORECASE),
    re.compile(r"OWN-118", re.IGNORECASE),
    re.compile(r"\bV-A6\b", re.IGNORECASE),
    re.compile(r"lineage-orthogonal", re.IGNORECASE),
    re.compile(r"Pivot Council", re.IGNORECASE),
    re.compile(r"Paper Grading Relay", re.IGNORECASE),
    re.compile(r"colloquium-judging", re.IGNORECASE),
    re.compile(r"agentic-council-starter", re.IGNORECASE),
    re.compile(r"qr-portal-template", re.IGNORECASE),
    re.compile(r"cuaes\w*1\.", re.IGNORECASE),
    re.compile(r"cred_pepper", re.IGNORECASE),
    re.compile(r"pending_pivot", re.IGNORECASE),
    re.compile(r"own-1204", re.IGNORECASE),
]


def load_json(name: str) -> Dict:
    path = DATA_DIR / name
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def scan_for_leaks(text: str, label: str) -> None:
    cleaned = RASTER_DATA_URI_RE.sub("", text)
    for pat in FORBIDDEN_PATTERNS:
        m = pat.search(cleaned)
        if m:
            raise RuntimeError(f"Forbidden leak detected in {label}: matched {m.group(0)!r}")


def resolve_screenshot_rel(slot_id: str, media_data: Dict, assets_dir: Path = ASSETS_DIR) -> str:
    """Resolve a screenshot slot (SS-01..SS-06) to live PNG if present, else fallback SVG diagram."""
    shots = media_data.get("screenshots", {})
    if slot_id not in shots:
        raise KeyError(f"Unknown screenshot slot_id: {slot_id!r}")
    entry = shots[slot_id]
    live_png = assets_dir / "screenshots" / entry["file"]
    if live_png.exists() and live_png.is_file():
        return f"screenshots/{entry['file']}"
    return entry["fallback_diagram"]


def make_data_uri(rel_asset: str) -> str:
    asset_path = ASSETS_DIR / rel_asset
    if not asset_path.exists():
        raise FileNotFoundError(f"Missing asset for embed inlining: {asset_path}")
    mime, _ = mimetypes.guess_type(str(asset_path))
    if not mime:
        mime = "image/svg+xml" if asset_path.suffix.lower() == ".svg" else "application/octet-stream"
    b64 = base64.b64encode(asset_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def copy_assets_to_site(css_text: str, js_text: str) -> None:
    site_assets = SITE_DIR / "assets"
    if site_assets.exists():
        shutil.rmtree(site_assets)
    shutil.copytree(ASSETS_DIR, site_assets)
    (site_assets / "styles.css").write_text(css_text, encoding="utf-8")
    (site_assets / "app.js").write_text(js_text, encoding="utf-8")


def write_checked(path: Path, content: str) -> int:
    scan_for_leaks(content, str(path.relative_to(ROOT)))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path.stat().st_size


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Klaassen Lab CoChem static site and Google Sites embeds.")
    parser.add_argument(
        "--embed-asset-base",
        default="",
        help="Optional base URL/path for Google Sites embed assets instead of base64 inlining.",
    )
    args = parser.parse_args()

    repos_data = load_json("repos.json")
    env_data = load_json("environments.json")
    courses_data = load_json("courses.json")
    mlff_data = load_json("mlff_agentic.json")
    media_data = load_json("media_manifest.json")

    for fname in ("repos.json", "environments.json", "courses.json", "mlff_agentic.json", "media_manifest.json"):
        scan_for_leaks((DATA_DIR / fname).read_text(encoding="utf-8"), f"data/{fname}")
    for svg_path in sorted((ASSETS_DIR / "diagrams").glob("*.svg")):
        scan_for_leaks(svg_path.read_text(encoding="utf-8"), f"assets/diagrams/{svg_path.name}")

    css_text = (SRC_DIR / "styles.css").read_text(encoding="utf-8")
    js_text = (SRC_DIR / "app.js").read_text(encoding="utf-8")

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    EMBEDS_DIR.mkdir(parents=True, exist_ok=True)
    copy_assets_to_site(css_text, js_text)

    # 1. Build GitHub Pages multi-file site/
    site_sub_asset = lambda rel: f"../assets/{rel}"
    site_sub_ss = lambda sid: site_sub_asset(resolve_screenshot_rel(sid, media_data, ASSETS_DIR))

    hub_html = templates.render_hub_page(
        repos_data=repos_data,
        asset_url=lambda rel: f"assets/{rel}",
        css_tag='<link rel="stylesheet" href="assets/styles.css">',
        js_tag='<script src="assets/app.js" defer></script>',
    )
    p1_html = templates.render_page1_cochem(
        repos_data=repos_data,
        env_data=env_data,
        courses_data=courses_data,
        media_data=media_data,
        asset_url=site_sub_asset,
        screenshot_url=site_sub_ss,
        css_tag='<link rel="stylesheet" href="../assets/styles.css">',
        js_tag='<script src="../assets/app.js" defer></script>',
        embed_mode=False,
    )
    p2_html = templates.render_page2_mlff_agentic(
        mlff_data=mlff_data,
        repos_data=repos_data,
        media_data=media_data,
        asset_url=site_sub_asset,
        screenshot_url=site_sub_ss,
        css_tag='<link rel="stylesheet" href="../assets/styles.css">',
        js_tag='<script src="../assets/app.js" defer></script>',
        embed_mode=False,
    )

    # 2. Build self-contained Google Sites single-file embeds/
    inline_css = f"<style>\n{css_text}\n</style>"
    inline_js = f"<script>\n{js_text}\n</script>"
    base = args.embed_asset_base.rstrip("/")
    if base:
        embed_asset_url = lambda rel: f"{base}/{rel}"
    else:
        cache: Dict[str, str] = {}

        def embed_asset_url(rel: str) -> str:
            if rel not in cache:
                cache[rel] = make_data_uri(rel)
            return cache[rel]

    embed_ss_url = lambda sid: embed_asset_url(resolve_screenshot_rel(sid, media_data, ASSETS_DIR))

    embed_p1 = templates.render_page1_cochem(
        repos_data=repos_data,
        env_data=env_data,
        courses_data=courses_data,
        media_data=media_data,
        asset_url=embed_asset_url,
        screenshot_url=embed_ss_url,
        css_tag=inline_css,
        js_tag=inline_js,
        embed_mode=True,
    )
    embed_p2 = templates.render_page2_mlff_agentic(
        mlff_data=mlff_data,
        repos_data=repos_data,
        media_data=media_data,
        asset_url=embed_asset_url,
        screenshot_url=embed_ss_url,
        css_tag=inline_css,
        js_tag=inline_js,
        embed_mode=True,
    )

    outputs = [
        (SITE_DIR / "index.html", hub_html),
        (SITE_DIR / "cochem" / "index.html", p1_html),
        (SITE_DIR / "agentic-mlff" / "index.html", p2_html),
        (EMBEDS_DIR / "cochem_google_sites_embed.html", embed_p1),
        (EMBEDS_DIR / "agentic_mlff_google_sites_embed.html", embed_p2),
    ]

    print("Build succeeded. Generated outputs:")
    for out_path, content in outputs:
        sz = write_checked(out_path, content)
        print(f"  {out_path.relative_to(ROOT)} ({sz:,} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
