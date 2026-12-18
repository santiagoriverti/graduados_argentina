# Estructura de los datos — Anuarios de Estadísticas Universitarias (SPU)

> Documento técnico de relevamiento. Fuente: <https://www.argentina.gob.ar/educacion/universidades/informacion/publicaciones/anuarios>
> Relevado el 18/12/2026 sobre los 11 ZIP de `datos/` (formato Excel) y los 3 ZIP en CSV de la página (2020–2022).

---

## 1. Qué publica la página

La Subsecretaría de Políticas Universitarias (SPU) publica un **Anuario Estadístico** por año académico, en tres formatos:

| Formato | Ediciones | URL de descarga (patrón) | ¿Está en `datos/`? |
|---|---|---|---|
| **Excel** (ZIP con `.xlsx`/`.xls` + `.docx`) | 2014 – 2023 + *Adelanto 2024* | ver tabla 1.1 | **Sí** (las 11) |
| **CSV** (ZIP, solo caps. 2 y 3) | 2020, 2021, 2022 | `/sites/default/files/2020/04/anuario_csv_{AAAA}.zip` | No |
| **PDF** (libro completo) | 1999-2000, 1999-2003, 2000-2004, 2005 … 2015 | `/sites/default/files/anuario_{AAAA}.pdf` | No |

### 1.1 Archivos Excel y su edición

| Archivo en `datos/` | Edición | URL de origen | Observación |
|---|---|---|---|
| `anuario_2014.zip` | 2014 | `/sites/default/files/anuario_2014.zip` | |
| `anuario_2015.zip` | 2015 | `/sites/default/files/anuario_2015.zip` | Sin posgrado (ver §6) |
| `anuario_2016.zip` | 2016 | `/sites/default/files/anuario_2016.zip` | Sin cap. 5 |
| `anuario_2017_2.zip` | 2017 | `/sites/default/files/anuario_2017_2.zip` | Sin cap. 6 |
| `anuario_2018_1.zip` | 2018 | `/sites/default/files/anuario_2018_1.zip` | Sin cap. 6 |
| `Anuario_Estadísticas_Universitarias_2019.zip` | 2019 | Google Drive (link de la página) | |
| `anuario_2020.zip` | 2020 | `/sites/default/files/anuario_2020.zip` | |
| `anuario_2021.zip` | 2021 | `/sites/default/files/2020/04/anuario_2021.zip` | |
| `anuario_2022_0.zip` | 2022 | `/files/anuario2022zip-1` | |
| `rv_anuario_finales_todos.zip` | **2023** | `/sites/default/files/rv_anuario_finales_todos.zip` | El nombre no dice el año |
| `adelanto_anuario_24_14-08.zip` | **2024 (adelanto parcial)** | `/sites/default/files/2020/04/adelanto_anuario_24_14-08.zip` | Prefijo `Z` en los nombres, sin Anexo metodológico |

Los PDF 1999–2013 solo sirven para extender series **antes de 2004**: los Excel ya cubren 2004 en adelante (ver §4.3).

---

## 2. Organización de cada edición (capítulos)

Cada ZIP trae **un libro de Excel por capítulo**. Cada libro tiene muchas hojas, **una por cuadro o gráfico** del anuario impreso.

| Cap. | Contenido | Nivel de desagregación típico | Hojas (2024) |
|---|---|---|---|
| 0 / 0.1 | Presentación, Introducción (`.docx`) | — | — |
| **1.1** | Datos generales del sistema | Sector de gestión, región CPRES, rama, terminal de ingeniería | 72 |
| **1.2** | Indicadores por institución | Institución | 9 |
| **2.1** | Pregrado y grado: **gestión estatal** | **Institución** × variable | 46 |
| **2.2** | Pregrado y grado: **gestión privada** | **Institución** × variable | 46 |
| **3.1** | Posgrado: gestión estatal | Institución, tipo de título | 19 |
| **3.2** | Posgrado: gestión privada (+ internacional / extranjera) | Institución, tipo de título | 24 |
| 4 | RHUN: recursos humanos de las universidades nacionales | Universidad × escalafón | 24 |
| 5 | Presupuesto de las universidades nacionales | Universidad × fuente / objeto del gasto | 23 |
| 6.x | Programas de la SPU (Calidad, PIESCI, Becas Belgrano, etc.) | Variable, mezcla de `.docx` y `.xlsx` | — |
| Anexo | Aspectos metodológicos (`.docx`): definiciones, signos y clasificación de ramas y disciplinas | — | — |

**Para un proyecto sobre graduados, el núcleo son los capítulos 2.1 y 2.2** (pregrado y grado por institución) y **3.1 y 3.2** (posgrado). Los capítulos 1.1 y 1.2 sirven para validar totales.

---

## 3. Unidad de medida y definiciones (Anexo metodológico)

| Concepto | Definición oficial | Implicancia analítica |
|---|---|---|
| **Egresado** | Estudiante que completa todos los cursos y requisitos de **la oferta a la que pertenece** | Se cuentan **títulos otorgados por oferta**, no personas. Si alguien obtiene dos títulos, cuenta dos veces. |
| **Oferta académica** | Un título dictado en una unidad académica de una institución en un año dado | Es la unidad de registro de base (no la publican desagregada). |
| **Pregrado y grado** | Se publican **juntos** | Los títulos intermedios o de pregrado (tecnicaturas, etc.) están incluidos en el total. Desde 2017 hay un cuadro aparte solo de pregrado (§4.2). |
| **Año académico** | 1/abril del año *t* al 31/marzo de *t+1* | El "año 2024" de egresados = egresos entre abr-2024 y mar-2025. |
| Estudiantes | Nuevos inscriptos + reinscriptos | |
| Egresados por equivalencia | Egresados que ingresaron a la oferta por equivalencia | Están incluidos en el total. |
| Género | Varones / Mujeres; desde 2021 existe "no binario", publicado **solo en totales** | La suma V + M puede no dar el total. |
| Pandemia | 2020 y 2021 se declaran "**estadísticamente singulares**" | La UBA, por ejemplo, pasa de 17.344 egresados (2019) a 7.725 (2020) y vuelve a 18.936 (2021). |
| Rama de estudio | Ciencias Aplicadas, Básicas, de la Salud, Humanas, Sociales, + "Sin rama" | Cada rama abre en disciplinas (clasificación en el Anexo). |
| Región | Región CPRES (Bonaerense, Centro, Metropolitana, Noreste, Noroeste, Nuevo Cuyo, Sur) | Se asigna por la localización de la oferta, no de la sede de la institución. |
| Clima educativo del hogar | Máximo nivel educativo entre madre y padre | Solo desde la edición 2023. |

### 3.1 Signos convencionales que aparecen en las celdas

| Signo | Significado | Tratamiento sugerido |
|---|---|---|
| `-` | No corresponde informar (institución inexistente o sin oferta) | `NaN` estructural (no es cero) |
| `…` | Información no declarada por la institución | `NaN` (dato faltante) |
| `*` | Dato en proceso de validación con la institución | `NaN` y bandera |
| `NDI` | Información no disponible en la institución | Categoría propia en los cuadros de nivel educativo de los padres |
| `///` | Aparece en la columna de tasa (CSV) cuando no es calculable | `NaN` |
| `0` | Cero real | 0 |

---

## 4. Estructura física de los cuadros de egresados

### 4.1 Layout de una hoja (Excel)

Todas las hojas son **cuadros de presentación**, no tablas planas. El patrón estándar es este (ejemplo: 2024, `C 2.1.4`):

```
fila 0   (vacía; en 2014–2016 dice "Departamento de Información Universitaria…")
fila 1   col B: "Cuadro 2.1.4 - Egresados de títulos de pregrado y grado … Período 2014 - 2024"
fila 3   col B: "Instituciones" | "Años" (celda combinada) | … | "Tasa crecimiento promedio anual"
fila 4   col B: (vacío)         | 2014 | 2015 | … | 2024 |
fila 5   Total Instituciones Estatales      ← subtotal
fila 6   Total Universidades Nacionales     ← subtotal
fila 7…  Alto Uruguay, Artes (1), Arturo Jauretche, …  ← instituciones
fila 68  Total Institutos Universitarios Nacionales   ← subtotal intercalado
…        Total Universidades Provinciales / Total Institutos Universitarios Provinciales
…        Notas (1)…(n), "Fuente: …", nota COVID
```

Características que hay que contemplar al parsear:

- **La columna A está vacía.** Los datos empiezan en la columna B.
- **El encabezado tiene dos niveles** (fila 3 y fila 4), con celdas combinadas. En los cuadros por género, rama o región, el nivel 1 es la variable (por ejemplo, "Ciencias Aplicadas") y el nivel 2 es la medida (`EST`, `NI`, `RE`, `EGR`/`EGRE`) o la subcategoría.
- **La fila de encabezado no está fija.** Es la 4 en casi todas las ediciones, la 5 en 2018 y la 11 en el `C2.1.3` de 2021. Hay que detectarla buscando una fila con ≥5 años.
- **Los subtotales están mezclados con las instituciones.** Hay que filtrarlos por la etiqueta (`^Total`).
- **Las etiquetas traen llamadas a notas:** `Artes (1)`, `Rosario(2)`, `DD. HH. Madres de Plaza de Mayo (3) (5)`. Hay que limpiarlas con regex `\s*\(\d+\)`.
- **Los nombres de las instituciones son cortos** ("Buenos Aires", "Tecnológica Nacional", "Sur"). **No hay código de institución.** Un mismo nombre corto puede repetirse entre sectores ("Gran Rosario", "Madres de Plaza de Mayo").
- **Al pie hay notas de texto largo** (procedencia de los datos, imputaciones y refundaciones). Conviene **extraerlas y guardarlas**, porque documentan datos repetidos de años anteriores (§6).
- **Formato numérico inconsistente:**
  - Restos de punto flotante en 2014 (`377.0000000000002`).
  - Tasa de crecimiento en **%** en algunas ediciones (`2.5`) y como **fracción** en otras (`0.017`). En 2021 llega a venir como texto con coma (`"2,5"`).
  - Los años del encabezado pueden venir como `int` o `float` (`2021.0`).
  - En los cuadros de nivel educativo de los padres (2023–2024), los valores son **proporciones (0–1)** y no conteos, salvo la columna Total.
- Algunas hojas combinan **varios cuadros y gráficos en la misma hoja** (por ejemplo, `C 1.1.22d - G 1.1.16d`, o `C 3.2.1.a.b.c` con los sub-cuadros a/b/c apilados verticalmente). Para separarlos hay que detectar las filas de título `Cuadro …`.

### 4.2 Catálogo de cuadros de egresados de pregrado y grado (por edición)

**La numeración de los cuadros cambia entre ediciones.** El parser no puede guiarse por el número: tiene que identificar cada cuadro por su **título**.

| Contenido (por institución) | 2014–2022 (estatal / privada) | 2023–2024 (estatal / privada) | Desde |
|---|---|---|---|
| **Serie de egresados (11 años) + tasa** | `2.1.3` / `2.2.3` | `2.1.4` / `2.2.4` | 2014 (serie 2004–2014) |
| Est., NI, RE, **EGR** por **género** (abs. y %) | `2.1.4a,b` / `2.2.4a,b` | `2.1.5a,b` / `2.2.5a,b` | 2014 |
| **Egresados por grupo de edad** | — | `2.1.9` / `2.2.9` | **2023** |
| Est., NI, RE, EGR por **rama** | `2.1.9` / `2.2.9` | `2.1.13` / `2.2.13` | 2014 |
| Est., NI, RE, EGR por **disciplina** (un cuadro por rama, + "sin rama") | `2.1.10–2.1.14(a)` / `2.2.10–14` | `2.1.14–2.1.18(a)` / `2.2.14–18a` | 2014 |
| **Egresados** por **región CPRES × rama** | `2.1.17` / `2.2.17` | `2.1.22` / `2.2.22` | 2014 |
| Est., NI, (RE), EGR por **modalidad** (presencial / a distancia) | `2.1.21` (2015–16) → `2.1.20` | `2.1.26` / `2.2.26` | 2015 (la edición 2014 no lo trae) |
| **Egresados solo de pregrado** (serie) | `2.1.23` / `2.2.23` (2019–2022) | `2.1.29` / `2.2.29` | 2019 (serie desde 2017) |
| Egresados por **nivel educativo de la madre** | — | `2.1.32` / `2.2.32` | **2023** |
| Egresados por **nivel educativo del padre** | — | `2.1.33` / `2.2.33` | **2023** |
| Egresados por **clima educativo del hogar** | — | `2.1.35` / `2.2.35` | **2023** |

> Atención: en los libros de **gestión privada**, varios títulos de cuadros de disciplina dicen `2.1.x` por error de copia (por ejemplo, la hoja `C 2.2.15` se titula "Cuadro 2.1.15"). Para saber el sector hay que fiarse del **nombre del archivo**, no del título.

Cuadros de egresados en los capítulos 1.1 y 1.2 (agregados, útiles para control):

| Cuadro (2024) | Contenido |
|---|---|
| `1.1.14` | Est./NI/RE/EGR por género y sector |
| `1.1.18` | **Serie de egresados por sector** (Total / Estatal / Privado), 2014–2024 |
| `1.1.19`, `1.1.20` | Por rama y sector |
| `1.1.21` | Por rama × región × sector |
| `1.1.22a–e` | Ingeniería por terminal CONFEDI (serie desde 2011) |
| `1.1.28`, `1.1.31` | Egresados de posgrado por rama y por región, según tipo de título |
| `1.1.48–1.1.51` | Egresados por nivel educativo de madre y padre y clima educativo (agregado) |
| `1.2.1a/b` | Indicadores por institución: EGR absolutos, % del total y **% mujeres egresadas** |

### 4.3 Catálogo de cuadros de egresados de posgrado

| Contenido | Edición 2014 | 2016 | 2017–2024 |
|---|---|---|---|
| Serie de egresados por institución | `3.1.1` (Est + NI + EGR juntos) | `3.1.1.c` (2013–2016) | `3.1.3` estatal / `3.2.3.a,b,c` privada (en 2024: 2016–2024) |
| Por tipo de título (Doctorado / Maestría / Especialización) | `3.1.2–3.1.4` | `3.1.4` | `3.1.6` / `3.2.6.a,b` |
| Por rama y disciplina × tipo de título | `3.1.6` | `3.1.6` | `3.1.7` / `3.2.7.a,b(,c)` |
| Por región CPRES × rama × tipo de título | `3.1.7–3.1.9` | `3.1.9` | `3.1.10` / `3.2.10.a,b(,c)` |
| Por modalidad | — | `3.1.14` | `3.1.15` (2017–23) → `3.1.16` (2024) |

En el sector privado de posgrado, el sufijo `a` es siempre **privada**, pero el orden de `b` y `c` **cambia entre ediciones** (p. ej. en 2018 `b` = internacional y `c` = extranjera; en el Adelanto 2024 `b` = extranjera y `c` = internacional). El parser toma el sector del título ("gestión extranjera" / "gestión internacional"), nunca del sufijo.

**Errores verificados en la fuente** (el pipeline los descarta o los marca):
- Edición 2018, `C 3.2.13` (posgrado privado por modalidad): repite exactamente los valores de 2017 (45/45 instituciones) aunque el título dice "Año 2018".
- Edición 2021: el ZIP trae `3.2 Posgrado Gestión Privada 2021 - copia.xlsx`, duplicado del libro 3.2.
- Ediciones 2014–2024, cuadros `2.x.4.b` / `2.x.5.b`: son de **porcentajes** (con un bloque auxiliar de absolutos sólo en los totales); los absolutos están en el cuadro `.a`.
- Ediciones 2019 en adelante: Gran Rosario figura como Universidad con "-" en los años en que era Instituto Universitario, pero los totales del sector sí incluyen esos egresados (diferencia de 13 a 233 entre suma y total). Las ediciones 2014–2018 tienen el dato.
- Algunas series de posgrado privado repiten un mismo valor varios años seguidos (p. ej. Salvador 2013–2016 = 232): es imputación de la fuente por falta de declaración, no un error del parser.

---

## 5. Formato CSV (2020–2022)

- Un ZIP por año, con carpetas `Capitulo 2 Pregrado Grado Estatal`, `… Privado`, `Capitulo 3 Posgrado Estatal` y `… Privado`. Son unos 100 archivos `Cuadro_X_Y_Z[_a|_b].csv` por año.
- **Solo cubren los capítulos 2 y 3.** No incluyen 1.1, 1.2, 4, 5 ni 6.
- **Separador `|`**, codificación **UTF-8**, fin de línea CRLF.
- Tienen **un solo encabezado, plano**, con nombres de columna normalizados:
  - Series: `nombre_corto|_2012|_2013|…|_2022|tasa`
  - Por rama: `nombre_corto|estudiantes|nuevos_inscriptos|reinscriptos|egresados|est_ciencias_aplicadas|ni_ciencias_aplicadas|r_ciencias_aplicadas|e_ciencias_aplicadas|…`
- Siguen incluyendo **las filas de subtotales** (`Total Instituciones Estatales`, `Total Universidades Nacionales `, con espacio final).
- Los faltantes vienen como **celda vacía**, sin distinguir entre `-` y `…`. La tasa no calculable aparece como `///`.
- La numeración de archivos sigue la de la edición Excel correspondiente (esquema 2014–2022).

Ventaja: se parsean directo. Desventaja: solo hay 3 años y se pierde la distinción entre tipos de faltante. **Recomendación: usar el Excel como fuente principal y los CSV como control cruzado para 2020–2022.**

---

## 6. Calidad de datos y particularidades detectadas

### 6.1 Consistencia entre ediciones (verificado)

- Cada edición publica una **ventana móvil de 11 años** en la serie de egresados por institución: la de 2014 cubre 2004–2014, la de 2024 cubre 2014–2024. **Encadenando ediciones se obtiene la serie 2004–2024.**
- **No se encontraron revisiones retroactivas.** El total estatal de egresados de cada año coincide en todas las ediciones que lo incluyen (por ejemplo, 2014 = 81.552 en las 11 ediciones). Comparando la edición 2024 contra las de 2014, 2019 y 2022 a nivel **institución × año**, hay **0 diferencias** en 56, 456 y 684 celdas comunes, respectivamente.
- **Excepción (reclasificación de subtotales):** el subtotal "Total Universidades Nacionales" de 2015 vale 80.648 en la edición 2016 y 79.885 en las ediciones 2021 y 2024. El total general no cambia. La diferencia se explica por instituciones que cambian de tipo (por ejemplo, el IUNA pasa a Universidad Nacional de las Artes). → **Los subtotales hay que recalcularlos desde las instituciones, no tomarlos del archivo.**

### 6.2 Cambios institucionales (afectan la continuidad de las series)

Están documentados en las notas al pie:

| Evento | Efecto en la serie |
|---|---|
| IUNA → **Universidad Nacional de las Artes** (2014) | Hasta 2014 aparece como Instituto Universitario (`IUNA`); después, como `Artes` |
| Institutos Aeronáutico, Naval y del Ejército → **Universidad de la Defensa** (2014) | Hasta 2014 se reportan por separado |
| Madres de Plaza de Mayo: universidad privada → Instituto Universitario estatal (2015) → **Universidad Nacional** (2023) | **Cambia de sector** de gestión |
| Instituto Univ. del Gran Rosario → Universidad (2019) | Cambia de tipo dentro del sector privado |
| Universidad Pedagógica Provincial → transferida a la Universidad Pedagógica Nacional (Ley 27.194) | Discontinuidad |
| Universidades nuevas (Alto Uruguay, Comechingones, Guillermo Brown, Hurlingham, Delta, Pilar, Scalabrini Ortiz, etc.) | Aparecen con `-` antes de su creación |
| Renombres de etiqueta | `Instituto Univ. del Ejército` → `Enseñanza Superior del Ejército`; `Sudoeste` → `Provincial del Sudoeste`; `Total Universidad Provincial` → `Total Universidades Provinciales` |

→ Hace falta una **tabla maestra de instituciones** (`id_institucion`, nombre corto por edición, nombre oficial, sector, tipo, año de creación, sucesora/antecesora).

### 6.3 Datos imputados (repetición del año anterior)

Las notas al pie avisan cuando una institución no informó y **se repitió el dato de otro año**. Ejemplos de la edición 2024 (privadas): Universidad del Este 2017 = 2016; Salesiana 2016–2017 = 2015 y 2023 = 2022; Salvador 2021 = 2019 y 2023 = 2022; ITBA 2018 = 2017 y 2022 = 2021; Escuela Univ. de Teología 2021 = 2020. En la edición 2014: Villa Mercedes 2014 = 2013. → **Conviene parsear las notas y marcar esas celdas con una bandera `imputado`.**

### 6.4 Inconsistencias internas

- En 2024, el total estatal de egresados es **96.183** en `C 2.1.4`, `2.1.5a` y `2.1.13`, pero **96.202** en `C 2.1.9` (por edad). Los cuadros que cruzan variables pueden no cerrar exactamente.
- En `C 2.1.32` a `2.1.35` (2024), la **UBA tiene 96% de NDI** en el nivel educativo de los padres. Eso sesga el agregado nacional.
- La "Fuente" del pie dice "Departamento de Información Universitaria – DNPeIU – SPU" hasta 2021 y "Dirección de Recursos Humanos Universitarios. DNPCeIU" en 2023–2024. Es un cambio de rótulo, no de base.

### 6.5 Archivos duplicados o mal nombrados dentro de los ZIP

| Edición | Archivo | Situación |
|---|---|---|
| 2015 | `3.1 - pregado-grado - estatal.xlsx`, `3.2 - … privada - nuevo.xlsx` | **No son de posgrado.** Son otra versión de los cuadros 2.1 y 2.2 (8 de 26 hojas difieren). **La edición 2015 no trae posgrado en Excel.** |
| 2016 | `Cuadros_pregrado_grado_estatal_2016.xlsx` y `…(1).xlsx` | Equivalentes: solo difiere la precisión decimal de la tasa |
| 2016 | `1.2 Indicadores 2016.xls` y `.xlsx` | Dos versiones |
| 2016 | `tablas anuario 2016 (1).xlsx` | Es el capítulo 6 (programas SPU) |
| 2021 | `3.2 Posgrado Gestión Privada 2021 - copia.xlsx` | Idéntico al original |
| 2022 | `~$exo_Aspectos Metodológicos 2022.docx` | Archivo temporal de Word, descartar |
| 2014–2022 | Nombres con acentos | Están mal codificados dentro del ZIP (mezcla de CP437 y UTF-8). `unzip` de Git Bash **omite archivos en silencio**. Hay que extraer con Python `zipfile`, re-decodificando los nombres. |

---

## 7. Cobertura resultante para un panel de graduados

| Dimensión | Pregrado + grado | Posgrado |
|---|---|---|
| Total por institución × año | **2004 – 2024** (encadenando ediciones) | 2013 – 2024 (por institución, desde la edición 2016) |
| × género | 2014 – 2024 (un corte por edición) | — (solo agregados) |
| × rama / disciplina | 2014 – 2024 | 2014 – 2024 (rama × tipo de título) |
| × región CPRES (× rama) | 2014 – 2024 | 2014 – 2024 |
| × modalidad | 2015 – 2024 | 2016 – 2024 |
| × edad | 2023 – 2024 | — |
| × nivel educativo de los padres / clima educativo | 2023 – 2024 | — |
| Solo pregrado (títulos intermedios) | 2017 – 2024 | n/a |
| × tipo de título | n/a | 2014 – 2024 |
| Antes de 2004 | Solo en PDF (1999–2003) | — |

Los cortes por género, rama, región y modalidad están **cruzados con la institución pero no entre sí** (por ejemplo, no hay rama × género por institución). Además, cada edición publica **solo su propio año** para esos cortes: para tener la serie hay que leer una edición por año.

---

## 8. Recomendaciones para el pipeline de ingesta

1. **Extraer** los ZIP con Python (`zipfile` + re-decodificación CP437→UTF-8 y normalización NFC). Descartar `~$*`, `* - copia*` y `*(1)*`.
2. **Indexar** todas las hojas: (edición, archivo, hoja, número de cuadro, título). Clasificar cada cuadro **por regex sobre el título** (no por número ni nombre de hoja), con el sector tomado del nombre del archivo.
3. **Parsear** cada cuadro:
   - detectar la fila del título, la(s) fila(s) de encabezado y el bloque de datos;
   - aplanar el encabezado de dos niveles en `variable × medida`;
   - limpiar las etiquetas (llamadas `(n)` y espacios);
   - separar las filas `Total …` (guardarlas solo para validar);
   - mapear los signos (`-`, `…`, `*`, `///`) a `NaN` más una columna `estado_dato`;
   - redondear los conteos a entero y normalizar las tasas.
4. **Formato largo (tidy)** de salida: `edicion, anio_dato, sector, tipo_institucion, institucion_id, nivel, dimension, categoria, medida, valor, estado_dato, cuadro_origen`.
5. **Tabla maestra de instituciones** con mapeo de nombres cortos por edición y eventos de sucesión (§6.2).
6. **Deduplicar** años repetidos entre ediciones: tomar el valor de la **edición más reciente** y verificar que coincida (hoy coinciden). Registrar cualquier discrepancia.
7. **Validaciones:** suma de instituciones = total publicado; estatal + privado = `1.1.18`; Excel = CSV en 2020–2022; marcar 2020–2021 (COVID) y las celdas imputadas según las notas.
