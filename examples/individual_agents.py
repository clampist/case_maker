"""
Individual agents example - demonstrates using agents separately
"""

from src.agents import (
    planner_agent,
    requirement_agent,
    case_generation_agent,
    reflection_agent,
    execution_agent,
    coverage_agent
)


def main():
    """
    Example: Use each agent individually for fine-grained control
    """
    
    print("="*80)
    print("Individual Agents Example")
    print("="*80 + "\n")
    
    # 1. Planner Agent
    print("Step 1: Planning")
    print("-" * 40)
    plan = planner_agent("PROJ-123: User login with MFA")
    print(f"Generated {len(plan)} steps:")
    for i, step in enumerate(plan[:5], 1):  # Show first 5 steps
        print(f"  {i}. {step}")
    print("  ...\n")
    
    # 2. Requirement Agent
    print("Step 2: Requirement Analysis")
    print("-" * 40)
    requirement = requirement_agent("PROJ-123")
    print(f"Requirement: {requirement.title}")
    print(f"Scenarios: {len(requirement.test_scenarios)}")
    print(f"UI Components: {len(requirement.ui_components)}")
    print(f"Priority: {requirement.priority}\n")
    
    # 3. Case Generation Agent
    print("Step 3: Test Case Generation")
    print("-" * 40)
    test_cases = case_generation_agent(requirement, language="typescript")
    print(f"Generated {len(test_cases)} test cases:")
    for test_case in test_cases:
        print(f"  - {test_case.test_name}")
    print()
    
    # 4. Reflection Agent
    print("Step 4: Reflection & Improvement")
    print("-" * 40)
    reflection_result = reflection_agent(
        test_cases,
        requirement,
        quality_threshold=80.0,
        max_iterations=3
    )
    print(f"Quality Score: {reflection_result.overall_quality_score:.1f}/100")
    print(f"Iterations: {reflection_result.iterations_performed}")
    print(f"Improvement: +{reflection_result.improvement_achieved:.1f} points\n")
    
    # 5. Execution Agent
    print("Step 5: Test Execution")
    print("-" * 40)
    execution_result = execution_agent(
        reflection_result.improved_test_cases,
        browser="chromium",
        headless=True
    )
    pass_rate = execution_result.passed / execution_result.total_tests * 100
    print(f"Tests Run: {execution_result.total_tests}")
    print(f"Passed: {execution_result.passed}")
    print(f"Failed: {execution_result.failed}")
    print(f"Pass Rate: {pass_rate:.1f}%\n")
    
    # 6. Coverage Agent
    print("Step 6: Coverage Analysis")
    print("-" * 40)
    coverage_result = coverage_agent(
        execution_result,
        requirement,
        reflection_result.improved_test_cases,
        coverage_threshold=75.0
    )
    print(f"Code Coverage: {coverage_result.metrics.code_coverage_percent:.1f}%")
    print(f"UI Coverage: {coverage_result.metrics.ui_coverage_percent:.1f}%")
    print(f"Scenario Coverage: {coverage_result.metrics.scenario_coverage_percent:.1f}%")
    print(f"Meets Threshold: {coverage_result.meets_threshold}")
    
    if coverage_result.gaps:
        print(f"\nCoverage Gaps: {len(coverage_result.gaps)}")
        for gap in coverage_result.gaps[:3]:  # Show first 3 gaps
            print(f"  - [{gap.priority}] {gap.description}")
    
    print("\n" + "="*80)
    print("Example Complete!")
    print("="*80)


if __name__ == "__main__":
    main()

