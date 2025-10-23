"""
Execution Agent - Execute Playwright tests via MCP integration

This agent is responsible for:
1. Writing generated test files to disk
2. Executing tests via MCP Playwright integration
3. Collecting execution results and logs
4. Generating test run reports
"""

import os
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from src.agents.case_generation import GeneratedTestCase


@dataclass
class TestExecutionResult:
    """Result of a single test execution"""
    test_name: str
    file_path: str
    status: str  # "passed", "failed", "skipped"
    duration_ms: int
    error_message: Optional[str] = None
    stack_trace: Optional[str] = None
    screenshot_path: Optional[str] = None


@dataclass
class TestSuiteResult:
    """Result of entire test suite execution"""
    total_tests: int
    passed: int
    failed: int
    skipped: int
    duration_ms: int
    test_results: List[TestExecutionResult]
    execution_time: datetime
    playwright_version: str
    browser: str


class ExecutionAgent:
    """
    Agent for executing Playwright tests via MCP.
    """
    
    def __init__(
        self,
        test_output_dir: str = "tests/generated",
        screenshot_dir: str = "tests/screenshots",
        report_dir: str = "tests/reports",
        browser: str = "chromium",
        headless: bool = True
    ):
        """
        Initialize Execution Agent.
        
        Args:
            test_output_dir: Directory to write test files
            screenshot_dir: Directory for screenshots
            report_dir: Directory for test reports
            browser: Browser to use (chromium, firefox, webkit)
            headless: Run in headless mode
        """
        self.test_output_dir = test_output_dir
        self.screenshot_dir = screenshot_dir
        self.report_dir = report_dir
        self.browser = browser
        self.headless = headless
        
        # Create directories
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist"""
        for directory in [self.test_output_dir, self.screenshot_dir, self.report_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def write_test_files(self, test_cases: List[GeneratedTestCase]) -> List[str]:
        """
        Write generated test cases to disk.
        
        Args:
            test_cases: List of generated test cases
        
        Returns:
            List of file paths written
        """
        file_paths = []
        
        for test_case in test_cases:
            file_path = os.path.join(self.test_output_dir, test_case.file_name)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(test_case.code)
            
            file_paths.append(file_path)
            print(f"✅ Written: {file_path}")
        
        return file_paths
    
    def execute_via_mcp(self, test_file_paths: List[str]) -> TestSuiteResult:
        """
        Execute tests via MCP Playwright integration.
        
        Args:
            test_file_paths: List of test file paths to execute
        
        Returns:
            Test suite execution results
        """
        # TODO: Implement actual MCP integration
        # For now, simulate execution results
        
        print(f"\n🚀 Executing {len(test_file_paths)} test files via MCP...")
        
        test_results = []
        total_duration = 0
        
        for file_path in test_file_paths:
            # Simulate test execution
            # In real implementation, call MCP server here
            result = self._simulate_test_execution(file_path)
            test_results.append(result)
            total_duration += result.duration_ms
        
        # Calculate summary
        passed = sum(1 for r in test_results if r.status == "passed")
        failed = sum(1 for r in test_results if r.status == "failed")
        skipped = sum(1 for r in test_results if r.status == "skipped")
        
        suite_result = TestSuiteResult(
            total_tests=len(test_results),
            passed=passed,
            failed=failed,
            skipped=skipped,
            duration_ms=total_duration,
            test_results=test_results,
            execution_time=datetime.now(),
            playwright_version="1.40.0",
            browser=self.browser
        )
        
        return suite_result
    
    def _simulate_test_execution(self, file_path: str) -> TestExecutionResult:
        """
        Simulate test execution (replace with actual MCP call).
        
        Args:
            file_path: Path to test file
        
        Returns:
            Simulated test result
        """
        import random
        
        # Read test name from file
        with open(file_path, 'r') as f:
            content = f.read()
            # Extract test name (simple parsing)
            if "test('" in content:
                test_name = content.split("test('")[1].split("'")[0]
            else:
                test_name = os.path.basename(file_path)
        
        # Simulate success/failure (80% success rate)
        status = "passed" if random.random() > 0.2 else "failed"
        
        result = TestExecutionResult(
            test_name=test_name,
            file_path=file_path,
            status=status,
            duration_ms=random.randint(500, 3000),
            error_message="Assertion failed: expected element to be visible" if status == "failed" else None,
            screenshot_path=f"{self.screenshot_dir}/{test_name}-failure.png" if status == "failed" else None
        )
        
        return result
    
    def generate_report(self, suite_result: TestSuiteResult) -> str:
        """
        Generate execution report.
        
        Args:
            suite_result: Test suite results
        
        Returns:
            Path to generated report
        """
        timestamp = suite_result.execution_time.strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(self.report_dir, f"test_report_{timestamp}.json")
        
        # Convert to dict for JSON serialization
        report_data = {
            "summary": {
                "total": suite_result.total_tests,
                "passed": suite_result.passed,
                "failed": suite_result.failed,
                "skipped": suite_result.skipped,
                "duration_ms": suite_result.duration_ms,
                "pass_rate": f"{(suite_result.passed / suite_result.total_tests * 100):.1f}%"
            },
            "environment": {
                "browser": suite_result.browser,
                "playwright_version": suite_result.playwright_version,
                "execution_time": suite_result.execution_time.isoformat()
            },
            "results": [
                {
                    "test_name": r.test_name,
                    "file_path": r.file_path,
                    "status": r.status,
                    "duration_ms": r.duration_ms,
                    "error": r.error_message,
                    "screenshot": r.screenshot_path
                }
                for r in suite_result.test_results
            ]
        }
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2)
        
        # Also generate markdown report
        md_report_path = report_path.replace('.json', '.md')
        self._generate_markdown_report(suite_result, md_report_path)
        
        return report_path
    
    def _generate_markdown_report(self, suite_result: TestSuiteResult, report_path: str):
        """Generate human-readable markdown report"""
        
        pass_rate = suite_result.passed / suite_result.total_tests * 100
        
        md_content = f"""# Test Execution Report

**Generated:** {suite_result.execution_time.strftime("%Y-%m-%d %H:%M:%S")}

## Summary

| Metric | Value |
|--------|-------|
| Total Tests | {suite_result.total_tests} |
| ✅ Passed | {suite_result.passed} |
| ❌ Failed | {suite_result.failed} |
| ⏭️  Skipped | {suite_result.skipped} |
| Pass Rate | {pass_rate:.1f}% |
| Duration | {suite_result.duration_ms / 1000:.2f}s |

## Environment

- **Browser:** {suite_result.browser}
- **Playwright Version:** {suite_result.playwright_version}

## Test Results

"""
        
        for result in suite_result.test_results:
            status_icon = "✅" if result.status == "passed" else "❌" if result.status == "failed" else "⏭️"
            md_content += f"### {status_icon} {result.test_name}\n\n"
            md_content += f"- **Status:** {result.status}\n"
            md_content += f"- **Duration:** {result.duration_ms}ms\n"
            md_content += f"- **File:** `{result.file_path}`\n"
            
            if result.error_message:
                md_content += f"\n**Error:**\n```\n{result.error_message}\n```\n"
            
            if result.screenshot_path:
                md_content += f"\n**Screenshot:** `{result.screenshot_path}`\n"
            
            md_content += "\n"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
    
    def print_summary(self, suite_result: TestSuiteResult):
        """Print execution summary to console"""
        
        pass_rate = suite_result.passed / suite_result.total_tests * 100
        
        print("\n" + "="*80)
        print("🧪 Test Execution Summary")
        print("="*80)
        print(f"\n  Total Tests:  {suite_result.total_tests}")
        print(f"  ✅ Passed:     {suite_result.passed}")
        print(f"  ❌ Failed:     {suite_result.failed}")
        print(f"  ⏭️  Skipped:    {suite_result.skipped}")
        print(f"  📊 Pass Rate:  {pass_rate:.1f}%")
        print(f"  ⏱️  Duration:   {suite_result.duration_ms / 1000:.2f}s")
        print("\n" + "="*80 + "\n")


def execution_agent(
    test_cases: List[GeneratedTestCase],
    browser: str = "chromium",
    headless: bool = True
) -> TestSuiteResult:
    """
    Convenience function to execute test cases.
    
    Args:
        test_cases: Generated test cases to execute
        browser: Browser to use
        headless: Run headless
    
    Returns:
        Test suite execution results
    """
    agent = ExecutionAgent(browser=browser, headless=headless)
    
    # Write test files
    file_paths = agent.write_test_files(test_cases)
    
    # Execute via MCP
    results = agent.execute_via_mcp(file_paths)
    
    # Generate report
    report_path = agent.generate_report(results)
    
    # Print summary
    agent.print_summary(results)
    
    print(f"📄 Report saved to: {report_path}")
    
    return results


if __name__ == "__main__":
    # Example usage
    from src.agents.requirement import requirement_agent
    from src.agents.case_generation import case_generation_agent
    from src.agents.reflection import reflection_agent
    
    # Generate test cases
    requirement = requirement_agent("PROJ-123")
    test_cases = case_generation_agent(requirement)
    
    # Improve via reflection
    reflection_result = reflection_agent(test_cases, requirement)
    
    # Execute improved tests
    execution_result = execution_agent(reflection_result.improved_test_cases)
    
    print(f"\n✨ Execution complete!")

