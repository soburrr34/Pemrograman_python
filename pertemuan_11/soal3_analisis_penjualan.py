"""
Soal 3 - Fungsi analisis_data(csv_path) & Dashboard Penjualan 2x2
=================================================================
Mengimplementasikan fungsi ``analisis_data(csv_path)`` yang:
  1. Membaca file CSV data penjualan.
  2. Membersihkan missing values dan baris duplikat.
  3. Menghitung total pendapatan per bulan dan per kategori produk.
  4. Menghasilkan dashboard visualisasi 2x2 menggunakan Matplotlib/Seaborn.
"""

from pathlib import Path
from typing import Any, Dict, Optional, Union

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


def analisis_data(
    csv_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Membaca, membersihkan, menganalisis data penjualan, dan membuat dashboard 2x2.

    Args:
        csv_path: Lokasi file CSV penjualan.
        output_path: Lokasi penyimpanan gambar dashboard 2x2. Jika None,
            disimpan ke ``output/soal3_dashboard_penjualan.png`` di sebelah CSV.

    Returns:
        Dictionary berisi DataFrame bersih, tabel agregasi pendapatan per bulan
        dan per kategori, audit pembersihan data, serta path gambar output.
    """
    sumber = Path(csv_path)
    if not sumber.is_file():
        raise FileNotFoundError(f"File CSV penjualan tidak ditemukan: '{sumber}'")

    df_raw = pd.read_csv(sumber)
    if df_raw.empty:
        raise ValueError(f"File CSV '{sumber.name}' kosong.")

    jumlah_awal = len(df_raw)
    missing_awal = int(df_raw.isna().sum().sum())

    # 1. Hapus baris duplikat persis
    df_clean = df_raw.drop_duplicates().copy()
    duplikat_dihapus = jumlah_awal - len(df_clean)

    # 2. Konversi tipe tanggal dan numerik, bersihkan nilai tidak valid
    df_clean["Tanggal"] = pd.to_datetime(df_clean["Tanggal"], errors="coerce")
    df_clean["Jumlah"] = pd.to_numeric(df_clean["Jumlah"], errors="coerce")
    df_clean["Harga_Satuan"] = pd.to_numeric(df_clean["Harga_Satuan"], errors="coerce")

    # Hapus baris jika kolom identitas utama kosong
    sebelum_drop_kritis = len(df_clean)
    df_clean = df_clean.dropna(subset=["Tanggal", "Produk", "Kategori"]).copy()
    baris_kritis_hilang = sebelum_drop_kritis - len(df_clean)

    # Imputasi missing values pada Jumlah & Harga_Satuan dengan median per kategori
    for kolom in ("Jumlah", "Harga_Satuan"):
        median_kat = df_clean.groupby("Kategori")[kolom].transform("median")
        df_clean[kolom] = df_clean[kolom].fillna(median_kat)
        df_clean[kolom] = df_clean[kolom].fillna(df_clean[kolom].median())

    df_clean = df_clean[
        (df_clean["Jumlah"] > 0) & (df_clean["Harga_Satuan"] > 0)
    ].copy()
    df_clean["Jumlah"] = df_clean["Jumlah"].round().astype(int)
    df_clean["Pendapatan"] = df_clean["Jumlah"] * df_clean["Harga_Satuan"]
    df_clean["Bulan"] = df_clean["Tanggal"].dt.to_period("M").astype(str)

    # 3. Agregasi total pendapatan per bulan & per kategori produk
    pendapatan_per_bulan = (
        df_clean.groupby("Bulan", as_index=False)
        .agg(
            Total_Pendapatan=("Pendapatan", "sum"),
            Total_Unit=("Jumlah", "sum"),
            Jumlah_Transaksi=("Pendapatan", "count"),
        )
        .sort_values("Bulan")
        .reset_index(drop=True)
    )

    pendapatan_per_kategori = (
        df_clean.groupby("Kategori", as_index=False)
        .agg(
            Total_Pendapatan=("Pendapatan", "sum"),
            Total_Unit=("Jumlah", "sum"),
            Jumlah_Transaksi=("Pendapatan", "count"),
        )
        .sort_values("Total_Pendapatan", ascending=False)
        .reset_index(drop=True)
    )

    top_produk = (
        df_clean.groupby("Produk", as_index=False)["Pendapatan"]
        .sum()
        .sort_values("Pendapatan", ascending=False)
        .head(5)
    )

    # 4. Visualisasi Dashboard 2x2
    tujuan_gambar = (
        Path(output_path)
        if output_path is not None
        else sumber.parent / "output" / "soal3_dashboard_penjualan.png"
    )
    tujuan_gambar.parent.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle(
        "Dashboard Analisis Penjualan (2x2)",
        fontsize=16,
        fontweight="bold",
        y=0.98,
    )

    # Panel (0, 0): Tren Total Pendapatan per Bulan
    ax1 = axes[0, 0]
    sns.lineplot(
        data=pendapatan_per_bulan,
        x="Bulan",
        y="Total_Pendapatan",
        marker="o",
        linewidth=2.5,
        color="#2980b9",
        ax=ax1,
    )
    ax1.fill_between(
        pendapatan_per_bulan["Bulan"],
        pendapatan_per_bulan["Total_Pendapatan"],
        alpha=0.15,
        color="#2980b9",
    )
    for idx, row in pendapatan_per_bulan.iterrows():
        ax1.text(
            idx,
            row["Total_Pendapatan"] * 1.03,
            f"{row['Total_Pendapatan'] / 1_000_000:.1f}jt",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
        )
    ax1.set_title("Total Pendapatan per Bulan", fontweight="bold")
    ax1.set_ylabel("Pendapatan (Rp)")
    ax1.set_xlabel("Bulan")
    ax1.set_ylim(0, pendapatan_per_bulan["Total_Pendapatan"].max() * 1.18)

    # Panel (0, 1): Total Pendapatan per Kategori Produk
    ax2 = axes[0, 1]
    sns.barplot(
        data=pendapatan_per_kategori,
        x="Kategori",
        y="Total_Pendapatan",
        hue="Kategori",
        palette="viridis",
        legend=False,
        ax=ax2,
    )
    for bar in ax2.patches:
        tinggi = bar.get_height()
        if tinggi > 0:
            ax2.text(
                bar.get_x() + bar.get_width() / 2.0,
                tinggi * 1.02,
                f"{tinggi / 1_000_000:.1f}jt",
                ha="center",
                fontsize=9,
                fontweight="bold",
            )
    ax2.set_title("Total Pendapatan per Kategori Produk", fontweight="bold")
    ax2.set_ylabel("Pendapatan (Rp)")
    ax2.set_xlabel("Kategori Produk")
    ax2.set_ylim(0, pendapatan_per_kategori["Total_Pendapatan"].max() * 1.15)

    # Panel (1, 0): Sebaran Nilai Transaksi per Kategori
    ax3 = axes[1, 0]
    urutan_kat = pendapatan_per_kategori["Kategori"].tolist()
    sns.boxplot(
        data=df_clean,
        x="Kategori",
        y="Pendapatan",
        hue="Kategori",
        order=urutan_kat,
        palette="pastel",
        legend=False,
        ax=ax3,
    )
    ax3.set_title("Distribusi Nilai Transaksi per Kategori", fontweight="bold")
    ax3.set_ylabel("Pendapatan per Transaksi (Rp)")
    ax3.set_xlabel("Kategori Produk")

    # Panel (1, 1): Top 5 Produk Berdasarkan Pendapatan
    ax4 = axes[1, 1]
    sns.barplot(
        data=top_produk,
        x="Pendapatan",
        y="Produk",
        hue="Produk",
        palette="magma",
        legend=False,
        ax=ax4,
    )
    ax4.set_title("Top 5 Produk dengan Pendapatan Tertinggi", fontweight="bold")
    ax4.set_xlabel("Total Pendapatan (Rp)")
    ax4.set_ylabel("")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(tujuan_gambar, dpi=150)
    plt.close(fig)

    return {
        "df_clean": df_clean,
        "pendapatan_per_bulan": pendapatan_per_bulan,
        "pendapatan_per_kategori": pendapatan_per_kategori,
        "output_path": tujuan_gambar,
        "audit": {
            "baris_awal": jumlah_awal,
            "missing_awal": missing_awal,
            "duplikat_dihapus": duplikat_dihapus,
            "baris_kritis_hilang": baris_kritis_hilang,
            "baris_akhir": len(df_clean),
            "missing_akhir": int(df_clean.isna().sum().sum()),
        },
    }


def siapkan_csv_penjualan(csv_path: Path, seed: int = 42) -> None:
    """Membuat file CSV penjualan dengan missing values dan baris duplikat."""
    rng = np.random.default_rng(seed=seed)

    katalog = [
        ("Laptop Pro 14", "Elektronik", 14_500_000),
        ("Monitor 27 Inch", "Elektronik", 3_800_000),
        ("Keyboard Mekanik", "Aksesoris", 750_000),
        ("Mouse Wireless", "Aksesoris", 250_000),
        ("Meja Kerja Minimalis", "Furnitur", 2_400_000),
        ("Kursi Ergonomis", "Furnitur", 3_200_000),
        ("Lisensi Office Suite", "Software", 1_500_000),
        ("Antivirus Pro 1 Tahun", "Software", 450_000),
    ]

    tanggal_pool = pd.date_range("2026-01-01", "2026-06-30", freq="D")
    rows = []
    for idx in range(180):
        produk, kategori, harga = katalog[int(rng.integers(0, len(katalog)))]
        tgl = tanggal_pool[int(rng.integers(0, len(tanggal_pool)))].strftime("%Y-%m-%d")
        jumlah = int(rng.integers(1, 8))
        rows.append(
            {
                "ID_Transaksi": f"TRX-{idx + 1:04d}",
                "Tanggal": tgl,
                "Produk": produk,
                "Kategori": kategori,
                "Jumlah": float(jumlah),
                "Harga_Satuan": float(harga),
            }
        )

    df = pd.DataFrame(rows)

    # Sisipkan missing values di beberapa kolom untuk menguji pembersihan
    df.loc[5, "Jumlah"] = np.nan
    df.loc[18, "Harga_Satuan"] = np.nan
    df.loc[33, "Kategori"] = np.nan
    df.loc[50, "Tanggal"] = np.nan

    # Sisipkan 6 baris duplikat persis
    df = pd.concat([df, df.iloc[[0, 1, 2, 10, 20, 30]]], ignore_index=True)
    df.to_csv(csv_path, index=False, encoding="utf-8")


def main() -> None:
    """Menjalankan simulasi pembersihan dan analisis dashboard penjualan."""
    direktori = Path(__file__).resolve().parent
    csv_path = direktori / "data_penjualan.csv"
    siapkan_csv_penjualan(csv_path)

    hasil = analisis_data(csv_path)
    audit = hasil["audit"]

    print("=" * 72)
    print("SOAL 3: ANALISIS DATA PENJUALAN & DASHBOARD 2x2")
    print("=" * 72)
    print("--- AUDIT PEMBERSIHAN DATA ---")
    print(f"  * Baris awal                : {audit['baris_awal']}")
    print(f"  * Total missing value awal  : {audit['missing_awal']}")
    print(f"  * Duplikat dihapus          : {audit['duplikat_dihapus']}")
    print(f"  * Baris kunci hilang dihapus: {audit['baris_kritis_hilang']}")
    print(f"  * Baris bersih akhir        : {audit['baris_akhir']}")
    print(f"  * Missing value akhir       : {audit['missing_akhir']}")

    print("\n--- TOTAL PENDAPATAN PER BULAN ---")
    for _, row in hasil["pendapatan_per_bulan"].iterrows():
        print(
            f"  * {row['Bulan']} | Transaksi: {int(row['Jumlah_Transaksi']):>2} | "
            f"Unit: {int(row['Total_Unit']):>3} | "
            f"Pendapatan: Rp {row['Total_Pendapatan']:>14,.0f}"
        )

    print("\n--- TOTAL PENDAPATAN PER KATEGORI PRODUK ---")
    for _, row in hasil["pendapatan_per_kategori"].iterrows():
        print(
            f"  * {row['Kategori']:<12} | "
            f"Transaksi: {int(row['Jumlah_Transaksi']):>2} | "
            f"Unit: {int(row['Total_Unit']):>3} | "
            f"Pendapatan: Rp {row['Total_Pendapatan']:>14,.0f}"
        )

    print(f"\n[OK] Dashboard 2x2 disimpan ke: {hasil['output_path']}")
    print("=" * 72)


if __name__ == "__main__":
    main()
