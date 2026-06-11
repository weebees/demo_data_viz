"""Talent Market Intelligence - full dashboard (M02 case study)."""
import calendar
import json
from collections import defaultdict

import plotly.express as px
import plotly.graph_objects as go

from app.services.charts import apply_layout, fig_to_json, kpi_card
from app.services.filters import filter_options_from_lists

CASE_KEY = "talent_market"

STATE_ABBR = {
    "California": "CA",
    "Texas": "TX",
    "New York": "NY",
    "Washington": "WA",
    "Illinois": "IL",
    "Massachusetts": "MA",
    "Colorado": "CO",
    "Tennessee": "TN",
    "Missouri": "MO",
    "District of Columbia": "DC",
}

def _where_clause(filters: dict) -> tuple[str, list]:
    clauses = ["j.salary IS NOT NULL AND j.salary > 0"]
    params: list = []
    if filters.get("date_from"):
        clauses.append("j.posted >= ?")
        params.append(filters["date_from"])
    if filters.get("date_to"):
        clauses.append("j.posted <= ?")
        params.append(filters["date_to"])
    if filters.get("region"):
        clauses.append("l.state_name IN (SELECT state FROM dim_location WHERE region = ?)")
        params.append(filters["region"])
    if filters.get("category"):
        clauses.append("j.posting_domain = ?")
        params.append(filters["category"])
    if filters.get("department"):
        clauses.append("i.occupation_group = ?")
        params.append(filters["department"])
    if filters.get("location_value"):
        level = filters.get("location_level", "state")
        if level == "city":
            clauses.append("l.city_name = ?")
            params.append(filters["location_value"])
        elif level == "region":
            clauses.append("l.state_name IN (SELECT state FROM dim_location WHERE region = ?)")
            params.append(filters["location_value"])
        else:
            clauses.append("l.state_name = ?")
            params.append(filters["location_value"])
    return " AND ".join(clauses), params


def get_filter_options(conn) -> dict:
    regions = [r[0] for r in conn.execute(
        "SELECT DISTINCT region FROM dim_location WHERE region IS NOT NULL"
    ).fetchall()]
    categories = [r[0] for r in conn.execute(
        "SELECT DISTINCT posting_domain FROM job_postings"
    ).fetchall()]
    departments = [r[0] for r in conn.execute(
        "SELECT DISTINCT occupation_group FROM industries"
    ).fetchall()]
    dates = conn.execute(
        "SELECT MIN(posted), MAX(posted) FROM job_postings"
    ).fetchone()
    return filter_options_from_lists(regions, categories, departments, dates)


def _period_stats(conn, filters, extra_where="", extra_params=None):
    where, params = _where_clause(filters)
    if extra_where:
        where = f"{where} AND {extra_where}"
        params = params + (extra_params or [])
    row = conn.execute(
        f"""
        SELECT COUNT(*), AVG(j.normalized_salary),
               100.0 * SUM(CASE WHEN j.remote_type_name = 'Remote' THEN 1 ELSE 0 END) / COUNT(*),
               SUM(CASE WHEN l.state_name = 'California' THEN 1 ELSE 0 END)
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        """,
        params,
    ).fetchone()
    return row or (0, 0, 0, 0)


def _prior_month_filters(conn, filters: dict) -> tuple[dict, str]:
    """Previous calendar month (same non-date filters) for KPI comparison."""
    pf = {k: v for k, v in filters.items() if k not in ("date_from", "date_to")}
    max_posted = conn.execute("SELECT MAX(posted) FROM job_postings").fetchone()[0]
    year, month = int(max_posted[:4]), int(max_posted[5:7])
    if month == 1:
        py, pm = year - 1, 12
    else:
        py, pm = year, month - 1
    last_day = calendar.monthrange(py, pm)[1]
    pf["date_from"] = f"{py}-{pm:02d}-01"
    pf["date_to"] = f"{py}-{pm:02d}-{last_day:02d}"
    label = f"{calendar.month_abbr[pm]} {py}"
    return pf, label


def get_kpis(conn, filters: dict) -> list:
    curr = _period_stats(conn, filters)
    if filters.get("date_from") or filters.get("date_to"):
        prior_filters = dict(filters)
        prior_label = "Prior period"
    else:
        prior_filters, prior_label = _prior_month_filters(conn, filters)
    prior = _period_stats(conn, prior_filters)

    return [
        kpi_card("Total Postings", curr[0], prior[0], prior_label=prior_label),
        kpi_card("Avg Salary", curr[1], prior[1], fmt="currency", prior_label=prior_label),
        kpi_card("Remote Share", curr[2], prior[2], fmt="pct", prior_label=prior_label),
        kpi_card("CA Postings", curr[3], prior[3], prior_label=prior_label),
    ]

def get_charts(conn, filters: dict) -> list:
    where, params = _where_clause(filters)
    charts = []

    # Bar - postings by state
    rows = conn.execute(
        f"""
        SELECT l.state_name, COUNT(*) AS cnt
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        GROUP BY l.state_name ORDER BY cnt DESC
        """,
        params,
    ).fetchall()
    labels = [STATE_ABBR.get(s, s[:2]) for s, _ in rows]
    counts = [c for _, c in rows]
    fig = px.bar(
        y=labels,
        x=counts,
        orientation="h",
        labels={"y": "State", "x": "Postings"},
        text=counts,
    )
    fig.update_traces(textposition="outside", cliponaxis=True)
    fig.update_layout(yaxis=dict(categoryorder="total ascending"))
    apply_layout(fig, "Postings by State", height=360, b_margin=40)
    charts.append({
        "id": "bar_states",
        "title": "Postings by State",
        "type": "Bar Chart",
        "rationale": "Compare categorical contributors quickly; executives scan rank order to prioritize markets.",
        "decision": "Reallocate recruiting spend toward high-volume states.",
        "figure": json.loads(fig_to_json(fig)),
    })

    # Line - monthly trend (California focus)
    rows = conn.execute(
        f"""
        SELECT strftime('%Y-%m', j.posted) AS ym, COUNT(*) AS cnt
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where} AND l.state_name = 'California'
        GROUP BY ym ORDER BY ym
        """,
        params,
    ).fetchall()
    months = [r[0] for r in rows]
    month_counts = [r[1] for r in rows]
    ca_total = sum(month_counts)
    fig = px.line(
        x=months,
        y=month_counts,
        markers=True,
        labels={"x": "Month", "y": "Postings"},
    )
    fig.update_traces(mode="lines+markers+text", text=month_counts, textposition="top center")
    fig.update_yaxes(dtick=1, rangemode="tozero")
    apply_layout(
        fig,
        f"California Postings by Month ({ca_total} total)",
        height=340,
    )
    charts.append({
        "id": "line_ca_trend",
        "title": "California Posting Trend",
        "type": "Line Chart",
        "rationale": "Track momentum over time; spot acceleration or cooling in key markets.",
        "decision": "Adjust hiring targets if CA postings are decelerating.",
        "figure": json.loads(fig_to_json(fig)),
    })

    # Heatmap - remote type x occupation
    rows = conn.execute(
        f"""
        SELECT j.remote_type_name, i.occupation_group, COUNT(*) AS cnt
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        GROUP BY j.remote_type_name, i.occupation_group
        """,
        params,
    ).fetchall()
    remotes = sorted({r[0] for r in rows})
    occs = sorted({r[1] for r in rows})
    z = [[0] * len(occs) for _ in remotes]
    idx_r = {v: i for i, v in enumerate(remotes)}
    idx_o = {v: i for i, v in enumerate(occs)}
    for remote, occ, cnt in rows:
        z[idx_r[remote]][idx_o[occ]] = cnt
    fig = go.Figure(data=go.Heatmap(z=z, x=occs, y=remotes, colorscale="Blues"))
    apply_layout(fig, "Remote Type × Occupation", height=340)
    charts.append({
        "id": "heatmap_remote_occ",
        "title": "Remote Type × Occupation",
        "type": "Heatmap",
        "rationale": "Reveal two-way patterns - where remote hiring concentrates by function.",
        "decision": "Target remote-friendly roles in high-density cells.",
        "figure": json.loads(fig_to_json(fig)),
    })

    # Map - bubble by city (lat approximated from state centroids for demo)
    state_coords = {
        "California": (36.78, -119.42), "Texas": (31.97, -99.90),
        "New York": (43.0, -75.0), "Washington": (47.75, -120.74),
        "Illinois": (40.63, -89.40), "Massachusetts": (42.41, -71.38),
        "Colorado": (39.55, -105.78), "Tennessee": (35.52, -86.58),
        "Missouri": (38.46, -92.29), "District of Columbia": (38.91, -77.04),
    }
    rows = conn.execute(
        f"""
        SELECT l.city_name, l.state_name, COUNT(*) AS cnt, AVG(j.normalized_salary) AS avg_sal
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        GROUP BY l.city_name, l.state_name
        """,
        params,
    ).fetchall()
    lats, lons, sizes, texts = [], [], [], []
    city_offset = defaultdict(int)
    for city, state, cnt, avg_sal in rows:
        lat, lon = state_coords.get(state, (39.8, -98.6))
        n = city_offset[(city, state)]
        city_offset[(city, state)] += 1
        lat += (n % 3) * 0.15 - 0.15
        lon += (n // 3) * 0.2 - 0.1
        lats.append(lat)
        lons.append(lon)
        sizes.append(max(cnt * 10, 12))
        texts.append(f"{city}, {state}<br>Postings: {cnt}<br>Avg: ${avg_sal:,.0f}")
    fig = go.Figure(data=go.Scattergeo(
        lat=lats, lon=lons, text=texts, mode="markers",
        marker=dict(size=sizes, color="#2563eb", opacity=0.75, sizemode="diameter"),
    ))
    fig.update_layout(
        title="Metro Posting Intensity",
        height=380,
        margin=dict(l=0, r=0, t=50, b=0),
        geo=dict(scope="usa", projection_type="albers usa", showland=True, landcolor="#f3f4f6"),
        autosize=True,
        paper_bgcolor="rgba(0,0,0,0)",
    )
    charts.append({
        "id": "map_metros",
        "title": "Metro Posting Intensity",
        "type": "Map",
        "rationale": "Geographic context helps operations leaders see spatial concentration at a glance.",
        "decision": "Open regional sourcing hubs where bubbles cluster.",
        "figure": json.loads(fig_to_json(fig)),
    })

    # Sankey - domain → remote → occupation
    rows = conn.execute(
        f"""
        SELECT j.posting_domain, j.remote_type_name, i.occupation_group, COUNT(*) AS cnt
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        GROUP BY j.posting_domain, j.remote_type_name, i.occupation_group
        """,
        params,
    ).fetchall()
    domain_remote: dict[tuple[str, str], int] = defaultdict(int)
    remote_occ: dict[tuple[str, str], int] = defaultdict(int)
    for domain, remote, occ, cnt in rows:
        domain_remote[(domain, remote)] += cnt
        remote_occ[(remote, occ)] += cnt

    # Separate node identity per stage so labels like "Technology" do not merge across columns.
    nodes: list[tuple[str, str]] = []
    node_idx: dict[tuple[str, str], int] = {}

    def node_id(stage: str, label: str) -> int:
        key = (stage, label)
        if key not in node_idx:
            node_idx[key] = len(nodes)
            nodes.append(key)
        return node_idx[key]

    sources, targets, values = [], [], []
    for (domain, remote), cnt in domain_remote.items():
        sources.append(node_id("domain", domain))
        targets.append(node_id("remote", remote))
        values.append(cnt)
    for (remote, occ), cnt in remote_occ.items():
        sources.append(node_id("remote", remote))
        targets.append(node_id("occ", occ))
        values.append(cnt)

    stage_x = {"domain": 0.001, "remote": 0.5, "occ": 0.999}
    by_stage: dict[str, list[int]] = {"domain": [], "remote": [], "occ": []}
    for i, (stage, _label) in enumerate(nodes):
        by_stage[stage].append(i)

    node_x, node_y = [], []
    node_labels = [label for _stage, label in nodes]
    for i, (stage, _label) in enumerate(nodes):
        col = sorted(by_stage[stage], key=lambda j: nodes[j][1])
        rank = col.index(i)
        n = len(col)
        node_x.append(stage_x[stage])
        node_y.append((rank + 1) / (n + 1))

    fig = go.Figure(data=[go.Sankey(
        arrangement="fixed",
        node=dict(
            label=node_labels,
            x=node_x,
            y=node_y,
            pad=20,
            thickness=16,
            color="#93c5fd",
            line=dict(color="#64748b", width=0.5),
        ),
        link=dict(source=sources, target=targets, value=values, color="rgba(37,99,235,0.35)"),
    )])
    apply_layout(fig, "Hiring Flow: Domain → Remote → Role", height=420, b_margin=28)
    charts.append({
        "id": "sankey_flow",
        "title": "Hiring Flow",
        "type": "Sankey Diagram",
        "rationale": "Show multi-stage paths - how domains funnel into remote policies and job families.",
        "decision": "Streamline domains with low conversion to remote tech roles.",
        "figure": json.loads(fig_to_json(fig)),
    })

    # Scatter - salary vs postings by company
    rows = conn.execute(
        f"""
        SELECT c.company_name, COUNT(*) AS cnt, AVG(j.normalized_salary) AS avg_sal
        FROM job_postings j
        JOIN companies c ON j.company_id = c.company_id
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        GROUP BY c.company_name
        """,
        params,
    ).fetchall()
    companies = [(r[0], r[1], r[2]) for r in rows]
    fig = go.Figure(
        go.Scatter(
            x=[r[2] for r in companies],
            y=[r[1] for r in companies],
            mode="markers",
            marker=dict(size=13, color="#059669", line=dict(width=1, color="#ffffff")),
            text=[r[0] for r in companies],
            hovertemplate=(
                "<b>%{text}</b><br>Avg salary: $%{x:,.0f}<br>Postings: %{y}<extra></extra>"
            ),
        )
    )
    if companies:
        top_vol = max(companies, key=lambda r: r[1])
        top_sal = max(companies, key=lambda r: r[2])
        highlight = {top_vol[0], top_sal[0]}
        annotations = []
        offsets = [(0, -28), (38, 0), (-38, 0), (0, 28)]
        for i, (name, cnt, sal) in enumerate(companies):
            if name not in highlight:
                continue
            ax, ay = offsets[i % len(offsets)]
            annotations.append(
                dict(
                    x=sal,
                    y=cnt,
                    text=name,
                    showarrow=True,
                    arrowhead=2,
                    arrowsize=0.8,
                    arrowwidth=1,
                    arrowcolor="#64748b",
                    ax=ax,
                    ay=ay,
                    font=dict(size=10),
                    bgcolor="rgba(255,255,255,0.85)",
                    borderpad=2,
                )
            )
        fig.update_layout(annotations=annotations)
    apply_layout(fig, "Salary vs Volume by Company", height=380, r_margin=48)
    fig.update_xaxes(title="Avg Salary ($)", tickformat="$,.0f")
    fig.update_yaxes(title="Posting Count", dtick=1, rangemode="tozero")
    charts.append({
        "id": "scatter_salary_vol",
        "title": "Salary vs Volume by Company",
        "type": "Scatter Plot",
        "rationale": "Correlate compensation with hiring intensity; outliers signal competitive threats.",
        "decision": "Benchmark offers against high-volume, high-salary competitors.",
        "figure": json.loads(fig_to_json(fig)),
    })

    # Treemap - postings by company
    rows = conn.execute(
        f"""
        SELECT c.company_name, COUNT(*) AS cnt
        FROM job_postings j
        JOIN companies c ON j.company_id = c.company_id
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        WHERE {where}
        GROUP BY c.company_name ORDER BY cnt DESC
        """,
        params,
    ).fetchall()
    fig = px.treemap(names=[r[0] for r in rows], parents=[""] * len(rows),
                     values=[r[1] for r in rows])
    apply_layout(fig, "Postings by Company", height=360, b_margin=30)
    charts.append({
        "id": "treemap_companies",
        "title": "Postings by Company",
        "type": "Treemap",
        "rationale": "Part-to-whole view of market share - who dominates active hiring.",
        "decision": "Monitor top competitors expanding share quarter over quarter.",
        "figure": json.loads(fig_to_json(fig)),
    })

    return charts


def get_drilldown_levels(conn, filters: dict) -> list:
    level = filters.get("location_level", "region")
    if level == "region":
        rows = conn.execute(
            "SELECT DISTINCT region FROM dim_location WHERE region IS NOT NULL ORDER BY region"
        ).fetchall()
        return [{"level": "region", "label": r[0], "value": r[0]} for r in rows]
    if level == "state":
        where, params = _where_clause({k: v for k, v in filters.items() if k != "location_value"})
        rows = conn.execute(
            f"""
            SELECT DISTINCT l.state_name FROM job_postings j
            JOIN locations l ON j.location_id = l.location_id
            JOIN industries i ON j.industry_id = i.industry_id
            WHERE {where} ORDER BY l.state_name
            """,
            params,
        ).fetchall()
        return [{"level": "state", "label": r[0], "value": r[0]} for r in rows]
    rows = conn.execute(
        """
        SELECT DISTINCT l.city_name, l.state_name FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        ORDER BY l.city_name
        """
    ).fetchall()
    return [{"level": "city", "label": f"{r[0]}, {r[1]}", "value": r[0]} for r in rows]
