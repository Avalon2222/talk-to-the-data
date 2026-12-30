"""Logika Talk to the Data."""

from pathlib import Path


def cap_berkas() -> int:
    """Waktu ubah terbaru di antara berkas src/. Dipakai app.py untuk tahu apakah modul di memori sudah basi."""
    return max(p.stat().st_mtime_ns for p in Path(__file__).parent.glob("*.py"))


CAP = cap_berkas()
