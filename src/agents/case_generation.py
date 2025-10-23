"""
Case Generation Agent - Generates Playwright test cases from requirements

This agent is responsible for:
1. Taking requirement data and test scenarios
2. Generating Playwright test code (TypeScript/JavaScript)
3. Applying best practices and design patterns
4. Including proper assertions, waits, and error handling
"""

from typing import List, Dict
from dataclasses import dataclass
from src.agents.requirement import RequirementData, TestScenario


@dataclass
class GeneratedTestCase:
    """Represents a generated Playwright test case"""
    file_name: str
    test_name: str
    code: str
    scenario: TestScenario
    language: str = "typescript"  # or "javascript"


class CaseGenerationAgent:
    """
    Agent for generating Playwright test cases from requirements.
    """
    
    def __init__(self, language: str = "typescript", model: str = "openai:gpt-4-mini"):
        """
        Initialize Case Generation Agent.
        
        Args:
            language: Target language ("typescript" or "javascript")
            model: AI model to use for generation
        """
        self.language = language
        self.model = model
    
    def generate_test_case(self, scenario: TestScenario, requirement: RequirementData) -> GeneratedTestCase:
        """
        Generate a Playwright test case from a test scenario.
        
        Args:
            scenario: Test scenario to implement
            requirement: Parent requirement data for context
        
        Returns:
            Generated test case with code
        """
        # TODO: Replace with actual LLM call to generate code
        # For now, generate template code
        
        code = self._generate_playwright_code(scenario, requirement)
        
        # Generate file name from scenario title
        file_name = self._generate_file_name(scenario.title)
        
        return GeneratedTestCase(
            file_name=file_name,
            test_name=scenario.title,
            code=code,
            scenario=scenario,
            language=self.language
        )
    
    def _generate_file_name(self, title: str) -> str:
        """Generate file name from scenario title"""
        # Convert to snake_case and add extension
        file_name = title.lower().replace(" ", "_").replace("-", "_")
        # Remove special characters
        file_name = "".join(c for c in file_name if c.isalnum() or c == "_")
        ext = ".spec.ts" if self.language == "typescript" else ".spec.js"
        return f"{file_name}{ext}"
    
    def _generate_playwright_code(self, scenario: TestScenario, requirement: RequirementData) -> str:
        """
        Generate Playwright test code for a scenario.
        
        TODO: Replace with LLM-based generation
        """
        # Template for TypeScript Playwright test
        template = f'''import {{ test, expect }} from '@playwright/test';

test.describe('{requirement.title}', () => {{
  test('{scenario.title}', async ({{ page }}) => {{
    // {scenario.description}
    
'''
        
        # Add preconditions as comments
        if scenario.preconditions:
            template += "    // Preconditions:\n"
            for precondition in scenario.preconditions:
                template += f"    // - {precondition}\n"
            template += "\n"
        
        # Generate test steps
        for i, step in enumerate(scenario.steps):
            template += f"    // Step {i+1}: {step}\n"
            
            # Generate code based on step content
            if "navigate" in step.lower():
                template += "    await page.goto('https://example.com/login');\n"
            elif "enter" in step.lower() and "username" in step.lower():
                template += "    await page.fill('[data-testid=\"username-input\"]', 'testuser');\n"
            elif "enter" in step.lower() and "password" in step.lower():
                template += "    await page.fill('[data-testid=\"password-input\"]', 'password123');\n"
            elif "click" in step.lower() and "login" in step.lower():
                template += "    await page.click('[data-testid=\"login-button\"]');\n"
            elif "wait" in step.lower() and "mfa" in step.lower():
                template += "    await page.waitForSelector('[data-testid=\"mfa-input\"]', { timeout: 5000 });\n"
            elif "enter" in step.lower() and "mfa" in step.lower():
                template += "    await page.fill('[data-testid=\"mfa-input\"]', '123456');\n"
            elif "click" in step.lower() and "submit" in step.lower():
                template += "    await page.click('[data-testid=\"submit-mfa-button\"]');\n"
            
            template += "\n"
        
        # Add assertions for expected results
        template += "    // Assertions\n"
        for result in scenario.expected_results:
            if "redirect" in result.lower() and "dashboard" in result.lower():
                template += "    await expect(page).toHaveURL(/.*dashboard/);\n"
            elif "error" in result.lower():
                template += "    await expect(page.locator('[data-testid=\"error-message\"]')).toBeVisible();\n"
            elif "session" in result.lower():
                template += "    // Verify session cookie or token exists\n"
                template += "    const cookies = await page.context().cookies();\n"
                template += "    expect(cookies.some(c => c.name === 'session')).toBeTruthy();\n"
        
        template += "  });\n});\n"
        
        return template
    
    def generate_test_suite(self, requirement: RequirementData) -> List[GeneratedTestCase]:
        """
        Generate complete test suite for a requirement.
        
        Args:
            requirement: Requirement with test scenarios
        
        Returns:
            List of generated test cases
        """
        test_cases = []
        
        for scenario in requirement.test_scenarios:
            test_case = self.generate_test_case(scenario, requirement)
            test_cases.append(test_case)
        
        return test_cases
    
    def apply_best_practices(self, test_case: GeneratedTestCase) -> GeneratedTestCase:
        """
        Apply best practices and improvements to generated test.
        
        Args:
            test_case: Original test case
        
        Returns:
            Improved test case
        """
        # TODO: Use LLM to apply best practices:
        # - Add proper error handling
        # - Use Page Object Model if applicable
        # - Add retry logic for flaky elements
        # - Improve selectors (prefer data-testid over CSS)
        # - Add screenshots on failure
        # - Add proper timeouts and waits
        
        return test_case


def case_generation_agent(
    requirement: RequirementData,
    language: str = "typescript",
    model: str = "openai:gpt-4-mini"
) -> List[GeneratedTestCase]:
    """
    Convenience function to generate test cases.
    
    Args:
        requirement: Requirement data with scenarios
        language: Target language
        model: AI model to use
    
    Returns:
        List of generated test cases
    """
    agent = CaseGenerationAgent(language=language, model=model)
    test_cases = agent.generate_test_suite(requirement)
    
    # Apply best practices to each test
    improved_cases = [agent.apply_best_practices(tc) for tc in test_cases]
    
    return improved_cases


if __name__ == "__main__":
    # Example usage
    from src.agents.requirement import requirement_agent
    
    # Get requirement
    requirement = requirement_agent("PROJ-123")
    
    # Generate test cases
    test_cases = case_generation_agent(requirement)
    
    print(f"\n🧪 Generated {len(test_cases)} test cases:\n")
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"{i}. {test_case.file_name}")
        print(f"   Test: {test_case.test_name}")
        print(f"   Lines of code: {len(test_case.code.splitlines())}")
        print(f"\n{'-'*80}\n")
        print(test_case.code)
        print(f"\n{'-'*80}\n")

