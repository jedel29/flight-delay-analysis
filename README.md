# Análisis de los retrasos de vuelos comerciales en Estados Unidos

**Jesús Enmanuel Delgado Vásquez** · Fundamentos de Ciencia de Datos · ISIL · Evaluación final

El proyecto estudia la puntualidad de las salidas domésticas de Estados Unidos en 2015 para orientar la planificación de vuelos y la asignación de personal y equipos en una aerolínea.

**¿Qué patrones presentan los retrasos de los vuelos comerciales según la aerolínea, el aeropuerto de origen y el horario programado de salida?**

Se conservaron 5 819 079 vuelos programados. De los 5 729 195 evaluables, el 18,42 % salió con al menos 15 minutos de demora. La tasa de cancelaciones fue del 1,54 % sobre los programados. El [informe de análisis](outputs/analisis/reporte_analisis.md) distingue frecuencia, volumen afectado y duración. Son observaciones históricas y descriptivas. Las comparaciones requieren considerar el volumen, las diferencias operativas y los factores externos antes de atribuir responsabilidades.

## Consultar el dashboard

- [Repositorio público en GitHub](https://github.com/jedel29/flight-delay-analysis)
- [Dashboard en GitHub Pages](https://jedel29.github.io/flight-delay-analysis/) · **Publicado y validado**.

Para consultar la [página estática](docs/index.html) localmente, ejecutar la siguiente orden en PowerShell desde la raíz del proyecto con Python 3.13 instalado. No se requiere descargar datos ni instalar librerías.

```powershell
python -m http.server 8000 --protocol HTTP/1.1 --bind 127.0.0.1 --directory docs
```

Abrir [el dashboard local](http://127.0.0.1:8000/) y detener el servidor con Ctrl+C. El HTML, el CSS, el JavaScript nativo y las cuatro figuras están en `docs/`. La página no consulta servicios de datos externos ni calcula indicadores en el navegador.

## Fuentes y permisos de uso

| Fuente | Uso y permisos |
|---|---|
| [2015 Flight Delays and Cancellations](https://www.kaggle.com/datasets/usdot/flight-delays) | Vuelos y catálogos publicados a partir de datos del Bureau of Transportation Statistics (BTS). La ficha de Kaggle declara [CC0](https://creativecommons.org/publicdomain/zero/1.0/deed.es). |
| [BTS TranStats, octubre de 2015](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2015_10.zip) | Archivo oficial de contraste para homologar identificadores de aeropuertos. Los [permisos documentados](outputs/exploracion/homologacion_aeropuertos.md) se basan en la política de datos del DOT. No se presupone una licencia CC0 para este ZIP. |

[Datos y procedencia](datos.md) recoge las huellas SHA-256 y las reglas de validación. Las condiciones de las fuentes se refieren a los datos. El autor aún no ha especificado una licencia para el código y los textos propios del proyecto.

## Estructura

| Ruta | Contenido |
|---|---|
| [analysis/](analysis/) | Siete scripts Python numerados y la plantilla web |
| [outputs/exploracion/](outputs/exploracion/) | Perfiles, controles y equivalencias de aeropuertos verificadas |
| [outputs/limpieza/](outputs/limpieza/) | Conciliaciones e informe de transformación |
| [outputs/analisis/](outputs/analisis/) | Tablas agregadas, sensibilidad e informe de resultados |
| [outputs/visualizaciones/](outputs/visualizaciones/) | Cuatro PNG a 300 DPI e interpretación |
| [outputs/web/](outputs/web/) | Pruebas y limitaciones del dashboard |
| [docs/](docs/) | Sitio estático publicado en GitHub Pages |
| `data/raw/` y `data/clean/` | Archivos locales descargados o generados al ejecutar el flujo, excluidos de Git |

La [especificación](especificacion.md), el [plan inicial](plan_obtencion.md) y la [memoria de decisiones y uso de IA](memory.md) documentan la evolución del proyecto. Los informes describen las ejecuciones verificadas y se revisan por separado tras regenerar las tablas.

## Reproducir el análisis completo

### Entorno

Se verificó el proyecto en Windows con PowerShell, Python 3.13.17, curl.exe y las versiones de [requirements.txt](requirements.txt). Las etapas 01 y 02 consultan la memoria mediante la API de Windows. Se recomienda disponer de al menos 3 GB de disco libre para la instalación, las descargas, los datos y los temporales. El procesamiento de vuelos se hace por bloques. Se necesita conexión a internet para la instalación y la primera descarga.

Desde la raíz del proyecto, preparar un entorno local sin cambiar la política de PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

### Obtención y validación

```powershell
.\.venv\Scripts\python.exe analysis\01_obtencion.py --descargar
.\.venv\Scripts\python.exe analysis\01_obtencion.py
```

La primera orden obtiene por HTTPS los ZIP de Kaggle y BTS que falten, verifica SHA-256 y CRC y extrae los tres CSV de Kaggle. El archivo de octubre se lee directamente desde su ZIP en la etapa 03. Se usa Requests y, ante un error del certificado, curl.exe con la validación TLS de Windows. No se requieren claves para las rutas de descarga verificadas. La segunda orden verifica los cinco archivos locales sin descargarlos ni sobrescribirlos.

Si el proveedor cambia el archivo y falla la validación de la huella, detener la ejecución y contrastar la versión con [datos.md](datos.md) antes de continuar.

### Procesamiento y entrega

Ejecutar en orden, sin la opción de optimización de Python para mantener activas las comprobaciones. Detenerse ante cualquier error.

```powershell
.\.venv\Scripts\python.exe analysis\02_exploracion.py
.\.venv\Scripts\python.exe analysis\03_validar_aeropuertos.py
.\.venv\Scripts\python.exe analysis\04_limpieza.py
.\.venv\Scripts\python.exe analysis\05_analisis.py
.\.venv\Scripts\python.exe analysis\06_visualizacion.py
.\.venv\Scripts\python.exe analysis\07_web.py
```

1. **Exploración y homologación.** Las etapas 02 y 03 perfilan los datos y verifican las 307 equivalencias de octubre con el BTS. Se pueden comparar los resultados con el [informe de homologación](outputs/exploracion/homologacion_aeropuertos.md).
2. **Limpieza.** La etapa 04 crea `data/clean/flights.parquet` con 37 columnas y verifica la conservación de las filas originales. Consultar el [reporte de limpieza](outputs/limpieza/reporte_limpieza.md).
3. **Análisis.** La etapa 05 calcula los indicadores desde el Parquet y los catálogos. Los evaluables son vuelos no cancelados con demora válida, incluidos adelantos y desvíos medibles. La clasificación por aeropuerto exige 5 000 evaluables y conserva 120 orígenes con 94,13 % de cobertura. No se aplica este filtro a los totales ni al mapa por hora.
4. **Visualización y web.** La etapa 06 genera las figuras desde los CSV y la 07 prepara el HTML y copia las imágenes. Para regenerar solo el sitio con las tablas y figuras incluidas, basta la etapa 07 con las dependencias instaladas. Mantener los cambios de contenido en [la plantilla](analysis/web.html) o en el generador. El [reporte web](outputs/web/reporte_web.md) registra las pruebas locales.

## Estado de publicación

La implementación técnica está concluida. El autor validó manualmente el dashboard público en ocho comprobaciones, incluido el acceso en incógnito. En el cierre se verificó por separado que el repositorio y el dashboard respondían con HTTP 200. El [reporte web](outputs/web/reporte_web.md) distingue las pruebas locales, la comprobación de disponibilidad y la validación pública del autor.
