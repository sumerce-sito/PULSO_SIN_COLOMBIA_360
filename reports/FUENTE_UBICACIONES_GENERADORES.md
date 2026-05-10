# Fuente de ubicaciones de generadores

## Fuente oficial encontrada

- Entidad: UPME, geovisor **Generacion en Colombia**.
- Capa: `Proyectos de generacion (XM)`.
- ArcGIS REST: `https://geo.upme.gov.co/server/rest/services/Capas_EnergiaElectrica/proyectos_generacion_xm/FeatureServer/24`.
- Tipo de geometria: puntos.
- Sistema usado en el GeoJSON exportado: WGS84 con columnas `longitude` y `latitude`.

## Cobertura extraida

- Registros geograficos totales UPME/XM: 589.
- Registros en OPERACION: 411.
- Plantas del estudio E17D25: 582.
- Plantas del estudio con ubicacion exacta por `CodigoPlanta = codigo_sic`: 542.
- Plantas del estudio sin match directo en la capa UPME/XM: 40.
- Cobertura ponderada por generacion real: 99.91%.

## Estados en la capa

| estado_recurso_norm   |   count |
|:----------------------|--------:|
| OPERACION             |     411 |
| PRUEBAS               |     115 |
| INACTIVO              |      61 |
| EN TRAMITE            |       2 |

## Estados de las plantas del estudio con ubicacion

| estado_recurso_norm   |   count |
|:----------------------|--------:|
| OPERACION             |     411 |
| PRUEBAS               |     115 |
| INACTIVO              |      14 |
| EN TRAMITE            |       2 |

## Tecnologias en operacion

| tipo_generacion_norm   |   count |
|:-----------------------|--------:|
| SOLAR                  |     173 |
| HIDRAULICA             |     158 |
| TERMICA                |      68 |
| COGENERADOR            |      12 |

## Plantas del estudio sin match directo

| CodigoPlanta   | TipoGeneracion   |     RealGWh |   Dias |
|:---------------|:-----------------|------------:|-------:|
| TCD2           | Termica          | 86.2284     |     28 |
| TCD1           | Termica          | 84.5365     |     28 |
| 3AXV           | Termica          |  7.44762    |    492 |
| 54091          | Solar            |  5.978      |    117 |
| 2XXR           | Termica          |  3.09542    |    492 |
| 2S8G           | Termica          |  2.15746    |    954 |
| ISGG           | Solar            |  1.7996     |      9 |
| 3HWK           | Solar            |  1.08181    |    492 |
| 5F71           | Hidraulica       |  1.08       |    178 |
| ERRG           | Solar            |  0.45045    |      9 |
| GNYG           | Solar            |  0.02907    |      9 |
| 3AL6           | Termica          |  0.02539    |    484 |
| 3GFQ           | Solar            |  0.00721856 |    954 |
| 3N5E           | Solar            |  0.0066628  |    661 |
| PTR1           | Termica          |  0.00201081 |    954 |
| 5OWN           | Solar            |  0          |     31 |
| 5J8H           | Solar            |  0          |    122 |
| 5OWK           | Solar            |  0          |     31 |
| 5O49           | Solar            |  0          |     31 |
| 5O1W           | Solar            |  0          |     31 |
| 5O17           | Solar            |  0          |     38 |
| 5O1V           | Solar            |  0          |     31 |
| 5O1U           | Solar            |  0          |     31 |
| 5L9Y           | Solar            |  0          |     80 |
| 5O1C           | Solar            |  0          |     38 |
| 5O1A           | Solar            |  0          |     38 |
| 5LTA           | Solar            |  0          |     66 |
| 5PO1           | Solar            |  0          |     10 |
| 5O16           | Solar            |  0          |     38 |
| 5MY6           | Solar            |  0          |     52 |
| 5NK2           | Solar            |  0          |     52 |
| 5O15           | Solar            |  0          |     38 |
| 5OWY           | Solar            |  0          |     31 |
| 5PO2           | Solar            |  0          |     10 |
| 5PUP           | Solar            |  0          |      3 |
| 5PU1           | Solar            |  0          |      3 |
| 5PTW           | Solar            |  0          |      3 |
| 5PTU           | Solar            |  0          |      3 |
| 5PUN           | Solar            |  0          |      3 |
| 5IMB           | Solar            |  0          |    136 |

## Archivos creados

- `data\processed\generadores_ubicaciones_upme_xm.csv`: ubicaciones completas extraidas de UPME/XM.
- `data\processed\generadores_ubicaciones_match_e17d25.csv`: ranking del estudio cruzado con ubicaciones.
- `data\processed\generadores_sin_ubicacion_match_directo.csv`: plantas del estudio sin match directo.

## Nota metodologica

Estas coordenadas provienen de una capa oficial del geovisor UPME. Para las plantas sin match directo por codigo SIC no se asigno coordenada aproximada; deben revisarse con conciliacion manual por nombre, agente, municipio o fuente adicional.