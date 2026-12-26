import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FOLDER_VIDEO = BASE_DIR / "hasil_video"
FOLDER_VIDEO.mkdir(exist_ok=True)


def buat_video_adegan(adegan, nama="video_adegan.mp4", durasi_per_adegan=3):
    if not adegan:
        raise ValueError("Daftar adegan tidak boleh kosong")

    durasi = max(1, min(int(durasi_per_adegan), 60))
    folder_gambar = BASE_DIR / "assets" / "ilustrasi"
    daftar_file = []

    for nomor, teks in enumerate(adegan, start=1):
        file_video = FOLDER_VIDEO / f"adegan_{nomor}.mp4"

        gambar = None
        for ekstensi in (".jpg", ".jpeg", ".png", ".webp"):
            kandidat = folder_gambar / f"adegan_{nomor}{ekstensi}"
            if kandidat.exists():
                gambar = kandidat
                break

        teks_aman = str(teks)
        for lama, baru in [
            ("\\", "\\\\"), ("'", "\\'"), (":", "\\:"),
            ("%", "\\%"), (",", "\\,"), ("[", "\\["),
            ("]", "\\]"), (";", "\\;")
        ]:
            teks_aman = teks_aman.replace(lama, baru)

        filter_video = (
            "scale=1280:720:force_original_aspect_ratio=increase,"
            "crop=1280:720,"
            "drawbox=x=0:y=0:w=iw:h=ih:color=black@0.38:t=fill,"
            f"drawtext=text='{teks_aman}':fontcolor=white:"
            "fontsize=42:x=(w-text_w)/2:y=(h-text_h)/2,"
            "format=yuv420p"
        )

        if gambar:
            sumber = ["-loop", "1", "-framerate", "25", "-i", str(gambar)]
        else:
            sumber = [
                "-f", "lavfi", "-i",
                "color=c=0x17142b:s=1280x720:r=25"
            ]

        perintah = [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            *sumber,
            "-vf", filter_video,
            "-t", str(durasi),
            "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "26", "-threads", "2",
            "-pix_fmt", "yuv420p", "-an", "-y", str(file_video)
        ]

        hasil = subprocess.run(
            perintah, capture_output=True, text=True, timeout=180
        )
        if hasil.returncode != 0:
            raise RuntimeError(hasil.stderr[-1000:])

        daftar_file.append(file_video)

    daftar_txt = FOLDER_VIDEO / "daftar_adegan.txt"
    with daftar_txt.open("w", encoding="utf-8") as file:
        for item in daftar_file:
            file.write(f"file '{item.name}'\n")

    output = FOLDER_VIDEO / nama
    gabung = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0",
            "-i", str(daftar_txt),
            "-c", "copy", "-y", str(output)
        ],
        capture_output=True, text=True, timeout=180,
        cwd=FOLDER_VIDEO
    )

    if gabung.returncode != 0:
        raise RuntimeError(gabung.stderr[-1000:])

    return str(output)

if __name__ == "__main__":
    contoh_adegan = [
        "Mengenal Teknologi AI",
        "AI Membantu Kehidupan Sehari-hari",
        "Belajar AI Mulai Sekarang"
    ]

    hasil = buat_video_adegan(contoh_adegan)
    print("VIDEO BERHASIL:", hasil)

def buat_video_dari_narasi(file_narasi):
    import re

    sumber = Path(file_narasi)
    if not sumber.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {sumber}")

    isi = sumber.read_text(encoding="utf-8")
    pola = r"###\s+\*\*Adegan\s*\d+\s*[–-].*?\*\*.*?\n>\s*(.*?)(?=\n\s*---|\n###|\Z)"
    hasil = re.findall(pola, isi, flags=re.S)

    adegan = []
    for teks in hasil:
        teks = re.sub(r"\[.*?\]", "", teks)
        teks = re.sub(r"\*\*(.*?)\*\*", r"\1", teks)
        teks = re.sub(r"\s+", " ", teks).strip()
        if teks:
            adegan.append(teks)

    if not adegan:
        raise ValueError("Tidak ada narasi adegan yang berhasil dibaca")

    video = buat_video_adegan(
        adegan,
        nama="video_dari_narasi.mp4",
        durasi_per_adegan=5
    )

    return video, len(adegan)


def buat_video_dengan_suara(file_narasi):
    import re
    from tts_engine import buat_audio

    sumber = Path(file_narasi)
    if not sumber.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {sumber}")

    isi = sumber.read_text(encoding="utf-8")

    bagian = re.search(
        r"Versi TTS.*?\n(.*?)(?=\n---|\Z)",
        isi,
        flags=re.S | re.I
    )

    if not bagian:
        raise ValueError("Bagian Versi TTS tidak ditemukan")

    blok = re.search(
        r"```[^\n]*\n(.*?)```",
        bagian.group(1),
        flags=re.S
    )
    teks = blok.group(1) if blok else bagian.group(1)
    teks = re.sub(r"\s+", " ", teks).strip()

    if not teks:
        raise ValueError("Teks TTS kosong")

    print("Membuat audio...")
    audio = buat_audio(teks, nama="narasi_lengkap.wav")

    print("Membuat video...")
    pola = r"###\s+\*\*Adegan\s*\d+\s*[–-].*?\*\*"
    judul = re.findall(pola, isi)

    adegan = [
        re.sub(r"^###\s+\*\*|\*\*$", "", item).strip()
        for item in judul
    ]

    if not adegan:
        raise ValueError("Judul adegan tidak ditemukan")

    video = buat_video_adegan(
        adegan,
        nama="video_narasi_lengkap.mp4",
        durasi_per_adegan=60
    )

    output = FOLDER_VIDEO / "video_lengkap_dengan_suara.mp4"

    print("Menggabungkan audio dan video...")

    hasil = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-i", video,
            "-i", audio,
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-y", str(output)
        ],
        capture_output=True,
        text=True,
        timeout=600
    )

    if hasil.returncode != 0:
        raise RuntimeError(hasil.stderr[-1500:])

    return str(output)
