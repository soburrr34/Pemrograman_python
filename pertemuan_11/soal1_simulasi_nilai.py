"""
Soal 1 - Simulasi Distribusi Nilai Ujian Menggunakan NumPy & Matplotlib
========================================================================
Mensimulasikan 10.000 nilai ujian berdistribusi normal (mean=75, std=10),
menghitung persentase nilai A (>85), B (70-85), C (55-70), dan D (<55),
serta memvisualisasikan distribusinya menggunakan histogram Matplotlib.
"""

from pathlib import Path
from typing import Dict, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


def simulasi_nilai_ujian(
    jumlah_data: int = 10_000,
    mean: float = 75.0,
    std: float = 10.0,
    seed: int = 42,
) -> np.ndarray:
    """Menghasilkan sampel nilai ujian berdistribusi normal.

    Args:
        jumlah_data: Jumlah mahasiswa yang disimulasikan.
        mean: Rata-rata distribusi normal.
        std: Standar deviasi distribusi normal.
        seed: Seed RNG untuk reproduksibilitas.

    Returns:
        Array NumPy berisi nilai ujian simulasi.
    """
    rng = np.random.default_rng(seed=seed)
    return rng.normal(loc=mean, scale=std, size=jumlah_data)


def hitung_persentase_grade(
    nilai: np.ndarray,
) -> Dict[str, Tuple[int, float]]:
    """Menghitung jumlah dan persentase mahasiswa pada setiap kategori nilai.

    Kategori:
        - A : > 85
        - B : 70 s.d. 85
        - C : 55 s.d. < 70
        - D : < 55
    """
    total = nilai.size
    mask_a = nilai > 85.0
    mask_b = (nilai >= 70.0) & (nilai <= 85.0)
    mask_c = (nilai >= 55.0) & (nilai < 70.0)
    mask_d = nilai < 55.0

    kategori = {
        "A (>85)": int(np.sum(mask_a)),
        "B (70-85)": int(np.sum(mask_b)),
        "C (55-70)": int(np.sum(mask_c)),
        "D (<55)": int(np.sum(mask_d)),
    }

    return {
        label: (jumlah, (jumlah / total) * 100.0) for label, jumlah in kategori.items()
    }


def visualisasi_histogram(
    nilai: np.ndarray,
    ringkasan_grade: Dict[str, Tuple[int, float]],
    output_path: Path,
    mean_target: float = 75.0,
    std_target: float = 10.0,
) -> Path:
    """Membuat histogram distribusi nilai beserta garis batas grade & kurva normal."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(11, 6.5))

    # Histogram density agar sejajar dengan kurva PDF teoritis
    counts, bins, patches = ax.hist(
        nilai,
        bins=40,
        density=True,
        alpha=0.82,
        edgecolor="white",
        linewidth=0.7,
    )

    # Beri warna batang histogram sesuai zona grade berdasarkan titik tengah bin
    for bin_kiri, bin_kanan, patch in zip(bins[:-1], bins[1:], patches):
        tengah = (bin_kiri + bin_kanan) / 2.0
        if tengah > 85.0:
            patch.set_facecolor("#2ecc71")
        elif tengah >= 70.0:
            patch.set_facecolor("#3498db")
        elif tengah >= 55.0:
            patch.set_facecolor("#f39c12")
        else:
            patch.set_facecolor("#e74c3c")

    # Kurva PDF Distribusi Normal Teoritis
    x_grid = np.linspace(nilai.min() - 2, nilai.max() + 2, 400)
    pdf = (1.0 / (std_target * np.sqrt(2.0 * np.pi))) * np.exp(
        -0.5 * ((x_grid - mean_target) / std_target) ** 2
    )
    ax.plot(
        x_grid,
        pdf,
        color="#1f2d3d",
        linewidth=2.2,
        linestyle="-",
        label=f"Kurva Normal (mean={mean_target:.0f}, std={std_target:.0f})",
    )

    # Garis vertikal batas grade
    batas_grade = [
        (55.0, "#c0392b", "Batas C / D (55)"),
        (70.0, "#d35400", "Batas B / C (70)"),
        (85.0, "#1e8449", "Batas A / B (85)"),
    ]
    for nilai_batas, warna, keterangan in batas_grade:
        ax.axvline(
            nilai_batas,
            color=warna,
            linestyle="--",
            linewidth=1.6,
            label=keterangan,
        )

    # Kotak ringkasan persentase pada pojok grafik
    teks_ringkasan = "\n".join(
        f"{label:<10}: {jml:>5,} ({pct:5.2f}%)"
        for label, (jml, pct) in ringkasan_grade.items()
    )
    ax.text(
        0.02,
        0.96,
        f"Ringkasan Grade (N={nilai.size:,}):\n{teks_ringkasan}",
        transform=ax.transAxes,
        fontsize=9.5,
        family="monospace",
        verticalalignment="top",
        bbox={"boxstyle": "round,pad=0.5", "facecolor": "#f8f9fa", "alpha": 0.92},
    )

    ax.set_title(
        "Distribusi Simulasi 10.000 Nilai Ujian (Normal: mean=75, std=10)",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.set_xlabel("Nilai Ujian", fontsize=11)
    ax.set_ylabel("Kepadatan Probabilitas (Density)", fontsize=11)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend(loc="upper right", fontsize=9)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def main() -> None:
    """Menjalankan simulasi, menampilkan statistik, dan menyimpan histogram."""
    direktori = Path(__file__).resolve().parent
    output_gambar = direktori / "output" / "soal1_distribusi_nilai.png"

    nilai = simulasi_nilai_ujian(jumlah_data=10_000, mean=75.0, std=10.0, seed=42)
    ringkasan = hitung_persentase_grade(nilai)

    print("=" * 66)
    print("SOAL 1: SIMULASI 10.000 NILAI UJIAN (DISTRIBUSI NORMAL)")
    print("=" * 66)
    print(f"Jumlah Sampel       : {nilai.size:,} mahasiswa")
    print(f"Mean Aktual         : {np.mean(nilai):.2f} (Target: 75.00)")
    print(f"Std Deviasi Aktual  : {np.std(nilai):.2f} (Target: 10.00)")
    print(f"Median              : {np.median(nilai):.2f}")
    print(f"Nilai Min / Max     : {np.min(nilai):.2f} / {np.max(nilai):.2f}")
    print("-" * 66)
    print(f"{'Grade':<15} {'Jumlah Mahasiswa':>18} {'Persentase':>18}")
    print("-" * 66)
    total_pct = 0.0
    for label, (jumlah, pct) in ringkasan.items():
        total_pct += pct
        print(f"{label:<15} {jumlah:>18,} {pct:>17.2f}%")
    print("-" * 66)
    print(f"{'Total':<15} {nilai.size:>18,} {total_pct:>17.2f}%")

    saved = visualisasi_histogram(nilai, ringkasan, output_gambar)
    print(f"\n[OK] Histogram berhasil disimpan ke: {saved}")
    print("=" * 66)


if __name__ == "__main__":
    main()
