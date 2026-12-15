# Pertemuan 11 - Analisis Data & Visualisasi (NumPy, Pandas, Matplotlib, Seaborn)

Direktori ini berisi implementasi lengkap tugas praktikum **Pertemuan 11** untuk mata kuliah **Pemrograman Python**.

## 👤 Identitas Mahasiswa
- **Nama**  : Sobur
- **NIM**   : 20241320046
- **Prodi** : Teknik Informatika / Sistem Informasi

---

## 📋 Daftar Soal & Berkas Implementasi

| No | Berkas | Deskripsi Topik |
| :---: | :--- | :--- |
| **1** | [`soal1_simulasi_nilai.py`](soal1_simulasi_nilai.py) | Simulasi 10.000 nilai ujian distribusi normal (`mean=75`, `std=10`) dengan NumPy, perhitungan persentase grade A/B/C/D, dan visualisasi histogram Matplotlib. |
| **2** | [`soal2_analisis_karyawan.py`](soal2_analisis_karyawan.py) | Analisis DataFrame Pandas 50 karyawan (`NIP`, `Nama`, `Departemen`, `Gaji`, `Tahun_Masuk`): rata-rata gaji per departemen, top earner, distribusi masa kerja, serta visualisasi bar plot & box plot Seaborn. |
| **3** | [`soal3_analisis_penjualan.py`](soal3_analisis_penjualan.py) | Fungsi `analisis_data(csv_path)` untuk pembersihan missing values & duplikat, perhitungan pendapatan per bulan dan kategori produk, serta dashboard visualisasi 2x2. |
| **4** | [`soal4_ipk_mahasiswa.py`](soal4_ipk_mahasiswa.py) | Merge `data_mahasiswa.csv` dan `data_nilai.csv`, perhitungan IPK berbobot sama, identifikasi Top-10 mahasiswa, serta visualisasi distribusi IPK per prodi menggunakan Seaborn. |
| **5** | [`soal5_analisis_timeseries.py`](soal5_analisis_timeseries.py) | Analisis time-series transaksi harian (`Tanggal`, `Jumlah_Transaksi`, `Total_Nilai`), resampling mingguan (`W`) dan bulanan (`ME`), moving average 7-hari, serta line plot dengan confidence interval 95%. |
| **6** | [`soal6_generate_report.py`](soal6_generate_report.py) | Fungsi pipeline lengkap `generate_report(data_path, output_dir)`: baca data, cleaning, analisis deskriptif/korelasi/grouping, ekspor visual (heatmap, pairplot, barplot), error handling, dan `summary_report.txt`. |

---

## ⚡ Cara Menjalankan

Masuk ke direktori `pertemuan_11`, lalu jalankan masing-masing skrip:

```powershell
cd pertemuan_11

# 1. Soal 1 - Simulasi 10.000 nilai ujian & histogram
python soal1_simulasi_nilai.py

# 2. Soal 2 - Analisis 50 karyawan (Bar Plot & Box Plot)
python soal2_analisis_karyawan.py

# 3. Soal 3 - Pembersihan data & Dashboard Penjualan 2x2
python soal3_analisis_penjualan.py

# 4. Soal 4 - Merge data mahasiswa & nilai, Top-10 & Distribusi IPK
python soal4_ipk_mahasiswa.py

# 5. Soal 5 - Analisis Time-Series, Resampling & Confidence Interval
python soal5_analisis_timeseries.py

# 6. Soal 6 - Pipeline Laporan Otomatis generate_report()
python soal6_generate_report.py
```

Seluruh grafik hasil visualisasi dan ringkasan laporan tersimpan otomatis di dalam folder `output/`.
