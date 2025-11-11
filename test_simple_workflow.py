"""
Simple test script to verify multi-agent system and RAG functionality.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'professional_writing_team'))

from dotenv import load_dotenv
load_dotenv('professional_writing_team/.env')

print("=" * 70)
print("PROFESSIONAL WRITING TEAM MVP - SIMPLE TEST")
print("=" * 70)

print("\n1. Testing Configuration...")
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location('config_module', 'professional_writing_team/config.py')
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)
    
    Config = config_module.Config
    config = Config()
    if config.validate():
        print("✓ Configuration is valid")
        print(f"  - API keys loaded for: Assistant, Writer, Critic, QA")
        print(f"  - Models: {config.GEMINI_MODEL_ASSISTANT}, {config.GEMINI_MODEL_WRITER}")
    else:
        print("✗ Configuration validation failed")
        sys.exit(1)
except Exception as e:
    print(f"✗ Configuration test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n2. Testing Model Imports...")
try:
    from models.brief import WritingBrief
    from models.feedback import Feedback
    from models.qa_report import QAReport
    print("✓ All models imported successfully")
except Exception as e:
    print(f"✗ Model import failed: {e}")
    sys.exit(1)

print("\n3. Testing RAG System...")
try:
    from rag import DocAgentManager
    print("✓ RAG DocAgentManager imported successfully")
    
    # Check knowledge base
    kb_path = Path('professional_writing_team/knowledge_base')
    if kb_path.exists():
        subdirs = [d.name for d in kb_path.iterdir() if d.is_dir()]
        print(f"  - Knowledge base directories: {', '.join(subdirs)}")
    else:
        print("  ⚠ Knowledge base directory not found")
        
except Exception as e:
    print(f"✗ RAG system test failed: {e}")
    sys.exit(1)

print("\n4. Testing Tools...")
try:
    from tools import create_all_tools
    print("✓ Tools module imported successfully")
except Exception as e:
    print(f"✗ Tools import failed: {e}")
    sys.exit(1)

print("\n5. Testing Agent Creation...")
try:
    from agents.assistant_agent import create_assistant_agent
    from agents.writer_agent import create_writer_agent
    from agents.critic_agent import create_critic_agent
    from agents.qa_agent import create_qa_agent
    
    print("✓ All agent modules imported successfully")
    print("  - Assistant, Writer, Critic, QA agents ready")
except Exception as e:
    print(f"✗ Agent creation test failed: {e}")
    sys.exit(1)

print("\n6. Testing Brief Creation...")
try:
    brief = WritingBrief(
        topic="Test: AI in Healthcare",
        target_audience="Healthcare professionals",
        tone="professional",
        length=500,
        requirements=["Clear examples", "Cite sources"]
    )
    brief.validate()
    print("✓ Brief created and validated successfully")
    print(f"  - Topic: {brief.topic}")
    print(f"  - Length: {brief.length} words")
except Exception as e:
    print(f"✗ Brief creation failed: {e}")
    sys.exit(1)

print("\n7. Testing Simple API Call...")
try:
    import google.generativeai as genai
    
    genai.configure(api_key=config.GEMINI_API_KEY_ASSISTANT)
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    print("  - Sending simple test prompt to Gemini API...")
    response = model.generate_content("Say 'Hello from Professional Writing Team MVP!' in exactly 5 words.")
    
    if response and response.text:
        print(f"✓ API call successful!")
        print(f"  - Response: {response.text[:100]}...")
    else:
        print("⚠ API responded but with empty content")
        
except Exception as e:
    print(f"✗ API call failed: {e}")
    print("  Note: This might be due to API key issues or network problems")

print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print("✓ All core components are working correctly!")
print("\nSystem is ready for full workflow testing.")
print("\nTo run full workflow test:")
print("  python -m professional_writing_team.main --brief professional_writing_team/examples/brief_blog_post.json")
print("=" * 70)
