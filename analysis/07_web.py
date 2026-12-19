"""Construye la página estática con los resultados aprobados. Sin red."""
from pathlib import Path
import shutil
from html import escape
from string import Template
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = root/'outputs'
docs = root/'docs'
images = docs/'assets/img'
images.mkdir(parents=True,exist_ok=True)
def csv(name):
    return pd.read_csv(out/f'{name}.csv')
def num(x):
    return f'{x:,.0f}'.replace(',','.')
def dec(x):
    return f'{x:.2f}'.replace('.',',')
def rate(row):
    return dec(row.tasa_retrasos_pct)+' %'
def hour(row):
    return f'{int(row.hora):02}:00'

g = csv('analisis/estadisticas_generales').set_index('poblacion').loc['retrasados']
air = csv('analisis/analisis_aerolineas').set_index('aerolinea')
hours = csv('analisis/analisis_horarios')
s = csv('analisis/sensibilidad_aeropuertos')
rank = s[s.minimo_evaluables==5000].sort_values('puesto').reset_index(drop=True)
assert rank.origen.tolist()==s[s.minimo_evaluables==10000].sort_values('puesto').origen.tolist()
r = rank.iloc[0]
flight = csv('analisis/analisis_aeropuerto_horario').set_index(['origen','hora'])
atl,ord20,den = (flight.loc[k] for k in [('ATL',19),('ORD',20),('DEN',2)])
control = csv('limpieza/control_operaciones')
october = csv('limpieza/validaciones').set_index('control').loc['octubre','valor']
high,low,most = (hours.loc[i] for i in (hours.tasa_retrasos_pct.idxmax(),hours.tasa_retrasos_pct.idxmin(),hours.retrasados.idxmax()))
nk,ua,ha = (air.loc[k] for k in ['NK','UA','HA'])
ord17 = rank.set_index('origen').loc['ORD']
cards = [
    ('Programados',num(g.programados),'Vuelos previstos','plane'),
    ('Evaluables',num(g.evaluables),'Salidas con demora válida','check'),
    ('Retrasados',num(g.retrasados),'Salidas con demora ≥ 15 min','clock'),
    ('Tasa de retrasos',rate(g),'Sobre vuelos evaluables','percent'),
    ('Cancelados',num(g.cancelados),'Vuelos que no operaron','cross'),
    ('Tasa de cancelaciones',dec(g.tasa_cancelaciones_pct)+' %','Sobre vuelos programados','percent'),
    ('Demora promedio',dec(g.media_min)+' min','Solo vuelos retrasados','time'),
    ('Mediana de demora',num(g.mediana_min)+' min','Solo vuelos retrasados','median')]
kpis = ''.join(f'<article><svg aria-hidden="true"><use href="#{icon}"/></svg><h3>{label}</h3><strong>{value}</strong><small>{note}</small></article>'
               for label,value,note,icon in cards)
charts = [
    ('Aerolíneas','01_retrasos_aerolineas','¿Qué aerolíneas tuvieron mayor proporción de salidas retrasadas?',
     'Barras ordenadas por tasa de retrasos, con base por aerolínea y referencia nacional.',
     f'Spirit registró la mayor tasa ({rate(nk)}) y Hawaiian la menor ({rate(ha)}). United alcanzó el {rate(ua)}, con {num(ua.retrasados)} vuelos afectados frente a los {num(nk.retrasados)} de Spirit.'),
    ('Horarios','02_retrasos_horarios','¿A qué hora fue más frecuente salir con retraso?',
     'Evolución de la tasa por hora local programada de salida en el aeropuerto de origen.',
     f'La tasa de retrasos mostró una tendencia generalmente creciente entre las {hour(low)} ({rate(low)}) y las {hour(high)} ({rate(high)}). La mayor cantidad de retrasos se registró a las {hour(most)}, con {num(most.retrasados)} salidas afectadas.'),
    ('Aeropuertos','03_retrasos_aeropuertos','¿Qué aeropuertos encabezaron la clasificación de retrasos?',
     'Diez orígenes con mayor tasa entre los que cumplen el volumen mínimo anual.',
     f'Baltimore (BWI) ocupó el primer lugar con {rate(r)} y {num(r.retrasados)} salidas retrasadas. Chicago O’Hare (ORD) registró una tasa menor ({rate(ord17)}) y un volumen mayor de retrasos ({num(ord17.retrasados)}).'),
    ('Mapa de calor','04_retrasos_aeropuerto_horario','¿Cómo varió la puntualidad por aeropuerto y hora local?',
     'Tasa y cantidad de evaluables por hora en los diez orígenes con más vuelos evaluables. Gris indica ausencia de base.',
     f'Atlanta a las 19:00 registró {num(atl.retrasados)} retrasos ({rate(atl)}). Chicago O’Hare a las 20:00 registró {num(ord20.retrasados)} ({rate(ord20)}). En Denver a las 02:00, el {rate(den)} corresponde a un único vuelo. Lee la base bajo cada porcentaje.')]
tabs,figures = [],[]
for i,(label,stem,q,alt,story) in enumerate(charts):
    name = stem+'.png'
    src = out/'visualizaciones'/name
    if not (images/name).exists() or src.read_bytes() != (images/name).read_bytes():
        shutil.copyfile(src,images/name)
    assert src.read_bytes()==(images/name).read_bytes()
    tabs.append(f'<button type="button" aria-controls="panel-{i}" aria-pressed="{str(i==0).lower()}">{label}</button>')
    hint = '<small class="hint">Desliza horizontalmente para ver todas las horas.</small>' if i==3 else ''
    figures.append(f'''<figure id="panel-{i}" class="{'heat' if i==3 else 'chart'}">
    <div class="charthead"><h3>{q}</h3><a class="expand" href="assets/img/{name}"><svg aria-hidden="true"><use href="#expand"/></svg>Ampliar</a></div>
    {hint}<div class="plot" tabindex="0" role="region" aria-label="{label}"><img src="assets/img/{name}" alt="{escape(alt)}"></div>
    <figcaption>{story}</figcaption></figure>''')
question = next(x for x in (root/'especificacion.md').read_text(encoding='utf8').splitlines() if x.startswith('**¿')).strip('*')
page = Template((root/'analysis/web.html').read_text(encoding='utf8')).substitute(
    kpis=kpis, tabs=''.join(tabs), figures=''.join(figures),question=escape(question),
    rows=num(g.programados), cols=num(control.iloc[0].columnas_antes),
    finalcols=num(control.iloc[-1].columnas_despues),october=num(october),
    minimum=num(r.minimo_evaluables),count=num(r.aeropuertos_incluidos),
    coverage=dec(r.cobertura_pct),comparison=num(s.minimo_evaluables.max()),
    high=hour(high),most=hour(most),low=hour(low),
    short=dec(high.media_retrasados_min),long=dec(low.media_retrasados_min),
    highrate=rate(high),affected=num(most.retrasados))
(docs/'index.html').write_text(page,encoding='utf8')
print('Indicadores',len(cards),'Gráficos',len(figures))
