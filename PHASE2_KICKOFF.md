# 🚀 Phase 2 Kickoff - Deployment & Production Readiness

**Date**: 2025-01-XX  
**Status**: ✅ READY TO BEGIN  
**Prerequisites**: Phase 1 at 80% complete

---

## 📊 Phase 1 Summary

### ✅ Completed (80%)
- Backend architecture (BaseBackend, PlanOnlyBackend, ExcelBackend)
- Backend factory & selector
- FastAPI REST API (3 endpoints)
- LLM integration (Gemini primary, OpenAI fallback)
- Apps Script executor (44 methods)
- Sidebar UI
- Pydantic V2 migration ✅ NEW!
- Docker configuration ✅ NEW!
- Deployment guide ✅ NEW!

### ⚠️ Pending (Minor)
- Backend test alignment (non-blocking)
- Apps Script configuration (pending deployment URL)

---

## 🎯 Phase 2 Objectives

### Primary Goals
1. **Deploy Backend to Production**
   - Choose platform (Cloud Run/Railway/Render)
   - Configure environment variables
   - Deploy and verify

2. **Apps Script Integration**
   - Update BACKEND_URL
   - Test end-to-end flow
   - Deploy as Google Workspace Add-on

3. **Observability & Monitoring**
   - Structured logging
   - Error tracking (Sentry)
   - Performance metrics

4. **Production Hardening**
   - Security audit
   - Rate limiting validation
   - Error handling improvements

### Secondary Goals
5. **Enhanced LLM Prompting**
   - Improve action generation accuracy
   - Add few-shot examples
   - Implement prompt templates

6. **YAML Workflow Engine** (Phase 4 preview)
   - Design workflow schema
   - Build validator
   - Create template registry

---

## 📋 Task Breakdown

### Sprint 3: Deployment & Integration (40 hours)

#### Task 3.1: Backend Deployment (8 hours)

**Option A: Google Cloud Run** (Recommended)
```bash
# Prerequisites
- Google Cloud account
- gcloud CLI installed
- Gemini API key

# Steps
1. Create GCP project
2. Enable Cloud Run API
3. Build container: gcloud builds submit --tag gcr.io/PROJECT/sheetcopilot-api
4. Deploy: gcloud run deploy sheetcopilot-api --image=... --allow-unauthenticated
5. Get URL: gcloud run services describe sheetcopilot-api --format='value(status.url)'
```

**Option B: Railway** (Fastest)
```bash
# Prerequisites
- Railway account
- Railway CLI

# Steps
1. railway init
2. railway variables set GEMINI_API_KEY=...
3. railway up
4. railway domain
```

**Deliverable**: Live API URL (e.g., `https://sheetcopilot-api-xxx.run.app`)

#### Task 3.2: Apps Script Configuration (2 hours)

```javascript
// Update apps_script/Code.gs
const CONFIG = {
  BACKEND_URL: 'https://sheetcopilot-api-xxx.run.app',  // ⬅️ Production URL
  API_KEY: 'prod_key_here',  // ⬅️ Generate secure key
  TIMEOUT: 30000,  // 30 seconds
  RETRY_ATTEMPTS: 3
};
```

**Steps**:
1. Generate production API key: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
2. Update CONFIG in Code.gs
3. Test locally: `clasp push`
4. Deploy to Apps Script: `clasp deploy`

**Deliverable**: Deployed Apps Script add-on

#### Task 3.3: End-to-End Testing (4 hours)

**Test Cases**:
1. **Simple Write**
   - Instruction: "Tulis 'Hello World' di cell A1"
   - Expected: Action package dengan write_range

2. **Chart Creation**
   - Instruction: "Buat chart kolom dari data A1:C10"
   - Expected: Action package dengan create_chart

3. **Data Sorting**
   - Instruction: "Sort data by kolom A ascending"
   - Expected: Action package dengan sort_range

4. **Complex Workflow**
   - Instruction: "Buat pivot table dari data penjualan dan chart summary"
   - Expected: Multiple actions dengan dependencies

**Deliverable**: Test results document

#### Task 3.4: Observability Setup (6 hours)

**Logging**:
```python
# agent/api/main.py
import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

# Structured logging
logger.info("plan_created", extra={
    "session_id": session_id,
    "user_id": request.userId,
    "instruction_length": len(request.instruction)
})
```

**Metrics**:
- Request latency (p50, p95, p99)
- LLM response time
- Actions per plan
- Error rate

**Error Tracking** (Sentry):
```python
import sentry_sdk

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    traces_sample_rate=0.1,
    environment="production"
)
```

**Deliverable**: Logging & monitoring dashboard

#### Task 3.5: Security Audit (4 hours)

**Checklist**:
- [ ] API keys rotated from development
- [ ] HTTPS enforced
- [ ] CORS properly configured
- [ ] Rate limiting tested
- [ ] Input validation comprehensive
- [ ] Error messages don't leak sensitive info
- [ ] Secrets in environment variables (not code)

**Deliverable**: Security audit report

#### Task 3.6: Performance Optimization (6 hours)

**Areas**:
1. **LLM Caching**
   - Cache common instruction patterns
   - Reduce redundant API calls

2. **Session Storage**
   - Move from in-memory to Redis
   - Implement TTL for sessions

3. **Response Compression**
   - Enable gzip for API responses
   - Reduce payload size

4. **Async Improvements**
   - Optimize background tasks
   - Implement task queuing

**Deliverable**: Performance benchmarks

#### Task 3.7: Documentation Updates (4 hours)

**Documents to Create/Update**:
- [ ] API documentation (OpenAPI/Swagger)
- [ ] Apps Script integration guide
- [ ] User guide for Google Sheets users
- [ ] Troubleshooting guide
- [ ] Architecture diagram

**Deliverable**: Complete documentation set

#### Task 3.8: CI/CD Pipeline (6 hours)

**GitHub Actions Workflow**:
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: pytest tests/ -v
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Cloud Run
        uses: google-github-actions/deploy-cloudrun@v1
        with:
          service: sheetcopilot-api
          image: gcr.io/${{ secrets.GCP_PROJECT_ID }}/sheetcopilot-api
```

**Deliverable**: Automated deployment pipeline

---

## 🧪 Acceptance Criteria

### Must Have ✅
- [ ] Backend deployed and accessible via HTTPS
- [ ] Health endpoint returns 200
- [ ] POST /v1/plan creates session
- [ ] GET /v1/sessions/{id} returns actions
- [ ] Apps Script can call backend
- [ ] End-to-end test passes (user instruction → action execution)
- [ ] Error tracking active (Sentry)
- [ ] Logs are structured and searchable

### Nice to Have 🌟
- [ ] Response time < 3 seconds for 95% of requests
- [ ] API uptime > 99%
- [ ] Automated deployment on git push
- [ ] Comprehensive API documentation
- [ ] User guide published

---

## 📊 Success Metrics

### Technical Metrics
- **API Availability**: > 99%
- **Response Time**: p95 < 3 seconds
- **Error Rate**: < 1%
- **Test Coverage**: > 80%

### Business Metrics
- **Plans Created**: Track daily volume
- **Success Rate**: % of plans that execute successfully
- **User Satisfaction**: Collect feedback via Apps Script

---

## 🚦 Go/No-Go Decision Points

### Before Deployment
- [ ] All Phase 1 tests passing (or documented exceptions)
- [ ] Environment variables configured
- [ ] API keys secured
- [ ] Deployment platform selected and configured

### Before Apps Script Launch
- [ ] Backend deployed and stable
- [ ] End-to-end tests passing
- [ ] Error handling validated
- [ ] User documentation ready

### Before Public Announcement
- [ ] Monitoring and alerting active
- [ ] Incident response plan documented
- [ ] User support channel established

---

## 🔄 Rollback Plan

If issues arise post-deployment:

1. **Immediate**: Switch Apps Script to previous backend URL
2. **Short-term**: Roll back to previous Docker image
3. **Long-term**: Fix issues, test in staging, redeploy

**Rollback Command**:
```bash
# Cloud Run
gcloud run services update-traffic sheetcopilot-api --to-revisions=PREVIOUS_REVISION=100

# Railway
railway rollback
```

---

## 📞 Next Steps

### Immediate (Today)
1. Choose deployment platform (Cloud Run recommended)
2. Set up cloud account and CLI
3. Create production .env file
4. Run deployment script

### This Week
1. Deploy backend
2. Configure Apps Script
3. Run end-to-end tests
4. Set up monitoring

### Next Week
1. Security audit
2. Performance optimization
3. Documentation
4. CI/CD pipeline

---

## 📚 Resources

- [Deployment Guide](./DEPLOYMENT_GUIDE.md)
- [Phase 1 Final Status](./PHASE1_FINAL_STATUS.md)
- [API Contract](./docs/api_contract.yaml)
- [Apps Script Files](./apps_script/)
- [Docker Configuration](./Dockerfile)

---

**Ready to Deploy?** 🚀

Run this command to start:
```bash
# Test locally first
docker-compose up

# Then deploy to production
# (Choose your platform from DEPLOYMENT_GUIDE.md)
```

---

*Phase 2 kicked off and ready for execution!*  
*For detailed deployment steps, see: [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)*