# 🎙️ Web-Whisper — Local Web Speech Transcription Interface

**Web-Whisper** is a lightweight Flask web app that allows you to upload audio or video files directly from your phone or desktop browser and get instant transcription using the **OpenAI Whisper** model — all locally, without sending data to external servers.

---

## 🚀 Features

- Upload audio or video files (MP3, WAV, MP4, M4A, etc.)
- Instant text transcription using the selected Whisper model
- Simple and responsive HTML UI (works on mobile browsers)
- Copy the transcribed text to clipboard with one click
- REST API endpoint `/transcribe` for programmatic access
- Works both on CPU and GPU (CUDA)

---

## 📁 Project Structure

```
web-whisper/
├── app.py            # Main Flask application
├── config.json       # Configuration file (model, device, paths)
├── requirements.txt  # Python dependencies
├── install.sh        # Setup script for environment and dependencies
├── start.sh          # Shortcut to launch the app
└── audio/            # Folder for uploaded files (created automatically)
```

---

## ⚙️ Installation

### 1. Clone or copy the project

```bash
git clone https://github.com/yourname/web-whisper.git
cd web-whisper
```

### 2. Run the setup script

```bash
bash install.sh
```

> This script will:
> - Create a Python virtual environment `.venv`
> - Activate it and install Python dependencies from `requirements.txt`
> - Create the `audio/` directory for uploaded files

---

## 🧠 Configuration

Edit `config.json` to set your preferred Whisper model and runtime device:

```json
{
  "mainBot": {
    "model": "small",
    "device": "cpu",
    "threads": 4,
    "audio": { "dir": "audio" },
    "db": "db.sqlite3",
    "token": "IGNORED_HERE",
    "secondBot": { "address": "127.0.0.1", "port": 9000 },
    "admin": ["123"]
  }
}
```

- `"model"`: one of `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large"`
- `"device"`: `"cpu"` or `"cuda"`
- `"threads"`: number of CPU threads to use

---

## ▶️ Running the App

Start the Flask server with:

```bash
bash start.sh
```

This script launches the web app using Python inside your environment. After the app starts, open in your browser:

```
http://localhost:8080
```

or from your phone on the same network:

```
http://<your_computer_ip>:8080
```

You should see logs like:

```
INFO:whisper-web:Whisper model loaded
 * Running on http://0.0.0.0:8080
```

---

## 🌐 REST API Usage

**POST /transcribe**

Upload any audio or video file to get a JSON response with the recognized text.

**Example:**

```bash
curl -X POST -F "file=@speech.mp3" http://localhost:8080/transcribe
```

**Response:**

```json
{ "text": "Hello, this is a test recording." }
```

---

## 🧩 Dependencies

The app uses the following libraries:

```
flask>=3.0
openai-whisper>=20231117
torch>=2.3
```

Install them with:

```bash
pip install -r requirements.txt
```

---

## 💻 How It Works

- `app.py` loads the Whisper model once at startup and serves a small HTML page.
- Users can upload a file through the browser.
- Flask receives it, saves it into the `audio/` directory, and runs Whisper transcription.
- The recognized text is returned as JSON and displayed in the browser where it can be copied to clipboard.

---

## 🧾 Bash Script Descriptions

### `install.sh`
A setup helper script that:
1. Creates a new Python virtual environment (`.venv`)
2. Activates it
3. Installs dependencies (`Flask`, `torch`, `openai-whisper`) from `requirements.txt`
4. Creates the `audio/` directory for uploaded files

Run this once when setting up the project.

### `start.sh`
A minimal script that runs the application with:
```bash
python app.py
```
It assumes the virtual environment is activated or the correct Python is used. Use it to start the server quickly.

---

## ⚙️ Optional: systemd service example (Linux servers / Raspberry Pi)

Create a service file `/etc/systemd/system/web-whisper.service`:

```ini
[Unit]
Description=Web-Whisper Flask app
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/web-whisper
Environment="PATH=/path/to/web-whisper/.venv/bin"
ExecStart=/path/to/web-whisper/.venv/bin/python /path/to/web-whisper/app.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Then enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable web-whisper
sudo systemctl start web-whisper
sudo journalctl -u web-whisper -f
```

---

## 🔧 Tips & Notes

- If you run on CPU, use the smaller models (`tiny`, `base`, `small`) for faster response and lower RAM usage.
- If you have an NVIDIA GPU and CUDA, install the matching PyTorch binary to use `device: "cuda"` for faster transcription.
- To restrict file sizes or allowed extensions, you can adjust Flask's `MAX_CONTENT_LENGTH` and validate `request.files` before saving.

---

## 🤝 Feedback

If you want additional features (language selector, progress indicator, drag-and-drop, or authentication), tell me which one and I’ll add it.

---

*Generated for Raymond — quick local web UI for Whisper.*
