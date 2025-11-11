# Quick Start Guide

Get up and running with Professional Writing Team MVP in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- 4 Google Gemini API keys ([Get them here](https://makersuite.google.com/app/apikey))

## Installation

### 1. Clone or Download

```bash
cd professional_writing_team
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API keys
# Use any text editor:
notepad .env  # Windows
nano .env     # Linux/Mac
```

Add your 4 Gemini API keys:
```
GEMINI_API_KEY_1=your_first_key_here
GEMINI_API_KEY_2=your_second_key_here
GEMINI_API_KEY_3=your_third_key_here
GEMINI_API_KEY_4=your_fourth_key_here
```

**Note:** You can use the same API key 4 times if you only have one, but using different keys provides better load distribution.

## First Run

### Option 1: Use Example Brief (Recommended)

```bash
python -m professional_writing_team.main --brief examples/brief_blog_post.json
```

This will:
1. Load the example brief about "The Future of AI in Healthcare"
2. Start the workflow with all 4 agents
3. Create content through multiple iterations
4. Save results to `output/` directory

### Option 2: Interactive Mode

```bash
python -m professional_writing_team.main --interactive
```

You'll be prompted to enter:
- Topic
- Target audience
- Tone
- Target length (words)
- Requirements (one per line)

## Understanding the Output

After the workflow completes, check the `output/` directory:

```
output/
├── content_20241109_143022.md      # Final content
├── metadata_20241109_143022.json   # Workflow stats
└── history_20241109_143022.json    # Complete history
```

### Content File
The final polished content ready for use.

### Metadata File
```json
{
  "status": "completed",
  "iterations": 3,
  "feedback_count": 2,
  "qa_checks": 1
}
```

### History File
Complete feedback and QA reports from all iterations.

## Example Workflows

### Marketing Copy (500 words)
```bash
python -m professional_writing_team.main --brief examples/brief_marketing_copy.json
```

### Technical Article (1200 words)
```bash
python -m professional_writing_team.main --brief examples/brief_technical_article.json --max-rounds 50
```

### Custom Output Directory
```bash
python -m professional_writing_team.main --brief my_brief.json --output my_results/
```

## Creating Your Own Brief

Create a JSON file (e.g., `my_brief.json`):

```json
{
  "topic": "10 Tips for Remote Work Productivity",
  "target_audience": "Remote workers and digital nomads",
  "tone": "friendly and practical",
  "length": 600,
  "requirements": [
    "Include actionable tips",
    "Add real-world examples",
    "Keep it concise and scannable",
    "End with a motivational conclusion"
  ]
}
```

Then run:
```bash
python -m professional_writing_team.main --brief my_brief.json
```

## Workflow Overview

The system follows this process:

```
1. Assistant analyzes brief
   ↓
2. Writer creates draft
   ↓
3. Critic reviews and provides feedback
   ↓
4. Assistant evaluates feedback
   ├─ Major issues? → Back to Writer (step 2)
   └─ Minor/OK? → Continue
   ↓
5. QA performs final check
   ├─ Issues found? → Back to Writer (step 2)
   └─ Approved? → Done! ✓
```

Maximum 5 iterations to prevent infinite loops.

## Customization

### Change Models

Edit `.env`:
```
GEMINI_MODEL_ASSISTANT=gemini-1.5-pro
GEMINI_MODEL_WRITER=gemini-2.0-flash-lite
GEMINI_MODEL_CRITIC=gemini-1.5-pro
GEMINI_MODEL_QA=gemini-2.0-flash-lite
```

### Add Knowledge Base Content

Add your own documents to:
- `knowledge_base/style_guide/` - Brand and style guidelines
- `knowledge_base/writing_guidelines/` - Writing best practices
- `knowledge_base/previous_writings/` - Example content

Agents will automatically query these during the workflow.

### Adjust Workflow Settings

Edit `config/workflow_config.json` to customize:
- Maximum iterations
- Timeout settings
- Handoff conditions

## Troubleshooting

### "Missing API keys" Error
Make sure all 4 API keys are set in `.env` file.

### "Module not found" Error
Make sure you activated the virtual environment and installed dependencies:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Workflow Takes Too Long
Try:
- Reduce target word count
- Use lighter models (gemini-2.0-flash-lite)
- Reduce max-rounds: `--max-rounds 20`

### Content Quality Issues
- Add more specific requirements in the brief
- Add relevant documents to knowledge_base/
- Adjust agent system messages in `agents/` files

## Next Steps

1. **Experiment with different briefs** - Try various topics, tones, and lengths
2. **Add your own knowledge base** - Populate with your style guides and examples
3. **Customize agents** - Modify system messages in `agents/` directory
4. **Adjust handoffs** - Fine-tune workflow in `orchestration/handoffs.py`

## Getting Help

- Check `README.md` for detailed documentation
- Review `design.md` for architecture details
- See `REFACTORING_SUMMARY.md` for implementation notes

## What's Next?

The system is ready for:
- Error handling improvements (Task 7)
- Progress tracking UI (Task 8)
- Comprehensive testing (Task 10)
- Additional documentation (Task 11)

Happy writing! 🚀
