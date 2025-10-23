# Case Maker - AI-Driven Frontend UI Test Case Generator

An intelligent test case generation system for frontend UI testing using Agentic AI with reflection and coverage-driven optimization.

## 🚀 Features

- **Requirement-Driven Generation**: Auto-generate UI test cases from Jira requirements
- **Reflection-Based Optimization**: Self-improving test case quality through reflection loops
- **MCP + Playwright Integration**: Execute tests via Model Context Protocol with Playwright
- **Coverage-Driven Iteration**: Automatically regenerate cases until coverage targets are met
- **Multi-Agent Collaboration**: Specialized agents for requirements, generation, execution, and evaluation

## 🏗️ Architecture

### Agent Workflow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Planner Agent (Entry Point)                     │
│  - Analyze requirement topic                                            │
│  - Generate step-by-step test generation plan                           │
│  - Coordinate agent workflow                                            │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Stage 1: Requirement Analysis                                          │
│  ┌───────────────────────────────────────────────────────────────┐      │
│  │  Requirement Agent                                            │      │
│  │  - Fetch requirement from Jira API                            │      │
│  │  - Parse acceptance criteria and user stories                 │      │
│  │  - Extract UI interaction points                              │      │
│  │  - Identify test scenarios and edge cases                     │      │
│  └───────────────────────────────────────────────────────────────┘      │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Stage 2: Test Case Generation (with Reflection Loop)                   │
│  ┌───────────────────────────────────────────────────────────────┐      │
│  │  Case Generation Agent                                        │      │
│  │  - Generate Playwright test cases based on requirements       │      │
│  │  - Apply best practices and patterns                          │      │
│  │  - Include assertions, waits, and error handling              │      │
│  └───────────────────────┬───────────────────────────────────────┘      │
│                          │                                              │
│                          ▼                                              │
│  ┌───────────────────────────────────────────────────────────────┐      │
│  │  Reflection Agent                                             │      │
│  │  - Self-critique test quality                                 │      │
│  │  - Check for missing scenarios                                │      │
│  │  - Improve test robustness and maintainability                │      │
│  │  - Iterate until quality threshold met                        │      │
│  └───────────────────────────────────────────────────────────────┘      │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Stage 3: Test Execution                                                │
│  ┌───────────────────────────────────────────────────────────────┐      │
│  │  Execution Agent (MCP + Playwright)                           │      │
│  │  - Write test files to workspace                              │      │
│  │  - Execute tests via MCP Playwright integration               │      │
│  │  - Collect execution results and logs                         │      │
│  │  - Generate test run report                                   │      │
│  └───────────────────────────────────────────────────────────────┘      │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Stage 4: Coverage Evaluation (Feedback Loop)                           │
│  ┌───────────────────────────────────────────────────────────────┐      │
│  │  Coverage Agent                                               │      │
│  │  - Collect code coverage metrics                              │      │
│  │  - Analyze UI interaction coverage                            │      │
│  │  - Identify untested scenarios                                │      │
│  │  - If coverage < threshold: trigger regeneration              │      │
│  │  - Else: finalize and report                                  │      │
│  └───────────────────────────────────────────────────────────────┘      │
└──────────────────────────┬──────────────────────────────────────────────┘
                           │
                           ▼ (If coverage insufficient)
                    Back to Stage 2
```

### Agent Details

| Agent                    | Responsibility                                | Input                          | Output                              | Key Capabilities                                   |
| ------------------------ | --------------------------------------------- | ------------------------------ | ----------------------------------- | -------------------------------------------------- |
| **Planner Agent**        | Orchestrate workflow and generate plan        | Requirement topic/ID           | Step-by-step execution plan         | 🧠 Task decomposition, workflow coordination       |
| **Requirement Agent**    | Fetch and analyze requirements                | Jira issue key/query           | Structured requirement data         | 🔗 Jira API, requirement parsing, scenario extract |
| **Case Generation Agent** | Generate Playwright test cases                | Requirement data               | Test code (TypeScript/JavaScript)   | 🤖 LLM-powered generation, pattern application     |
| **Reflection Agent**     | Self-critique and optimize test quality       | Generated test cases           | Improved test cases + feedback      | 🔍 Quality analysis, self-improvement loop         |
| **Execution Agent**      | Execute tests via MCP + Playwright            | Test cases                     | Execution results, logs             | ⚡ MCP integration, Playwright runner              |
| **Coverage Agent**       | Evaluate coverage and trigger regeneration    | Execution results, coverage    | Coverage report, regenerate signal  | 📊 Coverage analysis, gap identification           |

## 📋 Prerequisites

- Python 3.12+
- Node.js 18+ (for Playwright)
- Jira API access
- AI provider API key (OpenAI/Anthropic/Google)
- MCP server with Playwright support

## 🛠️ Installation

```bash
# Clone repository
git clone <repository-url>
cd case_maker

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright
npm install -g playwright
playwright install
```

## 🚀 Usage

### Command Line

```bash
# Generate test cases from Jira requirement
python -m src.main --jira-key "PROJ-123"

# Generate with custom coverage threshold
python -m src.main --jira-key "PROJ-123" --coverage-threshold 80

# Use specific AI model
python -m src.main --jira-key "PROJ-123" --model "openai:gpt-4"
```

### Programmatic API

```python
from src.agents.planner import planner_agent

# Define requirement topic
topic = "User login flow with MFA support"

# Generate execution plan
plan = planner_agent(topic, model="openai:gpt-4-mini")

# Execute workflow
from src.coordination.workflow import execute_workflow
results = execute_workflow(plan)
```

## 📊 Configuration

Edit `config/config.yaml`:

```yaml
jira:
  url: "https://your-company.atlassian.net"
  api_token_env: "JIRA_API_TOKEN"
  project_key: "PROJ"

coverage:
  threshold: 75  # Minimum coverage percentage
  max_iterations: 3  # Max regeneration attempts

playwright:
  browser: "chromium"
  headless: true
  timeout: 30000

ai:
  default_model: "openai:gpt-4-mini"
  temperature: 0.7
```

## 📁 Project Structure

```
case_maker/
├── src/
│   ├── agents/
│   │   ├── planner.py              # Planner Agent
│   │   ├── requirement.py          # Requirement Agent
│   │   ├── case_generation.py      # Case Generation Agent
│   │   ├── reflection.py           # Reflection Agent
│   │   ├── execution.py            # Execution Agent (MCP)
│   │   └── coverage.py             # Coverage Agent
│   ├── coordination/
│   │   └── workflow.py             # Workflow orchestrator
│   ├── models/
│   │   ├── requirement.py          # Requirement data models
│   │   └── test_case.py            # Test case data models
│   ├── tools/
│   │   ├── jira_client.py          # Jira API wrapper
│   │   ├── mcp_client.py           # MCP client
│   │   └── coverage_analyzer.py    # Coverage analysis
│   └── config/
│       └── settings.py             # Configuration management
├── tests/
│   └── generated/                  # Auto-generated test cases
├── config/
│   └── config.yaml                 # Main configuration
├── examples/
│   └── sample_workflow.py          # Example usage
├── requirements.txt                # Python dependencies
└── README.md
```

## 🔄 Workflow Example

```python
# 1. Planner generates plan
plan = [
    "Fetch requirement details from Jira for PROJ-123",
    "Analyze user stories and acceptance criteria",
    "Generate initial Playwright test cases",
    "Reflect on test quality and completeness",
    "Execute tests via MCP Playwright integration",
    "Collect coverage metrics",
    "If coverage < 75%, regenerate missing scenarios",
    "Generate final test report"
]

# 2. Workflow executor runs each step
for step in plan:
    execute_step(step)

# 3. Output: Complete test suite with coverage report
```

## 📈 Coverage-Driven Iteration

```
Initial Generation (Coverage: 45%)
         ↓
    Reflection
         ↓
Iteration 1 (Coverage: 68%)
         ↓
    Reflection
         ↓
Iteration 2 (Coverage: 82%) ✓ Meets threshold
         ↓
    Finalize
```

## 🤝 Contributing

Contributions welcome! Please submit issues or pull requests.

## 📄 License

MIT License

