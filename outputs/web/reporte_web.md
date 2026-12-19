# Dashboard ejecutivo de puntualidad · Publicación y validación

19 de diciembre de 2026 · ISIL · Fundamentos de Ciencia de Datos

## Entrega

[Dashboard](../../docs/index.html) para gerencia de operaciones. Se presenta el periodo histórico, la pregunta y decisión, ocho indicadores, resultados con preguntas e interpretaciones, recomendaciones, métodos, limitaciones y referencias. La portada usa un dibujo vectorial decorativo. Sus trazos no representan rutas medidas.

El usuario aprobó los cuatro gráficos y el reporte anterior. Se incorporó al pie del mapa la advertencia sobre tasas calculadas con pocos vuelos. Se mantuvo el mínimo de 5 000 evaluables exclusivamente para el gráfico de clasificación de aeropuertos. No hay un corte horario. Se conservaron los datos y las definiciones.

## Generación

El [script 06](../../analysis/06_visualizacion.py) vuelve a generar los PNG. El [script 07](../../analysis/07_web.py) utiliza los CSV de estadísticas generales, aerolíneas, horarios, sensibilidad, aeropuerto por hora y controles de limpieza. Genera el HTML desde [la plantilla](../../analysis/web.html) e instala las imágenes en docs/assets/img/. Los textos comparativos se refieren a los hallazgos aprobados para 2015. Si cambia la fuente o el periodo, deben revisarse las interpretaciones y los ejemplos seleccionados.

El HTML contiene directamente los resultados ya formateados. No se requiere JSON ni se calculan tasas en JavaScript. La selección de gráfico, navegación y ampliación funcionan con JavaScript nativo. Los estilos usan tarjetas, fondo claro, azul marino y verde petróleo. El mapa ocupa el ancho disponible y conserva una anchura mínima interna de 1 100 píxeles para leer las bases. Se incluyen descripciones alternativas, foco visible, botones y diálogo nativo con cierre.

## Pruebas locales previas al despliegue

| Prueba | Resultado |
|---|---|
| Regeneración de gráficos y web | Ambos scripts finalizaron. Las figuras conservaron resolución de 300 DPI. |
| Comparación independiente de las tarjetas con estadisticas_generales.csv | Coincidieron 5 819 079 programados, 5 729 195 evaluables, 1 055 500 retrasados, 18,42 %, 89 884 cancelados, 1,54 %, media de 59,62 min y mediana de 38 min entre retrasados. |
| Integridad de imágenes | Las cuatro copias son idénticas a los PNG de outputs/visualizaciones/. Se decodificaron en Pillow y Chrome. |
| HTTP local | Con Python y HTTP/1.1 en 127.0.0.1:8000 se recibieron respuestas 200 para HTML, CSS, JS y cuatro PNG. Se comprobó también con servidor temporal HTTP/1.1 de Node. |
| Navegación y rutas | Todas las anclas internas tienen destino. Los recursos usan rutas relativas. Menú móvil y selección de las cuatro vistas comprobados en Chrome. |
| JavaScript | node --check pasó. En la prueba final de Chrome no se detectaron excepciones de ejecución ni errores de carga. Para cada tamaño se abrió cada gráfico, se activó el aumento y se cerró el diálogo. |
| Adaptación | Chrome en modo sin ventana con anchos de 1 440, 820, 390 y 320 px y alto de 900 px. Sin desbordamiento del documento en las cuatro vistas. Capturas revisadas en escritorio, tableta y móvil. |
| Mapa | Área visible de 1 130 px en escritorio. En anchos menores se comprobó contenido desplazable de 1 100 px en contenedores de 691, 311 y 247 px, respectivamente. |
| Contenido público previsto | Siete archivos en docs/, un HTML, un CSS, un JS y cuatro PNG. Sin datos por vuelo, archivos de entorno, credenciales, matrices de datos ni dependencias remotas. |

**Incidencia de prueba.** El entorno restringido bloqueó una conexión de comprobación y las primeras pruebas HTTP con la configuración predeterminada interrumpieron algunas transferencias de imágenes. La comprobación final con HTTP/1.1 terminó correctamente. Usar el comando del [README](../../README.md).

## Ajustes finales antes de publicar

La plantilla identifica a Jesús Enmanuel Delgado Vásquez en el pie y los metadatos e incorpora la consideración ética sobre comparaciones. En el segundo commit se sustituyó el aviso provisional por el enlace al repositorio. La interpretación horaria indica una tendencia generalmente creciente entre las 05:00 y las 20:00.

Se ejecutó el generador y se verificaron los textos, las ocho tarjetas y la conservación de las cifras del HTML. Se compararon huellas SHA-256 antes y después de 23 archivos de recursos web, visualización, análisis y limpieza. Todas coincidieron. Se repitió la prueba en Chrome por HTTP/1.1 a 1 440, 820, 390 y 320 px de ancho. Los siete recursos respondieron con HTTP 200. Se verificaron anclas, menú móvil, selector de figuras, ampliación y cierre sin excepciones de JavaScript ni desbordamiento general de la página.

## Validación manual del sitio publicado

El autor confirmó el despliegue en GitHub Pages y comunicó ocho comprobaciones satisfactorias en la versión pública. La lista recoge su revisión manual.

| Comprobación del autor | Resultado |
|---|---|
| Acceso público en una ventana de incógnito | Correcto |
| Visualización de los indicadores principales | Correcta |
| Funcionamiento de las cuatro pestañas | Correcto |
| Carga de los cuatro gráficos | Correcta |
| Funcionamiento de los botones de ampliación | Correcto |
| Enlace al repositorio de GitHub | Correcto |
| Enlaces a las fuentes de datos | Correctos |
| Visualización de la autoría | Correcta |

## Comprobación automática de cierre

Se hicieron solicitudes HTTPS a los dos enlaces definitivos. Ambos devolvieron HTTP 200 y conservaron la dirección indicada.

- [Repositorio en GitHub](https://github.com/jedel29/flight-delay-analysis)
- [Dashboard en GitHub Pages](https://jedel29.github.io/flight-delay-analysis/)

Esta prueba confirma la disponibilidad en el momento del cierre. La interacción con el sitio público y la comprobación de sus enlaces a fuentes corresponden al autor. Las pruebas automatizadas de Chrome descritas arriba se ejecutaron previamente sobre el servidor local.

**Cierre técnico autorizado.** La validación no cubre de forma exhaustiva todos los dispositivos y navegadores ni constituye una auditoría completa de accesibilidad.
