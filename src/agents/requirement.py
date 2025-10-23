"""
Requirement Agent - Fetches and analyzes requirements from Jira

This agent is responsible for:
1. Connecting to Jira API
2. Fetching requirement details
3. Parsing acceptance criteria and user stories
4. Extracting UI interaction points and test scenarios
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class UIInteractionPoint:
    """Represents a single UI interaction point that needs testing"""
    element: str  # e.g., "login button", "username input"
    action: str  # e.g., "click", "type", "hover"
    expected_result: str
    priority: str  # "high", "medium", "low"


@dataclass
class TestScenario:
    """Represents a test scenario extracted from requirements"""
    title: str
    description: str
    preconditions: List[str]
    steps: List[str]
    expected_results: List[str]
    interactions: List[UIInteractionPoint]
    priority: str
    tags: List[str]


@dataclass
class RequirementData:
    """Structured requirement data"""
    issue_key: str
    title: str
    description: str
    acceptance_criteria: List[str]
    user_stories: List[str]
    test_scenarios: List[TestScenario]
    ui_components: List[str]
    created_at: datetime
    updated_at: datetime
    status: str
    priority: str


class RequirementAgent:
    """
    Agent for fetching and analyzing requirements from Jira.
    """
    
    def __init__(self, jira_url: str, api_token: str, project_key: str):
        """
        Initialize Requirement Agent.
        
        Args:
            jira_url: Jira instance URL
            api_token: API token for authentication
            project_key: Jira project key
        """
        self.jira_url = jira_url
        self.api_token = api_token
        self.project_key = project_key
    
    def fetch_requirement(self, issue_key: str) -> RequirementData:
        """
        Fetch requirement from Jira and parse into structured format.
        
        Args:
            issue_key: Jira issue key (e.g., "PROJ-123")
        
        Returns:
            Structured requirement data
        """
        # TODO: Implement actual Jira API call
        # For now, return mock data
        
        return RequirementData(
            issue_key=issue_key,
            title="User Login with Multi-Factor Authentication",
            description="""
            As a user, I want to login to the application with multi-factor authentication
            so that my account is secure from unauthorized access.
            """,
            acceptance_criteria=[
                "User can enter username and password",
                "System validates credentials",
                "User receives MFA code via email or SMS",
                "User enters MFA code",
                "System validates MFA code",
                "User is redirected to dashboard on success",
                "Appropriate error messages shown for invalid credentials"
            ],
            user_stories=[
                "User navigates to login page",
                "User enters valid credentials",
                "User receives MFA code",
                "User enters valid MFA code",
                "User is logged in successfully"
            ],
            test_scenarios=[],  # Will be populated by extract_scenarios
            ui_components=["username_input", "password_input", "login_button", 
                          "mfa_input", "submit_mfa_button", "error_message"],
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="In Progress",
            priority="High"
        )
    
    def extract_ui_interactions(self, requirement: RequirementData) -> List[UIInteractionPoint]:
        """
        Extract UI interaction points from requirement data.
        
        Args:
            requirement: Requirement data
        
        Returns:
            List of UI interaction points
        """
        # TODO: Use LLM to intelligently extract interactions
        # For now, return example interactions
        
        interactions = [
            UIInteractionPoint(
                element="username input field",
                action="type",
                expected_result="Username is entered and visible",
                priority="high"
            ),
            UIInteractionPoint(
                element="password input field",
                action="type",
                expected_result="Password is masked and entered",
                priority="high"
            ),
            UIInteractionPoint(
                element="login button",
                action="click",
                expected_result="Credentials are submitted and validated",
                priority="high"
            ),
            UIInteractionPoint(
                element="MFA code input",
                action="type",
                expected_result="MFA code is entered",
                priority="high"
            ),
            UIInteractionPoint(
                element="submit MFA button",
                action="click",
                expected_result="User is redirected to dashboard",
                priority="high"
            ),
            UIInteractionPoint(
                element="error message",
                action="verify visible",
                expected_result="Error message displays for invalid credentials",
                priority="medium"
            )
        ]
        
        return interactions
    
    def extract_test_scenarios(self, requirement: RequirementData) -> List[TestScenario]:
        """
        Extract test scenarios from requirement data.
        
        Args:
            requirement: Requirement data
        
        Returns:
            List of test scenarios
        """
        interactions = self.extract_ui_interactions(requirement)
        
        # TODO: Use LLM to generate comprehensive scenarios
        scenarios = [
            TestScenario(
                title="Successful login with valid credentials and MFA",
                description="User logs in successfully with valid credentials and MFA code",
                preconditions=["User account exists", "User is not logged in"],
                steps=[
                    "Navigate to login page",
                    "Enter valid username",
                    "Enter valid password",
                    "Click login button",
                    "Wait for MFA code input to appear",
                    "Enter valid MFA code",
                    "Click submit MFA button"
                ],
                expected_results=[
                    "MFA input appears after valid credentials",
                    "User is redirected to dashboard",
                    "User session is established"
                ],
                interactions=interactions[:5],
                priority="high",
                tags=["login", "mfa", "happy-path"]
            ),
            TestScenario(
                title="Login fails with invalid credentials",
                description="System shows error for invalid username or password",
                preconditions=["User is not logged in"],
                steps=[
                    "Navigate to login page",
                    "Enter invalid username",
                    "Enter invalid password",
                    "Click login button"
                ],
                expected_results=[
                    "Error message is displayed",
                    "User remains on login page",
                    "No MFA prompt is shown"
                ],
                interactions=[interactions[0], interactions[1], interactions[2], interactions[5]],
                priority="high",
                tags=["login", "error-handling", "negative-test"]
            ),
            TestScenario(
                title="Login fails with invalid MFA code",
                description="System shows error for invalid MFA code",
                preconditions=["User has valid credentials"],
                steps=[
                    "Navigate to login page",
                    "Enter valid username and password",
                    "Click login button",
                    "Enter invalid MFA code",
                    "Click submit MFA button"
                ],
                expected_results=[
                    "Error message is displayed",
                    "User can retry MFA code entry",
                    "User is not logged in"
                ],
                interactions=[interactions[0], interactions[1], interactions[2], 
                            interactions[3], interactions[4], interactions[5]],
                priority="high",
                tags=["login", "mfa", "error-handling"]
            )
        ]
        
        return scenarios
    
    def analyze_requirement(self, issue_key: str) -> RequirementData:
        """
        Main method to fetch and analyze a requirement.
        
        Args:
            issue_key: Jira issue key
        
        Returns:
            Complete requirement data with extracted scenarios
        """
        # Fetch from Jira
        requirement = self.fetch_requirement(issue_key)
        
        # Extract test scenarios
        scenarios = self.extract_test_scenarios(requirement)
        requirement.test_scenarios = scenarios
        
        return requirement


def requirement_agent(issue_key: str, jira_config: Optional[Dict] = None) -> RequirementData:
    """
    Convenience function to run requirement analysis.
    
    Args:
        issue_key: Jira issue key
        jira_config: Optional Jira configuration dict
    
    Returns:
        Analyzed requirement data
    """
    if jira_config is None:
        # TODO: Load from environment or config file
        jira_config = {
            "url": "https://your-company.atlassian.net",
            "api_token": "your-api-token",
            "project_key": "PROJ"
        }
    
    agent = RequirementAgent(
        jira_url=jira_config["url"],
        api_token=jira_config["api_token"],
        project_key=jira_config["project_key"]
    )
    
    return agent.analyze_requirement(issue_key)


if __name__ == "__main__":
    # Example usage
    requirement = requirement_agent("PROJ-123")
    
    print(f"\n📋 Requirement: {requirement.issue_key}")
    print(f"📌 Title: {requirement.title}")
    print(f"\n🎯 Test Scenarios ({len(requirement.test_scenarios)}):")
    
    for i, scenario in enumerate(requirement.test_scenarios, 1):
        print(f"\n{i}. {scenario.title}")
        print(f"   Priority: {scenario.priority}")
        print(f"   Tags: {', '.join(scenario.tags)}")
        print(f"   Interactions: {len(scenario.interactions)}")

