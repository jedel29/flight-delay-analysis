# Retrasos de salida de vuelos comerciales en Estados Unidos · 2015

Fundamentos de Ciencia de Datos · ISIL · Análisis descriptivo para la gerencia de operaciones

**Las 20:00 registraron la mayor proporción de retrasos y las 17:00 el mayor número de salidas retrasadas.** Para evaluar la carga operativa conviene leer ambos indicadores juntos. También cambia el orden de los aeropuertos según el volumen exigido para compararlos.

## 1. Poblaciones y medidas

Los 5 819 079 vuelos programados incluyen 89 884 cancelados (1,54 % de los programados con estado válido). Entre los 5 729 195 vuelos evaluables hubo 1 055 500 retrasados (18,42 %). Las cancelaciones se cuentan por separado aunque tengan demora informada. No hubo estados desconocidos ni salidas no canceladas sin demora válida.

- La tasa de retrasos es 100 por el número de DELAYED_15 verdaderos dividido por el número de DELAY_ELIGIBLE verdaderos en el grupo. Incluye en la base adelantos, salidas puntuales y desvíos con salida medible. El umbral de 15 minutos es inclusivo.
- La tasa de cancelaciones es 100 por el número de cancelados dividido por los programados del grupo. Se verificó la validez de todos los estados.
- La demora es la diferencia registrada en minutos respecto de la salida programada. Una demora negativa significa adelanto. La segunda población es un subconjunto de la primera.

| Población | Vuelos | Media | Mín. | Q1 | Mediana (Q2) | Q3 | P90 | Máx. | Desv. estándar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Evaluables | 5 729 195 | 9,34 | −82 | −5 | −2 | 7 | 35 | 1 988 | 36,99 |
| Retrasados | 1 055 500 | 59,62 | 15 | 23 | 38 | 71 | 126 | 1 988 | 64,77 |

Todas las medidas están en minutos. Se usó desviación poblacional (ddof=0) y percentiles con interpolación lineal. La mediana general indica una salida dos minutos antes de lo previsto. La media positiva refleja el peso de demoras largas. Entre los vuelos retrasados, la mediana fue 38 minutos y el percentil 90 alcanzó 126 minutos.

En [estadísticas generales](estadisticas_generales.csv) los totales y tasas globales se repiten como contexto en ambas filas. Usar la columna n para la base de cada población. No sumar los totales de ambas filas.

## 2. Aerolíneas

| Aerolínea | Retrasados | Evaluables | Tasa | Media entre retrasados (min) |
|---|---:|---:|---:|---:|
| NK · Spirit Air Lines | 31 554 | 115 375 | 27,35 % | 64,82 |
| UA · United Air Lines | 120 336 | 509 150 | 23,63 % | 62,76 |
| F9 · Frontier Airlines | 20 754 | 90 248 | 23,00 % | 70,33 |
| HA · Hawaiian Airlines | 5 581 | 76 101 | 7,33 % | 46,53 |

Se muestran las tres tasas mayores y la menor de las [14 aerolíneas](analisis_aerolineas.csv). United registró más vuelos retrasados que Spirit pese a su menor tasa. Dentro de las tres primeras, Frontier tuvo la mayor demora media entre los vuelos que superaron o alcanzaron el umbral.

## 3. Hora local programada

Cada franja comienza a la hora indicada e incluye hasta el minuto 59 del mismo reloj local de origen. Se utilizó SCHEDULED_DEPARTURE_HOUR. La [tabla de 24 horas](analisis_horarios.csv) está ordenada cronológicamente.

| Hora | Retrasados | Evaluables | Tasa | Media entre retrasados (min) |
|---|---:|---:|---:|---:|
| 04:00 | 128 | 528 | 24,24 % | 54,98 |
| 05:00 | 6 784 | 115 984 | 5,85 % | 82,78 |
| 06:00 | 26 529 | 399 618 | 6,64 % | 78,26 |
| 17:00 | 94 390 | 383 576 | 24,61 % | 60,54 |
| 18:00 | 87 975 | 327 884 | 26,83 % | 60,24 |
| 19:00 | 88 266 | 325 209 | 27,14 % | 59,23 |
| 20:00 | 70 708 | 254 179 | 27,82 % | 58,84 |

La tasa subió en cada franja desde el mínimo de las 05:00 hasta el máximo de las 20:00. A las 05:00 los retrasos fueron menos frecuentes, pero duraron en promedio 82,78 minutos entre los afectados. Las 04:00 y las 17:00 registraron tasas próximas con volúmenes muy distintos. La comparación debe preservar esas bases.

## 4. Aeropuertos y sensibilidad al volumen

Se agruparon los [322 orígenes](analisis_aeropuertos.csv) mediante ORIGIN_AIRPORT_CLEAN. Los mínimos son inclusivos y solo delimitan cada comparación. La cobertura divide las salidas evaluables de todos los aeropuertos incluidos entre 5 729 195. El orden usa tasas sin redondear y resuelve empates por mayor base y después código ascendente.

| Mínimo | Aeropuertos | Evaluables incluidos | Cobertura | Primero | Retrasados / evaluables | Tasa |
|---|---:|---:|---:|---|---:|---:|
| Sin restricción | 322 | 5 729 195 | 100 % | ADK · Adak | 44 / 98 | 44,90 % |
| 100 | 314 | 5 728 596 | 99,99 % | UST · St. Augustine | 50 / 158 | 31,65 % |
| 1 000 | 231 | 5 675 398 | 99,06 % | ASE · Aspen | 921 / 3 344 | 27,54 % |
| 5 000 | 120 | 5 392 988 | 94,13 % | BWI · Baltimore | 22 244 / 92 548 | 24,04 % |
| 10 000 | 79 | 5 106 291 | 89,13 % | BWI · Baltimore | 22 244 / 92 548 | 24,04 % |

### Diez tasas más altas en orden descendente

| Mínimo | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Sin restricción | ADK | GST | ILG | STC | UST | MVY | CEC | OTH | PBG | ASE |
| 100 | UST | MVY | CEC | OTH | PBG | ASE | MMH | GUM | ACK | BWI |
| 1 000 | ASE | BWI | MDW | ORD | DAL | HOU | EWR | BQN | MIA | ACV |
| 5 000 | BWI | MDW | ORD | DAL | HOU | EWR | MIA | DEN | LGA | PBI |
| 10 000 | BWI | MDW | ORD | DAL | HOU | EWR | MIA | DEN | LGA | PBI |

La [tabla de sensibilidad](sensibilidad_aeropuertos.csv) contiene nombres, bases y tasas para los 50 puestos. Los totales de cobertura se repiten en cada puesto del mismo escenario. El valor 0 identifica el escenario sin restricción.

En Adak, un solo retraso adicional a base fija cambia la tasa en aproximadamente 1,02 puntos porcentuales. Los mínimos de 5 000 y 10 000 producen idénticos diez primeros puestos, pero el segundo deja fuera 41 aeropuertos adicionales. Chicago O’Hare (ORD) acumuló el mayor número de retrasos, 71 176 de 304 938 evaluables (23,34 %). No se eligió un mínimo definitivo.

## 5. Cruce de aeropuerto y hora

La [tabla combinada](analisis_aeropuerto_horario.csv) incluye las 4 261 combinaciones con vuelos programados. El mayor número de retrasos corresponde a Atlanta (ATL) a las 19:00, con 6 836 de 32 102 salidas evaluables (21,29 %), frente a 6 269 de 20 906 (29,99 %) en Chicago O’Hare a las 20:00. La media entre retrasados fue de 60,71 y 62,17 minutos respectivamente. Estas diferencias permiten distinguir frecuencia relativa y carga de vuelos afectados antes de estudiar posibles medidas operativas.

Los cruces CAE a las 22:00, MSN a las 00:00, SPI a las 16:00 y TOL a las 09:00 tuvieron cada uno un único vuelo programado y cancelado. Se dejó vacía su tasa de retrasos. En los 301 cruces sin retrasados, incluidos esos cuatro, la demora media de los retrasados también queda vacía. Una tasa de 0 % requiere una base positiva.

## 6. Reproducción, controles y límites

[El script](../../analysis/05_analisis.py) leyó exclusivamente siete columnas de data/clean/flights.parquet por lotes de hasta 100 000 filas. Los catálogos airlines.csv y airports.csv solo aportaron nombres y ubicación. Se acumularon sumas y conteos enteros antes de dividir y se conservaron los minutos evaluables para calcular cuantiles globales. Solo el informe redondea para presentación.

- Los indicadores de elegibilidad y retraso coincidieron con el estado de cancelación, la presencia de demora válida y el umbral de 15 minutos. Se verificaron horas 0–23 y correspondencia completa con los catálogos.
- Las cuatro agrupaciones conciliaron los conteos y las sumas de minutos con el total. Se verificaron nuevamente los márgenes de la tabla combinada frente a los CSV de origen y hora.
- Se comprobaron los rangos de tasas y coberturas, la ausencia de divisiones por cero y la igualdad de los seis CSV releídos con las tablas calculadas. Se contrastaron tamaños, volúmenes y los diez códigos de cada escenario con la tabla completa de aeropuertos.
- La fuente cubre operaciones domésticas de las compañías informantes en 2015. La mezcla de rutas, los horarios, el clima, la estacionalidad y la composición de las flotas pueden variar entre grupos. No se estimaron efectos causales ni se ajustó por estos factores.
- Los extremos conservados afectan las medias. La hora efectiva 2400 y la discrepancia de reloj de un vuelo cancelado documentadas en la [limpieza](../limpieza/reporte_limpieza.md) no determinan la franja programada. Las cancelaciones quedan fuera de la tasa de retrasos, de modo que ambas tasas deben leerse juntas.
- Los resultados históricos y las bases pequeñas limitan el uso de estas comparaciones para decisiones actuales. No atribuir responsabilidades personales ni extrapolar a operaciones recientes sin datos adicionales.
