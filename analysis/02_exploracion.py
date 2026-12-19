"""Perfilar los originales completos sin aplicar reglas de limpieza."""
import ctypes
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
raw = root / 'data/raw'
out = root / 'outputs/exploracion'
out.mkdir(parents=True, exist_ok=True)
ram = (ctypes.c_ulonglong * 8)(64)
assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ram)
print('RAM libre, disco libre',ram[2],shutil.disk_usage(root).free)
src = raw/'flights.csv'
opts = dict(keep_default_na=False, na_values=[''], encoding='utf-8')
probe = pd.read_csv(src, nrows=10000, dtype='str', **opts)
cost = probe.memory_usage(deep=True).sum()/len(probe)
size = int(max(5000,min(100000,ram[2]//(32*cost))))
print('bytes/fila, bloque',cost,size)
summary, profile, nulls = [], [], []
checks = Counter()
catalogs = {}
for name in ['airlines','airports','flights']:
    path = raw/(name+'.csv')
    sample = pd.read_csv(path,nrows=10000,**opts)
    if name=='flights':
        break
    tab = pd.read_csv(path,dtype='str',**opts)
    assert tab.IATA_CODE.is_unique and tab.IATA_CODE.notna().all()
    catalogs[name] = tab.set_index('IATA_CODE')
    summary.append([name,len(tab),len(tab.columns),path.stat().st_size,tab.memory_usage(deep=True).sum()])
    for col in tab:
        profile.append([name,col,str(sample[col].dtype),tab[col].nunique()])
        nulls.append([name,'total',col,len(tab),tab[col].isna().sum()])

ports = catalogs['airports']
key = 'YEAR MONTH DAY AIRLINE FLIGHT_NUMBER ORIGIN_AIRPORT DESTINATION_AIRPORT SCHEDULED_DEPARTURE'.split()
distinct = defaultdict(set)
codes = defaultdict(set)
monthly, volumes, fingerprints = [], [], [[],[]]
missing = defaultdict(Counter)
bases = Counter()
memory = 0
for i, df in enumerate(pd.read_csv(src,chunksize=size,dtype='str',**opts)):
    if i%10==0:
        print('bloque',i+1)
    memory += df.memory_usage(index=False,deep=True).sum()
    for c in df:
        distinct[c].update(df[c].dropna().unique())
    for dest,frame in zip(fingerprints,[df,df[key]]):
        dest.append(pd.util.hash_pandas_object(frame,index=False).to_numpy())
    checks['clave_incompleta'] += df[key].isna().any(axis=1).sum()
    status = df.CANCELLED
    for group,part in [('total',df),*df.groupby('CANCELLED',dropna=False)]:
        bases[group] += len(part)
        missing[group].update(part.isna().sum().to_dict())
    date = pd.to_datetime(df[['YEAR','MONTH','DAY']].astype(int),errors='coerce')
    checks['fecha_invalida'] += (date.isna() | date.dt.year.ne(2015)).sum()
    checks['dia_incorrecto'] += (date.dt.day_of_week+1 != df.DAY_OF_WEEK.astype(int)).sum()
    checks['aerolinea_sin_catalogo'] += (~df.AIRLINE.isin(catalogs['airlines'].index)).sum()
    for c in ['SCHEDULED_DEPARTURE','DEPARTURE_TIME']:
        checks[c+'_invalida'] += (df[c].notna() & ~df[c].str.fullmatch(r'(?:[01]\d|2[0-3])[0-5]\d',na=False)).sum()
        checks[c+'_2400'] += df[c].eq('2400').sum()
    m = pd.DataFrame({'mes':df.MONTH.astype(int),'filas':1})
    for tag,c in [('origen','ORIGIN_AIRPORT'),('destino','DESTINATION_AIRPORT')]:
        v = df[c]
        m[tag+'_numerico'] = v.str.fullmatch('[0-9]+',na=False)
        m[tag+'_alfabetico'] = v.str.fullmatch('[A-Z]{3}',na=False)
        m[tag+'_sin_catalogo'] = ~v.isin(ports.index)
        for month,series in v[m[tag+'_numerico']].groupby(m.mes):
            codes[month,tag].update(series.unique())
    m['ambos_numericos'] = m.origen_numerico & m.destino_numerico
    monthly.append(m.groupby('mes').sum())
    d = pd.to_numeric(df.DEPARTURE_DELAY,errors='coerce')
    ok = status.eq('0') & np.isfinite(d)
    checks['adelantos'] += (ok & d.lt(0)).sum()
    checks['ceros'] += (ok & d.eq(0)).sum()
    checks['positivos'] += (ok & d.gt(0)).sum()
    checks['cancelados_con_demora'] += (status.eq('1') & d.notna()).sum()
    checks['desviados_evaluables'] += (ok & df.DIVERTED.eq('1')).sum()
    v = pd.DataFrame(dict(origen=df.ORIGIN_AIRPORT,programados=1,estado_valido=status.isin(['0','1']),
        cancelados=status.eq('1'),evaluables=ok,retrasados=ok & d.ge(15),
        sin_demora=status.eq('0') & ~ok))
    volumes.append(v.groupby('origen',dropna=False).sum())

def save(frame,name):
    frame.to_csv(out/(name+'.csv'),index=False,encoding='utf-8')

n = bases['total']
summary.append(['flights',n,len(sample.columns),src.stat().st_size,memory])
for c in sample:
    profile.append(['flights',c,str(sample[c].dtype),len(distinct[c])])
    for g in bases:
        nulls.append(['flights',g,c,bases[g],missing[g][c]])
save(pd.DataFrame(summary,columns=['archivo','filas','columnas','bytes','bytes_memoria_estimada']),'resumen_archivos')
save(pd.DataFrame(profile,columns=['archivo','campo','tipo_inferido_muestra','distintos_no_nulos']),'perfil_columnas')
t = pd.DataFrame(nulls,columns=['archivo','cancelled','campo','base','faltantes'])
t['porcentaje'] = 100*t.faltantes/t.base
save(t,'valores_faltantes')
months = pd.concat(monthly).groupby(level=0).sum()
for tag in ['origen','destino']:
    months[tag+'_numericos_distintos'] = [len(codes[k,tag]) for k in months.index]
save(months.reset_index(),'cobertura_mensual')
v = pd.concat(volumes).groupby(level=0,dropna=False).sum()
v['estado_desconocido'] = v.programados-v.estado_valido
v['aeropuerto'] = v.index.map(ports.AIRPORT)
v['pct_retraso'] = 100*v.retrasados/v.evaluables.replace(0,np.nan)
v['pct_cancelacion'] = 100*v.cancelados/v.estado_valido.replace(0,np.nan)
assert n==months.filas.sum()==v.programados.sum()
assert (v.estado_valido==v.cancelados+v.evaluables+v.sin_demora).all()
save(v.reset_index(),'volumen_aeropuertos')
dups = []
for label,parts,cols in zip(['fila','clave'],fingerprints,[None,key]):
    hashes = pd.Series(np.concatenate(parts))
    match = hashes.duplicated(keep=False)
    counts = Counter()
    if match.any():
        for part in pd.read_csv(src,chunksize=size,usecols=cols,dtype='str',**opts):
            counts.update(part.loc[match.loc[part.index]].fillna('').itertuples(index=False,name=None))
    repeated = [x for x in counts.values() if x>1]
    dups.append([label,len(repeated),sum(repeated),sum(repeated)-len(repeated)])
save(pd.DataFrame(dups,columns=['criterio','grupos','filas','excedentes']),'duplicados')
for c in ['CANCELLED','DIVERTED']:
    print(c,distinct[c])
delay = list(map(float,distinct['DEPARTURE_DELAY']))
checks.update({'min_demora':min(delay),'max_demora':max(delay),'ram_libre':ram[2],
               'bytes_fila':cost,'bloque':size})
save(pd.DataFrame(checks.items(),columns=['control','valor']),'controles')
print('Fin',n,dups)
