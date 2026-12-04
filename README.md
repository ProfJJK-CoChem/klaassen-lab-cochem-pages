# Klaassen Lab — CoChem & MLFF Benchmarks Web Pages (`klaassen-lab-cochem-pages`)

Git-versioned static site builder and documentation hub for the two computational chemistry routes on **The Barely Bound Lab** website ([https://sites.google.com/view/klaassen-lab](https://sites.google.com/view/klaassen-lab)):

1. **`/cochem`** — Open Computational Chemistry Ecosystem (`CoChem-BASE` and 10 companion open-engine repositories, 5-environment deployment guides, Student GitHub Education & Quota-Conservation funnel, and link to the authenticated Cumberland University Course Hub).
2. **`/agentic-mlff`** — Machine-Learned Force Field (MLFF) Jiggle-Quench conformational search benchmarks (`CANDIDATE_CLAIM_LEDGER.csv`-verified metrics for `HCOOH···H2S` and `HCOOH···N2O`) and reproducible scientific software engineering principles.

> **Public & Privacy Boundary:** This repository produces **100% public, zero-PII** static assets. Private GitHub Classroom invite links, private research template links, student rosters, and lab credentials are **never** stored here. Optional licensed quantum chemistry wrappers (`ORCA` and `CFOUR`) remain **strictly private** under the *"Bring Your Own Licensed Engine"* policy.

---

## Dual-Output Build Architecture

A single deterministic Python build (`build_site.py`) compiles structured JSON data (`data/`) and templates (`src/`) into two synchronized targets:

| Output Directory | Target Hosting | Purpose |
| :--- | :--- | :--- |
| `site/` | **GitHub Pages** (standalone responsive HTML/CSS/JS) | Canonical public web pages with full deep-linking, search indexing, and zero external trackers. |
| `embeds/` | **Google Sites** (`https://sites.google.com/view/klaassen-lab`) | Self-contained HTML embed bundles for the `/cochem` and `/agentic-mlff` routes alongside the 6 core routes (`/home`, `/projects`, `/3d-explorer`, `/arcane-concepts`, `/semester-and-authorship`, `/join`). |

---

## Quick Start: Local Build, Preview, & Media Drop-In

1. **Build both outputs (`site/` and `embeds/`):**
   ```bash
   python build_site.py
   ```
2. **Preview locally (or run the live HTTP self-test):**
   ```bash
   python serve_preview.py
   python serve_preview.py --self-test
   ```
3. **Run automated verification tests:**
   ```bash
   pytest tests/
   ```
4. **Add recorded videos or screenshots (1-second rebuild):**
   - Drop captured `1920x1080` PNGs (`SS-01_codespaces_funnel.png` through `SS-06_agentic_council.png`) into `assets/screenshots/` matching the `screenshots` object in `data/media_manifest.json` and [`docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md`](docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md). Missing PNGs automatically fall back to the staged vector wireframes in `assets/diagrams/*.svg`.
   - Replace `"video_id": null` with an 11-character unlisted YouTube ID for any of the 13 canonical video shots (`VID-CS-01` .. `VID-MLFF-01`) inside `data/media_manifest.json` (rendered strictly via `https://www.youtube-nocookie.com/embed/<ID>?rel=0&modestbranding=1`).
   - Re-run `py -3 build_site.py`—placeholder cards and SVG wireframes automatically upgrade to interactive video embeds and live screenshots.

---

## Public Documentation (`docs/`)

| Document | Scope |
| :--- | :--- |
| **[`docs/ARCHITECTURE_BLUEPRINT.md`](docs/ARCHITECTURE_BLUEPRINT.md)** | Public dual-output build architecture, 11-repository CoChem open-engine catalog, 5-environment deployment blueprints, and claim-ledger-verified MLFF benchmark specifications. |
| **[`docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md`](docs/VIDEO_AND_SCREENSHOT_SHOTLIST.md)** | Numbered shot list for all 6 screenshot slots (`SS-01`–`SS-06`), 13 unlisted `youtube-nocookie.com` walkthrough videos (`~3–8 min`), staged scientific figures (`assets/figures/`), and privacy-safe capture rules. |

---

## Repository Layout

```text
klaassen-lab-cochem-pages/
├── README.md                              # Project overview & quick start
├── build_site.py                          # Deterministic dual-output static builder
├── serve_preview.py                       # Local HTTP preview server & self-test
├── assets/
│   ├── diagrams/                          # Public SVG architecture & workflow diagrams
│   ├── figures/                           # Curated scientific PNGs
│   └── screenshots/                       # Walkthrough UI screenshots (see shot list)
├── data/                                  # Structured JSON content & media slot manifests
├── docs/                                  # Public architecture & media shot-list docs
├── embeds/                                # Generated self-contained Google Sites embeds
├── site/                                  # Generated standalone GitHub Pages site
├── src/                                   # HTML/CSS/JS templates & partial components
└── tests/                                 # Automated HTML, link, privacy, and claim tests
```

---

## Institutional Attribution

Developed for **The Barely Bound Lab** (Dr. Joshua J. Klaassen, Department of Chemistry, Cumberland University, partnering with Dr. Ranil M. Gurusinghe's Gru Lab at Tennessee Tech University for CP-FTMW microwave spectroscopy).
