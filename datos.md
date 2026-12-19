# Procedencia y plan de calidad

## Acceso y permisos

- Fuente propuesta y conservada en esta versión, [2015 Flight Delays and Cancellations en Kaggle](https://www.kaggle.com/datasets/usdot/flight-delays). La ficha atribuye la recopilación al Bureau of Transportation Statistics (BTS) del Departamento de Transporte de Estados Unidos. El [catálogo oficial de BTS](https://transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D&gnoyr_VQ=FGJ) describe vuelos domésticos sin escalas de transportistas informantes.
- Kaggle declara **CC0, dominio público**. [Creative Commons](https://creativecommons.org/publicdomain/zero/1.0/deed.es) permite copiar, modificar y distribuir sin pedir permiso, dentro de los límites de la renuncia. Citar BTS, Kaggle, año y transformaciones por trazabilidad académica.
- El 19 de diciembre de 2026 se confirmó el acceso anónimo a la [API de Kaggle](https://api.kaggle.com/v1/datasets/download/usdot/flight-delays). Tras una prueba parcial de un byte, se descargó el ZIP completo en data/raw/ con HTTP 200 y 200 067 268 bytes. Se usó curl.exe con TLS de Windows tras un error de certificado en Requests.
- Copia del 19 de diciembre de 2026, sin número de versión confirmado. SHA-256 del ZIP `112a41f4e1a5300f570fb0eec5ba5fd11965bcdf67be9431179bb011f3493c14`. CRC correcto y contenido de cada CSV verificado contra el ZIP. No se cambió la fuente.

## Contenido recibido

El recuento local de flights.csv confirma 5 819 079 filas y 31 variables, en línea con el [análisis independiente](https://rstudio-pubs-static.s3.amazonaws.com/1294075_b75b7bf29a0f4c3d9d5124c897a5e431.html). Consultar el [inventario](outputs/exploracion/resumen_archivos.csv) y el [perfil de todas las columnas](outputs/exploracion/perfil_columnas.csv).

| Campo previsto | Tipo de trabajo | Significado y unidad |
|---|---|---|
| YEAR, MONTH, DAY | Enteros | Año, mes y día de la fecha del vuelo |
| AIRLINE | Texto | Código de aerolínea |
| FLIGHT_NUMBER | Texto | Número de vuelo como identificador |
| ORIGIN_AIRPORT, DESTINATION_AIRPORT | Texto | Identificadores de origen y destino |
| SCHEDULED_DEPARTURE | Texto de cuatro dígitos | Salida prevista, hora local HHMM |
| DEPARTURE_DELAY | Numérico con signo | Demora de salida en minutos, negativa si se adelantó |
| CANCELLED | Entero anulable | 1 cancelado, 0 no cancelado |
| DIVERTED | Entero anulable | 1 desviado, 0 sin desvío |
| airlines.csv — IATA_CODE, AIRLINE | Texto | Código y nombre de la aerolínea |
| airports.csv — IATA_CODE, AIRPORT | Texto | Código y nombre del aeropuerto |

## Diagnóstico del 19 de diciembre de 2026

Se recibieron 14 aerolíneas y 322 aeropuertos de catálogo. De 5 819 079 registros, 89 884 son cancelaciones y 5 729 195 son salidas evaluables. No hubo duplicados por fila o clave. Las 486 165 filas de octubre usan códigos numéricos en origen y destino sin correspondencia directa en el catálogo. Se mantienen los valores originales. Hay 513 horas efectivas 2400 y 3 731 cancelaciones con demora. Los tipos de trabajo del diccionario se proponen para la limpieza. Para el perfil se leyeron los valores como texto.

## Referencia oficial para octubre de 2015

[BTS TranStats, Reporting Carrier On-Time Performance, octubre de 2015](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2015_10.zip). Descarga HTTPS pública el 19 de diciembre de 2026 mediante curl.exe a `data/raw/bts_2015_10.zip`. La [Orden DOT 1351.34, apartados 34.4.26 y 34.4.27](https://www.transportation.gov/sites/dot.gov/files/2023-04/Policy%20-%20Data%20Management%20-%201351.34.pdf#page=8) respalda la reutilización de datos producidos por DOT en EE. UU. No se atribuye al ZIP una licencia CC0. Véanse [permisos, huella, variables y validación](outputs/exploracion/homologacion_aeropuertos.md).

OriginAirportID y DestAirportID coinciden con los identificadores de Kaggle en los 486 165 vuelos de octubre. Origin y Dest documentan los 307 códigos únicos del mes. Todos figuran en airports.csv. La [tabla auxiliar](outputs/exploracion/equivalencias_bts_2015_10.csv) está validada para las observaciones de octubre y aún no se ha aplicado a los originales.

## Controles y reglas propuestas

Los controles de exploración se detallan en el [informe inicial](outputs/exploracion/informe_exploracion.md). Las reglas se ejecutaron el 19 de diciembre de 2026 según el [reporte de limpieza](outputs/limpieza/reporte_limpieza.md).

### Datos procesados

`data/clean/flights.parquet` conserva las 31 columnas originales y los 5 819 079 registros. Las seis columnas nuevas son ORIGIN_AIRPORT_CLEAN y DESTINATION_AIRPORT_CLEAN (texto homologado solo en octubre), FLIGHT_DATE (fecha), SCHEDULED_DEPARTURE_HOUR (hora local de 0 a 23), DELAY_ELIGIBLE (booleano) y DELAYED_15 (booleano nulo para las cancelaciones). Para retrasos usar 5 729 195 salidas evaluables como base global. Para cancelaciones usar todos los programados con estado válido. Los 486 165 vuelos de octubre tienen ambos extremos verificados.

No hubo exclusiones físicas ni duplicados. Las 513 horas de salida efectiva 2400 y la discrepancia de reloj en un vuelo cancelado se conservan. No se aplicó un volumen mínimo. Véanse [controles por operación](outputs/limpieza/control_operaciones.csv) y [nulos por estado](outputs/limpieza/faltantes_por_estado.csv).

### Reglas aplicadas

1. Registrar filas por archivo y mes, tipos inferidos, nulos por campo y estado de cancelación, formatos y valores distintos. Validar calendario de 2015 y presencia de los doce meses. Priorizar la lectura de todos los registros. Inspeccionar el esquema completo antes de limitar columnas con `usecols` en pasadas específicas. Elegir `dtype` según rangos y nulos observados, preservando códigos y horas como texto. Medir memoria en un bloque inicial y ajustar `chunksize` si hace falta. Conciliar conteos globales y verificar duplicados incluso entre bloques.
2. Conservar identificadores como texto. Revisar espacios, mayúsculas y coexistencia de códigos alfabéticos y numéricos por mes. Resolver equivalencias solo con correspondencia documentada y autorizada. Verificar unicidad de los catálogos y usar uniones izquierdas que conserven el número de vuelos. Registrar códigos sin correspondencia.
3. Completar ceros iniciales de HHMM y validar horas 00–23 y minutos 00–59. Investigar 2400 y otros valores ambiguos antes de recodificar. Excluir horas inválidas solo de agrupaciones horarias.
4. Contar filas idénticas y colisiones de la clave candidata formada por fecha, aerolínea, número de vuelo, origen, destino y salida programada. Revisar discrepancias antes de eliminar copias confirmadas. Si la clave no identifica vuelos únicos, revisarla y documentar la resolución.
5. Comprobar indicadores binarios y minutos finitos. Revisar extremos sin descartarlos automáticamente. No imputar ceros a demoras ausentes. Separar cancelaciones incluso si tienen demora registrada. Aplicar los denominadores de especificacion.md.
6. Registrar filas antes y después de cada transformación, bajas por motivo sin doble conteo, casos pendientes y exclusiones propias de cada indicador. Conciliar filas originales con conservadas y retiradas. Guardar por separado el recuento de vuelos evaluables.
7. Explorar por origen el número de vuelos programados, cancelados y evaluables junto con las tasas correspondientes. Revisar la distribución de los denominadores y el efecto de un vuelo retrasado adicional a base fija (100 dividido por el número de salidas evaluables, en puntos porcentuales, si la base es positiva). No aplicar un mínimo en esta etapa.
