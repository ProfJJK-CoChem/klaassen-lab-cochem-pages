"""Deterministic HTML template renderer for Klaassen Lab CoChem Pages & Google Sites embeds."""
from __future__ import annotations

import html
import re
from typing import Any, Callable, Dict, Optional


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def render_formula(label: str) -> str:
    """Safely escape a chemical complex label and subscript stoichiometric digits only."""
    safe = esc(label)
    safe = safe.replace("···", "&middot;&middot;&middot;")
    return re.sub(r"([A-Za-z])(\d+)", r"\1<sub>\2</sub>", safe)


def render_video_slot(video: Dict[str, Any]) -> str:
    shot_id = esc(video["shot_id"])
    title = esc(video["title"])
    duration = esc(video.get("duration", ""))
    desc = esc(video.get("description", ""))
    vid = video.get("video_id")
    status = esc(video.get("status", "Recording Scheduled"))

    if vid and str(vid).strip().upper() != "PENDING":
        vid_clean = esc(str(vid).strip())
        embed_src = f"https://www.youtube-nocookie.com/embed/{vid_clean}?rel=0&modestbranding=1"
        body = (
            f'<div class="video-iframe-wrap">'
            f'<iframe src="{embed_src}" '
            f'title="{title}" loading="lazy" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
            f'allowfullscreen></iframe>'
            f'</div>'
        )
        badge = '<span class="badge badge-public">youtube-nocookie.com · Live</span>'
    else:
        body = (
            f'<div class="video-placeholder-stage">'
            f'<div class="video-play-circle" aria-hidden="true">&#9654;</div>'
            f'<div style="font-weight:800;font-size:0.96rem;color:#F8FAFC;margin-bottom:4px;">{title}</div>'
            f'<div style="font-size:0.82rem;color:#CBD5E1;max-width:560px;margin:0 auto 8px;">{desc}</div>'
            f'<div style="font-size:0.76rem;color:#E5C17B;font-family:var(--font-mono);">'
            f'Privacy-Enhanced Slot Ready · youtube-nocookie.com/embed/&lt;VIDEO_ID&gt;?rel=0&amp;modestbranding=1 · {duration}</div>'
            f'</div>'
        )
        badge = f'<span class="badge badge-pending">{status}</span>'

    return (
        f'<div class="video-slot" data-video-slot="{shot_id}">'
        f'<div class="video-slot-header">'
        f'<span class="video-shot-id">{shot_id}</span>'
        f'{badge}'
        f'</div>'
        f'{body}'
        f'</div>'
    )


def render_shell(
    *,
    title: str,
    description: str,
    active_page: str,
    body_html: str,
    css_tag: str,
    js_tag: str,
    asset_url: Callable[[str], str],
    nav_prefix: str,
    lab_site_url: str,
    embed_mode: bool = False,
) -> str:
    crest_src = esc(asset_url("figures/01_cumberland_crest.png"))
    nav_pref = esc(nav_prefix)

    if embed_mode:
        nav_html = (
            f'<header class="site-nav" style="position:static;">'
            f'<div class="container site-nav-inner">'
            f'<div class="brand-link">'
            f'<img src="{crest_src}" alt="Cumberland University Crest" class="brand-crest">'
            f'<div><div class="brand-title">Barely Bound Lab · CoChem</div>'
            f'<div class="brand-sub">Cumberland University Chemistry</div></div>'
            f'</div>'
            f'<nav class="nav-links" aria-label="Section links">'
            f'<a class="nav-link" href="{esc(lab_site_url)}" target="_blank" rel="noopener noreferrer">Klaassen Lab Home &#8599;</a>'
            f'<a class="nav-link" href="https://github.com/ProfJJK-CoChem" target="_blank" rel="noopener noreferrer">ProfJJK-CoChem GitHub &#8599;</a>'
            f'</nav></div></header>'
        )
    else:
        hub_cls = "nav-link active" if active_page == "hub" else "nav-link"
        p1_cls = "nav-link active" if active_page == "cochem" else "nav-link"
        p2_cls = "nav-link active" if active_page == "mlff" else "nav-link"
        nav_html = (
            f'<header class="site-nav">'
            f'<div class="container site-nav-inner">'
            f'<a class="brand-link" href="{nav_pref}index.html">'
            f'<img src="{crest_src}" alt="Cumberland University Crest" class="brand-crest">'
            f'<div><div class="brand-title">Barely Bound Lab · CoChem</div>'
            f'<div class="brand-sub">Cumberland University · Dr. Joshua J. Klaassen</div></div>'
            f'</a>'
            f'<nav class="nav-links" aria-label="Primary navigation">'
            f'<a class="{hub_cls}" href="{nav_pref}index.html">Hub</a>'
            f'<a class="{p1_cls}" href="{nav_pref}cochem/index.html">CoChem &amp; Student Hub</a>'
            f'<a class="{p2_cls}" href="{nav_pref}agentic-mlff/index.html">MLFF &amp; Benchmarks</a>'
            f'<a class="nav-link" href="{esc(lab_site_url)}" target="_blank" rel="noopener noreferrer">Lab Site &#8599;</a>'
            f'</nav></div></header>'
        )

    footer_html = (
        f'<footer class="site-footer">'
        f'<div class="container footer-inner">'
        f'<div><strong>Barely Bound Lab · Cumberland University</strong> &mdash; Open-Engine Computational Chemistry &amp; CP-FTMW Spectroscopy (with Tennessee Tech University collaborators).</div>'
        f'<div style="display:flex;gap:14px;flex-wrap:wrap;">'
        f'<a href="https://github.com/ProfJJK-CoChem" target="_blank" rel="noopener noreferrer">ProfJJK-CoChem</a>'
        f'<a href="{esc(lab_site_url)}" target="_blank" rel="noopener noreferrer">sites.google.com/view/klaassen-lab</a>'
        f'</div></div></footer>'
    )

    return (
        f'<!DOCTYPE html>\n'
        f'<html lang="en">\n'
        f'<head>\n'
        f'<meta charset="utf-8">\n'
        f'<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        f'<title>{esc(title)}</title>\n'
        f'<meta name="description" content="{esc(description)}">\n'
        f'{css_tag}\n'
        f'</head>\n'
        f'<body>\n'
        f'<a class="skip-link" href="#main-content">Skip to main content</a>\n'
        f'<div id="a11y-live" class="sr-only" aria-live="polite"></div>\n'
        f'{nav_html}\n'
        f'<main id="main-content">\n'
        f'{body_html}\n'
        f'</main>\n'
        f'{footer_html}\n'
        f'{js_tag}\n'
        f'</body>\n'
        f'</html>\n'
    )


def render_hub_page(
    *,
    repos_data: Dict[str, Any],
    asset_url: Callable[[str], str],
    css_tag: str,
    js_tag: str,
) -> str:
    hero_bg = esc(asset_url("figures/22_bg_hero_multiwfn_orbital_banner.png"))
    storyboard_src = esc(asset_url("figures/30_home_4act_discovery_storyboard.png"))
    roadmap_src = esc(asset_url("figures/31_semester_16week_visual_roadmap.png"))
    lab_url = repos_data["lab_site_url"]
    n_pub = sum(1 for r in repos_data["repositories"] if str(r.get("status", "")).lower() == "public")
    n_pend = len(repos_data["repositories"]) - n_pub
    repo_metric_sub = (
        "Apache-2.0 open-engine CoChem modules (zero proprietary binaries)"
        if n_pend == 0
        else f"Apache-2.0 open-engine CoChem modules + {n_pend} in release audit"
    )

    body = f'''
<section class="hero">
  <img src="{hero_bg}" alt="" class="hero-bg-img" aria-hidden="true">
  <div class="hero-overlay" aria-hidden="true"></div>
  <div class="container hero-content">
    <div class="hero-eyebrow">Cumberland University · Barely Bound Lab</div>
    <h1>Open-Engine Quantum Chemistry, Student CURE Workflows &amp; MLFF Discovery</h1>
    <p class="hero-lead">Interactive documentation and research hub for the <strong>ProfJJK-CoChem</strong> ecosystem, 5-environment job launch guides, CU Student Portal onboarding, and verified MLFF Jiggle-Quench benchmarks.</p>
    <div class="hero-actions">
      <a class="btn btn-gold" href="cochem/index.html">Open Page 1: CoChem Ecosystem &amp; Student Hub &rarr;</a>
      <a class="btn btn-outline-light" href="agentic-mlff/index.html">Open Page 2: MLFF Benchmarks &amp; Software &rarr;</a>
      <a class="btn btn-outline-light" href="{esc(lab_url)}" target="_blank" rel="noopener noreferrer">Klaassen Lab Main Site &#8599;</a>
    </div>
    <div class="hero-metrics">
      <div class="hero-metric"><div class="hero-metric-val">{n_pub} Public Repos</div><div class="hero-metric-lbl">{esc(repo_metric_sub)}</div></div>
      <div class="hero-metric"><div class="hero-metric-val">5 Environments</div><div class="hero-metric-lbl">Codespaces, WSL2, Linux, HPC SLURM &amp; macOS guides</div></div>
      <div class="hero-metric"><div class="hero-metric-val">7 CU Courses</div><div class="hero-metric-lbl">AES-256 Magic-QR Student Portal &amp; zero-PII CURE handoff</div></div>
      <div class="hero-metric"><div class="hero-metric-val">0.95%–1.05%</div><div class="hero-metric-lbl">Top foundation MLFF rotational MARE on H2S &amp; N2O complexes</div></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Interactive Destinations</div>
      <h2 class="section-title">Choose a Showcase Page</h2>
      <p class="section-desc">Both pages are built deterministically from JSON manifests and also exported as single-file Google Sites embeds.</p>
    </div>
    <div class="grid-2">
      <article class="card card-interactive">
        <span class="badge badge-maroon">Page 1 · Ecosystem &amp; Onboarding</span>
        <h3 class="card-title">CoChem Ecosystem, 5-Environment Job Guides &amp; Student Hub</h3>
        <p class="card-text">Explore all {n_pub} public ProfJJK-CoChem repositories, switch across 5 execution environments with 1-click copy commands, follow the Student GitHub Education Quota Funnel, and preview checklists for 7 Cumberland University courses.</p>
        <div style="margin-top:auto;padding-top:8px;">
          <a class="btn btn-primary" href="cochem/index.html">Launch Page 1 &rarr;</a>
        </div>
      </article>
      <article class="card card-interactive">
        <span class="badge badge-gold">Page 2 · Research &amp; Software</span>
        <h3 class="card-title">MLFF Jiggle-Quench &amp; Reproducible Computational Chemistry</h3>
        <p class="card-text">Inspect verified HCOOH&middot;&middot;&middot;H<sub>2</sub>S and HCOOH&middot;&middot;&middot;N<sub>2</sub>O benchmarks (MACE-OMOL, OrbMol-v2, CREST, ORCA GOAT), zoom curated parity figures, and explore the modular open-engine CoChem architecture.</p>
        <div style="margin-top:auto;padding-top:8px;">
          <a class="btn btn-primary" href="agentic-mlff/index.html">Launch Page 2 &rarr;</a>
        </div>
      </article>
    </div>
  </div>
</section>

<section class="section section-alt">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Lab Research &amp; CURE Curriculum</div>
      <h2 class="section-title">From 3D Complex Discovery to 16-Week Undergraduate Research</h2>
    </div>
    <div class="grid-2">
      <figure class="figure-card" style="margin:0;">
        <img src="{storyboard_src}" alt="Four-act molecular discovery storyboard from structure generation to rotational spectroscopy">
        <figcaption class="figure-body">
          <strong>4-Act Computational Discovery Storyboard</strong>
          <span class="card-text">End-to-end integration linking conformational search, quantum chemistry refinement, and CP-FTMW microwave spectroscopy with Tennessee Tech University collaborators.</span>
        </figcaption>
      </figure>
      <figure class="figure-card" style="margin:0;">
        <img src="{roadmap_src}" alt="16-week semester visual roadmap for CHEM 312L and CHEM 490 computational chemistry">
        <figcaption class="figure-body">
          <strong>16-Week CURE &amp; Directed Research Roadmap</strong>
          <span class="card-text">Structured semester milestones from Day-1 GitHub Codespaces setup through M1–M4 provenance-verified Student &harr; Professor handoffs.</span>
        </figcaption>
      </figure>
    </div>
  </div>
</section>
'''

    return render_shell(
        title="Barely Bound Lab · CoChem Ecosystem & MLFF Showcase Hub",
        description="Cumberland University Barely Bound Lab hub for CoChem open-engine quantum chemistry, 5-environment guides, student course hub, and MLFF jiggle-quench benchmarks.",
        active_page="hub",
        body_html=body,
        css_tag=css_tag,
        js_tag=js_tag,
        asset_url=asset_url,
        nav_prefix="",
        lab_site_url=lab_url,
        embed_mode=False,
    )


def render_page1_cochem(
    *,
    repos_data: Dict[str, Any],
    env_data: Dict[str, Any],
    courses_data: Dict[str, Any],
    media_data: Dict[str, Any],
    asset_url: Callable[[str], str],
    screenshot_url: Optional[Callable[[str], str]] = None,
    css_tag: str,
    js_tag: str,
    embed_mode: bool = False,
) -> str:
    def ss_src(slot_id: str) -> str:
        if screenshot_url is not None:
            return esc(screenshot_url(slot_id))
        entry = media_data.get("screenshots", {}).get(slot_id, {})
        return esc(asset_url(entry.get("fallback_diagram", f"diagrams/{slot_id}.svg")))

    hero_bg = esc(asset_url("figures/22_bg_hero_multiwfn_orbital_banner.png"))
    arch_src = ss_src("SS-03")
    roadmap_src = esc(asset_url("figures/31_semester_16week_visual_roadmap.png"))
    videos = media_data["videos"]

    # Filter pills for repos
    repo_pills = []
    for i, cat in enumerate(repos_data["categories"]):
        active = " active" if i == 0 else ""
        pressed = "true" if i == 0 else "false"
        repo_pills.append(
            f'<button type="button" class="pill-btn{active}" data-repo-filter="{esc(cat)}" aria-pressed="{pressed}">{esc(cat)}</button>'
        )

    # Repo cards
    repo_cards = []
    for repo in repos_data["repositories"]:
        is_pub = repo["status"] == "public"
        badge_cls = "badge-public" if is_pub else "badge-pending"
        tags = "".join(f'<li class="tag-item">{esc(h)}</li>' for h in repo["highlights"])
        if is_pub:
            cta = f'<a class="btn btn-outline btn-sm" href="{esc(repo["url"])}" target="_blank" rel="noopener noreferrer">View on GitHub &#8599;</a>'
        else:
            cta = f'<a class="btn btn-outline btn-sm" href="{esc(repo["url"])}" target="_blank" rel="noopener noreferrer">ProfJJK-CoChem Org &#8599;</a>'

        repo_cards.append(
            f'<article class="card card-interactive" data-repo-card data-repo-category="{esc(repo["category"])}">'
            f'<div class="repo-meta-row">'
            f'<span class="badge {badge_cls}">{esc(repo["status_label"])}</span>'
            f'<span class="repo-cli">{esc(repo["cli"])}</span>'
            f'</div>'
            f'<h3 class="card-title">{esc(repo["name"])}</h3>'
            f'<div style="font-size:0.84rem;font-weight:700;color:var(--cu-maroon);">{esc(repo["role"])}</div>'
            f'<p class="card-text">{esc(repo["description"])}</p>'
            f'<ul class="tag-list">{tags}</ul>'
            f'<div style="margin-top:auto;padding-top:6px;">{cta}</div>'
            f'</article>'
        )

    byo = repos_data["byo_licensed_callout"]

    # 5-Environment Tabs & Panels
    env_tabs = []
    env_panels = []
    default_env = env_data.get("default_env", "codespaces")
    code_counter = 0

    for env in env_data["environments"]:
        eid = env["id"]
        is_def = eid == default_env
        env_tabs.append(
            f'<button type="button" role="tab" class="env-tab" id="tab-{esc(eid)}" '
            f'aria-controls="panel-{esc(eid)}" aria-selected="{"true" if is_def else "false"}" '
            f'tabindex="{"0" if is_def else "-1"}" data-env-id="{esc(eid)}">{esc(env["tab_label"])}</button>'
        )

        # Optional Quota Funnel (Codespaces)
        funnel_html = ""
        if "quota_funnel" in env:
            qf = env["quota_funnel"]
            fsteps = []
            for st in qf["steps"]:
                fsteps.append(
                    f'<div class="funnel-step">'
                    f'<span class="funnel-num">{esc(st["num"])}</span>'
                    f'<h4>{esc(st["title"])}</h4>'
                    f'<p>{esc(st["detail"])}</p>'
                    f'<a href="{esc(st["link_url"])}" target="_blank" rel="noopener noreferrer">{esc(st["link_label"])} &#8599;</a>'
                    f'</div>'
                )
            chk_items = "".join(f'<li>{esc(c)}</li>' for c in env.get("quota_checklist", []))
            slot_id = env.get("screenshot_slot_id", "SS-01")
            diag_src = ss_src(slot_id)
            funnel_html = (
                f'<div class="funnel-box">'
                f'<h3>{esc(qf["title"])}</h3>'
                f'<div class="funnel-grid">{"".join(fsteps)}</div>'
                f'</div>'
                f'<div class="diagram-frame" data-screenshot-slot="{esc(slot_id)}">'
                f'<img src="{diag_src}" alt="Student GitHub Education Quota Funnel visual guide">'
                f'<div class="diagram-caption">Visual summary ({esc(slot_id)}): Keep your fork/template in your own personal GitHub account so every Codespace and Actions job runs on your individual free quota.</div>'
                f'</div>'
                f'<div class="callout callout-gold">'
                f'<h4 class="callout-title">Don\'t Burn Your Quota! Quick Checklist</h4>'
                f'<ul class="checklist">{chk_items}</ul>'
                f'</div>'
            )

        steps_html = []
        for st in env["steps"]:
            code_counter += 1
            cid = f"code-block-{code_counter}"
            steps_html.append(
                f'<div class="step-block">'
                f'<h4>{esc(st["title"])}</h4>'
                f'<p class="step-note">{esc(st["note"])}</p>'
                f'<div class="code-wrap">'
                f'<div class="code-toolbar"><span>Shell / Script</span>'
                f'<button type="button" class="copy-btn" data-copy-target="{cid}" aria-label="Copy command">Copy</button>'
                f'</div>'
                f'<pre><code id="{cid}">{esc(st["code"])}</code></pre>'
                f'</div>'
                f'</div>'
            )

        vid_html = ""
        vsid = env.get("video_slot_id")
        if vsid and vsid in videos:
            vid_html = f'<div style="margin-top:20px;">{render_video_slot(videos[vsid])}</div>'

        badge_map = {"gold": "badge-gold", "maroon": "badge-maroon", "slate": "badge-sky"}
        bcls = badge_map.get(env.get("badge_tone", "maroon"), "badge-maroon")

        env_panels.append(
            f'<div role="tabpanel" tabindex="0" class="env-panel" id="panel-{esc(eid)}" aria-labelledby="tab-{esc(eid)}" '
            f'data-env-panel="{esc(eid)}"{"" if is_def else " hidden"}>'
            f'<div class="env-header">'
            f'<div><span class="badge {bcls}">{esc(env["badge"])}</span>'
            f'<h3 style="margin:8px 0 4px;font-size:1.3rem;">{esc(env["tab_label"])}</h3>'
            f'<div style="font-size:0.86rem;color:var(--text-muted);font-weight:600;">Target Audience: {esc(env["audience"])}</div></div>'
            f'<a class="btn btn-outline btn-sm" href="#env={esc(eid)}">Permalink #env={esc(eid)}</a>'
            f'</div>'
            f'<p style="margin:0 0 16px;font-size:0.96rem;">{esc(env["summary"])}</p>'
            f'{funnel_html}'
            f'{"".join(steps_html)}'
            f'<div class="callout"><h4 class="callout-title">Important Environment Boundary</h4><p>{esc(env["caveat"])}</p></div>'
            f'{vid_html}'
            f'</div>'
        )

    # Student Hub & Course Preview Selector
    portal = courses_data["portal"]
    def_course = courses_data.get("default_course", "chem312l")
    course_options = []
    course_pills = []
    course_panels = []

    for c in courses_data["courses"]:
        cid = c["id"]
        is_def = cid == def_course
        sel_attr = " selected" if is_def else ""
        course_options.append(f'<option value="{esc(cid)}"{sel_attr}>{esc(c["code"])} &mdash; {esc(c["title"])}</option>')
        course_pills.append(
            f'<button type="button" class="pill-btn{" active" if is_def else ""}" '
            f'data-course-pill="{esc(cid)}" aria-pressed="{"true" if is_def else "false"}">{esc(c["code"])}</button>'
        )

        chk = "".join(f'<li>{esc(item)}</li>' for item in c["checklist"])
        links = "".join(
            f'<a class="btn {"btn-primary" if lk.get("primary") else "btn-outline"} btn-sm" '
            f'href="{esc(lk["url"])}" target="_blank" rel="noopener noreferrer">{esc(lk["label"])} &#8599;</a>'
            for lk in c["links"]
        )
        shots = []
        for sh in c["screenshots"]:
            sid = sh.get("screenshot_slot_id")
            dsrc = ss_src(sid) if sid else esc(asset_url(f'diagrams/{sh["diagram"]}.svg'))
            shots.append(
                f'<figure class="figure-card" style="margin:0;" data-screenshot-slot="{esc(sid or "")}">'
                f'<img src="{dsrc}" alt="{esc(sh["title"])}">'
                f'<figcaption class="figure-body">'
                f'<strong style="font-size:0.95rem;">{esc(sh["title"])}</strong>'
                f'<span class="card-text" style="font-size:0.84rem;">{esc(sh["caption"])}</span>'
                f'</figcaption></figure>'
            )

        cvid_html = ""
        cvid = c.get("video_slot_id")
        if cvid and cvid in videos:
            cvid_html = render_video_slot(videos[cvid])

        course_panels.append(
            f'<div class="card" data-course-panel="{esc(cid)}"{"" if is_def else " hidden"} style="padding:24px;gap:18px;">'
            f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;">'
            f'<div><span class="badge badge-maroon">{esc(c["track_badge"])}</span>'
            f'<h3 style="margin:8px 0 4px;font-size:1.35rem;">{esc(c["code"])} &mdash; {esc(c["title"])}</h3></div>'
            f'<div class="lock-banner" role="note">&#128274; {esc(portal["security_badge"])}</div>'
            f'</div>'
            f'<p style="margin:0;font-size:0.96rem;color:var(--slate-700);">{esc(c["summary"])}</p>'
            f'<div class="callout callout-gold" style="margin:0;"><h4 class="callout-title">Repository &amp; Workflow Rule</h4><p>{esc(c["repo_rule"])}</p></div>'
            f'<div><h4 style="margin:0 0 10px;font-size:1.02rem;">Public Onboarding Checklist</h4><ol class="checklist">{chk}</ol></div>'
            f'<div><h4 style="margin:0 0 10px;font-size:1.02rem;">Verified Onboarding Links</h4>'
            f'<div style="display:flex;flex-wrap:wrap;gap:10px;">{links}</div></div>'
            f'<div class="grid-2">{"".join(shots)}</div>'
            f'{cvid_html}'
            f'</div>'
        )

    n_pub_p1 = sum(1 for r in repos_data["repositories"] if str(r.get("status", "")).lower() == "public")
    n_pend_p1 = len(repos_data["repositories"]) - n_pub_p1
    p1_repo_metric = f"{n_pub_p1} Public Repos" if n_pend_p1 == 0 else f"{n_pub_p1} Public + {n_pend_p1} Audit"
    p1_diagram_caption = (
        f"All {n_pub_p1} live public ProfJJK-CoChem repositories run 100% open-source engines under Apache-2.0 "
        f"(including CoChem-SEED and CoChem-NODE), while optional ORCA/CFOUR adapters remain private BYO-licensed integrations (SS-03)."
        if n_pend_p1 == 0
        else f"All {n_pub_p1} live public ProfJJK-CoChem repositories run 100% open-source engines under Apache-2.0 ({n_pend_p1} module(s) pending release audit; SS-03)."
    )

    body = f'''
<section class="hero">
  <img src="{hero_bg}" alt="" class="hero-bg-img" aria-hidden="true">
  <div class="hero-overlay" aria-hidden="true"></div>
  <div class="container hero-content">
    <div class="hero-eyebrow">ProfJJK-CoChem · Open-Engine Computational Chemistry</div>
    <h1>CoChem Ecosystem, 5-Environment Job Guides &amp; CU Student Hub</h1>
    <p class="hero-lead">Modular, reproducible quantum chemistry built around <strong>CoChem-BASE</strong> and {n_pub_p1 - 1} specialized open-source modules. Launch calculations in your browser with GitHub Codespaces &amp; Actions, or deploy natively on WSL2, Linux, HPC SLURM, and macOS.</p>
    <div class="hero-actions">
      <a class="btn btn-gold" href="#environments">Jump to 5-Environment Setup &darr;</a>
      <a class="btn btn-outline-light" href="#student-hub">CU Student Portal &amp; Courses &darr;</a>
      <a class="btn btn-outline-light" href="https://github.com/ProfJJK-CoChem/CoChem-BASE" target="_blank" rel="noopener noreferrer">ProfJJK-CoChem/CoChem-BASE &#8599;</a>
    </div>
    <div class="hero-metrics">
      <div class="hero-metric"><div class="hero-metric-val">CoChem-BASE</div><div class="hero-metric-lbl">Port 8866 Voilà UI · PySCF 2.14.0 · xTB · CREST 3.0.2</div></div>
      <div class="hero-metric"><div class="hero-metric-val">~12.85 min / &lt;5 s</div><div class="hero-metric-lbl">Measured Codespace cold boot vs. sentinel warm resume</div></div>
      <div class="hero-metric"><div class="hero-metric-val">{esc(p1_repo_metric)}</div><div class="hero-metric-lbl">Zero proprietary binaries redistributed · BYO licensed boundary</div></div>
      <div class="hero-metric"><div class="hero-metric-val">AES-256 Portal</div><div class="hero-metric-lbl">Magic-QR / 43-char Key sign-in · Zero private URLs leaked</div></div>
    </div>
  </div>
</section>

<section class="section" id="ecosystem">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Architecture &amp; Public Repositories</div>
      <h2 class="section-title">Modular CoChem Architecture</h2>
      <p class="section-desc">Start with <strong>CoChem-BASE</strong> and compose specialized open-source packages for conformational search, MLFF quenching, rotational spectroscopy, CBS benchmarking, kinetics, and cryptographic provenance.</p>
    </div>

    <div class="diagram-frame" data-screenshot-slot="SS-03">
      <img src="{arch_src}" alt="CoChem Modular Quantum Chemistry Ecosystem Architecture Diagram">
      <div class="diagram-caption">{esc(p1_diagram_caption)}</div>
    </div>

    <div class="filter-bar" data-repo-filter-bar role="group" aria-label="Filter CoChem repositories by category">
      {"".join(repo_pills)}
      <span data-repo-count style="margin-left:auto;font-size:0.84rem;font-weight:700;color:var(--text-muted);">Showing {len(repos_data["repositories"])} of {len(repos_data["repositories"])} repositories</span>
    </div>

    <div class="grid-3">
      {"".join(repo_cards)}
    </div>

    <div class="callout" style="margin-top:26px;">
      <h3 class="callout-title">{esc(byo["title"])}</h3>
      <p>{esc(byo["summary"])}</p>
    </div>
  </div>
</section>

<section class="section section-alt" id="environments">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Interactive Setup &amp; Job Launch Guides</div>
      <h2 class="section-title">5-Environment Switcher (Bookmarkable &amp; 1-Click Copy)</h2>
      <p class="section-desc">Choose your environment below (bookmarkable via <code>#env=codespaces</code>, <code>#env=wsl</code>, <code>#env=linux</code>, <code>#env=hpc</code>, or <code>#env=macos</code>). Every command block includes a working 1-click Copy button.</p>
    </div>

    <div class="env-tablist" role="tablist" aria-label="Execution environments" data-env-tablist>
      {"".join(env_tabs)}
    </div>

    {"".join(env_panels)}
  </div>
</section>

<section class="section" id="student-hub">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Cumberland University Student-Only Hub</div>
      <h2 class="section-title">CU Chemistry Portal &amp; Interactive Course Launchpad</h2>
      <p class="section-desc">Select your Cumberland University course to inspect your public checklist, GitHub Education onboarding links, visual dashboard guides, and privacy-enhanced video walkthrough slots.</p>
    </div>

    <div class="portal-banner">
      <div>
        <span class="badge badge-gold">No Google SSO Needed for @students.cumberland.edu</span>
        <h3>{esc(portal["title"])}</h3>
        <p>{esc(portal["auth_summary"])}</p>
      </div>
      <div style="display:flex;flex-direction:column;gap:10px;min-width:230px;">
        <a class="btn btn-gold" href="{esc(portal["url"])}" target="_blank" rel="noopener noreferrer">Open CU Student Portal &#8599;</a>
        <a class="btn btn-outline-light btn-sm" href="{esc(portal["canvas_url"])}" target="_blank" rel="noopener noreferrer">Cumberland Canvas Login &#8599;</a>
      </div>
    </div>

    <div class="course-controls">
      <div class="filter-bar" style="margin:0;" role="group" aria-label="Course selector pills">
        {"".join(course_pills)}
      </div>
      <label style="display:flex;align-items:center;gap:8px;font-weight:700;font-size:0.88rem;">
        <span>Course:</span>
        <select class="course-select" data-course-select aria-label="Select Cumberland University course">
          {"".join(course_options)}
        </select>
      </label>
    </div>

    {"".join(course_panels)}

    <figure class="figure-card" style="margin:24px 0 0;">
      <img src="{roadmap_src}" alt="16-week semester visual roadmap for Cumberland University CURE and Directed Research">
      <figcaption class="figure-body">
        <strong>16-Week Semester Milestone Roadmap (CHEM 312L CURE &amp; CHEM 490CDR)</strong>
        <span class="card-text">Visual pacing guide from Week 1 GitHub Codespaces onboarding through Week 5/6 Professor Handoff and Week 12–16 CP-FTMW spectroscopy synthesis.</span>
      </figcaption>
    </figure>
  </div>
</section>
'''

    return render_shell(
        title="CoChem Ecosystem, 5-Environment Guides & CU Student Hub · Barely Bound Lab",
        description="Explore the ProfJJK-CoChem open-engine quantum chemistry ecosystem, 5-environment job launch guides, and Cumberland University student course hub.",
        active_page="cochem",
        body_html=body,
        css_tag=css_tag,
        js_tag=js_tag,
        asset_url=asset_url,
        nav_prefix="../" if not embed_mode else "",
        lab_site_url=repos_data["lab_site_url"],
        embed_mode=embed_mode,
    )


def render_page2_mlff_agentic(
    *,
    mlff_data: Dict[str, Any],
    repos_data: Dict[str, Any],
    media_data: Dict[str, Any],
    asset_url: Callable[[str], str],
    screenshot_url: Optional[Callable[[str], str]] = None,
    css_tag: str,
    js_tag: str,
    embed_mode: bool = False,
) -> str:
    def ss_src(slot_id: str) -> str:
        if screenshot_url is not None:
            return esc(screenshot_url(slot_id))
        entry = media_data.get("screenshots", {}).get(slot_id, {})
        return esc(asset_url(entry.get("fallback_diagram", f"diagrams/{slot_id}.svg")))

    hero_bg = esc(asset_url("figures/23_bg_projects_pes_orbital_banner.png"))
    pipe_src = ss_src("SS-05")
    council_src = ss_src("SS-06")
    pipe = mlff_data["mlff_pipeline"]
    videos = media_data["videos"]

    # Pipeline stage cards
    stage_cards = []
    for st in pipe["stages"]:
        stage_cards.append(
            f'<div class="card" style="padding:16px;gap:6px;">'
            f'<span class="badge badge-maroon">Stage {esc(st["step"])}</span>'
            f'<h3 class="card-title" style="font-size:1rem;">{esc(st["name"])}</h3>'
            f'<div class="repo-cli" style="width:fit-content;">{esc(st["script"])}</div>'
            f'<p class="card-text" style="font-size:0.86rem;">{esc(st["detail"])}</p>'
            f'</div>'
        )

    # Benchmark Toggle & Panels
    benches = mlff_data["benchmarks"]
    def_sys = benches["default_system"]
    bench_btns = []
    bench_panels = []

    for sys_id, sys_obj in benches["systems"].items():
        is_def = sys_id == def_sys
        formula_rendered = render_formula(sys_obj["label"])
        bench_btns.append(
            f'<button type="button" class="bench-btn{" active" if is_def else ""}" '
            f'data-bench-toggle="{esc(sys_id)}" aria-pressed="{"true" if is_def else "false"}">'
            f'{formula_rendered}</button>'
        )

        max_mare = max(r["mare_pct"] for r in sys_obj["accuracy_rows"])
        acc_rows_html = []
        for r in sys_obj["accuracy_rows"]:
            pct_w = min(100.0, max(5.0, (r["mare_pct"] / max_mare) * 100.0))
            acc_rows_html.append(
                f'<tr>'
                f'<td><strong>{esc(r["method"])}</strong></td>'
                f'<td>{esc(r["category"])}</td>'
                f'<td style="font-family:var(--font-mono);font-weight:800;">{r["mare_pct"]:.2f}%</td>'
                f'<td><div class="bar-track" aria-hidden="true"><div class="bar-fill {esc(r["highlight"])}" style="width:{pct_w:.1f}%;"></div></div></td>'
                f'<td style="font-family:var(--font-mono);">{esc(r["n_label"])}</td>'
                f'<td>{esc(r["status"])}</td>'
                f'</tr>'
            )

        max_min = max(t["minutes"] for t in sys_obj["timing_rows"])
        time_rows_html = []
        for t in sys_obj["timing_rows"]:
            tw = min(100.0, max(3.5, (t["minutes"] / max_min) * 100.0))
            m_str = f'{t["minutes"]:.1f} min' if t["minutes"] < 10 else f'{t["minutes"]:.0f} min'
            time_rows_html.append(
                f'<tr>'
                f'<td><strong>{esc(t["engine"])}</strong></td>'
                f'<td style="font-family:var(--font-mono);font-weight:800;">{m_str}</td>'
                f'<td><div class="bar-track" aria-hidden="true"><div class="bar-fill time" style="width:{tw:.1f}%;"></div></div></td>'
                f'<td>{esc(t["coverage"])}</td>'
                f'<td>{esc(t["note"])}</td>'
                f'</tr>'
            )

        bench_panels.append(
            f'<div data-bench-panel="{esc(sys_id)}"{"" if is_def else " hidden"}>'
            f'<div style="margin-bottom:16px;">'
            f'<h3 style="margin:0 0 6px;font-size:1.3rem;">{formula_rendered} &mdash; {esc(sys_obj["headline"])}</h3>'
            f'<p style="margin:0;color:var(--text-muted);">{esc(sys_obj["summary"])}</p>'
            f'</div>'
            f'<div class="kpi-strip">'
            f'<div class="kpi-card"><div class="kpi-label">Top MLFF Rotational Parity</div><div class="kpi-value">{esc(sys_obj["best_mlff"])}</div><div class="kpi-sub">Verified against CANDIDATE_CLAIM_LEDGER.csv</div></div>'
            f'<div class="kpi-card"><div class="kpi-label">Fastest Exhaustive Search</div><div class="kpi-value">{esc(sys_obj["fastest_search"])}</div><div class="kpi-sub">Wall-clock conformer sweep anchor</div></div>'
            f'<div class="kpi-card"><div class="kpi-label">Pooled 1st-Order Saddles</div><div class="kpi-value">{esc(sys_obj["pooled_saddles"])}</div><div class="kpi-sub">{esc(sys_obj["pooled_saddles_note"])}</div></div>'
            f'</div>'
            f'<h4 style="margin:18px 0 10px;font-size:1.05rem;">Cross-Model Rotational Constant MARE (%) &amp; Conformer Retention</h4>'
            f'<div class="data-table-wrap"><table class="data-table">'
            f'<thead><tr><th>Method</th><th>Class</th><th>MARE (%)</th><th>Relative Error</th><th>Retained (N)</th><th>Audit Status</th></tr></thead>'
            f'<tbody>{"".join(acc_rows_html)}</tbody></table></div>'
            f'<h4 style="margin:22px 0 10px;font-size:1.05rem;">Conformational Search Wall-Clock Timing Comparison</h4>'
            f'<div class="data-table-wrap"><table class="data-table">'
            f'<thead><tr><th>Search Protocol</th><th>Wall Time</th><th>Relative Cost</th><th>Coverage</th><th>Notes</th></tr></thead>'
            f'<tbody>{"".join(time_rows_html)}</tbody></table></div>'
            f'</div>'
        )

    # Curated Figure Gallery
    fig_cards = []
    for fig in mlff_data["curated_figures"]:
        fsrc = esc(asset_url(f'figures/{fig["file"]}'))
        fig_cards.append(
            f'<article class="figure-card">'
            f'<button type="button" class="figure-thumb-btn" data-zoom-trigger '
            f'data-zoom-title="{esc(fig["title"])}" '
            f'data-zoom-system="{esc(fig["system"])}" data-zoom-caption="{esc(fig["caption"])}" '
            f'aria-label="Zoom figure: {esc(fig["title"])}">'
            f'<img src="{fsrc}" alt="{esc(fig["title"])}" loading="lazy">'
            f'<span class="zoom-pill">&#128269; Click to Zoom</span>'
            f'</button>'
            f'<div class="figure-body">'
            f'<span class="badge badge-maroon">{esc(fig["system"])}</span>'
            f'<h3 class="card-title" style="font-size:1rem;">{esc(fig["title"])}</h3>'
            f'<p class="card-text" style="font-size:0.84rem;">{esc(fig["caption"])}</p>'
            f'</div>'
            f'</article>'
        )

    # Guardrails
    guard_cards = "".join(
        f'<div class="card" style="padding:16px;gap:6px;border-left:4px solid var(--cu-maroon);">'
        f'<h4 style="margin:0;font-size:0.98rem;color:var(--cu-maroon);">{esc(g["title"])}</h4>'
        f'<p class="card-text" style="font-size:0.88rem;">{esc(g["detail"])}</p>'
        f'</div>'
        for g in mlff_data["guardrails"]
    )

    repo_links_html = "".join(
        f'<a class="btn btn-outline btn-sm" href="{esc(r["url"])}" target="_blank" rel="noopener noreferrer">{esc(r["name"])} &#8599;</a>'
        for r in pipe["related_repos"]
    )

    # Agentic Engineering Section
    ag = mlff_data["agentic_section"]
    ag_pills = []
    for i, cat in enumerate(ag["categories"]):
        ag_pills.append(
            f'<button type="button" class="pill-btn{" active" if i == 0 else ""}" '
            f'data-agentic-filter="{esc(cat)}" aria-pressed="{"true" if i == 0 else "false"}">{esc(cat)}</button>'
        )

    case_cards = []
    for cs in ag["case_studies"]:
        bcls = "badge-public" if cs["badge_tone"] == "public" else "badge-pending"
        rlinks = "".join(
            f'<a class="btn btn-outline btn-sm" href="{esc(rl["url"])}" target="_blank" rel="noopener noreferrer">{esc(rl["label"])} &#8599;</a>'
            for rl in cs["repo_links"]
        )
        rblock = (
            f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:6px;">{rlinks}</div>'
            if rlinks
            else '<div style="margin-top:auto;padding-top:6px;font-size:0.8rem;color:var(--amber-dark);font-weight:700;">Sanitized open-source companion template queued for public release (zero PII / zero credentials).</div>'
        )
        case_cards.append(
            f'<article class="card card-interactive" data-agentic-card data-agentic-category="{esc(cs["category"])}">'
            f'<div class="repo-meta-row">'
            f'<span class="badge badge-sky">{esc(cs["category"])}</span>'
            f'<span class="badge {bcls}">{esc(cs["badge"])}</span>'
            f'</div>'
            f'<h3 class="card-title">{esc(cs["title"])}</h3>'
            f'<div class="case-phase"><div class="case-phase-label">Problem</div>{esc(cs["problem"])}</div>'
            f'<div class="case-phase"><div class="case-phase-label">Architecture</div>{esc(cs["agentic_pattern"])}</div>'
            f'<div class="case-phase" style="background:var(--emerald-bg);border:1px solid var(--emerald-border);"><div class="case-phase-label" style="color:var(--emerald-dark);">Reproducibility &amp; Validation</div>{esc(cs["verification_gate"])}</div>'
            f'{rblock}'
            f'</article>'
        )

    rules_html = "".join(
        f'<div class="rule-card">'
        f'<div class="rule-code">{esc(rl["code"])}</div>'
        f'<h3>{esc(rl["title"])}</h3>'
        f'<p>{esc(rl["detail"])}</p>'
        f'</div>'
        for rl in ag["rules"]
    )

    mlff_video_html = render_video_slot(videos["VID-MLFF-01"]) if "VID-MLFF-01" in videos else ""

    body = f'''
<section class="hero">
  <img src="{hero_bg}" alt="" class="hero-bg-img" aria-hidden="true">
  <div class="hero-overlay" aria-hidden="true"></div>
  <div class="container hero-content">
    <div class="hero-eyebrow">Computational Chemistry Research · Barely Bound Lab</div>
    <h1>MLFF Jiggle-Quench &amp; Reproducible Quantum Chemistry</h1>
    <p class="hero-lead">Verified conformational discovery benchmarks comparing foundation machine-learning force fields (<strong>MACE-OMOL</strong>, <strong>OrbMol-v2</strong>) against <strong>CREST</strong> and <strong>ORCA GOAT</strong> on weakly bound complexes, backed by the modular open-engine CoChem software architecture.</p>
    <div class="hero-actions">
      <a class="btn btn-gold" href="#mlff-benchmarks">Interactive Benchmark Explorer &darr;</a>
      <a class="btn btn-outline-light" href="#figure-gallery">Curated Parity Figures &darr;</a>
      <a class="btn btn-outline-light" href="#agentic-engineering">CoChem Software Architecture &darr;</a>
    </div>
    <div class="hero-metrics">
      <div class="hero-metric"><div class="hero-metric-val">0.95% MARE</div><div class="hero-metric-lbl">OrbMol-v2 on HCOOH&middot;&middot;&middot;H<sub>2</sub>S (N=7, 1 collapsed)</div></div>
      <div class="hero-metric"><div class="hero-metric-val">1.05% MARE</div><div class="hero-metric-lbl">MACE-OMOL on HCOOH&middot;&middot;&middot;N<sub>2</sub>O (11/11 DFT-distinct)</div></div>
      <div class="hero-metric"><div class="hero-metric-val">28 &amp; 119*</div><div class="hero-metric-lbl">Pooled 1st-order saddles filtered by n_imag == 0 gate</div></div>
      <div class="hero-metric"><div class="hero-metric-val">2.4–4.0 min</div><div class="hero-metric-lbl">CREST exhaustive search vs. 228–412 min global sweeps</div></div>
    </div>
  </div>
</section>

<section class="section" id="mlff-pipeline">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Section A · MLFF Jiggle-Quench Discovery</div>
      <h2 class="section-title">{esc(pipe["title"])}</h2>
      <p class="section-desc">{esc(pipe["subtitle"])}</p>
    </div>

    <div class="diagram-frame" data-screenshot-slot="SS-05">
      <img src="{pipe_src}" alt="Six-stage MLFF Jiggle-Quench Conformational Discovery Pipeline">
      <div class="diagram-caption">Pipeline connects CoChem-TOPOS (Wiggle &amp; Crusher), CoChem-TORQ (MLFF Quench &amp; Saddle Gate), and quantum refinement into CP-FTMW spectroscopy (SS-05).</div>
    </div>

    <div class="grid-3" style="margin-top:18px;">
      {"".join(stage_cards)}
    </div>

    <div style="margin-top:20px;display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
      <strong style="font-size:0.9rem;">Public Open-Source Repositories Powering This Pipeline:</strong>
      {repo_links_html}
    </div>
  </div>
</section>

<section class="section section-alt" id="mlff-benchmarks">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Claim-Ledger Verified Telemetry</div>
      <h2 class="section-title">Interactive Verified Benchmark Explorer</h2>
      <p class="section-desc">Toggle between <strong>HCOOH&middot;&middot;&middot;H<sub>2</sub>S</strong> and <strong>HCOOH&middot;&middot;&middot;N<sub>2</sub>O</strong> to compare exact rotational-constant MARE (%), conformer retention, wall-clock sweep times, and filtered saddle counts directly from <code>CANDIDATE_CLAIM_LEDGER.csv</code>.</p>
    </div>

    <div class="bench-toggle-bar" role="group" aria-label="Select molecular complex benchmark">
      {"".join(bench_btns)}
    </div>

    {"".join(bench_panels)}

    <div style="margin-top:26px;">
      <h3 style="margin:0 0 12px;font-size:1.15rem;">Scientific Claim Guardrails &amp; Honest Limitations</h3>
      <div class="grid-2">
        {guard_cards}
      </div>
    </div>
  </div>
</section>

<section class="section" id="figure-gallery">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Curated Research Figures</div>
      <h2 class="section-title">Interactive Click-to-Zoom Parity &amp; Timing Gallery</h2>
      <p class="section-desc">Click any figure to inspect full-resolution plots with verified claim-guardrail captions. Use Left/Right arrows or Escape inside the lightbox.</p>
    </div>

    <div class="grid-3">
      {"".join(fig_cards)}
    </div>

    <div style="margin-top:24px;">
      {mlff_video_html}
    </div>
  </div>
</section>

<section class="section section-alt" id="agentic-engineering">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Section B · Reproducible Scientific Software</div>
      <h2 class="section-title">Open-Engine Computational Chemistry in Practice</h2>
      <p class="section-desc">Each public CoChem package targets a focused scientific stage—linking conformational search, harmonic stationary-point screening, quantum refinement, and SHA-256 FactLedger provenance for CP-FTMW spectroscopy.</p>
    </div>

    <div class="diagram-frame" data-screenshot-slot="SS-06">
      <img src="{council_src}" alt="CoChem Reproducible Computational Chemistry and FactLedger Provenance Diagram">
      <div class="diagram-caption">Every computational campaign moves from starting geometries through modular open engines, Hessian &amp; Guard G7 checks, and SHA-256 FactLedger verification into spectroscopic benchmarks.</div>
    </div>

    <div class="filter-bar" data-agentic-filter-bar role="group" aria-label="Filter computational chemistry software studies">
      {"".join(ag_pills)}
    </div>

    <div class="case-grid">
      {"".join(case_cards)}
    </div>
  </div>
</section>

<section class="section section-dark" id="engineering-rules">
  <div class="container">
    <div class="section-header">
      <div class="section-kicker">Scientific Reproducibility</div>
      <h2 class="section-title">Research Software Principles</h2>
      <p class="section-desc">Standards enforced across every computational chemistry module and spectroscopic benchmark in the Barely Bound Lab.</p>
    </div>
    <div class="rules-strip">
      {rules_html}
    </div>
  </div>
</section>

<div id="figure-lightbox" class="lightbox" role="dialog" aria-modal="true" aria-labelledby="lb-title" hidden>
  <div class="lightbox-dialog">
    <div class="lightbox-top">
      <div>
        <span class="badge badge-gold" data-lb-system></span>
        <h3 id="lb-title" data-lb-title style="margin:6px 0 0;font-size:1.15rem;color:#FFFFFF;"></h3>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn btn-outline-light btn-sm" data-lb-prev aria-label="Previous figure">&larr; Prev</button>
        <button type="button" class="btn btn-outline-light btn-sm" data-lb-next aria-label="Next figure">Next &rarr;</button>
        <button type="button" class="btn btn-gold btn-sm" data-lb-close aria-label="Close figure viewer">Close &times;</button>
      </div>
    </div>
    <img src="" alt="" class="lightbox-img" data-lb-img>
    <p data-lb-caption style="margin:0;color:#CBD5E1;font-size:0.92rem;line-height:1.55;"></p>
  </div>
</div>
'''

    return render_shell(
        title="MLFF Jiggle-Quench & Reproducible Quantum Chemistry · Barely Bound Lab",
        description="Verified MACE-OMOL, OrbMol-v2, CREST, and ORCA GOAT benchmarks on HCOOH···H2S and HCOOH···N2O backed by the open-engine CoChem ecosystem.",
        active_page="mlff",
        body_html=body,
        css_tag=css_tag,
        js_tag=js_tag,
        asset_url=asset_url,
        nav_prefix="../" if not embed_mode else "",
        lab_site_url=repos_data["lab_site_url"],
        embed_mode=embed_mode,
    )
