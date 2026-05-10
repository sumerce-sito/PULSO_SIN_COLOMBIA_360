# Metodologia

## Flujo

1. Carga del CSV preparado E17D25.
2. Conversion a fechas y unidades GWh.
3. Agregacion diaria, mensual, anual, por tecnologia, por planta y por tipo de despacho.
4. Auditoria de desviaciones y anomalias.
5. Clasificacion calendario con `copesos.es_festivo`.
6. Cruce con parametros tecnicos 0bfc9d para estimar factor de utilizacion.
7. Entrenamiento y evaluacion temporal de forecasting.

## Decision de calidad

Estado: `pass-with-risk`. Los datos son adecuados para analisis descriptivo y modelos exploratorios. Se requiere cautela en analisis planta-dia por duplicados y en factor de utilizacion por uso de ficha tecnica actual.