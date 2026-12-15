"""
Soal 4 - Sistem Logging Aktivitas dengan Rotasi Harian Berdasarkan Tanggal
========================================================================
Implementasi sistem logging sederhana yang mencatat log aktivitas ke file
dengan format persis: ``[timestamp] [LEVEL] pesan`` dan melakukan rotasi file
log otomatis setiap kali tanggal berganti (satu file baru per hari).
"""

import logging
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Callable, List, Optional


class DailyRotatingFileHandler(logging.Handler):
    """Handler logging yang membuat file baru otomatis setiap pergantian hari.

    File log disimpan dengan pola ``<prefix>_YYYY-MM-DD.log`` di dalam
    direktori target. Setiap kali tanggal saat record dipancarkan berbeda
    dengan tanggal file yang sedang terbuka, handler akan menutup stream lama
    dan membuka file baru untuk tanggal tersebut.
    """

    def __init__(
        self,
        log_dir: Path,
        prefix: str = "aktivitas",
        encoding: str = "utf-8",
        date_provider: Optional[Callable[[], date]] = None,
    ) -> None:
        super().__init__()
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.prefix = prefix
        self.encoding = encoding
        self.date_provider = date_provider or date.today

        self._current_date: Optional[date] = None
        self._current_path: Optional[Path] = None
        self._stream = None
        self.created_files: List[Path] = []

    def _build_log_path(self, target_date: date) -> Path:
        """Membentuk path file log harian berdasarkan tanggal."""
        return self.log_dir / f"{self.prefix}_{target_date.strftime('%Y-%m-%d')}.log"

    def _rotate_if_needed(self) -> None:
        """Memeriksa pergantian tanggal dan melakukan rotasi file jika perlu."""
        today = self.date_provider()
        if self._current_date == today and self._stream is not None:
            return

        if self._stream is not None:
            self._stream.flush()
            self._stream.close()
            self._stream = None

        self._current_date = today
        self._current_path = self._build_log_path(today)
        self._stream = self._current_path.open(mode="a", encoding=self.encoding)
        if self._current_path not in self.created_files:
            self.created_files.append(self._current_path)

    def emit(self, record: logging.LogRecord) -> None:
        """Menulis satu baris log ke file harian yang aktif."""
        try:
            self._rotate_if_needed()
            pesan = self.format(record)
            if self._stream is not None:
                self._stream.write(pesan + "\n")
                self._stream.flush()
        except Exception:
            self.handleError(record)

    def close(self) -> None:
        """Menutup stream file log dengan aman."""
        self.acquire()
        try:
            if self._stream is not None:
                self._stream.flush()
                self._stream.close()
                self._stream = None
        finally:
            self.release()
            super().close()


def buat_daily_logger(
    nama_logger: str,
    log_dir: Path,
    prefix: str = "aktivitas",
    level: int = logging.DEBUG,
    date_provider: Optional[Callable[[], date]] = None,
) -> tuple[logging.Logger, DailyRotatingFileHandler]:
    """Membuat dan mengonfigurasi logger dengan rotasi harian dan format standar.

    Format output log: ``[timestamp] [LEVEL] pesan``
    """
    logger = logging.getLogger(nama_logger)
    logger.setLevel(level)
    logger.propagate = False

    for handler_lama in list(logger.handlers):
        logger.removeHandler(handler_lama)
        handler_lama.close()

    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    daily_handler = DailyRotatingFileHandler(
        log_dir=log_dir,
        prefix=prefix,
        date_provider=date_provider,
    )
    daily_handler.setLevel(level)
    daily_handler.setFormatter(formatter)
    logger.addHandler(daily_handler)

    return logger, daily_handler


class SimulasiKalender:
    """Penyedia tanggal simulasi untuk mendemonstrasikan rotasi antar-hari."""

    def __init__(self, tanggal_awal: date) -> None:
        self.tanggal_sekarang = tanggal_awal

    def __call__(self) -> date:
        return self.tanggal_sekarang

    def maju_satu_hari(self) -> date:
        self.tanggal_sekarang += timedelta(days=1)
        return self.tanggal_sekarang


def main() -> None:
    """Demonstrasi sistem logging harian dan verifikasi file rotasi per tanggal."""
    direktori = Path(__file__).resolve().parent
    folder_log = direktori / "logs"

    # Bersihkan contoh log lama agar output demonstrasi mudah diverifikasi
    if folder_log.exists():
        for file_lama in folder_log.glob("aktivitas_*.log"):
            file_lama.unlink()

    print("=" * 72)
    print("DEMO SOAL 4: SISTEM LOGGING DENGAN ROTASI HARIAN BERDASARKAN TANGGAL")
    print("=" * 72)

    # 1. Simulasi rotasi 3 hari berturut-turut (2 hari sebelumnya s.d. hari ini)
    hari_ini = datetime.now().date()
    kalender = SimulasiKalender(hari_ini - timedelta(days=2))
    logger, handler = buat_daily_logger(
        nama_logger="AktivitasSistem",
        log_dir=folder_log,
        prefix="aktivitas",
        date_provider=kalender,
    )

    # Hari ke-1
    logger.info(f"Sistem dimulai pada tanggal {kalender()}")
    logger.debug("Memuat konfigurasi aplikasi dan koneksi database")
    logger.warning("Penggunaan memori mencapai 75%")

    # Hari ke-2 (rotasi otomatis terjadi saat tanggal berganti)
    kalender.maju_satu_hari()
    logger.info(f"Siklus harian baru dimulai pada {kalender()}")
    logger.info("User 'sobur' berhasil masuk ke dashboard admin")
    logger.error("Koneksi timeout ke layanan notifikasi eksternal")

    # Hari ke-3 (hari ini)
    kalender.maju_satu_hari()
    logger.info(f"Backup otomatis harian dijalankan pada {kalender()}")
    logger.info("Sinkronisasi data akademik selesai tanpa error")

    handler.close()

    print(f"Direktori log : {folder_log}")
    print(f"Jumlah file dibuat: {len(handler.created_files)} file harian\n")

    for file_log in handler.created_files:
        print(f"--- ISI FILE: {file_log.name} ---")
        print(file_log.read_text(encoding="utf-8").strip())
        print()
    print("=" * 72)


if __name__ == "__main__":
    main()
