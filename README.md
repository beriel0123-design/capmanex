# CapManEx Energi Desa

**Apakah PLTS sebuah desa akan bertahan 20 tahun, dan apa yang harus dibeli ketika komponennya rusak?**

### [Buka aplikasinya](https://beriel0123-design.github.io/capmanex/)

Aplikasi berjalan di peramban ponsel atau laptop, tanpa login dan tanpa memasang apa pun.

![Halaman depan aplikasi](uji-kas.png)

## Masalahnya

Banyak PLTS desa berhenti bukan karena kekurangan matahari, melainkan karena tidak ada uang ketika baterai atau *inverter* rusak. Aplikasi ini memperlakukan kas desa seperti dana asuransi: iuran adalah premi, sedangkan kerusakan komponen adalah klaim yang datang tanpa jadwal.

## Yang bisa dilakukan

Aplikasi dirancang untuk pengelola PLTS yang belum tentu memahami istilah teknis. Isinya sepuluh pertanyaan sehari-hari, satu pada setiap layar, dengan gambar dan petunjuk tempat mencari jawabannya.

| Bagian | Hasilnya |
|---|---|
| Periksa kas | Lampu merah, kuning, atau hijau untuk kas 24 bulan ke depan |
| Langkah berikutnya | Tindakan berurutan, termasuk iuran terendah yang aman |
| Daftar belanja | Barang, jumlah, harga, kekurangan dana, dan pesan WhatsApp untuk toko |
| Coba perbaikan | Perbandingan sebelum dan sesudah iuran atau cara kelola diubah |
| Bagian teknisi | Peluang runtuh, RKK, jadwal biaya, pilihan *inverter*, dan sumber data |

![Hasil pemeriksaan](hasil-periksa.png)

![Daftar belanja penggantian](daftar-belanja.png)

## Cara memakai

1. Tekan **Mulai periksa**, atau **Lihat contoh desa** untuk mencoba tanpa mengisi apa pun.
2. Jawab sepuluh pertanyaan. Bila tersedia, tekan **Saya tidak tahu** untuk memakai angka perkiraan.
3. Baca warna hasilnya dan kerjakan langkah nomor satu lebih dulu.
4. Kirim daftar belanja ke minimal dua toko.
5. Bila ada teknisi, buka **Untuk teknisi dan pendamping**, lalu masukkan hasil ukur dan harga penawaran.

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
| `uji-kas.png`, `hasil-periksa.png`, `daftar-belanja.png` | Tangkapan layar |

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
