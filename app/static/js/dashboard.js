(function () {
  const caseKey = window.DASHBOARD_CASE;
  if (!caseKey) return;

  const form = document.getElementById("filter-form");
  const kpiRow = document.getElementById("kpi-row");
  const chartsGrid = document.getElementById("charts-grid");
  const drillList = document.getElementById("drilldown-list");

  function queryString() {
    const params = new URLSearchParams(new FormData(form));
    return params.toString();
  }

  function renderKpis(kpis) {
    kpiRow.innerHTML = kpis.map((k) => `
      <div class="kpi-card">
        <div class="kpi-label">${k.label}</div>
        <div class="kpi-value">${k.value}</div>
        <div class="kpi-meta">${k.prior_label || "Prior"}: ${k.prior}
          <span class="kpi-change ${k.direction}"> (${k.pct_change >= 0 ? "+" : ""}${k.pct_change}%)</span>
        </div>
      </div>
    `).join("");
  }

  function renderCharts(charts) {
    chartsGrid.innerHTML = "";
    charts.forEach((c, i) => {
      const el = document.createElement("div");
      el.className = "chart-card";
      el.id = `chart-${c.id}`;
      el.innerHTML = `
        <span class="chart-type">${c.type}</span>
        <h4>${c.title} <a href="#lineage-${c.id}" class="lineage-link" title="View data lineage">ⓘ data</a></h4>
        <p class="chart-rationale"><strong>Why:</strong> ${c.rationale}<br><strong>Decision:</strong> ${c.decision}</p>
        <div id="plot-${c.id}" class="chart-plot"></div>
      `;
      chartsGrid.appendChild(el);
      const plotId = `plot-${c.id}`;
      Plotly.newPlot(plotId, c.figure.data, c.figure.layout, {
        responsive: true,
        displayModeBar: false,
      }).then(() => {
        Plotly.Plots.resize(plotId);
      });
    });
  }

  function populateSelect(id, options) {
    const sel = document.getElementById(id);
    const current = sel.value;
    sel.innerHTML = '<option value="">All</option>';
    (options || []).filter(Boolean).forEach((v) => {
      if (v === "") return;
      const opt = document.createElement("option");
      opt.value = v;
      opt.textContent = v;
      sel.appendChild(opt);
    });
    if (current) sel.value = current;
  }

  function renderDrilldown(items) {
    drillList.innerHTML = items.map((d) =>
      `<li><button type="button" data-value="${d.value}" data-level="${d.level}">${d.label}</button></li>`
    ).join("");
    drillList.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.getElementById("location_level").value = btn.dataset.level;
        document.getElementById("location_value").value = btn.dataset.value;
        loadDashboard();
      });
    });
  }

  function scrollToChartHash() {
    const hash = window.location.hash;
    if (!hash.startsWith("#chart-")) return;
    const chartEl = document.getElementById(hash.slice(1));
    if (chartEl) chartEl.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  async function loadDashboard() {
    const res = await fetch(`/api/${caseKey}/dashboard?${queryString()}`);
    const data = await res.json();
    renderKpis(data.kpis);
    renderCharts(data.charts);
    scrollToChartHash();
    if (data.filter_options) {
      populateSelect("region", data.filter_options.regions);
      populateSelect("category", data.filter_options.categories);
      populateSelect("department", data.filter_options.departments);
      if (data.filter_options.date_min) {
        document.getElementById("date_from").min = data.filter_options.date_min;
        document.getElementById("date_to").max = data.filter_options.date_max;
      }
    }
    renderDrilldown(data.drilldown || []);
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    loadDashboard();
  });

  document.querySelectorAll(".drill-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("location_level").value = btn.dataset.level;
      document.getElementById("location_value").value = "";
      loadDashboard();
    });
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
      if (btn.dataset.tab === "erd") renderErdDiagrams();
    });
  });

  function renderErdDiagrams() {
    if (window._erdRendered || typeof mermaid === "undefined") return;
    mermaid.initialize({
      startOnLoad: false,
      theme: "neutral",
      securityLevel: "loose",
      er: { useMaxWidth: true },
    });
    mermaid.run({ querySelector: "#tab-erd .mermaid" }).then(() => {
      window._erdRendered = true;
    });
  }

  document.querySelectorAll(".view-chart-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.chartId;
      const chartEl = document.getElementById(`chart-${id}`);
      if (chartEl) chartEl.scrollIntoView({ behavior: "smooth", block: "center" });
    });
  });

  document.addEventListener("click", (e) => {
    const link = e.target.closest(".lineage-link");
    if (!link) return;
    e.preventDefault();
    const hash = link.getAttribute("href").slice(1);
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    document.querySelector('.tab-btn[data-tab="lineage"]').classList.add("active");
    document.getElementById("tab-lineage").classList.add("active");
    const row = document.getElementById(hash);
    if (row) row.scrollIntoView({ behavior: "smooth", block: "center" });
  });

  loadDashboard();
})();
