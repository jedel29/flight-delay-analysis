"""Validación de octubre de 2015 en memoria. No altera ni exporta vuelos."""
from pathlib import Path
import hashlib
import zipfile
import pandas as pd

root = Path(__file__).resolve().parents[1]
raw = root / 'data/raw'
path = raw/'bts_2015_10.zip'
with path.open('rb') as f:
    print(path.stat().st_size, hashlib.file_digest(f,'sha256').hexdigest())
keys = ['DAY','AIRLINE','FLIGHT_NUMBER','SCHEDULED_DEPARTURE','DISTANCE']
ends = ['ORIGIN_AIRPORT','DESTINATION_AIRPORT']
fields = ['DayofMonth','Reporting_Airline','Flight_Number_Reporting_Airline','CRSDepTime',
          'Distance','OriginAirportID','DestAirportID']
with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    with z.open(next(n for n in z.namelist() if n.endswith('.csv'))) as f:
        b = pd.read_csv(f,usecols=fields+['FlightDate','Origin','Dest'],dtype='str')
b = b.rename(columns=dict(zip(fields,keys+ends)))
b['DISTANCE'] = pd.to_numeric(b.DISTANCE)
dates = pd.to_datetime(b.FlightDate)
assert dates.dt.strftime('%Y-%m').eq('2015-10').all() and dates.dt.day.eq(b.DAY.astype(int)).all()
print(len(b),dates.min(),dates.max(),dates.nunique(),b.isna().sum().sum(),b.duplicated(keys,False).sum())
chunks = pd.read_csv(raw/'flights.csv',usecols=keys+ends+['YEAR','MONTH'],dtype='str',chunksize=60000)
k = pd.concat([c.loc[c.YEAR.eq('2015') & c.MONTH.eq('10'),keys+ends] for c in chunks],ignore_index=True)
print(len(k),k.isna().sum().sum(),k.duplicated(keys,False).sum())
k['DISTANCE'] = pd.to_numeric(k.DISTANCE)
print('filas en claves repetidas sin distancia',k.duplicated(keys[:-1],False).sum(),b.duplicated(keys[:-1],False).sum())
joined = k.merge(b,on=keys,how='outer',indicator=True,validate='one_to_one')
print(joined._merge.value_counts())
for c in ends:
    assert joined[c+'_x'].eq(joined[c+'_y']).all()
for col in [*ends,None]:
    on = keys + ([col] if col else ends)
    left = k.groupby(on,dropna=False).size()
    right = b.groupby(on,dropna=False).size()
    common = pd.concat([left,right],axis=1).fillna(0).min(axis=1).sum()
    print(col,common,len(left),len(right))
pairs = pd.concat([b[[col,alpha,'FlightDate']].rename(columns={col:'id',alpha:'codigo'})
                   for col,alpha in zip(ends,['Origin','Dest'])],ignore_index=True)
p = pairs.groupby(['id','codigo']).FlightDate.agg(['min','max','nunique']).reset_index()
catalog = pd.read_csv(raw/'airports.csv').IATA_CODE
print('pares, ids, letras, fuera',len(p),p.id.nunique(),p.codigo.nunique(),p.loc[~p.codigo.isin(catalog)])
print('rango días',p['nunique'].min(),p['nunique'].max())
possible = p.groupby('id').codigo.nunique()
mapping = p.loc[p.id.map(possible).eq(1)].set_index('id').codigo
valid = []
for col in ends+['union']:
    ids = pd.concat([k[c] for c in ends]) if col=='union' else k[col]
    options = ids.map(possible).fillna(0)
    valid.append(options.eq(1))
    print(col,ids.nunique(),ids[options.eq(1)].nunique(),options.eq(1).sum(),ids[options.ne(1)].unique())
print('ambos', (valid[0]&valid[1]).sum())
assert mapping.index.is_unique and p.codigo.is_unique
assert mapping.str.fullmatch('[A-Z]{3}').all()
assert common==len(k)==len(b)==486165
for col,alpha in zip(ends,['Origin','Dest']):
    assert b[col].map(mapping).eq(b[alpha]).all()
    p[alpha] = p.id.map(k[col].value_counts()).fillna(0).astype(int)
print(p.head().to_string(index=False),p[p.Origin*p.Dest==0].to_string(index=False))
p.to_csv(root/'outputs/exploracion/equivalencias_bts_2015_10.csv',index=False)
