import math
import unittest
from pathlib import Path
from unittest.mock import Mock
import numpy as np
import pandas as pd
from observatorio_core import (
    load_snapshot,summary,baseline_month,simulate,forecast_replay,answer,cloud_explain,report_pdf,
)
from streamlit.testing.v1 import AppTest

class TestObservatorio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily,cls.mix,cls.meta=load_snapshot()
        cls.replay,cls.metrics,cls.next_date,cls.estimate=forecast_replay(cls.daily)
    def test_coverage(self):
        self.assertEqual(str(self.daily.Fecha.max().date()),self.meta["last_available"])
        self.assertAlmostEqual(self.daily.RealGWh.sum(),self.mix.RealGWh.sum(),places=3)
    def test_summary(self):
        s=summary(self.daily,self.mix)
        self.assertEqual(s["dias"],len(self.daily))
        self.assertAlmostEqual(s["promedio"],self.daily.RealGWh.mean())
    def test_scenario_neutral_and_variation(self):
        base=baseline_month(self.daily,self.mix,pd.Timestamp("2026-11-01"))
        sim=simulate(base,{})
        self.assertTrue(np.allclose(sim.BaseGWhDia,sim.EscenarioGWhDia))
        changed=simulate(base,{"Hidraulica":-20,"Solar":30})
        expected=(-.2*base.loc[base.TipoGeneracion=="Hidraulica","BaseGWhDia"].sum()
                  +.3*base.loc[base.TipoGeneracion=="Solar","BaseGWhDia"].sum())
        self.assertAlmostEqual(changed.DiferenciaGWhDia.sum(),expected)
    def test_temporal_holdout_metrics(self):
        self.assertEqual(len(self.replay),90)
        self.assertEqual(self.next_date,self.daily.Fecha.max()+pd.Timedelta(days=1))
        m=self.metrics.set_index("Método").loc["Modelo"]
        self.assertAlmostEqual(m["MAE (GWh)"],(self.replay.RealGWh-self.replay.Modelo).abs().mean())
        self.assertTrue(math.isfinite(self.estimate))
    def test_queries_and_unavailable(self):
        for q,kind in [("¿Cuánta energía se ha generado?","daily"),("¿Mezcla solar?","mix"),("¿Error del modelo?","forecast"),("¿Dónde está Marte?","none")]:
            self.assertEqual(answer(q,self.daily,self.mix,self.metrics)[1],kind)
    def test_ai_uses_data_only_and_rejects_new_numbers(self):
        resp=Mock(); resp.json.return_value={"choices":[{"message":{"content":"El dato observado es histórico."}}]}
        call=Mock(return_value=resp)
        self.assertEqual(cloud_explain("Explica","Datos al 23/12/2026", "dummy-key", request=call),"El dato observado es histórico.")
        self.assertEqual(call.call_count,1)
        resp.json.return_value={"choices":[{"message":{"content":"El error fue 99999 GWh."}}]}
        with self.assertRaises(ValueError):
            cloud_explain("Explica","Datos al 23/12/2026","dummy-key",request=call)
    def test_report_pdf(self):
        result=report_pdf(summary(self.daily,self.mix),self.metrics,self.meta)
        self.assertTrue(result.startswith(b"%PDF"))
    def test_every_screen_and_controls(self):
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"observatorio.py"),default_timeout=90).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Entender la energía" in m.value for m in app.markdown))
        app.button(key="landing_method").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.radio[0].value,"Transparencia")
        app.button(key="home_return").click().run()
        app.button(key="landing_explore").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.radio[0].value,"Visión 360")
        self.assertEqual(len(app.get("plotly_chart")),4)
        for page in ["Pulso","Predicción","Escenarios","Consulta IA","Informe","Transparencia"]:
            app.radio[0].set_value(page).run()
            self.assertFalse(app.exception,page)
            if page=="Pulso":
                app.radio[1].set_value(90).run()
                self.assertFalse(app.exception)
            elif page=="Escenarios":
                app.slider[0].set_value(-20);app.slider[1].set_value(30);app.run()
                self.assertFalse(app.exception)
            elif page=="Consulta IA":
                app.selectbox[0].set_value("¿Cuál es el error del modelo?").run()
                self.assertFalse(app.exception)
                self.assertTrue(len(app.get("plotly_chart")))
if __name__=="__main__": unittest.main()
