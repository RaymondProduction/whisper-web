import os
import json
import logging
import tempfile
from datetime import datetime, timezone

import torch
import whisper
from flask import Flask, request, jsonify, Response

# ---------- CONFIG ----------
CONFIG_FILE = "config.json"
if not os.path.exists(CONFIG_FILE):
    raise FileNotFoundError(f"Configuration file '{CONFIG_FILE}' not found.")

with open(CONFIG_FILE, "r", encoding="utf-8") as f:
    config = json.load(f)

MAIN_BOT_CONFIG = config["mainBot"]
MODEL   = MAIN_BOT_CONFIG["model"]            # напр. "small" / "base" / "medium" / "large"
DEVICE  = MAIN_BOT_CONFIG["device"]           # "cpu" або "cuda"
THREADS = int(MAIN_BOT_CONFIG["threads"])     # напр. 4
AUDIO_DIR = MAIN_BOT_CONFIG["audio"]["dir"]   # напр. "audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

torch.set_num_threads(THREADS)

# ---------- LOGGING ----------
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("whisper-web")

# ---------- MODEL (one-time load) ----------
log.info("Loading Whisper model...")
model = whisper.load_model(MODEL, device=DEVICE)
log.info("Whisper model loaded")

# ---------- APP ----------
app = Flask(__name__)

HTML = f"""<!doctype html>
<html lang="uk">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Whisper Transcriber</title>
  <style>
    body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,Ubuntu;max-width:720px;margin:0 auto;padding:16px}}
    h1{{font-size:1.3rem}}
    .card{{border:1px solid #ddd;border-radius:12px;padding:16px;margin-top:12px}}
    .row{{display:flex;gap:12px;align-items:center;flex-wrap:wrap}}
    input[type=file]{{flex:1}}
    button{{padding:12px 16px;border-radius:10px;border:1px solid #ccc;cursor:pointer}}
    #status{{font-size:.95rem;color:#444;margin-top:8px}}
    textarea{{width:100%;min-height:220px;margin-top:12px;padding:12px;border-radius:12px;border:1px solid #ddd;resize:vertical;font-family:inherit}}
    .small{{font-size:.85rem;color:#666}}
  </style>
</head>
<body>
  <h1>Whisper Transcriber</h1>
  <div class="card">
    <div class="row">
      <input id="file" type="file" accept="audio/*,video/*">
      <button id="sendBtn">Розпізнати</button>
    </div>
    <div id="status" class="small">Модель: <b>{MODEL}</b>, пристрій: <b>{DEVICE}</b>, потоки: <b>{THREADS}</b></div>
    <textarea id="out" placeholder="Тут з'явиться текст…" readonly></textarea>
    <div class="row">
      <button id="copyBtn">Copy</button>
      <span class="small" id="copied" style="display:none;">Скопійовано ✅</span>
    </div>
  </div>

<script>
const fileInput = document.getElementById('file');
const sendBtn   = document.getElementById('sendBtn');
const out       = document.getElementById('out');
const statusEl  = document.getElementById('status');
const copyBtn   = document.getElementById('copyBtn');
const copied    = document.getElementById('copied');

sendBtn.addEventListener('click', async () => {{
  const f = fileInput.files[0];
  if (!f) {{ alert('Оберіть файл'); return; }}

  const form = new FormData();
  form.append('file', f);

  statusEl.textContent = 'Завантаження й обробка… зачекайте';
  sendBtn.disabled = true;

  try {{
    const res = await fetch('/transcribe', {{
      method: 'POST',
      body: form
    }});
    if (!res.ok) {{
      const t = await res.text();
      throw new Error(t || 'Помилка сервера');
    }}
    const data = await res.json();
    out.value = data.text || '';
    statusEl.textContent = 'Готово';
  }} catch (e) {{
    statusEl.textContent = 'Помилка: ' + e.message;
  }} finally {{
    sendBtn.disabled = false;
  }}
}});

copyBtn.addEventListener('click', async () => {{
  try {{
    await navigator.clipboard.writeText(out.value);
    copied.style.display = 'inline';
    setTimeout(() => copied.style.display = 'none', 1200);
  }} catch (e) {{
    alert('Не вдалося скопіювати: ' + e.message);
  }}
}});
</script>
</body>
</html>"""


@app.route("/", methods=["GET"])
def index():
    return Response(HTML, mimetype="text/html")

@app.route("/health", methods=["GET"])
def health():
    return jsonify(ok=True, model=MODEL, device=DEVICE, threads=THREADS)

@app.route("/transcribe", methods=["POST"])
def transcribe():
    if "file" not in request.files:
        return Response("file is required", status=400)

    f = request.files["file"]
    if not f or f.filename == "":
        return Response("empty file", status=400)

    # Зберігаємо у AUDIO_DIR з простим ім'ям
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    base_name = f.filename.rsplit("/", 1)[-1]
    safe_name = base_name.replace("..", "_").replace("/", "_")
    filepath  = os.path.join(AUDIO_DIR, f"{ts}_{safe_name}")
    f.save(filepath)

    # Whisper підтримує багато форматів напряму; за замовчуванням — auto language, ми фіксуємо "uk"
    try:
        result = model.transcribe(filepath, language="uk")
        text = (result or {}).get("text", "").strip()
        return jsonify(text=text)
    except Exception as e:
        log.exception("Transcribe error")
        return Response(f"Transcribe error: {e}", status=500)
    finally:
        # За потреби можна видаляти тимчасові файли. Залишаємо файл у AUDIO_DIR для логів/перевірки.
        pass

if __name__ == "__main__":
    # Для локального запуску (dev)
    app.run(host="0.0.0.0", port=8080, debug=False)
