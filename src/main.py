"""
Main entry point for Case Maker application
"""

import argparse
import sys
from pathlib import Path

from src.coordination.workflow import execute_workflow, WorkflowConfig


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="AI-Driven Frontend UI Test Case Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate tests for a Jira issue
  python -m src.main --jira-key PROJ-123
  
  # Generate with custom thresholds
  python -m src.main --jira-key PROJ-123 --coverage-threshold 80 --quality-threshold 85
  
  # Use specific browser and language
  python -m src.main --jira-key PROJ-123 --browser firefox --language javascript
        """
    )
    
    # Required arguments
    parser.add_argument(
        "--jira-key",
        required=True,
        help="Jira issue key (e.g., PROJ-123)"
    )
    
    # Optional arguments
    parser.add_argument(
        "--coverage-threshold",
        type=float,
        default=75.0,
        help="Minimum coverage threshold (default: 75.0)"
    )
    
    parser.add_argument(
        "--quality-threshold",
        type=float,
        default=80.0,
        help="Minimum test quality threshold (default: 80.0)"
    )
    
    parser.add_argument(
        "--max-reflection-iterations",
        type=int,
        default=3,
        help="Maximum reflection iterations (default: 3)"
    )
    
    parser.add_argument(
        "--max-regeneration-attempts",
        type=int,
        default=3,
        help="Maximum regeneration attempts (default: 3)"
    )
    
    parser.add_argument(
        "--browser",
        choices=["chromium", "firefox", "webkit"],
        default="chromium",
        help="Browser to use for testing (default: chromium)"
    )
    
    parser.add_argument(
        "--headless",
        action="store_true",
        default=True,
        help="Run tests in headless mode (default: True)"
    )
    
    parser.add_argument(
        "--language",
        choices=["typescript", "javascript"],
        default="typescript",
        help="Test code language (default: typescript)"
    )
    
    parser.add_argument(
        "--model",
        default="openai:gpt-4-mini",
        help="AI model to use (default: openai:gpt-4-mini)"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    return parser.parse_args()


def main():
    """Main application entry point"""
    args = parse_args()
    
    print("""
╔═══════════════════════════════════════════════════════════════════════════╗
║                          Case Maker                                        ║
║          AI-Driven Frontend UI Test Case Generator                        ║
╚═══════════════════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Create workflow configuration
        config = WorkflowConfig(
            jira_issue_key=args.jira_key,
            coverage_threshold=args.coverage_threshold,
            quality_threshold=args.quality_threshold,
            max_reflection_iterations=args.max_reflection_iterations,
            max_regeneration_attempts=args.max_regeneration_attempts,
            browser=args.browser,
            headless=args.headless,
            language=args.language,
            model=args.model
        )
        
        # Execute workflow
        result = execute_workflow(
            jira_issue_key=config.jira_issue_key,
            coverage_threshold=config.coverage_threshold,
            quality_threshold=config.quality_threshold,
            max_reflection_iterations=config.max_reflection_iterations,
            max_regeneration_attempts=config.max_regeneration_attempts,
            browser=config.browser,
            headless=config.headless,
            language=config.language,
            model=config.model
        )
        
        # Exit with appropriate code
        if result.success:
            print("\n✅ Test generation completed successfully!")
            sys.exit(0)
        else:
            print("\n⚠️  Test generation completed with warnings (coverage threshold not met)")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

