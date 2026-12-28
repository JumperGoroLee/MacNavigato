/* MacNavigato — logique du site GitHub Pages (i18n FR/EN/AR, aucune dépendance externe). */
(function () {
  "use strict";
  const cfg = window.MACNAVIGATO_CONFIG || {};
  const dicts = window.MACNAVIGATO_I18N || { fr: {} };
  const owner = cfg.owner || "JumperGoroLee";
  const repo = cfg.repo || "MacNavigato";
  const apiLatest = `https://api.github.com/repos/${owner}/${repo}/releases/latest`;
  const releasesUrl = `https://github.com/${owner}/${repo}/releases`;
  const isDownloadPage = location.pathname.endsWith("download.html");

  let lang = "fr";
  try {
    const saved = localStorage.getItem("macnavigato_lang");
    const nav = (navigator.language || "").slice(0, 2);
    lang = saved && dicts[saved] ? saved : (dicts[nav] ? nav : "fr");
  } catch (_) {}

  let lastReleaseState = { status: "loading", data: null };

  function t(key, vars) {
    let s = (dicts[lang] && dicts[lang][key]) || (dicts.fr && dicts.fr[key]) || key;
    if (vars) {
      Object.keys(vars).forEach(k => { s = s.replace(new RegExp(`\\{${k}\\}`, "g"), vars[k]); });
    }
    return s;
  }

  function fmtSize(bytes) {
    if (!bytes) return "—";
    const units = lang === "nl" ? ["bytes", "KB", "MB", "GB"] : ["octets", "Ko", "Mo", "Go"];
    let i = 0, v = bytes;
    while (v >= 1024 && i < units.length - 1) { v /= 1024; i++; }
    return `${v.toFixed(i ? 1 : 0)} ${units[i]}`;
  }

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  const DOC_PATHS = {
    fr: { certificates: "docs/certificats.md", build: "docs/build.md", faq: "docs/faq.md", roadmap: "docs/feuille-de-route.md" },
    en: { certificates: "docs/en/certificates.md", build: "docs/en/build.md", faq: "docs/en/faq.md", roadmap: "docs/en/roadmap.md" },
    nl: { certificates: "docs/nl/certificaten.md", build: "docs/nl/bouwen.md", faq: "docs/nl/faq.md", roadmap: "docs/nl/roadmap.md" },
    ar: { certificates: "docs/ar/certificates.md", build: "docs/ar/build.md", faq: "docs/ar/faq.md", roadmap: "docs/ar/roadmap.md" }
  };

  function applyTranslations() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.title = t(isDownloadPage ? "page_title_download" : "page_title_home");
    document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll("[data-i18n-html]").forEach(el => { el.innerHTML = t(el.dataset.i18nHtml); });
    const base = `https://github.com/${owner}/${repo}/blob/main/`;
    document.querySelectorAll("[data-doc]").forEach(el => {
      const path = (DOC_PATHS[lang] || DOC_PATHS.fr)[el.dataset.doc];
      if (path) el.href = base + path;
    });
    document.querySelectorAll(".lang-switch button[data-lang]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.lang === lang);
      btn.setAttribute("aria-pressed", btn.dataset.lang === lang ? "true" : "false");
    });
  }

  function bindLanguageSwitch() {
    document.querySelectorAll(".lang-switch button[data-lang]").forEach(btn => {
      btn.addEventListener("click", () => {
        lang = btn.dataset.lang;
        try { localStorage.setItem("macnavigato_lang", lang); } catch (_) {}
        applyTranslations();
        showCompatibility();
        renderRelease(lastReleaseState);
      });
    });
  }

  function macOsVersion() {
    const m = navigator.userAgent.match(/Mac OS X (\d+)[_.](\d+)(?:[_.](\d+))?/);
    return m ? `${m[1]}.${m[2]}.${m[3] || "0"}` : null;
  }

  function cmpVersion(a, b) {
    const pa = a.split(".").map(Number), pb = b.split(".").map(Number);
    for (let i = 0; i < 3; i++) {
      const x = pa[i] || 0, y = pb[i] || 0;
      if (x !== y) return x < y ? -1 : 1;
    }
    return 0;
  }

  function showCompatibility() {
    const box = document.getElementById("compat-verdict");
    if (!box) return;
    const v = macOsVersion();
    const min = cfg.minMacos || "10.9.0";
    if (!v) {
      box.className = "verdict warn";
      box.innerHTML = `<span class="dot warn"></span>${t("verdict_unknown")}`;
    } else if (cmpVersion(v, min) < 0) {
      box.className = "verdict err";
      box.innerHTML = `<span class="dot err"></span>${t("verdict_too_old", { v, min })}`;
    } else if (cmpVersion(v, cfg.maxMacosExclusive || "10.15.0") >= 0) {
      box.className = "verdict warn";
      box.innerHTML = `<span class="dot warn"></span>${t("verdict_too_new", { v })}`;
    } else if (cmpVersion(v, cfg.primaryMacos || "10.11.6") === 0) {
      box.className = "verdict ok";
      box.innerHTML = `<span class="dot"></span>${t("verdict_primary", { v })}`;
    } else {
      box.className = "verdict ok";
      box.innerHTML = `<span class="dot"></span>${t("verdict_ok", { v, min })}`;
    }
    setText("detected-os", v || "—");
  }

  async function loadStatus() {
    try {
      const r = await fetch("data-status.json", { cache: "no-cache" });
      if (!r.ok) throw new Error("status");
      const s = await r.json();
      setText("status-crs", s.chrome_root_store_version ? `v${s.chrome_root_store_version} (${s.root_count})` : `${s.root_count}`);
      setText("status-ct", s.ct_log_list_version ? `v${s.ct_log_list_version}` : "—");
      setText("status-date", s.generated_at ? s.generated_at.slice(0, 10) : "—");
      setText("status-manifest", s.manifest_sha256 ? s.manifest_sha256.slice(0, 16) + "…" : "—");
    } catch (_) {
      setText("status-crs", t("status_unavailable"));
    }
  }

  function renderRelease(state) {
    lastReleaseState = state;
    const note = document.getElementById("release-note");
    const primary = document.getElementById("download-primary");
    const button = document.getElementById("hero-download");

    if (state.status === "ok") {
      const { tag, sizeText, sha, url, published } = state.data;
      setText("release-version", tag);
      setText("release-size", sizeText);
      setText("release-sha256", sha || "voir .pkg.sha256");
      setText("release-date", published);
      if (primary) { primary.href = url; primary.textContent = t("dl_see_releases"); primary.setAttribute("aria-disabled", "false"); }
      if (button) { button.href = url; button.textContent = t("hero_download"); button.setAttribute("aria-disabled", "false"); }
      if (note) note.textContent = t("release_note_fmt", { tag, size: sizeText });
    } else if (state.status === "ready") {
      setText("release-version", t("release_none"));
      setText("release-size", "—");
      setText("release-sha256", "—");
      setText("release-date", "—");
      if (note) note.textContent = t("no_pkg");
      if (primary) { primary.href = releasesUrl; primary.textContent = t("dl_see_releases"); }
      if (button) { button.href = releasesUrl; button.textContent = t("dl_see_releases"); }
    } else {
      if (note) note.textContent = t("api_error");
      setText("release-version", t("release_none"));
      if (primary) { primary.href = releasesUrl; primary.textContent = t("dl_see_releases"); }
      if (button) { button.href = releasesUrl; button.textContent = t("dl_see_releases"); }
    }
  }

  async function loadRelease() {
    try {
      const r = await fetch(apiLatest, { headers: { "Accept": "application/vnd.github+json" } });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const rel = await r.json();
      const assets = rel.assets || [];
      const pkg = assets.find(a => a.name.endsWith(".pkg") && !a.name.includes("unsigned"));
      if (!pkg) { renderRelease({ status: "ready", data: null }); return; }
      const shaAsset = assets.find(a => a.name === pkg.name + ".sha256");
      let sha = "";
      if (shaAsset) {
        sha = (await (await fetch(shaAsset.browser_download_url)).text()).trim().split(/\s+/)[0];
      }
      renderRelease({
        status: "ok",
        data: {
          tag: rel.tag_name || rel.name || "latest",
          sizeText: fmtSize(pkg.size),
          sha,
          url: pkg.browser_download_url,
          published: (rel.published_at || "").slice(0, 10)
        }
      });
    } catch (_) {
      renderRelease({ status: "error", data: null });
    }
  }

  function bindCopy() {
    const btn = document.getElementById("copy-sha");
    if (!btn) return;
    btn.addEventListener("click", async () => {
      const sha = (document.getElementById("release-sha256") || {}).textContent || "";
      try {
        await navigator.clipboard.writeText(sha);
        btn.textContent = t("dl_copied");
        setTimeout(() => { btn.textContent = t("dl_copy"); }, 1800);
      } catch (_) {
        btn.textContent = t("dl_select");
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    applyTranslations();
    bindLanguageSwitch();
    showCompatibility();
    loadStatus();
    loadRelease();
    bindCopy();
  });
})();
