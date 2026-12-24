"""Uji Kartu Sehat PLTS: riwayat iuran Pulau Parang dan jarak penentuan warna 1, 3, 6, 12 bulan.
Program menyalin model ke folder sementara, lalu menambah iuran berjadwal dan jejak bulanan. Model utama tidak diubah."""
import os,shutil,tempfile,sys
W=os.path.join(tempfile.mkdtemp(),'k');shutil.copytree(os.path.dirname(os.path.abspath(__file__)),W);os.chdir(W);sys.path.insert(0,W)
c=open('capmanex_plus.c').read()
for a,b in (("typedef struct{uint64_t s[4];}R;","double JADWAL[600];int PAKAI=0;typedef struct{uint64_t s[4];}R;"),("double net=q[0]*q[1]*k","double net=(PAKAI?JADWAL[t]:q[0])*q[1]*k"),("if(jejak&&K==1&&(t+1)%12==0){float*J=jejak+(i*(T/12)+t/12)*(2+M)","if(jejak&&K==1){float*J=jejak+(i*(long)T+t)*(2+M)")):
    assert c.count(a)==1;c=c.replace(a,b)
open('capmanex_plus.c','w').write(c)
p=open('plus.py').read();a="np.empty((n,T//12,2+mb+me),np.float32)";assert p.count(a)==1;open('plus.py','w').write(p.replace(a,"np.empty((n,T,2+mb+me),np.float32)"))
import numpy as np,pandas as pd,ctypes
import plus
from plus import simp,D,cm,_L
from jalankan_peringatan import pf,A,E,ks
# ---------- A. Parang
b=dict(lfp=False,modular=False,lindung=False,kofin=0,garansi=0)
jd=(ctypes.c_double*600).in_dll(_L,'JADWAL');pk=ctypes.c_int.in_dll(_L,'PAKAI')
def jadwal(f):
    for i in range(600): jd[i]=f(i//12)
pk.value=0;x=simp(10e3,dict(**b,pembatas=True),n=200000,N=338,kwp=75);print('cek lama 10rb',round(x['psi'],2),round(x['med'],2))
for nm,f in (('mulai 2014: 0, 20rb 2015-17, 50rb 2018+',lambda y:0 if y<1 else 20e3 if y<4 else 50e3),('mulai 2014: 10rb, 20rb 2015-17, 50rb 2018+',lambda y:10e3 if y<1 else 20e3 if y<4 else 50e3),('mulai 2015: 20rb 3 th, 50rb',lambda y:20e3 if y<3 else 50e3),('50rb sejak awal',lambda y:50e3)):
    jadwal(f);pk.value=1
    for pb in (True,False):
        for pt in (9,20):
            x=simp(1.,dict(**b,pembatas=pb),n=200000,T=12*pt,N=338,kwp=75);t=x['t'];s=t[t<1e8]
            print(nm,'| jatah',pb,'| horizon',pt,'psi',round(x['psi'],2),'med',round(float(np.median(s)),2),'p25-75',np.percentile(s,[25,75]).round(2),'<=5th',round(100*np.mean(t<=5),1))
# kas sebelum ganti pertama: iuran terkumpul s.d. akhir 2018
pk.value=0
k=.9;tot15_17=338*20e3*36/1e6;tot18_22=338*50e3*60/1e6;print('iuran kotor penuh juta 2015-17',tot15_17,'2018-22',tot18_22,'per th 50rb',338*50e3*12/1e6,'s.d. 2018',tot15_17+338*50e3*12/1e6,'s.d.2019',tot15_17+2*338*50e3*12/1e6)
print('bank juta',cm.biaya({**A,'N':338,'kwp':75},False)[0]/1e6)
# ---------- B. jarak pengisian
def lari(iuran,ranc,idx,seed=5,n=200):
    out=[];sehat=[]
    for i in idx:
        d=E[ks].iloc[i].to_dict();p={**A,**d};x=simp(iuran,D[ranc],n=n,seed=seed+i,jejak=True,**d);J=x['jejak'];t=x['t']
        Cb,Ce=cm.biaya(p,True);U,s,ag=J[:,:,0],J[:,:,1],J[:,:,2:]
        kk=p['k0']*(p['k_padam']+(1-p['k_padam'])*s);masuk=(iuran*p['N']*kk-p['opex'])*.95*24
        keluar=pf(ag[:,:,:10],13.).sum(2)*Cb/10+pf(ag[:,:,10:],10.).sum(2)*Ce/5
        merah=((U+masuk)/keluar)<1
        for j in range(n):
            tc=int(round(t[j]*12))-1 if t[j]<1e8 else None   # indeks bulan runtuh
            r=merah[j]
            if tc is None: sehat.append([i]+[r[g-1::g].mean() for g in (1,3,6,12)]);continue
            row=[i,tc+1]
            for g in (1,3,6,12):
                cek=np.arange(g-1,tc+1,g);lead=0
                for m in cek[::-1]:
                    if r[m]: lead=tc-m
                    else: break
                # peringatan yang sudah berlangsung terus sampai runtuh
                row.append(lead if len(cek) and r[cek[-1]] else -1)
            out.append(row)
    return pd.DataFrame(out,columns=['kondisi','bulan','j1','j3','j6','j12']),pd.DataFrame(sehat,columns=['kondisi','j1','j3','j6','j12'])
for iur,r in ((35000,'gar'),(30000,'gar')):
    T,S=lari(iur,r,range(500,1000));T.to_csv(f'jarak_{iur}_{r}.csv',index=False)
    print('iuran',iur,r,'runtuh',len(T),'bertahan',len(S))
    for g in ('j1','j3','j6','j12'):
        v=T[g].values;print(g,'median bulan sebelum runtuh',np.median(v),'p10',np.percentile(v,10),'>=6bln',round(100*np.mean(v>=6),1),'>=12bln',round(100*np.mean(v>=12),1),'>=3bln',round(100*np.mean(v>=3),1),'tak terdeteksi',round(100*np.mean(v<0),1),'alarm pada desa bertahan',round(100*S[g].mean(),1))
