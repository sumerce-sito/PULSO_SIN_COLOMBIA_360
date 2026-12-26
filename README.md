# PULSO SIN Colombia 360

Estudio integral de generacion electrica del Sistema Interconectado Nacional de Colombia.

## Como regenerar el estudio

```powershell
pip install -r requirements.txt
python scripts\run_estudio_completo.py
```

## Dashboard Streamlit

```powershell
streamlit run streamlit_app.py
```

La app incluye graficas interactivas, mapa de generadores con coordenadas UPME/XM,
analisis 3D, forecast y resumen ejecutivo.

## Estructura

- `data/processed/`: tablas analiticas derivadas.
- `figures/`: graficas del estudio.
- `reports/`: informes Markdown y dashboard HTML.
- `models/`: modelo de forecasting y lista de features.
- `scripts/`: pipeline reproducible.

## Reporte principal

Abrir `reports/ESTUDIO_COMPLETO_PULSO_SIN_COLOMBIA_360.md`.

## Nueva versión del observatorio

Para la aplicación independiente orientada al análisis nacional (datos hasta diciembre de 2026),
consulta [README_OBSERVATORIO.md](README_OBSERVATORIO.md). Entrada: `observatorio.py`.
El informe y el dashboard originales se conservan.
