# Memoria del proyecto

**Estado final: implementación técnica concluida.** El autor aprobó el dashboard, confirmó la publicación y autorizó el cierre técnico. Las entradas cronológicas conservan las decisiones de cada etapa. La síntesis final distingue los aportes de Codex, la revisión humana y las verificaciones.

## 19 de diciembre de 2026 · Propuesta documental

El usuario definió la pregunta, destinatario, decisión operativa, tres comparaciones, umbral inicial de 15 minutos inclusive y tratamiento separado de cancelaciones. Se mantiene Kaggle para 2015. Herramientas previstas en AGENTS.md.

El usuario revisó y aprobó los cinco Markdown iniciales. Se conservan la pregunta, Kaggle, el alcance y las definiciones acordadas, incluidas las franjas de una hora local y las bases visibles. La clave candidata aún requiere validación con datos.

| Etapa | Comprobación | Estado |
|---|---|---|
| Inicio | Lectura de SKILL.md, archivos-y-traspaso.md y ruta-del-proyecto.md, revisión de la raíz | Completada. No había documentos de arranque previos |
| Fuente | Contraste de ficha de Kaggle, CC0, catálogo BTS y respuesta parcial anónima del ZIP | Verificada documentalmente y con prueba de un byte según datos.md |
| Obtención | ZIP, CRC, verificación de originales e inventario | Completada el 19 de diciembre de 2026 |
| Calidad | Exploración, homologación, limpieza y relectura | Completadas. Véase el reporte de limpieza |
| Análisis y gráficos | Estadísticas, tablas, controles y cuatro PNG | Aprobados por el usuario |
| Publicación | GitHub y GitHub Pages | Publicados. Ocho comprobaciones manuales satisfactorias del autor |

## Registro de IA

Se pidió a Codex preparar cinco documentos y verificar la fuente. Conservó la pregunta y la fuente propuestas. Tras un 404 en la consulta inicial, contrastó el acceso mediante la API con una solicitud limitada. Los enlaces y la evidencia constan en datos.md. El tamaño tabular citado procede de terceros y requiere recuento propio. No se generaron resultados analíticos. Registrar en cada sesión qué sugerencias se aceptaron, corrigieron o descartaron y con qué evidencia.

### Revisión aprobada y mejoras solicitadas

El usuario pidió añadir mínimo, máximo y desviación estándar, incorporar un histograma de las demoras válidas de vuelos no cancelados y priorizar todos los registros usando usecols, dtype y chunksize cuando convenga. También pidió mantener porcentajes junto a cantidades y evaluar durante la exploración si corresponde un volumen mínimo por aeropuerto. No se fijó ningún corte. Codex actualizó especificacion.md, datos.md y esta memoria. La convención poblacional para la desviación estándar es una propuesta de Codex.

## 19 de diciembre de 2026 · Obtención y exploración completadas

El usuario aprobó plan_obtencion.md y autorizó exclusivamente obtención y exploración. Codex creó el entorno y los scripts sin modificar la política de PowerShell. La consulta CIM falló y se obtuvo la RAM mediante Windows. El error TLS de Requests se resolvió con curl.exe. Se validaron dependencias, ZIP y contenido extraído. La exploración completa usó 92 bloques. Se actualizó el nombre de la propiedad de día de semana tras un aviso de Pandas y se comprobó en una fecha de prueba.

Codex contrastó los resultados de Pandas mediante una lectura independiente con csv.DictReader. Coincidieron 5 819 079 registros, 89 884 cancelaciones, 5 729 195 salidas evaluables y 1 055 500 retrasos. No hubo duplicados por fila o clave. Los 486 165 registros de octubre usan códigos numéricos en ambos extremos. No se modificaron códigos ni se eliminaron filas. Véanse el [diagnóstico](outputs/exploracion/informe_exploracion.md), sus tablas de evidencia y el [README](README.md).

## 19 de diciembre de 2026 · Validación histórica de aeropuertos

El usuario aprobó la exploración y pidió validar octubre antes de limpiar. Codex consultó el diccionario, la política DOT y el ZIP oficial del BTS. El cruce por fecha, aerolínea, número y salida programada dejó cuatro filas con clave repetida. Se verificó que la distancia exacta resolvía ambos pares sin utilizar aeropuertos. La unión externa uno a uno recuperó 486 165 vuelos por fuente sin discrepancias de identificadores. Se verificaron 306 orígenes y 307 destinos, 307 pares únicos en la unión, sin ambigüedades ni faltantes. Véanse el [informe](outputs/exploracion/homologacion_aeropuertos.md) y el [script](analysis/03_validar_aeropuertos.py).

## 19 de diciembre de 2026 · Limpieza y transformación

El usuario aprobó la homologación y autorizó limpiar, transformar y verificar. Codex desarrolló analysis/04_limpieza.py e incorporó PyArrow al entorno. Corrigió las máscaras con nulos y el cálculo modular del reloj antes de completar la ejecución. La relectura completa del Parquet conservó 5 819 079 filas y 31 campos originales, con seis columnas nuevas. Las 324 combinaciones observadas de mes, aerolínea y cancelación concilian. Sin pérdida ni duplicados. Octubre quedó homologado en ambos extremos.

Se corrigió en el informe anterior el recuento de cancelaciones con demora de al menos 15 minutos, de 2 073 a 2 054, tras dos comprobaciones del CSV. No afecta al indicador de retrasos. El [reporte](outputs/limpieza/reporte_limpieza.md) documenta las incidencias, los controles y los límites de la validación horaria.

## 19 de diciembre de 2026 · Análisis estadístico

El usuario aprobó la limpieza. Codex ejecutó analysis/05_analisis.py con siete columnas del Parquet y los dos catálogos. Usó desviación poblacional y percentiles lineales. Verificó la relectura de seis CSV, conteos, sumas, rangos, cruces y los cinco escenarios. El lector PyArrow sustituyó una opción de lectura CSV obsoleta. Véase el [informe](outputs/analisis/reporte_analisis.md).

Se obtuvieron 1 055 500 retrasos de 5 729 195 evaluables y 89 884 cancelaciones de 5 819 079 programados. Hay 4 261 combinaciones observadas de aeropuerto y hora, cuatro sin vuelos evaluables. Los escenarios de 5 000 y 10 000 coinciden en los primeros diez puestos, con distinta cobertura.

## 19 de diciembre de 2026 · Visualización

El usuario aprobó el análisis y el mínimo de 5 000 evaluables solo para clasificar aeropuertos. Se incluyen 120 y el 94,13 % de las salidas evaluables. Los diez primeros coinciden con el escenario de 10 000. Se conserva la referencia nacional completa. La solicitud actual sustituyó el histograma por el mapa de calor.

Codex instaló Matplotlib en .venv, ejecutó analysis/06_visualizacion.py y contrastó los cuatro gráficos con los seis CSV. Se revisaron las imágenes y se ajustaron etiquetas y contraste. El mapa incluye 205 combinaciones con base y 35 sin vuelos registrados. DEN a las 02:00 tiene un solo vuelo. No se fijó otro umbral. Véase el [reporte](outputs/visualizaciones/reporte_visualizacion.md).

## 19 de diciembre de 2026 · Dashboard local

El usuario aprobó las cuatro figuras y su reporte y pidió añadir una advertencia sobre bases pequeñas al mapa. Codex actualizó el script 06 y ejecutó la regeneración sin modificar los CSV ni los umbrales. Creó el generador 07, la plantilla HTML, los estilos y los controles nativos. La página recibe los indicadores desde Python. No se necesitó JSON.

Se contrastaron los ocho valores y los cuatro PNG con sus fuentes y se comprobó el inventario de docs/. La prueba con Python HTTP/1.1 y Chrome terminó correctamente en cuatro anchos. Véase el [reporte web](outputs/web/reporte_web.md).

## Ajustes finales del dashboard

El usuario aprobó la estructura técnica y el contenido. Codex añadió en la plantilla la autoría de Jesús Enmanuel Delgado Vásquez, la consideración ética y el espacio de GitHub sin enlace. Se precisó en el generador la tendencia generalmente creciente de las 05:00 a las 20:00. Tras regenerar el HTML se verificaron los textos y la conservación de indicadores y recursos. La prueba local de Chrome en cuatro anchos pasó sin errores.

## 19 de diciembre de 2026 · Preparación para GitHub

El usuario aprobó visualmente el dashboard completo. La web se conserva intacta. Se prepararon las exclusiones y el README, sin inicializar Git en la raíz, crear un remoto, hacer commits ni publicar.

- Se propone incluir los siete scripts, plantilla, documentación académica y memoria de IA, requisitos, controles, resultados agregados, gráficos y sitio autónomo. Se excluyen datos de detalle y ZIP, entorno virtual, herramientas locales de agentes, configuraciones personales, cachés, secretos y temporales. El inventario de revisión queda local y excluido.
- El script 01 incorpora la descarga del ZIP mensual de BTS. Se probó --descargar en un directorio temporal vacío. Las dos descargas HTTPS mediante curl.exe con TLS de Windows coincidieron con las huellas registradas, pasaron CRC y se verificaron los tres CSV extraídos. La comprobación sin descarga también pasó sobre las copias existentes.
- Se contrastaron las importaciones y las 18 versiones de requirements.txt con el entorno y se ejecutó pip check sin conflictos. Se mantuvo el archivo de requisitos. La reproducción completa está documentada para Windows. No se repitieron los cálculos ni se regeneraron las figuras.
- Git evaluó las exclusiones mediante metadatos temporales aislados. Resultaron 50 archivos candidatos, incluidos los siete de docs/. Se comprobaron rutas relativas, anclas y recursos del sitio. La revisión de textos, nombres y metadatos PNG no detectó credenciales, rutas privadas ni datos personales innecesarios. La autoría solicitada es pública. Las huellas de data/, outputs/ y docs/ permanecieron iguales.
- En esta etapa se dejó la publicación sujeta a aprobación. El usuario decidió no añadir una licencia para el código y los textos propios en la publicación inicial.

## Publicación inicial y enlaces del proyecto

El usuario aprobó el inventario de 50 archivos. El primer commit [9615cd2](https://github.com/jedel29/flight-delay-analysis/commit/9615cd259f7bb5128bb1b26d8a3e45bd35cf93d6) se publicó en main tras completar la autenticación. Se confirmó la igualdad de los identificadores local y remoto, los 50 archivos y el directorio limpio.

El segundo commit [2207e0a](https://github.com/jedel29/flight-delay-analysis/commit/2207e0af3ddcc2a440d39a2c729954ddedc4fda0) incorporó el enlace del repositorio al pie del dashboard y documentó las dos URL en el README antes de activar GitHub Pages.

Codex ajustó el generador para omitir copias de imágenes idénticas. Solo ejecutó la etapa 07. La comparación con el primer commit confirmó que el enlace es el único cambio en el HTML. Las cuatro imágenes coinciden con sus originales. Se verificaron en Chrome por HTTP local las ocho tarjetas, el menú, los gráficos, su ampliación y la adaptación a 1 440, 820, 390 y 320 píxeles. No se repitieron los cálculos.

## Cierre técnico y validación pública

- [Repositorio público](https://github.com/jedel29/flight-delay-analysis)
- [Dashboard publicado](https://jedel29.github.io/flight-delay-analysis/)

**Revisión manual del autor.** El usuario confirmó que pudo entrar en incógnito, visualizar los indicadores, usar las cuatro pestañas, cargar los cuatro gráficos, ampliar las imágenes, acceder al repositorio, abrir las fuentes de datos y comprobar la autoría. Las ocho pruebas fueron satisfactorias. El [reporte web](outputs/web/reporte_web.md) registra cada una.

**Verificación automática del cierre.** Los dos enlaces definitivos devolvieron HTTP 200. Se compararon las huellas SHA-256 de los seis archivos locales de datos con el registro anterior. Git permitió contrastar los scripts, resultados, gráficos y sitio con el segundo commit. La actualización se limitó a README.md, memory.md y outputs/web/reporte_web.md. No se descargaron datos ni se repitieron los procesos de cálculo o generación.

## Aporte de inteligencia artificial y decisiones del autor

El autor definió el problema operativo, la pregunta, el destinatario, el periodo, la fuente propuesta y el criterio de 15 minutos. También solicitó separar las cancelaciones, revisar las bases, preservar los originales y evaluar cinco escenarios. Codex asistió en la planificación, programación, comprobación, interpretación y documentación. El autor revisó y aprobó los resultados por etapas y realizó la validación pública.

### Propuestas aceptadas

| Aporte de Codex | Decisión y evidencia |
|---|---|
| Definir bases explícitas y agrupar por hora local programada | El autor aprobó las definiciones. Se contrastaron estados, atrasos de 14 y 15 minutos y totales por grupo. Las cancelaciones se excluyen del indicador de retraso y se conservan para su propia tasa. |
| Usar bloques, Parquet y columnas derivadas | Se conservaron las 5 819 079 filas y las 31 columnas originales. La relectura y 324 conciliaciones por mes, compañía y estado respaldan la transformación. |
| Validar octubre con información histórica del BTS | El usuario autorizó la fuente complementaria y aprobó las 307 equivalencias. La unión uno a uno verificó ambos extremos de los 486 165 vuelos del mes. |
| Describir las dos poblaciones con desviación poblacional y cuantiles globales | Se contrastaron los totales, las sumas de minutos y los seis CSV. Los promedios de evaluables y de retrasados se mantienen separados. |
| Adoptar 5 000 evaluables solo en la clasificación de aeropuertos | Tras comparar cinco escenarios, el autor aprobó el mínimo recomendado. Conserva 120 orígenes y el 94,13 % de los evaluables, con los mismos diez primeros que el corte de 10 000. |
| Generar una web estática a partir de CSV y PNG | Se cotejaron ocho tarjetas y cuatro imágenes con sus fuentes. Las pruebas previas en Chrome local cubrieron cuatro anchos. El usuario aprobó diseño, interpretación y contenido. |

### Propuestas modificadas y correcciones

- El autor amplió el plan descriptivo inicial con mínimo, máximo y desviación estándar. También pidió reemplazar el histograma previsto por un mapa de calor con bases visibles y una cautela sobre volúmenes reducidos.
- El cruce inicial de vuelos de octubre dejaba cuatro filas con claves repetidas. Codex incorporó la distancia exacta tras comprobar que la hora de llegada aún dejaba una colisión. El cruce final verificó los códigos sin usarlos para emparejar los vuelos.
- El autor pidió precisar la tendencia horaria como generalmente creciente, incorporar una consideración ética explícita y mostrar la autoría. Se verificó la conservación de cifras al regenerar la página.
- Codex corrigió un recuento auxiliar erróneo de cancelaciones con demora de 15 minutos o más. Dos lecturas independientes confirmaron 2 054 en lugar de 2 073. La corrección no cambió la tasa de retrasos porque los cancelados nunca integraron su base.

### Alternativas descartadas o no adoptadas

- No se sustituyó Kaggle por los doce archivos mensuales del BTS. La descarga original resultó accesible y el BTS se utilizó solo para la validación histórica de octubre.
- Se descartaron las claves de emparejamiento que no identificaban un vuelo único. El autor exigió equivalencias documentadas y prohibió las asignaciones por similitud. Se mantuvo octubre completo.
- Los demás mínimos quedaron como escenarios de sensibilidad. No se trasladó el mínimo anual al mapa por hora ni se añadió otro corte. No se excluyeron los adelantos ni los casos extremos por su magnitud.
- El histograma quedó fuera de la entrega final. La opción de usar un JSON adicional para el dashboard resultó innecesaria al integrar los resultados mediante Python.

### Incidencias técnicas y límites de la evidencia

Se resolvieron la consulta de memoria bloqueada mediante la API de Windows, los problemas de certificados mediante curl con validación TLS y las incompatibilidades de tipos anulables mediante máscaras explícitas. El servidor local con HTTP/1.1 permitió completar las pruebas de imágenes. Se corrigió la propiedad del directorio Git local y el primer envío se completó tras la autenticación del usuario, sin duplicar el commit.

Persisten cautelas sobre las bases pequeñas, los registros horarios 2400, seis duraciones programadas ausentes y la discrepancia del vuelo cancelado NK 1012. Los datos describen 2015. Las diferencias no permiten atribuir causalidad o responsabilidad ni extrapolar el desempeño actual. Los controles técnicos no sustituyen la revisión crítica del autor.

**Entregables pendientes fuera del cierre técnico.** El informe académico y el guion del video quedan para una etapa posterior.
