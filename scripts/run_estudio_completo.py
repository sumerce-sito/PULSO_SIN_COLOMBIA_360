from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns
from copesos import es_festivo, formatear_fecha
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, mean_squared_error


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    source_root: Path
    data: Path
    processed: Path
    figures: Path
    reports: Path
    models: Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PROJECT_ROOT.parent
PATHS = ProjectPaths(
    root=PROJECT_ROOT,
    source_root=SOURCE_ROOT,
    data=PROJECT_ROOT / "data",
    processed=PROJECT_ROOT / "data" / "processed",
    figures=PROJECT_ROOT / "figures",
    reports=PROJECT_ROOT / "reports",
    models=PROJECT_ROOT / "models",
)

GEN_PATH = (
    SOURCE_ROOT
    / "01_generacion_real_programada_plantas_vtmi-tusj_E17D25"
    / "generacion_real_programada_plantas_E17D25_preparado.csv"
)
TECH_PATH = (
    SOURCE_ROOT
    / "02_parametros_tecnicos_plantas_p658-bktm_0bfc9d"
    / "parametros_tecnicos_plantas_0bfc9d_completo.csv"
)

NUM_COLS = [
    "GeneracionRealEstimada",
    "GeneracionProgramadaDespacho",
    "GeneracionProgramadaRedespacho",
]
KWH_TO_GWH = 1_000_000


def ensure_dirs() -> None:
    for path in [
        PATHS.data,
        PATHS.processed,
        PATHS.figures,
        PATHS.reports,
        PATHS.models,
    ]:
        path.mkdir(parents=True, exist_ok=True)


def parse_colombian_decimal(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    return pd.to_numeric(
        series.astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
        errors="coerce",
    )


def fmt_num(value: float, decimals: int = 1) -> str:
    if pd.isna(value):
        return "NA"
    return f"{value:,.{decimals}f}"


def fmt_pct(value: float, decimals: int = 1) -> str:
    if pd.isna(value):
        return "NA"
    return f"{value * 100:,.{decimals}f}%"


def save_csv(df: pd.DataFrame, name: str) -> Path:
    path = PATHS.processed / name
    df.to_csv(path, index=False, encoding="utf-8")
    return path


def save_fig(name: str) -> Path:
    path = PATHS.figures / name
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()
    return path


def rel(path: Path) -> str:
    return str(path.relative_to(PATHS.root)).replace("\\", "/")


def load_generation() -> pd.DataFrame:
    df = pd.read_csv(GEN_PATH)
    df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")
    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Mes"] = df["Fecha"].dt.to_period("M").dt.to_timestamp()
    df["Anio"] = df["Fecha"].dt.year
    df["DiaSemana"] = df["Fecha"].dt.day_name()
    df["GeneracionRealGWh"] = df["GeneracionRealEstimada"] / KWH_TO_GWH
    df["ProgramadaDespachoGWh"] = df["GeneracionProgramadaDespacho"] / KWH_TO_GWH
    df["ProgramadaRedespachoGWh"] = df["GeneracionProgramadaRedespacho"] / KWH_TO_GWH
    df["DesviacionRedespachoKWh"] = (
        df["GeneracionRealEstimada"] - df["GeneracionProgramadaRedespacho"]
    )
    df["DesviacionRedespachoGWh"] = df["DesviacionRedespachoKWh"] / KWH_TO_GWH
    denom = df["GeneracionProgramadaRedespacho"].replace(0, np.nan)
    df["DesviacionPctRedespacho"] = df["DesviacionRedespachoKWh"] / denom
    return df


def load_technical() -> pd.DataFrame:
    tech = pd.read_csv(TECH_PATH, dtype=str, encoding="utf-8-sig")
    tech["Fecha"] = pd.to_datetime(tech["Fecha"], errors="coerce")
    tech["FechaPublicacion"] = pd.to_datetime(tech["FechaPublicacion"], errors="coerce")
    tech["FPO"] = pd.to_datetime(tech["FPO"], errors="coerce")
    tech["CapEfectivaNeta"] = parse_colombian_decimal(tech["CapEfectivaNeta"])
    tech = tech.dropna(subset=["CodigoPlanta", "CapEfectivaNeta"])
    return tech


def plant_day_table(gen: pd.DataFrame) -> pd.DataFrame:
    keys = [
        "Fecha",
        "CodigoPlanta",
        "TipoGeneracion",
        "TipoClasificacion",
        "TipoDespachoRecurso",
    ]
    plant_day = (
        gen.groupby(keys, as_index=False)
        .agg(
            GeneracionRealEstimada=("GeneracionRealEstimada", "sum"),
            GeneracionProgramadaDespacho=("GeneracionProgramadaDespacho", "sum"),
            GeneracionProgramadaRedespacho=("GeneracionProgramadaRedespacho", "sum"),
            es_duplicado_fecha_codigo_planta=("es_duplicado_fecha_codigo_planta", "max"),
        )
        .sort_values(["Fecha", "CodigoPlanta"])
    )
    plant_day["Mes"] = plant_day["Fecha"].dt.to_period("M").dt.to_timestamp()
    plant_day["GeneracionRealGWh"] = plant_day["GeneracionRealEstimada"] / KWH_TO_GWH
    plant_day["DesviacionRedespachoKWh"] = (
        plant_day["GeneracionRealEstimada"] - plant_day["GeneracionProgramadaRedespacho"]
    )
    plant_day["DesviacionAbsRedespachoKWh"] = plant_day["DesviacionRedespachoKWh"].abs()
    denom = plant_day["GeneracionProgramadaRedespacho"].replace(0, np.nan)
    plant_day["DesviacionPctRedespacho"] = plant_day["DesviacionRedespachoKWh"] / denom
    return plant_day


def daily_tables(gen: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    daily = (
        gen.groupby("Fecha", as_index=False)
        .agg(
            GeneracionRealEstimada=("GeneracionRealEstimada", "sum"),
            GeneracionProgramadaDespacho=("GeneracionProgramadaDespacho", "sum"),
            GeneracionProgramadaRedespacho=("GeneracionProgramadaRedespacho", "sum"),
        )
        .sort_values("Fecha")
    )
    for col in NUM_COLS:
        daily[col.replace("Generacion", "Generacion") + "GWh"] = daily[col] / KWH_TO_GWH
    daily["RealGWh"] = daily["GeneracionRealEstimada"] / KWH_TO_GWH
    daily["DespachoGWh"] = daily["GeneracionProgramadaDespacho"] / KWH_TO_GWH
    daily["RedespachoGWh"] = daily["GeneracionProgramadaRedespacho"] / KWH_TO_GWH
    daily["DesviacionRedespachoGWh"] = daily["RealGWh"] - daily["RedespachoGWh"]
    daily["DesviacionAbsRedespachoGWh"] = daily["DesviacionRedespachoGWh"].abs()
    daily["DesviacionPctRedespacho"] = daily["DesviacionRedespachoGWh"] / daily[
        "RedespachoGWh"
    ].replace(0, np.nan)
    daily["MediaMovil30RealGWh"] = daily["RealGWh"].rolling(30, min_periods=7).mean()
    daily["FechaDate"] = daily["Fecha"].dt.date
    daily["EsFestivo"] = daily["FechaDate"].apply(es_festivo)
    daily["TipoDia"] = np.select(
        [
            daily["Fecha"].dt.dayofweek >= 5,
            daily["EsFestivo"],
        ],
        [
            "Fin de semana",
            "Festivo",
        ],
        default="Habil",
    )
    daily = daily.drop(columns=["FechaDate"])

    monthly = (
        daily.assign(Mes=daily["Fecha"].dt.to_period("M").dt.to_timestamp())
        .groupby("Mes", as_index=False)
        .agg(
            RealGWh=("RealGWh", "sum"),
            DespachoGWh=("DespachoGWh", "sum"),
            RedespachoGWh=("RedespachoGWh", "sum"),
            DesviacionAbsRedespachoGWh=("DesviacionAbsRedespachoGWh", "sum"),
            Dias=("Fecha", "count"),
        )
    )
    monthly["RealPromedioDiarioGWh"] = monthly["RealGWh"] / monthly["Dias"]
    monthly["DesviacionPctRedespacho"] = (
        monthly["RealGWh"] - monthly["RedespachoGWh"]
    ) / monthly["RedespachoGWh"].replace(0, np.nan)

    yearly = (
        daily.assign(Anio=daily["Fecha"].dt.year)
        .groupby("Anio", as_index=False)
        .agg(
            RealGWh=("RealGWh", "sum"),
            DespachoGWh=("DespachoGWh", "sum"),
            RedespachoGWh=("RedespachoGWh", "sum"),
            Dias=("Fecha", "count"),
        )
    )
    yearly["RealPromedioDiarioGWh"] = yearly["RealGWh"] / yearly["Dias"]
    return daily, monthly, yearly


def technology_mix(gen: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    monthly = (
        gen.groupby(["Mes", "TipoGeneracion"], as_index=False)
        .agg(RealGWh=("GeneracionRealGWh", "sum"))
        .sort_values(["Mes", "TipoGeneracion"])
    )
    monthly["Participacion"] = monthly["RealGWh"] / monthly.groupby("Mes")["RealGWh"].transform(
        "sum"
    )
    total = (
        gen.groupby("TipoGeneracion", as_index=False)
        .agg(RealGWh=("GeneracionRealGWh", "sum"), Registros=("Fecha", "count"))
        .sort_values("RealGWh", ascending=False)
    )
    total["Participacion"] = total["RealGWh"] / total["RealGWh"].sum()
    year = (
        gen.groupby(["Anio", "TipoGeneracion"], as_index=False)
        .agg(RealGWh=("GeneracionRealGWh", "sum"))
        .sort_values(["Anio", "RealGWh"], ascending=[True, False])
    )
    year["Participacion"] = year["RealGWh"] / year.groupby("Anio")["RealGWh"].transform("sum")
    return monthly, total, year


def deviation_analysis(gen: pd.DataFrame, plant_day: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    daily = (
        gen.groupby("Fecha", as_index=False)
        .agg(
            RealGWh=("GeneracionRealGWh", "sum"),
            RedespachoGWh=("ProgramadaRedespachoGWh", "sum"),
            DesviacionGWh=("DesviacionRedespachoGWh", "sum"),
        )
        .sort_values("Fecha")
    )
    daily["DesviacionAbsGWh"] = daily["DesviacionGWh"].abs()
    daily["DesviacionPct"] = daily["DesviacionGWh"] / daily["RedespachoGWh"].replace(0, np.nan)

    by_technology = (
        gen.groupby("TipoGeneracion", as_index=False)
        .agg(
            RealGWh=("GeneracionRealGWh", "sum"),
            RedespachoGWh=("ProgramadaRedespachoGWh", "sum"),
            DesviacionGWh=("DesviacionRedespachoGWh", "sum"),
        )
        .sort_values("RealGWh", ascending=False)
    )
    by_technology["DesviacionAbsGWh"] = by_technology["DesviacionGWh"].abs()
    by_technology["DesviacionPct"] = by_technology["DesviacionGWh"] / by_technology[
        "RedespachoGWh"
    ].replace(0, np.nan)

    plant_deviation = (
        plant_day.groupby(["CodigoPlanta", "TipoGeneracion"], as_index=False)
        .agg(
            RealGWh=("GeneracionRealGWh", "sum"),
            DesviacionAbsKWh=("DesviacionAbsRedespachoKWh", "sum"),
            Dias=("Fecha", "nunique"),
        )
        .sort_values("DesviacionAbsKWh", ascending=False)
    )
    plant_deviation["DesviacionAbsGWh"] = plant_deviation["DesviacionAbsKWh"] / KWH_TO_GWH
    return daily, by_technology, plant_deviation


def plant_rankings(plant_day: pd.DataFrame) -> dict[str, pd.DataFrame]:
    ranking = (
        plant_day.groupby(["CodigoPlanta", "TipoGeneracion"], as_index=False)
        .agg(
            RealGWh=("GeneracionRealGWh", "sum"),
            Dias=("Fecha", "nunique"),
            RealPromedioDiarioGWh=("GeneracionRealGWh", "mean"),
            RealStdDiarioGWh=("GeneracionRealGWh", "std"),
            DiasCero=("GeneracionRealEstimada", lambda s: int((s == 0).sum())),
            DesviacionAbsGWh=("DesviacionAbsRedespachoKWh", lambda s: s.sum() / KWH_TO_GWH),
        )
        .sort_values("RealGWh", ascending=False)
    )
    ranking["CoefVariacion"] = ranking["RealStdDiarioGWh"] / ranking[
        "RealPromedioDiarioGWh"
    ].replace(0, np.nan)
    ranking["PctDiasCero"] = ranking["DiasCero"] / ranking["Dias"]
    return {
        "ranking_plantas_generacion.csv": ranking,
        "top_plantas_generacion.csv": ranking.head(30),
        "plantas_mas_dias_cero.csv": ranking.sort_values(
            ["DiasCero", "RealGWh"], ascending=[False, False]
        ).head(30),
        "plantas_mas_variables.csv": ranking.sort_values("CoefVariacion", ascending=False).head(30),
        "plantas_mayor_desviacion.csv": ranking.sort_values(
            "DesviacionAbsGWh", ascending=False
        ).head(30),
    }


def dispatch_analysis(gen: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    monthly = (
        gen.groupby(["Mes", "TipoDespachoRecurso"], as_index=False)
        .agg(
            RealGWh=("GeneracionRealGWh", "sum"),
            RedespachoGWh=("ProgramadaRedespachoGWh", "sum"),
            DesviacionAbsGWh=("DesviacionRedespachoGWh", lambda s: s.abs().sum()),
        )
        .sort_values(["Mes", "TipoDespachoRecurso"])
    )
    monthly["Participacion"] = monthly["RealGWh"] / monthly.groupby("Mes")["RealGWh"].transform(
        "sum"
    )
    total = (
        gen.groupby("TipoDespachoRecurso", as_index=False)
        .agg(
            RealGWh=("GeneracionRealGWh", "sum"),
            RedespachoGWh=("ProgramadaRedespachoGWh", "sum"),
            DesviacionAbsGWh=("DesviacionRedespachoGWh", lambda s: s.abs().sum()),
            Registros=("Fecha", "count"),
        )
        .sort_values("RealGWh", ascending=False)
    )
    total["Participacion"] = total["RealGWh"] / total["RealGWh"].sum()
    return monthly, total


def anomaly_analysis(daily: pd.DataFrame, plant_day: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    daily = daily.copy()
    median = daily["RealGWh"].median()
    mad = np.median(np.abs(daily["RealGWh"] - median))
    daily["RobustZReal"] = 0 if mad == 0 else 0.6745 * (daily["RealGWh"] - median) / mad
    daily["AnomaliaGeneracionDiaria"] = daily["RobustZReal"].abs() >= 3.5
    daily_anomalies = daily.loc[daily["AnomaliaGeneracionDiaria"]].sort_values(
        "RobustZReal", key=lambda s: s.abs(), ascending=False
    )

    zero_real_positive_program = plant_day.loc[
        (plant_day["GeneracionRealEstimada"] == 0)
        & (plant_day["GeneracionProgramadaRedespacho"] > 0)
    ].copy()
    zero_real_positive_program["ProgramadaRedespachoGWh"] = (
        zero_real_positive_program["GeneracionProgramadaRedespacho"] / KWH_TO_GWH
    )

    extreme_deviation = plant_day.loc[
        plant_day["DesviacionAbsRedespachoKWh"]
        >= plant_day["DesviacionAbsRedespachoKWh"].quantile(0.995)
    ].sort_values("DesviacionAbsRedespachoKWh", ascending=False)
    extreme_deviation["DesviacionAbsGWh"] = (
        extreme_deviation["DesviacionAbsRedespachoKWh"] / KWH_TO_GWH
    )
    return daily_anomalies, zero_real_positive_program, extreme_deviation


def calendar_analysis(daily: pd.DataFrame) -> pd.DataFrame:
    summary = (
        daily.groupby("TipoDia", as_index=False)
        .agg(
            Dias=("Fecha", "count"),
            RealPromedioDiarioGWh=("RealGWh", "mean"),
            RealMedianaDiariaGWh=("RealGWh", "median"),
            DesviacionAbsPromedioGWh=("DesviacionAbsRedespachoGWh", "mean"),
        )
        .sort_values("RealPromedioDiarioGWh", ascending=False)
    )
    summary["ParticipacionDias"] = summary["Dias"] / summary["Dias"].sum()
    return summary


def capacity_factor_analysis(gen: pd.DataFrame, tech: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    latest_tech = (
        tech.sort_values(["CodigoPlanta", "Fecha", "FechaPublicacion"])
        .drop_duplicates("CodigoPlanta", keep="last")
        .loc[
            :,
            [
                "CodigoPlanta",
                "NombrePlanta",
                "CodigoSICAgente",
                "CapEfectivaNeta",
                "FPO",
                "TipoGeneracion",
                "TipoClasificacion",
                "TipoDespachoRecurso",
                "CodigoAreaOperativa",
                "CodigoSubAreaOperativa",
            ],
        ]
        .rename(
            columns={
                "TipoGeneracion": "TipoGeneracionTecnico",
                "TipoClasificacion": "TipoClasificacionTecnico",
                "TipoDespachoRecurso": "TipoDespachoRecursoTecnico",
            }
        )
    )
    latest_tech = latest_tech.loc[latest_tech["CapEfectivaNeta"] > 0].copy()
    plant_daily = (
        gen.groupby(["Fecha", "CodigoPlanta", "TipoGeneracion"], as_index=False)
        .agg(GeneracionRealEstimada=("GeneracionRealEstimada", "sum"))
        .merge(latest_tech, on="CodigoPlanta", how="left")
    )
    plant_daily = plant_daily.loc[plant_daily["CapEfectivaNeta"].notna()].copy()
    plant_daily["FactorUtilizacion"] = plant_daily["GeneracionRealEstimada"] / (
        plant_daily["CapEfectivaNeta"] * 24
    )
    plant_daily["GeneracionRealGWh"] = plant_daily["GeneracionRealEstimada"] / KWH_TO_GWH

    plant_summary = (
        plant_daily.groupby(
            [
                "CodigoPlanta",
                "NombrePlanta",
                "TipoGeneracion",
                "CapEfectivaNeta",
                "CodigoSICAgente",
            ],
            dropna=False,
            as_index=False,
        )
        .agg(
            Dias=("Fecha", "nunique"),
            RealGWh=("GeneracionRealGWh", "sum"),
            FactorUtilizacionPromedio=("FactorUtilizacion", "mean"),
            FactorUtilizacionP95=("FactorUtilizacion", lambda s: s.quantile(0.95)),
        )
        .sort_values("RealGWh", ascending=False)
    )
    return plant_daily, plant_summary


def build_forecast(daily: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ts = daily[["Fecha", "RealGWh"]].sort_values("Fecha").copy()
    ts["dayofweek"] = ts["Fecha"].dt.dayofweek
    ts["month"] = ts["Fecha"].dt.month
    ts["dayofyear"] = ts["Fecha"].dt.dayofyear
    ts["trend"] = np.arange(len(ts))
    ts["lag1"] = ts["RealGWh"].shift(1)
    ts["lag7"] = ts["RealGWh"].shift(7)
    ts["lag30"] = ts["RealGWh"].shift(30)
    ts["roll7"] = ts["RealGWh"].shift(1).rolling(7).mean()
    ts["roll30"] = ts["RealGWh"].shift(1).rolling(30).mean()
    ts["EsFestivo"] = ts["Fecha"].dt.date.apply(es_festivo).astype(int)
    model_df = ts.dropna().reset_index(drop=True)

    holdout_size = min(90, max(30, len(model_df) // 5))
    train = model_df.iloc[:-holdout_size].copy()
    test = model_df.iloc[-holdout_size:].copy()
    features = [
        "dayofweek",
        "month",
        "dayofyear",
        "trend",
        "lag1",
        "lag7",
        "lag30",
        "roll7",
        "roll30",
        "EsFestivo",
    ]

    model = GradientBoostingRegressor(random_state=42, n_estimators=250, max_depth=3)
    model.fit(train[features], train["RealGWh"])
    test["PrediccionModeloGWh"] = model.predict(test[features])
    test["PrediccionNaiveAyerGWh"] = test["lag1"]
    test["PrediccionNaiveSemanalGWh"] = test["lag7"]
    test["ErrorModeloGWh"] = test["RealGWh"] - test["PrediccionModeloGWh"]

    def metrics(name: str, pred_col: str) -> dict[str, float | str]:
        y_true = test["RealGWh"]
        y_pred = test[pred_col]
        return {
            "Modelo": name,
            "MAE_GWh": mean_absolute_error(y_true, y_pred),
            "RMSE_GWh": mean_squared_error(y_true, y_pred) ** 0.5,
            "MAPE": mean_absolute_percentage_error(y_true, y_pred),
        }

    metrics_df = pd.DataFrame(
        [
            metrics("GradientBoosting", "PrediccionModeloGWh"),
            metrics("Naive_ayer", "PrediccionNaiveAyerGWh"),
            metrics("Naive_semanal", "PrediccionNaiveSemanalGWh"),
        ]
    ).sort_values("MAE_GWh")

    importances = pd.DataFrame(
        {"feature": features, "importance": model.feature_importances_}
    ).sort_values("importance", ascending=False)

    joblib.dump(model, PATHS.models / "modelo_forecast_generacion_real_gwh.joblib")
    (PATHS.models / "features_forecast_generacion_real_gwh.json").write_text(
        json.dumps(features, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return test, metrics_df, importances


def make_figures(
    daily: pd.DataFrame,
    monthly: pd.DataFrame,
    tech_monthly: pd.DataFrame,
    tech_total: pd.DataFrame,
    deviation_daily: pd.DataFrame,
    top_plants: pd.DataFrame,
    zero_plants: pd.DataFrame,
    dispatch_monthly: pd.DataFrame,
    daily_anomalies: pd.DataFrame,
    calendar_summary: pd.DataFrame,
    factor_summary: pd.DataFrame,
    forecast: pd.DataFrame,
    feature_importance: pd.DataFrame,
) -> dict[str, Path]:
    sns.set_theme(style="whitegrid")
    palette = sns.color_palette("tab10")
    figures: dict[str, Path] = {}

    plt.figure(figsize=(13, 6))
    plt.plot(daily["Fecha"], daily["RealGWh"], color="#2F6B4F", linewidth=0.9, alpha=0.45, label="Diaria")
    plt.plot(
        daily["Fecha"],
        daily["MediaMovil30RealGWh"],
        color="#D45B2A",
        linewidth=2.2,
        label="Media movil 30 dias",
    )
    plt.title("Generacion real diaria del SIN")
    plt.ylabel("GWh/dia")
    plt.xlabel("")
    plt.legend()
    figures["evolucion_diaria"] = save_fig("01_generacion_diaria_tendencia.png")

    plt.figure(figsize=(13, 6))
    sns.barplot(data=monthly, x="Mes", y="RealGWh", color="#4E79A7")
    plt.title("Generacion real mensual")
    plt.ylabel("GWh/mes")
    plt.xlabel("")
    plt.xticks(rotation=70)
    figures["evolucion_mensual"] = save_fig("01_generacion_mensual.png")

    pivot_mix = tech_monthly.pivot(index="Mes", columns="TipoGeneracion", values="RealGWh").fillna(0)
    plt.figure(figsize=(13, 6))
    plt.stackplot(
        pivot_mix.index,
        [pivot_mix[c] for c in pivot_mix.columns],
        labels=pivot_mix.columns,
        colors=palette[: len(pivot_mix.columns)],
        alpha=0.88,
    )
    plt.title("Mix de generacion mensual por tecnologia")
    plt.ylabel("GWh/mes")
    plt.xlabel("")
    plt.legend(loc="upper left", ncol=3)
    figures["mix_tecnologia"] = save_fig("02_mix_tecnologia_mensual_area.png")

    plt.figure(figsize=(9, 6))
    sns.barplot(data=tech_total, x="Participacion", y="TipoGeneracion", palette="viridis", hue="TipoGeneracion", legend=False)
    plt.title("Participacion total por tecnologia")
    plt.xlabel("Participacion")
    plt.ylabel("")
    plt.gca().xaxis.set_major_formatter(lambda x, pos: f"{x:.0%}")
    figures["participacion_tecnologia"] = save_fig("02_participacion_tecnologia_total.png")

    plt.figure(figsize=(13, 6))
    plt.plot(daily["Fecha"], daily["RealGWh"], label="Real", color="#2F6B4F")
    plt.plot(daily["Fecha"], daily["RedespachoGWh"], label="Redespacho", color="#A23E48", alpha=0.8)
    plt.title("Generacion real vs programada en redespacho")
    plt.ylabel("GWh/dia")
    plt.xlabel("")
    plt.legend()
    figures["real_vs_programada"] = save_fig("03_real_vs_programada_diaria.png")

    plt.figure(figsize=(13, 5))
    colors = np.where(deviation_daily["DesviacionGWh"] >= 0, "#2F6B4F", "#A23E48")
    plt.bar(deviation_daily["Fecha"], deviation_daily["DesviacionGWh"], color=colors, width=1.0)
    plt.axhline(0, color="#333333", linewidth=0.8)
    plt.title("Desviacion diaria: real menos redespacho")
    plt.ylabel("GWh/dia")
    plt.xlabel("")
    figures["desviacion_diaria"] = save_fig("03_desviacion_diaria.png")

    plt.figure(figsize=(11, 7))
    sns.barplot(data=top_plants.head(20), x="RealGWh", y="CodigoPlanta", hue="TipoGeneracion", dodge=False)
    plt.title("Top 20 plantas por generacion real acumulada")
    plt.xlabel("GWh")
    plt.ylabel("Codigo planta")
    figures["top_plantas"] = save_fig("04_top_plantas_generacion.png")

    plt.figure(figsize=(11, 7))
    sns.barplot(data=zero_plants.head(20), x="DiasCero", y="CodigoPlanta", hue="TipoGeneracion", dodge=False)
    plt.title("Top 20 plantas con mas dias de generacion real cero")
    plt.xlabel("Dias")
    plt.ylabel("Codigo planta")
    figures["plantas_cero"] = save_fig("04_plantas_mas_dias_cero.png")

    pivot_dispatch = dispatch_monthly.pivot(
        index="Mes", columns="TipoDespachoRecurso", values="RealGWh"
    ).fillna(0)
    plt.figure(figsize=(13, 6))
    plt.stackplot(
        pivot_dispatch.index,
        [pivot_dispatch[c] for c in pivot_dispatch.columns],
        labels=pivot_dispatch.columns,
        colors=["#4E79A7", "#F28E2B"][: len(pivot_dispatch.columns)],
        alpha=0.88,
    )
    plt.title("Generacion mensual por tipo de despacho")
    plt.ylabel("GWh/mes")
    plt.xlabel("")
    plt.legend(loc="upper left")
    figures["despacho_tipo"] = save_fig("05_despacho_tipo_mensual.png")

    plt.figure(figsize=(13, 6))
    plt.plot(daily["Fecha"], daily["RealGWh"], color="#4E79A7", alpha=0.65)
    if not daily_anomalies.empty:
        plt.scatter(
            daily_anomalies["Fecha"],
            daily_anomalies["RealGWh"],
            color="#D62728",
            label="Anomalia robust z >= 3.5",
            zorder=3,
        )
    plt.title("Dias anomalos por generacion real diaria")
    plt.ylabel("GWh/dia")
    plt.xlabel("")
    plt.legend()
    figures["anomalias_diarias"] = save_fig("06_anomalias_diarias.png")

    plt.figure(figsize=(8, 5))
    sns.barplot(data=calendar_summary, x="TipoDia", y="RealPromedioDiarioGWh", color="#59A14F")
    plt.title("Generacion promedio diaria por tipo de dia")
    plt.ylabel("GWh/dia")
    plt.xlabel("")
    figures["habiles_festivos"] = save_fig("07_habiles_festivos.png")

    factor_top = factor_summary.dropna(subset=["FactorUtilizacionPromedio"]).query(
        "Dias >= 30 and FactorUtilizacionPromedio <= 1.5"
    ).sort_values("FactorUtilizacionPromedio", ascending=False).head(20)
    plt.figure(figsize=(11, 7))
    sns.barplot(
        data=factor_top,
        x="FactorUtilizacionPromedio",
        y="CodigoPlanta",
        hue="TipoGeneracion",
        dodge=False,
    )
    plt.title("Top plantas por factor de utilizacion promedio")
    plt.xlabel("Factor de utilizacion")
    plt.ylabel("Codigo planta")
    plt.gca().xaxis.set_major_formatter(lambda x, pos: f"{x:.0%}")
    figures["factor_utilizacion"] = save_fig("08_factor_utilizacion_top.png")

    plt.figure(figsize=(13, 6))
    plt.plot(forecast["Fecha"], forecast["RealGWh"], label="Real", color="#2F6B4F", linewidth=2)
    plt.plot(
        forecast["Fecha"],
        forecast["PrediccionModeloGWh"],
        label="Modelo",
        color="#D45B2A",
        linewidth=2,
    )
    plt.plot(
        forecast["Fecha"],
        forecast["PrediccionNaiveSemanalGWh"],
        label="Naive semanal",
        color="#4E79A7",
        alpha=0.7,
    )
    plt.title("Pronostico en holdout: generacion real diaria")
    plt.ylabel("GWh/dia")
    plt.xlabel("")
    plt.legend()
    figures["forecast_holdout"] = save_fig("09_forecast_holdout.png")

    plt.figure(figsize=(9, 5))
    sns.barplot(data=feature_importance, x="importance", y="feature", color="#9467BD")
    plt.title("Importancia de variables del modelo")
    plt.xlabel("Importancia")
    plt.ylabel("")
    figures["feature_importance"] = save_fig("09_feature_importance.png")
    return figures


def build_dashboard(
    daily: pd.DataFrame,
    tech_monthly: pd.DataFrame,
    forecast: pd.DataFrame,
    tech_total: pd.DataFrame,
) -> Path:
    html_path = PATHS.reports / "dashboard_interactivo_pulso_sin.html"
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=daily["Fecha"], y=daily["RealGWh"], mode="lines", name="Real GWh"))
    fig1.add_trace(
        go.Scatter(
            x=daily["Fecha"],
            y=daily["MediaMovil30RealGWh"],
            mode="lines",
            name="Media movil 30d",
        )
    )
    fig1.update_layout(title="Generacion real diaria", yaxis_title="GWh/dia")

    pivot_mix = tech_monthly.pivot(index="Mes", columns="TipoGeneracion", values="RealGWh").fillna(0)
    fig2 = go.Figure()
    for col in pivot_mix.columns:
        fig2.add_trace(
            go.Scatter(
                x=pivot_mix.index,
                y=pivot_mix[col],
                mode="lines",
                stackgroup="one",
                name=col,
            )
        )
    fig2.update_layout(title="Mix mensual por tecnologia", yaxis_title="GWh/mes")

    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=tech_total["TipoGeneracion"], y=tech_total["RealGWh"], name="GWh"))
    fig3.update_layout(title="Generacion acumulada por tecnologia", yaxis_title="GWh")

    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(x=forecast["Fecha"], y=forecast["RealGWh"], name="Real", mode="lines"))
    fig4.add_trace(
        go.Scatter(
            x=forecast["Fecha"],
            y=forecast["PrediccionModeloGWh"],
            name="Modelo",
            mode="lines",
        )
    )
    fig4.update_layout(title="Forecast holdout", yaxis_title="GWh/dia")

    parts = [
        "<html><head><meta charset='utf-8'><title>PULSO SIN Colombia 360</title></head><body>",
        "<h1>PULSO SIN Colombia 360</h1>",
        "<p>Dashboard interactivo generado localmente.</p>",
        fig1.to_html(full_html=False, include_plotlyjs="cdn"),
        fig2.to_html(full_html=False, include_plotlyjs=False),
        fig3.to_html(full_html=False, include_plotlyjs=False),
        fig4.to_html(full_html=False, include_plotlyjs=False),
        "</body></html>",
    ]
    html_path.write_text("\n".join(parts), encoding="utf-8")
    return html_path


def write_reports(
    gen: pd.DataFrame,
    tech: pd.DataFrame,
    daily: pd.DataFrame,
    monthly: pd.DataFrame,
    yearly: pd.DataFrame,
    tech_total: pd.DataFrame,
    tech_year: pd.DataFrame,
    deviation_daily: pd.DataFrame,
    deviation_technology: pd.DataFrame,
    plant_tables: dict[str, pd.DataFrame],
    dispatch_total: pd.DataFrame,
    daily_anomalies: pd.DataFrame,
    zero_real_positive_program: pd.DataFrame,
    extreme_deviation: pd.DataFrame,
    calendar_summary: pd.DataFrame,
    factor_summary: pd.DataFrame,
    forecast_metrics: pd.DataFrame,
    feature_importance: pd.DataFrame,
    dashboard_path: Path,
    figures: dict[str, Path],
) -> None:
    start = daily["Fecha"].min()
    end = daily["Fecha"].max()
    total_gwh = daily["RealGWh"].sum()
    avg_daily = daily["RealGWh"].mean()
    top_tech = tech_total.iloc[0]
    best_model = forecast_metrics.iloc[0]
    worst_dev_day = deviation_daily.sort_values("DesviacionAbsGWh", ascending=False).iloc[0]
    top_plant = plant_tables["top_plantas_generacion.csv"].iloc[0]

    summary = [
        "# PULSO SIN Colombia 360",
        "",
        "Estudio integral de generacion electrica del Sistema Interconectado Nacional con datos de XM/SIMEM federados en datos.gov.co.",
        "",
        "## Resumen ejecutivo",
        "",
        f"- Periodo analizado: {formatear_fecha(start.date())} a {formatear_fecha(end.date())}.",
        f"- Registros de generacion: {len(gen):,}. Plantas observadas: {gen['CodigoPlanta'].nunique():,}.",
        f"- Generacion real acumulada: {fmt_num(total_gwh, 1)} GWh.",
        f"- Generacion real promedio diaria: {fmt_num(avg_daily, 1)} GWh/dia.",
        f"- Tecnologia dominante: {top_tech['TipoGeneracion']} con {fmt_pct(top_tech['Participacion'])} del total.",
        f"- Planta con mayor generacion acumulada: {top_plant['CodigoPlanta']} ({top_plant['TipoGeneracion']}) con {fmt_num(top_plant['RealGWh'])} GWh.",
        f"- Dia con mayor desviacion absoluta contra redespacho: {worst_dev_day['Fecha'].date()} ({fmt_num(worst_dev_day['DesviacionAbsGWh'])} GWh).",
        f"- Mejor modelo de forecast en holdout: {best_model['Modelo']} con MAE={fmt_num(best_model['MAE_GWh'], 2)} GWh y MAPE={fmt_pct(best_model['MAPE'], 2)}.",
        "",
        "## Entregables",
        "",
        f"- Dashboard interactivo: [{dashboard_path.name}]({rel(dashboard_path)}).",
        "- Datos derivados en `data/processed/`.",
        "- Figuras en `figures/`.",
        "- Modelo serializado en `models/modelo_forecast_generacion_real_gwh.joblib`.",
        "",
        "## 1. Evolucion de la generacion real",
        "",
        "Se agrego la generacion real diaria, mensual y anual. Para lectura sectorial, las mediciones se expresan en GWh.",
        "",
        yearly.to_markdown(index=False),
        "",
        f"Figura principal: [{figures['evolucion_diaria'].name}]({rel(figures['evolucion_diaria'])}).",
        "",
        "## 2. Participacion por tecnologia",
        "",
        tech_total.assign(ParticipacionPct=tech_total["Participacion"] * 100)
        .drop(columns=["Participacion"])
        .to_markdown(index=False),
        "",
        f"Figura principal: [{figures['mix_tecnologia'].name}]({rel(figures['mix_tecnologia'])}).",
        "",
        "## 3. Generacion real vs programada",
        "",
        "La desviacion se calcula como `GeneracionRealEstimada - GeneracionProgramadaRedespacho`.",
        "",
        deviation_technology.assign(DesviacionPct=deviation_technology["DesviacionPct"] * 100)
        .to_markdown(index=False),
        "",
        f"Figura principal: [{figures['real_vs_programada'].name}]({rel(figures['real_vs_programada'])}).",
        "",
        "## 4. Ranking de plantas",
        "",
        plant_tables["top_plantas_generacion.csv"].head(15).to_markdown(index=False),
        "",
        f"Figura principal: [{figures['top_plantas'].name}]({rel(figures['top_plantas'])}).",
        "",
        "## 5. Despachado centralmente vs no despachado",
        "",
        dispatch_total.assign(ParticipacionPct=dispatch_total["Participacion"] * 100)
        .drop(columns=["Participacion"])
        .to_markdown(index=False),
        "",
        f"Figura principal: [{figures['despacho_tipo'].name}]({rel(figures['despacho_tipo'])}).",
        "",
        "## 6. Analisis de anomalias",
        "",
        f"- Dias anomalos por generacion diaria robust-z: {len(daily_anomalies):,}.",
        f"- Registros planta-dia con real cero y redespacho positivo: {len(zero_real_positive_program):,}.",
        f"- Registros en percentil 99.5 de desviacion absoluta: {len(extreme_deviation):,}.",
        "",
        daily_anomalies.head(20)[
            ["Fecha", "RealGWh", "RedespachoGWh", "DesviacionAbsRedespachoGWh", "RobustZReal"]
        ].to_markdown(index=False),
        "",
        f"Figura principal: [{figures['anomalias_diarias'].name}]({rel(figures['anomalias_diarias'])}).",
        "",
        "## 7. Dias habiles, fines de semana y festivos",
        "",
        "Se uso `copesos.es_festivo` para clasificar festivos en Colombia.",
        "",
        calendar_summary.assign(ParticipacionDiasPct=calendar_summary["ParticipacionDias"] * 100)
        .drop(columns=["ParticipacionDias"])
        .to_markdown(index=False),
        "",
        f"Figura principal: [{figures['habiles_festivos'].name}]({rel(figures['habiles_festivos'])}).",
        "",
        "## 8. Cruce con parametros tecnicos",
        "",
        "Se cruzo la generacion con la ultima ficha tecnica disponible por `CodigoPlanta`. El factor de utilizacion se calcula como `kWh reales diarios / (CapEfectivaNeta * 24)`; se asume que `CapEfectivaNeta` esta en kW y solo se calcula cuando la capacidad es mayor que cero.",
        "",
        factor_summary.head(15).to_markdown(index=False),
        "",
        f"Figura principal: [{figures['factor_utilizacion'].name}]({rel(figures['factor_utilizacion'])}).",
        "",
        "## 9. Forecasting",
        "",
        "Se entreno un modelo `GradientBoostingRegressor` con validacion temporal. Se comparo contra baseline naive de ayer y baseline naive semanal.",
        "",
        forecast_metrics.assign(MAPE_pct=forecast_metrics["MAPE"] * 100)
        .drop(columns=["MAPE"])
        .to_markdown(index=False),
        "",
        "Variables mas importantes:",
        "",
        feature_importance.to_markdown(index=False),
        "",
        f"Figura principal: [{figures['forecast_holdout'].name}]({rel(figures['forecast_holdout'])}).",
        "",
        "## Riesgos y limites",
        "",
        "- `TipoClasificacion` tiene cambios historicos de semantica; para tecnologia se recomienda `TipoGeneracion`.",
        "- Hay 18 filas marcadas como duplicadas por `Fecha + CodigoPlanta`; para agregados de sistema el impacto es pequeno, pero para planta-dia deben revisarse.",
        "- El cruce de capacidad usa la ultima ficha tecnica disponible por planta, no una ficha historica exacta para cada fecha.",
        "- El forecast es un primer modelo de referencia, no un sistema productivo. Requiere monitoreo, backtesting recurrente y reglas de rollback.",
    ]
    (PATHS.reports / "ESTUDIO_COMPLETO_PULSO_SIN_COLOMBIA_360.md").write_text(
        "\n".join(summary), encoding="utf-8"
    )

    methodology = [
        "# Metodologia",
        "",
        "## Flujo",
        "",
        "1. Carga del CSV preparado E17D25.",
        "2. Conversion a fechas y unidades GWh.",
        "3. Agregacion diaria, mensual, anual, por tecnologia, por planta y por tipo de despacho.",
        "4. Auditoria de desviaciones y anomalias.",
        "5. Clasificacion calendario con `copesos.es_festivo`.",
        "6. Cruce con parametros tecnicos 0bfc9d para estimar factor de utilizacion.",
        "7. Entrenamiento y evaluacion temporal de forecasting.",
        "",
        "## Decision de calidad",
        "",
        "Estado: `pass-with-risk`. Los datos son adecuados para analisis descriptivo y modelos exploratorios. Se requiere cautela en analisis planta-dia por duplicados y en factor de utilizacion por uso de ficha tecnica actual.",
    ]
    (PATHS.reports / "METODOLOGIA.md").write_text("\n".join(methodology), encoding="utf-8")

    dictionary = [
        "# Diccionario de datos derivados",
        "",
        "- `daily_totals.csv`: totales diarios del SIN.",
        "- `monthly_totals.csv`: agregados mensuales.",
        "- `yearly_totals.csv`: agregados anuales.",
        "- `mix_tecnologia_mensual.csv`: generacion mensual por tecnologia.",
        "- `participacion_tecnologia_total.csv`: participacion acumulada por tecnologia.",
        "- `desviacion_diaria.csv`: real vs redespacho diario.",
        "- `ranking_plantas_generacion.csv`: ranking de plantas.",
        "- `despacho_mensual.csv`: generacion por tipo de despacho.",
        "- `anomalias_dias.csv`: dias anomalos por generacion total.",
        "- `cero_real_programado_positivo.csv`: planta-dia con real cero y redespacho positivo.",
        "- `factor_utilizacion_planta_dia.csv`: estimacion de factor de utilizacion por planta-dia.",
        "- `forecast_holdout.csv`: predicciones en ventana de prueba.",
    ]
    (PATHS.reports / "DICCIONARIO_DATOS.md").write_text("\n".join(dictionary), encoding="utf-8")

    github_notes = [
        "# Preparacion para GitHub",
        "",
        "Estado actual: proyecto local listo para versionar.",
        "",
        "Sugerencia de commit inicial:",
        "",
        "```powershell",
        "git init",
        "git add PULSO_SIN_COLOMBIA_360",
        "git commit -m \"Estudio integral de generacion electrica SIN Colombia\"",
        "```",
        "",
        "Antes de publicar, revisar si los CSV grandes deben ir a Git LFS o si se publica solo una muestra y los scripts de reproduccion.",
    ]
    (PATHS.reports / "PREPARACION_GITHUB.md").write_text("\n".join(github_notes), encoding="utf-8")


def write_project_readme() -> None:
    readme = [
        "# PULSO SIN Colombia 360",
        "",
        "Estudio integral de generacion electrica del Sistema Interconectado Nacional de Colombia.",
        "",
        "## Como regenerar el estudio",
        "",
        "```powershell",
        "python scripts\\run_estudio_completo.py",
        "```",
        "",
        "## Estructura",
        "",
        "- `data/processed/`: tablas analiticas derivadas.",
        "- `figures/`: graficas del estudio.",
        "- `reports/`: informes Markdown y dashboard HTML.",
        "- `models/`: modelo de forecasting y lista de features.",
        "- `scripts/`: pipeline reproducible.",
        "",
        "## Reporte principal",
        "",
        "Abrir `reports/ESTUDIO_COMPLETO_PULSO_SIN_COLOMBIA_360.md`.",
    ]
    (PATHS.root / "README.md").write_text("\n".join(readme), encoding="utf-8")

    requirements = [
        "pandas",
        "numpy",
        "matplotlib",
        "seaborn",
        "scikit-learn",
        "statsmodels",
        "plotly",
        "joblib",
        "copesos==0.2.0",
        "tabulate",
    ]
    (PATHS.root / "requirements.txt").write_text("\n".join(requirements), encoding="utf-8")

    gitignore = [
        "__pycache__/",
        "*.pyc",
        ".ipynb_checkpoints/",
        ".venv/",
        "venv/",
    ]
    (PATHS.root / ".gitignore").write_text("\n".join(gitignore), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    write_project_readme()

    gen = load_generation()
    tech = load_technical()
    plant_day = plant_day_table(gen)
    daily, monthly, yearly = daily_tables(gen)
    tech_monthly, tech_total, tech_year = technology_mix(gen)
    deviation_daily, deviation_technology, plant_deviation = deviation_analysis(gen, plant_day)
    plant_tables = plant_rankings(plant_day)
    dispatch_monthly, dispatch_total = dispatch_analysis(gen)
    daily_anomalies, zero_real_positive_program, extreme_deviation = anomaly_analysis(
        daily, plant_day
    )
    calendar_summary = calendar_analysis(daily)
    factor_daily, factor_summary = capacity_factor_analysis(gen, tech)
    forecast, forecast_metrics, feature_importance = build_forecast(daily)

    save_csv(daily.drop(columns=["MediaMovil30RealGWh"]), "daily_totals.csv")
    save_csv(monthly, "monthly_totals.csv")
    save_csv(yearly, "yearly_totals.csv")
    save_csv(tech_monthly, "mix_tecnologia_mensual.csv")
    save_csv(tech_total, "participacion_tecnologia_total.csv")
    save_csv(tech_year, "participacion_tecnologia_anual.csv")
    save_csv(deviation_daily, "desviacion_diaria.csv")
    save_csv(deviation_technology, "desviacion_por_tecnologia.csv")
    save_csv(plant_deviation, "desviacion_por_planta.csv")
    for filename, table in plant_tables.items():
        save_csv(table, filename)
    save_csv(dispatch_monthly, "despacho_mensual.csv")
    save_csv(dispatch_total, "despacho_total.csv")
    save_csv(daily_anomalies, "anomalias_dias.csv")
    save_csv(zero_real_positive_program, "cero_real_programado_positivo.csv")
    save_csv(extreme_deviation, "anomalias_desviacion_extrema.csv")
    save_csv(calendar_summary, "resumen_habiles_festivos.csv")
    save_csv(factor_daily, "factor_utilizacion_planta_dia.csv")
    save_csv(factor_summary, "factor_utilizacion_resumen_planta.csv")
    save_csv(forecast, "forecast_holdout.csv")
    save_csv(forecast_metrics, "forecast_metrics.csv")
    save_csv(feature_importance, "forecast_feature_importance.csv")

    figures = make_figures(
        daily,
        monthly,
        tech_monthly,
        tech_total,
        deviation_daily,
        plant_tables["top_plantas_generacion.csv"],
        plant_tables["plantas_mas_dias_cero.csv"],
        dispatch_monthly,
        daily_anomalies,
        calendar_summary,
        factor_summary,
        forecast,
        feature_importance,
    )
    dashboard_path = build_dashboard(daily, tech_monthly, forecast, tech_total)
    write_reports(
        gen,
        tech,
        daily,
        monthly,
        yearly,
        tech_total,
        tech_year,
        deviation_daily,
        deviation_technology,
        plant_tables,
        dispatch_total,
        daily_anomalies,
        zero_real_positive_program,
        extreme_deviation,
        calendar_summary,
        factor_summary,
        forecast_metrics,
        feature_importance,
        dashboard_path,
        figures,
    )

    manifest = {
        "project": "PULSO_SIN_COLOMBIA_360",
        "source_generation_csv": str(GEN_PATH),
        "source_technical_csv": str(TECH_PATH),
        "generation_rows": int(len(gen)),
        "technical_rows": int(len(tech)),
        "date_min": str(daily["Fecha"].min().date()),
        "date_max": str(daily["Fecha"].max().date()),
        "processed_files": sorted(p.name for p in PATHS.processed.glob("*.csv")),
        "figures": sorted(p.name for p in PATHS.figures.glob("*.png")),
        "reports": sorted(p.name for p in PATHS.reports.glob("*")),
        "models": sorted(p.name for p in PATHS.models.glob("*")),
    }
    (PATHS.root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
