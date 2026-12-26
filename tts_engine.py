import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FOLDER_AUDIO = BASE_DIR / "hasil_audio"
FOLDER_AUDIO.mkdir(exist_ok=True)

def buat_audio(teks, nama="narasi.wav"):
    if not teks or not teks.strip():
        raise ValueError("Teks narasi kosong")

    output = FOLDER_AUDIO / nama

    hasil = subprocess.run(
        [
            "espeak",
            "-v", "id",
            "-s", "145",
            "-w", str(output),
            teks
        ],
        capture_output=True,
        text=True,
        timeout=300
    )

    if hasil.returncode != 0:
        raise RuntimeError(hasil.stderr or "Gagal membuat audio")

    if not output.exists() or output.stat().st_size == 0:
        raise RuntimeError("File audio tidak berhasil dibuat")

    return str(output)
