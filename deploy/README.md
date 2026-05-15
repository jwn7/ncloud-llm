# ncloud-llm server deployment

Target server: `hp-dev-llm-srv01` (`10.0.4.6`)

## Runtime wiring

```text
app server:10.0.2.6 -> llm server:8000 -> local Ollama:11434
```

## Environment

Copy `deploy/llm.env.example` to the deployed LLM app root as `.env`.

Important server values:

```env
LLM_BACKEND=ollama
LLM_MODEL=llama3.1
OLLAMA_BASE_URL=http://127.0.0.1:11434
```

## Ollama

```bash
ollama pull llama3.1
ollama run llama3.1 "ping"
```

## Smoke checks

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/generate \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"한국어로 짧게 ping이라고 답해줘.","max_tokens":64}'
```
