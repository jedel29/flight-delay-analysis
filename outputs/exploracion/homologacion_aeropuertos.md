# Validación de aeropuertos · octubre de 2015

**Resultado.** Los 486 165 vuelos del mes admiten una equivalencia documentada en ambos extremos. Se verificó cada registro sin modificar los identificadores de Kaggle ni crear una tabla de vuelos limpios.

## Fuente y permisos

El [directorio oficial PREZIP](https://www.transtats.bts.gov/PREZIP/) distribuye el [archivo mensual de vuelos reportados al BTS](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2015_10.zip). El 19 de diciembre de 2026 se descargó por HTTPS sin cuenta ni pago mediante curl.exe. El ZIP local de 23 879 320 bytes pasó la comprobación CRC. Incluye readme.html y On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2015_10.csv. SHA-256 de la copia local, `4f689e7b9e6410bcfd5ab91235e57523087e53ef4952d7261d1f164f244f08f7`.

La [Orden DOT 1351.34, apartados 34.4.26 y 34.4.27](https://www.transportation.gov/sites/dot.gov/files/2023-04/Policy%20-%20Data%20Management%20-%201351.34.pdf#page=8) establece que los datos producidos por el departamento carecen de protección de derechos de autor en EE. UU. y favorece su reutilización. No se identificó una licencia internacional específica del ZIP. Se documenta el uso académico de hechos y códigos con atribución al BTS/DOT. La declaración CC0 de Kaggle corresponde a la fuente inicial. Se conserva el ZIP oficial en local, sin redistribuirlo.

## Variables y método

El [diccionario de TranStats](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) distingue el identificador del aeropuerto asignado por DOT de la secuencia histórica de atributos y del mercado urbano. En cada fila oficial se observan conjuntamente el número y el código de esa fecha.

| Campos BTS | Campo de Kaggle o función |
|---|---|
| FlightDate, Year, Month, DayofMonth | YEAR, MONTH y DAY, control del mes y día |
| Reporting_Airline, Flight_Number_Reporting_Airline | AIRLINE y FLIGHT_NUMBER |
| CRSDepTime, CRSArrTime | SCHEDULED_DEPARTURE y SCHEDULED_ARRIVAL, hora programada local |
| Distance | DISTANCE en millas |
| OriginAirportID, Origin | Identificador DOT y código de origen reportado |
| DestAirportID, Dest | Identificador DOT y código de destino reportado |
| OriginAirportSeqID, DestAirportSeqID | Secuencias históricas, excluidas del cruce |
| OriginCityMarketID, DestCityMarketID | Mercados urbanos, excluidos del cruce |

El archivo ofrece además datos de ciudad, estado, matrícula, horarios efectivos, demoras, desvíos y cancelaciones. La lista de campos completa se consulta en el diccionario enlazado.

1. Leer el CSV del ZIP en memoria y recorrer flights.csv en bloques de 60 000 filas, seleccionando octubre de 2015 exclusivamente para la prueba. Ambos conjuntos contienen 486 165 filas. El BTS cubre los 31 días, del 1 al 31. No hay nulos en los campos seleccionados.
2. Vincular vuelos sin usar aeropuertos. La combinación de fecha, aerolínea, número de vuelo y salida programada dejó cuatro filas con clave repetida en cada archivo. La llegada programada aún dejaba dos filas para UA 707 del 4 de octubre. La distancia exacta distingue los dos pares, UA 707 con 36 y 372 millas y EV 5660 del 16 de octubre con 74 y 192. Se usó distancia numérica sin redondeo junto con los cuatro campos iniciales en todo el mes.
3. Comprobar unicidad en los dos archivos y realizar unión externa uno a uno. Hubo 486 165 coincidencias y cero filas exclusivas de cualquiera de las fuentes. Comparar entonces ORIGIN_AIRPORT con OriginAirportID y DESTINATION_AIRPORT con DestAirportID. Hubo cero discrepancias en ambos casos. Esto identifica el campo DOT mediante registros independientes de la clave aeroportuaria.
4. Reunir pares oficiales de ambos extremos por fecha. Exigir un solo código por identificador y un solo identificador por código en todo el mes. Verificar tres letras mayúsculas y presencia en airports.csv. No se utilizaron similitudes, nombres ni frecuencias para asignar equivalencias.

## Cobertura y validez temporal

| Unidad | Homologables | Total | Cobertura | Ambiguos | Sin correspondencia |
|---|---:|---:|---:|---:|---:|
| Identificadores de origen | 306 | 306 | 100 % | 0 | 0 |
| Identificadores de destino | 307 | 307 | 100 % | 0 | 0 |
| Identificadores distintos en la unión | 307 | 307 | 100 % | 0 | 0 |
| Filas con origen validado | 486 165 | 486 165 | 100 % | 0 | 0 |
| Filas con destino validado | 486 165 | 486 165 | 100 % | 0 | 0 |
| Filas con ambos extremos validados | 486 165 | 486 165 | 100 % | 0 | 0 |

Cada porcentaje divide las unidades con equivalencia única y verificada entre todas las unidades de la misma fila. Las 972 330 observaciones de extremos corresponden a 486 165 registros. Los 307 pares son únicos en ambos sentidos y los 307 códigos figuran en el catálogo de Kaggle.

El par 10666 → BLI aparece el 31 de octubre en un solo destino y en ningún origen. Explica la diferencia de cardinalidad. Otros ejemplos son 10135 → ABE y 10140 → ABQ. La evidencia respalda las equivalencias en las fechas de vuelo observadas. Una primera o última aparición no establece una fecha administrativa de alta o baja. No extrapolar a otros periodos.

El [anexo de 307 equivalencias](equivalencias_bts_2015_10.csv) contiene id DOT, codigo, min y max de fechas observadas, nunique de días distintos y conteos de apariciones en Kaggle como Origin y Dest. El anexo es una tabla de referencia y no cambia los vuelos.

## Reproducción y decisión pendiente

Desde la raíz en Windows, con el entorno del [README](../../README.md) y los originales locales, descargar solo si falta la copia oficial y comprobar su huella antes de comparar resultados.

```powershell
if (-not (Test-Path data/raw/bts_2015_10.zip)) {
    curl.exe -fsSL --proto "=https" -o data/raw/bts_2015_10.zip "https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2015_10.zip"
}
.\.venv\Scripts\python.exe analysis\03_validar_aeropuertos.py
```

Queda pendiente aprobar la aplicación de la tabla en columnas derivadas de octubre, conservando los identificadores originales. Al hacerlo, repetir controles de cardinalidad, duplicados, cobertura, totales y volumen antes de decidir un mínimo por aeropuerto.
