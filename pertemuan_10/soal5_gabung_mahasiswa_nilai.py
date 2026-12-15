"""
Soal 5 - Penggabungan Dua File CSV (Mahasiswa & Nilai) ke File JSON
===================================================================
Program yang membaca dua file CSV (data mahasiswa dan data nilai),
memvalidasi seluruh kolom dan tipe data, menggabungkan data berdasarkan NIM,
menghitung ringkasan nilai dan estimasi IPK, serta menyimpan hasil ke JSON
dengan penanganan error yang lengkap.
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

KOLOM_MAHASISWA = {"NIM", "Nama", "Prodi", "Angkatan"}
KOLOM_NILAI = {"NIM", "Kode_MK", "Mata_Kuliah", "SKS", "Nilai_Angka"}


def konversi_nilai_ke_huruf_dan_bobot(nilai: float) -> Tuple[str, float]:
    """Mengonversi nilai angka (0-100) menjadi huruf mutu dan bobot IPK."""
    if nilai >= 85.0:
        return "A", 4.0
    if nilai >= 80.0:
        return "A-", 3.7
    if nilai >= 75.0:
        return "B+", 3.3
    if nilai >= 70.0:
        return "B", 3.0
    if nilai >= 65.0:
        return "B-", 2.7
    if nilai >= 60.0:
        return "C+", 2.3
    if nilai >= 55.0:
        return "C", 2.0
    if nilai >= 40.0:
        return "D", 1.0
    return "E", 0.0


def _validasi_nim(nim: str) -> bool:
    """Memvalidasi NIM harus berupa string angka 8 sampai 15 digit."""
    return nim.isdigit() and 8 <= len(nim) <= 15


def baca_csv_mahasiswa(
    csv_path: Path,
) -> Tuple[Dict[str, Dict[str, Any]], List[Dict[str, Any]]]:
    """Membaca dan memvalidasi data master mahasiswa dari file CSV."""
    if not csv_path.exists():
        raise FileNotFoundError(f"File mahasiswa tidak ditemukan: '{csv_path}'")

    data_mahasiswa: Dict[str, Dict[str, Any]] = {}
    baris_ditolak: List[Dict[str, Any]] = []

    with csv_path.open(mode="r", encoding="utf-8", newline="") as file_csv:
        reader = csv.DictReader(file_csv, restkey="__extra__", restval=None)
        if not reader.fieldnames:
            raise csv.Error(f"File '{csv_path.name}' kosong atau tidak punya header.")

        header = [h.strip() for h in reader.fieldnames]
        reader.fieldnames = header
        if not KOLOM_MAHASISWA.issubset(set(header)):
            hilang = sorted(KOLOM_MAHASISWA - set(header))
            raise ValueError(f"Header CSV mahasiswa tidak lengkap: {hilang}")

        for no_baris, row in enumerate(reader, start=2):
            if "__extra__" in row or any(row.get(k) is None for k in KOLOM_MAHASISWA):
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": "Jumlah kolom tidak sesuai header",
                    }
                )
                continue

            nim = row["NIM"].strip()
            nama = row["Nama"].strip()
            prodi = row["Prodi"].strip()
            raw_angkatan = row["Angkatan"].strip()

            if not _validasi_nim(nim):
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": f"Format NIM tidak valid: '{nim}'",
                    }
                )
                continue

            if not nama or not prodi:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": "Nama atau Prodi tidak boleh kosong",
                    }
                )
                continue

            try:
                angkatan = int(raw_angkatan)
                if not (2000 <= angkatan <= 2035):
                    raise ValueError("Tahun angkatan di luar rentang 2000-2035")
            except ValueError as err:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": f"Angkatan tidak valid ('{raw_angkatan}'): {err}",
                    }
                )
                continue

            if nim in data_mahasiswa:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": f"NIM duplikat ditemukan: '{nim}'",
                    }
                )
                continue

            data_mahasiswa[nim] = {
                "nim": nim,
                "nama": nama,
                "prodi": prodi,
                "angkatan": angkatan,
                "daftar_nilai": [],
            }

    return data_mahasiswa, baris_ditolak


def baca_csv_nilai(
    csv_path: Path,
    nim_terdaftar: Set[str],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Membaca dan memvalidasi data nilai mata kuliah dari file CSV."""
    if not csv_path.exists():
        raise FileNotFoundError(f"File nilai tidak ditemukan: '{csv_path}'")

    nilai_valid: List[Dict[str, Any]] = []
    baris_ditolak: List[Dict[str, Any]] = []
    pasangan_mk_unik: Set[Tuple[str, str]] = set()

    with csv_path.open(mode="r", encoding="utf-8", newline="") as file_csv:
        reader = csv.DictReader(file_csv, restkey="__extra__", restval=None)
        if not reader.fieldnames:
            raise csv.Error(f"File '{csv_path.name}' kosong atau tidak punya header.")

        header = [h.strip() for h in reader.fieldnames]
        reader.fieldnames = header
        if not KOLOM_NILAI.issubset(set(header)):
            hilang = sorted(KOLOM_NILAI - set(header))
            raise ValueError(f"Header CSV nilai tidak lengkap: {hilang}")

        for no_baris, row in enumerate(reader, start=2):
            if "__extra__" in row or any(row.get(k) is None for k in KOLOM_NILAI):
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": "Jumlah kolom tidak sesuai header",
                    }
                )
                continue

            nim = row["NIM"].strip()
            kode_mk = row["Kode_MK"].strip().upper()
            mata_kuliah = row["Mata_Kuliah"].strip()
            raw_sks = row["SKS"].strip()
            raw_nilai = row["Nilai_Angka"].strip()

            if nim not in nim_terdaftar:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": f"NIM '{nim}' tidak ditemukan pada master mahasiswa",
                    }
                )
                continue

            if not kode_mk or not mata_kuliah:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": "Kode_MK atau Mata_Kuliah kosong",
                    }
                )
                continue

            if (nim, kode_mk) in pasangan_mk_unik:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": f"Duplikat nilai untuk NIM '{nim}' & MK '{kode_mk}'",
                    }
                )
                continue

            try:
                sks = int(raw_sks)
                if not (1 <= sks <= 6):
                    raise ValueError("SKS harus 1 sampai 6")
                nilai_angka = float(raw_nilai)
                if not (0.0 <= nilai_angka <= 100.0):
                    raise ValueError("Nilai_Angka harus antara 0 dan 100")
            except ValueError as err:
                baris_ditolak.append(
                    {
                        "sumber": csv_path.name,
                        "baris": no_baris,
                        "alasan": f"Data numerik tidak valid: {err}",
                    }
                )
                continue

            pasangan_mk_unik.add((nim, kode_mk))
            huruf, bobot = konversi_nilai_ke_huruf_dan_bobot(nilai_angka)
            nilai_valid.append(
                {
                    "nim": nim,
                    "kode_mk": kode_mk,
                    "mata_kuliah": mata_kuliah,
                    "sks": sks,
                    "nilai_angka": nilai_angka,
                    "nilai_huruf": huruf,
                    "bobot": bobot,
                }
            )

    return nilai_valid, baris_ditolak


def gabungkan_dan_simpan_json(
    csv_mahasiswa_path: Path,
    csv_nilai_path: Path,
    json_output_path: Path,
) -> Dict[str, Any]:
    """Menggabungkan data mahasiswa dan nilai berdasarkan NIM, lalu simpan ke JSON."""
    try:
        master_mhs, tolak_mhs = baca_csv_mahasiswa(csv_mahasiswa_path)
        daftar_nilai, tolak_nilai = baca_csv_nilai(
            csv_nilai_path, set(master_mhs.keys())
        )
    except (
        FileNotFoundError,
        csv.Error,
        ValueError,
        UnicodeDecodeError,
        OSError,
    ) as err:
        raise RuntimeError(f"Proses penggabungan dibatalkan: {err}") from err

    for item in daftar_nilai:
        mhs = master_mhs[item["nim"]]
        mhs["daftar_nilai"].append(
            {
                "kode_mk": item["kode_mk"],
                "mata_kuliah": item["mata_kuliah"],
                "sks": item["sks"],
                "nilai_angka": item["nilai_angka"],
                "nilai_huruf": item["nilai_huruf"],
                "bobot": item["bobot"],
            }
        )

    hasil_mahasiswa: List[Dict[str, Any]] = []
    for nim in sorted(master_mhs):
        mhs = master_mhs[nim]
        mk_list = mhs["daftar_nilai"]
        total_sks = sum(mk["sks"] for mk in mk_list)
        if mk_list and total_sks > 0:
            rata_nilai = round(
                sum(mk["nilai_angka"] for mk in mk_list) / len(mk_list), 2
            )
            ipk = round(sum(mk["bobot"] * mk["sks"] for mk in mk_list) / total_sks, 2)
        else:
            rata_nilai = 0.0
            ipk = 0.0

        hasil_mahasiswa.append(
            {
                "nim": mhs["nim"],
                "nama": mhs["nama"],
                "prodi": mhs["prodi"],
                "angkatan": mhs["angkatan"],
                "ringkasan_akademik": {
                    "jumlah_mk": len(mk_list),
                    "total_sks": total_sks,
                    "rata_rata_nilai": rata_nilai,
                    "ipk": ipk,
                },
                "daftar_nilai": mk_list,
            }
        )

    semua_ditolak = tolak_mhs + tolak_nilai
    dokumen_output = {
        "metadata": {
            "dibuat_pada": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sumber_mahasiswa": csv_mahasiswa_path.name,
            "sumber_nilai": csv_nilai_path.name,
            "total_mahasiswa_valid": len(hasil_mahasiswa),
            "total_nilai_valid": len(daftar_nilai),
            "total_baris_ditolak": len(semua_ditolak),
        },
        "mahasiswa": hasil_mahasiswa,
        "baris_ditolak": semua_ditolak,
    }

    json_output_path.parent.mkdir(parents=True, exist_ok=True)
    with json_output_path.open(mode="w", encoding="utf-8") as file_json:
        json.dump(dokumen_output, file_json, indent=4, ensure_ascii=False)
        file_json.write("\n")

    return dokumen_output


def siapkan_csv_sampel(csv_mhs: Path, csv_nilai: Path) -> None:
    """Membuat dua file CSV sampel dengan data valid dan beberapa data tidak valid."""
    rows_mhs = [
        ["NIM", "Nama", "Prodi", "Angkatan"],
        ["20241320046", "Sobur", "Sistem Informasi", "2024"],
        ["20241320001", "Ahmad Fauzi", "Teknik Informatika", "2024"],
        ["20241320015", "Citra Lestari", "Sistem Informasi", "2024"],
        ["20241320099", "Dewi Sartika", "Teknik Informatika", "2024"],  # tanpa nilai
        ["ABC123", "Data Rusak", "Sistem Informasi", "2024"],  # NIM invalid
    ]
    with csv_mhs.open(mode="w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows_mhs)

    rows_nilai = [
        ["NIM", "Kode_MK", "Mata_Kuliah", "SKS", "Nilai_Angka"],
        ["20241320046", "IF101", "Pemrograman Python", "3", "92"],
        ["20241320046", "IF102", "Basis Data", "3", "86"],
        ["20241320046", "IF103", "Struktur Data", "4", "84"],
        ["20241320001", "IF101", "Pemrograman Python", "3", "78"],
        ["20241320001", "IF102", "Basis Data", "3", "82"],
        ["20241320015", "IF101", "Pemrograman Python", "3", "74"],
        ["20241320015", "IF103", "Struktur Data", "4", "105"],  # nilai > 100 (invalid)
        ["20249999999", "IF101", "Pemrograman Python", "3", "88"],  # orphan NIM
    ]
    with csv_nilai.open(mode="w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows_nilai)


def main() -> None:
    """Menjalankan proses penggabungan CSV dan uji skenario error handling."""
    direktori = Path(__file__).resolve().parent
    csv_mhs = direktori / "mahasiswa.csv"
    csv_nilai = direktori / "nilai_mahasiswa.csv"
    json_out = direktori / "hasil_gabung_mahasiswa.json"

    siapkan_csv_sampel(csv_mhs, csv_nilai)

    print("=" * 72)
    print("DEMO SOAL 5: GABUNG DATA MAHASISWA & NILAI (CSV -> JSON)")
    print("=" * 72)

    try:
        hasil = gabungkan_dan_simpan_json(csv_mhs, csv_nilai, json_out)
        meta = hasil["metadata"]
        print(f"[OK] Penggabungan berhasil disimpan ke '{json_out.name}'")
        print(f"  * Mahasiswa Valid  : {meta['total_mahasiswa_valid']}")
        print(f"  * Nilai Valid      : {meta['total_nilai_valid']}")
        print(f"  * Baris Ditolak    : {meta['total_baris_ditolak']}")

        print("\n--- RINGKASAN HASIL PENGGABUNGAN ---")
        for mhs in hasil["mahasiswa"]:
            r = mhs["ringkasan_akademik"]
            print(
                f"  - {mhs['nim']} | {mhs['nama']:<15} | "
                f"MK: {r['jumlah_mk']} | SKS: {r['total_sks']:<2} | "
                f"Rata-rata: {r['rata_rata_nilai']:<5} | IPK: {r['ipk']:.2f}"
            )

        if hasil["baris_ditolak"]:
            print("\n--- BARIS YANG DITOLAK VALIDASI ---")
            for err in hasil["baris_ditolak"]:
                print(f"  * [{err['sumber']} baris {err['baris']}] {err['alasan']}")
    except RuntimeError as err:
        print(f"[ERROR] {err}")

    # Uji error handling jika file tidak ditemukan
    print("\n--- UJI ERROR HANDLING: FILE TIDAK DITEMUKAN ---")
    try:
        gabungkan_dan_simpan_json(direktori / "tidak_ada.csv", csv_nilai, json_out)
    except RuntimeError as err:
        print(f"[TERTANGKAP] {err}")
    print("=" * 72)


if __name__ == "__main__":
    main()
