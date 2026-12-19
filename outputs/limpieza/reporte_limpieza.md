# Limpieza y transformación de vuelos de 2015

Ejecución del 19 de diciembre de 2026 · ISIL · [Script reproducible](../../analysis/04_limpieza.py)

## Resultado y alcance

Se conservaron los **5 819 079 vuelos** del CSV, incluidas las cancelaciones y las salidas de octubre. Las 31 columnas originales, leídas con tipos explícitos, coinciden en valor y orden con las mismas columnas del Parquet. Se añadieron seis variables. No se eliminaron filas, no se imputaron valores ni se fijó un volumen mínimo por aeropuerto.

El archivo local `data/clean/flights.parquet` ocupa 147 763 977 bytes con compresión Zstandard. Se leyeron 117 bloques de hasta 50 000 filas, el último de 19 079. Antes de empezar había 2 568 957 952 bytes de RAM disponible y 104 961 728 512 bytes libres en disco. Se usaron Python 3.13.17, Pandas 3.1.2 y PyArrow 26.0.1. La verificación de dependencias de pip finalizó sin conflictos.

## Controles de conservación

- Se verificaron ambos ZIP contra las huellas de [datos.md](../../datos.md) y los tres CSV de Kaggle contra las entradas del ZIP. El script lee los originales y escribe en carpetas separadas.
- Los identificadores, códigos, matrícula, motivo de cancelación y horarios se leen como cadenas para conservar ceros iniciales. Los demás campos originales son enteros de 32 bits anulables. Los campos vacíos se leen como ausentes. La conversión se realizó sin descartar líneas.
- [Control por operación](control_operaciones.csv). Lectura y tipos mantuvieron 31 columnas. Las dos homologaciones aumentaron el ancho a 32 y 33. La fecha, hora, elegibilidad y retraso lo llevaron a 34, 35, 36 y 37. Cada operación y la relectura conservaron las 5 819 079 filas.
- Antes de sustituir el archivo procesado, se releyó el Parquet completo junto con el CSV. Se compararon todas las columnas originales bloque a bloque y se verificaron las seis derivadas. La [conciliación](conciliacion.csv) cubre las 324 combinaciones observadas de mes, aerolínea y estado de cancelación, con 12 meses, 14 aerolíneas y dos estados. Ninguna diferencia.
- Se verificaron claves completas por fecha, aerolínea, número de vuelo, hora programada, origen y destino. Las huellas de Pandas acumuladas de todos los bloques no presentaron repeticiones ni con aeropuertos originales ni homologados. Esto también descarta filas idénticas. No se deduplicó.
- Todas las fechas pertenecen a 2015 y el día de semana coincide. Los indicadores de cancelación y desvío son binarios y completos. Todas las aerolíneas pertenecen al catálogo. No se detectaron distancias no positivas.

## Homologación

Se comprobó la huella de la [tabla aprobada](../exploracion/equivalencias_bts_2015_10.csv) con saltos LF y su vigencia observada en octubre. Hay 307 identificadores únicos y 307 códigos alfabéticos únicos de tres letras. Todos figuran en el catálogo de 322 códigos únicos. Se verificaron también las frecuencias por identificador contra las de la tabla validada, sin usarlas para decidir equivalencias.

| Campo de salida | Regla | Cobertura de octubre |
|---|---|---|
| ORIGIN_AIRPORT_CLEAN | Correspondencia exacta de ORIGIN_AIRPORT | 306 identificadores, 486 165 de 486 165 vuelos |
| DESTINATION_AIRPORT_CLEAN | Correspondencia exacta de DESTINATION_AIRPORT | 307 identificadores, 486 165 de 486 165 vuelos |

Los 486 165 vuelos de octubre tienen ambos extremos homologados (100 %). No hubo coincidencias ambiguas ni códigos sin catálogo. En los otros 5 332 914 registros se comprobó el formato y pertenencia al catálogo y se preservaron los códigos originales. La asignación se hizo por índice único, sin multiplicar filas. Las columnas de entrada permanecen disponibles.

## Variables y denominadores

| Campo | Tipo y validación |
|---|---|
| FLIGHT_DATE | Fecha Arrow date32 formada con año, mes y día. Se contrastaron los tres componentes al releer. |
| SCHEDULED_DEPARTURE_HOUR | Entero de 8 bits entre 0 y 23, hora local programada. Todos los HHMM de salida programada son válidos. |
| DELAY_ELIGIBLE | Booleano verdadero si CANCELLED es 0 y DEPARTURE_DELAY tiene minutos válidos. |
| DELAYED_15 | Booleano anulable. Verdadero desde 15 minutos inclusive, falso por debajo y nulo si el vuelo no es evaluable. |

Los conteos siguientes verifican la construcción de indicadores. Para cada grupo se debe conservar el numerador y el denominador y marcar «sin datos» si la base es cero.

- Cancelaciones: 89 884 registros con CANCELLED igual a 1 sobre 5 819 079 con estado válido. Se conservaron todas.
- Retrasos: 1 055 500 registros verdaderos sobre 5 729 195 evaluables. La verificación independiente en la relectura comparó con más de 14 minutos enteros. Se comprobaron 41 030 casos evaluables de 14 minutos y 38 964 de 15. Se incluyen 3 276 871 adelantos y 15 187 desvíos con demora válida en el denominador.
- El indicador de retraso excluye exclusivamente las 89 884 cancelaciones. No faltó la demora de ninguna salida no cancelada. Las cancelaciones con demora registrada suman 3 731, de las que 2 054 alcanzan el umbral. Dos recuentos adicionales del CSV, con Pandas y lectura de campos en bytes, corrigieron el valor anterior de 2 073. Se habían sumado 67 casos de octubre por debajo del umbral en vez de los 48 que lo alcanzaban, además de los 2 006 de los otros meses. Las bases y el numerador de retraso permanecen iguales.

## Faltantes e incidencias

La [matriz de faltantes](faltantes_por_estado.csv) cuenta nulos por campo para cada combinación observada de cancelación y desvío. [Validaciones](validaciones.csv) contiene los controles de rangos, horarios, elegibilidad y duplicados.

- **Cancelaciones.** Las 86 153 ausencias de hora efectiva y las 86 153 ausencias de demora de salida se concentran en cancelaciones. Faltan 14 721 matrículas en este grupo. Los 89 884 vuelos tienen motivo de cancelación. En vuelos no cancelados este dato no aplica.
- **Desvíos.** En los 15 187 vuelos desviados faltan demora de llegada, tiempo de vuelo y tiempo transcurrido, igual que en cancelaciones. Esto es compatible con la interrupción del itinerario previsto. En 2 629 desvíos faltan además hora de llegada, aterrizaje y rodaje de entrada. No afectan al indicador de salida.
- **Otros campos.** En los 5 714 008 vuelos sin cancelación ni desvío solo se observaron vacíos en el motivo de cancelación y los campos de causas de demora. No asumir que causa ausente equivale a cero. Faltan seis duraciones programadas, cinco en cancelaciones y una en desvíos. La programación incompleta merece revisión si se usa esa variable.
- **Horas 2400.** Se conservaron 513 en DEPARTURE_TIME, 727 en WHEELS_OFF, 2 005 en WHEELS_ON, dos en SCHEDULED_ARRIVAL y 2 456 en ARRIVAL_TIME. Son conteos por campo y pueden solaparse. No se detectaron otros formatos horarios inválidos entre valores presentes. Las 513 salidas son compatibles con medianoche al comparar minutos módulo 1 440. Esto no determina la fecha efectiva. No se convirtieron ni se utilizaron para asignar franja.
- **Inconsistencia de reloj.** Al comparar hora efectiva menos hora programada con la demora registrada, módulo 1 440 minutos para admitir cruces de día, apareció una discrepancia. El 24 de diciembre, NK 1012 figura cancelado, con salida programada 08:04, efectiva 11:03 y demora declarada de 1 minuto. Se conserva sin corregir. Solo interviene en la base de programados y el numerador de cancelaciones.
- **Extremos.** El vuelo AS 161 del 20 de diciembre registra −82 minutos (17:15 a 15:53). AA 1322 del 23 de enero registra 1 988 minutos (07:00 a 16:08, compatible con un día adicional). Se comprobó la coherencia horaria, sin inferir la causa ni confirmar la fecha real. Se mantienen ambos registros.

## Reproducción y límites

Las primeras pruebas detectaron incompatibilidades de máscaras con nulos y del operador módulo en enteros Arrow. Se usaron máscaras explícitas y enteros anulables de Pandas para la comprobación del reloj sin alterar los campos. La ejecución completa posterior terminó con los controles activos. Véase el [README](../../README.md).

Se recomienda confirmar la convención de medianoche antes de construir fechas efectivas y revisar las seis duraciones ausentes y el caso NK 1012 si se amplía el análisis. La comparación por aeropuerto sigue sin corte mínimo. No se generaron estadísticas descriptivas, clasificaciones, gráficos ni publicaciones.
