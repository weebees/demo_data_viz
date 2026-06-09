(function () {
  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function renderList(examples) {
    const container = document.getElementById("bad-charts-list");
    container.innerHTML = examples.map((ex, i) => `
      <article class="card bad-chart-card" id="bad-${escapeHtml(ex.id)}">
        <header class="bad-chart-header">
          <span class="bad-chart-num">${i + 1}</span>
          <div>
            <span class="chart-type-pill">${escapeHtml(ex.chart_type)}</span>
            <h2>${escapeHtml(ex.title)}</h2>
          </div>
        </header>

        <section class="bad-chart-purpose">
          <h3>What this chart should do</h3>
          <p>${escapeHtml(ex.purpose.trim())}</p>
        </section>

        <div id="plot-bad-${escapeHtml(ex.id)}" class="bad-chart-plot"></div>

        <section class="bad-chart-mistakes">
          <h3>What's wrong?</h3>
          <ul>
            ${(ex.mistakes || []).map((m) => `<li>${escapeHtml(m)}</li>`).join("")}
          </ul>
        </section>

        <details class="bad-chart-fixes">
          <summary>How to fix it</summary>
          <ul>
            ${(ex.fixes || []).map((f) => `<li>${escapeHtml(f)}</li>`).join("")}
          </ul>
        </details>
      </article>
    `).join("");

    examples.forEach((ex) => {
      const plotId = `plot-bad-${ex.id}`;
      Plotly.newPlot(plotId, ex.figure.data, ex.figure.layout, {
        responsive: true,
        displayModeBar: false,
      }).then(() => Plotly.Plots.resize(plotId));
    });
  }

  async function init() {
    const res = await fetch("/api/bad-charts");
    const data = await res.json();
    document.getElementById("bad-charts-intro").textContent = (data.intro || "").trim();
    renderList(data.examples || []);
  }

  init();
})();
