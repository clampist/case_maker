"""
Simple workflow example - demonstrates basic usage of Case Maker
"""

from src.coordination.workflow import execute_workflow


def main():
    """
    Simple example: Generate UI test cases from a Jira requirement
    """
    
    print("="*80)
    print("Simple Workflow Example")
    print("="*80 + "\n")
    
    # Execute workflow with minimal configuration
    result = execute_workflow(
        jira_issue_key="PROJ-123",
        coverage_threshold=75.0,
        quality_threshold=80.0
    )
    
    # Print results
    print("\n📊 Workflow Results:")
    print(f"  Success: {result.success}")
    print(f"  Test Cases: {len(result.initial_test_cases)}")
    print(f"  Coverage: {result.coverage_result.metrics.code_coverage_percent:.1f}%")
    print(f"  Quality: {result.reflection_result.overall_quality_score:.1f}/100")
    print(f"  Duration: {result.total_duration_seconds:.1f}s")


if __name__ == "__main__":
    main()

