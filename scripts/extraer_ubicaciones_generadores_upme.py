from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
GEOJSON_PATH = ROOT / "data" / "upme_proyectos_generacion_xm_layer24_all.geojson"
RANKING_PATH = ROOT / "data" / "processed" / "ranking_plantas_generacion.csv"
OUT_LOCATIONS = ROOT / "data" / "processed" / "generadores_ubicaciones_upme_xm.csv"
OUT_MATCH = ROOT / "data" / "processed" / "generadores_ubicaciones_match_e17d25.csv"
OUT_MISSING = ROOT / "data" / "processed" / "generadores_sin_ubicacion_match_directo.csv"
OUT_REPORT = ROOT / "reports" / "FUENTE_UBICACIONES_GENERADORES.md"


def normalize_text(value: object) -> str:
    text = "" if pd.isna(value) else str(value)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return " ".join(text.upper().strip().split())


def build_locations() -> None:
    features = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))["features"]
    rows = []
    for feature in features:
        props = feature.get("properties") or {}
        geom = feature.get("geometry") or {}
        coords = geom.get("coordinates") or [None, None]
        row = dict(props)
        row["longitude"] = coords[0]
        row["latitude"] = coords[1]
        rows.append(row)

    locations = pd.DataFrame(rows)
    for column in ["fecha_operacion", "fecha"]:
        locations[column] = pd.to_datetime(
            locations[column], unit="ms", errors="coerce"
        ).dt.strftime("%Y-%m-%d")

    locations["codigo_sic"] = locations["codigo_sic"].astype(str).str.strip().str.upper()
    locations["estado_recurso_norm"] = locations["estado_recurso"].map(normalize_text)
    locations["tipo_generacion_norm"] = locations["tipo_generacion"].map(normalize_text)
    locations.to_csv(OUT_LOCATIONS, index=False, encoding="utf-8")

    ranking = pd.read_csv(RANKING_PATH)
    ranking["CodigoPlanta"] = ranking["CodigoPlanta"].astype(str).str.strip().str.upper()
    locations_operating = locations[locations["estado_recurso_norm"].eq("OPERACION")].copy()

    match = ranking.merge(
        locations,
        left_on="CodigoPlanta",
        right_on="codigo_sic",
        how="left",
        indicator=True,
    )
    match["tiene_ubicacion_upme"] = match["_merge"].eq("both")
    match = match.drop(columns=["_merge"])
    match.to_csv(OUT_MATCH, index=False, encoding="utf-8")

    missing = match.loc[
        ~match["tiene_ubicacion_upme"], ["CodigoPlanta", "TipoGeneracion", "RealGWh", "Dias"]
    ].sort_values("RealGWh", ascending=False)
    missing.to_csv(OUT_MISSING, index=False, encoding="utf-8")

    coverage = match.loc[match["tiene_ubicacion_upme"], "RealGWh"].sum() / match["RealGWh"].sum()
    states = locations["estado_recurso_norm"].value_counts(dropna=False)
    technologies = locations_operating["tipo_generacion_norm"].value_counts(dropna=False)
    matched_states = match.loc[match["tiene_ubicacion_upme"], "estado_recurso_norm"].value_counts(dropna=False)

    report = [
        "# Fuente de ubicaciones de generadores",
        "",
        "## Fuente oficial encontrada",
        "",
        "- Entidad: UPME, geovisor **Generacion en Colombia**.",
        "- Capa: `Proyectos de generacion (XM)`.",
        "- ArcGIS REST: `https://geo.upme.gov.co/server/rest/services/Capas_EnergiaElectrica/proyectos_generacion_xm/FeatureServer/24`.",
        "- Tipo de geometria: puntos.",
        "- Sistema usado en el GeoJSON exportado: WGS84 con columnas `longitude` y `latitude`.",
        "",
        "## Cobertura extraida",
        "",
        f"- Registros geograficos totales UPME/XM: {len(locations):,}.",
        f"- Registros en OPERACION: {len(locations_operating):,}.",
        f"- Plantas del estudio E17D25: {ranking['CodigoPlanta'].nunique():,}.",
        f"- Plantas del estudio con ubicacion exacta por `CodigoPlanta = codigo_sic`: {int(match['tiene_ubicacion_upme'].sum()):,}.",
        f"- Plantas del estudio sin match directo en la capa UPME/XM: {len(missing):,}.",
        f"- Cobertura ponderada por generacion real: {coverage:.2%}.",
        "",
        "## Estados en la capa",
        "",
        states.to_markdown(),
        "",
        "## Estados de las plantas del estudio con ubicacion",
        "",
        matched_states.to_markdown(),
        "",
        "## Tecnologias en operacion",
        "",
        technologies.to_markdown(),
        "",
        "## Plantas del estudio sin match directo",
        "",
        missing.head(80).to_markdown(index=False),
        "",
        "## Archivos creados",
        "",
        f"- `{OUT_LOCATIONS.relative_to(ROOT)}`: ubicaciones completas extraidas de UPME/XM.",
        f"- `{OUT_MATCH.relative_to(ROOT)}`: ranking del estudio cruzado con ubicaciones.",
        f"- `{OUT_MISSING.relative_to(ROOT)}`: plantas del estudio sin match directo.",
        "",
        "## Nota metodologica",
        "",
        "Estas coordenadas provienen de una capa oficial del geovisor UPME. Para las plantas sin match directo por codigo SIC no se asigno coordenada aproximada; deben revisarse con conciliacion manual por nombre, agente, municipio o fuente adicional.",
    ]
    OUT_REPORT.write_text("\n".join(report), encoding="utf-8")

    print(f"registros_geo={len(locations)}")
    print(f"operacion={len(locations_operating)}")
    print(f"plantas_estudio={ranking['CodigoPlanta'].nunique()}")
    print(f"match_directo={int(match['tiene_ubicacion_upme'].sum())}")
    print(f"sin_match={len(missing)}")
    print(f"cobertura_gwh={coverage:.4f}")


if __name__ == "__main__":
    build_locations()
