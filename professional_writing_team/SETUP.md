# Setup Guide

## Quick Start

### 1. Create Virtual Environment

```bash
# Navigate to project directory
cd professional_writing_team

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy environment template
copy .env.template .env  # Windows
# or
cp .env.template .env    # Linux/Mac

# Edit .env file and add your 4 Gemini API keys
```

Example `.env` configuration:
```env
GEMINI_API_KEY_ASSISTANT=AIzaSy...your_key_1
GEMINI_API_KEY_WRITER=AIzaSy...your_key_2
GEMINI_API_KEY_CRITIC=AIzaSy...your_key_3
GEMINI_API_KEY_QA=AIzaSy...your_key_4
```

### 4. Verify Setup

```bash
python setup_verify.py
```

This will check:
- ✓ Project directory structure
- ✓ Configuration files validity
- ✓ Environment variables and API keys

## Configuration Files

### config.py
Main configuration loader that reads environment variables and provides LLM configs for each agent.

### config/agent_config.json
Defines agent parameters:
- System message templates
- Max consecutive auto-replies
- Human input modes

### config/workflow_config.json
Defines workflow parameters:
- Handoff conditions
- Context variable schema
- RAG settings
- Timeout and iteration limits

## Project Structure

```
professional_writing_team/
├── agents/              # Agent implementations (Task 5)
├── config/              # Configuration files ✓
│   ├── __init__.py
│   ├── agent_config.json
│   └── workflow_config.json
├── core/                # Core functionality (Task 2, 7)
├── examples/            # Example briefs (Task 9)
├── knowledge_base/      # RAG documents (Task 4)
├── models/              # Data models (Task 2)
├── orchestration/       # Workflow orchestration (Task 6)
├── output/              # Results output (Task 9)
├── rag/                 # RAG engine (Task 4)
├── tools/               # Agent tools (Task 3)
├── ui/                  # Progress display (Task 8)
├── __init__.py          ✓
├── config.py            ✓
├── requirements.txt     ✓
├── .env.template        ✓
├── .gitignore           ✓
├── README.md            ✓
└── setup_verify.py      ✓
```

## Troubleshooting

### Missing API Keys
If you see "Missing required API keys" error:
1. Ensure `.env` file exists (copy from `.env.template`)
2. Add all 4 Gemini API keys
3. Run `python setup_verify.py` to verify

### Import Errors
If you see import errors:
1. Ensure virtual environment is activated
2. Install dependencies: `pip install -r requirements.txt`
3. Verify Python version is 3.10+

### Configuration Validation Errors
If configuration validation fails:
1. Check JSON syntax in `config/*.json` files
2. Ensure all required fields are present
3. Run validation: `python -c "from config import validate_config; validate_config()"`

## Next Steps

After completing setup:
1. ✓ Task 1.1: Project structure created
2. ✓ Task 1.2: Environment configuration ready
3. ✓ Task 1.3: Configuration files created
4. → Task 2: Implement core data models
5. → Task 3: Implement agent tools
6. → Continue with remaining tasks...

## Getting Help

- Review `README.md` for project overview
- Check `.kiro/specs/professional-writing-team/` for detailed requirements and design
- Run `python setup_verify.py` to diagnose setup issues
