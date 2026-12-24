
import numpy as np,pandas as pd
from plus import simp,D,P,K
from pathlib import Path
I=dict(jamin=240,plafon=.75);G=D['gar']
print('setara',[round(simp(v,D[k],n=200000)['psi'],3) for k,v in (('paket',35e3),('gar',35e3),('kof',30e3))],round(simp(35e3,G,n=400000,**I)['psi'],3))
x=simp(35e3,G,n=200000,syarat=.8,**I);print('syarat bulan berjalan 80%',x['psi'],x['luar_juta_desa'])
E=pd.read_csv('ketidakpastian.csv');ks=list(E.columns[:17]);dr=E[ks].to_dict('records')
from concurrent.futures import ThreadPoolExecutor
p=ThreadPoolExecutor(2)
q=pd.read_csv('hasil/ketahanan_usulan.csv');ok=(q.k0>=.8).values
g5=np.array(list(p.map(lambda d:simp(35e3,G,n=400,desa=5,**d)['psi'],dr)))
r=np.where(ok,q.isi35_kas5,g5);print('kas5 dgn syarat',100*(r<=10).mean(),'gar kas5',100*(g5<=10).mean())
for lab,u in (('acuan',{}),('inverter eceran US$244',dict(usd_elek=244)),('LFP eceran 170+inverter 244',dict(usd_lfp=170,usd_elek=244)),('batas atas 180/271',dict(usd_lfp=180,usd_elek=271))):
    a=simp(35e3,G,n=100000,**I,**u);b=simp(35e3,G,n=100000,**u);print(lab,'usulan',round(a['psi'],2),round(a['luar_juta_desa']),'tanpa bantuan',round(b['psi'],1))
