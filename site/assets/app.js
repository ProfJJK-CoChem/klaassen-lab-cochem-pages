/* CoChem & Barely Bound Lab Interactive Controller (Zero External Dependencies) */
(function () {
  "use strict";

  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }
  function qsa(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  /* 1. Working 1-Click Copy for Every Code Block (Honest Success/Failure Reporting) */
  function initCopyButtons() {
    var buttons = qsa("[data-copy-target]");
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var targetId = btn.getAttribute("data-copy-target");
        var codeEl = document.getElementById(targetId);
        if (!codeEl) return;
        var text = codeEl.textContent || "";

        function announce(msg) {
          var live = document.getElementById("a11y-live");
          if (live) live.textContent = msg;
        }

        function showState(label, cls, liveMsg, delayMs) {
          var orig = btn.getAttribute("data-orig-label") || "Copy";
          btn.setAttribute("data-orig-label", orig);
          btn.classList.remove("copied", "copy-failed");
          btn.textContent = label;
          btn.classList.add(cls);
          btn.setAttribute("aria-label", liveMsg);
          announce(liveMsg);
          window.setTimeout(function () {
            btn.textContent = orig;
            btn.classList.remove("copied", "copy-failed");
            btn.setAttribute("aria-label", orig);
          }, delayMs);
        }

        function markCopied() {
          showState("Copied!", "copied", "Command copied to clipboard.", 1800);
        }

        function markFailed() {
          showState("Copy failed \u2014 select manually", "copy-failed", "Copy failed. Please select and copy the command manually.", 2600);
        }

        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(markCopied).catch(function () {
            fallbackCopy(text, markCopied, markFailed);
          });
        } else {
          fallbackCopy(text, markCopied, markFailed);
        }
      });
    });
  }

  function fallbackCopy(text, onOk, onFail) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try {
      ok = document.execCommand("copy") === true;
    } catch (e) {
      ok = false;
    }
    document.body.removeChild(ta);
    if (ok) {
      onOk();
    } else {
      onFail();
    }
  }

  /* 2. Accessible 5-Environment ARIA Tabs with #env=<id> Hash Bookmarking */
  function initEnvironmentTabs() {
    var tablist = qs("[data-env-tablist]");
    if (!tablist) return;
    var tabs = qsa('[role="tab"]', tablist);
    var panels = qsa('[role="tabpanel"][data-env-panel]');

    function activateEnv(envId, updateHash) {
      var matched = false;
      tabs.forEach(function (tab) {
        var id = tab.getAttribute("data-env-id");
        var isMatch = id === envId;
        if (isMatch) matched = true;
        tab.setAttribute("aria-selected", isMatch ? "true" : "false");
        tab.setAttribute("tabindex", isMatch ? "0" : "-1");
      });
      if (!matched && tabs.length) {
        envId = tabs[0].getAttribute("data-env-id");
        tabs[0].setAttribute("aria-selected", "true");
        tabs[0].setAttribute("tabindex", "0");
      }
      panels.forEach(function (panel) {
        var pid = panel.getAttribute("data-env-panel");
        panel.hidden = pid !== envId;
      });
      if (updateHash && window.history && window.history.replaceState) {
        try {
          window.history.replaceState(null, "", "#env=" + encodeURIComponent(envId));
        } catch (e) {
          /* sandboxed iframe may block history.replaceState */
        }
      }
    }

    tabs.forEach(function (tab, idx) {
      tab.addEventListener("click", function () {
        activateEnv(tab.getAttribute("data-env-id"), true);
      });
      tab.addEventListener("keydown", function (ev) {
        var nextIdx = idx;
        if (ev.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
        else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
        else if (ev.key === "Home") nextIdx = 0;
        else if (ev.key === "End") nextIdx = tabs.length - 1;
        else return;
        ev.preventDefault();
        tabs[nextIdx].focus();
        activateEnv(tabs[nextIdx].getAttribute("data-env-id"), true);
      });
    });

    function readEnvFromHash(shouldScroll) {
      var hash = window.location.hash || "";
      var m = hash.match(/^#env=([a-z0-9_-]+)$/i);
      if (m && m[1]) {
        activateEnv(m[1].toLowerCase(), false);
        var section = document.getElementById("environments") || tablist;
        if (shouldScroll && section && section.scrollIntoView) {
          section.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
      /* Non-env hashes (e.g. #student-hub, #ecosystem) preserve active tab untouched */
    }

    readEnvFromHash(true);
    window.addEventListener("hashchange", function () {
      readEnvFromHash(true);
    });
  }

  /* 3. Filterable Repository Cards (Page 1) */
  function initRepoFilters() {
    var bar = qs("[data-repo-filter-bar]");
    if (!bar) return;
    var buttons = qsa("[data-repo-filter]", bar);
    var cards = qsa("[data-repo-card]");
    var countEl = qs("[data-repo-count]");

    function applyFilter(cat) {
      var visible = 0;
      buttons.forEach(function (b) {
        var active = b.getAttribute("data-repo-filter") === cat;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
      });
      cards.forEach(function (card) {
        var cardCat = card.getAttribute("data-repo-category");
        var show = cat === "All" || cardCat === cat;
        card.hidden = !show;
        if (show) visible += 1;
      });
      if (countEl) {
        countEl.textContent = "Showing " + visible + " of " + cards.length + " repositories";
      }
    }

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        applyFilter(btn.getAttribute("data-repo-filter"));
      });
    });
  }

  /* 4. Interactive Course Preview Selector (Page 1) */
  function initCourseSelector() {
    var selectEl = qs("[data-course-select]");
    var pills = qsa("[data-course-pill]");
    var panels = qsa("[data-course-panel]");
    if (!panels.length) return;

    function showCourse(courseId) {
      if (selectEl) selectEl.value = courseId;
      pills.forEach(function (p) {
        var active = p.getAttribute("data-course-pill") === courseId;
        p.classList.toggle("active", active);
        p.setAttribute("aria-pressed", active ? "true" : "false");
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.getAttribute("data-course-panel") !== courseId;
      });
    }

    if (selectEl) {
      selectEl.addEventListener("change", function () {
        showCourse(selectEl.value);
      });
    }
    pills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        showCourse(pill.getAttribute("data-course-pill"));
      });
    });
  }

  /* 5. Interactive MLFF Benchmark Explorer (Page 2) */
  function initBenchmarkExplorer() {
    var buttons = qsa("[data-bench-toggle]");
    var panels = qsa("[data-bench-panel]");
    if (!buttons.length || !panels.length) return;

    function activateSys(sysId) {
      buttons.forEach(function (b) {
        var active = b.getAttribute("data-bench-toggle") === sysId;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
      });
      panels.forEach(function (p) {
        p.hidden = p.getAttribute("data-bench-panel") !== sysId;
      });
    }

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activateSys(btn.getAttribute("data-bench-toggle"));
      });
    });
  }

  /* 6. Interactive Click-to-Zoom Figure Lightbox (With Keyboard Focus Trap) */
  function initFigureLightbox() {
    var lightbox = document.getElementById("figure-lightbox");
    if (!lightbox) return;
    var dialog = qs(".lightbox-dialog", lightbox) || lightbox;
    var triggers = qsa("[data-zoom-trigger]");
    var imgEl = qs("[data-lb-img]", lightbox);
    var titleEl = qs("[data-lb-title]", lightbox);
    var sysEl = qs("[data-lb-system]", lightbox);
    var capEl = qs("[data-lb-caption]", lightbox);
    var closeBtn = qs("[data-lb-close]", lightbox);
    var prevBtn = qs("[data-lb-prev]", lightbox);
    var nextBtn = qs("[data-lb-next]", lightbox);
    var currentIndex = 0;
    var lastFocused = null;

    function getFocusable() {
      return qsa('button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])', dialog)
        .filter(function (el) { return !el.hidden; });
    }

    function renderAt(idx) {
      if (!triggers.length) return;
      currentIndex = (idx + triggers.length) % triggers.length;
      var t = triggers[currentIndex];
      var thumb = qs("img", t);
      imgEl.src = t.getAttribute("data-zoom-src") || (thumb ? thumb.getAttribute("src") : "");
      imgEl.alt = t.getAttribute("data-zoom-title") || "Curated scientific figure";
      titleEl.textContent = t.getAttribute("data-zoom-title") || "";
      sysEl.textContent = t.getAttribute("data-zoom-system") || "";
      capEl.textContent = t.getAttribute("data-zoom-caption") || "";
    }

    function openAt(idx, opener) {
      lastFocused = opener || document.activeElement;
      renderAt(idx);
      lightbox.hidden = false;
      document.body.style.overflow = "hidden";
      if (closeBtn) closeBtn.focus();
    }

    function closeLb() {
      lightbox.hidden = true;
      document.body.style.overflow = "";
      if (lastFocused && lastFocused.focus) lastFocused.focus();
    }

    triggers.forEach(function (tr, i) {
      tr.addEventListener("click", function () {
        openAt(i, tr);
      });
    });

    if (closeBtn) closeBtn.addEventListener("click", closeLb);
    if (prevBtn) prevBtn.addEventListener("click", function () { renderAt(currentIndex - 1); });
    if (nextBtn) nextBtn.addEventListener("click", function () { renderAt(currentIndex + 1); });

    lightbox.addEventListener("click", function (ev) {
      if (ev.target === lightbox) closeLb();
    });

    document.addEventListener("keydown", function (ev) {
      if (lightbox.hidden) return;
      if (ev.key === "Escape") {
        ev.preventDefault();
        closeLb();
      } else if (ev.key === "ArrowLeft") {
        renderAt(currentIndex - 1);
      } else if (ev.key === "ArrowRight") {
        renderAt(currentIndex + 1);
      } else if (ev.key === "Tab") {
        var focusables = getFocusable();
        if (!focusables.length) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (ev.shiftKey) {
          if (document.activeElement === first || !dialog.contains(document.activeElement)) {
            ev.preventDefault();
            last.focus();
          }
        } else {
          if (document.activeElement === last || !dialog.contains(document.activeElement)) {
            ev.preventDefault();
            first.focus();
          }
        }
      }
    });
  }

  /* 7. Interactive Agentic Case-Study Category Filter (Page 2) */
  function initAgenticFilters() {
    var bar = qs("[data-agentic-filter-bar]");
    if (!bar) return;
    var buttons = qsa("[data-agentic-filter]", bar);
    var cards = qsa("[data-agentic-card]");

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-agentic-filter");
        buttons.forEach(function (b) {
          var active = b === btn;
          b.classList.toggle("active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
        cards.forEach(function (card) {
          var c = card.getAttribute("data-agentic-category");
          card.hidden = !(cat === "All" || c === cat);
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initCopyButtons();
    initEnvironmentTabs();
    initRepoFilters();
    initCourseSelector();
    initBenchmarkExplorer();
    initFigureLightbox();
    initAgenticFilters();
  });
})();
