from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
MODELS = ROOT / "models"

COLORWAY = [
    "#2E7D6B",
    "#C78B36",
    "#6C8EBF",
    "#B9574F",
    "#8D6E97",
    "#5F8A4B",
    "#D0B36A",
]
TECH_COLORS = {
    "Hidraulica": "#2E7D6B",
    "Termica": "#C35C4A",
    "Solar": "#D6A73A",
    "Eolica": "#6C8EBF",
    "Cogenerador": "#8D6E97",
}


st.set_page_config(
    page_title="PULSO SIN Colombia 360",
    page_icon="P",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        :root {
          --bg: #0d1117;
          --panel: #161b22;
          --panel-2: #1d242d;
          --ink: #eef2f0;
          --muted: #9ba7a2;
          --accent: #2e7d6b;
          --gold: #c78b36;
          --red: #b9574f;
        }
        .block-container {
          padding-top: 1.1rem;
          padding-bottom: 2.5rem;
          max-width: 1480px;
        }
        h1, h2, h3 {
          letter-spacing: 0;
        }
        .hero {
          border: 1px solid rgba(255,255,255,0.08);
          background:
            linear-gradient(135deg, rgba(46,125,107,0.22), rgba(199,139,54,0.10)),
            linear-gradient(180deg, #18202a, #10151c);
          border-radius: 14px;
          padding: 28px 30px;
          margin-bottom: 18px;
          box-shadow: 0 18px 45px rgba(0,0,0,0.28);
        }
        .hero-title {
          font-size: 2.35rem;
          font-weight: 800;
          margin: 0;
          color: var(--ink);
        }
        .hero-subtitle {
          font-size: 1.03rem;
          color: var(--muted);
          max-width: 1000px;
          margin-top: 8px;
          line-height: 1.55;
        }
        .metric-card {
          border: 1px solid rgba(255,255,255,0.08);
          background: linear-gradient(180deg, #171f28, #111820);
          border-radius: 12px;
          padding: 16px 17px;
          min-height: 104px;
          box-shadow: 0 10px 26px rgba(0,0,0,0.22);
        }
        .metric-label {
          color: var(--muted);
          font-size: 0.78rem;
          text-transform: uppercase;
          letter-spacing: 0.04em;
          margin-bottom: 8px;
        }
        .metric-value {
          color: var(--ink);
          font-size: 1.62rem;
          font-weight: 760;
          line-height: 1.15;
        }
        .metric-note {
          color: var(--muted);
          font-size: 0.82rem;
          margin-top: 7px;
        }
        .section-note {
          color: var(--muted);
          font-size: 0.95rem;
          margin-top: -8px;
          margin-bottom: 12px;
        }
        .stTabs [data-baseweb="tab-list"] {
          gap: 8px;
        }
        .stTabs [data-baseweb="tab"] {
          border-radius: 999px;
          padding: 8px 15px;
          background: #161b22;
          border: 1px solid rgba(255,255,255,0.08);
        }
        .stTabs [aria-selected="true"] {
          background: rgba(46,125,107,0.25);
          border-color: rgba(46,125,107,0.7);
        }
        div[data-testid="stDataFrame"] {
          border: 1px solid rgba(255,255,255,0.08);
          border-radius: 12px;
          overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_tables() -> dict[str, pd.DataFrame]:
    tables = {
        "daily": pd.read_csv(DATA / "daily_totals.csv", parse_dates=["Fecha"]),
        "monthly": pd.read_csv(DATA / "monthly_totals.csv", parse_dates=["Mes"]),
        "yearly": pd.read_csv(DATA / "yearly_totals.csv"),
        "mix_monthly": pd.read_csv(DATA / "mix_tecnologia_mensual.csv", parse_dates=["Mes"]),
        "tech_total": pd.read_csv(DATA / "participacion_tecnologia_total.csv"),
        "tech_year": pd.read_csv(DATA / "participacion_tecnologia_anual.csv"),
        "deviation_daily": pd.read_csv(DATA / "desviacion_diaria.csv", parse_dates=["Fecha"]),
        "deviation_tech": pd.read_csv(DATA / "desviacion_por_tecnologia.csv"),
        "ranking": pd.read_csv(DATA / "ranking_plantas_generacion.csv"),
        "top_plants": pd.read_csv(DATA / "top_plantas_generacion.csv"),
        "dispatch_monthly": pd.read_csv(DATA / "despacho_mensual.csv", parse_dates=["Mes"]),
        "dispatch_total": pd.read_csv(DATA / "despacho_total.csv"),
        "anomaly_days": pd.read_csv(DATA / "anomalias_dias.csv", parse_dates=["Fecha"]),
        "zero_program": pd.read_csv(DATA / "cero_real_programado_positivo.csv", parse_dates=["Fecha"]),
        "extreme_dev": pd.read_csv(DATA / "anomalias_desviacion_extrema.csv", parse_dates=["Fecha"]),
        "calendar": pd.read_csv(DATA / "resumen_habiles_festivos.csv"),
        "factor_summary": pd.read_csv(DATA / "factor_utilizacion_resumen_planta.csv"),
        "forecast": pd.read_csv(DATA / "forecast_holdout.csv", parse_dates=["Fecha"]),
        "forecast_metrics": pd.read_csv(DATA / "forecast_metrics.csv"),
        "feature_importance": pd.read_csv(DATA / "forecast_feature_importance.csv"),
        "locations": pd.read_csv(DATA / "generadores_ubicaciones_match_e17d25.csv"),
    }
    return tables


def base_layout(fig: go.Figure, height: int = 430) -> go.Figure:
    fig.update_layout(
        height=height,
        template="plotly_dark",
        colorway=COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=18, r=18, t=58, b=28),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        font=dict(family="Inter, Segoe UI, Arial", size=13),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", zeroline=False)
    return fig


def kpi(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def fmt(value: float, decimals: int = 1) -> str:
    if pd.isna(value):
        return "NA"
    return f"{value:,.{decimals}f}"


def pct(value: float, decimals: int = 1) -> str:
    if pd.isna(value):
        return "NA"
    return f"{value * 100:,.{decimals}f}%"


def filter_daily(daily: pd.DataFrame, date_range: tuple[pd.Timestamp, pd.Timestamp]) -> pd.DataFrame:
    start, end = date_range
    return daily[(daily["Fecha"] >= start) & (daily["Fecha"] <= end)].copy()


def filter_monthly(mix: pd.DataFrame, date_range: tuple[pd.Timestamp, pd.Timestamp], techs: list[str]) -> pd.DataFrame:
    start, end = date_range
    out = mix[(mix["Mes"] >= start.to_period("M").to_timestamp()) & (mix["Mes"] <= end.to_period("M").to_timestamp())]
    if techs:
        out = out[out["TipoGeneracion"].isin(techs)]
    return out.copy()


def hero() -> None:
    st.markdown(
        """
        <div class="hero">
          <div class="hero-title">PULSO SIN Colombia 360</div>
          <div class="hero-subtitle">
            Centro interactivo de inteligencia energetica para explorar generacion real, programacion,
            desviaciones, tecnologias, plantas, capacidad, dias festivos y pronostico del Sistema
            Interconectado Nacional.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def overview_tab(tables: dict[str, pd.DataFrame], daily_f: pd.DataFrame, mix_f: pd.DataFrame) -> None:
    monthly = tables["monthly"]
    tech_total = tables["tech_total"].copy()
    tech_total["ParticipacionPct"] = tech_total["Participacion"] * 100

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily_f["Fecha"], y=daily_f["RealGWh"], mode="lines", name="Real", line=dict(color="#2E7D6B", width=2)))
    fig.add_trace(go.Scatter(x=daily_f["Fecha"], y=daily_f["RedespachoGWh"], mode="lines", name="Redespacho", line=dict(color="#C78B36", width=1.6)))
    fig.update_layout(title="Generacion real vs redespacho")
    st.plotly_chart(base_layout(fig, 430), width="stretch")

    c1, c2 = st.columns([1.2, 1])
    with c1:
        fig_month = px.bar(
            monthly,
            x="Mes",
            y="RealGWh",
            color="RealPromedioDiarioGWh",
            color_continuous_scale=["#1d242d", "#2E7D6B", "#D6A73A"],
            title="Generacion mensual y promedio diario",
        )
        fig_month.update_traces(marker_line_width=0)
        st.plotly_chart(base_layout(fig_month, 420), width="stretch")
    with c2:
        fig_donut = px.pie(
            tech_total,
            names="TipoGeneracion",
            values="RealGWh",
            hole=0.58,
            color="TipoGeneracion",
            color_discrete_map=TECH_COLORS,
            title="Participacion acumulada por tecnologia",
        )
        fig_donut.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(base_layout(fig_donut, 420), width="stretch")

    pivot = mix_f.pivot_table(index="Mes", columns="TipoGeneracion", values="RealGWh", aggfunc="sum").fillna(0)
    fig_area = go.Figure()
    for col in pivot.columns:
        fig_area.add_trace(
            go.Scatter(
                x=pivot.index,
                y=pivot[col],
                mode="lines",
                stackgroup="one",
                name=col,
                line=dict(width=0.5, color=TECH_COLORS.get(col)),
            )
        )
    fig_area.update_layout(title="Mix energetico mensual filtrado", yaxis_title="GWh")
    st.plotly_chart(base_layout(fig_area, 440), width="stretch")


def technology_tab(tables: dict[str, pd.DataFrame], mix_f: pd.DataFrame) -> None:
    tech_year = tables["tech_year"].copy()
    tech_total = tables["tech_total"].copy()
    tech_total["Participacion"] = tech_total["Participacion"].map(lambda x: f"{x:.2%}")

    c1, c2 = st.columns([1.25, 1])
    with c1:
        fig = px.area(
            mix_f,
            x="Mes",
            y="Participacion",
            color="TipoGeneracion",
            color_discrete_map=TECH_COLORS,
            title="Participacion mensual del mix energetico",
        )
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(base_layout(fig, 430), width="stretch")
    with c2:
        st.markdown("### Tabla de participacion")
        st.dataframe(tech_total, width="stretch", hide_index=True)

    matrix = mix_f.pivot_table(index="Mes", columns="TipoGeneracion", values="RealGWh", aggfunc="sum").fillna(0)
    z = matrix.T.values
    fig3d = go.Figure(
        data=[
            go.Surface(
                z=z,
                x=np.arange(len(matrix.index)),
                y=np.arange(len(matrix.columns)),
                colorscale=[
                    [0, "#161B22"],
                    [0.45, "#2E7D6B"],
                    [1, "#D6A73A"],
                ],
                colorbar=dict(title="GWh"),
            )
        ]
    )
    fig3d.update_layout(
        title="Superficie 3D: tecnologia x tiempo x GWh",
        scene=dict(
            xaxis=dict(title="Mes", tickvals=list(range(0, len(matrix.index), max(1, len(matrix.index)//6))), ticktext=[d.strftime("%Y-%m") for d in matrix.index[::max(1, len(matrix.index)//6)]]),
            yaxis=dict(title="Tecnologia", tickvals=list(range(len(matrix.columns))), ticktext=list(matrix.columns)),
            zaxis=dict(title="GWh"),
        ),
    )
    st.plotly_chart(base_layout(fig3d, 650), width="stretch")

    fig_year = px.bar(
        tech_year,
        x="Anio",
        y="Participacion",
        color="TipoGeneracion",
        barmode="stack",
        color_discrete_map=TECH_COLORS,
        title="Participacion anual por tecnologia",
    )
    fig_year.update_yaxes(tickformat=".0%")
    st.plotly_chart(base_layout(fig_year, 430), width="stretch")


def deviations_tab(tables: dict[str, pd.DataFrame], daily_f: pd.DataFrame) -> None:
    dev_tech = tables["deviation_tech"].copy()
    dev_daily = tables["deviation_daily"]
    dev_daily = dev_daily[(dev_daily["Fecha"] >= daily_f["Fecha"].min()) & (dev_daily["Fecha"] <= daily_f["Fecha"].max())]

    fig = px.bar(
        dev_daily,
        x="Fecha",
        y="DesviacionGWh",
        color="DesviacionGWh",
        color_continuous_scale=["#B9574F", "#1d242d", "#2E7D6B"],
        title="Desviacion diaria: real menos redespacho",
    )
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(base_layout(fig, 420), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        fig2 = px.bar(
            dev_tech,
            x="TipoGeneracion",
            y="DesviacionGWh",
            color="TipoGeneracion",
            color_discrete_map=TECH_COLORS,
            title="Desviacion neta por tecnologia",
        )
        st.plotly_chart(base_layout(fig2, 390), width="stretch")
    with c2:
        fig3 = px.scatter(
            dev_daily,
            x="RedespachoGWh",
            y="RealGWh",
            color="DesviacionPct",
            color_continuous_scale=["#B9574F", "#D6A73A", "#2E7D6B"],
            title="Real vs programado por dia",
        )
        fig3.add_trace(
            go.Scatter(
                x=[dev_daily["RedespachoGWh"].min(), dev_daily["RedespachoGWh"].max()],
                y=[dev_daily["RedespachoGWh"].min(), dev_daily["RedespachoGWh"].max()],
                mode="lines",
                name="Linea 1:1",
                line=dict(color="rgba(255,255,255,0.5)", dash="dash"),
            )
        )
        st.plotly_chart(base_layout(fig3, 390), width="stretch")

    st.markdown("### Mayor desviacion por planta")
    st.dataframe(tables["deviation_tech"], width="stretch", hide_index=True)


def plants_tab(tables: dict[str, pd.DataFrame]) -> None:
    ranking = tables["ranking"].copy()
    tech_filter = st.multiselect(
        "Tecnologias para ranking",
        sorted(ranking["TipoGeneracion"].dropna().unique()),
        default=sorted(ranking["TipoGeneracion"].dropna().unique()),
        key="plants_tech_filter",
    )
    metric = st.selectbox(
        "Metrica de ranking",
        ["RealGWh", "DesviacionAbsGWh", "DiasCero", "CoefVariacion"],
        index=0,
    )
    show = ranking[ranking["TipoGeneracion"].isin(tech_filter)].sort_values(metric, ascending=False).head(30)

    fig = px.bar(
        show.head(20),
        x=metric,
        y="CodigoPlanta",
        color="TipoGeneracion",
        orientation="h",
        color_discrete_map=TECH_COLORS,
        title=f"Top 20 plantas por {metric}",
        hover_data=["Dias", "PctDiasCero", "RealPromedioDiarioGWh"],
    )
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(base_layout(fig, 560), width="stretch")

    fig_tree = px.treemap(
        ranking.head(120),
        path=["TipoGeneracion", "CodigoPlanta"],
        values="RealGWh",
        color="DesviacionAbsGWh",
        color_continuous_scale=["#2E7D6B", "#D6A73A", "#B9574F"],
        title="Treemap de plantas: tamano por GWh y color por desviacion",
    )
    st.plotly_chart(base_layout(fig_tree, 560), width="stretch")

    st.dataframe(show, width="stretch", hide_index=True)


def dispatch_anomaly_tab(tables: dict[str, pd.DataFrame]) -> None:
    dispatch_monthly = tables["dispatch_monthly"]
    calendar = tables["calendar"].copy()
    anomaly_days = tables["anomaly_days"].copy()
    zero_program = tables["zero_program"].copy()
    extreme_dev = tables["extreme_dev"].copy()

    c1, c2 = st.columns([1.2, 1])
    with c1:
        fig = px.area(
            dispatch_monthly,
            x="Mes",
            y="RealGWh",
            color="TipoDespachoRecurso",
            title="Generacion mensual por tipo de despacho",
            color_discrete_sequence=["#2E7D6B", "#C78B36"],
        )
        st.plotly_chart(base_layout(fig, 430), width="stretch")
    with c2:
        fig_cal = px.bar(
            calendar,
            x="TipoDia",
            y="RealPromedioDiarioGWh",
            color="TipoDia",
            title="Promedio diario: habil, fin de semana y festivo",
            color_discrete_sequence=["#2E7D6B", "#C78B36", "#6C8EBF"],
        )
        st.plotly_chart(base_layout(fig_cal, 430), width="stretch")

    st.markdown("### Anomalias principales")
    c3, c4, c5 = st.columns(3)
    with c3:
        kpi("Dias anomalos", f"{len(anomaly_days):,}", "Robust z de generacion total")
    with c4:
        kpi("Real cero con programa", f"{len(zero_program):,}", "Planta-dia")
    with c5:
        kpi("Desviacion extrema", f"{len(extreme_dev):,}", "Percentil alto")

    t1, t2, t3 = st.tabs(["Dias anomalos", "Real cero programado", "Desviacion extrema"])
    with t1:
        st.dataframe(anomaly_days, width="stretch", hide_index=True)
    with t2:
        st.dataframe(zero_program.head(500), width="stretch", hide_index=True)
    with t3:
        st.dataframe(extreme_dev.head(500), width="stretch", hide_index=True)


def map_capacity_tab(tables: dict[str, pd.DataFrame]) -> None:
    factor = tables["locations"].copy()
    factor_summary = tables["factor_summary"][
        ["CodigoPlanta", "CapEfectivaNeta", "FactorUtilizacionPromedio", "FactorUtilizacionP95"]
    ].copy()
    factor = factor.merge(factor_summary, on="CodigoPlanta", how="left")

    if "CapEfectivaNeta" not in factor.columns and "capacidad_efectiva_neta_mw" in factor.columns:
        factor["CapEfectivaNeta"] = factor["capacidad_efectiva_neta_mw"] * 1000
    factor["CapEfectivaNeta"] = pd.to_numeric(factor["CapEfectivaNeta"], errors="coerce")
    factor["CapEfectivaNetaMW"] = pd.to_numeric(
        factor.get("capacidad_efectiva_neta_mw"), errors="coerce"
    )
    missing_capacity_mw = factor["CapEfectivaNetaMW"].isna() & factor["CapEfectivaNeta"].gt(0)
    factor.loc[missing_capacity_mw, "CapEfectivaNetaMW"] = (
        factor.loc[missing_capacity_mw, "CapEfectivaNeta"] / 1000
    )
    factor["RealGWh"] = pd.to_numeric(factor["RealGWh"], errors="coerce")
    factor["FactorUtilizacionPromedio"] = pd.to_numeric(
        factor["FactorUtilizacionPromedio"], errors="coerce"
    )
    missing_factor = factor["FactorUtilizacionPromedio"].isna() & factor["CapEfectivaNeta"].gt(0)
    factor.loc[missing_factor, "FactorUtilizacionPromedio"] = (
        factor.loc[missing_factor, "RealGWh"] * 1000
    ) / (factor.loc[missing_factor, "CapEfectivaNeta"] * factor.loc[missing_factor, "Dias"] * 24)

    factor = factor[factor["tiene_ubicacion_upme"].eq(True)].copy()
    factor = factor.dropna(
        subset=[
            "longitude",
            "latitude",
            "CapEfectivaNeta",
            "CapEfectivaNetaMW",
            "RealGWh",
            "FactorUtilizacionPromedio",
        ]
    )
    factor = factor[factor["CapEfectivaNeta"] > 0]
    factor["radius"] = np.clip(np.sqrt(factor["RealGWh"].clip(lower=0)) * 1200, 2500, 62000)
    factor["elevation"] = np.clip(
        factor["FactorUtilizacionPromedio"].clip(lower=0, upper=1.4) * 26000, 800, 36000
    )
    factor["color"] = factor["TipoGeneracion"].map(
        {
            "Hidraulica": [46, 125, 107, 190],
            "Termica": [195, 92, 74, 190],
            "Solar": [214, 167, 58, 190],
            "Eolica": [108, 142, 191, 190],
            "Cogenerador": [141, 110, 151, 190],
        }
    )
    factor["color"] = factor["color"].apply(lambda value: value if isinstance(value, list) else [143, 150, 163, 175])

    st.markdown(
        """
        <div class="section-note">
        Coordenadas oficiales extraidas del geovisor UPME "Generacion en Colombia", capa
        "Proyectos de generacion (XM)". El cruce directo por codigo SIC cubre 542 plantas
        del estudio y 99%+ de la generacion real acumulada. El campo `estado_recurso`
        queda disponible para distinguir OPERACION, PRUEBAS, INACTIVO o EN TRAMITE.
        </div>
        """,
        unsafe_allow_html=True,
    )
    layer = pdk.Layer(
        "ColumnLayer",
        data=factor,
        get_position="[longitude, latitude]",
        get_elevation="elevation",
        elevation_scale=1,
        radius="radius",
        get_fill_color="color",
        pickable=True,
        auto_highlight=True,
    )
    view_state = pdk.ViewState(latitude=4.6, longitude=-73.5, zoom=4.5, pitch=48, bearing=-20)
    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        map_style="mapbox://styles/mapbox/dark-v10",
        tooltip={
            "html": "<b>{CodigoPlanta}</b><br/>{nombre_recurso}<br/>{municipio_oficial}, {departamento_oficial}<br/>{TipoGeneracion}<br/>Estado: {estado_recurso}<br/>MW: {CapEfectivaNetaMW}<br/>GWh: {RealGWh}<br/>Factor: {FactorUtilizacionPromedio}",
            "style": {"backgroundColor": "#161B22", "color": "#EEF2F0"},
        },
    )
    st.pydeck_chart(deck, width="stretch")

    c1, c2 = st.columns([1.1, 1])
    with c1:
        hover_columns = [
            column
            for column in [
                "CodigoPlanta",
                "codigo_sic",
                "agente_representante",
                "tipo_despacho",
                "estado_recurso",
                "municipio_oficial",
                "departamento_oficial",
                "CapEfectivaNetaMW",
            ]
            if column in factor.columns
        ]
        fig3d = px.scatter_3d(
            factor,
            x="CapEfectivaNetaMW",
            y="RealGWh",
            z="FactorUtilizacionPromedio",
            color="TipoGeneracion",
            size="Dias",
            color_discrete_map=TECH_COLORS,
            hover_name="nombre_recurso",
            hover_data=hover_columns,
            title="3D: capacidad, generacion y factor de utilizacion",
        )
        fig3d.update_layout(scene=dict(xaxis_title="Capacidad neta (MW)", yaxis_title="GWh", zaxis_title="Factor"))
        st.plotly_chart(base_layout(fig3d, 620), width="stretch")
    with c2:
        fig = px.box(
            factor,
            x="TipoGeneracion",
            y="FactorUtilizacionPromedio",
            color="TipoGeneracion",
            color_discrete_map=TECH_COLORS,
            title="Distribucion del factor de utilizacion",
        )
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(base_layout(fig, 620), width="stretch")

    st.dataframe(factor.drop(columns=["color"]), width="stretch", hide_index=True)


def forecast_tab(tables: dict[str, pd.DataFrame]) -> None:
    forecast = tables["forecast"]
    metrics = tables["forecast_metrics"].copy()
    importance = tables["feature_importance"]
    metrics["MAPE"] = metrics["MAPE"].map(lambda x: f"{x:.2%}")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=forecast["Fecha"], y=forecast["RealGWh"], mode="lines", name="Real", line=dict(color="#2E7D6B", width=2.4)))
    fig.add_trace(go.Scatter(x=forecast["Fecha"], y=forecast["PrediccionModeloGWh"], mode="lines", name="GradientBoosting", line=dict(color="#D6A73A", width=2.1)))
    fig.add_trace(go.Scatter(x=forecast["Fecha"], y=forecast["PrediccionNaiveSemanalGWh"], mode="lines", name="Naive semanal", line=dict(color="#6C8EBF", width=1.5)))
    fig.update_layout(title="Forecast en holdout temporal", yaxis_title="GWh/dia")
    st.plotly_chart(base_layout(fig, 460), width="stretch")

    c1, c2 = st.columns([1, 1])
    with c1:
        st.markdown("### Metricas")
        st.dataframe(metrics, width="stretch", hide_index=True)
    with c2:
        fig_imp = px.bar(
            importance,
            x="importance",
            y="feature",
            orientation="h",
            color="importance",
            color_continuous_scale=["#2E7D6B", "#D6A73A"],
            title="Importancia de variables",
        )
        fig_imp.update_yaxes(autorange="reversed")
        st.plotly_chart(base_layout(fig_imp, 360), width="stretch")

    error_fig = px.histogram(
        forecast,
        x="ErrorModeloGWh",
        nbins=32,
        color_discrete_sequence=["#B9574F"],
        title="Distribucion del error del modelo",
    )
    st.plotly_chart(base_layout(error_fig, 400), width="stretch")


def report_tab() -> None:
    st.markdown("### Informe ejecutivo")
    report_path = REPORTS / "ESTUDIO_COMPLETO_PULSO_SIN_COLOMBIA_360.md"
    if report_path.exists():
        st.markdown(report_path.read_text(encoding="utf-8"))
    else:
        st.warning("No se encontro el informe completo.")


def sidebar_filters(tables: dict[str, pd.DataFrame]) -> tuple[tuple[pd.Timestamp, pd.Timestamp], list[str]]:
    daily = tables["daily"]
    mix = tables["mix_monthly"]
    st.sidebar.title("Panel de control")
    min_date = daily["Fecha"].min().date()
    max_date = daily["Fecha"].max().date()
    selected = st.sidebar.date_input(
        "Rango de fechas",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if len(selected) != 2:
        selected = (min_date, max_date)
    date_range = (pd.Timestamp(selected[0]), pd.Timestamp(selected[1]))
    techs_all = sorted(mix["TipoGeneracion"].dropna().unique())
    techs = st.sidebar.multiselect("Tecnologias", techs_all, default=techs_all)
    st.sidebar.divider()
    st.sidebar.caption("Fuente: datos.gov.co, XM/SIMEM. App local generada para el proyecto PULSO SIN Colombia 360.")
    return date_range, techs


def main() -> None:
    inject_css()
    tables = load_tables()
    date_range, techs = sidebar_filters(tables)
    daily_f = filter_daily(tables["daily"], date_range)
    mix_f = filter_monthly(tables["mix_monthly"], date_range, techs)

    hero()
    total_gwh = daily_f["RealGWh"].sum()
    avg_gwh = daily_f["RealGWh"].mean()
    max_day = daily_f.loc[daily_f["RealGWh"].idxmax()]
    top_tech = mix_f.groupby("TipoGeneracion", as_index=False)["RealGWh"].sum().sort_values("RealGWh", ascending=False)
    top_tech_label = top_tech.iloc[0]["TipoGeneracion"] if len(top_tech) else "NA"
    top_tech_share = top_tech.iloc[0]["RealGWh"] / top_tech["RealGWh"].sum() if len(top_tech) else np.nan

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Generacion acumulada", f"{fmt(total_gwh, 1)} GWh", "Filtro activo")
    with c2:
        kpi("Promedio diario", f"{fmt(avg_gwh, 1)} GWh", "Generacion real")
    with c3:
        kpi("Dia pico", f"{max_day['Fecha'].date()}", f"{fmt(max_day['RealGWh'], 1)} GWh")
    with c4:
        kpi("Tecnologia lider", top_tech_label, pct(top_tech_share))

    tabs = st.tabs(
        [
            "Vision 360",
            "Tecnologias",
            "Desviaciones",
            "Plantas",
            "Despacho y anomalias",
            "Mapa y 3D",
            "Forecast",
            "Informe",
        ]
    )
    with tabs[0]:
        overview_tab(tables, daily_f, mix_f)
    with tabs[1]:
        technology_tab(tables, mix_f)
    with tabs[2]:
        deviations_tab(tables, daily_f)
    with tabs[3]:
        plants_tab(tables)
    with tabs[4]:
        dispatch_anomaly_tab(tables)
    with tabs[5]:
        map_capacity_tab(tables)
    with tabs[6]:
        forecast_tab(tables)
    with tabs[7]:
        report_tab()


if __name__ == "__main__":
    main()
