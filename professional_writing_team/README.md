# Professional Writing Team MVP

An AI-powered multi-agent system for collaborative content creation using **AG2 (AutoGen) Swarm Orchestration** and Google Gemini.

## Overview

This system simulates a professional writing team with four specialized AI agents working together through **AG2 Swarm Orchestration**:

- **Assistant**: Workflow coordinator that manages the entire process
- **Writer**: Content creator that drafts and revises content
- **Critic**: Content reviewer that provides structured feedback
- **QA**: Quality assurance specialist that performs final checks

The agents collaborate through **AG2 Swarm Orchestration** using conditional handoffs (`OnCondition`, `OnContextCondition`) and shared context variables to produce high-quality content iteratively.

**Important Note**: Sistem ini menggunakan **Swarm Orchestration, BUKAN Group Chat. Semua tools mengembalikan `SwarmResult` sesuai pattern AG2. Dokumentasi terkait Group Chat hanya untuk referensi, bukan implementasi yang dipakai di sistem ini.

### Key Features

- **Swarm Orchestration**: Flexible workflow control with conditional handoffs
- **Context-Aware Agents**: Dynamic system message injection with current workflow state
- **RAG Integration**: Agents can query knowledge base for style guides and best practices
- **Multiple API Keys**: Load distribution across 4 Gemini API keys
- **Iterative Refinement**: Automatic revision cycles based on feedback
- **Quality Assurance**: Final QA check before content approval

## Project Structure

```
professional_writing_team/
├── agents/              # Agent implementations (Assistant, Writer, Critic, QA)
├── config/              # Configuration files
├── core/                # Core functionality (context, hooks)
├── examples/            # Example briefs
├── knowledge_base/      # RAG knowledge base documents
├── models/              # Data models (Brief, Feedback, QA Report)
├── orchestration/       # Workflow orchestration and handoffs
├── output/              # Workflow results and outputs
├── rag/                 # RAG engine implementation
├── tools/               # Agent tools (save_draft, provide_feedback, etc.)
├── main.py              # Main entry point
├── requirements.txt     # Python dependencies
└── .env.example         # Environment variables template
```

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment (Python 3.10+)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
# Copy the template
cp .env.example .env

# Edit .env and add your 4 Gemini API keys:
# GEMINI_API_KEY_1=your_key_for_assistant
# GEMINI_API_KEY_2=your_key_for_writer
# GEMINI_API_KEY_3=your_key_for_critic
# GEMINI_API_KEY_4=your_key_for_qa
```

### 3. Run with Example Brief

```bash
python -m professional_writing_team.main --brief examples/brief_blog_post.json
```

### 4. Or Run Interactively

```bash
python -m professional_writing_team.main --interactive
```

## Usage Examples

### Using a Brief File

```bash
# Marketing copy (500 words)
python -m professional_writing_team.main --brief examples/brief_marketing_copy.json

# Technical article (1200 words)
python -m professional_writing_team.main --brief examples/brief_technical_article.json --max-rounds 50

# Custom output directory
python -m professional_writing_team.main --brief my_brief.json --output my_output/
```

### Interactive Mode

```bash
python -m professional_writing_team.main --interactive
```

The system will prompt you for:
- Topic
- Target audience
- Tone (e.g., professional, casual, technical)
- Target length (words)
- Requirements (one per line, empty line to finish)

### Brief File Format

Create a JSON file with your writing requirements:

```json
{
  "topic": "Your Topic Here",
  "target_audience": "Your target audience",
  "tone": "professional",
  "length": 800,
  "requirements": [
    "Requirement 1",
    "Requirement 2",
    "Requirement 3"
  ]
}
```

## Workflow

The system follows this workflow:

1. **Assistant** analyzes the brief and coordinates workflow
2. **Writer** creates initial draft based on brief
3. **Assistant** receives draft and sends to Critic
4. **Critic** reviews draft and provides structured feedback
5. **Assistant** evaluates feedback:
   - Major issues → Send back to Writer for revision (repeat from step 2)
   - Minor/Approved → Send to QA
6. **QA** performs final quality check:
   - Approved → Workflow complete ✓
   - Issues found → Send back to Writer for fixes (repeat from step 2)

Maximum 5 iterations to prevent infinite loops.

## Output

After workflow completion, the system saves:

- `content_TIMESTAMP.md` - Final content
- `metadata_TIMESTAMP.json` - Workflow metadata (status, iterations, etc.)
- `history_TIMESTAMP.json` - Complete feedback and QA history

## Configuration

### Agent Configuration

Edit `config/agent_config.json` to customize agent behaviors.

### Workflow Configuration

Edit `config/workflow_config.json` to customize workflow settings.

### Knowledge Base

Add your own documents to `knowledge_base/`:
- `style_guide/` - Style and brand guidelines
- `writing_guidelines/` - Writing best practices
- `previous_writings/` - Example content for reference

Agents can query these documents using the `query_knowledge_base` tool.

## Requirements

- Python 3.10+
- 4 Gemini API keys (for load distribution)
- AG2 (AutoGen) framework
- Google Generative AI SDK

## Development Status

### Core Implementation - ✅ Complete
- [x] Task 1: Project setup and configuration
- [x] Task 2: Core data models and context management
- [x] Task 3: Tools implementation (all return SwarmResult)
- [x] Task 4: RAG knowledge base setup (DocAgent integration)
- [x] Task 5: Agent implementation (AG2 Swarm pattern)
- [x] Task 6: Workflow orchestration (Swarm handoffs)
- [x] Task 7: Error handling and logging
- [x] Task 8: Progress tracking and monitoring
- [x] Task 9: Main application and CLI
- [x] Task 10: Testing framework (125+ tests, >80% coverage)

### Documentation & Validation - ⚠️ In Progress
- [x] Task 11: Core documentation (README, QUICKSTART, RAG_USAGE)
- [ ] Task 12: End-to-end testing with real API calls
- [ ] Task 13: Performance benchmarking
- [ ] Task 14: Comprehensive user guide

## Architecture

This system uses **AG2 Swarm Orchestration** with:

- **Conditional Handoffs**: `OnCondition` for LLM-based decisions
- **Auto Handoffs**: `OnContextCondition` for automatic transitions
- **Context Variables**: Shared state across all agents
- **UpdateSystemMessage**: Dynamic context injection into agent prompts
- **SwarmResult**: Consistent tool return type for context updates

See `design.md` for detailed architecture documentation.

## License

MIT
