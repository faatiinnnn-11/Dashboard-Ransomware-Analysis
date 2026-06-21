# LLM Implementation Plan And Setup

## Purpose

This document tracks the implementation of the AI explanation layer for the **Ransomware Analysis Testbed** dashboard.

The LLM is not a ransomware detector. It is an interpretation layer only.

Correct responsibility split:

```text
CSV evidence -> backend validation -> Random Forest ML verdict -> LLM explanation
```

The LLM must never replace:

```text
ML verdict
risk score
confidence
feature scores
model reliability
top evidence values
```

## Current Implementation Status

Implemented files:

```text
backend/app/services/llm_service.py
backend/app/api/routes_analysis.py
backend/app/config.py
frontend/src/api/analysisApi.js
frontend/src/App.jsx
frontend/src/styles.css
.env.example
docs/LLMimplementation.md
```

New backend endpoint:

```text
POST /api/explain/{case_id}
```

Current local provider configuration:

```text
LLM_PROVIDER=groq
GROQ_MODEL=llama-3.1-8b-instant
```

The Groq API key is stored only in the local `.env` file, which is excluded by `.gitignore`.

Dashboard behavior:

1. User uploads a behavioral CSV.
2. Backend validates the CSV.
3. User runs Random Forest ML analysis.
4. User clicks **Generate Explanation**.
5. Backend sends only the structured analysis result to the selected LLM provider.
6. Dashboard displays a grounded explanation.

## Provider Options

The backend supports three modes:

```text
LLM_PROVIDER=ollama
LLM_PROVIDER=groq
LLM_PROVIDER=disabled
```

### Option 1: Ollama Local

Recommended local model:

```text
qwen2.5:7b-instruct
```

Why use Ollama:

- keeps evidence local,
- works offline after model download,
- easier to explain for academic privacy/security,
- no API key needed,
- good for FYP demo when laptop performance is acceptable.

Ollama API notes:

- Ollama serves a local API by default at `http://localhost:11434/api`.
- The chat endpoint is `/api/chat`.
- JSON mode can be requested with `format: "json"`.

Sources:

- [Ollama API introduction](https://docs.ollama.com/api)
- [Ollama chat endpoint](https://docs.ollama.com/api/chat)
- [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)

### Option 2: Groq Cloud

Recommended fast hosted model:

```text
llama-3.1-8b-instant
```

Why use Groq:

- fast explanation latency,
- smoother dashboard demo,
- useful if the laptop struggles with local Ollama,
- OpenAI-compatible chat-completions style API.

Groq is optional because it sends structured analysis data to a cloud provider. Do not send malware binaries, real victim data, or sensitive private evidence.

Sources:

- [Groq API reference](https://console.groq.com/docs/api-reference)
- [Groq text generation](https://console.groq.com/docs/text-chat)
- [Groq structured outputs](https://console.groq.com/docs/structured-outputs)

### Option 3: Disabled/Fallback

If no LLM is available, the backend returns a deterministic explanation built from the existing ML result.

This is useful for:

- offline demo,
- no API key,
- Ollama not running,
- avoiding failed dashboard flows.

## Environment Setup

Copy `.env.example` to `.env` if needed:

```powershell
cd C:\Ransomware_Analysis
Copy-Item .env.example .env
```

### Local Ollama Setup

Install Ollama, then pull the recommended model:

```powershell
ollama pull qwen2.5:7b-instruct
```

Run Ollama:

```powershell
ollama serve
```

Use this `.env` configuration:

```text
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b-instruct
LLM_TIMEOUT_SECONDS=30
LLM_TEMPERATURE=0.1
```

### Groq Setup

Use this `.env` configuration:

```text
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
LLM_TIMEOUT_SECONDS=30
LLM_TEMPERATURE=0.1
```

### Disable LLM Provider

Use this when you want deterministic backend explanation only:

```text
LLM_PROVIDER=disabled
```

## Anti-Hallucination Design

The LLM service uses a strict system prompt:

```text
Use only the JSON analysis result provided by the backend.
Do not change the ML verdict, confidence, risk score, model name, or evidence values.
If a detail is missing, say "not observed in the provided evidence".
Return only valid JSON.
```

The backend sends only this safe structured payload:

```text
sample_id
final_verdict
ml_verdict
evidence_verdict
decision_source
confidence
raw_model_confidence
risk_score
model_name
model_reliability
feature_summary
top_evidence
```

The backend does not send:

```text
malware binaries
payloads
raw executable content
real victim files
uncontrolled free-form claims
```

Generation settings:

```text
temperature=0.1
top_p=0.3
```

Reason:

- low temperature reduces creative variation,
- JSON output makes frontend rendering predictable,
- provider fallback prevents dashboard failure.

## Output Format

The LLM must return JSON with:

```text
summary
verdict_interpretation
key_evidence
limitations
recommended_next_steps
safety_note
```

The frontend displays:

```text
provider and model
summary
verdict interpretation
key evidence
limitations
recommended next steps
safety note
```

## How To Run

Install backend dependencies:

```powershell
cd C:\Ransomware_Analysis\backend
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start backend:

```powershell
cd C:\Ransomware_Analysis\backend
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Start frontend:

```powershell
cd C:\Ransomware_Analysis\frontend
npm run dev
```

If `npm` is unavailable in PATH:

```powershell
cd C:\Ransomware_Analysis\frontend
& "C:\Users\User\AppData\Local\OpenAI\Codex\bin\node.exe" .\node_modules\vite\bin\vite.js --host 127.0.0.1
```

Dashboard:

```text
http://127.0.0.1:5173
```

## Dashboard Use

1. Upload dashboard-ready behavioral CSV.
2. Click **Validate CSV**.
3. Click **Run ML Analysis**.
4. Review Random Forest verdict.
5. Click **Generate Explanation**.
6. Read the grounded LLM interpretation.

## FYP Explanation Text

Recommended report wording:

```text
The LLM component is implemented as an optional explanation layer. It does not perform ransomware detection and does not modify the machine learning verdict. The final verdict is produced by the Random Forest model using structured behavioral evidence. The LLM receives only the backend's structured analysis result and generates a natural-language interpretation for user understanding. To reduce hallucination, the prompt restricts the model to the provided JSON evidence, uses low temperature, requests JSON output, and includes a deterministic fallback explanation when the LLM provider is unavailable.
```

## Future Improvements

Possible future additions:

- add explanation quality checklist,
- save explanation outputs per case ID,
- add provider latency display,
- add Ollama/Groq provider toggle in dashboard settings,
- add supervisor-friendly PDF export,
- add prompt regression tests to detect hallucinated fields.
