"""
Planner Agent - Orchestrates the test case generation workflow

This agent creates a step-by-step execution plan for generating UI test cases
from requirements, coordinating all other agents in the system.
"""

from typing import List


def planner_agent(topic: str, model: str = "openai:gpt-4-mini") -> List[str]:
    """
    Generate a step-by-step plan for UI test case generation.
    
    Args:
        topic: The requirement topic or Jira issue key to generate tests for
        model: AI model to use for planning (e.g., "openai:gpt-4-mini")
    
    Returns:
        List of execution steps as strings
    
    Example:
        >>> plan = planner_agent("PROJ-123: User login with MFA")
        >>> print(plan)
        [
            "Fetch requirement details from Jira for PROJ-123",
            "Analyze acceptance criteria and extract UI interaction points",
            ...
        ]
    """
    
    user_prompt = f"""
You are a test case generation planning agent responsible for creating a comprehensive plan 
to generate frontend UI test cases using multiple intelligent agents.

🧠 Available agents:
- **Requirement Agent**: Fetches requirement details from Jira API, parses acceptance criteria, 
  extracts UI interaction points and test scenarios
- **Case Generation Agent**: Generates Playwright test cases based on requirements, applies 
  best practices and design patterns
- **Reflection Agent**: Self-critiques generated tests, identifies missing scenarios, 
  improves test quality through iterative refinement
- **Execution Agent**: Runs generated Playwright tests via MCP integration, collects execution 
  results and logs
- **Coverage Agent**: Analyzes code and UI coverage, identifies gaps, triggers regeneration 
  if coverage is below threshold

🎯 Your job is to create a clear, step-by-step plan **as a valid Python list**, where each 
step is a string that can be executed by one of the above agents.

Requirements:
✅ Each step should be atomic and executable by a specific agent
✅ Steps should follow logical workflow: Requirement → Generation → Reflection → Execution → Coverage
✅ Include coverage-driven iteration (regenerate if coverage < threshold)
✅ Include reflection loops for quality improvement
✅ DO NOT include setup tasks like "install packages", "create folders"
✅ DO assume all tools and APIs are available
✅ The final step should generate a comprehensive test report
✅ Return ONLY the Python list, no explanation text

Topic: "{topic}"
"""

    # TODO: Replace with actual LLM call
    # For now, return a template plan
    plan = [
        f"Fetch requirement details from Jira for topic: {topic}",
        "Parse acceptance criteria and user stories",
        "Extract UI interaction points and user workflows",
        "Identify test scenarios including edge cases and error handling",
        "Generate initial Playwright test cases covering main scenarios",
        "Apply test design patterns and best practices",
        "Reflect on test case quality and completeness",
        "Identify missing test scenarios from reflection feedback",
        "Enhance test cases with improved assertions and error handling",
        "Write test files to workspace",
        "Execute tests via MCP Playwright integration",
        "Collect test execution results and logs",
        "Analyze code coverage and UI interaction coverage",
        "If coverage < threshold: identify untested scenarios and regenerate",
        "If coverage >= threshold: finalize test suite",
        "Generate comprehensive test report with coverage metrics",
        "Output final test suite and execution summary"
    ]
    
    return plan


def validate_plan(plan: List[str]) -> bool:
    """
    Validate that the generated plan meets quality criteria.
    
    Args:
        plan: List of execution steps
    
    Returns:
        True if plan is valid, False otherwise
    """
    if not plan or len(plan) < 5:
        return False
    
    # Check for key workflow stages
    plan_text = " ".join(plan).lower()
    required_stages = ["requirement", "generate", "reflect", "execute", "coverage"]
    
    return all(stage in plan_text for stage in required_stages)


def print_plan(plan: List[str]) -> None:
    """
    Pretty print the execution plan.
    
    Args:
        plan: List of execution steps
    """
    print("\n" + "="*80)
    print("🎯 UI Test Case Generation Plan")
    print("="*80 + "\n")
    
    for i, step in enumerate(plan, 1):
        print(f"{i:2d}. {step}")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    # Example usage
    topic = "PROJ-123: User login flow with multi-factor authentication"
    plan = planner_agent(topic)
    print_plan(plan)
    
    if validate_plan(plan):
        print("✅ Plan is valid and ready for execution\n")
    else:
        print("❌ Plan validation failed\n")

