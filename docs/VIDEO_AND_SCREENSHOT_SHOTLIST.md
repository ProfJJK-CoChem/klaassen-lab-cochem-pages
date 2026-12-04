# Video & Screenshot Shot List (`DEC-06`)

**Repository:** `klaassen-lab-cochem-pages`  
**Target Routes:** `/cochem` and `/agentic-mlff` on [https://sites.google.com/view/klaassen-lab](https://sites.google.com/view/klaassen-lab)  
**Media Rebuild Workflow:** Drop PNGs into `assets/screenshots/` and paste unlisted 11-character YouTube IDs into **`data/media_manifest.json`**, then run `py -3 build_site.py` (`< 2 s` rebuild).

---

## 1. 1-Second JSON Media Drop-In Contract (`data/media_manifest.json`)

Every video slot renders privacy-enhanced embeds using **`youtube-nocookie.com`** (`https://www.youtube-nocookie.com/embed/<VIDEO_ID>?rel=0&modestbranding=1`). When `"video_id"` is `null`, `build_site.py` (`src/templates.py`) renders a clean, accessible placeholder card showing the `shot_id`, title, duration target, and recording status.

Every screenshot slot (`SS-01`–`SS-06`) resolves automatically in `build_site.py` / `src/templates.py`: if `assets/screenshots/<file>` exists on disk, the live screenshot is embedded; otherwise, the builder seamlessly falls back to the staged vector wireframe in `assets/diagrams/<fallback_diagram>.svg`.

### Exact `data/media_manifest.json` Schema

```json
{
  "note": "To activate any video slot, replace video_id: null with an 11-character YouTube video ID and re-run `py -3 build_site.py`. All embeds strictly use https://www.youtube-nocookie.com/embed/<ID>?rel=0&modestbranding=1.",
  "videos": {
    "VID-CS-01": {
      "shot_id": "VID-CS-01",
      "title": "5-Minute Walkthrough: GitHub Education Pack -> CoChem-BASE Fork -> Port 8866 Voilà",
      "duration": "~5 min",
      "video_id": null,
      "status": "Recording Scheduled",
      "description": "Screen recording covering personal @students.cumberland.edu GitHub signup, Public Fork vs. Private Template, Codespace startup, Port 8866 Voilà dashboard, and stopping your Codespace."
    }
  },
  "screenshots": {
    "SS-01": {
      "shot_id": "SS-01",
      "file": "SS-01_codespaces_funnel.png",
      "fallback_diagram": "codespaces_funnel",
      "title": "GitHub Education Fork & Actions Funnel",
      "alt": "GitHub Student Developer Pack, Public Fork vs Private Template, and Codespaces funnel"
    }
  },
  "hero_assets": {
    "crest": "01_cumberland_crest.png",
    "hero_cochem": "22_bg_hero_multiwfn_orbital_banner.png",
    "hero_mlff": "23_bg_projects_pes_orbital_banner.png",
    "storyboard": "30_home_4act_discovery_storyboard.png",
    "roadmap": "31_semester_16week_visual_roadmap.png"
  }
}
```

### Mandatory Capture & Privacy Rules (All Shots)
- **Resolution & Scaling:** Capture at `1920x1080` (16:9), `100%` browser zoom, clean browser profile (no personal bookmarks bar, no desktop notifications, no unrelated tabs).
- **Strict Privacy & Demo Hygiene:** Use **only** a synthetic demo student account (`demo-student@students.example.edu` or a dedicated non-PII test GitHub account). Never show real student names, real rosters, real `@students.cumberland.edu` emails, real login tokens, real Magic-QR keys, or private GitHub Classroom invite URLs.
- **Audio & Captions:** Clear microphone narration, `3–8 min` per walkthrough, unlisted on YouTube with captions enabled.

---

## 2. All 13 Canonical Unlisted Video Slots (`data/media_manifest.json`)

Every `shot_id` below matches `data/media_manifest.json`, `data/environments.json`, `data/courses.json`, and `src/templates.py` 1:1:

| Shot ID | Target Route & Tab | Title | Target Length | Key Narration Beats & On-Screen Actions |
| :---: | :--- | :--- | :---: | :--- |
| **`VID-CS-01`** | `/cochem` (`#env=codespaces`) | **5-Minute Walkthrough: GitHub Education Pack -> CoChem-BASE Fork -> Port 8866 Voilà** | `~5 min` | Personal `@students.cumberland.edu` GitHub signup, Student Developer Pack, Public Fork vs. Private Template, Codespace startup, Port `8866` Voilà dashboard, and stopping your Codespace to conserve quota. |
| **`VID-WSL-01`** | `/cochem` (`#env=wsl`) | **Local Windows WSL2 Ubuntu + CoChem-BASE Open-Engine Setup** | `~6 min` | End-to-end WSL2 Ubuntu 24.04 provisioning, venv setup, `cochem-cli status --json` verification, and running a local `xTB` + `CREST 3.0.2` check. |
| **`VID-LNX-01`** | `/cochem` (`#env=linux`) | **Native Linux Workstation & RTX CUDA MLFF Setup** | `~5 min` | Linux workstation setup, GPU visibility check, MACE/OrbMol quenching workflow, and optional container build. |
| **`VID-HPC-01`** | `/cochem` (`#env=hpc`) | **Local Prep -> SLURM Cluster sbatch Handoff & FactLedger Verification** | `~5 min` | Staging verified `.xyz` inputs, submitting open-engine SLURM / `CoChem-NODE` jobs, retrieving outputs via `rsync`, and running fail-closed SHA-256 verification. |
| **`VID-MAC-01`** | `/cochem` (`#env=macos`) | **Apple Silicon macOS Miniforge + CoChem-BASE Quickstart** | `~4 min` | Native `arm64` Miniforge/Homebrew setup on M-series Mac, running local `xTB`/`PySCF` checks, and knowing when to offload heavy jobs to Codespaces or HPC. |
| **`VID-C312-01`** | `/cochem` (`CHEM 312L`) | **CHEM 312L Day-1 Smoke Test & Tab 5 CompChem Lab Bundle Submission** | `~6 min` | Launching `student_conformers.yml` on `ethanol.xyz`, downloading `cochem.student-handoff/2` ZIP, verifying SHA-256 with `student/handoff.py`, and uploading to CU Student Portal Tab 5. |
| **`VID-C490-01`** | `/cochem` (`CHEM 490CDR`) | **CHEM 490CDR Private Template, Voilà 3D Preview & Professor Handoff** | `~7 min` | Creating a Private `CoChem-[target]` repo, running `CREST 3.0.2` in Codespaces, and parsing returned canonical ORCA/CCSD(T) outputs with `cochem-bench`. |
| **`VID-C420-01`** | `/cochem` (`CHEM 420`) | **CHEM 420 Inorganic Symmetry & PySCF Frontier Orbitals in Codespaces** | `~4 min` | Using `CoChem-BASE` Voilà and CU Student Portal to inspect coordination-complex molecular orbitals and point-group symmetry. |
| **`VID-C311-01`** | `/cochem` (`CHEM 311/311L`) | **CHEM 311/311L Conformational Energies & Portal Feedback Guide** | `~4 min` | Signing in with the AES-256 Magic-QR card and inspecting 3D organic conformers and harmonic IR stretches. |
| **`VID-C103-01`** | `/cochem` (`CHEM 103/1010`) | **CHEM 103/1010 Magic-QR Student Portal Orientation** | `~3 min` | Scanning the personalized AES-256 Magic-QR card or entering the 43-character Personal Access Key to view graded feedback PDFs. |
| **`VID-C240-01`** | `/cochem` (`CHEM 240`) | **CHEM 240 Reproducible Analytical Calibration & Portal Guide** | `~4 min` | Downloading graded analytical lab sheets and running reproducible Python calibration & error-propagation scripts. |
| **`VID-C416-01`** | `/cochem` (`CHEM 416`) | **CHEM 416 Diamond ATR-FTIR Kramers-Kronig Correction Walkthrough** | `~5 min` | Processing `0.5 cm^-1` Nicolet iS50 ATR-FTIR CSV files with `scripts/kk_atr_correct.py` inside Codespaces. |
| **`VID-MLFF-01`** | `/agentic-mlff` (Section A) | **MLFF Jiggle-Quench Pipeline: Wiggle -> MACE/OrbMol -> Crusher -> SPCAT** | `~8 min` | Live walkthrough of conformational discovery on `HCOOH···H2S` and `HCOOH···N2O`, harmonic saddle rejection (`n_imag == 0`), and CP-FTMW rotational constant comparison. |

---

## 3. Canonical Screenshot Slots (`SS-01` – `SS-06`) with Automatic SVG Fallback

Dropping any PNG below into `assets/screenshots/` and running `py -3 build_site.py` immediately replaces its fallback SVG wireframe across both `site/` and `embeds/`:

| Shot ID | Target Filename (`assets/screenshots/`) | Automatic Fallback (`assets/diagrams/`) | Page & Section | Exact Visual Subject |
| :---: | :--- | :--- | :--- | :--- |
| **`SS-01`** | `SS-01_codespaces_funnel.png` | `codespaces_funnel.svg` | `/cochem` (Env 1 & Course Launchpad) | GitHub Student Developer Pack (`education.github.com/pack`), Public Fork (`CoChem-BASE`) vs Private Template (`CoChem-[target]`), and Codespaces quota-conservation flow. |
| **`SS-02`** | `SS-02_voila_dashboard.png` | `voila_dashboard_wireframe.svg` | `/cochem` (Course Cards: `CHEM 312L` / `CHEM 490CDR` / `CHEM 420` / `CHEM 416`) | Live CoChem Voilà dashboard on port `8866` showing `Start here`, `Your files`, `Calculations`, and `Results` tabs with `ethanol.xyz` preview. |
| **`SS-03`** | `SS-03_cochem_architecture.png` | `cochem_architecture.svg` | `/cochem` (Ecosystem Architecture Section) | Modular `CoChem-BASE` open-engine architecture, local `cochem-cli status --json`, and SLURM `CoChem-NODE` / `CoChem-SEED` topology. |
| **`SS-04`** | `SS-04_portal_qr.png` | `portal_qr_wireframe.svg` | `/cochem` (CU Course Hub) | Synthetic demo view of CU Student Portal AES-256 Magic-QR / 43-char Personal Access Key sign-in, 10-min OTP recovery, and Tab `5. CompChem Lab`. |
| **`SS-05`** | `SS-05_mlff_pipeline.png` | `mlff_jiggle_quench_pipeline.svg` | `/agentic-mlff` (Section A) | 6-stage MLFF Jiggle-Quench pipeline (`Initial Complex -> Perturb/Wiggle -> MLFF Fast Quench -> Topology Crusher -> Harmonic Saddle Filter -> Quantum Refinement`). |
| **`SS-06`** | `SS-06_agentic_council.png` | `agentic_council_diagram.svg` | `/agentic-mlff` (Section B) | CoChem reproducible scientific software workflow: input geometries, modular open engines (`TOPOS`/`TORQ`/`SPYFY`), harmonic `n_imag == 0` & Guard G7 checks, and SHA-256 `FactLedger` provenance. |

---

## 4. Already-Staged Curated Scientific Figures (`assets/figures/`)

The following 10 publication-audited figures from `research-portal/04_site_figures_31_pngs/` are already staged in `assets/figures/` for immediate embedding on `/cochem` and `/agentic-mlff`:

| Filename (`assets/figures/`) | Recommended Route & Placement | Claim Ledger Grounding |
| :--- | :--- | :--- |
| `01_cumberland_crest.png` | Both routes — Header institutional emblem | `01` (`DECORATIVE`) |
| `02_conf_mace_vs_goat_combined.png` | `/agentic-mlff` — Hero benchmark (`H2S` `31.6` vs `291.3 min`; `N2O` `52.3` vs `489.3 min`) | `02` (`VERIFIED`) |
| `08_conf_mace_vs_goat_h2s.png` | `/agentic-mlff` — `HCOOH···H2S` 5-engine search comparison | `08` (`VERIFIED`) |
| `09_conf_mace_vs_goat_n2o.png` | `/agentic-mlff` — `HCOOH···N2O` search & completeness comparison | `09` (`VERIFIED`) |
| `12_conf_h2s_cross_model_parity.png` | `/agentic-mlff` — `HCOOH···H2S` untethered $B_e$ MARE (`0.95%` OrbMol-v2 to `11.26%` AIMNet2-25) & `28` pooled MLFF saddles | `12` (`VERIFIED`) |
| `13_conf_n2o_cross_model_parity.png` | `/agentic-mlff` — `HCOOH···N2O` cross-model parity (`1.05%` MACE-OMOL, `1.17%` OrbMol-v2, `11/11` DFT-distinct, `119*` pooled saddles) | `13` (`VERIFIED`) |
| `22_bg_hero_multiwfn_orbital_banner.png` | `/cochem` — Hero background visual | Curated site banner |
| `23_bg_projects_pes_orbital_banner.png` | `/agentic-mlff` — Hero background visual | Curated site banner |
| `30_home_4act_discovery_storyboard.png` | `/cochem` — Student research workflow overview | Curated storyboard |
| `31_semester_16week_visual_roadmap.png` | `/cochem` — CHEM 312L / CHEM 490 16-week semester roadmap | Curated roadmap |
