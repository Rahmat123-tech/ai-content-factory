
import os
import json
import zipfile
from pathlib import Path
import threading
from flask import Flask, render_template_string, abort, request
from ai_engine import jalankan_skill, tanya_ai
from auto_engine import produksi_otomatis

app = Flask(__name__)
PRODUKSI_LOCK = threading.Lock()
BASE_DIR = Path(__file__).resolve().parent

FOLDER_HASIL = BASE_DIR / "hasil_produksi"

def baca_monitor():
    FOLDER_HASIL.mkdir(parents=True, exist_ok=True)

    daftar = sorted(
        FOLDER_HASIL.glob("produksi_*.json"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )

    if not daftar:
        return None

    try:
        with open(daftar[0], "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, ValueError):
        return None

SKILLS = {
    "yt-research": ("Riset ide konten", "research"),
    "yt-script": ("Penulisan naskah", "script"),
    "yt-hook": ("Pembuatan hook", "hook"),
    "yt-title": ("Pembuatan judul", "title"),
    "yt-package": ("Paket judul dan thumbnail", "package"),
    "yt-description": ("Deskripsi video", "description"),
    "yt-seo": ("Optimasi SEO", "seo"),
    "yt-voice": ("Naskah voice-over", "voice"),
    "yt-edit": ("Rencana editing", "edit"),
    "yt-shorts": ("Konten YouTube Shorts", "shorts"),
    "yt-publish": ("Persiapan publikasi", "publish"),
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
                if item.endswith("/SKILL.md") or item == "SKILL.md"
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
* { box-sizing: border-box; }

body {
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #10091f, #24123d, #10091f);
    color: #f8f4ff;
    margin: 0;
    padding: 20px;
}

main { max-width: 900px; margin: auto; }

h1 { color: #e8c878; font-size: 30px; }
h2 { color: #d8b4fe; }

.card {
    background: linear-gradient(145deg, #302047, #1c1230);
    border: 1px solid #76549a;
    padding: 20px;
    margin: 16px 0;
    border-radius: 18px;
    box-shadow: 0 8px 24px #0005;
}

a { color: #edcf8a; text-decoration: none; }

textarea, select {
    width: 100%;
    padding: 14px;
    margin: 10px 0;
    border-radius: 12px;
    background: #160e27;
    color: white;
    border: 1px solid #76549c;
}

textarea { min-height: 110px; }

button {
    padding: 14px 22px;
    width: 100%;
    background: linear-gradient(135deg, #a855f7, #6b21a8);
    color: white;
    border: 1px solid #d8b4fe;
    border-radius: 12px;
    font-weight: bold;
}
</style>
</head>
<body>
<main>
<h1>AI Content Factory</h1>
<p>Dashboard pengelolaan 11 YouTube Skills.</p>

<style>
.stat-grid {
    display:grid;
    grid-template-columns:repeat(2,minmax(0,1fr));
    gap:12px;
    margin:20px 0;
}

.stat-box {
    animation: naik 0.6s ease both;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.stat-box:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 28px rgba(168,85,247,0.22);
}

@keyframes naik {
    from {opacity:0; transform:translateY(12px);}
    to {opacity:1; transform:translateY(0);}
}

.stat-box {
    background:linear-gradient(145deg,#302047,#1c1230);
    border:1px solid #76549a;
    border-radius:15px;
    padding:17px;
}
.stat-number {
    font-size:28px;
    font-weight:bold;
    margin-top:8px;
    color:#e8c878;
}
.stat-label {color:#c9b8dc;font-size:13px}
.stat-progress {
    height:8px;background:#49365d;
    border-radius:10px;margin-top:14px;overflow:hidden;
}
.stat-progress-fill {
    height:100%;background:#a855f7;
}
@media(max-width:400px) {
    .stat-number {font-size:23px}
}
</style>

<div class="stat-grid">
    <div class="stat-box">
        <div class="stat-label">Total Laporan</div>
        <div class="stat-number">{{ statistik.total_laporan }}</div>
    </div>
    <div class="stat-box">
        <div class="stat-label">Skill Berhasil</div>
        <div class="stat-number" style="color:#4ade80">
            {{ statistik.total_berhasil }}
        </div>
    </div>
    <div class="stat-box">
        <div class="stat-label">Skill Gagal</div>
        <div class="stat-number" style="color:#fb7185">
            {{ statistik.total_gagal }}
        </div>
    </div>
    <div class="stat-box">
        <div class="stat-label">Keberhasilan</div>
        <div class="stat-number">{{ statistik.persentase }}%</div>
        <div class="stat-progress">
            <div class="stat-progress-fill"
                 style="width:{{ statistik.persentase }}%">
            </div>
        </div>
    </div>
</div>
<p>
<a href="/riwayat">📂 Riwayat Produksi</a> |
<a href="/monitor">📊 Monitoring Produksi</a>
</p>
<div class="card">
<h2>AI Content Generator</h2>
<form action="/generate" method="POST">
<label>Pilih Skill:</label>
<select name="skill">
<option value="general">Generator umum</option>
{% for key, item in skills.items() %}
<option value="{{ key }}">{{ item[0] }}</option>
{% endfor %}
</select>
<textarea name="prompt" maxlength="4000"
placeholder="Tuliskan konten yang ingin dibuat..." required></textarea>
<button type="submit">Buat Konten</button>
</form>
</div>


<div class="card">
<h2>Produksi Otomatis 11 Skill</h2>
<form action="/auto" method="POST" onsubmit="return confirm('Mulai produksi otomatis 11 skill? Proses ini menggunakan kuota AI.')">
<label>Topik produksi:</label>
<textarea name="topik" maxlength="1000" placeholder="Contoh: Teknologi AI untuk pemula" required></textarea>
<button type="submit">PRODUKSI OTOMATIS</button>
</form>
</div>

<p><b>{{ total }}</b> Skill tersedia</p>
{% for item in items %}
<div class="card">
<b>{{ item.name }}</b>
<p>{{ item.description }}</p>
<small>{{ item.status }}</small>
{% if item.available %}
<p><a href="/skill/{{ item.name }}">Lihat instruksi Skill →</a></p>
{% endif %}
</div>
{% endfor %}
</main>
</body>
</html>
"""

RESULT_PAGE = """
<!doctype html>
<html lang="id">
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hasil AI</title>
<style>
body {font-family:Arial;background:#101827;color:white;padding:20px}
main {max-width:850px;margin:auto}
.card {background:#1e293b;padding:18px;border-radius:12px}
pre {white-space:pre-wrap;overflow-wrap:anywhere;font-family:Arial}
a {color:#8dc5ff}
</style>
</head>
<body>
<main>
<h1>Hasil AI Content Factory</h1>
<div class="card">
<p><b>Skill:</b> {{ skill_name }}</p>
<p><b>Perintah:</b> {{ prompt }}</p>
<h3>Hasil:</h3>
<pre>{{ answer }}</pre>
</div>
<p><a href="/">← Kembali ke Dashboard</a></p>
</main>
</body>
</html>
"""

def hitung_statistik():
    daftar = list(FOLDER_HASIL.glob("produksi_*.json"))
    total_laporan = 0
    total_berhasil = 0
    total_gagal = 0

    for file_path in daftar:
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            status = data.get("status", {})
            if not isinstance(status, dict) or not status:
                continue

            total_laporan += 1
            total_berhasil += sum(v == "berhasil" for v in status.values())
            total_gagal += sum(v == "gagal" for v in status.values())
        except (OSError, ValueError, AttributeError):
            continue

    total_skill = total_berhasil + total_gagal
    persentase = round(total_berhasil / total_skill * 100, 1) if total_skill else 0

    return {
        "total_laporan": total_laporan,
        "total_berhasil": total_berhasil,
        "total_gagal": total_gagal,
        "total_skill": total_skill,
        "persentase": persentase
    }


@app.route("/")
def home():
    items = []
    for name, (description, _) in SKILLS.items():
        available = load_skill(name) is not None
        items.append({
            "name": name,
            "description": description,
            "available": available,
            "status": "Tersedia" if available else "File belum ditemukan"
        })
    return render_template_string(
        PAGE,
        skills=SKILLS,
        items=items,
        total=sum(x["available"] for x in items),
        statistik=hitung_statistik()
    )



@app.route("/monitor")
def monitor():
    data = baca_monitor()

    if data is None:
        return "<h2>Belum ada data produksi</h2><a href='/'>Kembali</a>"

    status = data.get("status", {})
    percobaan = data.get("percobaan", {})

    berhasil = sum(1 for x in status.values() if x == "berhasil")
    gagal = sum(1 for x in status.values() if x == "gagal")
    total = len(status)

    return render_template_string("""
    <!doctype html>
    <html lang="id">
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="refresh" content="5">
    <title>Monitoring | AI Content Factory</title>
    <style>
    * {box-sizing:border-box}
    body {
        margin:0;padding:22px;font-family:Arial,sans-serif;
        color:#f8f4ff;
        background:linear-gradient(135deg,#10091f,#24123d,#10091f);
    }
    main {max-width:950px;margin:auto}
    h1 {color:#e8c878;font-size:28px}
    .muted {color:#b8a9ca;overflow-wrap:anywhere}
    .stats {
        display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
        gap:12px;margin:22px 0;
    }
    .card {
        background:linear-gradient(145deg,#302047,#1c1230);
        border:1px solid #76549a;border-radius:16px;
        padding:18px;margin-bottom:13px;
    }
    .number {font-size:30px;font-weight:bold;margin-top:9px}
    .green {color:#4ade80}
    .red {color:#fb7185}
    .gold {color:#e8c878}
    .skill-head {display:flex;justify-content:space-between;gap:10px}
    .bar {height:8px;background:#49365d;border-radius:10px;margin-top:12px;overflow:hidden}
    .fill {height:100%;background:#a855f7}
    a {color:#edcf8a;text-decoration:none}
    @media(max-width:550px) {
        body {padding:14px}
        .stats {grid-template-columns:1fr}
        .number {font-size:25px}
    }
    </style>
    </head>
    <body>
    <main>
        <h1>📊 Monitoring Produksi</h1>
        <p class="muted">AI Content Factory · Laporan produksi terakhir</p>

        <div class="card">
            <b class="gold">Topik Produksi</b>
            <p>{{ data.get("topik", "") }}</p>
            <small class="muted">{{ data.get("waktu", "") }}</small>
        </div>

        <div class="stats">
            <div class="card">
                <span class="muted">Total Skill</span>
                <div class="number">{{ total }}</div>
            </div>
            <div class="card">
                <span class="green">Berhasil</span>
                <div class="number green">{{ berhasil }}</div>
            </div>
            <div class="card">
                <span class="red">Gagal</span>
                <div class="number red">{{ gagal }}</div>
            </div>
        </div>

        <h2 class="gold">Status Setiap Skill</h2>

        {% for skill, hasil in status.items() %}
        <div class="card">
            <div class="skill-head">
                <b>{{ skill }}</b>
                <b class="{{ 'green' if hasil == 'berhasil' else 'red' }}">
                    {{ hasil|upper }}
                </b>
            </div>
            <p class="muted">Percobaan: {{ percobaan.get(skill, 0) }} kali</p>
            <div class="bar">
                <div class="fill" style="width:{{ 100 if hasil == 'berhasil' else 0 }}%"></div>
            </div>
        </div>
        {% endfor %}

        <p><a href="/">← Kembali ke Dashboard</a></p>
        <p><a href="/riwayat">Lihat Riwayat Produksi →</a></p>
    </main>
    </body>
    </html>
    """, data=data, status=status, percobaan=percobaan,
       berhasil=berhasil, gagal=gagal, total=total)


@app.route("/generate", methods=["POST"])
def generate():
    prompt = request.form.get("prompt", "").strip()
    selected = request.form.get("skill", "general")

    if not prompt or len(prompt) > 4000:
        abort(400)

    try:
        if selected == "general":
            answer = tanya_ai(
                prompt,
                instruksi="Kamu adalah AI Content Factory. Buat konten YouTube yang jelas dan terstruktur."
            )
            skill_name = "Generator umum"
        elif selected in SKILLS:
            _, engine_name = SKILLS[selected]
            answer = jalankan_skill(engine_name, prompt)
            skill_name = SKILLS[selected][0]
        else:
            abort(400)
    except Exception:
        answer = "AI gagal memproses permintaan. Periksa koneksi internet, API, dan batas penggunaan Groq."
        skill_name = selected

    return render_template_string(
        RESULT_PAGE,
        prompt=prompt,
        answer=answer,
        skill_name=skill_name
    )

@app.route("/skill/<name>")
def skill_detail(name):
    content = load_skill(name)
    if content is None:
        abort(404)
    return render_template_string(
        "<h2>{{ name }}</h2><pre>{{ content }}</pre><p><a href='/'>Kembali</a></p>",
        name=name,
        content=content
    )



@app.route("/auto", methods=["POST"])
def auto():
    topik = request.form.get("topik", "").strip()
    if not topik or len(topik) > 1000:
        abort(400)

    if not PRODUKSI_LOCK.acquire(blocking=False):
        return "Produksi sedang berjalan. Tunggu sampai selesai.", 409

    try:
        hasil = produksi_otomatis(topik)
        return render_template_string("""
        <!doctype html>
        <html lang="id">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Hasil Produksi Otomatis</title>
        <body style="font-family:Arial;background:#101827;color:white;padding:20px">
        <main style="max-width:850px;margin:auto">
        <h1>Hasil Produksi Otomatis</h1>
        <p>Topik: {{ topik }}</p>
        {% for nama, isi in hasil.items() %}
        <div style="background:#1e293b;padding:16px;margin:12px 0;border-radius:12px">
        <h2>{{ nama }}</h2>
        <pre style="white-space:pre-wrap;overflow-wrap:anywhere">{{ isi }}</pre>
        </div>
        {% endfor %}
        <a href="/" style="color:#8dc5ff">Kembali ke Dashboard</a>
        </main></body></html>
        """, hasil=hasil, topik=topik)
    except Exception as e:
        print("ERROR PRODUKSI:", repr(e))
        return "Produksi gagal. Periksa pesan ERROR PRODUKSI di Termux.", 500
    finally:
        PRODUKSI_LOCK.release()


@app.route("/riwayat")
def riwayat():
    folder = BASE_DIR / "hasil_produksi"
    folder.mkdir(exist_ok=True)

    daftar = sorted(folder.glob("produksi_*.json"), reverse=True)
    hasil = []

    for file in daftar:
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
            hasil.append({
                "nama": file.name,
                "topik": data.get("topik", ""),
                "waktu": data.get("waktu", "")
            })
        except (OSError, ValueError):
            continue

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Riwayat Produksi</title>
        <style>
            * { box-sizing: border-box; }
            body {
                margin: 0;
                padding: 18px;
                background: #130d20;
                color: #f5efff;
                font-family: Arial, sans-serif;
            }
            .container { max-width: 850px; margin: auto; }
            h1 { color: #d9b8ff; font-size: 25px; }
            .riwayat {
                background: #241833;
                border: 1px solid #594078;
                border-radius: 12px;
                padding: 16px;
                margin-bottom: 12px;
                overflow-wrap: anywhere;
            }
            .riwayat b { color: #d9b8ff; }
            .waktu {
                color: #c7b9d6;
                font-size: 12px;
                margin: 10px 0;
            }
            a {
                color: #e2c5ff;
                display: inline-block;
                margin-top: 8px;
            }
            .kosong {
                background: #241833;
                padding: 16px;
                border-radius: 12px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Riwayat Produksi</h1>
            {% for item in hasil %}
                <div class="riwayat">
                    <b>{{ item.topik }}</b>
                    <p class="waktu">{{ item.waktu }}</p>
                    <a href="/riwayat/{{ item.nama }}">Lihat hasil →</a>
                </div>
            {% else %}
                <div class="kosong">Belum ada riwayat produksi.</div>
            {% endfor %}
            <a href="/">← Kembali ke Dashboard</a>
        </div>
    </body>
    </html>
    """, hasil=hasil)


@app.route("/riwayat/<nama>")
def lihat_riwayat(nama):
    if Path(nama).name != nama or not nama.startswith("produksi_") or not nama.endswith(".json"):
        abort(404)

    file = BASE_DIR / "hasil_produksi" / nama
    if not file.is_file():
        abort(404)

    try:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        abort(404)

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Detail Produksi</title>
        <style>
            * { box-sizing: border-box; }
            body {
                margin: 0;
                padding: 18px;
                background: #130d20;
                color: #f5efff;
                font-family: Arial, sans-serif;
            }
            .container { max-width: 850px; margin: auto; }
            h1 { color: #d9b8ff; font-size: 25px; }
            .topik {
                background: #241833;
                padding: 16px;
                border-radius: 12px;
                margin-bottom: 18px;
                overflow-wrap: anywhere;
            }
            .skill {
                background: #241833;
                border: 1px solid #594078;
                border-radius: 12px;
                padding: 16px;
                margin-bottom: 12px;
            }
            .skill h2 {
                margin: 0 0 10px;
                color: #d9b8ff;
                font-size: 19px;
            }
            .status {
                display: inline-block;
                padding: 5px 10px;
                border-radius: 20px;
                background: #28543c;
                color: #c5ffd8;
                font-size: 12px;
                margin-bottom: 10px;
            }
            .gagal {
                background: #642d3a;
                color: #ffd0d8;
            }
            pre {
                white-space: pre-wrap;
                overflow-wrap: anywhere;
                line-height: 1.6;
                font-family: Arial, sans-serif;
                margin: 5px 0 0;
            }
            a {
                display: inline-block;
                color: #e2c5ff;
                margin: 12px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Detail Produksi</h1>
            <div class="topik">
                <b>Topik Produksi</b>
                <p>{{ data.topik }}</p>
                <small>{{ data.waktu }}</small>
            </div>
            {% for nama, isi in data.hasil.items() %}
                <div class="skill">
                    <h2>{{ nama }}</h2>
                    {% set status = data.status.get(nama, 'tidak diketahui') %}
                    <span class="status {% if status == 'gagal' %}gagal{% endif %}">
                        {{ status }}
                    </span>
                    <pre>{{ isi if isi else 'Tidak ada hasil.' }}</pre>
                </div>
            {% endfor %}
            <a href="/riwayat">← Kembali ke Riwayat</a>
        </div>
    </body>
    </html>
    """, data=data)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
