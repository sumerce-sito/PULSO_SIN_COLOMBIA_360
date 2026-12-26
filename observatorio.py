"""PULSO SIN 360 — entrada independiente para Streamlit Community Cloud."""
from __future__ import annotations
import os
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

st.set_page_config(page_title="PULSO SIN 360 | Observatorio",page_icon="P",layout="wide",initial_sidebar_state="collapsed")
BG="#081321"; PANEL="#0D2032"; CYAN="#54D6E7"; INK="#ECF7FF"; MUTED="#99B3C6"; GOLD="#FFD476"
STYLE="""
<style>
:root {--blue:#54d6e7;--bg:#081321;--panel:#0d2032;--muted:#99b3c6;}
.stApp {background:radial-gradient(ellipse at top right,#143b52 0%,#081321 48%); color:#ecf7ff;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1280px; padding-top:2.3rem; padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#0d2032;}
.stApp h1,.stApp h2,.stApp h3 {letter-spacing:-.025em; color:#ecf7ff;}
.stApp a {color:#7fe3ec;}
.hero {position:relative; overflow:hidden; padding:clamp(22px,4vw,46px); border:1px solid #2c627b;
 border-radius:24px; background:radial-gradient(ellipse at 94% 0%,#146074 0%,#10283d 43%,#0a1b2d 90%);
 box-shadow:0 22px 60px #0004; margin-bottom:1.1rem;}
.hero:after {content:"";position:absolute;width:280px;height:280px;right:-80px;top:-100px;border-radius:50%;
 border:1px solid #59e2e925;box-shadow:0 0 0 30px #59e2e910,0 0 0 65px #59e2e90b,0 0 0 100px #59e2e907;pointer-events:none;}
.hero .eyebrow {font-size:.72rem;letter-spacing:.22em;color:#8febf3;font-weight:750;text-transform:uppercase;}
.hero h1 {font-size:clamp(2.45rem,6vw,4.6rem);line-height:1.02;margin:.5rem 0;letter-spacing:-.065em;font-weight:900;}
.hero .desc {font-size:clamp(.94rem,1.5vw,1.22rem);max-width:650px;color:#c1d8e6;line-height:1.55;position:relative;z-index:1;}
.badge {display:inline-flex;align-items:center;gap:8px;padding:7px 12px;background:#0b2338;border:1px solid #327184;
 border-radius:100px;color:#bcebf0;font-size:.77rem;font-weight:700;margin-top:10px;position:relative;z-index:1;}
.badge:before {content:"";width:7px;height:7px;border-radius:50%;background:#ffd476;}
.kpis {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:12px 0 20px;}
.kpi {min-height:112px;border:1px solid #25455b;background:linear-gradient(145deg,#142b40,#0c1d30);border-radius:18px;
 padding:16px 17px;box-shadow:0 12px 24px #0002;overflow:hidden;}
.kpi .label {color:#a4bdcc;font-size:.72rem;text-transform:uppercase;letter-spacing:.065em;font-weight:650;}
.kpi .value {color:#f5fbff;font-size:clamp(1.35rem,2.9vw,2.05rem);font-weight:850;line-height:1.17;margin:9px 0 5px;overflow-wrap:anywhere;}
.kpi .detail {color:#65d9e5;font-size:.8rem;line-height:1.35;}
.sectiontag {font-size:.73rem;color:#65d9e5;font-weight:750;letter-spacing:.13em;text-transform:uppercase;margin-top:20px;}
.insight {border-left:3px solid #54d6e7;background:#102739;border-radius:0 14px 14px 0;padding:14px 18px;
 line-height:1.5;color:#deedf5;font-size:1rem;margin:.7rem 0 1rem;}
div[data-testid="stRadio"] label {font-weight:600;}
div[data-testid="stRadio"] [role="radiogroup"] {gap:6px;flex-wrap:wrap;}
div[data-testid="stRadio"] [role="radiogroup"]>label {border:1px solid #2c5269;border-radius:12px;padding:7px 12px;background:#10283b;}
div[data-testid="stButton"] button, div[data-testid="stDownloadButton"] button {min-height:48px;border-radius:12px;font-weight:700;}
@media(max-width:700px) {
 .block-container{padding:1.3rem .85rem 2rem;}
 .hero{border-radius:18px;padding:20px 16px;}
 .kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}
 .kpi{padding:12px;min-height:106px;}
 .kpi .label{font-size:.65rem;}
 .kpi .value{font-size:1.38rem;}
 .kpi .detail{font-size:.73rem;}
 div[data-testid="stHorizontalBlock"]{flex-wrap:wrap;}
 div[data-testid="stHorizontalBlock"]>div[data-testid="stColumn"]{min-width:min(100%,320px);}
 div[data-testid="stRadio"] [role="radiogroup"]>label{padding:6px 10px;font-size:.82rem;}
}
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
def hero(s):
    st.markdown(f'''<div class="hero"><div class="eyebrow">Sistema interconectado nacional · Colombia</div>
      <h1>PULSO<span style="color:#54d6e7"> SIN</span> 360</h1>
      <div class="desc">Observatorio inteligente de energía. Datos públicos convertidos en evidencia visual, predicción histórica y escenarios de análisis.</div>
      <div class="badge">DATOS HISTÓRICOS · CORTE {clean(s["corte"])} · NO ES TIEMPO REAL</div></div>''',unsafe_allow_html=True)

def kpis(items):
    content="".join(f'<div class="kpi"><div class="label">{clean(a)}</div><div class="value">{clean(b)}</div><div class="detail">{clean(c)}</div></div>' for a,b,c in items)
    st.markdown('<div class="kpis">'+content+'</div>',unsafe_allow_html=True)

def insight(text):
    st.markdown('<div class="insight">'+clean(text)+'</div>',unsafe_allow_html=True)

def style(fig,height=330):
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
       font=dict(family="Arial, sans-serif",size=12,color=INK),height=height,margin=dict(l=8,r=10,t=36,b=12),
       hoverlabel=dict(bgcolor="#10263B",font_color=INK),legend=dict(orientation="h",y=-.22,x=0),
       colorway=list(COLORS.values()))
    fig.update_xaxes(gridcolor="#1f3d50",zerolinecolor="#28465a")
    fig.update_yaxes(gridcolor="#1f3d50",zerolinecolor="#28465a")
    return fig

def chart(fig,key,height=330):
    st.plotly_chart(style(fig,height),width="stretch",config={"displaylogo":False,"responsive":True},key=key)

def daily_chart(daily,key="daily"):
    f=go.Figure()
    f.add_scatter(x=daily.Fecha,y=daily.RealGWh,mode="lines",name="Generación real",line=dict(color=CYAN,width=2.4),fill="tozeroy",fillcolor="rgba(84,214,231,.09)")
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
    change=s["cambio_30_pct"]
    kpis([("Última generación",number(s["ultimo_dia"])+" GWh",s["corte"]),
          ("Media 30 días",number(s["promedio_30"])+" GWh/día",(f"{change:+.2f}% vs 30 días previos".replace(".",",") if change is not None else "Sin comparación")),
          ("Energía acumulada",number(s["acumulada"],0)+" GWh",f"{s['dias']:,} días observados".replace(",",".")),
          ("Tecnología líder",s["lider"],pct(s["lider_pct"])+" del histórico")])
    left,right=st.columns([1,1.25])
    with left:
        st.subheader("Territorio nacional")
        geom=json.loads((ROOT/"data/observatorio/colombia.geojson").read_text())["geometry"]
        polys=[geom["coordinates"]] if geom["type"]=="Polygon" else geom["coordinates"]
        fig=go.Figure()
        for poly in polys:
            x,y=zip(*poly[0])
            fig.add_scatter(x=x,y=y,mode="lines",fill="toself",fillcolor="rgba(39,200,226,.34)",
                line=dict(color=CYAN,width=2),showlegend=False,
                hovertemplate="Colombia · "+number(s["ultimo_dia"],2)+" GWh en último día disponible<extra></extra>")
        fig.add_annotation(x=-73.5,y=3.2,text="<b>COLOMBIA</b>",font=dict(color=INK,size=13),showarrow=False)
        fig.update_xaxes(visible=False,scaleanchor="y",scaleratio=1)
        fig.update_yaxes(visible=False)
        fig.update_layout(showlegend=False)
        chart(fig,"national",305)
        st.caption("Contorno continental simplificado Natural Earth, 1:110m; no indica generación por ubicación.")
    with right:
        st.subheader("La energía que mueve al SIN")
        mix_chart(mix,"hero_mix")
    st.subheader("Pulso de los últimos 90 días")
    daily_chart(daily.tail(90),"overview_daily")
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
    pages=["Visión 360","Pulso","Predicción","Escenarios","Consulta IA","Informe","Transparencia"]
    selected=st.radio("Secciones del observatorio",pages,horizontal=True,label_visibility="collapsed")
    st.divider()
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
