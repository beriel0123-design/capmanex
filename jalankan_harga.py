"""Dampak harga pasar dan rencana penggantian 20 tahun (400 KK, paket + garansi)."""
import numpy as np,pandas as pd
from math import gamma
from plus import simp,D,cm
A=cm.ACUAN;G=D['gar'];I=dict(jamin=240,plafon=.75);k=A['kurs']
lfp=16.8e6/4.8/k; elk=np.array([48e6,54e6,60e6])*10/150/k   # Cubebatt 48 V 100 Ah Rp16,8 juta; 10 unit hibrida 12 kW 3 fase untuk 150 kWp
print('LFP eceran US$/kWh',lfp,'elektronika US$/kWp',elk)
R=[]
for nm,u in (('acuan',{}),('elektronika harga pasar tengah',dict(usd_elek=elk[1])),('LFP pasar',dict(usd_lfp=lfp)),('keduanya tengah',dict(usd_lfp=lfp,usd_elek=elk[1])),('keduanya atas',dict(usd_lfp=lfp,usd_elek=elk[2]))):
    for c in (35e3,40e3,45e3):
        a,b=simp(c,G,n=200000,**u),simp(c,G,n=200000,**I,**u);Cb,Ce=cm.biaya({**A,**u},True)
        R.append((nm,c,Cb/1e6,Ce/1e6,a['psi'],b['psi'],b['luar_juta_desa']))
T=pd.DataFrame(R,columns=['harga','iuran','bank_juta','elektronika_juta','tanpa_bantuan','usulan','bantuan_juta']);T.to_csv('hasil/harga_pasar.csv',index=False);print(T.round(2).to_string())
# rencana ganti: proses pembaruan, dana selalu tersedia
r=np.random.default_rng(3);n=200000;Cb,Ce=cm.biaya(A,True);out=[]
def umur(L,m):
    eD=2/(-np.log(1-A['p_dini']))**2;eA=L/gamma(1+1/3);return np.minimum(eD*r.exponential(1,m)**2,eA*r.exponential(1,m)**(1/3))
for nm,L,c,m in (('modul baterai',13.,Cb/10,10),('unit elektronika',10.,Ce/5,5)):
    t=np.zeros(n);bayar=np.zeros(n);gar=np.zeros(n);H=np.zeros(20)
    for j in range(60):
        x=umur(L,n);t=t+x;hid=t<20
        if not hid.any():break
        w=x<2;gar+=hid&w;bayar+=hid&~w;np.add.at(H,np.floor(t[hid&~w]).astype(int),1)
    H=H/n*m;out.append((nm,L,c/1e6,m,m*bayar.mean(),m*gar.mean(),m*bayar.mean()*c/1e6,*H));
    z=umur(L,n);print(nm,'umur p10,50,90',np.percentile(z,[10,50,90]))
Q=pd.DataFrame(out,columns=['komponen','umur','harga_juta','unit','dibayar_20th','garansi_20th','biaya_20th_juta']+[f'th{i+1}' for i in range(20)]);Q.to_csv('hasil/rencana_ganti.csv',index=False);print(Q.round(2).T.to_string())
b=Q.set_index('komponen');y=[b.loc['modul baterai',f'th{i+1}']*Cb/1e7+b.loc['unit elektronika',f'th{i+1}']*Ce/5e6 for i in range(20)];print('juta per th',np.round(y,1));print('per 5 th',[round(sum(y[i:i+5])) for i in range(0,20,5)])
s=(Cb/6.5+Ce/5-Cb/13-Ce/10)/1e6;print('hemat pembatas juta/th',s,'balik modal th',400*.95/s)
