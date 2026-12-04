"""Integrity, security, accessibility, media, and scientific claim-ledger test suite."""
from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SRC_DIR = ROOT / "src"
SITE_DIR = ROOT / "site"
EMBEDS_DIR = ROOT / "embeds"
DOCS_DIR = ROOT / "docs"
TESTS_DIR = ROOT / "tests"

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SRC_DIR))
import build_site  # noqa: E402
import templates  # noqa: E402


def _workstation_path_patterns() -> list[re.Pattern[str]]:
    return [
        re.compile("D:" + r"\\__CoChem", re.IGNORECASE),
        re.compile("C:" + r"\\Users\\ansac", re.IGNORECASE),
        re.compile("G:" + r"\\My Drive", re.IGNORECASE),
    ]


def test_deterministic_build_and_embed_asset_base_mode():
    """build_site.py exits 0, produces reproducible outputs, and supports lightweight --embed-asset-base."""
    r = subprocess.run(["py", "-3", str(ROOT / "build_site.py")], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, f"build_site.py failed: {r.stderr}\n{r.stdout}"

    for rel in [
        "site/index.html",
        "site/cochem/index.html",
        "site/agentic-mlff/index.html",
        "embeds/cochem_google_sites_embed.html",
        "embeds/agentic_mlff_google_sites_embed.html",
    ]:
        p = ROOT / rel
        assert p.exists() and p.stat().st_size > 2000, f"Expected non-trivial output at {rel}"

    # Verify --embed-asset-base builds compact Google Sites embeds (< 200 KB) without base64 bloat, then restore default
    r_light = subprocess.run(
        [
            "py",
            "-3",
            str(ROOT / "build_site.py"),
            "--embed-asset-base",
            "https://profjjk-cochem.github.io/klaassen-lab-cochem-pages/assets",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert r_light.returncode == 0, r_light.stderr
    light_p1 = (EMBEDS_DIR / "cochem_google_sites_embed.html").stat().st_size
    light_p2 = (EMBEDS_DIR / "agentic_mlff_google_sites_embed.html").stat().st_size
    assert light_p1 < 200_000, f"Expected lightweight Page 1 embed <200KB, got {light_p1}"
    assert light_p2 < 200_000, f"Expected lightweight Page 2 embed <200KB, got {light_p2}"
    assert "https://profjjk-cochem.github.io/klaassen-lab-cochem-pages/assets/figures/02_conf_mace_vs_goat_combined.png" in (
        EMBEDS_DIR / "agentic_mlff_google_sites_embed.html"
    ).read_text(encoding="utf-8")

    # Verify relative --embed-asset-base also passes serve_preview.py --self-test without false failure
    r_rel = subprocess.run(
        ["py", "-3", str(ROOT / "build_site.py"), "--embed-asset-base", "../site/assets"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert r_rel.returncode == 0, r_rel.stderr
    r_rel_test = subprocess.run(["py", "-3", str(ROOT / "serve_preview.py"), "--self-test"], cwd=ROOT, capture_output=True, text=True)
    assert r_rel_test.returncode == 0, f"Relative embed asset base failed self-test:\n{r_rel_test.stdout}\n{r_rel_test.stderr}"

    # Restore default self-contained build
    r_restore = subprocess.run(["py", "-3", str(ROOT / "build_site.py")], cwd=ROOT, capture_output=True, text=True)
    assert r_restore.returncode == 0, r_restore.stderr


def test_live_http_preview_server_self_test():
    """serve_preview.py --self-test binds a real localhost HTTP server and verifies all routes & images return 200."""
    r = subprocess.run(["py", "-3", str(ROOT / "serve_preview.py"), "--self-test"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, f"serve_preview.py --self-test failed:\n{r.stdout}\n{r.stderr}"
    assert "SELF-TEST PASSED" in r.stdout


def test_js_syntax_valid_in_source_and_inline_embeds():
    """Node --check verifies src/app.js and every inline <script> block in embeds/*.html."""
    node = shutil.which("node") or shutil.which("node.exe")
    assert node, "node binary required to syntax-check client JavaScript"

    r = subprocess.run([node, "--check", str(SRC_DIR / "app.js")], capture_output=True, text=True)
    assert r.returncode == 0, f"src/app.js syntax error: {r.stderr}"

    with tempfile.TemporaryDirectory() as td:
        for embed_file in sorted(EMBEDS_DIR.glob("*.html")):
            html = embed_file.read_text(encoding="utf-8")
            scripts = re.findall(r"<script(?:\s+[^>]*)?>([\s\S]*?)</script>", html, re.IGNORECASE)
            assert scripts, f"Expected at least one <script> block in {embed_file.name}"
            for idx, body in enumerate(scripts):
                if not body.strip():
                    continue
                tmp = Path(td) / f"{embed_file.stem}_{idx}.js"
                tmp.write_text(body, encoding="utf-8")
                rc = subprocess.run([node, "--check", str(tmp)], capture_output=True, text=True)
                assert rc.returncode == 0, f"Inline script syntax error in {embed_file.name}[{idx}]: {rc.stderr}"


def test_accessibility_css_aria_youtube_and_screenshot_fallback():
    """Verify [hidden] override protection, high-contrast focus, ARIA tabindex=0, YouTube params, and SS-01..SS-06 fallback."""
    css = (SRC_DIR / "styles.css").read_text(encoding="utf-8")
    assert re.search(r"\[hidden\]\s*\{\s*display:\s*none\s*!important;\s*\}", css), (
        "Missing `[hidden] { display: none !important; }` in src/styles.css"
    )
    assert "outline: 3px solid var(--cu-maroon);" in css, "Light-surface :focus-visible must use high-contrast Cumberland Maroon"
    assert "outline: 3px solid #F3D27A;" in css, "Dark-surface :focus-visible must use high-contrast bright gold #F3D27A"

    # Every ARIA tabpanel in Page 1 must have tabindex="0"
    p1 = (SITE_DIR / "cochem" / "index.html").read_text(encoding="utf-8")
    tabpanels = re.findall(r'<div\b[^>]*role="tabpanel"[^>]*>', p1)
    assert len(tabpanels) == 5, f"Expected 5 ARIA tabpanels, got {len(tabpanels)}"
    for tp in tabpanels:
        assert 'tabindex="0"' in tp, f'ARIA tabpanel missing tabindex="0": {tp}'

    # YouTube embed rendering must use youtube-nocookie.com with ?rel=0&modestbranding=1
    rendered_vid = templates.render_video_slot(
        {
            "shot_id": "VID-SYNTH-01",
            "title": "Synthetic Test Video",
            "duration": "~2 min",
            "video_id": "dQw4w9WgXcQ",
            "status": "Live",
            "description": "Synthetic video ID test",
        }
    )
    assert 'src="https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?rel=0&modestbranding=1"' in rendered_vid

    # Screenshot 1-second drop-in fallback verification
    media = json.loads((DATA_DIR / "media_manifest.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as td:
        fake_assets = Path(td)
        assert build_site.resolve_screenshot_rel("SS-01", media, fake_assets) == "diagrams/codespaces_funnel.svg"
        ss_dir = fake_assets / "screenshots"
        ss_dir.mkdir(parents=True)
        (ss_dir / "SS-01_codespaces_funnel.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        assert build_site.resolve_screenshot_rel("SS-01", media, fake_assets) == "screenshots/SS-01_codespaces_funnel.png"


def test_media_manifest_and_shotlist_doc_parity():
    """All 13 video shot IDs and SS-01..SS-06 screenshot IDs in data/media_manifest.json appear in docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md."""
    media = json.loads((DATA_DIR / "media_manifest.json").read_text(encoding="utf-8"))
    shotlist_md = (DOCS_DIR / "VIDEO_AND_SCREENSHOT_SHOTLIST.md").read_text(encoding="utf-8")

    videos = media.get("videos", {})
    assert len(videos) == 13, f"Expected 13 video slots, got {len(videos)}"
    for vid_key in videos:
        assert vid_key in shotlist_md, f"Video shot ID {vid_key!r} missing from docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md"

    screenshots = media.get("screenshots", {})
    expected_ss = [f"SS-0{i}" for i in range(1, 7)]
    assert sorted(screenshots.keys()) == expected_ss, f"Expected {expected_ss}, got {sorted(screenshots.keys())}"
    for ss_key in expected_ss:
        assert ss_key in shotlist_md, f"Screenshot ID {ss_key!r} missing from docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md"


def test_page1_all_five_environments_student_education_funnel_and_courses():
    """Page 1 contains all 5 environment tabs, 1-click Copy buttons, GitHub Education quota funnel, and AES-256 Student Hub."""
    p1 = (SITE_DIR / "cochem" / "index.html").read_text(encoding="utf-8")
    envs = json.loads((DATA_DIR / "environments.json").read_text(encoding="utf-8"))
    courses = json.loads((DATA_DIR / "courses.json").read_text(encoding="utf-8"))
    repos = json.loads((DATA_DIR / "repos.json").read_text(encoding="utf-8"))

    env_list = envs.get("environments", [])
    assert len(env_list) == 5, f"Expected 5 environments, got {len(env_list)}"
    for env_id in ("codespaces", "wsl", "linux", "hpc", "macos"):
        assert f'id="panel-{env_id}"' in p1, f"Missing environment panel for {env_id}"

    assert "education.github.com/pack" in p1
    assert "@students.cumberland.edu" in p1
    assert "8866" in p1
    assert "CoChem-BASE" in p1
    assert "CoChem-NODE" in p1 and "CoChem-SEED" in p1
    assert "ORCA" in p1 and "CFOUR" in p1
    assert "copy" in p1.lower()
    assert "AKfycbxueV0iKb5PWU3sLlHa7lhBvlJSHMKgREvbdWx1JpUfrICXqXYdDjsJerCr0mm57jNI-A" in p1
    assert "classroom.github.com/a/" not in p1
    assert len(courses.get("courses", [])) >= 7

    public_names = [r["name"] for r in repos.get("repositories", []) if str(r.get("status", "")).lower() == "public"]
    assert len(public_names) >= 11, f"Expected >=11 public repos in data/repos.json, got {len(public_names)}"
    for name in public_names:
        assert f"https://github.com/ProfJJK-CoChem/{name}" in p1, f"Missing public repo URL for {name}"


def test_page2_mlff_claim_ledger_numeric_parity_and_agentic_cards():
    """Page 2 MLFF metrics match verified claim-ledger values (with optional live CSV check via COCHEM_CLAIM_LEDGER env)."""
    p2 = (SITE_DIR / "agentic-mlff" / "index.html").read_text(encoding="utf-8")
    mlff = json.loads((DATA_DIR / "mlff_agentic.json").read_text(encoding="utf-8"))

    expected_tokens = [
        "0.77", "0.95", "1.28", "3.56", "4.21", "8.74", "11.26",
        "1.05", "1.17", "1.25", "6.74", "7.39", "8.35", "15.72",
        "2.4", "183", "254", "290",
        "0.9", "4.0", "52", "77", "228", "412",
        "28", "119*",
        "52 min search-only (52.3 min full pipeline)",
        "CoChem-BASE",
        "CoChem-TOPOS",
        "CoChem-TORQ",
        "CoChem-SPYFY",
    ]
    for tok in expected_tokens:
        assert tok in p2, f"Expected verified token {tok!r} in Page 2 HTML"

    # Strict scope fence: out-of-scope internal governance, privacy-operations, and non-research topics must NEVER appear in public outputs or docs
    forbidden_public_patterns = [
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
        re.compile(r"passkeyandqr", re.IGNORECASE),
        re.compile(r"pending_pivot", re.IGNORECASE),
        re.compile(r"own-1204", re.IGNORECASE),
        re.compile(r"\bjev\b", re.IGNORECASE),
    ]
    public_scan_paths = (
        [
            ROOT / "README.md",
            SITE_DIR / "index.html",
            SITE_DIR / "cochem" / "index.html",
            SITE_DIR / "agentic-mlff" / "index.html",
            EMBEDS_DIR / "cochem_google_sites_embed.html",
            EMBEDS_DIR / "agentic_mlff_google_sites_embed.html",
        ]
        + sorted(p for p in DOCS_DIR.rglob("*") if p.is_file())
        + sorted(DATA_DIR.glob("*.json"))
        + sorted(SRC_DIR.glob("*"))
        + sorted((ROOT / "assets" / "diagrams").glob("*.svg"))
        + sorted((SITE_DIR / "assets" / "diagrams").glob("*.svg"))
    )
    for scan_path in public_scan_paths:
        if not scan_path.is_file():
            continue
        txt = scan_path.read_text(encoding="utf-8", errors="replace")
        # Strip only binary raster base64 payloads (PNG/JPEG/WebP); keep all HTML/CSS/JS/SVG/text intact
        txt_clean = re.sub(r"data:image/(?:png|jpe?g|webp|gif);base64,[A-Za-z0-9+/=]+", "", txt, flags=re.IGNORECASE)
        for pat in forbidden_public_patterns:
            m = pat.search(txt_clean)
            assert not m, f"Out-of-scope token {m.group(0)!r} leaked into {scan_path.relative_to(ROOT)}"

    # Optional live CSV cross-check when COCHEM_CLAIM_LEDGER env var points to CANDIDATE_CLAIM_LEDGER.csv
    env_ledger = os.environ.get("COCHEM_CLAIM_LEDGER", "").strip()
    if env_ledger:
        ledger_path = Path(env_ledger)
        assert ledger_path.exists(), f"COCHEM_CLAIM_LEDGER path does not exist: {ledger_path}"
        verified_values = set()
        with ledger_path.open("r", encoding="utf-8", errors="replace") as fh:
            for row in csv.DictReader(fh):
                if row.get("asset_id") in ("12", "13") and row.get("status") == "VERIFIED":
                    verified_values.add(str(row.get("displayed", "")).strip())
        for sys_key in ("h2s", "n2o"):
            for row in mlff["benchmarks"]["systems"][sys_key]["accuracy_rows"]:
                val_str = f"{row['mare_pct']:.2f}"
                assert val_str in verified_values, (
                    f"{sys_key} {row['method']} metric {val_str}% not found in VERIFIED Asset 12/13 ledger rows!"
                )
    else:
        # Offline fallback parity check against canonical verified tuples
        expected_h2s = {0.77, 0.95, 1.28, 3.56, 4.21, 8.74, 11.26}
        expected_n2o = {1.05, 1.17, 1.25, 6.74, 7.39, 8.35, 15.72}
        assert {r["mare_pct"] for r in mlff["benchmarks"]["systems"]["h2s"]["accuracy_rows"]} == expected_h2s
        assert {r["mare_pct"] for r in mlff["benchmarks"]["systems"]["n2o"]["accuracy_rows"]} == expected_n2o

    assert len(mlff["agentic_section"]["case_studies"]) == 2


def test_zero_broken_local_images_and_zero_forbidden_leaks():
    """Zero workstation paths, secrets, or Classroom invite leaks across docs, README, data, src, site, embeds, and tests."""
    ws_patterns = _workstation_path_patterns()
    secret_patterns = [
        re.compile(r"classroom\.github\.com/a/", re.IGNORECASE),
        re.compile(r"GOCSPX-|AIzaSy|sk-ant-|sk-proj-|ya29\.", re.IGNORECASE),
        re.compile(r"googleapis\.com/chart|api\.qrserver\.com", re.IGNORECASE),
    ]

    # Verify zero broken local images in site/
    for html_path in [SITE_DIR / "index.html", SITE_DIR / "cochem" / "index.html", SITE_DIR / "agentic-mlff" / "index.html"]:
        text = html_path.read_text(encoding="utf-8")
        for src in re.findall(r'<img[^>]+src="([^"]+)"', text):
            if src.startswith(("http://", "https://", "data:")):
                continue
            resolved = (html_path.parent / src).resolve()
            assert resolved.exists(), f"Broken <img src={src!r}> in {html_path}"

    # Scan all repository text files for workstation path leaks and secrets
    scan_targets = (
        list(DOCS_DIR.rglob("*"))
        + [ROOT / "README.md"]
        + list(DATA_DIR.glob("*.json"))
        + list(SRC_DIR.glob("*"))
        + list(SITE_DIR.rglob("*.html"))
        + list(EMBEDS_DIR.glob("*.html"))
        + list(TESTS_DIR.glob("*.py"))
    )
    for fp in scan_targets:
        if not fp.is_file():
            continue
        text = fp.read_text(encoding="utf-8", errors="replace")
        for pat in ws_patterns:
            assert not pat.search(text), f"Workstation path leak ({pat.pattern}) found in {fp.relative_to(ROOT)}"
        if fp.parent != TESTS_DIR:
            for pat in secret_patterns:
                assert not pat.search(text), f"Forbidden secret/invite/API pattern ({pat.pattern}) found in {fp.relative_to(ROOT)}"
