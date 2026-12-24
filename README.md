# CapManEx Energi Desa

**Apakah PLTS sebuah desa akan bertahan 20 tahun, dan apa yang harus dibeli ketika komponennya rusak?**

### [Buka aplikasinya](https://beriel0123-design.github.io/capmanex/)

Aplikasi berjalan di peramban ponsel atau laptop, tanpa login dan tanpa memasang apa pun.

![Halaman depan](halaman-depan.png)

*Foto: baterai dan panel PLTS Pulau Ende, NTT, oleh Selisik ([2019](https://commons.wikimedia.org/wiki/Special:Redirect/page/108530362), [2021](https://commons.wikimedia.org/wiki/Special:Redirect/page/108529677)), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.id); panel surya di Oksibil, Papua, oleh [Kementerian ESDM](https://commons.wikimedia.org/wiki/Special:Redirect/page/110999596), domain publik. Melalui Wikimedia Commons, dipotong.*

## Masalahnya

Banyak PLTS desa berhenti bukan karena kekurangan matahari, melainkan karena tidak ada uang ketika baterai atau *inverter* rusak. Aplikasi ini memperlakukan kas desa seperti dana asuransi: iuran adalah premi, sedangkan kerusakan komponen adalah klaim yang datang tanpa jadwal.

## Yang bisa dilakukan

Halaman depan menyediakan dua pilihan: mengenal PLTS komunal lebih dulu, atau langsung menghitung dalam empat langkah.

| Langkah | Hasilnya |
|---|---|
| 1. Uji kelayakan | Peluang layanan runtuh dalam 20 tahun, iuran terendah yang aman, saran perbaikan, dan jadwal biaya |
| 2. Kesehatan kas | Status merah, kuning, atau hijau untuk 24 bulan ke depan, tanpa sensor |
| 3. Daftar belanja | Barang, jumlah, harga, urutan pembelian, dan pesan WhatsApp untuk pemasok |
| 4. Panduan kerja | Urutan penggantian yang aman dan sumber harga |

**[Kartu Sehat PLTS](kartu-sehat-plts.pdf)** adalah versi kertasnya: operator mencatat tiap bulan, pengelola menentukan warna tiap 3 bulan, dan teknisi memeriksa tiap semester.

Hasil uji dapat dicetak sebagai berita acara satu halaman, disalin sebagai ringkasan musyawarah, atau dibagikan sebagai tautan.

![Uji kelayakan](uji-kas.png)

![Daftar belanja penggantian](daftar-belanja.png)

![Kenali PLTS komunal](kenali-plts.png)

## Contoh desa yang tersedia

| Desa | Peran dalam naskah |
|---|---|
| Batu Bingkung, Selayar | Kasus acuan untuk menyusun model |
| Buhung Pitue, Pulau Parang, dan Muara Enggelam | Uji model terhadap kejadian nyata |

Saldo, usia, dan kerusakan alat pada langkah 2 dan 3 untuk desa-desa tersebut adalah ilustrasi.

## Cara memakai

1. Pilih desa contoh, atau pilih **Isi data desa baru**.
2. Geser jumlah keluarga dan iuran, lalu nyalakan paket perlindungan.
3. Rancangan lulus bila peluang runtuhnya paling banyak 10%. Bila belum, ikuti saran perbaikannya.
4. Lanjutkan ke kesehatan kas dan daftar belanja.
5. Cetak berita acaranya untuk musyawarah desa.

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
| `kartu-sehat-plts.pdf` | Kartu pemantauan siap cetak, halaman 1 kosong dan halaman 2 contoh isian |
| `halaman-depan.png`, `kenali-plts.png`, `uji-kas.png`, `daftar-belanja.png` | Tangkapan layar |

Untuk menjalankan ulang simulasi, siapkan Python 3, `numpy`, `pandas`, dan `gcc`, lalu dari folder utama repositori:

```bash
python jalankan_eksperimen.py   # hasil utama
python jalankan_tambahan.py     # hasil tambahan
python jalankan_harga.py        # pengaruh harga toko dan rencana ganti
python jalankan_parang.py       # uji Pulau Parang
python jalankan_peringatan.py   # uji peringatan dini
python jalankan_kartu.py          # uji kartu dan riwayat iuran Pulau Parang
node cek_aplikasi.js            # pencocokan aplikasi dengan program utama
```

## Batasannya

- Umur komponen, peluang cacat, dan perilaku membayar masih memakai asumsi yang perlu diganti data lapangan.
- Aplikasi belum diuji oleh pengelola PLTS.
- Inflasi dan bunga simpanan tidak dihitung.
- Daftar belanja adalah perkiraan awal. Ukuran akhir dan pekerjaan listrik harus ditangani tenaga bersertifikat.

## Pengembang

Muhammad Beriel Ghaisan Azzaka, Universitas Gadjah Mada. Dikembangkan untuk naskah finalis NECSC, Green Impact Festival 2026.
