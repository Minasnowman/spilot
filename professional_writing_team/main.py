"""
Main entry point for Professional Writing Team MVP.
"""

import os
import json
import argparse
from pathlib import Path
from dotenv import load_dotenv

from .models.brief import WritingBrief
from .orchestration import initiate_writing_workflow
from .core.logger import setup_logger, get_logger
from .core.errors import WorkflowError, ValidationError, ConfigurationError


def load_gemini_configs() -> dict:
    """
    Load Gemini API configurations for each agent.
    
    Returns:
        Dict with LLM configs for each agent
    """
    load_dotenv()
    
    # Get API keys from environment
    api_keys = {
        "assistant": os.getenv("GEMINI_API_KEY_1"),
        "writer": os.getenv("GEMINI_API_KEY_2"),
        "critic": os.getenv("GEMINI_API_KEY_3"),
        "qa": os.getenv("GEMINI_API_KEY_4"),
    }
    
    # Validate API keys
    missing_keys = [name for name, key in api_keys.items() if not key]
    if missing_keys:
        raise ValueError(f"Missing API keys for: {', '.join(missing_keys)}")
    
    # Create LLM configs
    llm_configs = {}
    for agent_name, api_key in api_keys.items():
        llm_configs[agent_name] = {
            "config_list": [
                {
                    "model": "gemini-1.5-pro",  # Can be customized per agent
                    "api_key": api_key,
                    "api_type": "google",
                }
            ],
            "cache_seed": 42,
            "temperature": 0.7,
            "timeout": 120,
        }
    
    return llm_configs


def load_brief_from_file(filepath: str) -> WritingBrief:
    """
    Load writing brief from JSON file.
    
    Args:
        filepath: Path to brief JSON file
        
    Returns:
        WritingBrief object
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        brief_data = json.load(f)
    
    return WritingBrief(
        topic=brief_data["topic"],
        target_audience=brief_data["target_audience"],
        tone=brief_data["tone"],
        length=brief_data["length"],
        requirements=brief_data.get("requirements", [])
    )


def load_brief_interactive() -> WritingBrief:
    """
    Load writing brief interactively from user input.
    
    Returns:
        WritingBrief object
    """
    print("\n=== Create Writing Brief ===\n")
    
    topic = input("Topic: ").strip()
    target_audience = input("Target Audience: ").strip()
    tone = input("Tone (e.g., professional, casual, technical): ").strip()
    length = int(input("Target Length (words): ").strip())
    
    print("\nRequirements (enter one per line, empty line to finish):")
    requirements = []
    while True:
        req = input(f"  {len(requirements) + 1}. ").strip()
        if not req:
            break
        requirements.append(req)
    
    return WritingBrief(
        topic=topic,
        target_audience=target_audience,
        tone=tone,
        length=length,
        requirements=requirements
    )


def save_result(result: dict, output_dir: str = "output"):
    """
    Save workflow result to files.
    
    Args:
        result: Workflow result dictionary
        output_dir: Output directory path
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = __import__('datetime').datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save final content
    content_file = output_path / f"content_{timestamp}.md"
    with open(content_file, 'w', encoding='utf-8') as f:
        f.write(result["final_content"])
    
    # Save metadata
    metadata = {
        "status": result["status"],
        "iterations": result["iterations"],
        "feedback_count": len(result["feedback_history"]),
        "qa_checks": len(result["qa_reports"]),
    }
    metadata_file = output_path / f"metadata_{timestamp}.json"
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    
    # Save full history
    history_file = output_path / f"history_{timestamp}.json"
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump({
            "feedback_history": result["feedback_history"],
            "qa_reports": result["qa_reports"],
        }, f, indent=2)
    
    print(f"\n✓ Results saved to {output_dir}/")
    print(f"  - Content: {content_file.name}")
    print(f"  - Metadata: {metadata_file.name}")
    print(f"  - History: {history_file.name}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Professional Writing Team MVP - AI-powered content creation"
    )
    parser.add_argument(
        "--brief",
        type=str,
        help="Path to brief JSON file"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Create brief interactively"
    )
    parser.add_argument(
        "--max-rounds",
        type=int,
        default=40,
        help="Maximum conversation rounds (default: 40)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="Output directory (default: output)"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO)"
    )
    parser.add_argument(
        "--log-dir",
        type=str,
        default="logs",
        help="Log directory (default: logs)"
    )
    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable progress display (default: show progress)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logger(
        log_dir=args.log_dir,
        log_level=args.log_level
    )
    logger.info("Professional Writing Team MVP started")
    
    try:
        # Load brief
        if args.brief:
            logger.info(f"Loading brief from {args.brief}")
            print(f"Loading brief from {args.brief}...")
            brief = load_brief_from_file(args.brief)
        elif args.interactive:
            logger.info("Starting interactive brief creation")
            brief = load_brief_interactive()
        else:
            print("Error: Please provide --brief or --interactive")
            parser.print_help()
            return
        
        # Validate brief
        try:
            brief.validate()
            logger.info("Brief validated successfully")
        except ValueError as e:
            logger.error(f"Brief validation failed: {e}")
            print(f"Error: Invalid brief - {e}")
            return
        
        # Display brief
        print("\n=== Writing Brief ===")
        print(f"Topic: {brief.topic}")
        print(f"Audience: {brief.target_audience}")
        print(f"Tone: {brief.tone}")
        print(f"Length: {brief.length} words")
        print(f"Requirements: {len(brief.requirements)}")
        print()
        
        # Load LLM configs
        try:
            logger.info("Loading Gemini API configurations")
            print("Loading Gemini API configurations...")
            llm_configs = load_gemini_configs()
            logger.info("✓ API configurations loaded")
            print("✓ API configurations loaded")
        except ValueError as e:
            logger.error(f"Failed to load API configurations: {e}")
            print(f"Error: {e}")
            return
        
        # Initiate workflow
        print("\n=== Starting Workflow ===\n")
        logger.info("Initiating workflow")
        
        try:
            result = initiate_writing_workflow(
                brief=brief,
                llm_configs=llm_configs,
                max_rounds=args.max_rounds,
                show_progress=not args.no_progress
            )
            
            # Display summary
            print("\n=== Workflow Complete ===")
            print(f"Status: {result['status']}")
            print(f"Iterations: {result['iterations']}")
            print(f"Feedback Rounds: {len(result['feedback_history'])}")
            print(f"QA Checks: {len(result['qa_reports'])}")
            print(f"\nFinal Content Length: {len(result['final_content'].split())} words")
            
            # Save results
            logger.info("Saving results")
            save_result(result, args.output)
            
            # Display final content preview
            print("\n=== Content Preview ===")
            preview = result['final_content'][:500]
            print(preview)
            if len(result['final_content']) > 500:
                print("...")
            
            logger.info("Application completed successfully")
            
        except WorkflowError as e:
            logger.error(f"Workflow error: {e}")
            print(f"\nWorkflow Error: {e}")
            if e.details:
                print(f"Details: {e.details}")
            return 1
        
        except Exception as e:
            logger.critical(f"Unexpected error: {e}", exc_info=True)
            print(f"\nUnexpected Error: {e}")
            import traceback
            traceback.print_exc()
            return 1
    
    except KeyboardInterrupt:
        logger.warning("Application interrupted by user")
        print("\n\nInterrupted by user")
        return 130
    
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        print(f"\nFatal Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
