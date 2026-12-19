"""Gráficos de 2015 desde los seis CSV del análisis. Ejecutar sin -O."""
from pathlib import Path
import os
import sys
os.environ['MPLCONFIGDIR'] = str(Path(sys.prefix)/'mpl-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
from PIL import Image

if not __debug__:
    raise RuntimeError('Ejecutar sin -O para validar las figuras.')
root = Path(__file__).resolve().parents[1]
out = root/'outputs/visualizaciones'
out.mkdir(exist_ok=True, parents=True)
def read(name):
    return pd.read_csv(root/'outputs/analisis'/f'{name}.csv',engine='pyarrow')

base = read('estadisticas_generales').set_index('poblacion').loc['evaluables']
air = read('analisis_aerolineas')
hours = read('analisis_horarios').sort_values('hora').reset_index(drop=True)
ports = read('analisis_aeropuertos')
cross = read('analisis_aeropuerto_horario')
sensitivity = read('sensibilidad_aeropuertos')
rate = 'tasa_retrasos_pct'
national = float(base[rate])
assert np.isclose(national,100*base.retrasados/base.evaluables)
for t in [air,hours,ports,cross]:
    for field in ['programados','evaluables','retrasados','cancelados']:
        assert t[field].sum()==base[field]
    np.testing.assert_allclose(t[rate],100*t.retrasados/t.evaluables.replace(0,np.nan),equal_nan=True)
assert len(air)==air.aerolinea.nunique()==14 and hours.hora.tolist()==list(range(24))
minimum = 5000
def ranked(t,code):
    return t.sort_values([rate,'evaluables',code],ascending=[False,False,True])
air = ranked(air,'aerolinea')
eligible = ports[ports.evaluables>=minimum]
top = ranked(eligible,'origen').head(10)
scenario = sensitivity[sensitivity.minimo_evaluables==minimum].sort_values('puesto')
assert top.origen.tolist()==scenario.origen.tolist()
assert scenario.aeropuertos_incluidos.eq(len(eligible)).all()
assert scenario.evaluables_incluidos.eq(eligible.evaluables.sum()).all()
np.testing.assert_allclose(top[rate],scenario[rate])
np.testing.assert_allclose(scenario.cobertura_pct,100*eligible.evaluables.sum()/base.evaluables)
navy,teal,muted,orange,grid = '#102f48','#007c80','#435f72','#b64816','#dce6ea'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':navy,
    'axes.labelcolor':navy,'xtick.color':muted,'ytick.color':navy,'axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
    'xtick.major.size':0,'ytick.major.size':0,'figure.facecolor':'white'})

def number(x):
    return f'{x:,.0f}'.replace(',','.')
def pct(x,dec=2):
    return f'{x:.{dec}f}'.replace('.',',')+' %'

def page(i,title,subtitle,size=(15,9)):
    fig=plt.figure(figsize=size)
    fig.text(.04,.947,f'{i:02}    /    PUNTUALIDAD DE SALIDAS      •      EE. UU.   2015',color=teal,weight='bold',fontsize=12)
    fig.text(.04,.885,title,weight='bold',fontsize=23)
    fig.text(.04,.84,subtitle,fontsize=13,color=muted)
    fig.text(.04,.032,'Fuente: Bureau of Transportation Statistics (BTS), vía Kaggle   ·   Vuelos domésticos de 2015',color=muted,fontsize=10)
    fig.text(.96,.032,'Retraso: salida con 15 min o más de demora',ha='right',fontsize=10,color=muted)
    return fig

def save(fig,name):
    path=out/f'{name}.png'
    fig.savefig(path,dpi=300)
    with Image.open(path) as png:
        assert png.size==tuple((fig.get_size_inches()*300).astype(int))
        assert all(abs(d-300)<.01 for d in png.info['dpi'])
        print(path.name,png.size,png.info['dpi'])
        png.verify()
    plt.close(fig)

def reference(ax,horizontal=False):
    draw=ax.axhline if horizontal else ax.axvline
    line=draw(national,color=orange,ls=(0,(4,3)),lw=2,zorder=4)
    np.testing.assert_allclose(line.get_ydata() if horizontal else line.get_xdata(),national)
    ax.legend([line],[f'Tasa nacional   {pct(national)}'],loc='lower right',
              bbox_to_anchor=(1,1.005),borderaxespad=0,frameon=False,labelcolor=orange,fontsize=12)

def bars(df,airport=False):
    if airport:
        fig=page(3,'Aeropuertos con mayor tasa de retrasos de salida',
                 f'Diez primeras posiciones entre {len(eligible)} aeropuertos con al menos {number(minimum)} vuelos evaluables.')
        labels=df.origen+'   '+df.aeropuerto
        left=.405
    else:
        fig=page(1,'Tasa de retrasos de salida por aerolínea',
                 f'{len(df)} aerolíneas   ·   {number(base.evaluables)} vuelos evaluables en todo el país.')
        labels=df.aerolinea+'   '+df.nombre
        left=.293
    ax=fig.add_axes([left,.15,.853-left,.625])
    ax.set_axisbelow(True)
    ax.grid(axis='x',color=grid)
    y=np.arange(len(df))
    bars=ax.barh(y,df[rate],height=.62,color=teal)
    ax.set_yticks(y,labels,fontsize=11.3 if airport else 12)
    ax.tick_params(axis='y',pad=10)
    ax.set_ylim(len(df)-.45,-.55)
    ax.set_xlim(0,np.ceil(df[rate].max()*1.19/5)*5)
    ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.set_xlabel('Vuelos retrasados sobre evaluables (%)',labelpad=12)
    for x,msg in [(.04,'AEROPUERTO DE ORIGEN' if airport else 'AEROLÍNEA'),(.96,'EVALUABLES')]:
        fig.text(x,.795,msg,ha='left' if x<.5 else 'right',weight='bold',fontsize=10,color=muted)
    for j,(v,n) in enumerate(zip(df[rate],df.evaluables)):
        inside = v < national and v+3.8 > national
        ax.text(v-.35 if inside else v+.35,j,pct(v),va='center',weight='bold',fontsize=11,
                color='white' if inside else navy,ha='right' if inside else 'left',zorder=5)
        ax.text((.96-left)/(.853-left),j,number(n),ha='right',va='center',transform=ax.get_yaxis_transform(),fontsize=12)
    reference(ax)
    np.testing.assert_allclose([p.get_width() for p in bars],df[rate])
    save(fig,'03_retrasos_aeropuertos' if airport else '01_retrasos_aerolineas')

bars(air)
fig=page(2,'Tasa de retrasos por hora programada de salida',
         'Hora local del aeropuerto de origen. Cada punto reúne las salidas programadas durante esa hora.')
ax=fig.add_axes([.083,.16,.87,.61])
ax.set_axisbelow(True)
ax.grid(axis='y',color=grid)
ax.set_xlim(-.5,23.5)
ax.set_ylim(0,np.ceil((hours[rate].max()+5)/5)*5)
ax.set_xticks(hours.hora,[f'{h:02}' for h in hours.hora])
ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
ax.set_xlabel('Hora local programada de salida (h)',labelpad=13)
ax.set_ylabel('Vuelos retrasados sobre evaluables (%)',labelpad=15)
line,=ax.plot(hours.hora,hours[rate],color=teal,marker='o',lw=3,ms=8,mec='white')
np.testing.assert_allclose(line.get_xydata(),hours[['hora',rate]])
reference(ax,True)
for j,label in [(hours[rate].idxmin(),'Mínimo'),(hours[rate].idxmax(),'Máximo')]:
    h,v=int(hours.hora[j]),hours[rate][j]
    ax.scatter(h,v,s=125,color=navy,zorder=5)
    ax.annotate(f'{label}   {h:02}:00  ·  {pct(v)}',(h,v),xytext=(0,18 if label=='Máximo' else -32),
                textcoords='offset points',ha='center',weight='bold',fontsize=12)
save(fig,'02_retrasos_horarios')
bars(top,True)

large=ports.nlargest(10,'evaluables').set_index('origen')
def matrix(col):
    return cross.pivot(index='origen',columns='hora',values=col).reindex(index=large.index,columns=range(24))
n=matrix('evaluables')
z=matrix(rate)
assert z.isna().equals(n.fillna(0).eq(0))
np.testing.assert_allclose(n.sum(axis=1),large.evaluables)
np.testing.assert_allclose(matrix('retrasados').sum(axis=1),large.retrasados)
print('Sin base',z.isna().sum().sum())
print(n.stack().loc[lambda s:s>0].nsmallest(5))
fig=page(4,'Retrasos por aeropuerto y hora programada de salida',
         'Diez aeropuertos con más vuelos evaluables, en orden de volumen. Cada celda muestra la tasa y, debajo, los vuelos evaluables.',
         size=(19,10))
ax=fig.add_axes([.115,.232,.85,.545])
cmap=LinearSegmentedColormap.from_list('oceano',[(0,'#ecf7f6'),(.15,'#a2dfd4'),(.24,'#319496'),(.28,'#076f79'),(.42,'#114660'),(1,'#08182f')])
cmap.set_bad('#e2e5ea')
im=ax.imshow(z.to_numpy(dtype=float),aspect='auto',interpolation='nearest',cmap=cmap,vmin=0,vmax=100)
np.testing.assert_allclose(im.get_array().filled(np.nan),z.to_numpy(dtype=float),equal_nan=True)
ax.set_xticks(range(24),[f'{h:02}' for h in range(24)])
ax.set_yticks(range(len(large)),[f'{code}   {city}' for code,city in large.ciudad.items()],fontsize=11)
ax.set_xticks(np.arange(25)-.5,minor=True)
ax.set_yticks(np.arange(len(large)+1)-.5,minor=True)
ax.tick_params(which='minor',length=0)
ax.grid(which='minor',color='white',linewidth=1.4)
ax.tick_params(pad=8)
ax.set_xlabel('Hora local programada de salida en el aeropuerto de origen (h)',labelpad=9)
fig.text(.04,.793,'ORIGEN',weight='bold',fontsize=11)
for j,row in enumerate(z.to_numpy()):
    for h,v in enumerate(row):
        if pd.isna(v):
            ax.text(h,j,'—',ha='center',va='center',color=muted)
        else:
            color='white' if v>=25.5 else '#01131f'
            ax.text(h,j-.15,pct(v,1).replace(' ',''),color=color,ha='center',va='center',fontsize=10,weight='bold')
            ax.text(h,j+.18,number(n.iloc[j,h]),color=color,ha='center',va='center',fontsize=9.5)
cb=fig.colorbar(im,cax=fig.add_axes([.115,.095,.47,.018]),orientation='horizontal',
                ticks=range(0,101,10),format=PercentFormatter(100,decimals=0))
cb.outline.set_visible(False)
fig.text(.115,.125,'Tasa de retrasos sobre vuelos evaluables (%)',fontsize=11,weight='bold')
fig.text(.65,.095,'  —  ',bbox=dict(fc='#e2e5ea',ec='none'),ha='center')
fig.text(.67,.095,'Sin vuelos evaluables',fontsize=12)
fig.text(.04,.056,'Las tasas calculadas sobre un número reducido de vuelos deben interpretarse con cautela.',
         fontsize=11,weight='bold',color=navy)
save(fig,'04_retrasos_aeropuerto_horario')
