(function () {
  const statCols = [
    { key: "dataset", label: "Dataset" },
    { key: "n", label: "n" },
    { key: "mean_x", label: "Mean X" },
    { key: "mean_y", label: "Mean Y" },
    { key: "std_x", label: "Std X" },
    { key: "std_y", label: "Std Y" },
    { key: "corr", label: "Correlation" },
  ];

  function renderStatsTable(tableEl, rows) {
    const head = statCols.map((c) => `<th>${c.label}</th>`).join("");
    const body = rows.map((row) =>
      `<tr>${statCols.map((c) => `<td>${row[c.key]}</td>`).join("")}</tr>`
    ).join("");
    tableEl.innerHTML = `<thead><tr>${head}</tr></thead><tbody>${body}</tbody>`;
  }

  function plotFigure(elId, figure) {
    Plotly.newPlot(elId, figure.data, figure.layout, {
      responsive: true,
      displayModeBar: false,
    }).then(() => Plotly.Plots.resize(elId));
  }

  async function loadAnscombe() {
    const res = await fetch("/api/visual-literacy/anscombe");
    const data = await res.json();
    document.getElementById("anscombe-message").textContent = data.message;
    renderStatsTable(document.getElementById("anscombe-stats"), data.stats);
    plotFigure("anscombe-plot", data.figure);
  }

  let datasaurusDatasets = [];

  async function loadDatasaurus(dataset) {
    const view = document.getElementById("datasaurus-view").value;
    const isGrid = view === "grid";
    const url = isGrid
      ? "/api/visual-literacy/datasaurus"
      : `/api/visual-literacy/datasaurus?dataset=${encodeURIComponent(dataset || "dino")}`;
    const res = await fetch(url);
    const data = await res.json();
    document.getElementById("datasaurus-message").textContent = data.message;
    renderStatsTable(document.getElementById("datasaurus-stats"), data.stats);
    plotFigure("datasaurus-plot", data.figure);
    if (data.datasets && data.datasets.length) {
      datasaurusDatasets = data.datasets;
      const sel = document.getElementById("datasaurus-dataset");
      const current = dataset || data.selected || "dino";
      sel.innerHTML = data.datasets.map((d) =>
        `<option value="${d}"${d === current ? " selected" : ""}>${d}</option>`
      ).join("");
    }
  }

  document.querySelectorAll(".vl-tabs .tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".vl-tabs .tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".vl-tabs .tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
      Plotly.Plots.resize(btn.dataset.tab === "anscombe" ? "anscombe-plot" : "datasaurus-plot");
    });
  });

  document.getElementById("datasaurus-view").addEventListener("change", () => {
    const isSingle = document.getElementById("datasaurus-view").value === "single";
    document.getElementById("datasaurus-dataset-wrap").hidden = !isSingle;
    loadDatasaurus(document.getElementById("datasaurus-dataset").value);
  });

  document.getElementById("datasaurus-dataset").addEventListener("change", (e) => {
    loadDatasaurus(e.target.value);
  });

  loadAnscombe();
  loadDatasaurus("dino");
})();
