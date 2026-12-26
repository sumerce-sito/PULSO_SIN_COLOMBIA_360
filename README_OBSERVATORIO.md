# PULSO SIN 360 | Observatorio inteligente de energía

Versión independiente del estudio original (main). Aplicación en español, diseño adaptable, sin cómputo de IA local. **Datos históricos disponibles hasta 2026-12-23; no es medición en tiempo real.**

## Ejecutar / desplegar

Python 3.12 recomendado, dependencias fijadas a las versiones probadas.

```sh
pip install -r requirements.txt
streamlit run observatorio.py
```

En [Streamlit Community Cloud](https://share.streamlit.io/) seleccionar el repositorio, la rama independiente de observatorio y el archivo principal `observatorio.py`. No se requiere configurar IA para usar la interfaz, el informe o los módulos analíticos. La app original `streamlit_app.py` se mantiene.

## Siete módulos

1. Visión 360: resumen nacional, contorno cartográfico, mezcla y reproducción mensual.
2. Pulso: ventanas comparables, generación real y redespacho, mezcla mensual.
3. Predicción: Gradient Boosting con holdout temporal de 90 días; comparación con referencia de ayer y semanal, residuos y estimación exploratoria del día posterior al corte.
4. Escenarios: cambios porcentuales hipotéticos por tecnología y diferencia respecto a la producción histórica. No es un simulador físico, de demanda o de despacho.
5. Consulta IA: respuestas numéricas calculadas mediante consulta acotada, gráficas y explicación de alcance. **No es un LLM local**. La explicación narrativa opcional usa la API de Groq GPT-OSS 120B si el usuario introduce su propia clave en el campo de contraseña y acepta el envío de la pregunta y hechos públicos. No se guarda la clave en el repositorio ni se llama automáticamente. Puede deshabilitarse estableciendo `PULSO_ENABLE_AI=0`. No introducir datos personales. [Cuotas del proveedor](https://console.groq.com/docs/rate-limits).
6. Informe: PDF automático con fuentes y límites.
7. Transparencia: fecha de corte, procedencia, conciliación, descarga de datos.

## Fuente, actualización y reproducibilidad

- [XM/SIMEM E17D25](https://www.simem.co/datadetail/e17d259d-ffba-41f1-911c-d2b719a22efa), [catálogo datos.gov.co](https://www.datos.gov.co/es/dataset/Generaci-n-Real-y-Programada-en-las-Plantas-de-Gen/vtmi-tusj), [documentación de integración XM](https://github.com/EquipoAnaliticaXM/API_XM).
- Se conserva el histórico agregado original hasta el 30 de abril de 2026. Se reconsultó mayo a diciembre de 2026 mediante la API pública, con 153.377 registros devueltos hasta el 23 de diciembre. El solapamiento de los nueve primeros días de mayo coincide en generación nacional con el estudio original. Se agregan los registros a escala nacional; no se publican filas nuevas por planta.
- `data/observatorio/source.json` registra las fechas consultadas, fecha de extracción, respuesta reportada por la fuente, control de duplicados y hashes SHA-256.
- El actualizador se ejecuta de forma explícita (no hay una programación automática habilitada):

```sh
python scripts/actualizar_observatorio.py --hasta 2026-12-24
python -m unittest discover -s tests -v
```

El actualizador obtiene meses completos desde mayo de 2026 hasta la fecha indicada, conserva las tablas históricas originales, verifica cobertura continua y conciliación de mezcla mensual y generación diaria; si la consulta falla no sobrescribe los datos por una respuesta parcial. Se conserva el último día efectivamente retornado, no se inventan datos futuros. El proveedor puede revisar los valores o devolver días recientes incompletos. La escritura de archivos se completa antes de que la app valide los hashes.

- Los datos originales de `data/processed` se mantienen intactos. El pipeline integral de 2026 requiere los dos CSV preparados externos originales; esta app nacional es directamente reproducible desde las tablas incluidas sin dichos archivos.
- Los resultados de predicción se regeneran a partir de la serie incluida, con separación temporal. Los rezagos usan observaciones previas, no disponibilidad operacional verificada. No representan pronóstico oficial ni recomendaciones de operación.
- Cartografía: [Natural Earth 1:110m](https://www.naturalearthdata.com/about/terms-of-use/), dominio público; geometría simplificada, sin localización de instalaciones.

## Validación

Pruebas automatizadas con Streamlit AppTest de los siete módulos, controles de ventanas, escenarios y consulta; conciliación de datos, métricas, integridad, PDF y respuesta del proveedor simulada. La llamada real de IA exige clave y no se realiza en pruebas. No se afirma validación clínica, eléctrica, operacional ni auditoría independiente.

Estudio independiente de Hollman Ojeda. Sin afiliación ni respaldo oficial de XM, SIMEM o MinCiencias.
