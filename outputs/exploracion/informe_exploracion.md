# Informe de obtención y exploración de vuelos de 2015

19 de diciembre de 2026 · ISIL · Fundamentos de Ciencia de Datos

## Alcance y trazabilidad

Se exploraron los archivos originales de [Kaggle](https://www.kaggle.com/datasets/usdot/flight-delays), con procedencia BTS y licencia CC0 declarada. Los resultados describen registros antes de limpiar. Todos los códigos se conservaron tal como aparecen en el archivo. No se excluyeron vuelos por volumen, código, demora, estado o coincidencia de clave.

El ZIP de 200 067 268 bytes se recibió por HTTPS con respuesta 200 y tipo application/zip. Se comprobó el CRC de sus entradas y se comparó cada CSV extraído con su contenido en el ZIP mediante SHA-256. La huella del ZIP consta en [datos.md](../../datos.md) para identificar la copia local. No se dispuso de una huella independiente del proveedor.

### Recursos e incidencias de ejecución

| Momento | RAM libre en bytes | Disco libre en bytes |
|---|---:|---:|
| Inspección inicial | 2 718 457 856 | 105 969 397 760 |
| Antes de la descarga efectiva | 3 150 888 960 | 105 811 197 952 |
| Antes de procesar | 3 043 921 920 | 105 013 100 544 |

- Windows informó 12 766 191 616 bytes de RAM total. La consulta CIM fue denegada y se usó GlobalMemoryStatusEx junto con shutil.disk_usage. No se cambió la política de PowerShell.
- Se usó directamente Python 3.13.17 en .venv. La comprobación de pip terminó sin conflictos. Requests no pudo validar el emisor TLS. La descarga se completó con curl.exe y la validación de Windows activa.
- Pandas leyó los CSV UTF-8 separados por comas. Una prueba de 10 000 vuelos como texto estimó 1 494,47 bytes por fila. Se asignó al bloque base 1/32 de la RAM libre, reservando margen para copias, índices y otras aplicaciones. Resultaron 63 649 filas por bloque. El perfil completo requirió todas las columnas. La selección mediante usecols se reserva para verificar claves repetidas.
- Los tipos de [perfil_columnas.csv](perfil_columnas.csv) son inferencias de las primeras 10 000 filas como máximo. Los distintos y faltantes se calcularon sobre el total. Se conservaron cadenas y ceros iniciales, con campos vacíos como nulos. Los bytes de memoria de [resumen_archivos.csv](resumen_archivos.csv) son estimaciones acumuladas, no el pico de RAM.
- Pandas emitió un aviso sobre el nombre dayofweek. Se actualizó el acceso a day_of_week en el script para futuras ejecuciones.

## Inventario y cobertura

| CSV | Filas iniciales | Columnas | Bytes |
|---|---:|---:|---:|
| flights | 5 819 079 | 31 | 592 406 591 |
| airports | 322 | 7 | 23 867 |
| airlines | 14 | 2 | 359 |

Se procesaron 92 bloques, el último de 27 020 registros. Las filas por mes y por origen concilian con el total. Los doce meses están representados. No se encontraron fechas inválidas, años distintos de 2015 ni discrepancias del día de semana. Esto acredita cobertura mensual del archivo, sin garantizar que estén representadas todas las operaciones del país.

## Códigos de aeropuerto

| Mes | Filas | Origen numérico | Destino numérico |
|---|---:|---:|---:|
| Enero | 469 968 | 0 | 0 |
| Febrero | 429 191 | 0 | 0 |
| Marzo | 504 312 | 0 | 0 |
| Abril | 485 151 | 0 | 0 |
| Mayo | 496 993 | 0 | 0 |
| Junio | 503 897 | 0 | 0 |
| Julio | 520 718 | 0 | 0 |
| Agosto | 510 536 | 0 | 0 |
| Septiembre | 464 946 | 0 | 0 |
| Octubre | 486 165 | 486 165 | 486 165 |
| Noviembre | 467 972 | 0 | 0 |
| Diciembre | 479 230 | 0 | 0 |

**Octubre concentra todas las incidencias de correspondencia**, el 8,35 % del archivo. En esas filas ambos extremos son numéricos. Hay 306 identificadores distintos de origen y 307 de destino. Los de origen tienen cinco dígitos, por ejemplo 10135, 10136 y 10140. Ninguno cruza directamente con IATA_CODE. En los once meses restantes todos los códigos tienen tres letras y aparecen en airports.csv. Los dos catálogos tienen claves únicas y completas. Todas las aerolíneas coinciden.

El cambio simultáneo en ambos extremos y durante un mes completo sugiere otra codificación. Los CSV no acreditan qué aeropuerto corresponde a cada número ni el motivo del cambio. No se consultó ni aplicó una equivalencia externa. Véase [cobertura_mensual.csv](cobertura_mensual.csv).

## Denominadores y verificación independiente

Una segunda lectura completa con csv.DictReader de Python agrupó por estado, presencia de demora, umbral y formato de ambos aeropuertos. Se contrastaron estos conteos con las tablas de Pandas.

| Control sobre registros originales | Cantidad | Base y porcentaje |
|---|---:|---|
| Programados | 5 819 079 | Todos los registros |
| Cancelados | 89 884 | 5 819 079 con estado válido · 1,54 % |
| Salidas evaluables | 5 729 195 | No cancelados con demora válida |
| Retrasos de 15 minutos o más | 1 055 500 | 5 729 195 salidas evaluables · 18,42 % |

Hay 86 153 cancelaciones sin demora y 3 731 con demora informada. Entre estas últimas, 2 054 alcanzan los 15 minutos. Cifra corregida durante la [limpieza](../limpieza/reporte_limpieza.md) mediante dos recuentos del original. El filtro de cancelación debe preceder al umbral para impedir que estos casos entren en el numerador. No hay salidas no canceladas sin demora. Los adelantos, los ceros y los desvíos con salida válida permanecen en la base.

Los resultados son controles de consistencia sobre los datos recibidos. Las tasas por código de [volumen_aeropuertos.csv](volumen_aeropuertos.csv) conservan sus numeradores y bases. No equivalen aún a tasas anuales por aeropuerto físico.

## Calidad y formatos

- [Duplicados](duplicados.csv). Cero grupos y cero excedentes tanto por fila completa como por fecha, aerolínea, número de vuelo, origen, destino y salida programada. Cero claves incompletas. Se compararon huellas globales de Pandas entre bloques, con relectura de valores prevista si aparecían coincidencias. Repetir el control tras cualquier homologación.
- [Controles](controles.csv). CANCELLED y DIVERTED solo contienen 0 y 1. Se incluyeron 15 187 desvíos evaluables. Hubo 3 276 871 adelantos, 329 246 salidas con demora cero y 2 123 078 con demora positiva. Los valores registrados van de −82 a 1 988 minutos. Revisar extremos antes de interpretarlos.
- La hora programada está completa y cumple HHMM. La hora efectiva contiene 513 valores 2400 fuera del patrón 0000–2359. Mantenerlos señalados hasta verificar la convención de medianoche. No afectan la agrupación por hora programada.
- [Faltantes por columna y estado](valores_faltantes.csv). Faltan 86 153 horas efectivas y 86 153 demoras. Hay 14 721 matrículas faltantes y seis duraciones programadas ausentes. Faltan 105 071 demoras de llegada. Cada una de las cinco causas de demora tiene 4 755 640 vacíos. En el catálogo faltan tres latitudes y tres longitudes. Estas variables no son requisitos de elegibilidad para medir retrasos de salida. No imputar ceros ni descartar filas por vacíos de variables ajenas al indicador.

## Volumen y sensibilidad

Distribución de salidas evaluables por identificador original. Los percentiles interpolados pueden ser fraccionarios.

| Grupo | Códigos | Mínimo | P10 | P25 | Mediana | P75 | P90 | Máximo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Letras · once meses | 322 | 30 | 557,1 | 868,25 | 2 581,5 | 8 877,25 | 42 872,5 | 344 279 |
| Números · octubre | 306 | 4 | 57 | 87 | 239,5 | 904,75 | 4 378 | 32 557 |

De 628 códigos, 95 tienen menos de 100 salidas evaluables. Es una referencia de sensibilidad, sin aplicar un corte. Con cuatro salidas, reclasificar una altera la tasa en 25 puntos porcentuales. Con 100 la altera en un punto. Comparar periodos desiguales puede confundir cobertura con bajo volumen. No interpretar 628 como número de aeropuertos físicos.

## Propuesta de limpieza pendiente de aprobación

1. Mantener intacta la copia original y registrar en cada paso filas de entrada, salida, incidencias y exclusiones por motivo. Conservar identificadores originales como texto.
2. Solicitar aprobación para consultar un catálogo histórico oficial del BTS válido para octubre de 2015. Verificar que los números correspondan al campo oficial antes de crear columnas derivadas para origen y destino. Exigir una sola equivalencia por código y fecha, uniones izquierdas, conteos antes y después y relación de casos sin resolver. Evitar inferir equivalencias por frecuencia o nombre. Si persisten ambigüedades, mantenerlas identificadas y consultar cómo presentar la comparación anual.
3. Validar fechas y derivar la hora local programada conservando ceros iniciales. Comprobar el significado de 2400 en hora efectiva antes de convertirlo. Revisar demoras extremas sin truncarlas automáticamente.
4. Separar estados antes de calcular indicadores. Conservar cancelaciones, adelantos y desvíos según los denominadores acordados. Comprobar de nuevo el límite de 14 frente a 15 minutos y las sumas por dimensión.
5. Recalcular la distribución de volúmenes tras resolver códigos. Mostrar siempre cantidades junto con tasas. Decidir entonces si conviene destacar bases pequeñas o exigir un mínimo para ordenar aeropuertos, conservando la tabla completa.

No hay recuento posterior a limpieza porque esa etapa sigue pendiente. La fuente histórica y las diferencias de rutas y cobertura limitan la comparación operativa. Evitar atribuir responsabilidades individuales o proyectar tasas de 2015 a la actualidad. Comunicar agregados sin matrículas.
