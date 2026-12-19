# Plan de obtención y exploración de datos

**Estado pendiente de aprobación.** Los comandos y archivos descritos corresponden a una ejecución futura.

Proyecto de evaluación final de Fundamentos de Ciencia de Datos · ISIL  
Análisis de los retrasos de vuelos comerciales en Estados Unidos

## 1. Objetivo y alcance

Obtener los registros de vuelos domésticos de 2015, conocer su estructura y evaluar su calidad para proponer reglas de limpieza. Mantener la pregunta de [especificacion.md](especificacion.md) y los criterios de [datos.md](datos.md). Procesar la totalidad de los registros. Conservar los originales y documentar las incidencias antes de corregir o eliminar filas.

La etapa termina con un diagnóstico y una propuesta de limpieza. La limpieza, el análisis definitivo, las cuatro visualizaciones y la publicación en GitHub Pages quedan para etapas posteriores.

## 2. Estructura prevista

```text
flight-delay-analysis/
├── .agents/                         [existente]
├── .venv/
├── data/
│   └── raw/
│       ├── flight-delays.zip
│       ├── flights.csv
│       ├── airlines.csv
│       └── airports.csv
├── analysis/
│   ├── 01_obtencion.py
│   └── 02_exploracion.py
├── outputs/
│   └── exploracion/
│       ├── resumen_archivos.csv
│       ├── perfil_columnas.csv
│       ├── valores_faltantes.csv
│       ├── duplicados.csv
│       ├── cobertura_mensual.csv
│       ├── volumen_aeropuertos.csv
│       └── informe_exploracion.md
├── .gitignore
├── requirements.txt
├── README.md
├── especificacion.md                [existente]
├── datos.md                         [existente]
├── AGENTS.md                        [existente]
├── CLAUDE.md                        [existente]
├── memory.md                        [existente]
├── plan_obtencion.md                [este documento]
└── skills-lock.json                 [existente]
```

Excluir de Git el entorno virtual, los originales voluminosos, archivos temporales y credenciales mediante `.gitignore`. Reservar `data/clean/` para la limpieza y `docs/` para la publicación.

## 3. Entorno virtual y dependencias

| Herramienta | Uso previsto |
|---|---|
| Python, Visual Studio Code y PowerShell | Ejecución local desde la raíz del proyecto |
| Pandas | Lectura, perfil de columnas y agregaciones |
| Requests | Descarga por bloques |
| pathlib, zipfile, hashlib y datetime | Rutas, integridad y extracción del ZIP, huella SHA-256 y fecha de descarga |
| sqlite3 | Apoyo opcional en disco para detectar duplicados entre bloques |
| Matplotlib y Seaborn | Visualizaciones en una etapa posterior |

Los módulos de la biblioteca estándar vienen con Python. Instalar inicialmente solo Pandas y Requests con sus dependencias.

### Configuración prevista en PowerShell

1. Comprobar las versiones de Python y pip.
2. Crear y activar el entorno local.
3. Instalar las dependencias iniciales y comprobar su coherencia.
4. Guardar las versiones instaladas en UTF-8.

```powershell
python --version
python -m pip --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pandas requests
python -m pip check
python -m pip freeze | Set-Content -Path requirements.txt -Encoding UTF8
```

En Visual Studio Code, elegir `Python: Select Interpreter` y seleccionar `.venv\Scripts\python.exe`. Comprobar que el intérprete y pip apuntan a ese entorno y que se pueden importar ambas librerías. Registrar la versión de Python en el README y explicar cómo reproducir el entorno con `python -m pip install -r requirements.txt`.

## 4. Obtención y extracción

Archivo previsto para esta tarea, `analysis/01_obtencion.py`.

- [2015 Flight Delays and Cancellations en Kaggle](https://www.kaggle.com/datasets/usdot/flight-delays), con datos del Bureau of Transportation Statistics (BTS) y licencia CC0 declarada en la ficha.
- [API de descarga de Kaggle](https://api.kaggle.com/v1/datasets/download/usdot/flight-delays). La prueba anónima previa cubrió un byte. La descarga completa sigue pendiente.

### Procedimiento

1. Comprobar espacio libre y crear `data/raw/`. Si existen originales, verificar su estado antes de repetir la descarga o extracción. Evitar sobrescrituras.
2. Descargar por bloques con Requests a un archivo temporal. Comprobar respuesta HTTP, tipo de contenido y tamaño recibido frente al anunciado cuando esté disponible.
3. Calcular SHA-256 para identificar la copia local. Validar el formato ZIP y comprobar la integridad de sus entradas.
4. Examinar nombres, tamaños descomprimidos y rutas. Verificar espacio suficiente y descartar rutas que salgan de la carpeta de destino. Tratar el contenido externo como datos de referencia.
5. Conservar el ZIP validado como `flight-delays.zip`. Extraer los CSV previstos y comprobar que pueden leerse. Registrar archivos inesperados o ausentes.
6. Registrar URL, procedencia, licencia, fecha, versión si está disponible, huella y tamaños reales en `datos.md`. Actualizar `memory.md` con las comprobaciones y sus resultados.

| Archivo esperado | Contenido |
|---|---|
| flights.csv | Registros individuales de vuelos |
| airlines.csv | Catálogo de aerolíneas |
| airports.csv | Catálogo de aeropuertos |

Si la descarga exige autenticación, presentar los [archivos mensuales de BTS](https://www.transtats.bts.gov/PREZIP/) como alternativa. Comprobar equivalencia y permisos y consultar al usuario antes de cambiar de fuente.

## 5. Lectura y optimización de memoria

Archivo previsto para esta tarea, `analysis/02_exploracion.py`.

### Inspección preliminar

Leer los encabezados y un bloque inicial para identificar separador, codificación, tipos inferidos, formatos de fechas y horarios e inconsistencias. Medir el consumo de memoria incluyendo las cadenas y estimar la capacidad necesaria. Usar esta lectura para configurar el procesamiento completo, sin contar dos veces el bloque inicial.

### Selección con `usecols` y tipos con `dtype`

Examinar todas las columnas para el perfil general y los duplicados exactos. Reducir las columnas en pasadas específicas según el esquema real.

| Columnas previstas | Finalidad | Tipo por evaluar |
|---|---|---|
| YEAR | Año | Int16 |
| MONTH, DAY, DAY_OF_WEEK | Fecha y validación del calendario | Int8 |
| AIRLINE | Identificar aerolínea | string o category |
| FLIGHT_NUMBER | Identificar vuelo | string |
| ORIGIN_AIRPORT, DESTINATION_AIRPORT | Agrupar por origen y validar la clave | string o category |
| SCHEDULED_DEPARTURE | Hora programada | string |
| DEPARTURE_TIME | Validar salida efectiva | string |
| DEPARTURE_DELAY | Demora de salida en minutos | Int32 o Float64 |
| CANCELLED, DIVERTED | Identificar cancelaciones y desvíos | Int8 |

Confirmar rangos, decimales y faltantes antes de convertir. Conservar códigos y horarios como texto para mantener ceros iniciales y detectar formatos mixtos. Registrar conversiones fallidas sin perder valores originales.

### Procesamiento con `chunksize`

Si el archivo supera la memoria disponible, probar con 100 000 filas por bloque y ajustar según las mediciones. Recorrer todos los bloques, incluido el último aunque sea más pequeño.

- Acumular conteos, nulos y frecuencias. Conciliar el total procesado con las filas de origen y documentar errores de lectura sin omitirlos silenciosamente.
- Detectar coincidencias entre bloques mediante un índice global, con apoyo de SQLite si hace falta. Confirmar coincidencias comparando los valores originales.
- Calcular porcentajes desde numeradores y denominadores acumulados. Para medianas y percentiles usar la distribución global o los valores completos en disco. Evitar promediar tasas o cuantiles parciales.

## 6. Comprobaciones iniciales de calidad

### Estructura y cobertura

- Inventariar los archivos recibidos, dimensiones, tamaños, tipos, valores distintos y memoria utilizada.
- Contar filas originales por archivo antes de cualquier limpieza. Contrastar con las referencias de datos.md y explicar discrepancias.
- Comprobar los doce meses de 2015, fechas válidas y coherencia del día de la semana. Conciliar conteos mensuales incluyendo registros con fecha inválida o ausente por separado.

### Valores faltantes

Calcular cantidad y porcentaje por columna sobre las filas del archivo correspondiente. En vuelos, desglosar por estado de cancelación usando como base las filas de cada estado. Distinguir cancelaciones sin salida registrada de vuelos no cancelados sin demora válida. Explicar el impacto en cada indicador.

### Duplicados

Contar por separado filas idénticas en todas las columnas y coincidencias de la clave candidata formada por fecha, aerolínea, número de vuelo, origen, destino y salida programada. Distinguir claves incompletas, grupos repetidos y filas excedentes. Documentar discrepancias sin eliminar registros.

### Consistencia

| Variable | Verificación |
|---|---|
| YEAR, MONTH, DAY | Año 2015, mes de 1 a 12 y día válido |
| AIRLINE | Correspondencia con el catálogo y unicidad de sus códigos |
| ORIGIN_AIRPORT, DESTINATION_AIRPORT | Códigos alfabéticos, numéricos y desconocidos por mes, correspondencia con el catálogo |
| SCHEDULED_DEPARTURE, DEPARTURE_TIME | Formato HHMM, horas 00–23, minutos 00–59 y casos ambiguos como 2400 |
| DEPARTURE_DELAY | Valores finitos, adelantos, ceros, demoras positivas, extremos y ausencias |
| CANCELLED, DIVERTED | Valores 0, 1, faltantes y estados desconocidos |

Comprobar que los cruces exploratorios con catálogos no multipliquen ni pierdan vuelos. Investigar los extremos antes de proponer su tratamiento.

### Volumen por aeropuerto

Generar una tabla provisional con código y nombre disponible, vuelos programados, estados de cancelación válidos y desconocidos, cancelados, salidas evaluables, vuelos retrasados y ambas tasas. Mostrar porcentajes junto con cantidades. Identificar aparte los orígenes sin clasificar y advertir sobre posibles duplicados aún sin resolver.

- **Retrasos (%)** = 100 × vuelos no cancelados con demora de salida ≥ 15 minutos / vuelos no cancelados con demora válida. Incluir adelantos y vuelos desviados con salida medible.
- **Cancelaciones (%)** = 100 × vuelos cancelados / vuelos programados con estado de cancelación válido.
- Marcar «sin datos» con denominador cero. Informar los vuelos no cancelados sin demora válida por separado.
- Examinar cuartiles y percentiles del volumen evaluable por origen. Para una base positiva de n vuelos, un cambio de un vuelo puntual a retrasado modifica la tasa en 100/n puntos porcentuales.

Incluir todos los orígenes. Presentar la evidencia al usuario para decidir si procede establecer un volumen mínimo antes de realizar comparaciones definitivas.

## 7. Entregables y resultados esperados

Los seis CSV y el informe se guardarán en `outputs/exploracion/`. Las cifras se completarán únicamente después de procesar los datos.

| Entregable | Contenido esperado |
|---|---|
| resumen_archivos.csv | Inventario, dimensiones, tamaños y uso de memoria |
| perfil_columnas.csv | Tipos, valores únicos y características principales |
| valores_faltantes.csv | Cantidades, porcentajes y desglose según cancelación |
| duplicados.csv | Recuento y clasificación de duplicados y colisiones de clave |
| cobertura_mensual.csv | Registros por mes e incidencias temporales |
| volumen_aeropuertos.csv | Cantidades, denominadores y porcentajes provisionales por origen |
| informe_exploracion.md | Diagnóstico, limitaciones, riesgos y recomendaciones de limpieza |
| requirements.txt | Versiones instaladas para reproducir el entorno |
| README.md | Pregunta, fuente, configuración y orden de ejecución de ambos scripts |
| datos.md | Procedencia, fecha, esquema y calidad verificados |
| memory.md | Evidencias, decisiones, aporte de IA, verificaciones y próximo paso |

## 8. Criterios de aceptación

- [ ] Entorno virtual configurado y dependencias verificadas.
- [ ] Dataset descargado, validado y extraído correctamente.
- [ ] Originales conservados sin modificaciones.
- [ ] Recuentos iniciales documentados por archivo.
- [ ] Todas las columnas inspeccionadas y todos los registros procesados.
- [ ] Conteos globales y mensuales conciliados.
- [ ] Faltantes cuantificados y duplicados identificados entre todos los bloques.
- [ ] Formatos, rangos, catálogos y cobertura temporal comprobados.
- [ ] Volúmenes por aeropuerto evaluados junto con porcentajes y bases.
- [ ] Informe de exploración y propuesta de limpieza disponibles.
- [ ] Documentación y registro de IA actualizados.

## 9. Continuidad del proyecto

La definición y los cinco documentos iniciales fueron aprobados. Las mejoras metodológicas ya están incorporadas. La ejecución de este plan requiere aprobación del usuario.

Tras la exploración se revisarán las reglas de limpieza y la conveniencia de un mínimo por aeropuerto. En etapas posteriores se registrarán los conteos antes y después de limpiar y se calcularán mínimo, máximo, media, mediana, desviación estándar, cuartiles y percentil 90. Se propone la desviación poblacional (`ddof=0`).

Las cuatro visualizaciones previstas son barras por aerolínea, línea por hora local programada, barras por aeropuerto e histograma de minutos de salida de todos los vuelos no cancelados con demora válida. Este último incluirá adelantos, ceros y demoras con una marca en 15 minutos. La publicación en GitHub Pages quedará para la etapa final.
