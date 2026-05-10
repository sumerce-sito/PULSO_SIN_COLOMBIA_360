# Validacion de salidas

## Estado

Validacion ejecutada despues de regenerar el pipeline completo.

- Archivos CSV derivados: 25
- Total de filas derivadas: 315,347
- Archivos con infinitos numericos: 0
- Archivos con NaN numericos: 3

Los `NaN` numericos restantes son esperados en razones donde el denominador puede ser cero, por ejemplo desviacion porcentual cuando la programacion es cero o coeficiente de variacion cuando la media de generacion es cero. No quedan valores infinitos.

## Forecast

| Modelo           |   MAE_GWh |   RMSE_GWh |      MAPE |
|:-----------------|----------:|-----------:|----------:|
| GradientBoosting |   5.60803 |    6.84722 | 0.0234533 |
| Naive_semanal    |   9.53244 |   13.711   | 0.0407098 |
| Naive_ayer       |  10.5044  |   14.578   | 0.0453464 |

## Participacion por tecnologia

| TipoGeneracion   |    RealGWh |   Registros |   ParticipacionPct |
|:-----------------|-----------:|------------:|-------------------:|
| Hidraulica       | 160711     |      151548 |          73.1855   |
| Termica          |  45995     |       66778 |          20.9454   |
| Solar            |  10293.5   |      138736 |           4.6875   |
| Cogenerador      |   2184.44  |       11411 |           0.994761 |
| Eolica           |    410.163 |        2578 |           0.186783 |

## Totales anuales

|   Anio |   RealGWh |   DespachoGWh |   RedespachoGWh |   Dias |   RealPromedioDiarioGWh |
|-------:|----------:|--------------:|----------------:|-------:|------------------------:|
|   2023 |   21411.5 |       21238.1 |         21208.8 |     94 |                 227.782 |
|   2024 |   83285.4 |       81919.3 |         81833.1 |    366 |                 227.556 |
|   2025 |   84490.5 |       83140.2 |         83052.2 |    365 |                 231.481 |
|   2026 |   30406.6 |       30384.9 |         30359.7 |    129 |                 235.71  |

## Revision por archivo

| archivo                               |   filas |   columnas |   infinitos |   nan_numericos |
|:--------------------------------------|--------:|-----------:|------------:|----------------:|
| anomalias_desviacion_extrema.csv      |    1856 |         15 |           0 |              36 |
| anomalias_dias.csv                    |       2 |         18 |           0 |               0 |
| cero_real_programado_positivo.csv     |   17661 |         15 |           0 |               0 |
| daily_totals.csv                      |     954 |         15 |           0 |               0 |
| despacho_mensual.csv                  |      66 |          6 |           0 |               0 |
| despacho_total.csv                    |       2 |          6 |           0 |               0 |
| desviacion_diaria.csv                 |     954 |          6 |           0 |               0 |
| desviacion_por_planta.csv             |     582 |          6 |           0 |               0 |
| desviacion_por_tecnologia.csv         |       5 |          6 |           0 |               0 |
| factor_utilizacion_planta_dia.csv     |  291814 |         15 |           0 |               0 |
| factor_utilizacion_resumen_planta.csv |     416 |          9 |           0 |               0 |
| forecast_feature_importance.csv       |      10 |          2 |           0 |               0 |
| forecast_holdout.csv                  |      90 |         16 |           0 |               0 |
| forecast_metrics.csv                  |       3 |          4 |           0 |               0 |
| mix_tecnologia_mensual.csv            |     165 |          4 |           0 |               0 |
| monthly_totals.csv                    |      33 |          8 |           0 |               0 |
| participacion_tecnologia_anual.csv    |      20 |          4 |           0 |               0 |
| participacion_tecnologia_total.csv    |       5 |          4 |           0 |               0 |
| plantas_mas_dias_cero.csv             |      30 |         10 |           0 |               1 |
| plantas_mas_variables.csv             |      30 |         10 |           0 |               0 |
| plantas_mayor_desviacion.csv          |      30 |         10 |           0 |               0 |
| ranking_plantas_generacion.csv        |     582 |         10 |           0 |              31 |
| resumen_habiles_festivos.csv          |       3 |          6 |           0 |               0 |
| top_plantas_generacion.csv            |      30 |         10 |           0 |               0 |
| yearly_totals.csv                     |       4 |          6 |           0 |               0 |