"""Antarmuka capmanex_plus.c. simp(iuran, rancangan, ...) -> dict hasil."""
import ctypes,hashlib,os,subprocess,tempfile
from pathlib import Path
import numpy as np
import capmanex_model as cm
_H=Path(__file__).resolve().parent; _so=os.path.join(tempfile.gettempdir(),'libplus_'+hashlib.md5((_H/'capmanex_plus.c').read_bytes()).hexdigest()[:8]+'.so')
subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC',str(_H/'capmanex_plus.c'),'-o',_so,'-lm'],check=True)
_L=ctypes.CDLL(_so); _dp=ctypes.POINTER(ctypes.c_double); K,P=cm.KINI,cm.PAKET
D={'kini':K,'paket':P,'kof':{**P,'kofin':.5},'gar':{**P,'garansi':24},'kofgar':{**P,'kofin':.5,'garansi':24}}
def simp(iuran,d,n=100000,desa=1,T=240,seed=11,umpan=1,kof_bln=None,jamin=0,serentak=0,tumbuh=0.,batas=2.,tambah=0,tarif=0,siklus=.5,plafon=1.,syarat=0.,jejak=False,**ub):
    p={**cm.ACUAN,**ub}; Cb,Ce=cm.biaya(p,d['lfp']); Lb,Le=cm.umur(p,d); mb,me=(p['m_bat'],p['m_elek']) if d['modular'] else (1,1)
    q=np.array([iuran,p['N'],Cb,Ce,Lb,Le,p['p_dini'],p['k_dini'],p['k_aus'],p['k0'],p['k_padam'],p['opex'],p['bocor_lindung'] if d['lindung'] else p['bocor_kini'],p['ambang'],p['tunggu'],p['u0'],d['kofin'],d['garansi'],mb,me,p['guncangan'],umpan,T if kof_bln is None else kof_bln,jamin,serentak,tumbuh,batas,tambah,tarif,siklus,plafon,syarat],float)
    t,s,g,l=np.empty(n*desa),np.empty(n*desa),np.empty(n*desa),np.empty(n)
    J=np.empty((n,T//12,2+mb+me),np.float32) if jejak else None
    _L.simc(q.ctypes.data_as(_dp),ctypes.c_long(n),desa,T,ctypes.c_uint64(seed),*[a.ctypes.data_as(_dp) for a in (t,s,l,g)],J.ctypes.data_as(ctypes.POINTER(ctypes.c_float)) if jejak else None)
    r=t<1e8; juta=l*p['N']*T/1e6
    return dict(psi=100*r.mean(),med=float(np.median(t[r])) if r.any() else float('nan'),lay=100*s.mean(),luar_kk=l.mean(),luar_juta_desa=juta.mean(),gelap5=g.mean(),pakai=100*(l>0).mean(),t=t,juta=juta,jejak=J)
