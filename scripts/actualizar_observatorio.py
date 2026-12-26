"""Actualiza un SNAPSHOT nacional, sin alterar las tablas del estudio original.
Fuente pública documentada: XM/SIMEM E17D25 (consultas mensuales).
No almacena datos por planta. Ante fallo, no publica una actualización parcial.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import time
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/processed"
OUT = ROOT / "data/observatorio"
URL = "https://www.simem.co/backend-files/api/PublicData"
DATASET = "E17D25"
COLS = ["GeneracionRealEstimada", "GeneracionProgramadaDespacho", "GeneracionProgramadaRedespacho"]

def fetch_month(start: pd.Timestamp, end: pd.Timestamp) -> tuple[pd.DataFrame, dict]:
    response = requests.get(URL, params={"datasetId":DATASET,"startdate":start.strftime("%Y-%m-%d"),
                                         "enddate":end.strftime("%Y-%m-%d")}, timeout=(10, 90))
    response.raise_for_status()
    body = response.json()
    if not body.get("success") or body.get("result", {}).get("idDataset", "").upper() != DATASET:
        raise ValueError("SIMEM no confirmó el conjunto de datos solicitado")
    result = body["result"]
    records = result["records"]
    df = pd.DataFrame(records)
    if df.empty:
        return df, result["metadata"]
    required = {"Fecha","CodigoPlanta","TipoGeneracion",*COLS}
    if not required.issubset(df.columns):
        raise ValueError("Cambió el esquema de SIMEM")
    df["Fecha"] = pd.to_datetime(df["Fecha"], errors="raise").dt.normalize()
    if not df["Fecha"].between(start,end).all():
        raise ValueError("SIMEM retornó fechas fuera de la solicitud")
    if df[list(required)].isna().any().any():
        raise ValueError("SIMEM retornó campos esenciales nulos")
    for col in COLS:
        df[col] = pd.to_numeric(df[col], errors="raise")
        if not df[col].between(-1e12, 1e12).all():
            raise ValueError("Valores inválidos de generación")
    return df, result["metadata"]

def aggregate(rows: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame]:
    national=rows.groupby("Fecha")[COLS].sum().div(1e6).reset_index()
    national.columns=["Fecha","RealGWh","DespachoGWh","RedespachoGWh"]
    mix=rows.assign(Mes=rows.Fecha.dt.to_period("M").dt.to_timestamp()).groupby(
        ["Mes","TipoGeneracion"],as_index=False)["GeneracionRealEstimada"].sum()
    mix=mix.rename(columns={"GeneracionRealEstimada":"RealGWh"})
    mix["RealGWh"]/=1e6
    return national,mix

def run(end: str) -> None:
    # Reconsultamos mayo completo para no mezclar una mensualidad parcial.
    old=pd.read_csv(BASE/"daily_totals.csv",parse_dates=["Fecha"])[["Fecha","RealGWh","DespachoGWh","RedespachoGWh"]]
    oldmix=pd.read_csv(BASE/"mix_tecnologia_mensual.csv",parse_dates=["Mes"])[["Mes","TipoGeneracion","RealGWh"]]
    start=old.Fecha.max().to_period("M").start_time
    stop=pd.Timestamp(end).normalize()
    if stop < old.Fecha.max(): raise ValueError("Fin anterior al corte original")
    frames=[]; checks=[]; meta={}
    for month in pd.period_range(start,stop,freq="M"):
        low=month.start_time; high=min(month.end_time.normalize(),stop)
        rows,meta=fetch_month(low,high)
        print(f"{month}: {len(rows):,} registros",flush=True)
        if not rows.empty:
            frames.append(rows)
            checks.append({"month":str(month),"rows":len(rows),"min":str(rows.Fecha.min().date()),"max":str(rows.Fecha.max().date())})
        time.sleep(.4)
    if not frames: raise ValueError("No se recibieron datos nuevos")
    raw=pd.concat(frames,ignore_index=True)
    new,mix=aggregate(raw)
    if new.Fecha.min()!=start or new.Fecha.max()<=old.Fecha.max():
        raise ValueError("La fuente no cubre el periodo necesario")
    expected=pd.date_range(start,new.Fecha.max(),freq="D")
    if not new.Fecha.sort_values().reset_index(drop=True).equals(pd.Series(expected,name="Fecha")):
        raise ValueError("Fechas faltantes: se conserva el snapshot anterior")
    # Las series anteriores a mayo se mantienen del estudio; el solapamiento se registra.
    overlap=old.merge(new,on="Fecha",suffixes=("_original","_nuevo"))
    diff=(overlap.RealGWh_original-overlap.RealGWh_nuevo).abs()
    daily=pd.concat([old[old.Fecha<start],new],ignore_index=True).sort_values("Fecha")
    monthly=pd.concat([oldmix[oldmix.Mes<start],mix],ignore_index=True).sort_values(["Mes","TipoGeneracion"])
    # No deduplicamos silenciosamente: el conteo se conserva como advertencia.
    dup=int(raw.duplicated(["Fecha","CodigoPlanta"],keep=False).sum())
    # Validación de cobertura y conciliación contra mezcla mensual.
    bymonth=daily.assign(Mes=daily.Fecha.dt.to_period("M").dt.to_timestamp()).groupby("Mes").RealGWh.sum()
    mixmonth=monthly.groupby("Mes").RealGWh.sum()
    if (bymonth-mixmonth).abs().max()>0.01 or not bymonth.index.equals(mixmonth.index):
        raise ValueError("No concilian totales diarios y mensuales")
    snapshot={
      "source":"XM/SIMEM, E17D25", "url":"https://www.simem.co/datadetail/e17d259d-ffba-41f1-911c-d2b719a22efa",
      "api":URL,"extracted_utc":datetime.now(timezone.utc).isoformat(),
      "original_through":str((start-pd.Timedelta(days=1)).date()),
      "refresh_from":str(start.date()),"last_available":str(daily.Fecha.max().date()),
      "requested_through":str(stop.date()),"source_reported_update":meta.get("lastUpdate"),
      "new_source_rows":len(raw),"duplicate_key_rows_flagged":dup,"overlap_days":len(overlap),
      "overlap_max_abs_gwh":float(diff.max()),"month_requests":checks,
      "note":"Serie histórica combinada: se preserva el estudio hasta abril; mayo en adelante se vuelve a consultar. Los datos recientes pueden revisarse por XM; no son mediciones en directo."
    }
    OUT.mkdir(exist_ok=True,parents=True)
    # Archivos listos de una actualización validada; metadatos contienen hash de cada tabla.
    for name,df in [("daily.csv",daily),("mix_monthly.csv",monthly)]:
        data=df.to_csv(index=False,date_format="%Y-%m-%d",float_format="%.8f").encode()
        (OUT/name).write_bytes(data); snapshot[name+"_sha256"]=hashlib.sha256(data).hexdigest()
    (OUT/"source.json").write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in snapshot.items() if k!="month_requests"},ensure_ascii=False),flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hasta",required=True,help="Fecha final consultada, AAAA-MM-DD")
    run(parser.parse_args().hasta)
