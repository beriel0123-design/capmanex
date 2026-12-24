"""Percobaan tambahan: bentuk bantuan, kas bersama antardesa, ketahanan, pertumbuhan pemakaian, dampak keluarga.
Perlu numpy, pandas, gcc. Pakai: python jalankan_tambahan.py   (sekitar 10 menit pada 2 inti)"""
import sys, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H))
import capmanex_model as cm
from plus import simp,D,P,K
O=H/'hasil'; O.mkdir(exist_ok=True); pool=ThreadPoolExecutor(os.cpu_count()); pm=lambda f,x:list(pool.map(f,x))
G=D['gar']; ISI=dict(jamin=240,plafon=.75)
def simpan(nm,rows,cols): t=pd.DataFrame(rows,columns=cols); t.to_csv(O/nm,index=False); print('\n'+nm); print(t.round(3).to_string(index=False),flush=True); return t
A=('psi','lay','luar_juta_desa','luar_kk','pakai')
g=lambda x,ks=A:[float(x[k]) for k in ks]
# 0. pemeriksaan silang program C dan Python
r=[]
for c in (30e3,35e3):
    a=simp(c,G,n=400000,**ISI); b=cm.simulasi(c,G,n=100000,seed=21,isi=.75); r.append((c,a['psi'],a['luar_juta_desa'],100*b['psi'],100*b['se'],b['luar_kk']*400*240/1e6))
simpan('cek_silang_isi.csv',r,['iuran','C_runtuh','C_bantuan_juta','Py_runtuh','Py_galat_baku','Py_bantuan_juta'])
# 1. bentuk bantuan
n=200000
B=[(30e3,'Tanpa bantuan',G,{}),(30e3,'Kopembiayaan rata 50% selama 20 tahun',D['kofgar'],{}),(30e3,'Kopembiayaan rata 50% selama 10 tahun',D['kofgar'],dict(kof_bln=120)),(30e3,'Modal awal kas Rp200 juta',G,dict(u0=200e6)),
 (30e3,'Pengisi kekurangan, plafon 50%',G,dict(jamin=240,plafon=.5)),(30e3,'Pengisi kekurangan, plafon 75%',G,ISI),(30e3,'Penjaminan penuh',G,dict(jamin=240)),
 (35e3,'Tanpa bantuan',G,{}),(35e3,'Pengisi kekurangan, plafon 75%',G,ISI)]
simpan('bentuk_bantuan.csv',[(c,nm,*g(simp(c,d,n=n,**k))) for c,nm,d,k in B],['iuran','bentuk','runtuh_pct','layanan_pct','bantuan_juta_per_desa_20th','bantuan_rp_kk_bln','jalur_memakai_pct'])
# 2. kas bersama
S=[('garansi saja',35e3,G,{}),('garansi saja',32.5e3,G,{}),('pengisi kekurangan 75%',30e3,G,ISI),('pengisi kekurangan 75%',27.5e3,G,ISI)]
simpan('kas_bersama.csv',[(nm,c,gc,s,k,*g(simp(c,d,n=100000//k,desa=k,guncangan=gc,serentak=s,**kw),A[:3])) for nm,c,d,kw in S for gc,s in ((0.,0),(.05,0),(.05,1)) for k in (1,5,10)],['rancangan','iuran','petir_per_tahun','serentak','desa','runtuh_pct','layanan_pct','bantuan_juta'])
# 3. sensitivitas rancangan usulan
R=dict(usd_lfp=(70,250),umur_lfp=(8,15),usd_elek=(80,300),umur_elek=(8,15),logistik=(.1,.5),p_dini=(.02,.10),k0=(.7,1.),k_padam=(.1,.6),opex=(3e6,7e6),bocor_lindung=(0,.10),otonomi=(1,2),kurs=(16500,20000),k_aus=(2,5),guncangan=(0,.05))
simpan('sensitivitas_usulan.csv',[(k,a,b,*g(simp(35e3,G,n=100000,**ISI,**{k:a}),('psi','luar_juta_desa')),*g(simp(35e3,G,n=100000,**ISI,**{k:b}),('psi','luar_juta_desa'))) for k,(a,b) in R.items()],['parameter','rendah','tinggi','runtuh_rendah','bantuan_rendah','runtuh_tinggi','bantuan_tinggi'])
# 4. dampak keluarga
simpan('dampak_keluarga.csv',[(nm,c,20*x['lay']/100,x['gelap5'],x['psi']) for nm,c,x in (('praktik saat ini',25e3,simp(25e3,K,n=n)),('usulan',35e3,simp(35e3,G,n=n,**ISI)))],['rancangan','iuran','tahun_menyala_dari_20','bulan_padam_5th_pertama','runtuh_pct'])
# 5. pertumbuhan pemakaian
simpan('pertumbuhan.csv',[(gr,'ditambah, iuran tetap' if not tr else 'ditambah, tarif pemakaian',*g(simp(35e3,G,n=100000,tumbuh=gr,tambah=1,tarif=tr,**ISI),A[:3])) for gr in (.02,.05) for tr in (0,1)],['pertumbuhan','kapasitas_dan_tarif','runtuh_pct','layanan_pct','bantuan_juta'])
# 6. skala desa: iuran terendah dengan runtuh <=10%
KOF75={**P,'kofin':.75,'garansi':24}
def solven(kw,N,G=G):
    lo,hi=5e3,2e5; u=dict(N=N,kwp=150*N/400,opex=min(5e6,35e3*N))
    while hi-lo>50:
        m=(lo+hi)/2; lo,hi=(lo,m) if simp(m,G,n=10000,**kw,**u)['psi']<=10 else (m,hi)
    return hi
rs=[]
for N in (100,200,400):
    a=solven({},N); b=solven(ISI,N); c=solven({},N,KOF75); u=dict(N=N,kwp=150*N/400,opex=min(5e6,35e3*N)); rs.append((N,a,b,simp(b,G,n=20000,**ISI,**u)['luar_juta_desa'],c,simp(c,KOF75,n=20000,**u)['luar_juta_desa']))
simpan('skala_desa_tambahan.csv',rs,['KK','garansi','garansi_isi75','bantuan_isi75_juta','kopemb75_garansi','bantuan_kopemb75_juta'])
# 6b. emisi dan biaya nasional
x=simp(35e3,G,n=400000,**ISI); y=simp(25e3,K,n=n); MWh=400*.35*365/1000; b=x['luar_juta_desa']
simpan('emisi_nasional.csv',[(MWh,MWh*.8*20*(x['lay']-y['lay'])/100,b,b/20,5758*b/20/1000,5758*b/20/1e6/10.3*100)],['MWh_per_tahun','tCO2_20th','bantuan_juta_20th','bantuan_juta_per_th','nasional_miliar_per_th','persen_anggaran_lisdes'])
# 7. dua desa nyata, parameter acuan tanpa penyetelan
rr=[('Buhung Pitue',*g(simp(20e3,K,n=n,N=400,kwp=100),('psi','med','lay')))]
for md in (False,True):
    d=dict(lfp=False,modular=md,pembatas=True,lindung=True,kofin=0,garansi=0); rr.append((f'Muara Enggelam modular={md} (8 th)',*g(simp(100e3,d,n=n,T=96,N=160,kwp=42),('psi','med','lay'))))
simpan('dua_desa.csv',rr,['desa','runtuh_pct','median_th','layanan_pct'])
# 8. ketahanan pada 1.000 kondisi desa (set parameter sama dengan ketidakpastian.csv)
E=pd.read_csv(H/'ketidakpastian.csv'); ks=list(E.columns[:17]); dr=E[ks].to_dict('records'); Q=E[ks].copy()
for nm,c,k,kw in (('gar35',35e3,1,{}),('isi30',30e3,1,ISI),('isi35',35e3,1,ISI),('isi30_kas5',30e3,5,ISI),('isi35_kas5',35e3,5,ISI)):
    r=pm(lambda d:simp(c,G,n=2000//k,desa=k,**kw,**d),dr); Q[nm]=[x['psi'] for x in r]; Q[nm+'_bantuan']=[x['luar_juta_desa'] for x in r]
Q.to_csv(O/'ketahanan_usulan.csv',index=False)
simpan('ketahanan_ringkas.csv',[(c,100*(Q[c]<=10).mean(),*np.percentile(Q[c+'_bantuan'],[5,50,95])) for c in ('gar35','isi30','isi35','isi30_kas5','isi35_kas5')],['rancangan','pangsa_aman_pct','bantuan_p5','bantuan_p50','bantuan_p95'])
