"""
Soal 6 - Pipeline Laporan Data Otomatis generate_report(data_path, output_dir)
==============================================================================
Mengimplementasikan fungsi ``generate_report(data_path, output_dir)`` yang
menjalankan pipeline data lengkap:
  1. Baca data (CSV/JSON) dengan penanganan error komprehensif.
  2. Pembersihan data (missing values, baris duplikat, konversi tipe data).
  3. Analisis statistik deskriptif, matriks korelasi, dan grouping kategorikal.
  4. Pembuatan laporan visual ke ``output_dir``:
       - Heatmap korelasi
       - Pairplot antar variabel numerik
       - Bar plot agregasi per kategori
  5. Penyusunan ringkasan teks lengkap (``summary_report.txt``).
"""

from pathlib import Path
from typing import Any, Dict, List, Union

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402


def _baca_dataset(sumber: Path) -> pd.DataFrame:
    """Membaca file dataset CSV atau JSON dengan validasi keberadaan & format."""
    if not sumber.exists() or not sumber.is_file():
        raise FileNotFoundError(f"File data tidak ditemukan: '{sumber}'")

    ekstensi = sumber.suffix.lower()
    if ekstensi == ".csv":
        df = pd.read_csv(sumber)
    elif ekstensi == ".json":
        df = pd.read_json(sumber)
    else:
        raise ValueError(
            f"Format file '{ekstensi}' tidak didukung. Gunakan .csv atau .json."
        )

    if df.empty:
        raise ValueError(f"Dataset pada '{sumber.name}' kosong (0 baris).")
    return df


def _bersihkan_dataset(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Membersihkan duplikat, missing values, dan memperbaiki tipe data."""
    df = df_raw.copy()
    baris_awal = len(df)
    missing_awal = int(df.isna().sum().sum())

    # 1. Hapus duplikat
    df = df.drop_duplicates().copy()
    duplikat_dihapus = baris_awal - len(df)

    # 2. Konversi kolom tanggal jika ada
    for col in df.columns:
        if "tanggal" in col.lower() or "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # 3. Coba konversi string angka yang mungkin kotor menjadi tipe numerik
    for col in df.select_dtypes(include=["object"]).columns:
        kandidat = df[col].astype(str).str.replace(",", "", regex=False).str.strip()
        konversi = pd.to_numeric(kandidat, errors="coerce")
        # Jika mayoritas nilai non-null berhasil jadi angka, pakai tipe numerik
        rasio_numerik = konversi.notna().sum() / max(1, df[col].notna().sum())
        if rasio_numerik >= 0.8:
            df[col] = konversi

    # 4. Penanganan missing values:
    #    - Kolom numerik -> imputasi median
    #    - Kolom kategorikal/teks -> imputasi modus (atau 'Tidak Diketahui')
    #    - Kolom tanggal -> drop baris jika NaT
    kolom_tanggal = df.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns
    if len(kolom_tanggal) > 0:
        df = df.dropna(subset=list(kolom_tanggal)).copy()

    for col in df.select_dtypes(include=[np.number]).columns:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    for col in df.select_dtypes(include=["object", "category"]).columns:
        df[col] = df[col].astype(str).str.strip()
        df.loc[df[col].isin(["nan", "None", ""]), col] = np.nan
        if df[col].isna().any():
            modus = df[col].mode()
            isi_default = modus.iloc[0] if not modus.empty else "Tidak Diketahui"
            df[col] = df[col].fillna(isi_default)

    audit = {
        "baris_awal": baris_awal,
        "missing_awal": missing_awal,
        "duplikat_dihapus": duplikat_dihapus,
        "baris_akhir": len(df),
        "missing_akhir": int(df.isna().sum().sum()),
    }
    return df, audit


def generate_report(
    data_path: Union[str, Path],
    output_dir: Union[str, Path],
) -> Dict[str, Any]:
    """Menjalankan pipeline data lengkap dan menyimpan visualisasi + summary text.

    Args:
        data_path: Path file dataset input (CSV/JSON).
        output_dir: Direktori penyimpanan laporan visual & summary_report.txt.

    Returns:
        Dictionary hasil pipeline berisi status, ringkasan teks, path file output,
        dan metadata audit pembersihan (atau detail error jika gagal).
    """
    sumber = Path(data_path)
    tujuan = Path(output_dir)

    try:
        # 1. Baca Data
        df_raw = _baca_dataset(sumber)

        # 2. Bersihkan Data
        df_clean, audit = _bersihkan_dataset(df_raw)
        if df_clean.empty:
            raise ValueError("Tidak ada baris tersisa setelah pembersihan data.")

        kolom_numerik: List[str] = df_clean.select_dtypes(
            include=[np.number]
        ).columns.tolist()
        kolom_kategori: List[str] = [
            col
            for col in df_clean.select_dtypes(include=["object", "category"]).columns
            if 1 < df_clean[col].nunique() <= 15
        ]

        if len(kolom_numerik) < 2:
            raise ValueError(
                "Dataset membutuhkan minimal 2 kolom numerik untuk korelasi & pairplot."
            )

        tujuan.mkdir(parents=True, exist_ok=True)

        # 3. Analisis Deskriptif, Korelasi, & Grouping
        statistik_deskriptif = df_clean[kolom_numerik].describe().round(2)
        korelasi = df_clean[kolom_numerik].corr().round(3)

        kolom_grup = kolom_kategori[0] if kolom_kategori else None
        metrik_utama = kolom_numerik[-1]
        if kolom_grup is not None:
            agregasi_grup = (
                df_clean.groupby(kolom_grup, as_index=False)
                .agg(
                    Jumlah=(kolom_numerik[0], "count"),
                    Rata_Metrik_Utama=(metrik_utama, "mean"),
                    Total_Metrik_Utama=(metrik_utama, "sum"),
                )
                .sort_values("Rata_Metrik_Utama", ascending=False)
                .reset_index(drop=True)
            )
        else:
            agregasi_grup = pd.DataFrame()

        # 4. Hasilkan Laporan Visual (Heatmap, Pairplot, Bar Plot Agregasi)
        sns.set_theme(style="whitegrid")
        output_files: Dict[str, Path] = {}

        # (a) Heatmap Korelasi
        heatmap_path = tujuan / "heatmap_korelasi.png"
        fig_hm, ax_hm = plt.subplots(figsize=(9, 7))
        sns.heatmap(
            korelasi,
            annot=True,
            fmt=".2f",
            cmap="coolwarm",
            center=0,
            square=True,
            linewidths=0.5,
            ax=ax_hm,
        )
        ax_hm.set_title("Heatmap Korelasi Variabel Numerik", fontweight="bold", pad=12)
        fig_hm.tight_layout()
        fig_hm.savefig(heatmap_path, dpi=150)
        plt.close(fig_hm)
        output_files["heatmap"] = heatmap_path

        # (b) Pairplot
        pairplot_path = tujuan / "pairplot_variabel.png"
        fitur_pairplot = kolom_numerik[:5]
        vars_pairplot = (
            fitur_pairplot + [kolom_grup] if kolom_grup is not None else fitur_pairplot
        )
        grid = sns.pairplot(
            df_clean[vars_pairplot],
            hue=kolom_grup,
            diag_kind="kde",
            corner=False,
        )
        grid.fig.suptitle(
            "Pairplot Hubungan Antar Variabel Numerik",
            y=1.02,
            fontweight="bold",
        )
        grid.savefig(pairplot_path, dpi=140, bbox_inches="tight")
        plt.close("all")
        output_files["pairplot"] = pairplot_path

        # (c) Bar Plot Agregasi
        barplot_path = tujuan / "barplot_agregasi.png"
        fig_bar, ax_bar = plt.subplots(figsize=(10, 6))
        if kolom_grup is not None and not agregasi_grup.empty:
            sns.barplot(
                data=agregasi_grup,
                x=kolom_grup,
                y="Rata_Metrik_Utama",
                hue=kolom_grup,
                palette="viridis",
                legend=False,
                ax=ax_bar,
            )
            for bar in ax_bar.patches:
                tinggi = bar.get_height()
                if tinggi > 0:
                    ax_bar.text(
                        bar.get_x() + bar.get_width() / 2.0,
                        tinggi * 1.02,
                        f"{tinggi:,.2f}",
                        ha="center",
                        fontsize=9,
                        fontweight="bold",
                    )
            ax_bar.set_title(
                f"Rata-Rata {metrik_utama} Berdasarkan {kolom_grup}",
                fontweight="bold",
            )
            ax_bar.set_ylabel(f"Rata-Rata {metrik_utama}")
            ax_bar.set_xlabel(kolom_grup)
            ax_bar.set_ylim(0, agregasi_grup["Rata_Metrik_Utama"].max() * 1.16)
        else:
            rata_fitur = df_clean[kolom_numerik].mean().reset_index()
            rata_fitur.columns = ["Variabel", "Rata_Rata"]
            sns.barplot(data=rata_fitur, x="Variabel", y="Rata_Rata", ax=ax_bar)
            ax_bar.set_title("Rata-Rata Nilai Variabel Numerik", fontweight="bold")
        fig_bar.tight_layout()
        fig_bar.savefig(barplot_path, dpi=150)
        plt.close(fig_bar)
        output_files["barplot"] = barplot_path

        # 5. Summary Text
        garis = "=" * 72
        bagian_grup = (
            agregasi_grup.to_string(index=False)
            if not agregasi_grup.empty
            else "(Tidak ada kolom kategorikal untuk grouping)"
        )
        summary_text = "\n".join(
            [
                garis,
                "LAPORAN ANALISIS DATA OTOMATIS (SUMMARY REPORT)",
                garis,
                f"Sumber Dataset : {sumber}",
                f"Direktori Output: {tujuan}",
                "",
                "1. AUDIT PEMBERSIHAN DATA",
                f"   - Baris awal           : {audit['baris_awal']}",
                f"   - Missing value awal   : {audit['missing_awal']}",
                f"   - Duplikat dihapus     : {audit['duplikat_dihapus']}",
                f"   - Baris bersih akhir   : {audit['baris_akhir']}",
                f"   - Missing value akhir  : {audit['missing_akhir']}",
                "",
                "2. STATISTIK DESKRIPTIF",
                statistik_deskriptif.to_string(),
                "",
                "3. MATRIKS KORELASI",
                korelasi.to_string(),
                "",
                f"4. AGREGASI GROUPING ({kolom_grup or '-'})",
                bagian_grup,
                "",
                "5. FILE VISUAL YANG DIHASILKAN",
                f"   - Heatmap Korelasi : {heatmap_path.name}",
                f"   - Pairplot Variabel: {pairplot_path.name}",
                f"   - Bar Plot Agregasi: {barplot_path.name}",
                garis,
            ]
        )

        summary_path = tujuan / "summary_report.txt"
        summary_path.write_text(summary_text, encoding="utf-8")
        output_files["summary"] = summary_path

        return {
            "status": "success",
            "audit": audit,
            "output_files": output_files,
            "summary_text": summary_text,
        }

    except (
        FileNotFoundError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        ValueError,
        OSError,
    ) as err:
        pesan_error = f"[{type(err).__name__}] Gagal menghasilkan laporan: {err}"
        print(pesan_error)
        return {
            "status": "error",
            "error_type": type(err).__name__,
            "error_message": str(err),
            "summary_text": pesan_error,
        }

    except Exception as err:
        pesan_error = f"[UnexpectedError - {type(err).__name__}] {err}"
        print(pesan_error)
        return {
            "status": "error",
            "error_type": type(err).__name__,
            "error_message": str(err),
            "summary_text": pesan_error,
        }


def siapkan_dataset_performa(csv_path: Path, seed: int = 42) -> None:
    """Membuat dataset performa karyawan lengkap dengan kotoran (missing & duplikat)."""
    rng = np.random.default_rng(seed=seed)
    departemen_list = ["Engineering", "Data & AI", "Product", "Marketing"]

    rows = []
    for idx in range(1, 61):
        dept = departemen_list[idx % len(departemen_list)]
        pengalaman = round(float(rng.uniform(1.0, 11.0)), 1)
        pelatihan = int(rng.integers(10, 65))
        skor = round(
            float(
                np.clip(
                    62.0 + pengalaman * 1.9 + pelatihan * 0.25 + rng.normal(0, 4.5),
                    55.0,
                    99.0,
                )
            ),
            1,
        )
        bonus_dept = {"Engineering": 3.5, "Data & AI": 4.0, "Product": 2.5}.get(
            dept, 0.5
        )
        gaji_juta = round(
            float(
                7.5 + pengalaman * 1.25 + skor * 0.04 + bonus_dept + rng.normal(0, 1.0)
            ),
            2,
        )
        rows.append(
            {
                "Departemen": dept,
                "Pengalaman_Tahun": pengalaman,
                "Jam_Pelatihan": pelatihan,
                "Skor_Kinerja": skor,
                "Gaji_Juta": gaji_juta,
            }
        )

    df = pd.DataFrame(rows)
    # Sisipkan missing values dan duplikat untuk menguji pembersihan
    df.loc[4, "Jam_Pelatihan"] = np.nan
    df.loc[19, "Skor_Kinerja"] = np.nan
    df.loc[32, "Departemen"] = np.nan
    df = pd.concat([df, df.iloc[[0, 7, 15]]], ignore_index=True)
    df.to_csv(csv_path, index=False, encoding="utf-8")


def main() -> None:
    """Mendemonstrasikan pipeline generate_report() beserta penanganan error."""
    direktori = Path(__file__).resolve().parent
    dataset_path = direktori / "dataset_performa_karyawan.csv"
    output_dir = direktori / "output" / "soal6_report"

    siapkan_dataset_performa(dataset_path)

    print("1. MENJALANKAN PIPELINE UTAMA generate_report()...")
    hasil = generate_report(dataset_path, output_dir)
    if hasil["status"] == "success":
        print(hasil["summary_text"])

    print("\n2. MENGUJI PENANGANAN ERROR (FILE TIDAK DITEMUKAN)...")
    hasil_missing = generate_report(direktori / "tidak_ada.csv", output_dir)
    print(f"   Status dikembalikan: {hasil_missing['status']}")

    print("\n3. MENGUJI PENANGANAN ERROR (FORMAT TIDAK DIDUKUNG)...")
    bad_ext = direktori / "dummy_invalid.txt"
    bad_ext.write_text("bukan csv", encoding="utf-8")
    hasil_ext = generate_report(bad_ext, output_dir)
    print(f"   Status dikembalikan: {hasil_ext['status']}")
    bad_ext.unlink()


if __name__ == "__main__":
    main()
