"""PULSO SIN 360 — entrada independiente para Streamlit Community Cloud."""
from __future__ import annotations
import os
import base64
from pathlib import Path
import html
import json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from observatorio_core import (
    SOURCE, ORIGINAL, TECH_LABELS, COLORS, ROOT, load_snapshot, summary, number, pct, date_text,
    baseline_month, simulate, forecast_replay, answer, cloud_explain, report_pdf,
)

st.set_page_config(page_title="PULSO SIN 360 | Inteligencia energética",page_icon="⚡",layout="wide",initial_sidebar_state="collapsed")
COLORS={"Hidraulica":"#007F79","Termica":"#D8952E","Solar":"#78B72E","Cogenerador":"#718EA4","Eolica":"#8C7BB0"}
BG="#F1F0E9"; PANEL="#FFFFFF"; CYAN="#007F79"; INK="#172B2C"; MUTED="#586C69"; GOLD="#DA891C"
STYLE="""
<style>
:root {--ink:#172b2c;--paper:#f1f0e9;--accent:#bbff42;}
.stApp {background:#f1f0e9;color:#172b2c;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1500px;padding:1.7rem 2.8rem 4rem;}
[data-testid="stSidebar"] {background:#e4e8de;}
.stApp h1,.stApp h2,.stApp h3 {letter-spacing:-.055em;color:#172b2c;font-weight:800;}
.stApp h2 {font-size:clamp(1.65rem,2.8vw,2.25rem);}
.stApp a {color:#007f79;}
[data-testid="stMarkdownContainer"] p {line-height:1.55;}
.pulse-mast {display:flex;justify-content:space-between;align-items:center;padding:10px 0 13px;border-bottom:2px solid #172b2c;gap:12px;}
.pulse-brand {display:flex;align-items:center;gap:12px;}
.pulse-icon {height:52px;width:52px;background:#172b2c;border-radius:12px;display:grid;place-items:center;flex-shrink:0;}
.pulse-title {font-size:clamp(1.25rem,3vw,2rem);font-weight:900;letter-spacing:-.07em;line-height:.95;}
.pulse-title span {color:#007f79;}
.pulse-sub {font:700 .67rem/1.4 Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;margin-top:5px;color:#586c69;}
.data-stamp {text-align:right;color:#586c69;font-size:.72rem;line-height:1.4;letter-spacing:.04em;}
.data-stamp b {color:#172b2c;font-size:.85rem;display:block;}
.hero-console {position:relative;overflow:hidden;display:grid;grid-template-columns:1.1fr .9fr;align-items:center;border-radius:24px;color:#f9ffe9;background:radial-gradient(ellipse at 80% 48%,#335a41 0%,#173e35 37%,#102d29 70%);min-height:360px;padding:clamp(22px,3.7vw,48px);box-shadow:0 15px 35px #172b2c25;}
.hero-copy {position:relative;z-index:2;}
.hero-id {display:flex;align-items:center;gap:8px;color:#bbff42;font-size:.72rem;letter-spacing:.14em;font-weight:800;text-transform:uppercase;}
.hero-id:before {content:"";width:8px;height:8px;border:2px solid #bbff42;border-radius:50%;display:inline-block;}
.hero-head {color:#f9ffe9!important;font-size:clamp(2.2rem,5vw,4.5rem);font-weight:850;letter-spacing:-.07em;line-height:.93;margin:18px 0 15px;}
.hero-reading {font-size:clamp(3.7rem,8vw,7rem);letter-spacing:-.09em;font-weight:900;color:#bbff42;line-height:.9;font-variant-numeric:tabular-nums;}
.hero-reading small {font-size:clamp(1.1rem,2vw,1.9rem);letter-spacing:-.05em;font-weight:600;color:#d2f0d8;margin-left:9px;}
.hero-label {color:#d2f0d8;font-size:.85rem;margin:10px 0 17px;}
.hero-spark {max-width:340px;display:grid;grid-template-columns:1fr;gap:4px;}
.hero-spark svg {width:100%;height:55px;overflow:visible;}
.hero-spark-caption {display:flex;justify-content:space-between;font-size:.68rem;color:#c2d9c4;text-transform:uppercase;letter-spacing:.06em;}
.map-wrap {position:relative;min-width:0;text-align:center;}
.map-wrap svg {display:block;width:100%;max-height:360px;margin:auto;}
.map-note {color:#c2d9c4;font-size:.66rem;line-height:1.3;letter-spacing:.04em;}
.kpis {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:2px 0 10px;}
.kpi {min-height:114px;border:1px solid #d9ded0;background:#fffefa;border-radius:15px;padding:17px 18px;overflow:hidden;}
.kpi .label {color:#586c69;font-size:.67rem;text-transform:uppercase;letter-spacing:.075em;font-weight:750;}
.kpi .value {color:#172b2c;font-size:clamp(1.25rem,2.7vw,2.05rem);font-weight:850;line-height:1.05;margin:10px 0 6px;overflow-wrap:anywhere;letter-spacing:-.055em;}
.kpi .detail {color:#00776c;font-size:.78rem;line-height:1.35;}
.sectiontag {font-size:.69rem;color:#007f79;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin:10px 0 3px;}
.insight {border-left:4px solid #007f79;background:#e5ebdd;border-radius:0 12px 12px 0;padding:14px 18px;line-height:1.5;color:#172b2c;font-size:1rem;margin:.6rem 0 1rem;}
.matrix {background:#fffefa;border:1px solid #d9ded0;border-radius:17px;padding:20px;min-height:340px;}
.matrix .matrix-title {font-size:.7rem;font-weight:800;letter-spacing:.11em;text-transform:uppercase;color:#586c69;}
.matrix .matrix-big {font-size:clamp(2.2rem,4vw,3.4rem);color:#007f79;font-weight:900;letter-spacing:-.08em;line-height:1.2;}
.matrix-stack {display:flex;gap:2px;height:18px;border-radius:6px;overflow:hidden;margin:10px 0 17px;}
.matrix-row {display:grid;grid-template-columns:9px 1fr auto;gap:10px;align-items:center;padding:10px 0;border-bottom:1px solid #e9ece4;font-size:.85rem;color:#172b2c;}
.matrix-row:last-child{border:0;}
.matrix-row i{width:9px;height:9px;border-radius:50%;}
.matrix-row strong{font-variant-numeric:tabular-nums;}
.channel-caption {font-size:.72rem;color:#586c69;margin-top:12px;line-height:1.4;}
div[data-testid="stRadio"] [role="radiogroup"] {gap:8px!important;flex-wrap:wrap!important;}
[data-testid="stRadioOption"] {border:1px solid #d4dbce;border-radius:100px;padding:7px 14px!important;background:#fffefa;font-weight:650;min-height:42px;}
[data-testid="stRadioOption"][data-selected="true"] {background:#172b2c;border-color:#172b2c;}
[data-testid="stRadioOption"][data-selected="true"] p {color:#f9ffe9;}
[data-testid="stRadioOption"]>div>div:first-child:not([data-testid]) {display:none;}
[data-testid="stRadioOption"] p{font-size:.87rem;font-weight:650;margin:0;}
[data-testid="stRadioOption"]:focus-within{outline:2px solid #007f79;outline-offset:2px;}
div[data-testid="stButton"] button, div[data-testid="stDownloadButton"] button {min-height:48px;border-radius:10px;font-weight:700;}
[data-testid="stPlotlyChart"]{background:#fffefa;border:1px solid #d9ded0;border-radius:17px;padding:8px;overflow:hidden;}
/* Landing institucional: imagen editorial propia, datos y CTA reales. */
.landing-hero {position:relative;isolation:isolate;overflow:hidden;border-radius:25px;min-height:490px;padding:clamp(28px,5vw,76px);display:flex;align-items:center;background-color:#102d29;background-size:cover;background-position:center;box-shadow:0 20px 48px #172b2c20;}
.landing-hero:before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,#081d1be8 0%,#081d1bc9 32%,#081d1b4d 64%,#081d1b00 100%);}
.landing-copy{max-width:665px;color:#f7ffe8;}
.landing-kicker{display:flex;align-items:center;gap:10px;color:#bbff42;font-weight:800;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;}
.landing-kicker:before{content:"";width:26px;height:2px;background:#bbff42;}
.landing-head{font-size:clamp(2.6rem,5.5vw,5.8rem);font-weight:890;letter-spacing:-.075em;line-height:.98;margin:20px 0 22px;color:#f7ffe8;}
.landing-head em{font-style:normal;color:#bbff42;}
.landing-description{max-width:565px;font-size:clamp(1rem,1.5vw,1.24rem);line-height:1.6;color:#e0f2e0;}
.landing-visual-credit{position:absolute;bottom:14px;right:18px;font-size:.66rem;color:#edf5e3;background:#102d29b8;padding:5px 8px;border-radius:6px;}
.st-key-landing_actions{margin-top:0;}
.st-key-landing_explore button{background:#172b2c!important;color:#bbff42!important;border-color:#172b2c!important;font-size:1rem;min-height:58px;border-radius:12px;font-weight:800;}
.st-key-landing_method button{min-height:58px;border-radius:12px;font-weight:750;}
.st-key-home_return button{border:1px solid #d4dbce;background:#fffefa!important;color:#172b2c!important;border-radius:100px;min-height:40px;font-size:.82rem;}
.landing-section {padding:24px 0 5px;display:grid;grid-template-columns:1fr 1.1fr;gap:24px;align-items:end;}
.landing-section h2 {font-size:clamp(1.8rem,4vw,3rem);letter-spacing:-.06em;line-height:1.02;margin:10px 0;color:#172b2c;}
.landing-section p {color:#586c69;font-size:1rem;line-height:1.6;margin:0 0 5px;}
.landing-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:10px 0 16px;}
.landing-card{background:#fffefa;border:1px solid #d9ded0;border-radius:16px;padding:22px;min-height:155px;}
.landing-card strong{font-size:1.14rem;line-height:1.2;display:block;color:#172b2c;margin:8px 0 9px;}
.landing-card p{font-size:.87rem;line-height:1.5;color:#586c69;margin:0;}
.landing-n{font-size:.75rem;color:#007f79;font-weight:800;letter-spacing:.13em;}
.landing-source{display:flex;justify-content:space-between;align-items:center;border-top:1px solid #c8d0c4;padding:20px 0;color:#586c69;font-size:.75rem;gap:16px;}
.landing-source b{color:#172b2c;}
@media(max-width:700px) {
 .block-container{padding:1.3rem .85rem 2rem;}
 .landing-hero{min-height:475px;border-radius:18px;padding:26px 21px;background-position:63% center;align-items:center;}
 .landing-hero:before{background:linear-gradient(90deg,#081d1bea 0%,#081d1bc2 56%,#081d1b55 100%);}
 .landing-head{font-size:clamp(2.4rem,10.5vw,3.45rem);margin:18px 0;}
 .landing-description{font-size:.95rem;line-height:1.55;}
 .landing-visual-credit{font-size:.6rem;bottom:10px;right:10px;}
 .landing-section{grid-template-columns:1fr;gap:2px;padding:18px 0;}
 .landing-cards{grid-template-columns:1fr;gap:8px;}
 .landing-card{min-height:110px;padding:16px;}
 .landing-source{flex-wrap:wrap;}

 .pulse-mast{gap:7px;padding:12px 0;}
 .pulse-icon{width:40px;height:40px;}
 .pulse-title{font-size:1.25rem;}
 .pulse-sub{font-size:.53rem;letter-spacing:.06em;}
 .data-stamp{font-size:.58rem;max-width:112px;}
 .data-stamp b{font-size:.7rem;}
 .hero-console{grid-template-columns:1fr;padding:24px 20px 12px;min-height:0;border-radius:18px;}
 .hero-head{font-size:2.35rem;}
 .hero-reading{font-size:4.4rem;}
 .map-wrap svg {max-height:190px;}
 .map-note{font-size:.6rem;}
 .kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}
 .kpi{padding:13px;min-height:110px;}
 .kpi .label{font-size:.62rem;}
 .kpi .value{font-size:1.5rem;}
 .kpi .detail{font-size:.73rem;}
 div[data-testid="stHorizontalBlock"]{flex-wrap:wrap;}
 div[data-testid="stHorizontalBlock"]>div[data-testid="stColumn"]{min-width:100%;}
 [data-testid="stRadioOption"]{padding:8px 11px;font-size:.78rem;}
}
@media(prefers-reduced-motion:no-preference){.hero-id:before{animation:pulse 3s ease-out infinite;}@keyframes pulse{0%,100%{box-shadow:0 0 0 0 #bbff4220;}60%{box-shadow:0 0 0 8px #bbff4200;}}}
</style>
"""
st.markdown(STYLE,unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def data():
    return load_snapshot()

@st.cache_data(show_spinner=False)
def evaluated(daily):
    return forecast_replay(daily)

def clean(v): return html.escape(str(v),quote=True)
@st.cache_data(show_spinner=False)
def brand_assets():
    root=Path(__file__).resolve().parent
    mark=(root/"pulso_marca.svg").read_text(encoding="utf-8")
    cover=base64.b64encode((root/"pulso_portada.webp").read_bytes()).decode("ascii")
    return mark,cover

def hero(s):
    mark,_=brand_assets()
    st.markdown(f'''<div class="pulse-mast"><div class="pulse-brand"><div class="pulse-icon">{mark}</div><div><div class="pulse-title">PULSO<span> SIN</span> 360</div><div class="pulse-sub">Inteligencia energética · Colombia</div></div></div><div class="data-stamp">CORTE DE DATOS<b>{clean(s["corte"])}</b>Histórico · no tiempo real</div></div>''',unsafe_allow_html=True)

def open_observatory(page="Visión 360"):
    st.session_state["inside_observatory"]=True
    st.session_state["navigation"]=page

def return_home():
    st.session_state["inside_observatory"]=False

def landing(s,metrics):
    _,cover=brand_assets()
    mae=metrics.set_index("Método").loc["Modelo","MAE (GWh)"]
    mape=metrics.set_index("Método").loc["Modelo","MAPE (%)"]
    st.markdown(f'''<div class="landing-hero" style="background-image:url(data:image/webp;base64,{cover})"><div class="landing-copy"><div class="landing-kicker">Observatorio independiente · Colombia</div><div class="landing-head">Entender la energía.<br><em>Anticipar escenarios.</em></div><div class="landing-description">Un observatorio de inteligencia energética que transforma datos públicos del Sistema Interconectado Nacional en análisis visual, evidencia predictiva y escenarios explorables.</div></div><div class="landing-visual-credit">Ilustración conceptual generada con IA · no es una instalación real</div></div>''',unsafe_allow_html=True)
    with st.container(key="landing_actions"):
        a,b=st.columns([1.2,1])
        with a: st.button("Explorar el observatorio →",key="landing_explore",type="primary",width="stretch",on_click=open_observatory)
        with b: st.button("Conocer la metodología",key="landing_method",width="stretch",on_click=open_observatory,args=("Transparencia",))
    kpis([("Generación acumulada",number(s["acumulada"],0)+" GWh","Serie nacional"),
          ("Cobertura",number(s["dias"],0)+" días",s["inicio"]+" – "+s["corte"]),
          ("Error absoluto medio",number(mae,2)+" GWh","Evaluación histórica"),
          ("MAPE",pct(mape),"Últimos 90 días de evaluación")])
    st.markdown('''<div class="landing-section"><div><div class="sectiontag">01 / Nuestro enfoque</div><h2>De los datos a<br>la comprensión.</h2></div><p>Visualizar la matriz energética, estudiar patrones temporales y evaluar hipótesis con información verificable. PULSO reúne investigación aplicada, ciencia de datos y diseño de información en una experiencia accesible.</p></div>
<div class="landing-cards">
<div class="landing-card"><span class="landing-n">01 / OBSERVAR</span><strong>Radiografía energética</strong><p>Generación nacional histórica, mezcla tecnológica y comparación de tendencias.</p></div>
<div class="landing-card"><span class="landing-n">02 / ANTICIPAR</span><strong>Inteligencia predictiva</strong><p>Evaluación temporal de un modelo y comparación con referencias simples; no es un pronóstico operacional.</p></div>
<div class="landing-card"><span class="landing-n">03 / EXPLORAR</span><strong>Laboratorio de escenarios</strong><p>Simulación aritmética de variaciones hipotéticas y consultas verificables sobre el conjunto de datos.</p></div>
</div>
<div class="landing-source"><span><b>Fuente:</b> XM / SIMEM · Datos históricos públicos · Observatorio independiente, sin afiliación al operador.</span><span><b>PULSO SIN 360</b> / Investigación aplicada</span></div>''',unsafe_allow_html=True)

def national_svg():
    geom=json.loads((ROOT/"data/observatorio/colombia.geojson").read_text())["geometry"]
    polys=[geom["coordinates"]] if geom["type"]=="Polygon" else geom["coordinates"]
    points=[xy for poly in polys for xy in poly[0]]
    xmin=min(x for x,y in points); xmax=max(x for x,y in points)
    ymin=min(y for x,y in points); ymax=max(y for x,y in points)
    scale=min(245/(xmax-xmin),270/(ymax-ymin))
    def point(x,y): return (220+(x-(xmin+xmax)/2)*scale,160+((ymin+ymax)/2-y)*scale)
    paths="".join('<path d="'+" ".join(("M" if i==0 else "L")+f"{a:.2f} {b:.2f}" for i,(a,b) in enumerate(point(x,y) for x,y in poly[0]))+' Z"/>' for poly in polys)
    return f'''<svg viewBox="0 0 440 320" role="img" aria-label="Contorno continental de Colombia"><defs><linearGradient id="mapfill" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#bbff42" stop-opacity=".85"/><stop offset="1" stop-color="#4c9e7c" stop-opacity=".52"/></linearGradient><pattern id="grid" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M14 0H0V14" stroke="#d2f0d8" stroke-opacity=".1" fill="none"/></pattern><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="8"/></filter></defs><rect x="14" y="5" width="412" height="310" rx="12" fill="url(#grid)"/><g stroke="#c5eeae" stroke-opacity=".20" fill="none"><circle cx="220" cy="160" r="83"/><circle cx="220" cy="160" r="119"/><circle cx="220" cy="160" r="153"/><path d="M220 6V314 M66 160H374" stroke-dasharray="2 6"/></g><g fill="#bbff42" opacity=".25" filter="url(#glow)">{paths}</g><g fill="url(#mapfill)" stroke="#d1ff88" stroke-width="1.6">{paths}</g><path d="M34 34h30M34 34v22 M406 34h-30M406 34v22 M34 286h30M34 286v-22 M406 286h-30M406 286v-22" fill="none" stroke="#d2f0d8" stroke-opacity=".8"/><text x="42" y="48" fill="#d2f0d8" font-size="9" letter-spacing="2">NACIONAL</text><text x="398" y="298" text-anchor="end" fill="#d2f0d8" font-size="9" letter-spacing="2">SIN / COL</text></svg>'''

def console(daily,s):
    recent=daily.tail(30).RealGWh.to_numpy()
    lo=float(recent.min()); hi=float(recent.max())
    line=" ".join(f"{i*330/max(len(recent)-1,1):.2f},{48-(float(value)-lo)/max(hi-lo,1e-10)*42:.2f}" for i,value in enumerate(recent))
    change=s["cambio_30_pct"]
    delta=(f"{change:+.2f}%".replace(".",",") if change is not None else "N/D")
    st.markdown(f'''<div class="hero-console"><div class="hero-copy"><div class="hero-id">01 / Observatorio nacional</div><div class="hero-head">El pulso de<br>la energía.</div><div class="hero-reading">{clean(number(s["ultimo_dia"],1))}<small>GWh</small></div><div class="hero-label">Generación real · {clean(s["corte"])}</div><div class="hero-spark"><svg viewBox="0 0 330 54" preserveAspectRatio="none" role="img" aria-label="Serie observada de 30 días, escala ajustada"><path d="M0 50H330" stroke="#d2f0d8" stroke-opacity=".35"/><polygon points="0,54 {line} 330,54" fill="#bbff42" opacity=".10"/><polyline points="{line}" fill="none" stroke="#bbff42" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg><div class="hero-spark-caption"><span>30 días · escala ajustada</span><span>{clean(delta)} vs periodo previo</span></div></div></div><div class="map-wrap">{national_svg()}<div class="map-note">COLOMBIA · Contorno ilustrativo Natural Earth 1:110m.<br>No representa ubicación de centrales ni flujos.</div></div></div>''',unsafe_allow_html=True)

def matrix_panel(mix):
    g=mix.groupby("TipoGeneracion").RealGWh.sum().sort_values(ascending=False)
    total=g.sum()
    segments=""; rows=""
    palette=["#007f79","#d8952e","#78b72e","#718ea4","#8c7bb0"]
    for i,(tech,value) in enumerate(g.items()):
        share=100*value/total; col=COLORS.get(tech,palette[i%len(palette)])
        segments+=f'<span style="width:{share:.5f}%;background:{col}" title="{clean(TECH_LABELS.get(tech,tech))} {clean(pct(share))}"></span>'
        rows+=f'<div class="matrix-row"><i style="background:{col}"></i><span>{clean(TECH_LABELS.get(tech,tech))}</span><strong>{clean(pct(share))}</strong></div>'
    st.markdown(f'<div class="matrix"><div class="matrix-title">Matriz nacional · histórico</div><div class="matrix-big">{clean(pct(100*g.iloc[0]/total))}</div><div>{clean(TECH_LABELS.get(g.index[0],g.index[0]))} · fuente predominante</div><div class="matrix-stack">{segments}</div>{rows}<div class="channel-caption">Participación de cada tecnología en la generación observada.</div></div>',unsafe_allow_html=True)

def kpis(items):
    content="".join(f'<div class="kpi"><div class="label">{clean(a)}</div><div class="value">{clean(b)}</div><div class="detail">{clean(c)}</div></div>' for a,b,c in items)
    st.markdown('<div class="kpis">'+content+'</div>',unsafe_allow_html=True)

def insight(text):
    st.markdown('<div class="insight">'+clean(text)+'</div>',unsafe_allow_html=True)

def style(fig,height=330):
    fig.update_layout(template="plotly_white",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
       font=dict(family="Arial, sans-serif",size=12,color=INK),height=height,margin=dict(l=8,r=10,t=36,b=12),
       hoverlabel=dict(bgcolor="#172B2C",font_color="#FFFFFF"),legend=dict(orientation="h",y=-.22,x=0),
       colorway=list(COLORS.values()))
    fig.update_xaxes(gridcolor="#E1E5DC",zerolinecolor="#B8C4B6")
    fig.update_yaxes(gridcolor="#E1E5DC",zerolinecolor="#B8C4B6")
    return fig

def chart(fig,key,height=330):
    st.plotly_chart(style(fig,height),width="stretch",config={"displaylogo":False,"responsive":True},key=key)

def daily_chart(daily,key="daily"):
    f=go.Figure()
    f.add_scatter(x=daily.Fecha,y=daily.RealGWh,mode="lines",name="Generación real",line=dict(color=CYAN,width=2.4),fill="tozeroy",fillcolor="rgba(0,127,121,.11)")
    f.add_scatter(x=daily.Fecha,y=daily.RedespachoGWh,mode="lines",name="Redespacho",line=dict(color=GOLD,width=1.4,dash="dot"))
    f.update_layout(yaxis_title="GWh/día",hovermode="x unified")
    chart(f,key)

def mix_chart(mix,key="mix"):
    grouped=mix.groupby("TipoGeneracion",as_index=False).RealGWh.sum().sort_values("RealGWh",ascending=False)
    f=go.Figure(go.Pie(labels=grouped.TipoGeneracion.map(lambda t:TECH_LABELS.get(t,t)),values=grouped.RealGWh,hole=.72,
                 marker=dict(colors=[COLORS.get(t,"#8CB0C5") for t in grouped.TipoGeneracion]),textinfo="percent",sort=False))
    f.update_layout(annotations=[dict(text="MIX<br>ENERGÉTICO",x=.5,y=.5,showarrow=False,font_size=13)])
    chart(f,key,340)

def forecast_fig(replay,key="forecast"):
    f=go.Figure()
    for col,label,color,dash in [("RealGWh","Real",CYAN,"solid"),("Modelo","Gradient Boosting",GOLD,"solid"),("Semanal","Referencia semanal","#93a7bd","dot")]:
        f.add_scatter(x=replay.Fecha,y=replay[col],name=label,mode="lines",line=dict(color=color,dash=dash,width=2 if col!="Semanal" else 1))
    f.update_layout(yaxis_title="GWh/día",hovermode="x unified")
    chart(f,key,350)

def overview(daily,mix,s,metrics):
    console(daily,s)
    m=metrics.set_index("Método").loc["Modelo"]
    kpis([("Media 30 días",number(s["promedio_30"])+" GWh/día","Promedio reciente"),
          ("Energía acumulada",number(s["acumulada"],0)+" GWh","Desde "+s["inicio"]),
          ("Días de observación",number(s["dias"],0),"Serie nacional validada"),
          ("Error predictivo",pct(m["MAPE (%)"]),"Evaluación histórica de 90 días")])
    st.markdown('<div class="sectiontag">02 / Lectura del sistema</div>',unsafe_allow_html=True)
    left,right=st.columns([1.55,1])
    with left:
        st.subheader("90 días de generación")
        daily_chart(daily.tail(90),"overview_daily")
        st.caption("Generación real y redespacho en GWh/día.")
    with right:
        st.subheader("Cómo se genera")
        matrix_panel(mix)
    st.markdown('<div class="sectiontag">03 / Contexto histórico</div>',unsafe_allow_html=True)
    left,right=st.columns([1.4,1])
    with left:
        st.subheader("Generación por mes")
        month=daily.set_index("Fecha").RealGWh.resample("MS").sum().tail(12)
        f=go.Figure(go.Bar(x=month.index,y=month.values,marker_color=["#007f79"]*(len(month)-1)+["#DA891C"],name="GWh/mes"))
        f.update_layout(yaxis_title="GWh/mes")
        chart(f,"monthly_total",340)
        st.caption("Último mes parcial si todavía no termina.")
    with right:
        st.subheader("Mezcla observada")
        mix_chart(mix,"hero_mix")
    insight(f"El último día disponible registró {number(s['ultimo_dia'])} GWh. La matriz histórica está liderada por {s['lider']}; para explicar causas de variaciones se requieren datos adicionales.")
    st.subheader("Composición energética a través del tiempo")
    animated=mix.copy()
    animated["Periodo"]=animated.Mes.dt.strftime("%Y-%m")
    animated["Participación (%)"]=100*animated.RealGWh/animated.groupby("Mes").RealGWh.transform("sum")
    animated["Tecnología"]=animated.TipoGeneracion.map(lambda t:TECH_LABELS.get(t,t))
    fig=px.bar(animated,x="Tecnología",y="Participación (%)",animation_frame="Periodo",color="TipoGeneracion",
               range_y=[0,100],color_discrete_map=COLORS,category_orders={"TipoGeneracion":list(COLORS)})
    fig.update_layout(showlegend=False); fig.update_xaxes(title=None)
    chart(fig,"animation_mix",375)
    st.caption("Reproducción de participaciones mensuales observadas. El primer y último mes pueden ser parciales.")

def pulse(daily,mix):
    st.header("Pulso energético")
    count=st.radio("Ventana de análisis",[30,90,180,len(daily)],format_func=lambda n:"Todo el histórico" if n==len(daily) else f"{n} días",horizontal=True)
    current=daily.tail(count); prior=daily.iloc[-2*count:-count]
    diff=current.RealGWh-current.RedespachoGWh
    change=(current.RealGWh.mean()/prior.RealGWh.mean()-1)*100 if len(prior)==count and prior.RealGWh.mean() else None
    kpis([("Generación",number(current.RealGWh.sum())+" GWh",f"{len(current)} días"),
         ("Promedio diario",number(current.RealGWh.mean())+" GWh",f"{change:+.2f}% vs periodo anterior" if change is not None else "Sin periodo anterior comparable"),
         ("Desviación absoluta media",number(diff.abs().mean(),2)+" GWh","Frente al redespacho"),
         ("Fecha de corte",date_text(current.Fecha.max()),"Datos publicados")])
    daily_chart(current,"pulse_daily")
    f=go.Figure(go.Bar(x=current.Fecha,y=diff,marker_color=np.where(diff>=0,CYAN,"#fa9086"),name="Real − redespacho"))
    f.update_layout(yaxis_title="GWh/día")
    chart(f,"pulse_deviation")
    st.caption("La desviación respecto al redespacho no es un déficit o superávit de demanda.")
    st.subheader("Mezcla mensual")
    opts=list(mix.Mes.drop_duplicates()); months=st.select_slider("Meses",options=opts,value=(opts[max(0,len(opts)-12)],opts[-1]),format_func=lambda v:v.strftime("%Y-%m"))
    view=mix[mix.Mes.between(*months)].copy(); view["Tecnología"]=view.TipoGeneracion.map(lambda t:TECH_LABELS.get(t,t))
    f=px.area(view,x="Mes",y="RealGWh",color="Tecnología",color_discrete_map={TECH_LABELS[k]:v for k,v in COLORS.items()})
    f.update_layout(yaxis_title="GWh/mes"); chart(f,"pulse_area")
    st.caption("El último mes puede ser parcial. No compara un mes parcial con uno completo sin advertencia.")

def predictive(replay,metrics,next_date,estimate,meta):
    st.header("Monitor predictivo")
    st.caption(f"Evaluación retrospectiva: {date_text(replay.Fecha.min())} – {date_text(replay.Fecha.max())}. Predicciones de un día por vez con datos anteriores observados.")
    m=metrics.set_index("Método"); item=m.loc["Modelo"]; base=m.loc["Semanal"]
    kpis([("MAE del modelo",number(item["MAE (GWh)"],2)+" GWh","Error absoluto medio"),
          ("MAPE",pct(item["MAPE (%)"]),"Error porcentual absoluto medio"),
          ("Referencia semanal",number(base["MAE (GWh)"],2)+" GWh","Replicar valor de hace 7 días"),
          ("Estimación siguiente día",number(estimate,2)+" GWh",date_text(next_date)+" · no en vivo")])
    forecast_fig(replay)
    st.dataframe(metrics.round(3),hide_index=True,width="stretch")
    err=replay.Modelo-replay.RealGWh
    chart(go.Figure(go.Bar(x=replay.Fecha,y=err,marker_color=np.where(err>=0,GOLD,CYAN),name="Predicho − real")),"forecast_error",235)
    insight("El modelo se evalúa con rezagos de generación observada. No se ha demostrado que dichos datos estuvieran publicados antes de cada predicción. La estimación posterior al corte es exploratoria, no una proyección oficial ni una garantía.")
    st.download_button("Descargar evaluación CSV",replay.to_csv(index=False),"pulso_evaluacion.csv","text/csv")

def laboratory(daily,mix):
    st.header("Laboratorio de escenarios")
    st.caption("Simulación aritmética hipotética, no simulador físico, de demanda ni de red. Cambia la producción media por tecnología; las demás permanecen fijas.")
    months=list(mix.Mes.drop_duplicates())
    full=[v for v in months if daily.Fecha.min()<=v and daily.Fecha.max()>=v+pd.offsets.MonthEnd(0)]
    default=full[-1] if full else months[-1]
    month=st.selectbox("Mes histórico de referencia",months,index=months.index(default),format_func=lambda v:v.strftime("%Y-%m"))
    if month not in full: st.warning("Mes con cobertura parcial; el promedio usa únicamente los días observados.")
    base=baseline_month(daily,mix,month)
    c1,c2,c3=st.columns(3)
    with c1: hydro=st.slider("Hidráulica (%)",-50,50,0,5)
    with c2: solar=st.slider("Solar (%)",-50,100,0,5)
    with c3: thermal=st.slider("Térmica (%)",-50,50,0,5)
    sim=simulate(base,{"Hidraulica":hydro,"Solar":solar,"Termica":thermal})
    before=sim.BaseGWhDia.sum(); after=sim.EscenarioGWhDia.sum(); delta=after-before
    kpis([("Base histórica",number(before)+" GWh/día",month.strftime("%Y-%m")),
          ("Escenario",number(after)+" GWh/día","Producción hipotética"),
          ("Diferencia",f"{delta:+.2f}".replace(".",",")+" GWh/día","Escenario menos base"),
          ("Variación",f"{(100*delta/before if before else 0):+.2f}%".replace(".",","),"Respecto a base")])
    fig=go.Figure()
    labels=sim.TipoGeneracion.map(lambda t:TECH_LABELS.get(t,t))
    fig.add_bar(x=labels,y=sim.BaseGWhDia,name="Base",marker_color="#718EA4")
    fig.add_bar(x=labels,y=sim.EscenarioGWhDia,name="Escenario",marker_color=CYAN)
    fig.update_layout(barmode="group",yaxis_title="GWh/día")
    chart(fig,"scenario",340)
    st.dataframe(sim.round(3),hide_index=True,width="stretch")
    st.download_button("Descargar escenario CSV",sim.to_csv(index=False),"pulso_escenario.csv","text/csv")
    st.caption("No incorpora restricciones técnicas, reservas, precios, costos, embalses, transmisión ni importaciones. No es una recomendación operacional.")

def assistant(daily,mix,metrics,replay):
    st.header("Consulta inteligente")
    st.caption("Las cifras se calculan sobre tablas públicas. La consulta local siempre está disponible sin tokens.")
    options=["¿Cuánta energía se ha generado?","¿Cómo es la mezcla por tecnologías?","¿Qué cambió en los últimos 30 días?","¿Cuál es el error del modelo?","¿Cómo varía frente al redespacho?","Escribir otra pregunta"]
    pick=st.selectbox("Pregunta sugerida",options); question=st.text_input("Tu pregunta",value=(pick if pick!=options[-1] else ""),max_chars=350,key="question_"+str(options.index(pick)))
    facts,kind=answer(question,daily,mix,metrics)
    insight(facts)
    st.caption("Fuente: XM/SIMEM E17D25, agregaciones nacionales; evaluación propia. "+SOURCE)
    if kind=="mix": mix_chart(mix,"assistant_mix")
    elif kind=="forecast": forecast_fig(replay,"assistant_forecast")
    elif kind=="daily": daily_chart(daily.tail(90),"assistant_daily")
    st.divider()
    st.subheader("Explicación narrativa con IA en la nube · opcional")
    st.caption("Groq GPT-OSS 120B; sin clave, todo lo anterior funciona. El proveedor aplica sus cuotas y condiciones; no se llama automáticamente.")
    enabled=os.environ.get("PULSO_ENABLE_AI","1")=="1"
    # Clave de SESIÓN del usuario, no se usa clave maestra en una app pública.
    if enabled and kind!="none":
        key=st.text_input("Tu clave API de Groq (sesión)",type="password",help="No se guarda en GitHub ni se imprime.")
        consent=st.checkbox("Autorizo enviar mi pregunta y el resumen de datos públicos a Groq. No ingresé información personal.")
        if st.button("Explicar con IA",disabled=not bool(key and consent and question)):
            try:
                with st.spinner("Generando explicación..."):
                    explanation=cloud_explain(question,facts,key)
                st.write(explanation)
                st.caption("Texto generado; contrástalo con las cifras calculadas de arriba.")
            except Exception:
                st.warning("No se pudo verificar la explicación del proveedor; se conservan los hechos calculados.")
    else:
        st.info("La consulta de datos no requiere suscripción ni credenciales. La IA externa está deshabilitada o la pregunta no tiene datos verificables.")
    st.link_button("Documentación de Groq", "https://console.groq.com/docs/rate-limits")

def transparency(daily,mix,meta,metrics,s):
    st.header("Transparencia científica")
    st.caption("Observatorio independiente; no afiliado a XM ni a MinCiencias.")
    kpis([("Primer dato",s["inicio"],"Serie nacional"),
          ("Último dato",s["corte"],"Fecha de cobertura, no de conexión"),
          ("Cobertura",str(len(daily))+" días","Sin huecos en la serie validada"),
          ("Conciliación","APROBADA","Totales diarios y mezcla mensual")])
    st.markdown("#### Origen y actualización")
    st.write(meta["note"])
    if meta.get("extracted_utc"):
        st.write(f"Extracción: {meta['extracted_utc']} (UTC). Actualización reportada por fuente: {meta.get('source_reported_update','No indicada')}. Registros reconsultados: {meta['new_source_rows']:,}.")
        st.write(f"Solapamiento: {meta['overlap_days']} días; mayor cambio absoluto vs estudio original: {number(meta['overlap_max_abs_gwh'],4)} GWh. Filas con clave fecha/planta repetida en consulta nueva: {meta['duplicate_key_rows_flagged']}. Se señalan, no se eliminan silenciosamente.")
    st.markdown("#### Método y limitaciones")
    st.markdown("- Agregación de generación real, despacho y redespacho a GWh. 1 GWh equivale a 1 millón de kWh.\n- Mezcla mensual calculada por tecnología. El primer y último mes pueden ser parciales.\n- Gradient Boosting con separación temporal y referencia semanal/ayer. No se verifica la disponibilidad histórica exacta de las observaciones.\n- El estudio original marcó duplicados y empleó la ficha de capacidad más reciente; esta vista nacional no estima capacidad ni factores de utilización.\n- No es monitoreo SCADA, gemelo digital físico, ni pronóstico oficial del operador.")
    st.link_button("Consultar fuente oficial SIMEM",SOURCE)
    st.link_button("Consultar estudio original",ORIGINAL)
    cols=st.columns(2)
    with cols[0]: st.download_button("Datos diarios CSV",daily.to_csv(index=False),"pulso_diario.csv","text/csv")
    with cols[1]: st.download_button("Mezcla mensual CSV",mix.to_csv(index=False),"pulso_mezcla.csv","text/csv")

def report(s,metrics,meta):
    st.header("Informe ejecutivo")
    st.markdown("### Síntesis nacional")
    insight(f"Entre el {s['inicio']} y el {s['corte']} se observaron {number(s['acumulada'])} GWh. La generación media fue {number(s['promedio'])} GWh/día y {s['lider']} aportó {pct(s['lider_pct'])}.")
    st.dataframe(metrics.round(3),hide_index=True,width="stretch")
    st.write(meta["note"])
    st.download_button("Descargar informe ejecutivo PDF",report_pdf(s,metrics,meta),"PULSO_SIN_360_informe.pdf","application/pdf",type="primary")
    st.caption("Informe creado con los datos del snapshot; no requiere IA. Incluye alcance, fuente y metodología resumida.")

def main():
    try:
        daily,mix,meta=data(); s=summary(daily,mix)
        replay,metrics,next_date,estimate=evaluated(daily)
    except Exception:
        st.error("No se pudo validar el conjunto de datos. No se mostrarán cifras sin comprobar.")
        st.stop()
    hero(s)
    if not st.session_state.get("inside_observatory",False):
        landing(s,metrics)
        return
    st.button("← Inicio",key="home_return",on_click=return_home)
    pages=["Visión 360","Pulso","Predicción","Escenarios","Consulta IA","Informe","Transparencia"]
    selected=st.radio("Secciones del observatorio",pages,horizontal=True,label_visibility="collapsed",key="navigation")
    if selected=="Visión 360": overview(daily,mix,s,metrics)
    elif selected=="Pulso": pulse(daily,mix)
    elif selected=="Predicción": predictive(replay,metrics,next_date,estimate,meta)
    elif selected=="Escenarios": laboratory(daily,mix)
    elif selected=="Consulta IA": assistant(daily,mix,metrics,replay)
    elif selected=="Informe": report(s,metrics,meta)
    else: transparency(daily,mix,meta,metrics,s)
    st.divider()
    st.caption(f"PULSO SIN COLOMBIA 360 · Fuente XM/SIMEM · Corte {s['corte']} · Observatorio independiente · Datos históricos sujetos a revisión")
if __name__=="__main__": main()
