# PULSO SIN Colombia 360

Estudio integral de generacion electrica del Sistema Interconectado Nacional con datos de XM/SIMEM federados en datos.gov.co.

## Resumen ejecutivo

- Periodo analizado: viernes 29 de septiembre de 2023 a sábado 9 de mayo de 2026.
- Registros de generacion: 371,051. Plantas observadas: 582.
- Generacion real acumulada: 219,594.1 GWh.
- Generacion real promedio diaria: 230.2 GWh/dia.
- Tecnologia dominante: Hidraulica con 73.2% del total.
- Planta con mayor generacion acumulada: PES1 (Hidraulica) con 21,467.3 GWh.
- Dia con mayor desviacion absoluta contra redespacho: 2025-05-22 (17.2 GWh).
- Mejor modelo de forecast en holdout: GradientBoosting con MAE=5.61 GWh y MAPE=2.35%.

## Entregables

- Dashboard interactivo: [dashboard_interactivo_pulso_sin.html](reports/dashboard_interactivo_pulso_sin.html).
- Datos derivados en `data/processed/`.
- Figuras en `figures/`.
- Modelo serializado en `models/modelo_forecast_generacion_real_gwh.joblib`.

## 1. Evolucion de la generacion real

Se agrego la generacion real diaria, mensual y anual. Para lectura sectorial, las mediciones se expresan en GWh.

|   Anio |   RealGWh |   DespachoGWh |   RedespachoGWh |   Dias |   RealPromedioDiarioGWh |
|-------:|----------:|--------------:|----------------:|-------:|------------------------:|
|   2023 |   21411.5 |       21238.1 |         21208.8 |     94 |                 227.782 |
|   2024 |   83285.4 |       81919.3 |         81833.1 |    366 |                 227.556 |
|   2025 |   84490.5 |       83140.2 |         83052.2 |    365 |                 231.481 |
|   2026 |   30406.6 |       30384.9 |         30359.7 |    129 |                 235.71  |

Figura principal: [01_generacion_diaria_tendencia.png](figures/01_generacion_diaria_tendencia.png).

## 2. Participacion por tecnologia

| TipoGeneracion   |    RealGWh |   Registros |   ParticipacionPct |
|:-----------------|-----------:|------------:|-------------------:|
| Hidraulica       | 160711     |      151548 |          73.1855   |
| Termica          |  45995     |       66778 |          20.9454   |
| Solar            |  10293.5   |      138736 |           4.6875   |
| Cogenerador      |   2184.44  |       11411 |           0.994761 |
| Eolica           |    410.163 |        2578 |           0.186783 |

Figura principal: [02_mix_tecnologia_mensual_area.png](figures/02_mix_tecnologia_mensual_area.png).

## 3. Generacion real vs programada

La desviacion se calcula como `GeneracionRealEstimada - GeneracionProgramadaRedespacho`.

| TipoGeneracion   |    RealGWh |   RedespachoGWh |   DesviacionGWh |   DesviacionAbsGWh |   DesviacionPct |
|:-----------------|-----------:|----------------:|----------------:|-------------------:|----------------:|
| Hidraulica       | 160711     |      156875     |       3836.33   |          3836.33   |        2.44547  |
| Termica          |  45995     |       45866.1   |        128.842  |           128.842  |        0.280909 |
| Solar            |  10293.5   |       10892.4   |       -598.943  |           598.943  |       -5.49872  |
| Cogenerador      |   2184.44  |        2372.76  |       -188.325  |           188.325  |       -7.93695  |
| Eolica           |    410.163 |         447.801 |        -37.6375 |            37.6375 |       -8.40496  |

Figura principal: [03_real_vs_programada_diaria.png](figures/03_real_vs_programada_diaria.png).

## 4. Ranking de plantas

| CodigoPlanta   | TipoGeneracion   |   RealGWh |   Dias |   RealPromedioDiarioGWh |   RealStdDiarioGWh |   DiasCero |   DesviacionAbsGWh |   CoefVariacion |   PctDiasCero |
|:---------------|:-----------------|----------:|-------:|------------------------:|-------------------:|-----------:|-------------------:|----------------:|--------------:|
| PES1           | Hidraulica       |  21467.3  |    953 |                22.5261  |            5.31122 |          0 |            491.826 |        0.235781 |    0          |
| SNCR           | Hidraulica       |  16487.5  |    954 |                17.2825  |            9.28927 |          6 |           1278.41  |        0.537497 |    0.00628931 |
| SOG1           | Hidraulica       |  12715.9  |    954 |                13.3291  |            5.25476 |          0 |            341.691 |        0.394234 |    0          |
| GVIO           | Hidraulica       |  12639.6  |    954 |                13.2491  |            9.65716 |         74 |           1491.9   |        0.728893 |    0.0775681  |
| PRC3           | Hidraulica       |   9446.3  |    954 |                 9.90179 |            6.41672 |         61 |            557.884 |        0.648037 |    0.0639413  |
| TBST           | Termica          |   8546.51 |    954 |                 8.95861 |            5.18474 |         65 |            653.328 |        0.578744 |    0.0681342  |
| PGUG           | Hidraulica       |   8137.1  |    954 |                 8.52945 |            4.90724 |         63 |            871.448 |        0.575328 |    0.0660377  |
| CHVR           | Hidraulica       |   7872.48 |    954 |                 8.25208 |            6.46347 |         63 |            696.104 |        0.783253 |    0.0660377  |
| GTPE           | Hidraulica       |   7753.64 |    954 |                 8.1275  |            4.44894 |         74 |            283.859 |        0.547393 |    0.0775681  |
| GTRG           | Hidraulica       |   6268.41 |    954 |                 6.57066 |            4.81664 |         58 |            451.243 |        0.733053 |    0.0607966  |
| CHBG           | Hidraulica       |   5059.72 |    954 |                 5.30369 |            3.36465 |          0 |            523.832 |        0.634398 |    0          |
| TCDT           | Termica          |   5050.88 |    954 |                 5.29443 |            4.18811 |        144 |            435.731 |        0.791041 |    0.150943   |
| QUI1           | Hidraulica       |   4978.07 |    954 |                 5.21811 |            2.53384 |          0 |            318.255 |        0.485586 |    0          |
| ALBG           | Hidraulica       |   4656.86 |    954 |                 4.8814  |            3.00425 |          0 |            443.366 |        0.615447 |    0          |
| PRC2           | Hidraulica       |   4298.81 |    953 |                 4.51082 |            3.95945 |        130 |            342.139 |        0.877767 |    0.136411   |

Figura principal: [04_top_plantas_generacion.png](figures/04_top_plantas_generacion.png).

## 5. Despachado centralmente vs no despachado

| TipoDespachoRecurso        |   RealGWh |   RedespachoGWh |   DesviacionAbsGWh |   Registros |   ParticipacionPct |
|:---------------------------|----------:|----------------:|-------------------:|------------:|-------------------:|
| Despachado Centralmente    |  199173   |        195208   |           14012.4  |       76859 |           90.7007  |
| No Despachado Centralmente |   20420.8 |         21245.5 |            5143.49 |      294192 |            9.29933 |

Figura principal: [05_despacho_tipo_mensual.png](figures/05_despacho_tipo_mensual.png).

## 6. Analisis de anomalias

- Dias anomalos por generacion diaria robust-z: 2.
- Registros planta-dia con real cero y redespacho positivo: 17,661.
- Registros en percentil 99.5 de desviacion absoluta: 1,856.

| Fecha               |   RealGWh |   RedespachoGWh |   DesviacionAbsRedespachoGWh |   RobustZReal |
|:--------------------|----------:|----------------:|-----------------------------:|--------------:|
| 2024-01-01 00:00:00 |   176.174 |         178.75  |                      2.57572 |      -4.49886 |
| 2025-01-01 00:00:00 |   179.988 |         182.822 |                      2.83367 |      -4.19843 |

Figura principal: [06_anomalias_diarias.png](figures/06_anomalias_diarias.png).

## 7. Dias habiles, fines de semana y festivos

Se uso `copesos.es_festivo` para clasificar festivos en Colombia.

| TipoDia       |   Dias |   RealPromedioDiarioGWh |   RealMedianaDiariaGWh |   DesviacionAbsPromedioGWh |   ParticipacionDiasPct |
|:--------------|-------:|------------------------:|-----------------------:|---------------------------:|-----------------------:|
| Habil         |    638 |                 237.36  |                237.87  |                    4.68838 |               66.8763  |
| Fin de semana |    273 |                 217.086 |                216.758 |                    5.05389 |               28.6164  |
| Festivo       |     43 |                 206.836 |                207.325 |                    4.68199 |                4.50734 |

Figura principal: [07_habiles_festivos.png](figures/07_habiles_festivos.png).

## 8. Cruce con parametros tecnicos

Se cruzo la generacion con la ultima ficha tecnica disponible por `CodigoPlanta`. El factor de utilizacion se calcula como `kWh reales diarios / (CapEfectivaNeta * 24)`; se asume que `CapEfectivaNeta` esta en kW y solo se calcula cuando la capacidad es mayor que cero.

| CodigoPlanta   | NombrePlanta       | TipoGeneracion   |   CapEfectivaNeta | CodigoSICAgente   |   Dias |   RealGWh |   FactorUtilizacionPromedio |   FactorUtilizacionP95 |
|:---------------|:-------------------|:-----------------|------------------:|:------------------|-------:|----------:|----------------------------:|-----------------------:|
| PES1           | ITUANGO            | Hidraulica       |          1.2e+06  | EPMG              |    953 |  21467.3  |                    0.782155 |               1.00077  |
| SNCR           | SAN CARLOS         | Hidraulica       |          1.24e+06 | ISGG              |    954 |  16487.5  |                    0.580728 |               0.985506 |
| SOG1           | SOGAMOSO           | Hidraulica       |     819000        | ISGG              |    954 |  12715.9  |                    0.678116 |               1.00105  |
| GVIO           | GUAVIO             | Hidraulica       |          1.25e+06 | ENDG              |    954 |  12639.6  |                    0.441636 |               0.949054 |
| PRC3           | PORCE III          | Hidraulica       |     700000        | EPMG              |    954 |   9446.3  |                    0.589392 |               0.993095 |
| TBST           | TEBSAB CC          | Termica          |     791000        | TBSG              |    954 |   8546.51 |                    0.471903 |               0.976523 |
| PGUG           | PAGUA              | Hidraulica       |     600000        | ENDG              |    954 |   8137.1  |                    0.592323 |               1.00009  |
| CHVR           | CHIVOR             | Hidraulica       |          1e+06    | CHVG              |    954 |   7872.48 |                    0.343837 |               0.855624 |
| GTPE           | GUATAPE            | Hidraulica       |     560000        | EPMG              |    954 |   7753.64 |                    0.604725 |               0.992544 |
| GTRG           | GUATRON            | Hidraulica       |     512000        | EPMG              |    954 |   6268.41 |                    0.534722 |               0.994914 |
| CHBG           | BETANIA            | Hidraulica       |     540000        | ENDG              |    954 |   5059.72 |                    0.409235 |               0.884695 |
| TCDT           | TERMOCANDELARIA CC | Termica          |     555000        | TCIG              |    954 |   5050.88 |                    0.39748  |               0.983777 |
| QUI1           | EL QUIMBO          | Hidraulica       |     400000        | ENDG              |    954 |   4978.07 |                    0.543553 |               0.977448 |
| ALBG           | ALBAN              | Hidraulica       |     427000        | EPSG              |    954 |   4656.86 |                    0.476327 |               0.927351 |
| PRC2           | PORCE II           | Hidraulica       |     405000        | EPMG              |    953 |   4298.81 |                    0.464076 |               0.98781  |

Figura principal: [08_factor_utilizacion_top.png](figures/08_factor_utilizacion_top.png).

## 9. Forecasting

Se entreno un modelo `GradientBoostingRegressor` con validacion temporal. Se comparo contra baseline naive de ayer y baseline naive semanal.

| Modelo           |   MAE_GWh |   RMSE_GWh |   MAPE_pct |
|:-----------------|----------:|-----------:|-----------:|
| GradientBoosting |   5.60803 |    6.84722 |    2.34533 |
| Naive_semanal    |   9.53244 |   13.711   |    4.07098 |
| Naive_ayer       |  10.5044  |   14.578   |    4.53464 |

Variables mas importantes:

| feature   |   importance |
|:----------|-------------:|
| dayofweek |  0.466546    |
| lag1      |  0.19679     |
| EsFestivo |  0.165526    |
| roll7     |  0.0557746   |
| lag7      |  0.0521146   |
| dayofyear |  0.0346196   |
| trend     |  0.0134271   |
| lag30     |  0.00880939  |
| roll30    |  0.0056967   |
| month     |  0.000695319 |

Figura principal: [09_forecast_holdout.png](figures/09_forecast_holdout.png).

## Riesgos y limites

- `TipoClasificacion` tiene cambios historicos de semantica; para tecnologia se recomienda `TipoGeneracion`.
- Hay 18 filas marcadas como duplicadas por `Fecha + CodigoPlanta`; para agregados de sistema el impacto es pequeno, pero para planta-dia deben revisarse.
- El cruce de capacidad usa la ultima ficha tecnica disponible por planta, no una ficha historica exacta para cada fecha.
- El forecast es un primer modelo de referencia, no un sistema productivo. Requiere monitoreo, backtesting recurrente y reglas de rollback.