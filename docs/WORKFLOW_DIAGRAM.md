# Workflow Diagram

## Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│                           USER INPUT                                         │
│                     Jira Issue Key: PROJ-123                                │
│                                                                             │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│                         WORKFLOW ORCHESTRATOR                                │
│                  (Coordinates all Agents, manages state)                    │
│                                                                             │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
         ┌───────────────────────────────────────────────────┐
         │                                                   │
         │              STAGE 1: PLANNING                    │
         │                                                   │
         │  ┌─────────────────────────────────────────┐     │
         │  │     Planner Agent                       │     │
         │  │                                         │     │
         │  │  Input:  Jira Issue Key                │     │
         │  │  Output: Step-by-step Plan             │     │
         │  │                                         │     │
         │  │  Generated Plan:                       │     │
         │  │  1. Fetch requirement from Jira        │     │
         │  │  2. Parse acceptance criteria          │     │
         │  │  3. Generate test cases                │     │
         │  │  4. Reflect and improve                │     │
         │  │  5. Execute tests                      │     │
         │  │  6. Evaluate coverage                  │     │
         │  │  7. If needed, regenerate              │     │
         │  └─────────────────────────────────────────┘     │
         │                                                   │
         └───────────────────────┬───────────────────────────┘
                                 │
                                 ▼
         ┌───────────────────────────────────────────────────┐
         │                                                   │
         │        STAGE 2: REQUIREMENT ANALYSIS              │
         │                                                   │
         │  ┌─────────────────────────────────────────┐     │
         │  │     Requirement Agent                   │     │
         │  │                                         │     │
         │  │  Input:  PROJ-123                      │     │
         │  │  Output: RequirementData               │     │
         │  │                                         │     │
         │  │  Actions:                              │     │
         │  │  ✓ Call Jira REST API                 │     │
         │  │  ✓ Parse acceptance criteria          │     │
         │  │  ✓ Extract UI interaction points      │     │
         │  │  ✓ Identify test scenarios            │     │
         │  │                                         │     │
         │  │  Output Data:                          │     │
         │  │  - 3 Test Scenarios                   │     │
         │  │  - 6 UI Interaction Points            │     │
         │  │  - 7 Acceptance Criteria              │     │
         │  └─────────────────────────────────────────┘     │
         │                                                   │
         └───────────────────────┬───────────────────────────┘
                                 │
                                 ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                                                                            │
│              STAGE 3: GENERATION + REFLECTION LOOP                         │
│                      (Iterative until quality threshold)                   │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐    │
│  │                                                                  │    │
│  │    ITERATION 1                                                   │    │
│  │                                                                  │    │
│  │  ┌────────────────────────────────────────────────────────┐     │    │
│  │  │  Case Generation Agent                                 │     │    │
│  │  │                                                        │     │    │
│  │  │  Input:  RequirementData                             │     │    │
│  │  │  Output: List[GeneratedTestCase]                    │     │    │
│  │  │                                                        │     │    │
│  │  │  Generated:                                           │     │    │
│  │  │  1. successful_login.spec.ts                         │     │    │
│  │  │  2. invalid_credentials.spec.ts                      │     │    │
│  │  │  3. invalid_mfa.spec.ts                              │     │    │
│  │  │                                                        │     │    │
│  │  │  Quality: 65/100 (Below Threshold)                   │     │    │
│  │  └────────────────────────────────────────────────────────┘     │    │
│  │                           ↓                                      │    │
│  │  ┌────────────────────────────────────────────────────────┐     │    │
│  │  │  Reflection Agent                                      │     │    │
│  │  │                                                        │     │    │
│  │  │  Input:  Initial Test Cases                          │     │    │
│  │  │  Output: Improved Test Cases + Feedback              │     │    │
│  │  │                                                        │     │    │
│  │  │  Issues Found:                                        │     │    │
│  │  │  ✗ Missing explicit waits                            │     │    │
│  │  │  ✗ Using fragile CSS selectors                       │     │    │
│  │  │  ✗ No screenshot on failure                          │     │    │
│  │  │                                                        │     │    │
│  │  │  Improvements Applied:                                │     │    │
│  │  │  ✓ Added waitForSelector                             │     │    │
│  │  │  ✓ Changed to data-testid                            │     │    │
│  │  │  ✓ Added afterEach screenshot hook                   │     │    │
│  │  │                                                        │     │    │
│  │  │  Quality: 82/100 ✓ (Meets Threshold)                 │     │    │
│  │  └────────────────────────────────────────────────────────┘     │    │
│  │                                                                  │    │
│  └──────────────────────────────────────────────────────────────────┘    │
│                                                                            │
└────────────────────────────────┬───────────────────────────────────────────┘
                                 │
                                 ▼
         ┌───────────────────────────────────────────────────┐
         │                                                   │
         │           STAGE 4: TEST EXECUTION                 │
         │                                                   │
         │  ┌─────────────────────────────────────────┐     │
         │  │     Execution Agent                     │     │
         │  │                                         │     │
         │  │  Input:  Improved Test Cases           │     │
         │  │  Output: TestSuiteResult               │     │
         │  │                                         │     │
         │  │  Actions:                              │     │
         │  │  1. Write tests to disk                │     │
         │  │     → tests/generated/*.spec.ts        │     │
         │  │  2. Execute via MCP + Playwright       │     │
         │  │  3. Collect results                    │     │
         │  │  4. Generate reports                   │     │
         │  │                                         │     │
         │  │  Results:                              │     │
         │  │  ✓ Passed:  2/3 (66.7%)               │     │
         │  │  ✗ Failed:  1/3                       │     │
         │  │  ⏱ Duration: 8.5s                     │     │
         │  └─────────────────────────────────────────┘     │
         │                                                   │
         └───────────────────────┬───────────────────────────┘
                                 │
                                 ▼
         ┌───────────────────────────────────────────────────┐
         │                                                   │
         │        STAGE 5: COVERAGE EVALUATION               │
         │                                                   │
         │  ┌─────────────────────────────────────────┐     │
         │  │     Coverage Agent                      │     │
         │  │                                         │     │
         │  │  Input:  TestSuiteResult +             │     │
         │  │          RequirementData +             │     │
         │  │          Test Cases                    │     │
         │  │  Output: CoverageAnalysisResult        │     │
         │  │                                         │     │
         │  │  Coverage Metrics:                     │     │
         │  │  📊 Code Coverage:     68.5%           │     │
         │  │  🖱️  UI Coverage:       75.0%           │     │
         │  │  🎯 Scenario Coverage: 66.7%           │     │
         │  │                                         │     │
         │  │  Overall: 69.8% ✗ (Below 75%)          │     │
         │  │                                         │     │
         │  │  Gaps Identified:                      │     │
         │  │  - Missing edge case: empty input      │     │
         │  │  - Missing: password visibility toggle │     │
         │  │  - Missing: rate limiting test         │     │
         │  └─────────────────────────────────────────┘     │
         │                                                   │
         └───────────────────────┬───────────────────────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │ Coverage < Threshold?  │
                    └────────┬───────┬───────┘
                             │       │
                         Yes │       │ No
                             │       │
                             ▼       ▼
              ┌──────────────────┐  ┌──────────────────┐
              │  REGENERATE      │  │  FINALIZE        │
              │ (Back to Stage 3)│  │                  │
              │                  │  │  Output:         │
              │  Iteration 2     │  │  - Test Files    │
              │  with coverage   │  │  - Reports       │
              │  gaps as guide   │  │  - Coverage Data │
              └──────────────────┘  └──────────────────┘
```

## Data Flow Details

### 1. RequirementData Flow

```
Jira API Response
       ↓
RequirementAgent.fetch_requirement()
       ↓
{
  "issue_key": "PROJ-123",
  "title": "User login with MFA",
  "acceptance_criteria": [...],
  "user_stories": [...]
}
       ↓
RequirementAgent.extract_test_scenarios()
       ↓
RequirementData {
  test_scenarios: [
    TestScenario("Successful login", ...),
    TestScenario("Invalid credentials", ...),
    TestScenario("Invalid MFA", ...)
  ],
  ui_components: [...],
  ...
}
       ↓
CaseGenerationAgent
```

### 2. Test Case Generation Flow

```
RequirementData
       ↓
CaseGenerationAgent.generate_test_suite()
       ↓
For each TestScenario:
  - Generate Playwright code
  - Apply best practices
  - Add assertions, waits
       ↓
List[GeneratedTestCase] {
  GeneratedTestCase {
    file_name: "successful_login.spec.ts",
    code: "import { test, expect }...",
    scenario: TestScenario(...)
  },
  ...
}
       ↓
ReflectionAgent
```

### 3. Reflection Loop

```
Initial Test Cases (Quality: 65)
       ↓
ReflectionAgent.analyze_test_quality()
       ↓
ReflectionFeedback {
  issues: ["Missing waits", "Fragile selectors"],
  suggestions: ["Add data-testid", "Add screenshots"]
}
       ↓
ReflectionAgent.improve_test_case()
       ↓
Improved Test Cases (Quality: 82)
       ↓
If quality >= threshold:
  → ExecutionAgent
Else:
  → ReflectionAgent (next iteration)
```

### 4. Execution and Coverage Loop

```
Improved Test Cases
       ↓
ExecutionAgent.write_test_files()
       ↓
tests/generated/*.spec.ts
       ↓
ExecutionAgent.execute_via_mcp()
       ↓
TestSuiteResult {
  passed: 2,
  failed: 1,
  duration_ms: 8500
}
       ↓
CoverageAgent.collect_coverage()
       ↓
CoverageMetrics {
  code_coverage: 68.5%,
  ui_coverage: 75.0%,
  scenario_coverage: 66.7%
}
       ↓
CoverageAgent.identify_coverage_gaps()
       ↓
If coverage >= threshold:
  → Finalize and Output
Else:
  → CaseGenerationAgent (with gaps as context)
```

## Sequence Diagram

```
User          Orchestrator    Planner    Requirement    Generation    Reflection    Execution    Coverage
 |                |              |            |              |              |             |            |
 |---PROJ-123---->|              |            |              |              |             |            |
 |                |---topic----->|            |              |              |             |            |
 |                |<----plan-----|            |              |              |             |            |
 |                |                           |              |              |             |            |
 |                |--------issue_key--------->|              |              |             |            |
 |                |<---RequirementData--------|              |              |             |            |
 |                |                                          |              |             |            |
 |                |-------------RequirementData------------->|              |             |            |
 |                |<----------test_cases--------------------|              |             |            |
 |                |                                                         |             |            |
 |                |-------------------test_cases------------------------>|             |            |
 |                |<--------------improved_tests---------------------------|             |            |
 |                |                                                                      |            |
 |                |--------------------------improved_tests---------------------------->|            |
 |                |<---------------------execution_result-----------------------------|            |
 |                |                                                                                  |
 |                |------------------execution_result + requirement + tests---------------------->|
 |                |<----------------------------coverage_analysis---------------------------------|
 |                |                                                                                  |
 |                |---[Check Coverage Threshold]                                                    |
 |                |   If < threshold: Loop back to Generation with gaps                            |
 |                |   If >= threshold: Finalize                                                    |
 |                |                                                                                  |
 |<---Result------|                                                                                  |
 |                |                                                                                  |
```

## State Machine

```
┌─────────────┐
│ INITIALIZED │
└──────┬──────┘
       │
       │ start_workflow()
       │
       ▼
┌─────────────┐
│  PLANNING   │
└──────┬──────┘
       │
       │ plan_generated
       │
       ▼
┌────────────────────┐
│ ANALYZING_REQUIREMENT│
└──────┬─────────────┘
       │
       │ requirement_analyzed
       │
       ▼
┌──────────────────┐
│ GENERATING_TESTS │◄─────────────┐
└──────┬───────────┘              │
       │                          │
       │ tests_generated          │
       │                          │
       ▼                          │
┌──────────────┐                  │
│  REFLECTING  │                  │
└──────┬───────┘                  │
       │                          │
       │ quality_checked          │
       │                          │
       ▼                          │
┌──────────────┐                  │
│  EXECUTING   │                  │
└──────┬───────┘                  │
       │                          │
       │ execution_complete       │
       │                          │
       ▼                          │
┌─────────────────┐               │
│ EVALUATING_COV  │               │
└──────┬──────────┘               │
       │                          │
       │ coverage_evaluated       │
       │                          │
       ▼                          │
┌──────────────┐                  │
│ COVERAGE_OK? │                  │
└──┬───────┬───┘                  │
   │       │                      │
   No      Yes                    │
   │       │                      │
   │       ▼                      │
   │  ┌─────────┐                 │
   │  │COMPLETED│                 │
   │  └─────────┘                 │
   │                              │
   └─────regenerate───────────────┘
```

## Iteration Example

### First Iteration

```
Generation → Quality: 65/100 ✗
Reflection → Quality: 82/100 ✓
Execution  → Pass Rate: 66.7%
Coverage   → 69.8% ✗ (Below 75%)

Decision: Regenerate with gaps
```

### Second Iteration (with gaps)

```
Generation → Added 2 tests for gaps
            Total: 5 tests
            Quality: 78/100 ✓
Reflection → Quality: 88/100 ✓
Execution  → Pass Rate: 80.0%
Coverage   → 78.2% ✓ (Meets 75%)

Decision: Finalize
```

## Performance Timeline

```
Time (seconds)
0────────5────────10───────15───────20───────25───────30
│        │         │         │         │         │        │
Planning──┐
          └──Requirement─┐
                         └──Generation───┐
                                         └──Reflection─┐
                                                       └──Execution────┐
                                                                       └──Coverage┐
                                                                                  └──Complete

Total: ~30 seconds for single iteration
```

## Error Handling Flow

```
Any Agent
    │
    ▼
Try Execute
    │
    ├─Success────→ Continue to Next Stage
    │
    └─Exception
         │
         ▼
    Retry Logic
         │
         ├─Retry Count < Max────→ Retry with Backoff
         │                              │
         │                              └──→ Back to Try Execute
         │
         └─Retry Exhausted
                │
                ▼
           Fallback Strategy
                │
                ├─Fallback Available────→ Use Fallback Agent
                │
                └─No Fallback────→ Graceful Degradation
                                        │
                                        └──→ Return Partial Result
```

---

This workflow diagram illustrates the complete execution flow of Case Maker, showing every stage and decision point from user input to final output.

