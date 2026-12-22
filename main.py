import requests, time, asyncio, edge_tts, threading, os
from flask import Flask

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_KEY")
URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
offset = 0

app = Flask(__name__)

@app.route("/")
def home():
    return "Jarvis prendido, Jefe"

async def hacer_voz(texto):
    t = edge_tts.Communicate(texto, "es-ES-AlvaroNeural")
    await t.save("voz.mp3")

def bot():
    global offset
    print("Jarvis prendido")
    while True:
        try:
            r = requests.get(
                f"{URL}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=35
            )
            data = r.json()
            for u in data.get("result", []):
                offset = u["update_id"] + 1
                if "message" not in u:
                    continue
                chat_id = u["message"]["chat"]["id"]
                texto = u["message"].get("text", "")
                m = []
                m.append({"role": "system", "content": "Eres Jarvis."})
                m.append({"role": "user", "content": texto})
                d = {"model": "qwen/qwen3.8-27b",
                     "max_tokens": 500,
                     "messages": m}
                g = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {GROQ_KEY}",
                        "Content-Type": "application/json"
                    },
                    json=d, timeout=30
                ).json()
                respuesta = g["choices"][0]["message"]["content"]
                requests.post(
                    f"{URL}/sendMessage",
                    json={"chat_id": chat_id, "text": respuesta}
                )
                try:
                    asyncio.run(hacer_voz(respuesta[:500]))
                    with open("voz.mp3", "rb") as f:
                        requests.post(
                            f"{URL}/sendVoice",
                            data={"chat_id": chat_id},
                            files={"voice": f}
                        )
                except Exception as e:
                    print("No audio:", e)
            time.sleep(1)
        except Exception as e:
            print("Reconectando...", e)
            time.sleep(5)

threading.Thread(target=bot, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
