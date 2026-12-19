"""Análisis descriptivo de vuelos de 2015. Ejecutar sin -O."""
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

if not __debug__:
    raise RuntimeError('Mantener activas las comprobaciones.')
root = Path(__file__).resolve().parents[1]
out = root/'outputs/analisis'
out.mkdir(exist_ok=True, parents=True)
raw = root/'data/raw'
air = pd.read_csv(raw/'airlines.csv').rename(columns={'IATA_CODE':'aerolinea','AIRLINE':'nombre'})
ports = pd.read_csv(raw/'airports.csv',usecols=['IATA_CODE','AIRPORT','CITY','STATE']).rename(
    columns={'IATA_CODE':'origen','AIRPORT':'aeropuerto','CITY':'ciudad','STATE':'estado'})
cols = ['AIRLINE','ORIGIN_AIRPORT_CLEAN','SCHEDULED_DEPARTURE_HOUR','CANCELLED',
        'DELAY_ELIGIBLE','DELAYED_15','DEPARTURE_DELAY']
dims = ['aerolinea','origen','hora']
measures = ['programados','evaluables','retrasados','cancelados','suma_eval','suma_retr']
parts, minutes = [], []
with pq.ParquetFile(root/'data/clean/flights.parquet') as source:
    for batch in source.iter_batches(batch_size=100000,columns=cols):
        f = batch.to_pandas()
        assert f[cols[:5]].notna().all().all() and f.CANCELLED.isin([0,1]).all()
        ok = f.DELAY_ELIGIBLE
        delay = f.DEPARTURE_DELAY
        assert ok.eq(f.CANCELLED.eq(0) & np.isfinite(delay)).all()
        assert f.DELAYED_15.notna().eq(ok).all()
        late = f.DELAYED_15.eq(True)
        assert late.eq(ok & delay.ge(15)).all()
        assert f.SCHEDULED_DEPARTURE_HOUR.between(0,23).all()
        minutes.append(delay[ok].to_numpy(dtype='int32'))
        block = pd.DataFrame(dict(aerolinea=f.AIRLINE,origen=f.ORIGIN_AIRPORT_CLEAN,
            hora=f.SCHEDULED_DEPARTURE_HOUR,programados=1,evaluables=ok.astype(int),
            retrasados=late.astype(int),cancelados=f.CANCELLED.astype('int64'),
            suma_eval=delay.where(ok,0).astype('int64'),suma_retr=delay.where(late,0).astype('int64')))
        parts.append(block.groupby(dims,sort=False).sum())
cube = pd.concat(parts).groupby(level=dims).sum().reset_index()
del parts
total = cube[measures].sum()
assert tuple(total.iloc[:4])==(5819079,5729195,1055500,89884)
values = np.concatenate(minutes)
del minutes
delayed = values[values>=15]
assert (len(values),len(delayed),values.sum(),delayed.sum())==(
    total.evaluables,total.retrasados,total.suma_eval,total.suma_retr)

def ratios(t):
    t = t.copy()
    for field,num,den,factor in [
        ('tasa_retrasos_pct','retrasados','evaluables',100),
        ('tasa_cancelaciones_pct','cancelados','programados',100),
        ('media_evaluables_min','suma_eval','evaluables',1),
        ('media_retrasados_min','suma_retr','retrasados',1)]:
        t[field] = factor*t[num]/t[den].replace(0,np.nan)
        assert t[field].isna().eq(t[den].eq(0)).all()
        if factor==100:
            assert t[field].dropna().between(0,100).all()
    return t.drop(columns=measures[-2:])

def aggregate(keys,cat=None):
    t = cube.groupby(keys)[measures].sum().reset_index()
    if cat is not None:
        t = cat.merge(t,on=keys[0],how='right',validate='one_to_many')
        assert t[cat.columns].notna().all().all()
    assert t[measures].sum().eq(total).all() and not t.duplicated(keys).any()
    assert (t.evaluables+t.cancelados==t.programados).all()
    return ratios(t)

def rank(t,key):
    return t.sort_values(['tasa_retrasos_pct','evaluables',key],ascending=[False,False,True])

def describe(x):
    q1,med,q3,p90 = np.percentile(x,[25,50,75,90],method='linear')
    return dict(n=len(x),media_min=x.mean(),mediana_min=med,minimo_min=x.min(),
                maximo_min=x.max(),desviacion_poblacional_min=x.std(ddof=0),
                q1_min=q1,q2_min=med,q3_min=q3,p90_min=p90)

general = ratios(total.to_frame().T).iloc[0].to_dict()
general = {k:int(v) if k in measures else v for k,v in general.items() if not k.startswith('media_')}
stats = pd.DataFrame([dict(poblacion=name,**general,**describe(x))
                      for name,x in [('evaluables',values),('retrasados',delayed)]])
airlines = rank(aggregate(['aerolinea'],air),'aerolinea')
hours = aggregate(['hora'])
airports = rank(aggregate(['origen'],ports),'origen')
both = aggregate(['origen','hora'],ports).sort_values(['origen','hora'])
assert len(airlines)==14 and hours.hora.tolist()==list(range(24)) and len(airports)==322
scenarios = []
for minimum in [0,100,1000,5000,10000]:
    eligible = airports[airports.evaluables>=minimum]
    base = eligible.evaluables.sum()
    pct = 100*base/total.evaluables
    assert 0<=pct<=100 and len(eligible)>=10
    top = eligible.head(10).reset_index(drop=True)
    meta = pd.DataFrame(dict(minimo_evaluables=minimum,aeropuertos_incluidos=len(eligible),
        evaluables_incluidos=base,cobertura_pct=pct,puesto=range(1,11)))
    scenarios.append(pd.concat([meta,top],axis=1))
tables = dict(estadisticas_generales=stats,analisis_aerolineas=airlines,analisis_horarios=hours,
              analisis_aeropuertos=airports,sensibilidad_aeropuertos=pd.concat(scenarios,ignore_index=True),
              analisis_aeropuerto_horario=both)
for name,table in tables.items():
    path = out/(name+'.csv')
    table.to_csv(path,index=False)
    saved = pd.read_csv(path,engine='pyarrow')
    pd.testing.assert_frame_equal(saved,table.reset_index(drop=True),check_dtype=False,check_exact=True)
    print(name,len(saved))
print('Bases cero en cruces observados',both.evaluables.eq(0).sum(),both.retrasados.eq(0).sum())
