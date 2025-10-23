"""
Workflow Orchestrator - Coordinates the entire test case generation workflow

This orchestrator manages the complete flow:
1. Plan generation
2. Requirement analysis
3. Test case generation with reflection
4. Test execution
5. Coverage evaluation with regeneration loop
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime

from src.agents.planner import planner_agent, validate_plan
from src.agents.requirement import requirement_agent, RequirementData
from src.agents.case_generation import case_generation_agent, GeneratedTestCase
from src.agents.reflection import reflection_agent, ReflectionResult
from src.agents.execution import execution_agent, TestSuiteResult
from src.agents.coverage import coverage_agent, CoverageAnalysisResult


@dataclass
class WorkflowConfig:
    """Configuration for workflow execution"""
    jira_issue_key: str
    coverage_threshold: float = 75.0
    quality_threshold: float = 80.0
    max_reflection_iterations: int = 3
    max_regeneration_attempts: int = 3
    browser: str = "chromium"
    headless: bool = True
    language: str = "typescript"
    model: str = "openai:gpt-4-mini"


@dataclass
class WorkflowResult:
    """Complete workflow execution result"""
    config: WorkflowConfig
    plan: List[str]
    requirement: RequirementData
    initial_test_cases: List[GeneratedTestCase]
    reflection_result: ReflectionResult
    execution_result: TestSuiteResult
    coverage_result: CoverageAnalysisResult
    regeneration_count: int
    total_duration_seconds: float
    start_time: datetime
    end_time: datetime
    success: bool


class WorkflowOrchestrator:
    """
    Orchestrates the complete test case generation workflow.
    """
    
    def __init__(self, config: WorkflowConfig):
        """
        Initialize workflow orchestrator.
        
        Args:
            config: Workflow configuration
        """
        self.config = config
        self.regeneration_count = 0
    
    def execute_workflow(self) -> WorkflowResult:
        """
        Execute the complete workflow.
        
        Returns:
            Complete workflow result
        """
        start_time = datetime.now()
        
        print("\n" + "="*80)
        print("🚀 Starting Test Case Generation Workflow")
        print("="*80)
        print(f"📋 Jira Issue: {self.config.jira_issue_key}")
        print(f"🎯 Coverage Threshold: {self.config.coverage_threshold}%")
        print(f"✨ Quality Threshold: {self.config.quality_threshold}%")
        print("="*80 + "\n")
        
        # Step 1: Generate execution plan
        print("\n📝 Step 1: Generating Execution Plan...")
        plan = self._generate_plan()
        
        # Step 2: Analyze requirement
        print("\n📋 Step 2: Analyzing Requirement...")
        requirement = self._analyze_requirement()
        
        # Step 3: Generation + Reflection + Execution + Coverage Loop
        test_cases = None
        reflection_result = None
        execution_result = None
        coverage_result = None
        
        while self.regeneration_count <= self.config.max_regeneration_attempts:
            iteration = self.regeneration_count + 1
            print(f"\n🔄 Iteration {iteration}/{self.config.max_regeneration_attempts + 1}")
            print("-" * 80)
            
            # Step 3: Generate test cases
            print(f"\n🧪 Step 3.{iteration}: Generating Test Cases...")
            test_cases = self._generate_test_cases(requirement, coverage_result)
            
            # Step 4: Reflection
            print(f"\n🔍 Step 4.{iteration}: Reflecting and Improving...")
            reflection_result = self._reflect_and_improve(test_cases, requirement)
            
            # Step 5: Execute tests
            print(f"\n⚡ Step 5.{iteration}: Executing Tests...")
            execution_result = self._execute_tests(reflection_result.improved_test_cases)
            
            # Step 6: Evaluate coverage
            print(f"\n📊 Step 6.{iteration}: Evaluating Coverage...")
            coverage_result = self._evaluate_coverage(
                execution_result,
                requirement,
                reflection_result.improved_test_cases
            )
            
            # Check if coverage meets threshold
            if coverage_result.meets_threshold:
                print(f"\n✅ Coverage threshold met! ({coverage_result.metrics.code_coverage_percent:.1f}%)")
                break
            
            if self.regeneration_count >= self.config.max_regeneration_attempts:
                print(f"\n⚠️  Max regeneration attempts reached ({self.config.max_regeneration_attempts})")
                break
            
            print(f"\n🔄 Coverage below threshold, regenerating tests...")
            self.regeneration_count += 1
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Create result
        result = WorkflowResult(
            config=self.config,
            plan=plan,
            requirement=requirement,
            initial_test_cases=test_cases,
            reflection_result=reflection_result,
            execution_result=execution_result,
            coverage_result=coverage_result,
            regeneration_count=self.regeneration_count,
            total_duration_seconds=duration,
            start_time=start_time,
            end_time=end_time,
            success=coverage_result.meets_threshold
        )
        
        self._print_final_summary(result)
        
        return result
    
    def _generate_plan(self) -> List[str]:
        """Generate execution plan using planner agent"""
        topic = f"{self.config.jira_issue_key}"
        plan = planner_agent(topic, model=self.config.model)
        
        if not validate_plan(plan):
            raise ValueError("Generated plan is invalid")
        
        print(f"✅ Generated plan with {len(plan)} steps")
        return plan
    
    def _analyze_requirement(self) -> RequirementData:
        """Analyze requirement using requirement agent"""
        requirement = requirement_agent(self.config.jira_issue_key)
        
        print(f"✅ Analyzed requirement: {requirement.title}")
        print(f"   Scenarios: {len(requirement.test_scenarios)}")
        print(f"   UI Components: {len(requirement.ui_components)}")
        
        return requirement
    
    def _generate_test_cases(
        self,
        requirement: RequirementData,
        previous_coverage: Optional[CoverageAnalysisResult] = None
    ) -> List[GeneratedTestCase]:
        """Generate test cases using case generation agent"""
        
        # If regenerating, use coverage gaps to guide generation
        if previous_coverage and previous_coverage.gaps:
            print(f"   Using {len(previous_coverage.gaps)} coverage gaps to guide generation")
            # TODO: Pass gaps to generation agent for targeted test creation
        
        test_cases = case_generation_agent(
            requirement,
            language=self.config.language,
            model=self.config.model
        )
        
        print(f"✅ Generated {len(test_cases)} test cases")
        
        return test_cases
    
    def _reflect_and_improve(
        self,
        test_cases: List[GeneratedTestCase],
        requirement: RequirementData
    ) -> ReflectionResult:
        """Improve test cases using reflection agent"""
        
        reflection_result = reflection_agent(
            test_cases,
            requirement,
            quality_threshold=self.config.quality_threshold,
            max_iterations=self.config.max_reflection_iterations
        )
        
        print(f"✅ Reflection complete")
        print(f"   Iterations: {reflection_result.iterations_performed}")
        print(f"   Quality: {reflection_result.overall_quality_score:.1f}/100")
        print(f"   Improvement: +{reflection_result.improvement_achieved:.1f} points")
        
        return reflection_result
    
    def _execute_tests(
        self,
        test_cases: List[GeneratedTestCase]
    ) -> TestSuiteResult:
        """Execute tests using execution agent"""
        
        execution_result = execution_agent(
            test_cases,
            browser=self.config.browser,
            headless=self.config.headless
        )
        
        pass_rate = execution_result.passed / execution_result.total_tests * 100
        print(f"✅ Execution complete")
        print(f"   Pass rate: {pass_rate:.1f}% ({execution_result.passed}/{execution_result.total_tests})")
        
        return execution_result
    
    def _evaluate_coverage(
        self,
        execution_result: TestSuiteResult,
        requirement: RequirementData,
        test_cases: List[GeneratedTestCase]
    ) -> CoverageAnalysisResult:
        """Evaluate coverage using coverage agent"""
        
        coverage_result = coverage_agent(
            execution_result,
            requirement,
            test_cases,
            coverage_threshold=self.config.coverage_threshold
        )
        
        print(f"✅ Coverage analysis complete")
        
        return coverage_result
    
    def _print_final_summary(self, result: WorkflowResult):
        """Print final workflow summary"""
        
        print("\n" + "="*80)
        print("🎉 Workflow Complete!")
        print("="*80)
        
        status = "✅ SUCCESS" if result.success else "⚠️  PARTIAL SUCCESS"
        print(f"\n{status}")
        
        print(f"\n📊 Final Metrics:")
        print(f"  Test Cases Generated:    {len(result.initial_test_cases)}")
        print(f"  Reflection Iterations:   {result.reflection_result.iterations_performed}")
        print(f"  Test Quality Score:      {result.reflection_result.overall_quality_score:.1f}/100")
        print(f"  Tests Executed:          {result.execution_result.total_tests}")
        print(f"  Tests Passed:            {result.execution_result.passed}")
        print(f"  Code Coverage:           {result.coverage_result.metrics.code_coverage_percent:.1f}%")
        print(f"  Regeneration Attempts:   {result.regeneration_count}")
        print(f"  Total Duration:          {result.total_duration_seconds:.1f}s")
        
        if not result.success:
            print(f"\n⚠️  Coverage threshold not met ({result.config.coverage_threshold}%)")
            print(f"   Consider:")
            for rec in result.coverage_result.recommendations:
                print(f"   - {rec}")
        
        print("\n" + "="*80 + "\n")


def execute_workflow(
    jira_issue_key: str,
    coverage_threshold: float = 75.0,
    quality_threshold: float = 80.0,
    **kwargs
) -> WorkflowResult:
    """
    Convenience function to execute workflow.
    
    Args:
        jira_issue_key: Jira issue key to generate tests for
        coverage_threshold: Minimum coverage threshold
        quality_threshold: Minimum quality threshold
        **kwargs: Additional configuration options
    
    Returns:
        Workflow execution result
    """
    config = WorkflowConfig(
        jira_issue_key=jira_issue_key,
        coverage_threshold=coverage_threshold,
        quality_threshold=quality_threshold,
        **kwargs
    )
    
    orchestrator = WorkflowOrchestrator(config)
    return orchestrator.execute_workflow()


if __name__ == "__main__":
    # Example usage
    result = execute_workflow(
        jira_issue_key="PROJ-123",
        coverage_threshold=75.0,
        quality_threshold=80.0,
        max_regeneration_attempts=3
    )
    
    if result.success:
        print("🎉 All tests generated successfully with required coverage!")
    else:
        print("⚠️  Tests generated but coverage threshold not fully met")

