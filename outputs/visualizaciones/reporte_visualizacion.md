# Puntualidad de las salidas en Estados Unidos · 2015

Los cuatro gráficos se generaron con [Python, Pandas y Matplotlib](../../analysis/06_visualizacion.py) desde los [CSV del análisis](../analisis/). La fuente original es el Bureau of Transportation Statistics vía Kaggle. Las cifras corresponden a vuelos domésticos de las compañías informantes en 2015.

La línea naranja de los tres primeros gráficos representa la tasa nacional del conjunto completo, 1 055 500 retrasos entre 5 729 195 salidas evaluables (18,42 %). Se requiere una demora de al menos 15 minutos. Las cancelaciones quedan fuera de esta base. Una tasa indica frecuencia relativa, el número de retrasados mide vuelos afectados y los minutos miden duración. Las duraciones mencionadas proceden de las columnas de medias de los CSV.

## 1. Aerolíneas

![Tasas de retraso y bases de las 14 aerolíneas](01_retrasos_aerolineas.png)

Spirit registró la mayor tasa (27,35 %, 31 554 de 115 375) y Hawaiian la menor (7,33 %, 5 581 de 76 101). United alcanzó el 23,63 % y acumuló 120 336 retrasos. Entre las tres primeras compañías por tasa, Frontier tuvo la mayor demora media entre vuelos retrasados, 70,33 minutos, frente a 64,82 en Spirit y 62,76 en United.

## 2. Hora local programada de salida

![Tasa por hora, con mínimo a las 05 y máximo a las 20](02_retrasos_horarios.png)

La tasa aumentó hora a hora desde las 05:00 (5,85 %, 6 784 de 115 984) hasta las 20:00 (27,82 %, 70 708 de 254 179). Las 17:00 concentraron la mayor cantidad de salidas retrasadas, 94 390 de 383 576. Las demoras entre los afectados promediaron 82,78 minutos a las 05:00 y 58,84 a las 20:00. El 24,24 % de las 04:00 debe leerse junto a su base de solo 528 vuelos.

## 3. Clasificación de aeropuertos de origen

![Diez aeropuertos con mayor tasa entre los que alcanzan el mínimo aprobado](03_retrasos_aeropuertos.png)

Se aplicó el mínimo aprobado de 5 000 evaluables únicamente a esta clasificación. Cumplen 120 aeropuertos con 5 392 988 salidas evaluables (94,13 %). Los diez primeros coinciden en orden con el escenario de 10 000. La referencia nacional conserva todos los vuelos evaluables.

Baltimore (BWI) encabeza la clasificación con 24,04 % (22 244 de 92 548), seguido por Chicago Midway (MDW) con 23,83 %. Chicago O’Hare (ORD) ocupa la tercera posición con 23,34 %, pero sus 71 176 retrasos sobre 304 938 evaluables superan ampliamente el número de afectados de BWI.

## 4. Aeropuerto y hora

![Tasa y base de cada hora en los diez aeropuertos de mayor volumen](04_retrasos_aeropuerto_horario.png)

Los diez orígenes se seleccionaron por volumen anual de evaluables sin aplicar el filtro del gráfico 3. La escala representa tasas de 0 a 100 %. Cada celda muestra debajo el número de evaluables. De los 240 cruces, 205 tienen base positiva y 35 no aparecen en el CSV de combinaciones observadas. Se identifican en gris con una raya. Los ceros con base positiva sí tienen porcentaje.

A las 19:00 Atlanta registró 6 836 retrasos de 32 102 salidas (21,29 %). A las 20:00 Chicago O’Hare tuvo una tasa mayor (29,99 %) con menos afectados (6 269 de 20 906). Las demoras medias entre los retrasados fueron 60,71 y 62,17 minutos, respectivamente.

### Cinco bases positivas más pequeñas del mapa

| Origen | Hora | Retrasados | Evaluables | Tasa |
|---|---|---:|---:|---:|
| DEN | 02:00 | 1 | 1 | 100 % |
| DFW | 02:00 | 0 | 2 | 0 % |
| DFW | 01:00 | 0 | 3 | 0 % |
| SFO | 01:00 | 14 | 45 | 31,11 % |
| ORD | 00:00 | 25 | 76 | 32,89 % |

Un solo vuelo explica el 100 % en Denver. Los dos ceros de Dallas también se basan en muy pocas salidas. La tabla ilustra la sensibilidad de las tasas sin imponer un mínimo horario ni ocultar observaciones.

## Verificación y alcance

- Se comprobaron totales de programados, evaluables, retrasados y cancelados en las cuatro agrupaciones, y tasas frente a numeradores y denominadores. Las barras, puntos, referencias nacionales y matriz de color se compararon con los CSV antes de guardar.
- Se contrastaron orden, cobertura y tasas del gráfico 3 con sensibilidad_aeropuertos.csv. Se verificaron los volúmenes de evaluables y retrasados del mapa por origen contra los totales anuales.
- Los tres primeros PNG miden 4 500 × 2 700 píxeles y el mapa 5 700 × 3 000. Se verificaron formato, integridad, dimensiones y resolución de 300 DPI. La revisión visual incluyó títulos, ejes, etiquetas, referencias, fuente y márgenes. Se ajustó la posición de porcentajes próximos a la referencia y el contraste del mapa. Para conservar la legibilidad del mapa se recomienda ancho completo en orientación horizontal y opción de ampliación en pantallas pequeñas.
- Las diferencias describen 2015. No identifican causas ni acreditan el desempeño actual. Las rutas, la composición del tráfico y las bases desiguales limitan las comparaciones. No se generaron PDF, página web ni publicación.
