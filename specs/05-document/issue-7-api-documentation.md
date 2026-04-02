# Agentic Drop Zone API Documentation

## Configuration API

The Agentic Drop Zone system is configured through a YAML-based API that defines drop zones, agent configurations, and processing parameters.

### Primary Configuration (`drops.yaml`)

#### Drop Zone Configuration Schema
```yaml
drop_zones:
  - name: string                              # Required: Display name for the zone
    file_patterns: [string, ...]              # Required: File patterns to match (glob)
    reusable_prompt: string                   # Required: Path to prompt template
    zone_dirs: [string, ...]                  # Required: Directories to monitor
    events: [string, ...]                     # Optional: Event types (default: ["created"])
    agent: string                            # Optional: Agent type (default: "claude_code")
    model: string                            # Optional: AI model (default: "sonnet")
    mcp_server_file: string                  # Optional: MCP configuration file
    create_zone_dir_if_not_exists: boolean   # Optional: Auto-create directories (default: true)
    color: string                            # Optional: Console color theme (default: "bright_blue")

# Optional: Processing configuration
processing:
  max_workers: integer                       # Optional: Concurrent workers (default: 3)
  queue_size: integer                        # Optional: Max queue size (default: 100)
  timeout: integer                          # Optional: Processing timeout in seconds (default: 300)
```

### Configuration Examples

#### Basic Drop Zone
```yaml
drop_zones:
  - name: "Simple Text Processor"
    file_patterns: ["*.txt"]
    reusable_prompt: ".claude/commands/process_text.md"
    zone_dirs: ["simple_zone"]
    agent: "claude_code"
    model: "sonnet"
```

#### Advanced Drop Zone with MCP Tools
```yaml
drop_zones:
  - name: "Image Generation Zone"
    file_patterns: ["*.txt", "*.md"]
    reusable_prompt: ".claude/commands/create_image.md"
    zone_dirs: ["generate_images_zone"]
    events: ["created", "modified"]
    agent: "claude_code"
    model: "sonnet"
    mcp_server_file: ".mcp.json"
    create_zone_dir_if_not_exists: true
    color: "bright_magenta"
```

#### Multi-Zone Configuration
```yaml
drop_zones:
  - name: "Image Generation Zone"
    file_patterns: ["*.txt", "*.md"]
    reusable_prompt: ".claude/commands/create_image.md"
    zone_dirs: ["generate_images_zone"]
    agent: "claude_code"
    model: "sonnet"
    mcp_server_file: ".mcp.json"
    color: "bright_magenta"
    
  - name: "Audio Transcription Zone"
    file_patterns: ["*.mp3", "*.wav", "*.m4a"]
    reusable_prompt: ".claude/commands/morning_debrief.md"
    zone_dirs: ["morning_debrief_zone"]
    agent: "claude_code"
    model: "haiku"
    color: "bright_green"
    
  - name: "Gemini Processing Zone"
    file_patterns: ["*.json"]
    reusable_prompt: ".claude/commands/analyze_data.md"
    zone_dirs: ["gemini_zone"]
    agent: "gemini_cli"
    model: "gemini-2.5-pro"
    color: "bright_yellow"
```

### Processing Configuration
```yaml
processing:
  max_workers: 5          # Run up to 5 concurrent processes
  queue_size: 200         # Buffer up to 200 files
  timeout: 600            # 10-minute timeout per file
```

## Agent API

### Supported Agents

#### Claude Code Agent
**Agent ID**: `claude_code`

**Available Models**:
- `sonnet` (default) - Claude 3.5 Sonnet
- `opus` - Claude 3 Opus (highest quality)
- `haiku` - Claude 3.5 Haiku (fastest)

**Configuration Options**:
```yaml
agent: "claude_code"
model: "sonnet"
mcp_server_file: ".mcp.json"  # Optional: MCP tools integration
```

**Capabilities**:
- Full file system access
- Web browsing and API calls
- Code execution
- MCP tool integration
- Streaming responses
- Real-time processing

#### Gemini CLI Agent
**Agent ID**: `gemini_cli`

**Available Models**:
- `gemini-2.5-pro` (default) - Latest Gemini Pro
- `gemini-2.5-flash` - Faster Gemini variant

**Configuration Options**:
```yaml
agent: "gemini_cli"
model: "gemini-2.5-pro"
```

**Capabilities**:
- Sandboxed execution
- Auto-approval mode
- Line-by-line streaming
- Google AI integration

### Agent Selection Guidelines

| Use Case | Recommended Agent | Model | Reason |
|----------|------------------|-------|--------|
| Complex file processing | `claude_code` | `sonnet` | Tool access, high quality |
| Simple text analysis | `claude_code` | `haiku` | Speed for simple tasks |
| Creative tasks | `claude_code` | `opus` | Highest quality output |
| Alternative processing | `gemini_cli` | `gemini-2.5-pro` | Google AI alternative |
| Fast processing | `gemini_cli` | `gemini-2.5-flash` | Speed optimization |

## Prompt Template API

### Template Structure
Prompt templates are Markdown files with YAML frontmatter:

```markdown
---
name: Template Name
description: What this template does
tools:
  bash: true
  read: true
  write: true
---

# Template Title

Your prompt content here.

## File Processing
The file to process is located at: {{FILE_PATH}}

## Instructions
1. Read the file
2. Process according to requirements
3. Generate output

## Variables
- FILE_PATH: Automatically substituted with the dropped file path
```

### Available Variables

#### System Variables
- `{{FILE_PATH}}`: Absolute path to the dropped file
- `{{FILE_NAME}}`: Name of the file (without path)
- `{{FILE_EXT}}`: File extension (e.g., ".txt")
- `{{ZONE_NAME}}`: Name of the drop zone
- `{{TIMESTAMP}}`: Current timestamp
- `{{ZONE_DIR}}`: Directory path of the zone

#### Custom Variables (Future Enhancement)
```yaml
# In drops.yaml
variables:
  OUTPUT_DIR: "/path/to/output"
  PROJECT_NAME: "My Project"
```

### Template Examples

#### Simple File Echo
```markdown
---
name: Echo File
description: Simply echo the file contents
---

# File Echo Processor

Process the file at: {{FILE_PATH}}

Please read the file and display its contents with a summary.
```

#### Complex Image Generation
```markdown
---
name: Image Generation
description: Generate images from text prompts
tools:
  read: true
  write: true
  mcp: true
---

# Image Generation Workflow

Process the file at: {{FILE_PATH}}

## Instructions
1. Read the text file containing image prompts
2. For each prompt, use Replicate to generate an image
3. Save images with descriptive filenames
4. Create a summary document
5. Archive the original file

## Tools Required
- File system access
- Replicate MCP integration
- Image processing capabilities
```

## MCP Integration API

### MCP Configuration (`.mcp.json`)
```json
{
  "servers": {
    "replicate": {
      "command": "uvx",
      "args": ["mcp-replicate"],
      "env": {
        "REPLICATE_API_TOKEN": "${REPLICATE_API_TOKEN}"
      }
    },
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/allowed/path"]
    },
    "web-browsing": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-puppeteer"]
    }
  }
}
```

### Supported MCP Servers

#### Replicate Server
**Purpose**: AI model integration for image generation, audio processing, etc.

**Setup**:
```bash
export REPLICATE_API_TOKEN="your-token"
```

**Usage in Prompts**:
```markdown
Use the Replicate tool to generate an image with the prompt: "{{prompt}}"
```

#### Filesystem Server
**Purpose**: Enhanced file operations with safety controls

**Setup**: Specify allowed directories in the server configuration

**Usage in Prompts**:
```markdown
Use the filesystem tool to safely read and write files in the allowed directory.
```

#### Web Browsing Server
**Purpose**: Web content fetching and analysis

**Usage in Prompts**:
```markdown
Use the web browsing tool to fetch content from: {{url}}
```

## Environment Variables API

### Required Variables
```bash
# Claude Code (Required)
ANTHROPIC_API_KEY="sk-ant-api03-..."  # Claude API key

# Optional Agent Paths (Auto-detected)
CLAUDE_CODE_PATH="/usr/local/bin/claude"  # Claude CLI path
GEMINI_CLI_PATH="/usr/local/bin/gemini"   # Gemini CLI path
```

### Optional Variables
```bash
# MCP Integration
REPLICATE_API_TOKEN="r8_..."              # Replicate AI API token
OPENAI_API_KEY="sk-..."                   # OpenAI API key (future use)

# System Configuration
AGENTIC_DROP_ZONE_CONFIG="custom.yaml"    # Custom config file
DEBUG=true                               # Enable debug logging
LOG_LEVEL=INFO                           # Logging level

# Processing Configuration
MAX_WORKERS=5                            # Override worker count
QUEUE_SIZE=500                          # Override queue size
PROCESSING_TIMEOUT=600                  # Override timeout (seconds)
```

## Event System API

### Supported File System Events
```yaml
events:
  - "created"    # File was created (default)
  - "modified"   # File was modified
  - "deleted"    # File was deleted
  - "moved"      # File was moved/renamed
```

### Event Configuration Examples

#### Monitor Creation Only
```yaml
events: ["created"]
```

#### Monitor Creation and Modification
```yaml
events: ["created", "modified"]
```

#### Monitor All Events
```yaml
events: ["created", "modified", "deleted", "moved"]
```

## File Pattern API

### Supported Pattern Types

#### Basic Patterns
```yaml
file_patterns:
  - "*.txt"          # All text files
  - "*.json"         # All JSON files
  - "*.md"           # All Markdown files
  - "data.csv"       # Specific filename
```

#### Advanced Patterns
```yaml
file_patterns:
  - "report_*.pdf"   # Files starting with "report_"
  - "*.{jpg,png}"    # Multiple extensions
  - "**/*.txt"       # Recursive text files
  - "[0-9]*.log"     # Files starting with numbers
```

#### Pattern Matching Rules
- Uses Python `fnmatch` module
- Case-sensitive matching
- Supports glob patterns (`*`, `?`, `[]`, `{}`)
- Recursive patterns with `**`

## Response API

### Console Output Format
The system provides structured console output with the following elements:

#### Zone Status Display
```
╭─────────── Active Drop Zones ───────────╮
│ Zone                Status    Processed │
│ Image Generation    🟢 Active      12   │
│ Audio Transcribe    🟢 Active       3   │
│ Data Analysis       🔴 Inactive     0   │
╰─────────────────────────────────────────╯
```

#### Processing Status
```
📊 Processing Status:
   Queue: 5 pending | 3 processing
   Workers: 3/3 active
   Completed: 127 files
   Errors: 2
```

#### Agent Responses
Agent responses are displayed in colored panels with streaming content:

```
╭─────── 🤖 Claude Code (sonnet) ───────╮
│ Processing your file...               │
│                                      │
│ I'll analyze the image prompts and   │
│ generate corresponding images.        │
│                                      │
│ Found 3 prompts in the file:         │
│ 1. Mountain landscape at sunrise     │
│ 2. Futuristic cityscape             │
│ 3. Cozy coffee shop interior        │
╰──────────────────────────────────────╯
```

## Error Codes and Responses

### Configuration Errors
- `CONFIG_INVALID`: Invalid YAML syntax
- `CONFIG_MISSING_REQUIRED`: Missing required configuration fields
- `CONFIG_INVALID_TYPE`: Configuration field has wrong type

### Processing Errors
- `AGENT_NOT_FOUND`: Specified agent is not available
- `PROMPT_NOT_FOUND`: Prompt template file not found
- `FILE_PROCESSING_FAILED`: Agent failed to process file
- `TIMEOUT_EXCEEDED`: Processing exceeded configured timeout

### System Errors
- `PERMISSION_DENIED`: Insufficient permissions for file operations
- `DISK_SPACE_LOW`: Insufficient disk space for processing
- `MEMORY_EXHAUSTED`: System running out of memory

### Example Error Response
```
❌ Error Processing File: example.txt
   Error Code: AGENT_NOT_FOUND
   Message: Agent 'invalid_agent' not found
   Suggestions:
   - Check agent name in configuration
   - Supported agents: claude_code, gemini_cli
   - Verify agent installation
```

This API documentation provides complete reference for configuring and integrating with the Agentic Drop Zone system.