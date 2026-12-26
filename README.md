# AI Content Factory

Aplikasi Python untuk membantu membuat konten YouTube menggunakan AI melalui dashboard web.

## Fitur

1. Research
2. Script
3. Hook
4. Title
5. Description
6. SEO
7. Shorts
8. Voice
9. Edit
10. Package
11. Publish

Fitur tambahan:
- Produksi konten otomatis.
- Dashboard monitoring.
- Riwayat produksi.
- Pembuatan audio narasi.
- Pembuatan video MP4 dengan FFmpeg.

## Persyaratan

- Python 3
- Termux atau lingkungan Python yang sesuai
- FFmpeg
- API Key Groq

## Instalasi

```bash
pkg update
pkg install python ffmpeg
pip install -r requirements.txt
```

## Konfigurasi API

Siapkan API Key Groq melalui file .env secara lokal. Jangan unggah file .env ke GitHub.

## Menjalankan aplikasi

```bash
python app.py
```

Buka dashboard di http://127.0.0.1:5000.

## Catatan

- Produksi AI menggunakan kuota API.
- Periksa hasil konten sebelum digunakan.
- Publish menyiapkan checklist publikasi, bukan mengunggah video otomatis.
- Audio dan video disimpan secara lokal.
