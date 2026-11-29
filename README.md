# HisabSaathi

A voice-first digital ledger prototype for small Indian shopkeepers.

## Features
- Hindi/Hinglish voice input using the browser Web Speech API where supported.
- Spoken read-back and explicit confirmation before saving.
- Manual text fallback.
- Customer credit ledger and outstanding balances.
- Cash sales, credit sales, payments received and expenses tracked separately.
- Daily summary and transaction reversal (original record is retained).
- SQLite persistence; no external AI API key is required.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Run with Docker
Requires Docker Desktop.

```bash
docker compose up --build
```

Open http://localhost:5000

## Google Colab
1. Upload the project ZIP to Colab and extract it.
2. Change directory into the extracted `HisabSaathi` folder.
3. Run `!pip install -r requirements.txt`.
4. Start the app using `!python app.py`.
5. To preview from Colab, use a Colab port-forwarding method if available in your notebook environment. For final evaluation, use Docker or a supported host.

## Voice support
Voice recognition depends on browser support and microphone permission. Chromium-based browsers generally provide the best compatibility, but support can vary by browser version and environment. If speech recognition is unavailable, use the manual text-entry field. Text-to-speech is also browser-dependent.

## Important prototype limitations
- This is a prototype, not production accounting software.
- The parser uses transparent rule-based patterns, not a trained speech/NLP model.
- Hindi number-word and dialect coverage is limited; always verify the amount and customer before confirming.
- Data is stored locally in SQLite. There is no login, cloud sync, encryption layer, or multi-shop separation.
- The initial parser may not correctly interpret every free-form sentence. The editable review screen is the safety check.

## API health check
`GET /health` returns a simple application status.
