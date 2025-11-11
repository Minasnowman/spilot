#!/usr/bin/env python3
"""
Direct workflow test - bypasses main.py to test orchestration directly.
"""

import os
import sys
from pathlib import Path

os.chdir('/workspaces/spilot')

sys.path.insert(0, '/workspaces/spilot/professional_writing_team')
sys.path.insert(0, '/workspaces/spilot')

from dotenv import load_dotenv
load_dotenv('/workspaces/spilot/professional_writing_team/.env')

print("=" * 70)
print("WORKFLOW TEST - LOADING COMPONENTS")
print("=" * 70)

import importlib.util

spec = importlib.util.spec_from_file_location(
    'config_module',
    '/workspaces/spilot/professional_writing_team/config.py'
)
config_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(config_module)

Config = config_module.Config
config = Config()

print("\n✓ Configuration loaded")
print(f"  Models: {config.GEMINI_MODEL_ASSISTANT}, {config.GEMINI_MODEL_WRITER}")

from professional_writing_team.models.brief import WritingBrief

brief = WritingBrief(
    topic="The Future of AI in Healthcare",
    target_audience="Healthcare professionals and technology enthusiasts",
    tone="professional yet accessible",
    length=800,
    requirements=[
        "Discuss current AI applications in healthcare",
        "Highlight potential future developments",
        "Address ethical considerations",
        "Include real-world examples",
        "Conclude with actionable insights"
    ]
)

print("\n✓ Brief created:")
print(f"  Topic: {brief.topic}")
print(f"  Target length: {brief.length} words")
print(f"  Requirements: {len(brief.requirements)} items")

llm_configs = {}
for agent_name in ["assistant", "writer", "critic", "qa"]:
    llm_configs[agent_name] = config.get_llm_config(agent_name)

print("\n✓ LLM configs created for all 4 agents")

print("\n" + "=" * 70)
print("STARTING WORKFLOW")
print("=" * 70)
print("\nThis will take 3-5 minutes as agents collaborate...")
print("You'll see agent messages as they work.\n")

try:
    from professional_writing_team.orchestration import initiate_writing_workflow
    
    result = initiate_writing_workflow(
        brief=brief,
        llm_configs=llm_configs,
        max_rounds=50,
        show_progress=True
    )
    
    print("\n" + "=" * 70)
    print("WORKFLOW COMPLETE!")
    print("=" * 70)
    print(f"\nStatus: {result['status']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Feedback rounds: {len(result['feedback_history'])}")
    print(f"QA checks: {len(result['qa_reports'])}")
    print(f"Final content length: {len(result['final_content'].split())} words")
    
    print("\n--- CONTENT PREVIEW (first 500 chars) ---")
    print(result['final_content'][:500])
    if len(result['final_content']) > 500:
        print("...\n")
    
    output_dir = Path('/workspaces/spilot/professional_writing_team/output')
    output_dir.mkdir(exist_ok=True)
    
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    content_file = output_dir / f"test_content_{timestamp}.md"
    with open(content_file, 'w') as f:
        f.write(result['final_content'])
    
    print(f"✓ Content saved to: {content_file}")
    print("\n" + "=" * 70)
    
except Exception as e:
    print(f"\n✗ Workflow failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
