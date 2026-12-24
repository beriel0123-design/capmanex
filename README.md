# CapManEx Energi Desa

**Apakah PLTS sebuah desa akan bertahan 20 tahun, dan apa yang harus dibeli ketika komponennya rusak?**

### [Buka aplikasinya](https://beriel0123-design.github.io/capmanex/)

Aplikasi berjalan di peramban ponsel atau laptop, tanpa login dan tanpa memasang apa pun.

![Halaman uji kas desa](uji-kas.png)

## Masalahnya

Banyak PLTS desa berhenti bukan karena kekurangan matahari, melainkan karena tidak ada uang ketika baterai atau *inverter* rusak. Aplikasi ini memperlakukan kas desa seperti dana asuransi: iuran adalah premi, sedangkan kerusakan komponen adalah klaim yang datang tanpa jadwal.

## Yang bisa dilakukan

| Bagian | Hasilnya |
|---|---|
| Uji kas | Peluang layanan runtuh dalam 20 tahun dan iuran terendah yang aman |
| Jadwal biaya | Perkiraan biaya penggantian setiap tahun |
| Peringatan dini | Lampu merah, kuning, atau hijau dari buku kas, tanpa sensor |
| Daftar belanja | Barang yang harus diganti sekarang, jumlah, syarat, harga, dan urutan saat kas terbatas |
| Permintaan penawaran | Teks siap salin, kirim lewat WhatsApp, atau cetak |

![Daftar belanja penggantian](daftar-belanja.png)

## Cara memakai

1. Pilih contoh desa, atau isi jumlah keluarga, iuran, dan kapasitas panel.
2. Baca peluang runtuhnya. Rancangan lulus bila angkanya paling banyak 10%.
3. Di **Peringatan dini**, isi saldo kas, usia, dan jumlah komponen yang rusak.
4. Di **Daftar belanja**, isi hasil pemeriksaan teknisi.
5. Kirim permintaan penawaran ke minimal dua pemasok, lalu masukkan harga aslinya.

## Harga yang dipakai

| Barang | Harga | Sumber |
|---|---|---|
| Baterai LFP 48 V 100 Ah | Rp16,8 juta per modul | [Cubebatt](https://www.cubebatt.com/produk/baterai-lifepo4-48v-100ah-wallmount/), dibuka 24 Desember 2026 |
| *Inverter* hibrida tiga fase 8–12 kW | Rp28–60 juta per unit | [Juragan Listrik](https://juraganlistrik.id/en/blog/deye-vs-growatt-vs-luxpower-hybrid-inverters-en), 24 Mei 2026 |
| Pembatas energi harian | Rp950.000 per unit | [Sumber Jaya Surabaya](https://www.sumberjayasurabaya.com/product/energy-limiter-pln-solar-cell-terpusat-kwh-limiter-7329378), 21 Februari 2025 |

Harga *inverter* belum termasuk PPN. Merek disebut sebagai pembanding harga, bukan anjuran membeli.

## Isi repositori

| Lokasi | Isi |
|---|---|
| `index.html` | Seluruh aplikasi dalam satu berkas |
| `capmanex_plus.c`, `capmanex_model.py`, `plus.py` | Inti model simulasi |
| `jalankan_*.py`, `cek.py`, `cek_aplikasi.js` | Program untuk menjalankan dan memeriksa hasil |
| `ketidakpastian.csv`, `hasil/` | Data uji dan keluaran simulasi |
| `uji-kas.png`, `daftar-belanja.png` | Tangkapan layar |

Untuk menjalankan ulang simulasi, siapkan Python 3, `numpy`, `pandas`, dan `gcc`, lalu dari folder utama repositori:

```bash
python jalankan_eksperimen.py   # hasil utama
python jalankan_tambahan.py     # hasil tambahan
python jalankan_harga.py        # pengaruh harga toko dan rencana ganti
python jalankan_parang.py       # uji Pulau Parang
python jalankan_peringatan.py   # uji peringatan dini
node cek_aplikasi.js            # pencocokan aplikasi dengan program utama
```

## Batasannya

- Umur komponen, peluang cacat, dan perilaku membayar masih memakai asumsi yang perlu diganti data lapangan.
- Aplikasi belum diuji oleh pengelola PLTS.
- Inflasi dan bunga simpanan tidak dihitung.
- Daftar belanja adalah perkiraan awal. Ukuran akhir dan pekerjaan listrik harus ditangani tenaga bersertifikat.

## Pengembang

Muhammad Beriel Ghaisan Azzaka, Universitas Gadjah Mada. Dikembangkan untuk naskah finalis NECSC, Green Impact Festival 2026.
