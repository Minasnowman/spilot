# RAG Knowledge Base Usage Guide

## Overview

The Professional Writing Team MVP uses AG2's built-in DocAgent for RAG (Retrieval-Augmented Generation) capabilities. This allows agents to query a knowledge base of writing guidelines, style guides, and previous examples.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This includes `ag2[rag]` which provides DocAgent functionality.

### 2. Initialize DocAgent Manager

```python
from professional_writing_team.tools.rag_tools import initialize_doc_agent_manager
from professional_writing_team.config import config

# Initialize with your LLM config
llm_config = config.get_llm_config("writer")  # or any agent type
initialize_doc_agent_manager(
    llm_config=llm_config,
    knowledge_base_path="professional_writing_team/knowledge_base"
)
```

### 3. Ingest Documents (First Time Only)

```python
from professional_writing_team.tools.rag_tools import ingest_knowledge_base

# Ingest all categories
result = ingest_knowledge_base(context_variables={})
print(result.values)  # SwarmResult: access result via .values
print(result.context_variables)  # Access updated context

# Or ingest specific category
result = ingest_knowledge_base(category="style_guide", context_variables={})
print(result.values)
```

### 4. Query Knowledge Base

```python
from professional_writing_team.tools.rag_tools import query_knowledge_base

# Query specific category
context = {}
result = query_knowledge_base(
    query="What tone should I use for technical content?",
    category="style_guide",
    context_variables=context
)
print(result.values)  # The actual answer
print(result.context_variables["last_rag_result"])  # Stored in context

# Query all categories
result = query_knowledge_base(
    query="How should I structure a how-to article?",
    context_variables=context
)
print(result.values)
context = result.context_variables  # carry context forward
```

## Knowledge Base Structure

```
knowledge_base/
├── style_guide/              # Style and tone guidelines
│   ├── tone_guidelines.md
│   ├── formatting_standards.md
│   └── brand_voice.md
├── writing_guidelines/       # Writing best practices
│   ├── content_structure.md
│   └── best_practices.md
└── previous_writings/        # Example articles
    ├── sample_blog_post.md
    └── sample_technical_article.md
```

## Available Tools

All RAG tools follow the AG2 Swarm pattern and return `SwarmResult` objects containing:
- `values`: The actual result string (answer, status message, etc.)
- `context_variables`: Updated context with metadata about the operation

### query_knowledge_base

Query the knowledge base for information.

**Parameters:**
- `query` (str): The question or search query
- `category` (Optional[str]): Category to search in, or None for all
- `context_variables` (Dict): Context variables from swarm orchestration

**Returns:** `SwarmResult` with answer in `.values` and metadata in `.context_variables`

**Context Variables Updated:**
- `last_rag_query`: The query that was executed
- `last_rag_result`: The result string
- `last_rag_category`: The category queried (if specified)

**Example:**
```python
context = {}
result = query_knowledge_base(
    query="What are best practices for writing conclusions?",
    category="writing_guidelines",
    context_variables=context
)
print(result.values)  # The answer
print(result.context_variables["last_rag_query"])  # Metadata
context = result.context_variables
```

### ingest_knowledge_base

Ingest documents into the knowledge base.

**Parameters:**
- `category` (Optional[str]): Category to ingest, or None for all
- `context_variables` (Dict): Context variables from swarm orchestration

**Returns:** `SwarmResult` with ingestion status in `.values`

**Context Variables Updated:**
- `last_ingestion_status`: The ingestion result message

**Example:**
```python
result = ingest_knowledge_base(category="style_guide", context_variables={})
print(result.values)  # Ingestion status
```

### list_knowledge_base_categories

List available categories and their ingestion status.

**Parameters:**
- `context_variables` (Dict): Context variables from swarm orchestration

**Returns:** `SwarmResult` with category listing in `.values`

**Context Variables Updated:**
- `kb_available_categories`: List of all available categories
- `kb_ingested_categories`: List of ingested categories

**Example:**
```python
result = list_knowledge_base_categories(context_variables={})
print(result.values)  # Formatted category list
print(result.context_variables["kb_ingested_categories"])  # Programmatic access
```

## Integration with Agents

Agents can use the `query_knowledge_base` tool to access the knowledge base. The tool follows the Swarm pattern and returns `SwarmResult`, which is automatically handled by the swarm orchestration:

```python
from autogen import ConversableAgent
from professional_writing_team.tools.rag_tools import query_knowledge_base

writer_agent = ConversableAgent(
    name="writer",
    system_message="You are a writer. Use query_knowledge_base tool to access style guides.",
    llm_config=llm_config,
    functions=[query_knowledge_base]  # Register the tool
)

# When the agent calls query_knowledge_base, it receives SwarmResult
# The swarm orchestrator automatically:
# 1. Extracts the result from .values
# 2. Updates context_variables for subsequent agents
# 3. Passes updated context to next agent via handoff
```

## DocAgent Collections

Each category uses a separate Chroma collection:
- `writing_team_style_guide`
- `writing_team_writing_guidelines`
- `writing_team_previous_writings`

This ensures queries are isolated and efficient.

## Adding New Documents

1. Create a markdown file in the appropriate category folder
2. Use clear structure with headings
3. Include practical examples
4. Re-ingest the category:

```python
from professional_writing_team.tools.rag_tools import get_doc_agent_manager

manager = get_doc_agent_manager()
manager.clear_category("style_guide")  # Clear old ingestion
manager.ingest_category("style_guide")  # Re-ingest
```

## Tips for Effective Queries

1. **Be Specific**: "What are the tone guidelines for technical writing?" > "Tell me about tone"
2. **Use Keywords**: Include relevant terms from the documents
3. **Specify Category**: Faster results when you know which category
4. **Natural Language**: DocAgent understands natural questions

## Troubleshooting

### DocAgent Not Initialized

```
Error: DocAgent manager not initialized
```

**Solution:** Call `initialize_doc_agent_manager()` before using RAG tools.

### No Results Found

```
No relevant information found in knowledge base
```

**Solutions:**
- Ensure documents are ingested: `ingest_knowledge_base()`
- Try different query phrasing
- Check if documents exist in knowledge_base folder

### Ingestion Errors

```
Failed to ingest document.md: [error]
```

**Solutions:**
- Verify file exists and is readable
- Check file format (Markdown recommended)
- Ensure LLM config is correct

## Performance Considerations

- **First Query**: Slower due to document ingestion
- **Subsequent Queries**: Fast (uses cached embeddings)
- **Collection Reuse**: Collections persist between runs
- **Memory**: Each collection uses ~50-100MB depending on document size

## Advanced Usage

### Custom Query Engine

```python
from autogen.agents.experimental.document_agent.chroma_query_engine import VectorChromaCitationQueryEngine

# Create query engine with citations
query_engine = VectorChromaCitationQueryEngine(
    collection_name="writing_team_style_guide",
    enable_query_citations=True
)

# Use with DocAgent
doc_agent = DocAgent(
    llm_config=llm_config,
    collection_name="writing_team_style_guide",
    query_engine=query_engine
)
```

### Multiple Queries

```python
queries = [
    "What tone should I use?",
    "How do I structure content?",
    "What are formatting standards?"
]

# Pass context between queries for context tracking
context = {}
for query in queries:
    result = query_knowledge_base(query, category="style_guide", context_variables=context)
    print(f"Q: {query}\nA: {result.values}\n")
    context = result.context_variables  # Carry context forward
```

## References

- [AG2 DocAgent Documentation](https://ag2.ai/docs/reference-agents/docagent)
- [Chroma DB Documentation](https://docs.trychroma.com/)
- Knowledge Base: `professional_writing_team/knowledge_base/README.md`
