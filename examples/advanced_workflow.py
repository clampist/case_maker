"""
Advanced workflow example - demonstrates customization and iteration
"""

from src.coordination.workflow import WorkflowOrchestrator, WorkflowConfig


def main():
    """
    Advanced example: Custom configuration with multiple iterations
    """
    
    print("="*80)
    print("Advanced Workflow Example")
    print("="*80 + "\n")
    
    # Create custom configuration
    config = WorkflowConfig(
        jira_issue_key="PROJ-123",
        coverage_threshold=85.0,  # Higher threshold
        quality_threshold=90.0,   # Higher quality requirement
        max_reflection_iterations=5,
        max_regeneration_attempts=5,
        browser="firefox",
        headless=True,
        language="typescript",
        model="openai:gpt-4"  # Use more powerful model
    )
    
    # Create orchestrator
    orchestrator = WorkflowOrchestrator(config)
    
    # Execute workflow
    result = orchestrator.execute_workflow()
    
    # Detailed analysis
    print("\n" + "="*80)
    print("Detailed Analysis")
    print("="*80 + "\n")
    
    print("📝 Test Cases Generated:")
    for i, test_case in enumerate(result.initial_test_cases, 1):
        print(f"  {i}. {test_case.test_name}")
        print(f"     File: {test_case.file_name}")
        print(f"     Priority: {test_case.scenario.priority}")
    
    print(f"\n🔍 Reflection Feedback:")
    for feedback in result.reflection_result.feedback:
        print(f"\n  Test: {feedback.test_case_name}")
        print(f"  Quality Score: {feedback.quality_score:.1f}/100")
        if feedback.issues:
            print(f"  Issues found: {len(feedback.issues)}")
            for issue in feedback.issues:
                print(f"    - {issue}")
        if feedback.suggestions:
            print(f"  Suggestions: {len(feedback.suggestions)}")
    
    print(f"\n📊 Coverage Gaps:")
    if result.coverage_result.gaps:
        for gap in result.coverage_result.gaps:
            print(f"  [{gap.priority.upper()}] {gap.description}")
            print(f"    Suggestion: {gap.suggested_test}")
    else:
        print("  No gaps found!")
    
    print(f"\n⏱️  Performance Metrics:")
    print(f"  Total Duration: {result.total_duration_seconds:.2f}s")
    print(f"  Regeneration Cycles: {result.regeneration_count}")
    print(f"  Reflection Iterations: {result.reflection_result.iterations_performed}")
    print(f"  Tests Executed: {result.execution_result.total_tests}")
    print(f"  Execution Time: {result.execution_result.duration_ms / 1000:.2f}s")


if __name__ == "__main__":
    main()

