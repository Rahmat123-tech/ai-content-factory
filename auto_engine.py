import json
import time
from datetime import datetime
from pathlib import Path
from ai_engine import jalankan_skill

BASE_DIR = Path(__file__).resolve().parent
FOLDER_HASIL = BASE_DIR / "hasil_produksi"

URUTAN_SKILL = [
    "research",
    "script",
    "hook",
    "title",
    "description",
    "seo",
    "shorts",
    "voice",
    "edit",
    "package",
    "publish"
]

MAKS_RETRY_SKILL = 2


def jalankan_dengan_retry(skill, prompt, jumlah_percobaan):
    for percobaan in range(1, MAKS_RETRY_SKILL + 1):
        jumlah_percobaan[skill] = percobaan

        try:
            output = jalankan_skill(skill, prompt)

            if not isinstance(output, str) or not output.strip():
                raise ValueError("Hasil AI kosong")

            return output

        except Exception as error:
            print(
                f"{skill} gagal pada percobaan "
                f"{percobaan}: {error}"
            )

            if percobaan == MAKS_RETRY_SKILL:
                raise

            time.sleep(2)


def produksi_otomatis(topik):
    FOLDER_HASIL.mkdir(parents=True, exist_ok=True)

    hasil = {}
    status = {}
    error_skill = {}
    jumlah_percobaan = {}

    for skill in URUTAN_SKILL:
        print(f"Menjalankan: {skill}")

        try:
            prompt = (
                f"Topik utama: {topik}\n"
                f"Hasil tahap sebelumnya: {hasil}\n"
                f"Tugas: kerjakan skill {skill}."
            )

            output = jalankan_dengan_retry(
                skill,
                prompt,
                jumlah_percobaan
            )

            hasil[skill] = output
            status[skill] = "berhasil"
            error_skill[skill] = None

        except Exception as error:
            hasil[skill] = None
            status[skill] = "gagal"
            error_skill[skill] = str(error)[:500]

        data = {
            "topik": topik,
            "waktu": datetime.now().isoformat(),
            "status": status,
            "error": error_skill,
            "percobaan": jumlah_percobaan,
            "hasil": hasil
        }

        nama_file = (
            "produksi_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".json"
        )

        lokasi = FOLDER_HASIL / nama_file

        with open(lokasi, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    berhasil = sum(
        1 for nilai in status.values()
        if nilai == "berhasil"
    )
    gagal = sum(
        1 for nilai in status.values()
        if nilai == "gagal"
    )

    print(f"Produksi selesai: {berhasil} berhasil, {gagal} gagal")
    print(f"File laporan: {lokasi}")

    return hasil
