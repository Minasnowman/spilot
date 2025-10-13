# 🚀 SheetCopilot - Google Sheets AI Add-on

**Version**: 1.0  
**Status**: ✅ Ready for Deployment  
**Architecture**: YAML-first, Hybrid Backend (Plan-only/Google/Excel)

---

## 🎯 Quick Start

### Option 1: One-Command Deployment (Recommended)

```bash
# 1. Clone repository
git clone <your-repo-url>
cd spilot

# 2. Set up environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 3. Deploy
./deploy.sh
# Choose your platform (Local/Cloud Run/Railway)
```

### Option 2: Docker Compose (Local Testing)

```bash
# Start services
docker-compose up

# Test API
curl http://localhost:8000/health

# View docs
open http://localhost:8000/docs
```

### Option 3: Manual Deployment

See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for detailed platform-specific instructions.

---

## 📋 What is SheetCopilot?

SheetCopilot is an AI-powered Google Sheets Add-on that allows users to perform complex spreadsheet operations using natural language instructions.

### Key Features

- 🗣️ **Natural Language Interface** - "Buat chart dari data A1:C10"
- 🤖 **AI-Powered Planning** - Google Gemini generates action plans
- 📊 **44+ Operations** - Write, Chart, Sort, Filter, PivotTable, etc.
- 🔒 **Safety First** - Preview & confirm before execution
- 🌍 **Multi-Language** - Indonesian & English support
- ⚡ **Fast & Scalable** - Serverless architecture

### Architecture

```
┌─────────────────────────────────────────────────────┐
│         Google Sheets Add-on (Frontend)             │
│  ┌─────────────────────────────────────────────┐   │
│  │  Sidebar UI (HTML/JS)                       │   │
│  │  - Input instruksi                          │   │
│  │  - Preview actions                          │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓ UrlFetchApp                  │
│  ┌─────────────────────────────────────────────┐   │
│  │  Apps Script Server (Code.gs)               │   │
│  │  - ActionExecutor (44 methods)              │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
                      ↓ HTTPS
┌─────────────────────────────────────────────────────┐
│      Backend Planner (Python FastAPI)               │
│  - POST /v1/plan → Create planning session          │
│  - GET /v1/sessions/{id} → Get action package       │
│  - POST /v1/respond → Answer clarifications         │
│                      ↓                              │
│  - Gemini API (Primary LLM)                         │
│  - OpenAI/Anthropic (Fallback)                      │
└─────────────────────────────────────────────────────┘
```

---

## 🛠️ Installation

### Prerequisites

- Python 3.10+
- Docker (for containerized deployment)
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- (Optional) Google Cloud SDK for Cloud Run deployment

### Environment Setup

1. **Clone Repository**
   ```bash
   git clone <your-repo-url>
   cd spilot
   ```

2. **Configure Environment**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and set:
   - `GEMINI_API_KEY` - Your Google Gemini API key (required)
   - `API_KEY` - Generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
   - `ALLOWED_ORIGINS` - Set to `https://script.google.com` for production

3. **Install Dependencies**
   ```bash
   # Backend
   pip install -r agent/api/requirements.txt
   
   # Tests (optional)
   pip install -r tests/requirements.txt
   ```

---

## 🧪 Testing

### Run Test Suite

```bash
# All tests
pytest tests/ -v

# API tests only
pytest tests/test_api_endpoints.py -v

# With coverage
pytest tests/ --cov=agent --cov-report=html
```

### Manual Testing

```bash
# Start local server
docker-compose up

# Health check
curl http://localhost:8000/health

# Test plan endpoint
curl -X POST http://localhost:8000/v1/plan \
  -H "Content-Type: application/json" \
  -H "X-Api-Key: your_api_key" \
  -d '{
    "instruction": "Sort data by column A",
    "spreadsheetId": "test123",
    "sheetContext": {"activeSheet": "Sheet1"}
  }'
```

---

## 📦 Deployment

### Quick Deploy Script

```bash
./deploy.sh
```

Options:
1. **Local** - Docker Compose (development)
2. **Cloud Run** - Google Cloud (production)
3. **Railway** - Quick deployment
4. **Build only** - Create Docker image
5. **Run tests** - Execute test suite

### Platform-Specific Guides

See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for:
- Google Cloud Run (recommended)
- Railway
- Render
- Heroku
- Self-hosted Docker

---

## 🔧 Configuration

### Backend Modes

```yaml
# config.yaml
Agent:
  backend_mode: plan_only  # Options: plan_only | google | excel
```

- **plan_only** - Returns action plans (default, for Apps Script)
- **google** - Direct execution via gspread (optional)
- **excel** - Windows xlwings support (legacy)

### LLM Configuration

```yaml
# llm_config.yaml
llm:
  primary:
    provider: gemini
    model: gemini-pro
  fallback:
    provider: openai
    model: gpt-4
```

---

## 📱 Apps Script Setup

### 1. Deploy Backend First

Follow deployment guide to get your backend URL.

### 2. Update Configuration

Edit `apps_script/Code.gs`:

```javascript
const CONFIG = {
  BACKEND_URL: 'https://your-api-url.com',  // ⬅️ Update this
  API_KEY: 'your_production_api_key',       // ⬅️ Update this
  TIMEOUT: 30000,
  RETRY_ATTEMPTS: 3
};
```

### 3. Deploy to Google Apps Script

```bash
# Using clasp
npm install -g @google/clasp
clasp login
clasp create --type sheets --title "SheetCopilot"
clasp push
```

Or manually:
1. Go to https://script.google.com
2. Create new project
3. Copy files from `apps_script/`
4. Deploy as Add-on

---

## 📊 Project Structure

```
spilot/
├── agent/                      # Backend core
│   ├── api/                   # FastAPI REST API
│   │   ├── main.py           # App entry point
│   │   ├── routes.py         # Endpoints
│   │   ├── schemas.py        # Pydantic models
│   │   └── middleware.py     # Security, rate limiting
│   ├── backends/              # Backend abstraction
│   │   ├── base_backend.py   # Abstract interface
│   │   ├── plan_only_backend.py  # Plan-only mode
│   │   └── backend_factory.py    # Backend selector
│   ├── llm/                   # LLM integration
│   │   ├── llm_orchestrator.py  # Multi-LLM router
│   │   ├── gemini_client.py     # Gemini API
│   │   └── openai_client.py     # OpenAI fallback
│   └── config/                # Configuration
│       ├── config.yaml        # Backend config
│       └── llm_config.yaml    # LLM config
├── apps_script/               # Google Apps Script
│   ├── Code.gs               # Main entry point
│   ├── ActionExecutor.gs     # Execute actions
│   └── Sidebar.html          # UI
├── tests/                     # Test suite
│   ├── test_api_endpoints.py # API tests (87%)
│   └── test_backends.py      # Backend tests
├── docs/                      # Documentation
│   ├── api_contract.yaml     # API specification
│   └── phase0_*.md           # Architecture docs
├── Dockerfile                 # Docker configuration
├── docker-compose.yml         # Local development
├── deploy.sh                  # Deployment script
├── .env.example              # Environment template
├── DEPLOYMENT_GUIDE.md        # Deployment instructions
└── PHASE2_KICKOFF.md         # Phase 2 plan
```

---

## 📈 Status & Roadmap

### ✅ Phase 1: Foundation (COMPLETE - 82%)
- Backend architecture
- REST API endpoints
- LLM integration
- Apps Script executor
- Docker containerization

### 🚧 Phase 2: Deployment & Production (IN PROGRESS)
- [ ] Backend deployment
- [ ] Apps Script integration
- [ ] End-to-end testing
- [ ] Observability setup

### 📅 Phase 3: Add-on Launch (PLANNED)
- [ ] Google Workspace Marketplace
- [ ] User documentation
- [ ] Support infrastructure

### 🔮 Phase 4: YAML Workflow Engine (FUTURE)
- [ ] Workflow templates
- [ ] Template registry
- [ ] Advanced automation

See [Plan.md](./Plan.md) for detailed roadmap.

---

## 🔐 Security

### Authentication
- API key authentication
- HMAC signature support
- CORS protection

### Best Practices
- Environment variables for secrets
- HTTPS enforced
- Input validation (Pydantic)
- Rate limiting

### Security Checklist
- [ ] Rotate API keys from development
- [ ] Configure production CORS origins
- [ ] Enable error tracking (Sentry)
- [ ] Set up monitoring

See [SECURITY.md](./SECURITY.md) for details.

---

## 📊 Monitoring

### Health Check
```bash
curl https://your-api-url.com/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "llm_primary": true,
    "backend": "plan_only"
  }
}
```

### Metrics to Track
- API response time (p95 < 3s)
- Error rate (< 1%)
- LLM token usage
- Plans per day

---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'xlwings'"
**Solution**: Expected on Linux. ExcelBackend falls back to plan_only mode.

### Issue: "API returns 401 Unauthorized"
**Solution**: Check API_KEY in .env matches Apps Script CONFIG.API_KEY

### Issue: "CORS error in Apps Script"
**Solution**: Set ALLOWED_ORIGINS=https://script.google.com in .env

### Issue: "Gemini API quota exceeded"
**Solution**: Check API usage at https://makersuite.google.com/app/apikey

See full troubleshooting in [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md).

---

## 🤝 Contributing

### Development Setup

```bash
# Clone repo
git clone <your-repo-url>
cd spilot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
.\venv\Scripts\Activate.ps1  # Windows

# Install dependencies
pip install -r agent/api/requirements.txt
pip install -r tests/requirements.txt

# Run tests
pytest tests/ -v

# Start local server
python -m uvicorn agent.api.main:app --reload
```

### Code Standards
- PEP 8 compliance
- Type hints required
- Docstrings (Google style)
- Test coverage >80%
- Max 200-300 LOC per file

---

## 📄 License

[LICENSE](./LICENSE)

---

## 📞 Support

### Documentation
- [Deployment Guide](./DEPLOYMENT_GUIDE.md)
- [Phase 2 Kickoff](./PHASE2_KICKOFF.md)
- [Execution Status](./EXECUTION_STATUS.md)
- [API Contract](./docs/api_contract.yaml)

### Resources
- [Google Gemini API](https://makersuite.google.com)
- [Google Apps Script](https://script.google.com)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

### Contact
- GitHub Issues: [your-repo-url/issues]
- Email: [your-email]

---

## 🎉 Quick Start Example

```bash
# 1. Clone & configure
git clone <repo> && cd spilot
cp .env.example .env
# Edit .env with your GEMINI_API_KEY

# 2. Test locally
docker-compose up

# 3. Deploy to production
./deploy.sh  # Choose Cloud Run

# 4. Update Apps Script
# Edit apps_script/Code.gs with your deployed URL

# 5. Test in Google Sheets
# Install add-on, type: "Buat chart dari A1:C10"

# 🚀 You're live!
```

---

**Ready to deploy?** See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for next steps.

**Questions?** Check [EXECUTION_STATUS.md](./EXECUTION_STATUS.md) for current progress.

**Need help?** See [TROUBLESHOOTING.md](./DEPLOYMENT_GUIDE.md#-troubleshooting) section.

---

*Built with ❤️ using FastAPI, Google Gemini, and Google Apps Script*