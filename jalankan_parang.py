"""Uji pada Pulau Parang, Jepara: 338 KK, 75 kWp, iuran Rp10.000 (Naimah dkk., 2020), jatah listrik per rumah.
Parameter lain memakai nilai acuan, tanpa penyetelan. Kenyataan: beroperasi 2014, sebagian besar baterai rusak sejak 2019."""
import numpy as np,pandas as pd
from plus import simp,K,P,cm
print({k:cm.ACUAN[k] for k in cm.ACUAN}); print('KINI',K)
R=[]
b=dict(lfp=False,modular=False,lindung=False,kofin=0,garansi=0)
for pb in (True,False):
    for op in (5e6,3e6,0.):
        x=simp(10e3,dict(**b,pembatas=pb),n=200000,N=338,kwp=75,opex=op);t=x['t'];t=t[t<1e8]
        R.append((pb,op,x['psi'],x['med'],*np.percentile(t,[10,25,75,90]),100*np.mean(x['t']<=5),100*np.mean(x['t']<=7),x['lay']))
T=pd.DataFrame(R,columns=['jatah','opex','runtuh20','median','p10','p25','p75','p90','runtuh_5th','runtuh_7th','layanan']);T.to_csv('hasil/parang.csv',index=False);print(T.round(2).to_string())
Cb,Ce=cm.biaya({**cm.ACUAN,'N':338,'kwp':75},False);print('bank LA juta',Cb/1e6,'elektronika',Ce/1e6,'iuran setahun juta',338*1e4*12/1e6)
G=dict(lfp=True,modular=True,pembatas=True,lindung=True,kofin=0,garansi=24)
for c in (10e3,35e3,40e3,45e3):
    a=simp(c,G,n=100000,N=338,kwp=75);u=simp(c,G,n=100000,N=338,kwp=75,jamin=240,plafon=.75);print(c,round(a['psi'],2),round(u['psi'],2),round(u['luar_juta_desa']),round(20*u['lay']/100,2))
