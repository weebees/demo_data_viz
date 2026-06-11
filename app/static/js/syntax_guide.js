(function () {
  const loaded = new Set();
  const plotOpts = { responsive: true, displayModeBar: false };

  async function loadTopicDemos(topicId) {
    if (loaded.has(topicId)) {
      resizeTopic(topicId);
      return;
    }

    const res = await fetch(`/api/syntax-guide/demos/${encodeURIComponent(topicId)}`);
    if (!res.ok) return;
    const data = await res.json();

    ["matplotlib", "seaborn", "ggplot"].forEach((lib) => {
      const img = document.getElementById(`sg-img-${topicId}-${lib}`);
      if (img && data[lib]) {
        img.src = `data:image/png;base64,${data[lib]}`;
        img.hidden = false;
      }
    });

    const plotlyEl = document.getElementById(`sg-plot-${topicId}-plotly`);
    if (plotlyEl && data.plotly && typeof Plotly !== "undefined") {
      await Plotly.newPlot(plotlyEl, data.plotly.data, data.plotly.layout, plotOpts);
    }

    loaded.add(topicId);
  }

  function resizeTopic(topicId) {
    const plotlyId = `sg-plot-${topicId}-plotly`;
    if (typeof Plotly !== "undefined" && document.getElementById(plotlyId)) {
      Plotly.Plots.resize(plotlyId);
    }
  }

  function activeTopicId() {
    const panel = document.querySelector(".sg-tabs .tab-panel.active");
    return panel ? panel.dataset.topic : null;
  }

  function initTabs() {
    document.querySelectorAll(".sg-tabs .tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".sg-tabs .tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".sg-tabs .tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
        loadTopicDemos(btn.dataset.tab);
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

  const first = activeTopicId();
  if (first) loadTopicDemos(first);
})();
