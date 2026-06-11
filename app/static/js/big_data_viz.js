(function () {
  const loaded = new Set();
  const plotOpts = { responsive: true, displayModeBar: false };

  async function loadPitfallDemos(pitfallId) {
    if (typeof Plotly === "undefined") return;

    const beforeId = `bd-plot-${pitfallId}-before`;
    const afterId = `bd-plot-${pitfallId}-after`;

    if (loaded.has(pitfallId)) {
      Plotly.Plots.resize(beforeId);
      Plotly.Plots.resize(afterId);
      return;
    }

    const res = await fetch(`/api/big-data-viz/demos/${encodeURIComponent(pitfallId)}`);
    if (!res.ok) return;
    const data = await res.json();

    if (data.before) {
      await Plotly.newPlot(beforeId, data.before.data, data.before.layout, plotOpts);
    }
    if (data.after) {
      await Plotly.newPlot(afterId, data.after.data, data.after.layout, plotOpts);
    }
    loaded.add(pitfallId);
  }

  function activePitfallId() {
    const panel = document.querySelector(".bd-tabs .tab-panel.active");
    return panel ? panel.dataset.pitfall : null;
  }

  function initTabs() {
    document.querySelectorAll(".bd-tabs .tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".bd-tabs .tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".bd-tabs .tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
        loadPitfallDemos(btn.dataset.tab);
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

  const first = activePitfallId();
  if (first) loadPitfallDemos(first);
})();
