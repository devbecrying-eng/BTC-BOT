# BTC Manipulation Detector (Streamlit)

A real-time BTC/USDT market dashboard with a modern purple UI, circular gauges, and an optional **Claude-powered** screenshot analysis tool.

## Features

- Real-time BTC price + 24h stats (Binance public endpoints)
- Manipulation-style signals (wash trading / pumps / volume spikes)
- Modern dark-purple dashboard UI
- Optional: upload trading screenshots and get an AI analysis (Claude API key entered in the UI)

## Quickstart

### 1) Create a virtual environment (recommended)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Run

```bash
streamlit run btc_detector_modern.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

## Claude API Key (optional)

If you want to use the **AI Trading Analysis Bot**:
- Paste your Claude (Anthropic) API key into the app when prompted.
- The key is **not** stored in this repo and is not written to disk by this app.

> Tip: Do not commit keys to GitHub. If you ever add a config file, keep it in `.env` or `.streamlit/secrets.toml` and leave it ignored by git (already in `.gitignore`).

## Repo hygiene / safety

This repo is configured to ignore common secret locations:
- `.env` and `.env.*`
- `.streamlit/secrets.toml`

If you accidentally committed a key in the past, rotate it and remove it from git history.

## License

MIT — see [LICENSE](LICENSE).
