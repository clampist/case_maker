"""
Reflection Agent - Self-critique and improve test case quality

This agent is responsible for:
1. Analyzing generated test cases for quality issues
2. Identifying missing scenarios or edge cases
3. Suggesting improvements to test robustness
4. Iteratively refining tests until quality threshold is met
"""

from typing import List, Dict, Tuple
from dataclasses import dataclass
from src.agents.case_generation import GeneratedTestCase
from src.agents.requirement import RequirementData


@dataclass
class ReflectionFeedback:
    """Feedback from reflection analysis"""
    test_case_name: str
    quality_score: float  # 0-100
    issues: List[str]
    suggestions: List[str]
    missing_scenarios: List[str]
    strengths: List[str]


@dataclass
class ReflectionResult:
    """Result of reflection process"""
    original_test_cases: List[GeneratedTestCase]
    improved_test_cases: List[GeneratedTestCase]
    feedback: List[ReflectionFeedback]
    overall_quality_score: float
    iterations_performed: int
    improvement_achieved: float  # percentage improvement


class ReflectionAgent:
    """
    Agent for self-critique and improvement of test cases.
    """
    
    def __init__(
        self,
        quality_threshold: float = 80.0,
        max_iterations: int = 3,
        model: str = "openai:gpt-4-mini"
    ):
        """
        Initialize Reflection Agent.
        
        Args:
            quality_threshold: Minimum quality score (0-100) to accept
            max_iterations: Maximum reflection iterations
            model: AI model to use for reflection
        """
        self.quality_threshold = quality_threshold
        self.max_iterations = max_iterations
        self.model = model
    
    def analyze_test_quality(
        self,
        test_case: GeneratedTestCase,
        requirement: RequirementData
    ) -> ReflectionFeedback:
        """
        Analyze a test case and provide feedback.
        
        Args:
            test_case: Test case to analyze
            requirement: Original requirement for context
        
        Returns:
            Detailed feedback on test quality
        """
        # TODO: Replace with LLM-based analysis
        # For now, use rule-based analysis
        
        issues = []
        suggestions = []
        missing_scenarios = []
        strengths = []
        
        # Analyze code structure
        code = test_case.code
        lines = code.splitlines()
        
        # Check for basic best practices
        if "expect(" not in code:
            issues.append("No assertions found in test")
            suggestions.append("Add expect() assertions to verify expected behavior")
        else:
            strengths.append("Test includes assertions")
        
        if "await page.waitFor" not in code and "waitForSelector" not in code:
            issues.append("Missing explicit waits - test may be flaky")
            suggestions.append("Add waitForSelector or waitForLoadState for dynamic elements")
        else:
            strengths.append("Test includes proper waits")
        
        if "data-testid" not in code and "test-id" not in code:
            issues.append("Using fragile selectors instead of data-testid")
            suggestions.append("Prefer data-testid attributes for stable selectors")
        else:
            strengths.append("Uses stable test IDs for selectors")
        
        # Check error handling
        if "try" not in code.lower() and len(test_case.scenario.steps) > 3:
            suggestions.append("Consider adding error handling for complex test flows")
        
        # Check for screenshots on failure
        if "screenshot" not in code.lower():
            suggestions.append("Add screenshots on test failure for debugging")
        
        # Check scenario coverage
        scenario = test_case.scenario
        if "error" in scenario.title.lower() or "fail" in scenario.title.lower():
            if "toBeVisible" not in code and "error" in scenario.title.lower():
                issues.append("Negative test case should verify error message visibility")
        
        # Identify missing edge cases
        if "valid" in scenario.title.lower() and "invalid" not in scenario.title.lower():
            missing_scenarios.append("Test invalid input edge cases")
        
        if "login" in scenario.title.lower():
            if "empty" not in scenario.title.lower():
                missing_scenarios.append("Test empty username/password fields")
            if "sql injection" not in scenario.title.lower():
                missing_scenarios.append("Test SQL injection prevention")
        
        # Calculate quality score based on issues
        base_score = 100
        score = base_score - (len(issues) * 15) - (len(missing_scenarios) * 5)
        score = max(0, min(100, score))  # Clamp to 0-100
        
        return ReflectionFeedback(
            test_case_name=test_case.test_name,
            quality_score=score,
            issues=issues,
            suggestions=suggestions,
            missing_scenarios=missing_scenarios,
            strengths=strengths
        )
    
    def improve_test_case(
        self,
        test_case: GeneratedTestCase,
        feedback: ReflectionFeedback
    ) -> GeneratedTestCase:
        """
        Improve test case based on reflection feedback.
        
        Args:
            test_case: Original test case
            feedback: Reflection feedback
        
        Returns:
            Improved test case
        """
        # TODO: Use LLM to apply improvements
        # For now, apply simple rule-based improvements
        
        improved_code = test_case.code
        
        # Add screenshot on failure if missing
        if "screenshot" not in improved_code.lower():
            # Add test.afterEach hook
            hook = '''
  test.afterEach(async ({ page }, testInfo) => {
    if (testInfo.status !== testInfo.expectedStatus) {
      await page.screenshot({ path: `screenshots/${testInfo.title}-failure.png` });
    }
  });

'''
            # Insert after test.describe line
            parts = improved_code.split("test.describe")
            if len(parts) > 1:
                improved_code = parts[0] + "test.describe" + parts[1].replace("() => {", "() => {" + hook, 1)
        
        # Improve selectors if needed
        if "data-testid" not in improved_code:
            # Add comment about improving selectors
            improved_code = improved_code.replace(
                "import { test, expect } from '@playwright/test';",
                "import { test, expect } from '@playwright/test';\n\n" +
                "// TODO: Replace CSS selectors with data-testid attributes for stability"
            )
        
        return GeneratedTestCase(
            file_name=test_case.file_name,
            test_name=test_case.test_name,
            code=improved_code,
            scenario=test_case.scenario,
            language=test_case.language
        )
    
    def reflect_and_improve(
        self,
        test_cases: List[GeneratedTestCase],
        requirement: RequirementData
    ) -> ReflectionResult:
        """
        Main reflection loop - analyze and improve test cases iteratively.
        
        Args:
            test_cases: Initial test cases
            requirement: Original requirement
        
        Returns:
            Reflection result with improved tests
        """
        original_cases = test_cases
        current_cases = test_cases
        iteration = 0
        
        all_feedback = []
        initial_score = 0
        
        while iteration < self.max_iterations:
            iteration += 1
            
            # Analyze all test cases
            feedback_list = []
            for test_case in current_cases:
                feedback = self.analyze_test_quality(test_case, requirement)
                feedback_list.append(feedback)
            
            # Calculate overall quality score
            overall_score = sum(f.quality_score for f in feedback_list) / len(feedback_list)
            
            if iteration == 1:
                initial_score = overall_score
            
            print(f"\n🔍 Reflection Iteration {iteration}")
            print(f"   Overall Quality Score: {overall_score:.1f}/100")
            
            # Check if quality threshold met
            if overall_score >= self.quality_threshold:
                print(f"   ✅ Quality threshold ({self.quality_threshold}) met!")
                all_feedback = feedback_list
                break
            
            print(f"   ⚠️  Below threshold, improving...")
            
            # Improve test cases based on feedback
            improved_cases = []
            for test_case, feedback in zip(current_cases, feedback_list):
                improved = self.improve_test_case(test_case, feedback)
                improved_cases.append(improved)
            
            current_cases = improved_cases
            all_feedback = feedback_list
        
        improvement = overall_score - initial_score if initial_score > 0 else 0
        
        return ReflectionResult(
            original_test_cases=original_cases,
            improved_test_cases=current_cases,
            feedback=all_feedback,
            overall_quality_score=overall_score,
            iterations_performed=iteration,
            improvement_achieved=improvement
        )


def reflection_agent(
    test_cases: List[GeneratedTestCase],
    requirement: RequirementData,
    quality_threshold: float = 80.0,
    max_iterations: int = 3
) -> ReflectionResult:
    """
    Convenience function to run reflection process.
    
    Args:
        test_cases: Generated test cases to improve
        requirement: Original requirement
        quality_threshold: Minimum quality score
        max_iterations: Maximum iterations
    
    Returns:
        Reflection result with improved tests
    """
    agent = ReflectionAgent(
        quality_threshold=quality_threshold,
        max_iterations=max_iterations
    )
    
    return agent.reflect_and_improve(test_cases, requirement)


if __name__ == "__main__":
    # Example usage
    from src.agents.requirement import requirement_agent
    from src.agents.case_generation import case_generation_agent
    
    # Get requirement and generate initial tests
    requirement = requirement_agent("PROJ-123")
    test_cases = case_generation_agent(requirement)
    
    print(f"\n📝 Generated {len(test_cases)} initial test cases")
    
    # Run reflection
    result = reflection_agent(test_cases, requirement)
    
    print(f"\n📊 Reflection Results:")
    print(f"   Iterations: {result.iterations_performed}")
    print(f"   Final Quality: {result.overall_quality_score:.1f}/100")
    print(f"   Improvement: +{result.improvement_achieved:.1f} points")
    
    print(f"\n📋 Individual Test Feedback:")
    for feedback in result.feedback:
        print(f"\n   {feedback.test_case_name}")
        print(f"   Score: {feedback.quality_score:.1f}/100")
        if feedback.issues:
            print(f"   Issues: {len(feedback.issues)}")
        if feedback.suggestions:
            print(f"   Suggestions: {len(feedback.suggestions)}")

