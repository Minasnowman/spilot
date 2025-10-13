# SheetCopilot API Backend

FastAPI backend untuk Google Sheets Add-on dengan multi-provider LLM support.

## 🎯 Features

- **Multi-Provider LLM**: Gemini (Flash → Pro) → OpenAI (Mini → Standard) → Anthropic (optional)
- **Auto-Escalation**: Intelligent escalation based on complexity, failures, context length
- **Session Management**: In-memory (dev) + Redis (production) support
- **Security**: API key auth, HMAC signatures, rate limiting, CORS
- **Type-Safe**: Pydantic schemas dengan full validation
- **Production-Ready**: Logging, monitoring, error handling, idempotency

## 📋 API Endpoints

### **POST /v1/plan**
Create planning session dari user instruction.

**Request:**
```json
{
  "instruction": "Buat chart kolom dari data A1:C10",
  "spreadsheetId": "1abc...xyz",
  "sheetContext": {
    "activeSheet": "Sheet1",
    "selectedRange": "A1:C10",
    "sheetNames": ["Sheet1", "Data"]
  },
  "locale": "id-ID",
  "timezone": "Asia/Jakarta"
}
```

**Response (202 Accepted):**
```json
{
  "sessionId": "sess_abc123",
  "status": "processing",
  "message": "Planning in progress...",
  "estimatedProcessingTime": 3.0
}
```

### **GET /v1/sessions/{id}**
Polling untuk mendapatkan hasil planning.

**Response (200 OK):**
```json
{
  "sessionId": "sess_abc123",
  "status": "completed",
  "actions": {
    "version": "1.0",
    "actions": [
      {
        "id": "action_1",
        "name": "CreateChart",
        "args": {
          "range": "Sheet1!A1:C10",
          "chartType": "Column",
          "position": {"row": 2, "col": 5}
        },
        "deps": [],
        "description": "Create column chart"
      }
    ],
    "safety": {
      "requiresConfirmation": false,
      "riskLevel": "low",
      "potentialDestructiveOps": [],
      "warnings": []
    }
  },
  "yamlPreview": "version: 1.0\nactions:\n  - id: action_1\n    name: CreateChart",
  "createdAt": "2024-01-15T10:30:00Z",
  "completedAt": "2024-01-15T10:30:03Z"
}
```

**Status Values:**
- `pending`: Session created, waiting to start
- `processing`: LLM processing in progress
- `completed`: Planning completed, actions ready
- `needs_clarification`: Instruction ambiguous, need user input
- `failed`: Planning failed, check error field

### **POST /v1/respond**
Respond to clarification question.

**Request:**
```json
{
  "sessionId": "sess_abc123",
  "answer": "Gunakan chart kolom"
}
```

**Response:**
```json
{
  "sessionId": "sess_def456",
  "status": "processing",
  "message": "Processing with your clarification..."
}
```

### **GET /health**
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z",
  "components": {
    "llm_primary": true,
    "llm_fallback": true,
    "session_store": true
  }
}
```

## 🔧 Setup

### **1. Install Dependencies**

```bash
cd agent/api
pip install -r requirements.txt
```

### **2. Configure Environment Variables**

Create `.env` file:

```bash
# LLM API Keys
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
# ANTHROPIC_API_KEY=your_anthropic_api_key_here  # Optional

# API Security
SHEETCOPILOT_API_KEYS=key1,key2,key3
SHEETCOPILOT_HMAC_SECRET=your_secret_key_here

# CORS (comma-separated origins)
SHEETCOPILOT_ALLOWED_ORIGINS=https://script.google.com,http://localhost:3000

# Session Store
SESSION_STORE_TYPE=memory  # or 'redis'
# REDIS_URL=redis://localhost:6379  # If using Redis
```

### **3. Run Server**

```bash
# Development (with auto-reload)
python main.py

# Production (with uvicorn)
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Server akan running di: `http://localhost:8000`

API docs: `http://localhost:8000/docs`

## 🔐 Authentication

### **API Key (Recommended untuk development)**

Kirim API key di header:

```bash
curl -X POST http://localhost:8000/v1/plan \
  -H "X-Api-Key: your_api_key" \
  -H "Content-Type: application/json" \
  -d '{"instruction": "test", "spreadsheetId": "123", "sheetContext": {...}}'
```

### **HMAC Signature (Recommended untuk production)**

```bash
# Generate signature
timestamp=$(date +%s)
body='{"instruction":"test",...}'
signature=$(echo -n "${timestamp}.${body}" | openssl dgst -sha256 -hmac "your_secret" | cut -d' ' -f2)

# Send request
curl -X POST http://localhost:8000/v1/plan \
  -H "X-Api-Key: your_api_key" \
  -H "X-Timestamp: ${timestamp}" \
  -H "X-Signature: ${signature}" \
  -H "Content-Type: application/json" \
  -d "${body}"
```

### **Idempotency**

Untuk mencegah duplicate requests (e.g., network retry):

```bash
curl -X POST http://localhost:8000/v1/plan \
  -H "X-Api-Key: your_api_key" \
  -H "X-Idempotency-Key: unique_request_id_123" \
  -H "Content-Type: application/json" \
  -d '{"instruction": "test", ...}'
```

Jika request dengan `Idempotency-Key` yang sama dikirim lagi, server akan return session yang sama.

## 📊 Monitoring

### **Health Check**

```bash
curl http://localhost:8000/health
```

### **Logs**

Server logs include:
- Request/response timing
- LLM provider selection
- Token usage
- Errors and warnings

Example log:

```
2024-01-15 10:30:00 - INFO - → POST /v1/plan from 192.168.1.100
2024-01-15 10:30:01 - INFO - Complexity score: 0.35
2024-01-15 10:30:01 - INFO - Trying gemini:flash...
2024-01-15 10:30:03 - INFO - Gemini flash success: 1523 tokens
2024-01-15 10:30:03 - INFO - Planning completed: sess_abc123
2024-01-15 10:30:03 - INFO - ← POST /v1/plan 202 (3.124s)
```

## 🧪 Testing

### **Unit Tests**

```bash
pytest tests/test_api.py -v
```

### **Integration Tests**

```bash
# Start test server
uvicorn main:app --port 8001 &

# Run tests
pytest tests/test_integration.py -v

# Stop server
pkill -f uvicorn
```

### **Manual Testing dengan curl**

```bash
# 1. Create plan
SESSION_ID=$(curl -s -X POST http://localhost:8000/v1/plan \
  -H "X-Api-Key: test_key" \
  -H "Content-Type: application/json" \
  -d '{
    "instruction": "Sort data A1:C10 by column B",
    "spreadsheetId": "test123",
    "sheetContext": {
      "activeSheet": "Sheet1",
      "selectedRange": "A1:C10"
    }
  }' | jq -r '.sessionId')

echo "Session ID: $SESSION_ID"

# 2. Poll for results
curl -s http://localhost:8000/v1/sessions/$SESSION_ID \
  -H "X-Api-Key: test_key" | jq

# 3. If needs clarification
curl -s -X POST http://localhost:8000/v1/respond \
  -H "X-Api-Key: test_key" \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "'$SESSION_ID'",
    "answer": "Ascending order"
  }' | jq
```

## 🚀 Deployment

### **Docker**

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t sheetcopilot-api .
docker run -p 8000:8000 --env-file .env sheetcopilot-api
```

### **Cloud Run (GCP)**

```bash
gcloud run deploy sheetcopilot-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY,OPENAI_API_KEY=$OPENAI_API_KEY
```

### **Railway**

```bash
railway login
railway init
railway up
railway variables set GEMINI_API_KEY=$GEMINI_API_KEY
```

## 📚 Architecture

```
┌─────────────────────────────────────────────────────┐
│                   FastAPI App                       │
│  ┌─────────────────────────────────────────────┐   │
│  │  Middleware Stack                           │   │
│  │  - CORS                                     │   │
│  │  - Request Logging                          │   │
│  │  - API Key Auth                             │   │
│  │  - Rate Limiting                            │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  Routes (/v1/plan, /v1/sessions, etc)      │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  Session Store (In-memory / Redis)         │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  LLM Orchestrator                           │   │
│  │  - Complexity Detection                     │   │
│  │  - Provider Selection                       │   │
│  │  - Fallback Chain                           │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  LLM Clients                                │   │
│  │  - Gemini (Flash → Pro)                     │   │
│  │  - OpenAI (Mini → Standard)                 │   │
│  │  - Anthropic (Sonnet) [optional]            │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  Response Parser                            │   │
│  │  - JSON Extraction                          │   │
│  │  - Schema Validation                        │   │
│  │  - YAML Preview Generation                  │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

## 📝 License

MIT License - See LICENSE file for details