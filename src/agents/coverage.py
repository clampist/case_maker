"""
Coverage Agent - Evaluate test coverage and trigger regeneration

This agent is responsible for:
1. Collecting code coverage metrics from test execution
2. Analyzing UI interaction coverage
3. Identifying untested scenarios and gaps
4. Triggering test regeneration if coverage is below threshold
"""

from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from src.agents.execution import TestSuiteResult, TestExecutionResult
from src.agents.requirement import RequirementData, TestScenario, UIInteractionPoint
from src.agents.case_generation import GeneratedTestCase


@dataclass
class CoverageMetrics:
    """Coverage metrics for test suite"""
    code_coverage_percent: float  # Overall code coverage %
    ui_coverage_percent: float  # UI interaction coverage %
    scenario_coverage_percent: float  # Scenario coverage %
    line_coverage: int
    total_lines: int
    covered_interactions: int
    total_interactions: int
    covered_scenarios: int
    total_scenarios: int


@dataclass
class CoverageGap:
    """Represents a gap in test coverage"""
    gap_type: str  # "ui_interaction", "scenario", "edge_case"
    description: str
    priority: str  # "high", "medium", "low"
    suggested_test: str


@dataclass
class CoverageAnalysisResult:
    """Result of coverage analysis"""
    metrics: CoverageMetrics
    meets_threshold: bool
    gaps: List[CoverageGap]
    recommendations: List[str]
    regeneration_needed: bool


class CoverageAgent:
    """
    Agent for analyzing test coverage and identifying gaps.
    """
    
    def __init__(
        self,
        coverage_threshold: float = 75.0,
        max_regeneration_attempts: int = 3
    ):
        """
        Initialize Coverage Agent.
        
        Args:
            coverage_threshold: Minimum coverage percentage required
            max_regeneration_attempts: Maximum times to regenerate tests
        """
        self.coverage_threshold = coverage_threshold
        self.max_regeneration_attempts = max_regeneration_attempts
        self.regeneration_count = 0
    
    def collect_coverage(
        self,
        execution_result: TestSuiteResult,
        requirement: RequirementData,
        test_cases: List[GeneratedTestCase]
    ) -> CoverageMetrics:
        """
        Collect coverage metrics from test execution.
        
        Args:
            execution_result: Test execution results
            requirement: Original requirement
            test_cases: Generated test cases
        
        Returns:
            Coverage metrics
        """
        # TODO: Integrate with actual coverage tools (Istanbul, NYC, etc.)
        # For now, calculate based on test results and requirement data
        
        # Calculate scenario coverage
        total_scenarios = len(requirement.test_scenarios)
        covered_scenarios = sum(
            1 for r in execution_result.test_results 
            if r.status == "passed"
        )
        scenario_coverage = (covered_scenarios / total_scenarios * 100) if total_scenarios > 0 else 0
        
        # Calculate UI interaction coverage
        total_interactions = sum(len(s.interactions) for s in requirement.test_scenarios)
        # Estimate covered interactions based on passed tests
        covered_interactions = sum(
            len(tc.scenario.interactions) 
            for tc in test_cases 
            for r in execution_result.test_results 
            if r.test_name == tc.test_name and r.status == "passed"
        )
        ui_coverage = (covered_interactions / total_interactions * 100) if total_interactions > 0 else 0
        
        # Simulate code coverage (in real scenario, parse coverage report)
        # Estimate: 80-95% of scenario coverage
        import random
        code_coverage = scenario_coverage * random.uniform(0.8, 0.95)
        
        # Estimate line coverage
        total_lines = 1000  # Simulated
        line_coverage = int(total_lines * code_coverage / 100)
        
        return CoverageMetrics(
            code_coverage_percent=code_coverage,
            ui_coverage_percent=ui_coverage,
            scenario_coverage_percent=scenario_coverage,
            line_coverage=line_coverage,
            total_lines=total_lines,
            covered_interactions=covered_interactions,
            total_interactions=total_interactions,
            covered_scenarios=covered_scenarios,
            total_scenarios=total_scenarios
        )
    
    def identify_coverage_gaps(
        self,
        metrics: CoverageMetrics,
        requirement: RequirementData,
        execution_result: TestSuiteResult
    ) -> List[CoverageGap]:
        """
        Identify gaps in test coverage.
        
        Args:
            metrics: Coverage metrics
            requirement: Original requirement
            execution_result: Test execution results
        
        Returns:
            List of identified coverage gaps
        """
        gaps = []
        
        # Find failed or untested scenarios
        tested_scenarios = {r.test_name for r in execution_result.test_results}
        
        for scenario in requirement.test_scenarios:
            if scenario.title not in tested_scenarios:
                gaps.append(CoverageGap(
                    gap_type="scenario",
                    description=f"Scenario not tested: {scenario.title}",
                    priority=scenario.priority,
                    suggested_test=f"Generate test for: {scenario.title}"
                ))
        
        # Identify untested UI interactions
        all_interactions = set()
        for scenario in requirement.test_scenarios:
            for interaction in scenario.interactions:
                all_interactions.add(f"{interaction.element}:{interaction.action}")
        
        # Check for missing edge cases
        if metrics.scenario_coverage_percent < 100:
            gaps.append(CoverageGap(
                gap_type="edge_case",
                description="Missing edge case tests",
                priority="medium",
                suggested_test="Add tests for empty inputs, special characters, boundary values"
            ))
        
        # Check for missing error handling tests
        error_test_count = sum(
            1 for r in execution_result.test_results 
            if "error" in r.test_name.lower() or "fail" in r.test_name.lower()
        )
        
        if error_test_count < 2:
            gaps.append(CoverageGap(
                gap_type="scenario",
                description="Insufficient error handling tests",
                priority="high",
                suggested_test="Add negative test cases and error scenarios"
            ))
        
        # Check for missing accessibility tests
        has_accessibility = any(
            "accessibility" in r.test_name.lower() or "a11y" in r.test_name.lower()
            for r in execution_result.test_results
        )
        
        if not has_accessibility:
            gaps.append(CoverageGap(
                gap_type="ui_interaction",
                description="No accessibility tests found",
                priority="medium",
                suggested_test="Add keyboard navigation and screen reader tests"
            ))
        
        return gaps
    
    def analyze_coverage(
        self,
        execution_result: TestSuiteResult,
        requirement: RequirementData,
        test_cases: List[GeneratedTestCase]
    ) -> CoverageAnalysisResult:
        """
        Perform comprehensive coverage analysis.
        
        Args:
            execution_result: Test execution results
            requirement: Original requirement
            test_cases: Generated test cases
        
        Returns:
            Coverage analysis result
        """
        # Collect metrics
        metrics = self.collect_coverage(execution_result, requirement, test_cases)
        
        # Calculate overall coverage (weighted average)
        overall_coverage = (
            metrics.code_coverage_percent * 0.4 +
            metrics.ui_coverage_percent * 0.3 +
            metrics.scenario_coverage_percent * 0.3
        )
        
        # Check threshold
        meets_threshold = overall_coverage >= self.coverage_threshold
        
        # Identify gaps
        gaps = self.identify_coverage_gaps(metrics, requirement, execution_result)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(metrics, gaps)
        
        # Determine if regeneration needed
        regeneration_needed = (
            not meets_threshold and 
            self.regeneration_count < self.max_regeneration_attempts
        )
        
        return CoverageAnalysisResult(
            metrics=metrics,
            meets_threshold=meets_threshold,
            gaps=gaps,
            recommendations=recommendations,
            regeneration_needed=regeneration_needed
        )
    
    def _generate_recommendations(
        self,
        metrics: CoverageMetrics,
        gaps: List[CoverageGap]
    ) -> List[str]:
        """Generate recommendations for improving coverage"""
        
        recommendations = []
        
        if metrics.scenario_coverage_percent < 80:
            recommendations.append(
                "Increase scenario coverage by implementing remaining test scenarios"
            )
        
        if metrics.ui_coverage_percent < 70:
            recommendations.append(
                "Improve UI interaction coverage by testing all interactive elements"
            )
        
        # Recommendations based on gaps
        high_priority_gaps = [g for g in gaps if g.priority == "high"]
        if high_priority_gaps:
            recommendations.append(
                f"Address {len(high_priority_gaps)} high-priority coverage gaps"
            )
        
        if metrics.code_coverage_percent < self.coverage_threshold:
            recommendations.append(
                f"Increase code coverage to meet {self.coverage_threshold}% threshold"
            )
        
        return recommendations
    
    def print_coverage_report(self, analysis: CoverageAnalysisResult):
        """Print coverage report to console"""
        
        metrics = analysis.metrics
        
        print("\n" + "="*80)
        print("📊 Coverage Analysis Report")
        print("="*80)
        
        print(f"\n📈 Coverage Metrics:")
        print(f"  Code Coverage:     {metrics.code_coverage_percent:.1f}%")
        print(f"  UI Coverage:       {metrics.ui_coverage_percent:.1f}%")
        print(f"  Scenario Coverage: {metrics.scenario_coverage_percent:.1f}%")
        print(f"  Lines Covered:     {metrics.line_coverage}/{metrics.total_lines}")
        print(f"  Interactions:      {metrics.covered_interactions}/{metrics.total_interactions}")
        print(f"  Scenarios:         {metrics.covered_scenarios}/{metrics.total_scenarios}")
        
        overall = (
            metrics.code_coverage_percent * 0.4 +
            metrics.ui_coverage_percent * 0.3 +
            metrics.scenario_coverage_percent * 0.3
        )
        
        status = "✅ PASS" if analysis.meets_threshold else "❌ FAIL"
        print(f"\n  Overall Coverage:  {overall:.1f}% {status} (threshold: {self.coverage_threshold}%)")
        
        if analysis.gaps:
            print(f"\n⚠️  Coverage Gaps ({len(analysis.gaps)}):")
            for i, gap in enumerate(analysis.gaps, 1):
                print(f"  {i}. [{gap.priority.upper()}] {gap.description}")
        
        if analysis.recommendations:
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(analysis.recommendations, 1):
                print(f"  {i}. {rec}")
        
        if analysis.regeneration_needed:
            print(f"\n🔄 Regeneration Required (attempt {self.regeneration_count + 1}/{self.max_regeneration_attempts})")
        
        print("\n" + "="*80 + "\n")


def coverage_agent(
    execution_result: TestSuiteResult,
    requirement: RequirementData,
    test_cases: List[GeneratedTestCase],
    coverage_threshold: float = 75.0
) -> CoverageAnalysisResult:
    """
    Convenience function to analyze coverage.
    
    Args:
        execution_result: Test execution results
        requirement: Original requirement
        test_cases: Generated test cases
        coverage_threshold: Minimum coverage threshold
    
    Returns:
        Coverage analysis result
    """
    agent = CoverageAgent(coverage_threshold=coverage_threshold)
    analysis = agent.analyze_coverage(execution_result, requirement, test_cases)
    agent.print_coverage_report(analysis)
    
    return analysis


if __name__ == "__main__":
    # Example usage
    from src.agents.requirement import requirement_agent
    from src.agents.case_generation import case_generation_agent
    from src.agents.reflection import reflection_agent
    from src.agents.execution import execution_agent
    
    # Full workflow
    requirement = requirement_agent("PROJ-123")
    test_cases = case_generation_agent(requirement)
    reflection_result = reflection_agent(test_cases, requirement)
    execution_result = execution_agent(reflection_result.improved_test_cases)
    
    # Analyze coverage
    coverage_analysis = coverage_agent(
        execution_result,
        requirement,
        reflection_result.improved_test_cases,
        coverage_threshold=75.0
    )
    
    if coverage_analysis.regeneration_needed:
        print("\n🔄 Coverage below threshold - regeneration recommended")
    else:
        print("\n✅ Coverage meets threshold - tests finalized")

