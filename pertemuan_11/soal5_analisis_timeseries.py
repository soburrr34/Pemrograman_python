"""
Soal 5 - Analisis Time-Series Transaksi Harian (Resampling, MA-7 & Confidence Interval)
======================================================================================
Membaca data transaksi harian (Tanggal, Jumlah_Transaksi, Total_Nilai),
melakukan resampling ke frekuensi mingguan dan bulanan, menghitung moving average
7-hari, serta memvisualisasikan tren menggunakan line plot beserta confidence interval.
"""

from pathlib import Path
from typing import Any, Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


def analisis_time_series(csv_path: Path) -> Dict[str, Any]:
    """Melakukan analisis time-series, resampling mingguan/bulanan, dan MA 7-hari."""
    if not csv_path.is_file():
        raise FileNotFoundError(f"File time-series tidak ditemukan: '{csv_path}'")

    df = pd.read_csv(csv_path)
    df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="raise")
    df = df.sort_values("Tanggal").set_index("Tanggal")

    # Moving Average 7-hari & 95% Confidence Interval berbasis rolling standard error
    rolling_7 = df["Total_Nilai"].rolling(window=7, min_periods=1)
    df["MA_7_Hari"] = rolling_7.mean()
    rolling_std = rolling_7.std(ddof=1).fillna(0.0)
    rolling_n = rolling_7.count()
    rolling_se = rolling_std / np.sqrt(rolling_n)
    df["CI_95_Lower"] = df["MA_7_Hari"] - 1.96 * rolling_se
    df["CI_95_Upper"] = df["MA_7_Hari"] + 1.96 * rolling_se

    # Resampling mingguan (W) dan bulanan (ME = Month End pada Pandas >= 2.2)
    df_mingguan = df.resample("W").agg(
        Total_Transaksi=("Jumlah_Transaksi", "sum"),
        Total_Nilai=("Total_Nilai", "sum"),
        Rata_Harian_Nilai=("Total_Nilai", "mean"),
    )
    df_bulanan = df.resample("ME").agg(
        Total_Transaksi=("Jumlah_Transaksi", "sum"),
        Total_Nilai=("Total_Nilai", "sum"),
        Rata_Harian_Nilai=("Total_Nilai", "mean"),
    )

    # Tambahkan kolom label bulan & pekan untuk plotting confidence interval Seaborn
    df_reset = df.reset_index()
    df_reset["Bulan"] = df_reset["Tanggal"].dt.to_period("M").astype(str)
    df_reset["Minggu_Ke"] = df_reset["Tanggal"].dt.to_period("W").dt.start_time

    return {
        "df_harian": df,
        "df_reset": df_reset,
        "df_mingguan": df_mingguan,
        "df_bulanan": df_bulanan,
    }


def visualisasi_time_series(hasil: Dict[str, Any], output_path: Path) -> Path:
    """Membuat visualisasi tren time-series beserta MA-7 dan confidence interval."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    df_harian = hasil["df_harian"]
    df_reset = hasil["df_reset"]
    df_mingguan = hasil["df_mingguan"]
    df_bulanan = hasil["df_bulanan"]

    fig, axes = plt.subplots(3, 1, figsize=(14, 13))
    fig.suptitle(
        "Analisis Time-Series Transaksi Harian: Resampling, MA-7 & Confidence Interval",
        fontsize=15,
        fontweight="bold",
        y=0.985,
    )

    # Panel 1: Tren Harian + Moving Average 7-Hari + 95% Confidence Interval Band
    ax1 = axes[0]
    ax1.plot(
        df_harian.index,
        df_harian["Total_Nilai"],
        color="#95a5a6",
        alpha=0.55,
        linewidth=1.1,
        label="Total Nilai Harian (Aktual)",
    )
    ax1.plot(
        df_harian.index,
        df_harian["MA_7_Hari"],
        color="#e74c3c",
        linewidth=2.3,
        label="Moving Average 7-Hari",
    )
    ax1.fill_between(
        df_harian.index,
        df_harian["CI_95_Lower"],
        df_harian["CI_95_Upper"],
        color="#e74c3c",
        alpha=0.22,
        label="95% Confidence Interval (MA-7)",
    )
    ax1.set_title(
        "Tren Nilai Transaksi Harian & Moving Average 7-Hari", fontweight="bold"
    )
    ax1.set_ylabel("Total Nilai (Rp)")
    ax1.legend(loc="upper left")

    # Panel 2: Tren Rata-Rata Harian per Pekan dengan Confidence Interval (Seaborn)
    ax2 = axes[1]
    sns.lineplot(
        data=df_reset,
        x="Minggu_Ke",
        y="Total_Nilai",
        errorbar=("ci", 95),
        marker="o",
        linewidth=2.2,
        color="#2980b9",
        ax=ax2,
        label="Rata-Rata Nilai Harian per Pekan (CI 95%)",
    )
    ax2.set_title(
        "Resampling Mingguan: Tren Nilai Transaksi dengan 95% Confidence Interval",
        fontweight="bold",
    )
    ax2.set_ylabel("Nilai Transaksi (Rp)")
    ax2.set_xlabel("Periode Mingguan")
    ax2.legend(loc="upper left")

    # Panel 3: Perbandingan Agregat Resampling Mingguan vs Bulanan (Total Nilai)
    ax3 = axes[2]
    ax3.plot(
        df_mingguan.index,
        df_mingguan["Total_Nilai"],
        marker="o",
        linestyle="-",
        linewidth=2.0,
        color="#16a085",
        label="Total Nilai Mingguan (Resample W)",
    )
    ax3_twin = ax3.twinx()
    ax3_twin.bar(
        df_bulanan.index,
        df_bulanan["Total_Nilai"],
        width=16,
        alpha=0.28,
        color="#8e44ad",
        label="Total Nilai Bulanan (Resample ME)",
    )
    ax3.set_title(
        "Perbandingan Total Nilai: Frekuensi Mingguan vs Bulanan", fontweight="bold"
    )
    ax3.set_ylabel("Total Mingguan (Rp)", color="#16a085")
    ax3_twin.set_ylabel("Total Bulanan (Rp)", color="#8e44ad")
    ax3.set_xlabel("Tanggal")

    lines_1, labels_1 = ax3.get_legend_handles_labels()
    lines_2, labels_2 = ax3_twin.get_legend_handles_labels()
    ax3.legend(lines_1 + lines_2, labels_1 + labels_2, loc="upper left")

    fig.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def siapkan_csv_transaksi(csv_path: Path, seed: int = 42) -> None:
    """Membuat data simulasi transaksi harian selama 180 hari (6 bulan)."""
    rng = np.random.default_rng(seed=seed)
    tanggal_list = pd.date_range("2026-01-01", periods=180, freq="D")

    rows = []
    for idx, tgl in enumerate(tanggal_list):
        # Pola tren naik + musiman akhir pekan (Sabtu/Minggu lebih ramai)
        tren = 1.0 + (idx / 180.0) * 0.45
        faktor_weekend = 1.32 if tgl.dayofweek >= 5 else 1.0
        jumlah_trx = int(max(15, rng.normal(55 * tren * faktor_weekend, 8)))
        rata_nilai_per_trx = float(rng.normal(225_000, 28_000))
        total_nilai = round(jumlah_trx * max(80_000, rata_nilai_per_trx), 0)

        rows.append(
            {
                "Tanggal": tgl.strftime("%Y-%m-%d"),
                "Jumlah_Transaksi": jumlah_trx,
                "Total_Nilai": int(total_nilai),
            }
        )

    pd.DataFrame(rows).to_csv(csv_path, index=False, encoding="utf-8")


def main() -> None:
    """Menjalankan analisis time-series, menampilkan resampling & menyimpan plot."""
    direktori = Path(__file__).resolve().parent
    csv_path = direktori / "transaksi_harian.csv"
    output_gambar = direktori / "output" / "soal5_analisis_timeseries.png"

    siapkan_csv_transaksi(csv_path)
    hasil = analisis_time_series(csv_path)

    print("=" * 74)
    print("SOAL 5: ANALISIS TIME-SERIES TRANSAKSI HARIAN")
    print("=" * 74)
    print(
        f"Rentang Data : {hasil['df_harian'].index.min().date()} s.d. "
        f"{hasil['df_harian'].index.max().date()} ({len(hasil['df_harian'])} hari)"
    )

    print("\n--- CONTOH MOVING AVERAGE 7-HARI (5 HARI TERAKHIR) ---")
    tail_ma = hasil["df_harian"][
        ["Jumlah_Transaksi", "Total_Nilai", "MA_7_Hari", "CI_95_Lower", "CI_95_Upper"]
    ].tail(5)
    for tgl, row in tail_ma.iterrows():
        print(
            f"  * {tgl.date()} | Trx: {int(row['Jumlah_Transaksi']):>3} | "
            f"Nilai: Rp {row['Total_Nilai']:>10,.0f} | "
            f"MA-7: Rp {row['MA_7_Hari']:>10,.0f} "
            f"(CI95: {row['CI_95_Lower']:,.0f} - {row['CI_95_Upper']:,.0f})"
        )

    print("\n--- RESAMPLING MINGGUAN (5 PEKAN PERTAMA) ---")
    for tgl, row in hasil["df_mingguan"].head(5).iterrows():
        print(
            f"  * Pekan {tgl.date()} | Trx: {int(row['Total_Transaksi']):>4} | "
            f"Total: Rp {row['Total_Nilai']:>12,.0f} | "
            f"Rata/Hari: Rp {row['Rata_Harian_Nilai']:>10,.0f}"
        )

    print("\n--- RESAMPLING BULANAN (SELURUH BULAN) ---")
    for tgl, row in hasil["df_bulanan"].iterrows():
        print(
            f"  * {tgl.strftime('%Y-%m')} | Trx: {int(row['Total_Transaksi']):>5} | "
            f"Total: Rp {row['Total_Nilai']:>13,.0f} | "
            f"Rata/Hari: Rp {row['Rata_Harian_Nilai']:>10,.0f}"
        )

    saved = visualisasi_time_series(hasil, output_gambar)
    print(f"\n[OK] Visualisasi Time-Series disimpan ke: {saved}")
    print("=" * 74)


if __name__ == "__main__":
    main()
