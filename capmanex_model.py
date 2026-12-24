"""CapManEx Energi Desa: model risiko stokastik dana penggantian PLTS komunal.
Versi final, 23 Desember 2026. Sumber tiap parameter: Tabel 2 naskah.
Jalankan: python capmanex_model.py   (perlu numpy)

Tiap bulan: (1) komponen bisa gagal karena cacat dini atau aus (risiko bersaing, Weibull);
(2) warga membayar iuran, kepatuhan turun bila layanan turun; (3) biaya operasional dibayar,
sisanya masuk dana cadangan setelah dikurangi kebocoran; (4) unit rusak diganti bila dana cukup.
RUNTUH = layanan < ambang karena unit rusak belum terdanai, >= 6 bulan berturut-turut (tipe Parisian).
"""
import numpy as np
from math import gamma

ACUAN = dict(
    N=400, energi_wh=350., kwp=150., kurs=18426.,          # kasus Batu Bingkung; JISDOR 21-12-2026
    eta_inv=0.90, otonomi=1.0,                             # hari
    usd_la=110., dod_la=0.50, umur_la=4.,                  # ESMAP 2023, Tabel 3.3
    usd_lfp=160., dod_lfp=0.80, umur_lfp=13.,              # titik tengah BNEF 2025 (70) dan ESMAP (250)
    usd_elek=135., umur_elek=10.,                          # US$ per kWp; ESMAP 2022 dan NREL 2018
    logistik=0.20, faktor_lebih=0.50,                      # ongkos kirim/pasang; faktor umur tanpa pembatas beban
    p_dini=0.05, k_dini=0.5, k_aus=3.0,                    # peluang cacat dini 24 bulan; bentuk Weibull
    k0=0.90, k_padam=0.30, opex=5.0e6,                     # kepatuhan; sisa saat padam; opex Muara Enggelam (Rp/bulan)
    bocor_kini=0.30, bocor_lindung=0.05, ambang=0.50, tunggu=6, u0=0.0,
    m_bat=10, m_elek=5, guncangan=0.0)

KINI  = dict(lfp=False, modular=False, pembatas=False, lindung=False, kofin=0.0, garansi=0)
PAKET = dict(lfp=True,  modular=True,  pembatas=True,  lindung=True,  kofin=0.0, garansi=0)

def biaya(p, lfp):
    """Biaya penggantian penuh (Rp): bank baterai, elektronika daya."""
    dod, usd = (p['dod_lfp'], p['usd_lfp']) if lfp else (p['dod_la'], p['usd_la'])
    kwh = p['N']*p['energi_wh']/1000*p['otonomi']/p['eta_inv']/dod
    f = p['kurs']*(1+p['logistik'])
    return kwh*usd*f, p['kwp']*p['usd_elek']*f

def umur(p, d):
    f = 1.0 if d['pembatas'] else p['faktor_lebih']
    return (p['umur_lfp'] if d['lfp'] else p['umur_la'])*f, p['umur_elek']*f

def simulasi(iuran, d, n=50000, seed=1, bulan=240, umpan_balik=True, isi=0.0, **ubah):
    """iuran Rp/KK/bulan; d = rancangan; isi = plafon bantuan pengisi kekurangan kas
    (bagian harga komponen yang boleh ditutup bantuan bila kas kurang). Tiap parameter boleh skalar atau larik sepanjang n."""
    p = {**ACUAN, **ubah}; r = np.random.default_rng(seed)
    v = lambda x: np.broadcast_to(np.asarray(x, float), (n,)).copy()
    Cb, Ce = biaya(p, d['lfp']); Lb, Le = umur(p, d)
    mb, me = (p['m_bat'], p['m_elek']) if d['modular'] else (1, 1)
    M = mb+me; eb = np.arange(M) < mb
    aus = np.where(eb, v(Lb)[:,None], v(Le)[:,None])/gamma(1+1/p['k_aus'])
    dini = (2/(-np.log(1-v(p['p_dini'])))**(1/p['k_dini']))[:,None]
    cb, ce = v(Cb)/mb, v(Ce)/me
    H = lambda a: (a/dini)**p['k_dini'] + (a/aus)**p['k_aus']
    bocor = v(p['bocor_lindung'] if d['lindung'] else p['bocor_kini'])
    k0, kp, opex, N, amb = v(p['k0']), v(p['k_padam']), v(p['opex']), v(p['N']), v(p['ambang'])
    guncang = v(p['guncangan'])/12
    usia = np.zeros((n, M)); hidup = np.ones((n, M), bool); dibeli = np.zeros((n, M), bool)
    gratis = np.zeros((n, M), bool)
    U = v(p['u0']); beruntun = np.zeros(n, int); t_runtuh = np.full(n, np.inf)
    luar = np.zeros(n); keluar = np.zeros(n); layanan = np.zeros((bulan,)); layan_jalur = np.zeros(n)
    phi = d['kofin']; hb, he = cb*(1-phi), ce*(1-phi)
    Hx = H(usia)
    for t in range(bulan):
        usia = np.where(dibeli, 0., usia); hidup |= dibeli; Hx = np.where(dibeli, 0., Hx)
        dibeli[:] = False
        H1 = H(usia+1/12)
        gagal = hidup & (r.random((n, M)) < -np.expm1(Hx-H1))
        if guncang.any():
            petir = r.random(n) < guncang
            gagal |= hidup & petir[:,None] & ~eb
        gratis = np.where(gagal, usia*12 < d['garansi']-1e-9, gratis)
        hidup &= ~gagal; usia = usia+1/12; Hx = H1
        s = np.minimum(hidup[:,:mb].mean(1), hidup[:,mb:].mean(1))
        k = k0*(kp+(1-kp)*s) if umpan_balik else k0
        net = iuran*N*k-opex
        U = np.maximum(0, U+np.where(net > 0, net*(1-bocor), net))
        rusak = ~hidup; klaim = rusak & gratis
        dibeli |= klaim                                      # garansi: pabrikan menanggung
        for idx, h, c in ((slice(mb, M), he, ce), (slice(0, mb), hb, cb)):
            q = rusak[:,idx] & ~klaim[:,idx]
            m = np.minimum(q.sum(1), np.floor(U/h+1e-9)).astype(int)
            pilih = q & (np.cumsum(q, 1) <= m[:,None])
            dibeli[:,idx] |= pilih; U = U-m*h; keluar += m*h; luar += m*(c-h)
            if isi > 0:                                      # satu unit lagi bila kas menutup >= (1-isi) harga
                sisa = q & ~pilih; bisa = sisa.any(1) & (U >= h*(1-isi)-1e-6)
                satu = sisa & (np.cumsum(sisa, 1) == 1) & bisa[:,None]
                dibeli[:,idx] |= satu; luar += np.where(bisa, c-U, 0); keluar += np.where(bisa, U, 0)
                U = np.where(bisa, 0, U)
        tak_terdanai = (rusak & ~dibeli).any(1)
        beruntun = np.where((s < amb) & tak_terdanai, beruntun+1, 0)
        t_runtuh = np.where(np.isinf(t_runtuh) & (beruntun >= p['tunggu']), (t+1)/12, t_runtuh)
        layanan[t] = s.mean(); layan_jalur += s/bulan
    run = np.isfinite(t_runtuh)
    return dict(psi=run.mean(), se=np.sqrt(run.mean()*(1-run.mean())/n), t=t_runtuh, runtuh=run,
                median=np.median(t_runtuh[run]) if run.any() else np.nan, layanan=layan_jalur.mean(),
                layanan_t=layanan, luar_kk=(luar/bulan/v(p['N'])).mean(), keluar=keluar, saldo=U)

def iuran_rata(d, **ubah):
    """Iuran 'rata-rata': biaya/umur harapan, tanpa memperhitungkan risiko."""
    p = {**ACUAN, **ubah}; Cb, Ce = biaya(p, d['lfp']); Lb, Le = umur(p, d)
    bocor = p['bocor_lindung'] if d['lindung'] else p['bocor_kini']
    return ((Cb/Lb+Ce/Le)/12*(1-d['kofin'])/(1-bocor)+p['opex'])/(p['N']*p['k0'])

def iuran_solven(d, target=0.10, lo=8000., hi=400000., n=20000, seed=7, **ubah):
    """Iuran terendah dengan peluang runtuh 20 tahun <= target (bagi dua, bilangan acak sama)."""
    while hi-lo > 100:
        mid = (lo+hi)/2
        if simulasi(mid, d, n=n, seed=seed, **ubah)['psi'] <= target: hi = mid
        else: lo = mid
    return hi

def verifikasi_cl(theta=0.2, u=(0,1,2,5,10), n=200000, klaim=1500, seed=3):
    """Cramer-Lundberg klaim eksponensial (rata-rata 1): simulasi vs rumus pasti."""
    r = np.random.default_rng(seed); S = np.zeros(n); mx = np.zeros(n)
    for _ in range(klaim):
        S += r.exponential(1., n)-(1+theta)*r.exponential(1., n); np.maximum(mx, S, out=mx)
    return [(x, (mx > x).mean(), np.exp(-theta*x/(1+theta))/(1+theta)) for x in u]

if __name__ == '__main__':
    for u, s, e in verifikasi_cl(): print(f'CL u={u}: simulasi {100*s:.2f}% rumus {100*e:.2f}%')
    for nama, d, c in [('Praktik saat ini', KINI, 25000), ('Paket', PAKET, 25000)]:
        x = simulasi(c, d); print(nama, c, f"{100*x['psi']:.1f}%")
