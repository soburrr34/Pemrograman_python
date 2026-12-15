# Pertemuan 10 - Pemrosesan File (CSV, JSON, Logging & FileManager)

Direktori ini berisi implementasi lengkap tugas praktikum **Pertemuan 10** untuk mata kuliah **Pemrograman Python**.

## 👤 Identitas Mahasiswa
- **Nama**  : Sobur
- **NIM**   : 20241320046
- **Prodi** : Teknik Informatika / Sistem Informasi

---

## 📋 Daftar Soal & Berkas Implementasi

| No | Berkas | Deskripsi Topik |
| :---: | :--- | :--- |
| **1** | [`soal1_gaji_karyawan_csv.py`](soal1_gaji_karyawan_csv.py) | Membaca data karyawan (`NIP`, `Nama`, `Jabatan`, `Gaji`) menggunakan `csv.DictReader`, validasi nilai gaji, serta menghitung dan menampilkan rata-rata gaji per jabatan. |
| **2** | [`soal2_konfigurasi_json.py`](soal2_konfigurasi_json.py) | Membaca konfigurasi sistem JSON, memodifikasi nilai konfigurasi, menyimpan ulang ke file, serta menangani `FileNotFoundError` dan `json.JSONDecodeError`. |
| **3** | [`soal3_convert_csv_to_json.py`](soal3_convert_csv_to_json.py) | Implementasi fungsi `convert_csv_to_json()` yang memetakan header CSV menjadi key dan tiap baris data menjadi dictionary dalam list JSON. |
| **4** | [`soal4_daily_logger.py`](soal4_daily_logger.py) | Sistem logging aktivitas ke file dengan format `[timestamp] [LEVEL] pesan` dan rotasi otomatis file log baru setiap hari berdasarkan tanggal (`DailyRotatingFileHandler`). |
| **5** | [`soal5_gabung_mahasiswa_nilai.py`](soal5_gabung_mahasiswa_nilai.py) | Membaca dan memvalidasi dua file CSV (`mahasiswa.csv` dan `nilai_mahasiswa.csv`), menggabungkan berdasarkan `NIM`, menghitung rata-rata nilai & IPK, lalu menyimpan hasilnya ke JSON. |
| **6** | [`soal6_file_manager.py`](soal6_file_manager.py) | Implementasi kelas `FileManager` berbasis `pathlib` dengan metode `read_csv()`, `write_csv()`, `read_json()`, `write_json()`, `backup()`, dan `restore()` beserta atomic write & proteksi path. |

---

## ⚡ Cara Menjalankan

Masuk ke direktori `pertemuan_10`, lalu jalankan masing-masing skrip:

```powershell
cd pertemuan_10

# 1. Soal 1 - Rata-rata gaji karyawan per jabatan (CSV)
python soal1_gaji_karyawan_csv.py

# 2. Soal 2 - Baca, modifikasi, dan error handling konfigurasi JSON
python soal2_konfigurasi_json.py

# 3. Soal 3 - Konversi CSV ke JSON
python soal3_convert_csv_to_json.py

# 4. Soal 4 - Logging harian berdasarkan tanggal
python soal4_daily_logger.py

# 5. Soal 5 - Penggabungan data mahasiswa & nilai (CSV -> JSON)
python soal5_gabung_mahasiswa_nilai.py

# 6. Soal 6 - Kelas utilitas FileManager
python soal6_file_manager.py
```
