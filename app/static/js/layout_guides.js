(function () {
  const loaded = new Set();
  const plotOpts = { responsive: true, displayModeBar: false };

  async function loadPrincipleDemos(principleId) {
    if (typeof Plotly === "undefined") return;

    const beforeId = `lg-plot-${principleId}-before`;
    const afterId = `lg-plot-${principleId}-after`;
    const beforeEl = document.getElementById(beforeId);
    const afterEl = document.getElementById(afterId);
    if (!beforeEl || !afterEl) return;

    if (loaded.has(principleId)) {
      Plotly.Plots.resize(beforeId);
      Plotly.Plots.resize(afterId);
      return;
    }

    const res = await fetch(`/api/layout-guides/demos/${encodeURIComponent(principleId)}`);
    if (!res.ok) return;
    const data = await res.json();

    if (data.before) {
      await Plotly.newPlot(beforeId, data.before.data, data.before.layout, plotOpts);
    }
    if (data.after) {
      await Plotly.newPlot(afterId, data.after.data, data.after.layout, plotOpts);
    }
    loaded.add(principleId);
  }

  function activePrincipleId() {
    const panel = document.querySelector(".lg-tabs .tab-panel.active");
    return panel ? panel.dataset.principle : null;
  }

  function initTabs() {
    document.querySelectorAll(".lg-tabs .tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".lg-tabs .tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".lg-tabs .tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
        loadPrincipleDemos(btn.dataset.tab);
      });
    });
  }

  function initCopyButtons() {
    document.querySelectorAll(".lg-copy-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const pre = document.getElementById(btn.dataset.copyTarget);
        if (!pre) return;
        const text = pre.querySelector("code")?.textContent || pre.textContent;
        try {
          await navigator.clipboard.writeText(text);
          const label = btn.textContent;
          btn.textContent = "Copied!";
          setTimeout(() => { btn.textContent = label; }, 1500);
        } catch {
          btn.textContent = "Select & copy";
        }
      });
    });
  }

  initTabs();
  initCopyButtons();

  const first = activePrincipleId();
  if (first) loadPrincipleDemos(first);
})();
