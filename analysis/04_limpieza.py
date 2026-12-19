"""Limpieza 2015. Ejecutar sin -O. Solo publica el Parquet tras verificarlo."""
from collections import Counter
from pathlib import Path
import hashlib
import shutil

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

if not __debug__:
    raise RuntimeError('Se necesitan las comprobaciones de assert.')
root = Path(__file__).resolve().parents[1]
raw = root/'data/raw'
out = root/'outputs/limpieza'
clean = root/'data/clean'
for folder in (out,clean):
    folder.mkdir(parents=True,exist_ok=True)
assert shutil.disk_usage(clean).free > 1_000_000_000
temp = clean/'flights.parquet.part'
eq = root/'outputs/exploracion/equivalencias_bts_2015_10.csv'
assert hashlib.sha256(eq.read_bytes().replace(b'\r\n',b'\n')).hexdigest() == '5eaedb0108837061f83f61de2cd13ea4f1aa2b0f60d1f29d10b37ab1fa5a42b2'
ref = pd.read_csv(eq,dtype={'id':str}).set_index('id')
ports = pd.read_csv(raw/'airports.csv').IATA_CODE
airlines = pd.read_csv(raw/'airlines.csv').IATA_CODE
assert len(ports)==322 and len(airlines)==14
assert all(s.is_unique and s.notna().all() for s in (ports,airlines))
assert len(ref)==307 and ref.index.is_unique and ref.codigo.is_unique
assert ref.index.str.fullmatch('[0-9]{5}').all() and ref.codigo.isin(ports).all()
assert ref.codigo.str.fullmatch('[A-Z]{3}').all()
assert ref['min'].str.startswith('2015-10-').all() and ref['max'].str.startswith('2015-10-').all()

src = raw/'flights.csv'
cols = pd.read_csv(src,nrows=0).columns.tolist()
assert len(cols)==31
times = 'SCHEDULED_DEPARTURE DEPARTURE_TIME WHEELS_OFF WHEELS_ON SCHEDULED_ARRIVAL ARRIVAL_TIME'.split()
ends = ['ORIGIN_AIRPORT','DESTINATION_AIRPORT']
labels = times + ends + ['AIRLINE','FLIGHT_NUMBER','TAIL_NUMBER','CANCELLATION_REASON']
types = {c:'string[pyarrow]' if c in labels else 'int32[pyarrow]' for c in cols}
dimensions = ['MONTH','AIRLINE','CANCELLED']
key = ['YEAR','MONTH','DAY','AIRLINE','FLIGHT_NUMBER','SCHEDULED_DEPARTURE']
stages, checks = {}, Counter()
before,after = Counter(),Counter()
observed = [Counter(),Counter()]
signatures = [[],[]]
nulls = []
derived = ['ORIGIN_AIRPORT_CLEAN','DESTINATION_AIRPORT_CLEAN','FLIGHT_DATE',
           'SCHEDULED_DEPARTURE_HOUR','DELAY_ELIGIBLE','DELAYED_15']
def read():
    return pd.read_csv(src,dtype=types,chunksize=50000,keep_default_na=False,na_values=[''])

def stage(label,df,old):
    rows,width = df.shape
    acc = stages.setdefault(label,[0,old,0,width])
    assert (old,width)==(acc[1],acc[3])
    acc[0]+=rows
    acc[2]+=rows

def count(df,target):
    target.update(df.groupby(dimensions,observed=True).size().to_dict())

def mark(name,mask):
    checks[name]+=int(mask.sum())

def transform(df):
    stage('Lectura y tipos',df,len(cols))
    assert df[key+ends+['CANCELLED','DIVERTED']].notna().all().all()
    assert df.YEAR.eq(2015).all() and df.AIRLINE.isin(airlines).all()
    assert df.CANCELLED.isin([0,1]).all() and df.DIVERTED.isin([0,1]).all()
    count(df,before)
    oct_mask = df.MONTH.eq(10)
    mark('octubre',oct_mask)
    for j,c in enumerate(ends):
        source = df[c]
        assert source[~oct_mask].isin(ports).all()
        assert source[~oct_mask].str.fullmatch('[A-Z]{3}').all()
        ids = source[oct_mask]
        assert ids.isin(ref.index).all()
        observed[j].update(ids.value_counts().to_dict())
        mapped = source.copy()
        if len(ids):
            mapped.loc[oct_mask] = ids.map(ref.codigo).to_numpy()
        assert mapped.isin(ports).all()
        df[derived[j]] = mapped
        stage(derived[j],df,len(df.columns)-1)
    for bucket,pair in zip(signatures,[ends,derived[:2]]):
        bucket.append(pd.util.hash_pandas_object(df[key+pair],index=False).to_numpy())
    date = pd.to_datetime(df[['YEAR','MONTH','DAY']].astype('int32'))
    assert (date.dt.day_of_week+1==df.DAY_OF_WEEK).all()
    df['FLIGHT_DATE'] = date.astype('date32[pyarrow]')
    stage('FLIGHT_DATE',df,33)
    for c in times:
        v = df[c]
        invalid = v.notna() & ~v.str.fullmatch('([01][0-9]|2[0-3])[0-5][0-9]',na=False)
        mark(c+'_2400',v.eq('2400'))
        mark(c+'_otros_invalidos',invalid & v.fillna('').ne('2400'))
        if c=='SCHEDULED_DEPARTURE':
            assert not invalid.any()
    df['SCHEDULED_DEPARTURE_HOUR'] = df.SCHEDULED_DEPARTURE.str[:2].astype('int8[pyarrow]')
    stage('SCHEDULED_DEPARTURE_HOUR',df,34)
    d = df.DEPARTURE_DELAY
    eligible = df.CANCELLED.eq(0) & d.notna()
    df['DELAY_ELIGIBLE'] = eligible
    stage('DELAY_ELIGIBLE',df,35)
    df['DELAYED_15'] = d.ge(15).where(eligible)
    stage('DELAYED_15',df,36)
    for name,mask in [('cancelados',df.CANCELLED.eq(1)),('evaluables',eligible),
                      ('retrasados',df.DELAYED_15),('adelantos',eligible & d.lt(0)),
                      ('desviados_evaluables',eligible & df.DIVERTED.eq(1)),
                      ('cancelados_con_demora',df.CANCELLED.eq(1)&d.notna()),
                      ('cancelados_umbral',df.CANCELLED.eq(1)&d.ge(15)),
                      ('sin_demora_no_cancelados',df.CANCELLED.eq(0)&d.isna()),
                      ('14_min',eligible & d.eq(14)),('15_min',eligible & d.eq(15)),
                      ('distancia_no_positiva',df.DISTANCE.le(0)),
                      ('extremo_inferior',d.eq(-82)),('extremo_superior',d.eq(1988))]:
        mark(name,mask)
    assert d.dropna().between(-82,1988).all()
    # Comparar el reloj local con los minutos de demora, sin asumir fecha para 2400.
    def minutes(v):
        x = v.astype('Int32')
        return (x//100)*60+x%100
    mismatch = (minutes(df.DEPARTURE_TIME)-minutes(df.SCHEDULED_DEPARTURE)-d.astype('Int32'))%1440 != 0
    mark('reloj_inconsistente',mismatch)
    mark('reloj_inconsistente_2400',mismatch & df.DEPARTURE_TIME.fillna('').eq('2400'))
    for (cancel,divert),g in df.groupby(['CANCELLED','DIVERTED']):
        nulls.append(dict(cancelado=cancel,desviado=divert,filas=len(g),**g.isna().sum().to_dict()))
    return pa.Table.from_pandas(df,preserve_index=False).replace_schema_metadata(None)

reader = iter(read())
first = transform(next(reader))
with pq.ParquetWriter(temp,first.schema,compression='zstd') as writer:
    writer.write_table(first)
    for i,df in enumerate(reader,2):
        writer.write_table(transform(df))
        if i%20==0:
            print('Bloques escritos',i)
assert checks['octubre']==486165
for bucket,c in zip(observed,['Origin','Dest']):
    assert bucket == Counter(ref[c].to_dict())
    checks['ids_'+c] = len(bucket)
for label,parts in zip(['original','homologada'],signatures):
    values = pd.Series(np.concatenate(parts))
    checks['duplicados_'+label] = int(values.duplicated().sum())
    assert not checks['duplicados_'+label]
signatures.clear()

with pq.ParquetFile(temp) as pf:
    assert pf.metadata.num_rows==5819079 and pf.schema_arrow.names==cols+derived
    for i,original in enumerate(read()):
        table = pf.read_row_group(i)
        assert table.select(cols).equals(pa.Table.from_pandas(original,preserve_index=False))
        saved = table.to_pandas(types_mapper=pd.ArrowDtype)
        stage('Relectura Parquet',saved,37)
        count(saved,after)
        for c in ends:
            result = saved[c+'_CLEAN']
            assert result.isin(ports).all()
            oct_mask = saved.MONTH.eq(10)
            assert result[~oct_mask].eq(saved.loc[~oct_mask,c]).all()
            assert np.array_equal(result[oct_mask].to_numpy(),saved.loc[oct_mask,c].map(ref.codigo).to_numpy())
        assert saved.SCHEDULED_DEPARTURE_HOUR.eq(saved.SCHEDULED_DEPARTURE.astype('int32')//100).all()
        dt = pd.to_datetime(saved.FLIGHT_DATE)
        assert dt.dt.year.eq(2015).all() and dt.dt.month.eq(saved.MONTH).all() and dt.dt.day.eq(saved.DAY).all()
        valid = saved.CANCELLED.eq(0)&saved.DEPARTURE_DELAY.notna()
        assert saved[derived[:5]].notna().all().all()
        assert saved.DELAY_ELIGIBLE.eq(valid).all() and saved.DELAYED_15.notna().eq(valid).all()
        assert saved.DELAYED_15[valid].eq(saved.DEPARTURE_DELAY[valid].gt(14)).all()
        if i%25==0:
            print('Bloques verificados',i+1)
assert before==after and sum(before.values())==5819079
assert all(x[0]==x[2]==5819079 for x in stages.values())
assert (checks['cancelados'],checks['evaluables'],checks['retrasados'])==(89884,5729195,1055500)
def save(frame,name):
    frame.to_csv(out/(name+'.csv'),index=False)
save(pd.DataFrame([[k,*v] for k,v in stages.items()],columns=['operacion','filas_antes','columnas_antes','filas_despues','columnas_despues']),'control_operaciones')
save(pd.DataFrame([[*k,before[k],after[k]] for k in sorted(before)],columns=dimensions+['antes','despues']),'conciliacion')
save(pd.DataFrame(nulls).groupby(['cancelado','desviado'],as_index=False).sum(),'faltantes_por_estado')
save(pd.DataFrame(checks.items(),columns=['control','valor']),'validaciones')
temp.replace(clean/'flights.parquet')
print('Verificado',sum(after.values()),len(after),'grupos')
