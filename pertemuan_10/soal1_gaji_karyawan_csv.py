"""
Soal 1 - Hitung Rata-Rata Gaji per Jabatan dari File CSV
========================================================
Program untuk membaca data karyawan (NIP, Nama, Jabatan, Gaji) dari file CSV
menggunakan ``csv.DictReader``, kemudian menghitung dan menampilkan rata-rata
gaji untuk masing-masing jabatan beserta ringkasan statistiknya.
"""

import csv
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

KOLOM_WAJIB = {"NIP", "Nama", "Jabatan", "Gaji"}


def baca_data_karyawan(csv_path: Path) -> List[Dict[str, Any]]:
    """Membaca data karyawan dari file CSV menggunakan ``csv.DictReader``.

    Args:
        csv_path: Path menuju file CSV data karyawan.

    Returns:
        List berisi dictionary data karyawan yang sudah divalidasi.

    Raises:
        FileNotFoundError: Jika file CSV tidak ditemukan.
        csv.Error: Jika format CSV rusak atau header kosong.
        ValueError: Jika kolom wajib tidak lengkap atau nilai gaji tidak valid.
    """
    if not csv_path.exists():
        raise FileNotFoundError(f"File CSV tidak ditemukan: '{csv_path}'")

    daftar_karyawan: List[Dict[str, Any]] = []

    with csv_path.open(mode="r", encoding="utf-8", newline="") as file_csv:
        reader = csv.DictReader(file_csv)

        if reader.fieldnames is None:
            raise csv.Error("File CSV kosong atau tidak memiliki baris header.")

        header_bersih = [col.strip() for col in reader.fieldnames if col is not None]
        reader.fieldnames = header_bersih

        if not KOLOM_WAJIB.issubset(set(header_bersih)):
            kolom_hilang = sorted(KOLOM_WAJIB - set(header_bersih))
            raise ValueError(
                f"Header CSV tidak lengkap. Kolom wajib tidak ditemukan: {kolom_hilang}"
            )

        for nomor_baris, row in enumerate(reader, start=2):
            nip = (row.get("NIP") or "").strip()
            nama = (row.get("Nama") or "").strip()
            jabatan = (row.get("Jabatan") or "").strip()
            raw_gaji = (row.get("Gaji") or "").strip()

            if not nip or not nama or not jabatan:
                raise ValueError(
                    f"Baris {nomor_baris}: NIP, Nama, dan Jabatan tidak boleh kosong."
                )

            try:
                gaji = float(raw_gaji)
            except ValueError as err:
                raise ValueError(
                    f"Baris {nomor_baris}: Gaji '{raw_gaji}' bukan angka valid."
                ) from err

            if gaji < 0:
                raise ValueError(
                    f"Baris {nomor_baris}: Gaji tidak boleh bernilai negatif ({gaji})."
                )

            daftar_karyawan.append(
                {
                    "NIP": nip,
                    "Nama": nama,
                    "Jabatan": jabatan,
                    "Gaji": gaji,
                }
            )

    if not daftar_karyawan:
        raise ValueError("File CSV tidak memiliki baris data karyawan.")

    return daftar_karyawan


def hitung_rata_rata_gaji_per_jabatan(
    daftar_karyawan: List[Dict[str, Any]],
) -> Dict[str, Dict[str, float]]:
    """Menghitung statistik dan rata-rata gaji untuk setiap jabatan.

    Args:
        daftar_karyawan: List dictionary data karyawan.

    Returns:
        Dictionary yang memetakan nama jabatan ke statistik gaji
        (jumlah_karyawan, total_gaji, rata_rata, gaji_min, gaji_max).
    """
    kelompok_gaji: Dict[str, List[float]] = defaultdict(list)

    for karyawan in daftar_karyawan:
        kelompok_gaji[karyawan["Jabatan"]].append(karyawan["Gaji"])

    ringkasan: Dict[str, Dict[str, float]] = {}
    for jabatan in sorted(kelompok_gaji):
        daftar_gaji = kelompok_gaji[jabatan]
        total_gaji = sum(daftar_gaji)
        jumlah = len(daftar_gaji)
        ringkasan[jabatan] = {
            "jumlah_karyawan": jumlah,
            "total_gaji": total_gaji,
            "rata_rata": total_gaji / jumlah,
            "gaji_min": min(daftar_gaji),
            "gaji_max": max(daftar_gaji),
        }

    return ringkasan


def tampilkan_laporan_gaji(
    daftar_karyawan: List[Dict[str, Any]],
    ringkasan_jabatan: Dict[str, Dict[str, float]],
) -> None:
    """Menampilkan data karyawan dan rata-rata gaji per jabatan ke terminal."""
    print("\n" + "=" * 72)
    print("DAFTAR DATA KARYAWAN (HASIL PEMBACAAN csv.DictReader)")
    print("=" * 72)
    print(f"{'NIP':<12} {'Nama':<22} {'Jabatan':<20} {'Gaji':>14}")
    print("-" * 72)
    for kry in daftar_karyawan:
        gaji_fmt = f"Rp {kry['Gaji']:,.0f}"
        print(f"{kry['NIP']:<12} {kry['Nama']:<22} {kry['Jabatan']:<20} {gaji_fmt:>14}")

    print("\n" + "=" * 72)
    print("RATA-RATA GAJI PER JABATAN")
    print("=" * 72)
    print(f"{'Jabatan':<22} {'Jumlah':>7} {'Rata-Rata Gaji':>18} {'Rentang Gaji':>22}")
    print("-" * 72)
    for jabatan, stat in ringkasan_jabatan.items():
        rata_fmt = f"Rp {stat['rata_rata']:,.2f}"
        gaji_min_jt = stat["gaji_min"] / 1_000_000
        gaji_max_jt = stat["gaji_max"] / 1_000_000
        rentang = f"{gaji_min_jt:.1f}jt - {gaji_max_jt:.1f}jt"
        print(
            f"{jabatan:<22} {int(stat['jumlah_karyawan']):>7} "
            f"{rata_fmt:>18} {rentang:>22}"
        )
    print("=" * 72)


def siapkan_csv_sample(csv_path: Path) -> None:
    """Membuat file CSV contoh berisi data karyawan."""
    baris_sample = [
        ["NIP", "Nama", "Jabatan", "Gaji"],
        ["19900101", "Ahmad Fauzi", "Software Engineer", "11500000"],
        ["19920315", "Citra Lestari", "Software Engineer", "12500000"],
        ["19950720", "Sobur", "Software Engineer", "13500000"],
        ["19881102", "Budi Santoso", "Project Manager", "18000000"],
        ["19890514", "Dewi Sartika", "Project Manager", "20000000"],
        ["19960908", "Eko Prasetyo", "UI/UX Designer", "8500000"],
        ["19971230", "Farah Diba", "UI/UX Designer", "9500000"],
        ["19930425", "Gilang Ramadhan", "QA Engineer", "9000000"],
        ["19940811", "Hana Pertiwi", "QA Engineer", "10200000"],
    ]
    with csv_path.open(mode="w", encoding="utf-8", newline="") as file_csv:
        writer = csv.writer(file_csv)
        writer.writerows(baris_sample)


def main() -> None:
    """Titik masuk utama program."""
    direktori = Path(__file__).resolve().parent
    csv_karyawan = direktori / "data_karyawan.csv"

    siapkan_csv_sample(csv_karyawan)
    print(f"File CSV contoh disiapkan di: {csv_karyawan}")

    try:
        data_karyawan = baca_data_karyawan(csv_karyawan)
        ringkasan = hitung_rata_rata_gaji_per_jabatan(data_karyawan)
        tampilkan_laporan_gaji(data_karyawan, ringkasan)
    except (FileNotFoundError, csv.Error, ValueError) as err:
        print(f"[ERROR] Gagal memproses data karyawan: {err}")


if __name__ == "__main__":
    main()
