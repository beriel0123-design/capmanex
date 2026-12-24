"""Menjalankan ulang seluruh eksperimen CapManEx Energi Desa.
Perlu: python3, numpy, pandas, gcc.  Pakai: python jalankan_eksperimen.py [skala]
skala=1 (bawaan) sama dengan hasil yang dilaporkan, sekitar 15 menit; 0.02 untuk uji cepat."""
import ctypes, itertools, math, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent))
import capmanex_model as cm
Z=float(sys.argv[1]) if len(sys.argv)>1 else 1.0; H=Path(__file__).resolve().parent; O=H/'hasil_ulang'; O.mkdir(exist_ok=True)
subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC',str(H/'capmanex_core.c'),'-o',str(H/'libcapmanex.so'),'-lm'],check=True)
lib=ctypes.CDLL(str(H/'libcapmanex.so')); dp=ctypes.POINTER(ctypes.c_double); K,P=cm.KINI,cm.PAKET
D={'kini':K,'paket':P,'kof':{**P,'kofin':.5},'gar':{**P,'garansi':24},'kofgar':{**P,'kofin':.5,'garansi':24}}
def simc(iuran,d,n=100000,desa=1,T=240,seed=11,umpan=1,**ub):
    n=max(200,int(n*Z)); p={**cm.ACUAN,**ub}; Cb,Ce=cm.biaya(p,d['lfp']); Lb,Le=cm.umur(p,d)
    mb,me=(p['m_bat'],p['m_elek']) if d['modular'] else (1,1)
    q=np.array([iuran,p['N'],Cb,Ce,Lb,Le,p['p_dini'],p['k_dini'],p['k_aus'],p['k0'],p['k_padam'],p['opex'],p['bocor_lindung'] if d['lindung'] else p['bocor_kini'],p['ambang'],p['tunggu'],p['u0'],d['kofin'],d['garansi'],mb,me,p['guncangan'],umpan],float)
    t,s,l=np.empty(n*desa),np.empty(n*desa),np.empty(n)
    lib.simc(q.ctypes.data_as(dp),ctypes.c_long(n),desa,T,ctypes.c_uint64(seed),t.ctypes.data_as(dp),s.ctypes.data_as(dp),l.ctypes.data_as(dp))
    r=t<1e8; return dict(psi=100*r.mean(),med=np.median(t[r]) if r.any() else np.nan,lay=100*s.mean(),luar=l.mean())
def solven(d,n=20000,lo=5e3,hi=5e5,**ub):
    while hi-lo>50:
        m=(lo+hi)/2; lo,hi=(lo,m) if simc(m,d,n=n,**ub)['psi']<=10 else (m,hi)
    return hi
def simpan(nama,baris,kolom): t=pd.DataFrame(baris,columns=kolom); t.to_csv(O/nama,index=False); print('\n'+nama); print(t.round(2).to_string(index=False)); return t

from concurrent.futures import ThreadPoolExecutor
import os; pool=ThreadPoolExecutor(os.cpu_count()); pm=lambda f,x:list(pool.map(f,x))
print('Verifikasi Cramer-Lundberg'); [print(u,round(100*s,2),round(100*e,2)) for u,s,e in cm.verifikasi_cl(n=max(2000,int(200000*Z)))]
for nm,k,c in [('paket','paket',35e3),('kof','kof',30e3)]: x=cm.simulasi(c,D[k],n=max(2000,int(50000*Z))); print('cek silang Python',nm,round(100*x['psi'],2),'+-',round(100*x['se'],2),'| C',round(simc(c,D[k],n=200000)['psi'],2))
# 1. Uji pada dua desa nyata (tanpa penyetelan)
a=simc(20e3,K,n=100000,N=400,kwp=100); print('Buhung Pitue: runtuh',a['psi'],'median',a['med'])
for m in (False,True):
    d=dict(lfp=False,modular=m,pembatas=True,lindung=True,kofin=0,garansi=0); e=simc(100e3,d,n=100000,T=96,N=160,kwp=42,k0=.86); print('Muara Enggelam modular',m,'runtuh dalam 8 th',e['psi'],'layanan',e['lay'])
# 2. Skenario
sk=[('Praktik saat ini','kini',25e3),('Praktik saat ini','kini',60e3),('Paket teknis dan tata kelola','paket',25e3),('Paket teknis dan tata kelola','paket',35e3),('Paket + garansi 24 bulan','gar',35e3),('Paket + kopembiayaan 50%','kof',30e3),('Paket + kopembiayaan 50% + garansi','kofgar',30e3)]
simpan('skenario.csv',[(a,c,*simc(c,D[k],n=200000).values(),simc(c,D[k],n=200000,ambang=.8)['psi']) for a,k,c in sk],['skenario','iuran','runtuh_pct','median_th','layanan_pct','bantuan_rp_kk','runtuh_ambang80'])
print('kof30 tanpa umpan balik',simc(30e3,D['kof'],n=200000,umpan=0)['psi'],'paket35 tanpa umpan balik',simc(35e3,P,n=200000,umpan=0)['psi'],'| 40 th kofgar30',simc(30e3,D['kofgar'],T=480)['psi'],'kof30',simc(30e3,D['kof'],T=480)['psi'])
print('iuran rata',{k:round(cm.iuran_rata(D[k])) for k in D},'solven',{k:round(solven(D[k])) for k in D},'biaya',cm.biaya(cm.ACUAN,False),cm.biaya(cm.ACUAN,True))
simpan('kurva_iuran.csv',[(k,c,simc(c,D[k],n=40000)['psi']) for k in ('kini','paket','gar','kof','kofgar') for c in range(15000,60001,2500)],['rancangan','iuran','runtuh_pct'])
# 3. Sumbangan tuas (Shapley, 64 kombinasi, iuran Rp30.000)
L=['lfp','modular','pembatas','lindung','kofin','garansi']; on=dict(lfp=True,modular=True,pembatas=True,lindung=True,kofin=.5,garansi=24)
cb=list(itertools.product([0,1],repeat=6)); V=dict(zip(cb,pm(lambda b:simc(30e3,{l:(on[l] if z else K[l]) for l,z in zip(L,b)},n=20000)['psi'],cb)))
def shap(j):
    f=[i for i in range(6) if i!=j]; tot=0
    for r in range(6):
        for S in itertools.combinations(f,r):
            b=[int(i in S) for i in range(6)]; c=b.copy(); c[j]=1; tot+=math.factorial(r)*math.factorial(5-r)/720*(V[tuple(b)]-V[tuple(c)])
    return tot
simpan('kontribusi_tuas.csv',[(l,shap(j),V[tuple(int(i==j) for i in range(6))],V[tuple(int(i!=j) for i in range(6))]) for j,l in enumerate(L)],['tuas','penurunan_poin','runtuh_hanya_tuas_ini','runtuh_semua_kecuali_ini'])
# 4. Sensitivitas dan ketidakpastian
R=dict(usd_lfp=(70,250),umur_lfp=(8,15),usd_elek=(80,300),umur_elek=(8,15),logistik=(.1,.5),p_dini=(.02,.10),k0=(.7,1.),k_padam=(.1,.6),opex=(3e6,7e6),bocor_lindung=(0,.10),otonomi=(1,2),kurs=(16500,20000),k_aus=(2,5),guncangan=(0,.05))
simpan('sensitivitas.csv',[(k,a,b,simc(30e3,D['kofgar'],n=40000,**{k:a})['psi'],simc(30e3,D['kofgar'],n=40000,**{k:b})['psi']) for k,(a,b) in R.items()],['parameter','rendah','tinggi','runtuh_rendah','runtuh_tinggi'])
def u(N): return dict(N=N,kwp=150*N/400,opex=min(5e6,35e3*N))
simpan('skala_desa.csv',[(N,*pm(lambda k:solven(D[k],n=10000,**u(N)),('paket','kof','kofgar'))) for N in (60,100,200,400)],['KK','paket','kopemb50','kopemb50_garansi'])
simpan('dana_bersama.csv',[(k,c,simc(c,D['kof'],n=100000//k,desa=k)['psi']) for k in (1,2,5,10,20) for c in (22.5e3,25e3,27.5e3,30e3)],['desa','iuran','runtuh_pct'])
RR={**R,'umur_la':(3,5),'usd_la':(80,150),'faktor_lebih':(.3,.8),'bocor_kini':(.1,.5)}; RR.pop('guncangan'); ks=list(RR); nd=max(20,int(1000*Z)); g=np.random.default_rng(2026)
U=np.stack([(g.permutation(nd)+g.random(nd))/nd for _ in ks],1); draw=[{k:RR[k][0]+U[i,j]*(RR[k][1]-RR[k][0]) for j,k in enumerate(ks)} for i in range(nd)]
E=pd.DataFrame(draw); n0=len(ks); SC=[('kini60','kini',60e3),('paket25','paket',25e3),('paket35','paket',35e3),('gar35','gar',35e3),('kof30','kof',30e3),('kofgar30','kofgar',30e3),('kofgar35','kofgar',35e3)]
for nm,k,c in SC:
    r=pm(lambda d:simc(c,D[k],n=2000,**d),draw); E[nm]=[x['psi'] for x in r]
    if nm=='kofgar30': gap=[x['luar'] for x in r]
q=E.iloc[:,n0:]; print(q.quantile([.05,.25,.5,.75,.95]).round(1).to_string()); print('pangsa <=10%:',(q<=10).mean().round(3).to_dict()); E['bantuan_kofgar30']=gap; print('bantuan kofgar30',np.percentile(gap,[5,50,95]).round(0))
E.to_csv(O/'ketidakpastian.csv',index=False)
sv=pd.DataFrame({k:pm(lambda d:solven(D[k],n=2000,**d),draw[:max(20,int(300*Z))]) for k in ('paket','kofgar')}); sv.to_csv(O/'iuran_solven.csv',index=False); print('iuran solven persentil',sv.quantile([.05,.25,.5,.75,.9,.95]).round(0).to_string())
simpan('porsi_kopembiayaan.csv',[(f,simc(30e3,{**P,'kofin':f,'garansi':24},n=40000)['psi'],100*np.mean([x['psi']<=10 for x in pm(lambda d:simc(30e3,{**P,'kofin':f,'garansi':24},n=1000,**d),draw[:max(20,int(400*Z))])])) for f in (0,.25,.5,.75)],['porsi','runtuh_acuan','pangsa_set_aman'])
x=simc(30e3,D['kofgar'],n=200000); y=simc(25e3,K,n=200000); MWh=400*.35*365/1000; print('MWh/th',MWh,'emisi 0,8 t/MWh',MWh*.8,'selisih 20 th tCO2',MWh*.8*20*(x['lay']-y['lay'])/100,'bantuan per desa/th juta',x['luar']*400*12/1e6)
