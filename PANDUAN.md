# Panduan reproduksi

Eksperimen eksploratif TLKM.JK (Bagian 4-B) menggunakan sktime 0.40.1. Perbandingan tujuh saham (Bagian 4-D) menggunakan sktime 0.36.0. Keduanya menggunakan scikit-learn 1.4.2. Untuk memeriksa hasil arsip dan menjalankan perbandingan tujuh saham, ikuti versi dalam `requirements.txt`.

Buka terminal di folder yang berisi reproduce.py. Untuk membuat lingkungan terpisah di Windows dengan Python 3.9, jalankan perintah berikut dari PowerShell.

~~~powershell
py -3.9 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py verify
.\.venv\Scripts\python.exe reproduce.py rebuild
~~~

Setelah pustaka tersedia, kedua pemeriksaan dapat berjalan tanpa internet. Setiap proses membuat folder tersendiri di runs. Keluaran acuan tetap di output. Untuk membaca hasil tanpa memasang Python, buka [tabel per saham](output/tables/panel.csv), [ringkasan](output/tables/summary.csv) dan [kalibrasi](output/tables/calibration.csv).

## Cara membaca hasil

- ACC adalah proporsi klasifikasi benar. UF adalah rata-rata bagian jendela yang digunakan. UF lebih kecil berarti keputusan lebih awal.
- Kolom metode dalam panel.csv memuat kerugian keputusan. Nilai lebih kecil lebih baik pada bobot waktu 0,10.
- Kelas 1 berarti harga penutupan tetap atau naik. Kelas 0 berarti turun. ECE mengukur selisih probabilitas dan frekuensi teramati. Brier score mengukur rata-rata kuadrat kesalahan probabilitas.
- Perbandingan Raw dengan CALIMERA menggunakan α yang sama. Interval kepercayaan selisih kerugian mencakup nol.
- Studi TLKM lama memakai kembali jendela evaluasi. Audit menghitung ulang statistik dari arsip. Pelatihan ulang hanya tersedia untuk studi tujuh saham.

## Pelatihan ulang

Siapkan 14 berkas JSON lokal dari sumber yang boleh digunakan. Lihat [protokol](METHODS.md). Program tidak mengunduh data. Pelatihan berhenti jika berkas kurang atau data berbeda dari arsip penelitian. Jalankan perintah berikut dengan menyesuaikan lokasi folder.

~~~powershell
.\.venv\Scripts\python.exe reproduce.py train --data "D:\private\quotes"
~~~

Bila sidik data tidak cocok, proses berhenti sebelum pelatihan. Jangan masukkan data mentah atau folder runs ke arsip publik. Untuk melihat hasil secara interaktif, buka Explore.ipynb di Jupyter dengan kernel yang memiliki pustaka pada requirements.txt.
