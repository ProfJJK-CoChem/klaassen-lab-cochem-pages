# Architecture Blueprint — Klaassen Lab CoChem & MLFF Web Pages

**Repository:** `ProfJJK-CoChem/klaassen-lab-cochem-pages`  
**Live Public Website:** [https://sites.google.com/view/klaassen-lab](https://sites.google.com/view/klaassen-lab)  
**GitHub Pages Mirror:** [https://profjjk-cochem.github.io/klaassen-lab-cochem-pages/](https://profjjk-cochem.github.io/klaassen-lab-cochem-pages/)

---

## 1. Public Scope & Privacy Boundary

This repository contains **100% public, zero-PII** research and educational web assets for **The Barely Bound Lab** (Dr. Joshua J. Klaassen, Department of Chemistry, Cumberland University, partnering with Dr. Ranil M. Gurusinghe's Gru Lab at Tennessee Tech University for CP-FTMW microwave spectroscopy).

- **Strictly Public Content Only:** Open-source computational chemistry documentation, verified MLFF conformational-search benchmarks, student environment quickstarts, and curated publication figures.
- **Zero Private Credentials or Student Data:** Private GitHub Classroom invite links, student rosters, personal student credentials, and institutional backend internals are never stored in this repository.
- **Bring-Your-Own Licensed Engines:** All 11 public `ProfJJK-CoChem` repositories run open-source engines (`PySCF 2.14.0`, `xTB`, `CREST 3.0.2`, `AIMNet2`, `MACE`, `OrbMol`, `SPCAT/SPFIT`). Optional licensed quantum chemistry adapters (`ORCA` and `CFOUR`) remain private Bring-Your-Own-License (BYO) integrations.

---

## 2. Dual-Output Static Build (`build_site.py`)

A single deterministic Python builder compiles structured JSON data (`data/`) and HTML/CSS/JS templates (`src/`) into two synchronized outputs:

```mermaid
flowchart LR
    D["data/*.json\n(repos, environments,\ncourses, mlff, media)"] --> B["build_site.py"]
    S["src/\n(templates.py, styles.css, app.js)"] --> B
    A["assets/\n(figures, diagrams, screenshots)"] --> B
    B --> GH["site/\nGitHub Pages\n(/, /cochem/, /agentic-mlff/)"]
    B --> GS["embeds/\nGoogle Sites Single-File Embeds\n(base64 or --embed-asset-base)"]
```

| Target | Path | Role |
| :--- | :--- | :--- |
| **GitHub Pages** | `site/index.html`, `site/cochem/index.html`, `site/agentic-mlff/index.html` | Standalone responsive pages with full deep-linking, copy-to-clipboard commands, interactive tabs, and zero external trackers. |
| **Google Sites** | `embeds/cochem_google_sites_embed.html`, `embeds/agentic_mlff_google_sites_embed.html` | Single-file embed bundles hosted alongside the core Barely Bound Lab routes (`/home`, `/projects`, `/3d-explorer`, `/arcane-concepts`, `/semester-and-authorship`, `/join`). |

---

## 3. Route 1: `/cochem` — Open Computational Chemistry Ecosystem

### 3.1 Modular Open-Engine Repositories (11 Public Apache-2.0 Repos)
`data/repos.json` catalogs the 11 public repositories under [`ProfJJK-CoChem`](https://github.com/ProfJJK-CoChem):

| Category | Repositories | Core Scientific Role |
| :--- | :--- | :--- |
| **Core Hub** | `CoChem-BASE`, `CoChem-SEED` | Primary entry point, Port `8866` Voilà dashboard, GitHub Codespaces/Actions workflows, and automated student workspace bootstrap. |
| **PES & Conformers** | `CoChem-TOPOS`, `CoChem-TORQ` | Stochastic perturbation (`Wiggle`), symmetry-aware deduplication (`Crusher`), GPU MLFF fast quenching, harmonic saddle filtering (`n_imag == 0`), and VPT2 parsing. |
| **Spectroscopy** | `CoChem-SPYFY` | 2 K CP-FTMW microwave spectrum modeling (`8–18 GHz`), Pickett `SPCAT/SPFIT` helpers, Kraitchman substitution, and ATR-FTIR comparison. |
| **Benchmarks & Structure** | `CoChem-BENCH`, `CoChem-GEOM` | `T1/D1` diagnostics, two-point Helgaker CBS extrapolation, principal-axis inertial tensors, and non-covalent dimer builders. |
| **Kinetics & Reporting** | `CoChem-KINETIC`, `CoChem-SCRIBE`, `CoChem-Tools` | CI-NEB/Sella transition states, IRC validation, SHA-256 `FactLedger` provenance tables, and Kramers-Kronig ATR-FTIR utilities. |
| **HPC & Execution** | `CoChem-NODE` | Standardized SLURM `sbatch` job packaging, remote queue monitoring, and deterministic artifact staging. |

### 3.2 Five-Environment Deployment Switcher (`data/environments.json`)
Accessible ARIA tablist (`#env=codespaces|wsl|linux|hpc|macos`) with one-click copy commands:
1. **GitHub Codespaces (Zero-Install Student Default)** — GitHub Student Developer Pack (`education.github.com/pack`), Public Fork (`CoChem-BASE`) vs. Private Template (`CoChem-[target]`), Port `8866` Voilà UI, and quota-conservation habits.
2. **Windows WSL2 (Ubuntu 24.04)** — Local open-engine `xTB` + `CREST 3.0.2` + `PySCF` setup.
3. **Native Linux Workstation (RTX CUDA)** — GPU-accelerated MACE/OrbMol conformational quenching.
4. **Academic HPC Cluster (SLURM)** — Local prep to `CoChem-NODE` `sbatch` handoff and SHA-256 verification.
5. **Apple Silicon macOS (`arm64`)** — Miniforge/Homebrew quickstart for local checks with offload guidance for heavy jobs.

### 3.3 Cumberland University Course Launchpad (`data/courses.json`)
Public course cards for CU chemistry courses (`CHEM 103/1010`, `CHEM 240`, `CHEM 311/311L`, `CHEM 312L`, `CHEM 416`, `CHEM 420`, `CHEM 425`, `CHEM 490CDR`) linking students to the external authenticated CU Student Course & Feedback Hub while keeping all private course invite URLs and student data strictly off the public site.

---

## 4. Route 2: `/agentic-mlff` — MLFF Jiggle-Quench & Benchmarks

### 4.1 Six-Stage Conformational Discovery Pipeline
1. **Initial Complex** — Starting non-covalent dimer geometry (`HCOOH···H2S` or `HCOOH···N2O`).
2. **Perturb / Wiggle (`cochem_topos_wiggle.py`)** — Stochastic internal and rigid-body sweeps (`1.2k–12k` poses).
3. **MLFF Fast Quench (`cochem_torq_quench.py`)** — Batched GPU relaxation across foundation and organic MLFFs (`MACE-OMOL`, `OrbMol-v2`, `MACE-OFF23/24`, `AIMNet2-2025`).
4. **Topology Crusher (`cochem_topos_crusher.py`)** — Symmetry-aware RMSD and rotational-constant deduplication.
5. **Harmonic Saddle Filter (`n_imag == 0`)** — Explicit Hessian verification rejecting 1st- and higher-order saddle points (`28` pooled saddles on `HCOOH···H2S`; `119*` pooled saddles on `HCOOH···N2O`).
6. **Quantum Refinement** — `wB97X-V`, `revDSD-PBEP86-D4`, VPT2 $\Delta B_{\text{vib}}$, canonical CCSD(T)/CBS, and 2 K CP-FTMW `SPCAT` prediction.

### 4.2 Verified Benchmark Parity & Scientific Guardrails
All displayed benchmark metrics in `data/mlff_agentic.json` are cross-checked against verified rows of `CANDIDATE_CLAIM_LEDGER.csv` by `tests/test_site_integrity.py`:

- **`HCOOH···H2S`:** `wB97X-V/def2-TZVPP` (`0.77%`, `N=8`), `OrbMol-v2` (`0.95%`, `N=7`, 1 collapsed), `MACE-OMOL` (`1.28%`, `N=7`, 1 collapsed), `MACE-OFF23-L` (`3.56%`, `N=7`), `MACE-OFF24-M` (`4.21%`, `N=7`), `GFN2-xTB` (`8.74%`, `N=8`), `AIMNet2-2025` (`11.26%`, `N=6`, 2 collapsed).
- **`HCOOH···N2O`:** `MACE-OMOL` (`1.05%`, `11/11` DFT-distinct), `OrbMol-v2` (`1.17%`, `11/11` `T99.99 PASS`), `wB97X-V/def2-TZVPP` (`1.25%`, `N=11`), `MACE-OFF23-L` (`6.74%`, `N=9`), `GFN2-xTB` (`7.39%`, `N=16`), `MACE-OFF24-M` (`8.35%`, `N=9`), `AIMNet2-2025` (`15.72%`, `N=8`).
- **Four Core Principles:** Direct physical execution, cryptographic SHA-256 `FactLedger` provenance, mandatory stationary-point (`n_imag == 0`) & Guard G7 dispersion validation, and transparent reporting of collapsed conformers and method limits.

---

## 5. Verification & Quality Gates

- `python build_site.py` — Deterministic build with built-in leak scanner across JSON inputs, SVG diagrams, and generated HTML outputs.
- `python serve_preview.py --self-test` — Starts a live local HTTP server and validates `HTTP 200`, image integrity, SVG hygiene, and single-file embed assets.
- `pytest tests/test_site_integrity.py` — Verifies build determinism, JS syntax (`node --check`), WCAG focus/ARIA semantics, `youtube-nocookie.com` video embed rules, `SS-01`–`SS-06` screenshot fallback, claim-ledger numerical parity, and strict public-scope hygiene across `README.md`, `docs/`, `data/`, `src/`, `site/`, and `embeds/`.
