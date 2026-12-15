"""
Soal 3 - Fungsi Konversi CSV ke JSON (convert_csv_to_json)
===========================================================
Mengimplementasikan fungsi ``convert_csv_to_json()`` yang membaca file CSV,
menangani header CSV sebagai key dan setiap baris data sebagai value dalam
list of dictionary, lalu menyimpannya ke file JSON.
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union


def _konversi_nilai_numerik(nilai: str) -> Union[int, float, str]:
    """Mengonversi string angka murni (tanpa leading zero) ke int/float."""
    teks = nilai.strip()
    if not teks:
        return ""

    # Pertahankan kode berawalan '0' seperti '001' atau '0812...' sebagai string
    if teks.isdigit() and (len(teks) == 1 or not teks.startswith("0")):
        return int(teks)

    try:
        if "." in teks and not teks.startswith("00"):
            return float(teks)
    except ValueError:
        pass

    return teks


def convert_csv_to_json(
    csv_path: Union[str, Path],
    json_path: Optional[Union[str, Path]] = None,
    *,
    numeric_fields: Optional[Iterable[str]] = None,
    encoding: str = "utf-8",
    indent: int = 4,
) -> List[Dict[str, Any]]:
    """Mengonversi file CSV menjadi list of dictionary dan menulis ke file JSON.

    Header pada baris pertama CSV dijadikan sebagai key dictionary, dan setiap
    baris data berikutnya menjadi dictionary di dalam list.

    Args:
        csv_path: Lokasi file CSV sumber.
        json_path: Lokasi file JSON output. Jika None, memakai nama file CSV
            dengan ekstensi ``.json``.
        numeric_fields: Nama kolom opsional yang akan dikonversi ke angka
            (int/float). Jika None, semua nilai dipertahankan rapi sebagai string
            kecuali diproses konversi eksplisit.
        encoding: Encoding teks untuk membaca CSV dan menulis JSON.
        indent: Jumlah spasi indentasi output JSON.

    Returns:
        List of dictionary hasil konversi baris CSV.

    Raises:
        FileNotFoundError: Jika ``csv_path`` tidak ditemukan.
        csv.Error: Jika format CSV rusak atau tidak memiliki header.
        ValueError: Jika terdapat baris dengan kolom tidak sesuai header.
    """
    sumber = Path(csv_path)
    if not sumber.exists():
        raise FileNotFoundError(f"File CSV sumber tidak ditemukan: '{sumber}'")

    tujuan = Path(json_path) if json_path is not None else sumber.with_suffix(".json")
    kolom_numerik = set(numeric_fields or [])
    hasil_list: List[Dict[str, Any]] = []

    with sumber.open(mode="r", encoding=encoding, newline="") as file_csv:
        reader = csv.DictReader(file_csv, restkey="__extra__", restval=None)

        if not reader.fieldnames:
            raise csv.Error("File CSV kosong atau baris header tidak ditemukan.")

        header_bersih = [col.strip() for col in reader.fieldnames]
        if any(not col for col in header_bersih):
            raise ValueError("Header CSV mengandung nama kolom kosong.")
        reader.fieldnames = header_bersih

        for nomor_baris, row in enumerate(reader, start=2):
            if "__extra__" in row:
                raise ValueError(
                    f"Baris {nomor_baris}: Jumlah kolom melebihi header "
                    f"({row['__extra__']})."
                )

            item: Dict[str, Any] = {}
            for key in header_bersih:
                raw_val = row.get(key)
                if raw_val is None:
                    raise ValueError(
                        f"Baris {nomor_baris}: Kolom '{key}' hilang atau tidak lengkap."
                    )

                nilai_bersih = raw_val.strip()
                if key in kolom_numerik:
                    item[key] = _konversi_nilai_numerik(nilai_bersih)
                else:
                    item[key] = nilai_bersih

            hasil_list.append(item)

    tujuan.parent.mkdir(parents=True, exist_ok=True)
    with tujuan.open(mode="w", encoding=encoding) as file_json:
        json.dump(hasil_list, file_json, indent=indent, ensure_ascii=False)
        file_json.write("\n")

    return hasil_list


def siapkan_csv_produk(csv_path: Path) -> None:
    """Membuat file CSV sampel berisi daftar produk inventaris."""
    data_produk = [
        ["kode_produk", "nama_produk", "kategori", "harga", "stok"],
        ["PRD-001", "Laptop Pro 14", "Elektronik", "14500000", "12"],
        ["PRD-002", "Mouse Wireless", "Aksesoris", "225000", "45"],
        ["PRD-003", "Keyboard Mekanik", "Aksesoris", "750000", "20"],
        ["PRD-004", "Monitor 27 Inch", "Elektronik", "3850000", "8"],
    ]
    with csv_path.open(mode="w", encoding="utf-8", newline="") as file_csv:
        writer = csv.writer(file_csv)
        writer.writerows(data_produk)


def main() -> None:
    """Demonstrasi konversi file CSV ke format JSON."""
    direktori = Path(__file__).resolve().parent
    file_csv = direktori / "produk_toko.csv"
    file_json = direktori / "produk_toko.json"

    siapkan_csv_produk(file_csv)

    print("=" * 68)
    print("DEMO SOAL 3: KONVERSI CSV KE JSON (convert_csv_to_json)")
    print("=" * 68)

    try:
        hasil = convert_csv_to_json(
            csv_path=file_csv,
            json_path=file_json,
            numeric_fields={"harga", "stok"},
        )
        print(f"[OK] Berhasil mengonversi '{file_csv.name}' -> '{file_json.name}'")
        print(f"Total record terkonversi: {len(hasil)} item\n")
        print("--- ISI FILE JSON HASIL KONVERSI ---")
        print(file_json.read_text(encoding="utf-8"))
    except (FileNotFoundError, csv.Error, ValueError) as err:
        print(f"[ERROR] Konversi gagal: {err}")


if __name__ == "__main__":
    main()
