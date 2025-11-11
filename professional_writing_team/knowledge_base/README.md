# Knowledge Base

This directory contains the knowledge base documents that agents can query using RAG (Retrieval-Augmented Generation) capabilities.

## Structure

```
knowledge_base/
├── style_guide/           # Style and tone guidelines
│   ├── tone_guidelines.md
│   ├── formatting_standards.md
│   └── brand_voice.md
├── writing_guidelines/    # Writing best practices
│   ├── content_structure.md
│   └── best_practices.md
└── previous_writings/     # Example articles
    ├── sample_blog_post.md
    └── sample_technical_article.md
```

## Categories

### style_guide
Contains guidelines for maintaining consistent style, tone, and formatting across all content.

**Documents:**
- `tone_guidelines.md`: Guidelines for professional, casual, and technical tones
- `formatting_standards.md`: Document structure, typography, and formatting rules
- `brand_voice.md`: Brand personality and voice characteristics

### writing_guidelines
Contains best practices for content creation and writing techniques.

**Documents:**
- `content_structure.md`: How to structure different types of content
- `best_practices.md`: Writing tips, grammar rules, and editing guidelines

### previous_writings
Contains examples of previously written content that can serve as references.

**Documents:**
- `sample_blog_post.md`: Example blog post about remote work
- `sample_technical_article.md`: Example technical article about API rate limiting

## Usage

Agents can query the knowledge base using the `query_knowledge_base` tool:

```python
# Query specific category
result = query_knowledge_base(
    query="What tone should I use for technical content?",
    category="style_guide"
)

# Query all categories
result = query_knowledge_base(
    query="How should I structure a how-to article?"
)
```

## Adding New Documents

To add new documents to the knowledge base:

1. Create a markdown file in the appropriate category folder
2. Use clear headings and structure
3. Include practical examples
4. Keep content focused and actionable
5. Re-ingest the category using `ingest_knowledge_base(category="category_name")`

## Supported Formats

The DocAgent RAG system supports:
- Markdown (.md)
- PDF (.pdf)
- Word documents (.docx)
- Text files (.txt)
- And many more formats

For this MVP, we're using Markdown for simplicity and readability.

## Tips for Effective Queries

1. **Be specific**: "What are the tone guidelines for technical writing?" is better than "Tell me about tone"
2. **Use keywords**: Include relevant terms from the documents
3. **Specify category**: If you know which category contains the info, specify it for faster results
4. **Ask follow-up questions**: The RAG system maintains context within a session

## Maintenance

- Review and update documents regularly
- Remove outdated information
- Add new examples and guidelines as they're developed
- Ensure consistency across documents
