# NovaChat

A local LLM chat client that pairs a Flutter frontend with a FastAPI backend running Ollama.

## Architecture

```
novachat/
├── lib/                  # Flutter app
│   └── api_service.dart  # HTTP streaming client
└── backend/
    └── main.py           # FastAPI server → Ollama
```

The Flutter app streams tokens from the backend via Server-Sent Events (NDJSON). The backend proxies requests to Ollama's `/api/chat` endpoint and preserves conversation history per session.

## Prerequisites

- Flutter SDK 3.5+
- Python 3.10+
- [Ollama](https://ollama.com) running locally with a model pulled (default: `qwen2.5:3b`)

## Quick Start

**1. Start Ollama**

```bash
ollama serve
ollama pull qwen2.5:3b
```

**2. Start the backend**

```bash
cd backend
pip install fastapi uvicorn requests
uvicorn main:app --host 0.0.0.0 --port 8000
```

**3. Run the app**

```bash
flutter pub get
flutter run
```

> The Flutter app connects to your backend's address. Change the URL in `lib/api_service.dart:6` to match your backend's address.

## Configuration

| Setting | Location | Default |
|---|---|---|
| Backend URL | `lib/api_service.dart:6` | `[YOUR_BACKEND_URL]` |
| Ollama model | `backend/main.py:42` | `qwen2.5:3b` |
| History limit | `backend/main.py:13` | 20 messages |

## License

MIT
