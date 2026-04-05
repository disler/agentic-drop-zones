# Agentic Drop Zone - Developer Guide

## Build/Run Commands
- **Run application**: `uv run sfs_agentic_drop_zone.py`
- **Install dependencies**: Dependencies auto-managed by uv script header
- **Test single workflow**: Drop test file into specific zone (e.g., `cp example_input_files/echo.txt agentic_drop_zone/echo_zone/`)
- **Environment setup**: Copy `.env.sample` to `.env` and configure API keys

## Code Style Guidelines
- **Language**: Python 3.11+ with async/await patterns
- **Type hints**: Use Pydantic models with Field descriptions and validation
- **Imports**: Group by standard/third-party/local, use specific imports (from X import Y)
- **Naming**: snake_case for variables/functions, PascalCase for classes, UPPER_CASE for constants
- **Error handling**: Use structured exceptions with Rich console output for user-facing errors
- **Logging**: Use Rich console for all output, structured panels for agent responses
- **File paths**: Use pathlib.Path exclusively, validate existence before operations

## Architecture
- **Single-file script** with uv dependencies in header (PEP 723 style)
- **Watchdog-based** file monitoring with configurable patterns and events
- **Agent-agnostic** design supporting Claude Code, Gemini CLI, Codex CLI
- **Async processing** with event loop integration for real-time streaming
- **YAML configuration** in `drops.yaml` with Pydantic validation

## Testing Strategy
- Test workflows by dropping files into zone directories
- Monitor console output for structured panels and error handling
- Validate agent responses and file archiving behavior

## Terminal Output & Color Coding Guidelines

### Professional Color Scheme
The project uses a clean, professional color palette for optimal readability and visual hierarchy:

#### Color Definitions
```bash
RED='\033[31m'        # Errors only
GREEN='\033[32m'      # Commands and success
YELLOW='\033[33m'     # Parameters and highlights  
CYAN='\033[36m'       # Headers and status
GRAY='\033[90m'       # Secondary text
WHITE='\033[37m'      # Section titles
BOLD='\033[1m'        # Emphasis
RESET='\033[0m'       # Reset
```

#### Professional Output Functions
```bash
print_status() {
    printf "${CYAN}ℹ️  %s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

print_section() {
    printf "${BOLD}${WHITE}%s${RESET}\n" "$1"
}
```

#### Makefile Color Pattern
```makefile
help:
	@printf "\033[1m\033[36mTitle\033[0m\n"           # Bold cyan headers
	@printf "\033[1m\033[37mSection:\033[0m\n"        # Bold white sections
	@printf "  \033[32mcommand\033[0m \033[33m<param>\033[0m - \033[90mdescription\033[0m\n"
```

#### Visual Hierarchy Rules
- **🔵 CYAN**: Main headers, status messages, primary branding
- **⚪ WHITE**: Section titles (bold), structural organization
- **🟢 GREEN**: Commands, success states, actionable items
- **🟡 YELLOW**: Parameters, arguments, highlighted values
- **⚫ GRAY**: Descriptions, secondary information, subdued text
- **🔴 RED**: Errors only (never for warnings or info)

#### Best Practices
- **Consistency**: Use the same color for the same type of content across all scripts
- **Restraint**: Limit to 3-4 colors per interface to avoid "rainbow" effect
- **Hierarchy**: Bold for emphasis, regular weight for content
- **Accessibility**: Ensure sufficient contrast for readability
- **Testing**: Verify colors work in both light and dark terminal themes

## 🚨 NON-NEGOTIABLE ORCHESTRATION WORKFLOW 🚨

### Main Orchestration Agent (🔴 RED)
**MANDATORY**: All feature requests MUST be processed through the orchestration workflow. Direct implementation is FORBIDDEN.

**Workflow**: Analysis → Engineering → Review → Deployment
**Color Coding**: 🔴 Main Orchestrator, 🟡 Backend Module, 🟢 Documentation Module

### Backend Module Orchestration (🟡 YELLOW)
**Path**: `/` (root directory)
**Purpose**: Python-based file monitoring and AI agent orchestration system

#### Required Agent Workflow:
1. **🟡 Backend Analysis Agent**
   - **Input**: Feature requirements in JSON format: `{"feature": "description", "requirements": ["req1", "req2"], "acceptance_criteria": ["criteria1", "criteria2"]}`
   - **Purpose**: Analyze codebase, create implementation plan, identify dependencies
   - **Output**: Implementation plan in JSON: `{"plan": {"tasks": ["task1", "task2"], "dependencies": ["dep1"], "risks": ["risk1"]}, "technical_approach": "approach_description"}`

2. **🟡 Backend Engineer Agent**
   - **Input**: Implementation plan from Analysis Agent
   - **Purpose**: Implement features, write code, create tests, ensure functionality
   - **Output**: Implementation report in JSON: `{"implementation": {"files_modified": ["file1.py"], "tests_created": ["test1.py"], "functionality_verified": true}, "status": "completed|failed", "issues": ["issue1"]}`

3. **🟡 Backend Reviewer Agent**
   - **Input**: Implementation report from Engineer Agent
   - **Purpose**: Code review, integration testing, acceptance validation
   - **Output**: Review report in JSON: `{"review": {"code_quality": "pass|fail", "tests_passing": true, "acceptance_met": true}, "decision": "approve|reject|rework", "feedback": ["feedback1"]}`

### Documentation Module Orchestration (🟢 GREEN)
**Path**: `/ai_docs/`, `/specs/`, `README.md`
**Purpose**: Technical documentation and specifications

#### Required Agent Workflow:
1. **🟢 Documentation Analysis Agent**
   - **Input**: Documentation requirements in JSON format: `{"docs_type": "api|user|technical", "scope": "description", "audience": "target_audience"}`
   - **Purpose**: Analyze documentation needs, identify gaps, plan structure
   - **Output**: Documentation plan in JSON: `{"plan": {"sections": ["section1"], "format": "markdown", "dependencies": ["existing_docs"]}, "structure": "outline"}`

2. **🟢 Documentation Engineer Agent**
   - **Input**: Documentation plan from Analysis Agent
   - **Purpose**: Create/update documentation, ensure accuracy and completeness
   - **Output**: Documentation report in JSON: `{"documentation": {"files_created": ["doc1.md"], "sections_completed": ["section1"], "accuracy_verified": true}, "status": "completed|failed"}`

3. **🟢 Documentation Reviewer Agent**
   - **Input**: Documentation report from Engineer Agent
   - **Purpose**: Review documentation quality, validate accuracy, ensure standards compliance
   - **Output**: Documentation review in JSON: `{"review": {"quality": "pass|fail", "accuracy": true, "standards_met": true}, "decision": "approve|reject|rework"}`

### Reporting Protocol
**MANDATORY**: All subagents MUST report back to the Main Orchestration Agent using the specified JSON formats. The Main Orchestration Agent will:
1. Coordinate between Backend and Documentation modules
2. Ensure all acceptance criteria are met
3. Validate cross-module dependencies
4. Present final status to user in structured format

### User Output Format
The Main Orchestration Agent will present results as:
```
🔴 ORCHESTRATION COMPLETE
├── 🟡 Backend Module: [STATUS]
│   ├── Analysis: [RESULT]
│   ├── Engineering: [RESULT]
│   └── Review: [RESULT]
├── 🟢 Documentation Module: [STATUS]
│   ├── Analysis: [RESULT]
│   ├── Engineering: [RESULT]
│   └── Review: [RESULT]
└── 📋 Final Status: [APPROVED|REJECTED|REQUIRES_REWORK]
```