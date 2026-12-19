# Análisis de los retrasos de vuelos comerciales en Estados Unidos

Evaluación final de Fundamentos de Ciencia de Datos · ISIL · Propuesta inicial

**¿Qué patrones presentan los retrasos de los vuelos comerciales según la aerolínea, el aeropuerto de origen y el horario programado de salida?**

El gerente de operaciones de una aerolínea podrá identificar franjas y aeropuertos donde conviene revisar la planificación de vuelos y la asignación de personal y equipos. Se compararán tasas junto con volúmenes para distinguir problemas frecuentes de porcentajes altos basados en pocas salidas.

## Alcance y medidas

Vuelos domésticos de Estados Unidos registrados por las aerolíneas informantes en 2015. La unidad propuesta es un vuelo programado. Se estudiará la salida en hora local del origen. Quedan para después la predicción, las causas, las llegadas y la optimización de recursos.

En cada comparación se usarán vuelos únicos con valor válido en la dimensión correspondiente. Informar cuántos quedan sin clasificar por dimensión. Aplicar las siguientes definiciones tanto al total como a cada grupo.

- **Retraso de salida (%)** = 100 × vuelos no cancelados con demora de al menos 15 minutos / vuelos no cancelados con demora de salida válida. Incluir adelantos y vuelos desviados con salida medible. Contar por separado los no cancelados sin demora válida.
- **Cancelación (%)** = 100 × vuelos cancelados / vuelos programados con estado de cancelación válido, incluso si falta la demora. Informar aparte los estados desconocidos. Una cancelación nunca cuenta como salida puntual.
- Mostrar ambos conteos de cada cociente. Si el denominador es cero, marcar «sin datos». Calcular totales desde los conteos. Conservar la precisión para ordenar y redondear solo al presentar.
- Describir la demora en minutos de todos los vuelos no cancelados con demora válida mediante mínimo, máximo, media, desviación estándar, mediana, cuartiles y percentil 90. Se propone la desviación estándar poblacional (ddof=0) para describir el conjunto observado.

## Preguntas y productos

| Pregunta | Cálculo en Pandas | Gráfico en Matplotlib |
|---|---|---|
| ¿Qué aerolíneas presentan mayor porcentaje de retrasos de salida? | Agrupar por aerolínea y ordenar por tasa descendente | Barras horizontales con porcentaje en X y aerolínea en Y |
| ¿En qué horarios programados es mayor la proporción de retrasos? | Agrupar por hora local programada, desde 00 hasta 23, incluyendo todos los minutos de cada hora | Línea con hora en X y porcentaje en Y, dejando huecos sin datos |
| ¿Qué aeropuertos de origen presentan mayores problemas de puntualidad? | Ordenar por tasa entre orígenes con al menos 5 000 evaluables | Barras de los diez primeros con código, nombre, porcentaje y volumen |

**Cuarta visualización.** El mapa de calor sustituye al histograma en la entrega aprobada para esta etapa. Seleccionar los diez aeropuertos de mayor volumen anual de evaluables y las 24 horas locales. Mostrar tasa y base por celda y distinguir los cruces sin base. No establecer un mínimo horario.

Conservar las tablas completas y las bases de ambos indicadores. El mínimo de 5 000 vuelos evaluables se aplica exclusivamente a la clasificación de aeropuertos. Cubre 120 orígenes y el 94,13 % del volumen, con los mismos diez primeros puestos que el mínimo de 10 000. No modifica el dataset ni la referencia nacional de los tres primeros gráficos.

## Flujo y criterios de aceptación

Obtención, limpieza y análisis aprobados. Visualizaciones generadas y pendientes de revisión. Publicación pendiente.

| Etapa | Entrada y proceso | Evidencia para aceptar |
|---|---|---|
| Obtener | Descargar y explorar los CSV según datos.md | Procedencia, fecha, versión disponible, archivos, filas iniciales, columnas, tipos y cobertura mensual registrados |
| Limpiar | Validar vuelos y unir catálogos | Recuento inicial y final conciliado con exclusiones, nulos y duplicados documentados, clave validada sin duplicados pendientes en la tabla aceptada y rangos comprobados |
| Analizar | Calcular descriptivos y tablas desde datos limpios | Recalcular casos de 14 y 15 minutos, cancelación y faltante. Verificar tasas entre 0 y 100 y conciliar grupos con totales y casos sin clasificar |
| Visualizar | Generar tres gráficos comparativos y el mapa de calor desde los CSV | Cuatro PNG a 300 DPI con título, periodo, ejes, unidades, base y fuente BTS vía Kaggle |
| Publicar | Preparar página estática en docs/ con resultados de outputs/ | Reproducir desde README, abrir URL pública de GitHub Pages sin sesión y verificar imágenes, enlaces y cifras |

La página incluirá un hallazgo verificable por pregunta, limitaciones, consideraciones éticas y aporte de IA con sus controles. La cobertura histórica, la mezcla de rutas, el clima y la estacionalidad limitan las comparaciones. Evitar atribuir culpas o recomendar cambios actuales sin validar con datos recientes. Publicar agregados y omitir identificadores innecesarios.
