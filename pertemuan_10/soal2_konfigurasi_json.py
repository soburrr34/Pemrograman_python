"""
Soal 2 - Membaca, Memodifikasi, dan Menyimpan Konfigurasi JSON
==============================================================
Program untuk membaca file JSON konfigurasi sistem, memodifikasi nilai
konfigurasi tertentu, lalu menyimpannya kembali ke file JSON.
Menerapkan penanganan error lengkap untuk ``FileNotFoundError`` dan
``json.JSONDecodeError``.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


def baca_konfigurasi(config_path: Path) -> Optional[Dict[str, Any]]:
    """Membaca konfigurasi sistem dari file JSON.

    Args:
        config_path: Path file JSON konfigurasi.

    Returns:
        Dictionary konfigurasi jika berhasil, atau None jika terjadi error.
    """
    try:
        with config_path.open(mode="r", encoding="utf-8") as file_json:
            data = json.load(file_json)

        if not isinstance(data, dict):
            raise ValueError("Struktur root JSON konfigurasi harus berupa object/dict.")

        print(f"[OK] Konfigurasi berhasil dibaca dari '{config_path.name}'.")
        return data

    except FileNotFoundError as err:
        print("[ERROR - FileNotFoundError]")
        print(f"  -> File konfigurasi '{config_path}' tidak ditemukan.")
        print(f"  -> Detail: {err}")
        return None

    except json.JSONDecodeError as err:
        print("[ERROR - json.JSONDecodeError]")
        print(f"  -> Format JSON pada '{config_path.name}' tidak valid!")
        print(f"  -> Detail: {err.msg} (baris {err.lineno}, kolom {err.colno})")
        return None

    except (OSError, ValueError) as err:
        print(f"[ERROR - {type(err).__name__}]")
        print(f"  -> Terjadi kesalahan saat membaca konfigurasi: {err}")
        return None


def simpan_konfigurasi(config_path: Path, data: Dict[str, Any]) -> bool:
    """Menyimpan dictionary konfigurasi kembali ke file JSON.

    Args:
        config_path: Path tujuan file JSON.
        data: Dictionary konfigurasi yang akan disimpan.

    Returns:
        True jika penyimpanan sukses, False jika gagal.
    """
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with config_path.open(mode="w", encoding="utf-8") as file_json:
            json.dump(data, file_json, indent=4, ensure_ascii=False)
            file_json.write("\n")

        print(f"[OK] Konfigurasi berhasil disimpan ke '{config_path.name}'.")
        return True

    except (TypeError, OSError) as err:
        print(f"[ERROR - {type(err).__name__}] Gagal menyimpan JSON: {err}")
        return False


def perbarui_konfigurasi_sistem(
    config_path: Path,
    app_mode: str = "production",
    debug: bool = False,
    max_connections: int = 100,
) -> Optional[Dict[str, Any]]:
    """Membaca file konfigurasi, memodifikasi nilainya, dan menyimpan ulang."""
    konfigurasi = baca_konfigurasi(config_path)
    if konfigurasi is None:
        return None

    print("\n--- KONFIGURASI SEBELUM MODIFIKASI ---")
    print(json.dumps(konfigurasi, indent=4, ensure_ascii=False))

    # Modifikasi beberapa nilai konfigurasi sistem
    aplikasi = konfigurasi.setdefault("aplikasi", {})
    aplikasi["environment"] = app_mode
    aplikasi["debug"] = debug

    server = konfigurasi.setdefault("server", {})
    server["max_connections"] = max_connections

    konfigurasi["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not simpan_konfigurasi(config_path, konfigurasi):
        return None

    # Baca ulang untuk verifikasi persistensi perubahan
    hasil_verifikasi = baca_konfigurasi(config_path)
    if hasil_verifikasi is not None:
        print("\n--- KONFIGURASI SESUDAH MODIFIKASI & DISIMPAN ULANG ---")
        print(json.dumps(hasil_verifikasi, indent=4, ensure_ascii=False))

    return hasil_verifikasi


def siapkan_file_uji(direktori: Path) -> Dict[str, Path]:
    """Menyiapkan file konfigurasi JSON valid, rusak, dan path non-eksisten."""
    path_valid = direktori / "config_sistem.json"
    config_awal = {
        "aplikasi": {
            "nama": "Sistem Informasi Akademik",
            "versi": "2.1.0",
            "environment": "development",
            "debug": True,
        },
        "database": {
            "host": "localhost",
            "port": 5432,
            "nama_db": "siakad_prod",
        },
        "server": {
            "host": "0.0.0.0",
            "port": 8080,
            "max_connections": 25,
        },
        "last_updated": "2026-12-01 08:00:00",
    }
    simpan_konfigurasi(path_valid, config_awal)

    path_rusak = direktori / "config_rusak.json"
    path_rusak.write_text(
        '{\n  "aplikasi": {\n    "nama": "SIKAD",\n    "port": 8080,\n',
        encoding="utf-8",
    )

    path_hilang = direktori / "config_tidak_ada.json"
    if path_hilang.exists():
        path_hilang.unlink()

    return {
        "valid": path_valid,
        "rusak": path_rusak,
        "hilang": path_hilang,
    }


def main() -> None:
    """Demonstrasi pembacaan, modifikasi, dan error handling JSON."""
    direktori = Path(__file__).resolve().parent
    files = siapkan_file_uji(direktori)

    print("\n" + "=" * 68)
    print("SKENARIO 1: BACA, MODIFIKASI, DAN SIMPAN ULANG FILE JSON VALID")
    print("=" * 68)
    perbarui_konfigurasi_sistem(
        files["valid"],
        app_mode="production",
        debug=False,
        max_connections=150,
    )

    print("\n" + "=" * 68)
    print("SKENARIO 2: PENANGANAN FileNotFoundError")
    print("=" * 68)
    baca_konfigurasi(files["hilang"])

    print("\n" + "=" * 68)
    print("SKENARIO 3: PENANGANAN json.JSONDecodeError (JSON RUSAK)")
    print("=" * 68)
    baca_konfigurasi(files["rusak"])


if __name__ == "__main__":
    main()
