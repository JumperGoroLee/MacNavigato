/* MacNavigato — logique du site GitHub Pages (aucune dépendance externe). */
(function () {
  "use strict";
  const cfg = window.MACNAVIGATO_CONFIG || {};
  const owner = cfg.owner || "JumperGoroLee";
  const repo = cfg.repo || "MacNavigato";
  const apiLatest = `https://api.github.com/repos/${owner}/${repo}/releases/latest`;
  const releasesUrl = `https://github.com/${owner}/${repo}/releases`;

  function fmtSize(bytes) {
    if (!bytes) return "—";
    const units = ["octets", "Ko", "Mo", "Go"];
    let i = 0, v = bytes;
    while (v >= 1024 && i < units.length - 1) { v /= 1024; i++; }
    return `${v.toFixed(i ? 1 : 0)} ${units[i]}`;
  }

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function macOsVersion() {
    const ua = navigator.userAgent;
    const m = ua.match(/Mac OS X (\d+)[_.](\d+)(?:[_.](\d+))?/);
    if (!m) return null;
    return `${m[1]}.${m[2]}.${m[3] || "0"}`;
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
    if (!v) {
      box.className = "verdict warn";
      box.innerHTML = "<span class='dot warn'></span>Système non détecté : ce site est destiné aux Macs sous OS X 10.9 – 10.14 (cible principale 10.11.6).";
      return;
    }
    if (cmpVersion(v, cfg.minMacos || "10.9.0") < 0) {
      box.className = "verdict err";
      box.innerHTML = `<span class='dot err'></span>macOS ${v} est antérieur au minimum requis (${cfg.minMacos}).`;
    } else if (cmpVersion(v, cfg.maxMacosExclusive || "10.15.0") >= 0) {
      box.className = "verdict warn";
      box.innerHTML = `<span class='dot warn'></span>macOS ${v} : cette édition est réservée aux Macs legacy (10.9–10.14). Utilisez le Chrome officiel sur 10.15+.`;
    } else if (cmpVersion(v, cfg.primaryMacos || "10.11.6") === 0) {
      box.className = "verdict ok";
      box.innerHTML = `<span class='dot'></span>macOS ${v} détecté : cible principale validée ✅`;
    } else {
      box.className = "verdict ok";
      box.innerHTML = `<span class='dot'></span>macOS ${v} détecté : dans la plage compatible (${cfg.minMacos} – 10.14).`;
    }
    setText("detected-os", v);
  }

  async function loadStatus() {
    try {
      const r = await fetch("data-status.json", { cache: "no-cache" });
      if (!r.ok) throw new Error("status");
      const s = await r.json();
      setText("status-crs", s.chrome_root_store_version ? `v${s.chrome_root_store_version} (${s.root_count} racines)` : `${s.root_count} racines`);
      setText("status-ct", s.ct_log_list_version ? `v${s.ct_log_list_version}` : "—");
      setText("status-date", s.generated_at ? s.generated_at.slice(0, 10) : "—");
      setText("status-manifest", s.manifest_sha256 ? s.manifest_sha256.slice(0, 16) + "…" : "—");
    } catch (_) {
      setText("status-crs", "indisponible");
    }
  }

  async function loadRelease() {
    const note = document.getElementById("release-note");
    const primary = document.getElementById("download-primary");
    const button = document.getElementById("hero-download");
    try {
      const r = await fetch(apiLatest, { headers: { "Accept": "application/vnd.github+json" } });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const rel = await r.json();
      const assets = rel.assets || [];
      const pkg = assets.find(a => a.name.endsWith(".pkg") && !a.name.includes("unsigned"));
      if (!pkg) throw new Error("no-pkg");
      const shaAsset = assets.find(a => a.name === pkg.name + ".sha256");
      let sha = "";
      if (shaAsset) {
        sha = (await (await fetch(shaAsset.browser_download_url)).text()).trim().split(/\s+/)[0];
      }
      setText("release-version", rel.tag_name || rel.name || "latest");
      setText("release-size", fmtSize(pkg.size));
      setText("release-sha256", sha || "voir .pkg.sha256 dans la release");
      setText("release-date", (rel.published_at || "").slice(0, 10));
      if (primary) { primary.href = pkg.browser_download_url; primary.setAttribute("aria-disabled", "false"); }
      if (button) { button.href = pkg.browser_download_url; button.setAttribute("aria-disabled", "false"); }
      if (note) note.textContent = `Dernière release : ${rel.tag_name || "latest"} · ${fmtSize(pkg.size)} · signé Developer ID`;
    } catch (err) {
      const msg = err.message === "no-pkg"
        ? "Aucun .pkg publié pour le moment : la première release binaire est en préparation (voir la feuille de route)."
        : "Impossible de contacter l'API GitHub : consultez directement la page Releases.";
      if (note) note.textContent = msg;
      if (primary) { primary.href = releasesUrl; primary.textContent = "Voir les Releases GitHub"; }
      if (button) { button.href = releasesUrl; button.textContent = "Voir les Releases"; }
      setText("release-version", "aucune release binaire");
      setText("release-size", "—");
      setText("release-sha256", "—");
      setText("release-date", "—");
    }
  }

  function bindCopy() {
    const btn = document.getElementById("copy-sha");
    if (!btn) return;
    btn.addEventListener("click", async () => {
      const sha = (document.getElementById("release-sha256") || {}).textContent || "";
      try {
        await navigator.clipboard.writeText(sha);
        btn.textContent = "Copié !";
        setTimeout(() => { btn.textContent = "Copier"; }, 1800);
      } catch (_) {
        btn.textContent = "Sélectionnez la somme";
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    showCompatibility();
    loadStatus();
    loadRelease();
    bindCopy();
  });
})();
