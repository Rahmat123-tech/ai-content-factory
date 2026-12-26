import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SKILLS = {
    "research": "yt-research.skill.zip",
    "script": "yt-script.skill.zip",
    "hook": "yt-hook.skill.zip",
    "title": "yt-title.skill.zip",
    "description": "yt-description.skill.zip",
    "seo": "yt-seo.skill.zip",
    "shorts": "yt-shorts.skill.zip",
    "voice": "yt-voice.skill.zip",
    "edit": "yt-edit.skill.zip",
    "package": "yt-package.skill.zip",
    "publish": "yt-publish.skill.zip",
}


def baca_skill(nama):
    file_zip = SKILLS.get(nama)

    if not file_zip:
        raise ValueError("Skill tidak ditemukan")

    lokasi = BASE_DIR / file_zip

    if not lokasi.exists():
        raise FileNotFoundError(file_zip)

    with zipfile.ZipFile(lokasi, "r") as arsip:
        for nama_file in arsip.namelist():
            if nama_file.endswith("SKILL.md"):
                return arsip.read(nama_file).decode("utf-8")

    raise FileNotFoundError("SKILL.md tidak ditemukan")


def daftar_skill():
    return list(SKILLS.keys())
