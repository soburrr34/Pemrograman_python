"""
Soal 4 - Merge Data Mahasiswa & Nilai, Hitung IPK, Top-10 & Distribusi IPK
===========================================================================
Membaca ``data_mahasiswa.csv`` (NIM, Nama, Prodi) dan ``data_nilai.csv``
(NIM, Kode_MK, Nilai), menggabungkan keduanya dengan ``pd.merge``,
menghitung IPK per mahasiswa (bobot SKS sama), mengidentifikasi Top-10
mahasiswa, serta memvisualisasikan distribusi IPK per Prodi via Seaborn.
"""

from pathlib import Path
from typing import Any, Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


def konversi_nilai_ke_bobot(nilai: float) -> float:
    """Mengonversi nilai angka (0-100) ke bobot skala 4.00.

    Jika nilai sudah berada pada rentang 0-4.0 (asumsi skala IPK langsung),
    nilai tetap dapat ditangani secara konsisten melalui skala 0-100 pada dataset.
    """
    if nilai >= 85.0:
        return 4.0
    if nilai >= 80.0:
        return 3.7
    if nilai >= 75.0:
        return 3.3
    if nilai >= 70.0:
        return 3.0
    if nilai >= 65.0:
        return 2.7
    if nilai >= 60.0:
        return 2.3
    if nilai >= 55.0:
        return 2.0
    if nilai >= 40.0:
        return 1.0
    return 0.0


def proses_ipk_mahasiswa(
    csv_mahasiswa: Path,
    csv_nilai: Path,
) -> Dict[str, Any]:
    """Menggabungkan CSV mahasiswa & nilai, menghitung IPK, dan mencari Top-10."""
    df_mhs = pd.read_csv(csv_mahasiswa, dtype={"NIM": str})
    df_nilai = pd.read_csv(csv_nilai, dtype={"NIM": str})

    df_merged = pd.merge(df_mhs, df_nilai, on="NIM", how="inner")
    if df_merged.empty:
        raise ValueError("Hasil merge antara data mahasiswa dan data nilai kosong.")

    df_merged["Nilai"] = pd.to_numeric(df_merged["Nilai"], errors="coerce")
    df_merged = df_merged.dropna(subset=["Nilai"]).copy()
    df_merged["Bobot"] = df_merged["Nilai"].apply(konversi_nilai_ke_bobot)

    # Bobot tiap mata kuliah sama -> IPK merupakan rata-rata Bobot per mahasiswa
    df_ipk = (
        df_merged.groupby(["NIM", "Nama", "Prodi"], as_index=False)
        .agg(
            Jumlah_MK=("Kode_MK", "count"),
            Rata_Nilai=("Nilai", "mean"),
            IPK=("Bobot", "mean"),
        )
        .assign(
            Rata_Nilai=lambda d: d["Rata_Nilai"].round(2),
            IPK=lambda d: d["IPK"].round(2),
        )
        .sort_values(by=["IPK", "Rata_Nilai", "NIM"], ascending=[False, False, True])
        .reset_index(drop=True)
    )
    df_ipk["Peringkat"] = df_ipk.index + 1

    top_10 = df_ipk.head(10).copy()
    ringkasan_prodi = (
        df_ipk.groupby("Prodi", as_index=False)
        .agg(
            Jumlah_Mhs=("NIM", "count"),
            Rata_IPK=("IPK", "mean"),
            Median_IPK=("IPK", "median"),
            IPK_Min=("IPK", "min"),
            IPK_Max=("IPK", "max"),
        )
        .sort_values("Rata_IPK", ascending=False)
        .reset_index(drop=True)
    )

    return {
        "df_merged": df_merged,
        "df_ipk": df_ipk,
        "top_10": top_10,
        "ringkasan_prodi": ringkasan_prodi,
    }


def visualisasi_ipk_prodi(hasil: Dict[str, Any], output_path: Path) -> Path:
    """Memvisualisasikan distribusi IPK per Program Studi menggunakan Seaborn."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="Set2")

    df_ipk = hasil["df_ipk"]
    urutan_prodi = hasil["ringkasan_prodi"]["Prodi"].tolist()

    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2))
    fig.suptitle(
        "Distribusi IPK Mahasiswa per Program Studi",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )

    # Panel Kiri: Box Plot + Strip Plot sebaran IPK per Prodi
    ax1 = axes[0]
    sns.boxplot(
        data=df_ipk,
        x="Prodi",
        y="IPK",
        hue="Prodi",
        order=urutan_prodi,
        legend=False,
        ax=ax1,
    )
    sns.stripplot(
        data=df_ipk,
        x="Prodi",
        y="IPK",
        order=urutan_prodi,
        color="#2c3e50",
        size=5,
        alpha=0.65,
        ax=ax1,
    )
    ax1.set_title("Sebaran & Kuartil IPK per Prodi (Box Plot)", fontweight="bold")
    ax1.set_xlabel("Program Studi")
    ax1.set_ylabel("IPK (Skala 4.00)")
    ax1.set_ylim(1.5, 4.15)
    ax1.tick_params(axis="x", rotation=15)

    # Panel Kanan: Histogram + KDE Distribusi IPK per Prodi
    ax2 = axes[1]
    sns.histplot(
        data=df_ipk,
        x="IPK",
        hue="Prodi",
        hue_order=urutan_prodi,
        kde=True,
        element="step",
        alpha=0.25,
        ax=ax2,
    )
    ax2.set_title(
        "Kepadatan Distribusi IPK per Prodi (Histogram + KDE)", fontweight="bold"
    )
    ax2.set_xlabel("IPK (Skala 4.00)")
    ax2.set_ylabel("Jumlah Mahasiswa")
    ax2.set_xlim(1.5, 4.1)

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def siapkan_csv_sampel(csv_mhs: Path, csv_nilai: Path, seed: int = 42) -> None:
    """Membuat file CSV sampel ``data_mahasiswa.csv`` dan ``data_nilai.csv``."""
    rng = np.random.default_rng(seed=seed)

    nama_depan = [
        "Ahmad",
        "Budi",
        "Citra",
        "Dewi",
        "Eko",
        "Farah",
        "Gilang",
        "Hana",
        "Indra",
        "Joko",
        "Kartika",
        "Lukman",
        "Maya",
        "Nadia",
        "Omar",
        "Putri",
        "Rizky",
        "Sari",
        "Taufik",
        "Utami",
        "Vina",
        "Wahyu",
        "Yusuf",
        "Zahra",
    ]
    nama_belakang = [
        "Fauzi",
        "Santoso",
        "Lestari",
        "Sartika",
        "Prasetyo",
        "Wijaya",
        "Ramadhan",
        "Pertiwi",
        "Saputra",
        "Hidayat",
        "Kusuma",
        "Nugroho",
    ]
    daftar_prodi = [
        ("Teknik Informatika", 78.0),
        ("Sistem Informasi", 80.0),
        ("Sains Data", 82.0),
        ("Bisnis Digital", 75.0),
    ]
    kode_mk_list = ["MK101", "MK102", "MK103", "MK104", "MK105", "MK106"]

    rows_mhs = []
    rows_nilai = []

    # Sertakan mahasiswa Sobur di urutan pertama + 39 mahasiswa lainnya (total 40)
    for idx in range(40):
        nim = "2024132046" if idx == 0 else f"202413{1000 + idx:04d}"
        if idx == 0:
            nama = "Sobur"
            prodi, mean_prodi = ("Sistem Informasi", 88.0)
        else:
            nama = (
                f"{nama_depan[int(rng.integers(0, len(nama_depan)))]} "
                f"{nama_belakang[int(rng.integers(0, len(nama_belakang)))]}"
            )
            prodi, mean_prodi = daftar_prodi[idx % len(daftar_prodi)]

        rows_mhs.append({"NIM": nim, "Nama": nama, "Prodi": prodi})

        kemampuan_individu = float(rng.normal(loc=mean_prodi, scale=7.0))
        for kode_mk in kode_mk_list:
            skor = float(np.clip(rng.normal(kemampuan_individu, 5.5), 42.0, 99.0))
            rows_nilai.append(
                {
                    "NIM": nim,
                    "Kode_MK": kode_mk,
                    "Nilai": round(skor, 1),
                }
            )

    pd.DataFrame(rows_mhs).to_csv(csv_mhs, index=False, encoding="utf-8")
    pd.DataFrame(rows_nilai).to_csv(csv_nilai, index=False, encoding="utf-8")


def main() -> None:
    """Menjalankan penggabungan data, perhitungan IPK, Top-10, dan visualisasi."""
    direktori = Path(__file__).resolve().parent
    csv_mhs = direktori / "data_mahasiswa.csv"
    csv_nilai = direktori / "data_nilai.csv"
    output_gambar = direktori / "output" / "soal4_distribusi_ipk_prodi.png"

    siapkan_csv_sampel(csv_mhs, csv_nilai)
    hasil = proses_ipk_mahasiswa(csv_mhs, csv_nilai)

    print("=" * 74)
    print("SOAL 4: MERGE DATA MAHASISWA & NILAI, TOP-10 & DISTRIBUSI IPK PER PRODI")
    print("=" * 74)
    print(f"Total Record Nilai Merged : {len(hasil['df_merged'])} baris")
    print(f"Total Mahasiswa           : {len(hasil['df_ipk'])} orang\n")

    print("--- TOP 10 MAHASISWA BERDASARKAN IPK ---")
    print(f"{'Rank':<5} {'NIM':<12} {'Nama':<20} {'Prodi':<20} {'Rata':>6} {'IPK':>5}")
    print("-" * 74)
    for _, row in hasil["top_10"].iterrows():
        print(
            f"{int(row['Peringkat']):<5} {row['NIM']:<12} {row['Nama']:<20} "
            f"{row['Prodi']:<20} {row['Rata_Nilai']:>6.2f} {row['IPK']:>5.2f}"
        )

    print("\n--- STATISTIK IPK PER PROGRAM STUDI ---")
    for _, row in hasil["ringkasan_prodi"].iterrows():
        print(
            f"  * {row['Prodi']:<20} | Mhs: {int(row['Jumlah_Mhs']):>2} | "
            f"Mean IPK: {row['Rata_IPK']:.2f} | Median: {row['Median_IPK']:.2f} | "
            f"Min-Max: {row['IPK_Min']:.2f} - {row['IPK_Max']:.2f}"
        )

    saved = visualisasi_ipk_prodi(hasil, output_gambar)
    print(f"\n[OK] Visualisasi Seaborn disimpan ke: {saved}")
    print("=" * 74)


if __name__ == "__main__":
    main()
