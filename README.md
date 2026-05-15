# ncloud-llm

Local LLM API server for `navercloud-ai`.

## Run

```powershell
.\.venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Environment

Copy `.env.example` to `.env` and set the local model runtime.

```env
LLM_BACKEND=ollama
LLM_MODEL=llama3.1
OLLAMA_BASE_URL=http://127.0.0.1:11434
INTERNAL_API_KEY=
```

Start Ollama and pull the model before running this API server.

```powershell
ollama serve
ollama pull llama3.1
```

## API

- `GET /health`
- `POST /generate`
