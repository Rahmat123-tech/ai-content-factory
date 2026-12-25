import os
import zipfile
from pathlib import Path

from flask import Flask, render_template_string, abort

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

SKILLS = {
    "yt-research": "Riset ide konten",
    "yt-script": "Penulisan naskah",
    "yt-hook": "Pembuatan hook",
    "yt-title": "Pembuatan judul",
    "yt-package": "Paket judul dan thumbnail",
    "yt-description": "Deskripsi video",
    "yt-seo": "Optimasi SEO",
    "yt-voice": "Naskah voice-over",
    "yt-edit": "Rencana editing",
    "yt-shorts": "Konten YouTube Shorts",
    "yt-publish": "Persiapan publikasi",
}


def load_skill(name):
    if name not in SKILLS:
        return None

    archive = BASE_DIR / f"{name}.skill.zip"

    if not archive.is_file():
        return None

    try:
        with zipfile.ZipFile(archive) as z:
            matches = [
                item for item in z.namelist()
                if item.endswith("/SKILL.md")
                or item == "SKILL.md"
            ]

            if not matches:
                return None

            return z.read(matches[0]).decode("utf-8")
    except (zipfile.BadZipFile, UnicodeDecodeError):
        return None


PAGE = """
<!doctype html>
<html lang="id">
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Content Factory</title>
<style>
body {
    font-family: Arial, sans-serif;
    background: #101827;
    color: white;
    margin: 0;
    padding: 24px;
}
main { max-width: 850px; margin: auto; }
h1 { color: #72b7ff; }
.card {
    background: #1e293b;
    padding: 16px;
    margin: 12px 0;
    border-radius: 12px;
}
a { color: #8dc5ff; text-decoration: none; }
small { color: #b8c5d8; }
pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}
</style>
</head>
<body>
<main>
<h1>AI Content Factory</h1>
<p>Dashboard pengelolaan 11 YouTube Skills.</p>
<p><b>{{ total }}</b> Skill tersedia</p>

{% for item in skills %}
<div class="card">
    <b>{{ item.name }}</b>
    <p>{{ item.description }}</p>
    <small>{{ item.status }}</small>
    {% if item.available %}
    <p><a href="/skill/{{ item.name }}">Lihat instruksi Skill →</a></p>
    {% endif %}
</div>
{% endfor %}

<p><small>Versi awal: dashboard dan pemeriksaan Skill.
Integrasi AI akan ditambahkan setelahnya.</small></p>
</main>
</body>
</html>
"""


@app.route("/")
def home():
    items = []

    for name, description in SKILLS.items():
        available = load_skill(name) is not None
        items.append({
            "name": name,
            "description": description,
            "available": available,
            "status": "Tersedia" if available else "File belum ditemukan"
        })

    return render_template_string(
        PAGE, skills=items, total=sum(x["available"] for x in items)
    )


@app.route("/skill/<name>")
def skill_detail(name):
    content = load_skill(name)

    if content is None:
        abort(404)

    return (
        "<h2>" + name + "</h2><pre>" +
        render_template_string("{{ content }}", content=content) +
        "</pre><p><a href='/'>Kembali</a></p>"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
