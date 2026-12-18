# Reporte de validación

## 1. Suma de instituciones vs. total publicado
- Celdas comparadas: 6,315
- Coinciden (±0,5): 6,223 (98.5%)

Cuadros con más diferencia:

| edicion | nivel | sector | tipo | cuadro | celdas | max_dif |
|---|---|---|---|---|---|---|
| 2014 | posgrado | privado | tipo_titulo | 3.2.4.a | 4 | 301.0 |
| 2014 | posgrado | estatal | tipo_titulo | 3.1.4 | 3 | 289.0 |
| 2019 | pregrado_grado | privado | serie | 2.2.3 | 7 | 233.0 |
| 2023 | pregrado_grado | privado | serie | 2.2.4 | 6 | 233.0 |
| 2021 | pregrado_grado | privado | serie | 2.2.3 | 7 | 233.0 |
| 2020 | pregrado_grado | privado | serie | 2.2.3 | 7 | 233.0 |
| 2022 | pregrado_grado | privado | serie | 2.2.3 | 7 | 233.0 |
| 2024 | pregrado_grado | privado | serie | 2.2.4 | 5 | 233.0 |
| 2018 | pregrado_grado | estatal | disciplina | 2.1.10 | 5 | 180.0 |
| 2019 | pregrado_grado | privado | disciplina | 2.2.14 | 3 | 40.0 |
| 2019 | pregrado_grado | estatal | serie | 2.1.3 | 1 | 32.0 |
| 2019 | posgrado | privado | serie | 3.2.3.a | 4 | 19.0 |
| 2022 | posgrado | privado | serie | 3.2.3.a | 3 | 19.0 |
| 2021 | posgrado | privado | serie | 3.2.3.a | 3 | 19.0 |
| 2024 | posgrado | privado | serie | 3.2.3.a | 3 | 19.0 |

## 2. Coherencia entre cuadros de la misma edición (total por institución)
- Institución-año comparados: 2,244; con desvío > 0: 3

| edicion | nivel | sector | institucion_id | anio | clima_educativo | edad | genero | modalidad | rama | region_rama | serie | tipo_titulo | max_desvio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024 | pregrado_grado | estatal | EST-litoral | 2024 | 2,387.0 | 2,401.0 | 2,387.0 | 2,387.0 | 2,387.0 | 2,387.0 | 2,387.0 | nan | 14.0 |
| 2014 | pregrado_grado | privado | PRI-norte-santo-tomas-de-aquino | 2014 | nan | nan | 572.0 | nan | 572.0 | 567.0 | 572.0 | nan | 5.0 |
| 2024 | pregrado_grado | estatal | EST-rosario | 2024 | 4,179.0 | 4,184.0 | 4,179.0 | 4,179.0 | 4,179.0 | 4,179.0 | 4,179.0 | nan | 5.0 |

## 3. Discrepancias entre ediciones (misma celda, distinto valor)
- Celdas publicadas en >1 edición con valores distintos: 26

| nivel | sector | tipo | celdas |
|---|---|---|---|
| posgrado | estatal | serie | 2 |
| posgrado | internacional | region_rama | 17 |
| pregrado | estatal | pregrado | 3 |
| pregrado_grado | estatal | serie | 2 |
| pregrado_grado | privado | serie | 2 |

## 4. Cobertura del panel consolidado de egresados

| nivel | sector | instituciones | anio_min | anio_max | celdas | con_dato |
|---|---|---|---|---|---|---|
| posgrado | estatal | 77 | 2011 | 2024 | 1012 | 659 |
| posgrado | extranjero | 1 | 2011 | 2024 | 14 | 8 |
| posgrado | internacional | 1 | 2011 | 2024 | 14 | 14 |
| posgrado | privado | 70 | 2011 | 2024 | 941 | 665 |
| pregrado | estatal | 73 | 2017 | 2024 | 584 | 494 |
| pregrado | privado | 70 | 2017 | 2024 | 555 | 395 |
| pregrado_grado | estatal | 77 | 2004 | 2024 | 1527 | 1146 |
| pregrado_grado | privado | 72 | 2004 | 2024 | 1425 | 1138 |

## 5. Excel vs. CSV oficiales 2020-2022 (serie de egresados de grado)
- Celdas comparadas: 4,752; idénticas: 4,694; 0 vs. '-': 28; otras diferencias: 30

| edicion | sector | etiqueta | celdas |
|---|---|---|---|
| 2020 | privado | Gran Rosario | 9 |
| 2021 | privado | Gran Rosario | 10 |
| 2022 | privado | Gran Rosario | 11 |
