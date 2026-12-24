"""Uji peringatan dini tanpa sensor: Rasio Kecukupan Kas (RKK).
RKK = (saldo kas + iuran bersih 24 bulan) / biaya penggantian yang diharapkan 24 bulan ke depan.
Data yang dipakai hanya yang dimiliki desa: saldo, iuran, kepatuhan, biaya operasional, harga penawaran, tanggal pasang tiap unit.
Umur komponen sebenarnya di tiap kondisi TIDAK diketahui pengelola: rumus memakai umur acuan (LFP 13 th, elektronika 10 th).
1.000 kondisi desa; ambang dipilih pada 500 kondisi pertama, diuji pada 500 kondisi lain."""
import numpy as np,pandas as pd
from math import gamma
from plus import simp,D,cm
A=cm.ACUAN;H=24;NP=200
E=pd.read_csv('ketidakpastian.csv');ks=list(E.columns[:17])
def pf(age,L):
    a0=np.maximum(age,24)/12;a1=(age+H)/12;eD=2/(-np.log(1-A['p_dini']))**2;eA=L/gamma(1+1/3)
    h=lambda x:(x/eD)**.5+(x/eA)**3
    return np.where(age<0,1.,np.where(a1>a0,-np.expm1(h(a0)-h(a1)),0.))
def rekam(iuran,rancangan,seed=5):
    out=[]
    for i,d in enumerate(E[ks].to_dict('records')):
        p={**A,**d};x=simp(iuran,D[rancangan],n=NP,seed=seed+i,jejak=True,**d);J=x['jejak'];t=x['t']
        Cb,Ce=cm.biaya(p,True)
        for y in range(1,19):
            ok=t>y; 
            if not ok.any(): continue
            Z=J[ok,y-1];U,s,ag=Z[:,0],Z[:,1],Z[:,2:]
            k=p['k0']*(p['k_padam']+(1-p['k_padam'])*s)
            masuk=(iuran*p['N']*k-p['opex'])*.95*H
            keluar=pf(ag[:,:10],13.).sum(1)*Cb/10+pf(ag[:,10:],10.).sum(1)*Ce/5
            out.append(np.c_[np.full(ok.sum(),i),np.full(ok.sum(),y),(U+masuk)/keluar,U,s,ag.mean(1),k,(t[ok]<=y+2)])
    return pd.DataFrame(np.vstack(out),columns=['kondisi','tahun','rkk','saldo','layanan','usia','kepatuhan','runtuh'])
def auc(s,y):
    r=pd.Series(s).rank().values;n1=y.sum();n0=len(y)-n1;return (r[y>0].sum()-n1*(n1+1)/2)/(n1*n0)
if __name__=='__main__':
    B=[]
    for c,r in ((35000,'gar'),(35000,'paket'),(30000,'gar')):
        T=rekam(c,r);T['penuh']=T.layanan>=.999
        la,uj=T[T.kondisi<500],T[T.kondisi>=500]
        y=la.runtuh.values;g=np.arange(.2,6,.05)
        J=[((la.rkk<a)&(y>0)).sum()/y.sum()-((la.rkk<a)&(y==0)).sum()/(y==0).sum() for a in g];amb=g[int(np.argmax(J))]
        for nm,q in (('semua',uj),('listrik masih menyala penuh',uj[uj.penuh])):
            yy=q.runtuh.values;w=(q.rkk<amb).values
            B.append(dict(iuran=c,rancangan=r,sampel=nm,n=len(q),dasar=100*yy.mean(),ambang=amb,auc_rkk=auc(-q.rkk,yy),auc_saldo=auc(-q.saldo,yy),auc_kepatuhan=auc(-q.kepatuhan,yy),auc_usia=auc(q.usia,yy),terdeteksi=100*(w&(yy>0)).sum()/yy.sum(),alarm_palsu=100*(w&(yy==0)).sum()/(yy==0).sum(),tepat=100*yy[w].mean(),runtuh_bila_aman=100*yy[~w].mean(),
              sens_ambang1=100*((q.rkk<1)&(yy>0)).sum()/yy.sum(),palsu_ambang1=100*((q.rkk<1)&(yy==0)).sum()/(yy==0).sum()))
        if c==35000 and r=='gar':
            e=[0,.5,1,1.5,2,3,1e9];uj=uj.assign(kel=pd.cut(uj.rkk.clip(lower=0),e,right=False));print(uj.groupby('kel',observed=False).runtuh.agg(['mean','size']))
            uj.groupby('kel',observed=False).runtuh.agg(['mean','size']).to_csv('hasil/peringatan_kelompok.csv')
    B=pd.DataFrame(B);B.to_csv('hasil/peringatan_dini.csv',index=False);print(B.round(3).T.to_string())
