# 🚀 SheetCopilot Deployment Guide

This guide covers deploying the SheetCopilot backend API to production.

---

## 📋 Prerequisites

- Docker installed
- Google Gemini API key
- (Optional) OpenAI/Anthropic API keys for fallback
- Git repository access

---

## 🏗️ Deployment Options

### Option 1: Docker (Recommended)

#### Local Testing
```bash
# 1. Clone repository
git clone <your-repo-url>
cd spilot

# 2. Create .env file
cp .env.example .env
# Edit .env and add your API keys

# 3. Build and run
docker-compose up --build

# 4. Test
curl http://localhost:8000/health
```

#### Production Deployment
```bash
# Build production image
docker build -t sheetcopilot-api:latest .

# Run with production config
docker run -d \
  --name sheetcopilot-api \
  -p 8000:8000 \
  -e GEMINI_API_KEY=your_key \
  -e API_KEY=your_api_key \
  -e ALLOWED_ORIGINS=https://script.google.com \
  sheetcopilot-api:latest
```

---

### Option 2: Cloud Run (Google Cloud)

**Best for**: Serverless, auto-scaling, pay-per-use

```bash
# 1. Install Google Cloud SDK
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# 2. Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/sheetcopilot-api

# 3. Deploy to Cloud Run
gcloud run deploy sheetcopilot-api \
  --image gcr.io/YOUR_PROJECT_ID/sheetcopilot-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY \
  --set-env-vars API_KEY=$API_KEY \
  --set-env-vars BACKEND_MODE=plan_only \
  --max-instances 10 \
  --memory 512Mi \
  --cpu 1

# 4. Get deployment URL
gcloud run services describe sheetcopilot-api --region us-central1 --format 'value(status.url)'
```

**Cost Estimate**: $0-20/month (free tier: 2M requests/month)

---

### Option 3: Railway

**Best for**: Quick deployment, simple pricing

```bash
# 1. Install Railway CLI
npm i -g @railway/cli

# 2. Login
railway login

# 3. Initialize project
railway init

# 4. Add environment variables
railway variables set GEMINI_API_KEY=your_key
railway variables set API_KEY=your_api_key
railway variables set BACKEND_MODE=plan_only
railway variables set ALLOWED_ORIGINS=https://script.google.com

# 5. Deploy
railway up

# 6. Get deployment URL
railway domain
```

**Cost Estimate**: $5-10/month (free tier: $5 credit/month)

---

### Option 4: Render

**Best for**: Free tier, automatic SSL

1. Go to https://render.com
2. Connect your GitHub repository
3. Create new Web Service
4. Configure:
   - **Build Command**: `pip install -r agent/api/requirements.txt`
   - **Start Command**: `python -m uvicorn agent.api.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables:
   - `GEMINI_API_KEY`
   - `API_KEY`
   - `BACKEND_MODE=plan_only`
   - `ALLOWED_ORIGINS=https://script.google.com`
6. Deploy

**Cost Estimate**: Free tier available (auto-sleep after 15 min inactivity)

---

### Option 5: Heroku

```bash
# 1. Install Heroku CLI
heroku login

# 2. Create app
heroku create sheetcopilot-api

# 3. Set environment variables
heroku config:set GEMINI_API_KEY=your_key
heroku config:set API_KEY=your_api_key
heroku config:set BACKEND_MODE=plan_only
heroku config:set ALLOWED_ORIGINS=https://script.google.com

# 4. Deploy
git push heroku main

# 5. Open app
heroku open
```

**Cost Estimate**: $7/month (Eco Dynos)

---

## 🔐 Security Configuration

### 1. Generate Secure API Keys

```bash
# Generate API Key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate HMAC Secret
python -c "import secrets; print(secrets.token_hex(32))"
```

### 2. Configure CORS

**Development**:
```bash
ALLOWED_ORIGINS=*
```

**Production**:
```bash
ALLOWED_ORIGINS=https://script.google.com,https://accounts.google.com
```

### 3. Enable HTTPS

All major cloud platforms provide automatic HTTPS. Ensure:
- Force HTTPS redirect
- Use HSTS headers
- Validate SSL certificates

---

## 🔍 Post-Deployment Verification

### 1. Health Check
```bash
curl https://your-api-url.com/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "version": "1.0",
  "timestamp": "2024-01-01T00:00:00Z",
  "components": {
    "llm_primary": "available",
    "backend": "plan_only"
  }
}
```

### 2. Test Plan Endpoint
```bash
curl -X POST https://your-api-url.com/v1/plan \
  -H "Content-Type: application/json" \
  -H "X-Api-Key: your_api_key" \
  -d '{
    "instruction": "Sort data by column A ascending",
    "spreadsheetId": "test123",
    "sheetContext": {
      "activeSheet": "Sheet1"
    }
  }'
```

**Expected Response**:
```json
{
  "sessionId": "sess_abc123",
  "status": "processing",
  "message": "Planning in progress"
}
```

### 3. Test Session Retrieval
```bash
curl https://your-api-url.com/v1/sessions/sess_abc123 \
  -H "X-Api-Key: your_api_key"
```

---

## 📊 Monitoring & Observability

### Essential Metrics to Track

1. **API Performance**
   - Request latency (p50, p95, p99)
   - Requests per minute
   - Error rate (4xx, 5xx)

2. **LLM Performance**
   - LLM response time
   - Token usage
   - Error/fallback rate

3. **Business Metrics**
   - Plans created per day
   - Actions per plan (avg)
   - Clarification rate

### Logging Setup

Add structured logging in production:

```python
# agent/api/main.py
import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Error Tracking

**Option 1: Sentry**
```bash
pip install sentry-sdk

# In agent/api/main.py
import sentry_sdk
sentry_sdk.init(dsn="your_sentry_dsn")
```

**Option 2: Application Insights (Azure)**
```bash
pip install applicationinsights

# Configure in code
from applicationinsights import TelemetryClient
tc = TelemetryClient('your_key')
```

---

## 🔄 CI/CD Setup

### GitHub Actions Example

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Cloud Run

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Cloud SDK
        uses: google-github-actions/setup-gcloud@v1
        with:
          service_account_key: ${{ secrets.GCP_SA_KEY }}
          project_id: ${{ secrets.GCP_PROJECT_ID }}
      
      - name: Build and Push
        run: |
          gcloud builds submit --tag gcr.io/${{ secrets.GCP_PROJECT_ID }}/sheetcopilot-api
      
      - name: Deploy to Cloud Run
        run: |
          gcloud run deploy sheetcopilot-api \
            --image gcr.io/${{ secrets.GCP_PROJECT_ID }}/sheetcopilot-api \
            --platform managed \
            --region us-central1 \
            --allow-unauthenticated
```

---

## 📱 Update Apps Script Configuration

After deployment, update `apps_script/Code.gs`:

```javascript
const CONFIG = {
  BACKEND_URL: 'https://your-api-url.com',  // ⬅️ Update this
  API_KEY: 'your_production_api_key'        // ⬅️ Update this
};
```

Deploy to Google Apps Script:
1. Go to https://script.google.com
2. Create new project: "SheetCopilot"
3. Copy all files from `apps_script/`
4. Deploy as Add-on

---

## 🐛 Troubleshooting

### Issue: API returns 503 (Service Unavailable)

**Check**:
1. GEMINI_API_KEY is set correctly
2. API key has quota/credits
3. LLM service is reachable

**Solution**:
```bash
# Test Gemini API directly
curl https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent?key=$GEMINI_API_KEY
```

### Issue: CORS errors in Apps Script

**Check**:
1. ALLOWED_ORIGINS includes `https://script.google.com`
2. CORS middleware is enabled

**Solution**:
```bash
# Update environment variable
ALLOWED_ORIGINS=https://script.google.com,https://accounts.google.com
```

### Issue: Rate limiting too aggressive

**Solution**:
```bash
# Increase rate limit
RATE_LIMIT_PER_MINUTE=120
```

---

## 📈 Scaling Considerations

### Traffic < 1K requests/day
- **Recommendation**: Railway/Render free tier
- **Cost**: Free

### Traffic 1K-100K requests/day
- **Recommendation**: Cloud Run with auto-scaling
- **Cost**: $10-50/month

### Traffic > 100K requests/day
- **Recommendation**: Cloud Run + Redis + Load Balancer
- **Cost**: $50-200/month
- **Setup**:
  - Add Redis for session caching
  - Enable Cloud Load Balancing
  - Configure CDN for static assets

---

## ✅ Production Checklist

Before going live, verify:

- [ ] Environment variables set securely
- [ ] API keys rotated from development
- [ ] CORS properly configured
- [ ] HTTPS enabled and enforced
- [ ] Rate limiting configured
- [ ] Logging and monitoring active
- [ ] Health checks passing
- [ ] Error tracking (Sentry) configured
- [ ] Backup/disaster recovery plan
- [ ] Documentation updated with deployment URL
- [ ] Apps Script updated with production URL
- [ ] End-to-end test completed

---

## 🎉 Success!

Your SheetCopilot backend is now deployed and ready to handle requests from Google Sheets!

**Next Steps**:
1. Test with real Google Sheets
2. Monitor initial usage
3. Gather user feedback
4. Iterate and improve

For support, see: [GitHub Issues](your-repo-url/issues)