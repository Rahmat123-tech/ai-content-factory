import os
import time
from dotenv import load_dotenv
from groq import Groq
from skill_engine import baca_skill

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"
MAKS_RETRY = 3


def tanya_ai(prompt, instruksi=""):
    instruksi = instruksi[:6000]
    prompt = prompt[:4000]

    for percobaan in range(1, MAKS_RETRY + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": instruksi or "Kamu adalah AI Content Factory."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=3000
            )

            return response.choices[0].message.content

        except Exception as error:
            pesan = str(error).lower()

            if "429" not in pesan and "rate_limit" not in pesan:
                raise

            if "tokens per day" in pesan or "tpd" in pesan:
                print("Kuota harian Groq habis. Retry dihentikan.")
                raise

            if percobaan >= MAKS_RETRY:
                raise

            jeda = 10 * (2 ** (percobaan - 1))
            print(
                f"Rate limit sementara. "
                f"Mencoba lagi dalam {jeda} detik "
                f"({percobaan}/{MAKS_RETRY})."
            )
            time.sleep(jeda)


def jalankan_skill(nama_skill, prompt):
    instruksi = baca_skill(nama_skill)

    return tanya_ai(
        prompt,
        instruksi=instruksi
    )
