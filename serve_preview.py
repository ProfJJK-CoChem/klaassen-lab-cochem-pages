#!/usr/bin/env python3
"""Local HTTP preview server & automated live HTTP self-test for Klaassen Lab CoChem Pages.

Usage:
    py -3 serve_preview.py --port 8080
    py -3 serve_preview.py --self-test
"""
from __future__ import annotations

import argparse
import functools
import http.server
import re
import socketserver
import threading
import urllib.parse
import urllib.request
from pathlib import Path
from typing import List, Set

ROOT = Path(__file__).resolve().parent
SITE_DIR = ROOT / "site"
EMBEDS_DIR = ROOT / "embeds"

IMG_SRC_RE = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', re.IGNORECASE)
RASTER_DATA_URI_RE = re.compile(r"data:image/(?:png|jpe?g|webp|gif);base64,[A-Za-z0-9+/=]+", re.IGNORECASE)
FORBIDDEN_RE = [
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


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:  # noqa: D401
        pass


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def fetch_url(url: str) -> tuple[int, bytes, str]:
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = resp.read()
        ctype = resp.headers.get("Content-Type", "")
        return resp.status, data, ctype


def _relative_embed_asset_exists(embed_path: Path, src: str) -> bool:
    candidates = [
        (embed_path.parent / src).resolve(),
        (SITE_DIR / src.lstrip("/")).resolve(),
        (ROOT / src.lstrip("/")).resolve(),
    ]
    return any(c.exists() and c.is_file() for c in candidates)


def run_self_test() -> int:
    if not SITE_DIR.exists():
        print("FAIL: site/ directory does not exist. Run `py -3 build_site.py` first.")
        return 1

    handler = functools.partial(QuietHandler, directory=str(SITE_DIR))
    with ReusableTCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{port}"

        pages = [
            ("/", "Barely Bound Lab"),
            ("/cochem/", "CoChem Ecosystem"),
            ("/agentic-mlff/", "MLFF Jiggle-Quench"),
            ("/assets/styles.css", "--cu-maroon"),
            ("/assets/app.js", "initEnvironmentTabs"),
        ]

        checked_images: Set[str] = set()
        errors: List[str] = []

        try:
            for route, marker in pages:
                url = base + route
                status, raw, _ = fetch_url(url)
                text = raw.decode("utf-8", errors="replace")
                if status != 200:
                    errors.append(f"{route}: HTTP {status}")
                    continue
                if marker not in text:
                    errors.append(f"{route}: missing marker {marker!r}")
                for pat in FORBIDDEN_RE:
                    if pat.search(text):
                        errors.append(f"{route}: forbidden leak matched {pat.pattern}")

                print(f"  PASS GET {route} -> 200 ({len(raw):,} bytes)")

                if route.endswith("/"):
                    for src in IMG_SRC_RE.findall(text):
                        if not src or src.startswith("data:") or src.startswith("http"):
                            continue
                        resolved = urllib.parse.urljoin(url, src)
                        if resolved in checked_images:
                            continue
                        checked_images.add(resolved)
                        istatus, iraw, _ = fetch_url(resolved)
                        rel_path = urllib.parse.urlparse(resolved).path
                        if istatus != 200 or len(iraw) == 0:
                            errors.append(f"Broken image {rel_path}: HTTP {istatus} ({len(iraw)} bytes)")
                        else:
                            if rel_path.lower().endswith(".svg"):
                                svg_txt = iraw.decode("utf-8", errors="replace")
                                for pat in FORBIDDEN_RE:
                                    if pat.search(svg_txt):
                                        errors.append(f"SVG {rel_path}: forbidden leak matched {pat.pattern}")
                            print(f"  PASS IMG {rel_path} -> 200 ({len(iraw):,} bytes)")

            # Also verify single-file Google Sites embeds (inline data:, hosted http(s):, or valid relative asset base)
            for embed_name in ("cochem_google_sites_embed.html", "agentic_mlff_google_sites_embed.html"):
                ep = EMBEDS_DIR / embed_name
                if not ep.exists():
                    errors.append(f"Missing embed: embeds/{embed_name}")
                    continue
                etext = ep.read_text(encoding="utf-8")
                etext_clean = RASTER_DATA_URI_RE.sub("", etext)
                for pat in FORBIDDEN_RE:
                    if pat.search(etext_clean):
                        errors.append(f"embeds/{embed_name}: forbidden leak matched {pat.pattern}")
                for src in IMG_SRC_RE.findall(etext):
                    if not src or src.startswith(("data:", "http://", "https://")):
                        continue
                    if not _relative_embed_asset_exists(ep, src):
                        errors.append(f"embeds/{embed_name}: broken relative img src {src!r}")
                print(f"  PASS EMBED embeds/{embed_name} ({ep.stat().st_size:,} bytes, verified)")
        finally:
            httpd.shutdown()

    if errors:
        print("\nSELF-TEST FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"\nSELF-TEST PASSED: {len(pages)} core routes, {len(checked_images)} unique images, 2 single-file Google Sites embeds verified.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve or self-test Klaassen Lab CoChem static site.")
    parser.add_argument("--port", type=int, default=8080, help="HTTP port for interactive preview.")
    parser.add_argument("--self-test", action="store_true", help="Run automated HTTP 200 & image/leak checks and exit.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE_DIR))
    with ReusableTCPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"Serving {SITE_DIR} at http://127.0.0.1:{args.port}/ (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
