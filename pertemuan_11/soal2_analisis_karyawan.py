"""
Soal 2 - Analisis Data 50 Karyawan Menggunakan Pandas & Seaborn
===============================================================
Membuat DataFrame Pandas berisi 50 data karyawan (NIP, Nama, Departemen, Gaji,
Tahun_Masuk), menghitung rata-rata gaji per departemen, menemukan karyawan
dengan gaji tertinggi, menganalisis distribusi masa kerja, dan memvisualisasikan
hasilnya menggunakan bar plot dan box plot Seaborn.
"""

from pathlib import Path
from typing import Any, Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

TAHUN_REFERENSI = 2026


def buat_data_karyawan(jumlah: int = 50, seed: int = 42) -> pd.DataFrame:
    """Membuat DataFrame berisi data 50 karyawan simulasi yang realistis."""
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
        "Permata",
        "Suryani",
        "Pratama",
    ]

    departemen_config = {
        "Engineering": (12_000_000, 22_000_000),
        "Data & AI": (13_000_000, 24_000_000),
        "Product": (11_000_000, 19_000_000),
        "Finance": (8_500_000, 15_500_000),
        "Marketing": (8_000_000, 14_500_000),
        "HR & GA": (7_500_000, 13_000_000),
    }
    daftar_dept = list(departemen_config.keys())

    records = []
    for idx in range(1, jumlah + 1):
        dept = daftar_dept[int(rng.integers(0, len(daftar_dept)))]
        gaji_min, gaji_max = departemen_config[dept]
        tahun_masuk = int(rng.integers(2014, 2026))
        masa_kerja = TAHUN_REFERENSI - tahun_masuk

        # Karyawan lebih senior cenderung memiliki gaji lebih tinggi
        faktor_senior = 1.0 + (masa_kerja * 0.025)
        gaji_dasar = float(rng.uniform(gaji_min, gaji_max))
        gaji = round((gaji_dasar * faktor_senior) / 100_000) * 100_000

        nama = (
            f"{nama_depan[int(rng.integers(0, len(nama_depan)))]} "
            f"{nama_belakang[int(rng.integers(0, len(nama_belakang)))]}"
        )
        nip = f"{tahun_masuk}{idx:04d}"

        records.append(
            {
                "NIP": nip,
                "Nama": nama,
                "Departemen": dept,
                "Gaji": int(gaji),
                "Tahun_Masuk": tahun_masuk,
            }
        )

    return pd.DataFrame(records)


def analisis_karyawan(df: pd.DataFrame) -> Dict[str, Any]:
    """Melakukan analisis gaji per departemen, top earner, dan masa kerja."""
    hasil_df = df.copy()
    hasil_df["Masa_Kerja"] = TAHUN_REFERENSI - hasil_df["Tahun_Masuk"]

    rata_gaji_dept = (
        hasil_df.groupby("Departemen", as_index=False)
        .agg(
            Jumlah_Karyawan=("NIP", "count"),
            Rata_Rata_Gaji=("Gaji", "mean"),
            Median_Gaji=("Gaji", "median"),
            Gaji_Tertinggi=("Gaji", "max"),
            Rata_Masa_Kerja=("Masa_Kerja", "mean"),
        )
        .sort_values(by="Rata_Rata_Gaji", ascending=False)
        .reset_index(drop=True)
    )

    gaji_maks = hasil_df["Gaji"].max()
    karyawan_tertinggi = hasil_df[hasil_df["Gaji"] == gaji_maks].copy()

    bins = [0, 2, 5, 8, 20]
    labels = ["1-2 Tahun", "3-5 Tahun", "6-8 Tahun", ">8 Tahun"]
    hasil_df["Kategori_Masa_Kerja"] = pd.cut(
        hasil_df["Masa_Kerja"],
        bins=bins,
        labels=labels,
        include_lowest=True,
    )
    distribusi_masa_kerja = (
        hasil_df["Kategori_Masa_Kerja"].value_counts().reindex(labels, fill_value=0)
    )

    return {
        "df": hasil_df,
        "rata_gaji_dept": rata_gaji_dept,
        "karyawan_tertinggi": karyawan_tertinggi,
        "distribusi_masa_kerja": distribusi_masa_kerja,
        "statistik_masa_kerja": hasil_df["Masa_Kerja"].describe(),
    }


def visualisasi_karyawan(hasil: Dict[str, Any], output_path: Path) -> Path:
    """Membuat visualisasi bar plot & box plot menggunakan Seaborn."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="Set2")

    df = hasil["df"]
    rata_dept = hasil["rata_gaji_dept"]
    urutan_dept = rata_dept["Departemen"].tolist()

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle(
        "Analisis 50 Karyawan: Gaji & Masa Kerja per Departemen",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )

    # 1. Bar Plot: Rata-rata Gaji per Departemen
    ax1 = axes[0, 0]
    sns.barplot(
        data=rata_dept,
        x="Departemen",
        y="Rata_Rata_Gaji",
        hue="Departemen",
        order=urutan_dept,
        legend=False,
        ax=ax1,
    )
    for bar in ax1.patches:
        tinggi = bar.get_height()
        if tinggi > 0:
            ax1.text(
                bar.get_x() + bar.get_width() / 2.0,
                tinggi + 350_000,
                f"Rp {tinggi / 1_000_000:.1f}jt",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )
    ax1.set_title("Rata-Rata Gaji per Departemen (Bar Plot)", fontweight="bold")
    ax1.set_ylabel("Rata-Rata Gaji (Rp)")
    ax1.set_xlabel("")
    ax1.tick_params(axis="x", rotation=20)
    ax1.set_ylim(0, rata_dept["Rata_Rata_Gaji"].max() * 1.18)

    # 2. Box Plot: Sebaran Gaji per Departemen
    ax2 = axes[0, 1]
    sns.boxplot(
        data=df,
        x="Departemen",
        y="Gaji",
        hue="Departemen",
        order=urutan_dept,
        legend=False,
        ax=ax2,
    )
    sns.stripplot(
        data=df,
        x="Departemen",
        y="Gaji",
        order=urutan_dept,
        color="#2c3e50",
        size=4,
        alpha=0.55,
        ax=ax2,
    )
    ax2.set_title("Sebaran Gaji per Departemen (Box Plot)", fontweight="bold")
    ax2.set_ylabel("Gaji (Rp)")
    ax2.set_xlabel("")
    ax2.tick_params(axis="x", rotation=20)

    # 3. Box Plot: Distribusi Masa Kerja per Departemen
    ax3 = axes[1, 0]
    sns.boxplot(
        data=df,
        x="Departemen",
        y="Masa_Kerja",
        hue="Departemen",
        order=urutan_dept,
        legend=False,
        ax=ax3,
    )
    ax3.set_title("Distribusi Masa Kerja per Departemen (Box Plot)", fontweight="bold")
    ax3.set_ylabel("Masa Kerja (Tahun)")
    ax3.set_xlabel("Departemen")
    ax3.tick_params(axis="x", rotation=20)

    # 4. Bar Plot: Distribusi Kategori Masa Kerja
    ax4 = axes[1, 1]
    dist_mk = hasil["distribusi_masa_kerja"].reset_index()
    dist_mk.columns = ["Kategori_Masa_Kerja", "Jumlah"]
    sns.barplot(
        data=dist_mk,
        x="Kategori_Masa_Kerja",
        y="Jumlah",
        hue="Kategori_Masa_Kerja",
        legend=False,
        ax=ax4,
    )
    for bar in ax4.patches:
        tinggi = bar.get_height()
        if tinggi > 0:
            ax4.text(
                bar.get_x() + bar.get_width() / 2.0,
                tinggi + 0.3,
                f"{int(tinggi)} org",
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
            )
    ax4.set_title("Distribusi Masa Kerja Karyawan (Bar Plot)", fontweight="bold")
    ax4.set_ylabel("Jumlah Karyawan")
    ax4.set_xlabel("Rentang Masa Kerja")
    ax4.set_ylim(0, dist_mk["Jumlah"].max() * 1.2)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def main() -> None:
    """Menjalankan pembuatan data 50 karyawan, analisis, dan visualisasi."""
    direktori = Path(__file__).resolve().parent
    csv_path = direktori / "data_karyawan_50.csv"
    output_gambar = direktori / "output" / "soal2_analisis_karyawan.png"

    df_karyawan = buat_data_karyawan(jumlah=50, seed=42)
    df_karyawan.to_csv(csv_path, index=False, encoding="utf-8")

    hasil = analisis_karyawan(df_karyawan)

    print("=" * 74)
    print("SOAL 2: ANALISIS DATA 50 KARYAWAN (PANDAS & SEABORN)")
    print("=" * 74)
    print(f"Total Karyawan : {len(df_karyawan)} orang | File CSV: {csv_path.name}\n")

    print("--- 1. RATA-RATA GAJI PER DEPARTEMEN ---")
    for _, row in hasil["rata_gaji_dept"].iterrows():
        print(
            f"  * {row['Departemen']:<13} | Jml: {int(row['Jumlah_Karyawan']):>2} | "
            f"Rata-rata: Rp {row['Rata_Rata_Gaji']:>13,.0f} | "
            f"Median: Rp {row['Median_Gaji']:>13,.0f}"
        )

    print("\n--- 2. KARYAWAN DENGAN GAJI TERTINGGI ---")
    for _, row in hasil["karyawan_tertinggi"].iterrows():
        print(
            f"  * {row['Nama']} (NIP: {row['NIP']}) | Dept: {row['Departemen']} | "
            f"Masuk: {row['Tahun_Masuk']} ({row['Masa_Kerja']} thn) | "
            f"Gaji: Rp {row['Gaji']:,}"
        )

    print("\n--- 3. DISTRIBUSI MASA KERJA ---")
    stat_mk = hasil["statistik_masa_kerja"]
    print(
        f"  Mean: {stat_mk['mean']:.2f} thn | Median: {stat_mk['50%']:.1f} thn | "
        f"Min: {stat_mk['min']:.0f} thn | Max: {stat_mk['max']:.0f} thn"
    )
    for kategori, jumlah in hasil["distribusi_masa_kerja"].items():
        print(f"  * {kategori:<10}: {jumlah:>2} karyawan")

    saved = visualisasi_karyawan(hasil, output_gambar)
    print(f"\n[OK] Visualisasi Seaborn disimpan ke: {saved}")
    print("=" * 74)


if __name__ == "__main__":
    main()
