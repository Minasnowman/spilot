# 🚀 SheetCopilot Setup Guide

## ⚠️ Current Issue

**Python Version**: 3.6.5 (DETECTED)  
**Required**: Python 3.8+ (Recommended: 3.10 or 3.11)  
**Pip**: Not installed

---

## 📋 Prerequisites

### 1. Install Python 3.10+

**Windows (Recommended)**:
```powershell
# Download Python 3.10 dari:
https://www.python.org/downloads/release/python-31011/

# Atau gunakan winget:
winget install Python.Python.3.10

# Verify installation:
python --version  # Should show 3.10.x or higher
```

**Alternative: Anaconda/Miniconda**:
```powershell
# Download Miniconda:
https://docs.conda.io/en/latest/miniconda.html

# Create environment:
conda create -n sheetcopilot python=3.10
conda activate sheetcopilot
```

---

## 🔧 Installation Steps

### Option A: Using Virtual Environment (Recommended)

```powershell
# 1. Navigate to project
cd "c:\Users\bayur\OneDrive\Dokumen\SheetCopilot-main"

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 4. Upgrade pip
python -m pip install --upgrade pip

# 5. Install API dependencies
cd agent\api
pip install -r requirements.txt

# 6. Install main agent dependencies
cd ..\..
pip install -r requirements.txt
```

### Option B: Using Conda

```powershell
# 1. Create environment
conda create -n sheetcopilot python=3.10
conda activate sheetcopilot

# 2. Navigate to project
cd "c:\Users\bayur\OneDrive\Dokumen\SheetCopilot-main"

# 3. Install dependencies
cd agent\api
pip install -r requirements.txt

cd ..\..
pip install -r requirements.txt
```

---

## 🔑 Configure API Keys

### 1. Create `.env` file (Already done! ✅)

File: `.env` (sudah dibuat di root)

```bash
GEMINI_API_KEY=AIzaSyCNJoTCz-Gpq7OyDDsQ1hENFEcKY9Sd0Jo
SHEETCOPILOT_API_KEYS=dev_key_12345,test_key_67890
SHEETCOPILOT_ALLOWED_ORIGINS=https://script.google.com,http://localhost:3000
SESSION_STORE_TYPE=memory
BACKEND_MODE=plan_only
```

### 2. Environment Variables (Alternative)

```powershell
# PowerShell
$env:GEMINI_API_KEY="AIzaSyCNJoTCz-Gpq7OyDDsQ1hENFEcKY9Sd0Jo"
$env:SHEETCOPILOT_API_KEYS="dev_key_12345"
```

---

## 🚀 Start API Server

### Development Mode

```powershell
# Make sure venv is activated
cd "c:\Users\bayur\OneDrive\Dokumen\SheetCopilot-main\agent\api"

# Run server
python main.py
```

Expected output:
```
INFO:     SheetCopilot Backend starting...
INFO:     Initializing session store...
INFO:     Initializing LLM orchestrator...
INFO:     Gemini models initialized
INFO:     ✅ SheetCopilot Backend ready!
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Production Mode

```powershell
uvicorn agent.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## 🧪 Test API

### 1. Health Check

```powershell
# PowerShell
Invoke-RestMethod -Uri "http://localhost:8000/health"

# Or use curl (if installed)
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "llm_primary": true,
    "llm_fallback": true,
    "session_store": true
  }
}
```

### 2. Test Planning Endpoint

```powershell
$body = @{
    instruction = "Buat chart kolom dari data A1:C10"
    spreadsheetId = "test123"
    sheetContext = @{
        activeSheet = "Sheet1"
        selectedRange = "A1:C10"
        sheetNames = @("Sheet1", "Data")
    }
    locale = "id-ID"
    timezone = "Asia/Jakarta"
} | ConvertTo-Json

$headers = @{
    "X-Api-Key" = "dev_key_12345"
    "Content-Type" = "application/json"
}

Invoke-RestMethod -Uri "http://localhost:8000/v1/plan" `
    -Method Post `
    -Headers $headers `
    -Body $body
```

Expected response:
```json
{
  "sessionId": "sess_abc123...",
  "status": "processing",
  "message": "Planning in progress..."
}
```

### 3. Get Session Result

```powershell
$sessionId = "sess_abc123..."  # From previous response
$headers = @{
    "X-Api-Key" = "dev_key_12345"
}

Invoke-RestMethod -Uri "http://localhost:8000/v1/sessions/$sessionId" `
    -Headers $headers
```

---

## 📱 Deploy Apps Script

### 1. Open Google Apps Script

1. Buka Google Sheets
2. Extensions → Apps Script
3. Create new project: "SheetCopilot"

### 2. Copy Files

Copy these files dari `apps_script/` folder:
- `Code.gs`
- `ActionExecutor.gs`
- `Sidebar.html`

### 3. Update Configuration

File: `Code.gs`

```javascript
const CONFIG = {
  BACKEND_URL: 'http://localhost:8000',  // ⚠️ Change to deployed URL
  API_KEY: 'dev_key_12345',              // ⚠️ Use production key
  SIDEBAR_TITLE: 'SheetCopilot Assistant',
  MENU_TITLE: 'SheetCopilot'
};
```

**⚠️ Important**: 
- `http://localhost:8000` hanya untuk testing lokal (tidak bisa diakses dari Google Apps Script cloud)
- Deploy backend ke **Cloud Run** atau **Railway** untuk production

### 4. Test Add-on

1. Refresh spreadsheet
2. Menu "SheetCopilot" akan muncul
3. Click "🤖 Open Assistant"
4. Test dengan instruksi: "Buat chart dari A1:C10"

---

## 🌐 Deploy Backend (Production)

### Option 1: Google Cloud Run (Recommended)

```bash
# 1. Install Google Cloud SDK
# https://cloud.google.com/sdk/docs/install

# 2. Login
gcloud auth login

# 3. Set project
gcloud config set project YOUR_PROJECT_ID

# 4. Build container
cd agent/api
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/sheetcopilot-api

# 5. Deploy
gcloud run deploy sheetcopilot-api \
  --image gcr.io/YOUR_PROJECT_ID/sheetcopilot-api \
  --platform managed \
  --region asia-southeast1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=AIzaSyCNJoTCz-Gpq7OyDDsQ1hENFEcKY9Sd0Jo

# Get URL (e.g., https://sheetcopilot-api-xxx.run.app)
```

### Option 2: Railway.app

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. Initialize
cd "c:\Users\bayur\OneDrive\Dokumen\SheetCopilot-main"
railway init

# 4. Add environment variables
railway variables set GEMINI_API_KEY=AIzaSyCNJoTCz-Gpq7OyDDsQ1hENFEcKY9Sd0Jo

# 5. Deploy
railway up
```

### Option 3: Heroku

```bash
# 1. Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# 2. Login
heroku login

# 3. Create app
heroku create sheetcopilot-api

# 4. Set env vars
heroku config:set GEMINI_API_KEY=AIzaSyCNJoTCz-Gpq7OyDDsQ1hENFEcKY9Sd0Jo

# 5. Deploy
git push heroku main
```

---

## 🐛 Troubleshooting

### Error: "Module not found"

```powershell
# Reinstall dependencies
pip install -r agent\api\requirements.txt --force-reinstall
```

### Error: "Port already in use"

```powershell
# Change port in main.py or:
python agent\api\main.py --port 8001
```

### Error: "Gemini API key invalid"

```powershell
# Verify API key
echo $env:GEMINI_API_KEY

# Or check .env file
cat .env
```

### Error: "CORS blocked"

Update `SHEETCOPILOT_ALLOWED_ORIGINS` di `.env`:
```
SHEETCOPILOT_ALLOWED_ORIGINS=https://script.google.com,https://YOUR_DOMAIN
```

---

## 📚 Next Steps

1. ✅ Install Python 3.10+
2. ✅ Create virtual environment
3. ✅ Install dependencies
4. ✅ Start API server
5. ✅ Test endpoints
6. ✅ Deploy backend
7. ✅ Update Apps Script config
8. ✅ Test end-to-end

---

## 🎯 Quick Start (TL;DR)

```powershell
# 1. Install Python 3.10+
python --version  # Check version

# 2. Create venv
cd "c:\Users\bayur\OneDrive\Dokumen\SheetCopilot-main"
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install deps
pip install -r agent\api\requirements.txt

# 4. Start server
cd agent\api
python main.py

# 5. Test
curl http://localhost:8000/health
```

---

## 📞 Support

**Issues**: GitHub Issues  
**Documentation**: `/docs` folder  
**API Docs**: `http://localhost:8000/docs` (when server running)

---

**Status**: ✅ Configuration complete  
**Next**: Install Python 3.10+ and start server