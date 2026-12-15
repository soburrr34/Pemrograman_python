"""
Soal 6 - Kelas Utilitas FileManager Menggunakan pathlib & Best Practices
========================================================================
Implementasi kelas ``FileManager`` dengan metode:
  - ``read_csv()``
  - ``write_csv()``
  - ``read_json()``
  - ``write_json()``
  - ``backup()``
  - ``restore()``

Menerapkan best practices:
  - Pengelolaan jalur lintas-platform menggunakan ``pathlib.Path``
  - Proteksi path traversal opsional via ``base_dir``
  - Penulisan atomik (*atomic write* via temporary file + replace)
  - Pembuatan direktori induk otomatis (``mkdir(parents=True, exist_ok=True)``)
  - Custom exception terstruktur & logging internal
  - Type hints & docstrings sesuai PEP 8
"""

import csv
import json
import logging
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union


class FileManagerError(Exception):
    """Base exception untuk kesalahan operasional FileManager."""


class PathSecurityError(FileManagerError):
    """Exception saat jalur keluar dari batas direktori dasar (base_dir)."""


class BackupNotFoundError(FileManagerError, FileNotFoundError):
    """Exception saat file backup tidak ditemukan ketika proses restore."""


class FileManager:
    """Kelas utilitas modern untuk manajemen file CSV, JSON, backup, dan restore."""

    def __init__(
        self,
        base_dir: Optional[Union[str, Path]] = None,
        encoding: str = "utf-8",
        logger: Optional[logging.Logger] = None,
    ) -> None:
        """Menginisialisasi instance FileManager.

        Args:
            base_dir: Direktori dasar opsional untuk resolusi path relatif dan
                pengamanan batas direktori. Jika None, memakai path apa adanya.
            encoding: Encoding standar operasi baca/tulis (default ``utf-8``).
            logger: Instance ``logging.Logger`` opsional.
        """
        self.base_dir = Path(base_dir).resolve() if base_dir is not None else None
        self.encoding = encoding
        self.logger = logger or self._default_logger()

    @staticmethod
    def _default_logger() -> logging.Logger:
        """Membuat logger default dengan NullHandler sesuai best practice library."""
        logger = logging.getLogger("FileManager")
        if not logger.handlers:
            logger.addHandler(logging.NullHandler())
        return logger

    def _resolve_path(self, filepath: Union[str, Path]) -> Path:
        """Menyelesaikan path dan memvalidasi keamanannya terhadap base_dir."""
        target = Path(filepath)
        if self.base_dir is None:
            return target.resolve()

        kandidat = (
            target.resolve()
            if target.is_absolute()
            else (self.base_dir / target).resolve()
        )
        if not kandidat.is_relative_to(self.base_dir):
            raise PathSecurityError(
                f"Akses path ditolak (di luar base_dir): '{filepath}'"
            )
        return kandidat

    def _atomic_write_text(self, target: Path, writer_fn: Any) -> Path:
        """Menulis konten ke file sementara lalu mengganti file target secara atomik."""
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(
            dir=target.parent,
            prefix=f".{target.stem}_",
            suffix=".tmp",
        )
        temp_path = Path(temp_name)
        try:
            with open(fd, mode="w", encoding=self.encoding, newline="") as handle:
                writer_fn(handle)
            temp_path.replace(target)
            return target
        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise

    def read_csv(
        self,
        filepath: Union[str, Path],
        *,
        delimiter: str = ",",
        required_columns: Optional[Iterable[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Membaca file CSV dan mengembalikannya sebagai list of dictionary.

        Raises:
            FileNotFoundError: Jika file tidak ditemukan.
            csv.Error: Jika file CSV kosong atau korup.
            ValueError: Jika kolom wajib tidak ditemukan.
        """
        target = self._resolve_path(filepath)
        if not target.is_file():
            raise FileNotFoundError(f"File CSV tidak ditemukan: '{target}'")

        with target.open(mode="r", encoding=self.encoding, newline="") as file_csv:
            reader = csv.DictReader(
                file_csv, delimiter=delimiter, restkey="__extra__", restval=None
            )
            if not reader.fieldnames:
                raise csv.Error(f"File CSV '{target.name}' kosong atau tanpa header.")

            header = [col.strip() for col in reader.fieldnames]
            reader.fieldnames = header

            if required_columns is not None:
                kolom_wajib = set(required_columns)
                if not kolom_wajib.issubset(set(header)):
                    hilang = sorted(kolom_wajib - set(header))
                    raise ValueError(f"Kolom wajib CSV hilang: {hilang}")

            hasil: List[Dict[str, Any]] = []
            for no_baris, row in enumerate(reader, start=2):
                if "__extra__" in row:
                    raise csv.Error(
                        f"Baris {no_baris} pada '{target.name}' "
                        "memiliki kolom berlebih."
                    )
                hasil.append(
                    {
                        k: (v.strip() if isinstance(v, str) else v)
                        for k, v in row.items()
                    }
                )

        self.logger.info("read_csv berhasil: %s (%d baris)", target, len(hasil))
        return hasil

    def write_csv(
        self,
        filepath: Union[str, Path],
        data: List[Dict[str, Any]],
        *,
        fieldnames: Optional[List[str]] = None,
        delimiter: str = ",",
    ) -> Path:
        """Menulis list of dictionary ke file CSV secara atomik.

        Raises:
            ValueError: Jika data kosong dan ``fieldnames`` tidak diberikan.
        """
        target = self._resolve_path(filepath)
        if not data and not fieldnames:
            raise ValueError(
                "Data kosong; berikan parameter 'fieldnames' secara eksplisit."
            )

        kolom = fieldnames if fieldnames is not None else list(data[0].keys())

        def _tulis_csv(handle: Any) -> None:
            writer = csv.DictWriter(
                handle, fieldnames=kolom, delimiter=delimiter, extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(data)

        self._atomic_write_text(target, _tulis_csv)
        self.logger.info("write_csv berhasil: %s (%d baris)", target, len(data))
        return target

    def read_json(self, filepath: Union[str, Path]) -> Any:
        """Membaca dan mem-parse file JSON.

        Raises:
            FileNotFoundError: Jika file tidak ditemukan.
            json.JSONDecodeError: Jika isi file bukan JSON valid.
        """
        target = self._resolve_path(filepath)
        if not target.is_file():
            raise FileNotFoundError(f"File JSON tidak ditemukan: '{target}'")

        with target.open(mode="r", encoding=self.encoding) as file_json:
            data = json.load(file_json)

        self.logger.info("read_json berhasil: %s", target)
        return data

    def write_json(
        self,
        filepath: Union[str, Path],
        data: Any,
        *,
        indent: int = 4,
        sort_keys: bool = False,
    ) -> Path:
        """Menyimpan data Python ke file JSON secara atomik."""
        target = self._resolve_path(filepath)

        def _tulis_json(handle: Any) -> None:
            json.dump(
                data,
                handle,
                indent=indent,
                sort_keys=sort_keys,
                ensure_ascii=False,
            )
            handle.write("\n")

        self._atomic_write_text(target, _tulis_json)
        self.logger.info("write_json berhasil: %s", target)
        return target

    def backup(
        self,
        filepath: Union[str, Path],
        backup_dir: Optional[Union[str, Path]] = None,
    ) -> Path:
        """Membuat salinan backup file dengan timestamp unik.

        Args:
            filepath: File yang akan di-backup.
            backup_dir: Direktori tujuan backup. Jika None, disimpan ke
                subdirektori ``backups/`` di sebelah file sumber.

        Returns:
            Path file backup yang berhasil dibuat.
        """
        sumber = self._resolve_path(filepath)
        if not sumber.is_file():
            raise FileNotFoundError(
                f"File yang akan di-backup tidak ditemukan: '{sumber}'"
            )

        tujuan_dir = (
            self._resolve_path(backup_dir)
            if backup_dir is not None
            else sumber.parent / "backups"
        )
        tujuan_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        nama_backup = f"{sumber.stem}_{timestamp}{sumber.suffix}.bak"
        tujuan_backup = tujuan_dir / nama_backup

        shutil.copy2(sumber, tujuan_backup)
        self.logger.info("backup berhasil: %s -> %s", sumber, tujuan_backup)
        return tujuan_backup

    def restore(
        self,
        backup_path: Union[str, Path],
        target_path: Union[str, Path],
        *,
        overwrite: bool = True,
        safety_backup: bool = False,
    ) -> Path:
        """Memulihkan file dari file backup ke lokasi target.

        Args:
            backup_path: Path file backup (``.bak``).
            target_path: Path file target yang dipulihkan.
            overwrite: Izinkan menimpa file target jika sudah ada.
            safety_backup: Jika True dan target sudah ada, buat backup keamanan
                sebelum menimpa target.

        Returns:
            Path file target yang telah dipulihkan.

        Raises:
            BackupNotFoundError: Jika ``backup_path`` tidak ditemukan.
            FileExistsError: Jika target ada dan ``overwrite=False``.
        """
        sumber_backup = self._resolve_path(backup_path)
        target = self._resolve_path(target_path)

        if not sumber_backup.is_file():
            raise BackupNotFoundError(f"File backup tidak ditemukan: '{sumber_backup}'")

        if target.exists():
            if not overwrite:
                raise FileExistsError(
                    f"Target '{target}' sudah ada dan overwrite=False."
                )
            if safety_backup:
                self.backup(target)

        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sumber_backup, target)
        self.logger.info("restore berhasil: %s -> %s", sumber_backup, target)
        return target


def _konfigurasi_logger_demo() -> logging.Logger:
    """Membuat logger konsol sederhana untuk demonstrasi FileManager."""
    logger = logging.getLogger("FileManagerDemo")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", "%H:%M:%S")
        )
        logger.addHandler(handler)
    return logger


def main() -> None:
    """Demonstrasi lengkap seluruh metode kelas FileManager."""
    direktori_kerja = Path(__file__).resolve().parent / "workspace_fm"
    fm = FileManager(base_dir=direktori_kerja, logger=_konfigurasi_logger_demo())

    print("=" * 72)
    print("DEMO SOAL 6: UTILITAS FILE MANAGER (PATHLIB + BEST PRACTICES)")
    print("=" * 72)

    # 1. Operasi write_csv & read_csv
    data_buku = [
        {"kode": "BK01", "judul": "Clean Code", "stok": "5"},
        {"kode": "BK02", "judul": "Python Cookbook", "stok": "8"},
    ]
    csv_rel = Path("data/buku.csv")
    fm.write_csv(csv_rel, data_buku)
    hasil_csv = fm.read_csv(csv_rel, required_columns={"kode", "judul", "stok"})
    assert hasil_csv == data_buku
    print(f"[VERIFIKASI CSV] Dibaca {len(hasil_csv)} baris: {hasil_csv}")

    # 2. Operasi write_json & read_json
    konfig = {"app": "Perpustakaan", "versi": 1, "aktif": True}
    json_rel = Path("config/app.json")
    fm.write_json(json_rel, konfig)
    hasil_json = fm.read_json(json_rel)
    assert hasil_json == konfig
    print(f"[VERIFIKASI JSON] Data terbaca: {hasil_json}")

    # 3. Operasi backup()
    backup_file = fm.backup(json_rel, backup_dir=Path("backups"))
    print(f"[BACKUP] File cadangan dibuat: {backup_file.name}")

    # 4. Simulasi modifikasi/kerusakan pada file asli lalu restore()
    fm.write_json(json_rel, {"app": "CORRUPT_DATA", "versi": 999, "aktif": False})
    print(f"[SIMULASI KERUSAKAN] Isi sekarang: {fm.read_json(json_rel)}")

    fm.restore(backup_file, json_rel, overwrite=True)
    hasil_restore = fm.read_json(json_rel)
    assert hasil_restore == konfig
    print(f"[VERIFIKASI RESTORE] Isi setelah dipulihkan: {hasil_restore}")

    # 5. Demonstrasi Keamanan Path Traversal & Error Handling
    print("\n--- UJI PENANGANAN ERROR & KEAMANAN ---")
    try:
        fm.read_json("../rahasia.json")
    except PathSecurityError as err:
        print(f"[TERTANGKAP PathSecurityError] {err}")

    try:
        fm.restore(Path("backups/tidak_ada.bak"), json_rel)
    except BackupNotFoundError as err:
        print(f"[TERTANGKAP BackupNotFoundError] {err}")

    try:
        fm.restore(backup_file, json_rel, overwrite=False)
    except FileExistsError as err:
        print(f"[TERTANGKAP FileExistsError] {err}")

    print("=" * 72)


if __name__ == "__main__":
    main()
